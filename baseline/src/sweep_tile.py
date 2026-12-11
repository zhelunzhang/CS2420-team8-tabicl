"""Tile size x table width sweep: query-phase time and peak GPU memory of serial and two-stream
tiling for each tile size, against the untiled pass. Usage: python src/sweep_tile.py --data synth --features 512"""
import argparse
import gc
import json
import os
import statistics
import time

import torch

from bench import ROOT, load_data, load_model
from tiling import TiledTabICL


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="synth")
    ap.add_argument("--features", type=int, default=None)
    ap.add_argument("--support", type=int, default=2048)
    ap.add_argument("--query", type=int, default=8192)
    ap.add_argument("--tiles", default="16,32,64,128,256,512,1024,2048,4096,8192")
    ap.add_argument("--reps", type=int, default=7)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--amp", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    Xs, ys, Xq, yq = load_data(a.data, a.support, a.query, a.seed, a.features)
    Xs_t, Xq_t = torch.from_numpy(Xs).to(dev), torch.from_numpy(Xq).to(dev)
    ys_t = torch.from_numpy(ys).float().to(dev)
    P = TiledTabICL(load_model(), dev, amp=a.amp)
    Q = len(Xq)
    res = {"args": vars(a), "gpu": torch.cuda.get_device_name(0), "S": len(Xs), "Q": Q, "F": Xs.shape[1],
           "gpu_total_MiB": torch.cuda.get_device_properties(0).total_memory / 2**20, "tiles": {}}

    def measure(fn):
        """median ms / peak GPU MiB above the resting allocation, or None on OOM."""
        oom = False
        try:
            for _ in range(a.warmup):
                fn()
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
            base = torch.cuda.memory_allocated()
            ts = []
            for _ in range(a.reps):
                torch.cuda.synchronize(); t0 = time.perf_counter(); fn(); torch.cuda.synchronize()
                ts.append((time.perf_counter() - t0) * 1e3)
            return {"median_ms": statistics.median(ts), "min_ms": min(ts),
                    "peak_gpu_MiB": (torch.cuda.max_memory_allocated() - base) / 2**20}
        except torch.OutOfMemoryError:
            oom = True
        if oom:
            gc.collect(); torch.cuda.empty_cache()
            return None

    with torch.no_grad():
        res["untiled"] = measure(lambda: P.untiled(Xs_t, ys_t, Xq_t))
        print("untiled", res["untiled"], flush=True)
        res["support_pass"] = measure(lambda: P.support_pass(Xs_t, ys_t))
        print("support", res["support_pass"], flush=True)
        ref = P.serial(Xq_t, 128)
        dead = set()
        for t in sorted({min(int(x), Q) for x in a.tiles.split(",")}):
            r = {}
            for name, fn in (("serial", lambda: P.serial(Xq_t, t)), ("two_stream", lambda: P.two_stream(Xq_t, t))):
                if name in dead:  # a smaller tile already ran out of memory
                    r[name] = None
                    continue
                r[name] = measure(fn)
                if r[name] is None:
                    dead.add(name)
                else:
                    out = fn()
                    r[name]["max_abs_logit_diff"] = float((out - ref).abs().max())
                    r[name]["pred_agree"] = float((out.argmax(-1) == ref.argmax(-1)).float().mean())
                    del out
            res["tiles"][str(t)] = r
            print(t, r, flush=True)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
