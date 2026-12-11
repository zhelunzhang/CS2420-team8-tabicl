"""tabicl-fast: executable audit of what the fork says it optimises.

Each test turns one statement from ``FORK.md`` / the proposal into a count that
can be checked without a GPU:

* how often a prediction asks the device for free memory, synchronises it and
  flushes the allocator cache, per execution mode;
* how often tensor values are read back to the host on the cached path;
* how many tile intermediates are alive at once;
* that captured plans and the automatic tile size are reused across calls.

These are host-side facts. They say nothing about how much time the removed
work costs on a particular GPU; that is what ``benchmarks/`` measures.
"""

import weakref
from types import SimpleNamespace

import pytest
import torch

from tabicl import FastConfig
from tabicl._model import inference, stage_pipeline
from tabicl._model.inference import MemoryEstimator

from test_fast_pipeline import FakeBackend, config, fake_cuda, fit_cache, make_data, make_model, predict  # noqa: F401

GIB = 1024**3
TILE = 16
QUERIES = 5 * TILE + 3  # six tiles, the last one partial
N_TILES = 6


def managed_no_reuse(tile=TILE):
    return FastConfig(retain_allocator_cache=True, query_tile_size=tile)


# ---------------------------------------------------------------------------
# Device-memory queries, synchronisations and allocator flushes
# ---------------------------------------------------------------------------
@pytest.fixture
def counting_device(monkeypatch):
    """Make the managers behave as on an accelerator and count their backend calls.

    Tensors stay on the CPU; only the manager's view of the device is replaced, so
    the full planning code path of ``InferenceManager._call`` runs.
    """
    counts = dict(synchronize=0, empty_cache=0, mem_get_info=0)
    state = dict(free=64 * GIB)

    def bump(name, result=None):
        def call(*args, **kwargs):
            counts[name] += 1
            return result() if callable(result) else result

        return call

    api = SimpleNamespace(
        synchronize=bump("synchronize"),
        empty_cache=bump("empty_cache"),
        mem_get_info=bump("mem_get_info", lambda: (state["free"], 80 * GIB)),
        memory_reserved=lambda device: 0,
        memory_allocated=lambda device: 0,
        get_per_process_memory_fraction=lambda device: 1.0,
        set_per_process_memory_fraction=lambda value, device: None,
        get_device_properties=lambda device: SimpleNamespace(total_memory=80 * GIB),
    )
    manager = inference.InferenceManager
    monkeypatch.setattr(manager, "exe_device", property(lambda self: SimpleNamespace(type="cuda"), lambda self, v: None), raising=False)
    monkeypatch.setattr(manager, "_get_device_backend_api", lambda self: api)
    monkeypatch.setattr(manager, "_is_tensor_on_exe_device", lambda self, tensor: True)
    monkeypatch.setattr(manager, "_prepare_inputs", lambda self, inputs: dict(inputs))
    monkeypatch.setattr(manager, "_allocate_output_buffer", lambda self, mode, shape, dtype: (torch.empty(shape, dtype=dtype), {}))
    monkeypatch.setattr(inference.KVCache, "to", lambda self, device, dtype=None: self)
    monkeypatch.setattr(inference, "device_uses_unified_host_memory", lambda device: False)
    counts["state"] = state
    return counts


EXPECTED_DEVICE_CALLS = {
    # mode: (synchronisations, allocator flushes, free-memory queries)
    "stock": (None, 3, 3, 3),  # one per stage, each with a flush
    "allocator": (FastConfig.preset("allocator"), 3, 0, 3),
    "managed tiles, planned per tile": (managed_no_reuse(), 2 * N_TILES + 1, 0, 2 * N_TILES + 1),
    "managed tiles, plan reused (preset 'tiled')": (FastConfig.preset("tiled", TILE), 3, 0, 3),
    "fixed-plan tiles (preset 'tiled_fixed')": (FastConfig.preset("tiled_fixed", TILE), 1, 0, 1),  # ICL only
}


