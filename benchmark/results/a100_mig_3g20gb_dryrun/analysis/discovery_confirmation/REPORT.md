# tabicl-fast benchmark report

Tiers analysed: confirmation, discovery. Devices: NVIDIA A100-SXM4-40GB MIG 3g.20gb. Fork commits: 0fae1a15bb3f. 3840 arm-session timings over 60 workloads.

Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm (`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is faster. Square brackets are 95% bootstrap intervals over workloads.

## Verdict against the pre-registered target

Primary arm (declared before any run): `fork_graph_overlap_128`.

- `fork_graph_overlap_128`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -8.6% [-14.6, -2.1] vs fastest stock arm; 8 workloads at least 10% faster, 3 more than 5% slower; vs matched serial -3.0%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**
- `fork_graph_overlap_128`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -5.0% [-8.7, -1.4] vs fastest stock arm; 4 workloads at least 10% faster, 1 more than 5% slower; vs matched serial -2.9%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): NOT MET.**

Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `fork_tiled_fixed_auto`.

- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -22.5% [-27.3, -17.3] vs fastest stock arm; 14 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_tiled_fixed_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -12.6% [-15.6, -9.7] vs fastest stock arm; 9 workloads at least 10% faster, 0 more than 5% slower; vs matched serial n/a; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

Arm chosen on discovery (lowest geometric-mean latency there): `fork_overlap_auto`. Its confirmation result:

- `fork_overlap_auto`, confirmation tier, confirmation data, auto, 1 view(s), 16 workloads: latency -23.0% [-27.8, -18.0] vs fastest stock arm; 14 workloads at least 10% faster, 0 more than 5% slower; vs matched serial -0.2%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**
- `fork_overlap_auto`, confirmation tier, confirmation data, fp32, 1 view(s), 16 workloads: latency -13.2% [-15.8, -10.6] vs fastest stock arm; 10 workloads at least 10% faster, 0 more than 5% slower; vs matched serial -0.0%; parity passed. **Target (>=10% faster, interval below 0, no >5% regression): MET.**

## Tile size (hypothesis H6)

Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and within 2% of zero at 4,096 rows.

### confirmation

- H6 for `fork_overlap_T`: NOT SUPPORTED (64: +0.8%, 128: +1.7%, 256: +0.6%, 1024: +0.6%, 4096: +0.9%, auto: -0.1%)
- H6 for `fork_graph_overlap_T`: SUPPORTED (64: -6.6%, 128: -3.0%, 256: +0.2%, 1024: +0.4%, 4096: +1.3%, auto: -1.2%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 32 | +6.6% | +6.6% | -6.6% [-7.9, -5.2] |
| fork_graph_overlap | 128 | 128 | 32 | -6.8% | -6.8% | -3.0% [-4.2, -1.6] |
| fork_graph_overlap | 256 | 256 | 32 | -11.8% | -11.8% | +0.2% [-1.5, +2.5] |
| fork_graph_overlap | 1024 | 1024 | 32 | -12.8% | -12.8% | +0.4% [+0.1, +0.8] |
| fork_graph_overlap | 4096 | 3072 | 32 | -5.2% | -5.2% | +1.3% [+0.1, +2.8] |
| fork_graph_overlap | auto | 5120 | 32 | -8.5% | -8.5% | -1.2% [-4.6, +1.4] |
| fork_graph_serial | 64 | 64 | 32 | +14.3% | +14.3% | n/a |
| fork_graph_serial | 128 | 128 | 32 | -4.1% | -4.1% | n/a |
| fork_graph_serial | 256 | 256 | 32 | -12.0% | -12.0% | n/a |
| fork_graph_serial | 1024 | 1024 | 32 | -13.5% | -13.5% | n/a |
| fork_graph_serial | 4096 | 3072 | 32 | -6.7% | -6.7% | n/a |
| fork_graph_serial | auto | 5120 | 32 | -6.8% | -6.8% | n/a |
| fork_overlap | 64 | 64 | 32 | +188.4% | +188.4% | +0.8% [-0.2, +1.6] |
| fork_overlap | 128 | 128 | 32 | +73.8% | +73.8% | +1.7% [+1.1, +2.2] |
| fork_overlap | 256 | 256 | 32 | +21.3% | +21.3% | +0.6% [-0.0, +1.2] |
| fork_overlap | 1024 | 1024 | 32 | -14.6% | -14.6% | +0.6% [-0.0, +1.3] |
| fork_overlap | 4096 | 3072 | 32 | -17.2% | -17.2% | +0.9% [+0.3, +1.7] |
| fork_overlap | auto | 5120 | 32 | -18.2% | -18.2% | -0.1% [-0.2, -0.0] |
| fork_tiled | 64 | 64 | 32 | +206.4% | +206.4% | n/a |
| fork_tiled | 128 | 128 | 32 | +88.2% | +88.2% | n/a |
| fork_tiled | 256 | 256 | 32 | +33.1% | +33.1% | n/a |
| fork_tiled | auto | 5120 | 32 | -8.8% | -8.8% | n/a |
| fork_tiled_fixed | 64 | 64 | 32 | +185.8% | +185.8% | n/a |
| fork_tiled_fixed | 128 | 128 | 32 | +70.7% | +70.7% | n/a |
| fork_tiled_fixed | 256 | 256 | 32 | +20.5% | +20.5% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 32 | -15.2% | -15.2% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 32 | -18.1% | -18.1% | n/a |
| fork_tiled_fixed | auto | 5120 | 32 | -17.7% | -17.7% | n/a |

### discovery

- H6 for `fork_overlap_T`: SUPPORTED (64: +1.9%, 128: +1.7%, 256: +0.7%, 1024: +0.3%, 4096: +0.9%, auto: -0.7%)
- H6 for `fork_graph_overlap_T`: NOT SUPPORTED (64: -7.3%, 128: -3.2%, 256: +0.3%, 1024: +1.4%, 4096: +4.2%, auto: +0.0%)

| family | tile | rows | workloads | fastest_stock | stock_kv | matched serial |
|---|---|---|---|---|---|---|
| fork_graph_overlap | 64 | 64 | 28 | +8.7% | +8.7% | -7.3% [-8.4, -6.2] |
| fork_graph_overlap | 128 | 128 | 28 | -5.6% | -5.6% | -3.2% [-4.5, -1.7] |
| fork_graph_overlap | 256 | 256 | 28 | -11.8% | -11.8% | +0.3% [-1.7, +3.0] |
| fork_graph_overlap | 1024 | 1024 | 28 | -13.8% | -13.8% | +1.4% [+0.1, +3.8] |
| fork_graph_overlap | 4096 | 3072 | 28 | -12.1% | -12.1% | +4.2% [+0.1, +11.0] |
| fork_graph_overlap | auto | 5120 | 28 | -12.4% | -12.4% | +0.0% [-0.0, +0.1] |
| fork_graph_serial | 64 | 64 | 28 | +17.8% | +17.8% | n/a |
| fork_graph_serial | 128 | 128 | 28 | -2.7% | -2.7% | n/a |
| fork_graph_serial | 256 | 256 | 28 | -11.9% | -11.9% | n/a |
| fork_graph_serial | 1024 | 1024 | 28 | -16.0% | -16.0% | n/a |
| fork_graph_serial | 4096 | 3072 | 28 | -16.0% | -16.0% | n/a |
| fork_graph_serial | auto | 5120 | 28 | -14.5% | -14.5% | n/a |
| fork_overlap | 64 | 64 | 28 | +218.2% | +218.2% | +1.9% [+1.5, +2.1] |
| fork_overlap | 128 | 128 | 28 | +85.2% | +85.2% | +1.7% [+1.2, +2.1] |
| fork_overlap | 256 | 256 | 28 | +22.2% | +22.2% | +0.7% [-0.1, +1.4] |
| fork_overlap | 1024 | 1024 | 28 | -14.6% | -14.6% | +0.3% [-0.2, +1.0] |
| fork_overlap | 4096 | 3072 | 28 | -16.0% | -16.0% | +0.9% [+0.2, +1.7] |
| fork_overlap | auto | 5120 | 28 | -17.3% | -17.3% | -0.7% [-1.8, -0.0] |
| fork_tiled | 64 | 64 | 28 | +234.0% | +234.0% | n/a |
| fork_tiled | 128 | 128 | 28 | +98.6% | +98.6% | n/a |
| fork_tiled | 256 | 256 | 28 | +32.8% | +32.8% | n/a |
| fork_tiled | auto | 5120 | 28 | -9.5% | -9.5% | n/a |
| fork_tiled_fixed | 64 | 64 | 28 | +212.4% | +212.4% | n/a |
| fork_tiled_fixed | 128 | 128 | 28 | +81.1% | +81.1% | n/a |
| fork_tiled_fixed | 256 | 256 | 28 | +20.9% | +20.9% | n/a |
| fork_tiled_fixed | 1024 | 1024 | 28 | -15.0% | -15.0% | n/a |
| fork_tiled_fixed | 4096 | 3072 | 28 | -16.8% | -16.8% | n/a |
| fork_tiled_fixed | auto | 5120 | 28 | -16.4% | -16.4% | n/a |

## Approximate arms: tied row attention

_The `approx` tier has not been run._

## All arms

### confirmation (confirmation data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_tiled_fixed_4096 | 16 | -23.0% [-27.6, -18.5] | -23.0% [-27.7, -18.5] | -46.9% [-52.4, -40.6] | n/a | 16 | 0 | pass |
| fork_overlap_auto | 16 | -23.0% [-27.8, -18.0] | -23.0% [-27.7, -18.3] | -46.9% [-52.7, -41.0] | -0.2% [-0.3, -0.1] | 14 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -22.5% [-27.3, -17.3] | -22.5% [-27.4, -17.5] | -46.6% [-52.3, -39.7] | n/a | 14 | 0 | pass |
| fork_overlap_4096 | 16 | -22.4% [-27.0, -17.6] | -22.4% [-27.0, -17.7] | -46.7% [-52.2, -40.2] | +0.6% [+0.1, +1.4] | 14 | 0 | pass |
| fork_graph_serial_1024 | 16 | -19.5% [-27.6, -8.3] | -19.5% [-27.8, -8.1] | -44.9% [-52.5, -35.3] | n/a | 14 | 2 | pass |
| fork_tiled_fixed_1024 | 16 | -18.8% [-23.8, -14.0] | -18.8% [-23.8, -14.1] | -44.0% [-50.1, -37.0] | n/a | 12 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -17.9% [-26.9, -5.6] | -17.9% [-26.9, -5.3] | -43.3% [-51.7, -31.8] | +1.1% [+0.6, +1.6] | 13 | 2 | pass |
| fork_overlap_1024 | 16 | -17.6% [-22.7, -12.8] | -17.6% [-22.4, -12.6] | -42.8% [-48.6, -36.2] | +1.6% [+0.6, +2.7] | 12 | 0 | pass |
| fork_graph_serial_256 | 16 | -16.7% [-22.0, -11.2] | -16.7% [-22.1, -11.2] | -42.9% [-49.3, -35.7] | n/a | 10 | 0 | pass |
| fork_graph_overlap_256 | 16 | -15.5% [-22.0, -8.0] | -15.5% [-21.8, -7.8] | -41.5% [-48.9, -32.1] | +1.6% [-1.7, +6.0] | 11 | 2 | pass |
| fork_graph_serial_auto | 16 | -14.0% [-27.9, +8.7] | -14.0% [-28.0, +7.1] | -39.7% [-52.1, -20.5] | n/a | 14 | 2 | pass |
| fork_graph_serial_4096 | 16 | -13.7% [-27.4, +9.2] | -13.7% [-27.7, +9.0] | -40.2% [-51.9, -21.3] | n/a | 14 | 2 | pass |
| fork_branchless | 16 | -13.5% [-16.2, -10.9] | -13.5% [-16.3, -10.7] | -40.4% [-45.5, -35.1] | n/a | 11 | 0 | pass |
| fork_graph_overlap_auto | 16 | -12.8% [-27.6, +11.6] | -12.8% [-27.8, +11.9] | -39.8% [-52.2, -20.9] | +1.5% [+0.1, +4.1] | 14 | 2 | pass |
| fork_graph_overlap_4096 | 16 | -11.7% [-27.5, +14.4] | -11.7% [-27.7, +13.5] | -39.1% [-52.1, -18.6] | +2.2% [+0.3, +5.0] | 14 | 2 | pass |
| fork_allocator | 16 | -11.7% [-14.1, -9.5] | -11.7% [-14.1, -9.5] | -39.2% [-44.3, -33.8] | n/a | 8 | 0 | pass |
| fork_tiled_auto | 16 | -11.2% [-13.9, -8.8] | -11.2% [-13.9, -8.8] | -38.6% [-43.5, -33.4] | n/a | 8 | 0 | pass |
| fork_graph_overlap_128 | 16 | -8.6% [-14.6, -2.1] | -8.6% [-14.6, -2.2] | -36.8% [-44.5, -28.1] | -3.0% [-5.3, -0.4] | 8 | 3 | pass |
| fork_graph_serial_128 | 16 | -6.1% [-13.0, +1.6] | -6.1% [-13.0, +1.3] | -34.9% [-43.4, -25.3] | n/a | 8 | 4 | pass |
| stock_kv | 16 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -30.3% [-35.6, -25.1] | n/a | 0 | 0 | pass |
| fork_graph_overlap_64 | 16 | +11.5% [+2.2, +22.2] | +11.5% [+2.0, +22.5] | -22.8% [-34.0, -10.3] | -7.4% [-9.6, -5.1] | 2 | 7 | pass |
| fork_graph_serial_64 | 16 | +20.5% [+8.5, +34.9] | +20.5% [+8.5, +34.6] | -16.4% [-29.6, -1.9] | n/a | 1 | 11 | pass |
| fork_tiled_fixed_256 | 16 | +40.9% [+16.8, +71.6] | +40.9% [+17.5, +71.1] | -2.8% [-22.7, +23.1] | n/a | 2 | 11 | pass |
| fork_overlap_256 | 16 | +42.5% [+18.1, +73.4] | +42.5% [+17.6, +73.5] | -1.4% [-22.6, +25.7] | +1.2% [+0.5, +1.8] | 2 | 11 | pass |
| stock_nocache | 16 | +43.4% [+33.6, +54.5] | +43.4% [+33.8, +54.6] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | pass |
| fork_tiled_256 | 16 | +55.5% [+30.5, +88.5] | +55.5% [+29.3, +89.0] | +7.4% [-13.6, +36.4] | n/a | 1 | 12 | pass |
| fork_tiled_fixed_128 | 16 | +120.5% [+66.5, +192.6] | +120.5% [+65.8, +190.2] | +52.7% [+11.2, +108.4] | n/a | 1 | 13 | pass |
| fork_overlap_128 | 16 | +125.3% [+68.8, +195.7] | +125.3% [+68.9, +198.7] | +55.6% [+13.0, +115.5] | +2.2% [+1.8, +2.5] | 0 | 13 | pass |
| fork_tiled_128 | 16 | +140.9% [+82.7, +214.5] | +140.9% [+82.6, +214.4] | +66.0% [+20.6, +122.8] | n/a | 0 | 13 | pass |
| fork_tiled_fixed_64 | 16 | +313.8% [+209.0, +450.4] | +313.8% [+210.5, +449.4] | +186.6% [+103.1, +296.7] | n/a | 0 | 16 | pass |
| fork_overlap_64 | 16 | +321.1% [+213.0, +459.3] | +321.1% [+215.9, +459.9] | +191.7% [+112.2, +302.4] | +1.6% [+1.4, +1.9] | 0 | 16 | pass |
| fork_tiled_64 | 16 | +336.4% [+228.4, +475.8] | +336.4% [+223.3, +478.5] | +202.3% [+116.6, +320.5] | n/a | 0 | 16 | pass |

### confirmation (confirmation data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_overlap_auto | 16 | -13.2% [-15.8, -10.6] | -13.2% [-15.8, -10.6] | -44.7% [-50.5, -38.4] | -0.0% [-0.1, +0.0] | 10 | 0 | pass |
| fork_tiled_fixed_4096 | 16 | -12.7% [-15.5, -10.0] | -12.7% [-15.6, -10.1] | -44.5% [-50.5, -38.1] | n/a | 8 | 0 | pass |
| fork_tiled_fixed_auto | 16 | -12.6% [-15.6, -9.7] | -12.6% [-15.5, -9.7] | -44.4% [-50.0, -37.6] | n/a | 9 | 0 | pass |
| fork_overlap_4096 | 16 | -11.7% [-15.0, -8.2] | -11.7% [-15.0, -8.4] | -44.0% [-50.1, -37.7] | +1.2% [+0.1, +2.6] | 7 | 0 | pass |
| fork_overlap_1024 | 16 | -11.6% [-14.3, -8.9] | -11.6% [-14.3, -9.0] | -43.7% [-49.4, -37.0] | -0.4% [-0.7, -0.1] | 6 | 0 | pass |
| fork_tiled_fixed_1024 | 16 | -11.3% [-14.2, -8.6] | -11.3% [-14.1, -8.4] | -43.5% [-49.5, -36.7] | n/a | 6 | 0 | pass |
| fork_graph_overlap_256 | 16 | -8.0% [-12.4, -3.1] | -8.0% [-12.4, -2.8] | -41.5% [-48.3, -33.7] | -1.3% [-1.8, -0.8] | 6 | 2 | pass |
| fork_branchless | 16 | -7.9% [-9.7, -6.4] | -7.9% [-9.6, -6.4] | -41.5% [-46.6, -35.6] | n/a | 4 | 0 | pass |
| fork_graph_overlap_1024 | 16 | -7.4% [-14.4, +2.3] | -7.4% [-14.5, +2.7] | -41.2% [-49.1, -31.1] | -0.3% [-0.5, -0.0] | 8 | 2 | pass |
| fork_graph_serial_1024 | 16 | -7.2% [-14.0, +2.7] | -7.2% [-14.3, +2.8] | -41.5% [-49.0, -32.2] | n/a | 8 | 2 | pass |
| fork_graph_serial_256 | 16 | -7.0% [-11.0, -2.5] | -7.0% [-11.2, -2.5] | -41.5% [-48.0, -34.0] | n/a | 6 | 2 | pass |
| fork_tiled_auto | 16 | -6.4% [-8.0, -5.0] | -6.4% [-8.1, -5.0] | -40.1% [-45.5, -34.1] | n/a | 2 | 0 | pass |
| fork_allocator | 16 | -6.1% [-7.8, -4.4] | -6.1% [-7.9, -4.3] | -40.1% [-45.6, -34.2] | n/a | 2 | 0 | pass |
| fork_graph_overlap_128 | 16 | -5.0% [-8.7, -1.4] | -5.0% [-8.6, -1.4] | -39.7% [-46.3, -32.2] | -2.9% [-3.7, -2.1] | 4 | 1 | pass |
| fork_graph_overlap_auto | 16 | -4.0% [-15.3, +14.2] | -4.0% [-15.3, +14.2] | -39.2% [-49.0, -25.0] | -3.9% [-10.1, +0.0] | 10 | 2 | pass |
| fork_graph_serial_128 | 16 | -2.1% [-5.9, +1.6] | -2.1% [-5.8, +1.6] | -37.9% [-45.1, -29.7] | n/a | 3 | 5 | pass |
| stock_kv | 16 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -36.6% [-42.0, -30.7] | n/a | 0 | 0 | pass |
| fork_graph_serial_auto | 16 | +0.9% [-15.2, +29.4] | +0.9% [-15.1, +28.9] | -36.0% [-48.7, -16.5] | n/a | 9 | 2 | pass |
| fork_graph_serial_4096 | 16 | +1.0% [-15.2, +28.3] | +1.0% [-15.2, +28.0] | -36.0% [-48.5, -15.9] | n/a | 10 | 2 | pass |
| fork_graph_overlap_4096 | 16 | +1.7% [-15.3, +30.1] | +1.7% [-15.0, +31.5] | -36.0% [-48.8, -16.9] | +0.4% [-0.2, +1.4] | 10 | 2 | pass |
| fork_graph_overlap_64 | 16 | +2.0% [-1.7, +5.9] | +2.0% [-1.7, +5.9] | -35.0% [-42.6, -26.1] | -5.7% [-7.2, -4.3] | 0 | 7 | pass |
| fork_tiled_fixed_256 | 16 | +3.1% [-3.2, +10.4] | +3.1% [-3.4, +10.6] | -34.5% [-43.0, -24.5] | n/a | 2 | 6 | pass |
| fork_overlap_256 | 16 | +3.2% [-3.6, +11.5] | +3.2% [-4.0, +11.3] | -34.6% [-43.4, -24.1] | +0.0% [-1.0, +1.0] | 2 | 7 | pass |
| fork_graph_serial_64 | 16 | +8.4% [+3.6, +13.4] | +8.4% [+3.6, +13.5] | -31.2% [-39.5, -21.1] | n/a | 0 | 11 | pass |
| fork_tiled_256 | 16 | +14.0% [+6.2, +22.6] | +14.0% [+6.1, +22.3] | -27.6% [-37.1, -16.9] | n/a | 0 | 10 | pass |
| fork_tiled_fixed_128 | 16 | +32.1% [+14.5, +52.6] | +32.1% [+14.6, +51.8] | -16.0% [-31.2, +4.2] | n/a | 0 | 10 | pass |
| fork_overlap_128 | 16 | +34.1% [+16.2, +55.2] | +34.1% [+16.1, +55.5] | -15.0% [-31.0, +5.5] | +1.3% [+0.2, +2.2] | 0 | 10 | pass |
| fork_tiled_128 | 16 | +47.0% [+28.3, +67.8] | +47.0% [+29.2, +68.2] | -6.4% [-22.4, +13.7] | n/a | 0 | 13 | pass |
| stock_nocache | 16 | +57.7% [+44.3, +72.4] | +57.7% [+44.2, +72.5] | +0.0% [+0.0, +0.0] | n/a | 0 | 16 | pass |
| fork_tiled_fixed_64 | 16 | +97.4% [+59.7, +144.7] | +97.4% [+57.7, +144.5] | +25.4% [-4.4, +63.0] | n/a | 0 | 13 | pass |
| fork_overlap_64 | 16 | +97.5% [+56.0, +148.5] | +97.5% [+55.4, +147.6] | +25.5% [-6.1, +66.6] | +0.0% [-1.8, +1.5] | 0 | 12 | pass |
| fork_tiled_64 | 16 | +115.1% [+74.1, +161.9] | +115.1% [+74.5, +162.9] | +36.9% [+4.6, +77.3] | n/a | 0 | 16 | pass |

### discovery (discovery data) | auto | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_graph_serial_auto | 14 | -24.8% [-29.6, -19.9] | -24.8% [-29.7, -19.9] | -46.2% [-51.9, -39.7] | n/a | 14 | 0 | pass |
| fork_graph_serial_4096 | 14 | -24.8% [-30.1, -19.6] | -24.8% [-29.9, -19.3] | -46.1% [-52.0, -39.4] | n/a | 13 | 0 | pass |
| fork_graph_serial_1024 | 14 | -24.3% [-29.5, -19.0] | -24.3% [-29.3, -18.9] | -46.0% [-51.7, -39.4] | n/a | 12 | 0 | pass |
| fork_overlap_auto | 14 | -23.9% [-28.7, -19.3] | -23.9% [-28.6, -19.1] | -45.6% [-51.4, -39.4] | -0.1% [-0.2, +0.1] | 14 | 0 | pass |
| fork_tiled_fixed_auto | 14 | -23.8% [-28.5, -19.1] | -23.8% [-28.6, -19.0] | -45.7% [-51.6, -39.2] | n/a | 14 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -23.3% [-28.1, -18.3] | -23.3% [-28.3, -18.4] | -45.2% [-51.1, -38.6] | n/a | 14 | 0 | pass |
| fork_overlap_4096 | 14 | -22.7% [-28.1, -16.8] | -22.7% [-28.1, -16.8] | -44.7% [-51.0, -37.8] | +0.2% [+0.1, +0.4] | 13 | 0 | pass |
| fork_tiled_fixed_1024 | 14 | -21.1% [-26.1, -15.5] | -21.1% [-26.1, -15.5] | -43.7% [-49.8, -36.7] | n/a | 10 | 0 | pass |
| fork_graph_overlap_auto | 14 | -21.0% [-29.1, -9.1] | -21.0% [-28.9, -8.3] | -43.8% [-51.5, -33.6] | +0.0% [-0.1, +0.2] | 13 | 1 | pass |
| fork_graph_overlap_4096 | 14 | -20.7% [-29.1, -8.7] | -20.7% [-28.9, -8.2] | -43.4% [-51.6, -32.8] | +5.2% [+0.2, +15.7] | 13 | 1 | pass |
| fork_graph_overlap_1024 | 14 | -20.6% [-28.3, -9.1] | -20.6% [-28.4, -9.0] | -44.1% [-51.2, -35.6] | +3.3% [+0.9, +7.8] | 11 | 1 | pass |
| fork_overlap_1024 | 14 | -20.2% [-24.9, -15.3] | -20.2% [-25.1, -14.9] | -43.1% [-49.3, -36.2] | +1.0% [+0.0, +2.1] | 10 | 0 | pass |
| fork_graph_serial_256 | 14 | -19.2% [-24.7, -13.2] | -19.2% [-24.6, -13.1] | -42.2% [-49.0, -34.7] | n/a | 11 | 0 | pass |
| fork_graph_overlap_256 | 14 | -18.1% [-24.6, -10.5] | -18.1% [-24.3, -10.7] | -42.1% [-48.7, -34.3] | +1.4% [-1.9, +6.7] | 9 | 1 | pass |
| fork_branchless | 14 | -17.2% [-20.5, -13.8] | -17.2% [-20.7, -13.8] | -41.1% [-46.5, -35.3] | n/a | 11 | 0 | pass |
| fork_tiled_auto | 14 | -14.7% [-18.0, -11.5] | -14.7% [-18.0, -11.5] | -39.4% [-44.7, -33.6] | n/a | 9 | 0 | pass |
| fork_allocator | 14 | -14.2% [-18.1, -9.9] | -14.2% [-18.2, -10.1] | -39.2% [-44.7, -33.4] | n/a | 9 | 1 | pass |
| fork_graph_overlap_128 | 14 | -9.2% [-16.1, -2.0] | -9.2% [-16.1, -1.9] | -35.3% [-43.3, -26.1] | -3.1% [-5.6, +0.0] | 7 | 3 | pass |
| fork_graph_serial_128 | 14 | -6.6% [-14.5, +1.8] | -6.6% [-14.4, +2.3] | -33.1% [-42.2, -22.6] | n/a | 7 | 4 | pass |
| stock_kv | 14 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -29.1% [-33.6, -24.8] | n/a | 0 | 0 | pass |
| fork_graph_overlap_64 | 14 | +12.0% [+1.8, +24.3] | +12.0% [+1.5, +24.2] | -19.9% [-31.4, -6.3] | -8.2% [-9.9, -6.3] | 3 | 7 | pass |
| fork_graph_serial_64 | 14 | +22.5% [+9.8, +36.9] | +22.5% [+10.0, +37.7] | -12.8% [-25.7, +3.7] | n/a | 1 | 11 | pass |
| fork_tiled_fixed_256 | 14 | +39.6% [+15.9, +68.9] | +39.6% [+15.5, +68.8] | -0.4% [-20.9, +27.6] | n/a | 2 | 10 | pass |
| stock_nocache | 14 | +41.0% [+32.8, +50.5] | +41.0% [+32.9, +50.3] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | pass |
| fork_overlap_256 | 14 | +43.5% [+19.7, +72.4] | +43.5% [+19.6, +73.6] | +1.5% [-19.1, +28.9] | +2.0% [+1.6, +2.4] | 1 | 10 | pass |
| fork_tiled_256 | 14 | +52.3% [+27.0, +83.4] | +52.3% [+28.0, +81.7] | +8.4% [-13.7, +35.2] | n/a | 0 | 10 | pass |
| fork_tiled_fixed_128 | 14 | +142.7% [+92.6, +205.4] | +142.7% [+92.9, +203.2] | +73.8% [+32.0, +127.0] | n/a | 0 | 14 | pass |
| fork_overlap_128 | 14 | +150.2% [+102.6, +209.2] | +150.2% [+101.6, +210.0] | +77.1% [+35.1, +131.1] | +2.0% [+1.8, +2.2] | 0 | 14 | pass |
| fork_tiled_128 | 14 | +159.5% [+108.3, +220.3] | +159.5% [+107.3, +223.5] | +84.7% [+42.6, +137.4] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +358.2% [+266.0, +474.6] | +358.2% [+266.8, +472.8] | +226.7% [+148.4, +325.1] | n/a | 0 | 14 | pass |
| fork_overlap_64 | 14 | +368.5% [+273.4, +491.9] | +368.5% [+272.7, +482.1] | +234.9% [+153.7, +334.0] | +1.9% [+1.8, +2.1] | 0 | 14 | pass |
| fork_tiled_64 | 14 | +378.5% [+284.6, +498.4] | +378.5% [+280.9, +499.4] | +242.1% [+162.4, +345.5] | n/a | 0 | 14 | pass |

### discovery (discovery data) | fp32 | 1 view(s)

| arm | workloads | fastest_stock | stock_kv | stock_nocache | matched_serial | >=10% faster | >5% slower | parity |
|---|---|---|---|---|---|---|---|---|
| fork_overlap_auto | 14 | -10.1% [-11.9, -8.2] | -10.1% [-11.9, -8.2] | -44.1% [-50.4, -37.4] | -1.3% [-3.5, -0.1] | 7 | 0 | pass |
| fork_tiled_fixed_4096 | 14 | -9.8% [-11.6, -8.0] | -9.8% [-11.7, -7.9] | -44.1% [-50.5, -36.9] | n/a | 7 | 0 | pass |
| fork_overlap_4096 | 14 | -8.8% [-11.2, -6.3] | -8.8% [-11.2, -6.4] | -43.5% [-50.1, -35.8] | +1.5% [+0.1, +3.0] | 7 | 0 | pass |
| fork_overlap_1024 | 14 | -8.7% [-10.5, -6.9] | -8.7% [-10.5, -6.8] | -43.5% [-49.9, -36.7] | -0.3% [-0.7, -0.0] | 7 | 0 | pass |
| fork_tiled_fixed_1024 | 14 | -8.4% [-10.5, -6.4] | -8.4% [-10.4, -6.4] | -43.3% [-49.6, -36.3] | n/a | 7 | 0 | pass |
| fork_tiled_fixed_auto | 14 | -8.2% [-11.6, -3.1] | -8.2% [-11.6, -2.8] | -43.2% [-50.3, -34.7] | n/a | 7 | 1 | pass |
| fork_graph_serial_1024 | 14 | -6.8% [-11.3, +1.0] | -6.8% [-11.5, +0.6] | -42.4% [-49.6, -33.1] | n/a | 7 | 1 | pass |
| fork_graph_overlap_1024 | 14 | -6.4% [-11.7, +2.6] | -6.4% [-11.7, +2.8] | -42.1% [-49.9, -31.9] | -0.4% [-0.6, -0.3] | 7 | 1 | pass |
| fork_graph_serial_4096 | 14 | -6.1% [-12.1, +4.9] | -6.1% [-12.1, +4.8] | -41.9% [-50.1, -31.0] | n/a | 7 | 1 | pass |
| fork_graph_overlap_256 | 14 | -5.0% [-8.4, -0.3] | -5.0% [-8.4, -0.5] | -41.2% [-48.4, -32.8] | -0.8% [-1.9, +1.2] | 4 | 1 | pass |
| fork_branchless | 14 | -4.9% [-6.7, -2.1] | -4.9% [-6.7, -2.1] | -41.1% [-47.6, -34.2] | n/a | 0 | 1 | pass |
| fork_allocator | 14 | -4.1% [-5.3, -2.3] | -4.1% [-5.3, -2.3] | -40.6% [-46.7, -33.7] | n/a | 0 | 1 | pass |
| fork_tiled_auto | 14 | -4.0% [-5.2, -2.4] | -4.0% [-5.2, -2.4] | -40.7% [-46.5, -34.1] | n/a | 0 | 1 | pass |
| fork_graph_serial_256 | 14 | -3.9% [-6.8, -0.6] | -3.9% [-6.9, -0.6] | -40.7% [-47.5, -32.6] | n/a | 2 | 1 | pass |
| fork_graph_overlap_auto | 14 | -3.0% [-12.3, +16.0] | -3.0% [-12.3, +16.3] | -40.5% [-49.9, -25.3] | +0.0% [-0.1, +0.1] | 7 | 1 | pass |
| fork_graph_serial_auto | 14 | -2.9% [-12.2, +16.5] | -2.9% [-12.3, +16.5] | -39.3% [-50.2, -20.3] | n/a | 7 | 1 | pass |
| fork_graph_overlap_4096 | 14 | -2.5% [-12.2, +17.7] | -2.5% [-12.2, +17.9] | -39.8% [-49.9, -23.3] | +3.3% [-0.1, +10.3] | 7 | 1 | pass |
| fork_graph_overlap_128 | 14 | -1.9% [-4.6, +1.0] | -1.9% [-4.7, +0.9] | -39.3% [-46.4, -30.9] | -3.3% [-3.9, -2.6] | 0 | 3 | pass |
| stock_kv | 14 | +0.0% [+0.0, +0.0] | +0.0% [+0.0, +0.0] | -38.0% [-44.0, -31.2] | n/a | 0 | 0 | pass |
| fork_graph_serial_128 | 14 | +1.4% [-1.8, +4.7] | +1.4% [-1.7, +4.7] | -37.3% [-44.9, -28.3] | n/a | 0 | 5 | pass |
| fork_overlap_256 | 14 | +4.1% [-1.7, +11.0] | +4.1% [-1.9, +11.1] | -35.6% [-44.1, -25.9] | -0.6% [-1.7, +0.5] | 0 | 5 | pass |
| fork_tiled_fixed_256 | 14 | +4.8% [-0.2, +10.7] | +4.8% [-0.5, +10.6] | -35.1% [-43.5, -25.4] | n/a | 0 | 6 | pass |
| fork_graph_overlap_64 | 14 | +5.6% [+2.2, +9.2] | +5.6% [+2.2, +9.2] | -34.6% [-42.5, -25.6] | -6.4% [-7.6, -5.2] | 0 | 6 | pass |
| fork_graph_serial_64 | 14 | +13.3% [+8.7, +18.3] | +13.3% [+8.6, +18.4] | -29.8% [-38.5, -19.4] | n/a | 0 | 11 | pass |
| fork_tiled_256 | 14 | +15.8% [+9.6, +22.7] | +15.8% [+9.6, +22.8] | -28.2% [-37.3, -18.1] | n/a | 0 | 11 | pass |
| fork_tiled_fixed_128 | 14 | +35.1% [+18.7, +54.4] | +35.1% [+18.8, +54.4] | -16.4% [-31.2, +2.4] | n/a | 0 | 10 | pass |
| fork_overlap_128 | 14 | +37.2% [+20.0, +56.8] | +37.2% [+19.5, +57.0] | -15.0% [-29.8, +4.3] | +1.4% [+0.4, +2.2] | 0 | 10 | pass |
| fork_tiled_128 | 14 | +52.0% [+35.9, +70.2] | +52.0% [+35.6, +69.9] | -6.0% [-21.5, +12.5] | n/a | 0 | 13 | pass |
| stock_nocache | 14 | +61.2% [+44.7, +78.8] | +61.2% [+45.6, +78.7] | +0.0% [+0.0, +0.0] | n/a | 0 | 14 | pass |
| fork_tiled_fixed_64 | 14 | +113.0% [+74.7, +153.3] | +113.0% [+75.8, +154.4] | +32.4% [+3.0, +68.5] | n/a | 0 | 13 | pass |
| fork_overlap_64 | 14 | +116.1% [+78.0, +159.8] | +116.1% [+77.2, +158.8] | +34.2% [+4.0, +71.4] | +1.8% [+1.1, +2.3] | 0 | 13 | pass |
| fork_tiled_64 | 14 | +133.2% [+96.0, +173.8] | +133.2% [+96.2, +172.1] | +44.5% [+15.9, +78.8] | n/a | 0 | 14 | pass |

## Parity

Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate arms are judged in their own section above.

| tier | precision | arm | runs | failed | max_probability_diff | min_class_agreement |
|---|---|---|---|---|---|---|
| confirmation | auto | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_128 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_graph_overlap_256 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_graph_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_overlap_64 | 32 | 0 | 1.52e-02 | 0.9999 |
| confirmation | auto | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_128 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_graph_serial_256 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_graph_serial_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_graph_serial_64 | 32 | 0 | 1.52e-02 | 0.9999 |
| confirmation | auto | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_128 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_overlap_256 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_overlap_64 | 32 | 0 | 1.52e-02 | 0.9999 |
| confirmation | auto | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_128 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_tiled_256 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_tiled_64 | 32 | 0 | 1.52e-02 | 0.9999 |
| confirmation | auto | fork_tiled_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_1024 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_128 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_tiled_fixed_256 | 32 | 0 | 1.52e-02 | 0.9995 |
| confirmation | auto | fork_tiled_fixed_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | fork_tiled_fixed_64 | 32 | 0 | 1.52e-02 | 0.9999 |
| confirmation | auto | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | auto | stock_nocache | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_allocator | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_branchless | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_1024 | 32 | 0 | 5.01e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_128 | 32 | 0 | 2.84e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_256 | 32 | 0 | 7.66e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_64 | 32 | 0 | 3.65e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_1024 | 32 | 0 | 5.01e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_128 | 32 | 0 | 2.84e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_256 | 32 | 0 | 7.66e-06 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_64 | 32 | 0 | 3.65e-05 | 1.0000 |
| confirmation | fp32 | fork_graph_serial_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_1024 | 32 | 0 | 5.01e-06 | 1.0000 |
| confirmation | fp32 | fork_overlap_128 | 32 | 0 | 2.84e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_256 | 32 | 0 | 7.66e-06 | 1.0000 |
| confirmation | fp32 | fork_overlap_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_overlap_64 | 32 | 0 | 3.65e-05 | 1.0000 |
| confirmation | fp32 | fork_overlap_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_128 | 32 | 0 | 2.84e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_256 | 32 | 0 | 7.66e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_64 | 32 | 0 | 3.65e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_auto | 32 | 0 | 3.93e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_1024 | 32 | 0 | 5.01e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_128 | 32 | 0 | 2.84e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_256 | 32 | 0 | 7.66e-06 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_4096 | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_64 | 32 | 0 | 3.65e-05 | 1.0000 |
| confirmation | fp32 | fork_tiled_fixed_auto | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_kv | 32 | 0 | 0.00e+00 | 1.0000 |
| confirmation | fp32 | stock_nocache | 32 | 0 | 1.12e-05 | 1.0000 |
| discovery | auto | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_128 | 28 | 0 | 1.85e-02 | 1.0000 |
| discovery | auto | fork_graph_overlap_256 | 28 | 0 | 1.85e-02 | 0.9990 |
| discovery | auto | fork_graph_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_overlap_64 | 28 | 0 | 1.88e-02 | 0.9985 |
| discovery | auto | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_128 | 28 | 0 | 1.85e-02 | 1.0000 |
| discovery | auto | fork_graph_serial_256 | 28 | 0 | 1.85e-02 | 0.9990 |
| discovery | auto | fork_graph_serial_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_graph_serial_64 | 28 | 0 | 1.88e-02 | 0.9985 |
| discovery | auto | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_128 | 28 | 0 | 1.85e-02 | 1.0000 |
| discovery | auto | fork_overlap_256 | 28 | 0 | 1.85e-02 | 0.9990 |
| discovery | auto | fork_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_overlap_64 | 28 | 0 | 1.88e-02 | 0.9985 |
| discovery | auto | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_128 | 28 | 0 | 1.85e-02 | 1.0000 |
| discovery | auto | fork_tiled_256 | 28 | 0 | 1.85e-02 | 0.9990 |
| discovery | auto | fork_tiled_64 | 28 | 0 | 1.88e-02 | 0.9985 |
| discovery | auto | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_1024 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_128 | 28 | 0 | 1.85e-02 | 1.0000 |
| discovery | auto | fork_tiled_fixed_256 | 28 | 0 | 1.85e-02 | 0.9990 |
| discovery | auto | fork_tiled_fixed_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | fork_tiled_fixed_64 | 28 | 0 | 1.88e-02 | 0.9985 |
| discovery | auto | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | auto | stock_nocache | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_allocator | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_branchless | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_1024 | 28 | 0 | 9.48e-06 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_128 | 28 | 0 | 2.01e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_256 | 28 | 0 | 1.99e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_64 | 28 | 0 | 2.49e-05 | 1.0000 |
| discovery | fp32 | fork_graph_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_1024 | 28 | 0 | 9.48e-06 | 1.0000 |
| discovery | fp32 | fork_graph_serial_128 | 28 | 0 | 2.01e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_256 | 28 | 0 | 1.99e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_graph_serial_64 | 28 | 0 | 2.49e-05 | 1.0000 |
| discovery | fp32 | fork_graph_serial_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_1024 | 28 | 0 | 9.48e-06 | 1.0000 |
| discovery | fp32 | fork_overlap_128 | 28 | 0 | 2.01e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_256 | 28 | 0 | 1.99e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_overlap_64 | 28 | 0 | 2.49e-05 | 1.0000 |
| discovery | fp32 | fork_overlap_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_128 | 28 | 0 | 2.01e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_256 | 28 | 0 | 1.99e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_64 | 28 | 0 | 2.49e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_1024 | 28 | 0 | 9.48e-06 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_128 | 28 | 0 | 2.01e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_256 | 28 | 0 | 1.99e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_4096 | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_64 | 28 | 0 | 2.49e-05 | 1.0000 |
| discovery | fp32 | fork_tiled_fixed_auto | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_kv | 28 | 0 | 0.00e+00 | 1.0000 |
| discovery | fp32 | stock_nocache | 28 | 0 | 1.98e-05 | 1.0000 |

**Warning:** CUDA graphs were re-captured during timed rounds on 6 workload(s) (APSFailure-s2048-q8192-e1-auto, APSFailure-s2048-q8192-e1-fp32, volkert-s2048-q8192-e1-auto, volkert-s2048-q8192-e1-fp32, nomao-s2048-q8192-e1-auto...). Those graph-arm timings include capture cost; raise `--max-graph-plans`.

**Warning:** a fixed-plan arm ran out of memory and fell back to managed tiles on 6 workload(s) (APSFailure-s2048-q8192-e1-auto, APSFailure-s2048-q8192-e1-fp32, volkert-s2048-q8192-e1-auto, volkert-s2048-q8192-e1-fp32, nomao-s2048-q8192-e1-auto...). Timings of fixed-plan, overlap and graph arms on those workloads are not what their names say; see the job logs.

## Memory (one arm per process)

Peak GPU allocator memory during one warm prediction, above what the fitted estimator already holds. `host/disk output` is stage output the inference manager placed off the GPU.

| workload | arm | peak above resident (MiB) | vs stock_kv | host RSS (GiB) | host/disk output (MiB) | silent_gpu_fallbacks |
|---|---|---|---|---|---|---|
| APSFailure-s2048-q2048-e1-auto | fork_graph_overlap_128 | 62.3 | -94.0% | 1.53 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 523.2 | -49.6% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 70.4 | -93.2% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 1037.6 | +0.0% | 1.51 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_kv | 1037.2 | +0.0% | 1.48 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-auto | stock_nocache | 2173.3 | +109.5% | 1.48 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.3 | -97.6% | 1.33 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 867.4 | -49.5% | 1.33 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 112.8 | -93.4% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1719.4 | +0.0% | 1.3 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_kv | 1719.4 | +0.0% | 1.26 | 0.0 | 0 |
| APSFailure-s2048-q2048-e1-fp32 | stock_nocache | 3624.3 | +110.8% | 1.26 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_graph_overlap_128 | 155.3 | -96.2% | 1.55 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 539.1 | -86.9% | 1.54 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 155.3 | -96.2% | 1.56 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 4125.7 | +0.0% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_kv | 4125.7 | +0.0% | 1.5 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-auto | stock_nocache | 5269.4 | +27.7% | 1.52 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 165.2 | -97.6% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 883.3 | -87.1% | 1.32 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 165.2 | -97.6% | 1.34 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6861.3 | +0.0% | 1.31 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_kv | 6861.3 | +0.0% | 1.29 | 0.0 | 0 |
| APSFailure-s2048-q8192-e1-fp32 | stock_nocache | 8772.5 | +27.9% | 1.29 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.0 | -81.4% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 172.8 | -47.3% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.0 | -81.4% | 1.54 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 327.6 | -0.1% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_kv | 328.1 | +0.0% | 1.5 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-auto | stock_nocache | 687.0 | +109.4% | 1.5 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.6% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 280.4 | -48.3% | 1.33 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.4 | -92.6% | 1.33 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 542.5 | +0.0% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_kv | 542.5 | +0.0% | 1.32 | 0.0 | 0 |
| MiniBooNE-s2048-q2048-e1-fp32 | stock_nocache | 1144.1 | +110.9% | 1.28 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.6 | -88.4% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 186.9 | -85.7% | 1.58 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.6 | -88.4% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1303.0 | +0.0% | 1.55 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_kv | 1303.0 | +0.0% | 1.53 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-auto | stock_nocache | 1666.2 | +27.9% | 1.52 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.5% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 293.6 | -86.5% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.5% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2166.6 | +0.0% | 1.34 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_kv | 2166.6 | +0.0% | 1.31 | 0.0 | 0 |
| MiniBooNE-s2048-q8192-e1-fp32 | stock_nocache | 2769.3 | +27.8% | 1.3 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.1 | -43.9% | 1.52 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 61.1 | -43.9% | 1.52 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.1 | -43.9% | 1.51 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 108.9 | +0.0% | 1.51 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_kv | 108.9 | +0.0% | 1.49 | 0.0 | 0 |
| adult-s2048-q2048-e1-auto | stock_nocache | 229.9 | +111.0% | 1.48 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -77.8% | 1.31 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 95.9 | -46.9% | 1.32 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -77.8% | 1.31 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 180.5 | +0.0% | 1.31 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_kv | 180.5 | +0.0% | 1.28 | 0.0 | 0 |
| adult-s2048-q2048-e1-fp32 | stock_nocache | 382.2 | +111.7% | 1.26 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -65.4% | 1.51 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -65.4% | 1.52 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -65.4% | 1.53 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 434.7 | +0.0% | 1.52 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_kv | 434.7 | +0.0% | 1.5 | 0.0 | 0 |
| adult-s2048-q8192-e1-auto | stock_nocache | 557.4 | +28.2% | 1.53 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.4 | -77.8% | 1.31 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.4 | -77.8% | 1.3 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.4 | -77.8% | 1.3 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 722.1 | +0.0% | 1.33 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_kv | 722.1 | +0.0% | 1.29 | 0.0 | 0 |
| adult-s2048-q8192-e1-fp32 | stock_nocache | 923.4 | +27.9% | 1.27 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -50.3% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 64.8 | -46.5% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -50.3% | 1.51 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 121.0 | +0.0% | 1.51 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_kv | 121.0 | +0.0% | 1.49 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-auto | stock_nocache | 254.6 | +110.4% | 1.48 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -80.0% | 1.3 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 104.4 | -48.0% | 1.32 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -80.0% | 1.3 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 200.6 | +0.0% | 1.3 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_kv | 200.6 | +0.0% | 1.28 | 0.0 | 0 |
| bank-marketing-s2048-q2048-e1-fp32 | stock_nocache | 423.7 | +111.2% | 1.27 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.5 | -68.9% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.5 | -68.9% | 1.53 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.5 | -68.9% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 483.4 | +0.0% | 1.5 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_kv | 483.4 | +0.0% | 1.49 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-auto | stock_nocache | 617.1 | +27.6% | 1.52 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.5 | -80.0% | 1.33 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.5 | -80.0% | 1.31 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.5 | -80.0% | 1.31 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 802.4 | +0.0% | 1.31 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_kv | 802.4 | +0.0% | 1.28 | 0.0 | 0 |
| bank-marketing-s2048-q8192-e1-fp32 | stock_nocache | 1026.6 | +27.9% | 1.27 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.3 | -78.4% | 1.51 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 148.3 | -47.0% | 1.52 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.3 | -78.4% | 1.49 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 279.4 | -0.1% | 1.51 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_kv | 279.8 | +0.0% | 1.49 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-auto | stock_nocache | 585.5 | +109.3% | 1.47 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.3 | -91.3% | 1.31 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 240.3 | -47.9% | 1.3 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.3 | -91.3% | 1.31 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 461.5 | +0.0% | 1.3 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_kv | 461.5 | +0.0% | 1.28 | 0.0 | 0 |
| connect-4-s2048-q2048-e1-fp32 | stock_nocache | 974.9 | +111.3% | 1.27 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.3 | -86.4% | 1.52 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 161.1 | -85.5% | 1.5 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.3 | -86.4% | 1.54 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1110.0 | +0.0% | 1.52 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_kv | 1110.0 | +0.0% | 1.5 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-auto | stock_nocache | 1420.4 | +28.0% | 1.49 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 162.2 | -91.2% | 1.31 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 254.2 | -86.2% | 1.3 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 162.2 | -91.2% | 1.32 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1846.5 | +0.0% | 1.31 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_kv | 1846.5 | +0.0% | 1.3 | 0.0 | 0 |
| connect-4-s2048-q8192-e1-fp32 | stock_nocache | 2360.4 | +27.8% | 1.28 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.2 | -81.9% | 1.54 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 173.5 | -48.7% | 1.55 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.2 | -81.9% | 1.54 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 338.1 | +0.0% | 1.53 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_kv | 338.1 | +0.0% | 1.51 | 0.0 | 0 |
| covertype-s2048-q2048-e1-auto | stock_nocache | 711.4 | +110.4% | 1.52 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -92.8% | 1.34 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 285.1 | -49.3% | 1.33 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 43.8 | -92.2% | 1.33 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 562.2 | +0.0% | 1.33 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_kv | 562.2 | +0.0% | 1.3 | 0.0 | 0 |
| covertype-s2048-q2048-e1-fp32 | stock_nocache | 1186.4 | +111.0% | 1.3 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.6 | -88.8% | 1.55 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 186.7 | -86.2% | 1.55 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.6 | -88.8% | 1.56 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1351.3 | +0.0% | 1.54 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_kv | 1351.3 | +0.0% | 1.52 | 0.0 | 0 |
| covertype-s2048-q8192-e1-auto | stock_nocache | 1725.1 | +27.7% | 1.52 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.6 | -92.8% | 1.34 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 298.3 | -86.7% | 1.34 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.6 | -92.8% | 1.34 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2246.9 | +0.0% | 1.35 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_kv | 2246.9 | +0.0% | 1.31 | 0.0 | 0 |
| covertype-s2048-q8192-e1-fp32 | stock_nocache | 2871.6 | +27.8% | 1.3 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -17.4% | 1.52 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -17.4% | 1.53 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -17.4% | 1.54 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 72.8 | +0.0% | 1.51 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_kv | 72.8 | +0.0% | 1.49 | 0.0 | 0 |
| electricity-s2048-q2048-e1-auto | stock_nocache | 153.1 | +110.5% | 1.48 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.6 | -66.3% | 1.31 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 64.2 | -46.7% | 1.31 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.6 | -66.3% | 1.3 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 120.3 | +0.0% | 1.3 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_kv | 120.3 | +0.0% | 1.28 | 0.0 | 0 |
| electricity-s2048-q2048-e1-fp32 | stock_nocache | 254.2 | +111.2% | 1.28 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -48.3% | 1.51 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -48.3% | 1.53 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -48.3% | 1.51 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 290.5 | +0.0% | 1.53 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_kv | 290.5 | +0.0% | 1.49 | 0.0 | 0 |
| electricity-s2048-q8192-e1-auto | stock_nocache | 370.2 | +27.4% | 1.49 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -66.7% | 1.31 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -66.7% | 1.33 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -66.7% | 1.31 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 481.4 | +0.0% | 1.3 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_kv | 481.4 | +0.0% | 1.28 | 0.0 | 0 |
| electricity-s2048-q8192-e1-fp32 | stock_nocache | 615.2 | +27.8% | 1.27 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.2 | -68.9% | 1.54 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 101.0 | -47.8% | 1.55 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.2 | -68.9% | 1.53 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 193.4 | +0.0% | 1.53 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_kv | 193.4 | +0.0% | 1.53 | 0.0 | 0 |
| higgs-s2048-q2048-e1-auto | stock_nocache | 406.9 | +110.4% | 1.53 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -87.5% | 1.32 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 164.6 | -48.7% | 1.33 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -87.5% | 1.31 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 321.0 | +0.0% | 1.36 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_kv | 321.0 | +0.0% | 1.31 | 0.0 | 0 |
| higgs-s2048-q2048-e1-fp32 | stock_nocache | 678.1 | +111.3% | 1.31 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.9 | -80.5% | 1.54 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.9 | -80.5% | 1.53 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.9 | -80.5% | 1.54 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 773.3 | +0.0% | 1.52 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_kv | 773.3 | +0.0% | 1.51 | 0.0 | 0 |
| higgs-s2048-q8192-e1-auto | stock_nocache | 986.5 | +27.6% | 1.52 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.9 | -87.5% | 1.33 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 177.3 | -86.2% | 1.32 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.9 | -87.5% | 1.36 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1283.9 | +0.0% | 1.32 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_kv | 1283.9 | +0.0% | 1.3 | 0.0 | 0 |
| higgs-s2048-q8192-e1-fp32 | stock_nocache | 1641.5 | +27.9% | 1.3 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.4 | -82.8% | 1.53 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 185.3 | -47.4% | 1.53 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.4 | -82.8% | 1.52 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 351.7 | -0.1% | 1.52 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_kv | 352.2 | +0.0% | 1.51 | 0.0 | 0 |
| jannis-s2048-q2048-e1-auto | stock_nocache | 737.8 | +109.5% | 1.53 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.4 | -93.1% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 300.4 | -48.4% | 1.3 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 42.3 | -92.7% | 1.3 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 582.2 | +0.0% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_kv | 582.2 | +0.0% | 1.32 | 0.0 | 0 |
| jannis-s2048-q2048-e1-fp32 | stock_nocache | 1228.8 | +111.1% | 1.27 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_graph_overlap_128 | 151.7 | -89.2% | 1.54 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 197.8 | -85.9% | 1.56 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 151.7 | -89.2% | 1.53 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 1399.5 | +0.0% | 1.58 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_kv | 1399.5 | +0.0% | 1.49 | 0.0 | 0 |
| jannis-s2048-q8192-e1-auto | stock_nocache | 1789.2 | +27.8% | 1.51 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 161.7 | -93.1% | 1.32 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 313.7 | -86.5% | 1.31 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 161.7 | -93.1% | 1.31 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 2327.1 | +0.0% | 1.31 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_kv | 2327.1 | +0.0% | 1.29 | 0.0 | 0 |
| jannis-s2048-q8192-e1-fp32 | stock_nocache | 2974.2 | +27.8% | 1.29 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.1 | +0.0% | 1.5 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 61.1 | +0.0% | 1.5 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 61.1 | +0.0% | 1.5 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 61.6 | +0.8% | 1.49 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_kv | 61.1 | +0.0% | 1.45 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-auto | stock_nocache | 128.8 | +110.9% | 1.45 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.0 | -60.1% | 1.28 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 57.0 | -43.1% | 1.28 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.0 | -60.1% | 1.27 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 100.3 | +0.0% | 1.31 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_kv | 100.3 | +0.0% | 1.25 | 0.0 | 0 |
| jungle_chess-s2048-q2048-e1-fp32 | stock_nocache | 211.8 | +111.2% | 1.24 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.2 | -37.8% | 1.49 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.2 | -37.8% | 1.49 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.2 | -37.8% | 1.49 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 241.5 | +0.0% | 1.5 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_kv | 241.5 | +0.0% | 1.49 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-auto | stock_nocache | 310.6 | +28.6% | 1.45 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.2 | -60.1% | 1.29 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.2 | -60.1% | 1.28 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.2 | -60.1% | 1.29 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 401.1 | +0.0% | 1.28 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_kv | 401.1 | +0.0% | 1.25 | 0.0 | 0 |
| jungle_chess-s2048-q8192-e1-fp32 | stock_nocache | 512.7 | +27.8% | 1.23 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -30.8% | 1.48 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -30.8% | 1.49 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -30.8% | 1.49 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 87.7 | +1.0% | 1.48 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_kv | 86.8 | +0.0% | 1.48 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-auto | stock_nocache | 178.5 | +105.6% | 1.45 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -71.5% | 1.29 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 79.1 | -43.7% | 1.27 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -71.5% | 1.3 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 140.4 | +0.0% | 1.28 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_kv | 140.4 | +0.0% | 1.25 | 0.0 | 0 |
| magic-telescope-s2048-q2048-e1-fp32 | stock_nocache | 296.6 | +111.2% | 1.25 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -55.6% | 1.5 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -55.6% | 1.5 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -55.6% | 1.48 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 338.6 | +0.0% | 1.5 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_kv | 338.6 | +0.0% | 1.46 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-auto | stock_nocache | 433.7 | +28.1% | 1.46 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -71.5% | 1.29 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -71.5% | 1.29 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -71.5% | 1.29 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 562.3 | +0.0% | 1.29 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_kv | 562.3 | +0.0% | 1.27 | 0.0 | 0 |
| magic-telescope-s2048-q8192-e1-fp32 | stock_nocache | 717.8 | +27.6% | 1.24 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.9 | -91.7% | 1.53 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 378.3 | -48.8% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.9 | -91.7% | 1.55 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 737.2 | -0.1% | 1.54 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_kv | 738.2 | +0.0% | 1.52 | 0.0 | 0 |
| nomao-s2048-q2048-e1-auto | stock_nocache | 1549.8 | +109.9% | 1.53 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.7 | -96.6% | 1.34 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 621.7 | -49.2% | 1.33 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 82.9 | -93.2% | 1.33 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1223.8 | +0.0% | 1.32 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_kv | 1223.8 | +0.0% | 1.3 | 0.0 | 0 |
| nomao-s2048-q2048-e1-fp32 | stock_nocache | 2585.3 | +111.3% | 1.3 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.1 | -94.8% | 1.59 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 393.3 | -86.6% | 1.58 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.1 | -94.8% | 1.58 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 2943.8 | +0.0% | 1.56 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_kv | 2943.8 | +0.0% | 1.52 | 0.0 | 0 |
| nomao-s2048-q8192-e1-auto | stock_nocache | 3757.1 | +27.6% | 1.54 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 163.7 | -96.7% | 1.35 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 635.7 | -87.0% | 1.37 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 163.7 | -96.7% | 1.35 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 4895.6 | +0.0% | 1.35 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_kv | 4895.6 | +0.0% | 1.33 | 0.0 | 0 |
| nomao-s2048-q8192-e1-fp32 | stock_nocache | 6256.2 | +27.8% | 1.34 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.2 | -61.5% | 1.51 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 79.9 | -48.9% | 1.51 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.2 | -61.5% | 1.53 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 156.9 | +0.5% | 1.5 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_kv | 156.2 | +0.0% | 1.48 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-auto | stock_nocache | 320.2 | +105.0% | 1.49 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.2 | -84.3% | 1.31 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 132.5 | -48.1% | 1.3 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.2 | -84.3% | 1.32 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 256.2 | +0.4% | 1.3 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_kv | 255.2 | +0.0% | 1.27 | 0.0 | 0 |
| numerai28.6-s2048-q2048-e1-fp32 | stock_nocache | 530.6 | +108.0% | 1.28 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.7 | -75.1% | 1.52 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.7 | -75.1% | 1.51 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.7 | -75.1% | 1.52 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 604.3 | +0.0% | 1.5 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_kv | 604.3 | +0.0% | 1.49 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-auto | stock_nocache | 775.3 | +28.3% | 1.49 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.7 | -84.0% | 1.32 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.7 | -84.0% | 1.31 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.7 | -84.0% | 1.3 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 1003.0 | +0.0% | 1.3 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_kv | 1003.0 | +0.0% | 1.29 | 0.0 | 0 |
| numerai28.6-s2048-q8192-e1-fp32 | stock_nocache | 1287.8 | +28.4% | 1.28 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_graph_overlap_128 | 60.1 | -26.5% | 1.48 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 60.1 | -26.5% | 1.49 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 60.1 | -26.5% | 1.49 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 81.8 | +0.0% | 1.5 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_kv | 81.8 | +0.0% | 1.45 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-auto | stock_nocache | 167.8 | +105.2% | 1.47 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 40.1 | -69.5% | 1.29 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 69.6 | -47.0% | 1.28 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 40.1 | -69.5% | 1.29 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 132.1 | +0.5% | 1.3 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_kv | 131.4 | +0.0% | 1.28 | 0.0 | 0 |
| shuttle-s2048-q2048-e1-fp32 | stock_nocache | 275.4 | +109.6% | 1.24 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_graph_overlap_128 | 150.3 | -52.2% | 1.52 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 150.3 | -52.2% | 1.51 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 150.3 | -52.2% | 1.5 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 314.6 | +0.0% | 1.48 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_kv | 314.6 | +0.0% | 1.46 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-auto | stock_nocache | 406.0 | +29.1% | 1.5 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 160.3 | -69.3% | 1.29 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 160.3 | -69.3% | 1.29 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 160.3 | -69.3% | 1.29 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 522.3 | +0.0% | 1.3 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_kv | 522.3 | +0.0% | 1.26 | 0.0 | 0 |
| shuttle-s2048-q8192-e1-fp32 | stock_nocache | 671.5 | +28.6% | 1.26 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_graph_overlap_128 | 61.3 | -93.3% | 1.52 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_1024 | 463.8 | -49.4% | 1.51 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_128 | 62.8 | -93.1% | 1.52 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | fork_tiled_fixed_auto | 917.5 | +0.0% | 1.53 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_kv | 917.2 | +0.0% | 1.5 | 0.0 | 0 |
| volkert-s2048-q2048-e1-auto | stock_nocache | 1919.6 | +109.3% | 1.48 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_graph_overlap_128 | 41.1 | -97.3% | 1.31 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_1024 | 767.2 | -49.5% | 1.34 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_128 | 100.0 | -93.4% | 1.35 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | fork_tiled_fixed_auto | 1518.7 | +0.0% | 1.34 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_kv | 1518.7 | +0.0% | 1.27 | 0.0 | 0 |
| volkert-s2048-q2048-e1-fp32 | stock_nocache | 3200.3 | +110.7% | 1.27 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_graph_overlap_128 | 154.6 | -95.8% | 1.57 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_1024 | 479.1 | -86.8% | 1.52 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_128 | 154.6 | -95.8% | 1.56 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | fork_tiled_fixed_auto | 3643.2 | +0.0% | 1.54 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_kv | 3643.2 | +0.0% | 1.52 | 0.0 | 0 |
| volkert-s2048-q8192-e1-auto | stock_nocache | 4653.8 | +27.7% | 1.54 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_graph_overlap_128 | 164.6 | -97.3% | 1.33 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_1024 | 782.7 | -87.1% | 1.33 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_128 | 164.6 | -97.3% | 1.34 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | fork_tiled_fixed_auto | 6058.8 | +0.0% | 1.32 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_kv | 6058.8 | +0.0% | 1.3 | 0.0 | 0 |
| volkert-s2048-q8192-e1-fp32 | stock_nocache | 7746.3 | +27.9% | 1.31 | 0.0 | 0 |

## Failures

_none_

## Figures

![fig_arms.png](fig_arms.png)

![fig_workloads.png](fig_workloads.png)

![fig_memory.png](fig_memory.png)

![fig_tiles.png](fig_tiles.png)

## Files

`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, `tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, `failures.csv` hold every number above.
