| cell | F | N | arrays == builder npz | exact == cached exact | f | disagree | KL | gate | measured two-pass | builder formula | pre-ICL mine / builder | c mine / builder | stock fit s (mine) | overhead s (my run) | saving ms/query | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| extra_sdss-n1024 | 11 | 1024 | True | 0.0e+00 | 0.020 | 0.0039 | 0.0123 | P | **1.03x** | 1.63x | 1.31 / 3.04 | 0.75 / 0.31 | 1.2 | 1.5 | +0.035 | 42,497 |
| adult_s202 | 14 | 2048 | True | 0.0e+00 | 0.010 | 0.0117 | 0.0029 | P | **1.11x** | 1.12x | 1.39 / 1.50 | 0.71 / 0.65 | 3.3 | 3.6 | +0.153 | 23,796 |
| adult_s303 | 14 | 2048 | True | 0.0e+00 | 0.035 | 0.0059 | 0.0025 | P | **1.03x** | 1.09x | 1.37 / 1.34 | 0.70 / 0.71 | 3.6 | 3.9 | +0.039 | 100,512 |
| bank_marketing_s202 | 16 | 2048 | True | 0.0e+00 | 0.135 | 0.0020 | 0.0059 | P | **0.83x** | 0.99x | 1.17 / 1.22 | 0.72 / 0.68 | 3.7 | 4.0 | -0.287 | never |
| bank_marketing_s303 | 16 | 2048 | True | 0.0e+00 | 0.039 | 0.0039 | 0.0046 | P | **0.98x** | 1.09x | 1.42 / 1.37 | 0.67 / 0.69 | 3.8 | 4.0 | -0.025 | never |
| extra_shoppers-n1024 | 17 | 1024 | True | 0.0e+00 | 0.021 | 0.0039 | 0.0036 | P | **1.01x** | 1.28x | 1.41 / 1.55 | 0.69 / 0.62 | 1.5 | 1.8 | +0.011 | 165,588 |
| credit_default_s202 | 20 | 2048 | True | 0.0e+00 | 0.080 | 0.0117 | 0.0026 | P | **0.98x** | 1.21x | 1.50 / 1.52 | 0.58 / 0.58 | 4.1 | 4.6 | -0.036 | never |
| credit_default_s303 | 20 | 2048 | True | 0.0e+00 | 0.160 | 0.0059 | 0.0034 | P | **1.15x** | 1.03x | 1.30 / 1.35 | 0.61 / 0.58 | 3.7 | 4.2 | +0.235 | 17,926 |
| extra_coupon-n1024 | 24 | 1024 | True | 0.0e+00 | 0.160 | 0.0098 | 0.0049 | P | **1.01x** | 1.58x | 1.37 / 2.24 | 0.57 / 0.29 | 2.0 | 2.2 | +0.016 | 137,980 |
| phishing_s202 | 30 | 2048 | True | 0.0e+00 | 0.016 | 0.0020 | 0.0041 | P | **1.25x** | 1.34x | 1.61 / 1.69 | 0.61 / 0.58 | 5.1 | 5.6 | +0.401 | 13,906 |
| phishing_s303 | 30 | 2048 | True | 0.0e+00 | 0.002 | 0.0156 | 0.0099 | P | **1.23x** | 1.45x | 1.72 / 1.88 | 0.58 / 0.53 | 5.0 | 5.6 | +0.366 | 15,243 |
| extra_students-n1024 | 36 | 1024 | True | 0.0e+00 | 0.117 | 0.0156 | 0.0084 | P | **1.24x** | 1.21x | 1.55 / 1.46 | 0.53 / 0.57 | 2.5 | 2.9 | +0.395 | 7,243 |
| satimage_s202 | 36 | 2048 | True | 0.0e+00 | 0.158 | 0.0000 | 0.0065 | P | **1.14x** | 1.85x | 1.45 / 2.54 | 0.53 / 0.24 | 5.4 | 6.1 | +0.285 | 21,403 |
| satimage_s303 | 36 | 2048 | True | 0.0e+00 | 0.215 | 0.0020 | 0.0052 | P | **0.94x** | 1.03x | 1.29 / 1.31 | 0.56 / 0.55 | 5.8 | 6.3 | -0.139 | never |
| extra_covertype-n2048 | 54 | 2048 | True | 0.0e+00 | 0.006 | 0.0059 | 0.0014 | P | **1.37x** | 1.38x | 1.82 / 1.68 | 0.54 / 0.59 | 7.1 | 8.0 | +0.779 | 10,333 |
| spambase_s202 | 57 | 2048 | True | 0.0e+00 | 0.084 | 0.0000 | 0.0046 | P | **1.19x** | 1.83x | 1.58 / 2.64 | 0.55 / 0.29 | 7.3 | 7.6 | +0.457 | 16,607 |
| spambase_s303 | 57 | 2048 | True | 0.0e+00 | 0.033 | 0.0020 | 0.0089 | P | **1.45x** | 2.28x | 2.09 / 3.16 | 0.45 / 0.28 | 7.6 | 7.8 | +0.883 | 8,867 |
| extra_splice-n2048 | 60 | 2048 | True | 0.0e+00 | 0.002 | 0.0039 | 0.0024 | P | **1.31x** | 1.41x | 1.76 / 1.77 | 0.57 / 0.56 | 8.5 | 9.7 | +0.712 | 13,613 |

