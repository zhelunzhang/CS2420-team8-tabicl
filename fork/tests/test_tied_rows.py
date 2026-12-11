"""tabicl-fast: opt-in approximate row stage (head-selective tied row attention).

Runs on CPU with randomly initialised weights. These tests check the mechanics:
the tied path computes ``M V`` for tied heads and the native kernel for the
others, calibration statistics are what they claim to be, the maps travel with
the cache, and nothing changes unless the option is on. Whether tying is
*accurate enough* depends on trained weights and is measured by the benchmark's
``approx`` tier on a GPU machine, not here.
"""

import copy
import pickle

import pytest
import torch

from tabicl import FastConfig, InferenceConfig, TiedRowConfig
from tabicl._model import tied_rows as tr
from tabicl._model.inference_config import MgrConfig
from tabicl._model.kv_cache import TabICLCache

from test_fast_pipeline import fit_cache, make_data, make_model, predict

CPU = torch.device("cpu")


def config(tied=None, fast=None):
    base = dict(device="cpu", use_amp=False, use_fa3=False)
    return InferenceConfig(
        COL_CONFIG=MgrConfig(**base),
        ROW_CONFIG=MgrConfig(**base),
        ICL_CONFIG=MgrConfig(**base),
        FAST_CONFIG=fast,
        TIED_ROWS=tied,
    )


ROW = config().ROW_CONFIG


def embeddings(batch=2, rows=6, length=11, width=32, seed=3):
    return torch.randn(batch, rows, length, width, generator=torch.Generator().manual_seed(seed))


@torch.no_grad()
def fit_tied(model, X_train, y_train, tied, cache_mode="kv"):
    model.forward_with_cache(X_train=X_train, y_train=y_train, cache_mode=cache_mode, inference_config=config(tied))
    return model._cache


@torch.no_grad()
def predict_tied(model, cache, X_test, tied, fast=None):
    return model.forward_with_cache(X_test=X_test, cache=cache, inference_config=config(tied, fast))


MASKS = {
    "all": [[True] * 4, [True] * 4],
    "mixed": [[True, False, True, False], [False, False, True, True]],
    "first_block": [[True] * 4, [False] * 4],
    "last_block": [[False] * 4, [True, True, False, False]],
}


# ---------------------------------------------------------------------------
# The tied computation
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("name", MASKS)
def test_a_single_rows_own_map_reproduces_native_attention(name):
    """With one row, the mean map is that row's attention, so tying must change nothing.

    This pins the whole tied path (projection slices, RoPE on native heads, the
    folded matrix product, head order, permuted output projection) to the native block.
    """
    row = make_model().row_interactor
    emb = embeddings(rows=1)
    maps = tr.calibrate(row, emb, 1, TiedRowConfig(enabled=True, rule="mask", head_mask=MASKS[name]), CPU)
    native = row(emb.clone(), mgr_config=ROW)
    tied = tr.tied_rows(row, emb.clone(), maps, ROW)
    assert maps.groups[0].mask.tolist() == MASKS[name]
    torch.testing.assert_close(tied, native, atol=2e-5, rtol=0)


def test_identical_rows_are_fully_tied():
    row = make_model().row_interactor
    emb = embeddings(rows=1).expand(-1, 5, -1, -1).contiguous()
    maps = tr.calibrate(row, emb, 5, TiedRowConfig(enabled=True, tied_fraction=1.0), CPU)
    torch.testing.assert_close(maps.groups[0].rho, torch.ones(2, 4), atol=1e-4, rtol=0)
    torch.testing.assert_close(tr.tied_rows(row, emb.clone(), maps, ROW), row(emb.clone(), mgr_config=ROW), atol=2e-5, rtol=0)


def test_maps_are_row_stochastic_and_rho_is_a_fraction():
    row = make_model().row_interactor
    emb = embeddings(rows=24)
    maps = tr.calibrate(row, emb, 24, TiedRowConfig(enabled=True, tied_fraction=1.0, calibration_rows=24), CPU)
    group = maps.groups[0]
    assert [tuple(m.shape) for m in group.maps] == [(2, 4, 11, 11), (2, 4, 2, 11)]  # last block: CLS queries
    for m in group.maps:
        torch.testing.assert_close(m.sum(-1), torch.ones(m.shape[:-1]), atol=1e-5, rtol=0)
    assert bool(((group.rho > 0) & (group.rho <= 1 + 1e-6)).all())
    assert bool((group.rho < 0.999).any()), "random rows should not look fully tied"


