"""tabicl-fast on a real CUDA device: run this first on any new GPU.

    pytest tests/test_fast_cuda.py -v

Checkpoint-free (random weights), so it needs no download. It checks what the
CPU tests cannot: real CUDA streams, real CUDA-graph capture and replay, and
that captured graphs follow changed inputs. Skipped without CUDA.
"""

import pytest
import torch

from tabicl import FastConfig, InferenceConfig
from tabicl._model import stage_pipeline
from tabicl._model.inference_config import MgrConfig
from tabicl._model.tabicl import TabICL

pytestmark = pytest.mark.skipif(not torch.cuda.is_available(), reason="CUDA not available")

PRESETS = ["allocator", "tiled", "tiled_fixed", "overlap", "graph_serial", "graph_overlap"]


def make_model(seed=0):
    """The default (released) architecture with random weights."""
    torch.manual_seed(seed)
    model = TabICL(zero_init=False).eval().requires_grad_(False)
    with torch.no_grad():
        for p in model.parameters():
            if p.ndim > 1:
                torch.nn.init.normal_(p, std=0.05)
    return model.cuda()


def make_data(batch=1, support=256, queries=300, features=12, classes=3, seed=1):
    g = torch.Generator().manual_seed(seed)
    X_train = torch.randn(batch, support, features, generator=g)
    X_test = torch.randn(batch, queries, features, generator=g)
    y_train = torch.randint(0, classes, (1, support), generator=g).float().expand(batch, -1).contiguous()
    y_train[:, :classes] = torch.arange(classes).float()
    return X_train.cuda(), y_train.cuda(), X_test.cuda()


def config(fast=None, amp=False):
    base = dict(device="cuda", use_amp=amp, use_fa3=False, offload=False)
    return InferenceConfig(
        COL_CONFIG=MgrConfig(**base), ROW_CONFIG=MgrConfig(**base), ICL_CONFIG=MgrConfig(**base), FAST_CONFIG=fast
    )


@torch.no_grad()
def fit_cache(model, X_train, y_train, amp=False):
    model.forward_with_cache(X_train=X_train, y_train=y_train, cache_mode="kv", inference_config=config(amp=amp))
    return model._cache


@torch.no_grad()
def predict(model, cache, X_test, fast=None, amp=False):
    out = model.forward_with_cache(X_test=X_test, cache=cache, inference_config=config(fast, amp))
    torch.cuda.synchronize()
    return out.float()


def close(actual, reference, atol, rtol):
    assert actual.shape == reference.shape and torch.isfinite(actual).all()
    assert torch.allclose(actual, reference, atol=atol, rtol=rtol), float((actual - reference).abs().max())


@pytest.fixture(autouse=True)
def release_plans():
    yield
    torch.cuda.synchronize()
    torch.cuda.empty_cache()


@pytest.mark.parametrize("batch", [1, 4])
@pytest.mark.parametrize("queries,tile", [(300, 64), (256, 64), (64, 64), (40, 64), (1, 8)])
@pytest.mark.parametrize("preset", PRESETS)
def test_presets_match_full_query_fp32(preset, queries, tile, batch):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=batch, queries=queries)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    out = predict(model, cache, X_test, FastConfig.preset(preset, tile))
    close(out, reference, atol=1e-4, rtol=1e-4)
    assert torch.equal(out.argmax(-1), reference.argmax(-1))
    stage_pipeline.clear_stage_plans(model)


@pytest.mark.parametrize("pair", [("tiled_fixed", "overlap"), ("graph_serial", "graph_overlap")])
def test_overlap_is_bitwise_equal_to_its_serial_schedule(pair):
    """Overlap changes submission order only: same tile shapes, same operations."""
    model = make_model()
    X_train, y_train, X_test = make_data(queries=300)
    cache = fit_cache(model, X_train, y_train)
    serial = predict(model, cache, X_test, FastConfig.preset(pair[0], 64))
    for _ in range(3):
        assert torch.equal(predict(model, cache, X_test, FastConfig.preset(pair[1], 64)), serial)
    stage_pipeline.clear_stage_plans(model)


