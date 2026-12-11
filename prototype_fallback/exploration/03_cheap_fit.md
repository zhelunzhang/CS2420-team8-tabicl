# Cheap fit for query-only token pruning + ridge repair + margin cascade (dev seed 101, 6 tasks)

Method under test (unchanged from `asym/`): support side exact; query rows see only the kept group tokens S; per-table ridge map (Q2) fitted on support rows pushed through as pseudo-queries; queries whose repaired top-2 margin < tau are re-run exactly (tau from the support-only self-check: smallest grid value with self-check KL <= 0.01 and agreement >= 99.5%, else "re-run everything"). Gate: agreement >= 98%, KL <= 0.02, accuracy loss <= 1 pt. Only the way S is chosen and the way the self-check is batched change here.

## Headline (every number is in the tables below)

- **Attention rollout (`roll`) replaces the 10-75 s selection at ~0.1 s with no loss at keep 0.5**: cascade 6/6, mean re-run fraction f 0.077, geo-mean effective pre-ICL speedup 1.53x, against 6/6, f 0.103, 1.49x for the reference score `ref` (28.6 s mean selection). The three random-order draws give f 0.34 / 0.65 / 0.62 and 1.14x / 0.85x / 0.89x, so the rollout order is doing real work.
- **Raw last-block CLS attention (`attn`) and the embedding-change score (`emb`) do not work**: at keep 0.5 f is 0.42 and 0.56 (2/6 and 3/6 tables fall back to "re-run everything"), geo-mean 1.08x and 0.97x, i.e. inside the spread of the random draws.
- **Keep 0.33 is where the cheap scores lose**: `roll` 4/6 tables fall back (0.91x raw); `ref` 2/6 fall back (1.14x). A one-pass query-only removal KL (`kl64`, added beyond the brief: all G single-group removals on 64 held-out pseudo-query rows in one row batch + one ICL pass, 2.9-11.4 s) holds 1.49x at 0.33 with f 0.28, but one table (satimage) misses the gate after the cascade (KL 0.0207). `kl128` has the same kind of miss at keep 0.5 (satimage KL 0.0218). The cascade is therefore not a guarantee: 2 of the 20 score x ratio rows are 5/6 (the same two under fixed alpha).
- **Fit overhead**: before 27.5-102.0 s per table (mean 50.1 s). After, with `roll`, keep 0.5 only, fixed ridge alpha 1e-5, exact + repaired pseudo-queries in one ICL pass: 4.1-9.1 s (mean 5.6 s), which is 1.04-1.11x the stock fit (3.7-8.3 s), so total fit is about 2.1x stock. Self-check ICL drops from 12.9-17.8 s to 2.0-2.4 s; selection from 10.0-74.7 s to 0.07-0.27 s.
- **Break-even** (same number of query rows per table, fit overhead paid on all six): before 130k rows; after 15k rows counting pre-ICL time only. If the second ICL pass for re-run rows is charged (0.91-1.00 ms per row, as large as the pre-ICL stage on the small tables), 19k rows, and credit_default (f 0.21) should not be pruned at all.
- Fixed alpha 1e-5 instead of the 5-point sweep changes nothing that matters (same cascade passes, f within 0.01 for the non-random scores) and removes 4 of the 6 query sets from the self-check pass.

## Score x ratio (5-point alpha sweep, as in `asym_x`)

Columns: Q2 = no cascade; cascade = Q2 + margin re-run. f = fraction of real queries re-run (self-check prediction in brackets). Effective pre-ICL speedup = 1/(t_cheap/t_full + f): "raw" as specified; "opt-out" sets a table to 1.0x when the self-check predicts no gain (the controller would not prune it). Selection seconds: mean (min-max) over the 6 tables. `rand`, `rand1`, `rand2` are three random orders. `kl64`/`kl128`/`embH` are additions (`embH` = `emb` on held-out rows).

