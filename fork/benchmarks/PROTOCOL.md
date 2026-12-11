# Benchmark protocol (fixed before any GPU run)

Written 28 November 2026, before the suite in `suite.py` was run on any GPU.
Amended once, on 29 November 2026, still before any run (see the end).
Do not edit a tier, a gate or the primary arm after looking at results from it.
If something has to change, add a new tier or a dated amendment at the bottom
and keep the old results.

## Question

Does the fork make TabICL prediction faster or lighter than **stock TabICL run
the best way stock TabICL can be run**, with unchanged predictions?

The earlier project study answered a narrower question (overlap versus the same
tiles run serially) and found the pipeline still slower than plain full-query
inference. This protocol is built so that result cannot be mistaken for a win.

## Arms

All arms use the same checkpoint, data, preprocessing, ensemble and precision.

| Arm | What runs |
|---|---|
| `stock_nocache` | Upstream default: `TabICLClassifier(kv_cache=False)`; every prediction reprocesses the support set. |
| `stock_kv` | Upstream with `kv_cache=True`; full-query cached prediction. Parity reference. |
| `fork_allocator` | `stock_kv` plus allocator-cache reuse. |
| `fork_branchless` | plus branchless evaluation and cached `log n` scalars, no tiling. |
| `fork_tiled_T` | plus column-to-row stage tiles of `T` query rows, memory-managed (plan of the first tile reused; Amendment 1). |
| `fork_tiled_fixed_T` | tiles run as one forward each (no device-memory queries). |
| `fork_overlap_T` | two CUDA streams, eager. |
| `fork_graph_serial_T` | tiles captured as CUDA graphs, replayed serially. |
| `fork_graph_overlap_T` | captured tiles, column(i+1) overlapped with row(i). |
| `approx_tied_*` | **approximate**: head-selective tied row attention; `approx` tier only, own gate (Amendment 1). |

All `fork_*` arms and `stock_kv` share one fitted estimator and one cache within
a process; only `FastConfig` changes between calls.

## Measurement

- **Latency**: wall time of one warm `predict_proba(X_query)` including
  preprocessing, all ensemble views and the copy back to the host, with
  `torch.cuda.synchronize()` before and after. Fit, cache construction, model
  load and graph capture are excluded and reported separately.
- Each (workload, session) is a fresh process. Per arm: one parity call, the
  tier's warm-ups, then the tier's rounds. In every round all arms run once in
  a freshly shuffled order (seeded by session).
- **Ratio** of an arm to a baseline is computed per round (same round, back to
  back), then the median over rounds; 95% bootstrap interval over rounds.
  Across workloads: geometric mean, 95% bootstrap interval over workloads.
- **Fastest stock** = whichever of `stock_kv` and `stock_nocache` has the lower
  median latency on that workload and session. This is the headline baseline.
- **Matched serial** = same tiles and operations without overlap. Reported as a
  mechanism check, never as the headline.
- **Memory**: one arm per fresh process. Peak `torch.cuda.max_memory_allocated`
  during one warm prediction minus what the fitted estimator already holds,
  peak reserved, peak host RSS, and every stage output the inference manager
  placed on the host or disk. Memory peaks from timing processes are process
  totals (all arms resident) and are not reported as an arm's requirement.
- **Parity**: each arm's probabilities against `stock_kv` on the same cache.
  FP32: max |dp| <= 1e-3 and >= 99.9% equal predicted classes. Default precision
  (AMP): max |dp| <= 2e-2 and >= 99%. An arm that fails on any workload of a
  tier is reported as failed for that tier and cannot be the selected arm.
- A graph arm whose graphs were re-captured during timed rounds is flagged.

## Data

`suite.py` lists the datasets. Roles were assigned before any run:

- **discovery**: electricity, adult, bank-marketing, higgs, MiniBooNE,
  covertype, nomao. Includes every dataset the project had used before.
- **confirmation**: jungle_chess, shuttle, magic-telescope, numerai28.6,
  connect-4, jannis, APSFailure, volkert. Not used in any earlier run.
- **synthetic**: `make_classification`, for the regime map and the memory-pressure
  tier only.

Support and query rows are disjoint random samples (seed 0); queries that
duplicate a support row exactly are dropped. Datasets with more than 10 classes
are excluded because KV caching does not support them.

## Tiers

| Tier | Purpose | May it change the configuration? |
|---|---|---|
| `smoke` | harness check, any device, random weights | not a result |
| `quick` | first look at three discovery datasets | no; subset of discovery |
| `discovery` | choose the fork configuration (single view) | yes, this tier only |
| `confirmation` | the result (single view, held-out datasets) | no |
| `ensemble` | default 8-view estimator on all datasets, query-heavy shape | no; uses the arm chosen on discovery |
| `regime` | width x query-count map on synthetic tables | diagnostic |
| `pressure` | capped-memory behaviour on large wide tables | diagnostic |
| `approx` | tied row attention on six wide tables (Amendment 1) | no; one pre-declared rule |

## Declared in advance

- **Primary arm**: `fork_graph_overlap_128`.
- **Selected arm**: the `fork_*` arm with the lowest geometric-mean ratio to the
  fastest stock arm over all discovery workloads, among arms that ran and
  passed parity on every discovery workload. `analyze.py` computes it.
- **Target** (same as the earlier project target): on the confirmation tier,
  geometric-mean latency at least 10% below the fastest stock arm, with the 95%
  interval entirely below zero, no confirmation workload more than 5% slower,
  and parity passed everywhere. Evaluated separately for each precision, for
  the primary arm and for the selected arm. The `ensemble` tier is judged by
  the same numbers on its confirmation-role datasets.
