# Group-token pruning (TabICLv2, dev seed 101, 6 tasks, N=2048, Q=512)

Gate: agreement >= 98%, KL(ref||arm) <= 0.02, accuracy loss <= 1 pt. `keep` = kept group tokens / G.
Speedup = median-of-3 pre-ICL (column+row) wall-clock, 1 thread, full / pruned (measured for the same token count).
`*` = timing contaminated: a foreign job started sharing the 2 cores at 15:46 (credit_default, phishing, spambase); summary medians use the 3 clean tasks only. Token-count model: speedup ~ (G+4)/(|S|+4).

## Arm A: greedy feature-complete set cover (pre-column pruning)

| task | F | S | RoPE | keep | KL | agree % | d-acc pt | gate | pre-ICL speedup |
|---|---|---|---|---|---|---|---|---|---|
| adult | 14 | cover>=1 | repack | 0.43 | 0.0594 | 93.4 | -1.17 | fail | 1.83x |
| adult | 14 | cover>=1 | orig | 0.43 | 0.0587 | 93.4 | -1.17 | fail | 1.83x |
| adult | 14 | cover>=2 | repack | 0.79 | 0.0052 | 98.6 | +0.59 | PASS | 1.19x |
| adult | 14 | cover>=2 | orig | 0.79 | 0.0053 | 98.4 | +0.78 | PASS | 1.19x |
| bank_marketing | 16 | cover>=1 | repack | 0.50 | 0.0954 | 93.0 | -1.95 | fail | 1.59x |
| bank_marketing | 16 | cover>=1 | orig | 0.50 | 0.0953 | 93.2 | -2.15 | fail | 1.59x |
| bank_marketing | 16 | cover>=2 | repack | 0.75 | 0.0068 | 96.3 | +0.20 | fail | 1.35x |
| bank_marketing | 16 | cover>=2 | orig | 0.75 | 0.0068 | 97.1 | -0.20 | fail | 1.35x |
| credit_default | 20 | cover>=1 | repack | 0.50 | 0.0139 | 92.8 | -0.59 | fail | 1.12x* |
| credit_default | 20 | cover>=1 | orig | 0.50 | 0.0139 | 93.0 | -0.39 | fail | 1.12x* |
| credit_default | 20 | cover>=2 | repack | 0.75 | 0.0033 | 94.1 | +0.39 | fail | 0.84x* |
| credit_default | 20 | cover>=2 | orig | 0.75 | 0.0033 | 94.5 | +0.00 | fail | 0.84x* |
| phishing | 30 | cover>=1 | repack | 0.47 | 0.1082 | 93.8 | -4.69 | fail | 2.02x* |
| phishing | 30 | cover>=1 | orig | 0.47 | 0.1076 | 93.9 | -4.49 | fail | 2.02x* |
| phishing | 30 | cover>=2 | repack | 0.77 | 0.0572 | 97.1 | -0.98 | fail | 0.62x* |
| phishing | 30 | cover>=2 | orig | 0.77 | 0.0580 | 97.3 | -0.78 | fail | 0.62x* |
| satimage | 36 | cover>=1 | repack | 0.50 | 0.0468 | 95.9 | -2.54 | fail | 2.02x |
| satimage | 36 | cover>=1 | orig | 0.50 | 0.0457 | 95.9 | -2.54 | fail | 2.02x |
| satimage | 36 | cover>=2 | repack | 0.75 | 0.0463 | 96.7 | -1.37 | fail | 1.27x |
| satimage | 36 | cover>=2 | orig | 0.75 | 0.0457 | 96.9 | -1.37 | fail | 1.27x |
| spambase | 57 | cover>=1 | repack | 0.49 | 0.0754 | 94.5 | -3.12 | fail | 1.97x* |
| spambase | 57 | cover>=1 | orig | 0.49 | 0.0757 | 94.5 | -3.12 | fail | 1.97x* |
| spambase | 57 | cover>=2 | repack | 0.75 | 0.0229 | 96.9 | -1.95 | fail | 2.33x* |
| spambase | 57 | cover>=2 | orig | 0.75 | 0.0234 | 96.9 | -1.95 | fail | 2.33x* |

## Arm B: random S (3 draws per ratio; re-packed RoPE)