| score | keep | Q2 gate passes | Q2 mean KL / agree | cascade gate passes | mean f (self-check predicted) | full-fallback tables | geo-mean eff. pre-ICL speedup (raw / opt-out) | selection s, mean (min-max) | Spearman vs s_ref |
|---|---|---|---|---|---|---|---|---|---|
| ref | 0.5 | 3/6 | 0.0107 / 0.980 | 6/6 | 0.103 (0.115) | 0/6 | 1.49x / 1.49x | 28.56 (9.98-74.69) | 1.00 |
| ref | 0.33 | 1/6 | 0.0192 / 0.965 | 6/6 | 0.511 (0.523) | 2/6 | 1.14x / 1.25x | 28.56 (9.98-74.69) | 1.00 |
| attn | 0.5 | 1/6 | 0.0211 / 0.974 | 6/6 | 0.421 (0.428) | 2/6 | 1.08x / 1.25x | 0.13 (0.07-0.27) | 0.52 |
| attn | 0.33 | 1/6 | 0.0393 / 0.958 | 6/6 | 0.725 (0.732) | 4/6 | 0.94x / 1.19x | 0.13 (0.07-0.27) | 0.52 |
| roll | 0.5 | 2/6 | 0.0082 / 0.983 | 6/6 | 0.077 (0.090) | 0/6 | 1.53x / 1.53x | 0.13 (0.07-0.27) | 0.62 |
| roll | 0.33 | 0/6 | 0.0318 / 0.965 | 6/6 | 0.742 (0.742) | 4/6 | 0.91x / 1.16x | 0.13 (0.07-0.27) | 0.62 |
| emb | 0.5 | 2/6 | 0.0219 / 0.969 | 6/6 | 0.559 (0.558) | 3/6 | 0.97x / 1.23x | 1.73 (0.25-6.27) | 0.55 |
| emb | 0.33 | 1/6 | 0.0308 / 0.959 | 6/6 | 0.733 (0.733) | 4/6 | 0.93x / 1.18x | 1.73 (0.25-6.27) | 0.55 |
| rand | 0.5 | 1/6 | 0.0225 / 0.965 | 6/6 | 0.335 (0.341) | 1/6 | 1.14x / 1.23x | 0.00 (0.00-0.00) | -0.05 |
| rand | 0.33 | 1/6 | 0.0534 / 0.951 | 6/6 | 0.889 (0.889) | 5/6 | 0.77x / 1.04x | 0.00 (0.00-0.00) | -0.05 |
| kl64 | 0.5 | 3/6 | 0.0097 / 0.984 | 6/6 | 0.076 (0.081) | 0/6 | 1.53x / 1.53x | 4.98 (2.86-11.42) | 0.65 |
| kl64 | 0.33 | 1/6 | 0.0172 / 0.973 | 5/6 | 0.279 (0.295) | 1/6 | 1.49x / 1.56x | 4.98 (2.86-11.42) | 0.65 |
| kl128 | 0.5 | 3/6 | 0.0094 / 0.982 | 5/6 | 0.074 (0.079) | 0/6 | 1.55x / 1.55x | 8.60 (3.97-20.43) | 0.69 |
| kl128 | 0.33 | 1/6 | 0.0167 / 0.969 | 6/6 | 0.291 (0.306) | 1/6 | 1.50x / 1.58x | 8.60 (3.97-20.43) | 0.69 |
| embH | 0.5 | 1/6 | 0.0180 / 0.966 | 6/6 | 0.426 (0.429) | 2/6 | 1.11x / 1.32x | 1.85 (0.36-6.95) | 0.53 |
| embH | 0.33 | 1/6 | 0.0416 / 0.952 | 6/6 | 0.732 (0.738) | 4/6 | 0.93x / 1.18x | 1.85 (0.36-6.95) | 0.53 |
| rand1 | 0.5 | 0/6 | 0.0472 / 0.960 | 6/6 | 0.645 (0.649) | 3/6 | 0.85x / 1.06x | 0.00 (0.00-0.00) | -0.02 |
| rand1 | 0.33 | 0/6 | 0.0628 / 0.945 | 6/6 | 0.796 (0.794) | 4/6 | 0.83x / 1.04x | 0.00 (0.00-0.00) | -0.02 |
| rand2 | 0.5 | 0/6 | 0.0318 / 0.962 | 6/6 | 0.616 (0.624) | 3/6 | 0.89x / 1.12x | 0.00 (0.00-0.00) | 0.11 |
| rand2 | 0.33 | 0/6 | 0.0435 / 0.938 | 6/6 | 0.708 (0.714) | 3/6 | 0.94x / 1.17x | 0.00 (0.00-0.00) | 0.11 |

Fixed alpha 1e-5 (no sweep):

