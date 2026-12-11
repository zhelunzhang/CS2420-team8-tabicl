"""One fresh benchmark process: one workload, either all arms timed together or one arm's memory.

Not meant to be called by hand; ``run.py`` builds the command lines. Two modes:

``timing``
    Fit one cached and one uncached estimator, check every arm's predictions
    against the reference arm, then time warm ``predict_proba`` for all arms in
    shuffled, interleaved rounds. All arms share the fitted estimators, so the
    cache and weights are identical across arms; memory peaks in this mode are
    therefore process totals and are not reported as an arm's requirement.

``memory``
    One arm alone in the process: peak GPU allocator memory and peak host
    memory of fit and of one warm prediction, plus where each stage output was
    placed.
"""

from __future__ import annotations

import argparse
import contextlib
import gc
import json
import os
import platform
import random
import resource
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import suite  # noqa: E402
from tabicl import FastConfig, TabICLClassifier  # noqa: E402
from tabicl._model import stage_pipeline  # noqa: E402
from tabicl._model.inference import InferenceManager  # noqa: E402
from tabicl._model.tabicl import TabICL  # noqa: E402

PARITY = {
    # max |p - p_ref| over all queries and classes, and minimum class agreement
    "fp32": dict(probability_atol=1e-3, min_class_agreement=0.999),
    # AMP results depend on batch shape, so tiled execution is close, not equal
    "auto": dict(probability_atol=2e-2, min_class_agreement=0.99),
}


def sync(device: str) -> None:
    if device == "cuda":
        torch.cuda.synchronize()


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=HERE, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return os.environ.get("TABICL_FAST_COMMIT", "unknown")


def environment(device: str) -> dict:
    import tabicl

    info = dict(
        python=platform.python_version(),
        platform=platform.platform(),
        torch=str(torch.__version__),
        tabicl_file=str(Path(tabicl.__file__).resolve()),
        fork_commit=git_commit(),
        suite_sha256=suite.suite_sha256(),
        device=device,
        cpu_count=os.cpu_count(),
        torch_threads=torch.get_num_threads(),
        time_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    )
    if device == "cuda":
        properties = torch.cuda.get_device_properties(0)
        info.update(
            gpu=torch.cuda.get_device_name(0),
            gpu_total_memory_bytes=int(properties.total_memory),
            cuda_runtime=torch.version.cuda,
            cudnn=torch.backends.cudnn.version(),
            tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32, cudnn=torch.backends.cudnn.allow_tf32),
        )
    return info


def random_checkpoint(path: Path) -> Path:
    """A checkpoint with the default architecture and random weights (harness tests only)."""
    if not path.exists():
        torch.manual_seed(0)
        config = dict(max_classes=10, zero_init=False)
        model = TabICL(**config)
        with torch.no_grad():
            for p in model.parameters():
                if p.ndim > 1:
                    torch.nn.init.normal_(p, std=0.05)
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(dict(config=config, state_dict=model.state_dict()), path)
    return path


def make_estimator(args, workload: suite.Workload, kv_cache: bool, tied: dict = None) -> TabICLClassifier:
    amp = "auto" if workload.precision == "auto" else False
    return TabICLClassifier(
        n_estimators=workload.n_estimators,
        kv_cache=kv_cache,
        # Approximate arms calibrate their tied-row maps while the cache is built.
        inference_config=None if tied is None else {"TIED_ROWS": dict(tied)},
        device=args.device,
        use_amp=amp,
        use_fa3=amp,
        model_path=args.checkpoint,
        allow_auto_download=args.checkpoint is None,
        random_state=0,
        verbose=False,
    )


def set_fast(estimator: TabICLClassifier, arm: suite.Arm, max_graph_plans: int) -> FastConfig:
    options = dict(arm.fast or {})
    if options:
        options.setdefault("max_graph_plans", max_graph_plans)
    fast = FastConfig.coerce(options or None)
    estimator.inference_config_.FAST_CONFIG = fast
    return fast


