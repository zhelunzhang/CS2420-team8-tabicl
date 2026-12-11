"""tabicl-fast: the fork's execution options must not change predictions.

These tests run on CPU with randomly initialised weights. They check the tiling,
padding, assembly and plan-reuse logic exactly; the CUDA stream and CUDA-graph
primitives are replaced by a synchronous stand-in (``FakeBackend``), so real
concurrency and graph capture are covered by ``tests/test_fast_cuda.py`` instead.
"""

from contextlib import contextmanager

import pytest
import torch

from tabicl import FastConfig, InferenceConfig
from tabicl._model import stage_pipeline
from tabicl._model.inference_config import MgrConfig
from tabicl._model.layers import InducedSelfAttentionBlock, SkippableLinear
from tabicl._model.tabicl import TabICL
from tabicl._model import ssmax

SMALL = dict(
    max_classes=10,
    embed_dim=32,
    col_num_blocks=2,
    col_nhead=4,
    col_num_inds=16,
    row_num_blocks=2,
    row_nhead=4,
    row_num_cls=2,
    icl_num_blocks=2,
    icl_nhead=4,
    zero_init=False,
)


def make_model(seed=0, **overrides):
    torch.manual_seed(seed)
    model = TabICL(**{**SMALL, **overrides}).eval().requires_grad_(False)
    # Random weights with enough scale for inputs to change the outputs.
    with torch.no_grad():
        for p in model.parameters():
            if p.ndim > 1:
                torch.nn.init.normal_(p, std=0.2)
    return model


def make_data(batch=1, support=48, queries=37, features=7, classes=3, seed=1):
    g = torch.Generator().manual_seed(seed)
    X_train = torch.randn(batch, support, features, generator=g)
    X_test = torch.randn(batch, queries, features, generator=g)
    y_train = torch.randint(0, classes, (1, support), generator=g).float().expand(batch, -1).contiguous()
    y_train[:, :classes] = torch.arange(classes).float()
    return X_train, y_train, X_test


def config(fast=None, **mgr):
    base = dict(device="cpu", use_amp=False, use_fa3=False)
    base.update(mgr)
    return InferenceConfig(
        COL_CONFIG=MgrConfig(**base), ROW_CONFIG=MgrConfig(**base), ICL_CONFIG=MgrConfig(**base), FAST_CONFIG=fast
    )


@torch.no_grad()
def fit_cache(model, X_train, y_train, cache_mode="kv"):
    model.forward_with_cache(X_train=X_train, y_train=y_train, cache_mode=cache_mode, inference_config=config())
    return model._cache


@torch.no_grad()
def predict(model, cache, X_test, fast=None):
    return model.forward_with_cache(X_test=X_test, cache=cache, inference_config=config(fast))


# ---------------------------------------------------------------------------
# A synchronous stand-in for the CUDA primitives
# ---------------------------------------------------------------------------
class FakeStream:
    def __init__(self, device=None):
        self.log = []

    def wait_stream(self, other):
        pass

    def wait_event(self, event):
        assert event.recorded, "waited on an event that was never recorded"

    def synchronize(self):
        pass


class FakeEvent:
    def __init__(self):
        self.recorded = False

    def record(self, stream):
        self.recorded = True

    def synchronize(self):
        assert self.recorded


class FakeGraph:
    """Replays by re-running the captured function into the captured output."""

    replays = 0

    def __init__(self, fn, output):
        self.fn, self.output = fn, output

    def replay(self):
        FakeGraph.replays += 1
        self.output.copy_(self.fn())


class FakeBackend:
    captures = 0
    Stream = staticmethod(lambda device: FakeStream(device))
    Event = staticmethod(lambda: FakeEvent())
    current_stream = staticmethod(lambda device: FakeStream(device))
    synchronize = staticmethod(lambda device: None)
    empty_cache = staticmethod(lambda: None)
    record_stream = staticmethod(lambda tensor, stream: None)
    is_cuda = staticmethod(lambda device: True)

    @staticmethod
    @contextmanager
    def stream(s):
        yield

    @staticmethod
    def capture(stream, fn):
        FakeBackend.captures += 1
        output = fn()
        return FakeGraph(fn, output), output


