"""Benchmark tiling schemes for TabICLv2 on one table. Writes one JSON per run.

Example: python src/bench.py --data htru2 --support 2048 --query 8192 --tile 128
"""
import argparse
import json
import os
import statistics
import sys
import threading
import time

import numpy as np
import psutil
import torch

sys.path.insert(0, os.path.dirname(__file__))
from tiling import TiledTabICL, Timer  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_model():
    from huggingface_hub import hf_hub_download
    from tabicl._model.tabicl import TabICL

    ck = torch.load(
        hf_hub_download("jingang/TabICL", "tabicl-classifier-v2-20260212.ckpt"), map_location="cpu", weights_only=True
    )
    m = TabICL(**ck["config"])
    m.load_state_dict(ck["state_dict"])
    return m.eval()


def load_data(name, S, Q, seed, n_features=None):
    """Returns standardized support/query splits. 'synth' makes a random wide table."""
    rng = np.random.default_rng(seed)
    if name == "synth":
        Fdim = n_features or 512
        X = rng.standard_normal((S + Q, Fdim), dtype=np.float32)
        w = rng.standard_normal(Fdim) / np.sqrt(Fdim)
        y = (X @ w + 0.3 * rng.standard_normal(S + Q) > 0).astype(np.int64)
    else:
        d = np.load(os.path.join(ROOT, "data", f"{name}.npz"))
        X, y = d["X"], d["y"]
        idx = rng.permutation(len(X))[: S + Q]
        X, y = X[idx], y[idx]
        if n_features:
            X = X[:, :n_features]
    Q = len(X) - S
    Xs, Xq = X[:S], X[S:]
    mu, sd = Xs.mean(0), Xs.std(0) + 1e-6
    Xs, Xq = np.clip((Xs - mu) / sd, -10, 10), np.clip((Xq - mu) / sd, -10, 10)
    # relabel classes by the support set (query rows of unseen classes simply count as errors)
    classes = np.unique(y[:S])
    ys = np.searchsorted(classes, y[:S])
    yq = np.where(np.isin(y[S:], classes), np.searchsorted(classes, y[S:]), -1)
    return Xs, ys, Xq, yq


