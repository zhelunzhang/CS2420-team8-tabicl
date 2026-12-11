"""Turn benchmark result files into tables, figures and a report.

    python benchmarks/analyze.py --results results

Writes into ``<results>/analysis``:

* ``timings_by_session.csv``   one row per (tier, workload, session, arm)
* ``latency_by_workload.csv``  sessions combined, with ratios to every baseline
* ``latency_overall.csv``      geometric means per arm and group, with intervals
* ``parity.csv``, ``memory.csv``, ``failures.csv``
* ``REPORT.md`` and ``fig_*.png``

Definitions (fixed in ``PROTOCOL.md``)
--------------------------------------
* latency: wall time of one warm ``predict_proba`` call, device synchronised.
* ratio of an arm to a baseline: per timing round, ``arm / baseline`` (the two
  were measured back to back in the same round); the session value is the
  median over rounds, with a bootstrap interval over rounds.
* fastest stock: per workload and session, whichever of ``stock_kv`` and
  ``stock_nocache`` has the lower median latency. This is the headline baseline.
* matched serial: the same tiles and operations without overlap
  (``graph_overlap_T`` vs ``graph_serial_T``, ``overlap_T`` vs ``tiled_fixed_T``).
* latency change = ratio - 1; negative is faster.
* approximate arms (``approx_*``, tied row attention) change predictions. They are
  judged by ``suite.APPROX_GATE`` and reported in their own section; they never
  enter the exact verdicts or the choice of an arm on discovery.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import suite  # noqa: E402

BASELINES = ("fastest_stock", "stock_kv", "stock_nocache", "matched_serial")
TARGET_REDUCTION = 0.10  # pre-registered: at least 10% lower latency than the fastest stock arm
MAX_REGRESSION = 0.05  # pre-registered: never more than 5% slower on a confirmation workload
RNG = np.random.default_rng(20261128)


def matched_serial(arm: str):
    if arm.startswith("fork_graph_overlap_"):
        return arm.replace("fork_graph_overlap_", "fork_graph_serial_")
    if arm.startswith("fork_overlap_"):
        return arm.replace("fork_overlap_", "fork_tiled_fixed_")
    return None


def bootstrap_median(values: np.ndarray, reps: int = 2000):
    values = np.asarray(values, dtype=float)
    if len(values) < 2:
        return float("nan"), float("nan")
    samples = RNG.choice(values, size=(reps, len(values)), replace=True)
    low, high = np.percentile(np.median(samples, axis=1), [2.5, 97.5])
    return float(low), float(high)


def geometric_mean(values) -> float:
    values = np.asarray(list(values), dtype=float)
    values = values[np.isfinite(values) & (values > 0)]
    return float(np.exp(np.log(values).mean())) if len(values) else float("nan")


def bootstrap_geomean(values, reps: int = 4000):
    values = np.asarray(list(values), dtype=float)
    values = values[np.isfinite(values) & (values > 0)]
    if len(values) < 2:
        return float("nan"), float("nan")
    logs = np.log(values)
    samples = RNG.choice(logs, size=(reps, len(logs)), replace=True).mean(axis=1)
    low, high = np.percentile(samples, [2.5, 97.5])
    return float(math.exp(low)), float(math.exp(high))


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load(results: Path):
    sessions, parity, memory, failures, environments = [], [], [], [], {}
    for path in sorted(results.glob("*/*/*.json")):
        if path.parent.parent.name == "analysis" or path.name == "suite.json":
            continue
        tier = path.parent.parent.name
        try:
            record = json.loads(path.read_text())
        except Exception as error:
            failures.append(dict(tier=tier, file=str(path), arm="", error=f"unreadable: {error}"))
            continue
        workload = record.get("workload", {})
        key = workload.get("key", path.parent.name)
        base = dict(tier=tier, workload=key, dataset=workload.get("dataset"), support=workload.get("support"),
                    queries=workload.get("queries"), n_estimators=workload.get("n_estimators"),
                    precision=workload.get("precision"), gpu_cap_gb=workload.get("gpu_cap_gb"))
        if record.get("status") != "ok":
            failures.append(dict(**base, file=path.name, arm=record.get("arm") or "", error=record.get("error")))
            continue
        data = record.get("data", {})
        base.update(features=data.get("features"), classes=data.get("classes"), role=data.get("role"))
        environments[(tier, key)] = record.get("environment", {})
        if record["mode"] == "memory":
            predict, fit = record["predict"], record["fit"]
            memory.append(dict(**base, arm=record["arm"],
                               predict_peak_above_resident_bytes=predict.get("peak_above_resident_bytes"),
                               predict_peak_allocated_bytes=predict.get("peak_allocated_bytes"),
                               predict_peak_reserved_bytes=predict.get("peak_reserved_bytes"),
                               fit_peak_allocated_bytes=fit.get("peak_allocated_bytes"),
                               resident_bytes=predict.get("resident_before_allocated_bytes"),
                               peak_rss_bytes=predict.get("peak_rss_bytes"),
                               host_or_disk_events=predict["placement"]["host_or_disk_events"],
                               host_or_disk_mb=predict["placement"]["host_or_disk_mb"],
                               silent_gpu_fallbacks=predict["placement"]["silent_gpu_fallbacks"]))
            continue
        session = record["session"]
        timings = pd.DataFrame(record["timings"])
        plans = record.get("graph_plans", {})
        captures = plans.get("captures_during_timing", 0)
        fallbacks = plans.get("after_timing", {}).get("oom_fallbacks", 0)
        for arm, entry in record["arms"].items():
            if entry["status"] != "ok":
                failures.append(dict(**base, file=path.name, arm=arm, error=entry.get("error")))
                continue
            check = entry.get("parity", {})
            parity.append(dict(**base, session=session, arm=arm, execution_mode=entry.get("execution_mode"),
                               approximate=bool(entry.get("approximate", False)),
                               passed=check.get("passed"), probability_max_abs_diff=check.get("probability_max_abs_diff"),
                               class_agreement=check.get("class_agreement"), accuracy=check.get("accuracy"),
                               log_loss=check.get("log_loss"), kl=check.get("kl_reference_to_arm"),
                               accuracy_loss=check.get("accuracy_loss")))
        if timings.empty:
            continue
        wide = timings.pivot(index="round", columns="arm", values="seconds")
        medians = wide.median()
        stock = [a for a in suite.STOCK_ARMS if a in wide]
        fastest = min(stock, key=lambda a: medians[a]) if stock else None
        fits = record.get("fits", {})

        def fit_seconds(key):
            fit = fits.get(key, {})
            warm = fit.get("warm_refit_seconds")
            return float(np.median(warm)) if warm else fit.get("seconds", float("nan"))

        for arm in wide.columns:
            entry = record["arms"][arm]
            fit_key = entry.get("fit_key", "kv" if entry.get("kv_cache") else "nocache")
            tied = fits.get(fit_key, {}).get("tied") or {}
            row = dict(**base, session=session, arm=arm, rounds=int(wide[arm].notna().sum()),
                       median_seconds=float(medians[arm]), min_seconds=float(wide[arm].min()),
                       model_seconds=entry.get("model_seconds_per_call"),
                       approximate=bool(entry.get("approximate", False)), tile_rows=entry.get("tile_rows"),
                       fit_seconds=fit_seconds(fit_key), fit_seconds_stock_kv=fit_seconds("kv"),
                       tied_fraction=float(np.mean([t["tied_fraction"] for t in tied.values()])) if tied else float("nan"),
                       execution_mode=entry.get("execution_mode"), fastest_stock_arm=fastest,
                       host_or_disk_mb=entry.get("placement", {}).get("host_or_disk_mb"),
                       captures_during_timing=captures, oom_fallbacks=fallbacks)
            references = dict(fastest_stock=fastest, stock_kv="stock_kv", stock_nocache="stock_nocache",
                              matched_serial=matched_serial(arm))
            for name, reference in references.items():
                if reference is None or reference not in wide:
                    row[f"ratio_{name}"] = row[f"ratio_{name}_low"] = row[f"ratio_{name}_high"] = float("nan")
                    continue
                ratios = (wide[arm] / wide[reference]).dropna().to_numpy()
                low, high = bootstrap_median(ratios)
                row[f"ratio_{name}"], row[f"ratio_{name}_low"], row[f"ratio_{name}_high"] = float(np.median(ratios)), low, high
            sessions.append(row)
    frames = [pd.DataFrame(x) for x in (sessions, parity, memory, failures)]
    return (*frames, environments)


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------
GROUP = ["tier", "role", "precision", "n_estimators"]
WORKLOAD = ["tier", "workload", "dataset", "role", "support", "queries", "features", "n_estimators", "precision",
            "gpu_cap_gb"]


def by_workload(sessions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, group in sessions.groupby(WORKLOAD + ["arm"], dropna=False):
        row = dict(zip(WORKLOAD + ["arm"], keys))
        row.update(sessions=len(group), median_seconds=float(group["median_seconds"].median()),
                   model_seconds=float(group["model_seconds"].median()) if group["model_seconds"].notna().any() else float("nan"),
                   execution_mode=group["execution_mode"].iloc[0], approximate=bool(group["approximate"].iloc[0]),
                   tile_rows=float(group["tile_rows"].median()) if group["tile_rows"].notna().any() else float("nan"),
                   fit_seconds=float(group["fit_seconds"].median()),
                   fit_seconds_stock_kv=float(group["fit_seconds_stock_kv"].median()),
                   tied_fraction=float(group["tied_fraction"].median()))
        for name in BASELINES:
            values = group[f"ratio_{name}"].to_numpy(dtype=float)
            row[f"ratio_{name}"] = geometric_mean(values)
            row[f"ratio_{name}_min"] = float(np.nanmin(values)) if np.isfinite(values).any() else float("nan")
            row[f"ratio_{name}_max"] = float(np.nanmax(values)) if np.isfinite(values).any() else float("nan")
            # Replicated: every session's interval lies on the same side of 1.
            highs, lows = group[f"ratio_{name}_high"].to_numpy(float), group[f"ratio_{name}_low"].to_numpy(float)
            row[f"faster_{name}_all_sessions"] = bool(len(group) > 0 and np.all(highs < 1))
            row[f"slower_{name}_all_sessions"] = bool(len(group) > 0 and np.all(lows > 1))
        rows.append(row)
    return pd.DataFrame(rows)


def overall(workloads: pd.DataFrame, passing: set) -> pd.DataFrame:
    rows = []
    for keys, group in workloads.groupby(GROUP + ["arm"], dropna=False):
        row = dict(zip(GROUP + ["arm"], keys))
        row.update(workloads=len(group), parity_passed_everywhere=(row["tier"], row["arm"]) in passing)
        for name in BASELINES:
            ratios = group[f"ratio_{name}"].to_numpy(float)
            low, high = bootstrap_geomean(ratios)
            row[f"geomean_ratio_{name}"], row[f"geomean_ratio_{name}_low"], row[f"geomean_ratio_{name}_high"] = (
                geometric_mean(ratios), low, high)
        ratios = group["ratio_fastest_stock"].to_numpy(float)
        row["workloads_at_least_10pct_faster"] = int(np.sum(ratios <= 1 - TARGET_REDUCTION))
        row["workloads_more_than_5pct_slower"] = int(np.sum(ratios > 1 + MAX_REGRESSION))
        row["worst_ratio_fastest_stock"] = float(np.nanmax(ratios)) if np.isfinite(ratios).any() else float("nan")
        row["best_ratio_fastest_stock"] = float(np.nanmin(ratios)) if np.isfinite(ratios).any() else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def passing_arms(parity: pd.DataFrame) -> set:
    """(tier, arm) pairs whose predictions passed the parity gate on every workload and session."""
    if parity.empty:
        return set()
    grouped = parity.groupby(["tier", "arm"])["passed"].agg(lambda s: bool(s.fillna(False).all()))
    return {key for key, ok in grouped.items() if ok}


def select_on_discovery(workloads: pd.DataFrame, passing: set):
    """The fork arm with the lowest geometric-mean ratio to the fastest stock arm on discovery."""
    discovery = workloads[(workloads["tier"] == "discovery") & workloads["arm"].str.startswith("fork_")]
    discovery = discovery[[("discovery", a) in passing for a in discovery["arm"]]]
    if discovery.empty:
        return None, None
    n = discovery["workload"].nunique()
    scores = discovery.groupby("arm")["ratio_fastest_stock"].agg(["count", geometric_mean])
    scores = scores[scores["count"] == n]  # must have run on every discovery workload
    if scores.empty:
        return None, None
    return scores["geometric_mean"].idxmin(), scores.sort_values("geometric_mean")


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def pct(ratio: float) -> str:
    return "n/a" if not np.isfinite(ratio) else f"{(ratio - 1) * 100:+.1f}%"


def interval(low: float, high: float) -> str:
    return "" if not (np.isfinite(low) and np.isfinite(high)) else f" [{(low - 1) * 100:+.1f}, {(high - 1) * 100:+.1f}]"


def markdown_table(frame: pd.DataFrame, columns: list) -> str:
    if frame.empty:
        return "_none_\n"
    header = "| " + " | ".join(columns) + " |\n|" + "|".join("---" for _ in columns) + "|\n"
    body = "".join("| " + " | ".join(str(row[c]) for c in columns) + " |\n" for _, row in frame.iterrows())
    return header + body


def arm_evaluation(overall_table: pd.DataFrame, workloads: pd.DataFrame, arm: str, tiers: list) -> list:
    """Verdict lines for ``arm`` on held-out data: confirmation-role datasets of the given tiers."""
    lines = []
    rows = overall_table[overall_table["tier"].isin(tiers) & (overall_table["arm"] == arm)]
    if "confirmation" in set(rows["role"]):
        rows = rows[rows["role"] == "confirmation"]
    for _, row in rows.sort_values(["role", "precision", "n_estimators"]).iterrows():
        ratio, low, high = (row["geomean_ratio_fastest_stock"], row["geomean_ratio_fastest_stock_low"],
                            row["geomean_ratio_fastest_stock_high"])
        reached = np.isfinite(ratio) and ratio <= 1 - TARGET_REDUCTION and np.isfinite(high) and high < 1
        regress = row["workloads_more_than_5pct_slower"]
        lines.append(
            f"- `{arm}`, {row['tier']} tier, {row['role']} data, {row['precision']}, {int(row['n_estimators'])} "
            f"view(s), {int(row['workloads'])} workloads: "
            f"latency {pct(ratio)}{interval(low, high)} vs fastest stock arm; "
            f"{int(row['workloads_at_least_10pct_faster'])} workloads at least 10% faster, {int(regress)} more than 5% "
            f"slower; vs matched serial {pct(row['geomean_ratio_matched_serial'])}; "
            f"parity {'passed' if row['parity_passed_everywhere'] else 'FAILED on at least one workload'}. "
            f"**Target (>=10% faster, interval below 0, no >5% regression): "
            f"{'MET' if reached and regress == 0 and row['parity_passed_everywhere'] else 'NOT MET'}.**"
        )
    return lines or [f"- `{arm}`: no completed results in {', '.join(tiers)}."]


TILE_ORDER = ["64", "128", "256", "1024", "4096", "auto"]
TILE_FAMILIES = ("fork_tiled_fixed", "fork_graph_serial", "fork_overlap", "fork_graph_overlap")


def split_tile(arm: str):
    """``fork_graph_overlap_1024`` -> (``fork_graph_overlap``, ``1024``); None for arms without a tile."""
    family, _, tile = arm.rpartition("_")
    return (family, tile) if family in TILE_FAMILIES + ("fork_tiled",) and tile in TILE_ORDER else (None, None)


def tile_sweep(workloads: pd.DataFrame) -> pd.DataFrame:
    """Per tier, family and tile: geometric means over workloads (exact arms only)."""
    rows = []
    frame = workloads[~workloads["approximate"] & ~workloads["tier"].isin(["smoke", "approx"])]
    for (tier, arm), group in frame.groupby(["tier", "arm"]):
        family, tile = split_tile(arm)
        if family is None:
            continue
        low, high = bootstrap_geomean(group["ratio_matched_serial"])
        rows.append(dict(tier=tier, family=family, tile=tile, workloads=len(group),
                         tile_rows_median=float(group["tile_rows"].median()),
                         ratio_fastest_stock=geometric_mean(group["ratio_fastest_stock"]),
                         ratio_stock_kv=geometric_mean(group["ratio_stock_kv"]),
                         ratio_matched_serial=geometric_mean(group["ratio_matched_serial"]),
                         ratio_matched_serial_low=low, ratio_matched_serial_high=high))
    table = pd.DataFrame(rows)
    if not table.empty:
        table["order"] = table["tile"].map(TILE_ORDER.index)
        table = table.sort_values(["tier", "family", "order"]).drop(columns="order")
    return table


def crossover_verdict(sweep: pd.DataFrame, tier: str, family: str) -> str:
    """H6: the overlap gain over matched serial shrinks as tiles grow."""
    gain = sweep[(sweep["tier"] == tier) & (sweep["family"] == family)].set_index("tile")["ratio_matched_serial"] - 1
    if not {"64", "1024", "4096"} <= set(gain.index) or not np.isfinite(gain[["64", "1024", "4096"]]).all():
        return "not evaluable (tiles 64, 1024 and 4096 are needed)"
    # As declared in PROTOCOL.md, Amendment 1: closer to zero at 1,024 and at 4,096 rows than
    # at 64 rows, and within 2% of zero at 4,096 rows.
    supported = (abs(gain["1024"]) < abs(gain["64"]) and abs(gain["4096"]) < abs(gain["64"])
                 and abs(gain["4096"]) <= 0.02)
    values = ", ".join(f"{t}: {gain[t] * 100:+.1f}%" for t in TILE_ORDER if t in gain.index and np.isfinite(gain[t]))
    return f"{'SUPPORTED' if supported else 'NOT SUPPORTED'} ({values})"


def approximate_tables(workloads: pd.DataFrame, parity: pd.DataFrame):
    """Per-workload accuracy and cost of approximate arms, and the arm-level gate."""
    gate = suite.APPROX_GATE
    checks = parity[parity["approximate"]]
    if checks.empty:
        return pd.DataFrame(), pd.DataFrame()
    quality = checks.groupby(["tier", "workload", "arm"]).agg(
        kl=("kl", "max"), class_agreement=("class_agreement", "min"), accuracy_loss=("accuracy_loss", "max"),
        passed=("passed", lambda s: bool(s.fillna(False).all()))).reset_index()
    cost = workloads[workloads["approximate"]][
        ["tier", "workload", "dataset", "features", "precision", "n_estimators", "arm", "median_seconds",
         "ratio_stock_kv", "fit_seconds", "fit_seconds_stock_kv", "tied_fraction"]]
    table = quality.merge(cost, on=["tier", "workload", "arm"], how="left")
    reference = workloads[workloads["arm"] == "stock_kv"].set_index(["tier", "workload"])["median_seconds"]
    stock = np.array([reference.get((t, w), float("nan")) for t, w in zip(table["tier"], table["workload"])])
    table["ratio_fit"] = table["fit_seconds"] / table["fit_seconds_stock_kv"]
    # One fit followed by one prediction of the workload's queries, calibration included.
    table["ratio_fit_plus_predict"] = (table["fit_seconds"] + table["median_seconds"]) / (
        table["fit_seconds_stock_kv"] + stock)
    arms = []
    for (tier, precision, views, arm), group in table.groupby(["tier", "precision", "n_estimators", "arm"]):
        fraction = float(group["passed"].mean())
        mean_kl = float(group["kl"].mean())
        ok = (fraction >= gate["arm_min_pass_fraction"] - 1e-9 and mean_kl <= gate["arm_max_mean_kl"]
              and float(group["class_agreement"].min()) >= gate["arm_min_class_agreement"])
        arms.append(dict(tier=tier, precision=precision, n_estimators=views, arm=arm, workloads=len(group),
                         passed=int(group["passed"].sum()), mean_kl=mean_kl,
                         min_class_agreement=float(group["class_agreement"].min()),
                         max_accuracy_loss=float(group["accuracy_loss"].max()),
                         predict=geometric_mean(group["ratio_stock_kv"]),
                         predict_low=bootstrap_geomean(group["ratio_stock_kv"])[0],
                         predict_high=bootstrap_geomean(group["ratio_stock_kv"])[1],
                         fit=geometric_mean(group["ratio_fit"]),
                         fit_plus_predict=geometric_mean(group["ratio_fit_plus_predict"]),
                         gate="PASS" if ok else "FAIL"))
    return table, pd.DataFrame(arms)


def figures(out: Path, overall_table, workloads, memory, highlight: list) -> list:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 150, "savefig.bbox": "tight"})
    blue, orange, grey = "#0072B2", "#D55E00", "#666666"
    made = []

    # 1. Every arm against the fastest stock arm, one panel per group.
    groups = list(overall_table.groupby(GROUP, dropna=False))
    groups = [(k, g) for k, g in groups if k[0] != "smoke"] or groups
    if groups:
        cols = min(3, len(groups))
        rows_n = math.ceil(len(groups) / cols)
        arms_n = max(len(g) for _, g in groups)
        fig, axes = plt.subplots(rows_n, cols, figsize=(5.6 * cols, 0.2 * arms_n * rows_n + 1.3 * rows_n + 0.6),
                                 squeeze=False, constrained_layout=True)
        finite = overall_table["geomean_ratio_fastest_stock_low"].fillna(overall_table["geomean_ratio_fastest_stock"])
        left = min(-15.0, (float(np.nanmin(finite)) - 1) * 100 - 3)
        right = 30.0  # slower arms are clipped here and labelled with their value
        for ax, (keys, group) in zip(axes.ravel(), groups):
            group = group.sort_values("geomean_ratio_fastest_stock", ascending=False)
            change = (group["geomean_ratio_fastest_stock"] - 1) * 100
            low = (group["geomean_ratio_fastest_stock_low"] - 1) * 100
            high = (group["geomean_ratio_fastest_stock_high"] - 1) * 100
            colours = [grey if a.startswith("stock") else (orange if a in highlight else blue) for a in group["arm"]]
            y = np.arange(len(group))
            ax.barh(y, change.clip(upper=right), color=colours, height=0.7)
            errors = np.vstack([(change - low).clip(lower=0).fillna(0), (high - change).clip(lower=0).fillna(0)])
            inside = (change <= right).to_numpy()
            ax.errorbar(change[inside], y[inside], xerr=errors[:, inside], fmt="none", ecolor="black",
                        elinewidth=0.8, capsize=2)
            for position, value in zip(y[~inside], change[~inside]):
                ax.text(right - 0.5, position, f"{value:+.0f}%", ha="right", va="center", fontsize=6, color="white")
            ax.axvline(0, color="black", linewidth=0.8)
            ax.axvline(-TARGET_REDUCTION * 100, color=orange, linewidth=0.8, linestyle="--")
            ax.set_xlim(left, right)
            ax.set_yticks(y)
            ax.set_yticklabels(group["arm"], fontsize=7)
            ax.set_title(f"{keys[0]} ({keys[1]} data) | {keys[2]} | {int(keys[3])} view(s) | "
                         f"n={int(group['workloads'].max())}", fontsize=8)
            ax.set_xlabel("latency change vs fastest stock arm (%)")
        for ax in axes.ravel()[len(groups):]:
            ax.axis("off")
        fig.suptitle("Geometric-mean latency change per arm. Negative is faster; dashed line: 10% target; "
                     "error bars: 95% bootstrap interval over workloads", fontsize=9)
        fig.savefig(out / "fig_arms.png")
        plt.close(fig)
        made.append("fig_arms.png")

    # 2. Per workload, the highlighted arms.
    shown = workloads[workloads["arm"].isin(highlight) & ~workloads["tier"].isin(["smoke", "regime", "pressure"])]
    if not shown.empty:
        labels = sorted(shown["workload"].unique())
        fig, ax = plt.subplots(figsize=(7.5, 0.22 * len(labels) + 1.5))
        width = 0.8 / max(1, len(highlight))
        for i, arm in enumerate(highlight):
            sub = shown[shown["arm"] == arm].set_index("workload").reindex(labels)
            y = np.arange(len(labels)) + i * width
            change = (sub["ratio_fastest_stock"] - 1) * 100
            ax.barh(y, change, height=width, color=[blue, orange, grey][i % 3], label=arm)
            ax.hlines(y, (sub["ratio_fastest_stock_min"] - 1) * 100, (sub["ratio_fastest_stock_max"] - 1) * 100,
                      color="black", linewidth=0.8)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.axvline(-TARGET_REDUCTION * 100, color=orange, linewidth=0.8, linestyle="--")
        ax.set_yticks(np.arange(len(labels)) + 0.4 - width / 2)
        ax.set_yticklabels(labels, fontsize=6)
        ax.set_xlabel("latency change vs fastest stock arm (%); line: range over sessions")
        ax.legend(fontsize=7, frameon=False)
        fig.savefig(out / "fig_workloads.png")
        plt.close(fig)
        made.append("fig_workloads.png")

    # 3. Regime map for the primary arm.
    regime = workloads[(workloads["tier"] == "regime") & (workloads["arm"] == suite.PRIMARY_ARM)]
    if not regime.empty:
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.2), constrained_layout=True)
        for ax, name, title in zip(axes, ("fastest_stock", "matched_serial"), ("vs fastest stock arm", "vs matched serial")):
            table = regime.pivot_table(index="features", columns="queries", values=f"ratio_{name}")
            values = (table.to_numpy() - 1) * 100
            limit = max(1.0, float(np.nanmax(np.abs(values))))
            image = ax.imshow(values, cmap="RdBu_r", vmin=-limit, vmax=limit, aspect="auto")  # blue = faster
            ax.set_xticks(range(table.shape[1]))
            ax.set_xticklabels(table.columns)
            ax.set_yticks(range(table.shape[0]))
            ax.set_yticklabels(table.index)
            ax.set_xlabel("query rows")
            ax.set_ylabel("features")
            ax.set_title(f"{suite.PRIMARY_ARM} {title}", fontsize=8)
            for (i, j), value in np.ndenumerate(values):
                if np.isfinite(value):
                    ax.text(j, i, f"{value:+.1f}", ha="center", va="center", fontsize=7)
            fig.colorbar(image, ax=ax, label="latency change (%), blue is faster")
        fig.savefig(out / "fig_regime.png")
        plt.close(fig)
        made.append("fig_regime.png")

    # 4. Isolated prediction memory.
    if not memory.empty and memory["predict_peak_above_resident_bytes"].notna().any():
        table = memory.pivot_table(index="workload", columns="arm", values="predict_peak_above_resident_bytes") / 2**20
        fig, ax = plt.subplots(figsize=(7.5, 0.3 * len(table) + 1.6))
        width = 0.8 / max(1, table.shape[1])
        for i, arm in enumerate(table.columns):
            ax.barh(np.arange(len(table)) + i * width, table[arm], height=width, label=arm)
        ax.set_xscale("log")
        ax.set_yticks(np.arange(len(table)) + 0.4 - width / 2)
        ax.set_yticklabels(table.index, fontsize=6)
        ax.set_xlabel("peak GPU allocator memory above resident during one prediction (MiB, log scale)")
        ax.legend(fontsize=6, frameon=False, ncol=2)
        fig.savefig(out / "fig_memory.png")
        plt.close(fig)
        made.append("fig_memory.png")

    # 5. Tile sweep: latency by tile size, and what overlap adds at each size.
    sweep = tile_sweep(workloads)
    tiers = [t for t in ("confirmation", "discovery", "regime", "quick") if not sweep.empty and t in set(sweep["tier"])]
    if tiers:
        tier = tiers[0]
        part = sweep[sweep["tier"] == tier]
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.3), constrained_layout=True)
        styles = {"fork_tiled_fixed": (blue, "o", "-"), "fork_graph_serial": (blue, "s", "--"),
                  "fork_overlap": (orange, "o", "-"), "fork_graph_overlap": (orange, "s", "--")}
        for family, (colour, marker, line) in styles.items():
            rows = part[part["family"] == family].set_index("tile").reindex(TILE_ORDER)
            axes[0].plot(range(len(TILE_ORDER)), (rows["ratio_fastest_stock"] - 1) * 100, color=colour, marker=marker,
                         linestyle=line, label=family.replace("fork_", ""))
            if family in ("fork_overlap", "fork_graph_overlap"):
                gain = (rows["ratio_matched_serial"] - 1) * 100
                lower = (gain - (rows["ratio_matched_serial_low"] - 1) * 100).clip(lower=0).fillna(0)
                upper = ((rows["ratio_matched_serial_high"] - 1) * 100 - gain).clip(lower=0).fillna(0)
                axes[1].errorbar(range(len(TILE_ORDER)), gain, yerr=[lower, upper], color=colour, marker=marker,
                                 linestyle=line, capsize=2, label=family.replace("fork_", ""))
        for ax, label in zip(axes, ("latency change vs fastest stock arm (%)",
                                    "latency change vs matched serial tiles (%)")):
            ax.axhline(0, color="black", linewidth=0.8)
            ax.set_xticks(range(len(TILE_ORDER)))
            ax.set_xticklabels(TILE_ORDER)
            ax.set_xlabel("tile length (query rows)")
            ax.set_ylabel(label)
            ax.legend(fontsize=7, frameon=False)
        axes[0].set_title(f"{tier} tier: latency by tile size (negative is faster)", fontsize=8)
        axes[1].set_title("What two-stream overlap adds at each tile size", fontsize=8)
        fig.savefig(out / "fig_tiles.png")
        plt.close(fig)
        made.append("fig_tiles.png")
    return made


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", default=str(HERE / "results"))
    parser.add_argument("--no-figures", action="store_true")
    args = parser.parse_args()
    results = Path(args.results)
    out = results / "analysis"
    out.mkdir(parents=True, exist_ok=True)

    sessions, parity, memory, failures, environments = load(results)
    if sessions.empty:
        print("No completed timing results found under", results)
        failures.to_csv(out / "failures.csv", index=False)
        return
    workloads = by_workload(sessions)
    passing = passing_arms(parity)
    overall_table = overall(workloads, passing)
    selected, selection_scores = select_on_discovery(workloads, passing)

    sessions.to_csv(out / "timings_by_session.csv", index=False)
    workloads.to_csv(out / "latency_by_workload.csv", index=False)
    overall_table.to_csv(out / "latency_overall.csv", index=False)
    parity.to_csv(out / "parity.csv", index=False)
    memory.to_csv(out / "memory.csv", index=False)
    failures.to_csv(out / "failures.csv", index=False)

    highlight = [suite.PRIMARY_ARM] + ([selected] if selected and selected != suite.PRIMARY_ARM else [])
    made = [] if args.no_figures else figures(out, overall_table, workloads, memory, highlight)

    tiers = sorted(sessions["tier"].unique())
    gpus = sorted({e.get("gpu", e.get("device", "?")) for e in environments.values()})
    commits = sorted({e.get("fork_commit", "?") for e in environments.values()})
    random_weights = any(t == "smoke" for t in tiers)
    lines = ["# tabicl-fast benchmark report", "",
             f"Tiers analysed: {', '.join(tiers)}. Devices: {', '.join(map(str, gpus))}. "
             f"Fork commits: {', '.join(c[:12] for c in commits)}. "
             f"{len(sessions)} arm-session timings over {workloads['workload'].nunique()} workloads.", ""]
    if random_weights:
        lines += ["> The `smoke` tier uses random weights and tiny inputs. It checks the harness only; its numbers "
                  "say nothing about performance.", ""]
    lines += ["Latency is one warm `predict_proba` call. Changes are relative to the fastest stock arm "
              "(`stock_kv` or `stock_nocache`, whichever is faster on that workload) unless stated; negative is "
              "faster. Square brackets are 95% bootstrap intervals over workloads.", ""]

    lines += ["## Verdict against the pre-registered target", ""]
    confirmation_done = "confirmation" in tiers
    if not confirmation_done:
        lines += ["The `confirmation` tier has not been run, so there is **no confirmed result yet**. "
                  "The numbers below are discovery or diagnostic evidence.", ""]
    lines += [f"Primary arm (declared before any run): `{suite.PRIMARY_ARM}`.", ""]
    held_out = [t for t in ("confirmation", "ensemble") if t in tiers] if confirmation_done else tiers
    lines += arm_evaluation(overall_table, workloads, suite.PRIMARY_ARM, held_out)
    lines += ["", f"Second pre-declared arm (Amendment 1, 29 Nov 2026, before any run): `{suite.SECONDARY_ARM}`.", ""]
    lines += arm_evaluation(overall_table, workloads, suite.SECONDARY_ARM, held_out)
    lines += [""]
    if selected:
        lines += [f"Arm chosen on discovery (lowest geometric-mean latency there): `{selected}`. "
                  + ("Its confirmation result:" if confirmation_done else "Confirmation not yet run."), ""]
        if confirmation_done:
            lines += arm_evaluation(overall_table, workloads, selected, held_out) + [""]
    else:
        lines += ["No arm could be chosen on discovery (tier not run, or no arm passed parity on every workload).", ""]

    sweep = tile_sweep(workloads)
    sweep.to_csv(out / "tile_sweep.csv", index=False)
    lines += ["## Tile size (hypothesis H6)", ""]
    if sweep.empty:
        lines += ["_No tiled arms in the analysed tiers._", ""]
    else:
        lines += ["Geometric means over workloads. `matched serial` is what two-stream overlap adds over the same "
                  "tiles run serially (eager overlap against fixed-plan tiles, graph overlap against serial graph "
                  "replay). `rows` is the median tile actually used, which resolves `auto`. H6, declared before any "
                  "run: the change against matched serial is closer to zero at 1,024 and at 4,096 rows than at 64 rows, and "
                  "within 2% of zero at 4,096 rows.", ""]
        view = sweep.copy()
        for name in ("fastest_stock", "stock_kv"):
            view[name] = view[f"ratio_{name}"].map(pct)
        view["matched serial"] = [pct(r) + interval(l, h) for r, l, h in zip(
            view["ratio_matched_serial"], view["ratio_matched_serial_low"], view["ratio_matched_serial_high"])]
        view["rows"] = view["tile_rows_median"].map(lambda v: "" if not np.isfinite(v) else f"{v:.0f}")
        for tier, group in view.groupby("tier"):
            lines += [f"### {tier}", ""]
            for family in ("fork_overlap", "fork_graph_overlap"):
                lines += [f"- H6 for `{family}_T`: {crossover_verdict(sweep, tier, family)}"]
            lines += ["", markdown_table(group, ["family", "tile", "rows", "workloads", "fastest_stock", "stock_kv",
                                                 "matched serial"])]

    approx_workloads, approx_arms = approximate_tables(workloads, parity)
    lines += ["## Approximate arms: tied row attention", ""]
    if approx_arms.empty:
        lines += ["_The `approx` tier has not been run._", ""]
    else:
        gate = suite.APPROX_GATE
        approx_workloads.to_csv(out / "approx_by_workload.csv", index=False)
        approx_arms.to_csv(out / "approx_overall.csv", index=False)
        lines += ["These arms change predictions and are not part of any exact result above. Each is compared with "
                  f"`stock_kv` on the same data. Per-workload gate: KL(stock_kv || arm) <= {gate['max_kl']}, class "
                  f"agreement >= {gate['min_class_agreement']}, accuracy loss <= {gate['max_accuracy_loss']}. An arm "
                  f"passes when at least {gate['arm_min_pass_fraction']:.0%} of its workloads pass, its mean KL is "
                  f"<= {gate['arm_max_mean_kl']} and no workload has agreement below "
                  f"{gate['arm_min_class_agreement']}. `predict` is one warm prediction, `fit` the warm cache build "
                  "(which includes calibration), `fit+predict` one of each; all relative to `stock_kv`. "
                  f"Pre-declared arm: `{suite.APPROX_PRIMARY_ARM}`.", ""]
        single = approx_arms[(approx_arms["arm"] == suite.APPROX_PRIMARY_ARM) & (approx_arms["n_estimators"] == 1)]
        if set(single["precision"]) >= {"fp32", "auto"}:
            met = bool((single["gate"] == "PASS").all() and (single["predict"] <= 1 - TARGET_REDUCTION).all()
                       and (single["predict_high"] < 1).all())
            detail = "; ".join(f"{row['precision']}: gate {row['gate']}, prediction {pct(row['predict'])}"
                               f"{interval(row['predict_low'], row['predict_high'])}" for _, row in single.iterrows())
            lines += [f"- `{suite.APPROX_PRIMARY_ARM}`, single view: {detail}. **Target (gate passed in both "
                      f"precisions, prediction >=10% faster than `stock_kv`, interval below 0): "
                      f"{'MET' if met else 'NOT MET'}.**", ""]
        else:
            lines += [f"- `{suite.APPROX_PRIMARY_ARM}`: both precisions are needed for the verdict.", ""]
        view = approx_arms.copy()
        view["predict"] = [pct(r) + interval(l, h) for r, l, h in zip(view["predict"], view["predict_low"], view["predict_high"])]
        for name in ("fit", "fit_plus_predict"):
            view[name] = view[name].map(pct)
        view["mean_kl"] = view["mean_kl"].map(lambda v: f"{v:.4f}")
        view["min_class_agreement"] = view["min_class_agreement"].map(lambda v: f"{v:.4f}")
        view["max_accuracy_loss"] = view["max_accuracy_loss"].map(lambda v: f"{v:+.4f}")
        view["passed"] = [f"{p}/{n}" for p, n in zip(view["passed"], view["workloads"])]
        lines += [markdown_table(view, ["precision", "n_estimators", "arm", "passed", "mean_kl", "min_class_agreement",
                                        "max_accuracy_loss", "predict", "fit", "fit_plus_predict", "gate"])]
        detail = approx_workloads.copy()
        for name, column in (("predict", "ratio_stock_kv"), ("fit", "ratio_fit"), ("fit+predict", "ratio_fit_plus_predict")):
            detail[name] = detail[column].map(pct)
        detail["kl"] = detail["kl"].map(lambda v: f"{v:.4f}")
        detail["agreement"] = detail["class_agreement"].map(lambda v: f"{v:.4f}")
        detail["acc. loss"] = detail["accuracy_loss"].map(lambda v: f"{v:+.4f}")
        detail["tied"] = detail["tied_fraction"].map(lambda v: "" if not np.isfinite(v) else f"{v:.2f}")
        detail["gate"] = detail["passed"].map({True: "pass", False: "FAIL"})
        lines += ["Per workload:", "", markdown_table(detail.sort_values(["workload", "arm"]),
                                                      ["workload", "features", "arm", "tied", "kl", "agreement",
                                                       "acc. loss", "predict", "fit", "fit+predict", "gate"])]

    lines += ["## All arms", ""]
    table = overall_table.copy()
    for name in BASELINES:
        table[name] = [pct(r) + interval(l, h) for r, l, h in zip(table[f"geomean_ratio_{name}"],
                                                               table[f"geomean_ratio_{name}_low"],
                                                               table[f"geomean_ratio_{name}_high"])]
    table["parity"] = table["parity_passed_everywhere"].map({True: "pass", False: "FAIL"})
    table.loc[table["arm"].str.startswith("approx_"), "parity"] += " (approx. gate)"
    table = table.rename(columns={"workloads_at_least_10pct_faster": ">=10% faster",
                                  "workloads_more_than_5pct_slower": ">5% slower"})
    for keys, group in table.groupby(GROUP, dropna=False):
        lines += [f"### {keys[0]} ({keys[1]} data) | {keys[2]} | {int(keys[3])} view(s)", "",
                  markdown_table(group.sort_values("geomean_ratio_fastest_stock"),
                                 ["arm", "workloads", "fastest_stock", "stock_kv", "stock_nocache", "matched_serial",
                                  ">=10% faster", ">5% slower", "parity"])]

    lines += ["## Parity", ""]
    worst = parity[~parity["approximate"]].groupby(["tier", "precision", "arm"]).agg(
        runs=("passed", "size"), failed=("passed", lambda s: int((~s.fillna(False)).sum())),
        max_probability_diff=("probability_max_abs_diff", "max"), min_class_agreement=("class_agreement", "min"),
    ).reset_index()
    worst["max_probability_diff"] = worst["max_probability_diff"].map(lambda v: f"{v:.2e}")
    worst["min_class_agreement"] = worst["min_class_agreement"].map(lambda v: f"{v:.4f}")
    lines += ["Each exact arm's probabilities are compared with `stock_kv` on the same fitted cache. Gate: FP32 "
              "max |dp| <= 1e-3 and >= 99.9% class agreement; default precision (AMP) 2e-2 and 99%. Approximate "
              "arms are judged in their own section above.", "",
              markdown_table(worst, ["tier", "precision", "arm", "runs", "failed", "max_probability_diff",
                                     "min_class_agreement"])]
    recaptured = sessions[sessions["captures_during_timing"] > 0]["workload"].unique()
    if len(recaptured):
        lines += [f"**Warning:** CUDA graphs were re-captured during timed rounds on {len(recaptured)} workload(s) "
                  f"({', '.join(recaptured[:5])}...). Those graph-arm timings include capture cost; raise "
                  "`--max-graph-plans`.", ""]

    fell_back = sessions[sessions["oom_fallbacks"] > 0]["workload"].unique()
    if len(fell_back):
        lines += [f"**Warning:** a fixed-plan arm ran out of memory and fell back to managed tiles on "
                  f"{len(fell_back)} workload(s) ({', '.join(fell_back[:5])}...). Timings of fixed-plan, overlap and "
                  "graph arms on those workloads are not what their names say; see the job logs.", ""]

    lines += ["## Memory (one arm per process)", ""]
    if memory.empty:
        lines += ["_No memory records._", ""]
    else:
        m = memory.copy()
        reference = m[m["arm"] == "stock_kv"].set_index("workload")["predict_peak_above_resident_bytes"]
        m["peak above resident (MiB)"] = (m["predict_peak_above_resident_bytes"] / 2**20).round(1)
        m["vs stock_kv"] = [pct(v / reference.get(w, float("nan"))) if pd.notna(v) and reference.get(w, 0) else "n/a"
                            for v, w in zip(m["predict_peak_above_resident_bytes"], m["workload"])]
        m["host RSS (GiB)"] = (m["peak_rss_bytes"] / 2**30).round(2)
        m["host/disk output (MiB)"] = m["host_or_disk_mb"].round(1)
        lines += ["Peak GPU allocator memory during one warm prediction, above what the fitted estimator already "
                  "holds. `host/disk output` is stage output the inference manager placed off the GPU.", "",
                  markdown_table(m.sort_values(["workload", "arm"]),
                                 ["workload", "arm", "peak above resident (MiB)", "vs stock_kv", "host RSS (GiB)",
                                  "host/disk output (MiB)", "silent_gpu_fallbacks"])]

    lines += ["## Failures", ""]
    lines += [markdown_table(failures.astype(object).fillna(""), [c for c in ["tier", "workload", "file", "arm", "error"]
                                                   if c in failures.columns])]
    if made:
        lines += ["## Figures", ""] + [f"![{name}]({name})\n" for name in made]
    lines += ["## Files", "", "`timings_by_session.csv`, `latency_by_workload.csv`, `latency_overall.csv`, "
              "`tile_sweep.csv`, `approx_by_workload.csv`, `approx_overall.csv`, `parity.csv`, `memory.csv`, "
              "`failures.csv` hold every number above.", ""]
    (out / "REPORT.md").write_text("\n".join(lines))
    print(f"wrote {out / 'REPORT.md'} ({len(made)} figures)")


if __name__ == "__main__":
    main()
