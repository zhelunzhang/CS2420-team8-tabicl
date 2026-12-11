# Conformal margin cascade on calibrated query-side pruning (frozen TabICLv2)

## Headline (confirmation run once, frozen method; 18 cells = seeds 202/303 x 6 tasks + 6 extra families)

| setting | gate passes | cells with disagreement > alpha | mean disagreement (max) | mean f re-run | geo-mean pre-ICL speedup | geo-mean end-to-end query speedup | r* = no pruning |
|---|---|---|---|---|---|---|---|
| PRIMARY alpha 0.02 | 9/18 | 4/18 | 0.0152 (0.0352) | 0.048 | 2.23x | 1.47x | 0/18 |
| PRIMARY alpha 0.01 | 14/18 | 5/18 | 0.0091 (0.0352) | 0.096 | 2.00x | 1.37x | 0/18 |
| secondary alpha 0.02 +kl | 11/18 | 4/18 | 0.0129 (0.0352) | 0.085 | 2.09x | 1.40x | 0/18 |
| secondary alpha 0.01 +kl | 14/18 | 5/18 | 0.0086 (0.0352) | 0.113 | 1.95x | 1.34x | 0/18 |

- The flip bound holds on average (mean disagreement below alpha at both levels) but not per table: 4/18 and 5/18 cells exceed alpha. The extra families account for 3 of those at each level (coupon, covertype, students), and the worst cell is students at 0.0352 for both alphas.
- The cascade does not deliver the project gate: 9/18 at alpha 0.02. Failure reasons there: agreement < 98% in 4 cells, KL > 0.02 in 4 cells (satimage and spambase, both seeds; the flip rule does not control KL), accuracy loss > 1 pt in 2 cells. At alpha 0.01 it is 14/18 (2 agreement, 2 KL).
- The cascade still helps: the same cheap path without it passes the gate in 6/18 (alpha 0.02) and 7/18 (alpha 0.01) cells.
- r* was 0.33 in 15/18 cells at alpha 0.02 (0.5 in the other 3); "no pruning" was never chosen.
- End-to-end speedups are rough. I_q is a difference of two ICL timings taken under CPU contention; it came out negative in one cell (shoppers, -0.018 s). Without that cell the geo-mean end-to-end query speedup is 1.43x (alpha 0.02) and 1.33x (alpha 0.01). I_q averaged 40% of the full query cost.
- `verify.py` recomputed r*, tau_hat, the re-run mask and all metrics for 18 cells x 4 settings from the npz files alone: 0 mismatches.
- Process notes: one amendment after the freeze (timing estimator, before any confirmation output existed; see FROZEN.md). The '+kl' variant was pre-registered on dev evidence and is secondary.

## Confirmation, run once with the frozen method (18/18 cells: seeds 202, 303 x 6 tasks + 6 extra families)

- PRIMARY (flip risk only) alpha=0.02: gate passes **9/18**; cells with realized disagreement > alpha: **4/18**; mean disagreement 0.0152 (max 0.0352) vs alpha 0.02; mean f 0.048 (0.048 over pruned cells); geo-mean pre-ICL speedup 2.23x, end-to-end query speedup 1.47x; r* = no pruning in 0/18 cells; cheap path alone passes the gate in 6/18 pruned cells.
  - seeds 202/303: gate 6/12, disagreement > alpha in 1/12, mean disagreement 0.0132, mean f 0.057, geo-mean pre-ICL 2.15x, end-to-end 1.39x, no pruning 0/12
  - extra families: gate 3/6, disagreement > alpha in 3/6, mean disagreement 0.0192, mean f 0.030, geo-mean pre-ICL 2.41x, end-to-end 1.64x, no pruning 0/6
- PRIMARY (flip risk only) alpha=0.01: gate passes **14/18**; cells with realized disagreement > alpha: **5/18**; mean disagreement 0.0091 (max 0.0352) vs alpha 0.01; mean f 0.096 (0.096 over pruned cells); geo-mean pre-ICL speedup 2.00x, end-to-end query speedup 1.37x; r* = no pruning in 0/18 cells; cheap path alone passes the gate in 7/18 pruned cells.
  - seeds 202/303: gate 10/12, disagreement > alpha in 2/12, mean disagreement 0.0067, mean f 0.117, geo-mean pre-ICL 1.88x, end-to-end 1.28x, no pruning 0/12
  - extra families: gate 4/6, disagreement > alpha in 3/6, mean disagreement 0.0140, mean f 0.055, geo-mean pre-ICL 2.28x, end-to-end 1.57x, no pruning 0/6
