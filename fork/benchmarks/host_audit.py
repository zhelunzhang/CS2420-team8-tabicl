"""Host-side audit: what one tile costs before any kernel does useful work.

    python benchmarks/host_audit.py --device cuda --out results/host_audit.json
    python benchmarks/host_audit.py --device cpu

Random weights, default architecture, no checkpoint and no dataset needed; about
a minute. It reports, per execution mode:

* ``ops_per_tile``            top-level tensor operations the column and row stage
                              dispatch for one more tile (independent of tile size);
* ``cuda_kernels_per_tile``   CUDA kernel launches for one more tile (CUDA only);
* ``host_reads``              conversions of a tensor to a Python value per prediction
                              (each waits for the device);
* ``memory_queries``          calls to ``torch.cuda.mem_get_info`` per prediction (CUDA only);
* ``ms_per_tile_launch_bound`` wall time per tile when tiles are tiny (8 rows x 8
                              features), so that almost all of it is dispatch and
                              launch overhead rather than arithmetic.

The last number times the number of tiles is a floor on what small tiles cost
on this machine; compare it with the tile sweep in ``REPORT.md``.
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

import torch
from torch.profiler import ProfilerActivity, profile

from tabicl import FastConfig, InferenceConfig
from tabicl._model import stage_pipeline
from tabicl._model.inference_config import MgrConfig
from tabicl._model.tabicl import TabICL

MODES = {
    "stock_kv": None,
    "managed_tiles_planned_per_tile": dict(retain_allocator_cache=True),
    "tiled (managed, plan reused)": dict(preset="tiled"),
    "tiled_fixed": dict(preset="tiled_fixed"),
    "overlap": dict(preset="overlap"),
    "graph_serial": dict(preset="graph_serial"),
    "graph_overlap": dict(preset="graph_overlap"),
}
CUDA_ONLY = {"overlap", "graph_serial", "graph_overlap"}


def fast_config(options, tile):
    if options is None:
        return None
    return FastConfig.coerce(dict(options, query_tile_size=tile, max_graph_plans=16))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    device = torch.device(args.device)
    cuda = device.type == "cuda"

    torch.manual_seed(0)
    model = TabICL(zero_init=False).eval().requires_grad_(False).to(device)
    base = dict(device=args.device, use_amp=False, use_fa3=False, offload=False)

    def config(fast):
        return InferenceConfig(COL_CONFIG=MgrConfig(**base), ROW_CONFIG=MgrConfig(**base),
                               ICL_CONFIG=MgrConfig(**base), FAST_CONFIG=fast)

    def data(queries, features, support=64):
        g = torch.Generator().manual_seed(1)
        X_train = torch.randn(1, support, features, generator=g).to(device)
        X_test = torch.randn(1, queries, features, generator=g).to(device)
        y_train = (torch.arange(support) % 3).float().unsqueeze(0).to(device)
        return X_train, y_train, X_test

    @torch.no_grad()
    def fit(X_train, y_train):
        model.forward_with_cache(X_train=X_train, y_train=y_train, cache_mode="kv", inference_config=config(None))
        return model._cache

    @torch.no_grad()
    def predict(cache, X_test, fast):
        out = model.forward_with_cache(X_test=X_test, cache=cache, inference_config=config(fast))
        if cuda:
            torch.cuda.synchronize()
        return out

    def count_ops(cache, X_test, fast):
        predict(cache, X_test, fast)
        activities = [ProfilerActivity.CPU] + ([ProfilerActivity.CUDA] if cuda else [])
        with profile(activities=activities) as prof:
            predict(cache, X_test, fast)
        events = prof.events()
        ops = sum(1 for e in events if e.name.startswith("aten::")
                  and (e.cpu_parent is None or not e.cpu_parent.name.startswith("aten::")))
        kernels = sum(1 for e in events if str(getattr(e, "device_type", "")).endswith("CUDA")) if cuda else None
        return ops, kernels

    def count_calls(cache, X_test, fast):
        reads, queries = dict(n=0), dict(n=0)
        saved = {}
        for name in ("__bool__", "item", "tolist", "__int__", "__float__", "__index__"):
            original = saved[name] = getattr(torch.Tensor, name)

            def counted(self, *a, _original=original, **k):
                reads["n"] += 1
                return _original(self, *a, **k)

            setattr(torch.Tensor, name, counted)
        real_query = torch.cuda.mem_get_info if cuda else None
        if cuda:
            torch.cuda.mem_get_info = lambda *a, **k: (queries.__setitem__("n", queries["n"] + 1), real_query(*a, **k))[1]
        try:
            predict(cache, X_test, fast)
        finally:
            for name, original in saved.items():
                setattr(torch.Tensor, name, original)
            if cuda:
                torch.cuda.mem_get_info = real_query
        return reads["n"], (queries["n"] if cuda else None)

    results = {}
    # Operation counts: 8 tiles against 4 tiles of 64 rows at 32 features; the difference
    # divided by 4 is exactly what one more tile dispatches.
    X_train, y_train, X_test = data(queries=8 * 64, features=32)
    cache = fit(X_train, y_train)
    X_half = X_test[:, : 4 * 64].contiguous()
    full_ops, full_kernels = count_ops(cache, X_test, None)
    # Launch-bound timing: 200 tiles of 8 rows at 8 features.
    Xs, ys, Xq = data(queries=200 * 8, features=8)
    small = fit(Xs, ys)

    for name, options in MODES.items():
        if name in CUDA_ONLY and not cuda:
            continue
        entry = results[name] = {}
        fast = fast_config(options, 64)
        ops, kernels = count_ops(cache, X_test, fast)
        entry["ops_total_8_tiles"] = ops
        if options is not None:
            half_ops, half_kernels = count_ops(cache, X_half, fast)
            entry["ops_per_tile"] = (ops - half_ops) / 4
            if cuda:
                entry["cuda_kernels_per_tile"] = (kernels - half_kernels) / 4
        entry["host_reads"], entry["memory_queries"] = count_calls(cache, X_test, fast)
        tiny = fast_config(options, 8)
        for _ in range(2):
            predict(small, Xq, tiny)
        seconds = []
        for _ in range(5):
            start = time.perf_counter()
            predict(small, Xq, tiny)
            seconds.append(time.perf_counter() - start)
        entry["seconds_200_tiny_tiles"] = statistics.median(seconds)
        results[name] = entry
        stage_pipeline.clear_stage_plans(model)
    stock = results["stock_kv"]["seconds_200_tiny_tiles"]
    for name, entry in results.items():
        if name != "stock_kv":
            entry["ms_per_tile_launch_bound"] = round((entry["seconds_200_tiny_tiles"] - stock) / 199 * 1e3, 3)

    record = dict(
        device=str(device), gpu=torch.cuda.get_device_name(0) if cuda else None, torch=str(torch.__version__),
        note="random weights; host-side counts and launch-bound timing only, not a performance result",
        stock_full_query=dict(ops=full_ops, cuda_kernels=full_kernels), modes=results,
    )
    text = json.dumps(record, indent=1)
    print(text)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(text + "\n")


if __name__ == "__main__":
    main()