def compare_approx(proba: np.ndarray, reference: np.ndarray, y: np.ndarray) -> dict:
    """An approximate arm against stock_kv: the 03_tiedrow gate, not the exact parity gate."""
    gate = suite.APPROX_GATE
    p_ref = np.clip(reference.astype(np.float64), 1e-12, 1.0)
    p_arm = np.clip(proba.astype(np.float64), 1e-12, 1.0)
    kl = float((p_ref * (np.log(p_ref) - np.log(p_arm))).sum(1).mean())
    agreement = float((proba.argmax(1) == reference.argmax(1)).mean())
    accuracy, reference_accuracy = float((proba.argmax(1) == y).mean()), float((reference.argmax(1) == y).mean())
    return dict(
        approximate=True,
        finite=bool(np.isfinite(proba).all()),
        kl_reference_to_arm=kl,
        probability_max_abs_diff=float(np.abs(p_arm - p_ref).max()),
        class_agreement=agreement,
        accuracy=accuracy,
        accuracy_loss=reference_accuracy - accuracy,
        log_loss=float(-np.log(p_arm[np.arange(len(y)), y]).mean()),
        gate=gate,
        passed=bool(
            np.isfinite(proba).all()
            and kl <= gate["max_kl"]
            and agreement >= gate["min_class_agreement"]
            and reference_accuracy - accuracy <= gate["max_accuracy_loss"]
        ),
    )


def tied_summary(estimator: TabICLClassifier) -> dict:
    """Which heads were tied, per normalisation method of the fitted ensemble."""
    caches = getattr(estimator, "model_kv_cache_", None) or {}
    return {name: cache.row_maps.summary() for name, cache in caches.items() if cache.row_maps is not None}


def compare(proba: np.ndarray, reference: np.ndarray, y: np.ndarray, precision: str) -> dict:
    gate = PARITY[precision]
    difference = float(np.abs(proba.astype(np.float64) - reference.astype(np.float64)).max())
    agreement = float((proba.argmax(1) == reference.argmax(1)).mean())
    clipped = np.clip(proba.astype(np.float64), 1e-12, 1.0)
    return dict(
        finite=bool(np.isfinite(proba).all()),
        probability_max_abs_diff=difference,
        class_agreement=agreement,
        accuracy=float((proba.argmax(1) == y).mean()),
        log_loss=float(-np.log(clipped[np.arange(len(y)), y]).mean()),
        gate=gate,
        passed=bool(
            np.isfinite(proba).all()
            and difference <= gate["probability_atol"]
            and agreement >= gate["min_class_agreement"]
        ),
    )


@contextlib.contextmanager
def placement_log(events: list):
    """Record where stage outputs are placed (GPU, host or disk) during a prediction."""
    resolve, allocate = InferenceManager._resolve_offload_mode, InferenceManager._allocate_output_buffer

    def logged_resolve(self, output_mb, gpu_free_mb, cpu_free_mb, disk_free_mb):
        mode, reason = resolve(self, output_mb, gpu_free_mb, cpu_free_mb, disk_free_mb)
        events.append(dict(stage=self.enc_name, event="resolve", requested=self.offload_mode.name, mode=mode.name,
                           reason=reason.key, output_mb=float(output_mb), gpu_free_mb=float(gpu_free_mb)))
        return mode, reason

    def logged_allocate(self, mode, shape, dtype):
        out, info = allocate(self, mode, shape, dtype)
        device = str(getattr(out, "device", "disk"))
        events.append(dict(stage=self.enc_name, event="allocate", requested=mode.name, device=device,
                           mb=float(self._estimate_tensor_mb(tuple(shape), dtype))))
        return out, info

    InferenceManager._resolve_offload_mode, InferenceManager._allocate_output_buffer = logged_resolve, logged_allocate
    try:
        yield
    finally:
        InferenceManager._resolve_offload_mode, InferenceManager._allocate_output_buffer = resolve, allocate