| score | keep | Q2 gate passes | Q2 mean KL / agree | cascade gate passes | mean f (self-check predicted) | full-fallback tables | geo-mean eff. pre-ICL speedup (raw / opt-out) | selection s, mean (min-max) | Spearman vs s_ref |
|---|---|---|---|---|---|---|---|---|---|
| ref | 0.5 | 3/6 | 0.0108 / 0.980 | 6/6 | 0.104 (0.113) | 0/6 | 1.49x / 1.49x | 28.56 (9.98-74.69) | 1.00 |
| ref | 0.33 | 1/6 | 0.0200 / 0.962 | 6/6 | 0.513 (0.521) | 2/6 | 1.13x / 1.25x | 28.56 (9.98-74.69) | 1.00 |
| attn | 0.5 | 1/6 | 0.0209 / 0.973 | 6/6 | 0.425 (0.434) | 2/6 | 1.08x / 1.25x | 0.13 (0.07-0.27) | 0.52 |
| attn | 0.33 | 1/6 | 0.0391 / 0.957 | 6/6 | 0.726 (0.735) | 4/6 | 0.94x / 1.19x | 0.13 (0.07-0.27) | 0.52 |
| roll | 0.5 | 4/6 | 0.0084 / 0.984 | 6/6 | 0.079 (0.090) | 0/6 | 1.53x / 1.53x | 0.13 (0.07-0.27) | 0.62 |
| roll | 0.33 | 0/6 | 0.0322 / 0.964 | 6/6 | 0.740 (0.742) | 4/6 | 0.91x / 1.16x | 0.13 (0.07-0.27) | 0.62 |
| emb | 0.5 | 2/6 | 0.0214 / 0.969 | 6/6 | 0.561 (0.561) | 3/6 | 0.96x / 1.22x | 1.73 (0.25-6.27) | 0.55 |
| emb | 0.33 | 1/6 | 0.0299 / 0.960 | 6/6 | 0.739 (0.739) | 4/6 | 0.92x / 1.17x | 1.73 (0.25-6.27) | 0.55 |
| rand | 0.5 | 1/6 | 0.0240 / 0.966 | 6/6 | 0.362 (0.374) | 1/6 | 1.10x / 1.19x | 0.00 (0.00-0.00) | -0.05 |
| rand | 0.33 | 0/6 | 0.0555 / 0.947 | 6/6 | 0.744 (0.745) | 4/6 | 0.91x / 1.15x | 0.00 (0.00-0.00) | -0.05 |
| kl64 | 0.5 | 3/6 | 0.0097 / 0.983 | 6/6 | 0.076 (0.082) | 0/6 | 1.53x / 1.53x | 4.98 (2.86-11.42) | 0.65 |
| kl64 | 0.33 | 1/6 | 0.0172 / 0.973 | 5/6 | 0.282 (0.298) | 1/6 | 1.49x / 1.55x | 4.98 (2.86-11.42) | 0.65 |
| kl128 | 0.5 | 3/6 | 0.0093 / 0.983 | 5/6 | 0.068 (0.076) | 0/6 | 1.56x / 1.56x | 8.60 (3.97-20.43) | 0.69 |
| kl128 | 0.33 | 1/6 | 0.0160 / 0.970 | 6/6 | 0.293 (0.308) | 1/6 | 1.50x / 1.58x | 8.60 (3.97-20.43) | 0.69 |
| embH | 0.5 | 1/6 | 0.0182 / 0.965 | 6/6 | 0.425 (0.429) | 2/6 | 1.11x / 1.32x | 1.85 (0.36-6.95) | 0.53 |
| embH | 0.33 | 1/6 | 0.0412 / 0.951 | 6/6 | 0.735 (0.740) | 4/6 | 0.93x / 1.17x | 1.85 (0.36-6.95) | 0.53 |
| rand1 | 0.5 | 0/6 | 0.0510 / 0.957 | 6/6 | 0.669 (0.675) | 3/6 | 0.83x / 1.06x | 0.00 (0.00-0.00) | -0.02 |
| rand1 | 0.33 | 0/6 | 0.0672 / 0.944 | 6/6 | 0.816 (0.816) | 4/6 | 0.82x / 1.02x | 0.00 (0.00-0.00) | -0.02 |
| rand2 | 0.5 | 0/6 | 0.0329 / 0.958 | 6/6 | 0.755 (0.760) | 4/6 | 0.78x / 1.05x | 0.00 (0.00-0.00) | 0.11 |
| rand2 | 0.33 | 0/6 | 0.0460 / 0.937 | 6/6 | 0.735 (0.733) | 3/6 | 0.90x / 1.12x | 0.00 (0.00-0.00) | 0.11 |

