# Calibrated query-side pruning (dev seed 101, 6 tasks: adult, bank_marketing, credit_default, phishing, satimage, spambase)

Support side exact; query rows see only kept group tokens S (sensitivity order from armc scoring); repair fitted on support rows pushed through as pseudo-queries. Gate: agree>=98%, KL<=0.02, acc loss<=1pt.

## Headline (all numbers below are from this file's tables; dev seed 101 only)
- Query-only pruning needs the repair: Q0/Q1 pass 1-2/6 at keep 0.75 and 0/6 below. The ridge map (Q2) cuts mean KL 4-13x vs Q0 (13x at 0.75, 8x at 0.5) and passes 4/6, 3/6, 1/6, 1/6 at keep 0.75/0.5/0.33/0.25.
- Against symmetric pruning with the same S order (4/6, 2/6, 0/6): one extra pass at 0.5 and one at 0.33, lower mean KL (0.0107 vs 0.0139 at 0.5; 0.0192 vs 0.0320 at 0.33). Agreement or the 1-point accuracy limit, not KL, is still what fails (bank_marketing and credit_default never pass; credit_default at 0.75 has KL 0.0013 but loses 1.2 points).
- Specified controller on Q2: 6/6 real passes, but only 3/6 tables pruned (all at 0.75), mean keep 0.867, mean query pre-ICL speedup 1.14x. Self-check never accepted a cell that failed the real gate (0 of 3 accepted).
- Selection matters as much as correction: with a random S, Q2 passes 1/6 at 0.75 and 0/6 below.
- Q3 (2-fold cross-fit) passes 1/6 at 0.75 and 0/6 below, but that is a context-size artefact, not evidence about leakage (see Q3 note). The simple fit shows no sign of leak: mean real KL 0.0177 vs self-check 0.0211, real above 1.25x self-check in 1/24 Q2 cells.
- Extra, beyond the brief: a margin cascade on top of Q2 (re-run low-margin queries with full tokens) passes 6/6 at every ratio; re-run fraction 3.5% at keep 0.75 and 10% at keep 0.5. The same cascade without the repair map re-runs 45% / 96% of queries, so the map is what makes it pay.

Files: `asym.py` (arms Q0-Q3, self-check, timing; `res_main.json` sens S, `res_rand.json` random S), `asym_x.py` (same + margin cascade; `res_x2.json`, earlier run without the Q0 ablation in `res_x.json`), `report.py` -> `results.json`, `RESULTS.md`.

## Gate passes (of 6) ; mean KL ; mean agreement (min over tasks)

| arm | keep 0.75 | keep 0.5 | keep 0.33 | keep 0.25 |
|---|---|---|---|---|
| symmetric (res_c) | **4/6** ; 0.0041 ; 0.985 (0.963) | **2/6** ; 0.0139 ; 0.974 (0.961) | **0/6** ; 0.0320 ; 0.954 (0.938) | n/a | 
| Q0 query-only, no fix | **1/6** ; 0.0490 ; 0.964 (0.939) | **0/6** ; 0.0888 ; 0.951 (0.930) | **0/6** ; 0.1340 ; 0.931 (0.869) | **0/6** ; 0.1632 ; 0.916 (0.859) | 
| Q1 + mean shift | **2/6** ; 0.0380 ; 0.969 (0.943) | **0/6** ; 0.0798 ; 0.948 (0.914) | **0/6** ; 0.1285 ; 0.913 (0.863) | **0/6** ; 0.1492 ; 0.901 (0.844) | 
| Q2 + ridge map | **4/6** ; 0.0038 ; 0.988 (0.975) | **3/6** ; 0.0107 ; 0.980 (0.965) | **1/6** ; 0.0192 ; 0.965 (0.947) | **1/6** ; 0.0370 ; 0.950 (0.910) | 
| Q3 ridge, 2-fold cross-fit | **1/6** ; 0.1327 ; 0.921 (0.830) | **0/6** ; 0.2110 ; 0.899 (0.844) | **0/6** ; 0.5009 ; 0.668 (0.445) | **0/6** ; 0.4036 ; 0.717 (0.475) | 
| random S: Q0 (6 tasks) | **0/6** ; 0.1128 ; 0.938 (0.924) | **0/6** ; 0.1627 ; 0.894 (0.803) | **0/6** ; 0.1975 ; 0.907 (0.863) | **0/6** ; 0.3306 ; 0.755 (0.580) | 
| random S: Q2 (6 tasks) | **1/6** ; 0.0329 ; 0.971 (0.941) | **0/6** ; 0.0384 ; 0.958 (0.947) | **0/6** ; 0.0497 ; 0.951 (0.932) | **0/6** ; 0.1021 ; 0.926 (0.910) | 