- secondary (flip + KL risk) alpha=0.02: gate passes **11/18**; cells with realized disagreement > alpha: **4/18**; mean disagreement 0.0129 (max 0.0352) vs alpha 0.02; mean f 0.085 (0.085 over pruned cells); geo-mean pre-ICL speedup 2.09x, end-to-end query speedup 1.40x; r* = no pruning in 0/18 cells; cheap path alone passes the gate in 6/18 pruned cells.
  - seeds 202/303: gate 8/12, disagreement > alpha in 1/12, mean disagreement 0.0101, mean f 0.112, geo-mean pre-ICL 1.95x, end-to-end 1.30x, no pruning 0/12
  - extra families: gate 3/6, disagreement > alpha in 3/6, mean disagreement 0.0186, mean f 0.031, geo-mean pre-ICL 2.40x, end-to-end 1.63x, no pruning 0/6
- secondary (flip + KL risk) alpha=0.01: gate passes **14/18**; cells with realized disagreement > alpha: **5/18**; mean disagreement 0.0086 (max 0.0352) vs alpha 0.01; mean f 0.113 (0.113 over pruned cells); geo-mean pre-ICL speedup 1.95x, end-to-end query speedup 1.34x; r* = no pruning in 0/18 cells; cheap path alone passes the gate in 7/18 pruned cells.
  - seeds 202/303: gate 10/12, disagreement > alpha in 2/12, mean disagreement 0.0059, mean f 0.142, geo-mean pre-ICL 1.81x, end-to-end 1.25x, no pruning 0/12
  - extra families: gate 4/6, disagreement > alpha in 3/6, mean disagreement 0.0140, mean f 0.055, geo-mean pre-ICL 2.28x, end-to-end 1.57x, no pruning 0/6

### Confirmation cells, 0.02

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.5 | 0.001 | 0.000 | 0.0195 | 0.0033 | +0.39 | P | 1.58x | 1.20x | 0.980 / P |
| bank_marketing_s202 | 16 | 2048 | 0.33 | 0.036 | 0.010 | 0.0273 | 0.0112 | +0.00 | F | 1.74x | 1.40x | 0.965 / F |
| credit_default_s202 | 20 | 2048 | 0.33 | 0.262 | 0.211 | 0.0078 | 0.0068 | -0.78 | P | 1.64x | 1.10x | 0.943 / F |
| phishing_s202 | 30 | 2048 | 0.33 | 0.027 | 0.004 | 0.0039 | 0.0056 | -0.39 | P | 2.26x | 1.39x | 0.992 / P |
| satimage_s202 | 36 | 2048 | 0.33 | 0.273 | 0.059 | 0.0156 | 0.0330 | +0.00 | F | 2.47x | 1.45x | 0.971 / F |
| spambase_s202 | 57 | 2048 | 0.33 | 0.156 | 0.018 | 0.0195 | 0.0332 | -0.78 | F | 2.72x | 1.58x | 0.971 / F |
| adult_s303 | 14 | 2048 | 0.33 | 0.089 | 0.035 | 0.0117 | 0.0057 | -1.17 | F | 2.01x | 1.24x | 0.979 / F |
| bank_marketing_s303 | 16 | 2048 | 0.33 | 0.298 | 0.094 | 0.0039 | 0.0120 | +0.39 | P | 1.89x | 1.48x | 0.971 / F |
| credit_default_s303 | 20 | 2048 | 0.33 | 0.229 | 0.143 | 0.0020 | 0.0036 | +0.20 | P | 2.84x | 1.43x | 0.951 / F |
| phishing_s303 | 30 | 2048 | 0.33 | 0.039 | 0.000 | 0.0176 | 0.0122 | -0.98 | P | 2.26x | 1.37x | 0.982 / P |
| satimage_s303 | 36 | 2048 | 0.33 | 0.341 | 0.086 | 0.0117 | 0.0245 | -0.39 | F | 2.16x | 1.37x | 0.957 / F |
| spambase_s303 | 57 | 2048 | 0.33 | 0.229 | 0.029 | 0.0176 | 0.0294 | -0.98 | F | 2.68x | 1.86x | 0.967 / F |
| extra_covertype-n2048 | 54 | 2048 | 0.33 | 0.076 | 0.066 | 0.0293 | 0.0154 | +0.59 | F | 2.29x | 1.51x | 0.951 / F |
| extra_splice-n2048 | 60 | 2048 | 0.33 | 0.099 | 0.006 | 0.0078 | 0.0077 | +0.39 | P | 2.96x | 1.91x | 0.990 / P |
| extra_coupon-n1024 | 24 | 1024 | 0.5 | 0.036 | 0.031 | 0.0312 | 0.0047 | -1.17 | F | 2.49x | 1.51x | 0.961 / F |
| extra_sdss-n1024 | 11 | 1024 | 0.5 | 0.278 | 0.012 | 0.0020 | 0.0046 | -0.20 | P | 2.12x | 1.22x | 0.992 / P |
| extra_shoppers-n1024 | 17 | 1024 | 0.33 | 0.048 | 0.018 | 0.0098 | 0.0073 | +0.20 | P | 2.34x | 2.43x | 0.988 / P |
| extra_students-n1024 | 36 | 1024 | 0.33 | 0.072 | 0.045 | 0.0352 | 0.0128 | -0.78 | F | 2.34x | 1.48x | 0.943 / F |

