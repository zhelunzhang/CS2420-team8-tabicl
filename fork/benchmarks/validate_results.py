"""Check that a results directory holds everything the suite asks for.

    python benchmarks/validate_results.py --results results                 # every tier found there
    python benchmarks/validate_results.py --results results --tier quick discovery
    python benchmarks/validate_results.py --results results --strict        # warnings fail too
    python benchmarks/validate_results.py --manifest --tier quick           # list the files a tier must produce

For each tier it compares the files on disk with ``suite.py`` and prints one
line per problem. It writes ``<results>/VALIDATION.json`` with the same content.

Levels
------
``MISSING``  a required file, arm or timing round is absent or unreadable. The
             tier is incomplete: rerun ``run.py`` (finished jobs are skipped).
``FAILED``   a job or an arm ran and reported a failure. That is an outcome and
             must be reported, not hidden; rerun with ``--retry-failed`` only if
             the cause was transient (pre-emption, a full disk).
``WARN``     complete, but something makes a number unsafe to quote: parity or
             approximate gate not met, graphs re-captured during timing, an
             out-of-memory fallback, mixed commits or devices, a suite that
             differs from this checkout, random weights outside ``smoke``.

Exit status is 0 when nothing is ``MISSING`` (with ``--strict``: when there is
no problem at all), otherwise 1.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import suite  # noqa: E402

DEFAULT_MEMORY_ARMS = ("stock_nocache", "stock_kv", "fork_tiled_fixed_128", "fork_graph_overlap_128",
                       "fork_tiled_fixed_1024", "fork_tiled_fixed_auto", "approx_tied_rho")
TIMING_ARM_FIELDS = ("status", "execution_mode", "parity", "first_call_seconds", "model_seconds_per_call", "placement")


def expected_memory_arms(tier: suite.Tier, arms: list, cuda: bool) -> list:
    wanted = set(DEFAULT_MEMORY_ARMS)
    if 128 not in tier.tiles:
        wanted |= {f"fork_tiled_fixed_{tier.tiles[0]}", f"fork_graph_overlap_{tier.tiles[0]}"}
    return [a.name for a in arms if a.name in wanted and (cuda or not a.cuda_only)]


def read(path: Path):
    try:
        return json.loads(path.read_text()), None
    except Exception as error:
        return None, f"{type(error).__name__}: {error}"


def validate_tier(results: Path, tier: suite.Tier, sessions: int, rounds: int, device: str, skip_memory: bool,
                  only: list) -> dict:
    problems, facts = [], Counter()
    commits, devices, hashes = Counter(), Counter(), Counter()

    def add(level, where, message):
        problems.append(dict(level=level, tier=tier.name, where=where, message=message))

    root = results / tier.name
    if not root.is_dir():
        add("MISSING", tier.name, f"directory {root} does not exist: the tier has not been run")
        return dict(tier=tier.name, problems=problems, facts=dict(facts))

    meta, error = read(root / "suite.json")
    if meta is None:
        add("MISSING", "suite.json", f"cannot read the suite description written by run.py ({error})")
    elif meta.get("suite_sha256") != suite.suite_sha256():
        add("WARN", "suite.json", "results were produced with a different suite.py than this checkout "
                                  f"({str(meta.get('suite_sha256'))[:12]} vs {suite.suite_sha256()[:12]})")

    cuda = device == "cuda"
    arms = [a for a in suite.build_arms(list(tier.tiles), tier.approx) if cuda or not a.cuda_only]
    memory_arms = [] if skip_memory else expected_memory_arms(tier, arms, cuda)
    workloads = [w for w in tier.workloads if not only or w.dataset in only]
    for workload in workloads:
        directory = root / workload.key
        for session in range(sessions):
            name = f"{workload.key}/timing-s{session}.json"
            record, error = read(directory / f"timing-s{session}.json")
            if record is None:
                add("MISSING", name, "timing record absent or unreadable" + (f" ({error})" if directory.exists() else ""))
                continue
            facts["timing_records"] += 1
            if record.get("status") != "ok":
                add("FAILED", name, f"job failed: {record.get('error')}")
                continue
            environment = record.get("environment", {})
            commits[environment.get("fork_commit", "?")] += 1
            devices[environment.get("gpu", environment.get("device", "?"))] += 1
            hashes[environment.get("suite_sha256", "?")] += 1
            if record.get("random_weights") and tier.name != "smoke":
                add("WARN", name, "run with --random-weights: not a result")
            if environment.get("device") != device:
                add("WARN", name, f"recorded device is {environment.get('device')!r}, expected {device!r}")
            for fit, entry in record.get("fits", {}).items():
                if entry.get("status") != "ok":
                    add("FAILED", name, f"fit '{fit[:40]}' failed: {entry.get('error')}")
            counts = Counter(t["arm"] for t in record.get("timings", []))
            for arm in arms:
                entry = record.get("arms", {}).get(arm.name)
                if entry is None:
                    add("MISSING", name, f"arm {arm.name} is not in the record")
                    continue
                if entry.get("status") != "ok":
                    add("FAILED", name, f"arm {arm.name}: {entry.get('error')}")
                    continue
                facts["arm_sessions"] += 1
                absent = [f for f in TIMING_ARM_FIELDS if f not in entry]
                if absent:
                    add("MISSING", name, f"arm {arm.name} lacks {', '.join(absent)}")
                if counts[arm.name] < rounds:
                    add("MISSING", name, f"arm {arm.name} has {counts[arm.name]} of {rounds} timing rounds")
                parity = entry.get("parity") or {}
                if parity and not parity.get("passed"):
                    if arm.approximate:
                        add("WARN", name, f"arm {arm.name} did not meet the approximate gate "
                                          f"(KL {parity.get('kl_reference_to_arm'):.4g}, agreement "
                                          f"{parity.get('class_agreement'):.4f}, accuracy loss "
                                          f"{parity.get('accuracy_loss'):+.4f})")
                    else:
                        add("WARN", name, f"arm {arm.name} failed parity (max |dp| "
                                          f"{parity.get('probability_max_abs_diff'):.3g}, agreement "
                                          f"{parity.get('class_agreement'):.4f})")
                if arm.fast and arm.fast.get("query_tile_size") is not None and not entry.get("tile_rows"):
                    add("MISSING", name, f"arm {arm.name} does not record the tile it used")
                if arm.approximate and not record.get("fits", {}).get(arm.fit_key, {}).get("tied"):
                    add("MISSING", name, f"arm {arm.name}: no tied-head summary in fits")
            plans = record.get("graph_plans", {})
            if plans.get("captures_during_timing", 0) > 0:
                add("WARN", name, f"{plans['captures_during_timing']} CUDA-graph captures happened inside timed "
                                  "rounds; graph-arm timings include capture cost")
            if plans.get("after_timing", {}).get("oom_fallbacks", 0) > 0:
                add("WARN", name, "a fixed-plan arm ran out of memory and fell back to managed tiles")
        for arm in memory_arms:
            name = f"{workload.key}/memory-{arm}.json"
            record, error = read(directory / f"memory-{arm}.json")
            if record is None:
                add("MISSING", name, "memory record absent or unreadable")
                continue
            facts["memory_records"] += 1
            if record.get("status") != "ok":
                add("FAILED", name, f"job failed: {record.get('error')}")
            elif cuda and "peak_above_resident_bytes" not in record.get("predict", {}):
                add("MISSING", name, "no GPU peak memory in the record")

    if len(commits) > 1:
        add("WARN", tier.name, f"records come from {len(commits)} fork commits: {dict(commits)}")
    if len(devices) > 1:
        add("WARN", tier.name, f"records come from {len(devices)} devices: {dict(devices)}")
    if len(hashes) > 1:
        add("WARN", tier.name, f"records were produced with {len(hashes)} versions of suite.py")
    facts.update(workloads=len(workloads), sessions=sessions, rounds=rounds, arms=len(arms),
                 memory_arms=len(memory_arms))
    return dict(tier=tier.name, problems=problems, facts=dict(facts), commits=dict(commits), devices=dict(devices))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", default=str(HERE / "results"))
    parser.add_argument("--tier", nargs="*", default=None, help="tiers to check (default: every tier directory found)")
    parser.add_argument("--device", default="cuda", help="device the run was made on; cpu drops the CUDA-only arms")
    parser.add_argument("--sessions", type=int, default=None, help="if run.py was given --sessions")
    parser.add_argument("--rounds", type=int, default=None, help="if run.py was given --rounds")
    parser.add_argument("--skip-memory", action="store_true", help="if run.py was given --skip-memory")
    parser.add_argument("--only", nargs="*", default=None, help="if run.py was given --only")
    parser.add_argument("--strict", action="store_true", help="exit 1 on FAILED and WARN as well")
    parser.add_argument("--manifest", action="store_true",
                        help="print every file the given tiers must produce (no results needed) and exit")
    args = parser.parse_args()

    if args.manifest:
        cuda = args.device == "cuda"
        for name in args.tier or list(suite.TIERS):
            tier = suite.TIERS[name]
            arms = [a for a in suite.build_arms(list(tier.tiles), tier.approx) if cuda or not a.cuda_only]
            memory = [] if args.skip_memory else expected_memory_arms(tier, arms, cuda)
            sessions, rounds = args.sessions or tier.sessions, args.rounds or tier.rounds
            workloads = [w for w in tier.workloads if not args.only or w.dataset in args.only]
            print(f"# {name}: {len(workloads)} workloads, {sessions} session(s), {rounds} rounds, {len(arms)} arms, "
                  f"{len(workloads) * (sessions + len(memory))} result files")
            print(f"{name}/suite.json")
            for workload in workloads:
                for session in range(sessions):
                    print(f"{name}/{workload.key}/timing-s{session}.json")
                for arm in memory:
                    print(f"{name}/{workload.key}/memory-{arm}.json")
        return

    results = Path(args.results)
    tiers = args.tier or [name for name in suite.TIERS if (results / name).is_dir()]
    if not tiers:
        print(f"No tier directories under {results}.")
        sys.exit(1)
    report = []
    for name in tiers:
        tier = suite.TIERS[name]
        report.append(validate_tier(results, tier, args.sessions or tier.sessions, args.rounds or tier.rounds,
                                    args.device, args.skip_memory, args.only))

    exit_code = 0
    for entry in report:
        levels = Counter(p["level"] for p in entry["problems"])
        facts = entry["facts"]
        state = "INCOMPLETE" if levels["MISSING"] else ("COMPLETE, with reported failures" if levels["FAILED"]
                                                        else ("COMPLETE, with warnings" if levels["WARN"] else "COMPLETE"))
        print(f"\n== {entry['tier']}: {state}")
        if facts.get("workloads") is not None:
            print(f"   expected {facts['workloads']} workloads x {facts['sessions']} sessions x {facts['arms']} arms "
                  f"x {facts['rounds']} rounds, {facts['memory_arms']} memory arms per workload; found "
                  f"{facts.get('timing_records', 0)} timing and {facts.get('memory_records', 0)} memory records")
        if entry.get("commits"):
            print(f"   fork commits: {', '.join(c[:12] for c in entry['commits'])}; devices: "
                  f"{', '.join(map(str, entry['devices']))}")
        for level in ("MISSING", "FAILED", "WARN"):
            shown = [p for p in entry["problems"] if p["level"] == level]
            for problem in shown[:40]:
                print(f"   {level:7s} {problem['where']}: {problem['message']}")
            if len(shown) > 40:
                print(f"   {level:7s} ... and {len(shown) - 40} more (see VALIDATION.json)")
        if levels["MISSING"] or (args.strict and entry["problems"]):
            exit_code = 1
    (results / "VALIDATION.json").write_text(json.dumps(dict(suite_sha256=suite.suite_sha256(), tiers=report), indent=1) + "\n")
    print(f"\nwrote {results / 'VALIDATION.json'}; exit status {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
