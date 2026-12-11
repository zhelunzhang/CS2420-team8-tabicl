# tabicl-fast benchmark report

Tiers analysed: quick. Devices: NVIDIA A100-SXM4-80GB. Fork commits: 0fae1a15bb3f. 96 arm-session timings over 3 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency +13.4% [+9.3, +17.5] vs fastest stock arm; 0 workloads at least 10% faster, 3 more than 5% slower; vs matched serial -9.4%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency -10.9% [-13.2, -8.6] vs fastest stock arm; 2 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### quick

- H6 for `fork_overlap_T`: SUPPORTED (64: +2.4%, 128: +1.8%, 256: +1.6%, 1024: -1.8%, 4096: +0.1%, auto: +0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -13.4%, 128: -9.4%, 256: -4.5%, 1024: -2.5%, 4096: -0.6%, auto: -0.0%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 3 | +38.0% | +38.0% | -13.4% [-16.3, -7.9] |
| fork_graph_overlap | 128 | 128 | 3 | +13.4% | +13.4% | -9.4% [-11.0, -7.6] |
| fork_graph_overlap | 256 | 256 | 3 | +2.9% | +2.9% | -4.5% [-5.2, -3.8] |
| fork_graph_overlap | 1024 | 1024 | 3 | -8.2% | -8.2% | -2.5% [-3.4, -1.5] |
| fork_graph_overlap | 4096 | 4096 | 3 | -10.2% | -10.2% | -0.6% [-0.7, -0.4] |
| fork_graph_overlap | auto | 8192 | 3 | -11.1% | -11.1% | -0.0% [-0.1, +0.0] |
| fork_graph_serial | 64 | 64 | 3 | +59.3% | +59.3% | n/a |
| fork_graph_serial | 128 | 128 | 3 | +25.4% | +25.4% | n/a |
| fork_graph_serial | 256 | 256 | 3 | +7.6% | +7.6% | n/a |
| fork_graph_serial | 1024 | 1024 | 3 | -5.5% | -5.5% | n/a |
| fork_graph_serial | 4096 | 4096 | 3 | -10.2% | -10.2% | n/a |
| fork_graph_serial | auto | 8192 | 3 | -11.0% | -11.0% | n/a |
| fork_overlap | 64 | 64 | 3 | +419.0% | +419.0% | +2.4% [+1.9, +2.9] |
| fork_overlap | 128 | 128 | 3 | +181.3% | +181.3% | +1.8% [+1.5, +2.2] |
| fork_overlap | 256 | 256 | 3 | +63.7% | +63.7% | +1.6% [+0.9, +2.0] |
| fork_overlap | 1024 | 1024 | 3 | -5.7% | -5.7% | -1.8% [-2.8, -0.2] |
| fork_overlap | 4096 | 4096 | 3 | -9.1% | -9.1% | +0.1% [-0.4, +0.4] |
| fork_overlap | auto | 8192 | 3 | -10.7% | -10.7% | +0.1% [-0.1, +0.3] |
| fork_tiled | 64 | 64 | 3 | +433.2% | +433.2% | n/a |
| fork_tiled | 128 | 128 | 3 | +195.7% | +195.7% | n/a |
| fork_tiled | 256 | 256 | 3 | +79.1% | +79.1% | n/a |
| fork_tiled | auto | 8192 | 3 | -6.4% | -6.4% | n/a |
| fork_tiled_fixed | 64 | 64 | 3 | +407.7% | +407.7% | n/a |
| fork_tiled_fixed | 128 | 128 | 3 | +175.7% | +175.7% | n/a |
| fork_tiled_fixed | 256 | 256 | 3 | +60.9% | +60.9% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 3 | -3.6% | -3.6% | n/a |
| fork_tiled_fixed | 4096 | 4096 | 3 | -8.0% | -8.0% | n/a |
| fork_tiled_fixed | auto | 8192 | 3 | -10.9% | -10.9% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### quick (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_overlap_auto | 3 | -11.1% [-13.3, -8.5] | -11.1% [-13.3, -8.5] | -29.3% [-29.7, -28.7] | -0.0% [-0.1, +0.0] | 2 | 0 | pass |
| fork_graph_serial_auto | 3 | -11.0% [-13.1, -8.7] | -11.0% [-13.1, -8.7] | -29.3% [-29.8, -28.6] | n/a | 2 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -10.9% [-13.2, -8.6] | -10.9% [-13.2, -8.6] | -28.9% [-29.5, -28.3] | n/a | 2 | 0 | pass |
| fork_overlap_auto | 3 | -10.7% [-12.9, -8.2] | -10.7% [-12.9, -8.2] | -29.0% [-29.5, -28.4] | +0.1% [-0.1, +0.3] | 2 | 0 | pass |
| fork_graph_serial_4096 | 3 | -10.2% [-12.8, -7.8] | -10.2% [-12.8, -7.8] | -28.5% [-28.7, -28.0] | n/a | 1 | 0 | pass |
| fork_graph_overlap_4096 | 3 | -10.2% [-12.0, -8.1] | -10.2% [-12.0, -8.1] | -28.9% [-29.2, -28.3] | -0.6% [-0.7, -0.4] | 2 | 0 | pass |
| fork_overlap_4096 | 3 | -9.1% [-11.5, -7.4] | -9.1% [-11.5, -7.4] | -27.5% [-27.9, -27.1] | +0.1% [-0.4, +0.4] | 1 | 0 | pass |
| fork_graph_overlap_1024 | 3 | -8.2% [-10.6, -4.9] | -8.2% [-10.6, -4.9] | -26.5% [-27.8, -25.6] | -2.5% [-3.4, -1.5] | 1 | 0 | pass |
| fork_tiled_fixed_4096 | 3 | -8.0% [-9.0, -6.5] | -8.0% [-9.0, -6.5] | -27.4% [-27.7, -27.0] | n/a | 0 | 0 | pass |
| fork_branchless | 3 | -8.0% [-10.1, -6.4] | -8.0% [-10.1, -6.4] | -26.6% [-26.8, -26.4] | n/a | 1 | 0 | pass |
| fork_tiled_auto | 3 | -6.4% [-8.4, -5.3] | -6.4% [-8.4, -5.3] | -25.5% [-26.2, -25.0] | n/a | 0 | 0 | pass |
| fork_allocator | 3 | -6.3% [-7.4, -5.7] | -6.3% [-7.4, -5.7] | -25.3% [-26.2, -24.8] | n/a | 0 | 0 | pass |
| fork_overlap_1024 | 3 | -5.7% [-9.4, -3.2] | -5.7% [-9.4, -3.2] | -24.8% [-25.8, -23.3] | -1.8% [-2.8, -0.2] | 0 | 0 | pass |
| fork_graph_serial_1024 | 3 | -5.5% [-8.3, -2.6] | -5.5% [-8.3, -2.6] | -24.9% [-25.3, -24.0] | n/a | 0 | 0 | pass |
| fork_tiled_fixed_1024 | 3 | -3.6% [-6.2, -1.8] | -3.6% [-6.2, -1.8] | -23.4% [-23.8, -23.1] | n/a | 0 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -20.7% [-21.7, -19.4] | n/a | 0 | 0 | pass |
| fork_graph_overlap_256 | 3 | +2.9% [+1.8, +4.2] | +2.9% [+1.8, +4.2] | -18.0% [-20.7, -15.4] | -4.5% [-5.2, -3.8] | 0 | 0 | pass |
| fork_graph_serial_256 | 3 | +7.6% [+5.9, +10.1] | +7.6% [+5.9, +10.1] | -14.2% [-17.0, -12.7] | n/a | 0 | 3 | pass |
| fork_graph_overlap_128 | 3 | +13.4% [+9.3, +17.5] | +13.4% [+9.3, +17.5] | -9.7% [-14.6, -6.8] | -9.4% [-11.0, -7.6] | 0 | 3 | pass |
| fork_graph_serial_128 | 3 | +25.4% [+18.1, +32.2] | +25.4% [+18.1, +32.2] | -0.4% [-7.6, +4.7] | n/a | 0 | 3 | pass |
| stock_nocache | 3 | +26.0% [+24.1, +27.8] | +26.0% [+24.1, +27.8] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |
| fork_graph_overlap_64 | 3 | +38.0% [+30.1, +47.9] | +38.0% [+30.1, +47.9] | +10.1% [+1.8, +17.1] | -13.4% [-16.3, -7.9] | 0 | 3 | pass |
| fork_graph_serial_64 | 3 | +59.3% [+40.9, +76.6] | +59.3% [+40.9, +76.6] | +27.0% [+10.4, +39.8] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_256 | 3 | +60.9% [+12.0, +105.9] | +60.9% [+12.0, +105.9] | +28.5% [-12.5, +63.9] | n/a | 0 | 3 | pass |
| fork_overlap_256 | 3 | +63.7% [+14.0, +109.3] | +63.7% [+14.0, +109.3] | +30.1% [-11.6, +65.5] | +1.6% [+0.9, +2.0] | 0 | 3 | pass |
| fork_tiled_256 | 3 | +79.1% [+37.2, +117.1] | +79.1% [+37.2, +117.1] | +42.8% [+7.0, +71.9] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_128 | 3 | +175.7% [+90.1, +255.8] | +175.7% [+90.1, +255.8] | +119.6% [+48.5, +180.9] | n/a | 0 | 3 | pass |
| fork_overlap_128 | 3 | +181.3% [+92.1, +263.0] | +181.3% [+92.1, +263.0] | +124.2% [+50.7, +187.4] | +1.8% [+1.5, +2.2] | 0 | 3 | pass |
| fork_tiled_128 | 3 | +195.7% [+110.9, +273.5] | +195.7% [+110.9, +273.5] | +135.5% [+65.5, +195.7] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_64 | 3 | +407.7% [+249.0, +554.1] | +407.7% [+249.0, +554.1] | +305.2% [+172.5, +419.5] | n/a | 0 | 3 | pass |
| fork_overlap_64 | 3 | +419.0% [+255.6, +566.1] | +419.0% [+255.6, +566.1] | +313.6% [+177.8, +426.7] | +2.4% [+1.9, +2.9] | 0 | 3 | pass |
| fork_tiled_64 | 3 | +433.2% [+266.2, +587.8] | +433.2% [+266.2, +587.8] | +325.6% [+186.6, +445.8] | n/a | 0 | 3 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| quick | fp32 | fork_allocator | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_branchless | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_1024 | 3 | 0 | 6.82e-06 | 1.0000 |
| quick | fp32 | fork_graph_overlap_128 | 3 | 0 | 2.41e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_256 | 3 | 0 | 3.23e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_64 | 3 | 0 | 2.77e-05 | 1.0000 |
| quick | fp32 | fork_graph_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_1024 | 3 | 0 | 6.82e-06 | 1.0000 |
| quick | fp32 | fork_graph_serial_128 | 3 | 0 | 2.41e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_256 | 3 | 0 | 3.23e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_64 | 3 | 0 | 2.77e-05 | 1.0000 |
| quick | fp32 | fork_graph_serial_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_1024 | 3 | 0 | 6.82e-06 | 1.0000 |
| quick | fp32 | fork_overlap_128 | 3 | 0 | 2.41e-05 | 1.0000 |
| quick | fp32 | fork_overlap_256 | 3 | 0 | 3.23e-05 | 1.0000 |
| quick | fp32 | fork_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_64 | 3 | 0 | 2.77e-05 | 1.0000 |
| quick | fp32 | fork_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_128 | 3 | 0 | 2.41e-05 | 1.0000 |
| quick | fp32 | fork_tiled_256 | 3 | 0 | 3.23e-05 | 1.0000 |
| quick | fp32 | fork_tiled_64 | 3 | 0 | 2.77e-05 | 1.0000 |
| quick | fp32 | fork_tiled_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_1024 | 3 | 0 | 6.82e-06 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_128 | 3 | 0 | 2.41e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_256 | 3 | 0 | 3.23e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_64 | 3 | 0 | 2.77e-05 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_kv | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_nocache | 3 | 0 | 3.58e-06 | 1.0000 |

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.5% | 1.36 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 293.6 | -86.5% | 1.37 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.5% | 1.36 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.6 | +0.0% | 1.36 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.6 | +0.0% | 1.33 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.3 | +27.8% | 1.34 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.35 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 722.6 | +0.0% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 722.6 | +0.0% | 1.3 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.8% | 1.31 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.34 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.35 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.31 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