### Confirmation cells, 0.01

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.5 | 0.054 | 0.027 | 0.0059 | 0.0032 | -0.20 | P | 1.52x | 1.16x | 0.980 / P |
| bank_marketing_s202 | 16 | 2048 | 0.33 | 0.238 | 0.082 | 0.0078 | 0.0096 | -0.39 | P | 1.54x | 1.27x | 0.965 / F |
| credit_default_s202 | 20 | 2048 | 0.33 | 0.279 | 0.229 | 0.0059 | 0.0066 | -0.59 | P | 1.59x | 1.08x | 0.943 / F |
| phishing_s202 | 30 | 2048 | 0.33 | 0.027 | 0.004 | 0.0039 | 0.0056 | -0.39 | P | 2.26x | 1.39x | 0.992 / P |
| satimage_s202 | 36 | 2048 | 0.33 | 0.684 | 0.152 | 0.0039 | 0.0190 | +0.00 | P | 2.00x | 1.28x | 0.971 / F |
| spambase_s202 | 57 | 2048 | 0.33 | 0.298 | 0.031 | 0.0156 | 0.0301 | -0.39 | F | 2.62x | 1.55x | 0.971 / F |
| adult_s303 | 14 | 2048 | 0.5 | 0.135 | 0.064 | 0.0020 | 0.0020 | -0.20 | P | 1.61x | 1.14x | 0.986 / P |
| bank_marketing_s303 | 16 | 2048 | 0.33 | 0.691 | 0.215 | 0.0020 | 0.0090 | +0.20 | P | 1.54x | 1.26x | 0.971 / F |
| credit_default_s303 | 20 | 2048 | 0.33 | 0.370 | 0.314 | 0.0020 | 0.0025 | +0.20 | P | 1.91x | 1.15x | 0.951 / F |
| phishing_s303 | 30 | 2048 | 0.33 | 0.039 | 0.000 | 0.0176 | 0.0122 | -0.98 | P | 2.26x | 1.37x | 0.982 / P |
| satimage_s303 | 36 | 2048 | 0.33 | 0.696 | 0.193 | 0.0039 | 0.0152 | -0.39 | P | 1.75x | 1.19x | 0.957 / F |
| spambase_s303 | 57 | 2048 | 0.33 | 0.654 | 0.086 | 0.0098 | 0.0220 | -0.20 | F | 2.32x | 1.68x | 0.967 / F |
| extra_covertype-n2048 | 54 | 2048 | 0.33 | 0.158 | 0.123 | 0.0156 | 0.0145 | +0.78 | P | 2.03x | 1.39x | 0.951 / F |
| extra_splice-n2048 | 60 | 2048 | 0.33 | 0.264 | 0.014 | 0.0039 | 0.0072 | +0.39 | P | 2.90x | 1.88x | 0.990 / P |
| extra_coupon-n1024 | 24 | 1024 | 0.5 | 0.085 | 0.080 | 0.0215 | 0.0045 | -0.98 | F | 2.22x | 1.40x | 0.961 / F |
| extra_sdss-n1024 | 11 | 1024 | 0.5 | 0.278 | 0.012 | 0.0020 | 0.0046 | -0.20 | P | 2.12x | 1.22x | 0.992 / P |
| extra_shoppers-n1024 | 17 | 1024 | 0.33 | 0.167 | 0.055 | 0.0059 | 0.0066 | -0.20 | P | 2.15x | 2.23x | 0.988 / P |
| extra_students-n1024 | 36 | 1024 | 0.33 | 0.073 | 0.045 | 0.0352 | 0.0128 | -0.78 | F | 2.34x | 1.48x | 0.943 / F |

