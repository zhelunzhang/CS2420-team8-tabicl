"""Evaluate stopping rules for shared attention maps offline from adaptive.py sweeps.
Usage: python src/analyze_adaptive.py results/a100mig_adaptive"""
import glob
import json
import os
import sys

import numpy as np

GATE = dict(kl=0.02, agree=0.98, acc=0.01)


def load(folder):
    runs = {}
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        r = json.load(open(p))
        if "rho" in r:
            runs[os.path.basename(p)[:-5]] = r
    return runs


def passes(row, exact_acc):
    return row["mean_kl"] <= GATE["kl"] and row["pred_agree"] >= GATE["agree"] and exact_acc - row["acc"] <= GATE["acc"]


def pick(r, rule, param):
    """-> (kind, n) chosen by a rule on one run."""
    if rule == "fixed":
        return "rho", int(param)
    if rule == "rho_thr":
        return "rho", int((np.array(r["rho"]["rho"]) >= param).sum())
    kind = rule.split("_")[1]  # eps_rho / eps_sens (row-output error), kl_rho / kl_sens (mini_kl)
    key = "proxy_err" if rule.startswith("eps") else "mini_kl"
    n = 0
    for row in r[kind]["by_n"][1:]:
        if row[key] > param:
            break
        n = row["n"]
    return kind, n


def row_speedup(r, kind, n):
    by = r[kind]["by_n"]
    if "stages_ms" not in by[0]:
        return None
    return (by[0]["stages_ms"]["row"] / by[n]["stages_ms"]["row"] - 1) * 100


def main(folder):
    runs = load(folder)
    wide = [k for k, r in runs.items() if r["F"] >= 500]
    narrow = [k for k in runs if k not in wide]
    print(f"{len(runs)} runs: {len(narrow)} narrow, {len(wide)} wide\n")
    rules = [("fixed", p) for p in (6, 8, 10, 12)] + [("rho_thr", p) for p in (0.999, 0.995, 0.99, 0.98, 0.97)]
    for kind in ("rho", "sens"):
        rules += [(f"eps_{kind}", p) for p in (0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12)]
        rules += [(f"kl_{kind}", p) for p in (0.0005, 0.001, 0.002, 0.003, 0.005, 0.01, 0.02)]
    print("| rule | param | gates passed (narrow) | gates passed (wide) | worst agreement | worst KL | mean n narrow | mean n wide |"
          " wide row-stage speedup (mean, timed runs) | failures |")
    print("|" + "---|" * 10)
    for rule, param in rules:
        ok = {True: 0, False: 0}
        okw = {True: 0, False: 0}
        worst_a, worst_k, ns, nw, sp, fails = 1.0, 0.0, [], [], [], []
        for name, r in runs.items():
            kind, n = pick(r, rule, param)
            row = r[kind]["by_n"][n]
            p = passes(row, r["exact"]["acc"])
            (okw if name in wide else ok)[p] += 1
            if not p:
                fails.append(f"{name}(n={n},{row['pred_agree']:.3f})")
            worst_a, worst_k = min(worst_a, row["pred_agree"]), max(worst_k, row["mean_kl"])
            (nw if name in wide else ns).append(n)
            s = row_speedup(r, kind, n)
            if s is not None and name in wide:
                sp.append(s)
        print(f"| {rule} | {param} | {ok[True]}/{len(narrow)} | {okw[True]}/{len(wide)} | {worst_a:.3f} | {worst_k:.4f} |"
              f" {np.mean(ns):.1f} | {np.mean(nw) if nw else float('nan'):.1f} | {np.mean(sp) if sp else float('nan'):+.0f}% | {' '.join(fails[:6])} |")
    # oracle: largest n per run that still passes every gate for all m <= n
    print("\nPer run: largest n passing all gates (prefix), by head order; proxy error and mini-KL at that n and at n+1")
    print("| run | F | oracle n (rho) | oracle n (sens) | proxy@oracle / next (rho) | proxy@oracle / next (sens) |")
    print("|" + "---|" * 6)
    for name, r in runs.items():
        cells = []
        prox = []
        for kind in ("rho", "sens"):
            by = r[kind]["by_n"]
            n = 0
            for row in by[1:]:
                if not passes(row, r["exact"]["acc"]):
                    break
                n = row["n"]
            cells.append(str(n))
            nxt = by[n + 1]["proxy_err"] if n < 24 else float("nan")
            nk = by[n + 1]["mini_kl"] if n < 24 else float("nan")
            prox.append(f'{by[n]["proxy_err"]:.3f} / {nxt:.3f}; kl {by[n]["mini_kl"]:.4f} / {nk:.4f}')
        print(f"| {name} | {r['F']} | {cells[0]} | {cells[1]} | {prox[0]} | {prox[1]} |")


if __name__ == "__main__":
    main(sys.argv[1])
