# Cascade v2 (V2_SPEC.md): rollout order, keep 0.5, lam 1e-5, flip + capped-KL risk at 0.01

## Headline (18 held-out cells, run once; all numbers are in the tables below)

| | v1 alpha 0.01 | v2 |
|---|---|---|
| gate passes | 14/18 | **18/18** |
| cells with disagreement > 0.01 | 5/18 | 4/18 |
| mean disagreement (max) | 0.0091 (0.0352) | 0.0059 (0.0156) |
| mean KL (max) | 0.0104 (0.0301) | 0.0052 (0.0123) |
| mean fraction re-run f | 0.096 | 0.072 |
| geo-mean pre-ICL speedup | 2.00x | 1.77x |
| geo-mean end-to-end query speedup | 1.37x | 1.34x |
| cheap path alone passes gate | 7/18 | 12/18 |

- v2 passes the project gate in every held-out cell, with no table left unpruned. The flip bound is still exceeded in 4 single cells (adult_s202 0.0117, credit_default_s202 0.0117, phishing_s303 0.0156, students 0.0156); the mean, 0.0059, is below 0.01. The KL threshold was the binding one in 6/18 cells.
- Fit overhead: mean 5.7 s per table (2.6-10.5) next to a stock fit of 5.8 s, so the method roughly doubles fit time. v1 spent about 86 s per table at fit (measured under contention, not like-for-like).
- Break-even: median 12,345 query rows (3,822-115,978); one cell never breaks even (bank_marketing_s202: f 0.135, end-to-end 0.99x).
- Speed numbers are softer than the fidelity numbers. Three cells (spambase_s202, spambase_s303, satimage_s202) have P_full about 1.7-2x the value measured for the same table shape elsewhere in this sprint, so their speedups (1.83x, 2.28x, 1.85x end-to-end) are probably overstated. Without them: geo-mean pre-ICL 1.62x, end-to-end 1.24x, break-even median 13,730 rows.
- `verify.py`: 18 cells recomputed from the npz files alone, 0 mismatches. Dev (seed 101): 6/6 gate; exact path equals the unmodified model (max abs difference 0).

## Held-out cells, run once (18/18: seeds 202, 303 x 6 tasks + 6 extra families)

- All: gate passes **18/18**; cells with realized disagreement > 0.01: **4/18**; mean disagreement 0.0059 (max 0.0156); mean KL 0.0052 (max 0.0123, 0 cells above 0.02); worst accuracy delta -0.59 pt; mean f 0.072; not pruned (tau_hat = +inf) 0/18; cheap path alone passes the gate in 12/18 pruned cells; fit overhead mean 5.7 s (2.6-10.5) next to stock fit mean 5.8 s (overhead/stock mean 1.09); geo-mean pre-ICL speedup 1.77x, end-to-end query speedup 1.34x (0.99-2.28); break-even query rows median 12,345 (3,822-115,978), no saving in 1/18 cells; cells with non-positive I_q: 0.
- seeds 202/303: gate passes **12/12**; cells with realized disagreement > 0.01: **3/12**; mean disagreement 0.0052 (max 0.0156); mean KL 0.0051 (max 0.0099, 0 cells above 0.02); worst accuracy delta -0.39 pt; mean f 0.081; not pruned (tau_hat = +inf) 0/12; cheap path alone passes the gate in 8/12 pruned cells; fit overhead mean 5.9 s (3.9-8.6) next to stock fit mean 6.0 s (overhead/stock mean 1.04); geo-mean pre-ICL speedup 1.71x, end-to-end query speedup 1.31x (0.99-2.28); break-even query rows median 20,528 (3,822-115,978), no saving in 1/12 cells; cells with non-positive I_q: 0.
- extra families: gate passes **6/6**; cells with realized disagreement > 0.01: **1/6**; mean disagreement 0.0072 (max 0.0156); mean KL 0.0055 (max 0.0123, 0 cells above 0.02); worst accuracy delta -0.59 pt; mean f 0.054; not pruned (tau_hat = +inf) 0/6; cheap path alone passes the gate in 4/6 pruned cells; fit overhead mean 5.2 s (2.6-10.5) next to stock fit mean 5.3 s (overhead/stock mean 1.18); geo-mean pre-ICL speedup 1.89x, end-to-end query speedup 1.41x (1.21-1.63); break-even query rows median 10,921 (3,936-14,439), no saving in 0/6 cells; cells with non-positive I_q: 0.

### v1 (primary rule, alpha 0.01) vs v2 on the same 18 cells