### Confirmation cells, 0.02+kl

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.5 | 0.001 | 0.000 | 0.0195 | 0.0033 | +0.39 | P | 1.58x | 1.20x | 0.980 / P |
| bank_marketing_s202 | 16 | 2048 | 0.33 | 0.036 | 0.010 | 0.0273 | 0.0112 | +0.00 | F | 1.74x | 1.40x | 0.965 / F |
| credit_default_s202 | 20 | 2048 | 0.33 | 0.262 | 0.211 | 0.0078 | 0.0068 | -0.78 | P | 1.64x | 1.10x | 0.943 / F |
| phishing_s202 | 30 | 2048 | 0.33 | 0.027 | 0.004 | 0.0039 | 0.0056 | -0.39 | P | 2.26x | 1.39x | 0.992 / P |
| satimage_s202 | 36 | 2048 | 0.33 | 0.748 | 0.176 | 0.0000 | 0.0139 | +0.00 | P | 1.91x | 1.24x | 0.971 / F |
| spambase_s202 | 57 | 2048 | 0.33 | 0.298 | 0.031 | 0.0156 | 0.0301 | -0.39 | F | 2.62x | 1.55x | 0.971 / F |
| adult_s303 | 14 | 2048 | 0.33 | 0.089 | 0.035 | 0.0117 | 0.0057 | -1.17 | F | 2.01x | 1.24x | 0.979 / F |
| bank_marketing_s303 | 16 | 2048 | 0.33 | 0.879 | 0.381 | 0.0000 | 0.0039 | +0.00 | P | 1.23x | 1.04x | 0.971 / F |
| credit_default_s303 | 20 | 2048 | 0.33 | 0.229 | 0.143 | 0.0020 | 0.0036 | +0.20 | P | 2.84x | 1.43x | 0.951 / F |
| phishing_s303 | 30 | 2048 | 0.33 | 0.039 | 0.000 | 0.0176 | 0.0122 | -0.98 | P | 2.26x | 1.37x | 0.982 / P |
| satimage_s303 | 36 | 2048 | 0.33 | 0.905 | 0.314 | 0.0000 | 0.0059 | +0.00 | P | 1.45x | 1.04x | 0.957 / F |
| spambase_s303 | 57 | 2048 | 0.33 | 0.345 | 0.037 | 0.0156 | 0.0287 | -0.78 | F | 2.62x | 1.83x | 0.967 / F |
| extra_covertype-n2048 | 54 | 2048 | 0.33 | 0.076 | 0.066 | 0.0293 | 0.0154 | +0.59 | F | 2.29x | 1.51x | 0.951 / F |
| extra_splice-n2048 | 60 | 2048 | 0.33 | 0.253 | 0.014 | 0.0039 | 0.0072 | +0.39 | P | 2.90x | 1.88x | 0.990 / P |
| extra_coupon-n1024 | 24 | 1024 | 0.5 | 0.036 | 0.031 | 0.0312 | 0.0047 | -1.17 | F | 2.49x | 1.51x | 0.961 / F |
| extra_sdss-n1024 | 11 | 1024 | 0.5 | 0.278 | 0.012 | 0.0020 | 0.0046 | -0.20 | P | 2.12x | 1.22x | 0.992 / P |
| extra_shoppers-n1024 | 17 | 1024 | 0.33 | 0.048 | 0.018 | 0.0098 | 0.0073 | +0.20 | P | 2.34x | 2.43x | 0.988 / P |
| extra_students-n1024 | 36 | 1024 | 0.33 | 0.072 | 0.045 | 0.0352 | 0.0128 | -0.78 | F | 2.34x | 1.48x | 0.943 / F |