| task | F | S | RoPE | keep | KL | agree % | d-acc pt | gate | pre-ICL speedup |
|---|---|---|---|---|---|---|---|---|---|
| adult | 14 | random0.75 | repack | 0.71 | 0.0479 | 95.7 | -2.73 | fail | 1.33x |
| adult | 14 | random0.75 | repack | 0.71 | 0.0303 | 95.1 | +0.20 | fail | 1.33x |
| adult | 14 | random0.75 | repack | 0.71 | 0.0079 | 96.9 | -0.39 | fail | 1.33x |
| adult | 14 | random0.5 | repack | 0.50 | 0.0601 | 94.1 | -3.12 | fail | 1.71x |
| adult | 14 | random0.5 | repack | 0.50 | 0.0126 | 96.7 | -0.59 | fail | 1.71x |
| adult | 14 | random0.5 | repack | 0.50 | 0.1054 | 89.1 | -1.56 | fail | 1.71x |
| adult | 14 | random0.33 | repack | 0.36 | 0.1748 | 84.8 | -5.86 | fail | 2.15x |
| adult | 14 | random0.33 | repack | 0.36 | 0.0610 | 93.4 | -1.56 | fail | 2.15x |
| adult | 14 | random0.33 | repack | 0.36 | 0.0351 | 94.5 | -0.78 | fail | 2.15x |
| bank_marketing | 16 | random0.75 | repack | 0.75 | 0.0052 | 98.0 | +0.78 | PASS | 1.37x |
| bank_marketing | 16 | random0.75 | repack | 0.75 | 0.0063 | 97.7 | -0.39 | fail | 1.37x |
| bank_marketing | 16 | random0.75 | repack | 0.75 | 0.0310 | 94.7 | -1.76 | fail | 1.37x |
| bank_marketing | 16 | random0.5 | repack | 0.50 | 0.0701 | 93.8 | -0.78 | fail | 1.80x |
| bank_marketing | 16 | random0.5 | repack | 0.50 | 0.0077 | 96.9 | +0.00 | fail | 1.80x |
| bank_marketing | 16 | random0.5 | repack | 0.50 | 0.0354 | 94.9 | -0.78 | fail | 1.80x |
| bank_marketing | 16 | random0.33 | repack | 0.31 | 0.0401 | 95.1 | -0.98 | fail | 2.43x |
| bank_marketing | 16 | random0.33 | repack | 0.31 | 0.0901 | 93.8 | -1.56 | fail | 2.43x |
| bank_marketing | 16 | random0.33 | repack | 0.31 | 0.0722 | 92.2 | -3.12 | fail | 2.43x |
| credit_default | 20 | random0.75 | repack | 0.75 | 0.0342 | 86.1 | -2.15 | fail | 0.85x* |
| credit_default | 20 | random0.75 | repack | 0.75 | 0.0091 | 96.5 | +0.39 | fail | 0.85x* |
| credit_default | 20 | random0.75 | repack | 0.75 | 0.0340 | 87.3 | -1.76 | fail | 0.85x* |
| credit_default | 20 | random0.5 | repack | 0.50 | 0.0126 | 94.9 | +1.17 | fail | 1.22x* |
| credit_default | 20 | random0.5 | repack | 0.50 | 0.0438 | 84.8 | -3.91 | fail | 1.22x* |
| credit_default | 20 | random0.5 | repack | 0.50 | 0.0069 | 94.5 | -0.39 | fail | 1.22x* |
| credit_default | 20 | random0.33 | repack | 0.35 | 0.0135 | 91.4 | -1.17 | fail | 2.92x* |
| credit_default | 20 | random0.33 | repack | 0.35 | 0.0194 | 93.0 | -1.56 | fail | 2.92x* |
| credit_default | 20 | random0.33 | repack | 0.35 | 0.0234 | 93.0 | -1.56 | fail | 2.92x* |
| phishing | 30 | random0.75 | repack | 0.73 | 0.0519 | 97.7 | -0.78 | fail | 0.65x* |
| phishing | 30 | random0.75 | repack | 0.73 | 0.0213 | 97.3 | -1.17 | fail | 0.65x* |
| phishing | 30 | random0.75 | repack | 0.73 | 0.0174 | 98.0 | -0.78 | PASS | 0.65x* |
| phishing | 30 | random0.5 | repack | 0.50 | 0.1138 | 93.0 | -4.30 | fail | 0.99x* |
| phishing | 30 | random0.5 | repack | 0.50 | 0.1141 | 90.2 | -5.86 | fail | 0.99x* |
| phishing | 30 | random0.5 | repack | 0.50 | 0.1030 | 94.7 | -2.93 | fail | 0.99x* |
| phishing | 30 | random0.33 | repack | 0.33 | 0.4389 | 77.7 | -19.53 | fail | 1.31x* |
| phishing | 30 | random0.33 | repack | 0.33 | 0.1698 | 90.6 | -7.03 | fail | 1.31x* |
| phishing | 30 | random0.33 | repack | 0.33 | 0.2114 | 86.9 | -9.96 | fail | 1.31x* |
| satimage | 36 | random0.75 | repack | 0.75 | 0.0166 | 97.9 | -0.98 | fail | 1.33x |
| satimage | 36 | random0.75 | repack | 0.75 | 0.0114 | 98.4 | -0.20 | PASS | 1.33x |
| satimage | 36 | random0.75 | repack | 0.75 | 0.0139 | 98.6 | -0.39 | PASS | 1.33x |
| satimage | 36 | random0.5 | repack | 0.50 | 0.0456 | 95.9 | -1.17 | fail | 1.97x |
| satimage | 36 | random0.5 | repack | 0.50 | 0.0356 | 96.7 | -0.78 | fail | 1.97x |
| satimage | 36 | random0.5 | repack | 0.50 | 0.0380 | 97.5 | -0.59 | fail | 1.97x |
| satimage | 36 | random0.33 | repack | 0.33 | 0.0601 | 95.7 | -1.37 | fail | 2.80x |
| satimage | 36 | random0.33 | repack | 0.33 | 0.0770 | 95.9 | -0.98 | fail | 2.80x |
| satimage | 36 | random0.33 | repack | 0.33 | 0.0495 | 95.9 | -1.17 | fail | 2.80x |
| spambase | 57 | random0.75 | repack | 0.75 | 0.0377 | 96.5 | -1.56 | fail | 2.53x* |
| spambase | 57 | random0.75 | repack | 0.75 | 0.0191 | 97.5 | -1.37 | fail | 2.53x* |
| spambase | 57 | random0.75 | repack | 0.75 | 0.0217 | 97.5 | -0.98 | fail | 2.53x* |
| spambase | 57 | random0.5 | repack | 0.49 | 0.0513 | 95.1 | -2.93 | fail | 2.05x* |
| spambase | 57 | random0.5 | repack | 0.49 | 0.0369 | 97.1 | -0.98 | fail | 2.05x* |
| spambase | 57 | random0.5 | repack | 0.49 | 0.0824 | 93.4 | -3.91 | fail | 2.05x* |
| spambase | 57 | random0.33 | repack | 0.33 | 0.1012 | 92.4 | -5.66 | fail | 3.03x* |
| spambase | 57 | random0.33 | repack | 0.33 | 0.1287 | 91.6 | -5.27 | fail | 3.03x* |
| spambase | 57 | random0.33 | repack | 0.33 | 0.1316 | 92.2 | -6.25 | fail | 3.03x* |

