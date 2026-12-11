# Novelty verification (tabular foundation models), 11 Dec 2026

Three verifier passes, web search and page fetches only (about 50 calls in total). "Read" means the
page text was read through a fetch summariser, not the PDF itself. A search cannot prove novelty;
these are the closest priors found, and the wording that stays defensible.

## Verdicts

| Idea | Verdict | Closest prior | What remains claimable |
|---|---|---|---|
| Pruning feature-group tokens (not columns) in a frozen TabICLv2 | Novel in tabular FMs, but it **fails the fidelity gate** on its own | TabICLv2 (arXiv 2602.11139) ablates grouping only by removing it or enlarging k; TabPFN-3 (2605.13986) caps raw columns per estimator; GOTabPFN (2606.05441) pools features before a frozen TabPFN-2.5 | Use only as the cheap path of the cascade |
| Skipping the 4 dead CLS placeholder columns in the column stage (bit-exact) | **Taken**: reported upstream | soda-inria/tabicl issue #155 (7 Sep 2026, open) and PR #156 (open, unmerged; "about 1.05x to 1.1x up to 25 features"); v2.2.1 does not include it | "We independently confirm #155"; nothing more unless a patch also covers the KV-cache path |
| Averaged attention maps as a token-importance score | Partially anticipated | TabPFN-Wide (2510.06162) averages feature attention as an importance score, for interpretability only | First use as a pruning criterion, if it is used at all |
| Support set as a free calibration set for per-table compression | Partially anticipated | TACTICL (2608.10837) uses a held-out search split for per-task layer dropping; Cannistraci and Vogt (2610.13253) choose a compression width by a label-free KL tolerance with a closed-form ridge translator | Do **not** claim "first to calibrate on the support set" or "first closed-form repair" |
| Query-only cheap path with exact support and ridge repair | Partially anticipated | Same two papers; fit-once caching ships in TabICL (`kv_cache`) | Only the support/query asymmetry |
| **Calibrated exact-fallback cascade** (cheap pre-ICL path for all rows, exact re-run of low-margin rows, threshold set by conformal risk control on held-out support rows) | **Partially anticipated; the combination was not found in tabular FMs** | TabSwift (2606.07345): per-row early exit on a learned exit score with a hand-set threshold, final-layer fallback, trained heads, no guarantee. Jazbec et al., "Fast yet Safe" (NeurIPS 2024, 2405.20915): risk-controlled early-exit thresholds, general ML. Early Stopping Tabular ICL (2506.21387): dataset-level entropy threshold swept by hand | See below |

## Defensible claim

"To our knowledge, the first inference scheme for a frozen tabular in-context model that pairs an
approximate pre-ICL path with per-row fallback to the exact model and sets the acceptance threshold
per table by conformal risk control on held-out context rows, bounding the expected rate of accepted
rows whose predicted class differs from the exact model, with no extra data, retraining or added heads."

Do not claim as firsts: per-query adaptive compute or early exit in tabular FMs (TabSwift; Kuken et
al.); risk-controlled early exit (Jazbec et al.; Schuster et al., Confident Adaptive Transformers);
label-free per-table choice of a compression level (Cannistraci and Vogt); conformal methods on
TabPFN/TabICL (uncertainty-only work exists).

## Sentence to disclose the closest prior

"TabSwift already gates each query on a learned exit score and falls back to the final layer, and
Jazbec et al. calibrate early-exit thresholds with distribution-free risk control; we bring the two
together for approximate pre-ICL computation in an unmodified model, replacing trained exit heads and
a hand-set threshold with a per-table threshold calibrated on held-out context rows."

## Weak points a reviewer can raise (from the verifier)

1. **Exchangeability gap.** Held-out support rows are scored with a reduced context (N minus the
   calibration rows) while real queries see all N. The guarantee is exact only for the reduced
   context; with the full context it is an approximation that has to be checked empirically.
2. **Selection and calibration must not share rows.** Choosing the keep ratio and the threshold on
   the same rows breaks plain conformal risk control. The frozen method uses disjoint halves.
3. **Labels are not needed** for the controlled risk (disagreement with the exact model), so
   unlabeled query rows could calibrate too; using support rows is a convenience, not a necessity.
4. **Fidelity, not accuracy.** The bound is marginal over rows and relative to the exact model.

## Not verified

SCFF (not found in searches), TabPFN-3 code, the TabICLv2 appendix past the first 100k characters
(A.4 and H), arXiv 2606.02106 (fetch failed), and the PDFs of abstract-only items. Bibliographic
details of 2026 arXiv papers come from the verifier's reading and should be checked before citing.
