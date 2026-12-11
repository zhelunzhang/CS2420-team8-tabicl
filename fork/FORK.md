# tabicl-fast

A fork of [TabICL](https://github.com/soda-inria/tabicl) for the CS2420
efficient-tabular-transformers project. It adds opt-in execution options for
cached prediction that leave the model's mathematics unchanged, and a GPU
benchmark that compares them with stock TabICL.

- Base: upstream `main` at `f8bfc76` (26 November 2026, after v2.2.0).
- With every option off, the fork runs the upstream code path. Checked bitwise
  against the base commit on CPU for classification and regression, joint,
  `kv` and `repr` cache modes.
- **Status: implemented and tested on CPU; not yet run on a GPU.** See
  "What has and has not been verified" below.
- Second revision (29 November 2026): automatic tile size, plan reuse for
  managed tiles, an executable audit of the optimisation claims, and an opt-in
  **approximate** row stage (tied row attention) kept apart from the exact
  options. See "What changed on 29 November 2026".

## Use

```python
from tabicl import TabICLClassifier

clf = TabICLClassifier(
    kv_cache=True,                                  # the stage options act on cached prediction
    inference_config={"FAST_CONFIG": {"preset": "graph_overlap", "query_tile_size": 128}},
)
clf.fit(X_train, y_train)
proba = clf.predict_proba(X_test)
```

`FAST_CONFIG` accepts a preset name, a dict of options (optionally with
`preset`), or a `tabicl.FastConfig`. Presets, each adding to the one before:

| Preset | Adds |
|---|---|
| `off` | upstream behaviour |
| `allocator` | allocator-cache reuse |
| `tiled` | column-to-row stage tiles, memory-managed; the first tile's memory plan is reused |
| `tiled_fixed` | tiles as one forward each, branchless evaluation, cached `log n` |
| `overlap` | two CUDA streams (eager) |
| `graph_serial` | tiles captured as CUDA graphs |
| `graph_overlap` | captured tiles with column/row overlap |

`query_tile_size` takes a number of query rows or `"auto"`. Start with
`{"preset": "tiled_fixed", "query_tile_size": "auto"}`: one tile per prediction
when everything fits, tiles only when memory requires them.

## Options

| Option | What it changes | Evidence so far (project repository, `main`) |
|---|---|---|
| `retain_allocator_cache` | Memory queries stop calling `empty_cache`; reusable reserved memory counts as available; the integrated-GPU allocator cap no longer ratchets. Applies to `fit` and `predict`. | 16.5% lower prediction latency on Apple M3/MPS over three tasks and two sessions, bitwise-identical predictions (`tabicl_memory_accounting_20261123`). Not measured on CUDA. |
| `branchless_eval`, `cache_logn` | Skip-value masks applied by `torch.where` instead of `if mask.any()`; `log n` scalars reused. Removes a device-to-host read per layer call; required for graph capture. | 11.2% lower geometric-mean latency on MPS over twelve conditions (`attention_followup_20261123`). Not measured on CUDA in isolation. |
| `query_tile_size` | Cached prediction runs column embedding and row interaction per tile of query rows and keeps only compact row representations; ICL runs once. | Column-output payload 64x smaller than full materialisation (component accounting, not total GPU peak). Avoided a 2.03 GiB host buffer at 16,384 x 256. Serial stage tiling is prior art (TabICL issue 178, TabPFN-3). |
| `query_tile_size="auto"`, `auto_tile_fraction` | Largest power-of-two tile whose estimate (upstream's `MemoryEstimator` for both stages plus the tile's cell tensor) fits in half of the free device memory; chosen once per fitted cache and query shape. | New on 29 Nov 2026. Motivated by a collaborator's A100 report that tile size matters far more than overlap. Not measured here. |
| `reuse_tile_plan` | Managed tiles: the managers plan the first tile; if both stages ran it as one batch on the device, later tiles skip the device-memory query. Out-of-memory returns to per-tile planning. | Audit: device queries per prediction fall from `2T+1` to 3 for `T` tiles. Time saved not measured. |
| `fixed_plan` | Each tile's stages run as one forward with no device-memory query. Falls back to managed tiles on out-of-memory. | Audit: one device query per prediction (ICL). Precondition for the two rows below. |
| `stage_overlap` | `column(tile i+1)` on a producer CUDA stream while `row(tile i)` runs on a consumer stream. | Eager version: zero kernel overlap recorded on a T4. Kept as a control. |
| `cuda_graphs` (+ `stage_overlap`) | Column and row stage of a tile captured as CUDA graphs and replayed. | 2.8-6.0% lower latency than the same tiles run serially on five dataset families, 11.4-11.8% on HTRU2 (endpoint chosen after discovery), bitwise-equal logits, on a T4 in FP32. **Still 8.5-9.2% slower than captured full-query inference on HTRU2 and within 1% on the five families.** |
| `strict_offload` | Raise `HostFallbackError` instead of silently storing a GPU-requested output on the host; allocation info reports the real placement. | Upstream returned a 2.03 GiB CPU buffer while reporting GPU mode in the project's placement audit. |

## What the audit counted (CPU, host side)

`tests/test_fast_claims.py` turns the statements above into counts, and
`benchmarks/host_audit.py` reports them for any device. On the default
architecture:

| Per prediction with `T` tiles | stock | `allocator` | managed tiles | `tiled` | `tiled_fixed` |
|---|---|---|---|---|---|
| device synchronisations for memory planning | 3 | 3 | 2T+1 | 3 | 1 |
| allocator-cache flushes | 3 | 0 | 0 | 0 | 0 |
| tensor values read back to the host | 7 | 7 | 7T | 7T | 0 |
| cell tensors alive at once | 1 (all queries) | 1 | 1 tile | 1 tile | 1 tile (2 with overlap) |

One tile dispatches about 360 tensor operations in the column and row stage
whatever its length or width (373 managed, 359 fixed-plan). That fixed cost per tile is
why small tiles are slow in eager execution and why the benchmark now sweeps
tile size; captured graphs replace those dispatches with one replay per stage.
These are counts, not timings.

## Approximate extension: tied row attention

Off by default, separate switch, separate gate. It changes predictions.

```python
clf = TabICLClassifier(kv_cache=True, inference_config={"TIED_ROWS": {"rule": "rho", "tied_fraction": 0.5}})
```

For a chosen subset of row-stage attention heads, every row uses one attention
map per (layer, head) estimated from 64 support rows when the cache is built,
instead of computing its own. Those heads skip their query and key projections,
the rotary rotation, the score matrix and the softmax; the tied product is one
matrix multiplication per (ensemble member, head) with the rows folded into the
right-hand side. The other heads run the model's own kernel.

| Rule | Heads tied | Status |
|---|---|---|
| `rho` (default) | the `tied_fraction` of heads whose attention is most shared across rows | With 0.5 this is `M1-median` of the project's `03_tiedrow` experiment: 6 of 6 tasks at three seeds within KL 0.02 on CPU; tying all heads failed there. |
| `sensitivity` | the heads whose tying moves the calibration rows' representations least | This fork's definition. A collaborator reports that a sensitivity-based selection passed 26 held-out runs on an A100 with about 1.7x on the row stage; their code is not in the repository, so this is not their rule. |
| `mask` | `head_mask[layer][head]` as given | Hook for an externally chosen selection. |

`apply_to="all"` (default) also builds the support side of the cache with tied
heads, as in `03_tiedrow`; `"query"` keeps the cache native. Not available
together with `cuda_graphs`.

What is known here: the mechanics are tested (with one calibration row the tied
map is that row's own attention and the output equals the native block to 2e-5;
maps follow cache slices, concatenation and pickling; nothing changes when the
switch is off). On CPU with one thread and 260 tokens per row, the row stage
took 0.79x (half of the heads tied) and 0.42x (all heads tied) of the native
time. What is not known here: accuracy with the released checkpoint and any GPU
timing. Both are what the benchmark's `approx` tier measures.

## What changed on 29 November 2026

- `query_tile_size="auto"` and `reuse_tile_plan` (above).
- Tile outputs are written into one preallocated buffer instead of being
  collected and concatenated (serial and eager-overlap paths).
- `TIED_ROWS` and `src/tabicl/_model/tied_rows.py`.
- Benchmark: tiles of 1,024 and 4,096 rows and `auto`; second pre-declared arm
  `fork_tiled_fixed_auto`; hypothesis H6; tier `approx`; `validate_results.py`,
  `host_audit.py`, a SLURM template. Recorded as Amendment 1 in
  `benchmarks/PROTOCOL.md`, before any run.

The honest summary of the existing evidence: each change is exact and some help
against a matched baseline, but nothing has yet beaten stock TabICL run well on
CUDA. Whether the combination does is what `benchmarks/` is for.

## What has and has not been verified

Verified here (CPU, PyTorch 2.15, random weights; no GPU and no checkpoint
download were available):

- 167 fork tests pass: `tests/test_fast_pipeline.py` (91: tiling, tail padding,
  assembly, plan reuse and eviction, fallbacks, pickling),
  `tests/test_fast_memory.py` (26: allocator accounting, strict placement),
  `tests/test_fast_claims.py` (26: the audit above, automatic tile size, plan
  reuse) and `tests/test_tied_rows.py` (24: the approximate row stage).
- Options off: bitwise identical to upstream `f8bfc76`.
- Upstream's own suite gives the same outcome on the fork and on the base
  commit: 125 pass, and the same 99 tests fail on both because they need the
  checkpoint download.
- The benchmark harness runs end to end on CPU (`--tier smoke`), including the
  approximate arms through the estimator, the validator and the analysis.

Not verified:

- **Any CUDA path.** The stream and graph schedulers are ported from the
  project's audited T4 implementation but restructured (plan cache keyed by
  cache tensors, tail tiles padded instead of captured at their exact length,
  one forward per tile instead of the manager's batch loop). On CPU they are
  exercised only through a synchronous stand-in for the CUDA primitives.
  `tests/test_fast_cuda.py` (87 tests, all skipped here) is the real check and
  must pass on a GPU first.
- Predictions with the released checkpoint, exact or approximate.
- Any speed or memory number for the fork on a GPU. The A100 numbers quoted in
  this file come from a collaborator's separate implementation.
- The automatic tile size on a real device (the estimator's coefficients are
  upstream's; whether half of free memory is the right budget is untested).

## Limits

- Larger tiles are faster and use more memory; small tiles are a memory tool.
  Prefer `"auto"` unless a specific tile size is being studied.
- The stage options act only on cached prediction (`kv_cache=True` or `"repr"`).
  Without a cache, only `retain_allocator_cache`, `branchless_eval` and
  `strict_offload` have an effect.
- One host thread per model during prediction.
- Captured graphs hold private memory pools, per fitted cache, ensemble batch
  and tile size (`max_graph_plans`, default 4). `stage_pipeline.clear_stage_plans(model)`
  releases them; call it after moving the model to another device.
- Under AMP, results depend on batch shape, so tiled execution is close to, not
  identical with, full-query execution. FP32 is the exact comparison.
- A feature column that equals the skip value (-100) for every row of one tile
  but not of the whole query is treated as skipped in that tile. This cannot
  happen with the estimators' preprocessing unless raw data is exactly -100
  after scaling.

## Tests and benchmark

```sh
pip install -e . pytest pandas matplotlib
pytest tests/test_fast_pipeline.py tests/test_fast_memory.py tests/test_fast_claims.py tests/test_tied_rows.py -q   # anywhere
pytest tests/test_fast_cuda.py -q                                  # on a GPU, first
python benchmarks/run.py --tier smoke --device cpu --random-weights --out /tmp/smoke
```

Running the benchmark on a GPU, step by step, with every expected output:
[docs/GPU_RUNBOOK.md](docs/GPU_RUNBOOK.md) (also as
[docs/handoff/tabicl-fast-gpu-run-guide.pdf](docs/handoff/tabicl-fast-gpu-run-guide.pdf)).
Design of the benchmark: [benchmarks/PROTOCOL.md](benchmarks/PROTOCOL.md).

The full proposal, implementation report and evaluation plan, with diagrams, is
[docs/handoff/tabicl-fast-proposal.pdf](docs/handoff/tabicl-fast-proposal.pdf); its sources are in
`docs/handoff/src/`.

## Files changed relative to upstream

| File | Change |
|---|---|
| `src/tabicl/_model/stage_pipeline.py` | new: tiling, automatic tile size, plan reuse, stream overlap, graph plans, runtime toggles |
| `src/tabicl/_model/tied_rows.py` | new: approximate row stage (calibration, head selection, tied block) |
| `src/tabicl/_model/inference_config.py` | `FastConfig`, `TiedRowConfig`, `InferenceConfig.FAST_CONFIG` and `.TIED_ROWS`, three `MgrConfig` keys |
| `src/tabicl/_model/inference.py` | allocator reuse, `HostFallbackError`, `single_batch`, `last_single_batch` |
| `src/tabicl/_model/kv_cache.py` | `TabICLCache.row_maps` carried through slice, move and concatenation |
| `src/tabicl/_model/layers.py`, `ssmax.py` | branchless evaluation, `log n` cache |
| `src/tabicl/_model/tabicl.py` | cached forward routes through the stage pipeline |
| `src/tabicl/_sklearn/base.py`, `__init__.py` | `FAST_CONFIG` and `TIED_ROWS` through the estimators; `FastConfig`, `TiedRowConfig` exports |
| `tests/test_fast_*.py`, `tests/test_tied_rows.py`, `benchmarks/`, `docs/` | new |

TabICL is BSD-3-Clause; see `LICENSE`. This fork keeps that licence.
