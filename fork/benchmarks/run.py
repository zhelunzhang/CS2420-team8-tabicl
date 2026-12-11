"""Run a benchmark tier: every workload in fresh processes, resumable.

    python benchmarks/run.py --tier quick --out results          # first look
    python benchmarks/run.py --tier discovery --out results
    python benchmarks/run.py --tier confirmation --out results
    python benchmarks/run.py --tier approx --out results         # approximate extension, own gate
    python benchmarks/run.py --check-data --tier discovery       # only download and describe the data
    python benchmarks/run.py --tier smoke --device cpu --random-weights --out /tmp/smoke   # harness check

Each (workload, session) is one process for timing, and each (workload, arm) one
more process for isolated memory. A job whose result file exists is skipped, so
an interrupted run continues where it stopped. Failed jobs write a result file
with ``status: failed`` and are reported by ``analyze.py``; rerun them with
``--retry-failed``.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import suite  # noqa: E402


def job_done(path: Path, retry_failed: bool) -> bool:
    if not path.exists():
        return False
    if not retry_failed:
        return True
    try:
        return json.loads(path.read_text()).get("status") == "ok"
    except Exception:
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tier", required=True, choices=sorted(suite.TIERS))
    parser.add_argument("--out", default=str(HERE / "results"))
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--data-dir", default=str(HERE / "data"))
    parser.add_argument("--checkpoint", default=None, help="local TabICL checkpoint; default downloads the release")
    parser.add_argument("--random-weights", action="store_true", help="harness tests only: no real checkpoint")
    parser.add_argument("--only", nargs="*", default=None, help="restrict to these dataset names")
    parser.add_argument("--sessions", type=int, default=None, help="override the tier's number of sessions")
    parser.add_argument("--rounds", type=int, default=None, help="override the tier's timing rounds")
    parser.add_argument("--skip-memory", action="store_true", help="skip the isolated per-arm memory processes")
    parser.add_argument("--memory-arms", nargs="*", default=None,
                        help="arms for the memory pass (default: both stock arms; fixed tiles at 128, 1,024 and auto; "
                             "graph overlap at 128; tied rows in the approx tier)")
    parser.add_argument("--keep-cuda-arms", action="store_true")
    parser.add_argument("--retry-failed", action="store_true")
    parser.add_argument("--check-data", action="store_true", help="load every dataset of the tier and print its shape")
    parser.add_argument("--timeout", type=int, default=3600, help="seconds per process")
    args = parser.parse_args()

    tier = suite.TIERS[args.tier]
    workloads = [w for w in tier.workloads if args.only is None or w.dataset in args.only]
    out = Path(args.out) / tier.name
    out.mkdir(parents=True, exist_ok=True)
    (out / "suite.json").write_text(json.dumps(dict(suite=suite.describe(), suite_sha256=suite.suite_sha256(),
                                                    tier=tier.name, argv=sys.argv), indent=1) + "\n")

    if args.check_data:
        seen = set()
        for workload in workloads:
            if workload.dataset in seen:
                continue
            seen.add(workload.dataset)
            largest = max((w for w in workloads if w.dataset == workload.dataset), key=lambda w: w.support + w.queries)
            try:
                *_, meta = suite.load_dataset(largest.dataset, largest.support, largest.queries, Path(args.data_dir))
                print(f"OK    {workload.dataset:18s} rows={meta['rows_available']:>7d} features={meta['features']:>4d} "
                      f"classes={meta['classes']:>2d} nan={meta['nan_fraction']:.3f}  "
                      f"{meta.get('openml_name') or meta.get('hf_file') or 'synthetic'}  "
                      f"(expected: {suite.DATASETS[workload.dataset].note})", flush=True)
            except Exception as error:
                print(f"FAIL  {workload.dataset:18s} {type(error).__name__}: {error}", flush=True)
        return

    arms = suite.build_arms(list(tier.tiles), tier.approx)
    if args.memory_arms is None:
        wanted = {"stock_nocache", "stock_kv", "fork_tiled_fixed_128", "fork_graph_overlap_128",
                  "fork_tiled_fixed_1024", "fork_tiled_fixed_auto", "approx_tied_rho"}
        if 128 not in tier.tiles:
            wanted |= {f"fork_tiled_fixed_{tier.tiles[0]}", f"fork_graph_overlap_{tier.tiles[0]}"}
        memory_arms = [a.name for a in arms if a.name in wanted]
    else:
        memory_arms = args.memory_arms
    if args.device != "cuda" and not args.keep_cuda_arms:
        cuda_only = {a.name for a in arms if a.cuda_only}
        memory_arms = [a for a in memory_arms if a not in cuda_only]

    sessions = args.sessions or tier.sessions
    rounds = args.rounds or tier.rounds
    jobs = []
    for workload in workloads:
        directory = out / workload.key
        for session in range(sessions):
            jobs.append((workload, directory / f"timing-s{session}.json",
                         ["--mode", "timing", "--session", str(session)]))
        if not args.skip_memory:
            for arm in memory_arms:
                jobs.append((workload, directory / f"memory-{arm}.json", ["--mode", "memory", "--arm", arm]))

    common = ["--tiles", json.dumps(list(tier.tiles)), "--rounds", str(rounds), "--warmups", str(tier.warmups),
              "--device", args.device, "--data-dir", args.data_dir]
    if args.checkpoint:
        common += ["--checkpoint", args.checkpoint]
    if args.random_weights:
        common += ["--random-weights"]
    if args.keep_cuda_arms:
        common += ["--keep-cuda-arms"]
    if tier.approx:
        common += ["--approx"]

    pending = [(w, p, extra) for w, p, extra in jobs if not job_done(p, args.retry_failed)]
    print(f"tier {tier.name}: {len(workloads)} workloads, {len(jobs)} jobs, {len(pending)} to run -> {out}", flush=True)
    started = time.time()
    failures = 0
    for index, (workload, path, extra) in enumerate(pending, 1):
        command = [sys.executable, str(HERE / "worker.py"), "--workload", json.dumps(asdict(workload)),
                   "--out", str(path), *extra, *common]
        begin = time.time()
        log = path.with_suffix(".log")
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with log.open("w") as handle:
                code = subprocess.run(command, stdout=handle, stderr=subprocess.STDOUT, timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = -1
            path.write_text(json.dumps(dict(mode=extra[1], workload=dict(key=workload.key, **asdict(workload)),
                                            status="failed", error=f"timeout after {args.timeout}s")) + "\n")
        if code != 0 and not path.exists():
            # The process died without writing a record (for example killed by the OOM killer).
            tail = log.read_text()[-1500:] if log.exists() else ""
            path.write_text(json.dumps(dict(mode=extra[1], workload=dict(key=workload.key, **asdict(workload)),
                                            status="failed", error=f"process exited with code {code}",
                                            log_tail=tail)) + "\n")
        failures += code != 0
        elapsed = time.time() - started
        eta = elapsed / index * (len(pending) - index)
        print(f"[{index}/{len(pending)}] {'ok  ' if code == 0 else 'FAIL'} {path.parent.name}/{path.name} "
              f"{time.time() - begin:6.1f}s  (elapsed {elapsed / 60:.1f} min, about {eta / 60:.1f} min left)", flush=True)
    print(f"done: {len(pending) - failures} ok, {failures} failed. Next: python benchmarks/validate_results.py "
          f"--results {args.out} && python benchmarks/analyze.py --results {args.out}", flush=True)


if __name__ == "__main__":
    main()