## Q2 per task: real KL / agree / dacc(pt) / pass  [self-check KL / agree]

| task (F) | keep 0.75 | keep 0.5 | keep 0.33 | keep 0.25 |
|---|---|---|---|---|
| adult (14) | 0.0011 / 0.996 / +0.4 / P [0.0010 / 0.994] | 0.0031 / 0.992 / +0.4 / P [0.0047 / 0.979] | 0.0218 / 0.947 / -1.0 / F [0.0341 / 0.939] | 0.0634 / 0.910 / -1.6 / F [0.0718 / 0.912] | 
| bank_marketing (16) | 0.0118 / 0.975 / -0.6 / F [0.0104 / 0.984] | 0.0182 / 0.965 / -0.4 / F [0.0159 / 0.971] | 0.0174 / 0.955 / -0.6 / F [0.0178 / 0.971] | 0.0194 / 0.951 / -0.6 / F [0.0188 / 0.969] | 
| credit_default (20) | 0.0013 / 0.980 / -1.2 / F [0.0020 / 0.971] | 0.0052 / 0.971 / -0.6 / F [0.0076 / 0.943] | 0.0073 / 0.955 / -0.2 / F [0.0097 / 0.928] | 0.0147 / 0.945 / -2.0 / F [0.0238 / 0.889] | 
| phishing (30) | 0.0013 / 0.998 / +0.2 / P [0.0028 / 0.996] | 0.0072 / 0.994 / +0.6 / P [0.0123 / 0.982] | 0.0087 / 0.996 / +0.4 / P [0.0220 / 0.963] | 0.0188 / 0.988 / +0.0 / P [0.0295 / 0.963] | 
| satimage (36) | 0.0042 / 0.988 / -0.6 / P [0.0036 / 0.986] | 0.0167 / 0.982 / -0.6 / P [0.0112 / 0.975] | 0.0365 / 0.965 / -0.4 / F [0.0349 / 0.957] | 0.0621 / 0.951 / -2.0 / F [0.0532 / 0.949] | 
| spambase (57) | 0.0029 / 0.990 / -0.6 / P [0.0033 / 0.994] | 0.0136 / 0.975 / -0.2 / F [0.0150 / 0.977] | 0.0239 / 0.969 / -0.4 / F [0.0309 / 0.959] | 0.0437 / 0.953 / -1.2 / F [0.0690 / 0.949] | 

## Self-check (support-only) vs real queries

- Q0+Q1+Q2: n=72 cells, Spearman(self-check KL, real KL) = 0.978; Spearman(agreement) = 0.868; self-check accepts (KL<=0.01 & agree>=99%) 3 cells, of which 0 fail the real gate; 9 cells pass the real gate but are rejected by the self-check.
- Q2 only: n=24 cells, Spearman(self-check KL, real KL) = 0.952; Spearman(agreement) = 0.790; self-check accepts (KL<=0.01 & agree>=99%) 3 cells, of which 0 fail the real gate; 6 cells pass the real gate but are rejected by the self-check.
- Leak check for the simple Q2 fit (pseudo-queries were inside the column-stage context, real queries are not): mean real KL 0.0177 vs mean self-check KL 0.0211; real KL exceeds 1.25x self-check KL in 1/24 cells; mean agreement real 0.971 vs self-check 0.962.

## Controller: smallest keep ratio with self-check KL<=0.01 and agreement>=99% (else no pruning)