Per task, `ref` / `roll` / `kl64`: Q2 agreement and gate -> cascade tau, f, agreement, gate, effective pre-ICL speedup

| task (F) | ref 0.5 | ref 0.33 | roll 0.5 | roll 0.33 | kl64 0.5 | kl64 0.33 |
|---|---|---|---|---|---|---|
| adult (14) | 0.992 P -> tau 0.1, f 0.027, 0.996 P, 1.53x | 0.947 F -> tau 0.8, f 0.441, 1.000 P, 1.01x | 0.994 P -> tau 0.15, f 0.055, 1.000 P, 1.47x | 0.957 F -> tau 1.01, f 1.000, 1.000 P, 0.65x | 0.992 P -> tau 0.1, f 0.035, 0.998 P, 1.51x | 0.965 F -> tau 0.4, f 0.162, 1.000 P, 1.41x | 
| bank_marketing (16) | 0.965 F -> tau 0.4, f 0.123, 0.996 P, 1.17x | 0.955 F -> tau 0.4, f 0.125, 0.996 P, 1.63x | 0.975 F -> tau 0.1, f 0.037, 0.990 P, 1.31x | 0.957 F -> tau 1.01, f 1.000, 1.000 P, 0.67x | 0.982 P -> tau 0.15, f 0.043, 0.996 P, 1.30x | 0.963 F -> tau 0.4, f 0.104, 0.998 P, 1.69x | 
| credit_default (20) | 0.971 F -> tau 0.3, f 0.322, 1.000 P, 1.08x | 0.955 F -> tau 0.4, f 0.434, 1.000 P, 1.13x | 0.979 F -> tau 0.2, f 0.211, 0.998 P, 1.22x | 0.969 F -> tau 0.3, f 0.334, 1.000 P, 1.27x | 0.977 F -> tau 0.15, f 0.156, 0.996 P, 1.31x | 0.973 F -> tau 0.15, f 0.180, 0.996 P, 1.58x | 
| phishing (30) | 0.994 P -> tau 0.5, f 0.047, 1.000 P, 1.79x | 0.996 P -> tau 0.6, f 0.064, 0.998 P, 2.08x | 0.996 P -> tau 0.3, f 0.021, 1.000 P, 1.88x | 0.977 F -> tau 0.8, f 0.119, 1.000 P, 1.87x | 0.998 P -> tau 0.15, f 0.010, 1.000 P, 1.92x | 0.992 P -> tau 0.4, f 0.033, 0.998 P, 2.22x | 
| satimage (36) | 0.982 P -> tau 0.3, f 0.057, 0.996 P, 1.63x | 0.965 F -> tau 1.01, f 1.000, 1.000 P, 0.72x | 0.977 F -> tau 0.4, f 0.072, 0.994 P, 1.59x | 0.971 F -> tau 1.01, f 1.000, 1.000 P, 0.72x | 0.979 F -> tau 0.5, f 0.107, 0.996 P, 1.51x | 0.969 F -> tau 0.8, f 0.197, 0.998 F, 1.73x | 
| spambase (57) | 0.975 F -> tau 0.4, f 0.043, 0.992 P, 1.94x | 0.969 F -> tau 1.01, f 1.000, 1.000 P, 0.76x | 0.979 F -> tau 0.6, f 0.068, 0.998 P, 1.85x | 0.957 F -> tau 1.01, f 1.000, 1.000 P, 0.76x | 0.979 F -> tau 0.8, f 0.104, 1.000 P, 1.73x | 0.977 F -> tau 1.01, f 1.000, 1.000 P, 0.76x | 

## Controller and break-even per score

A = ratios {0.5, 0.33}, 5-point alpha sweep; B = ratios {0.5, 0.33}, fixed alpha 1e-5; C = ratio 0.5 only, fixed alpha 1e-5. "pre-ICL rule": prune if predicted 1/(c+f) > 1. "ICL-aware rule": prune only if predicted per-row time including the second ICL pass for re-run rows drops. Pooled break-even = sum of fit overheads over the 6 tables / sum of per-row savings (same number of query rows per table).