@pytest.mark.parametrize("preset", ["graph_serial", "graph_overlap"])
def test_captured_graphs_follow_changed_inputs(preset):
    """A stale static input or output would reproduce the first call's predictions."""
    model = make_model()
    X_train, y_train, X_test = make_data(queries=300)
    cache = fit_cache(model, X_train, y_train)
    fast = FastConfig.preset(preset, 64)
    first = predict(model, cache, X_test, fast).clone()
    plans = stage_pipeline._STATE[model]["plans"]
    assert len(plans) == 1

    permutation = torch.randperm(300, device="cuda", generator=torch.Generator(device="cuda").manual_seed(3))
    permuted = predict(model, cache, X_test[:, permutation].contiguous(), fast)
    assert len(plans) == 1, "same shape must reuse the captured plan"
    assert torch.equal(permuted, first[:, permutation])

    fresh = make_data(queries=300, seed=7)[2]
    close(predict(model, cache, fresh, fast), predict(model, cache, fresh), atol=1e-4, rtol=1e-4)

    shorter = predict(model, cache, X_test[:, :150].contiguous(), fast)
    assert len(plans) == 1, "a different query count must reuse the captured tile shape"
    close(shorter, first[:, :150], atol=1e-5, rtol=1e-5)
    stage_pipeline.clear_stage_plans(model)


def test_refit_uses_a_new_plan_and_cache_is_unchanged():
    model = make_model()
    fast = FastConfig.preset("graph_overlap", 64)
    for seed in (1, 2):
        X_train, y_train, X_test = make_data(queries=200, seed=seed)
        cache = fit_cache(model, X_train, y_train)
        before = [(e.key.clone(), e.value.clone()) for e in cache.col_cache.kv.values()]
        reference = predict(model, cache, X_test)
        close(predict(model, cache, X_test, fast), reference, atol=1e-4, rtol=1e-4)
        for (key, value), entry in zip(before, cache.col_cache.kv.values()):
            assert torch.equal(key, entry.key) and torch.equal(value, entry.value)
    stage_pipeline.clear_stage_plans(model)


@pytest.mark.parametrize("preset", PRESETS)
def test_presets_under_amp_stay_within_amp_tolerance(preset):
    """AMP is sensitive to batch shape, so tiling is close, not identical, under AMP."""
    model = make_model()
    X_train, y_train, X_test = make_data(queries=300)
    cache = fit_cache(model, X_train, y_train, amp=True)
    reference = predict(model, cache, X_test, amp=True)
    out = predict(model, cache, X_test, FastConfig.preset(preset, 64), amp=True)
    close(out, reference, atol=5e-2, rtol=5e-2)
    stage_pipeline.clear_stage_plans(model)


def test_stage_outputs_stay_on_cuda():
    model = make_model()
    X_train, y_train, X_test = make_data(queries=200)
    cache = fit_cache(model, X_train, y_train)
    for preset in ("tiled_fixed", "overlap", "graph_overlap"):
        rows = stage_pipeline.query_rows(model, X_test, cache, config(FastConfig.preset(preset, 64)))
        assert rows.is_cuda and rows.shape[:2] == X_test.shape[:2]
    stage_pipeline.clear_stage_plans(model)


# ---------------------------------------------------------------------------
# Added 29 Nov 2026: automatic tile size, tile-plan reuse, tied row attention
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("preset", ["tiled", "tiled_fixed", "overlap", "graph_serial", "graph_overlap"])
def test_auto_tile_matches_full_query_and_is_stable(preset):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=600)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    fast = FastConfig.preset(preset, "auto")
    out = predict(model, cache, X_test, fast)
    close(out, reference, atol=1e-4, rtol=1e-4)
    stats = stage_pipeline.stage_stats(model)
    tile = stats["last_tile"]
    assert 1 <= tile <= 600 and stats["last_auto_tile"]["budget_mb"] > 0
    captures = stats["captures"]
    for _ in range(2):
        assert torch.equal(predict(model, cache, X_test, fast), out)
    stats = stage_pipeline.stage_stats(model)
    assert stats["last_tile"] == tile and stats["captures"] == captures, "the tile and its plan are reused"
    stage_pipeline.clear_stage_plans(model)