## Arm C: support-only sensitivity-selected S (re-packed RoPE)

| task | F | S | RoPE | keep | KL | agree % | d-acc pt | gate | pre-ICL speedup | self-check KL (256 held-out support rows) | self-check agree % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| adult | 14 | sens0.75 | repack | 0.71 | 0.0030 | 99.2 | -0.39 | PASS | 1.33x | 0.0013 | 99.2 |
| adult | 14 | sens0.5 | repack | 0.50 | 0.0059 | 99.0 | -0.59 | PASS | 1.71x | 0.0052 | 96.9 |
| adult | 14 | sens0.33 | repack | 0.36 | 0.0261 | 94.3 | -2.15 | fail | 2.15x | 0.0330 | 95.3 |
| bank_marketing | 16 | sens0.75 | repack | 0.75 | 0.0038 | 97.9 | -0.20 | fail | 1.37x | 0.0040 | 98.8 |
| bank_marketing | 16 | sens0.5 | repack | 0.50 | 0.0167 | 96.1 | -0.39 | fail | 1.80x | 0.0215 | 96.9 |
| bank_marketing | 16 | sens0.33 | repack | 0.31 | 0.0223 | 93.8 | -1.17 | fail | 2.43x | 0.0332 | 94.9 |
| credit_default | 20 | sens0.75 | repack | 0.75 | 0.0028 | 96.3 | -0.98 | fail | 0.85x* | 0.0016 | 97.7 |
| credit_default | 20 | sens0.5 | repack | 0.50 | 0.0082 | 96.5 | -0.78 | fail | 1.22x* | 0.0066 | 94.9 |
| credit_default | 20 | sens0.33 | repack | 0.35 | 0.0165 | 94.7 | +0.20 | fail | 2.92x* | 0.0151 | 88.7 |
| phishing | 30 | sens0.75 | repack | 0.73 | 0.0032 | 99.8 | +0.20 | PASS | 0.65x* | 0.0014 | 99.6 |
| phishing | 30 | sens0.5 | repack | 0.50 | 0.0117 | 98.8 | +0.00 | PASS | 0.99x* | 0.0152 | 98.0 |
| phishing | 30 | sens0.33 | repack | 0.33 | 0.0363 | 97.5 | -0.59 | fail | 1.31x* | 0.0412 | 96.1 |
| satimage | 36 | sens0.75 | repack | 0.75 | 0.0088 | 98.8 | -0.59 | PASS | 1.33x | 0.0074 | 97.3 |
| satimage | 36 | sens0.5 | repack | 0.50 | 0.0258 | 96.3 | -0.98 | fail | 1.97x | 0.0234 | 97.3 |
| satimage | 36 | sens0.33 | repack | 0.33 | 0.0621 | 95.5 | -0.78 | fail | 2.80x | 0.0576 | 93.8 |
| spambase | 57 | sens0.75 | repack | 0.75 | 0.0028 | 99.0 | -0.59 | PASS | 2.53x* | 0.0034 | 100.0 |
| spambase | 57 | sens0.5 | repack | 0.49 | 0.0153 | 97.7 | +0.00 | fail | 2.05x* | 0.0108 | 99.6 |
| spambase | 57 | sens0.33 | repack | 0.33 | 0.0286 | 96.7 | -0.20 | fail | 3.03x* | 0.0230 | 98.4 |