@pytest.mark.parametrize("mode", EXPECTED_DEVICE_CALLS)
def test_device_calls_per_prediction(counting_device, mode):
    fast, synchronisations, flushes, queries = EXPECTED_DEVICE_CALLS[mode]
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    for name in ("synchronize", "empty_cache", "mem_get_info"):
        counting_device[name] = 0
    predict(model, cache, X_test, fast)
    assert counting_device["synchronize"] == synchronisations
    assert counting_device["empty_cache"] == flushes
    assert counting_device["mem_get_info"] == queries


def test_plan_reuse_gives_the_same_bytes_as_planning_every_tile(counting_device):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    planned = predict(model, cache, X_test, managed_no_reuse())
    reused = predict(model, cache, X_test, FastConfig.preset("tiled", TILE))
    assert torch.equal(planned, reused)
    assert stage_pipeline.stage_stats(model)["reused_tiles"] == N_TILES - 1


def test_plan_is_not_reused_when_the_first_tile_had_to_be_split(counting_device):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test, managed_no_reuse())
    # So little free memory that the estimator asks for several batches per tile.
    counting_device["state"]["free"] = 150 * 1024**2
    for name in ("synchronize", "empty_cache", "mem_get_info"):
        counting_device[name] = 0
    out = predict(model, cache, X_test, FastConfig.preset("tiled", TILE))
    assert counting_device["mem_get_info"] >= 2 * N_TILES, "every tile was planned by the managers"
    assert stage_pipeline.stage_stats(model).get("reused_tiles", 0) == 0
    torch.testing.assert_close(out, reference, atol=1e-5, rtol=0)


def test_reused_plan_returns_to_planning_after_out_of_memory(monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    reference = predict(model, cache, X_test, managed_no_reuse())
    real = stage_pipeline._columns
    seen = []

    def flaky(model, tile, cache, cfg, require_cuda=False):
        fixed = bool(cfg.get("single_batch", False))
        seen.append(fixed)
        if fixed and sum(seen) == 2:  # the second reused tile fails once
            raise stage_pipeline._OutOfMemoryError("CUDA out of memory (injected)")
        return real(model, tile, cache, cfg, require_cuda)

    monkeypatch.setattr(stage_pipeline, "_columns", flaky)
    out = predict(model, cache, X_test, FastConfig.preset("tiled", TILE))
    # tile 0 planned, tile 1 reused, tile 2 reused -> OOM -> planned, tiles 3-5 planned
    assert seen == [False, True, True, False, False, False, False]
    assert torch.equal(out, reference)


# ---------------------------------------------------------------------------
# Host reads of tensor values
# ---------------------------------------------------------------------------
@pytest.fixture
def host_reads(monkeypatch):
    """Count conversions of a tensor to a Python value (each one waits for the device)."""
    count = dict(n=0)
    for name in ("__bool__", "item", "tolist", "__int__", "__float__", "__index__"):
        original = getattr(torch.Tensor, name)

        def counted(self, *args, _original=original, **kwargs):
            count["n"] += 1
            return _original(self, *args, **kwargs)

        monkeypatch.setattr(torch.Tensor, name, counted)
    return count


def test_host_reads_on_the_cached_path(host_reads):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)

    def reads(fast):
        host_reads["n"] = 0
        predict(model, cache, X_test, fast)
        return host_reads["n"]

    stock = reads(None)
    assert stock > 0, "upstream branches on skip masks in every column block"
    # Without branchless evaluation every tile repeats those reads ...
    assert reads(managed_no_reuse()) == N_TILES * stock
    assert reads(FastConfig(query_tile_size=TILE, fixed_plan=True)) == N_TILES * stock
    # ... and with it the cached column, row and ICL stages read nothing back.
    assert reads(FastConfig(branchless_eval=True)) == 0
    assert reads(FastConfig.preset("tiled_fixed", TILE)) == 0


def test_host_reads_under_captured_and_overlapped_schedules(fake_cuda, host_reads):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    for preset in ("overlap", "graph_serial", "graph_overlap"):
        predict(model, cache, X_test, FastConfig.preset(preset, TILE))  # capture / warm-up
        host_reads["n"] = 0
        predict(model, cache, X_test, FastConfig.preset(preset, TILE))
        assert host_reads["n"] == 0, preset