- Everything else (other arms, per-dataset best arm, regime and pressure
  tiers) is exploratory and must be labelled so.

## What a result means

- Target met for the primary or selected arm on confirmation: a replicated
  end-to-end speed-up over stock TabICL on held-out datasets, on the tested GPU.
- Target missed but matched-serial gain present: the overlap works as a
  mechanism but does not beat running stock TabICL well. That reproduces the
  earlier finding at larger scale and is a publishable negative result.
- Memory or placement advantage without a latency advantage: a capacity result
  (what fits on the GPU), attributable to tiling, which is prior art.

Report all of it, including failed arms and failed jobs.

## Amendments

### Amendment 1 — 29 November 2026, before any run of this suite on a GPU

**Why.** On 29 November 2026 a collaborator reported A100 measurements made
with a separate implementation (eager execution, two Python threads, not this
fork and not CUDA graphs): two tiles at once sped up small tiles by 15-27%;
simply increasing the tile size sped up the serial method much more; near the
fastest serial configuration two-stream execution gave little or nothing. The
same report said that tied row attention with sensitivity-selected heads passed
26 held-out validation runs with about 1.7x on the row stage and 1.4x on
end-to-end query time on wide tables, and about 1.13x on full inference on
`christine` once calibration is counted. Those numbers are reported, not
reproduced here, and no file under `results/` existed when this was written.

The first version of this suite swept tiles of 64, 128 and 256 rows only, so it
could not have seen the regime the report describes, and it had no way to
evaluate an approximate method. The audit in `tests/test_fast_claims.py` and
`benchmarks/host_audit.py` also explains the report's first finding: one tile
dispatches about 360 tensor operations whatever its size, so with small tiles
the host, not the GPU, sets the pace.

**What changes.**

1. *Tile sweep.* Tiers `quick`, `discovery`, `confirmation`, `ensemble` and
   `regime` now use tiles of 64, 128, 256, 1,024, 4,096 rows and `auto`
   (`pressure`: 128, 1,024, `auto`). Tiles above 256 and `auto` run the
   families `tiled_fixed`, `overlap`, `graph_serial` and `graph_overlap`;
   `auto` also runs the managed family (`fork_tiled_auto`). A tile longer than
   the query set is one tile holding every query. Each arm's record states the
   tile it actually used (`tile_rows`).
2. *`auto` tile size* (`FastConfig(query_tile_size="auto")`): the largest
   power-of-two tile whose estimated peak (upstream's `MemoryEstimator` for the
   column and row stage plus the tile's cell tensor) fits in half of the free
   device memory, chosen once per fitted cache and query shape.
3. *Managed tiles reuse the first tile's memory plan* (`reuse_tile_plan`, part
   of the `tiled` preset). `fork_tiled_T` therefore makes three device-memory
   queries per prediction instead of two per tile plus one.
4. *The primary arm is unchanged*: `fork_graph_overlap_128`. Given the report
   it is now expected to miss the target; it stays so that the original claim
   is tested as written.
5. *Second pre-declared exact arm*: `fork_tiled_fixed_auto`, evaluated against
   the same target and reported next to the primary arm. The arm selected on
   discovery is still chosen by `analyze.py` among all exact `fork_*` arms.
6. *Hypothesis H6 (tile-size crossover).* For `fork_overlap_T` and
   `fork_graph_overlap_T`, the latency change against matched serial tiles is
   closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of
   zero at 4,096 rows. `analyze.py` prints the verdict per tier. This is the
   fork's replication, with CUDA graphs and one host thread, of the report's
   two-stream finding.
7. *New tier `approx`* for the opt-in approximate row stage (`TIED_ROWS`,
   head-selective tied row attention), on six wide tables (MiniBooNE, nomao,
   jannis, APSFailure, volkert, christine), single view in FP32 and default
   precision, plus the 8-view ensemble on christine. Arms: `approx_tied_rho`
   (pre-declared; the `M1-median` rule validated on CPU in `03_tiedrow`),
   `approx_tied_rho_query`, `approx_tied_sensitivity` (this fork's own
   sensitivity rule; the collaborator's selection code was not in the
   repository) and `approx_tied_rho_fixed_auto`.
   - Gate, unchanged from the `03_tiedrow` protocol of 22 November 2026: per
     workload KL(stock_kv || arm) <= 0.02 nats, class agreement >= 0.98,
     accuracy loss <= 0.01; an arm passes when at least 5 of 6 workloads pass,
     its mean KL is <= 0.02 and no workload has agreement below 0.90.
   - Cost: one warm prediction against `stock_kv`; the warm cache build
     (calibration included) against the warm `stock_kv` cache build, each timed
     three times interleaved; and one build plus one prediction.
   - Approximate arms never enter the exact verdicts, the parity table or the
     choice of an arm on discovery. `nomao`, `MiniBooNE` (discovery), `jannis`,
     `APSFailure`, `volkert` (confirmation) and `christine` (new) are used here
     with one fixed rule, so no dataset role is used for tuning.
8. *Target for the approximate arm* (pre-declared): `approx_tied_rho` passes
   its gate in both precisions and its warm prediction is at least 10% faster
   than `stock_kv` in geometric mean with the 95% interval below zero.
   Everything else in the tier is exploratory.

**What does not change.** Datasets and roles of the exact tiers, shapes,
sessions, rounds, the latency definition, baselines, the parity gates and the
10% target.

**Cost.** Timing processes now run 32 arms instead of 19 in the swept tiers, so
each takes roughly 1.7 times as long as before; this has not been measured.