| score | cfg | mean fit overhead s (x stock) | pre-ICL rule: gate passes | tables pruned | geo-mean eff. pre-ICL speedup | (speedup-1) per fit second | pooled break-even rows, pre-ICL only | ICL-aware rule: gate passes | tables pruned | geo-mean pre-ICL speedup | geo-mean query speedup incl. ICL | pooled break-even rows, re-run ICL costed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ref | A | 38.8 (6.9x) | 6/6 | 6/6 | 1.63x | 0.016 | 100k | 6/6 | 5/6 | 1.59x | 1.18x | 120k |
| ref | B | 35.2 (6.1x) | 6/6 | 6/6 | 1.62x | 0.018 | 91k | 6/6 | 5/6 | 1.59x | 1.18x | 110k |
| ref | C | 34.1 (5.9x) | 6/6 | 6/6 | 1.49x | 0.014 | 97k | 6/6 | 4/6 | 1.43x | 1.16x | 113k |
| attn | A | 10.3 (2.1x) | 6/6 | 4/6 | 1.33x | 0.032 | 51k | 6/6 | 2/6 | 1.23x | 1.09x | 71k |
| attn | B | 6.7 (1.3x) | 6/6 | 4/6 | 1.32x | 0.047 | 34k | 6/6 | 2/6 | 1.22x | 1.08x | 48k |
| attn | C | 5.6 (1.1x) | 6/6 | 4/6 | 1.25x | 0.044 | 33k | 6/6 | 2/6 | 1.20x | 1.08x | 42k |
| roll | A | 10.3 (2.1x) | 6/6 | 6/6 | 1.54x | 0.053 | 28k | 6/6 | 5/6 | 1.48x | 1.16x | 34k |
| roll | B | 6.7 (1.3x) | 6/6 | 6/6 | 1.54x | 0.081 | 18k | 6/6 | 5/6 | 1.48x | 1.16x | 22k |
| roll | C | 5.6 (1.1x) | 6/6 | 6/6 | 1.53x | 0.095 | 15k | 6/6 | 5/6 | 1.48x | 1.16x | 19k |
| emb | A | 11.9 (2.3x) | 6/6 | 3/6 | 1.27x | 0.022 | 67k | 6/6 | 2/6 | 1.22x | 1.08x | 89k |
| emb | B | 8.3 (1.5x) | 6/6 | 3/6 | 1.25x | 0.030 | 48k | 6/6 | 2/6 | 1.21x | 1.07x | 68k |
| emb | C | 7.2 (1.3x) | 6/6 | 3/6 | 1.22x | 0.031 | 45k | 6/6 | 2/6 | 1.19x | 1.07x | 60k |
| rand | A | 10.2 (2.0x) | 6/6 | 4/6 | 1.24x | 0.024 | 64k | 6/6 | 2/6 | 1.16x | 1.05x | 118k |
| rand | B | 6.6 (1.3x) | 6/6 | 4/6 | 1.24x | 0.036 | 42k | 6/6 | 2/6 | 1.16x | 1.04x | 91k |
| rand | C | 5.5 (1.1x) | 6/6 | 4/6 | 1.19x | 0.034 | 41k | 6/6 | 2/6 | 1.14x | 1.04x | 77k |
| kl64 | A | 15.2 (2.9x) | 5/6 | 6/6 | 1.73x | 0.048 | 37k | 6/6 | 6/6 | 1.69x | 1.17x | 50k |
| kl64 | B | 11.6 (2.2x) | 5/6 | 6/6 | 1.74x | 0.064 | 28k | 6/6 | 6/6 | 1.70x | 1.18x | 37k |
| kl64 | C | 10.5 (2.0x) | 6/6 | 6/6 | 1.53x | 0.051 | 29k | 6/6 | 6/6 | 1.53x | 1.16x | 36k |
| kl128 | A | 18.8 (3.6x) | 5/6 | 6/6 | 1.72x | 0.038 | 44k | 5/6 | 5/6 | 1.65x | 1.19x | 56k |
| kl128 | B | 15.2 (2.8x) | 5/6 | 6/6 | 1.72x | 0.047 | 36k | 5/6 | 5/6 | 1.62x | 1.19x | 46k |
| kl128 | C | 14.1 (2.6x) | 5/6 | 6/6 | 1.56x | 0.040 | 38k | 5/6 | 5/6 | 1.49x | 1.17x | 46k |
| embH | A | 12.0 (2.3x) | 6/6 | 4/6 | 1.40x | 0.033 | 38k | 6/6 | 3/6 | 1.35x | 1.14x | 47k |
| embH | B | 8.4 (1.6x) | 6/6 | 4/6 | 1.39x | 0.046 | 27k | 6/6 | 3/6 | 1.34x | 1.13x | 33k |
| embH | C | 7.3 (1.3x) | 6/6 | 4/6 | 1.32x | 0.044 | 25k | 6/6 | 3/6 | 1.31x | 1.13x | 29k |
| rand1 | A | 10.2 (2.0x) | 6/6 | 3/6 | 1.08x | 0.008 | 156k | 6/6 | 1/6 | 1.04x | 1.00x | 1282k |
| rand1 | B | 6.6 (1.3x) | 6/6 | 2/6 | 1.07x | 0.010 | 113k | 6/6 | 1/6 | 1.04x | 1.00x | 827k |
| rand1 | C | 5.5 (1.1x) | 6/6 | 2/6 | 1.06x | 0.010 | 104k | 6/6 | 1/6 | 1.04x | 1.00x | 686k |
| rand2 | A | 10.2 (2.0x) | 6/6 | 3/6 | 1.16x | 0.016 | 106k | 6/6 | 1/6 | 1.12x | 1.04x | 152k |
| rand2 | B | 6.6 (1.3x) | 6/6 | 2/6 | 1.14x | 0.022 | 77k | 6/6 | 1/6 | 1.09x | 1.02x | 163k |
| rand2 | C | 5.5 (1.1x) | 6/6 | 1/6 | 1.05x | 0.008 | 287k | 6/6 | 0/6 | 1.00x | 1.00x | never |

