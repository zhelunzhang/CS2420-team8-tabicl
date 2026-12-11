"""Print a markdown summary of results/<tag>/*.json.  Usage: python src/summarize.py results/a100mig"""
import glob
import json
import os
import sys


def f(x, d=1):
    return "–" if x is None else f"{x:.{d}f}"


def main(folder):
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        r = json.load(open(p))
        name = os.path.basename(p)[:-5]
        sup = r["support_pass"]["median_ms"]
        un = r.get("untiled", {}).get("median_ms")
        ser, per = r["serial_tiled"], r["serial_tiled_icl_per_tile"]
        tiled_total = sup + ser["median_ms"]
        ab = r["two_stream_vs_serial"]
        two_total = sup + ab["two_stream_ms"]
        sh = r["shared_maps"]
        hm = r["host_memory"]
        rows.append({
            "run": name, "gpu": r["gpu"], "shape": f'{r["S"]}+{r["Q"]}x{r["F"]}', "tile": r["args"]["tile"],
            "exact_diff": ser.get("max_abs_logit_diff"), "agree": ser.get("pred_agree"),
            "two_diff": r["two_stream"].get("max_abs_logit_diff"),
            "naive_agree": r["two_stream_naive_handoff"].get("pred_agree"),
            "two_pct": ab["speedup_pct"],
            "col_ratio": r["col_out_full_MiB"] / r["col_out_tile_MiB"],
            "col_full": r["col_out_full_MiB"], "col_tile": r["col_out_tile_MiB"],
            "host_store": hm["store_host_then_row_peak_rss_delta_MiB"], "host_tiled": hm["serial_tiled_peak_rss_delta_MiB"],
            "rss": hm["process_rss_MiB"],
            "icl_e2e_x": per["median_ms"] / ser["median_ms"],
            "icl_stage_x": per["stages_ms"]["icl"] / ser["stages_ms"]["icl"],
            "untiled": un, "tiled_total": tiled_total, "two_total": two_total,
            "tiled_vs_untiled_pct": None if un is None else (tiled_total / un - 1) * 100,
            "two_vs_untiled_pct": None if un is None else (two_total / un - 1) * 100,
            "gpu_untiled": r.get("untiled", {}).get("peak_gpu_MiB"), "gpu_tiled": ser["peak_gpu_MiB"],
            "stages": ser["stages_ms"],
            "sh": {k: v for k, v in sh.items() if k != "head_tv_scores"},
            "acc": ser["acc"],
        })
    print(f"GPU: {rows[0]['gpu']}\n")
    print("| run | rows x feats | tile | max logit diff (tiled vs ref) | pred agree | two-stream vs serial | naive handoff agree |"
          " ICL once vs per tile (e2e / stage) | untiled ms | tiled ms (support+query) | tiled vs untiled | two-stream vs untiled |")
    print("|" + "---|" * 12)
    for x in rows:
        print(f'| {x["run"]} | {x["shape"]} | {x["tile"]} | {x["exact_diff"]:.1e} | {x["agree"]:.4f} | {x["two_pct"]:+.1f}% |'
              f' {x["naive_agree"]:.4f} | {x["icl_e2e_x"]:.2f}x / {x["icl_stage_x"]:.2f}x | {f(x["untiled"])} | {f(x["tiled_total"])} |'
              f' {"–" if x["tiled_vs_untiled_pct"] is None else format(x["tiled_vs_untiled_pct"], "+.0f") + "%"} |'
              f' {"–" if x["two_vs_untiled_pct"] is None else format(x["two_vs_untiled_pct"], "+.0f") + "%"} |')
    print("\n| run | col out full -> tile MiB | host peak: stored vs per-tile MiB | GPU peak: untiled vs tiled MiB |"
          " tiled stage ms col / row / icl | acc |")
    print("|" + "---|" * 6)
    for x in rows:
        s = x["stages"]
        print(f'| {x["run"]} | {x["col_full"]:.1f} -> {x["col_tile"]:.2f} ({x["col_ratio"]:.0f}x) | {x["host_store"]:.0f} vs {x["host_tiled"]:.0f} |'
              f' {f(x["gpu_untiled"], 0)} vs {x["gpu_tiled"]:.0f} | {s["col"]:.0f} / {s["row"]:.0f} / {s["icl"]:.0f} | {x["acc"]:.4f} |')
    print("\nShared attention maps: row-stage speedup vs built-in exact row stage [vs same code path with 0 fixed heads] / prediction agreement / accuracy change")
    print("| run | 6 fixed | 12 fixed | 18 fixed | 24 fixed | fixed per block @12 |")
    print("|" + "---|" * 6)
    for x in rows:
        sh = x["sh"]
        if "0" not in sh:  # newer runs store shared-map results per mode; see summarize_shared.py
            continue
        base = sh["0"]["stages_ms"]["row"]
        cells = []
        for k in ("6", "12", "18", "24"):
            v = sh[k]
            cells.append(f'{v["row_speedup_pct_vs_exact"]:+.0f}% [{(base / v["stages_ms"]["row"] - 1) * 100:+.0f}%] / '
                         f'{v["pred_agree"]:.3f} / {(v["acc"] - x["acc"]) * 100:+.2f}pt')
        print(f'| {x["run"]} | ' + " | ".join(cells) + f' | {sh["12"]["fixed_per_block"]} |')


if __name__ == "__main__":
    main(sys.argv[1])