@contextlib.contextmanager
def model_timer(estimator: TabICLClassifier, device: str, totals: dict):
    """Accumulate device-synchronised time spent inside the model's forward calls."""
    model = estimator.model_
    saved = {}

    def wrap(name):
        original = getattr(model, name)

        def timed(*a, **k):
            sync(device)
            start = time.perf_counter()
            out = original(*a, **k)
            sync(device)
            totals[name] = totals.get(name, 0.0) + time.perf_counter() - start
            return out

        saved[name] = name in model.__dict__
        model.__dict__[name] = timed

    for name in ("forward", "forward_with_cache"):
        wrap(name)
    try:
        yield
    finally:
        for name, existed in saved.items():
            if not existed:
                model.__dict__.pop(name, None)


def summarise_placement(events: list) -> dict:
    host = [e for e in events if (e["event"] == "allocate" and not e["device"].startswith("cuda"))
            or (e["event"] == "resolve" and e["mode"] != "GPU")]
    return dict(
        events=len(events),
        host_or_disk_events=len(host),
        host_or_disk_mb=float(sum(e.get("mb", e.get("output_mb", 0.0)) for e in host)),
        silent_gpu_fallbacks=sum(1 for e in events if e["event"] == "resolve" and e["requested"] == "GPU"
                                 and e["mode"] != "GPU"),
        detail=host[:20],
    )


def peak_rss_bytes() -> int:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == "darwin" else peak * 1024)


def prepare(args):
    workload = suite.Workload(**json.loads(args.workload))
    torch.manual_seed(20261128 + args.session)
    np.random.seed(20261128 + args.session)
    if args.threads:
        torch.set_num_threads(args.threads)
    if args.device == "cuda":
        assert torch.cuda.is_available(), "CUDA requested but not available"
        if workload.gpu_cap_gb is not None:
            total = torch.cuda.get_device_properties(0).total_memory
            torch.cuda.set_per_process_memory_fraction(min(1.0, workload.gpu_cap_gb * 1024**3 / total), 0)
    if args.random_weights:
        args.checkpoint = str(random_checkpoint(Path(args.data_dir) / "random-weights.ckpt"))
    Xs, ys, Xq, yq, metadata = suite.load_dataset(workload.dataset, workload.support, workload.queries,
                                                   Path(args.data_dir), seed=0)
    arms = suite.build_arms(json.loads(args.tiles), approx=args.approx)
    if args.device != "cuda" and not args.keep_cuda_arms:
        arms = [a for a in arms if not a.cuda_only]
    record = dict(
        mode=args.mode,
        workload=dict(key=workload.key, **vars(workload)),
        session=args.session,
        data=metadata,
        environment=environment(args.device),
        random_weights=bool(args.random_weights),
        checkpoint=args.checkpoint or "default download (tabicl-classifier-v2-20260212.ckpt)",
        parity_gate=PARITY[workload.precision],
        status="running",
    )
    return workload, (Xs, ys, Xq, yq), arms, record