@pytest.fixture
def fake_cuda(monkeypatch):
    FakeBackend.captures = 0
    FakeGraph.replays = 0
    monkeypatch.setattr(stage_pipeline, "_backend", FakeBackend())
    return FakeBackend


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
def test_defaults_are_upstream():
    cfg = InferenceConfig()
    assert not cfg.FAST_CONFIG.enabled
    for name in ("COL_CONFIG", "ROW_CONFIG", "ICL_CONFIG"):
        assert cfg.stage_config(name) is getattr(cfg, name)
        for key in ("retain_allocator_cache", "strict_offload", "single_batch"):
            assert key not in getattr(cfg, name).keys()


def test_stage_config_adds_only_requested_options():
    cfg = InferenceConfig(FAST_CONFIG=FastConfig(retain_allocator_cache=True, strict_offload=True))
    merged = cfg.stage_config("ROW_CONFIG", single_batch=True)
    assert merged is not cfg.ROW_CONFIG
    assert merged["retain_allocator_cache"] and merged["strict_offload"] and merged["single_batch"]
    assert "retain_allocator_cache" not in cfg.ROW_CONFIG.keys()  # stored config untouched
    assert dict(cfg.ROW_CONFIG.items()).items() <= dict(merged.items()).items()


@pytest.mark.parametrize(
    "options",
    [
        dict(fixed_plan=True),
        dict(query_tile_size=8, stage_overlap=True),
        dict(query_tile_size=8, fixed_plan=True, cuda_graphs=True),
        dict(query_tile_size=0),
        dict(query_tile_size=8, overlap_depth=0),
        dict(branchless_eval=1),
    ],
)
def test_invalid_combinations_are_rejected(options):
    with pytest.raises((ValueError, TypeError)):
        FastConfig(**options)


def test_presets_and_coercion():
    for name in FastConfig.PRESETS:
        assert FastConfig.preset(name).enabled == (name != "off")
    cfg = InferenceConfig()
    cfg.update_from_dict({"FAST_CONFIG": {"preset": "graph_overlap", "query_tile_size": 64}})
    fast = cfg.FAST_CONFIG
    assert fast.cuda_graphs and fast.stage_overlap and fast.fixed_plan and fast.query_tile_size == 64
    assert InferenceConfig(FAST_CONFIG="tiled").FAST_CONFIG.query_tile_size == 128
    with pytest.raises(KeyError):
        FastConfig.coerce({"not_an_option": True})


def test_execution_mode_selection():
    cpu, mode = torch.device("cpu"), stage_pipeline.execution_mode
    assert mode(FastConfig(), cpu) == "full"
    assert mode(FastConfig.preset("tiled"), cpu) == "tiled_managed"
    for preset in ("tiled_fixed", "overlap", "graph_serial", "graph_overlap"):
        assert mode(FastConfig.preset(preset), cpu) == "tiled_fixed"  # CUDA-only modes degrade to serial


def test_execution_mode_selection_on_cuda(fake_cuda):
    cpu, mode = torch.device("cpu"), stage_pipeline.execution_mode
    assert mode(FastConfig.preset("overlap"), cpu) == "eager_overlap"
    assert mode(FastConfig.preset("graph_serial"), cpu) == "graph_serial"
    assert mode(FastConfig.preset("graph_overlap"), cpu) == "graph_overlap"


# ---------------------------------------------------------------------------
# Parity on CPU
# ---------------------------------------------------------------------------
def assert_same_predictions(actual, reference, exact=False):
    assert actual.shape == reference.shape and torch.isfinite(actual).all()
    if exact:
        assert torch.equal(actual, reference)
    else:
        # Different tile shapes may take different floating-point kernel paths.
        assert torch.allclose(actual, reference, atol=1e-5, rtol=1e-5), float((actual - reference).abs().max())
    assert torch.equal(actual.argmax(-1), reference.argmax(-1))


def test_reference_is_informative():
    """Guard against a vacuous parity check: predictions must depend on the queries."""
    model = make_model()
    X_train, y_train, X_test = make_data()
    cache = fit_cache(model, X_train, y_train)
    out = predict(model, cache, X_test)
    assert out.shape == (1, X_test.shape[1], 3)
    assert out.std(dim=1).min() > 1e-3
    assert not torch.allclose(out, predict(model, cache, X_test.flip(1)))


@pytest.mark.parametrize("batch", [1, 3])
@pytest.mark.parametrize("tile", [1, 5, 16, 37, 64])
@pytest.mark.parametrize("fixed", [False, True])
def test_tiling_matches_full_query(batch, tile, fixed):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=batch)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    fast = FastConfig(query_tile_size=tile, fixed_plan=fixed)
    assert_same_predictions(predict(model, cache, X_test, fast), reference)