| arm | real gate passes | mean keep ratio | tables pruned | mean query pre-ICL speedup | chosen ratio per task |
|---|---|---|---|---|---|
| Q0 | 6/6 | 1.000 | 0/6 | 1.00x | 1.0, 1.0, 1.0, 1.0, 1.0, 1.0 |
| Q1 | 6/6 | 1.000 | 0/6 | 1.00x | 1.0, 1.0, 1.0, 1.0, 1.0, 1.0 |
| Q2 | 6/6 | 0.867 | 3/6 | 1.14x | 0.75, 1.0, 1.0, 0.75, 1.0, 0.75 |
| Q2 gate-mirror (KL<=0.02, agree>=98%), not the specified rule | 5/6 | 0.745 | 5/6 | 1.34x | 0.75, 0.75, 1.0, 0.5, 0.75, 0.75 |

## Query pre-ICL wall-clock, 512 queries, 1 thread, support KV cache present (s; speedup vs full)

| task (F) | full | keep 0.75 | keep 0.5 | keep 0.33 | keep 0.25 |
|---|---|---|---|---|---|
| adult (14) | 0.250 | 0.202 (1.23x) | 0.156 (1.60x) | 0.136 (1.83x) | 0.123 (2.02x) | 
| bank_marketing (16) | 0.243 | 0.194 (1.25x) | 0.177 (1.37x) | 0.119 (2.05x) | 0.113 (2.16x) | 
| credit_default (20) | 0.353 | 0.252 (1.40x) | 0.214 (1.65x) | 0.160 (2.21x) | 0.152 (2.32x) | 
| phishing (30) | 0.498 | 0.379 (1.31x) | 0.254 (1.96x) | 0.207 (2.40x) | 0.175 (2.85x) | 
| satimage (36) | 0.608 | 0.478 (1.27x) | 0.337 (1.80x) | 0.231 (2.63x) | 0.191 (3.17x) | 
| spambase (57) | 0.975 | 0.752 (1.30x) | 0.461 (2.11x) | 0.300 (3.25x) | 0.231 (4.23x) | 
| geo-mean speedup | 1.00x | 1.29x | 1.73x | 2.36x | 2.70x | 

## One-off fit overhead of calibration (s, 1 thread)

| task | S scoring (armc) | column stage for 2048 pseudo-queries | row stage full+4 ratios on pseudo-queries | ridge fits | self-check ICL | total | native support fit (col store) |
|---|---|---|---|---|---|---|---|
| adult | 10.0 | 0.8 | 2.3 | 0.6 | 13.7 | 27.5 | 0.9 |
| bank_marketing | 11.4 | 0.8 | 2.2 | 0.6 | 14.1 | 29.2 | 1.0 |
| credit_default | 14.9 | 1.0 | 2.7 | 0.7 | 14.3 | 33.5 | 1.1 |
| phishing | 24.8 | 1.7 | 4.0 | 0.6 | 12.9 | 44.0 | 1.6 |
| satimage | 35.6 | 2.6 | 7.3 | 1.2 | 17.8 | 64.6 | 2.1 |
| spambase | 74.7 | 3.7 | 7.4 | 0.8 | 15.6 | 102.0 | 3.1 |

## Margin cascade (6 tasks): queries whose pruned top-2 probability margin < tau are re-run with full tokens (exact)

tau per table/ratio = smallest grid value whose support-only self-check gives agreement>=99.5% and KL<=0.01 (tau=1.01 means "re-run everything"). Effective pre-ICL speedup = 1/(t_pruned/t_full + fraction re-run); the second ICL query pass for re-run rows is not costed.

| base arm | keep | real gate passes | mean agree (min) | mean KL | mean fraction re-run (self-check predicted) | tables with full fallback | geo-mean effective pre-ICL speedup |
|---|---|---|---|---|---|---|---|
| Q2 | 0.75 | 6/6 | 0.997 (0.990) | 0.0035 | 0.035 (0.038) | 0/6 | 1.24x |
| Q2 | 0.5 | 6/6 | 0.997 (0.992) | 0.0079 | 0.103 (0.115) | 0/6 | 1.49x |
| Q2 | 0.33 | 6/6 | 0.999 (0.996) | 0.0043 | 0.511 (0.523) | 2/6 | 1.14x |
| Q2 | 0.25 | 6/6 | 1.000 (1.000) | 0.0023 | 0.811 (0.811) | 4/6 | 0.87x |