- BEFORE (s_ref, asym fit overhead 50.1 s mean, same controller over keep 0.5/0.33): pooled break-even 130k rows per table (pre-ICL only).
- BEFORE (s_ref, asym fit overhead 50.1 s mean, same controller over keep 0.5/0.33): pooled break-even 155k rows per table (re-run ICL costed).

| task (F) | roll cfg C: keep | f | eff. pre-ICL speedup | fit overhead s | saving ms/row (pre-ICL only) | break-even rows | saving ms/row (re-run ICL costed) | break-even rows | gate |
|---|---|---|---|---|---|---|---|---|---|
| adult (14) | 0.5 (tau 0.15) | 0.055 | 1.47x | 4.1 | 0.155 | 26k | 0.102 | 40k | P |
| bank_marketing (16) | 0.5 (tau 0.15) | 0.049 | 1.29x | 4.1 | 0.106 | 39k | 0.057 | 73k | P |
| credit_default (20) | 0.5 (tau 0.2) | 0.213 | 1.22x | 4.5 | 0.125 | 36k | -0.073 | never | P |
| phishing (30) | 0.5 (tau 0.3) | 0.021 | 1.88x | 5.5 | 0.455 | 12k | 0.435 | 13k | P |
| satimage (36) | 0.5 (tau 0.4) | 0.072 | 1.59x | 6.1 | 0.442 | 14k | 0.375 | 16k | P |
| spambase (57) | 0.5 (tau 0.6) | 0.066 | 1.85x | 9.1 | 0.878 | 10k | 0.814 | 11k | P |

## Fit overhead before / after (s, 1 thread)

Stock fit = one exact support pass: column stage (KV store) + row stage + ICL with one dummy query. Overhead columns are what the method adds on top: selection / column stage for 2048 pseudo-queries / row stage on pseudo-queries (full tokens + each kept ratio) / ridge fits (self-check fit + final fit per ratio) / self-check ICL (exact and all repaired pseudo-query sets in ONE pass against the 1536-row calibration context).

