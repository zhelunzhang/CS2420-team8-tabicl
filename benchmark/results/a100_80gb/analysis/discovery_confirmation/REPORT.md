# tabicl-fast benchmark report

Tiers analysed: confirmation, discovery. Devices: NVIDIA A100-SXM4-80GB. Fork commits: 0fae1a15bb3f. 3840 arm-session timings over 60 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency +3.2% [-6.7, +14.4] vs fastest stock arm; 8 workloads at least 10% faster, 6 more than 5% slower; vs matched serial -6.9%; parity FAILED on at least one workload. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**
- `fork_graph_overlap_128`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency +0.4% [-3.8, +4.8] vs fastest stock arm; 1 workloads at least 10% faster, 6 more than 5% slower; vs matched serial -7.6%; parity FAILED on at least one workload. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -28.5% [-32.7, -23.9] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -15.0% [-17.5, -12.5] vs fastest stock arm; 13 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

Arm chosen on discovery (lowest geometric-mean latency there): `fork_graph_overlap_auto`. Its confirmation result:

- `fork_graph_overlap_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -31.0% [-35.7, -25.7] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial +0.0%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_graph_overlap_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -15.9% [-18.7, -12.9] vs fastest stock arm; 13 workloads at least 10% faster, 0 more than 5% slower; vs matched serial -0.0%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### confirmation

- H6 for `fork_overlap_T`: SUPPORTED (64: +2.1%, 128: +1.2%, 256: +1.2%, 1024: +1.2%, 4096: -0.0%, auto: +0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -11.1%, 128: -7.3%, 256: -3.8%, 1024: -0.8%, 4096: -0.1%, auto: +0.0%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 32 | +28.8% | +27.3% | -11.1% [-12.5, -9.7] |
| fork_graph_overlap | 128 | 128 | 32 | +1.8% | +0.9% | -7.3% [-8.5, -6.0] |
| fork_graph_overlap | 256 | 256 | 32 | -10.9% | -11.9% | -3.8% [-4.8, -2.9] |
| fork_graph_overlap | 1024 | 1024 | 32 | -21.4% | -22.3% | -0.8% [-1.2, -0.5] |
| fork_graph_overlap | 4096 | 3072 | 32 | -23.7% | -24.4% | -0.1% [-0.2, +0.1] |
| fork_graph_overlap | auto | 5120 | 32 | -23.8% | -24.7% | +0.0% [-0.1, +0.1] |
| fork_graph_serial | 64 | 64 | 32 | +44.3% | +42.7% | n/a |
| fork_graph_serial | 128 | 128 | 32 | +10.1% | +8.9% | n/a |
| fork_graph_serial | 256 | 256 | 32 | -7.3% | -8.3% | n/a |
| fork_graph_serial | 1024 | 1024 | 32 | -20.8% | -21.6% | n/a |
| fork_graph_serial | 4096 | 3072 | 32 | -23.6% | -24.4% | n/a |
| fork_graph_serial | auto | 5120 | 32 | -23.7% | -24.5% | n/a |
| fork_overlap | 64 | 64 | 32 | +388.6% | +383.4% | +2.1% [+1.8, +2.5] |
| fork_overlap | 128 | 128 | 32 | +171.1% | +168.8% | +1.2% [+0.0, +2.3] |
| fork_overlap | 256 | 256 | 32 | +64.7% | +63.4% | +1.2% [+0.4, +1.9] |
| fork_overlap | 1024 | 1024 | 32 | -9.1% | -9.8% | +1.2% [+0.1, +2.2] |
| fork_overlap | 4096 | 3072 | 32 | -21.1% | -21.9% | -0.0% [-0.1, +0.1] |
| fork_overlap | auto | 5120 | 32 | -21.9% | -22.6% | +0.1% [-0.0, +0.2] |
| fork_tiled | 64 | 64 | 32 | +411.4% | +406.8% | n/a |
| fork_tiled | 128 | 128 | 32 | +190.4% | +187.2% | n/a |
| fork_tiled | 256 | 256 | 32 | +78.7% | +77.2% | n/a |
| fork_tiled | auto | 5120 | 32 | -12.5% | -13.2% | n/a |
| fork_tiled_fixed | 64 | 64 | 32 | +378.0% | +372.8% | n/a |
| fork_tiled_fixed | 128 | 128 | 32 | +167.5% | +164.5% | n/a |
| fork_tiled_fixed | 256 | 256 | 32 | +62.2% | +60.4% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 32 | -10.3% | -11.2% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 32 | -21.2% | -22.1% | n/a |
| fork_tiled_fixed | auto | 5120 | 32 | -22.0% | -22.8% | n/a |

### discovery

- H6 for `fork_overlap_T`: SUPPORTED (64: +2.0%, 128: +1.6%, 256: +1.7%, 1024: +1.1%, 4096: +0.2%, auto: -0.0%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -11.2%, 128: -7.3%, 256: -3.8%, 1024: -1.0%, 4096: -0.1%, auto: -0.0%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 28 | +32.0% | +31.6% | -11.2% [-12.5, -9.8] |
| fork_graph_overlap | 128 | 128 | 28 | +3.0% | +2.7% | -7.3% [-8.3, -6.3] |
| fork_graph_overlap | 256 | 256 | 28 | -11.1% | -11.4% | -3.8% [-4.6, -3.0] |
| fork_graph_overlap | 1024 | 1024 | 28 | -22.1% | -22.3% | -1.0% [-1.4, -0.5] |
| fork_graph_overlap | 4096 | 3072 | 28 | -24.2% | -24.4% | -0.1% [-0.2, +0.0] |
| fork_graph_overlap | auto | 5120 | 28 | -24.4% | -24.6% | -0.0% [-0.1, +0.1] |
| fork_graph_serial | 64 | 64 | 28 | +48.4% | +48.0% | n/a |
| fork_graph_serial | 128 | 128 | 28 | +11.4% | +11.1% | n/a |
| fork_graph_serial | 256 | 256 | 28 | -7.8% | -8.0% | n/a |
| fork_graph_serial | 1024 | 1024 | 28 | -21.3% | -21.5% | n/a |
| fork_graph_serial | 4096 | 3072 | 28 | -24.1% | -24.3% | n/a |
| fork_graph_serial | auto | 5120 | 28 | -24.4% | -24.6% | n/a |
| fork_overlap | 64 | 64 | 28 | +436.8% | +435.4% | +2.0% [+1.7, +2.4] |
| fork_overlap | 128 | 128 | 28 | +189.2% | +188.5% | +1.6% [+0.8, +2.2] |
| fork_overlap | 256 | 256 | 28 | +70.7% | +70.2% | +1.7% [+0.9, +2.2] |
| fork_overlap | 1024 | 1024 | 28 | -11.0% | -11.0% | +1.1% [-0.2, +2.4] |
| fork_overlap | 4096 | 3072 | 28 | -22.1% | -22.3% | +0.2% [+0.0, +0.4] |
| fork_overlap | auto | 5120 | 28 | -22.9% | -23.1% | -0.0% [-0.1, +0.0] |
| fork_tiled | 64 | 64 | 28 | +456.1% | +454.6% | n/a |
| fork_tiled | 128 | 128 | 28 | +208.7% | +207.9% | n/a |
| fork_tiled | 256 | 256 | 28 | +84.9% | +84.4% | n/a |
| fork_tiled | auto | 5120 | 28 | -13.0% | -13.2% | n/a |
| fork_tiled_fixed | 64 | 64 | 28 | +425.2% | +423.8% | n/a |
| fork_tiled_fixed | 128 | 128 | 28 | +184.8% | +184.0% | n/a |
| fork_tiled_fixed | 256 | 256 | 28 | +66.4% | +66.0% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 28 | -11.7% | -11.9% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 28 | -22.1% | -22.3% | n/a |
| fork_tiled_fixed | auto | 5120 | 28 | -22.8% | -23.1% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### confirmation (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_overlap_auto | 16 | -31.0% [-35.7, -25.7] | -32.6% [-37.8, -26.8] | -48.0% [-52.1, -43.4] | +0.0% [-0.2, +0.3] | 16 | 0 | pass |
| fork_graph_serial_auto | 16 | -30.8% [-35.8, -25.6] | -32.4% [-37.7, -26.8] | -47.9% [-52.0, -43.2] | n/a | 16 | 0 | pass |
| fork_graph_overlap_4096 | 16 | -30.7% [-35.7, -25.2] | -31.8% [-37.3, -25.9] | -47.7% [-51.9, -43.0] | +0.1% [-0.0, +0.3] | 16 | 0 | pass |
| fork_graph_serial_4096 | 16 | -30.6% [-35.7, -25.4] | -32.1% [-37.5, -26.1] | -47.6% [-51.9, -42.6] | n/a | 16 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -28.5% [-32.7, -23.9] | -29.8% [-34.7, -24.8] | -46.2% [-50.0, -41.7] | n/a | 16 | 0 | pass |
| fork_overlap_auto | 16 | -28.3% [-32.2, -23.9] | -29.4% [-34.0, -24.7] | -46.1% [-50.0, -41.9] | +0.0% [-0.1, +0.2] | 16 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -27.9% [-33.0, -22.1] | -29.5% [-35.0, -23.7] | -45.6% [-50.5, -40.2] | -0.2% [-0.7, +0.3] | 16 | 0 | pass |
| fork_graph_serial_1024 | 16 | -27.7% [-32.8, -22.3] | -29.2% [-34.5, -23.4] | -45.4% [-50.4, -40.1] | n/a | 16 | 0 | pass |
| fork_tiled_fixed_4096 | 16 | -27.5% [-32.0, -23.0] | -29.1% [-34.1, -23.9] | -45.4% [-49.6, -40.7] | n/a | 16 | 0 | pass |
| fork_overlap_4096 | 16 | -27.4% [-31.6, -22.9] | -28.9% [-33.8, -23.8] | -45.5% [-49.6, -40.7] | -0.0% [-0.2, +0.2] | 16 | 0 | pass |
| fork_branchless | 16 | -21.2% [-24.5, -18.0] | -22.9% [-27.4, -18.5] | -40.6% [-44.3, -36.9] | n/a | 16 | 0 | pass |
| fork_allocator | 16 | -18.2% [-21.2, -15.4] | -19.9% [-23.7, -16.2] | -38.3% [-42.4, -34.2] | n/a | 15 | 0 | pass |
| fork_tiled_auto | 16 | -17.8% [-20.7, -15.2] | -19.1% [-22.6, -15.7] | -37.9% [-41.8, -33.8] | n/a | 15 | 0 | pass |
| fork_graph_overlap_256 | 16 | -14.5% [-20.9, -7.9] | -16.3% [-22.2, -10.2] | -35.5% [-42.8, -27.3] | -3.4% [-5.1, -1.6] | 8 | 1 | pass |
| fork_graph_serial_256 | 16 | -11.3% [-18.4, -4.0] | -13.2% [-19.2, -6.5] | -33.1% [-41.1, -23.7] | n/a | 8 | 4 | pass |
| fork_tiled_fixed_1024 | 16 | -9.6% [-17.9, +0.6] | -11.6% [-18.7, -2.9] | -31.6% [-40.9, -20.1] | n/a | 9 | 3 | pass |
| fork_overlap_1024 | 16 | -7.1% [-15.1, +2.6] | -8.6% [-15.4, +0.5] | -29.8% [-39.2, -18.6] | +2.8% [+1.3, +4.5] | 10 | 4 | pass |
| stock_kv | 16 | +1.7% [+0.0, +3.8] | +0.0% [+0.0, +0.0] | -23.2% [-29.4, -16.8] | n/a | 0 | 3 | pass |
| fork_graph_overlap_128 | 16 | +3.2% [-6.7, +14.4] | +1.4% [-7.4, +11.6] | -22.0% [-32.7, -8.7] | -6.9% [-8.9, -4.8] | 8 | 6 | FAIL |
| fork_graph_serial_128 | 16 | +11.0% [-0.4, +25.2] | +8.6% [-1.6, +20.2] | -16.2% [-29.0, -1.1] | n/a | 3 | 6 | FAIL |
| stock_nocache | 16 | +32.5% [+23.8, +42.6] | +30.2% [+20.3, +41.1] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | pass |
| fork_graph_overlap_64 | 16 | +40.6% [+22.7, +61.8] | +37.5% [+22.0, +56.7] | +5.9% [-12.5, +28.8] | -10.4% [-12.6, -8.3] | 0 | 14 | FAIL |
| fork_graph_serial_64 | 16 | +56.6% [+35.5, +84.5] | +53.2% [+33.6, +77.4] | +18.2% [-3.8, +45.0] | n/a | 0 | 16 | FAIL |
| fork_tiled_fixed_256 | 16 | +100.1% [+55.4, +156.7] | +95.8% [+54.2, +147.8] | +50.6% [+12.3, +103.6] | n/a | 0 | 14 | pass |
| fork_overlap_256 | 16 | +104.4% [+59.2, +161.7] | +101.0% [+59.1, +157.4] | +54.0% [+14.7, +108.3] | +2.1% [+1.8, +2.3] | 0 | 14 | pass |
| fork_tiled_256 | 16 | +116.8% [+72.4, +176.8] | +113.1% [+69.9, +169.7] | +63.5% [+23.3, +121.1] | n/a | 0 | 15 | pass |
| fork_tiled_fixed_128 | 16 | +262.4% [+181.7, +373.4] | +254.4% [+177.9, +356.1] | +173.5% [+100.4, +272.6] | n/a | 0 | 16 | FAIL |
| fork_overlap_128 | 16 | +270.6% [+185.5, +381.1] | +264.3% [+182.1, +371.2] | +179.3% [+104.1, +285.1] | +2.3% [+1.8, +3.2] | 0 | 16 | FAIL |
| fork_tiled_128 | 16 | +289.7% [+199.0, +405.4] | +281.1% [+198.6, +387.4] | +194.2% [+114.5, +296.1] | n/a | 0 | 16 | FAIL |
| fork_tiled_fixed_64 | 16 | +590.9% [+427.5, +804.7] | +576.0% [+422.6, +779.7] | +421.2% [+271.4, +622.0] | n/a | 0 | 16 | FAIL |
| fork_overlap_64 | 16 | +605.3% [+434.2, +833.2] | +590.5% [+432.6, +795.5] | +431.7% [+287.5, +637.2] | +2.0% [+1.6, +2.7] | 0 | 16 | FAIL |
| fork_tiled_64 | 16 | +624.2% [+453.2, +854.3] | +611.4% [+445.0, +827.5] | +444.9% [+294.2, +665.4] | n/a | 0 | 16 | FAIL |

### confirmation (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_overlap_4096 | 16 | -16.1% [-19.2, -13.0] | -16.1% [-19.2, -13.0] | -45.0% [-51.2, -37.9] | -0.3% [-0.4, -0.1] | 13 | 0 | pass |
| fork_graph_overlap_auto | 16 | -15.9% [-18.7, -12.9] | -15.9% [-18.7, -13.0] | -45.3% [-51.3, -38.4] | -0.0% [-0.2, +0.1] | 13 | 0 | pass |
| fork_graph_serial_4096 | 16 | -15.7% [-18.9, -12.7] | -15.7% [-18.8, -12.7] | -45.2% [-51.5, -38.2] | n/a | 13 | 0 | pass |
| fork_graph_serial_auto | 16 | -15.7% [-18.6, -12.8] | -15.7% [-18.6, -12.9] | -45.3% [-51.3, -38.4] | n/a | 13 | 0 | pass |
| fork_overlap_auto | 16 | -15.1% [-17.6, -12.5] | -15.1% [-17.6, -12.4] | -44.6% [-50.8, -37.9] | +0.1% [-0.1, +0.2] | 13 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -15.0% [-17.5, -12.5] | -15.0% [-17.5, -12.5] | -44.7% [-50.7, -37.7] | n/a | 13 | 0 | pass |
| fork_tiled_fixed_4096 | 16 | -14.4% [-17.1, -11.6] | -14.4% [-17.2, -11.7] | -44.2% [-50.5, -37.2] | n/a | 11 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -14.4% [-17.4, -11.3] | -14.4% [-17.4, -11.3] | -44.3% [-50.8, -36.9] | -1.5% [-1.8, -1.2] | 10 | 0 | pass |
| fork_overlap_4096 | 16 | -14.2% [-17.0, -11.4] | -14.2% [-17.0, -11.4] | -44.3% [-50.6, -37.6] | -0.0% [-0.1, +0.1] | 12 | 0 | pass |
| fork_graph_serial_1024 | 16 | -13.3% [-16.7, -9.9] | -13.3% [-16.7, -9.9] | -43.4% [-50.0, -35.9] | n/a | 10 | 0 | pass |
| fork_overlap_1024 | 16 | -11.1% [-13.9, -8.2] | -11.1% [-13.8, -8.3] | -42.0% [-48.2, -34.7] | -0.5% [-1.4, +0.5] | 8 | 0 | pass |
| fork_tiled_fixed_1024 | 16 | -10.9% [-14.0, -7.8] | -10.9% [-14.0, -7.7] | -41.9% [-48.7, -34.4] | n/a | 7 | 0 | pass |
| fork_branchless | 16 | -10.3% [-12.0, -8.7] | -10.3% [-11.9, -8.7] | -41.5% [-47.1, -35.4] | n/a | 8 | 0 | pass |
| fork_allocator | 16 | -7.9% [-9.1, -6.8] | -7.9% [-9.1, -6.8] | -39.6% [-45.2, -33.5] | n/a | 2 | 0 | pass |
| fork_graph_overlap_256 | 16 | -7.2% [-10.7, -3.4] | -7.2% [-10.7, -3.4] | -39.6% [-46.7, -31.5] | -4.2% [-4.9, -3.5] | 6 | 1 | pass |
| fork_tiled_auto | 16 | -6.7% [-8.5, -5.0] | -6.7% [-8.4, -5.0] | -39.5% [-45.3, -33.3] | n/a | 2 | 0 | pass |
| fork_graph_serial_256 | 16 | -3.1% [-7.0, +1.0] | -3.1% [-7.1, +1.0] | -36.7% [-44.4, -27.7] | n/a | 5 | 2 | pass |
| stock_kv | 16 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -34.5% [-40.4, -28.1] | n/a | 0 | 0 | pass |
| fork_graph_overlap_128 | 16 | +0.4% [-3.8, +4.8] | +0.4% [-3.6, +4.9] | -34.3% [-42.3, -25.2] | -7.6% [-9.0, -6.1] | 1 | 6 | FAIL |
| fork_graph_serial_128 | 16 | +9.1% [+3.8, +15.5] | +9.1% [+3.8, +15.0] | -29.0% [-38.1, -18.2] | n/a | 0 | 8 | FAIL |
| fork_graph_overlap_64 | 16 | +17.9% [+11.1, +25.6] | +17.9% [+11.3, +25.8] | -23.5% [-33.8, -11.7] | -11.8% [-13.5, -9.9] | 0 | 14 | FAIL |
| fork_tiled_fixed_256 | 16 | +31.5% [+15.1, +51.3] | +31.5% [+14.9, +51.5] | -14.3% [-29.7, +3.7] | n/a | 1 | 10 | pass |
| fork_overlap_256 | 16 | +32.8% [+16.2, +54.5] | +32.8% [+15.5, +53.7] | -13.7% [-29.7, +6.4] | +0.4% [-1.1, +1.7] | 0 | 11 | pass |
| fork_graph_serial_64 | 16 | +33.0% [+23.3, +43.8] | +33.0% [+23.4, +44.1] | -13.1% [-25.6, +2.1] | n/a | 0 | 16 | FAIL |
| fork_tiled_256 | 16 | +47.3% [+29.2, +68.5] | +47.3% [+29.6, +67.4] | -3.7% [-20.5, +15.4] | n/a | 0 | 14 | pass |
| stock_nocache | 16 | +52.8% [+39.3, +67.9] | +52.8% [+39.4, +68.2] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_128 | 16 | +97.5% [+58.0, +143.2] | +97.5% [+58.3, +141.9] | +29.0% [-1.0, +69.4] | n/a | 0 | 14 | FAIL |
| fork_overlap_128 | 16 | +98.3% [+57.3, +148.5] | +98.3% [+58.0, +149.1] | +28.8% [-3.1, +69.9] | +0.1% [-2.0, +1.9] | 0 | 12 | FAIL |
| fork_tiled_128 | 16 | +116.4% [+75.4, +163.3] | +116.4% [+77.0, +164.0] | +40.6% [+9.3, +80.9] | n/a | 0 | 16 | FAIL |
| fork_tiled_fixed_64 | 16 | +230.7% [+153.4, +329.7] | +230.7% [+149.7, +328.4] | +116.1% [+56.2, +193.5] | n/a | 0 | 16 | FAIL |
| fork_overlap_64 | 16 | +238.4% [+155.4, +341.2] | +238.4% [+154.3, +340.4] | +120.3% [+58.2, +200.4] | +2.2% [+2.0, +2.5] | 0 | 16 | FAIL |
| fork_tiled_64 | 16 | +261.1% [+180.2, +358.3] | +261.1% [+181.1, +358.8] | +135.9% [+73.5, +216.3] | n/a | 0 | 16 | FAIL |

### discovery (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 14 | -32.5% [-38.4, -26.5] | -32.9% [-39.3, -26.5] | -50.0% [-55.1, -44.4] | n/a | 14 | 0 | pass |
| fork_graph_overlap_auto | 14 | -32.3% [-38.2, -26.3] | -32.7% [-38.9, -26.6] | -50.3% [-55.5, -45.0] | +0.0% [-0.2, +0.2] | 14 | 0 | pass |
| fork_graph_serial_4096 | 14 | -32.1% [-38.5, -26.0] | -32.5% [-39.1, -25.6] | -49.9% [-55.3, -43.9] | n/a | 14 | 0 | pass |
| fork_graph_overlap_4096 | 14 | -32.0% [-38.4, -25.7] | -32.4% [-39.0, -25.8] | -49.3% [-54.2, -44.0] | +0.0% [-0.1, +0.2] | 14 | 0 | pass |
| fork_overlap_auto | 14 | -30.5% [-36.2, -25.1] | -30.9% [-36.7, -25.0] | -48.5% [-53.7, -43.4] | -0.0% [-0.2, +0.1] | 14 | 0 | pass |
| fork_tiled_fixed_auto | 14 | -30.2% [-35.7, -24.7] | -30.6% [-36.4, -24.8] | -48.5% [-53.6, -43.2] | n/a | 14 | 0 | pass |
| fork_graph_overlap_1024 | 14 | -29.7% [-36.4, -22.5] | -30.0% [-37.1, -22.7] | -47.4% [-53.9, -40.7] | -0.2% [-0.8, +0.4] | 14 | 0 | pass |
| fork_overlap_4096 | 14 | -29.5% [-35.7, -23.6] | -30.0% [-36.5, -23.7] | -47.8% [-53.3, -42.1] | +0.3% [-0.0, +0.7] | 14 | 0 | pass |
| fork_graph_serial_1024 | 14 | -29.5% [-36.6, -22.5] | -29.8% [-36.7, -22.3] | -47.5% [-53.4, -40.9] | n/a | 14 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -29.4% [-35.3, -23.2] | -29.7% [-36.1, -23.6] | -47.5% [-52.5, -42.0] | n/a | 14 | 0 | pass |
| fork_branchless | 14 | -22.8% [-27.7, -18.1] | -23.2% [-28.6, -18.4] | -42.9% [-48.0, -38.1] | n/a | 14 | 0 | pass |
| fork_allocator | 14 | -20.0% [-25.3, -15.4] | -20.4% [-26.0, -15.3] | -40.7% [-46.2, -35.5] | n/a | 13 | 0 | pass |
| fork_tiled_auto | 14 | -18.9% [-23.6, -14.5] | -19.3% [-24.7, -14.7] | -40.2% [-45.1, -34.9] | n/a | 14 | 0 | pass |
| fork_graph_overlap_256 | 14 | -15.9% [-25.7, -5.7] | -16.3% [-26.0, -6.2] | -38.0% [-46.3, -28.4] | -3.4% [-4.9, -1.8] | 7 | 4 | FAIL |
| fork_graph_serial_256 | 14 | -13.0% [-23.1, -1.8] | -13.5% [-23.5, -1.9] | -35.7% [-45.0, -24.9] | n/a | 7 | 4 | FAIL |
| fork_tiled_fixed_1024 | 14 | -12.9% [-23.6, -0.1] | -13.4% [-24.1, -0.1] | -35.3% [-45.4, -23.3] | n/a | 8 | 3 | pass |
| fork_overlap_1024 | 14 | -11.1% [-21.9, +1.4] | -11.2% [-22.1, +1.6] | -33.6% [-44.2, -21.2] | +2.8% [+0.8, +4.6] | 10 | 4 | pass |
| stock_kv | 14 | +0.5% [+0.0, +1.6] | +0.0% [+0.0, +0.0] | -25.1% [-30.2, -20.5] | n/a | 0 | 1 | pass |
| fork_graph_overlap_128 | 14 | +3.5% [-10.2, +18.6] | +2.9% [-11.1, +18.7] | -23.2% [-35.4, -8.5] | -7.1% [-8.8, -5.4] | 7 | 7 | pass |
| fork_graph_serial_128 | 14 | +11.5% [-4.0, +28.8] | +10.9% [-4.9, +29.4] | -16.5% [-29.9, +0.1] | n/a | 4 | 7 | pass |
| stock_nocache | 14 | +34.3% [+27.1, +43.5] | +33.6% [+25.7, +43.2] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | pass |
| fork_graph_overlap_64 | 14 | +44.2% [+21.9, +71.3] | +43.5% [+21.6, +70.6] | +6.4% [-13.0, +30.7] | -10.6% [-12.5, -8.7] | 1 | 11 | pass |
| fork_graph_serial_64 | 14 | +61.0% [+35.0, +93.6] | +60.2% [+34.1, +94.1] | +18.8% [-4.4, +48.8] | n/a | 0 | 13 | pass |
| fork_tiled_fixed_256 | 14 | +112.1% [+68.6, +170.6] | +111.1% [+67.5, +170.2] | +57.2% [+19.4, +109.0] | n/a | 0 | 14 | FAIL |
| fork_overlap_256 | 14 | +119.7% [+76.3, +176.2] | +118.6% [+75.2, +176.8] | +62.3% [+25.4, +113.0] | +2.1% [+1.8, +2.4] | 0 | 14 | FAIL |
| fork_tiled_256 | 14 | +128.5% [+81.8, +190.5] | +127.2% [+82.6, +187.3] | +69.2% [+27.7, +121.9] | n/a | 0 | 14 | FAIL |
| fork_tiled_fixed_128 | 14 | +292.0% [+204.8, +410.1] | +289.9% [+200.9, +405.6] | +191.6% [+115.4, +298.0] | n/a | 0 | 14 | pass |
| fork_overlap_128 | 14 | +300.2% [+215.4, +418.7] | +298.1% [+212.1, +418.0] | +197.3% [+120.9, +300.7] | +1.9% [+1.8, +2.1] | 0 | 14 | pass |
| fork_tiled_128 | 14 | +316.4% [+227.4, +437.0] | +314.2% [+222.7, +438.2] | +206.6% [+130.5, +306.9] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +645.8% [+478.1, +876.3] | +641.8% [+474.1, +864.7] | +453.4% [+306.6, +641.2] | n/a | 0 | 14 | pass |
| fork_overlap_64 | 14 | +658.7% [+485.1, +890.2] | +654.7% [+487.6, +884.1] | +468.5% [+321.6, +667.0] | +1.5% [+1.3, +1.7] | 0 | 14 | pass |
| fork_tiled_64 | 14 | +680.3% [+505.2, +925.8] | +676.1% [+498.3, +926.0] | +477.2% [+328.6, +683.9] | n/a | 0 | 14 | pass |

### discovery (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_overlap_auto | 14 | -15.6% [-18.4, -12.9] | -15.6% [-18.5, -12.8] | -45.4% [-52.1, -37.5] | -0.1% [-0.2, +0.0] | 12 | 0 | pass |
| fork_graph_overlap_4096 | 14 | -15.5% [-18.4, -12.6] | -15.5% [-18.4, -12.5] | -45.2% [-51.9, -37.2] | -0.2% [-0.4, -0.0] | 12 | 0 | pass |
| fork_graph_serial_auto | 14 | -15.3% [-18.1, -12.3] | -15.3% [-18.2, -12.4] | -45.2% [-51.9, -37.3] | n/a | 11 | 0 | pass |
| fork_graph_serial_4096 | 14 | -15.2% [-18.2, -12.1] | -15.2% [-18.2, -12.2] | -44.9% [-51.9, -36.8] | n/a | 10 | 0 | pass |
| fork_tiled_fixed_auto | 14 | -14.7% [-17.3, -12.2] | -14.7% [-17.3, -12.1] | -44.8% [-51.5, -36.9] | n/a | 12 | 0 | pass |
| fork_overlap_auto | 14 | -14.5% [-17.1, -12.0] | -14.5% [-17.2, -12.0] | -44.5% [-51.0, -37.6] | -0.0% [-0.1, +0.0] | 11 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -14.1% [-16.8, -11.3] | -14.1% [-17.0, -11.2] | -44.3% [-51.1, -36.0] | n/a | 9 | 0 | pass |
| fork_overlap_4096 | 14 | -13.9% [-16.8, -11.1] | -13.9% [-16.8, -11.1] | -44.2% [-50.9, -36.1] | +0.0% [-0.1, +0.2] | 7 | 0 | pass |
| fork_graph_overlap_1024 | 14 | -13.8% [-17.2, -10.4] | -13.8% [-17.1, -10.4] | -44.2% [-50.9, -36.2] | -1.7% [-2.0, -1.4] | 7 | 0 | pass |
| fork_graph_serial_1024 | 14 | -12.2% [-15.7, -8.7] | -12.2% [-15.8, -8.7] | -43.0% [-49.7, -34.3] | n/a | 7 | 0 | pass |
| fork_overlap_1024 | 14 | -10.8% [-13.7, -8.0] | -10.8% [-13.8, -7.8] | -42.1% [-49.1, -34.3] | -0.6% [-1.6, +0.3] | 7 | 0 | pass |
| fork_tiled_fixed_1024 | 14 | -10.5% [-14.2, -7.1] | -10.5% [-14.0, -7.0] | -42.0% [-49.2, -34.3] | n/a | 7 | 0 | pass |
| fork_branchless | 14 | -9.6% [-10.8, -8.5] | -9.6% [-10.8, -8.5] | -41.3% [-47.8, -34.5] | n/a | 6 | 0 | pass |
| fork_allocator | 14 | -7.2% [-7.9, -6.4] | -7.2% [-7.9, -6.5] | -39.9% [-46.1, -33.2] | n/a | 0 | 0 | pass |
| fork_tiled_auto | 14 | -6.6% [-7.4, -5.8] | -6.6% [-7.4, -5.8] | -39.4% [-45.4, -32.8] | n/a | 0 | 0 | pass |
| fork_graph_overlap_256 | 14 | -6.1% [-10.0, -2.2] | -6.1% [-9.9, -2.1] | -39.2% [-47.3, -29.6] | -4.1% [-4.7, -3.6] | 6 | 1 | FAIL |
| fork_graph_serial_256 | 14 | -2.2% [-6.4, +2.1] | -2.2% [-6.4, +2.2] | -36.5% [-44.9, -26.4] | n/a | 4 | 4 | FAIL |
| stock_kv | 14 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -35.1% [-41.3, -28.4] | n/a | 0 | 0 | pass |
| fork_graph_overlap_128 | 14 | +2.6% [-2.0, +7.7] | +2.6% [-2.2, +7.6] | -33.3% [-42.2, -22.8] | -7.5% [-8.5, -6.4] | 0 | 5 | pass |
| fork_graph_serial_128 | 14 | +11.2% [+5.5, +17.2] | +11.2% [+5.7, +17.1] | -27.9% [-38.1, -15.8] | n/a | 0 | 7 | pass |
| fork_graph_overlap_64 | 14 | +20.8% [+14.3, +28.1] | +20.8% [+14.3, +28.3] | -21.7% [-32.8, -9.2] | -11.8% [-13.6, -9.9] | 0 | 13 | pass |
| fork_tiled_fixed_256 | 14 | +30.5% [+15.4, +49.7] | +30.5% [+14.5, +49.2] | -15.2% [-30.8, +3.7] | n/a | 0 | 11 | FAIL |
| fork_overlap_256 | 14 | +32.5% [+15.9, +52.3] | +32.5% [+15.6, +52.2] | -13.9% [-30.2, +5.5] | +1.3% [-0.1, +2.4] | 0 | 10 | FAIL |
| fork_graph_serial_64 | 14 | +36.7% [+27.6, +47.1] | +36.7% [+27.6, +47.3] | -11.4% [-24.8, +4.9] | n/a | 0 | 14 | pass |
| fork_tiled_256 | 14 | +49.6% [+33.8, +68.1] | +49.6% [+33.8, +67.7] | -3.0% [-19.6, +16.0] | n/a | 0 | 14 | FAIL |
| stock_nocache | 14 | +54.1% [+39.2, +70.9] | +54.1% [+39.6, +70.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_128 | 14 | +106.9% [+72.2, +148.2] | +106.9% [+71.4, +147.7] | +34.4% [+4.0, +72.8] | n/a | 0 | 14 | pass |
| fork_overlap_128 | 14 | +109.0% [+72.3, +152.0] | +109.0% [+70.5, +152.8] | +35.4% [+5.0, +75.7] | +1.2% [-0.4, +2.4] | 0 | 13 | pass |
| fork_tiled_128 | 14 | +128.9% [+94.1, +167.9] | +128.9% [+93.4, +168.2] | +48.1% [+16.0, +86.5] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +269.9% [+199.7, +346.7] | +269.9% [+201.1, +349.9] | +140.2% [+81.7, +214.8] | n/a | 0 | 14 | pass |
| fork_overlap_64 | 14 | +279.8% [+211.0, +361.6] | +279.8% [+210.4, +359.3] | +146.0% [+86.0, +220.3] | +2.5% [+2.0, +3.1] | 0 | 14 | pass |
| fork_tiled_64 | 14 | +296.3% [+224.9, +377.6] | +296.3% [+226.0, +375.1] | +157.7% [+99.6, +230.0] | n/a | 0 | 14 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| confirmation | auto | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_128 | 32 | 2 | 2.17e-02 | 0.9951 |
| confirmation | auto | fork_graph_overlap_256 | 32 | 0 | 1.47e-02 | 0.9995 |
| confirmation | auto | fork_graph_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_64 | 32 | 4 | 4.37e-02 | 0.9946 |
| confirmation | auto | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_128 | 32 | 2 | 2.17e-02 | 0.9951 |
| confirmation | auto | fork_graph_serial_256 | 32 | 0 | 1.47e-02 | 0.9995 |
| confirmation | auto | fork_graph_serial_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_64 | 32 | 4 | 4.37e-02 | 0.9946 |
| confirmation | auto | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_128 | 32 | 2 | 2.17e-02 | 0.9951 |
| confirmation | auto | fork_overlap_256 | 32 | 0 | 1.47e-02 | 0.9995 |
| confirmation | auto | fork_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_64 | 32 | 4 | 4.37e-02 | 0.9946 |
| confirmation | auto | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_128 | 32 | 2 | 2.17e-02 | 0.9951 |
| confirmation | auto | fork_tiled_256 | 32 | 0 | 1.47e-02 | 0.9995 |
| confirmation | auto | fork_tiled_64 | 32 | 4 | 4.37e-02 | 0.9946 |
| confirmation | auto | fork_tiled_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_128 | 32 | 2 | 2.17e-02 | 0.9951 |
| confirmation | auto | fork_tiled_fixed_256 | 32 | 0 | 1.47e-02 | 0.9995 |
| confirmation | auto | fork_tiled_fixed_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_64 | 32 | 4 | 4.37e-02 | 0.9946 |
| confirmation | auto | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_nocache | 32 | 0 | 5.07e-03 | 0.9985 |
| confirmation | fp32 | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_1024 | 32 | 0 | 1.02e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_128 | 32 | 0 | 3.40e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_256 | 32 | 0 | 2.38e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_64 | 32 | 0 | 3.56e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_1024 | 32 | 0 | 1.02e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_128 | 32 | 0 | 3.40e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_256 | 32 | 0 | 2.38e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_64 | 32 | 0 | 3.56e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_1024 | 32 | 0 | 1.02e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_128 | 32 | 0 | 3.40e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_256 | 32 | 0 | 2.38e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_64 | 32 | 0 | 3.56e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_128 | 32 | 0 | 3.40e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_256 | 32 | 0 | 2.38e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_64 | 32 | 0 | 3.56e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_1024 | 32 | 0 | 1.02e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_128 | 32 | 0 | 3.40e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_256 | 32 | 0 | 2.38e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_64 | 32 | 0 | 3.56e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_nocache | 32 | 0 | 3.28e-06 | 1.0000 |
| discovery | auto | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_128 | 28 | 0 | 2.00e-02 | 0.9995 |
| discovery | auto | fork_graph_overlap_256 | 28 | 4 | 7.45e-02 | 0.9976 |
| discovery | auto | fork_graph_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_64 | 28 | 0 | 2.00e-02 | 0.9990 |
| discovery | auto | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_128 | 28 | 0 | 2.00e-02 | 0.9995 |
| discovery | auto | fork_graph_serial_256 | 28 | 4 | 7.45e-02 | 0.9976 |
| discovery | auto | fork_graph_serial_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_64 | 28 | 0 | 2.00e-02 | 0.9990 |
| discovery | auto | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_128 | 28 | 0 | 2.00e-02 | 0.9995 |
| discovery | auto | fork_overlap_256 | 28 | 4 | 7.45e-02 | 0.9976 |
| discovery | auto | fork_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_64 | 28 | 0 | 2.00e-02 | 0.9990 |
| discovery | auto | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_128 | 28 | 0 | 2.00e-02 | 0.9995 |
| discovery | auto | fork_tiled_256 | 28 | 4 | 7.45e-02 | 0.9976 |
| discovery | auto | fork_tiled_64 | 28 | 0 | 2.00e-02 | 0.9990 |
| discovery | auto | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_128 | 28 | 0 | 2.00e-02 | 0.9995 |
| discovery | auto | fork_tiled_fixed_256 | 28 | 4 | 7.45e-02 | 0.9976 |
| discovery | auto | fork_tiled_fixed_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_64 | 28 | 0 | 2.00e-02 | 0.9990 |
| discovery | auto | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_nocache | 28 | 0 | 4.34e-03 | 0.9995 |
| discovery | fp32 | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_1024 | 28 | 0 | 1.26e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_128 | 28 | 0 | 2.98e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_256 | 28 | 0 | 3.23e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_64 | 28 | 0 | 3.08e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_1024 | 28 | 0 | 1.26e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_128 | 28 | 0 | 2.98e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_256 | 28 | 0 | 3.23e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_64 | 28 | 0 | 3.08e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_1024 | 28 | 0 | 1.26e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_128 | 28 | 0 | 2.98e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_256 | 28 | 0 | 3.23e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_64 | 28 | 0 | 3.08e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_128 | 28 | 0 | 2.98e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_256 | 28 | 0 | 3.23e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_64 | 28 | 0 | 3.08e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_1024 | 28 | 0 | 1.26e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_128 | 28 | 0 | 2.98e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_256 | 28 | 0 | 3.23e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_64 | 28 | 0 | 3.08e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_nocache | 28 | 0 | 3.58e-06 | 1.0000 |

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.3 | -94.1% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 523.2 | -49.6% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 70.4 | -93.2% | 1.58 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.54 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.54 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.3 | -97.6% | 1.34 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 867.4 | -49.5% | 1.36 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 112.8 | -93.4% | 1.36 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.33 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.3 | +110.8% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_graph_overlap_128 | 155.8 | -96.2% | 1.61 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 539.6 | -86.9% | 1.58 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 155.8 | -96.2% | 1.59 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 4126.1 | +0.0% | 1.6 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_kv | 4126.1 | +0.0% | 1.6 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_nocache | 5269.4 | +27.7% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 165.2 | -97.6% | 1.36 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 883.3 | -87.1% | 1.37 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 165.2 | -97.6% | 1.38 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6861.3 | +0.0% | 1.36 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_kv | 6861.3 | +0.0% | 1.37 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_nocache | 8772.5 | +27.9% | 1.35 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.0 | -81.4% | 1.57 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 172.8 | -47.3% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.0 | -81.4% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.57 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.6% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 280.4 | -48.3% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.4 | -92.6% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 542.5 | +0.0% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 542.5 | +0.0% | 1.31 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.1 | +110.9% | 1.33 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.6 | -88.4% | 1.61 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 186.9 | -85.7% | 1.58 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.6 | -88.4% | 1.59 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1303.0 | +0.0% | 1.6 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_kv | 1303.0 | +0.0% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_nocache | 1667.1 | +27.9% | 1.57 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.5% | 1.37 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 293.6 | -86.5% | 1.36 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.5% | 1.36 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.6 | +0.0% | 1.38 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.6 | +0.0% | 1.33 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.3 | +27.8% | 1.34 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.1 | -43.9% | 1.56 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 61.1 | -43.9% | 1.55 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.1 | -43.9% | 1.57 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 108.9 | +0.0% | 1.55 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_kv | 108.9 | +0.0% | 1.54 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_nocache | 229.9 | +111.0% | 1.52 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 95.1 | -47.3% | 1.32 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 180.5 | +0.0% | 1.36 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_kv | 180.5 | +0.0% | 1.3 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_nocache | 382.2 | +111.7% | 1.31 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -65.4% | 1.56 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -65.4% | 1.55 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -65.4% | 1.56 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 434.7 | +0.0% | 1.58 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_kv | 434.7 | +0.0% | 1.53 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_nocache | 557.4 | +28.2% | 1.54 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.34 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 722.6 | +0.0% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 722.6 | +0.0% | 1.32 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.8% | 1.31 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -50.3% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 64.8 | -46.5% | 1.55 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -50.3% | 1.55 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 121.0 | +0.0% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_kv | 121.0 | +0.0% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_nocache | 254.6 | +110.4% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -80.0% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 104.4 | -48.0% | 1.32 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -80.0% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 200.6 | +0.0% | 1.32 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_kv | 200.6 | +0.0% | 1.3 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_nocache | 423.7 | +111.2% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -68.9% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -68.9% | 1.55 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -68.9% | 1.55 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 483.4 | +0.0% | 1.55 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_kv | 483.4 | +0.0% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_nocache | 617.1 | +27.6% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.5 | -80.0% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.5 | -80.0% | 1.35 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.5 | -80.0% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 802.4 | +0.0% | 1.34 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_kv | 802.4 | +0.0% | 1.3 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_nocache | 1026.6 | +27.9% | 1.32 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.3 | -78.4% | 1.56 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 149.1 | -46.7% | 1.56 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.3 | -78.4% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 279.4 | -0.1% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_kv | 279.8 | +0.0% | 1.56 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_nocache | 585.5 | +109.3% | 1.55 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.3 | -91.3% | 1.34 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 240.3 | -47.9% | 1.34 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.3 | -91.3% | 1.34 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 461.5 | +0.0% | 1.34 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_kv | 461.5 | +0.0% | 1.32 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_nocache | 974.9 | +111.3% | 1.35 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.3 | -86.4% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 161.3 | -85.5% | 1.58 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.3 | -86.4% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1110.0 | +0.0% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_kv | 1110.0 | +0.0% | 1.56 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_nocache | 1420.4 | +28.0% | 1.55 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 162.2 | -91.2% | 1.37 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 254.2 | -86.2% | 1.35 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 162.2 | -91.2% | 1.36 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1846.5 | +0.0% | 1.35 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_kv | 1846.5 | +0.0% | 1.33 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_nocache | 2360.4 | +27.8% | 1.33 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.2 | -81.9% | 1.58 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 173.5 | -48.7% | 1.58 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.2 | -81.9% | 1.61 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 338.1 | +0.0% | 1.58 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_kv | 338.1 | +0.0% | 1.56 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_nocache | 711.4 | +110.4% | 1.57 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.8% | 1.36 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 285.1 | -49.3% | 1.35 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 43.8 | -92.2% | 1.35 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 562.2 | +0.0% | 1.36 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_kv | 562.2 | +0.0% | 1.33 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_nocache | 1186.4 | +111.0% | 1.34 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.6 | -88.8% | 1.59 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 186.7 | -86.2% | 1.59 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.6 | -88.8% | 1.6 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1351.3 | +0.0% | 1.59 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_kv | 1351.3 | +0.0% | 1.56 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_nocache | 1725.1 | +27.7% | 1.57 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.8% | 1.37 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 298.3 | -86.7% | 1.39 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.8% | 1.39 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2246.9 | +0.0% | 1.36 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_kv | 2246.9 | +0.0% | 1.33 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_nocache | 2871.6 | +27.8% | 1.35 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -17.4% | 1.55 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -17.4% | 1.55 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -17.4% | 1.55 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 72.8 | +0.0% | 1.55 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_kv | 72.8 | +0.0% | 1.54 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_nocache | 153.1 | +110.5% | 1.52 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.6 | -66.3% | 1.34 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 64.2 | -46.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.6 | -66.3% | 1.32 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 120.3 | +0.0% | 1.33 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_kv | 120.3 | +0.0% | 1.3 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_nocache | 254.2 | +111.2% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -48.3% | 1.56 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -48.3% | 1.55 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -48.3% | 1.55 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 290.5 | +0.0% | 1.55 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_kv | 290.5 | +0.0% | 1.53 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_nocache | 370.2 | +27.4% | 1.52 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.3 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.32 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.2 | -68.9% | 1.58 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 101.0 | -47.8% | 1.57 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.2 | -68.9% | 1.59 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 193.4 | +0.0% | 1.57 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_kv | 193.4 | +0.0% | 1.55 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_nocache | 406.9 | +110.4% | 1.55 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -87.5% | 1.35 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 164.6 | -48.7% | 1.36 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -87.5% | 1.35 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 321.0 | +0.0% | 1.34 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_kv | 321.0 | +0.0% | 1.32 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_nocache | 678.1 | +111.3% | 1.33 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.9 | -80.5% | 1.62 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.9 | -80.5% | 1.58 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.9 | -80.5% | 1.59 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 773.3 | +0.0% | 1.58 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_kv | 773.3 | +0.0% | 1.55 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_nocache | 986.5 | +27.6% | 1.56 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.9 | -87.5% | 1.35 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 177.3 | -86.2% | 1.37 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.9 | -87.5% | 1.35 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1283.9 | +0.0% | 1.35 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_kv | 1283.9 | +0.0% | 1.33 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_nocache | 1641.5 | +27.9% | 1.34 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.4 | -82.6% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 185.3 | -47.4% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.4 | -82.6% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.55 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.56 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -93.1% | 1.37 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 300.4 | -48.4% | 1.38 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 42.3 | -92.7% | 1.38 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 582.2 | +0.0% | 1.35 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 582.2 | +0.0% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.1% | 1.33 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.7 | -89.2% | 1.59 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 197.8 | -85.9% | 1.6 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 152.7 | -89.1% | 1.59 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1399.5 | +0.0% | 1.59 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_kv | 1399.5 | +0.0% | 1.59 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_nocache | 1789.2 | +27.8% | 1.6 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.7 | -93.1% | 1.37 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 313.7 | -86.5% | 1.39 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.7 | -93.1% | 1.4 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2327.1 | +0.0% | 1.36 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_kv | 2327.1 | +0.0% | 1.34 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_nocache | 2974.2 | +27.8% | 1.35 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.1 | +0.0% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 61.1 | +0.0% | 1.56 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.1 | +0.0% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 61.6 | +0.8% | 1.56 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_kv | 61.1 | +0.0% | 1.52 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_nocache | 128.8 | +110.9% | 1.53 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.0 | -60.1% | 1.33 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 56.0 | -44.1% | 1.35 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.0 | -60.1% | 1.32 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 100.3 | +0.0% | 1.32 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_kv | 100.3 | +0.0% | 1.29 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_nocache | 211.8 | +111.2% | 1.31 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.2 | -37.8% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.2 | -37.8% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.2 | -37.8% | 1.56 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 241.5 | +0.0% | 1.56 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_kv | 241.5 | +0.0% | 1.55 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_nocache | 310.6 | +28.6% | 1.54 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -60.1% | 1.34 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -60.1% | 1.35 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -60.1% | 1.33 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 401.1 | +0.0% | 1.33 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_kv | 401.1 | +0.0% | 1.3 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_nocache | 512.7 | +27.8% | 1.31 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -30.8% | 1.56 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -30.8% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -30.8% | 1.57 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 87.7 | +1.0% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_kv | 86.8 | +0.0% | 1.52 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_nocache | 178.5 | +105.6% | 1.52 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -71.5% | 1.33 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 79.1 | -43.7% | 1.33 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -71.5% | 1.33 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 140.4 | +0.0% | 1.36 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_kv | 140.4 | +0.0% | 1.3 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_nocache | 296.6 | +111.2% | 1.3 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -55.6% | 1.56 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -55.6% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -55.6% | 1.56 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 338.6 | +0.0% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_kv | 338.6 | +0.0% | 1.53 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_nocache | 433.7 | +28.1% | 1.52 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -71.5% | 1.33 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -71.5% | 1.33 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -71.5% | 1.34 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 562.1 | +0.0% | 1.32 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_kv | 562.1 | +0.0% | 1.3 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_nocache | 717.8 | +27.7% | 1.31 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.9 | -91.7% | 1.58 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 378.3 | -48.8% | 1.58 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.9 | -91.7% | 1.58 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.57 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.57 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.55 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.7 | -96.6% | 1.35 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 620.9 | -49.3% | 1.35 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 83.0 | -93.2% | 1.37 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.35 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.32 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2585.3 | +111.3% | 1.33 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.1 | -94.8% | 1.62 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 393.3 | -86.6% | 1.63 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.1 | -94.8% | 1.61 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 2943.8 | +0.0% | 1.6 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_kv | 2943.8 | +0.0% | 1.57 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_nocache | 3757.1 | +27.6% | 1.58 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 163.7 | -96.7% | 1.38 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 635.7 | -87.0% | 1.37 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 163.7 | -96.7% | 1.38 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 4895.7 | +0.0% | 1.38 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_kv | 4895.7 | +0.0% | 1.36 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_nocache | 6256.2 | +27.8% | 1.36 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.2 | -61.5% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 79.9 | -48.9% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.2 | -61.5% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 156.9 | +0.5% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_kv | 156.2 | +0.0% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_nocache | 320.2 | +105.0% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -84.3% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 132.5 | -48.1% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -84.3% | 1.36 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 256.2 | +0.4% | 1.34 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_kv | 255.2 | +0.0% | 1.32 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_nocache | 530.6 | +108.0% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.7 | -75.1% | 1.6 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.7 | -75.1% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.7 | -75.1% | 1.57 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 604.3 | +0.0% | 1.6 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_kv | 604.3 | +0.0% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_nocache | 775.3 | +28.3% | 1.56 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.7 | -84.0% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.7 | -84.0% | 1.36 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.7 | -84.0% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1003.0 | +0.0% | 1.35 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_kv | 1003.0 | +0.0% | 1.32 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_nocache | 1287.8 | +28.4% | 1.33 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -26.5% | 1.58 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -26.5% | 1.55 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -26.5% | 1.55 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 81.8 | +0.0% | 1.55 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_kv | 81.8 | +0.0% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_nocache | 167.8 | +105.2% | 1.53 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -69.5% | 1.33 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 69.6 | -47.0% | 1.35 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -69.5% | 1.34 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 132.1 | +0.5% | 1.33 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_kv | 131.4 | +0.0% | 1.31 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_nocache | 275.4 | +109.6% | 1.31 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -52.2% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -52.2% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -52.2% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 314.6 | +0.0% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_kv | 314.6 | +0.0% | 1.55 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_nocache | 406.0 | +29.1% | 1.54 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -69.3% | 1.35 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -69.3% | 1.34 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -69.3% | 1.34 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 522.3 | +0.0% | 1.34 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_kv | 522.3 | +0.0% | 1.32 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_nocache | 671.5 | +28.6% | 1.32 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.3 | -93.3% | 1.58 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 463.8 | -49.4% | 1.6 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 62.8 | -93.1% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.5 | +0.0% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.2 | +0.0% | 1.54 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.1 | -97.3% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 766.4 | -49.5% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 99.7 | -93.4% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.32 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.34 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.6 | -95.8% | 1.6 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 479.1 | -86.8% | 1.62 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.6 | -95.8% | 1.59 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 3643.2 | +0.0% | 1.6 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_kv | 3643.2 | +0.0% | 1.58 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_nocache | 4653.8 | +27.7% | 1.6 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 164.6 | -97.3% | 1.37 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 782.7 | -87.1% | 1.38 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 164.6 | -97.3% | 1.37 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6058.8 | +0.0% | 1.37 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_kv | 6058.8 | +0.0% | 1.35 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_nocache | 7746.3 | +27.9% | 1.36 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
