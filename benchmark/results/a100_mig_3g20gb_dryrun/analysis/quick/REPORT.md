# tabicl-fast benchmark report

Tiers analysed: quick. Devices: NVIDIA A100-SXM4-40GB MIG 3g.20gb. Fork commits: 0fae1a15bb3f. 96 arm-session timings over 3 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency +3.5% [-1.4, +7.8] vs fastest stock arm; 0 workloads at least 10% faster, 1 more than 5% slower; vs matched serial -4.3%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency -5.6% [-6.7, -3.8] vs fastest stock arm; 0 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### quick

- H6 for `fork_overlap_T`: SUPPORTED (64: +1.8%, 128: +1.8%, 256: -0.2%, 1024: -1.1%, 4096: +0.2%, auto: -0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -8.4%, 128: -4.3%, 256: -2.2%, 1024: -0.3%, 4096: -0.2%, auto: +0.1%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 3 | +13.4% | +13.4% | -8.4% [-11.0, -5.1] |
| fork_graph_overlap | 128 | 128 | 3 | +3.5% | +3.5% | -4.3% [-5.2, -2.8] |
| fork_graph_overlap | 256 | 256 | 3 | -2.0% | -2.0% | -2.2% [-2.8, -1.2] |
| fork_graph_overlap | 1024 | 1024 | 3 | -6.0% | -6.0% | -0.3% [-0.7, +0.1] |
| fork_graph_overlap | 4096 | 4096 | 3 | -7.3% | -7.3% | -0.2% [-0.3, -0.0] |
| fork_graph_overlap | auto | 8192 | 3 | -7.5% | -7.5% | +0.1% [-0.1, +0.3] |
| fork_graph_serial | 64 | 64 | 3 | +23.6% | +23.6% | n/a |
| fork_graph_serial | 128 | 128 | 3 | +8.1% | +8.1% | n/a |
| fork_graph_serial | 256 | 256 | 3 | +0.3% | +0.3% | n/a |
| fork_graph_serial | 1024 | 1024 | 3 | -5.8% | -5.8% | n/a |
| fork_graph_serial | 4096 | 4096 | 3 | -7.1% | -7.1% | n/a |
| fork_graph_serial | auto | 8192 | 3 | -7.6% | -7.6% | n/a |
| fork_overlap | 64 | 64 | 3 | +181.7% | +181.7% | +1.8% [+1.3, +2.6] |
| fork_overlap | 128 | 128 | 3 | +65.6% | +65.6% | +1.8% [+1.4, +2.5] |
| fork_overlap | 256 | 256 | 3 | +16.2% | +16.2% | -0.2% [-3.4, +1.4] |
| fork_overlap | 1024 | 1024 | 3 | -5.7% | -5.7% | -1.1% [-1.3, -0.9] |
| fork_overlap | 4096 | 4096 | 3 | -6.3% | -6.3% | +0.2% [-0.1, +0.4] |
| fork_overlap | auto | 8192 | 3 | -7.1% | -7.1% | -0.1% [-0.8, +0.4] |
| fork_tiled | 64 | 64 | 3 | +193.7% | +193.7% | n/a |
| fork_tiled | 128 | 128 | 3 | +77.6% | +77.6% | n/a |
| fork_tiled | 256 | 256 | 3 | +26.1% | +26.1% | n/a |
| fork_tiled | auto | 8192 | 3 | -4.5% | -4.5% | n/a |
| fork_tiled_fixed | 64 | 64 | 3 | +177.3% | +177.3% | n/a |
| fork_tiled_fixed | 128 | 128 | 3 | +62.3% | +62.3% | n/a |
| fork_tiled_fixed | 256 | 256 | 3 | +16.6% | +16.6% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 3 | -4.7% | -4.7% | n/a |
| fork_tiled_fixed | 4096 | 4096 | 3 | -6.5% | -6.5% | n/a |
| fork_tiled_fixed | auto | 8192 | 3 | -5.6% | -5.6% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### quick (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 3 | -7.6% [-8.9, -6.6] | -7.6% [-8.9, -6.6] | -31.4% [-36.9, -27.2] | n/a | 0 | 0 | pass |
| fork_graph_overlap_auto | 3 | -7.5% [-8.5, -6.6] | -7.5% [-8.5, -6.6] | -31.2% [-36.7, -27.1] | +0.1% [-0.1, +0.3] | 0 | 0 | pass |
| fork_graph_overlap_4096 | 3 | -7.3% [-8.5, -6.5] | -7.3% [-8.5, -6.5] | -31.0% [-36.7, -26.7] | -0.2% [-0.3, -0.0] | 0 | 0 | pass |
| fork_overlap_auto | 3 | -7.1% [-8.7, -6.3] | -7.1% [-8.7, -6.3] | -31.2% [-36.8, -26.9] | -0.1% [-0.8, +0.4] | 0 | 0 | pass |
| fork_graph_serial_4096 | 3 | -7.1% [-8.5, -6.3] | -7.1% [-8.5, -6.3] | -30.9% [-36.7, -26.5] | n/a | 0 | 0 | pass |
| fork_tiled_fixed_4096 | 3 | -6.5% [-8.1, -5.4] | -6.5% [-8.1, -5.4] | -30.6% [-36.4, -25.7] | n/a | 0 | 0 | pass |
| fork_overlap_4096 | 3 | -6.3% [-8.0, -5.5] | -6.3% [-8.0, -5.5] | -30.5% [-36.3, -26.0] | +0.2% [-0.1, +0.4] | 0 | 0 | pass |
| fork_graph_overlap_1024 | 3 | -6.0% [-8.0, -4.8] | -6.0% [-8.0, -4.8] | -30.2% [-36.3, -25.7] | -0.3% [-0.7, +0.1] | 0 | 0 | pass |
| fork_graph_serial_1024 | 3 | -5.8% [-7.4, -4.7] | -5.8% [-7.4, -4.7] | -29.9% [-35.9, -25.1] | n/a | 0 | 0 | pass |
| fork_overlap_1024 | 3 | -5.7% [-7.5, -4.7] | -5.7% [-7.5, -4.7] | -29.8% [-36.0, -25.3] | -1.1% [-1.3, -0.9] | 0 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -5.6% [-6.7, -3.8] | -5.6% [-6.7, -3.8] | -29.6% [-32.6, -26.7] | n/a | 0 | 0 | pass |
| fork_branchless | 3 | -4.8% [-7.2, -3.4] | -4.8% [-7.2, -3.4] | -29.3% [-35.8, -24.4] | n/a | 0 | 0 | pass |
| fork_tiled_fixed_1024 | 3 | -4.7% [-6.5, -3.7] | -4.7% [-6.5, -3.7] | -29.1% [-35.3, -24.6] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 3 | -4.5% [-6.9, -3.3] | -4.5% [-6.9, -3.3] | -29.0% [-35.6, -24.1] | n/a | 0 | 0 | pass |
| fork_allocator | 3 | -4.1% [-6.5, -2.9] | -4.1% [-6.5, -2.9] | -28.8% [-35.3, -23.9] | n/a | 0 | 0 | pass |
| fork_graph_overlap_256 | 3 | -2.0% [-4.1, +0.2] | -2.0% [-4.1, +0.2] | -27.2% [-33.6, -21.3] | -2.2% [-2.8, -1.2] | 0 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -24.5% [-30.8, -21.0] | n/a | 0 | 0 | pass |
| fork_graph_serial_256 | 3 | +0.3% [-2.9, +2.7] | +0.3% [-2.9, +2.7] | -25.5% [-32.8, -19.3] | n/a | 0 | 0 | pass |
| fork_graph_overlap_128 | 3 | +3.5% [-1.4, +7.8] | +3.5% [-1.4, +7.8] | -23.2% [-31.8, -15.7] | -4.3% [-5.2, -2.8] | 0 | 1 | pass |
| fork_graph_serial_128 | 3 | +8.1% [+1.6, +13.3] | +8.1% [+1.6, +13.3] | -19.7% [-29.7, -11.3] | n/a | 0 | 2 | pass |
| fork_graph_overlap_64 | 3 | +13.4% [+5.9, +18.4] | +13.4% [+5.9, +18.4] | -15.7% [-26.7, -7.2] | -8.4% [-11.0, -5.1] | 0 | 3 | pass |
| fork_overlap_256 | 3 | +16.2% [-3.8, +34.9] | +16.2% [-3.8, +34.9] | -13.7% [-33.4, +5.5] | -0.2% [-3.4, +1.4] | 0 | 2 | pass |
| fork_tiled_fixed_256 | 3 | +16.6% [-0.2, +33.3] | +16.6% [-0.2, +33.3] | -13.3% [-30.9, +4.5] | n/a | 0 | 2 | pass |
| fork_graph_serial_64 | 3 | +23.6% [+11.3, +32.9] | +23.6% [+11.3, +32.9] | -8.0% [-23.0, +4.3] | n/a | 0 | 3 | pass |
| fork_tiled_256 | 3 | +26.1% [+5.8, +43.4] | +26.1% [+5.8, +43.4] | -6.2% [-26.8, +11.9] | n/a | 0 | 3 | pass |
| stock_nocache | 3 | +32.5% [+26.6, +44.5] | +32.5% [+26.6, +44.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_128 | 3 | +62.3% [+12.3, +105.7] | +62.3% [+12.3, +105.7] | +20.7% [-22.3, +61.7] | n/a | 0 | 3 | pass |
| fork_overlap_128 | 3 | +65.6% [+13.8, +111.7] | +65.6% [+13.8, +111.7] | +22.6% [-21.2, +64.7] | +1.8% [+1.4, +2.5] | 0 | 3 | pass |
| fork_tiled_128 | 3 | +77.6% [+34.2, +114.2] | +77.6% [+34.2, +114.2] | +32.1% [-7.1, +68.3] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_64 | 3 | +177.3% [+91.9, +250.8] | +177.3% [+91.9, +250.8] | +105.9% [+32.9, +175.4] | n/a | 0 | 3 | pass |
| fork_overlap_64 | 3 | +181.7% [+94.5, +253.8] | +181.7% [+94.5, +253.8] | +111.2% [+34.6, +178.1] | +1.8% [+1.3, +2.6] | 0 | 3 | pass |
| fork_tiled_64 | 3 | +193.7% [+109.3, +266.8] | +193.7% [+109.3, +266.8] | +117.9% [+44.9, +186.7] | n/a | 0 | 3 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| quick | fp32 | fork_allocator | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_branchless | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_1024 | 3 | 0 | 3.40e-06 | 1.0000 |
| quick | fp32 | fork_graph_overlap_128 | 3 | 0 | 2.01e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_256 | 3 | 0 | 1.99e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_64 | 3 | 0 | 2.10e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_1024 | 3 | 0 | 3.40e-06 | 1.0000 |
| quick | fp32 | fork_graph_serial_128 | 3 | 0 | 2.01e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_256 | 3 | 0 | 1.99e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_64 | 3 | 0 | 2.10e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_1024 | 3 | 0 | 3.40e-06 | 1.0000 |
| quick | fp32 | fork_overlap_128 | 3 | 0 | 2.01e-05 | 1.0000 |
| quick | fp32 | fork_overlap_256 | 3 | 0 | 1.99e-05 | 1.0000 |
| quick | fp32 | fork_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_64 | 3 | 0 | 2.10e-05 | 1.0000 |
| quick | fp32 | fork_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_128 | 3 | 0 | 2.01e-05 | 1.0000 |
| quick | fp32 | fork_tiled_256 | 3 | 0 | 1.99e-05 | 1.0000 |
| quick | fp32 | fork_tiled_64 | 3 | 0 | 2.10e-05 | 1.0000 |
| quick | fp32 | fork_tiled_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_1024 | 3 | 0 | 3.40e-06 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_128 | 3 | 0 | 2.01e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_256 | 3 | 0 | 1.99e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_64 | 3 | 0 | 2.10e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_kv | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_nocache | 3 | 0 | 8.29e-06 | 1.0000 |

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.5% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 293.6 | -86.5% | 1.32 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.5% | 1.35 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.6 | +0.0% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.6 | +0.0% | 1.29 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.3 | +27.8% | 1.29 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.3 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.31 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.32 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 722.1 | +0.0% | 1.3 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 722.1 | +0.0% | 1.28 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.9% | 1.28 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.3 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.31 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.29 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.29 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.26 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.27 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