Cascade controller on Q2 (per table: ratio with best self-check-predicted effective speedup, else none): real gate passes 6/6, geo-mean effective pre-ICL speedup 1.65x; choices: adult: 0.5 (tau 0.1, rerun 0.03) -> 1.53x; bank_marketing: 0.33 (tau 0.4, rerun 0.12) -> 1.63x; credit_default: 0.75 (tau 0.1, rerun 0.11) -> 1.22x; phishing: 0.33 (tau 0.6, rerun 0.06) -> 2.08x; satimage: 0.5 (tau 0.3, rerun 0.06) -> 1.63x; spambase: 0.5 (tau 0.4, rerun 0.04) -> 1.94x

| Q0 | 0.75 | 6/6 | 0.999 (0.994) | 0.0044 | 0.452 (0.448) | 2/6 | 0.86x |
| Q0 | 0.5 | 6/6 | 1.000 (1.000) | 0.0009 | 0.964 (0.971) | 5/6 | 0.65x |
| Q0 | 0.33 | 6/6 | 1.000 (0.998) | 0.0014 | 0.944 (0.957) | 5/6 | 0.73x |
| Q0 | 0.25 | 6/6 | 1.000 (1.000) | 0.0013 | 0.956 (0.962) | 4/6 | 0.75x |

Cascade controller on Q0 (per table: ratio with best self-check-predicted effective speedup, else none): real gate passes 6/6, geo-mean effective pre-ICL speedup 1.05x; choices: adult: 0.75 (tau 0.1, rerun 0.04) -> 1.18x; bank_marketing: none -> 1.00x; credit_default: none -> 1.00x; phishing: 0.75 (tau 0.8, rerun 0.28) -> 0.96x; satimage: none -> 1.00x; spambase: 0.75 (tau 0.4, rerun 0.06) -> 1.21x


Q3 note: cross-fitted pseudo-query embeddings use a half-size (1024-row) column context; relative shift of the full-token embeddings vs the full-context ones = adult 0.40, bank_marketing 0.56, credit_default 0.53, phishing 0.51, satimage 0.44, spambase 0.49.

Chosen ridge alpha (Q2) per task/ratio: adult: 1e-06,1e-05,0.0001,1e-05; bank_marketing: 0.001,0.0001,1e-05,0.0001; credit_default: 1e-05,1e-05,1e-06,1e-05; phishing: 1e-06,0.0001,1e-08,1e-08; satimage: 1e-05,1e-05,1e-06,1e-06; spambase: 0.001,1e-05,1e-05,0.001

## Caveats
- Development seed 101 only, 6 tasks, one split; agreement on 512 queries has a 0.2-point granularity, several cells sit within 1-3 rows of the 98% line.
- S order comes from armc's single-group-removal scoring (symmetric pruning objective, not the asymmetric one); its cost (10-75 s) dominates the fit overhead.
- Self-check uses a 1536-row ICL context and a W fitted on 1536 rows (deployment: 2048/2048), 512 held-out rows; Q2 self-check numbers are cross-selected over lambda (each half scored at the lambda chosen on the other half). Self-check ICL time covers all 4 ratios x 7 candidate corrections in one batch.
- Timings are single runs (median of 3 repeats) on a shared 2-core machine, 1 thread; they cover the query column+row stages only. The ICL stage is untouched, so end-to-end query speedup is smaller.
- Q3 is not a clean leak test: halving the column-stage context moves the full-token embeddings by 40-56% of their spread, so a map fitted there does not transfer. Leak evidence comes from the real-vs-self-check comparison above.
- Random-S check: one random draw per ratio (rng 4321), no repeats.
- Cascade: tau is chosen on the self-check at the lambda selected on the same 512 rows (mild optimism); re-run rows also need a second ICL query pass, which is not costed.