## Arm D: late average-merge of k adjacent group tokens (column stage on all groups; row-stage-only saving)

D(i) late *drop* is bit-identical to pre-column pruning (column stage is per-group independent; check.py maxdiff 0), so arms A-C already are its fidelity numbers.

| task | F | S | RoPE | keep | KL | agree % | d-acc pt | gate | pre-ICL speedup |
|---|---|---|---|---|---|---|---|---|---|
| adult | 14 | merge2 | repack | 0.50 | 0.0098 | 97.3 | +0.39 | fail | 1.22x |
| adult | 14 | merge3 | repack | 0.36 | 0.0140 | 96.7 | +0.20 | fail | 1.27x |
| bank_marketing | 16 | merge2 | repack | 0.50 | 0.0125 | 95.3 | -0.78 | fail | 1.20x |
| bank_marketing | 16 | merge3 | repack | 0.38 | 0.0196 | 96.1 | -0.39 | fail | 1.29x |
| credit_default | 20 | merge2 | repack | 0.50 | 0.0101 | 94.1 | +0.39 | fail | 1.51x* |
| credit_default | 20 | merge3 | repack | 0.35 | 0.0121 | 94.7 | +0.59 | fail | 1.59x* |
| phishing | 30 | merge2 | repack | 0.50 | 0.0122 | 98.0 | -0.39 | PASS | 0.64x* |
| phishing | 30 | merge3 | repack | 0.33 | 0.0225 | 97.7 | -1.17 | fail | 0.68x* |
| satimage | 36 | merge2 | repack | 0.50 | 0.0336 | 97.3 | -0.78 | fail | 1.24x |
| satimage | 36 | merge3 | repack | 0.33 | 0.0647 | 95.1 | -2.34 | fail | 1.43x |
| spambase | 57 | merge2 | repack | 0.51 | 0.0219 | 97.9 | -0.98 | fail | 1.15x* |
| spambase | 57 | merge3 | repack | 0.33 | 0.0308 | 97.3 | -0.39 | fail | 1.24x* |

## Summary (tasks passing gate / median KL / worst agreement / median speedup)