### Confirmation cells, 0.01+kl

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.5 | 0.054 | 0.027 | 0.0059 | 0.0032 | -0.20 | P | 1.52x | 1.16x | 0.980 / P |
| bank_marketing_s202 | 16 | 2048 | 0.33 | 0.238 | 0.082 | 0.0078 | 0.0096 | -0.39 | P | 1.54x | 1.27x | 0.965 / F |
| credit_default_s202 | 20 | 2048 | 0.33 | 0.279 | 0.229 | 0.0059 | 0.0066 | -0.59 | P | 1.59x | 1.08x | 0.943 / F |
| phishing_s202 | 30 | 2048 | 0.33 | 0.027 | 0.004 | 0.0039 | 0.0056 | -0.39 | P | 2.26x | 1.39x | 0.992 / P |
| satimage_s202 | 36 | 2048 | 0.33 | 0.748 | 0.176 | 0.0000 | 0.0139 | +0.00 | P | 1.91x | 1.24x | 0.971 / F |
| spambase_s202 | 57 | 2048 | 0.33 | 0.298 | 0.031 | 0.0156 | 0.0301 | -0.39 | F | 2.62x | 1.55x | 0.971 / F |
| adult_s303 | 14 | 2048 | 0.5 | 0.135 | 0.064 | 0.0020 | 0.0020 | -0.20 | P | 1.61x | 1.14x | 0.986 / P |
| bank_marketing_s303 | 16 | 2048 | 0.33 | 0.879 | 0.381 | 0.0000 | 0.0039 | +0.00 | P | 1.23x | 1.04x | 0.971 / F |
| credit_default_s303 | 20 | 2048 | 0.33 | 0.370 | 0.314 | 0.0020 | 0.0025 | +0.20 | P | 1.91x | 1.15x | 0.951 / F |
| phishing_s303 | 30 | 2048 | 0.33 | 0.039 | 0.000 | 0.0176 | 0.0122 | -0.98 | P | 2.26x | 1.37x | 0.982 / P |
| satimage_s303 | 36 | 2048 | 0.33 | 0.905 | 0.314 | 0.0000 | 0.0059 | +0.00 | P | 1.45x | 1.04x | 0.957 / F |
| spambase_s303 | 57 | 2048 | 0.33 | 0.654 | 0.086 | 0.0098 | 0.0220 | -0.20 | F | 2.32x | 1.68x | 0.967 / F |
| extra_covertype-n2048 | 54 | 2048 | 0.33 | 0.158 | 0.123 | 0.0156 | 0.0145 | +0.78 | P | 2.03x | 1.39x | 0.951 / F |
| extra_splice-n2048 | 60 | 2048 | 0.33 | 0.264 | 0.014 | 0.0039 | 0.0072 | +0.39 | P | 2.90x | 1.88x | 0.990 / P |
| extra_coupon-n1024 | 24 | 1024 | 0.5 | 0.085 | 0.080 | 0.0215 | 0.0045 | -0.98 | F | 2.22x | 1.40x | 0.961 / F |
| extra_sdss-n1024 | 11 | 1024 | 0.5 | 0.278 | 0.012 | 0.0020 | 0.0046 | -0.20 | P | 2.12x | 1.22x | 0.992 / P |
| extra_shoppers-n1024 | 17 | 1024 | 0.33 | 0.167 | 0.055 | 0.0059 | 0.0066 | -0.20 | P | 2.15x | 2.23x | 0.988 / P |
| extra_students-n1024 | 36 | 1024 | 0.33 | 0.073 | 0.045 | 0.0352 | 0.0128 | -0.78 | F | 2.34x | 1.48x | 0.943 / F |

### Measured query costs per cell (s, 1 thread, 512 rows): P_full, P_cheap(0.75/0.5/0.33), I_q

