# v2 specification (written by the chief at the time stamped below, BEFORE reading any v1 confirmation number)

Motivation, from development seed 101 only: (1) v1's fit overhead is 28-102 s per table, dominated by
single-group-removal scoring; attention rollout gives the same cascade result at keep 0.5 with 0.13 s of
selection (cheapfit/RESULTS.md). (2) v1's risk control bounds class flips only; on dev, cells at keep 0.33
kept flips near alpha but exceeded the gate's KL limit. v2 therefore fixes the keep ratio and adds a KL risk.

Changes relative to cascade/FROZEN.md (everything else identical):
1. Token order: attention rollout through the three row-stage blocks, computed from the exact support pass
   (cheapfit implementation), instead of single-group-removal scoring.
2. Keep ratio fixed at r = 0.5. No ratio selection.
3. Ridge strength fixed at lam = 1e-5 (relative, as in v1). No lambda selection.
4. Because nothing is selected, ALL calibration rows C (N//4 rows) calibrate the threshold (no A/B split).
   W is still fitted on context rows K only.
5. Two risks, each controlled by conformal risk control on C; the threshold is the larger of the two:
   - flip risk: loss_i = flip_i * 1[m_i >= tau], level alpha_flip = 0.01;
   - KL risk: loss_i = min(KL_i, 1) * 1[m_i >= tau], KL_i = KL(exact_i || cheap_i) in nats, level alpha_kl = 0.01.
   tau(D, loss, alpha) = smallest observed margin tau with (sum_i loss_i(tau) + 1) / (|D| + 1) <= alpha, else +inf.
   tau_hat = max(tau_flip, tau_kl). tau_hat = +inf means the table is not pruned.
6. Calibration ICL: exact and cheap pseudo-queries go through ONE ICL pass against context K.
7. Evaluation protocol: one development run on seed 101 (6 tasks) to catch bugs, no tuning afterwards; then the
   same 18 held-out cells as v1, run once. The held-out cells were already used once for v1's confirmation;
   v2's constants above were fixed without knowledge of those results.
Reported per cell: tau_hat, f, realized disagreement, KL, accuracy delta, gate, fit overhead (s) next to the stock
fit time (s), pre-ICL and end-to-end query speedups, break-even query rows.
written 2026-12-11 16:28:38 container time
