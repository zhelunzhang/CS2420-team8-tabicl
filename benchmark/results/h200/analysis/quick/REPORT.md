# tabicl-fast benchmark report

Tiers analysed: quick. Devices: NVIDIA H200. Fork commits: 0fae1a15bb3f. 96 arm-session timings over 3 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

The `confirmation` tier has not been run, so there is **no confirmed result yet**. The numbers below are discovery or diagnostic evidence.

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency +18.4% [+11.8, +22.4] vs fastest stock arm; 0 workloads at least 10% faster, 3 more than 5% slower; vs matched serial -10.7%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, quick tier, discovery data, fp32, 1 view(s), 3 workloads: latency -18.0% [-19.8, -15.1] vs fastest stock arm; 3 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### quick

- H6 for `fork_overlap_T`: SUPPORTED (64: +3.6%, 128: +4.4%, 256: +3.2%, 1024: +1.3%, 4096: +0.8%, auto: -0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -16.1%, 128: -10.7%, 256: -5.3%, 1024: -1.4%, 4096: -0.2%, auto: +0.1%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 3 | +58.0% | +58.0% | -16.1% [-19.0, -11.1] |
| fork_graph_overlap | 128 | 128 | 3 | +18.4% | +18.4% | -10.7% [-12.7, -7.4] |
| fork_graph_overlap | 256 | 256 | 3 | +0.6% | +0.6% | -5.3% [-6.7, -4.1] |
| fork_graph_overlap | 1024 | 1024 | 3 | -13.8% | -13.8% | -1.4% [-1.7, -1.0] |
| fork_graph_overlap | 4096 | 4096 | 3 | -18.1% | -18.1% | -0.2% [-0.5, +0.5] |
| fork_graph_overlap | auto | 8192 | 3 | -18.8% | -18.8% | +0.1% [+0.1, +0.2] |
| fork_graph_serial | 64 | 64 | 3 | +87.6% | +87.6% | n/a |
| fork_graph_serial | 128 | 128 | 3 | +32.7% | +32.7% | n/a |
| fork_graph_serial | 256 | 256 | 3 | +6.3% | +6.3% | n/a |
| fork_graph_serial | 1024 | 1024 | 3 | -13.0% | -13.0% | n/a |
| fork_graph_serial | 4096 | 4096 | 3 | -17.8% | -17.8% | n/a |
| fork_graph_serial | auto | 8192 | 3 | -18.6% | -18.6% | n/a |
| fork_overlap | 64 | 64 | 3 | +688.4% | +688.4% | +3.6% [+3.2, +4.3] |
| fork_overlap | 128 | 128 | 3 | +317.5% | +317.5% | +4.4% [+3.8, +5.0] |
| fork_overlap | 256 | 256 | 3 | +130.9% | +130.9% | +3.2% [+2.8, +3.6] |
| fork_overlap | 1024 | 1024 | 3 | +0.7% | +0.7% | +1.3% [-3.3, +3.8] |
| fork_overlap | 4096 | 4096 | 3 | -15.7% | -15.7% | +0.8% [+0.5, +1.4] |
| fork_overlap | auto | 8192 | 3 | -17.9% | -17.9% | -0.1% [-0.3, +0.2] |
| fork_tiled | 64 | 64 | 3 | +705.5% | +705.5% | n/a |
| fork_tiled | 128 | 128 | 3 | +325.2% | +325.2% | n/a |
| fork_tiled | 256 | 256 | 3 | +142.6% | +142.6% | n/a |
| fork_tiled | auto | 8192 | 3 | -10.9% | -10.9% | n/a |
| fork_tiled_fixed | 64 | 64 | 3 | +661.0% | +661.0% | n/a |
| fork_tiled_fixed | 128 | 128 | 3 | +301.1% | +301.1% | n/a |
| fork_tiled_fixed | 256 | 256 | 3 | +123.3% | +123.3% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 3 | +0.4% | +0.4% | n/a |
| fork_tiled_fixed | 4096 | 4096 | 3 | -15.4% | -15.4% | n/a |
| fork_tiled_fixed | auto | 8192 | 3 | -18.0% | -18.0% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### quick (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_overlap_auto | 3 | -18.8% [-21.0, -15.8] | -18.8% [-21.0, -15.8] | -37.0% [-39.0, -33.9] | +0.1% [+0.1, +0.2] | 3 | 0 | pass |
| fork_graph_serial_auto | 3 | -18.6% [-20.5, -15.2] | -18.6% [-20.5, -15.2] | -37.1% [-39.2, -34.1] | n/a | 3 | 0 | pass |
| fork_graph_overlap_4096 | 3 | -18.1% [-20.3, -15.2] | -18.1% [-20.3, -15.2] | -36.3% [-38.4, -33.7] | -0.2% [-0.5, +0.5] | 3 | 0 | pass |
| fork_tiled_fixed_auto | 3 | -18.0% [-19.8, -15.1] | -18.0% [-19.8, -15.1] | -36.0% [-37.6, -33.3] | n/a | 3 | 0 | pass |
| fork_overlap_auto | 3 | -17.9% [-19.7, -15.1] | -17.9% [-19.7, -15.1] | -36.4% [-38.3, -33.5] | -0.1% [-0.3, +0.2] | 3 | 0 | pass |
| fork_graph_serial_4096 | 3 | -17.8% [-20.4, -14.6] | -17.8% [-20.4, -14.6] | -36.1% [-38.3, -33.3] | n/a | 3 | 0 | pass |
| fork_overlap_4096 | 3 | -15.7% [-18.1, -13.3] | -15.7% [-18.1, -13.3] | -34.3% [-36.5, -31.8] | +0.8% [+0.5, +1.4] | 3 | 0 | pass |
| fork_tiled_fixed_4096 | 3 | -15.4% [-17.3, -13.1] | -15.4% [-17.3, -13.1] | -35.0% [-36.8, -32.7] | n/a | 3 | 0 | pass |
| fork_graph_overlap_1024 | 3 | -13.8% [-16.9, -9.9] | -13.8% [-16.9, -9.9] | -33.0% [-35.8, -29.7] | -1.4% [-1.7, -1.0] | 2 | 0 | pass |
| fork_graph_serial_1024 | 3 | -13.0% [-16.5, -8.6] | -13.0% [-16.5, -8.6] | -32.0% [-34.6, -28.4] | n/a | 2 | 0 | pass |
| fork_branchless | 3 | -12.9% [-14.1, -11.4] | -12.9% [-14.1, -11.4] | -32.3% [-33.3, -31.1] | n/a | 3 | 0 | pass |
| fork_allocator | 3 | -11.4% [-12.3, -10.3] | -11.4% [-12.3, -10.3] | -31.1% [-31.8, -30.1] | n/a | 3 | 0 | pass |
| fork_tiled_auto | 3 | -10.9% [-11.5, -10.3] | -10.9% [-11.5, -10.3] | -30.9% [-31.7, -30.2] | n/a | 3 | 0 | pass |
| stock_kv | 3 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -22.0% [-22.4, -21.4] | n/a | 0 | 0 | pass |
| fork_tiled_fixed_1024 | 3 | +0.4% [-5.4, +7.8] | +0.4% [-5.4, +7.8] | -22.1% [-26.4, -16.7] | n/a | 0 | 1 | pass |
| fork_graph_overlap_256 | 3 | +0.6% [-1.9, +1.9] | +0.6% [-1.9, +1.9] | -21.9% [-23.4, -21.0] | -5.3% [-6.7, -4.1] | 0 | 0 | pass |
| fork_overlap_1024 | 3 | +0.7% [-8.7, +10.6] | +0.7% [-8.7, +10.6] | -21.3% [-28.6, -13.6] | +1.3% [-3.3, +3.8] | 0 | 1 | pass |
| fork_graph_serial_256 | 3 | +6.3% [+2.4, +9.4] | +6.3% [+2.4, +9.4] | -17.5% [-20.2, -15.1] | n/a | 0 | 2 | pass |
| fork_graph_overlap_128 | 3 | +18.4% [+11.8, +22.4] | +18.4% [+11.8, +22.4] | -7.9% [-12.8, -5.2] | -10.7% [-12.7, -7.4] | 0 | 3 | pass |
| stock_nocache | 3 | +28.2% [+27.3, +28.8] | +28.2% [+27.3, +28.8] | +0.0% [+0.0, +0.0] | n/a | 0 | 3 | pass |
| fork_graph_serial_128 | 3 | +32.7% [+20.8, +40.4] | +32.7% [+20.8, +40.4] | +3.1% [-5.9, +9.1] | n/a | 0 | 3 | pass |
| fork_graph_overlap_64 | 3 | +58.0% [+43.2, +68.4] | +58.0% [+43.2, +68.4] | +22.9% [+11.6, +30.6] | -16.1% [-19.0, -11.1] | 0 | 3 | pass |
| fork_graph_serial_64 | 3 | +87.6% [+60.8, +105.9] | +87.6% [+60.8, +105.9] | +46.7% [+26.1, +61.4] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_256 | 3 | +123.3% [+62.0, +173.4] | +123.3% [+62.0, +173.4] | +73.0% [+26.8, +110.0] | n/a | 0 | 3 | pass |
| fork_overlap_256 | 3 | +130.9% [+68.6, +181.2] | +130.9% [+68.6, +181.2] | +79.4% [+31.4, +117.9] | +3.2% [+2.8, +3.6] | 0 | 3 | pass |
| fork_tiled_256 | 3 | +142.6% [+81.1, +191.8] | +142.6% [+81.1, +191.8] | +88.9% [+41.8, +126.9] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_128 | 3 | +301.1% [+187.2, +394.6] | +301.1% [+187.2, +394.6] | +211.0% [+123.8, +281.9] | n/a | 0 | 3 | pass |
| fork_overlap_128 | 3 | +317.5% [+196.6, +415.8] | +317.5% [+196.6, +415.8] | +226.1% [+133.3, +301.1] | +4.4% [+3.8, +5.0] | 0 | 3 | pass |
| fork_tiled_128 | 3 | +325.2% [+205.3, +423.7] | +325.2% [+205.3, +423.7] | +231.0% [+139.6, +305.7] | n/a | 0 | 3 | pass |
| fork_tiled_fixed_64 | 3 | +661.0% [+443.2, +839.8] | +661.0% [+443.2, +839.8] | +492.1% [+323.6, +629.7] | n/a | 0 | 3 | pass |
| fork_overlap_64 | 3 | +688.4% [+462.1, +868.3] | +688.4% [+462.1, +868.3] | +513.9% [+338.1, +653.1] | +3.6% [+3.2, +4.3] | 0 | 3 | pass |
| fork_tiled_64 | 3 | +705.5% [+476.3, +889.8] | +705.5% [+476.3, +889.8] | +523.1% [+349.0, +661.9] | n/a | 0 | 3 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| quick | fp32 | fork_allocator | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_branchless | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_1024 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_128 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_256 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_overlap_64 | 3 | 0 | 3.87e-06 | 1.0000 |
| quick | fp32 | fork_graph_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_1024 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_128 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_256 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_graph_serial_64 | 3 | 0 | 3.87e-06 | 1.0000 |
| quick | fp32 | fork_graph_serial_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_1024 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_128 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_256 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_overlap_64 | 3 | 0 | 3.87e-06 | 1.0000 |
| quick | fp32 | fork_overlap_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_128 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_256 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_64 | 3 | 0 | 3.87e-06 | 1.0000 |
| quick | fp32 | fork_tiled_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_1024 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_128 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_256 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_4096 | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_64 | 3 | 0 | 3.87e-06 | 1.0000 |
| quick | fp32 | fork_tiled_fixed_auto | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_kv | 3 | 0 | 0.00e+00 | 1.0000 |
| quick | fp32 | stock_nocache | 3 | 0 | 0.00e+00 | 1.0000 |

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.9 | -92.5% | 1.47 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 291.9 | -86.5% | 1.44 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.9 | -92.5% | 1.44 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.9 | +0.0% | 1.49 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.9 | +0.0% | 1.41 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.5 | +27.8% | 1.43 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.41 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.42 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 723.1 | +0.0% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 723.1 | +0.0% | 1.37 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.7% | 1.37 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.44 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.4 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.42 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.4 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.37 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.37 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