| task (F) | stock fit: col + row + ICL = total | BEFORE: selection / col / row / ridge / ICL = total | AFTER ref (cfg A): selection / col / row / ridge / ICL = total | AFTER roll (cfg A): selection / col / row / ridge / ICL = total | AFTER emb (cfg A): selection / col / row / ridge / ICL = total | AFTER kl64 (cfg A): selection / col / row / ridge / ICL = total | AFTER kl128 (cfg A): selection / col / row / ridge / ICL = total | AFTER roll, cfg C (keep 0.5 only, fixed alpha): selection / col / row / ridge / ICL = total (x stock) |
|---|---|---|---|---|---|---|---|---|
| adult (14) | 0.9 + 0.6 + 2.2 = 3.7 | 10.0 / 0.8 / 2.3 / 0.6 / 13.7 = 27.5 | 10.0 / 0.6 / 1.3 / 0.3 / 6.2 = 18.4 | 0.1 / 0.6 / 1.3 / 0.3 / 6.2 = 8.5 | 0.2 / 0.6 / 1.3 / 0.3 / 6.2 = 8.7 | 3.7 / 0.6 / 1.3 / 0.3 / 6.2 = 12.2 | 4.2 / 0.6 / 1.3 / 0.3 / 6.2 = 12.6 | 0.1 / 0.6 / 1.0 / 0.2 / 2.3 = 4.1 (1.11x) |
| bank_marketing (16) | 1.1 + 0.7 + 2.1 = 3.9 | 11.4 / 0.8 / 2.2 / 0.6 / 14.1 = 29.2 | 11.4 / 0.6 / 1.4 / 0.3 / 6.3 = 20.0 | 0.1 / 0.6 / 1.4 / 0.3 / 6.3 = 8.6 | 0.3 / 0.6 / 1.4 / 0.3 / 6.3 = 8.9 | 2.9 / 0.6 / 1.5 / 0.3 / 6.3 = 11.5 | 4.0 / 0.6 / 1.5 / 0.3 / 6.3 = 12.6 | 0.1 / 0.6 / 1.1 / 0.2 / 2.2 = 4.1 (1.06x) |
| credit_default (20) | 1.1 + 0.8 + 2.1 = 4.1 | 14.9 / 1.0 / 2.7 / 0.7 / 14.3 = 33.5 | 14.9 / 0.7 / 1.8 / 0.3 / 6.3 = 24.0 | 0.1 / 0.7 / 1.8 / 0.4 / 6.3 = 9.2 | 0.5 / 0.7 / 1.8 / 0.4 / 6.3 = 9.7 | 2.9 / 0.7 / 1.8 / 0.3 / 6.3 = 12.0 | 5.0 / 0.7 / 1.9 / 0.3 / 6.3 = 14.2 | 0.1 / 0.7 / 1.4 / 0.2 / 2.2 = 4.5 (1.10x) |
| phishing (30) | 1.8 + 1.4 + 2.1 = 5.3 | 24.8 / 1.7 / 4.0 / 0.6 / 12.9 = 44.0 | 24.8 / 1.2 / 2.5 / 0.3 / 6.4 = 35.2 | 0.1 / 1.2 / 2.4 / 0.3 / 6.4 = 10.5 | 1.2 / 1.2 / 2.4 / 0.3 / 6.4 = 11.5 | 3.8 / 1.2 / 2.5 / 0.3 / 6.4 = 14.2 | 7.7 / 1.2 / 2.5 / 0.3 / 6.4 = 18.1 | 0.1 / 1.2 / 1.9 / 0.2 / 2.1 = 5.5 (1.04x) |
| satimage (36) | 2.0 + 1.6 + 2.1 = 5.7 | 35.6 / 2.6 / 7.3 / 1.2 / 17.8 = 64.6 | 35.6 / 1.3 / 2.9 / 0.3 / 6.5 = 46.7 | 0.2 / 1.3 / 2.9 / 0.3 / 6.5 = 11.2 | 1.9 / 1.3 / 2.9 / 0.3 / 6.5 = 12.9 | 5.2 / 1.3 / 2.9 / 0.4 / 6.5 = 16.3 | 10.3 / 1.3 / 2.9 / 0.3 / 6.5 = 21.3 | 0.2 / 1.3 / 2.4 / 0.2 / 2.0 = 6.1 (1.07x) |
| spambase (57) | 3.3 + 2.9 + 2.1 = 8.3 | 74.7 / 3.7 / 7.4 / 0.8 / 15.6 = 102.0 | 74.7 / 2.4 / 4.8 / 0.4 / 6.1 = 88.3 | 0.3 / 2.4 / 4.7 / 0.3 / 6.1 = 13.8 | 6.3 / 2.4 / 4.6 / 0.3 / 6.1 = 19.7 | 11.4 / 2.4 / 4.6 / 0.3 / 6.1 = 24.8 | 20.4 / 2.4 / 4.7 / 0.3 / 6.1 = 33.9 | 0.3 / 2.4 / 3.9 / 0.2 / 2.4 = 9.1 (1.10x) |

