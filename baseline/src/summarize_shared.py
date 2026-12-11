"""Markdown summary of shared-attention-map runs. Usage: python src/summarize_shared.py results/a100mig_shared"""
import glob, json, os, sys

folder = sys.argv[1]
print("mode_nfix cells: mean KL / class agreement / accuracy change (pt) / row-stage speedup vs same code with 0 fixed heads [vs built-in row stage]\n")
cols = ["both_6", "both_12", "both_18", "both_24", "query_only_12"]
print("| run | rows x feats | " + " | ".join(cols) + " | end-to-end query speedup @12 | fixed/block @12 |")
print("|" + "---|" * (len(cols) + 4))
for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
    r = json.load(open(p)); sh = r["shared_maps"]; acc = r["serial_tiled"]["acc"]
    cells = []
    for c in cols:
        v = sh[c]; base = sh[c.rsplit("_", 1)[0] + "_0"]["stages_ms"]["row"]
        cells.append(f'{v["mean_kl"]:.4f} / {v["pred_agree"]:.3f} / {(v["acc"]-acc)*100:+.2f} / '
                     f'{(base/v["stages_ms"]["row"]-1)*100:+.0f}% [{v["row_speedup_pct_vs_exact"]:+.0f}%]')
    e2e = (r["serial_tiled"]["median_ms"] / sh["both_12"]["median_ms"] - 1) * 100
    print(f'| {os.path.basename(p)[:-5]} | {r["S"]}+{r["Q"]}x{r["F"]} | ' + " | ".join(cells) +
          f' | {e2e:+.0f}% | {sh["both_12"]["fixed_per_block"]} |')
