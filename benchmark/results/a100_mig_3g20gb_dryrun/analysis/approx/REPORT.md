# tabicl-fast benchmark report

Tiers analysed: approx. Devices: NVIDIA A100-SXM4-40GB MIG 3g.20gb. Fork commits: 0fae1a15bb3f. 312 arm-session timings over 12 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`: no completed results in approx.

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, approx tier, confirmation data, auto, 1 view(s), 3 workloads: latency -16.5% [-20.4, -12.5] vs fastest stock arm; 3 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, approx tier, confirmation data, fp32, 1 view(s), 3 workloads: latency -10.0% [-16.0, -6.3] vs fastest stock arm; 1 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

_No tiled arms in the analysed tiers._

## Approximate arms: tied row attention

These arms change predictions and are not part of any exact result above. Each is compared with `stock_kv` on the same data. Per-workload gate: KL(stock_kv || arm) <= 0.02, class agreement >= 0.98, accuracy loss <= 0.01. An arm passes when at least 83% of its workloads pass, its mean KL is <= 0.02 and no workload has agreement below 0.9. `predict` is one warm prediction, `fit` the warm cache build (which includes calibration), `fit+predict` one of each; all relative to `stock_kv`. Pre-declared arm: `approx_tied_rho`.

- `approx_tied_rho`, single view: auto: gate FAIL, prediction -11.7% [-17.8, -6.3]; fp32: gate FAIL, prediction -15.8% [-28.1, -6.4]. **Target (gate passed in both precisions, prediction >=10% faster than `stock_kv`, interval below 0): NOT MET.**

| precision | n_estimators | arm | passed | mean_kl | min_class_agreement | max_accuracy_loss | predict | fit | fit_plus_predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| auto | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9648 | +0.0024 | -11.7% [-17.8, -6.3] | -3.6% | -5.5% | FAIL |
| auto | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9658 | +0.0024 | -27.4% [-34.5, -22.1] | -3.6% | -8.3% | FAIL |
| auto | 1 | approx_tied_rho_query | 1/6 | 0.0459 | 0.8066 | +0.0425 | -11.3% [-18.8, -3.7] | +2.9% | -0.4% | FAIL |
| auto | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9834 | +0.0044 | -7.2% [-12.8, -2.4] | +21.2% | +14.1% | PASS |
| fp32 | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9629 | +0.0034 | -15.8% [-28.1, -6.4] | -9.4% | -11.7% | FAIL |
| fp32 | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9629 | +0.0034 | -25.3% [-35.1, -19.3] | -9.4% | -14.0% | FAIL |
| fp32 | 1 | approx_tied_rho_query | 1/6 | 0.0449 | 0.8096 | +0.0435 | -16.9% [-27.0, -10.8] | +0.5% | -5.1% | FAIL |
| fp32 | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9834 | +0.0034 | -13.1% [-16.3, -10.1] | +10.7% | +4.1% | PASS |

Per workload:

| workload | features | arm | tied | kl | agreement | acc. loss | predict | fit | fit+predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho | 0.50 | 0.0001 | 0.9995 | -0.0005 | -8.3% | -4.1% | -3.5% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 0.9995 | -0.0005 | -22.0% | -4.1% | -7.7% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_query | 0.50 | 0.0038 | 0.9917 | +0.0015 | -10.5% | +0.8% | -1.4% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9985 | -0.0005 | -8.2% | +12.8% | +9.2% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho | 0.50 | 0.0001 | 0.9995 | -0.0005 | -11.5% | -8.2% | -9.2% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 0.9995 | -0.0005 | -19.5% | -8.2% | -11.3% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_query | 0.50 | 0.0037 | 0.9917 | +0.0015 | -12.3% | -3.3% | -5.8% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9980 | -0.0010 | -14.1% | +4.1% | -0.9% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9971 | -0.0010 | -24.5% | -3.9% | -7.4% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9971 | -0.0010 | -42.6% | -3.9% | -10.2% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_query | 0.50 | 0.0394 | 0.9468 | +0.0259 | -26.0% | +0.3% | -3.9% | FAIL |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9961 | -0.0020 | -6.7% | +15.9% | +11.6% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9937 | +0.0005 | -0.0% | -2.3% | -2.3% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9937 | +0.0005 | -19.1% | -2.3% | -5.6% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_query | 0.50 | 0.0329 | 0.9536 | +0.0220 | -10.0% | -4.0% | -5.1% | FAIL |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9956 | +0.0005 | -8.1% | +14.7% | +10.2% | pass |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9648 | -0.0029 | -16.2% | +1.7% | -5.7% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9658 | -0.0029 | -18.8% | +1.7% | -6.1% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_query | 0.50 | 0.0428 | 0.8467 | +0.0400 | -16.9% | +16.2% | +3.6% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9902 | +0.0029 | -19.4% | +65.1% | +33.3% | pass |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9629 | -0.0049 | -41.3% | -28.6% | -34.3% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9629 | -0.0049 | -47.0% | -28.6% | -37.1% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_query | 0.50 | 0.0430 | 0.8438 | +0.0420 | -39.5% | +6.0% | -14.7% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9888 | +0.0034 | -20.2% | +12.2% | -2.8% | pass |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9800 | +0.0024 | -7.5% | -1.6% | -2.3% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9800 | +0.0024 | -27.1% | -1.6% | -4.7% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_query | 0.50 | 0.0323 | 0.9189 | +0.0137 | -7.5% | +1.7% | +1.8% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9917 | -0.0010 | -8.0% | +21.5% | +17.5% | pass |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9790 | +0.0034 | -12.1% | -3.7% | -5.4% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9790 | +0.0034 | -21.7% | -3.7% | -7.2% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_query | 0.50 | 0.0322 | 0.9204 | +0.0137 | -10.1% | -2.9% | -4.3% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9932 | +0.0005 | -9.3% | +26.5% | +19.4% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho | 0.50 | 0.0015 | 0.9956 | +0.0005 | -9.6% | -11.5% | -10.9% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0015 | 0.9956 | +0.0005 | -26.5% | -11.5% | -14.1% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_query | 0.50 | 0.0241 | 0.9795 | +0.0020 | +4.2% | -5.4% | -3.5% | FAIL |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_sensitivity | 0.50 | 0.0026 | 0.9927 | +0.0044 | +0.9% | +6.7% | +5.3% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho | 0.50 | 0.0014 | 0.9956 | -0.0005 | -9.6% | -8.8% | -9.0% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9956 | -0.0005 | -18.6% | -8.8% | -11.1% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_query | 0.50 | 0.0242 | 0.9795 | +0.0029 | -12.3% | -3.2% | -4.7% | FAIL |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_sensitivity | 0.50 | 0.0025 | 0.9946 | +0.0024 | -13.3% | +2.4% | -1.2% | pass |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho | 0.50 | 0.0040 | 0.9702 | +0.0000 | -2.3% | -1.9% | -2.8% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0040 | 0.9702 | +0.0000 | -25.0% | -1.9% | -6.5% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_query | 0.50 | 0.1330 | 0.8066 | +0.0425 | -8.3% | +5.0% | +1.5% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9834 | +0.0010 | -0.7% | +13.4% | +9.9% | pass |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho | 0.50 | 0.0039 | 0.9702 | +0.0020 | -13.9% | -1.9% | -5.3% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0039 | 0.9702 | +0.0020 | -20.8% | -1.9% | -6.8% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_query | 0.50 | 0.1334 | 0.8096 | +0.0435 | -12.9% | +11.3% | +5.4% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9834 | +0.0034 | -12.9% | +6.1% | +1.3% | pass |

## All arms

### approx (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -24.8% [-27.1, -22.0] | -24.8% [-27.1, -22.0] | -62.5% [-66.2, -60.5] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -17.4% [-21.9, -13.5] | -17.4% [-21.9, -13.5] | -59.0% [-64.4, -55.8] | n/a | 3 | 0 | pass |
| fork_graph_overlap_auto | 3 | -17.1% [-21.9, -12.6] | -17.1% [-21.9, -12.6] | -58.9% [-64.5, -55.7] | +0.0% [-0.0, +0.2] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -16.5% [-20.4, -12.5] | -16.5% [-20.4, -12.5] | -58.8% [-64.2, -55.8] | n/a | 3 | 0 | pass |
| fork_overlap_auto | 3 | -16.4% [-20.8, -12.4] | -16.4% [-20.8, -12.4] | -58.8% [-64.3, -55.8] | -0.1% [-0.5, +0.2] | 3 | 0 | pass |
| fork_branchless | 3 | -10.8% [-12.8, -8.8] | -10.8% [-12.8, -8.8] | -54.8% [-57.3, -53.4] | n/a | 2 | 0 | pass |
| fork_tiled_auto | 3 | -9.7% [-11.1, -7.2] | -9.7% [-11.1, -7.2] | -54.1% [-56.2, -52.8] | n/a | 2 | 0 | pass |
| fork_allocator | 3 | -9.6% [-11.2, -7.5] | -9.6% [-11.2, -7.5] | -55.0% [-58.8, -52.7] | n/a | 2 | 0 | pass |
| approx_tied_rho_query | 3 | -8.8% [-10.5, -7.5] | -8.8% [-10.5, -7.5] | -51.8% [-54.2, -46.6] | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 3 | -6.1% [-8.3, -2.3] | -6.1% [-8.3, -2.3] | -54.8% [-59.1, -52.3] | n/a | 0 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 3 | -5.7% [-8.2, -0.7] | -5.7% [-8.2, -0.7] | -53.9% [-59.1, -49.1] | n/a | 0 | 0 | pass (approx. gate) |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -48.8% [-50.5, -46.9] | n/a | 0 | 0 | pass |
| stock_nocache | 3 | +95.3% [+88.4, +102.0] | +95.3% [+88.4, +102.0] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -20.7% [-21.7, -19.5] | -20.7% [-21.7, -19.5] | -61.4% [-62.8, -59.2] | n/a | 3 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 3 | -12.5% [-13.9, -11.5] | -12.5% [-13.9, -11.5] | -57.5% [-59.3, -54.3] | n/a | 3 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 3 | -12.1% [-14.1, -9.3] | -12.1% [-14.1, -9.3] | -57.7% [-60.1, -53.9] | n/a | 2 | 0 | pass (approx. gate) |
| approx_tied_rho_query | 3 | -11.8% [-12.9, -10.1] | -11.8% [-12.9, -10.1] | -56.9% [-59.4, -52.7] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -10.7% [-16.8, -6.8] | -10.7% [-16.8, -6.8] | -56.4% [-56.6, -56.0] | n/a | 1 | 0 | pass |
| fork_graph_overlap_auto | 3 | -10.6% [-16.3, -7.1] | -10.6% [-16.3, -7.1] | -56.3% [-56.7, -56.0] | -0.0% [-0.2, +0.1] | 1 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -10.0% [-16.0, -6.3] | -10.0% [-16.0, -6.3] | -56.2% [-56.5, -55.8] | n/a | 1 | 0 | pass |
| fork_overlap_auto | 3 | -10.0% [-15.4, -6.2] | -10.0% [-15.4, -6.2] | -56.1% [-56.5, -56.0] | -0.0% [-0.2, +0.1] | 1 | 0 | pass |
| fork_branchless | 3 | -7.0% [-11.4, -4.2] | -7.0% [-11.4, -4.2] | -54.6% [-55.5, -53.8] | n/a | 1 | 0 | pass |
| fork_allocator | 3 | -6.1% [-9.9, -3.4] | -6.1% [-9.9, -3.4] | -54.1% [-55.1, -52.8] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 3 | -5.6% [-9.0, -3.0] | -5.6% [-9.0, -3.0] | -53.9% [-54.9, -52.5] | n/a | 0 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -51.8% [-53.9, -49.4] | n/a | 0 | 0 | pass |
| stock_nocache | 3 | +107.5% [+97.5, +116.8] | +107.5% [+97.5, +116.8] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 2 | -35.0% [-42.6, -26.5] | -35.0% [-42.6, -26.5] | -59.0% [-60.8, -57.0] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 2 | -30.1% [-38.5, -20.7] | -30.1% [-38.5, -20.7] | -56.6% [-58.7, -54.4] | n/a | 2 | 0 | pass |
| fork_graph_overlap_auto | 2 | -30.1% [-38.9, -20.1] | -30.1% [-38.9, -20.1] | -56.1% [-57.9, -54.2] | -0.1% [-0.3, +0.0] | 2 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -29.4% [-37.9, -19.7] | -29.4% [-37.9, -19.7] | -56.1% [-58.3, -53.8] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 2 | -29.0% [-37.5, -19.4] | -29.0% [-37.5, -19.4] | -56.1% [-58.0, -54.0] | +0.0% [-0.3, +0.3] | 2 | 0 | pass |
| fork_branchless | 2 | -22.9% [-30.8, -14.0] | -22.9% [-30.8, -14.0] | -52.0% [-55.1, -48.7] | n/a | 2 | 0 | pass |
| fork_allocator | 2 | -21.5% [-28.8, -13.4] | -21.5% [-28.8, -13.4] | -51.2% [-54.7, -47.5] | n/a | 2 | 0 | pass |
| fork_tiled_auto | 2 | -21.0% [-27.9, -13.5] | -21.0% [-27.9, -13.5] | -51.5% [-54.9, -47.9] | n/a | 2 | 0 | pass |
| approx_tied_rho | 2 | -17.4% [-24.5, -9.6] | -17.4% [-24.5, -9.6] | -47.2% [-50.4, -43.7] | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 2 | -12.2% [-26.0, +4.2] | -12.2% [-26.0, +4.2] | -44.1% [-44.1, -44.1] | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 2 | -3.0% [-6.7, +0.9] | -3.0% [-6.7, +0.9] | -40.5% [-46.2, -34.2] | n/a | 0 | 0 | pass (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -41.1% [-46.7, -34.9] | n/a | 0 | 0 | pass |
| stock_nocache | 2 | +69.7% [+53.6, +87.5] | +69.7% [+53.6, +87.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 2 | -18.9% [-19.1, -18.6] | -18.9% [-19.1, -18.6] | -60.2% [-61.4, -59.0] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_overlap_auto | 2 | -12.4% [-15.0, -9.6] | -12.4% [-15.0, -9.6] | -56.9% [-57.3, -56.5] | +0.0% [-0.1, +0.2] | 1 | 0 | pass |
| fork_graph_serial_auto | 2 | -12.3% [-15.1, -9.5] | -12.3% [-15.1, -9.5] | -56.9% [-57.2, -56.6] | n/a | 1 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -11.2% [-13.1, -9.2] | -11.2% [-13.1, -9.2] | -56.5% [-57.0, -56.1] | n/a | 1 | 0 | pass |
| approx_tied_rho_query | 2 | -11.2% [-12.3, -10.0] | -11.2% [-12.3, -10.0] | -55.5% [-57.4, -53.6] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_overlap_auto | 2 | -10.8% [-13.0, -8.6] | -10.8% [-13.0, -8.6] | -56.5% [-56.9, -56.0] | +0.1% [-0.1, +0.2] | 1 | 0 | pass |
| approx_tied_sensitivity | 2 | -10.7% [-13.3, -8.1] | -10.7% [-13.3, -8.1] | -55.8% [-58.5, -52.8] | n/a | 1 | 0 | pass (approx. gate) |
| fork_branchless | 2 | -7.7% [-9.3, -6.1] | -7.7% [-9.3, -6.1] | -54.2% [-55.3, -53.0] | n/a | 0 | 0 | pass |
| fork_allocator | 2 | -6.1% [-7.8, -4.3] | -6.1% [-7.8, -4.3] | -53.8% [-55.0, -52.6] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 2 | -5.9% [-7.8, -4.0] | -5.9% [-7.8, -4.0] | -53.4% [-54.7, -52.1] | n/a | 0 | 0 | pass |
| approx_tied_rho | 2 | -4.9% [-9.6, -0.0] | -4.9% [-9.6, -0.0] | -53.5% [-56.7, -50.1] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -50.3% [-52.1, -48.4] | n/a | 0 | 0 | pass |
| stock_nocache | 2 | +101.2% [+93.9, +108.8] | +101.2% [+93.9, +108.8] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (wide data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_sensitivity | 1 | -19.4% | -19.4% | -66.7% | n/a | 1 | 0 | pass (approx. gate) |
| approx_tied_rho_fixed_auto | 1 | -18.8% | -18.8% | -66.8% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -16.9% | -16.9% | -66.1% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -16.2% | -16.2% | -66.3% | n/a | 1 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 1 | -6.9% | -6.9% | -62.0% | n/a | 0 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -6.6% | -6.6% | -62.0% | n/a | 0 | 0 | pass |
| fork_graph_overlap_auto | 1 | -6.1% | -6.1% | -61.7% | +0.8% | 0 | 0 | pass |
| fork_tiled_auto | 1 | -6.0% | -6.0% | -61.6% | n/a | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -59.2% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | +15.9% | +15.9% | -52.3% | n/a | 0 | 1 | pass |
| fork_allocator | 1 | +18.4% | +18.4% | -51.8% | n/a | 0 | 1 | pass |
| fork_overlap_auto | 1 | +26.4% | +26.4% | -49.0% | +32.9% | 0 | 1 | pass |
| stock_nocache | 1 | +145.2% | +145.2% | +0.0% | n/a | 0 | 1 | pass |

### approx (wide data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -47.0% | -47.0% | -74.8% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -41.3% | -41.3% | -71.9% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -39.5% | -39.5% | -70.9% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -20.2% | -20.2% | -62.2% | n/a | 1 | 0 | pass (approx. gate) |
| fork_tiled_fixed_auto | 1 | -11.3% | -11.3% | -57.8% | n/a | 1 | 0 | pass |
| fork_tiled_auto | 1 | -10.8% | -10.8% | -57.6% | n/a | 1 | 0 | pass |
| fork_overlap_auto | 1 | -9.5% | -9.5% | -56.8% | +2.5% | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -52.4% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | +25.3% | +25.3% | -40.1% | n/a | 0 | 1 | pass |
| fork_allocator | 1 | +25.7% | +25.7% | -40.3% | n/a | 0 | 1 | pass |
| fork_graph_serial_auto | 1 | +76.2% | +76.2% | -16.0% | n/a | 0 | 1 | pass |
| fork_graph_overlap_auto | 1 | +79.7% | +79.7% | -14.1% | -0.0% | 0 | 1 | pass |
| stock_nocache | 1 | +110.2% | +110.2% | +0.0% | n/a | 0 | 1 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| approx | auto | fork_allocator | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_branchless | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_graph_overlap_auto | 12 | 0 | 1.43e-02 | 0.9971 |
| approx | auto | fork_graph_serial_auto | 12 | 0 | 1.43e-02 | 0.9971 |
| approx | auto | fork_overlap_auto | 12 | 0 | 1.43e-02 | 0.9971 |
| approx | auto | fork_tiled_auto | 12 | 0 | 1.43e-02 | 0.9971 |
| approx | auto | fork_tiled_fixed_auto | 12 | 0 | 1.43e-02 | 0.9971 |
| approx | auto | stock_kv | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | stock_nocache | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_allocator | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_branchless | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_graph_overlap_auto | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_graph_serial_auto | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_overlap_auto | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_tiled_auto | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | fork_tiled_fixed_auto | 12 | 0 | 5.90e-06 | 1.0000 |
| approx | fp32 | stock_kv | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | stock_nocache | 12 | 0 | 5.96e-06 | 1.0000 |

**Warning:** CUDA graphs were re-captured during timed rounds on 1 workload(s) (christine-s2048-q2048-e1-fp32...). Those graph-arm timings include capture cost; raise `--max-graph-plans`.

**Warning:** a fixed-plan arm ran out of memory and fell back to managed tiles on 1 workload(s) (christine-s2048-q2048-e1-fp32...). Timings of fixed-plan, overlap and graph arms on those workloads are not what their names say; see the job logs.

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | approx_tied_rho | 1358.3 | +31.0% | 1.74 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_auto | 62.3 | -94.0% | 1.53 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.55 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.5 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.51 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | approx_tied_rho | 2359.6 | +37.2% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.3 | -97.6% | 1.34 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.29 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.3 | +110.8% | 1.29 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | approx_tied_rho | 434.4 | +32.4% | 1.74 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.0 | -81.4% | 1.52 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.5 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | approx_tied_rho | 756.4 | +39.4% | 1.43 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -92.6% | 1.32 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 542.5 | +0.0% | 1.32 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 542.5 | +0.0% | 1.3 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.1 | +110.9% | 1.29 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | approx_tied_rho | 11811.5 | +12.2% | 1.86 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_graph_overlap_auto | 72.6 | -99.3% | 1.66 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 2443.5 | -76.8% | 1.66 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_kv | 10529.7 | +0.0% | 1.63 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_nocache | 13021.0 | +23.7% | 1.7 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | approx_tied_rho | 15853.1 | +14.2% | 1.57 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 4883.4 | -64.8% | 1.49 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 4055.0 | -70.8% | 1.48 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_kv | 13881.3 | +0.0% | 1.46 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_nocache | 18032.1 | +29.9% | 1.49 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | approx_tied_rho | 7087.0 | -48.2% | 12.87 | 25776.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_graph_overlap_auto | 3122.7 | -77.2% | 1.82 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_tiled_fixed_auto | 2492.6 | -81.8% | 1.83 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_kv | 13677.7 | +0.0% | 1.78 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_nocache | 9897.5 | -27.6% | 23.55 | 51552.0 | 0 |
| jannis-s2048-q2048-e1-auto | approx_tied_rho | 459.2 | +30.4% | 1.76 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.4 | -82.8% | 1.54 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.54 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.51 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.52 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | approx_tied_rho | 797.9 | +37.1% | 1.44 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -93.1% | 1.35 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 582.2 | +0.0% | 1.33 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 582.2 | +0.0% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.1% | 1.29 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | approx_tied_rho | 963.7 | +30.5% | 1.74 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.9 | -91.7% | 1.55 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.53 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.51 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | approx_tied_rho | 1678.4 | +37.2% | 1.44 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.7 | -96.6% | 1.33 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.33 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.3 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2585.3 | +111.3% | 1.31 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | approx_tied_rho | 1201.1 | +31.0% | 1.74 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.3 | -93.3% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.5 | +0.0% | 1.53 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.2 | +0.0% | 1.5 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.51 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | approx_tied_rho | 2084.4 | +37.2% | 1.44 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.1 | -97.3% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.33 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.3 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.3 | 0.0 | 0 |

## Failures

| tier | workload | file | arm | error |
|---|---|---|---|---|
| approx | christine-s2048-q2048-e8-auto | timing-s0.json |  | process exited with code -9 |
| approx | christine-s2048-q2048-e8-auto | timing-s1.json |  | process exited with code -9 |

## Figures

![fig_arms.png](fig_arms.png)

![fig_memory.png](fig_memory.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
