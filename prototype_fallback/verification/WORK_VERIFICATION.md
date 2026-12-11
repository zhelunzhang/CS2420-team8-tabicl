# WORK VERIFICATION: `cascade/` (conformal margin cascade on query-side token pruning, frozen TabICLv2)

Independent verifier, 2026-12-11, 16:15-17:05 container time. I did not see the work being produced. Everything marked "recomputed" or "measured" below comes from my own scripts in `verify/`; the builder's prose (RESULTS/HEAD/TAIL) was read only after my own numbers existed.

## Verdict

- **Correctness and process: SOUND WITH CAVEATS.** The fidelity numbers are exactly what the frozen code produces, there is no query leakage, and the builder's tables match my recomputation in every entry. The caveats are the speedup numbers (modelled, biased high) and the wording of the "guarantee".
- **Usefulness: MARGINAL.** Measured query-side gain is about 1.2x on one CPU thread (1.5x on wide tables, none on narrow ones), it does not reliably deliver the project's fidelity gate, and the extra fit cost is only recovered after roughly 100,000 queries against the same support set.

## Findings, most severe first

**1. HIGH. The headline speedups are modelled, not measured, and they are overstated in 35 of 36 cell-settings.**
The builder never executed the second pass: `fit_predict` computes exact outputs for all queries and mixes with `np.where`; speedups come from a formula fed with fit-time timings taken while 3 processes shared 2 cores. I ran the real thing through the model's own KV cache (cheap pass for all 512 queries, margin test, exact pass for the re-run rows; 1 thread) on all 18 cells:

| | builder formula (geo-mean) | measured two-pass (geo-mean, min-max) | builder higher in | cells slower than exact |
|---|---|---|---|---|
| alpha 0.02 | 1.47x | **1.23x** (0.86-1.65) | 18/18 | 1 |
| alpha 0.01 | 1.37x | **1.16x** (0.91-1.64) | 17/18 | 5 |

The pre-ICL figure (2.23x / 2.00x reported) is 2.02x / 1.82x in my timings and is not an inference speedup at all, because the ICL stage is untouched. Causes of the overstatement: (a) "min of 3" under contention favours short jobs, so the cheap/full cost ratio is biased low: for 3 cells it is below what the token count allows (credit_default_s303: reported 0.21, measured 0.55, token-count floor 0.35; coupon 0.37 vs 0.50; sdss 0.46 vs 0.65); (b) I_q is a difference of two noisy timings: negative in shoppers (giving an impossible end-to-end 2.43x above its own pre-ICL 2.34x) and ranging 0.23-0.80 s over N=2048 cells where it should be constant; on my timings the ICL stage is 51% of exact query cost (34-68%), not 40%; (c) the second pass has fixed overhead (credit_default_s303: 0.175 s against f x exact = 0.130 s). The formula itself is fine: with my inputs it predicts 1.04x where I measure 1.06x. My own noise is about +-5-10% per cell (15 cells were timed while two unrelated jobs shared the other core; the 3 fully quiet cells gave 1.06/0.91, 1.24/1.12 and 1.65/1.64).

**2. HIGH. Fit overhead and break-even are not reported; the method is a net loss below about 100,000 queries per table.**
Builder-measured fit: median 79 s per table (42-135 s; includes a 24 s timing step and 35 s of token scoring). Stock cached fit, my measurement: median 4.2 s (1.3-9.6 s). My quiet runs without the timing step: 28.7 s vs 4.2 s (credit_default, 7x), 26.6 s vs 1.9 s (coupon, 14x), 108.9 s vs 9.6 s (splice, 11x). Break-even query volume = extra fit time / saving per query:

| inputs | alpha 0.02 | alpha 0.01 |
|---|---|---|
| builder's own timings and formula | median 114,000 rows (65,000-334,000) | median 147,000 rows (75,000-411,000) |
| my measured two-pass timings | median 93,000 rows (74,000-1.3M), never in 1/18 | median 106,000 rows (61,000-5M), never in 5/18 |

For a single fit plus 512 predictions the method is 6-10x slower than the native forward (median 5.1 s).