def test_tied_heads_differ_from_native_and_untied_heads_do_not_matter():
    row = make_model().row_interactor
    emb = embeddings(rows=12)
    native = row(emb.clone(), mgr_config=ROW)
    tied = tr.tied_rows(
        row, emb.clone(), tr.calibrate(row, emb, 12, TiedRowConfig(enabled=True, tied_fraction=1.0), CPU), ROW
    )
    assert float((tied - native).abs().max()) > 1e-3
    none = tr.calibrate(row, emb, 12, TiedRowConfig(enabled=True, tied_fraction=0.0), CPU)
    assert not bool(none.groups[0].mask.any()) and none.groups[0].maps == [None, None]
    assert torch.equal(tr.tied_rows(row, emb.clone(), none, ROW), native)


def test_fully_tied_block_skips_the_attention_kernel(monkeypatch):
    row = make_model().row_interactor
    emb = embeddings(rows=4)
    maps = tr.calibrate(row, emb, 4, TiedRowConfig(enabled=True, rule="mask", head_mask=MASKS["first_block"]), CPU)
    calls = []
    real = tr.sdpa_with_flattened_batch
    monkeypatch.setattr(tr, "sdpa_with_flattened_batch", lambda *a, **k: calls.append(a[0].shape[-3]) or real(*a, **k))
    tr.tied_rows(row, emb.clone(), maps, ROW)
    assert calls == [], "block 0 is fully tied and block 1 is native (run by the model's own module)"

    maps = tr.calibrate(row, emb, 4, TiedRowConfig(enabled=True, rule="mask", head_mask=MASKS["mixed"]), CPU)
    tr.tied_rows(row, emb.clone(), maps, ROW)
    assert calls == [2, 2], "each block runs the kernel on its two native heads only"


# The same rows run in a different batch shape: allow a few float32 ulps of kernel rounding.
SPLIT_ATOL = 1e-5

def test_manager_batch_splits_keep_maps_aligned():
    """The manager may cut the batch; ``element`` keeps every row on its own element's map."""
    row = make_model().row_interactor
    emb = embeddings(batch=3, rows=5)
    emb[:, :, : row.num_cls] = row.cls_tokens
    maps = tr.calibrate(row, emb, 5, TiedRowConfig(enabled=True, tied_fraction=0.5), CPU)
    group = maps.groups[0]
    element = torch.arange(3).unsqueeze(1).expand(3, 5)
    whole = tr._aggregate_tied(row, group, emb, element)
    for lo, hi in ((0, 1), (1, 3), (2, 3)):
        part = tr._aggregate_tied(row, group, emb[lo:hi], element[lo:hi])
        torch.testing.assert_close(part, whole[lo:hi], atol=SPLIT_ATOL, rtol=0)
    rows_only = tr._aggregate_tied(row, group, emb[:, 1:4], element[:, 1:4])
    torch.testing.assert_close(rows_only, whole[:, 1:4], atol=SPLIT_ATOL, rtol=0)


# ---------------------------------------------------------------------------
# Head selection
# ---------------------------------------------------------------------------
def test_rho_rule_ties_the_most_shared_heads():
    rho = torch.tensor([[0.9, 0.2, 0.6, 0.4], [0.8, 0.1, 0.7, 0.3]])
    half = tr._select(TiedRowConfig(enabled=True), rho, None)
    assert half.tolist() == [[True, False, True, False], [True, False, True, False]]
    assert tr._select(TiedRowConfig(enabled=True, tied_fraction=0.25), rho, None).sum() == 2
    assert tr._select(TiedRowConfig(enabled=True, rho_threshold=0.65), rho, None).tolist() == [
        [True, False, False, False],
        [True, False, True, False],
    ]


def test_sensitivity_rule_ties_the_least_damaging_heads():
    rho = torch.zeros(2, 4)
    score = torch.tensor([[0.5, 0.01, 0.3, 0.02], [0.0, 0.9, 0.2, 0.4]])
    mask = tr._select(TiedRowConfig(enabled=True, rule="sensitivity"), rho, score)
    assert mask.tolist() == [[False, True, False, True], [True, False, True, False]]


