"""Table for adaptive.py --mode auto runs. Usage: python src/summarize_valid.py results/a100mig_adaptive_valid"""
import glob
import json
import os
import sys

import numpy as np


def main(folder):
    runs = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(folder, "*.json")))}
    specs = list(next(iter(runs.values()))["auto"])
    ok = lambda r, ex: r["mean_kl"] <= 0.02 and r["pred_agree"] >= 0.98 and ex - r["acc"] <= 0.01
    print("cells: n fixed / mean KL / agreement / accuracy change pt / row-stage speedup vs fixed:0 / query end-to-end speedup / support-pass slowdown\n")
    print("| run | F | " + " | ".join(s for s in specs if s != "fixed:0") + " |")
    print("|" + "---|" * (len(specs) + 1))
    agg = {s: {"pass_n": 0, "pass_w": 0, "row_w": [], "q_w": [], "sup_w": [], "n_n": [], "n_w": [], "agree": [], "kl": []} for s in specs}
    nn = nw = 0
    for name, r in sorted(runs.items(), key=lambda kv: kv[1]["F"]):
        b, ex, wide = r["auto"]["fixed:0"], r["exact"]["acc"], r["F"] >= 500
        nw += wide; nn += not wide
        cells = []
        for s in specs:
            x = r["auto"][s]
            row = (b["stages_ms"]["row"] / x["stages_ms"]["row"] - 1) * 100
            q = (b["query_ms"] / x["query_ms"] - 1) * 100
            sup = (x["support_ms"] / b["support_ms"] - 1) * 100
            g = agg[s]
            g["pass_w" if wide else "pass_n"] += ok(x, ex)
            g["n_w" if wide else "n_n"].append(x["n"]); g["agree"].append(x["pred_agree"]); g["kl"].append(x["mean_kl"])
            if wide:
                g["row_w"].append(row); g["q_w"].append(q); g["sup_w"].append(sup)
            if s != "fixed:0":
                cells.append(f'{x["n"]} / {x["mean_kl"]:.4f} / {x["pred_agree"]:.3f}{"" if ok(x, ex) else " ✗"} / {(x["acc"] - ex) * 100:+.2f} / {row:+.0f}% / {q:+.0f}% / {sup:+.0f}%')
        print(f"| {name} | {r['F']} | " + " | ".join(cells) + " |")
    print(f"\n| rule | gates passed narrow (of {nn}) | gates passed wide (of {nw}) | worst agreement | worst KL | mean n narrow | mean n wide |"
          " wide: row-stage speedup | wide: query end-to-end speedup | wide: support-pass slowdown |")
    print("|" + "---|" * 10)
    for s in specs:
        g = agg[s]
        print(f'| {s} | {g["pass_n"]} | {g["pass_w"]} | {min(g["agree"]):.3f} | {max(g["kl"]):.4f} | {np.mean(g["n_n"]):.1f} | {np.mean(g["n_w"]):.1f} |'
              f' {np.mean(g["row_w"]):+.0f}% | {np.mean(g["q_w"]):+.0f}% | {np.mean(g["sup_w"]):+.0f}% |')


if __name__ == "__main__":
    main(sys.argv[1])