def test_managed_and_fixed_tiles_are_bitwise_equal_on_cpu():
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2)
    cache = fit_cache(model, X_train, y_train)
    managed = predict(model, cache, X_test, FastConfig(query_tile_size=8))
    fixed = predict(model, cache, X_test, FastConfig(query_tile_size=8, fixed_plan=True))
    assert_same_predictions(fixed, managed, exact=True)


@pytest.mark.parametrize("options", [dict(branchless_eval=True), dict(cache_logn=True), dict(retain_allocator_cache=True),
                                     dict(strict_offload=True)])
def test_single_options_are_bitwise_exact(options):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    assert_same_predictions(predict(model, cache, X_test, FastConfig(**options)), reference, exact=True)


def test_regression_and_repr_cache_paths():
    model = make_model(max_classes=0, num_quantiles=9)
    X_train, _, X_test = make_data(batch=2)
    y_train = torch.randn(2, X_train.shape[1])
    for cache_mode in ("kv", "repr"):
        cache = fit_cache(model, X_train, y_train, cache_mode=cache_mode)
        reference = predict(model, cache, X_test)
        out = predict(model, cache, X_test, FastConfig.preset("tiled_fixed", 8))
        assert out.shape == reference.shape
        assert torch.allclose(out, reference, atol=1e-5, rtol=1e-5)


def test_skip_value_inputs_follow_upstream():
    """All-skip rows and features take the tensor-selection path with identical values."""
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2, features=6)
    cache = fit_cache(model, X_train, y_train)
    X_test = X_test.clone()
    X_test[:, 3] = -100.0  # one query row entirely at the skip value
    reference = predict(model, cache, X_test)
    assert_same_predictions(predict(model, cache, X_test, FastConfig(branchless_eval=True)), reference, exact=True)


def test_branchless_layers_match_native_including_all_skip_batches():
    torch.manual_seed(0)
    layer = SkippableLinear(3, 5).eval()
    src = torch.randn(4, 6, 3)
    src[1] = -100.0
    src[2, 4] = -100.0
    native = layer(src.clone())
    layer.branchless_eval = True
    assert torch.equal(layer(src.clone()), native)
    all_skip = torch.full((2, 6, 3), -100.0)
    layer.branchless_eval = False
    native = layer(all_skip.clone())
    layer.branchless_eval = True
    assert torch.equal(layer(all_skip.clone()), native)
    layer.train()
    assert torch.equal(layer(src.clone()), F_linear_with_skip(layer, src))


def F_linear_with_skip(layer, src):
    out = torch.nn.functional.linear(src, layer.weight, layer.bias)
    out[(src == layer.skip_value).all(-1)] = layer.skip_value
    return out


def test_runtime_toggles_are_restored_even_on_error():
    model = make_model()
    modules = [m for m in model.modules() if isinstance(m, (SkippableLinear, InducedSelfAttentionBlock))]
    assert modules
    fast = FastConfig(branchless_eval=True, cache_logn=True)
    with pytest.raises(RuntimeError, match="boom"):
        with stage_pipeline.fast_runtime(model, fast):
            assert all(m.branchless_eval for m in modules)
            assert ssmax._LOGN_CACHE is not None
            raise RuntimeError("boom")
    assert not any(m.branchless_eval for m in modules)
    assert not any("branchless_eval" in m.__dict__ for m in modules)
    assert ssmax._LOGN_CACHE is None


def test_logn_cache_returns_equal_values():
    reference = ssmax._logn(37, torch.device("cpu"), torch.float32)
    with stage_pipeline.fast_runtime(make_model(), FastConfig(cache_logn=True)):
        first = ssmax._logn(37, torch.device("cpu"), torch.float32)
        assert ssmax._logn(37, torch.device("cpu"), torch.float32) is first
    assert torch.equal(first, reference)


def test_model_with_scheduling_state_stays_picklable_and_copyable(fake_cuda):
    import copy
    import pickle

    model = make_model()
    X_train, y_train, X_test = make_data()
    cache = fit_cache(model, X_train, y_train)
    predict(model, cache, X_test, FastConfig.preset("graph_overlap", 8))
    assert stage_pipeline._STATE[model]["plans"]
    model.clear_cache()
    clone = pickle.loads(pickle.dumps(model))
    copy.deepcopy(model)
    assert clone not in stage_pipeline._STATE