Per-row costs (ms): adult: pre-ICL full 0.49, ICL query row 0.98; bank_marketing: pre-ICL full 0.47, ICL query row 1.00; credit_default: pre-ICL full 0.69, ICL query row 0.93; phishing: pre-ICL full 0.97, ICL query row 0.91; satimage: pre-ICL full 1.19, ICL query row 0.93; spambase: pre-ICL full 1.91, ICL query row 0.96

Sanity: {"sanity_cache_vs_joint_maxabs": [0.0, 0.0], "sanity_ref_vs_native_maxabs": 0.0}; explicit row pass vs native max abs: 8.5e-06, 8.3e-06, 1.1e-05, 9.1e-06, 1.2e-05, 1.1e-05

Self-check ICL as measured: exact + 1 repaired set (1024 query rows) 2.0-2.4 s; exact + 5 alphas of one ratio (3072 rows) 4.0 s; cfg A (5632 rows) is linearly interpolated from those two points. `asym` put 29 sets (14848 rows) in its pass.

## Recommendation

1. Use `roll` at keep 0.5 with fixed alpha (cfg C). It has the best speedup per second of fit time: (1.53 - 1) / 5.6 s = 0.095 per s, against 0.064 for `kl64` (cfg B) and 0.016 for `ref` (cfg A). 6/6 gate passes on dev, fit overhead about 1.1x a stock fit.
2. Break-even versus stock on these tasks: about 15k query rows per table on pre-ICL time (10k-39k per table), about 19k if re-run rows are charged their second ICL pass (11k-73k; never for credit_default). That is down from about 130k / 155k.
3. `kl64` (cfg B) is the option when keep 0.33 is wanted: 1.74x geo-mean pre-ICL under the plain controller but 5/6 gate passes (satimage KL 0.0207); with the ICL-aware rule it is 6/6 and 1.70x, break-even 37k rows. It costs about twice the fit of `roll`.
4. Honest size of the win: the ICL stage is untouched, so the geo-mean query speedup including ICL is 1.16x for `roll` (1.18x for `kl64` and `ref`).

## Checks

- `ref` rows reproduce `asym/res_x2.json` (same S, alpha, tau, f; e.g. adult keep 0.5: KL 0.0031, agreement 0.992, tau 0.1, f 0.027).
- Pipeline reference vs native model max abs prob difference 0.0; cached column stage vs joint pass 0.0; explicit row pass used for the attention maps vs native row stage <= 1.2e-5.
- Rollout order stability (top-k overlap at keep 0.5 with the set used here, minimum over 4 subsample seeds x {64, 256} rows, all 2048 rows, and 256 support rows of the exact pass): adult: 7/7; bank_marketing: 8/8; credit_default: 9/10; phishing: 15/15; satimage: 18/18; spambase: 28/28. The set is the same from support rows of the stock pass, so the score needs no extra pass.

## Caveats

- Development seed 101 only, 6 tasks, one split, 512 queries (0.2-point agreement granularity). Several Q2-without-cascade cells sit within 1-3 rows of the 98% line (`roll` 0.5: 2/6 with the sweep, 4/6 with fixed alpha).
- t_cheap/t_full is taken from `asym/res_main.json` (measured there for the `ref` subsets); it was not re-measured per score, on the assumption that cost depends on the token count only.
- `ref` scores and their wall-clock are reused from `cover/res_c.json`, not re-timed.
- All timings are single runs, 1 thread, on a 2-core machine shared with another job.
- `roll` time is an explicit separate row pass over 256 rows with attention capture; `kl64`/`kl128` times include re-processing the 1536-row ICL context (about 1.1-1.6 s that an ICL cache would share with the self-check pass).
- The self-check picks alpha and tau on the same 512 held-out support rows. Random control: 3 draws.
- Break-even uses per-row costs measured on 512-query batches (pre-ICL) and on the slope of batched ICL passes with a 2048-row context.

Files: `cf.py` (ref/attn/roll/emb/rand -> `res_dev.json`), `cf2.py` (kl64/kl128/embH -> `res_x.json`), `cf3.py` (2 extra random draws -> `res_r.json`), `stab.py` (`res_stab.json`), `report.py` -> `results.json`, `tables.md`; `assemble.py` builds this file from `HEAD.md` + `tables.md`.