| cell | P_full | P_cheap 0.75 | 0.5 | 0.33 | I_q | I_q / (P_full + I_q) | cell wall-clock (s) |
|---|---|---|---|---|---|---|---|
| adult_s202 | 0.562 | 0.476 | 0.356 | 0.290 | 0.698 | 0.55 | 84 |
| bank_marketing_s202 | 0.511 | 0.534 | 0.408 | 0.289 | 0.240 | 0.32 | 91 |
| credit_default_s202 | 0.769 | 0.575 | 0.450 | 0.307 | 0.752 | 0.49 | 100 |
| phishing_s202 | 0.489 | 0.369 | 0.279 | 0.215 | 0.471 | 0.49 | 79 |
| satimage_s202 | 0.621 | 0.467 | 0.322 | 0.215 | 0.480 | 0.44 | 79 |
| spambase_s202 | 1.018 | 0.760 | 0.483 | 0.356 | 0.703 | 0.41 | 131 |
| adult_s303 | 0.596 | 0.472 | 0.331 | 0.275 | 0.795 | 0.57 | 86 |
| bank_marketing_s303 | 0.665 | 0.494 | 0.401 | 0.289 | 0.230 | 0.26 | 91 |
| credit_default_s303 | 0.793 | 0.570 | 0.472 | 0.166 | 0.624 | 0.44 | 86 |
| phishing_s303 | 0.475 | 0.391 | 0.259 | 0.210 | 0.501 | 0.51 | 66 |
| satimage_s303 | 0.610 | 0.449 | 0.313 | 0.230 | 0.463 | 0.43 | 79 |
| spambase_s303 | 0.942 | 0.777 | 0.456 | 0.325 | 0.315 | 0.25 | 131 |
| extra_covertype-n2048 | 0.866 | 0.732 | 0.500 | 0.320 | 0.483 | 0.36 | 123 |
| extra_splice-n2048 | 1.006 | 0.722 | 0.489 | 0.334 | 0.386 | 0.28 | 144 |
| extra_coupon-n1024 | 0.989 | 0.728 | 0.366 | 0.312 | 0.706 | 0.42 | 77 |
| extra_sdss-n1024 | 0.380 | 0.327 | 0.175 | 0.264 | 0.685 | 0.64 | 46 |
| extra_shoppers-n1024 | 0.668 | 0.495 | 0.391 | 0.274 | -0.018 | -0.03 | 58 |
| extra_students-n1024 | 1.298 | 1.066 | 0.715 | 0.497 | 0.873 | 0.40 | 120 |

## Development run, seed 101 (used only to catch bugs before freezing; not all 6 tasks were run with the final code)

Final code: adult_s101, satimage_s101, spambase_s101. Earlier pre-freeze code, identical primary rule, no '+kl' variant: bank_marketing_s101, phishing_s101. credit_default was not run in dev.

- PRIMARY (flip risk only) alpha=0.02: gate passes **3/5**; cells with realized disagreement > alpha: **1/5**; mean disagreement 0.0148 (max 0.0215) vs alpha 0.02; mean f 0.034 (0.034 over pruned cells); geo-mean pre-ICL speedup 2.44x, end-to-end query speedup 1.49x; r* = no pruning in 0/5 cells; cheap path alone passes the gate in 2/5 pruned cells.
- PRIMARY (flip risk only) alpha=0.01: gate passes **4/5**; cells with realized disagreement > alpha: **1/5**; mean disagreement 0.0070 (max 0.0137) vs alpha 0.01; mean f 0.077 (0.077 over pruned cells); geo-mean pre-ICL speedup 2.22x, end-to-end query speedup 1.40x; r* = no pruning in 0/5 cells; cheap path alone passes the gate in 2/5 pruned cells.
- secondary (flip + KL risk) alpha=0.02: gate passes **2/3**; cells with realized disagreement > alpha: **0/3**; mean disagreement 0.0124 (max 0.0156) vs alpha 0.02; mean f 0.047 (0.047 over pruned cells); geo-mean pre-ICL speedup 2.64x, end-to-end query speedup 1.59x; r* = no pruning in 0/3 cells; cheap path alone passes the gate in 1/3 pruned cells.
- secondary (flip + KL risk) alpha=0.01: gate passes **2/3**; cells with realized disagreement > alpha: **1/3**; mean disagreement 0.0104 (max 0.0137) vs alpha 0.01; mean f 0.060 (0.060 over pruned cells); geo-mean pre-ICL speedup 2.55x, end-to-end query speedup 1.56x; r* = no pruning in 0/3 cells; cheap path alone passes the gate in 1/3 pruned cells.

