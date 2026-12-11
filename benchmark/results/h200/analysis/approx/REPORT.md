# tabicl-fast benchmark report

Tiers analysed: approx. Devices: NVIDIA H200. Fork commits: 0fae1a15bb3f. 338 arm-session timings over 13 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`: no completed results in approx.

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, approx tier, confirmation data, auto, 1 view(s), 3 workloads: latency -29.2% [-36.5, -24.9] vs fastest stock arm; 3 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, approx tier, confirmation data, fp32, 1 view(s), 3 workloads: latency -17.0% [-23.8, -13.3] vs fastest stock arm; 3 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

_No tiled arms in the analysed tiers._

## Approximate arms: tied row attention

These arms change predictions and are not part of any exact result above. Each is compared with `stock_kv` on the same data. Per-workload gate: KL(stock_kv || arm) <= 0.02, class agreement >= 0.98, accuracy loss <= 0.01. An arm passes when at least 83% of its workloads pass, its mean KL is <= 0.02 and no workload has agreement below 0.9. `predict` is one warm prediction, `fit` the warm cache build (which includes calibration), `fit+predict` one of each; all relative to `stock_kv`. Pre-declared arm: `approx_tied_rho`.

- `approx_tied_rho`, single view: auto: gate FAIL, prediction -4.5% [-8.9, -1.1]; fp32: gate FAIL, prediction -13.4% [-26.7, -3.4]. **Target (gate passed in both precisions, prediction >=10% faster than `stock_kv`, interval below 0): NOT MET.**

| precision | n_estimators | arm | passed | mean_kl | min_class_agreement | max_accuracy_loss | predict | fit | fit_plus_predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| auto | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9639 | +0.0020 | -4.5% [-8.9, -1.1] | +1.5% | +0.5% | FAIL |
| auto | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9639 | +0.0020 | -32.2% [-36.2, -27.8] | +1.5% | -2.8% | FAIL |
| auto | 1 | approx_tied_rho_query | 1/6 | 0.0456 | 0.8071 | +0.0420 | -3.7% [-8.6, +0.0] | +2.0% | +0.8% | FAIL |
| auto | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9819 | +0.0049 | -6.4% [-9.8, -3.8] | +22.2% | +17.7% | PASS |
| auto | 8 | approx_tied_rho | 1/1 | 0.0007 | 0.9863 | +0.0010 | -18.1% | +1.6% | -1.2% | PASS |
| auto | 8 | approx_tied_rho_fixed_auto | 1/1 | 0.0007 | 0.9863 | +0.0010 | -21.4% | +1.6% | -1.7% | PASS |
| auto | 8 | approx_tied_rho_query | 0/1 | 0.0175 | 0.9521 | +0.0020 | -19.0% | +4.8% | +1.6% | FAIL |
| auto | 8 | approx_tied_sensitivity | 1/1 | 0.0001 | 0.9917 | +0.0005 | -17.2% | +17.0% | +12.1% | PASS |
| fp32 | 1 | approx_tied_rho | 3/6 | 0.0016 | 0.9629 | +0.0034 | -13.4% [-26.7, -3.4] | -6.5% | -8.4% | FAIL |
| fp32 | 1 | approx_tied_rho_fixed_auto | 3/6 | 0.0016 | 0.9629 | +0.0034 | -29.8% [-36.7, -25.5] | -6.5% | -10.8% | FAIL |
| fp32 | 1 | approx_tied_rho_query | 1/6 | 0.0449 | 0.8096 | +0.0435 | -12.7% [-26.4, -2.4] | +0.7% | -3.2% | FAIL |
| fp32 | 1 | approx_tied_sensitivity | 6/6 | 0.0007 | 0.9834 | +0.0034 | -14.1% [-25.5, -6.0] | +11.5% | +6.1% | PASS |

Per workload:

| workload | features | arm | tied | kl | agreement | acc. loss | predict | fit | fit+predict | gate |
|---|---|---|---|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho | 0.50 | 0.0001 | 1.0000 | +0.0000 | -5.2% | -7.5% | -7.1% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 1.0000 | +0.0000 | -30.2% | -7.5% | -10.3% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_rho_query | 0.50 | 0.0038 | 0.9922 | +0.0020 | -3.7% | -5.3% | -5.1% | pass |
| APSFailure-s2048-q2048-e1-auto | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9995 | -0.0005 | -7.2% | +8.8% | +7.0% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho | 0.50 | 0.0001 | 0.9995 | -0.0005 | -10.8% | -2.0% | -3.4% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_fixed_auto | 0.50 | 0.0001 | 0.9995 | -0.0005 | -24.6% | -2.0% | -5.9% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_rho_query | 0.50 | 0.0037 | 0.9917 | +0.0015 | -10.4% | +0.0% | -1.7% | pass |
| APSFailure-s2048-q2048-e1-fp32 | 170 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9980 | -0.0010 | -11.6% | +14.6% | +10.2% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9976 | -0.0005 | +1.4% | +6.5% | +6.0% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9976 | -0.0005 | -38.3% | +6.5% | +2.0% | pass |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_rho_query | 0.50 | 0.0377 | 0.9492 | +0.0254 | +2.6% | +4.3% | +4.1% | FAIL |
| MiniBooNE-s2048-q2048-e1-auto | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9976 | -0.0015 | -2.8% | +19.6% | +17.5% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho | 0.50 | 0.0005 | 0.9937 | +0.0005 | -0.1% | +1.5% | +1.3% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_fixed_auto | 0.50 | 0.0005 | 0.9937 | +0.0005 | -28.0% | +1.5% | -1.6% | pass |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_rho_query | 0.50 | 0.0329 | 0.9536 | +0.0220 | +1.1% | +0.6% | +0.5% | FAIL |
| MiniBooNE-s2048-q2048-e1-fp32 | 50 | approx_tied_sensitivity | 0.50 | 0.0002 | 0.9956 | +0.0005 | -3.2% | +18.6% | +16.3% | pass |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9639 | -0.0010 | -13.9% | -0.7% | -4.4% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9639 | -0.0010 | -21.7% | -0.7% | -6.9% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_rho_query | 0.50 | 0.0428 | 0.8496 | +0.0420 | -14.3% | +7.0% | +1.1% | FAIL |
| christine-s2048-q2048-e1-auto | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9893 | +0.0049 | -14.0% | +44.2% | +27.5% | pass |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho | 0.50 | 0.0021 | 0.9629 | -0.0049 | -42.1% | -24.5% | -31.5% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0021 | 0.9629 | -0.0049 | -45.3% | -24.5% | -32.8% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_rho_query | 0.50 | 0.0430 | 0.8438 | +0.0420 | -41.8% | +3.4% | -14.5% | FAIL |
| christine-s2048-q2048-e1-fp32 | 1636 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9888 | +0.0034 | -38.8% | -0.8% | -15.9% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho | 0.50 | 0.0007 | 0.9863 | +0.0010 | -18.1% | +1.6% | -1.2% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho_fixed_auto | 0.50 | 0.0007 | 0.9863 | +0.0010 | -21.4% | +1.6% | -1.7% | pass |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_rho_query | 0.50 | 0.0175 | 0.9521 | +0.0020 | -19.0% | +4.8% | +1.6% | FAIL |
| christine-s2048-q2048-e8-auto | 1636 | approx_tied_sensitivity | 0.50 | 0.0001 | 0.9917 | +0.0005 | -17.2% | +17.0% | +12.1% | pass |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9795 | +0.0020 | -0.7% | +1.2% | +1.1% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9795 | +0.0020 | -38.3% | +1.2% | -2.6% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_rho_query | 0.50 | 0.0322 | 0.9185 | +0.0142 | -0.1% | +1.3% | +1.1% | FAIL |
| jannis-s2048-q2048-e1-auto | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9912 | +0.0005 | -3.4% | +24.2% | +21.7% | pass |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho | 0.50 | 0.0014 | 0.9790 | +0.0034 | -0.7% | -0.1% | -0.1% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9790 | +0.0034 | -27.4% | -0.1% | -3.1% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_rho_query | 0.50 | 0.0322 | 0.9204 | +0.0137 | +0.6% | +1.9% | +1.7% | FAIL |
| jannis-s2048-q2048-e1-fp32 | 54 | approx_tied_sensitivity | 0.50 | 0.0003 | 0.9932 | +0.0005 | -4.8% | +17.5% | +15.2% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho | 0.50 | 0.0015 | 0.9951 | -0.0010 | -3.1% | +1.2% | +0.9% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0015 | 0.9951 | -0.0010 | -32.4% | +1.2% | -2.6% | pass |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_rho_query | 0.50 | 0.0243 | 0.9829 | +0.0005 | -2.2% | +2.0% | +1.5% | FAIL |
| nomao-s2048-q2048-e1-auto | 118 | approx_tied_sensitivity | 0.50 | 0.0026 | 0.9917 | +0.0034 | -3.9% | +18.3% | +15.9% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho | 0.50 | 0.0014 | 0.9956 | -0.0005 | -8.0% | -10.4% | -10.1% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_fixed_auto | 0.50 | 0.0014 | 0.9956 | -0.0005 | -25.9% | -10.4% | -12.5% | pass |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_rho_query | 0.50 | 0.0242 | 0.9795 | +0.0029 | -7.2% | -5.1% | -5.4% | FAIL |
| nomao-s2048-q2048-e1-fp32 | 118 | approx_tied_sensitivity | 0.50 | 0.0025 | 0.9946 | +0.0024 | -9.0% | +8.2% | +5.9% | pass |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho | 0.50 | 0.0040 | 0.9702 | -0.0034 | -4.7% | +9.0% | +7.4% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0040 | 0.9702 | -0.0034 | -30.8% | +9.0% | +4.2% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_rho_query | 0.50 | 0.1327 | 0.8071 | +0.0386 | -3.6% | +3.5% | +2.6% | FAIL |
| volkert-s2048-q2048-e1-auto | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9819 | -0.0005 | -6.5% | +20.9% | +17.8% | pass |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho | 0.50 | 0.0039 | 0.9702 | +0.0020 | -10.7% | -0.5% | -2.1% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_fixed_auto | 0.50 | 0.0039 | 0.9702 | +0.0020 | -25.3% | -0.5% | -4.5% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_rho_query | 0.50 | 0.1334 | 0.8096 | +0.0435 | -10.2% | +3.3% | +1.2% | FAIL |
| volkert-s2048-q2048-e1-fp32 | 180 | approx_tied_sensitivity | 0.50 | 0.0009 | 0.9834 | +0.0034 | -11.5% | +12.5% | +8.7% | pass |

## All arms

### approx (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -33.2% [-38.3, -30.2] | -33.2% [-38.3, -30.2] | -57.3% [-57.7, -56.4] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -30.9% [-38.9, -26.1] | -30.9% [-38.9, -26.1] | -55.9% [-56.6, -55.4] | n/a | 3 | 0 | pass |
| fork_graph_overlap_auto | 3 | -30.8% [-38.8, -26.0] | -30.8% [-38.8, -26.0] | -55.6% [-56.1, -55.2] | +0.3% [-0.1, +0.8] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -29.2% [-36.5, -24.9] | -29.2% [-36.5, -24.9] | -54.5% [-54.6, -54.3] | n/a | 3 | 0 | pass |
| fork_overlap_auto | 3 | -28.9% [-35.6, -24.9] | -28.9% [-35.6, -24.9] | -54.5% [-54.6, -54.4] | +0.4% [-0.2, +1.0] | 3 | 0 | pass |
| fork_branchless | 3 | -19.3% [-23.4, -17.1] | -19.3% [-23.4, -17.1] | -48.2% [-49.9, -45.4] | n/a | 3 | 0 | pass |
| fork_allocator | 3 | -17.4% [-21.3, -15.4] | -17.4% [-21.3, -15.4] | -47.0% [-48.7, -44.3] | n/a | 3 | 0 | pass |
| fork_tiled_auto | 3 | -16.9% [-20.5, -14.8] | -16.9% [-20.5, -14.8] | -46.9% [-48.4, -43.9] | n/a | 3 | 0 | pass |
| approx_tied_sensitivity | 3 | -5.7% [-7.2, -3.4] | -5.7% [-7.2, -3.4] | -39.0% [-43.1, -30.5] | n/a | 0 | 0 | pass (approx. gate) |
| approx_tied_rho | 3 | -3.5% [-5.2, -0.7] | -3.5% [-5.2, -0.7] | -37.8% [-42.0, -28.9] | n/a | 0 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 3 | -2.5% [-3.7, -0.1] | -2.5% [-3.7, -0.1] | -37.6% [-41.9, -28.8] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -35.9% [-39.5, -28.8] | n/a | 0 | 0 | pass |
| stock_nocache | 3 | +56.0% [+40.5, +65.3] | +56.0% [+40.5, +65.3] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 3 | -25.7% [-27.4, -24.6] | -25.7% [-27.4, -24.6] | -61.0% [-62.1, -58.9] | n/a | 3 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 3 | -18.5% [-25.8, -14.4] | -18.5% [-25.8, -14.4] | -56.9% [-57.6, -56.5] | n/a | 3 | 0 | pass |
| fork_graph_overlap_auto | 3 | -18.4% [-25.6, -14.2] | -18.4% [-25.6, -14.2] | -56.9% [-57.6, -56.5] | +0.0% [-0.2, +0.2] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -17.0% [-23.8, -13.3] | -17.0% [-23.8, -13.3] | -55.9% [-56.1, -55.8] | n/a | 3 | 0 | pass |
| fork_overlap_auto | 3 | -16.9% [-23.8, -12.9] | -16.9% [-23.8, -12.9] | -56.0% [-56.2, -55.9] | -0.0% [-0.1, +0.0] | 3 | 0 | pass |
| approx_tied_sensitivity | 3 | -9.3% [-11.6, -4.8] | -9.3% [-11.6, -4.8] | -51.8% [-55.1, -45.2] | n/a | 2 | 0 | pass (approx. gate) |
| fork_branchless | 3 | -9.1% [-12.2, -7.3] | -9.1% [-12.2, -7.3] | -52.1% [-53.1, -50.3] | n/a | 1 | 0 | pass |
| approx_tied_rho | 3 | -7.5% [-10.8, -0.7] | -7.5% [-10.8, -0.7] | -50.9% [-54.6, -43.1] | n/a | 2 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 3 | -6.8% [-10.4, +0.6] | -6.8% [-10.4, +0.6] | -50.8% [-54.5, -43.0] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_allocator | 3 | -5.9% [-8.1, -4.6] | -5.9% [-8.1, -4.6] | -50.1% [-51.6, -47.3] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 3 | -5.6% [-7.5, -4.5] | -5.6% [-7.5, -4.5] | -49.9% [-51.7, -47.1] | n/a | 0 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -47.2% [-49.4, -43.0] | n/a | 0 | 0 | pass |
| stock_nocache | 3 | +89.3% [+75.4, +97.5] | +89.3% [+75.4, +97.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |

### approx (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 2 | -35.4% [-40.4, -30.1] | -35.4% [-40.4, -30.1] | -56.4% [-56.9, -55.8] | n/a | 2 | 0 | pass |
| approx_tied_rho_fixed_auto | 2 | -35.4% [-38.3, -32.4] | -35.4% [-38.3, -32.4] | -56.5% [-57.0, -56.0] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_overlap_auto | 2 | -35.4% [-39.9, -30.5] | -35.4% [-39.9, -30.5] | -56.4% [-56.9, -55.9] | +0.1% [-0.1, +0.2] | 2 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -33.7% [-38.0, -29.0] | -33.7% [-38.0, -29.0] | -54.7% [-55.0, -54.4] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 2 | -33.0% [-37.2, -28.6] | -33.0% [-37.2, -28.6] | -54.5% [-54.6, -54.4] | +0.5% [+0.0, +1.0] | 2 | 0 | pass |
| fork_branchless | 2 | -21.6% [-23.9, -19.2] | -21.6% [-23.9, -19.2] | -46.8% [-48.5, -45.1] | n/a | 2 | 0 | pass |
| fork_allocator | 2 | -19.6% [-22.0, -17.1] | -19.6% [-22.0, -17.1] | -45.6% [-47.2, -43.8] | n/a | 2 | 0 | pass |
| fork_tiled_auto | 2 | -18.7% [-21.0, -16.3] | -18.7% [-21.0, -16.3] | -45.2% [-47.0, -43.4] | n/a | 2 | 0 | pass |
| approx_tied_sensitivity | 2 | -3.4% [-3.9, -2.8] | -3.4% [-3.9, -2.8] | -34.4% [-38.4, -30.2] | n/a | 0 | 0 | pass (approx. gate) |
| approx_tied_rho | 2 | -0.9% [-3.1, +1.4] | -0.9% [-3.1, +1.4] | -32.5% [-37.9, -26.6] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -32.5% [-36.5, -28.3] | n/a | 0 | 0 | pass |
| approx_tied_rho_query | 2 | +0.2% [-2.2, +2.6] | +0.2% [-2.2, +2.6] | -32.2% [-37.7, -26.1] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_nocache | 2 | +48.2% [+39.4, +57.5] | +48.2% [+39.4, +57.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 2 | -26.9% [-28.0, -25.9] | -26.9% [-28.0, -25.9] | -59.7% [-60.7, -58.6] | n/a | 2 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 2 | -23.6% [-27.2, -19.8] | -23.6% [-27.2, -19.8] | -57.4% [-57.7, -57.2] | n/a | 2 | 0 | pass |
| fork_graph_overlap_auto | 2 | -23.4% [-26.6, -20.0] | -23.4% [-26.6, -20.0] | -57.4% [-57.5, -57.3] | +0.1% [-0.1, +0.4] | 2 | 0 | pass |
| fork_tiled_fixed_auto | 2 | -21.5% [-25.0, -17.9] | -21.5% [-25.0, -17.9] | -56.1% [-56.2, -56.1] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 2 | -21.4% [-24.5, -18.2] | -21.4% [-24.5, -18.2] | -55.8% [-56.0, -55.7] | +0.5% [+0.1, +0.8] | 2 | 0 | pass |
| fork_branchless | 2 | -11.7% [-13.1, -10.3] | -11.7% [-13.1, -10.3] | -51.0% [-52.2, -49.8] | n/a | 2 | 0 | pass |
| fork_tiled_auto | 2 | -7.5% [-7.6, -7.4] | -7.5% [-7.6, -7.4] | -48.5% [-50.2, -46.7] | n/a | 0 | 0 | pass |
| fork_allocator | 2 | -7.5% [-8.1, -6.8] | -7.5% [-8.1, -6.8] | -48.9% [-50.7, -46.9] | n/a | 0 | 0 | pass |
| approx_tied_sensitivity | 2 | -6.1% [-9.0, -3.2] | -6.1% [-9.0, -3.2] | -47.8% [-51.4, -43.9] | n/a | 0 | 0 | pass (approx. gate) |
| approx_tied_rho | 2 | -4.1% [-8.0, -0.1] | -4.1% [-8.0, -0.1] | -46.5% [-50.8, -41.7] | n/a | 0 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 2 | -3.1% [-7.2, +1.1] | -3.1% [-7.2, +1.1] | -46.5% [-50.6, -42.0] | n/a | 0 | 0 | FAIL (approx. gate) |
| stock_kv | 2 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -44.2% [-46.5, -41.8] | n/a | 0 | 0 | pass |
| stock_nocache | 2 | +79.3% [+71.9, +87.1] | +79.3% [+71.9, +87.1] | +0.0% [+0.0, +0.0] | n/a | 0 | 2 | pass |

### approx (wide data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -21.7% | -21.7% | -61.5% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -14.3% | -14.3% | -57.2% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -14.0% | -14.0% | -57.1% | n/a | 1 | 0 | pass (approx. gate) |
| approx_tied_rho | 1 | -13.9% | -13.9% | -57.1% | n/a | 1 | 0 | FAIL (approx. gate) |
| fork_graph_serial_auto | 1 | -9.3% | -9.3% | -54.6% | n/a | 0 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -9.0% | -9.0% | -54.7% | n/a | 0 | 0 | pass |
| fork_graph_overlap_auto | 1 | -8.8% | -8.8% | -54.6% | +0.4% | 0 | 0 | pass |
| fork_overlap_auto | 1 | -8.2% | -8.2% | -54.4% | +0.5% | 0 | 0 | pass |
| fork_tiled_auto | 1 | -7.0% | -7.0% | -53.5% | n/a | 0 | 0 | pass |
| fork_allocator | 1 | -6.7% | -6.7% | -53.8% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | -6.4% | -6.4% | -53.8% | n/a | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -50.3% | n/a | 0 | 0 | pass |
| stock_nocache | 1 | +101.2% | +101.2% | +0.0% | n/a | 0 | 1 | pass |

### approx (wide data) | auto | 8 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -21.4% | -21.4% | -61.7% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -19.0% | -19.0% | -60.6% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -18.1% | -18.1% | -60.0% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -17.2% | -17.2% | -59.7% | n/a | 1 | 0 | pass (approx. gate) |
| fork_tiled_auto | 1 | -5.1% | -5.1% | -53.6% | n/a | 0 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -4.8% | -4.8% | -53.8% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | -4.1% | -4.1% | -52.7% | n/a | 0 | 0 | pass |
| fork_allocator | 1 | -3.1% | -3.1% | -52.1% | n/a | 0 | 0 | pass |
| fork_overlap_auto | 1 | -1.4% | -1.4% | -52.1% | +3.0% | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -52.0% | n/a | 0 | 0 | pass |
| stock_nocache | 1 | +108.5% | +108.5% | +0.0% | n/a | 0 | 1 | pass |
| fork_graph_overlap_auto | 1 | +138.2% | +138.2% | +16.6% | -0.1% | 0 | 1 | pass |
| fork_graph_serial_auto | 1 | +139.0% | +139.0% | +15.8% | n/a | 0 | 1 | pass |

### approx (wide data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| approx_tied_rho_fixed_auto | 1 | -45.3% | -45.3% | -73.7% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho | 1 | -42.1% | -42.1% | -72.0% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_rho_query | 1 | -41.8% | -41.8% | -72.0% | n/a | 1 | 0 | FAIL (approx. gate) |
| approx_tied_sensitivity | 1 | -38.8% | -38.8% | -70.5% | n/a | 1 | 0 | pass (approx. gate) |
| fork_graph_serial_auto | 1 | -4.2% | -4.2% | -53.8% | n/a | 0 | 0 | pass |
| fork_graph_overlap_auto | 1 | -4.1% | -4.1% | -53.8% | -0.0% | 0 | 0 | pass |
| fork_overlap_auto | 1 | -3.7% | -3.7% | -53.6% | +0.1% | 0 | 0 | pass |
| fork_tiled_fixed_auto | 1 | -3.6% | -3.6% | -53.5% | n/a | 0 | 0 | pass |
| fork_branchless | 1 | -3.1% | -3.1% | -53.4% | n/a | 0 | 0 | pass |
| fork_tiled_auto | 1 | -3.1% | -3.1% | -53.3% | n/a | 0 | 0 | pass |
| fork_allocator | 1 | -3.1% | -3.1% | -53.5% | n/a | 0 | 0 | pass |
| stock_kv | 1 | +0.0% | +0.0% | -51.7% | n/a | 0 | 0 | pass |
| stock_nocache | 1 | +107.2% | +107.2% | +0.0% | n/a | 0 | 1 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| approx | auto | fork_allocator | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_branchless | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_graph_overlap_auto | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_graph_serial_auto | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_overlap_auto | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_tiled_auto | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | fork_tiled_fixed_auto | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | stock_kv | 14 | 0 | 0.00e+00 | 1.0000 |
| approx | auto | stock_nocache | 14 | 0 | 6.00e-03 | 0.9990 |
| approx | fp32 | fork_allocator | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_branchless | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_graph_overlap_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_graph_serial_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_overlap_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_tiled_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | fork_tiled_fixed_auto | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | stock_kv | 12 | 0 | 0.00e+00 | 1.0000 |
| approx | fp32 | stock_nocache | 12 | 0 | 6.91e-06 | 1.0000 |

**Warning:** CUDA graphs were re-captured during timed rounds on 1 workload(s) (christine-s2048-q2048-e8-auto...). Those graph-arm timings include capture cost; raise `--max-graph-plans`.

**Warning:** a fixed-plan arm ran out of memory and fell back to managed tiles on 1 workload(s) (christine-s2048-q2048-e8-auto...). Timings of fixed-plan, overlap and graph arms on those workloads are not what their names say; see the job logs.

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | approx_tied_rho | 1357.1 | +30.8% | 1.8 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_auto | 61.3 | -94.1% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.55 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.53 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | approx_tied_rho | 2359.6 | +37.2% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.3 | -97.6% | 1.42 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.38 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.4 | +110.8% | 1.39 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | approx_tied_rho | 433.4 | +32.1% | 1.84 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.4 | -81.6% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | approx_tied_rho | 756.4 | +39.6% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -92.5% | 1.42 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 541.7 | +0.0% | 1.46 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 541.7 | +0.0% | 1.4 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.6 | +111.3% | 1.39 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | approx_tied_rho | 12733.0 | +31.0% | 1.9 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_graph_overlap_auto | 72.6 | -99.3% | 1.66 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 9722.6 | +0.0% | 1.67 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_kv | 9722.2 | +0.0% | 1.66 | 0.0 | 0 |
| christine-s2048-q2048-e1-auto | stock_nocache | 20444.3 | +110.3% | 1.69 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | approx_tied_rho | 22169.8 | +37.2% | 1.66 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 52.6 | -99.7% | 1.55 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 16164.3 | +0.0% | 1.54 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_kv | 16164.3 | +0.0% | 1.52 | 0.0 | 0 |
| christine-s2048-q2048-e1-fp32 | stock_nocache | 34135.4 | +111.2% | 1.59 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | approx_tied_rho | 50897.5 | +31.0% | 2.03 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_graph_overlap_auto | 24484.0 | -37.0% | 1.8 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | fork_tiled_fixed_auto | 19474.2 | -49.9% | 1.78 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_kv | 38865.7 | +0.0% | 1.76 | 0.0 | 0 |
| christine-s2048-q2048-e8-auto | stock_nocache | 84345.0 | +117.0% | 2.01 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | approx_tied_rho | 458.2 | +30.1% | 1.82 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.4 | -82.8% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.56 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | approx_tied_rho | 797.9 | +37.2% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.4 | -93.1% | 1.43 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 581.8 | +0.0% | 1.43 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 581.8 | +0.0% | 1.4 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.2% | 1.41 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | approx_tied_rho | 963.7 | +30.5% | 1.84 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_auto | 60.9 | -91.7% | 1.57 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.56 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | approx_tied_rho | 1679.0 | +37.2% | 1.56 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 40.9 | -96.7% | 1.43 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.43 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.4 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2584.8 | +111.2% | 1.41 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | approx_tied_rho | 1200.8 | +30.9% | 1.81 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_auto | 63.0 | -93.1% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.4 | +0.0% | 1.56 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.1 | +0.0% | 1.53 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.54 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | approx_tied_rho | 2084.4 | +37.2% | 1.55 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_auto | 41.1 | -97.3% | 1.43 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.43 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.4 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.4 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_memory.png](fig_memory.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
