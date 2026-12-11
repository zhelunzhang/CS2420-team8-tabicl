# tabicl-fast benchmark report

Tiers analysed: confirmation, discovery. Devices: NVIDIA H200. Fork commits: 0fae1a15bb3f. 3840 arm-session timings over 60 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -1.0% [-12.9, +12.9] vs fastest stock arm; 8 workloads at least 10% faster, 6 more than 5% slower; vs matched serial -11.2%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**
- `fork_graph_overlap_128`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency +1.8% [-5.3, +9.5] vs fastest stock arm; 6 workloads at least 10% faster, 7 more than 5% slower; vs matched serial -7.6%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -33.9% [-37.5, -29.6] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -21.8% [-25.7, -17.9] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

Arm chosen on discovery (lowest geometric-mean latency there): `fork_graph_serial_auto`. Its confirmation result:

- `fork_graph_serial_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -37.8% [-42.6, -32.1] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_graph_serial_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -23.3% [-27.9, -18.8] vs fastest stock arm; 16 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### confirmation

- H6 for `fork_overlap_T`: NOT SUPPORTED (64: +3.4%, 128: +3.8%, 256: +2.7%, 1024: +4.2%, 4096: +0.9%, auto: -0.2%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -13.8%, 128: -9.5%, 256: -5.6%, 1024: -1.5%, 4096: -0.1%, auto: +0.2%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 32 | +30.6% | +30.6% | -13.8% [-15.4, -12.3] |
| fork_graph_overlap | 128 | 128 | 32 | +0.4% | +0.4% | -9.5% [-10.9, -8.0] |
| fork_graph_overlap | 256 | 256 | 32 | -15.5% | -15.5% | -5.6% [-6.8, -4.4] |
| fork_graph_overlap | 1024 | 1024 | 32 | -27.7% | -27.7% | -1.5% [-2.0, -1.1] |
| fork_graph_overlap | 4096 | 3072 | 32 | -30.5% | -30.5% | -0.1% [-0.2, +0.1] |
| fork_graph_overlap | auto | 5120 | 32 | -30.8% | -30.8% | +0.2% [+0.1, +0.2] |
| fork_graph_serial | 64 | 64 | 32 | +51.5% | +51.5% | n/a |
| fork_graph_serial | 128 | 128 | 32 | +10.9% | +10.9% | n/a |
| fork_graph_serial | 256 | 256 | 32 | -10.4% | -10.4% | n/a |
| fork_graph_serial | 1024 | 1024 | 32 | -26.6% | -26.6% | n/a |
| fork_graph_serial | 4096 | 3072 | 32 | -30.4% | -30.4% | n/a |
| fork_graph_serial | auto | 5120 | 32 | -30.9% | -30.9% | n/a |
| fork_overlap | 64 | 64 | 32 | +522.2% | +522.2% | +3.4% [+3.3, +3.6] |
| fork_overlap | 128 | 128 | 32 | +231.8% | +231.8% | +3.8% [+3.6, +4.0] |
| fork_overlap | 256 | 256 | 32 | +93.1% | +93.1% | +2.7% [+1.7, +3.6] |
| fork_overlap | 1024 | 1024 | 32 | -5.2% | -5.2% | +4.2% [+2.4, +5.9] |
| fork_overlap | 4096 | 3072 | 32 | -25.9% | -25.9% | +0.9% [+0.2, +1.9] |
| fork_overlap | auto | 5120 | 32 | -28.0% | -28.0% | -0.2% [-0.4, +0.0] |
| fork_tiled | 64 | 64 | 32 | +541.2% | +541.2% | n/a |
| fork_tiled | 128 | 128 | 32 | +249.7% | +249.7% | n/a |
| fork_tiled | 256 | 256 | 32 | +107.1% | +107.1% | n/a |
| fork_tiled | auto | 5120 | 32 | -16.1% | -16.1% | n/a |
| fork_tiled_fixed | 64 | 64 | 32 | +500.6% | +500.6% | n/a |
| fork_tiled_fixed | 128 | 128 | 32 | +220.1% | +220.1% | n/a |
| fork_tiled_fixed | 256 | 256 | 32 | +87.9% | +87.9% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 32 | -9.4% | -9.4% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 32 | -26.5% | -26.5% | n/a |
| fork_tiled_fixed | auto | 5120 | 32 | -28.1% | -28.1% | n/a |

### discovery

- H6 for `fork_overlap_T`: NOT SUPPORTED (64: +3.6%, 128: +3.9%, 256: +3.9%, 1024: +5.1%, 4096: +0.7%, auto: -0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -14.0%, 128: -9.6%, 256: -5.4%, 1024: -1.3%, 4096: -0.3%, auto: -0.0%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 28 | +31.1% | +31.1% | -14.0% [-15.4, -12.5] |
| fork_graph_overlap | 128 | 128 | 28 | -1.4% | -1.4% | -9.6% [-11.0, -8.3] |
| fork_graph_overlap | 256 | 256 | 28 | -17.7% | -17.7% | -5.4% [-6.7, -4.3] |
| fork_graph_overlap | 1024 | 1024 | 28 | -29.4% | -29.4% | -1.3% [-1.8, -0.9] |
| fork_graph_overlap | 4096 | 3072 | 28 | -32.5% | -32.5% | -0.3% [-0.5, -0.1] |
| fork_graph_overlap | auto | 5120 | 28 | -32.6% | -32.6% | -0.0% [-0.2, +0.2] |
| fork_graph_serial | 64 | 64 | 28 | +52.4% | +52.4% | n/a |
| fork_graph_serial | 128 | 128 | 28 | +9.3% | +9.3% | n/a |
| fork_graph_serial | 256 | 256 | 28 | -12.8% | -12.8% | n/a |
| fork_graph_serial | 1024 | 1024 | 28 | -28.6% | -28.6% | n/a |
| fork_graph_serial | 4096 | 3072 | 28 | -32.3% | -32.3% | n/a |
| fork_graph_serial | auto | 5120 | 28 | -32.7% | -32.7% | n/a |
| fork_overlap | 64 | 64 | 28 | +565.7% | +565.7% | +3.6% [+3.5, +3.7] |
| fork_overlap | 128 | 128 | 28 | +254.5% | +254.5% | +3.9% [+3.7, +4.1] |
| fork_overlap | 256 | 256 | 28 | +100.4% | +100.4% | +3.9% [+3.2, +4.4] |
| fork_overlap | 1024 | 1024 | 28 | -7.2% | -7.2% | +5.1% [+3.1, +7.2] |
| fork_overlap | 4096 | 3072 | 28 | -28.2% | -28.2% | +0.7% [+0.2, +1.5] |
| fork_overlap | auto | 5120 | 28 | -29.7% | -29.7% | -0.1% [-0.3, +0.2] |
| fork_tiled | 64 | 64 | 28 | +585.1% | +585.1% | n/a |
| fork_tiled | 128 | 128 | 28 | +270.5% | +270.5% | n/a |
| fork_tiled | 256 | 256 | 28 | +114.5% | +114.5% | n/a |
| fork_tiled | auto | 5120 | 28 | -17.7% | -17.7% | n/a |
| fork_tiled_fixed | 64 | 64 | 28 | +542.6% | +542.6% | n/a |
| fork_tiled_fixed | 128 | 128 | 28 | +241.8% | +241.8% | n/a |
| fork_tiled_fixed | 256 | 256 | 28 | +93.1% | +93.1% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 28 | -11.9% | -11.9% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 28 | -28.6% | -28.6% | n/a |
| fork_tiled_fixed | auto | 5120 | 28 | -30.2% | -30.2% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### confirmation (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 16 | -37.8% [-42.6, -32.1] | -37.8% [-42.8, -32.5] | -52.3% [-56.3, -47.8] | n/a | 16 | 0 | pass |
| fork_graph_overlap_auto | 16 | -37.6% [-42.4, -32.3] | -37.6% [-42.4, -32.2] | -52.2% [-56.3, -47.7] | +0.2% [+0.0, +0.3] | 16 | 0 | pass |
| fork_graph_overlap_4096 | 16 | -37.4% [-42.4, -31.7] | -37.4% [-42.5, -31.7] | -52.1% [-56.2, -47.3] | -0.1% [-0.3, +0.1] | 16 | 0 | pass |
| fork_graph_serial_4096 | 16 | -37.3% [-42.2, -31.7] | -37.3% [-42.4, -31.7] | -52.0% [-56.1, -46.9] | n/a | 16 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -34.1% [-39.6, -28.0] | -34.1% [-39.7, -28.2] | -49.7% [-54.4, -44.5] | -2.0% [-2.8, -1.3] | 16 | 0 | pass |
| fork_overlap_auto | 16 | -33.9% [-37.6, -29.4] | -33.9% [-37.6, -29.8] | -49.6% [-53.0, -45.7] | -0.2% [-0.7, +0.1] | 16 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -33.9% [-37.5, -29.6] | -33.9% [-37.5, -29.6] | -49.4% [-52.8, -45.2] | n/a | 16 | 0 | pass |
| fork_graph_serial_1024 | 16 | -32.7% [-38.3, -26.7] | -32.7% [-38.4, -26.5] | -48.6% [-53.6, -43.1] | n/a | 16 | 0 | pass |
| fork_tiled_fixed_4096 | 16 | -31.9% [-35.7, -27.8] | -31.9% [-35.8, -27.7] | -48.5% [-52.3, -44.2] | n/a | 16 | 0 | pass |
| fork_overlap_4096 | 16 | -31.0% [-35.1, -26.6] | -31.0% [-34.9, -26.7] | -47.3% [-51.4, -42.7] | +1.8% [+0.4, +3.6] | 16 | 0 | pass |
| fork_branchless | 16 | -25.2% [-27.5, -22.5] | -25.2% [-27.6, -22.4] | -42.8% [-46.0, -39.4] | n/a | 16 | 0 | pass |
| fork_allocator | 16 | -23.3% [-25.6, -20.8] | -23.3% [-25.5, -20.8] | -41.2% [-44.3, -38.0] | n/a | 16 | 0 | pass |
| fork_tiled_auto | 16 | -22.1% [-24.1, -19.9] | -22.1% [-24.1, -19.9] | -40.5% [-43.5, -37.4] | n/a | 16 | 0 | pass |
| fork_graph_overlap_256 | 16 | -20.0% [-27.6, -11.7] | -20.0% [-27.5, -11.8] | -38.8% [-46.0, -30.5] | -6.9% [-8.8, -5.0] | 8 | 0 | pass |
| fork_graph_serial_256 | 16 | -13.9% [-23.2, -3.8] | -13.9% [-22.8, -3.8] | -34.3% [-42.6, -24.6] | n/a | 8 | 5 | pass |
| fork_tiled_fixed_1024 | 16 | -7.3% [-18.6, +6.8] | -7.3% [-18.8, +6.4] | -29.1% [-39.5, -16.3] | n/a | 9 | 5 | pass |
| fork_overlap_1024 | 16 | -1.7% [-13.4, +12.6] | -1.7% [-13.2, +12.8] | -25.4% [-35.9, -12.7] | +5.4% [+2.9, +8.0] | 10 | 5 | pass |
| fork_graph_overlap_128 | 16 | -1.0% [-12.9, +12.9] | -1.0% [-12.7, +12.9] | -24.2% [-35.1, -11.2] | -11.2% [-13.1, -9.3] | 8 | 6 | pass |
| stock_kv | 16 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -24.0% [-27.7, -21.0] | n/a | 0 | 0 | pass |
| fork_graph_serial_128 | 16 | +11.5% [-2.7, +29.4] | +11.5% [-3.4, +28.0] | -14.7% [-28.2, +1.5] | n/a | 8 | 8 | pass |
| stock_nocache | 16 | +31.6% [+26.5, +37.9] | +31.6% [+26.6, +37.8] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | FAIL |
| fork_graph_overlap_64 | 16 | +35.6% [+16.3, +59.2] | +35.6% [+16.1, +59.9] | +3.7% [-13.9, +25.7] | -15.1% [-17.1, -13.2] | 0 | 8 | pass |
| fork_graph_serial_64 | 16 | +59.5% [+35.1, +91.6] | +59.5% [+35.0, +91.0] | +22.0% [-0.3, +49.4] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_256 | 16 | +122.2% [+75.5, +186.0] | +122.2% [+75.1, +183.7] | +69.8% [+30.3, +123.0] | n/a | 0 | 16 | pass |
| fork_overlap_256 | 16 | +130.6% [+82.5, +196.9] | +130.6% [+80.9, +196.8] | +76.7% [+35.2, +133.6] | +3.8% [+3.6, +4.0] | 0 | 16 | pass |
| fork_tiled_256 | 16 | +140.8% [+92.0, +207.0] | +140.8% [+91.6, +207.5] | +84.0% [+42.4, +142.8] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_128 | 16 | +305.1% [+216.0, +428.9] | +305.1% [+214.2, +429.4] | +209.9% [+132.6, +310.7] | n/a | 0 | 16 | pass |
| fork_overlap_128 | 16 | +319.2% [+222.7, +447.3] | +319.2% [+222.1, +450.7] | +220.9% [+140.5, +331.6] | +3.5% [+3.4, +3.7] | 0 | 16 | pass |
| fork_tiled_128 | 16 | +332.5% [+232.5, +465.1] | +332.5% [+236.7, +465.8] | +230.2% [+148.2, +339.5] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_64 | 16 | +669.6% [+486.3, +908.7] | +669.6% [+492.7, +918.5] | +489.5% [+330.8, +702.5] | n/a | 0 | 16 | pass |
| fork_overlap_64 | 16 | +696.4% [+506.7, +955.9] | +696.4% [+508.4, +943.5] | +508.8% [+352.0, +728.1] | +3.2% [+3.1, +3.4] | 0 | 16 | pass |
| fork_tiled_64 | 16 | +712.2% [+523.8, +971.9] | +712.2% [+518.8, +975.6] | +521.3% [+363.0, +754.8] | n/a | 0 | 16 | pass |

### confirmation (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 16 | -23.3% [-27.9, -18.8] | -23.3% [-27.7, -18.9] | -48.2% [-53.7, -42.0] | n/a | 16 | 0 | pass |
| fork_graph_overlap_auto | 16 | -23.2% [-27.4, -18.7] | -23.2% [-27.7, -18.8] | -48.2% [-53.6, -42.0] | +0.1% [+0.0, +0.3] | 16 | 0 | pass |
| fork_graph_overlap_4096 | 16 | -22.9% [-27.3, -18.4] | -22.9% [-27.4, -18.5] | -47.9% [-53.5, -41.8] | -0.1% [-0.3, +0.1] | 16 | 0 | pass |
| fork_graph_serial_4096 | 16 | -22.8% [-27.5, -18.2] | -22.8% [-27.5, -18.2] | -47.8% [-53.4, -41.4] | n/a | 15 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -21.8% [-25.7, -17.9] | -21.8% [-25.8, -17.9] | -47.1% [-52.4, -41.0] | n/a | 16 | 0 | pass |
| fork_overlap_auto | 16 | -21.6% [-25.5, -17.8] | -21.6% [-25.4, -17.9] | -47.1% [-52.5, -41.2] | -0.1% [-0.2, +0.0] | 15 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -20.7% [-25.7, -15.6] | -20.7% [-25.7, -15.6] | -46.4% [-52.5, -39.4] | -1.0% [-1.2, -0.8] | 12 | 0 | pass |
| fork_tiled_fixed_4096 | 16 | -20.6% [-24.6, -16.5] | -20.6% [-24.6, -16.7] | -46.7% [-52.4, -40.5] | n/a | 14 | 0 | pass |
| fork_overlap_4096 | 16 | -20.5% [-24.6, -16.4] | -20.5% [-24.7, -16.5] | -46.4% [-52.1, -40.7] | +0.1% [-0.1, +0.2] | 15 | 0 | pass |
| fork_graph_serial_1024 | 16 | -19.9% [-25.0, -14.7] | -19.9% [-24.9, -14.7] | -45.8% [-52.0, -38.7] | n/a | 12 | 0 | pass |
| fork_branchless | 16 | -14.1% [-16.0, -12.3] | -14.1% [-16.0, -12.2] | -41.8% [-46.5, -36.9] | n/a | 14 | 0 | pass |
| fork_tiled_fixed_1024 | 16 | -11.5% [-17.0, -5.4] | -11.5% [-16.9, -5.3] | -40.2% [-47.3, -32.3] | n/a | 8 | 2 | pass |
| fork_graph_overlap_256 | 16 | -10.8% [-16.4, -4.9] | -10.8% [-16.4, -4.9] | -39.8% [-46.9, -31.5] | -4.3% [-5.3, -3.4] | 8 | 0 | pass |
| fork_allocator | 16 | -10.5% [-11.7, -9.5] | -10.5% [-11.6, -9.5] | -39.4% [-43.8, -34.9] | n/a | 8 | 0 | pass |
| fork_tiled_auto | 16 | -9.7% [-10.7, -8.8] | -9.7% [-10.6, -8.8] | -38.9% [-43.3, -34.4] | n/a | 4 | 0 | pass |
| fork_overlap_1024 | 16 | -8.6% [-13.8, -2.7] | -8.6% [-13.9, -2.9] | -38.5% [-45.3, -30.7] | +2.9% [+0.7, +5.4] | 6 | 3 | pass |
| fork_graph_serial_256 | 16 | -6.8% [-12.9, -0.2] | -6.8% [-13.1, -0.3] | -37.1% [-44.8, -28.2] | n/a | 7 | 4 | pass |
| stock_kv | 16 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -32.7% [-37.4, -27.8] | n/a | 0 | 0 | pass |
| fork_graph_overlap_128 | 16 | +1.8% [-5.3, +9.5] | +1.8% [-5.1, +9.5] | -31.1% [-39.6, -21.2] | -7.6% [-9.5, -5.8] | 6 | 7 | pass |
| fork_graph_serial_128 | 16 | +10.2% [+1.6, +20.4] | +10.2% [+1.8, +20.1] | -25.4% [-35.3, -13.5] | n/a | 0 | 8 | pass |
| fork_graph_overlap_64 | 16 | +25.8% [+15.1, +39.0] | +25.8% [+15.0, +38.9] | -15.0% [-27.2, -0.3] | -12.5% [-14.8, -10.1] | 0 | 14 | pass |
| fork_graph_serial_64 | 16 | +43.8% [+28.9, +61.8] | +43.8% [+29.1, +61.9] | -2.8% [-18.1, +16.1] | n/a | 0 | 16 | pass |
| stock_nocache | 16 | +48.5% [+38.8, +59.7] | +48.5% [+38.7, +59.9] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | FAIL |
| fork_tiled_fixed_256 | 16 | +58.9% [+33.2, +89.7] | +58.9% [+33.1, +90.9] | +7.2% [-14.9, +33.8] | n/a | 0 | 13 | pass |
| fork_overlap_256 | 16 | +61.7% [+33.4, +96.4] | +61.7% [+32.8, +96.2] | +9.5% [-13.7, +38.9] | +1.7% [-0.2, +3.4] | 0 | 12 | pass |
| fork_tiled_256 | 16 | +78.2% [+49.7, +112.1] | +78.2% [+50.2, +111.4] | +20.5% [-3.9, +48.8] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_128 | 16 | +152.9% [+93.4, +224.3] | +152.9% [+95.7, +222.7] | +71.1% [+26.7, +130.4] | n/a | 0 | 16 | pass |
| fork_overlap_128 | 16 | +162.6% [+103.2, +234.3] | +162.6% [+105.2, +235.0] | +78.3% [+32.9, +138.1] | +4.1% [+3.8, +4.4] | 0 | 16 | pass |
| fork_tiled_128 | 16 | +182.8% [+123.0, +252.3] | +182.8% [+125.8, +253.1] | +91.0% [+45.6, +150.2] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_64 | 16 | +368.7% [+263.4, +500.3] | +368.7% [+259.2, +501.9] | +217.2% [+134.1, +323.3] | n/a | 0 | 16 | pass |
| fork_overlap_64 | 16 | +386.1% [+272.9, +527.8] | +386.1% [+273.7, +525.1] | +229.1% [+142.0, +341.4] | +3.6% [+3.4, +3.8] | 0 | 16 | pass |
| fork_tiled_64 | 16 | +406.2% [+293.3, +548.8] | +406.2% [+293.6, +548.6] | +242.2% [+152.7, +357.1] | n/a | 0 | 16 | pass |

### discovery (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 14 | -39.4% [-43.9, -34.5] | -39.4% [-43.9, -34.3] | -52.6% [-56.7, -47.9] | n/a | 14 | 0 | pass |
| fork_graph_overlap_4096 | 14 | -39.2% [-44.1, -33.8] | -39.2% [-44.2, -33.9] | -52.4% [-56.8, -47.4] | -0.4% [-0.7, -0.1] | 14 | 0 | FAIL |
| fork_graph_overlap_auto | 14 | -39.2% [-43.8, -34.0] | -39.2% [-43.9, -34.1] | -52.7% [-56.8, -48.1] | +0.0% [-0.3, +0.3] | 14 | 0 | pass |
| fork_graph_serial_4096 | 14 | -38.8% [-43.8, -33.5] | -38.8% [-43.8, -33.3] | -52.3% [-56.7, -47.2] | n/a | 14 | 0 | FAIL |
| fork_graph_overlap_1024 | 14 | -35.9% [-41.1, -29.9] | -35.9% [-41.1, -29.9] | -50.1% [-55.2, -44.5] | -1.9% [-2.7, -1.2] | 14 | 0 | pass |
| fork_tiled_fixed_auto | 14 | -35.8% [-39.2, -31.7] | -35.8% [-39.2, -31.8] | -50.0% [-53.6, -46.0] | n/a | 14 | 0 | pass |
| fork_overlap_auto | 14 | -35.4% [-38.9, -31.6] | -35.4% [-38.8, -31.4] | -49.8% [-53.4, -46.0] | -0.1% [-0.5, +0.4] | 14 | 0 | pass |
| fork_graph_serial_1024 | 14 | -34.8% [-40.7, -28.6] | -34.8% [-40.6, -28.4] | -49.4% [-54.6, -43.6] | n/a | 14 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -33.9% [-37.8, -29.6] | -33.9% [-37.7, -29.6] | -49.1% [-53.1, -44.7] | n/a | 14 | 0 | FAIL |
| fork_overlap_4096 | 14 | -33.4% [-37.5, -28.7] | -33.4% [-37.5, -29.0] | -48.1% [-52.4, -43.7] | +1.2% [+0.1, +2.6] | 14 | 0 | FAIL |
| fork_branchless | 14 | -26.9% [-29.4, -23.8] | -26.9% [-29.5, -24.0] | -42.8% [-46.1, -39.6] | n/a | 14 | 0 | pass |
| fork_allocator | 14 | -24.6% [-27.0, -22.2] | -24.6% [-26.9, -22.1] | -41.0% [-44.0, -37.9] | n/a | 14 | 0 | pass |
| fork_tiled_auto | 14 | -23.7% [-25.8, -21.5] | -23.7% [-25.8, -21.5] | -40.5% [-43.3, -37.4] | n/a | 14 | 0 | pass |
| fork_graph_overlap_256 | 14 | -22.1% [-30.5, -12.8] | -22.1% [-30.2, -13.2] | -39.4% [-46.3, -30.1] | -7.5% [-9.2, -5.9] | 7 | 0 | pass |
| fork_graph_serial_256 | 14 | -15.7% [-25.5, -4.6] | -15.7% [-25.1, -4.4] | -34.4% [-43.2, -23.8] | n/a | 7 | 4 | pass |
| fork_tiled_fixed_1024 | 14 | -9.1% [-20.6, +5.0] | -9.1% [-20.5, +5.5] | -29.3% [-39.7, -16.2] | n/a | 8 | 4 | pass |
| fork_overlap_1024 | 14 | -2.5% [-14.2, +11.5] | -2.5% [-14.1, +11.8] | -24.7% [-35.5, -11.4] | +7.0% [+4.4, +9.9] | 8 | 4 | pass |
| fork_graph_overlap_128 | 14 | -2.3% [-15.0, +12.2] | -2.3% [-15.2, +12.2] | -23.7% [-35.0, -10.1] | -11.6% [-13.3, -10.0] | 7 | 7 | pass |
| stock_kv | 14 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -22.2% [-24.6, -20.0] | n/a | 0 | 0 | pass |
| fork_graph_serial_128 | 14 | +10.8% [-4.9, +28.6] | +10.8% [-5.2, +29.7] | -13.5% [-27.8, +4.1] | n/a | 7 | 7 | pass |
| stock_nocache | 14 | +28.5% [+25.1, +32.7] | +28.5% [+25.0, +32.7] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | FAIL |
| fork_graph_overlap_64 | 14 | +36.8% [+15.7, +62.6] | +36.8% [+16.6, +62.7] | +6.7% [-11.8, +30.1] | -15.2% [-17.0, -13.4] | 0 | 7 | pass |
| fork_graph_serial_64 | 14 | +61.2% [+34.3, +94.0] | +61.2% [+35.1, +95.4] | +25.8% [+1.9, +56.1] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_256 | 14 | +134.1% [+87.1, +197.6] | +134.1% [+88.4, +196.5] | +82.3% [+41.9, +137.2] | n/a | 0 | 14 | pass |
| fork_overlap_256 | 14 | +143.1% [+95.0, +205.7] | +143.1% [+94.3, +207.3] | +89.9% [+48.7, +146.2] | +4.1% [+3.7, +4.6] | 0 | 14 | pass |
| fork_tiled_256 | 14 | +154.1% [+104.2, +218.8] | +154.1% [+107.3, +217.0] | +98.1% [+54.3, +154.5] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_128 | 14 | +327.4% [+235.5, +452.3] | +327.4% [+233.9, +451.7] | +233.0% [+154.4, +345.6] | n/a | 0 | 14 | pass |
| fork_overlap_128 | 14 | +343.2% [+251.7, +471.7] | +343.2% [+248.7, +472.6] | +246.0% [+162.2, +355.6] | +3.8% [+3.6, +4.0] | 0 | 14 | pass |
| fork_tiled_128 | 14 | +356.6% [+260.3, +484.1] | +356.6% [+260.8, +486.2] | +255.8% [+173.8, +361.8] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +713.7% [+530.9, +961.0] | +713.7% [+533.8, +954.0] | +534.2% [+376.6, +741.9] | n/a | 0 | 14 | pass |
| fork_overlap_64 | 14 | +741.7% [+549.0, +993.6] | +741.7% [+555.9, +991.3] | +556.4% [+395.6, +779.7] | +3.4% [+3.3, +3.5] | 0 | 14 | pass |
| fork_tiled_64 | 14 | +759.8% [+570.9, +1024.0] | +759.8% [+567.5, +1024.7] | +570.0% [+404.5, +794.2] | n/a | 0 | 14 | pass |

### discovery (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 14 | -25.3% [-29.9, -20.4] | -25.3% [-29.9, -20.7] | -48.7% [-54.4, -42.2] | n/a | 14 | 0 | pass |
| fork_graph_overlap_auto | 14 | -25.2% [-29.9, -20.6] | -25.2% [-29.8, -20.5] | -48.9% [-54.7, -42.3] | -0.0% [-0.2, +0.1] | 14 | 0 | pass |
| fork_graph_overlap_4096 | 14 | -25.0% [-29.8, -20.2] | -25.0% [-29.8, -20.1] | -48.5% [-54.6, -41.8] | -0.2% [-0.5, +0.1] | 14 | 0 | FAIL |
| fork_graph_serial_4096 | 14 | -25.0% [-29.7, -20.0] | -25.0% [-29.6, -20.3] | -48.5% [-54.7, -41.6] | n/a | 14 | 0 | FAIL |
| fork_tiled_fixed_auto | 14 | -24.1% [-28.4, -19.8] | -24.1% [-28.4, -19.7] | -47.8% [-53.6, -41.1] | n/a | 14 | 0 | pass |
| fork_overlap_auto | 14 | -23.5% [-27.8, -19.2] | -23.5% [-27.9, -19.1] | -47.8% [-53.5, -41.9] | -0.1% [-0.4, +0.2] | 14 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -22.8% [-27.1, -18.5] | -22.8% [-27.3, -18.3] | -47.6% [-53.7, -40.8] | n/a | 14 | 0 | FAIL |
| fork_overlap_4096 | 14 | -22.6% [-27.2, -18.0] | -22.6% [-27.1, -18.0] | -47.1% [-53.1, -40.3] | +0.3% [+0.0, +0.6] | 14 | 0 | FAIL |
| fork_graph_overlap_1024 | 14 | -22.2% [-27.8, -16.5] | -22.2% [-27.6, -16.4] | -46.6% [-52.7, -39.7] | -0.7% [-1.0, -0.5] | 11 | 0 | pass |
| fork_graph_serial_1024 | 14 | -21.7% [-27.3, -15.7] | -21.7% [-27.5, -15.9] | -46.3% [-52.3, -38.6] | n/a | 11 | 0 | pass |
| fork_branchless | 14 | -15.7% [-18.0, -13.4] | -15.7% [-18.1, -13.4] | -42.3% [-47.3, -37.2] | n/a | 13 | 0 | pass |
| fork_tiled_fixed_1024 | 14 | -14.7% [-20.7, -8.2] | -14.7% [-20.7, -8.4] | -41.7% [-48.6, -33.8] | n/a | 7 | 1 | pass |
| fork_graph_overlap_256 | 14 | -13.0% [-19.4, -6.3] | -13.0% [-19.4, -6.0] | -40.5% [-48.4, -31.2] | -3.3% [-4.2, -2.5] | 7 | 0 | pass |
| fork_allocator | 14 | -12.1% [-13.4, -10.8] | -12.1% [-13.4, -10.8] | -39.8% [-44.3, -35.1] | n/a | 11 | 0 | pass |
| fork_overlap_1024 | 14 | -11.7% [-16.8, -5.9] | -11.7% [-16.8, -5.7] | -39.9% [-46.7, -32.5] | +3.3% [+0.6, +6.2] | 7 | 1 | pass |
| fork_tiled_auto | 14 | -11.3% [-12.5, -10.2] | -11.3% [-12.5, -10.2] | -39.1% [-43.3, -34.7] | n/a | 9 | 0 | pass |
| fork_graph_serial_256 | 14 | -9.8% [-16.4, -2.7] | -9.8% [-16.6, -2.5] | -38.2% [-46.1, -28.7] | n/a | 7 | 3 | pass |
| fork_graph_overlap_128 | 14 | -0.5% [-8.3, +7.9] | -0.5% [-8.3, +8.2] | -31.6% [-40.6, -21.2] | -7.6% [-9.1, -5.9] | 7 | 6 | pass |
| stock_kv | 14 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -31.6% [-35.9, -27.1] | n/a | 0 | 0 | pass |
| fork_graph_serial_128 | 14 | +7.9% [-1.8, +18.3] | +7.9% [-1.4, +18.1] | -26.2% [-36.6, -13.9] | n/a | 2 | 7 | pass |
| fork_graph_overlap_64 | 14 | +25.8% [+14.2, +39.0] | +25.8% [+14.3, +39.3] | -13.6% [-26.2, +0.6] | -12.8% [-14.9, -10.6] | 0 | 12 | pass |
| fork_graph_serial_64 | 14 | +44.1% [+28.8, +62.0] | +44.1% [+28.4, +62.5] | -1.1% [-16.5, +18.1] | n/a | 0 | 13 | pass |
| stock_nocache | 14 | +46.1% [+36.9, +56.3] | +46.1% [+37.2, +56.2] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | FAIL |
| fork_tiled_fixed_256 | 14 | +59.2% [+34.9, +89.7] | +59.2% [+33.7, +88.3] | +8.9% [-12.0, +34.7] | n/a | 1 | 12 | pass |
| fork_overlap_256 | 14 | +65.3% [+38.7, +96.6] | +65.3% [+39.0, +95.9] | +13.4% [-8.5, +39.5] | +3.6% [+2.3, +4.6] | 0 | 12 | pass |
| fork_tiled_256 | 14 | +81.1% [+55.7, +111.0] | +81.1% [+56.5, +110.7] | +24.1% [+2.0, +50.0] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_128 | 14 | +173.4% [+125.6, +231.8] | +173.4% [+124.7, +231.6] | +87.4% [+46.8, +140.1] | n/a | 0 | 14 | pass |
| fork_overlap_128 | 14 | +183.5% [+135.8, +243.3] | +183.5% [+131.8, +243.8] | +95.1% [+54.5, +149.6] | +3.9% [+3.6, +4.3] | 0 | 14 | pass |
| fork_tiled_128 | 14 | +200.6% [+151.2, +257.5] | +200.6% [+150.6, +257.2] | +106.2% [+63.0, +158.3] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +407.5% [+313.4, +518.3] | +407.5% [+317.3, +522.1] | +248.8% [+171.2, +348.6] | n/a | 0 | 14 | pass |
| fork_overlap_64 | 14 | +426.6% [+328.8, +544.4] | +426.6% [+328.8, +542.6] | +262.0% [+180.1, +363.0] | +3.8% [+3.6, +3.9] | 0 | 14 | pass |
| fork_tiled_64 | 14 | +445.9% [+345.5, +568.6] | +445.9% [+343.1, +560.6] | +273.9% [+193.0, +374.7] | n/a | 0 | 14 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| confirmation | auto | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_1024 | 32 | 0 | 4.78e-03 | 0.9998 |
| confirmation | auto | fork_graph_overlap_128 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_graph_overlap_256 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_graph_overlap_4096 | 32 | 0 | 6.93e-03 | 1.0000 |
| confirmation | auto | fork_graph_overlap_64 | 32 | 0 | 4.78e-03 | 1.0000 |
| confirmation | auto | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_1024 | 32 | 0 | 4.78e-03 | 0.9998 |
| confirmation | auto | fork_graph_serial_128 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_graph_serial_256 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_graph_serial_4096 | 32 | 0 | 6.93e-03 | 1.0000 |
| confirmation | auto | fork_graph_serial_64 | 32 | 0 | 4.78e-03 | 1.0000 |
| confirmation | auto | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_1024 | 32 | 0 | 4.78e-03 | 0.9998 |
| confirmation | auto | fork_overlap_128 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_overlap_256 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_overlap_4096 | 32 | 0 | 6.93e-03 | 1.0000 |
| confirmation | auto | fork_overlap_64 | 32 | 0 | 4.78e-03 | 1.0000 |
| confirmation | auto | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_128 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_tiled_256 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_tiled_64 | 32 | 0 | 4.78e-03 | 1.0000 |
| confirmation | auto | fork_tiled_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_1024 | 32 | 0 | 4.78e-03 | 0.9998 |
| confirmation | auto | fork_tiled_fixed_128 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_tiled_fixed_256 | 32 | 0 | 4.78e-03 | 0.9999 |
| confirmation | auto | fork_tiled_fixed_4096 | 32 | 0 | 6.93e-03 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_64 | 32 | 0 | 4.78e-03 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_nocache | 32 | 4 | 3.51e-02 | 0.9949 |
| confirmation | fp32 | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_128 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_256 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_64 | 32 | 0 | 4.47e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_128 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_256 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_64 | 32 | 0 | 4.47e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_128 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_256 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_64 | 32 | 0 | 4.47e-06 | 1.0000 |
| confirmation | fp32 | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_128 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_256 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_64 | 32 | 0 | 4.47e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_128 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_256 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_64 | 32 | 0 | 4.47e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_nocache | 32 | 0 | 7.45e-06 | 1.0000 |
| discovery | auto | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_1024 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_overlap_128 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_overlap_256 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_overlap_4096 | 28 | 2 | 6.86e-02 | 0.9999 |
| discovery | auto | fork_graph_overlap_64 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_1024 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_serial_128 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_serial_256 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_serial_4096 | 28 | 2 | 6.86e-02 | 0.9999 |
| discovery | auto | fork_graph_serial_64 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_1024 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_overlap_128 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_overlap_256 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_overlap_4096 | 28 | 2 | 6.86e-02 | 0.9999 |
| discovery | auto | fork_overlap_64 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_128 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_256 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_64 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_1024 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_fixed_128 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_fixed_256 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_fixed_4096 | 28 | 2 | 6.86e-02 | 0.9999 |
| discovery | auto | fork_tiled_fixed_64 | 28 | 0 | 1.66e-02 | 0.9995 |
| discovery | auto | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_nocache | 28 | 4 | 4.02e-01 | 0.9847 |
| discovery | fp32 | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_128 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_256 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_64 | 28 | 0 | 5.30e-06 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_128 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_256 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_64 | 28 | 0 | 5.30e-06 | 1.0000 |
| discovery | fp32 | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_128 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_256 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_64 | 28 | 0 | 5.30e-06 | 1.0000 |
| discovery | fp32 | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_128 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_256 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_64 | 28 | 0 | 5.30e-06 | 1.0000 |
| discovery | fp32 | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_128 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_256 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_64 | 28 | 0 | 5.30e-06 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_nocache | 28 | 0 | 7.87e-06 | 1.0000 |

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.3 | -94.1% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 523.2 | -49.6% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 70.4 | -93.2% | 1.58 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.55 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.54 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.53 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.3 | -97.6% | 1.41 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 867.4 | -49.6% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 112.4 | -93.5% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.4 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.4 | +110.8% | 1.39 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_graph_overlap_128 | 155.7 | -96.2% | 1.58 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 539.6 | -86.9% | 1.6 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 155.7 | -96.2% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 4126.1 | +0.0% | 1.57 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_kv | 4126.1 | +0.0% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_nocache | 5269.4 | +27.7% | 1.54 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 165.2 | -97.6% | 1.45 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 883.3 | -87.1% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 165.2 | -97.6% | 1.42 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6861.3 | +0.0% | 1.43 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_kv | 6861.3 | +0.0% | 1.42 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_nocache | 8771.9 | +27.8% | 1.41 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.4 | -81.6% | 1.6 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 173.2 | -47.2% | 1.61 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.4 | -81.6% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.56 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.52 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.5% | 1.42 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 278.4 | -48.6% | 1.43 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.4 | -92.5% | 1.41 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 541.7 | +0.0% | 1.42 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 541.7 | +0.0% | 1.39 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.6 | +111.3% | 1.42 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.9 | -88.3% | 1.59 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 185.9 | -85.7% | 1.59 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.9 | -88.3% | 1.59 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1303.3 | +0.0% | 1.58 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_kv | 1303.3 | +0.0% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_nocache | 1666.0 | +27.8% | 1.57 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.9 | -92.5% | 1.46 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 291.9 | -86.5% | 1.44 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.9 | -92.5% | 1.44 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.9 | +0.0% | 1.45 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.9 | +0.0% | 1.41 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.5 | +27.8% | 1.44 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.8 | -44.7% | 1.59 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.8 | -44.7% | 1.56 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.8 | -44.7% | 1.56 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 108.9 | -0.8% | 1.58 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_kv | 109.8 | +0.0% | 1.52 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_nocache | 229.3 | +108.9% | 1.54 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.6 | -77.5% | 1.4 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 95.6 | -47.0% | 1.4 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.6 | -77.5% | 1.4 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 180.5 | +0.0% | 1.4 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_kv | 180.5 | +0.0% | 1.36 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_nocache | 381.3 | +111.2% | 1.38 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -65.4% | 1.57 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -65.4% | 1.56 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -65.4% | 1.56 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 434.5 | +0.0% | 1.56 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_kv | 434.5 | +0.0% | 1.52 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_nocache | 558.3 | +28.5% | 1.55 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 723.1 | +0.0% | 1.4 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 723.1 | +0.0% | 1.39 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.7% | 1.37 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.6 | -49.9% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 65.7 | -45.7% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.6 | -49.9% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 121.0 | +0.0% | 1.58 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_kv | 121.0 | +0.0% | 1.54 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_nocache | 254.6 | +110.4% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.1 | -79.5% | 1.4 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 105.4 | -47.5% | 1.4 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 41.1 | -79.5% | 1.4 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 200.6 | +0.0% | 1.42 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_kv | 200.6 | +0.0% | 1.36 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_nocache | 423.7 | +111.2% | 1.39 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -68.8% | 1.57 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -68.8% | 1.57 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -68.8% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 482.8 | +0.0% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_kv | 482.8 | +0.0% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_nocache | 617.4 | +27.9% | 1.56 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.5 | -80.0% | 1.43 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.5 | -80.0% | 1.41 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.5 | -80.0% | 1.4 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 802.4 | +0.0% | 1.4 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_kv | 802.4 | +0.0% | 1.38 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_nocache | 1026.6 | +27.9% | 1.37 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.3 | -78.4% | 1.61 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 148.3 | -47.0% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.3 | -78.4% | 1.56 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 279.4 | -0.1% | 1.55 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_kv | 279.8 | +0.0% | 1.52 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_nocache | 585.5 | +109.3% | 1.54 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.3 | -91.3% | 1.44 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 240.3 | -47.9% | 1.41 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.3 | -91.3% | 1.42 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 461.5 | +0.0% | 1.42 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_kv | 461.5 | +0.0% | 1.41 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_nocache | 974.6 | +111.2% | 1.39 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.3 | -86.4% | 1.57 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 161.1 | -85.5% | 1.59 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.3 | -86.4% | 1.58 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1110.8 | +0.0% | 1.58 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_kv | 1110.8 | +0.0% | 1.54 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_nocache | 1419.7 | +27.8% | 1.54 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.3 | -91.3% | 1.43 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 253.3 | -86.3% | 1.43 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.3 | -91.3% | 1.42 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1845.6 | +0.0% | 1.42 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_kv | 1845.6 | +0.0% | 1.39 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_nocache | 2358.8 | +27.8% | 1.39 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.4 | -82.1% | 1.57 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 173.5 | -48.7% | 1.59 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.4 | -82.1% | 1.57 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 338.1 | +0.0% | 1.57 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_kv | 338.1 | +0.0% | 1.54 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_nocache | 711.4 | +110.4% | 1.53 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.8% | 1.43 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 285.1 | -49.3% | 1.43 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.5 | -92.8% | 1.43 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 561.7 | +0.0% | 1.44 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_kv | 561.7 | +0.0% | 1.38 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_nocache | 1186.4 | +111.2% | 1.39 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.6 | -88.8% | 1.57 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 186.7 | -86.2% | 1.58 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.6 | -88.8% | 1.56 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1351.3 | +0.0% | 1.62 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_kv | 1351.3 | +0.0% | 1.54 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_nocache | 1724.6 | +27.6% | 1.56 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 162.5 | -92.8% | 1.45 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 299.2 | -86.7% | 1.42 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 162.5 | -92.8% | 1.45 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2248.6 | +0.0% | 1.44 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_kv | 2248.6 | +0.0% | 1.4 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_nocache | 2871.6 | +27.7% | 1.41 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -17.4% | 1.57 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -17.4% | 1.56 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -17.4% | 1.56 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 72.8 | +0.0% | 1.56 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_kv | 72.8 | +0.0% | 1.52 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_nocache | 153.1 | +110.5% | 1.53 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -66.7% | 1.41 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 64.2 | -46.7% | 1.38 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -66.7% | 1.41 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 120.3 | +0.0% | 1.38 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_kv | 120.3 | +0.0% | 1.38 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_nocache | 254.2 | +111.2% | 1.37 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -48.1% | 1.59 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -48.1% | 1.58 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -48.1% | 1.56 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 289.8 | +0.0% | 1.58 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_kv | 289.8 | +0.0% | 1.52 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_nocache | 370.2 | +27.7% | 1.52 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.43 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.42 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.42 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.42 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.37 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.37 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.2 | -68.3% | 1.59 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 101.0 | -47.8% | 1.58 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.2 | -68.3% | 1.57 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 193.4 | +0.0% | 1.57 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_kv | 193.4 | +0.0% | 1.54 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_nocache | 407.1 | +110.5% | 1.55 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -87.5% | 1.43 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 164.6 | -48.7% | 1.43 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -87.5% | 1.43 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 321.0 | +0.0% | 1.45 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_kv | 321.0 | +0.0% | 1.42 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_nocache | 678.1 | +111.3% | 1.4 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.9 | -80.5% | 1.58 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.9 | -80.5% | 1.57 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.9 | -80.5% | 1.61 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 773.3 | +0.0% | 1.58 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_kv | 773.3 | +0.0% | 1.54 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_nocache | 986.1 | +27.5% | 1.57 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.9 | -87.5% | 1.45 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 177.3 | -86.2% | 1.46 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.9 | -87.5% | 1.46 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1283.9 | +0.0% | 1.44 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_kv | 1283.9 | +0.0% | 1.42 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_nocache | 1640.9 | +27.8% | 1.42 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.4 | -82.8% | 1.58 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 185.3 | -47.4% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.4 | -82.8% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.57 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.54 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.55 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -93.1% | 1.43 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 300.4 | -48.4% | 1.44 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 44.1 | -92.4% | 1.46 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 581.8 | +0.0% | 1.43 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 581.8 | +0.0% | 1.43 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.2% | 1.41 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_graph_overlap_128 | 152.0 | -89.1% | 1.58 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 197.8 | -85.9% | 1.58 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 152.0 | -89.1% | 1.58 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1399.5 | +0.0% | 1.58 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_kv | 1399.5 | +0.0% | 1.57 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_nocache | 1789.1 | +27.8% | 1.55 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.7 | -93.1% | 1.44 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 313.7 | -86.5% | 1.44 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.7 | -93.1% | 1.44 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2327.1 | +0.0% | 1.44 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_kv | 2327.1 | +0.0% | 1.41 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_nocache | 2974.2 | +27.8% | 1.41 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -1.0% | 1.57 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -1.0% | 1.6 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -1.0% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 60.7 | +0.0% | 1.55 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_kv | 60.7 | +0.0% | 1.52 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_nocache | 128.8 | +112.2% | 1.54 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.0 | -59.5% | 1.41 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 57.0 | -43.7% | 1.4 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 41.0 | -59.5% | 1.43 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 101.3 | +0.0% | 1.39 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_kv | 101.3 | +0.0% | 1.37 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_nocache | 212.8 | +110.1% | 1.37 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.2 | -37.8% | 1.57 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.2 | -37.8% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.2 | -37.8% | 1.56 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 241.5 | +0.0% | 1.58 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_kv | 241.5 | +0.0% | 1.53 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_nocache | 310.6 | +28.6% | 1.52 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -60.1% | 1.41 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -60.1% | 1.4 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -60.1% | 1.41 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 401.1 | +0.0% | 1.4 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_kv | 401.1 | +0.0% | 1.37 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_nocache | 512.7 | +27.8% | 1.38 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -30.7% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -30.7% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -30.7% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 85.8 | -1.0% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_kv | 86.7 | +0.0% | 1.51 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_nocache | 179.2 | +106.8% | 1.52 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -71.5% | 1.42 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 81.1 | -42.3% | 1.44 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -71.5% | 1.43 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 140.4 | +0.0% | 1.41 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_kv | 140.4 | +0.0% | 1.37 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_nocache | 296.6 | +111.2% | 1.37 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -55.5% | 1.57 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -55.5% | 1.56 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -55.5% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 338.0 | +0.0% | 1.55 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_kv | 338.0 | +0.0% | 1.51 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_nocache | 433.9 | +28.4% | 1.52 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -71.5% | 1.42 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -71.5% | 1.4 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -71.5% | 1.41 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 562.3 | +0.0% | 1.4 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_kv | 562.3 | +0.0% | 1.37 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_nocache | 717.8 | +27.6% | 1.37 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.9 | -91.7% | 1.57 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 378.3 | -48.8% | 1.58 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.9 | -91.7% | 1.59 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.57 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.53 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.9 | -96.7% | 1.44 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 620.9 | -49.3% | 1.43 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 84.2 | -93.1% | 1.43 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.43 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.4 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2584.8 | +111.2% | 1.41 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.0 | -94.8% | 1.6 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 393.3 | -86.6% | 1.58 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.0 | -94.8% | 1.58 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 2943.8 | +0.0% | 1.6 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_kv | 2943.8 | +0.0% | 1.54 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_nocache | 3757.1 | +27.6% | 1.56 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 164.0 | -96.6% | 1.44 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 636.0 | -87.0% | 1.46 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 164.0 | -96.6% | 1.45 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 4895.4 | +0.0% | 1.45 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_kv | 4895.4 | +0.0% | 1.42 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_nocache | 6256.2 | +27.8% | 1.42 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.5 | -61.3% | 1.61 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 79.9 | -48.8% | 1.58 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.5 | -61.3% | 1.6 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 156.9 | +0.5% | 1.58 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_kv | 156.2 | +0.0% | 1.54 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_nocache | 320.1 | +105.0% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -84.3% | 1.45 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 132.5 | -48.1% | 1.44 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -84.3% | 1.43 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 256.2 | +0.4% | 1.46 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_kv | 255.2 | +0.0% | 1.4 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_nocache | 530.6 | +108.0% | 1.4 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.7 | -75.0% | 1.59 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.7 | -75.0% | 1.6 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.7 | -75.0% | 1.58 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 603.4 | +0.0% | 1.59 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_kv | 603.4 | +0.0% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_nocache | 775.3 | +28.5% | 1.55 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.7 | -84.0% | 1.43 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.7 | -84.0% | 1.46 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.7 | -84.0% | 1.45 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1003.0 | +0.0% | 1.44 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_kv | 1003.0 | +0.0% | 1.43 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_nocache | 1287.8 | +28.4% | 1.41 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -28.3% | 1.57 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -28.3% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -28.3% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 83.7 | -0.2% | 1.56 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_kv | 83.8 | +0.0% | 1.53 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_nocache | 167.5 | +99.9% | 1.54 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -69.7% | 1.43 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 69.6 | -47.4% | 1.4 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -69.7% | 1.44 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 133.1 | +0.5% | 1.41 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_kv | 132.4 | +0.0% | 1.37 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_nocache | 276.4 | +108.8% | 1.37 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -52.1% | 1.59 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -52.1% | 1.57 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -52.1% | 1.57 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 313.9 | +0.0% | 1.57 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_kv | 313.9 | +0.0% | 1.54 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_nocache | 406.9 | +29.6% | 1.55 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -69.3% | 1.43 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -69.3% | 1.43 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -69.3% | 1.42 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 522.3 | +0.0% | 1.4 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_kv | 522.3 | +0.0% | 1.38 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_nocache | 671.5 | +28.6% | 1.37 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.2 | -93.3% | 1.58 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 463.7 | -49.4% | 1.59 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 63.1 | -93.1% | 1.58 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.4 | +0.0% | 1.57 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.1 | +0.0% | 1.53 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.54 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.1 | -97.3% | 1.44 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 767.2 | -49.5% | 1.46 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 99.8 | -93.4% | 1.44 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.45 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.4 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.4 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.6 | -95.8% | 1.61 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 478.6 | -86.9% | 1.58 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.6 | -95.8% | 1.58 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 3644.0 | +0.0% | 1.58 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_kv | 3644.0 | +0.0% | 1.55 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_nocache | 4653.8 | +27.7% | 1.59 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 164.6 | -97.3% | 1.45 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 782.7 | -87.1% | 1.46 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 164.6 | -97.3% | 1.45 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6058.8 | +0.0% | 1.47 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_kv | 6058.8 | +0.0% | 1.44 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_nocache | 7746.3 | +27.9% | 1.43 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