### Dev cells, 0.02

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s101 | 14 | 2048 | 0.5 | 0.021 | 0.002 | 0.0117 | 0.0044 | +0.00 | P | 3.13x | 1.68x | 0.988 / P |
| satimage_s101 | 36 | 2048 | 0.33 | 0.359 | 0.066 | 0.0176 | 0.0349 | +0.39 | F | 2.52x | 1.46x | 0.955 / F |
| spambase_s101 | 57 | 2048 | 0.33 | 0.290 | 0.029 | 0.0215 | 0.0226 | -1.37 | F | 2.59x | 1.76x | 0.967 / F |
| bank_marketing_s101 | 16 | 2048 | 0.33 | 0.150 | 0.051 | 0.0195 | 0.0158 | -0.39 | P | 2.02x | 1.32x | 0.957 / F |
| phishing_s101 | 30 | 2048 | 0.33 | 0.229 | 0.020 | 0.0039 | 0.0078 | +0.39 | P | 2.08x | 1.28x | 0.986 / P |

### Dev cells, 0.01

| cell | F | N | r* | tau_hat | f (re-run) | disagree | KL | dacc (pt) | gate | pre-ICL speedup | end-to-end query speedup | cheap path alone at r*: agree / gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s101 | 14 | 2048 | 0.5 | 0.057 | 0.023 | 0.0078 | 0.0044 | +0.00 | P | 2.93x | 1.62x | 0.988 / P |
| satimage_s101 | 36 | 2048 | 0.33 | 0.527 | 0.105 | 0.0137 | 0.0278 | +0.00 | F | 2.30x | 1.38x | 0.955 / F |
| spambase_s101 | 57 | 2048 | 0.33 | 0.466 | 0.051 | 0.0098 | 0.0172 | -0.59 | P | 2.45x | 1.70x | 0.967 / F |
| bank_marketing_s101 | 16 | 2048 | 0.33 | 0.433 | 0.135 | 0.0039 | 0.0115 | +0.39 | P | 1.73x | 1.18x | 0.957 / F |
| phishing_s101 | 30 | 2048 | 0.33 | 0.597 | 0.068 | 0.0000 | 0.0049 | +0.00 | P | 1.89x | 1.21x | 0.986 / P |

## Caveats
- The conformal rule bounds the expected flip rate, marginally over the calibration draw. It does not bound KL or accuracy loss, which the project gate also checks; gate failures above are reported as measured.
- Calibration departs from exchangeability in two known ways (ICL context is 3/4 of the support; pseudo-queries sat inside the column-stage context). Both were stated in FROZEN.md before confirmation.
- |B| is 256 rows (128 for N=1024), so the allowed number of flips above tau is 4 / 1 at alpha 0.02 and 1 / 0 at alpha 0.01. One table can exceed alpha by chance.
- Timings are fit-time measurements on 512 support rows used as pseudo-queries, 1 thread, min of 3 (pre-ICL) and min of 2 (ICL), taken while two of my processes and one foreign process shared two cores. Speedups are ratios of those timings, single runs, no error bars. I_q is a difference of two ICL timings.
- Dev timings (seed 101) used median of 3 and show a preemption artefact for adult (pre-ICL speedup 3.1x at keep 0.5 is not credible). Confirmation used min of 3; see the amendment in FROZEN.md.
- End-to-end query speedup covers the query path only (column+row stage for queries plus the ICL time attributable to the queries); support-side fit cost is excluded, and the method adds a one-off fit overhead (token scoring, calibration embeddings, calibration ICL pass, timing).
- Seeds 202/303 reuse the same six task families as development; only the six extra families are new families, and each has one split.
- The '+kl' variant was added on development evidence and is secondary.

## Files
- `cascade.py`: method, `fit_predict(x, y, n_support, alpha, device='cpu')`.
- `run.py`: per-cell evaluation, writes `<dir>/<cell>.json` and `<dir>/<cell>.npz` (audit arrays). `confirm.sh`: the confirmation launcher.
- `verify.py`: recomputes r*, tau_hat, the re-run mask and all metrics from the npz alone.
- `FROZEN.md`: frozen method, constants, splits, hashes, amendment.
- `conf/`: 18 confirmation cells; `dev/`, `dev_v0/`: seed-101 development cells and logs; `conf_p1.log`, `conf_p2.log`.
- `report.py` -> `results.json`, `RESULTS.md`.

