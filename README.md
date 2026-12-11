# Tiling TabICL for Large Tables: experiments (CS 2420, Team 8)

Code, job scripts and raw results for the report.

| Directory | What it is | Hardware |
|---|---|---|
| `baseline/` | Our first, independent implementation of query tiling, used to reproduce the team's early numbers before the fork existed | A100 MIG slice (3g.20gb) |
| `fork/` | `tabicl-fast`: TabICL with tiling, graph replay, two-tile overlap and shared attention maps, plus the benchmark harness | |
| `benchmark/` | Job scripts and results of the pre-registered benchmark, tiers `quick`, `discovery`, `confirmation`, `approx` | whole A100 80GB and whole H200 |
| `prototype_fallback/` | Calibrated exact-fallback cascade: a separate prototype on the released `tabicl` package, not part of the pre-registered benchmark | one CPU thread, no GPU |

All numbers in the report come from `benchmark/`, except those of the calibrated-fallback prototype paragraph, which come from `prototype_fallback/`. The scripts assume a Slurm cluster; partition and GPU names are those of Harvard FASRC.

## 1. Baseline reproduction (`baseline/`)

`src/tiling.py` implements tiling on top of the released `tabicl` package (2.2.0) without modifying it: serial tiles, a two-thread two-stream pipeline, and shared row-attention maps with stability- and sensitivity-based head selection. `src/bench.py` times these against untiled TabICL on one table.

Setup: a virtualenv with `tabicl==2.2.0`, `torch`, `psutil`; the TabICLv2 checkpoint in the Hugging Face cache; and each real dataset as `data/<name>.npz` with arrays `X` (float32, rows x features) and `y` (int labels). The `.npz` files are not included. Synthetic tables (`--data synth`) need no data.

```bash
cd baseline
sbatch -p gpu_test jobs/repro.sbatch a100mig        # tiled vs untiled, 13 runs
sbatch -p gpu_test jobs/tile_sweep.sbatch a100mig   # tile size x table width
sbatch -p gpu_test jobs/shared.sbatch a100mig       # shared attention maps
sbatch -p gpu_test jobs/adaptive.sbatch a100mig wide    # head selection with an error budget (also: narrow)
python src/summarize.py results/a100mig             # markdown tables from the JSON files
```

Output: one JSON per run in `results/<tag>*/`, with median latency per scheme and stage, peak GPU and host memory, and the maximum logit difference and prediction agreement against untiled inference. The `results/*_summary.md` files are the tables made from them.

What it showed (128-row tiles, 2,048 support and 8,192 query rows): tiling matches untiled logits to about 1e-4 in FP32 and cuts peak GPU memory (for example 2,972 to 180 MiB at 54 features), but is 28% to 107% slower than untiled on tables with up to 54 features; two streams recover 16% to 28% of that on narrow tables and 1% to 6% on wide ones. This is the observation the benchmark below then tests on whole GPUs.

## 2. Benchmark on whole GPUs (`fork/`, `benchmark/`)

`fork/` is the team's `tabicl-fast` source tree, a modified copy of [TabICL](https://github.com/soda-inria/tabicl) (BSD 3-Clause, see `fork/LICENSE`): the package in `fork/src/tabicl`, its tests, and the benchmark harness in `fork/benchmarks` (`PROTOCOL.md` there holds the pre-registered arms and targets). It is the exact code that produced the results here.

```bash
cd fork
python -m venv .venv && source .venv/bin/activate && pip install -e . pytest "pandas<3" matplotlib
for t in quick discovery confirmation approx; do python benchmarks/run.py --tier $t --check-data --data-dir benchmarks/data; done   # downloads the OpenML tables (needs network)

cd ../benchmark
./submit.sh                      # quick, then confirmation, discovery, approx, on both GPUs
./analyze.sh results/a100_80gb   # after the jobs finish
./analyze.sh results/h200
```

`tier.sbatch` runs one or more tiers on one whole GPU and refuses MIG slices unless `ALLOW_MIG=1`. Jobs are resumable: a finished result file is skipped. On our cluster a tier took 15 minutes (`quick`) to 2 hours (`confirmation`).

| Tier | Purpose | Workloads |
|---|---|---|
| `quick` | end-to-end check of all arms | 3 tables, 8,192 queries, FP32 |
| `discovery` | choose an arm | 7 tables x 2 query sizes x FP32/AMP |
| `confirmation` | the reported numbers | 8 other tables x 2 query sizes x FP32/AMP |
| `approx` | shared attention maps | 6 tables, 50 to 1,636 features |

Output, per GPU in `results/<gpu>/`:

- `<tier>/<workload>/timing-s<session>.json`: per-round latency of every arm, measured in one process on one fitted model, with its probability difference and class agreement against stock.
- `<tier>/<workload>/memory-<arm>.json`: peak GPU memory of one warm prediction, one process per arm.
- `<tier>/suite.json`: the workload and arm definitions that were run.
- `preflight-cuda.log`, `host_audit.json`, `pip-freeze.txt`, `nvidia-smi.txt`: GPU test log, host-overhead audit and provenance.
- `analysis/<quick|discovery_confirmation|approx>/`: `REPORT.md` with the verdicts against the pre-registered targets, CSV tables (`latency_overall.csv`, `latency_by_workload.csv`, `memory.csv`, `parity.csv`, `tile_sweep.csv`, `approx_*.csv`), figures, and the validator output.

Per-job `.log` files are omitted to keep the repository small.

`results/a100_mig_3g20gb_dryrun/` holds the same four tiers from the dry run on an A100 MIG slice (3g.20gb, `ALLOW_MIG=1`) that we used to test the pipeline before the whole-GPU runs. Its timings are not comparable with the whole-GPU ones and are not used in the report; the `approx` tier is incomplete there because one job ran out of host memory.

Known issues: one GPU test (`test_stage_outputs_stay_on_cuda`) fails because it calls the pipeline outside the runtime context it needs; the product code path passes when wrapped correctly. `analyze.py` fails when several tiers share one directory, which is why `analyze.sh` analyses them in groups.

## 3. Calibrated exact-fallback prototype (`prototype_fallback/`)

A CPU prototype added on 11 December 2026, kept apart from the benchmark above: it uses the released `tabicl` package (2.2.1) and the frozen TabICLv2 checkpoint, not the fork, and was never run on a GPU. Query rows take a cheap pre-ICL path (half of the feature-triple tokens, repaired by a per-table ridge map fitted on support rows); rows whose top-two probability margin is below a threshold are re-run exactly, and the threshold is set per table by conformal risk control on held-out support rows.

```bash
cd prototype_fallback
python verify.py results/conf    # recomputes every metric of the 18 held-out cells from the per-row arrays; needs only numpy
```

What it showed: the cascade passes the report's fidelity gate on 18 of 18 held-out splits (token pruning alone: 12 of 18), re-running 7% of rows, for about one extra stock fit of calibration. Measured query speed-up on one CPU thread with the support cached: none at 11-24 features (1.01x), 1.16x at 30-36, 1.33x at 54-60. `prototype_fallback/README.md` has the method, the limits, how to re-run it, and an independent verification report.