class RSSPeak:
    """Samples host RSS in a background thread; reports peak increase over the starting RSS."""

    def __enter__(self):
        self.p = psutil.Process()
        self.base = self.peak = self.p.memory_info().rss
        self.stop = False
        self.th = threading.Thread(target=self._run)
        self.th.start()
        return self

    def _run(self):
        while not self.stop:
            self.peak = max(self.peak, self.p.memory_info().rss)
            time.sleep(0.0005)

    def __exit__(self, *a):
        self.stop = True
        self.th.join()
        self.peak = max(self.peak, self.p.memory_info().rss)
        self.delta_mib = (self.peak - self.base) / 2**20


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="htru2")
    ap.add_argument("--support", type=int, default=2048)
    ap.add_argument("--query", type=int, default=8192)
    ap.add_argument("--tile", type=int, default=128)
    ap.add_argument("--features", type=int, default=None)
    ap.add_argument("--reps", type=int, default=20)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--amp", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n_fix", type=int, default=12)
    ap.add_argument("--skip_untiled", action="store_true", help="skip when the untiled pass would not fit")
    ap.add_argument("--only_shared", action="store_true", help="only reference + serial tiling + shared maps")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    dev = "cuda"
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    Xs, ys, Xq, yq = load_data(a.data, a.support, a.query, a.seed, a.features)
    Xs_t, Xq_t = torch.from_numpy(Xs).to(dev), torch.from_numpy(Xq).to(dev)
    ys_t = torch.from_numpy(ys).float().to(dev)
    P = TiledTabICL(load_model(), dev, amp=a.amp)
    Fdim, G = Xs.shape[1], Xs.shape[1] + 4
    res = {
        "args": vars(a),
        "gpu": torch.cuda.get_device_name(0),
        "torch": torch.__version__,
        "S": len(Xs), "Q": len(Xq), "F": Fdim, "n_classes": int(ys.max()) + 1,
        "n_tiles": -(-len(Xq) // a.tile),
        "col_out_full_MiB": len(Xq) * G * 128 * 4 / 2**20,
        "col_out_tile_MiB": a.tile * G * 128 * 4 / 2**20,
    }
    print(json.dumps({k: v for k, v in res.items() if k != "args"}), flush=True)

    def sync():
        torch.cuda.synchronize()

    def bench(fn, reps=a.reps, warmup=a.warmup):
        """Median/min wall time (ms) and peak GPU memory (MiB) of fn()."""
        for _ in range(warmup):
            fn()
        ts = []
        sync()
        torch.cuda.reset_peak_memory_stats()
        base = torch.cuda.memory_allocated()
        for _ in range(reps):
            sync()
            t0 = time.perf_counter()
            fn()
            sync()
            ts.append((time.perf_counter() - t0) * 1e3)
        ts.sort()
        return {
            "median_ms": statistics.median(ts), "min_ms": ts[0],
            "p25_ms": ts[len(ts) // 4], "p75_ms": ts[(3 * len(ts)) // 4],
            "peak_gpu_MiB": (torch.cuda.max_memory_allocated() - base) / 2**20,
        }

    def stages(fn, reps=5):
        """Per-stage times (ms, median over reps) using synchronized timers."""
        acc = {}
        for _ in range(reps):
            t = Timer(dev)
            fn(t)
            for k, v in t.t.items():
                acc.setdefault(k, []).append(v * 1e3)
        return {k: statistics.median(v) for k, v in acc.items()}

    def quality(out, ref=None):
        pred = out.argmax(-1).cpu().numpy()
        q = {"acc": float((pred == yq).mean())}
        if ref is not None:
            q["max_abs_logit_diff"] = float((out - ref).abs().max())
            q["pred_agree"] = float((out.argmax(-1) == ref.argmax(-1)).float().mean())
            q["bit_identical"] = bool(torch.equal(out, ref))
            lp, lq = torch.log_softmax(ref / 0.9, -1), torch.log_softmax(out / 0.9, -1)
            q["mean_kl"] = float((lp.exp() * (lp - lq)).sum(-1).mean())  # KL(reference || variant)
        return q

    with torch.no_grad():
        # ---- reference outputs
        ref = None
        if not a.skip_untiled:
            try:
                ref = P.untiled(Xs_t, ys_t, Xq_t)
                res["untiled"] = {**quality(ref), **bench(lambda: P.untiled(Xs_t, ys_t, Xq_t)),
                                  "stages_ms": stages(lambda t: P.untiled(Xs_t, ys_t, Xq_t, t))}
            except torch.OutOfMemoryError:
                ref = None
                res["untiled"] = {"oom": True}
            if ref is None:  # outside the except block so the failed frames' tensors are released
                import gc
                gc.collect()
                torch.cuda.empty_cache()
            print("untiled", res["untiled"], flush=True)

        res["support_pass"] = bench(lambda: P.support_pass(Xs_t, ys_t))
        res["cache_MiB"] = {
            "col_inducing_kv": sum(e.key.numel() + e.value.numel() for e in P.cache.col_cache.kv.values())
            * P.cache.col_cache.kv[0].key.element_size() / 2**20,
            "icl_kv": sum(e.key.numel() + e.value.numel() for e in P.cache.icl_cache.kv.values())
            * P.cache.icl_cache.kv[0].key.element_size() / 2**20,
        }
        print("support_pass", res["support_pass"], res["cache_MiB"], flush=True)

        schemes = {
            "serial_tiled": lambda: P.serial(Xq_t, a.tile),
            "serial_tiled_icl_per_tile": lambda: P.serial(Xq_t, a.tile, icl_per_tile=True),
            "two_stream": lambda: P.two_stream(Xq_t, a.tile),
            "two_stream_naive_handoff": lambda: P.two_stream(Xq_t, a.tile, slots=False),
            "store_gpu_then_row": lambda: P.store_then_row(Xq_t, a.tile, host=False),
            "store_host_then_row": lambda: P.store_then_row(Xq_t, a.tile, host=True),
        }
        if a.only_shared:
            schemes = {"serial_tiled": schemes["serial_tiled"]}
        if ref is None:
            ref = schemes["serial_tiled"]().clone()
            res["reference"] = "serial_tiled"
        for name, fn in schemes.items():
            res[name] = {**quality(fn(), ref), **bench(fn)}
            print(name, res[name], flush=True)
        res["serial_tiled"]["stages_ms"] = stages(lambda t: P.serial(Xq_t, a.tile, timer=t))
        if not a.only_shared:
            res["serial_tiled_icl_per_tile"]["stages_ms"] = stages(lambda t: P.serial(Xq_t, a.tile, True, timer=t))

            # ---- interleaved A/B of serial vs two-stream (robust to drift on a shared node)
            pairs = []
            for _ in range(a.reps):
                t = []
                for fn in (schemes["serial_tiled"], schemes["two_stream"]):
                    sync(); t0 = time.perf_counter(); fn(); sync(); t.append((time.perf_counter() - t0) * 1e3)
                pairs.append(t)
            ser, two = statistics.median(p[0] for p in pairs), statistics.median(p[1] for p in pairs)
            res["two_stream_vs_serial"] = {"serial_ms": ser, "two_stream_ms": two, "speedup_pct": (ser / two - 1) * 100}
            print("two_stream_vs_serial", res["two_stream_vs_serial"], flush=True)

            # ---- host memory: keep the whole column output on the host vs recompute per tile
            hm = {}
            for name in ("store_host_then_row", "serial_tiled"):
                d = []
                for _ in range(5):
                    with RSSPeak() as r:
                        schemes[name]()
                    d.append(r.delta_mib)
                hm[name + "_peak_rss_delta_MiB"] = statistics.median(d)
            hm["process_rss_MiB"] = psutil.Process().memory_info().rss / 2**20
            res["host_memory"] = hm
            print("host_memory", hm, flush=True)

        # ---- shared attention maps (approximate): sweep number of fixed heads.
        # "both": support rows after the 64-row calibration tile and all query rows use the kept
        # maps (the team's Tiling 5). "query_only": support computed exactly, only query tiles share.
        res["shared_maps"] = {}
        exact_row = res["serial_tiled"]["stages_ms"]["row"]
        for mode in ("both", "query_only"):
            for n_fix in sorted({0, 6, a.n_fix, 18, 24}):
                if mode == "both":
                    P.support_pass(Xs_t, ys_t, n_fix=n_fix)
                else:
                    P.support_pass(Xs_t, ys_t)
                    P.calibrate_shared(n_fix)
                sh = P.shared
                r = {**quality(schemes["serial_tiled"](), ref), **bench(schemes["serial_tiled"], reps=max(3, a.reps // 2)),
                     "stages_ms": stages(lambda t: P.serial(Xq_t, a.tile, timer=t)),
                     "fixed_per_block": sh["fixed"].sum(1).tolist()}
                r["row_speedup_pct_vs_exact"] = (exact_row / r["stages_ms"]["row"] - 1) * 100
                if mode == "both":
                    r["support_pass"] = bench(lambda: P.support_pass(Xs_t, ys_t, n_fix=n_fix), reps=5, warmup=1)
                res["shared_maps"][f"{mode}_{n_fix}"] = r
                print("shared", mode, n_fix, r, flush=True)
        res["shared_maps"]["head_rho_scores"] = sh["scores"].tolist()
        P.support_pass(Xs_t, ys_t)

    out = a.out or os.path.join(
        ROOT, "results", f"{a.data}_S{len(Xs)}_Q{len(Xq)}_F{Fdim}_t{a.tile}_{'amp' if a.amp else 'fp32'}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(res, open(out, "w"), indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
