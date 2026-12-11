# Calibrated exact-fallback cascade (CPU prototype, 11 December 2026)

A prototype that is **separate from the pre-registered benchmark** in `../benchmark/`. It runs on the
released `tabicl` package (2.2.1) with the frozen TabICLv2 classifier checkpoint, not on the fork, on
one CPU thread, with at most 2,048 support rows and 11-60 real features. Nothing here was measured on
a GPU. Read `verification/WORK_VERIFICATION.md` before quoting a number.

## What it does

Every query row first takes a cheap pre-ICL path; uncertain rows are re-run exactly.

Fit (support rows only):
1. Exact support pass, as in stock.
2. Rank the feature-triple tokens by attention rollout through the three row-stage blocks; keep half.
3. Hold out a quarter of the support rows as calibration rows; the rest is the context.
4. Fit a ridge map from pruned to full query-style row embeddings on the context rows.
5. For every calibration row, compute the exact and the cheap output, the cheap top-two probability
   margin, whether the class flips, and the KL (one ICL pass).
6. Threshold = the larger of two conformal-risk-control thresholds: flip risk 1%, capped-KL risk 1%.

Predict: all queries take the cheap path; rows whose margin is below the threshold are re-run with
full tokens, so their output is the unmodified model's. `V2_SPEC.md` is the frozen specification
(written before the held-out results of the earlier variant were read); `V1_FROZEN.md` is the earlier
variant it refers to.

## Results (v2)

Fidelity gate, as in the report: class agreement >= 98%, KL <= 0.02, accuracy loss <= 1 point,
against the unmodified model on the same split.

| Features | Splits | Gate pass | Rows re-run | Measured query speed-up |
|---|---|---|---|---|
| 11-24 | 9 | 9/9 | 7.3% | 1.01x (0.83-1.15) |
| 30-36 | 5 | 5/5 | 10.2% | 1.16x (0.94-1.25) |
| 54-60 | 4 | 4/4 | 3.1% | 1.33x (1.19-1.45) |
| 128, 256 (synthetic) | 2 | 2/2 | 0.4% | 1.48x, 1.78x |

- Pruning alone passes the gate on 12 of 18 splits; the cascade on 18 of 18.
- Mean disagreement with the unmodified model 0.6%; 4 of 18 tables exceed 1% (worst 1.6%).
- Calibration adds about one extra stock `fit` (5.0 s against 4.5 s). Break-even is a median of about
  17,000 query rows where it saves at all, about 12,000 at 54-60 features, and never on 4 tables.
- Speed-ups are the independent verifier's measured two-pass wall-clock with the support cached
  (`verification/measured_two_pass_v2.md`). The speed-up columns that `run.py` writes into
  `results/` are a cost model and read too high; do not quote them.

## Limits

- No speed-up below about 30 features, where the untouched ICL stage is over half of the query cost.
  The cascade always prunes; it has no rule to decline when pruning will not pay.
- Untested on GPU, with several threads, with more than 2,048 support rows, and on real tables wider
  than 60 features. The synthetic rows show how speed scales with width only.
- The risk control is marginal and approximate: calibration rows see a smaller ICL context than real
  queries, and they sit inside the column-stage context.
- The 18 held-out splits (seeds 202 and 303 of six task families, plus six other families) were used
  once before, for the earlier variant.
- Closest prior work and the wording that stays defensible are in `NOVELTY.md`.

## Files

| Path | What it is |
|---|---|
| `cascade.py` | The method. Entry point `fit_predict(x, y, n_support, device='cpu')`, `x` support-first. |
| `gp.py`, `h.py` | Token-subset forward pass and the evaluation harness (checkpoint, data loaders, metrics). |
| `run.py` | Runs cells and writes a json and a per-row audit `.npz` for each. |
| `verify.py` | Recomputes thresholds, re-run masks and all metrics from the audit arrays alone. |
| `results/` | `RESULTS.md`, `results.json`, `conf/` (18 held-out cells), `dev/` (seed 101). |
| `verification/` | Independent verification report, measured two-pass timings, the verifier's scripts as run (their paths point at the sprint workspace). |
| `exploration/` | What was tried first, including the negative results (token pruning alone, query-side pruning with a ridge repair, cheaper token ranking, the earlier variant v1). |

## Run

```bash
pip install torch tabicl==2.2.1 numpy

python verify.py results/conf        # no model or data needed: "0 mismatches" expected
```

A full re-run needs the prepared arrays, which are not included (as for `../baseline/`). They are in
the research repository: `autoresearch/results/engineer/round2/prepared/*.npz` and
`autoresearch/streamattention_20261123/evaluation/inputs/*.npz`. Point `CS2420_REPO` at that
repository, or copy the two directories under `data/` with the same sub-paths.

```bash
export CS2420_REPO=/path/to/cs2420-tabular-transformers-research
python run.py --out out task:spambase:202 extra:splice-n2048     # cell = task:<name>:<seed> | extra:<name>
python run.py --device cuda --out out_gpu task:spambase:202      # wired through, untested
```

The checkpoint is fetched from the Hugging Face cache (pinned revision, hash-checked); set
`TABICL_CKPT=/path/to/tabicl-classifier-v2-20260212.ckpt` to use a local file.