# ---------------------------------------------------------------------------
# Timing mode
# ---------------------------------------------------------------------------
def run_timing(args) -> dict:
    workload, (Xs, ys, Xq, yq), arms, record = prepare(args)
    device = args.device
    record.update(arms={}, timings=[], fits={}, rounds=args.rounds, warmups=args.warmups,
                  memory_note="Estimators and captured graphs of all arms are resident together; peaks in this "
                              "mode are process totals, not an arm's requirement. See the memory records.")

    estimators = {}
    for arm in arms:
        name = arm.fit_key
        if name in record["fits"]:
            continue
        try:
            estimator = make_estimator(args, workload, arm.kv_cache, arm.tied)
            sync(device)
            start = time.perf_counter()
            estimator.fit(Xs, ys)
            sync(device)
            record["fits"][name] = dict(seconds=time.perf_counter() - start, status="ok")
            if arm.tied is not None:
                record["fits"][name]["tied"] = tied_summary(estimator)
            estimators[name] = estimator
        except Exception as error:  # an arm family that cannot run is an outcome, not a crash
            record["fits"][name] = dict(status="failed", error=f"{type(error).__name__}: {error}"[:500])
    if device == "cuda":
        record["resident_after_fit_bytes"] = dict(allocated=torch.cuda.memory_allocated(),
                                                  reserved=torch.cuda.memory_reserved())

    # Approximate arms pay for calibration at fit. The first fits above include one-off
    # start-up cost, so cached fits are timed again, warm and interleaved, for a fair ratio.
    if any(arm.approximate for arm in arms):
        cached = [key for key in estimators if key.startswith("kv")]
        rng = random.Random(20261129 + args.session)
        for _ in range(3):
            order = cached.copy()
            rng.shuffle(order)
            for key in order:
                sync(device)
                start = time.perf_counter()
                estimators[key].fit(Xs, ys)
                sync(device)
                record["fits"][key].setdefault("warm_refit_seconds", []).append(time.perf_counter() - start)

    def predict(arm: suite.Arm) -> np.ndarray:
        estimator = estimators[arm.fit_key]
        set_fast(estimator, arm, args.max_graph_plans)
        return estimator.predict_proba(Xq)

    # Parity pass (also the first, untimed call of every arm: captures happen here).
    probabilities = {}
    for arm in arms:
        entry = dict(kv_cache=arm.kv_cache, fast=arm.fast, stock=arm.stock, tied=arm.tied,
                     approximate=arm.approximate, fit_key=arm.fit_key, status="ok")
        record["arms"][arm.name] = entry
        if arm.fit_key not in estimators:
            entry.update(status="failed", error="estimator fit failed")
            continue
        fast = FastConfig.coerce(dict(arm.fast) if arm.fast else None)
        entry["execution_mode"] = stage_pipeline.execution_mode(fast, torch.device(device))
        try:
            start = time.perf_counter()
            probabilities[arm.name] = predict(arm)
            sync(device)
            entry["first_call_seconds"] = time.perf_counter() - start
            if arm.kv_cache:
                stats = stage_pipeline.stage_stats(estimators[arm.fit_key].model_)
                if fast.query_tile_size is not None:
                    entry["tile_rows"] = stats["last_tile"]  # the tile actually used (resolves "auto")
                if fast.query_tile_size == "auto":
                    entry["auto_tile"] = stats["last_auto_tile"]
        except Exception as error:
            entry.update(status="failed", error=f"{type(error).__name__}: {error}"[:500],
                         traceback=traceback.format_exc()[-1500:])
            gc.collect()
            if device == "cuda":
                torch.cuda.empty_cache()
    reference = probabilities.get(suite.REFERENCE_ARM)
    for arm in arms:
        entry = record["arms"][arm.name]
        if arm.name in probabilities and reference is not None:
            if arm.approximate:
                entry["parity"] = compare_approx(probabilities[arm.name], reference, yq)
            else:
                entry["parity"] = compare(probabilities[arm.name], reference, yq, workload.precision)
    if args.save_probabilities:
        np.savez_compressed(Path(args.out).with_suffix(".npz"), y=yq, **probabilities)
    runnable = [a for a in arms if record["arms"][a.name]["status"] == "ok"]

    # Warm-up, then interleaved timing rounds.
    for arm in runnable:
        for _ in range(args.warmups):
            predict(arm)
    sync(device)
    captures_before = stage_pipeline.stage_stats(estimators["kv"].model_) if "kv" in estimators else {}
    rng = random.Random(20261128 + args.session)
    for round_index in range(args.rounds):
        order = runnable.copy()
        rng.shuffle(order)
        for position, arm in enumerate(order):
            sync(device)
            if device == "cuda":
                torch.cuda.reset_peak_memory_stats()
            start = time.perf_counter()
            predict(arm)
            sync(device)
            seconds = time.perf_counter() - start
            timing = dict(arm=arm.name, round=round_index, position=position, seconds=seconds)
            if device == "cuda":
                timing.update(process_peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                              process_peak_reserved_bytes=torch.cuda.max_memory_reserved())
            record["timings"].append(timing)
    if "kv" in estimators:
        after = stage_pipeline.stage_stats(estimators["kv"].model_)
        record["graph_plans"] = dict(
            before_timing=captures_before, after_timing=after,
            captures_during_timing=after.get("captures", 0) - captures_before.get("captures", 0),
        )

    # Diagnostics, outside the timed rounds: time inside the model, and output placement.
    for arm in runnable:
        entry = record["arms"][arm.name]
        totals = {}
        with model_timer(estimators[arm.fit_key], device, totals):
            for _ in range(2):
                predict(arm)
        entry["model_seconds_per_call"] = sum(totals.values()) / 2
        events = []
        with placement_log(events):
            predict(arm)
        entry["placement"] = summarise_placement(events)
    record["status"] = "ok"
    return record