def test_sensitivity_scores_are_measured_on_calibration_rows():
    row = make_model().row_interactor
    emb = embeddings(rows=10)
    maps = tr.calibrate(row, emb, 10, TiedRowConfig(enabled=True, rule="sensitivity", calibration_rows=10), CPU)
    group = maps.groups[0]
    assert group.score.shape == (2, 4) and bool((group.score > 0).all())
    assert int(group.mask.sum()) == 4
    assert float(group.score[group.mask].max()) <= float(group.score[~group.mask].min())
    # The score of a head is the relative change when only that head is tied.
    layer, head = 1, 2
    only = TiedRowConfig(enabled=True, rule="mask", head_mask=[[False] * 4, [False, False, True, False]])
    native = row(emb.clone(), mgr_config=ROW)
    tied = tr.tied_rows(row, emb.clone(), tr.calibrate(row, emb, 10, only, CPU), ROW)
    expected = float((tied - native).square().sum() / native.square().sum())
    assert float(group.score[layer, head]) == pytest.approx(expected, rel=1e-3)


def test_calibration_sample_is_seeded_and_does_not_modify_the_input():
    row = make_model().row_interactor
    emb = embeddings(rows=40)
    before = emb.clone()
    a = tr.calibrate(row, emb, 40, TiedRowConfig(enabled=True, calibration_rows=8, seed=1), CPU)
    b = tr.calibrate(row, emb, 40, TiedRowConfig(enabled=True, calibration_rows=8, seed=1), CPU)
    c = tr.calibrate(row, emb, 40, TiedRowConfig(enabled=True, calibration_rows=8, seed=2), CPU)
    assert torch.equal(emb, before)
    assert torch.equal(a.groups[0].rho, b.groups[0].rho)
    assert not torch.equal(a.groups[0].rho, c.groups[0].rho)
    # Only support rows are read: rows after train_size cannot influence the maps.
    emb[:, 20:] = 0
    d = tr.calibrate(row, emb, 20, TiedRowConfig(enabled=True, calibration_rows=8, seed=1), CPU)
    e = tr.calibrate(row, before, 20, TiedRowConfig(enabled=True, calibration_rows=8, seed=1), CPU)
    assert torch.equal(d.groups[0].rho, e.groups[0].rho)


# ---------------------------------------------------------------------------
# Through the model and the cache
# ---------------------------------------------------------------------------
def test_off_by_default_and_no_maps_are_stored():
    model = make_model()
    X_train, y_train, X_test = make_data()
    assert not InferenceConfig().TIED_ROWS.enabled
    cache = fit_cache(model, X_train, y_train)
    assert cache.row_maps is None


@pytest.mark.parametrize("apply_to", ["all", "query"])
@pytest.mark.parametrize("cache_mode", ["kv", "repr"])
def test_model_predictions_with_tied_rows(apply_to, cache_mode):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2)
    native_cache = fit_cache(model, X_train, y_train, cache_mode)
    native = predict(model, native_cache, X_test)
    tied_config = TiedRowConfig(enabled=True, apply_to=apply_to, calibration_rows=16)
    cache = fit_tied(model, X_train, y_train, tied_config, cache_mode)
    assert cache.row_maps is not None and cache.row_maps.batch_size == 2
    assert cache.row_maps.tied_fraction == 0.5
    out = predict_tied(model, cache, X_test, tied_config)
    assert out.shape == native.shape and bool(torch.isfinite(out).all())
    assert float((out - native).abs().max()) > 1e-4, "random weights: tying must be visible"
    # The support side is native exactly when apply_to == "query".
    support_is_native = all(
        torch.equal(cache.icl_cache.kv[i].key, native_cache.icl_cache.kv[i].key) for i in native_cache.icl_cache.kv
    ) if cache_mode == "kv" else torch.equal(cache.row_repr, native_cache.row_repr)
    assert support_is_native == (apply_to == "query")


def test_zero_tied_fraction_is_the_native_model():
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2)
    native = predict(model, fit_cache(model, X_train, y_train), X_test)
    tied_config = TiedRowConfig(enabled=True, tied_fraction=0.0)
    cache = fit_tied(model, X_train, y_train, tied_config)
    assert torch.equal(predict_tied(model, cache, X_test, tied_config), native)


@pytest.mark.parametrize("preset", ["tiled", "tiled_fixed"])
def test_tiles_do_not_change_tied_predictions(preset):
    model = make_model()
    X_train, y_train, X_test = make_data(batch=2)
    tied_config = TiedRowConfig(enabled=True, calibration_rows=16)
    cache = fit_tied(model, X_train, y_train, tied_config)
    full = predict_tied(model, cache, X_test, tied_config)
    tiled = predict_tied(model, cache, X_test, tied_config, FastConfig.preset(preset, 8))
    torch.testing.assert_close(tiled, full, atol=1e-5, rtol=0)