| arm | variant | mean keep | pass | median KL | max KL | min agree % | median pre-ICL speedup |
|---|---|---|---|---|---|---|---|
| A | cover>=1/repack | 0.48 | 0/6 | 0.0674 | 0.1082 | 92.8 | 1.83x |
| A | cover>=1/orig | 0.48 | 0/6 | 0.0672 | 0.1076 | 93.0 | 1.83x |
| A | cover>=2/repack | 0.76 | 1/6 | 0.0149 | 0.0572 | 94.1 | 1.27x |
| A | cover>=2/orig | 0.76 | 1/6 | 0.0151 | 0.0580 | 94.5 | 1.27x |
| B | random0.75 | 0.74 | 4/18 | 0.0202 | 0.0519 | 86.1 | 1.33x |
| B | random0.5 | 0.50 | 0/18 | 0.0447 | 0.1141 | 84.8 | 1.8x |
| B | random0.33 | 0.34 | 0/18 | 0.0746 | 0.4389 | 77.7 | 2.43x |
| C | sens0.75 | 0.74 | 4/6 | 0.0031 | 0.0088 | 96.3 | 1.33x |
| C | sens0.5 | 0.50 | 2/6 | 0.0135 | 0.0258 | 96.1 | 1.8x |
| C | sens0.33 | 0.34 | 0/6 | 0.0274 | 0.0621 | 93.8 | 2.43x |
| D | merge2 | 0.50 | 1/6 | 0.0123 | 0.0336 | 94.1 | 1.22x |
| D | merge3 | 0.35 | 0/6 | 0.0211 | 0.0647 | 94.7 | 1.29x |

## Does the support-only self-check predict real-query fidelity?

48 (task, S) pairs (sens 3 ratios, covers, one random draw per ratio): Spearman 0.97, Pearson(log KL) 0.98, median real/self-check KL ratio 1.07.

- accept if self-check KL <= 0.005: accepted&gate-pass 4, accepted&gate-FAIL 3, rejected&pass 4, rejected&fail 37
- accept if self-check KL <= 0.01: accepted&gate-pass 7, accepted&gate-FAIL 5, rejected&pass 1, rejected&fail 35
- accept if self-check KL <= 0.02: accepted&gate-pass 8, accepted&gate-FAIL 11, rejected&pass 0, rejected&fail 29

Self-gated rule (per task pick the smallest sens keep ratio with self-check KL <= tau, else no pruning):

- tau=0.005: gate pass 4/6 tasks, mean keep 0.78; choices adult:sens0.75, bank_marketing:sens0.75(FAIL), credit_default:sens0.75(FAIL), phishing:sens0.75, satimage:full, spambase:sens0.75
- tau=0.01: gate pass 4/6 tasks, mean keep 0.66; choices adult:sens0.5, bank_marketing:sens0.75(FAIL), credit_default:sens0.5(FAIL), phishing:sens0.75, satimage:sens0.75, spambase:sens0.75

Agreement (the binding gate criterion): Spearman(self-check agree, real agree) = 0.84 over the same 48 pairs (self-check has only 256 rows -> 0.4 pt resolution).

- accept if self-check KL <= 0.01 AND self-check agreement >= 0.98: accepted&gate-pass 3, accepted&gate-FAIL 2, rejected&pass 5, rejected&fail 38
  - self-gated arm C with this rule: gate pass 5/6 tasks, mean keep 0.83; adult:sens0.75, bank_marketing:sens0.75(FAIL), credit_default:full, phishing:sens0.75, satimage:full, spambase:sens0.75
- accept if self-check KL <= 0.01 AND self-check agreement >= 0.99: accepted&gate-pass 3, accepted&gate-FAIL 0, rejected&pass 5, rejected&fail 40
  - self-gated arm C with this rule: gate pass 6/6 tasks, mean keep 0.87; adult:sens0.75, bank_marketing:full, credit_default:full, phishing:sens0.75, satimage:full, spambase:sens0.75
- accept if self-check KL <= 0.005 AND self-check agreement >= 0.99: accepted&gate-pass 3, accepted&gate-FAIL 0, rejected&pass 5, rejected&fail 40
  - self-gated arm C with this rule: gate pass 6/6 tasks, mean keep 0.87; adult:sens0.75, bank_marketing:full, credit_default:full, phishing:sens0.75, satimage:full, spambase:sens0.75

## Refinement probe: proportional attention (+log(G/|S|) bias on kept group-token keys in all 3 row blocks)