# ---------------------------------------------------------------------------
# Memory mode
# ---------------------------------------------------------------------------
def run_memory(args) -> dict:
    workload, (Xs, ys, Xq, yq), arms, record = prepare(args)
    device = args.device
    arm = next(a for a in arms if a.name == args.arm)
    record.update(arm=arm.name, fast=arm.fast)
    estimator = make_estimator(args, workload, arm.kv_cache, arm.tied)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    sync(device)
    start = time.perf_counter()
    estimator.fit(Xs, ys)
    sync(device)
    record["fit"] = dict(seconds=time.perf_counter() - start, peak_rss_bytes=peak_rss_bytes())
    if device == "cuda":
        record["fit"].update(peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                             peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                             resident_allocated_bytes=torch.cuda.memory_allocated())
    set_fast(estimator, arm, args.max_graph_plans)
    estimator.predict_proba(Xq)  # warm call: lazy state and graph capture
    sync(device)
    if device == "cuda":
        resident = torch.cuda.memory_allocated()
        torch.cuda.reset_peak_memory_stats()
    events = []
    start = time.perf_counter()
    with placement_log(events):
        proba = estimator.predict_proba(Xq)
    sync(device)
    record["predict"] = dict(seconds_single_call=time.perf_counter() - start, peak_rss_bytes=peak_rss_bytes(),
                             placement=summarise_placement(events), accuracy=float((proba.argmax(1) == yq).mean()))
    if device == "cuda":
        peak = torch.cuda.max_memory_allocated()
        record["predict"].update(
            resident_before_allocated_bytes=resident,
            peak_allocated_bytes=peak,
            peak_above_resident_bytes=peak - resident,
            peak_reserved_bytes=torch.cuda.max_memory_reserved(),
        )
    if arm.kv_cache:
        record["graph_plans"] = stage_pipeline.stage_stats(estimator.model_)
        record["tile_rows"] = record["graph_plans"].get("last_tile")
    if arm.tied is not None:
        record["tied"] = tied_summary(estimator)
    record["status"] = "ok"
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=["timing", "memory"], required=True)
    parser.add_argument("--workload", required=True, help="JSON of suite.Workload fields")
    parser.add_argument("--tiles", required=True, help='JSON list of tile sizes; may contain "auto"')
    parser.add_argument("--approx", action="store_true", help="include the approximate (tied row attention) arms")
    parser.add_argument("--out", required=True)
    parser.add_argument("--arm", help="memory mode: the arm to measure")
    parser.add_argument("--session", type=int, default=0)
    parser.add_argument("--rounds", type=int, default=7)
    parser.add_argument("--warmups", type=int, default=2)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--data-dir", default=str(HERE / "data"))
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--random-weights", action="store_true")
    parser.add_argument("--keep-cuda-arms", action="store_true",
                        help="keep CUDA-only arms on other devices (they degrade to serial tiles)")
    parser.add_argument("--max-graph-plans", type=int, default=16)
    parser.add_argument("--threads", type=int, default=0)
    parser.add_argument("--save-probabilities", action="store_true")
    args = parser.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        record = run_timing(args) if args.mode == "timing" else run_memory(args)
    except Exception as error:
        fields = json.loads(args.workload)
        record = dict(mode=args.mode, workload=dict(key=suite.Workload(**fields).key, **fields),
                      session=args.session, arm=args.arm,
                      status="failed", error=f"{type(error).__name__}: {error}"[:800],
                      traceback=traceback.format_exc()[-3000:])
    out.write_text(json.dumps(record, indent=1, allow_nan=True) + "\n")
    print(json.dumps(dict(out=str(out), status=record["status"], error=record.get("error"))), flush=True)
    sys.exit(0 if record["status"] == "ok" else 1)


if __name__ == "__main__":
    main()