| | v1 alpha 0.01 | v2 |
|---|---|---|
| gate passes | 14/18 | 18/18 |
| cells with disagreement > 0.01 | 5/18 | 4/18 |
| mean disagreement (max) | 0.0091 (0.0352) | 0.0059 (0.0156) |
| mean KL (max); cells above 0.02 | 0.0104 (0.0301); 2 | 0.0052 (0.0123); 0 |
| worst accuracy delta (pt) | -0.98 | -0.59 |
| mean fraction re-run f | 0.096 | 0.072 |
| keep ratio used | 0.5: 4, 0.33: 14, 0.75: 0, None: 0 | 0.5: 18, not pruned: 0 |
| cheap path alone passes gate | 7/18 | 12/18 |
| geo-mean pre-ICL speedup | 2.00x | 1.77x |
| geo-mean end-to-end query speedup | 1.37x | 1.34x |
| fit-time work per table, mean s | 86 (everything at fit incl. the support pass and its timing step; measured under CPU contention) | 11.5 (stock 5.8 + overhead 5.7) |

### v2 held-out cells

| cell | F | N | tau_hat (flip / KL) | f | disagree | KL | dacc (pt) | gate | cheap path alone: agree / gate | fit overhead s | stock fit s | pre-ICL speedup | end-to-end speedup | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.017 (0.017 / 0.001) | 0.010 | 0.0117 | 0.0029 | +0.39 | P | 0.986 / P | 4.0 | 3.7 | 1.50x | 1.12x | 24,160 |
| bank_marketing_s202 | 16 | 2048 | 0.409 (0.241 / 0.409) | 0.135 | 0.0020 | 0.0059 | +0.20 | P | 0.965 / F | 4.2 | 6.6 | 1.22x | 0.99x | never |
| credit_default_s202 | 20 | 2048 | 0.080 (0.080 / 0.003) | 0.080 | 0.0117 | 0.0026 | +0.00 | P | 0.971 / F | 4.4 | 4.0 | 1.52x | 1.21x | 11,447 |
| phishing_s202 | 30 | 2048 | 0.157 (0.157 / 0.013) | 0.016 | 0.0020 | 0.0041 | -0.20 | P | 0.992 / P | 7.9 | 5.2 | 1.69x | 1.34x | 20,528 |
| satimage_s202 | 36 | 2048 | 0.737 (0.423 / 0.737) | 0.158 | 0.0000 | 0.0065 | +0.00 | P | 0.979 / F | 6.2 | 5.9 | 2.54x | 1.85x | 4,062 |
| spambase_s202 | 57 | 2048 | 0.668 (0.149 / 0.668) | 0.084 | 0.0000 | 0.0046 | +0.00 | P | 0.990 / P | 8.6 | 8.0 | 2.64x | 1.83x | 4,533 |
| adult_s303 | 14 | 2048 | 0.077 (0.077 / 0.001) | 0.035 | 0.0059 | 0.0025 | -0.20 | P | 0.984 / P | 3.9 | 3.7 | 1.34x | 1.09x | 40,909 |
| bank_marketing_s303 | 16 | 2048 | 0.155 (0.155 / 0.012) | 0.039 | 0.0039 | 0.0046 | -0.39 | P | 0.986 / P | 7.0 | 4.0 | 1.37x | 1.09x | 57,416 |
| credit_default_s303 | 20 | 2048 | 0.208 (0.208 / 0.000) | 0.160 | 0.0059 | 0.0034 | -0.20 | P | 0.959 / F | 4.7 | 6.6 | 1.35x | 1.03x | 115,978 |
| phishing_s303 | 30 | 2048 | 0.020 (0.020 / 0.020) | 0.002 | 0.0156 | 0.0099 | -0.39 | P | 0.984 / P | 5.5 | 8.0 | 1.88x | 1.45x | 11,895 |
| satimage_s303 | 36 | 2048 | 0.799 (0.469 / 0.799) | 0.215 | 0.0020 | 0.0052 | +0.20 | P | 0.980 / P | 6.3 | 8.4 | 1.31x | 1.03x | 86,398 |
| spambase_s303 | 57 | 2048 | 0.289 (0.180 / 0.289) | 0.033 | 0.0020 | 0.0089 | -0.20 | P | 0.988 / P | 8.4 | 8.2 | 3.16x | 2.28x | 3,822 |
| extra_covertype-n2048 | 54 | 2048 | 0.008 (0.008 / 0.002) | 0.006 | 0.0059 | 0.0014 | +0.20 | P | 0.990 / P | 8.4 | 10.4 | 1.68x | 1.38x | 12,345 |
| extra_splice-n2048 | 60 | 2048 | 0.008 (0.008 / 0.003) | 0.002 | 0.0039 | 0.0024 | +0.39 | P | 0.994 / P | 10.5 | 9.8 | 1.77x | 1.41x | 13,020 |
| extra_coupon-n1024 | 24 | 1024 | 0.146 (0.146 / 0.079) | 0.160 | 0.0098 | 0.0049 | -0.59 | P | 0.930 / F | 3.2 | 2.0 | 2.24x | 1.58x | 3,936 |
| extra_sdss-n1024 | 11 | 1024 | 0.359 (0.359 / 0.083) | 0.020 | 0.0039 | 0.0123 | +0.00 | P | 0.988 / P | 3.4 | 1.5 | 3.04x | 1.63x | 5,175 |
| extra_shoppers-n1024 | 17 | 1024 | 0.065 (0.065 / 0.064) | 0.021 | 0.0039 | 0.0036 | -0.39 | P | 0.990 / P | 3.0 | 3.4 | 1.55x | 1.28x | 14,439 |
| extra_students-n1024 | 36 | 1024 | 0.154 (0.151 / 0.154) | 0.117 | 0.0156 | 0.0084 | -0.59 | P | 0.941 / F | 2.6 | 4.9 | 1.46x | 1.21x | 9,496 |