def test_small_auto_fraction_gives_several_tiles():
    """Force a small budget so that the automatic choice really tiles on this device."""
    model = make_model()
    X_train, y_train, X_test = make_data(queries=600, features=64)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test)
    free_mb = stage_pipeline._backend.free_memory_mb(X_test.device, model)
    wanted = stage_pipeline.estimate_tile_mb(model, 1, 64, 128) * 1.01  # room for 128 rows, not 256
    fast = FastConfig(retain_allocator_cache=True, branchless_eval=True, cache_logn=True, fixed_plan=True,
                      query_tile_size="auto", auto_tile_fraction=min(1.0, wanted / free_mb))
    out = predict(model, cache, X_test, fast)
    assert stage_pipeline.stage_stats(model)["last_tile"] == 128
    close(out, reference, atol=1e-4, rtol=1e-4)
    stage_pipeline.clear_stage_plans(model)


def test_tile_plan_reuse_on_a_real_device(monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=300)  # five tiles of 64
    cache = fit_cache(model, X_train, y_train)
    queries = dict(n=0)
    real = torch.cuda.mem_get_info

    def counted(*args, **kwargs):
        queries["n"] += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(torch.cuda, "mem_get_info", counted)

    def count(fast):
        queries["n"] = 0
        return predict(model, cache, X_test, fast), queries["n"]

    planned, n_planned = count(FastConfig(retain_allocator_cache=True, query_tile_size=64))
    reused, n_reused = count(FastConfig.preset("tiled", 64))
    _, n_fixed = count(FastConfig.preset("tiled_fixed", 64))
    assert torch.equal(reused, planned)
    # Per manager call k queries: planned k(2T+1), reused 3k, fixed k (ICL only).
    assert n_fixed >= 1 and n_reused == 3 * n_fixed and n_planned == 11 * n_fixed, (n_planned, n_reused, n_fixed)
    assert stage_pipeline.stage_stats(model)["reused_tiles"] >= 4


@pytest.mark.parametrize("amp", [False, True])
@pytest.mark.parametrize("preset", [None, "tiled", "tiled_fixed", "overlap"])
def test_tied_rows_on_cuda(preset, amp):
    """The approximate row stage runs on CUDA; tiling and overlap do not change its output."""
    from tabicl import TiedRowConfig

    def tied_config(fast=None, tied=None):
        cfg = config(fast, amp)
        cfg.TIED_ROWS = TiedRowConfig.coerce(tied)
        return cfg

    model = make_model()
    X_train, y_train, X_test = make_data(batch=2, queries=300)
    tied = TiedRowConfig(enabled=True, calibration_rows=32)
    with torch.no_grad():
        model.forward_with_cache(X_train=X_train, y_train=y_train, cache_mode="kv", inference_config=tied_config(tied=tied))
        cache = model._cache
        assert cache.row_maps.tied_fraction == 0.5 and all(m.is_cuda for g in cache.row_maps.groups for m in g.maps if m is not None)
        full = model.forward_with_cache(X_test=X_test, cache=cache, inference_config=tied_config(tied=tied)).float()
        fast = None if preset is None else FastConfig.preset(preset, 64)
        out = model.forward_with_cache(X_test=X_test, cache=cache, inference_config=tied_config(fast, tied)).float()
    torch.cuda.synchronize()
    tolerance = 5e-2 if amp else 1e-4
    close(out, full, atol=tolerance, rtol=tolerance)

    # A single calibration row makes the tied map that row's own attention: tying is then exact.
    one = TiedRowConfig(enabled=True, calibration_rows=1, tied_fraction=1.0)
    from tabicl._model import tied_rows as tr
    emb = torch.randn(2, 1, 16, model.row_interactor.embed_dim, device="cuda")
    maps = tr.calibrate(model.row_interactor, emb, 1, one, emb.device)
    row_config = config(amp=False).ROW_CONFIG
    native = model.row_interactor(emb.clone(), mgr_config=row_config)
    close(tr.tied_rows(model.row_interactor, emb.clone(), maps, row_config), native, atol=1e-4, rtol=1e-4)
    stage_pipeline.clear_stage_plans(model)
