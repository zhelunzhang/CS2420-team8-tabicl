"""Benchmark suite for tabicl-fast: datasets, workload shapes, arms and tiers.

Everything that decides what gets measured lives in this file and is fixed
before any GPU run (see ``benchmarks/PROTOCOL.md``). Change it only by adding a
new, separately named tier; do not edit a tier after looking at its results.

Data sources
------------
* ``openml:<data_id>``    scikit-learn ``fetch_openml`` (cached under ``--data-dir``)
* ``hf:<repo>:<file>:<target>``  a CSV/Parquet file of a Hugging Face dataset repo
* ``synthetic:<features>``       ``make_classification`` (no network needed)

The OpenML ids and Hugging Face paths below were written from memory in an
environment without network access. ``load_dataset`` records the name, shape
and class count it actually receives; ``run.py --check-data`` prints them so a
wrong id is caught before anything is timed.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

# ---------------------------------------------------------------------------
# Datasets
# ---------------------------------------------------------------------------
# role: "discovery" datasets may be used to choose the fork configuration;
# "confirmation" datasets are only ever evaluated with the configuration chosen
# on discovery. Datasets the project had already used before this suite was
# written (adult, bank-marketing, covertype) are discovery by construction.


@dataclass(frozen=True)
class Dataset:
    name: str
    source: str
    role: str  # discovery | confirmation | wide | synthetic
    note: str = ""


DATASETS: Dict[str, Dataset] = {
    d.name: d
    for d in [
        # --- discovery -----------------------------------------------------
        Dataset("electricity", "openml:151", "discovery", "~45k rows, 8 features, 2 classes"),
        Dataset("adult", "openml:1590", "discovery", "~49k rows, 14 features, 2 classes; used in earlier project runs"),
        Dataset("bank-marketing", "openml:1461", "discovery", "~45k rows, 16 features, 2 classes; used earlier"),
        Dataset("higgs", "openml:23512", "discovery", "~98k rows, 28 features, 2 classes"),
        Dataset("MiniBooNE", "openml:41150", "discovery", "~130k rows, 50 features, 2 classes"),
        Dataset("covertype", "openml:1596", "discovery", "~581k rows, 54 features, 7 classes; used earlier"),
        Dataset("nomao", "openml:1486", "discovery", "~34k rows, 118 features, 2 classes"),
        # --- confirmation --------------------------------------------------
        Dataset("jungle_chess", "openml:41027", "confirmation", "~45k rows, 6 features, 3 classes"),
        Dataset("shuttle", "openml:40685", "confirmation", "~58k rows, 9 features, 7 classes"),
        Dataset("magic-telescope", "openml:1120", "confirmation", "~19k rows, 10 features, 2 classes"),
        Dataset("numerai28.6", "openml:23517", "confirmation", "~96k rows, 21 features, 2 classes"),
        Dataset("connect-4", "openml:40668", "confirmation", "~68k rows, 42 features, 3 classes"),
        Dataset("jannis", "openml:41168", "confirmation", "~84k rows, 54 features, 4 classes"),
        Dataset("APSFailure", "openml:41138", "confirmation", "~76k rows, 170 features, 2 classes"),
        Dataset("volkert", "openml:41166", "confirmation", "~58k rows, 180 features, 10 classes"),
        # --- wide table for the approximate tier only (Amendment 1) ----------
        Dataset("christine", "openml:41142", "wide",
                "~5.4k rows, ~1.6k features, 2 classes; the table named in the A100 report of 29 Nov 2026"),
        # --- Hugging Face alternates (same role as their OpenML twin) -------
        Dataset("hf-covertype", "hf:inria-soda/tabular-benchmark:clf_num/covertype.csv:", "discovery",
                "tabular-benchmark numerical classification; last column is the target"),
        Dataset("hf-higgs", "hf:inria-soda/tabular-benchmark:clf_num/Higgs.csv:", "discovery", ""),
        Dataset("hf-miniboone", "hf:inria-soda/tabular-benchmark:clf_num/MiniBooNE.csv:", "discovery", ""),
        Dataset("hf-jannis", "hf:inria-soda/tabular-benchmark:clf_num/jannis.csv:", "confirmation", ""),
        # --- synthetic (regime map; never part of a headline number) -------
        *[Dataset(f"synthetic-{h}", f"synthetic:{h}", "synthetic", "make_classification") for h in
          (8, 32, 64, 128, 256, 512)],
    ]
}

MAX_CLASSES = 10  # KV caching does not support more classes than the checkpoint's max_classes


def _encode_frame(frame, target):
    """Numeric float32 features (categories as codes, missing as NaN) and integer labels."""
    import pandas as pd

    columns = []
    for name in frame.columns:
        column = frame[name]
        if pd.api.types.is_bool_dtype(column):
            values = column.astype("float32").to_numpy()
        elif pd.api.types.is_numeric_dtype(column):
            values = pd.to_numeric(column, errors="coerce").to_numpy(dtype="float32", na_value=np.nan)
        else:
            codes, _ = pd.factorize(column, sort=True)
            values = codes.astype("float32")
            values[codes < 0] = np.nan
        columns.append(values)
    X = np.stack(columns, axis=1).astype("float32")
    labels, _ = pd.factorize(pd.Series(target).astype(str), sort=True)
    keep = labels >= 0
    return X[keep], labels[keep].astype("int64")


def _load_raw(dataset: Dataset, data_dir: Path, seed: int, rows_needed: int) -> Tuple[np.ndarray, np.ndarray, dict]:
    kind, _, spec = dataset.source.partition(":")
    if kind == "synthetic":
        from sklearn.datasets import make_classification

        features = int(spec)
        X, y = make_classification(
            n_samples=rows_needed,
            n_features=features,
            n_informative=min(20, max(2, features // 2)),
            n_redundant=0,
            n_classes=2,
            random_state=20261128 + features,
        )
        return X.astype("float32"), y.astype("int64"), dict(generator="make_classification")
    if kind == "openml":
        from sklearn.datasets import fetch_openml

        bunch = fetch_openml(data_id=int(spec), as_frame=True, data_home=str(data_dir / "openml"), parser="auto")
        X, y = _encode_frame(bunch.data, bunch.target)
        details = getattr(bunch, "details", {}) or {}
        return X, y, dict(openml_id=int(spec), openml_name=details.get("name"), openml_version=details.get("version"))
    if kind == "hf":
        import pandas as pd
        from huggingface_hub import hf_hub_download

        repo, filename, target = spec.split(":")
        path = hf_hub_download(repo_id=repo, filename=filename, repo_type="dataset", cache_dir=str(data_dir / "hf"))
        frame = pd.read_parquet(path) if filename.endswith(".parquet") else pd.read_csv(path)
        target = target or frame.columns[-1]
        X, y = _encode_frame(frame.drop(columns=[target]), frame[target])
        return X, y, dict(hf_repo=repo, hf_file=filename, target=target)
    raise ValueError(f"Unknown data source {dataset.source!r}")


def load_dataset(name: str, support: int, queries: int, data_dir: Path, seed: int = 0):
    """Return ``(X_support, y_support, X_query, y_query, metadata)`` for one workload.

    Support and query rows are disjoint random samples drawn with ``seed``. Rows
    whose features duplicate a support row exactly are removed from the queries.
    Raises ``ValueError`` when the dataset cannot supply the requested sizes.
    """
    dataset = DATASETS[name]
    X, y, origin = _load_raw(dataset, Path(data_dir), seed, support + queries + 64)
    n_classes = int(len(np.unique(y)))
    if n_classes > MAX_CLASSES:
        raise ValueError(f"{name}: {n_classes} classes exceeds the {MAX_CLASSES} supported with KV caching")
    if len(X) < support + queries:
        raise ValueError(f"{name}: {len(X)} rows cannot supply {support} support + {queries} query rows")

    rng = np.random.default_rng(1000003 * seed + int(hashlib.sha256(name.encode()).hexdigest()[:8], 16))
    order = rng.permutation(len(X))
    support_ids = order[:support]
    # Every class must appear in the support set.
    present = set(np.unique(y[support_ids]).tolist())
    for cls in np.unique(y):
        if int(cls) not in present:
            candidates = order[support:][y[order[support:]] == cls]
            support_ids[int(rng.integers(support))] = candidates[0]
    support_set = set(support_ids.tolist())
    rest = np.array([i for i in order if i not in support_set][: 2 * queries + 4096])
    support_keys = {np.nan_to_num(row, nan=-12345.0).tobytes() for row in X[support_ids]}
    distinct = np.array([np.nan_to_num(X[i], nan=-12345.0).tobytes() not in support_keys for i in rest])
    query_pool = rest[distinct]
    if len(query_pool) < queries:
        raise ValueError(f"{name}: only {len(query_pool)} support-distinct query rows, need {queries}")
    query_ids = query_pool[:queries]

    Xs, ys, Xq, yq = X[support_ids], y[support_ids], X[query_ids], y[query_ids]
    digest = hashlib.sha256()
    for array in (Xs, ys, Xq, yq):
        digest.update(np.ascontiguousarray(array).tobytes())
    metadata = dict(
        dataset=name,
        source=dataset.source,
        role=dataset.role,
        rows_available=int(len(X)),
        features=int(X.shape[1]),
        classes=n_classes,
        support=int(support),
        queries=int(queries),
        seed=int(seed),
        nan_fraction=float(np.isnan(X).mean()),
        support_class_counts=np.bincount(ys, minlength=n_classes).tolist(),
        input_sha256=digest.hexdigest(),
        **origin,
    )
    return Xs, ys, Xq, yq, metadata


# ---------------------------------------------------------------------------
# Arms
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Arm:
    """One way of running prediction.

    ``fast`` is a ``FastConfig`` option dict (exact execution options). ``tied`` is
    a ``TiedRowConfig`` option dict: such an arm is *approximate*, is fitted with
    its own estimator (the maps are calibrated at fit) and is judged by the
    approximate gate, never by the exact parity gate.
    """

    name: str
    kv_cache: bool
    fast: Optional[dict] = None
    stock: bool = False  # unmodified upstream behaviour
    cuda_only: bool = False
    tied: Optional[dict] = None

    @property
    def approximate(self) -> bool:
        return self.tied is not None

    @property
    def fit_key(self) -> str:
        """Arms with the same key share one fitted estimator."""
        base = "kv" if self.kv_cache else "nocache"
        return base if self.tied is None else base + "+tied:" + json.dumps(self.tied, sort_keys=True)


SMALL_TILES = (64, 128, 256)  # every arm family, as in the first version of the suite
# Amendment 1: larger tiles and the automatic tile size, for the families that do not
# query device memory per tile.


def _is_small(tile) -> bool:
    return tile != "auto" and tile <= max(SMALL_TILES)


def build_arms(tiles: List, approx: bool = False) -> List[Arm]:
    arms = [
        Arm("stock_nocache", kv_cache=False, stock=True),
        Arm("stock_kv", kv_cache=True, stock=True),
        Arm("fork_allocator", kv_cache=True, fast=dict(preset="allocator")),
        Arm("fork_branchless", kv_cache=True,
            fast=dict(retain_allocator_cache=True, branchless_eval=True, cache_logn=True)),
    ]
    for tile in tiles:
        if _is_small(tile) or tile == "auto":
            arms.append(Arm(f"fork_tiled_{tile}", True, dict(preset="tiled", query_tile_size=tile)))
        arms += [
            Arm(f"fork_tiled_fixed_{tile}", True, dict(preset="tiled_fixed", query_tile_size=tile)),
            Arm(f"fork_overlap_{tile}", True, dict(preset="overlap", query_tile_size=tile), cuda_only=True),
            Arm(f"fork_graph_serial_{tile}", True, dict(preset="graph_serial", query_tile_size=tile), cuda_only=True),
            Arm(f"fork_graph_overlap_{tile}", True, dict(preset="graph_overlap", query_tile_size=tile), cuda_only=True),
        ]
    if approx:
        fixed_auto = dict(preset="tiled_fixed", query_tile_size="auto")
        arms += [
            Arm("approx_tied_rho", True, tied=dict(rule="rho", tied_fraction=0.5, apply_to="all")),
            Arm("approx_tied_rho_query", True, tied=dict(rule="rho", tied_fraction=0.5, apply_to="query")),
            Arm("approx_tied_sensitivity", True, tied=dict(rule="sensitivity", tied_fraction=0.5, apply_to="all")),
            Arm("approx_tied_rho_fixed_auto", True, fast=fixed_auto,
                tied=dict(rule="rho", tied_fraction=0.5, apply_to="all")),
        ]
    return arms


STOCK_ARMS = ("stock_nocache", "stock_kv")
REFERENCE_ARM = "stock_kv"  # parity reference: same cache, upstream execution
PRIMARY_ARM = "fork_graph_overlap_128"  # declared 28 Nov 2026, before any run of this suite
SECONDARY_ARM = "fork_tiled_fixed_auto"  # declared 29 Nov 2026 (Amendment 1), before any run of this suite
APPROX_PRIMARY_ARM = "approx_tied_rho"  # declared 29 Nov 2026 (Amendment 1)

# Gate for approximate arms, taken unchanged from the project's 03_tiedrow protocol
# (frozen 22 Nov 2026): per workload, and for an arm over the tier's datasets.
APPROX_GATE = dict(
    max_kl=0.02,  # mean over queries of KL(stock_kv || arm), nats
    min_class_agreement=0.98,
    max_accuracy_loss=0.01,
    arm_min_pass_fraction=5 / 6,
    arm_max_mean_kl=0.02,
    arm_min_class_agreement=0.90,
)

AMENDMENTS = (
    dict(
        number=1,
        date="2026-11-29",
        before_any_run=True,
        summary="Tile sweep extended to 1,024 and 4,096 rows and an automatic tile size; second pre-declared "
                "exact arm fork_tiled_fixed_auto; hypothesis H6 (overlap gain shrinks with tile size); "
                "new 'approx' tier for head-selective tied row attention with its own gate; managed tiles "
                "reuse the first tile's memory plan (preset 'tiled').",
        reason="A collaborator's A100 measurements (eager execution with Python threads, a different "
               "implementation) reported on 29 Nov 2026 that larger tiles speed up serial execution far more "
               "than two-stream overlap does, and that sensitivity-selected tied row attention passed held-out "
               "validation with a row-stage speed-up. No result of this suite existed when this was written.",
    ),
)


# ---------------------------------------------------------------------------
# Workloads and tiers
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Workload:
    dataset: str
    support: int
    queries: int
    n_estimators: int
    precision: str  # "fp32" (AMP and FA3 off) or "auto" (estimator defaults)
    gpu_cap_gb: Optional[float] = None  # emulate a smaller GPU; None = whole device

    @property
    def key(self) -> str:
        cap = "" if self.gpu_cap_gb is None else f"-cap{self.gpu_cap_gb:g}"
        return f"{self.dataset}-s{self.support}-q{self.queries}-e{self.n_estimators}-{self.precision}{cap}"


@dataclass(frozen=True)
class Tier:
    name: str
    description: str
    workloads: Tuple[Workload, ...]
    tiles: tuple  # tile lengths in query rows; may contain "auto"
    sessions: int  # fresh processes per workload (replication)
    rounds: int  # interleaved timing rounds per session
    warmups: int = 2
    approx: bool = False  # include the approximate (tied row attention) arms


def _grid(datasets, shapes, estimators, precisions, cap=None):
    return tuple(
        Workload(d, s, q, e, p, cap) for d in datasets for (s, q) in shapes for e in estimators for p in precisions
    )


_DISCOVERY = [n for n, d in DATASETS.items() if d.role == "discovery" and not n.startswith("hf-")]
_CONFIRMATION = [n for n, d in DATASETS.items() if d.role == "confirmation" and not n.startswith("hf-")]
_SWEEP = (64, 128, 256, 1024, 4096, "auto")
# Wide tables for the approximate tier: the row stage's share of the time grows with width.
_APPROX = ["MiniBooNE", "nomao", "jannis", "APSFailure", "volkert", "christine"]

TIERS: Dict[str, Tier] = {
    t.name: t
    for t in [
        Tier(
            "smoke",
            "Harness check on any device, including CPU with random weights. Not a result.",
            _grid(["synthetic-8"], [(96, 160)], [1, 2], ["fp32"]),
            tiles=(64, "auto"),
            sessions=1,
            rounds=2,
            warmups=1,
        ),
        Tier(
            "quick",
            "First look: three discovery datasets, one shape, single view, FP32. Estimated at roughly 15 minutes "
            "on a T4 (not yet measured).",
            _grid(["electricity", "adult", "MiniBooNE"], [(2048, 8192)], [1], ["fp32"]),
            tiles=_SWEEP,
            sessions=1,
            rounds=5,
        ),
        Tier(
            "discovery",
            "All discovery datasets, two shapes, single view, FP32 and default precision. The fork configuration "
            "for confirmation is chosen from this tier only.",
            _grid(_DISCOVERY, [(2048, 2048), (2048, 8192)], [1], ["fp32", "auto"]),
            tiles=_SWEEP,
            sessions=2,
            rounds=7,
        ),
        Tier(
            "confirmation",
            "Held-out datasets with the same shapes and settings as discovery. Report the primary arm and the arm "
            "chosen on discovery; nothing is tuned here.",
            _grid(_CONFIRMATION, [(2048, 2048), (2048, 8192)], [1], ["fp32", "auto"]),
            tiles=_SWEEP,
            sessions=2,
            rounds=7,
        ),
        Tier(
            "ensemble",
            "The default 8-view ensemble on every discovery and confirmation dataset at the query-heavy shape. "
            "Checks that single-view results carry over to the estimator's default configuration; evaluated with "
            "the arm already chosen on discovery.",
            _grid(_DISCOVERY + _CONFIRMATION, [(2048, 8192)], [8], ["fp32", "auto"]),
            tiles=_SWEEP,
            sessions=2,
            rounds=5,
        ),
        Tier(
            "regime",
            "Synthetic regime map: feature width x query count at 2,048 support rows, single view, FP32. "
            "Diagnostic only; explains where the gain appears and disappears.",
            _grid([f"synthetic-{h}" for h in (8, 32, 128, 256)], [(2048, 2048), (2048, 8192), (2048, 32768)],
                  [1], ["fp32"]),
            tiles=_SWEEP,
            sessions=2,
            rounds=7,
        ),
        Tier(
            "pressure",
            "Memory-pressure regime: large, wide query sets under a 2 GiB and a 4 GiB allocator cap. Tests whether "
            "tiling keeps intermediates on the GPU where the full-query path offloads, falls back or fails.",
            _grid(["synthetic-256"], [(2048, 16384)], [1], ["fp32"], cap=2.0)
            + _grid(["synthetic-256", "synthetic-512"], [(2048, 32768)], [1], ["fp32"], cap=4.0),
            tiles=(128, 1024, "auto"),
            sessions=2,
            rounds=5,
        ),
        Tier(
            "approx",
            "Approximate extension, reported separately from every exact result: head-selective tied row "
            "attention on six wide tables, single view, FP32 and default precision, plus the default 8-view "
            "ensemble on christine. Judged by the approximate gate (KL, class agreement, accuracy loss against "
            "stock_kv) and timed against stock_kv, with and without the cost of calibration at fit.",
            _grid(_APPROX, [(2048, 2048)], [1], ["fp32", "auto"]) + _grid(["christine"], [(2048, 2048)], [8], ["auto"]),
            tiles=("auto",),
            sessions=2,
            rounds=5,
            approx=True,
        ),
    ]
}


def describe() -> dict:
    """The whole suite as plain data, for the record written next to results."""
    return dict(
        datasets={k: asdict(v) for k, v in DATASETS.items()},
        tiers={
            k: dict(description=t.description, tiles=list(t.tiles), sessions=t.sessions, rounds=t.rounds,
                    warmups=t.warmups, approx=t.approx, workloads=[w.key for w in t.workloads],
                    arms=[a.name for a in build_arms(list(t.tiles), t.approx)])
            for k, t in TIERS.items()
        },
        reference_arm=REFERENCE_ARM,
        primary_arm=PRIMARY_ARM,
        secondary_arm=SECONDARY_ARM,
        approx_primary_arm=APPROX_PRIMARY_ARM,
        approx_gate=APPROX_GATE,
        stock_arms=list(STOCK_ARMS),
        amendments=list(AMENDMENTS),
    )


def suite_sha256() -> str:
    return hashlib.sha256(json.dumps(describe(), sort_keys=True).encode()).hexdigest()