**3. MEDIUM-HIGH. "Conformal guarantee" is not a guarantee here, and not per table.**
The rule is implemented exactly as stated (my brute-force threshold equals the builder's in all 72 cell-settings) and is valid in expectation under exchangeability. Exchangeability is broken by construction: the two departures the builder states (calibration uses 3/4 of the support as ICL context; calibration rows sit inside the column-stage context with their labels), plus one that is not stated (finding 6), plus the usual i.i.d. requirement on future queries. What the data show:
- Mean disagreement is below alpha overall: 0.0152 (alpha 0.02) and 0.0091 (alpha 0.01).
- Per table it is exceeded in 4/18 and 5/18 cells (worst: students 3.5% at both alphas).
- On the six genuinely new families the mean is 0.0192 at alpha 0.02 and **0.0140 at alpha 0.01, above alpha**; 3/6 exceed at both levels.
- My shift test (flips above tau_hat on calibration half A, which did not set tau, against real queries): 1.56% vs 1.52% at alpha 0.02 (no shift); 0.63% vs 0.91% at alpha 0.01 (higher on real queries in 12 cells, lower in 5; one-sided p = 0.06). A weak, non-significant hint that deployment risk exceeds calibration risk at the strict level.
- alpha 0.02 equals the gate's agreement limit, so even a valid bound on the mean cannot deliver ">= 98% agreement" table by table.
Supportable wording: "risk-controlled on average in this benchmark". Not supportable: "guaranteed".

**4. MEDIUM. The cascade does not deliver the project gate, and fails most where it is fastest.**
Gate passes: 9/18 (alpha 0.02), 14/18 (alpha 0.01); "+kl" variant 11/18 and 14/18; pruning alone 6/18 and 7/18. KL failures are satimage and spambase (both seeds at 0.02; spambase both seeds at 0.01). Of the four wide cells (F >= 54), which carry the best speedups, only 1 passes at alpha 0.02 and 2 at alpha 0.01.

**5. MEDIUM. The ratio-selection rule optimises the wrong cost and depends on wall-clock noise.**
It minimises c_r + f_r (pre-ICL only). The re-run rows also pay a second ICL pass, so the correct test is c_r + f_r x (1 + I_q/P_full) < 1. "No pruning" was chosen in 0/18 cells although the real cascade is slower than exact in 1 (alpha 0.02) and 5 (alpha 0.01) cells (two of those are within my timing noise of 1.0). Because c_r is a noisy timing, r* is not reproducible from the data alone (dev adult c_0.5 = 0.32 triggered the amendment; credit_default_s303 c_0.33 = 0.21 survived it).

**6. LOW-MEDIUM. Unstated overlap: the token order is fitted on rows that include calibration rows.**
`sens_scores` uses an rng(0) permutation of the whole support (256 scored rows + 512 context rows); the calibration split is rng(7). So A and B rows help choose which tokens are kept. W (context K only), lambda and ratio (half A) and tau (half B) are otherwise cleanly disjoint, as claimed. The capacity of a token ordering is small and my test in finding 3 shows no shift at alpha 0.02, so the practical effect is likely minor, but FROZEN.md's "selection and calibration use disjoint rows" is incomplete.

**7. LOW. One post-freeze code change, after the confirmation had been launched once.**
The first launch (16:15:51) was killed after about 40 s and `_time_pre` changed from median-of-3 to min-of-3. I verified: reverting that single line reproduces the freeze hash `92c350da...` exactly; `conf/` and both logs were empty when I looked at 16:17:18; first output 16:18:02, last 16:31:29; code hashes unchanged from 16:17 to 16:52. The change touches timing only, so it can move r* and the speedups but not any fidelity number given r*. Every other script in the sprint loads seed 101 only. Not verifiable by me: that the extra-family files were opened at 16:07 only for shapes. FROZEN.md step 9 still says "median of 3". Separately, a `cascade_v2/` is now being run on the same 18 held-out cells: they are no longer untouched, and choosing between v1 and v2 on them is selection on the confirmation set.

**8. LOW. Thin evidence base.** 12 of 18 cells are new seeds of the six development families; the six new families have one split each; four cells have |B| = 128, where alpha 0.01 allows zero flips above tau.

**What checked out (re-derived by me).**
- No real query row or query label is used at fit time: `xq` is first touched after `fit_total` is stamped; `target` appears only in `run.py` metrics; class count comes from support labels.
- "Re-run exactly" rows receive the unmodified model's output: bitwise equal to `h.native_logits` in `fit_predict` (18/18 cells). In my real two-pass run, where the exact pass sees only the re-run rows, they match native to within 2e-6 (float32 round-off from the smaller batch; bitwise in 23 of 36 cell-settings), with no class change and identical re-run masks in every cell.
- The method's own "exact" reference equals `h.native_logits` bitwise in 18/18 cells.
- The audit arrays are what the code produces: my `fit_predict` runs reproduce exact, calibration, cheap, re-run mask and final arrays bitwise in 18/18 cells (3 including token scoring, 15 with the stored scores).
- Builder's per-cell json vs my recomputation from the npz: 936 values compared, **0 mismatches**; the builder's headline table matches mine in every entry; failure-reason counts, "1.43x / 1.33x without shoppers" and "I_q averaged 40%" are also correct.
- Pruning before the column stage equals dropping tokens after it (what `fit_predict` does): two-pass outputs agree with `fit_predict` to within 2e-6 in every cell and bitwise in 23 of 36 cell-settings.

## Phase 2: recomputed summary (from the per-row arrays, my code)

| setting | gate pass | pruning alone passes | cells with disagreement > alpha | mean disagreement (pooled flips) | max | mean f | builder pre-ICL | builder end-to-end | measured two-pass |
|---|---|---|---|---|---|---|---|---|---|
| alpha 0.02 | 9/18 | 6/18 | 4/18 | 0.0152 (140/9216) | 0.0352 | 0.048 | 2.23x | 1.47x | 1.23x |
| alpha 0.01 | 14/18 | 7/18 | 5/18 | 0.0091 (84/9216) | 0.0352 | 0.096 | 2.00x | 1.37x | 1.16x |
| alpha 0.02 +kl | 11/18 | 6/18 | 4/18 | 0.0129 (119/9216) | 0.0352 | 0.085 | 2.09x | 1.40x | 1.18x |
| alpha 0.01 +kl | 14/18 | 7/18 | 5/18 | 0.0086 (79/9216) | 0.0352 | 0.113 | 1.95x | 1.34x | 1.14x |

Cells above alpha: at 0.02 bank_marketing_s202 (2.7%), coupon (3.1%), covertype (2.9%), students (3.5%); at 0.01 coupon (2.1%), covertype (1.6%), students (3.5%), phishing_s303 (1.8%), spambase_s202 (1.6%). Mismatches with the builder's reported numbers: none.

Per cell (bold = disagreement above alpha; P/F = project gate):

| cell | F | N | r* (.02/.01) | f (.02/.01) | disagree .02 | disagree .01 | KL (.02/.01) | gate (.02/.01) | cheap-only gate | builder e2e (.02/.01) | measured two-pass (.02/.01) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| adult_s202 | 14 | 2048 | 0.5/0.5 | 0.000/0.027 | 0.0195 | 0.0059 | 0.0033/0.0032 | P/P | P/P | 1.20/1.16 | 1.05/0.99 |
| adult_s303 | 14 | 2048 | 0.33/0.5 | 0.035/0.064 | 0.0117 | 0.0020 | 0.0057/0.0020 | F/P | F/P | 1.24/1.14 | 1.14/1.03 |
| bank_marketing_s202 | 16 | 2048 | 0.33/0.33 | 0.010/0.082 | **0.0273** | 0.0078 | 0.0112/0.0096 | F/P | F/F | 1.40/1.27 | 1.21/0.98 |
| bank_marketing_s303 | 16 | 2048 | 0.33/0.33 | 0.094/0.215 | 0.0039 | 0.0020 | 0.0120/0.0090 | P/P | F/F | 1.48/1.26 | 1.01/0.94 |
| credit_default_s202 | 20 | 2048 | 0.33/0.33 | 0.211/0.229 | 0.0078 | 0.0059 | 0.0068/0.0066 | P/P | F/F | 1.10/1.08 | 0.86/0.91 |
| credit_default_s303 | 20 | 2048 | 0.33/0.33 | 0.143/0.314 | 0.0020 | 0.0020 | 0.0036/0.0025 | P/P | F/F | 1.43/1.15 | 1.06/0.91 |
| extra_coupon-n1024 | 24 | 1024 | 0.5/0.5 | 0.031/0.080 | **0.0312** | **0.0215** | 0.0047/0.0045 | F/F | F/F | 1.51/1.40 | 1.24/1.12 |
| extra_covertype-n2048 | 54 | 2048 | 0.33/0.33 | 0.066/0.123 | **0.0293** | **0.0156** | 0.0154/0.0145 | F/P | F/F | 1.51/1.39 | 1.30/1.22 |
| extra_sdss-n1024 | 11 | 1024 | 0.5/0.5 | 0.012/0.012 | 0.0020 | 0.0020 | 0.0046/0.0046 | P/P | P/P | 1.22/1.22 | 1.03/1.03 |
| extra_shoppers-n1024 | 17 | 1024 | 0.33/0.33 | 0.018/0.055 | 0.0098 | 0.0059 | 0.0073/0.0066 | P/P | P/P | 2.43/2.23 | 1.20/1.14 |
| extra_splice-n2048 | 60 | 2048 | 0.33/0.33 | 0.006/0.014 | 0.0078 | 0.0039 | 0.0077/0.0072 | P/P | P/P | 1.91/1.88 | 1.65/1.64 |
| extra_students-n1024 | 36 | 1024 | 0.33/0.33 | 0.045/0.045 | **0.0352** | **0.0352** | 0.0128/0.0128 | F/F | F/F | 1.48/1.48 | 1.41/1.56 |
| phishing_s202 | 30 | 2048 | 0.33/0.33 | 0.004/0.004 | 0.0039 | 0.0039 | 0.0056/0.0056 | P/P | P/P | 1.39/1.39 | 1.29/1.29 |
| phishing_s303 | 30 | 2048 | 0.33/0.33 | 0.000/0.000 | 0.0176 | **0.0176** | 0.0122/0.0122 | P/P | P/P | 1.37/1.37 | 1.35/1.35 |
| satimage_s202 | 36 | 2048 | 0.33/0.33 | 0.059/0.152 | 0.0156 | 0.0039 | 0.0330/0.0190 | F/P | F/F | 1.45/1.28 | 1.22/1.00 |
| satimage_s303 | 36 | 2048 | 0.33/0.33 | 0.086/0.193 | 0.0117 | 0.0039 | 0.0245/0.0152 | F/P | F/F | 1.37/1.19 | 1.24/1.13 |
| spambase_s202 | 57 | 2048 | 0.33/0.33 | 0.018/0.031 | 0.0195 | **0.0156** | 0.0332/0.0301 | F/F | F/F | 1.58/1.55 | 1.54/1.45 |
| spambase_s303 | 57 | 2048 | 0.33/0.33 | 0.029/0.086 | 0.0176 | 0.0098 | 0.0294/0.0220 | F/F | F/F | 1.86/1.68 | 1.65/1.47 |

Full per-cell tables for all four settings, with controls: `verify/conf_tables.md`.

## Controls the builder did not run

**(a) Re-run a random subset of the same size f instead of the low-margin rows** (2,000 draws per cell):

| | margin gate: mean disagreement | random: mean disagreement | margin gate: gate pass | random: gate pass rate | margin: cells within alpha | random: cells within alpha more often than not |
|---|---|---|---|---|---|---|
| alpha 0.02 | 0.0152 | 0.0282 | 9/18 | 33% | 14/18 | 6/18 |
| alpha 0.01 | 0.0091 | 0.0261 | 14/18 | 40% | 13/18 | 3/18 |

Random re-running does nothing beyond pruning alone. The margin gate matters: AUROC of the margin as a flip detector is 0.95 (median; 0.91-0.995).

**(b) Oracle that re-runs exactly the flipped rows.** Flipped rows are 3.0% of queries on average (0.8-5.7%). The oracle reaches zero disagreement with f = 3.0% and passes the gate in 16/18 cells (satimage still fails on KL in both seeds).

| | flips caught by the gate | f used by the gate | smallest f for disagreement <= alpha: oracle | best margin threshold in hindsight | modelled end-to-end: oracle vs cascade |
|---|---|---|---|---|---|
| alpha 0.02 | 139/279 | 4.8% | 1.3% | 3.8% | 1.51x vs 1.47x |
| alpha 0.01 | 191/275 | 9.6% | 2.0% | 7.6% | 1.50x vs 1.37x |

The gate spends about 4-5x the oracle's minimum budget and still misses alpha in 4-5 cells, but a perfect gate would add only 3-9% speed. The ceiling is the ICL share and the pruning ratio, not the gate.

**(c) Context, from calibration rows only:** plain pruning at keep 0.5 with no cascade has the same modelled end-to-end speedup as the cascade at alpha 0.01 (1.37x) and meets flip <= 2% and KL <= 0.02 on calibration rows in 10/18 cells, against 14/18 gate passes for the cascade. The cascade buys about four more passing cells at equal modelled cost.

## Phase 1: audit answers

| question | answer |
|---|---|
| Query rows or labels at fit (token order, W, lambda, ratio, tau)? | No. |
| Overlap between W rows, half A, half B? | None among these three. Token-order rows overlap all of them (finding 6). |
| Do re-run rows get the unmodified model's output? | Yes: bitwise in `fit_predict`, within 2e-6 in a real two-pass run (see above). |
| Conformal rule implemented as stated? | Yes. Smallest observed margin with (sum loss x 1[m >= tau] + 1)/(n+1) <= alpha; ties handled; rows with m < tau re-run. Choosing the upper end of the flat interval is the conservative side. "+kl" takes the max of two such thresholds, which keeps both marginal bounds. |
| Is the stated guarantee valid given the reduced context and the column-stage context? | Not as a theorem. Empirically no shift at alpha 0.02, a weak hint at alpha 0.01 (finding 3). |
| Costs fair? | Query path only; support-side cost excluded on both sides (fair for cached serving, misleading for one-shot use). Second ICL pass is costed as f x I_q with no fixed overhead. Ridge map not costed (about 10 ms per 512 rows, negligible). Fit overhead is in the json but not in the headline; no break-even. Inputs are noisy and biased (finding 1). |
| Could confirmation data have influenced the frozen constants? | No evidence of it (finding 7). |

## Phase 3: independent end-to-end re-run

Three cells fully re-run with `cascade.fit_predict` called by me (credit_default_s303, N=2048; extra coupon-n1024; extra splice-n2048), fifteen more with the stored token scores. All arrays reproduce (see "what checked out"). Timing columns: ICL share of exact query cost and cheap/full pre-ICL cost ratio, mine vs builder; measured two-pass speedup vs the builder's formula; break-even from my timings.

| cell | F | N | scoring re-run | ICL share mine / builder | cost ratio c(r*) mine / builder | alpha | f | measured two-pass | builder formula | saving ms per query | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|
| extra_coupon-n1024 | 24 | 1024 | yes | 0.47 / 0.42 | 0.50 / 0.37 | 0.02 | 0.031 | 1.24x | 1.51x | +0.285 | 86,579 |
| extra_coupon-n1024 | 24 | 1024 | yes | 0.47 / 0.42 | 0.49 / 0.37 | 0.01 | 0.080 | 1.12x | 1.40x | +0.157 | 156,952 |
| extra_covertype-n2048 | 54 | 2048 | no | 0.36 / 0.36 | 0.37 / 0.37 | 0.02 | 0.066 | 1.30x | 1.51x | +0.603 | 140,572 |
| extra_covertype-n2048 | 54 | 2048 | no | 0.36 / 0.36 | 0.40 / 0.37 | 0.01 | 0.123 | 1.22x | 1.39x | +0.473 | 178,953 |
| extra_sdss-n1024 | 11 | 1024 | no | 0.62 / 0.64 | 0.65 / 0.46 | 0.02 | 0.012 | 1.03x | 1.22x | +0.032 | 325,971 |
| extra_sdss-n1024 | 11 | 1024 | no | 0.62 / 0.64 | 0.65 / 0.46 | 0.01 | 0.012 | 1.03x | 1.22x | +0.032 | 325,971 |
| extra_shoppers-n1024 | 17 | 1024 | no | 0.55 / -0.03 | 0.45 / 0.41 | 0.02 | 0.018 | 1.20x | 2.43x | +0.211 | 73,983 |
| extra_shoppers-n1024 | 17 | 1024 | no | 0.55 / -0.03 | 0.45 / 0.41 | 0.01 | 0.055 | 1.14x | 2.23x | +0.159 | 97,707 |
| extra_splice-n2048 | 60 | 2048 | yes | 0.35 / 0.28 | 0.35 / 0.33 | 0.02 | 0.006 | 1.65x | 1.91x | +1.221 | 81,320 |
| extra_splice-n2048 | 60 | 2048 | yes | 0.35 / 0.28 | 0.35 / 0.33 | 0.01 | 0.014 | 1.64x | 1.88x | +1.208 | 82,209 |
| extra_students-n1024 | 36 | 1024 | no | 0.36 / 0.40 | 0.40 / 0.38 | 0.02 | 0.045 | 1.41x | 1.48x | +0.539 | 75,209 |
| extra_students-n1024 | 36 | 1024 | no | 0.36 / 0.40 | 0.37 / 0.38 | 0.01 | 0.045 | 1.56x | 1.48x | +0.668 | 60,676 |
| adult_s202 | 14 | 2048 | no | 0.68 / 0.55 | 0.72 / 0.63 | 0.02 | 0.000 | 1.05x | 1.20x | +0.073 | 245,492 |
| adult_s202 | 14 | 2048 | no | 0.68 / 0.55 | 0.70 / 0.63 | 0.01 | 0.027 | 0.99x | 1.16x | -0.012 | never |
| adult_s303 | 14 | 2048 | no | 0.67 / 0.57 | 0.53 / 0.46 | 0.02 | 0.035 | 1.14x | 1.24x | +0.205 | 89,104 |
| adult_s303 | 14 | 2048 | no | 0.67 / 0.57 | 0.67 / 0.56 | 0.01 | 0.064 | 1.03x | 1.14x | +0.051 | 362,058 |
| bank_marketing_s202 | 16 | 2048 | no | 0.65 / 0.32 | 0.44 / 0.57 | 0.02 | 0.010 | 1.21x | 1.40x | +0.276 | 74,289 |
| bank_marketing_s202 | 16 | 2048 | no | 0.65 / 0.32 | 0.68 / 0.57 | 0.01 | 0.082 | 0.98x | 1.27x | -0.033 | never |
| bank_marketing_s303 | 16 | 2048 | no | 0.66 / 0.26 | 0.48 / 0.43 | 0.02 | 0.094 | 1.01x | 1.48x | +0.016 | 1,307,122 |
| bank_marketing_s303 | 16 | 2048 | no | 0.66 / 0.26 | 0.45 / 0.43 | 0.01 | 0.215 | 0.94x | 1.26x | -0.104 | never |
| credit_default_s202 | 20 | 2048 | no | 0.61 / 0.49 | 0.55 / 0.40 | 0.02 | 0.211 | 0.86x | 1.10x | -0.262 | never |
| credit_default_s202 | 20 | 2048 | no | 0.61 / 0.49 | 0.52 / 0.40 | 0.01 | 0.229 | 0.91x | 1.08x | -0.149 | never |
| credit_default_s303 | 20 | 2048 | yes | 0.60 / 0.44 | 0.55 / 0.21 | 0.02 | 0.143 | 1.06x | 1.43x | +0.097 | 252,729 |
| credit_default_s303 | 20 | 2048 | yes | 0.60 / 0.44 | 0.48 / 0.21 | 0.01 | 0.314 | 0.91x | 1.15x | -0.176 | never |
| phishing_s202 | 30 | 2048 | no | 0.52 / 0.49 | 0.41 / 0.44 | 0.02 | 0.004 | 1.29x | 1.39x | +0.411 | 92,932 |
| phishing_s202 | 30 | 2048 | no | 0.52 / 0.49 | 0.41 / 0.44 | 0.01 | 0.004 | 1.29x | 1.39x | +0.411 | 92,932 |
| phishing_s303 | 30 | 2048 | no | 0.51 / 0.51 | 0.40 / 0.44 | 0.02 | 0.000 | 1.35x | 1.37x | +0.513 | 73,642 |
| phishing_s303 | 30 | 2048 | no | 0.51 / 0.51 | 0.40 / 0.44 | 0.01 | 0.000 | 1.35x | 1.37x | +0.513 | 73,642 |
| satimage_s202 | 36 | 2048 | no | 0.48 / 0.44 | 0.41 / 0.35 | 0.02 | 0.059 | 1.22x | 1.45x | +0.384 | 125,580 |
| satimage_s202 | 36 | 2048 | no | 0.48 / 0.44 | 0.42 / 0.35 | 0.01 | 0.152 | 1.00x | 1.28x | +0.010 | 5,055,528 |
| satimage_s303 | 36 | 2048 | no | 0.46 / 0.43 | 0.39 / 0.38 | 0.02 | 0.086 | 1.24x | 1.37x | +0.408 | 116,531 |
| satimage_s303 | 36 | 2048 | no | 0.46 / 0.43 | 0.36 / 0.38 | 0.01 | 0.193 | 1.13x | 1.19x | +0.235 | 202,017 |
| spambase_s202 | 57 | 2048 | no | 0.34 / 0.41 | 0.34 / 0.35 | 0.02 | 0.018 | 1.54x | 1.58x | +0.977 | 93,544 |
| spambase_s202 | 57 | 2048 | no | 0.34 / 0.41 | 0.36 / 0.35 | 0.01 | 0.031 | 1.45x | 1.55x | +0.859 | 106,433 |
| spambase_s303 | 57 | 2048 | no | 0.34 / 0.25 | 0.34 / 0.34 | 0.02 | 0.029 | 1.65x | 1.86x | +1.193 | 76,791 |
| spambase_s303 | 57 | 2048 | no | 0.34 / 0.25 | 0.36 / 0.34 | 0.01 | 0.086 | 1.47x | 1.68x | +0.972 | 94,245 |

## Phase 4: usefulness, in plain terms

**Where it helps.** One CPU thread, support cached and reused for many batched queries, wide tables with a small support set. Measured two-pass speedup by width (alpha 0.02 / 0.01):

| tables | cells | measured | builder formula | ICL share of exact query cost |
|---|---|---|---|---|
| narrow, F <= 24 | 9 | 1.08x / 1.00x | 1.41x / 1.29x | 61% |
| mid, F 30-36 | 5 | 1.30x / 1.25x | 1.41x / 1.34x | 47% |
| wide, F >= 54 | 4 | 1.53x / 1.44x | 1.71x / 1.62x | 35% |

**Where it does not.**
- Narrow tables: the ICL stage is 60% or more of query cost and is untouched; at alpha 0.01 the cascade is break-even or slower.
- One-shot or low-volume use: extra fit is 10-100 s (median about 31 s on my timings, before the 14-31 s timing step) against a 4 s stock fit; break-even is about 100,000 query rows per table.
- Larger support sets: untested. By cost structure the ICL query cost grows with N while the prunable part does not, so the gain should shrink towards 1.
- GPU or multi-thread: untested (no GPU here). Per-token layers parallelise and a second pass adds launch overhead; do not assume any gain.
- Anything that needs calibrated probabilities: satimage and spambase fail the KL limit even with the "+kl" variant.

**Honest headline.** "With the support cached, on one CPU thread and N <= 2048, the cascade cuts measured query time by about 1.2x on average (1.5x for F >= 54, nothing for F <= 24) at 0.9-1.5% mean class disagreement with the exact model. It passes the project fidelity gate in 9/18 (alpha 0.02) and 14/18 (alpha 0.01) held-out cells, against 6-7/18 for pruning alone, and its extra fit cost is recovered after roughly 100,000 queries per table."

**What must not be claimed.**
- "2.2x faster" or any figure based on the pre-ICL stage alone; any whole-pipeline or one-shot speedup.
- "Guaranteed disagreement <= alpha", per table or on new data.
- That it passes the fidelity gate.
- Any GPU, multi-thread or large-N benefit.
- That six single-split families "confirm" generalisation (3/6 exceed alpha).
- That v2 is confirmed on untouched data if it is evaluated on these same 18 cells.

**Three most important fixes or caveats for tonight's report.**
1. Replace the modelled end-to-end speedup with measured two-pass wall-clock (my table, or re-measure on a quiet machine), broken down by table width, and drop the pre-ICL number from the headline.
2. Report fit overhead next to the stock fit and the break-even query volume (about 100,000 rows; never for 1-5 of 18 cells), and state the regime: cached support, one CPU thread, N <= 2048.
3. State the risk control as empirical and on-average: 4-5 of 18 tables exceed alpha, the new-family mean is 1.4% at alpha 0.01, the gate passes 9/18 and 14/18, and KL is not controlled. If the 98% agreement gate is the target, alpha 0.01 is the only defensible operating point, and narrow tables should fall back to "no pruning" (fix the selection rule to use end-to-end cost).

## Limits of this verification

- My timings are single runs (min of 3-5 repetitions), 1 thread, with about +-5-10% noise per cell; 15 of 18 cells were timed while two other jobs shared the second core. Group and overall means are more reliable than any single cell.
- For 15 cells I reused the stored token scores, so scoring time in their break-even is interpolated from my three full runs.
- The shift test uses half A, which also chose lambda and the ratio; this biases it slightly towards finding a shift.
- I did not re-run development seed 101 beyond recomputing three dev cells from their arrays (0 mismatches).

## Files (all in `/home/claude/sprint/verify/`)

- `recompute.py`, `my_conf.json`: independent recomputation from the npz arrays, with controls. `analyze.py`, `conf_tables.md`, `conf_tables.json`: tables and the comparison with the builder's json.
- `rerun.py`, `rerun_fast.py`, `rerun/*.json`: end-to-end re-runs and two-pass timings. `rr_summary.py`, `rerun_tables.md`, `rerun_summary.json`.
- `selective_risk_A_vs_test.json`, `timing_sanity.json`, `compact_table.md`, `hash_snapshot_1.txt`.

---

# v2 (`cascade_v2/`): second verification pass, 17:00-17:30 container time

Same independent stance. Scripts: `verify/recompute_v2.py` (metrics from the audit arrays), `verify/rerun_v2.py` (v2 `fit_predict` called by me, then a real two-pass run through the model's KV cache, 1 thread), `verify/rr2_summary.py`. The builder's v2 prose was read only after my numbers existed.

## Verdict for v2

- **Correctness: SOUND WITH CAVEATS.** The fidelity claims reproduce exactly (gate 18/18, mean disagreement 0.0059, fit overhead about one extra stock fit). The modelled speedups (1.77x pre-ICL, 1.34x end-to-end) do not survive measurement, and the 18 cells are second-use.
- **Usefulness: MARGINAL overall.** Measured query speedup is 1.11x over the 18 cells. It is useful only on wide tables (1.33x for F >= 54; 1.48x and 1.78x on the synthetic F = 128 and 256 probes) and not useful for F <= 24 (1.01x).

## Findings for v2, most severe first

**1. HIGH. The modelled speedups are again overstated; measured end-to-end gain is 1.11x.**
Real two-pass run on all 18 cells: geo-mean **1.11x** (0.83-1.45, median 1.13) against the modelled 1.34x; the builder's figure is higher in 16/18 cells. Four cells measure slower than exact (bank_marketing_s202 0.83x, satimage_s303 0.94x, bank_marketing_s303 0.98x, credit_default_s202 0.98x) and 8 are below 1.05x; with about +-10% noise per cell, only bank_marketing_s202 is clearly slower. Pre-ICL only: measured 1.49x (max 2.09x) against the reported 1.77x (max 3.16x). Five cells carry a builder cost ratio cheap/full of 0.24-0.31 at keep 0.5, below the token-count floor of 0.5 (coupon, sdss, satimage_s202, spambase_s202, spambase_s303); the builder flags three of them. Leaving those five out, the model still says 1.19x where I measure 1.10x. The reason is the same as in v1: on an idle machine the untouched ICL stage is 51% of exact query cost, and the second pass has fixed overhead.

**2. MEDIUM. There is no fallback, so v2 can only get slower than exact, never skip pruning.**
"Not pruned" needs tau_hat = +inf. With 256 or 512 calibration rows the rule is always satisfied at the largest observed margin (2/(n+1) <= 0.01 for n >= 199), so the branch is unreachable for any table with N >= 796. When the gate re-runs many rows (f up to 0.215) or the table is narrow, the cascade runs anyway and can lose time (4/18 cells measured below 1.0, 8/18 below 1.05). v1's cost test was dropped with the ratio selection. Fix: prune only if c + f_cal x (1 + ICL/pre-ICL) < 1, or simply skip tables below about 30 features.

**3. MEDIUM. 18/18 is a replication on used cells, not a clean confirmation.**
The 18 held-out cells had already been used for v1. v2's choices (keep 0.5, alpha 0.01, added KL risk) are exactly the ones that repair v1's held-out failures. The spec is stamped 16:28:38, when 15 of 18 v1 held-out results were already on disk; "written before reading any v1 confirmation number" cannot be verified by me. The launch hashes in NOTES.md match the current `cascade.py` and `run.py`. Slack is limited in two cells (phishing_s303 and students at 1.56% disagreement, 8 flips where the gate allows 10).

**4. MEDIUM-LOW. Risk control is on-average only, as in v1.**
Disagreement exceeds alpha_flip = 0.01 in 4/18 cells (adult_s202 1.17%, credit_default_s202 1.17%, students 1.56%, phishing_s303 1.56%); the mean is 0.59% (new families 0.72%). Mean KL is 0.0052; one cell (sdss, 0.0123) is above the 0.01 KL level. The exchangeability departures are unchanged (calibration ICL context is 3/4 of the support; calibration rows sit inside the column-stage context).

**5. LOW. Rollout rows overlap the calibration rows.** The 256 rollout rows are drawn (rng 11) from the whole support, so about a quarter are calibration rows. The score uses only attention maps of the unpruned row stage (no labels, no outputs), so the dependence is weak, but the spec does not mention it.

**6. LOW. The deployed cheap path is not implemented.** The cheap column pass needs a KV cache restricted to the kept groups. The code builds a second cache inside the timing block (0.9 s mean, 1.8 s max in my runs) and does not count it. Slicing the full cache would make it free, but that code does not exist.

**What checked out for v2 (re-derived by me).**
- 342 per-cell values recomputed from the arrays: **0 mismatches**. Gate 18/18, mean disagreement 0.0059 (54/9216), max 1.56%, mean f 0.072, modelled 1.77x / 1.34x: all as reported.
- My `fit_predict` runs reproduce the audit arrays bitwise in 18/18 cells and in synthetic-f128. The method's exact output equals the model's cached exact pass bitwise in 18/18 and `h.native_logits` in the 5 cells where I ran it. Two-pass outputs match `fit_predict` within 5e-6 with identical re-run masks and no class change.
- No query row or label is used at fit. W is fitted on context rows only. Nothing is selected on the calibration rows, so using all of them for the threshold is legitimate.
- The KL-risk rule is implemented as specified (loss min(KL,1) x 1[m >= tau], level 0.01, same formula; tau_hat = max of the two). The flip threshold binds in 11 cells, the KL threshold in 6, tie in 1.
- Fit overhead: on my timings the stock cached fit averages 4.5 s and v2's extra fit 5.0 s (1.5-9.7 s; per-cell ratio 1.03-1.20, median 1.11). The claim "5.7 s vs 5.8 s" holds: v2's fit costs about 2.1x a stock fit, against 7-14x for v1.
- Controls: pruning alone at keep 0.5 passes 12/18; re-running a random subset of the same size gives 2.0% mean disagreement and a 71% gate rate; the margin gate gives 0.59% and 18/18, catching 151 of 205 flips. An oracle would need f = 2.2%.

## v2 measured speed by width band (real two-pass, KV cache, 1 thread, 512 queries)

| width band | cells | measured two-pass (geo-mean, min-max) | builder formula | measured pre-ICL only | builder pre-ICL | mean f | ICL share | gate pass | break-even rows (median) |
|---|---|---|---|---|---|---|---|---|---|
| F <= 24 | 9 | **1.01x** (0.83-1.15) | 1.21x | 1.36x | 1.61x | 0.073 | 0.60 | 9/9 | 71,504 (never in 3) |
| F 30-36 | 5 | **1.16x** (0.94-1.25) | 1.35x | 1.52x | 1.73x | 0.102 | 0.46 | 5/5 | 14,575 (never in 1) |
| F >= 54 | 4 | **1.33x** (1.19-1.45) | 1.69x | 1.80x | 2.23x | 0.031 | 0.36 | 4/4 | 11,973 |
| all | 18 | **1.11x** (0.83-1.45) | 1.34x | 1.49x | 1.77x | 0.072 | 0.51 | 18/18 | 17,267 (never in 4) |

Break-even from my measured numbers (extra fit time / measured saving per query): median about 17,300 query rows over the 14 cells that save anything (7,200-166,000); never for the 4 cells measured slower than exact. For F >= 54 it is about 12,000 rows (8,900-16,600). This is roughly 5-6x better than v1 because the fit is cheap, but it only exists where there is a saving.

## v2 per cell (measured)

| cell | F | N | f | disagree | KL | gate | measured two-pass | builder formula | pre-ICL mine / builder | cost ratio mine / builder | stock fit s | extra fit s | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| extra_sdss-n1024 | 11 | 1024 | 0.020 | 0.0039 | 0.0123 | P | 1.03x | 1.63x | 1.31 / 3.04 | 0.75 / 0.31 | 1.2 | 1.5 | 42,497 |
| adult_s202 | 14 | 2048 | 0.010 | 0.0117 | 0.0029 | P | 1.11x | 1.12x | 1.39 / 1.50 | 0.71 / 0.65 | 3.3 | 3.6 | 23,796 |
| adult_s303 | 14 | 2048 | 0.035 | 0.0059 | 0.0025 | P | 1.03x | 1.09x | 1.37 / 1.34 | 0.70 / 0.71 | 3.6 | 3.9 | 100,512 |
| bank_marketing_s202 | 16 | 2048 | 0.135 | 0.0020 | 0.0059 | P | 0.83x | 0.99x | 1.17 / 1.22 | 0.72 / 0.68 | 3.7 | 4.0 | never |
| bank_marketing_s303 | 16 | 2048 | 0.039 | 0.0039 | 0.0046 | P | 0.98x | 1.09x | 1.42 / 1.37 | 0.67 / 0.69 | 3.8 | 4.0 | never |
| extra_shoppers-n1024 | 17 | 1024 | 0.021 | 0.0039 | 0.0036 | P | 1.01x | 1.28x | 1.41 / 1.55 | 0.69 / 0.62 | 1.5 | 1.8 | 165,588 |
| credit_default_s202 | 20 | 2048 | 0.080 | 0.0117 | 0.0026 | P | 0.98x | 1.21x | 1.50 / 1.52 | 0.58 / 0.58 | 4.1 | 4.6 | never |
| credit_default_s303 | 20 | 2048 | 0.160 | 0.0059 | 0.0034 | P | 1.15x | 1.03x | 1.30 / 1.35 | 0.61 / 0.58 | 3.7 | 4.2 | 17,926 |
| extra_coupon-n1024 | 24 | 1024 | 0.160 | 0.0098 | 0.0049 | P | 1.01x | 1.58x | 1.37 / 2.24 | 0.57 / 0.29 | 2.0 | 2.2 | 137,980 |
| phishing_s202 | 30 | 2048 | 0.016 | 0.0020 | 0.0041 | P | 1.25x | 1.34x | 1.61 / 1.69 | 0.61 / 0.58 | 5.1 | 5.6 | 13,906 |
| phishing_s303 | 30 | 2048 | 0.002 | 0.0156 | 0.0099 | P | 1.23x | 1.45x | 1.72 / 1.88 | 0.58 / 0.53 | 5.0 | 5.6 | 15,243 |
| extra_students-n1024 | 36 | 1024 | 0.117 | 0.0156 | 0.0084 | P | 1.24x | 1.21x | 1.55 / 1.46 | 0.53 / 0.57 | 2.5 | 2.9 | 7,243 |
| satimage_s202 | 36 | 2048 | 0.158 | 0.0000 | 0.0065 | P | 1.14x | 1.85x | 1.45 / 2.54 | 0.53 / 0.24 | 5.4 | 6.1 | 21,403 |
| satimage_s303 | 36 | 2048 | 0.215 | 0.0020 | 0.0052 | P | 0.94x | 1.03x | 1.29 / 1.31 | 0.56 / 0.55 | 5.8 | 6.3 | never |
| extra_covertype-n2048 | 54 | 2048 | 0.006 | 0.0059 | 0.0014 | P | 1.37x | 1.38x | 1.82 / 1.68 | 0.54 / 0.59 | 7.1 | 8.0 | 10,333 |
| spambase_s202 | 57 | 2048 | 0.084 | 0.0000 | 0.0046 | P | 1.19x | 1.83x | 1.58 / 2.64 | 0.55 / 0.29 | 7.3 | 7.6 | 16,607 |
| spambase_s303 | 57 | 2048 | 0.033 | 0.0020 | 0.0089 | P | 1.45x | 2.28x | 2.09 / 3.16 | 0.45 / 0.28 | 7.6 | 7.8 | 8,867 |
| extra_splice-n2048 | 60 | 2048 | 0.002 | 0.0039 | 0.0024 | P | 1.31x | 1.41x | 1.76 / 1.77 | 0.57 / 0.56 | 8.5 | 9.7 | 13,613 |
| extra_synthetic-f128 | F 128 | N 2048 | disagree 0.0000 | KL 0.0002 | dacc +0.0000 | gate P | cheap-only disagree 0.0000 gate P | measured two-pass **1.48x** | measured pre-ICL 1.75x | c 0.57 | T_exact 1.37 s, T_cascade 0.93 s | ICL share 0.21 | break-even 11,467 rows |
| extra_synthetic-f256 | F 256 | N 2048 | disagree 0.0000 | KL 0.0001 | dacc +0.0000 | gate P | cheap-only disagree 0.0078 gate P | measured two-pass **1.78x** | measured pre-ICL 2.04x | c 0.48 | T_exact 2.62 s, T_cascade 1.47 s | ICL share 0.11 | break-even 9,005 rows |

## Width probe (SYNTHETIC data, not a benchmark result)

`extra:synthetic-f128` and `extra:synthetic-f256`, N = 2048, 256 queries, same v2 code and same two-pass timing.

| table | f | disagree | KL | gate | pruning alone: disagree / gate | measured two-pass | measured pre-ICL | ICL share | stock fit s | extra fit s | break-even rows |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SYNTHETIC F=128 | 0.000 | 0.0000 | 0.0002 | P | 0.0000 / P | **1.48x** | 1.75x | 0.21 | 18.3 | 19.8 | 11,467 |
| SYNTHETIC F=256 | 0.008 | 0.0000 | 0.0001 | P | 0.0078 / P | **1.78x** | 2.04x | 0.11 | 35.7 | 40.5 | 9,005 |

Reading: speed keeps improving with width because the untouched ICL share falls to 21% and 11% of query cost. Fidelity on these tables says nothing about the cascade: the cheap path alone already passes (0 and 2 flips of 256), so the gate has almost nothing to do. The f128 arrays match the builder's `wide/` npz bitwise; the builder's modelled figure for f128 was 1.92x against my measured 1.48x.

## v2 headline, and what must not be claimed

**Honest headline.** "v2 passes the fidelity gate in 18/18 previously used held-out cells (mean disagreement 0.6%, at most 1.6%) for about one extra stock fit of overhead, but its measured query speedup on one CPU thread is 1.11x on average: none for F <= 24 (1.01x), 1.16x for F 30-36, 1.33x for F >= 54, and 1.5-1.8x on synthetic tables with 128-256 features."

**Must not be claimed.**
- "1.34x end-to-end" or "1.77x pre-ICL": modelled from timings that are physically impossible in 5 cells.
- Any speedup for tables under about 30 features; v2 measures at or below 1.05x in 8 of 18 cells and slower than exact in 4.
- "Confirmed on untouched held-out data", or "guaranteed <= 1% disagreement" (4/18 cells exceed 1%).
- That the synthetic probe demonstrates fidelity, or that it predicts real wide tables beyond F = 60.
- GPU, multi-thread or larger-N gains (untested).

**v1 against v2, measured.** v1 at alpha 0.01: 1.16x, gate 14/18, fit 7-14x stock, break-even about 106,000 rows. v2: 1.11x, gate 18/18, fit about 2.1x stock, break-even about 17,000 rows where it saves at all. v2 is the more defensible method; its speed claim has to be the measured one, restricted to wide tables.

**Limits of this pass.** Single runs, min of 3 repetitions, 1 thread. Five cells (spambase_s303, satimage_s202, phishing_s202, credit_default_s303, adult_s303) were first timed while my own f256 probe used the second core; I repeated all five on the idle machine and the tables use the repeats (first / repeat: 1.38 / 1.45, 1.02 / 1.14, 1.15 / 1.25, 0.96 / 1.15, 0.97 / 1.03). Those pairs show about +-10% noise per cell and suggest that timings taken with the second core busy read 5-10% low. So single cells near 1.0 cannot be called faster or slower, and band means are the numbers to use. The same applies backwards: 15 of the v1 cells above were timed with the second core busy, so v1's measured means (1.23x / 1.16x) may be up to about 10% low; the three fully quiet v1 cells show the same gap to the builder's formula, so the v1 conclusion stands. The f256 probe ran while the real-cell chain used the other core. Fit overhead uses the code's own section timers (placement audited) run in my process, with the stock fit timed separately through the model's cache API.