ALL 18 cells: measured two-pass geo-mean **1.11x** (min 0.83, median 1.13, max 1.45); builder formula 1.34x; builder higher in 16/18; cells < 1.0: 4, < 1.05: 8; pre-ICL measured 1.49x (max 2.09) vs builder 1.77x (max 3.16); stock fit mine mean 4.5 s, overhead mean 5.0 s (ratio 1.10); break-even median 17,267 rows over 14 cells (min 7,243, max 165,588), never in 4; ICL share of exact query cost mean 0.51; all arrays reproduce: True; exact vs native maxabs: [('extra_splice-n2048', 0.0)]

| width band | cells | measured two-pass (geo-mean, min-max) | builder formula | measured pre-ICL only | builder pre-ICL | mean f | ICL share | gate pass | break-even rows (median) |
|---|---|---|---|---|---|---|---|---|---|
| F <= 24 | 9 | **1.01x** (0.83-1.15) | 1.21x | 1.36x | 1.61x | 0.073 | 0.60 | 9/9 | 71,504 (never in 3) |
| F 30-36 | 5 | **1.16x** (0.94-1.25) | 1.35x | 1.52x | 1.73x | 0.102 | 0.46 | 5/5 | 14,575 (never in 1) |
| F >= 54 | 4 | **1.33x** (1.19-1.45) | 1.69x | 1.80x | 2.23x | 0.031 | 0.36 | 4/4 | 11,973 |
| all | 18 | **1.11x** (0.83-1.45) | 1.34x | 1.49x | 1.77x | 0.072 | 0.51 | 18/18 | 17,267 (never in 4) |

SYNTHETIC width probe:
| extra_synthetic-f128 | F 128 | N 2048 | Q 256 | f 0.000 | disagree 0.0000 | KL 0.0002 | dacc +0.0000 | gate P | cheap-only disagree 0.0000 gate P | measured two-pass **1.48x** | measured pre-ICL 1.75x | c 0.57 | T_exact 1.37 s, T_cascade 0.93 s | ICL share 0.21 | stock fit 18.3 s, overhead 19.8 s | break-even 11,467 rows | exact vs cached exact 0.0e+00, vs native 0.0e+00 | builder npz match True | load 1.4 |
| extra_synthetic-f256 | F 256 | N 2048 | Q 256 | f 0.008 | disagree 0.0000 | KL 0.0001 | dacc +0.0000 | gate P | cheap-only disagree 0.0078 gate P | measured two-pass **1.78x** | measured pre-ICL 2.04x | c 0.48 | T_exact 2.62 s, T_cascade 1.47 s | ICL share 0.11 | stock fit 35.7 s, overhead 40.5 s | break-even 9,005 rows | exact vs cached exact 0.0e+00 | builder npz match None | load 0.9 |
