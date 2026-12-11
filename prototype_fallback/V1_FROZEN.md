# FROZEN method: conformal margin cascade on calibrated query-side pruning

Frozen after the seed-101 development run and before the method saw any confirmation data (seeds 202/303, extra families).
Code: `cascade.py` (method, `fit_predict(x, y, n_support, alpha, device='cpu')`), `run.py` (evaluation + audit files).
File hashes at freeze time are at the bottom. Nothing below is changed after the confirmation run.

## Method (fit uses support rows only)
1. **Token order.** armc single-group-removal scoring, unchanged: permutation rng(0) of the support; 256 held-out rows,
   next 512 rows as context; score_g = mean KL(full || group g removed, symmetric) ; order = descending score.
   Kept set S_r = the round(r*F) highest-scoring group tokens, for r in {0.75, 0.5, 0.33}.
2. **Embeddings.** One column-stage pass on [support ; support-again-as-queries] with full tokens gives the exact
   support cache and query-style embeddings of every support row. Row stage: exact support embeddings; query-style
   full embeddings; query-style pruned embeddings for each S_r (re-packed positions).
3. **Split.** Permutation rng(7) of the support. Calibration rows C = first N//4 rows (512 if N=2048, 256 if N=1024);
   context K = the rest. Half A = first half of C, half B = second half.
4. **Ridge map W_r**, fitted on K rows only (query-style embeddings): full ~ pruned + (mu_f - mu_p) + (pruned - mu_p) W,
   ridge strength lam * (mean eigenvalue of the centred pruned Gram), lam in {1e-8, 1e-6, 1e-5, 1e-4, 1e-3},
   lam chosen by mean KL on half A. Deployment uses this same W_r (no refit on all rows).
5. **Calibration outputs.** ICL context = exact embeddings of K. For each calibration row: exact output (full query-style
   embedding), cheap output(r) (pruned + W_r), margin m = top1 - top2 probability of the cheap output (float64 of the
   float32 probabilities), flip = [cheap class != exact class].
6. **Threshold (conformal risk control).** tau(D) = smallest tau among the observed margins of D (else +inf) with
   (sum_{i in D} flip_i * 1[m_i >= tau] + 1) / (|D| + 1) <= alpha. Rows with m < tau are re-run.
7. **Ratio choice on half A.** Predicted relative cost of r = c_r + f_r(A), with c_r = measured cheap/full query pre-ICL
   time (step 9) and f_r(A) = fraction of A with m < tau_r(A). r* = argmin; "no pruning" (cost 1) wins ties.
8. **Final threshold on half B only**: tau_hat = tau(B) at r*. If tau_hat = +inf the table is not pruned
   (reported as r* = none, f = 1, speedups 1.00). Selection (A) and calibration (B) use disjoint rows.
9. **Costs, measured at fit time on 512 support rows used as pseudo-queries, 1 thread.** P_full, P_cheap(r): query
   column stage via the support KV cache + row stage, min of 3. I_q: ICL time attributable to 512 queries =
   time(ICL on support + 512 queries) - time(ICL on support + 1 query), min of 2 each.
10. **Predict.** Every query takes the cheap path at r* (column+row stage on S_r*, W_r*, ICL with the full exact support
    context). Queries with m < tau_hat are re-run exactly; their output is the unmodified model's.