| task | F | S | keep | KL plain | KL +prop | agree % plain | agree % +prop | gate +prop |
|---|---|---|---|---|---|---|---|---|
| adult | 14 | sens0.75+prop | 0.71 | 0.0030 | 0.0036 | 99.2 | 97.9 | fail |
| adult | 14 | sens0.5+prop | 0.50 | 0.0059 | 0.0067 | 99.0 | 98.6 | PASS |
| adult | 14 | sens0.33+prop | 0.36 | 0.0261 | 0.0254 | 94.3 | 94.7 | fail |
| adult | 14 | cover>=2+prop | 0.79 | 0.0052 | 0.0053 | 98.6 | 98.6 | PASS |
| adult | 14 | merge2+prop | 0.50 | 0.0098 | 0.0103 | 97.3 | 97.9 | fail |
| bank_marketing | 16 | sens0.75+prop | 0.75 | 0.0038 | 0.0038 | 97.9 | 98.0 | PASS |
| bank_marketing | 16 | sens0.5+prop | 0.50 | 0.0167 | 0.0163 | 96.1 | 95.5 | fail |
| bank_marketing | 16 | sens0.33+prop | 0.31 | 0.0223 | 0.0233 | 93.8 | 93.8 | fail |
| bank_marketing | 16 | cover>=2+prop | 0.75 | 0.0068 | 0.0071 | 96.3 | 96.3 | fail |
| bank_marketing | 16 | merge2+prop | 0.50 | 0.0125 | 0.0113 | 95.3 | 96.3 | fail |
| credit_default | 20 | sens0.75+prop | 0.75 | 0.0028 | 0.0023 | 96.3 | 97.3 | fail |
| credit_default | 20 | sens0.5+prop | 0.50 | 0.0082 | 0.0086 | 96.5 | 96.3 | fail |
| credit_default | 20 | sens0.33+prop | 0.35 | 0.0165 | 0.0164 | 94.7 | 94.3 | fail |
| credit_default | 20 | cover>=2+prop | 0.75 | 0.0033 | 0.0031 | 94.1 | 94.9 | fail |
| credit_default | 20 | merge2+prop | 0.50 | 0.0101 | 0.0094 | 94.1 | 94.5 | fail |
| phishing | 30 | sens0.75+prop | 0.73 | 0.0032 | 0.0037 | 99.8 | 99.6 | PASS |
| phishing | 30 | sens0.5+prop | 0.50 | 0.0117 | 0.0137 | 98.8 | 98.2 | PASS |
| phishing | 30 | sens0.33+prop | 0.33 | 0.0363 | 0.0370 | 97.5 | 97.3 | fail |
| phishing | 30 | cover>=2+prop | 0.77 | 0.0572 | 0.0485 | 97.1 | 97.3 | fail |
| phishing | 30 | merge2+prop | 0.50 | 0.0122 | 0.0098 | 98.0 | 97.7 | fail |
| satimage | 36 | sens0.75+prop | 0.75 | 0.0088 | 0.0089 | 98.8 | 98.6 | PASS |
| satimage | 36 | sens0.5+prop | 0.50 | 0.0258 | 0.0276 | 96.3 | 96.3 | fail |
| satimage | 36 | sens0.33+prop | 0.33 | 0.0621 | 0.0670 | 95.5 | 95.5 | fail |
| satimage | 36 | cover>=2+prop | 0.75 | 0.0463 | 0.0473 | 96.7 | 96.9 | fail |
| satimage | 36 | merge2+prop | 0.50 | 0.0336 | 0.0337 | 97.3 | 97.3 | fail |
| spambase | 57 | sens0.75+prop | 0.75 | 0.0028 | 0.0035 | 99.0 | 99.0 | PASS |
| spambase | 57 | sens0.5+prop | 0.49 | 0.0153 | 0.0173 | 97.7 | 97.9 | fail |
| spambase | 57 | sens0.33+prop | 0.33 | 0.0286 | 0.0306 | 96.7 | 96.1 | fail |
| spambase | 57 | cover>=2+prop | 0.75 | 0.0229 | 0.0225 | 96.9 | 97.3 | fail |
| spambase | 57 | merge2+prop | 0.51 | 0.0219 | 0.0203 | 97.9 | 97.9 | fail |

| variant | pass | median KL | min agree % |
|---|---|---|---|
| sens0.75+prop | 4/6 | 0.0036 | 97.3 |
| sens0.5+prop | 2/6 | 0.0150 | 95.5 |
| sens0.33+prop | 0/6 | 0.0280 | 93.8 |
| cover>=2+prop | 1/6 | 0.0148 | 94.9 |
| merge2+prop | 0/6 | 0.0108 | 94.5 |

## Timing detail (median of 3, seconds, 1 thread): pre-ICL = column + row