### v2 measured costs per cell (s; 512 rows; min of 3)

| cell | P_full | P_cheap | I_q | ICL support+512 | ICL support+1 | overhead: column pseudo-queries / selection / row pseudo-queries / ridge / calibration ICL | saving per query row (ms) |
|---|---|---|---|---|---|---|---|
| adult_s202 | 0.268 | 0.176 | 0.506 | 2.465 | 1.960 | 0.53 / 0.10 / 1.00 / 0.08 / 2.29 | 0.166 |
| bank_marketing_s202 | 0.281 | 0.192 | 0.424 | 2.545 | 2.121 | 0.68 / 0.09 / 1.16 / 0.09 / 2.16 | -0.012 |
| credit_default_s202 | 0.682 | 0.394 | 0.452 | 2.340 | 1.889 | 0.74 / 0.08 / 1.40 / 0.07 / 2.11 | 0.385 |
| phishing_s202 | 0.494 | 0.284 | 0.289 | 2.311 | 2.023 | 1.20 / 0.14 / 2.12 / 0.18 / 4.28 | 0.386 |
| satimage_s202 | 1.366 | 0.321 | 0.325 | 2.332 | 2.007 | 1.30 / 0.16 / 2.38 / 0.09 / 2.24 | 1.518 |
| spambase_s202 | 1.626 | 0.478 | 0.505 | 2.554 | 2.049 | 2.10 / 0.28 / 3.85 / 0.08 / 2.26 | 1.893 |
| adult_s303 | 0.246 | 0.175 | 0.376 | 2.438 | 2.062 | 0.54 / 0.07 / 1.01 / 0.09 / 2.23 | 0.096 |
| bank_marketing_s303 | 0.291 | 0.201 | 0.442 | 2.496 | 2.054 | 1.36 / 0.17 / 2.33 / 0.16 / 2.93 | 0.121 |
| credit_default_s303 | 0.341 | 0.197 | 0.426 | 2.439 | 2.013 | 0.82 / 0.11 / 1.40 / 0.08 / 2.27 | 0.040 |
| phishing_s303 | 0.503 | 0.266 | 0.256 | 2.204 | 1.948 | 1.20 / 0.14 / 1.99 / 0.08 / 2.05 | 0.459 |
| satimage_s303 | 0.624 | 0.344 | 0.506 | 2.554 | 2.048 | 1.42 / 0.16 / 2.46 / 0.10 / 2.15 | 0.073 |
| spambase_s303 | 1.657 | 0.469 | 0.341 | 2.316 | 1.974 | 2.19 / 0.28 / 3.78 / 0.08 / 2.05 | 2.191 |
| extra_covertype-n2048 | 0.866 | 0.512 | 0.384 | 2.499 | 2.115 | 2.05 / 0.28 / 3.80 / 0.08 / 2.15 | 0.678 |
| extra_splice-n2048 | 0.953 | 0.536 | 0.476 | 2.589 | 2.112 | 3.46 / 0.38 / 4.42 / 0.08 / 2.19 | 0.809 |
| extra_coupon-n1024 | 0.831 | 0.238 | 0.291 | 1.074 | 0.783 | 0.47 / 0.11 / 0.72 / 0.12 / 1.75 | 0.807 |
| extra_sdss-n1024 | 0.506 | 0.156 | 0.354 | 1.069 | 0.715 | 0.47 / 0.16 / 0.91 / 0.12 / 1.71 | 0.650 |
| extra_shoppers-n1024 | 0.313 | 0.195 | 0.186 | 0.993 | 0.807 | 0.76 / 0.22 / 1.12 / 0.06 / 0.88 | 0.210 |
| extra_students-n1024 | 0.536 | 0.304 | 0.258 | 0.965 | 0.707 | 0.64 / 0.15 / 0.97 / 0.06 / 0.77 | 0.273 |

