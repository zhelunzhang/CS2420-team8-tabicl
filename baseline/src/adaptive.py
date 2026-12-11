"""Shared attention maps with an adaptive number of fixed heads.

mode=sweep : for both head orders (rho, sens) and every n = 0..24 fixed heads, record fidelity
             against the exact tiled output, the label-free held-out error proxy, and (--time)
             row-stage time. Any stopping rule can then be evaluated offline.
mode=auto  : run the rule itself (largest n with proxy error <= eps) and time it end to end.
"""
import argparse
import json
import os
import statistics
import time

import torch

from bench import ROOT, load_data, load_model
from tiling import TiledTabICL, Timer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="htru2")
    ap.add_argument("--features", type=int, default=None)
    ap.add_argument("--support", type=int, default=2048)
    ap.add_argument("--query", type=int, default=8192)
    ap.add_argument("--tile", type=int, default=128)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--mode", default="sweep", choices=["sweep", "auto"])
    ap.add_argument("--time", action="store_true")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--eps", default="0.02")
    ap.add_argument("--specs", default="fixed:0,fixed:6,fixed:12,err:0.02,err:0.01,kl:0.0005")
    ap.add_argument("--kinds", default="rho,sens")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    Xs, ys, Xq, yq = load_data(a.data, a.support, a.query, a.seed, a.features)
    Xs_t, Xq_t = torch.from_numpy(Xs).to(dev), torch.from_numpy(Xq).to(dev)
    ys_t = torch.from_numpy(ys).float().to(dev)
    P = TiledTabICL(load_model(), dev)
    res = {"args": vars(a), "gpu": torch.cuda.get_device_name(0), "S": len(Xs), "Q": len(Xq), "F": Xs.shape[1]}

    def quality(out, ref):
        lp, lq = torch.log_softmax(ref / 0.9, -1), torch.log_softmax(out / 0.9, -1)
        return {"acc": float((out.argmax(-1).cpu().numpy() == yq).mean()),
                "pred_agree": float((out.argmax(-1) == ref.argmax(-1)).float().mean()),
                "mean_kl": float((lp.exp() * (lp - lq)).sum(-1).mean())}

    def wall(fn, reps):
        ts = []
        for _ in range(reps):
            torch.cuda.synchronize(); t0 = time.perf_counter(); fn(); torch.cuda.synchronize()
            ts.append((time.perf_counter() - t0) * 1e3)
        return statistics.median(ts)

    def stage_ms(reps):
        acc = {}
        for _ in range(reps):
            t = Timer(dev); P.serial(Xq_t, a.tile, timer=t)
            for k, v in t.t.items():
                acc.setdefault(k, []).append(v * 1e3)
        return {k: statistics.median(v) for k, v in acc.items()}

    with torch.no_grad():
        P.support_pass(Xs_t, ys_t)
        ref = P.serial(Xq_t, a.tile).clone()
        res["exact"] = {"acc": float((ref.argmax(-1).cpu().numpy() == yq).mean())}
        if a.time:
            P.serial(Xq_t, a.tile)
            res["exact"].update(stages_ms=stage_ms(a.reps), query_ms=wall(lambda: P.serial(Xq_t, a.tile), a.reps),
                                support_ms=wall(lambda: P.support_pass(Xs_t, ys_t), a.reps))
        print("exact", res["exact"], flush=True)

        if a.mode == "sweep":
            for kind in a.kinds.split(","):
                rows, info = [], {}
                for n in range(25):
                    def select(P, n=n):
                        order = P.head_order(kind)
                        info["order"] = order.tolist()
                        info["rho"] = P._calib["scores"].flatten().tolist()
                        if "sens" in P._calib:
                            info["sens"] = P._calib["sens"].tolist()
                        mask = P.top_mask(order, n)
                        info["proxy"] = P.proxy_err(mask)
                        info["mini"] = P.mini_kl(mask)
                        return mask
                    P.support_pass(Xs_t, ys_t, select=select)
                    r = {"n": n, "proxy_err": info["proxy"], "mini_kl": info["mini"][0], "mini_agree": info["mini"][1], **quality(P.serial(Xq_t, a.tile), ref),
                         "fixed_per_block": P.shared["fixed"].sum(1).tolist()}
                    if a.time:
                        r["stages_ms"] = stage_ms(a.reps)
                    rows.append(r)
                    print(kind, r, flush=True)
                res[kind] = {"order": info["order"], "rho": info["rho"], "sens": info.get("sens"), "by_n": rows}
        else:
            # specs: fixed:<n> (top-n by rho, the team's rule), err:<eps> / kl:<delta> (adaptive, sens order)
            res["auto"] = {}
            for spec in a.specs.split(","):
                rule, val = spec.split(":")
                if rule == "fixed":
                    select = lambda P: P.top_mask(P.head_order("rho"), int(val))
                elif rule == "err":
                    select = lambda P: P.auto_select(float(val), "sens")
                else:
                    select = lambda P: P.auto_select_kl(float(val), "sens")
                P.support_pass(Xs_t, ys_t, select=select)
                r = {"n": int(P.shared["fixed"].sum()), "fixed_per_block": P.shared["fixed"].sum(1).tolist(),
                     **quality(P.serial(Xq_t, a.tile), ref)}
                if a.time:
                    r.update(stages_ms=stage_ms(a.reps), query_ms=wall(lambda: P.serial(Xq_t, a.tile), a.reps),
                             support_ms=wall(lambda: P.support_pass(Xs_t, ys_t, select=select), a.reps))
                res["auto"][spec] = r
                print("auto", spec, r, flush=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