| task | F | variant | tokens | col s | row s | pre-ICL s | speedup |
|---|---|---|---|---|---|---|---|
| satimage | 36 | full | 36 | 2.52 | 2.07 | 4.60 | 1.00x |
| satimage | 36 | cover>=1 | 18 | 1.31 | 0.94 | 2.28 | 2.02x |
| satimage | 36 | cover>=2 | 27 | 1.95 | 1.68 | 3.63 | 1.27x |
| satimage | 36 | 0.75 | 27 | 1.90 | 1.57 | 3.45 | 1.33x |
| satimage | 36 | 0.5 | 18 | 1.34 | 0.97 | 2.33 | 1.97x |
| satimage | 36 | 0.33 | 12 | 0.96 | 0.66 | 1.64 | 2.80x |
| satimage | 36 | merge2 | 18 | 2.58 | 1.13 | 3.72 | 1.24x |
| satimage | 36 | merge3 | 12 | 2.50 | 0.69 | 3.21 | 1.43x |
| spambase | 57 | full | 57 | 5.44 | 9.00 | 14.57 | 1.00x* |
| spambase | 57 | cover>=1 | 28 | 4.32 | 3.08 | 7.41 | 1.97x* |
| spambase | 57 | cover>=2 | 43 | 3.32 | 2.94 | 6.25 | 2.33x* |
| spambase | 57 | 0.75 | 43 | 3.11 | 2.65 | 5.76 | 2.53x* |
| spambase | 57 | 0.5 | 28 | 4.03 | 3.07 | 7.11 | 2.05x* |
| spambase | 57 | 0.33 | 19 | 2.75 | 2.11 | 4.80 | 3.03x* |
| spambase | 57 | merge2 | 29 | 9.44 | 3.21 | 12.65 | 1.15x* |
| spambase | 57 | merge3 | 19 | 9.46 | 2.40 | 11.80 | 1.24x* |
| adult | 14 | full | 14 | 1.12 | 0.77 | 1.89 | 1.00x |
| adult | 14 | cover>=1 | 6 | 0.57 | 0.46 | 1.03 | 1.83x |
| adult | 14 | cover>=2 | 11 | 0.91 | 0.69 | 1.59 | 1.19x |
| adult | 14 | 0.75 | 10 | 0.78 | 0.65 | 1.42 | 1.33x |
| adult | 14 | 0.5 | 7 | 0.61 | 0.50 | 1.11 | 1.71x |
| adult | 14 | 0.33 | 5 | 0.48 | 0.40 | 0.88 | 2.15x |
| adult | 14 | merge2 | 7 | 1.04 | 0.51 | 1.54 | 1.22x |
| adult | 14 | merge3 | 5 | 1.06 | 0.43 | 1.49 | 1.27x |
| bank_marketing | 16 | full | 16 | 1.19 | 0.87 | 2.07 | 1.00x |
| bank_marketing | 16 | cover>=1 | 8 | 0.73 | 0.55 | 1.30 | 1.59x |
| bank_marketing | 16 | cover>=2 | 12 | 0.91 | 0.61 | 1.53 | 1.35x |
| bank_marketing | 16 | 0.75 | 12 | 0.94 | 0.57 | 1.51 | 1.37x |
| bank_marketing | 16 | 0.5 | 8 | 0.64 | 0.51 | 1.15 | 1.80x |
| bank_marketing | 16 | 0.33 | 5 | 0.47 | 0.38 | 0.85 | 2.43x |
| bank_marketing | 16 | merge2 | 8 | 1.17 | 0.55 | 1.72 | 1.20x |
| bank_marketing | 16 | merge3 | 6 | 1.14 | 0.46 | 1.60 | 1.29x |
| credit_default | 20 | full | 20 | 1.42 | 2.07 | 3.49 | 1.00x* |
| credit_default | 20 | cover>=1 | 10 | 1.65 | 1.48 | 3.12 | 1.12x* |
| credit_default | 20 | cover>=2 | 15 | 2.37 | 1.72 | 4.14 | 0.84x* |
| credit_default | 20 | 0.75 | 15 | 2.41 | 1.74 | 4.11 | 0.85x* |
| credit_default | 20 | 0.5 | 10 | 1.55 | 1.31 | 2.86 | 1.22x* |
| credit_default | 20 | 0.33 | 7 | 0.66 | 0.54 | 1.20 | 2.92x* |
| credit_default | 20 | merge2 | 10 | 1.58 | 0.71 | 2.31 | 1.51x* |
| credit_default | 20 | merge3 | 7 | 1.61 | 0.52 | 2.20 | 1.59x* |
| phishing | 30 | full | 30 | 2.09 | 1.68 | 3.81 | 1.00x* |
| phishing | 30 | cover>=1 | 14 | 1.04 | 0.76 | 1.89 | 2.02x* |
| phishing | 30 | cover>=2 | 23 | 3.46 | 2.87 | 6.17 | 0.62x* |
| phishing | 30 | 0.75 | 22 | 3.20 | 2.65 | 5.87 | 0.65x* |
| phishing | 30 | 0.5 | 15 | 2.24 | 1.67 | 3.85 | 0.99x* |
| phishing | 30 | 0.33 | 10 | 1.47 | 1.34 | 2.91 | 1.31x* |
| phishing | 30 | merge2 | 15 | 4.09 | 1.85 | 5.93 | 0.64x* |
| phishing | 30 | merge3 | 10 | 4.25 | 1.42 | 5.56 | 0.68x* |