## Development run, seed 101 (6/6 tasks; bug check only, nothing tuned afterwards)

- gate passes **6/6**; cells with realized disagreement > 0.01: **1/6**; mean disagreement 0.0049 (max 0.0156); mean KL 0.0066 (max 0.0133, 0 cells above 0.02); worst accuracy delta -0.20 pt; mean f 0.055; not pruned (tau_hat = +inf) 0/6; cheap path alone passes the gate in 2/6 pruned cells; fit overhead mean 8.8 s (4.0-14.4) next to stock fit mean 9.0 s (overhead/stock mean 1.00); geo-mean pre-ICL speedup 1.57x, end-to-end query speedup 1.21x (1.04-1.35); break-even query rows median 27,258 (20,835-67,666), no saving in 0/6 cells; cells with non-positive I_q: 0.
- sanity: max |exact path - unmodified model| over cells = 0.0e+00; max |explicit row stage - library row stage| = 1.2e-05

| cell | F | N | tau_hat (flip / KL) | f | disagree | KL | dacc (pt) | gate | cheap path alone: agree / gate | fit overhead s | stock fit s | pre-ICL speedup | end-to-end speedup | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s101 | 14 | 2048 | 0.053 (0.053 / 0.004) | 0.027 | 0.0000 | 0.0049 | +0.00 | P | 0.992 / P | 4.0 | 3.6 | 1.62x | 1.19x | 20,835 |
| bank_marketing_s101 | 16 | 2048 | 0.058 (0.058 / 0.001) | 0.027 | 0.0156 | 0.0046 | +0.39 | P | 0.971 / F | 7.7 | 6.2 | 1.57x | 1.15x | 42,063 |
| credit_default_s101 | 20 | 2048 | 0.111 (0.111 / 0.001) | 0.119 | 0.0020 | 0.0037 | +0.20 | P | 0.973 / F | 4.5 | 6.7 | 1.33x | 1.04x | 67,666 |
| phishing_s101 | 30 | 2048 | 0.113 (0.113 / 0.012) | 0.006 | 0.0020 | 0.0039 | +0.20 | P | 0.996 / P | 10.7 | 10.1 | 1.68x | 1.35x | 27,111 |
| satimage_s101 | 36 | 2048 | 0.411 (0.247 / 0.411) | 0.078 | 0.0078 | 0.0133 | +0.00 | P | 0.975 / F | 11.4 | 11.9 | 1.60x | 1.26x | 27,404 |
| spambase_s101 | 57 | 2048 | 0.631 (0.526 / 0.631) | 0.074 | 0.0020 | 0.0090 | -0.20 | P | 0.979 / F | 14.4 | 15.8 | 1.63x | 1.33x | 21,738 |

## Caveats
- The 18 held-out cells were already used once for v1's confirmation. v2's constants were fixed by the chief before reading those results (V2_SPEC.md), and I did not tune anything after the v2 dev run.
- Conformal risk control bounds the expected loss, marginally over the calibration draw; single tables can exceed 0.01. |C| is 512 (256 for N=1024). The known departures from exchangeability in v1's FROZEN.md still apply (ICL context is 3/4 of the support; pseudo-queries sat inside the column-stage context).
- Timings: 1 thread, min of 3, 512 support rows as pseudo-queries. My two processes alternate under an exclusive file lock, so no timing overlaps my other process, but a foreign python process ran at 100% CPU on the second core for part of the run and cannot be excluded. Stock-fit and overhead seconds are single measurements.
- I_q is a difference of two ICL timings; cells where it is non-positive are counted in the summary and their end-to-end numbers should not be trusted.
- Break-even rows = fit overhead / per-row end-to-end saving, using each cell's own f and timings. The query path only; support-side stock fit is excluded from both sides.
- v1's "fit-time work" in the side-by-side was measured under CPU contention and includes its exact support pass and timing step, so it is an upper bound and not like-for-like with v2's stock + overhead.
- GPU path: `--device` is passed through and tensors follow it, but only CPU was run.
- Dev (seed 101) ran before the lock change (see NOTES.md); its stock/overhead seconds are contention-inflated for five of the six cells.

## Files
- `V2_SPEC.md` (chief's specification), `NOTES.md` (implementation notes, hashes at launch).
- `cascade.py`: method, `fit_predict(x, y, n_support, alpha=0.01, device='cpu')`.
- `run.py` (`--device`, `--out`, `--sanity`), `confirm.sh`, `verify.py` (recomputes thresholds, re-run mask and metrics from the npz alone), `report.py`.
- `conf/` (18 held-out cells: json + audit npz), `dev/` (seed 101), logs `conf_p*.log`, `dev_p*.log`.
- `results.json`, `RESULTS.md`.

