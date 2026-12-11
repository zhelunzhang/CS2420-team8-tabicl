"""Markdown tables for the tile size x width sweep. Usage: python src/summarize_tiles.py results/a100mig_tiles"""
import glob
import json
import os
import sys


def main(folder):
    runs = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(folder, "*.json")))}
    runs = dict(sorted(runs.items(), key=lambda kv: (kv[1]["args"]["amp"], kv[1]["args"]["data"] != "synth", kv[1]["F"])))
    tiles = sorted({int(t) for r in runs.values() for t in r["tiles"]})
    for scheme in ("serial", "two_stream"):
        print(f"\n### {scheme}: query-phase ms per tile size (OOM = out of memory); untiled includes the support rows\n")
        print("| run | Q x F | untiled ms | support ms | " + " | ".join(str(t) for t in tiles) + " |")
        print("|" + "---|" * (len(tiles) + 4))
        for name, r in runs.items():
            cells = []
            for t in tiles:
                x = r["tiles"].get(str(t))
                cells.append("" if x is None else "OOM" if x[scheme] is None else f'{x[scheme]["median_ms"]:.0f}')
            un = "OOM" if r["untiled"] is None else f'{r["untiled"]["median_ms"]:.0f}'
            print(f'| {name} | {r["Q"]}x{r["F"]} | {un} | {r["support_pass"]["median_ms"]:.0f} | ' + " | ".join(cells) + " |")
    print("\n### serial: peak GPU MiB per tile size\n")
    print("| run | untiled | " + " | ".join(str(t) for t in tiles) + " |")
    print("|" + "---|" * (len(tiles) + 2))
    for name, r in runs.items():
        cells = []
        for t in tiles:
            x = r["tiles"].get(str(t))
            cells.append("" if x is None else "OOM" if x["serial"] is None else f'{x["serial"]["peak_gpu_MiB"]:.0f}')
        un = "OOM" if r["untiled"] is None else f'{r["untiled"]["peak_gpu_MiB"]:.0f}'
        print(f"| {name} | {un} | " + " | ".join(cells) + " |")
    print("\n### choice of tile size\n")
    print("| run | F | fastest serial tile (ms) | smallest tile within 5% of fastest (ms, peak MiB) | tile 128: slower than fastest |"
          " two-stream vs serial at 128 | two-stream vs serial at the fastest serial tile | best tiled total vs untiled | max logit diff over tiles |")
    print("|" + "---|" * 9)
    for name, r in runs.items():
        ok = {int(t): x for t, x in r["tiles"].items() if x["serial"] is not None}
        best = min(ok, key=lambda t: ok[t]["serial"]["median_ms"])
        bms = ok[best]["serial"]["median_ms"]
        small = min(t for t in ok if ok[t]["serial"]["median_ms"] <= 1.05 * bms)
        ts = lambda t: "–" if ok[t]["two_stream"] is None else f'{(ok[t]["serial"]["median_ms"] / ok[t]["two_stream"]["median_ms"] - 1) * 100:+.0f}%'
        sup = r["support_pass"]["median_ms"]
        un = "untiled OOM" if r["untiled"] is None else f'{((sup + bms) / r["untiled"]["median_ms"] - 1) * 100:+.0f}%'
        diff = max(x[s]["max_abs_logit_diff"] for x in ok.values() for s in ("serial", "two_stream") if x[s] is not None)
        print(f'| {name} | {r["F"]} | {best} ({bms:.0f}) | {small} ({ok[small]["serial"]["median_ms"]:.0f}, {ok[small]["serial"]["peak_gpu_MiB"]:.0f}) |'
              f' {(ok[128]["serial"]["median_ms"] / bms - 1) * 100:+.0f}% | {ts(128)} | {ts(best)} | {un} | {diff:.1e} |')


if __name__ == "__main__":
    main(sys.argv[1])