## Secondary variant "+kl" (pre-registered; same run, same fitted objects)
Added before the freeze because the seed-101 development run showed that the primary rule can meet its flip bound and
still fail the project gate on KL (satimage: disagreement 0.018 at alpha 0.02 but KL 0.035). Only the threshold changes:
tau(D) = max(tau_flip(D), tau_KL(D)), where tau_KL is the same conformal rule applied to the per-row loss
min(KL(exact || cheap), 1) at level 0.02 (the gate's KL limit). Steps 7 and 8 use this tau on A and on B.
The primary analysis is the flip-only rule exactly as specified by the coordinator; "+kl" is reported next to it.
Results labels: `0.02`, `0.01` (primary) and `0.02+kl`, `0.01+kl` (secondary).

## Constants
alpha: primary 0.02, secondary 0.01. Ratios {0.75, 0.5, 0.33}. Lambda grid as above. Seeds: scoring rng 0, split rng 7.
Class count = max(y_support) + 1. Temperature 0.9 (harness). One thread per process.

## Reported per cell
r*, tau_hat, f (fraction of the 512 real queries re-run), realized disagreement after the cascade over all 512 queries,
agreement, KL(exact || cascade), accuracy delta, project gate (agreement >= 98%, KL <= 0.02, accuracy loss <= 1 pt),
pre-ICL speedup = P_full / (P_cheap + f * P_full),
end-to-end query speedup = (P_full + I_q) / (P_cheap + I_q + f * (P_full + I_q)),
and the gate result of the same cheap path at r* without the cascade.

## Known departures from the conformal assumptions (stated before confirmation)
- Calibration rows are scored with an ICL context of K (3/4 of the support) while deployment uses the whole support.
- Calibration pseudo-queries were inside the column-stage context when their embeddings were computed; real queries are not.
- The bound is on the expected disagreement, marginal over the calibration draw; with |B| = 256 (128 for N=1024) a
  single table can exceed alpha by chance. With |B| = 128 and alpha = 0.01 the rule allows 0 flips above tau.
- Speedups use fit-time timings on a shared 2-core CPU (two processes may run side by side); single runs, no error bars.
- Token order scoring is the symmetric-pruning score, not tuned for this method.

## Confirmation plan (run once)
Seeds 202 and 303 on the 6 tasks (12 cells) + 6 extra families from `h.EXTRA` (one fixed split each) = 18 cells, both alphas.
Outputs: `conf/<cell>.json`, `conf/<cell>.npz` (per-row audit arrays), `verify.py` recomputes everything from the npz.

## Development evidence at freeze time (seed 101, known before confirmation)
- Primary rule, 5 dev cells run (adult, bank_marketing, phishing, satimage, spambase): realized disagreement <= alpha in 4/5 at alpha 0.02 (spambase 0.0215) and 4/5 at alpha 0.01 (satimage 0.0137); project gate passes 3/5 at alpha 0.02 (satimage fails on KL 0.035; spambase on KL 0.023 and accuracy -1.4 pt) and 4/5 at alpha 0.01.
- '+kl' variant fixes spambase but not satimage (KL 0.032 after the cascade), so KL-driven gate failures are expected in confirmation. No further changes were made.
- r* was 0.33 in every dev cell except adult at alpha 0.01 (0.5).

## Freeze
Frozen at 2026-12-11 16:15:50 EST, before the method was run on any of seeds 202/303 or h.EXTRA. sha256:
(Wording corrected at 16:16 for accuracy: the six h.EXTRA files had been opened once at 16:07, only to print array shapes and class counts; seeds 202/303 had not been loaded at all.)
    92c350da5272f7964279b24c1803a0b00f74c73a5e2eafd33893b4caf5b6349f  cascade.py
    ca04b0dad7cb21e8ae637d61778190e80b208b6bad7f5e61b0fa29137e367db7  run.py
    fbd9cd6491c6496cc8d95223f64b9076c4e2c0a14ac38cec312c208a11b492b3  verify.py
    d81077910f7b203e810a49d7bf09b85cb56832d4d9d7b911fb952d820beb11bf  confirm.sh

## Amendment at 16:16:34 (before any confirmation output existed or was read)
The confirmation launch of 16:15:51 was stopped after about 40 s; no cell had finished (no json/npz/log line written).
Reason: the last dev cell (adult, final code) returned c_0.5 = 0.32 for an 11/18 token ratio, a preemption artefact of
median-of-3 timing while three processes shared two cores. Single change: pre-ICL timings use the min of 3 instead of the median.
Nothing else was touched. New sha256:
    92d5cc54fce2d706eb0ff1e37a0e583289df553bcf656111776454423bb18bb7  cascade.py
    ca04b0dad7cb21e8ae637d61778190e80b208b6bad7f5e61b0fa29137e367db7  run.py
    fbd9cd6491c6496cc8d95223f64b9076c4e2c0a14ac38cec312c208a11b492b3  verify.py
    d81077910f7b203e810a49d7bf09b85cb56832d4d9d7b911fb952d820beb11bf  confirm.sh