# ---------------------------------------------------------------------------
# Live intermediates
# ---------------------------------------------------------------------------
def _track_columns(monkeypatch):
    alive, peak = [], dict(n=0)
    real = stage_pipeline._columns

    def tracked(*args, **kwargs):
        peak["n"] = max(peak["n"], sum(ref() is not None for ref in alive))
        out = real(*args, **kwargs)
        alive.append(weakref.ref(out))
        return out

    monkeypatch.setattr(stage_pipeline, "_columns", tracked)
    return alive, peak


@pytest.mark.parametrize("preset", ["tiled", "tiled_fixed"])
def test_serial_tiles_keep_one_cell_tensor(monkeypatch, preset):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    alive, peak = _track_columns(monkeypatch)
    predict(model, cache, X_test, FastConfig.preset(preset, TILE))
    assert len(alive) == N_TILES
    assert peak["n"] == 0, "the previous tile's cell tensor is released before the next one is computed"
    assert all(ref() is None for ref in alive)


def test_overlap_keeps_at_most_overlap_depth_cell_tensors(fake_cuda, monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    alive, peak = _track_columns(monkeypatch)
    predict(model, cache, X_test, FastConfig.preset("overlap", TILE))
    assert len(alive) == N_TILES and peak["n"] <= FastConfig().overlap_depth
    assert all(ref() is None for ref in alive)


def test_tile_outputs_are_written_into_one_buffer(monkeypatch):
    """Row vectors of finished tiles are copied into the output and released."""
    model = make_model()
    X_train, y_train, X_test = make_data(queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    alive, peak, real = [], dict(n=0), stage_pipeline._rows

    def tracked(*args, **kwargs):
        peak["n"] = max(peak["n"], sum(ref() is not None for ref in alive))
        out = real(*args, **kwargs)
        alive.append(weakref.ref(out))
        return out

    monkeypatch.setattr(stage_pipeline, "_rows", tracked)
    cfg = config(FastConfig.preset("tiled_fixed", TILE))
    out = stage_pipeline.query_rows(model, X_test, cache, cfg)
    assert out.shape[:2] == (1, QUERIES) and peak["n"] == 0
    # Same bytes as concatenating the per-tile results.
    parts = [
        real(model, stage_pipeline._columns(model, X_test[:, a:b], cache, cfg.stage_config("COL_CONFIG", True)),
             cfg.stage_config("ROW_CONFIG", True))
        for a, b in stage_pipeline._tile_bounds(QUERIES, TILE)
    ]
    assert torch.equal(out, torch.cat(parts, dim=1))


# ---------------------------------------------------------------------------
# Reuse across calls
# ---------------------------------------------------------------------------
def test_graph_plans_survive_the_cache_slices_the_estimators_make(fake_cuda):
    """``TabICLClassifier`` re-slices its cache on every ``predict``; slices are views
    with the same addresses, so the captured plan must be found again."""
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2, queries=QUERIES)
    cache = fit_cache(model, X_train, y_train)
    fast = FastConfig.preset("graph_overlap", TILE)
    first = predict(model, cache.slice_batch(0, 2), X_test, fast)
    captures = fake_cuda.captures
    assert captures == 4  # two slots x (column, row)
    for _ in range(3):
        assert torch.equal(predict(model, cache.slice_batch(0, 2), X_test, fast), first)
    assert fake_cuda.captures == captures
    assert stage_pipeline.stage_stats(model)["plans"] == 1
    # A different slice of the ensemble is a different plan, not a silent reuse.
    predict(model, cache.slice_batch(1, 2), X_test[1:], fast)
    assert stage_pipeline.stage_stats(model)["plans"] == 2


# ---------------------------------------------------------------------------
# Automatic tile size
# ---------------------------------------------------------------------------
def test_tile_estimate_uses_the_upstream_estimator():
    model = make_model()
    batch, features, tile = 2, 7, 64
    length = features + model.row_interactor.num_cls
    cell = batch * tile * length * model.row_interactor.embed_dim * 4 / 1024**2
    column = MemoryEstimator.estimate_peak_mem(batch * length, tile, "tf_col", include_inputs=False)
    rows = MemoryEstimator.estimate_peak_mem(batch * tile, length, "tf_row", include_inputs=False)
    assert stage_pipeline.estimate_tile_mb(model, batch, features, tile) == pytest.approx(cell + max(column, rows))
    sizes = [stage_pipeline.estimate_tile_mb(model, batch, features, t) for t in (32, 64, 128, 256)]
    assert sizes == sorted(sizes)


def _auto_backend(monkeypatch, free):
    backend = FakeBackend()
    backend.is_cuda = staticmethod(lambda device: False)

    def free_memory(device, model):
        free["calls"] = free.get("calls", 0) + 1
        return float(free["mb"])

    backend.free_memory_mb = staticmethod(free_memory)
    monkeypatch.setattr(stage_pipeline, "_backend", backend)


@pytest.mark.parametrize("free_mb", [100, 400, 500, 700, 2_000, 8_000, 10**9])
def test_auto_tile_is_the_largest_power_of_two_that_fits(monkeypatch, free_mb):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=40_000, features=7)
    cache = fit_cache(model, X_train, y_train)
    _auto_backend(monkeypatch, dict(mb=free_mb))
    cfg = config(FastConfig(query_tile_size="auto", auto_tile_fraction=0.5))
    tile = stage_pipeline.resolve_tile_size(model, X_test, cache, cfg)
    budget = free_mb * 0.5
    fits = [t for t in stage_pipeline._AUTO_TILES if stage_pipeline.estimate_tile_mb(model, 1, 7, t) <= budget]
    if not fits:
        assert tile == 32  # the floor; the managers split or fall back if even this is too much
    elif fits[-1] >= 40_000:
        assert tile == 40_000  # everything fits: a single tile
    else:
        assert tile == fits[-1] and stage_pipeline.estimate_tile_mb(model, 1, 7, 2 * tile) > budget