## Notes, bugs, caveats

- **Exactness check** (`check.py`): S = all groups reproduces `h.native_logits` with max prob diff 0.0 for both RoPE
  conventions and for the late-drop path (adult, satimage).
- **Actual grouping** in `embedding.py` is group j = columns (j+1, j+2, j+4) mod F (same structure as the brief's
  j, j+1, j+3 up to a shift); covers were computed from the real membership.
- **Pre-column pruning == late drop** in outputs (maxdiff 0.0): the column set-transformer treats every group token
  independently, so dropping before or after the column stage gives identical logits; only the cost differs.
  Hence D(i) fidelity = arms A-C, and D only adds the average-merge variant.
- **RoPE convention is irrelevant**: original positions vs re-packed differ by < 0.001 KL / <= 0.8 pt agreement.
- **The binding criterion is class agreement, not KL.** Several arms have KL well under 0.02 but 94-97.9 % agreement
  (credit_default: KL 0.003 at keep 0.75 with 96.3 % agreement). 512 queries -> 98 % means <= 10 flips.
- **Arm C deviations**: single-group-removal scores were computed ONCE (no re-scoring), on a 512-row sub-context
  (+256 pseudo-queries) for speed; the reported self-check KL/agreement is on the full 1792/256 support split.
  Whole arm: 7.4 min on one core (while the other core ran arms A/B/D).
- **Timing**: only pre-ICL stages are timed. The ICL stage (untouched) is roughly half of the end-to-end forward,
  so end-to-end speedup is about half the pre-ICL gain. Fixed overhead: the column stage also embeds the 4 CLS
  placeholder slots, so cost scales with (|S|+4)/(G+4), not |S|/G. Late merge only saves the row stage.
  credit_default / phishing / spambase timings were taken while a foreign job (`asym.py`, another builder) shared
  the two cores and are unreliable (flagged `*`).
- Dev seed 101 only; seeds 202/303 untouched. Nothing here is confirmed.
- **Proportional-attention probe** (`prop.py`, added after the planned arms): adding log(G/|S|) to kept-token keys
  in the row stage is neutral (some tasks +0.2 pt agreement, others -1.3 pt); it does not rescue pruning.
- **Exact by-product** (`clsskip.py`, adult only, measured under CPU contention): the column stage embeds the 4
  reserved CLS placeholder slots (-100 padding) that the row stage then overwrites with the learned CLS tokens.
  Skipping them (`reserve_cls_tokens=0` for the column call, zero-pad afterwards) gives max prob diff 0.0 and a
  column-stage time of 1.22 s vs 1.70 s on adult (expected gain (G+4)/G: 1.29x at F=14, 1.07x at F=57).

## Verdict

Group-token pruning as hypothesised does NOT hold: the three tokens covering a column are not redundant.
Feature-complete covers fail everywhere at keep ~0.48 and pass 1/6 at keep ~0.76; random subsets pass 4/18 at 0.75
and 0/36 below. Support-only sensitivity selection is far better than random/cover (median KL 0.003 vs 0.020 at
keep 0.75) but still passes only 4/6 tasks at 0.75, 2/6 at 0.5, 0/6 at 0.33, for a pre-ICL speedup of only
~1.3x / ~1.7-2.0x / ~2.2-2.8x (clean tasks) and about half of that end to end.
The support-only self-check tracks real-query KL very well (Spearman 0.97, ratio ~1.07) but predicts the binding
agreement criterion less sharply (Spearman 0.84, 256 rows); a conservative rule (self-check KL <= 0.01 and
agreement >= 99 %) accepts nothing that fails the gate, but then prunes only 3/6 tasks (mean keep 0.87).