def test_maps_follow_cache_slices_concatenation_moves_and_pickling():
    model = make_model()
    X_train, y_train, X_test = make_data(batch=3)
    tied_config = TiedRowConfig(enabled=True, calibration_rows=16)
    cache = fit_tied(model, X_train, y_train, tied_config)
    full = predict_tied(model, cache, X_test, tied_config)

    part = cache.slice_batch(1, 3)
    assert part.row_maps.batch_size == 2
    torch.testing.assert_close(predict_tied(model, part, X_test[1:3], tied_config), full[1:3], atol=SPLIT_ATOL, rtol=0)

    # Two calibration batches -> two groups with their own masks; concatenation keeps both.
    first = fit_tied(model, X_train[:1], y_train[:1], tied_config)
    rest = fit_tied(model, X_train[1:], y_train[1:], tied_config)
    joined = TabICLCache.concat([first, rest])
    assert [g.size for g in joined.row_maps.groups] == [1, 2]
    out = predict_tied(model, joined, X_test, tied_config)
    torch.testing.assert_close(out[:1], predict_tied(model, first, X_test[:1], tied_config), atol=SPLIT_ATOL, rtol=0)
    torch.testing.assert_close(out[1:], predict_tied(model, rest, X_test[1:], tied_config), atol=SPLIT_ATOL, rtol=0)
    middle = joined.slice_batch(0, 2)  # cuts through the second group
    assert [g.size for g in middle.row_maps.groups] == [1, 1]
    torch.testing.assert_close(predict_tied(model, middle, X_test[:2], tied_config), out[:2], atol=SPLIT_ATOL, rtol=0)

    moved = pickle.loads(pickle.dumps(cache.to("cpu")))
    assert torch.equal(predict_tied(model, moved, X_test, tied_config), full)
    assert copy.deepcopy(cache).row_maps.summary()["tied_fraction"] == 0.5

    with pytest.raises(ValueError, match="with and without"):
        TabICLCache.concat([first, fit_cache(model, X_train[1:], y_train[1:])])


def test_misuse_is_rejected():
    model = make_model()
    X_train, y_train, X_test = make_data()
    native_cache = fit_cache(model, X_train, y_train)
    with pytest.raises(ValueError, match="holds no tied-row maps"):
        predict_tied(model, native_cache, X_test, TiedRowConfig(enabled=True))
    with pytest.raises(ValueError, match="not supported together"):
        config(TiedRowConfig(enabled=True), FastConfig.preset("graph_overlap", 8))
    with pytest.raises(ValueError, match="head_mask must have shape"):
        fit_tied(model, X_train, y_train, TiedRowConfig(enabled=True, rule="mask", head_mask=[[True] * 4]))
    for bad in (dict(rule="magic"), dict(apply_to="some"), dict(tied_fraction=1.5), dict(rule="mask"),
                dict(rule="sensitivity", rho_threshold=0.5), dict(calibration_rows=0)):
        with pytest.raises(ValueError):
            TiedRowConfig(enabled=True, **bad)
    model.train()
    with pytest.raises(RuntimeError, match="inference feature"):
        tr.calibrate(model.row_interactor, embeddings(), 6, TiedRowConfig(enabled=True), CPU)


def test_config_coercion():
    assert not TiedRowConfig.coerce(None).enabled and not TiedRowConfig.coerce(False).enabled
    assert TiedRowConfig.coerce(True).enabled
    assert TiedRowConfig.coerce("sensitivity") == TiedRowConfig(enabled=True, rule="sensitivity")
    assert TiedRowConfig.coerce({"tied_fraction": 0.25}) == TiedRowConfig(enabled=True, tied_fraction=0.25)
    with pytest.raises(KeyError):
        TiedRowConfig.coerce({"fraction": 0.25})
    cfg = InferenceConfig()
    cfg.update_from_dict({"TIED_ROWS": {"rule": "rho", "apply_to": "query"}})
    assert cfg.TIED_ROWS.enabled and cfg.TIED_ROWS.apply_to == "query"
    with pytest.raises(ValueError, match="not supported together"):
        cfg.update_from_dict({"FAST_CONFIG": "graph_serial"})