def test_auto_tile_grows_with_free_memory_and_shrinks_with_width(monkeypatch):
    model = make_model()
    tiles = []
    for free_mb, features in ((500, 7), (2_000, 7), (8_000, 7), (8_000, 70)):
        X_train, y_train, X_test = make_data(queries=10**6 // 50, features=features)
        cache = fit_cache(model, X_train, y_train)
        _auto_backend(monkeypatch, dict(mb=free_mb))
        tiles.append(stage_pipeline.resolve_tile_size(model, X_test, cache, config(FastConfig(query_tile_size="auto"))))
    assert tiles[0] < tiles[1] < tiles[2] and tiles[3] < tiles[2]


def test_auto_tile_is_chosen_once_per_cache_and_shape(monkeypatch):
    model = make_model()
    X_train, y_train, X_test = make_data(queries=3_000)
    cache = fit_cache(model, X_train, y_train)
    free = dict(mb=450.0)
    _auto_backend(monkeypatch, free)
    fast = FastConfig.preset("tiled_fixed", "auto")
    cfg = config(fast)
    tile = stage_pipeline.resolve_tile_size(model, X_test, cache, cfg)
    assert 32 < tile < 3_000
    free["mb"] = 50.0  # memory pressure later must not move the tile (plans stay valid)
    assert stage_pipeline.resolve_tile_size(model, X_test, cache, cfg) == tile
    assert stage_pipeline.resolve_tile_size(model, X_test[:, :100], cache, cfg) == 100
    assert free["calls"] == 1
    out = predict(model, cache, X_test, fast)
    reference = predict(model, cache, X_test, FastConfig.preset("tiled_fixed", tile))
    assert torch.equal(out, reference)
    stats = stage_pipeline.stage_stats(model)
    assert stats["last_tile"] == tile and stats["last_auto_tile"]["tile"] == tile
    stage_pipeline.clear_stage_plans(model)
    assert stage_pipeline.resolve_tile_size(model, X_test, cache, cfg) == 32 and free["calls"] == 2


def test_auto_tile_configuration():
    assert FastConfig.preset("graph_overlap", "auto").query_tile_size == "auto"
    assert FastConfig.coerce({"preset": "tiled", "query_tile_size": "auto"}).reuse_tile_plan
    for bad in (dict(query_tile_size="big"), dict(query_tile_size="auto", auto_tile_fraction=0.0),
                dict(query_tile_size="auto", auto_tile_fraction=1.5), dict(reuse_tile_plan=True),
                dict(query_tile_size=8, fixed_plan=True, reuse_tile_plan=True)):
        with pytest.raises(ValueError):
            FastConfig(**bad)