# ---------------------------------------------------------------------------
# Scheduling logic with the synchronous stand-in
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("batch", [1, 2])
@pytest.mark.parametrize("queries,tile", [(37, 8), (40, 8), (8, 8), (5, 8), (9, 8), (37, 64), (1, 4)])
@pytest.mark.parametrize("preset", ["overlap", "graph_serial", "graph_overlap"])
def test_cuda_schedules_match_full_query(fake_cuda, batch, queries, tile, preset):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=batch, queries=queries)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    serial = predict(model, cache, X_test, FastConfig.preset("tiled_fixed", tile))
    out = predict(model, cache, X_test, FastConfig.preset(preset, tile))
    assert_same_predictions(out, reference)
    if preset == "overlap":
        # Same tile shapes and operations as serial fixed tiles.
        assert_same_predictions(out, serial, exact=True)


def test_graph_plan_is_reused_and_sees_new_inputs(fake_cuda):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=37)
    cache = fit_cache(model, X_train, y_train)
    fast = FastConfig.preset("graph_overlap", 8)
    first = predict(model, cache, X_test, fast)
    captures = fake_cuda.captures
    assert captures == 4  # two slots x (column, row)
    plans = stage_pipeline._STATE[model]["plans"]
    assert len(plans) == 1

    # Same shape, permuted rows: no new capture, outputs follow the new input.
    permutation = torch.randperm(37, generator=torch.Generator().manual_seed(3))
    permuted = predict(model, cache, X_test[:, permutation], fast)
    assert fake_cuda.captures == captures and len(plans) == 1
    # A row lands at a different position of a different tile, so the kernels may round
    # differently by a few ulps; a stale static input would be off by far more.
    assert_same_predictions(permuted, first[:, permutation])

    # A different number of query rows reuses the same captured tile shape.
    shorter = predict(model, cache, X_test[:, :19], fast)
    assert fake_cuda.captures == captures and len(plans) == 1
    assert_same_predictions(shorter, first[:, :19])


def test_graph_plans_are_keyed_by_cache_and_bounded(fake_cuda):
    model = make_model()
    fast = FastConfig.preset("graph_serial", 8)
    fast.max_graph_plans = 2
    caches = []
    for seed in range(3):
        X_train, y_train, X_test = make_data(seed=seed)
        caches.append((fit_cache(model, X_train, y_train), X_test))
        reference = predict(model, caches[-1][0], X_test)
        assert_same_predictions(predict(model, caches[-1][0], X_test, fast), reference)
    plans = stage_pipeline._STATE[model]["plans"]
    assert len(plans) == 2
    stage_pipeline.clear_stage_plans(model)
    assert len(plans) == 0


def test_single_tile_captures_one_slot(fake_cuda):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=6)
    cache = fit_cache(model, X_train, y_train)
    predict(model, cache, X_test, FastConfig.preset("graph_overlap", 8))
    assert fake_cuda.captures == 2


def test_fixed_plan_out_of_memory_falls_back_to_managed_tiles(monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data()
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test, FastConfig(query_tile_size=8))
    real = stage_pipeline._serial_rows
    calls = []

    def flaky(model, X, cache, cfg, tile, single_batch, maps=None):
        calls.append(single_batch)
        if single_batch:
            raise stage_pipeline._OutOfMemoryError("CUDA out of memory (injected)")
        return real(model, X, cache, cfg, tile, single_batch, maps)

    monkeypatch.setattr(stage_pipeline, "_serial_rows", flaky)
    with pytest.warns(RuntimeWarning, match="falling back"):
        out = predict(model, cache, X_test, FastConfig.preset("tiled_fixed", 8))
    assert calls == [True, False]
    assert torch.equal(out, reference)


def test_other_errors_are_not_swallowed(monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data()
    cache = fit_cache(model, X_train, y_train)

    def broken(*args, **kwargs):
        raise RuntimeError("shape mismatch")

    monkeypatch.setattr(stage_pipeline, "_serial_rows", broken)
    with pytest.raises(RuntimeError, match="shape mismatch"):
        predict(model, cache, X_test, FastConfig.preset("tiled_fixed", 8))


def test_stage_output_off_device_is_rejected(fake_cuda, monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data()
    cache = fit_cache(model, X_train, y_train)
    monkeypatch.setattr(FakeBackend, "is_cuda", staticmethod(lambda device: False))
    with pytest.raises(stage_pipeline.StagePlacementError):
        stage_pipeline._overlap_rows(model, X_test, cache, config(FastConfig.preset("overlap", 8)), 8)
