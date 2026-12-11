# tabicl-fast benchmark report

Tiers analysed: approx. Devices: NVIDIA A100-SXM4-80GB. Fork commits: 0fae1a15bb3f. 338 arm-session timings over 13 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`: no completed results in approx.

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, approx tier, confirmation data, auto, 1 view(s), 3 workloads: latency -24.7% [-30.4, -17.3] vs fastest stock arm; 3 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, approx tier, confirmation data, fp32, 1 view(s), 3 workloads: latency -11.8% [-13.0, -9.5] vs fastest stock arm; 2 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

_No tiled arms in the analysed tiers._

## Approximate arms: tied row attention

These arms change predictions and are not part of any exact result above. Each is compared with `stock_kv` on the same data. Per-workload gate: KL(stock_kv || arm) <= 0.02, class agreement >= 0.98, accuracy loss <= 0.01. An arm passes when at least 83% of its workloads pass, its mean KL is <= 0.02 and no workload has agreement below 0.9. `predict` is one warm prediction, `fit` the warm cache build (which includes calibration), `fit+predict` one of each; all relative to `stock_kv`. Pre-declared arm: `approx_tied_rho`.

- `approx_tied_rho`, single view: auto: gate FAIL, prediction +1.4% [-12.9, +17.8]; fp32: gate FAIL, prediction -10.0% [-19.4, -0.9]. **Target (gate passed in both precisions, prediction >=10% faster than `stock_kv`, interval below 0): NOT MET.**

| precision | n_estimators | arm | passed | mean_kl | min_class_agreement | max_accuracy_loss | predict | fit | fit_plus_predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| auto | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9629 | +0.0005 | +1.4% [-12.9, +17.8] | -0.5% | -0.8% | FAIL |
| auto | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9629 | +0.0005 | -27.5% [-31.6, -23.7] | -0.5% | -4.8% | FAIL |
| auto | 1 | approx_tied_rho_query | 1/6 | 0.0458 | 0.8066 | +0.0425 | -5.6% [-15.5, +6.4] | +0.7% | -1.1% | FAIL |
| auto | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9834 | +0.0044 | -3.9% [-12.1, +9.5] | +25.6% | +19.9% | PASS |
| auto | 8 | approx_tied_rho | 1/1 | 0.0007 | 0.9829 | -0.0005 | -16.8% | +0.8% | -3.7% | PASS |
| auto | 8 | approx_tied_rho_fixed_auto | 1/1 | 0.0007 | 0.9819 | -0.0005 | -42.6% | +0.8% | -9.1% | PASS |
| auto | 8 | approx_tied_rho_query | 0/1 | 0.0175 | 0.9517 | +0.0024 | -16.0% | +5.0% | +0.4% | FAIL |
| auto | 8 | approx_tied_sensitivity | 1/1 | 0.0001 | 0.9902 | +0.0010 | -10.4% | +20.8% | +13.6% | PASS |
| fp32 | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9629 | +0.0034 | -10.0% [-19.4, -0.9] | -5.3% | -7.4% | FAIL |
| fp32 | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9629 | +0.0034 | -24.1% [-33.5, -17.4] | -5.3% | -10.3% | FAIL |
| fp32 | 1 | approx_tied_rho_query | 1/6 | 0.0449 | 0.8096 | +0.0435 | -11.2% [-19.9, -3.8] | +0.3% | -3.5% | FAIL |
| fp32 | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9834 | +0.0034 | -9.0% [-17.3, -2.7] | +12.4% | +6.4% | PASS |

Per workload:

| workload | features | arm | tied | kl | agreement | acc. loss | predict | fit | fit+predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho | 0.50 | 0.0001 | 0.9995 | -0.0005 | -22.5% | +0.6% | -3.2% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 0.9995 | -0.0005 | -35.4% | +0.6% | -5.5% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_query | 0.50 | 0.0038 | 0.9917 | +0.0015 | -23.3% | -0.8% | -4.4% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9985 | -0.0005 | -14.9% | +16.1% | +9.9% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho | 0.50 | 0.0001 | 0.9995 | -0.0005 | -13.4% | -9.0% | -10.3% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 0.9995 | -0.0005 | -23.1% | -9.0% | -12.0% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_query | 0.50 | 0.0037 | 0.9917 | +0.0015 | -13.3% | -7.4% | -8.7% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9980 | -0.0010 | -8.8% | +6.1% | +3.2% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9976 | -0.0005 | +28.9% | -1.5% | +1.7% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9976 | -0.0005 | -30.3% | -1.5% | -4.2% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_query | 0.50 | 0.0395 | 0.9473 | +0.0254 | -2.3% | -7.5% | -7.0% | FAIL |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9956 | -0.0024 | -5.5% | +35.7% | +31.9% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9937 | +0.0005 | -0.7% | +0.5% | +0.3% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9937 | +0.0005 | -14.9% | +0.5% | -1.6% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_query | 0.50 | 0.0329 | 0.9536 | +0.0220 | -1.1% | -0.5% | -0.4% | FAIL |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9956 | +0.0005 | +1.0% | +16.9% | +14.8% | pass |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9629 | -0.0029 | -14.8% | +5.3% | -1.3% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9629 | -0.0029 | -20.4% | +5.3% | -3.1% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_query | 0.50 | 0.0419 | 0.8540 | +0.0396 | -13.3% | +12.7% | +3.7% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9868 | +0.0034 | -13.9% | +55.0% | +32.0% | pass |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9629 | -0.0049 | -30.0% | -17.6% | -23.4% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9629 | -0.0049 | -44.7% | -17.6% | -29.9% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_query | 0.50 | 0.0430 | 0.8438 | +0.0420 | -30.1% | +5.1% | -10.8% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9888 | +0.0034 | -27.1% | +6.4% | -9.9% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho | 0.50 | 0.0007 | 0.9829 | -0.0005 | -16.8% | +0.8% | -3.7% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0007 | 0.9819 | -0.0005 | -42.6% | +0.8% | -9.1% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho_query | 0.50 | 0.0175 | 0.9517 | +0.0024 | -16.0% | +5.0% | +0.4% | FAIL |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9902 | +0.0010 | -10.4% | +20.8% | +13.6% | pass |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9790 | +0.0005 | +6.8% | -3.5% | -2.5% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9790 | +0.0005 | -29.3% | -3.5% | -6.2% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_query | 0.50 | 0.0324 | 0.9189 | +0.0137 | +23.8% | +1.4% | +3.9% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9912 | -0.0015 | -4.0% | +19.2% | +16.9% | pass |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9790 | +0.0034 | +5.8% | -2.8% | -1.6% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9790 | +0.0034 | -17.0% | -2.8% | -4.6% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_query | 0.50 | 0.0322 | 0.9204 | +0.0137 | -1.2% | -0.2% | -0.2% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9932 | +0.0005 | -2.5% | +18.9% | +16.1% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho | 0.50 | 0.0015 | 0.9956 | +0.0005 | -5.6% | -0.9% | -1.5% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0015 | 0.9956 | +0.0005 | -24.4% | -0.9% | -4.0% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_query | 0.50 | 0.0241 | 0.9795 | +0.0020 | -5.0% | +0.5% | -0.2% | FAIL |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_sensitivity | 0.50 | 0.0026 | 0.9927 | +0.0044 | +30.2% | +18.1% | +19.6% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho | 0.50 | 0.0014 | 0.9956 | -0.0005 | -6.6% | -0.8% | -4.0% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9956 | -0.0005 | -21.5% | -0.8% | -5.7% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_query | 0.50 | 0.0242 | 0.9795 | +0.0029 | -8.1% | +3.7% | +0.6% | FAIL |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_sensitivity | 0.50 | 0.0025 | 0.9946 | +0.0024 | -7.0% | +14.5% | +8.3% | pass |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho | 0.50 | 0.0040 | 0.9702 | +0.0000 | +26.4% | -2.6% | +2.5% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0040 | 0.9702 | +0.0000 | -24.1% | -2.6% | -5.7% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_query | 0.50 | 0.1330 | 0.8066 | +0.0425 | -7.3% | -1.1% | -1.9% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9834 | +0.0010 | -9.0% | +14.2% | +11.0% | pass |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho | 0.50 | 0.0039 | 0.9702 | +0.0020 | -10.4% | -1.0% | -2.9% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0039 | 0.9702 | +0.0020 | -19.0% | -1.0% | -4.6% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_query | 0.50 | 0.1334 | 0.8096 | +0.0435 | -10.0% | +1.5% | -1.0% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9834 | +0.0034 | -6.9% | +11.8% | +8.3% | pass |

## All arms

### approx (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -29.8% [-35.4, -24.1] | -29.8% [-35.4, -24.1] | -59.1% [-64.1, -54.8] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -26.4% [-31.3, -19.0] | -26.4% [-31.3, -19.0] | -56.5% [-60.7, -54.1] | n/a | 3 | 0 | pass |
| fork_graph_overlap_auto | 3 | -25.7% [-30.7, -18.3] | -25.7% [-30.7, -18.3] | -56.6% [-60.7, -53.8] | +0.7% [+0.5, +1.1] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -24.7% [-30.4, -17.3] | -24.7% [-30.4, -17.3] | -55.6% [-60.1, -52.0] | n/a | 3 | 0 | pass |
| fork_overlap_auto | 3 | -24.2% [-29.0, -17.3] | -24.2% [-29.0, -17.3] | -55.7% [-59.9, -52.7] | -0.1% [-0.8, +0.4] | 3 | 0 | pass |
| fork_branchless | 3 | -18.1% [-25.0, -12.2] | -18.1% [-25.0, -12.2] | -52.0% [-57.1, -47.0] | n/a | 3 | 0 | pass |
| fork_tiled_auto | 3 | -16.2% [-24.6, -9.1] | -16.2% [-24.6, -9.1] | -50.5% [-56.0, -45.2] | n/a | 2 | 0 | pass |
| fork_allocator | 3 | -16.1% [-23.9, -10.4] | -16.1% [-23.9, -10.4] | -51.1% [-57.2, -45.2] | n/a | 3 | 0 | pass |
| approx_tied_sensitivity | 3 | -9.4% [-14.9, -4.0] | -9.4% [-14.9, -4.0] | -47.9% [-55.9, -37.5] | n/a | 1 | 0 | pass (approx. gate) |
| approx_tied_rho_query | 3 | -4.2% [-23.3, +23.8] | -4.2% [-23.3, +23.8] | -43.1% [-54.7, -21.0] | n/a | 1 | 1 | FAIL (approx. gate) |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -43.4% [-50.7, -36.2] | n/a | 0 | 0 | pass |
| approx_tied_rho | 3 | +1.5% [-22.5, +26.4] | +1.5% [-22.5, +26.4] | -39.6% [-48.7, -32.1] | n/a | 1 | 2 | FAIL (approx. gate) |
| stock_nocache | 3 | +76.6% [+56.6, +103.0] | +76.6% [+56.6, +103.0] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -19.7% [-23.1, -17.0] | -19.7% [-23.1, -17.0] | -59.9% [-61.5, -57.8] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -13.2% [-14.6, -11.6] | -13.2% [-14.6, -11.6] | -56.7% [-57.0, -56.4] | n/a | 3 | 0 | pass |
| fork_graph_overlap_auto | 3 | -12.7% [-14.0, -10.5] | -12.7% [-14.0, -10.5] | -56.3% [-56.9, -56.0] | +0.5% [+0.1, +0.8] | 3 | 0 | pass |
| fork_overlap_auto | 3 | -12.3% [-13.3, -10.4] | -12.3% [-13.3, -10.4] | -56.4% [-56.8, -56.1] | -0.3% [-0.7, +0.0] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -11.8% [-13.0, -9.5] | -11.8% [-13.0, -9.5] | -56.0% [-56.4, -55.7] | n/a | 2 | 0 | pass |
| approx_tied_rho_query | 3 | -8.3% [-13.3, -1.2] | -8.3% [-13.3, -1.2] | -54.3% [-56.5, -49.6] | n/a | 1 | 0 | FAIL (approx. gate) |
| fork_branchless | 3 | -7.8% [-10.2, -6.3] | -7.8% [-10.2, -6.3] | -54.3% [-55.3, -53.0] | n/a | 1 | 0 | pass |
| approx_tied_rho | 3 | -6.4% [-13.4, +5.8] | -6.4% [-13.4, +5.8] | -54.6% [-57.2, -50.5] | n/a | 2 | 1 | FAIL (approx. gate) |
| approx_tied_sensitivity | 3 | -6.1% [-8.8, -2.5] | -6.1% [-8.8, -2.5] | -52.7% [-53.8, -50.5] | n/a | 0 | 0 | pass (approx. gate) |
| fork_allocator | 3 | -5.8% [-9.0, -3.2] | -5.8% [-9.0, -3.2] | -53.2% [-54.5, -50.7] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 3 | -5.2% [-7.0, -3.1] | -5.2% [-7.0, -3.1] | -53.3% [-54.4, -51.5] | n/a | 0 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -50.2% [-50.9, -49.1] | n/a | 0 | 0 | pass |
| stock_nocache | 3 | +100.9% [+96.5, +103.6] | +100.9% [+96.5, +103.6] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 2 | -27.4% [-30.3, -24.4] | -27.4% [-30.3, -24.4] | -55.2% [-56.3, -54.1] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 2 | -26.2% [-29.6, -22.7] | -26.2% [-29.6, -22.7] | -54.1% [-54.4, -53.8] | n/a | 2 | 0 | pass |
| fork_graph_overlap_auto | 2 | -25.2% [-28.7, -21.5] | -25.2% [-28.7, -21.5] | -53.7% [-54.0, -53.4] | -0.2% [-0.5, +0.1] | 2 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -24.2% [-27.4, -21.0] | -24.2% [-27.4, -21.0] | -52.9% [-53.4, -52.4] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 2 | -24.2% [-27.4, -20.9] | -24.2% [-27.4, -20.9] | -52.5% [-53.0, -52.1] | +0.1% [-0.1, +0.3] | 2 | 0 | pass |
| fork_branchless | 2 | -16.1% [-18.4, -13.7] | -16.1% [-18.4, -13.7] | -48.0% [-49.5, -46.5] | n/a | 2 | 0 | pass |
| fork_allocator | 2 | -14.2% [-16.1, -12.2] | -14.2% [-16.1, -12.2] | -46.3% [-48.3, -44.1] | n/a | 2 | 0 | pass |
| fork_tiled_auto | 2 | -13.8% [-15.3, -12.3] | -13.8% [-15.3, -12.3] | -46.7% [-48.6, -44.8] | n/a | 2 | 0 | pass |
| approx_tied_rho_query | 2 | -3.7% [-5.0, -2.3] | -3.7% [-5.0, -2.3] | -40.4% [-44.6, -36.0] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -37.9% [-41.3, -34.3] | n/a | 0 | 0 | pass |
| approx_tied_rho | 2 | +10.3% [-5.6, +28.9] | +10.3% [-5.6, +28.9] | -31.8% [-44.4, -16.3] | n/a | 0 | 1 | FAIL (approx. gate) |
| approx_tied_sensitivity | 2 | +10.9% [-5.5, +30.2] | +10.9% [-5.5, +30.2] | -31.1% [-38.4, -22.9] | n/a | 0 | 1 | pass (approx. gate) |
| stock_nocache | 2 | +61.0% [+52.1, +70.3] | +61.0% [+52.1, +70.3] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 2 | -18.2% [-21.5, -14.9] | -18.2% [-21.5, -14.9] | -58.0% [-59.6, -56.2] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 2 | -18.0% [-20.1, -15.8] | -18.0% [-20.1, -15.8] | -57.7% [-58.0, -57.3] | n/a | 2 | 0 | pass |
| fork_graph_overlap_auto | 2 | -17.6% [-20.1, -15.1] | -17.6% [-20.1, -15.1] | -57.4% [-57.9, -56.9] | +0.5% [+0.2, +0.8] | 2 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -16.9% [-19.1, -14.6] | -16.9% [-19.1, -14.6] | -57.2% [-57.6, -56.8] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 2 | -16.6% [-18.8, -14.2] | -16.6% [-18.8, -14.2] | -56.9% [-57.5, -56.3] | +0.4% [-0.0, +0.7] | 2 | 0 | pass |
| fork_branchless | 2 | -11.5% [-14.7, -8.1] | -11.5% [-14.7, -8.1] | -54.1% [-55.2, -53.0] | n/a | 1 | 0 | pass |
| fork_tiled_auto | 2 | -10.3% [-14.9, -5.4] | -10.3% [-14.9, -5.4] | -53.4% [-54.7, -52.0] | n/a | 1 | 0 | pass |
| fork_allocator | 2 | -9.9% [-14.2, -5.2] | -9.9% [-14.2, -5.2] | -53.3% [-54.9, -51.7] | n/a | 1 | 0 | pass |
| approx_tied_rho_query | 2 | -4.6% [-8.1, -1.1] | -4.6% [-8.1, -1.1] | -50.4% [-52.0, -48.8] | n/a | 0 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 2 | -3.7% [-6.6, -0.7] | -3.7% [-6.6, -0.7] | -52.1% [-54.6, -49.4] | n/a | 0 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 2 | -3.1% [-7.0, +1.0] | -3.1% [-7.0, +1.0] | -51.8% [-54.4, -49.0] | n/a | 0 | 0 | pass (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -48.3% [-49.3, -47.4] | n/a | 0 | 0 | pass |
| stock_nocache | 2 | +93.6% [+90.0, +97.2] | +93.6% [+90.0, +97.2] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (wide data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -20.4% | -20.4% | -65.9% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -14.8% | -14.8% | -62.7% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -13.9% | -13.9% | -63.3% | n/a | 1 | 0 | pass (approx. gate) |
| approx_tied_rho_query | 1 | -13.3% | -13.3% | -61.0% | n/a | 1 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 1 | -10.2% | -10.2% | -61.4% | n/a | 1 | 0 | pass |
| fork_graph_overlap_auto | 1 | -10.2% | -10.2% | -61.4% | +0.4% | 1 | 0 | pass |
| fork_overlap_auto | 1 | -9.2% | -9.2% | -60.3% | -0.1% | 0 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -9.2% | -9.2% | -61.1% | n/a | 0 | 0 | pass |
| fork_tiled_auto | 1 | -8.3% | -8.3% | -60.5% | n/a | 0 | 0 | pass |
| fork_allocator | 1 | -8.1% | -8.1% | -60.4% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | -5.1% | -5.1% | -59.1% | n/a | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -57.3% | n/a | 0 | 0 | pass |
| stock_nocache | 1 | +134.3% | +134.3% | +0.0% | n/a | 0 | 1 | pass |

### approx (wide data) | auto | 8 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -42.6% | -42.6% | -68.1% | n/a | 1 | 0 | FAIL (approx. gate) |
| fork_tiled_auto | 1 | -33.4% | -33.4% | -63.3% | n/a | 1 | 0 | pass |
| fork_overlap_auto | 1 | -33.4% | -33.4% | -62.5% | +0.4% | 1 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -32.7% | -32.7% | -63.4% | n/a | 1 | 0 | pass |
| fork_branchless | 1 | -29.2% | -29.2% | -60.3% | n/a | 1 | 0 | pass |
| fork_allocator | 1 | -28.2% | -28.2% | -60.3% | n/a | 1 | 0 | pass |
| approx_tied_rho | 1 | -16.8% | -16.8% | -55.2% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -16.0% | -16.0% | -53.3% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -10.4% | -10.4% | -51.2% | n/a | 1 | 0 | pass (approx. gate) |
| stock_kv | 1 | +0.0% | +0.0% | -43.9% | n/a | 0 | 0 | pass |
| fork_graph_overlap_auto | 1 | +29.8% | +29.8% | -27.2% | -2.7% | 0 | 1 | pass |
| fork_graph_serial_auto | 1 | +35.7% | +35.7% | -27.1% | n/a | 0 | 1 | pass |
| stock_nocache | 1 | +78.2% | +78.2% | +0.0% | n/a | 0 | 1 | pass |

### approx (wide data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -44.7% | -44.7% | -78.1% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -30.1% | -30.1% | -72.2% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -30.0% | -30.0% | -72.3% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -27.1% | -27.1% | -71.9% | n/a | 1 | 0 | pass (approx. gate) |
| fork_graph_overlap_auto | 1 | -18.6% | -18.6% | -67.8% | -0.1% | 1 | 0 | pass |
| fork_graph_serial_auto | 1 | -18.4% | -18.4% | -67.7% | n/a | 1 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -18.0% | -18.0% | -67.7% | n/a | 1 | 0 | pass |
| fork_overlap_auto | 1 | -17.2% | -17.2% | -66.5% | +3.9% | 1 | 0 | pass |
| fork_allocator | 1 | -16.6% | -16.6% | -67.7% | n/a | 1 | 0 | pass |
| fork_tiled_auto | 1 | -16.3% | -16.3% | -65.9% | n/a | 1 | 0 | pass |
| fork_branchless | 1 | -13.5% | -13.5% | -66.5% | n/a | 1 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -60.6% | n/a | 0 | 0 | pass |
| stock_nocache | 1 | +154.1% | +154.1% | +0.0% | n/a | 0 | 1 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| approx | auto | fork_allocator | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_branchless | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_graph_overlap_auto | 14 | 0 | 1.18e-02 | 0.9990 |
| approx | auto | fork_graph_serial_auto | 14 | 0 | 1.18e-02 | 0.9990 |
| approx | auto | fork_overlap_auto | 14 | 0 | 1.18e-02 | 0.9990 |
| approx | auto | fork_tiled_auto | 14 | 0 | 1.18e-02 | 0.9990 |
| approx | auto | fork_tiled_fixed_auto | 14 | 0 | 1.18e-02 | 0.9990 |
| approx | auto | stock_kv | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | stock_nocache | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_allocator | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_branchless | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_graph_overlap_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_graph_serial_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_overlap_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_tiled_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_tiled_fixed_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | stock_kv | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | stock_nocache | 12 | 0 | 3.10e-06 | 1.0000 |

**Warning:** CUDA graphs were re-captured during timed rounds on 1 workload(s) (christine-s2048-q2048-e8-auto...). Those graph-arm timings include capture cost; raise `--max-graph-plans`.

**Warning:** a fixed-plan arm ran out of memory and fell back to managed tiles on 1 workload(s) (christine-s2048-q2048-e8-auto...). Timings of fixed-plan, overlap and graph arms on those workloads are not what their names say; see the job logs.

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | approx_tied_rho | 1357.7 | +30.9% | 1.77 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.3 | -94.1% | 1.59 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.55 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | approx_tied_rho | 2359.6 | +37.2% | 1.45 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.3 | -97.6% | 1.36 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.34 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.31 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.3 | +110.8% | 1.32 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | approx_tied_rho | 434.4 | +32.4% | 1.78 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.0 | -81.4% | 1.59 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.57 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | approx_tied_rho | 756.4 | +39.4% | 1.45 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -92.6% | 1.35 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 542.5 | +0.0% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 542.5 | +0.0% | 1.31 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.1 | +110.9% | 1.32 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | approx_tied_rho | 12733.0 | +31.0% | 1.91 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_graph_overlap_auto | 73.3 | -99.2% | 1.7 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 9723.3 | +0.0% | 1.71 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_kv | 9723.1 | +0.0% | 1.67 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_nocache | 20444.3 | +110.3% | 1.72 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | approx_tied_rho | 22169.8 | +37.2% | 1.58 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 52.6 | -99.7% | 1.51 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 16164.3 | +0.0% | 1.49 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_kv | 16164.3 | +0.0% | 1.44 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_nocache | 34135.4 | +111.2% | 1.5 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | approx_tied_rho | 48703.0 | +14.4% | 2.04 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_graph_overlap_auto | 22759.1 | -46.5% | 1.83 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_tiled_fixed_auto | 19475.2 | -54.3% | 1.82 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_kv | 42573.7 | +0.0% | 1.79 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_nocache | 53338.0 | +25.3% | 2.03 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | approx_tied_rho | 458.2 | +30.1% | 1.78 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.4 | -82.6% | 1.6 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.55 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.56 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | approx_tied_rho | 797.9 | +37.1% | 1.47 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -93.1% | 1.38 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 582.2 | +0.0% | 1.35 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 582.2 | +0.0% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.1% | 1.34 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | approx_tied_rho | 963.7 | +30.5% | 1.78 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.9 | -91.7% | 1.6 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.59 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.55 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | approx_tied_rho | 1678.4 | +37.2% | 1.46 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.7 | -96.6% | 1.38 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.36 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.32 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2585.3 | +111.3% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | approx_tied_rho | 1201.1 | +31.0% | 1.78 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.3 | -93.3% | 1.58 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.5 | +0.0% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.2 | +0.0% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.55 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | approx_tied_rho | 2084.4 | +37.2% | 1.46 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.1 | -97.3% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.32 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.34 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_memory.png](fig_memory.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
