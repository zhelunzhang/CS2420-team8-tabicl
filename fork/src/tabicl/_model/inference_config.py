from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any, Dict, Optional, Union

import torch


class MgrConfig:
    """Config class for ``InferenceManager``.

    Allowed Keys
    ------------
    **General:**

    - ``device``: Device to use for inference.
    - ``use_amp``: Whether to use automatic mixed precision during inference.
    - ``use_fa3``: Whether to use Flash Attention 3 during inference.
    - ``verbose``: Whether to print detailed information during inference.

    **Batching:**

    - ``min_batch_size``: Minimum batch size to try before raising an error.
    - ``safety_factor``: Factor to multiply estimated batch size by for conservative
      memory usage.
    - ``unified_memory_safety_factor``: Fraction (0-1) of the available host RAM that
      device allocations may use on devices that share memory with the host
      (integrated GPUs, MPS).

    **Offloading:**

    - ``offload``: Where to store output tensors during inference.

      - ``"gpu"`` or ``False``: Keep outputs on GPU. Fastest but limited by VRAM.
      - ``"cpu"`` or ``True``: Offload to CPU memory. Uses pinned memory for faster
        transfers if output size <= ``max_pinned_memory_mb``.
      - ``"disk"``: Offload to memory-mapped files. Supports outputs larger than RAM.
      - ``"auto"``: Automatically choose based on available memory (default).
        Uses ``auto_offload_threshold`` to decide when to offload from GPU.

    - ``auto_offload_threshold``: GPU memory threshold (0-1) for automatic offloading.
      When ``offload="auto"``, outputs exceeding this fraction of available GPU memory
      are offloaded to CPU or disk. Default is 0.5 (50%).

    **CPU offloading:**

    - ``cpu_safety_factor``: Safety margin (0-1) for CPU memory estimation.
    - ``max_pinned_memory_mb``: Maximum output size (MB) to use pinned memory.
      Larger outputs use regular memory which can be swapped.

    **Disk offloading:**

    - ``disk_offload_dir``: Directory for memory-mapped files. If None, disk
      offloading is disabled and an error is raised when CPU memory is insufficient.
    - ``disk_min_free_mb``: Minimum free disk space to maintain (MB).
    - ``disk_flush_mb``: Flush to disk after writing this many MB.
    - ``disk_cleanup``: Auto-cleanup files when tensors are garbage collected.
    - ``disk_file_prefix``: Prefix for memory-mapped file names.
    - ``disk_dtype``: Override dtype for disk storage (e.g. float16 to save space).
    - ``disk_safety_factor``: Safety margin (0-1) for disk space estimation.

    **Async transfer:**

    - ``use_async``: Use async device-to-host transfers with backend stream/event
      primitives when available (falls back to synchronous copy otherwise).
    - ``async_depth``: Max pending async copies before blocking.

    **Fork extensions (all default to upstream behaviour):**

    - ``retain_allocator_cache``: If True, device-memory queries keep the allocator
      cache instead of flushing it, and count reserved-but-unused memory as available.
    - ``strict_offload``: If True and ``offload`` explicitly requests the GPU, raise
      :class:`HostFallbackError` instead of silently storing the output on the host.
    - ``single_batch``: If True, run the forward once over the whole input without
      querying device memory or allocating an offload buffer. The caller is then
      responsible for bounding the input size (see ``FastConfig.query_tile_size``).
    """

    _ALLOWED_KEYS = {
        # General
        "device",
        "use_amp",
        "use_fa3",
        "verbose",
        # Batching
        "min_batch_size",
        "safety_factor",
        "unified_memory_safety_factor",
        # Offloading
        "offload",
        "auto_offload_threshold",
        # CPU offloading
        "cpu_safety_factor",
        "max_pinned_memory_mb",
        # Disk offloading
        "disk_offload_dir",
        "disk_min_free_mb",
        "disk_flush_mb",
        "disk_cleanup",
        "disk_file_prefix",
        "disk_dtype",
        "disk_safety_factor",
        # Async transfer
        "use_async",
        "async_depth",
        # Fork extensions
        "retain_allocator_cache",
        "strict_offload",
        "single_batch",
    }
    _TYPE_SPECS = {
        # General
        "device": {
            "expected_type": (type(None), str, torch.device),
            "validator": None,
            "error_msg": "device must be a string or torch.device",
        },
        "use_amp": {"expected_type": bool, "validator": None, "error_msg": "use_amp must be a boolean"},
        "use_fa3": {"expected_type": bool, "validator": None, "error_msg": "use_fa3 must be a boolean"},
        "verbose": {"expected_type": bool, "validator": None, "error_msg": "verbose must be a boolean"},
        # Batching
        "min_batch_size": {
            "expected_type": int,
            "validator": lambda x: x >= 1,
            "error_msg": "min_batch_size must be an integer >= 1",
        },
        "safety_factor": {
            "expected_type": float,
            "validator": lambda x: 0.0 <= x <= 1.0,
            "error_msg": "safety_factor must be a float between 0 and 1",
        },
        "unified_memory_safety_factor": {
            "expected_type": float,
            "validator": lambda x: 0.0 <= x <= 1.0,
            "error_msg": "unified_memory_safety_factor must be a float between 0 and 1",
        },
        # Offloading
        "offload": {
            "expected_type": (bool, str),
            "validator": lambda x: isinstance(x, bool) or x in ("auto", "gpu", "cpu", "disk"),
            "error_msg": "offload must be a boolean or one of 'auto', 'gpu', 'cpu', 'disk'",
        },
        "auto_offload_threshold": {
            "expected_type": float,
            "validator": lambda x: 0.0 <= x <= 1.0,
            "error_msg": "auto_offload_threshold must be a float between 0 and 1",
        },
        # CPU offloading
        "cpu_safety_factor": {
            "expected_type": float,
            "validator": lambda x: 0.0 <= x <= 1.0,
            "error_msg": "cpu_safety_factor must be a float between 0 and 1",
        },
        "max_pinned_memory_mb": {
            "expected_type": (int, float),
            "validator": lambda x: x >= 0,
            "error_msg": "max_pinned_memory_mb must be a non-negative number",
        },
        # Disk offloading
        "disk_offload_dir": {
            "expected_type": (type(None), str),
            "validator": None,
            "error_msg": "disk_offload_dir must be a string path or None",
        },
        "disk_min_free_mb": {
            "expected_type": (int, float),
            "validator": lambda x: x >= 0,
            "error_msg": "disk_min_free_mb must be a non-negative number",
        },
        "disk_flush_mb": {
            "expected_type": (int, float),
            "validator": lambda x: x >= 0,
            "error_msg": "disk_flush_mb must be a non-negative number",
        },
        "disk_cleanup": {"expected_type": bool, "validator": None, "error_msg": "disk_cleanup must be a boolean"},
        "disk_file_prefix": {"expected_type": str, "validator": None, "error_msg": "disk_file_prefix must be a string"},
        "disk_dtype": {
            "expected_type": (type(None), torch.dtype),
            "validator": None,
            "error_msg": "disk_dtype must be a torch.dtype or None",
        },
        "disk_safety_factor": {
            "expected_type": float,
            "validator": lambda x: 0.0 <= x <= 1.0,
            "error_msg": "disk_safety_factor must be a float between 0 and 1",
        },
        # Async transfer
        "use_async": {"expected_type": bool, "validator": None, "error_msg": "use_async must be a boolean"},
        "async_depth": {
            "expected_type": int,
            "validator": lambda x: x >= 1,
            "error_msg": "async_depth must be an integer >= 1",
        },
        # Fork extensions
        "retain_allocator_cache": {
            "expected_type": bool,
            "validator": None,
            "error_msg": "retain_allocator_cache must be a boolean",
        },
        "strict_offload": {"expected_type": bool, "validator": None, "error_msg": "strict_offload must be a boolean"},
        "single_batch": {"expected_type": bool, "validator": None, "error_msg": "single_batch must be a boolean"},
    }

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            self._validate_and_set(key, value)

    def keys(self):
        """Return set of keys that have values set."""
        return {k for k in self._ALLOWED_KEYS if hasattr(self, k)}

    def items(self):
        """Return items as dict.items()."""
        return {k: getattr(self, k) for k in self.keys()}.items()

    def _validate_and_set(self, key, value):
        """Validate parameter type and value before setting."""
        if key not in self._ALLOWED_KEYS:
            raise KeyError(f"Invalid config key: {key}. Allowed keys: {self._ALLOWED_KEYS}")

        type_spec = self._TYPE_SPECS.get(key)
        expected_type = type_spec["expected_type"]
        validator = type_spec["validator"]
        error_msg = type_spec["error_msg"]

        if not isinstance(value, expected_type):
            raise TypeError(f"{error_msg}. Got {type(value).__name__}")

        if validator and not validator(value):
            raise ValueError(error_msg)

        setattr(self, key, value)

    def __iter__(self):
        """Return iterator over allowed keys that have values set."""
        return iter(k for k in self._ALLOWED_KEYS if hasattr(self, k))

    def __getitem__(self, key):
        if key not in self._ALLOWED_KEYS:
            raise KeyError(f"Invalid config key: {key}. Allowed keys: {self._ALLOWED_KEYS}")
        return getattr(self, key, None)

    def get(self, key, default=None):
        """Get value for key or raise KeyError if key doesn't exist.

        Parameters
        ----------
        key : str
            The configuration key to get.

        default : Any, default=None
            Default value to return if the key exists but the value is None.

        Returns
        -------
        Any
            The value for the key, or default if the value is None.
        """
        try:
            value = self[key]
            return default if value is None else value
        except KeyError:
            raise KeyError(f"Invalid config key: {key}. Allowed keys: {self._ALLOWED_KEYS}")

    def update(self, other):
        """Update configuration with values from another dict-like object."""
        if not isinstance(other, (dict, MgrConfig)):
            raise TypeError(f"Expected dict or MgrConfig, got {type(other)}")

        for key, value in other.items() if isinstance(other, dict) else vars(other).items():
            self._validate_and_set(key, value)
        return self


@dataclass
class FastConfig:
    """Opt-in exact execution changes for cached prediction (tabicl-fast fork).

    Every option leaves the model's mathematics unchanged: the same weights, the
    same attention operations and the complete support context are used. With all
    options at their defaults the code path is the upstream one.

    Parameters
    ----------
    retain_allocator_cache : bool, default=False
        Stop flushing the device allocator cache on every memory query and count
        reusable reserved memory as available. Applies to every stage and to
        ``fit`` as well as ``predict``.

    branchless_eval : bool, default=False
        Replace data-dependent Python branches on skip-value masks in evaluation
        (``SkippableLinear`` and the cached induced-attention block) by tensor
        selection. This removes a device-to-host synchronisation per layer call
        and is required by ``cuda_graphs``.

    cache_logn : bool, default=False
        Reuse the ``log(n)`` scalar tensors of scalable softmax instead of creating
        one from host memory in every attention call.

    query_tile_size : Optional[int or "auto"], default=None
        Cached prediction only. Run column embedding and row interaction over
        tiles of this many query rows and keep only the compact row
        representations, then run in-context learning once over all queries.
        ``None`` keeps the upstream full-query column stage. ``"auto"`` picks the
        largest power-of-two tile whose estimated peak memory (upstream's
        ``MemoryEstimator`` for the column and row stage plus the tile's cell
        tensor) fits in ``auto_tile_fraction`` of the free device memory; the
        choice is made once per fitted cache and query shape and then reused.

    auto_tile_fraction : float, default=0.5
        Share of the free device memory a tile may use with
        ``query_tile_size="auto"``.

    reuse_tile_plan : bool, default=False
        Memory-managed tiles only (``fixed_plan=False``). The managers plan the
        first tile; when both stages ran it in a single batch on the device, the
        remaining tiles of the call reuse that decision instead of querying
        (and synchronising) the device twice per tile. An out-of-memory error
        returns the call to per-tile planning.

    fixed_plan : bool, default=False
        Requires ``query_tile_size``. Run each tile's column and row stage as one
        forward without device-memory queries (which synchronise the device). On
        an out-of-memory error the call falls back to memory-managed serial tiles.

    stage_overlap : bool, default=False
        CUDA only; requires ``query_tile_size`` and ``fixed_plan``. Compute the
        column stage of tile ``i+1`` on one CUDA stream while the row stage of
        tile ``i`` runs on another. Ignored (serial execution) on other devices.

    overlap_depth : int, default=2
        Maximum number of column-stage outputs alive at once with ``stage_overlap``.

    cuda_graphs : bool, default=False
        CUDA only; requires ``query_tile_size``, ``fixed_plan`` and
        ``branchless_eval``. Capture the column and row stage of each tile shape as
        CUDA graphs and replay them. Captured graphs keep private memory pools
        alive on the model (see ``max_graph_plans``).

    max_graph_plans : int, default=4
        Number of captured (cache, query shape) plans kept per model.

    strict_offload : bool, default=False
        Raise instead of silently placing a GPU-requested output on the host.
    """

    retain_allocator_cache: bool = False
    branchless_eval: bool = False
    cache_logn: bool = False
    query_tile_size: Optional[Union[int, str]] = None
    auto_tile_fraction: float = 0.5
    reuse_tile_plan: bool = False
    fixed_plan: bool = False
    stage_overlap: bool = False
    overlap_depth: int = 2
    cuda_graphs: bool = False
    max_graph_plans: int = 4
    strict_offload: bool = False

    PRESETS = ("off", "allocator", "tiled", "tiled_fixed", "overlap", "graph_serial", "graph_overlap")

    def __post_init__(self):
        for name in ("retain_allocator_cache", "branchless_eval", "cache_logn", "fixed_plan", "stage_overlap",
                     "cuda_graphs", "strict_offload", "reuse_tile_plan"):
            if not isinstance(getattr(self, name), bool):
                raise TypeError(f"{name} must be a boolean")
        if self.query_tile_size is not None and self.query_tile_size != "auto" and (
            isinstance(self.query_tile_size, bool) or not isinstance(self.query_tile_size, int)
            or self.query_tile_size < 1
        ):
            raise ValueError('query_tile_size must be a positive integer, "auto" or None')
        if isinstance(self.auto_tile_fraction, bool) or not isinstance(self.auto_tile_fraction, (int, float)) or not (
            0.0 < self.auto_tile_fraction <= 1.0
        ):
            raise ValueError("auto_tile_fraction must be in (0, 1]")
        if self.reuse_tile_plan and (self.query_tile_size is None or self.fixed_plan):
            raise ValueError("reuse_tile_plan applies to memory-managed tiles: set query_tile_size, not fixed_plan")
        for name in ("overlap_depth", "max_graph_plans"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if self.fixed_plan and self.query_tile_size is None:
            raise ValueError("fixed_plan requires query_tile_size")
        if self.stage_overlap and not self.fixed_plan:
            raise ValueError("stage_overlap requires query_tile_size and fixed_plan")
        if self.cuda_graphs and not (self.fixed_plan and self.branchless_eval):
            raise ValueError("cuda_graphs requires query_tile_size, fixed_plan and branchless_eval")

    @property
    def enabled(self) -> bool:
        """Whether any option differs from upstream behaviour."""
        return self != FastConfig()

    @classmethod
    def preset(cls, name: str, query_tile_size: Union[int, str] = 128) -> "FastConfig":
        """Named option sets used by the benchmark.

        ``off`` is upstream behaviour. Each later preset adds to the previous
        exact changes: ``allocator`` (allocator-cache reuse), ``tiled`` (managed
        serial stage tiles that reuse the first tile's memory plan), ``tiled_fixed`` (fixed-plan tiles with branchless
        evaluation), ``overlap`` (eager two-stream overlap), ``graph_serial`` and
        ``graph_overlap`` (captured tiles, replayed serially or overlapped).
        """
        if name not in cls.PRESETS:
            raise ValueError(f"Unknown preset {name!r}. Expected one of {cls.PRESETS}.")
        if name == "off":
            return cls()
        if name == "allocator":
            return cls(retain_allocator_cache=True)
        if name == "tiled":
            return cls(retain_allocator_cache=True, query_tile_size=query_tile_size, reuse_tile_plan=True)
        base = dict(retain_allocator_cache=True, branchless_eval=True, cache_logn=True,
                    query_tile_size=query_tile_size, fixed_plan=True)
        if name == "tiled_fixed":
            return cls(**base)
        if name == "overlap":
            return cls(**base, stage_overlap=True)
        if name == "graph_serial":
            return cls(**base, cuda_graphs=True)
        return cls(**base, cuda_graphs=True, stage_overlap=True)

    @classmethod
    def coerce(cls, value: Union[None, str, dict, "FastConfig"]) -> "FastConfig":
        """Build a ``FastConfig`` from ``None``, a preset name, a dict or an instance."""
        if value is None:
            return cls()
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            return cls.preset(value)
        if isinstance(value, dict):
            allowed = {f.name for f in fields(cls)}
            unknown = set(value) - allowed - {"preset"}
            if unknown:
                raise KeyError(f"Invalid FAST_CONFIG keys: {sorted(unknown)}. Allowed keys: {sorted(allowed)}")
            options = dict(value)
            preset = options.pop("preset", None)
            if preset is None:
                return cls(**options)
            tile = options.pop("query_tile_size", None)
            start = cls.preset(preset) if tile is None else cls.preset(preset, tile)
            merged = {f.name: getattr(start, f.name) for f in fields(cls)}
            merged.update(options)
            return cls(**merged)
        raise TypeError(f"FAST_CONFIG must be None, a preset name, a dict or FastConfig, got {type(value)}")


@dataclass
class TiedRowConfig:
    """Opt-in *approximate* row stage: head-selective tied row attention.

    This is not one of the exact execution options and is deliberately kept
    out of :class:`FastConfig`. It changes the model's predictions.

    In the row stage every row attends over its own ``H + C`` tokens. For a
    chosen subset of attention heads the per-row attention probabilities are
    replaced by one map per (layer, head) estimated from a sample of support
    rows; those heads then skip their query/key projections, the score
    computation and the softmax. The other heads stay native. The idea follows
    tied row attention (MSA Transformer) and was studied for this model in the
    project's ``CLAUDEAUTO/03_tiedrow`` experiment, where tying every head
    failed its accuracy gates and tying about half of the heads passed.

    Parameters
    ----------
    enabled : bool, default=False
        Use tied row attention. Maps are calibrated when the cache is built.

    rule : {"rho", "sensitivity", "mask"}, default="rho"
        How heads are chosen. ``"rho"`` ties the heads whose attention is most
        shared across rows (largest tied fraction ``rho``, the rule validated in
        ``03_tiedrow`` as ``M1-median`` when ``tied_fraction=0.5``).
        ``"sensitivity"`` ties the heads whose tying changes the row
        representations of the calibration rows least (this fork's definition of
        a sensitivity rule, not a collaborator's implementation). ``"mask"``
        uses ``head_mask`` as given.

    tied_fraction : float, default=0.5
        Share of the (layer, head) pairs to tie for ``"rho"`` and ``"sensitivity"``.

    rho_threshold : Optional[float], default=None
        With ``rule="rho"``: tie heads with ``rho >= rho_threshold`` instead of a
        fixed share.

    head_mask : Optional[sequence of sequences of bool], default=None
        ``head_mask[layer][head]`` for ``rule="mask"``.

    calibration_rows : int, default=64
        Number of support rows used to estimate the maps.

    apply_to : {"all", "query"}, default="all"
        ``"all"`` also computes the support rows' representations with tied
        heads when the cache is built (the protocol validated in ``03_tiedrow``).
        ``"query"`` keeps the cache native and ties query rows only.

    seed : int, default=0
        Seed of the calibration-row sample.
    """

    enabled: bool = False
    rule: str = "rho"
    tied_fraction: float = 0.5
    rho_threshold: Optional[float] = None
    head_mask: Optional[Any] = None
    calibration_rows: int = 64
    apply_to: str = "all"
    seed: int = 0

    def __post_init__(self):
        if not isinstance(self.enabled, bool):
            raise TypeError("enabled must be a boolean")
        if self.rule not in ("rho", "sensitivity", "mask"):
            raise ValueError("rule must be 'rho', 'sensitivity' or 'mask'")
        if self.apply_to not in ("all", "query"):
            raise ValueError("apply_to must be 'all' or 'query'")
        if not (0.0 <= float(self.tied_fraction) <= 1.0):
            raise ValueError("tied_fraction must be in [0, 1]")
        if self.rho_threshold is not None and self.rule != "rho":
            raise ValueError("rho_threshold requires rule='rho'")
        if self.rule == "mask" and self.head_mask is None:
            raise ValueError("rule='mask' requires head_mask")
        if isinstance(self.calibration_rows, bool) or not isinstance(self.calibration_rows, int) or self.calibration_rows < 1:
            raise ValueError("calibration_rows must be a positive integer")
        if self.head_mask is not None:
            self.head_mask = tuple(tuple(bool(v) for v in layer) for layer in self.head_mask)

    @classmethod
    def coerce(cls, value: Union[None, bool, str, dict, "TiedRowConfig"]) -> "TiedRowConfig":
        """Build a ``TiedRowConfig`` from ``None``, a bool, a rule name, a dict or an instance."""
        if value is None or value is False:
            return cls()
        if value is True:
            return cls(enabled=True)
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            return cls(enabled=True, rule=value)
        if isinstance(value, dict):
            allowed = {f.name for f in fields(cls)}
            unknown = set(value) - allowed
            if unknown:
                raise KeyError(f"Invalid TIED_ROWS keys: {sorted(unknown)}. Allowed keys: {sorted(allowed)}")
            options = dict(value)
            options.setdefault("enabled", True)
            return cls(**options)
        raise TypeError(f"TIED_ROWS must be None, a bool, a rule name, a dict or TiedRowConfig, got {type(value)}")


@dataclass
class InferenceConfig:
    """Configuration class for inference."""

    COL_CONFIG: MgrConfig = None
    ROW_CONFIG: MgrConfig = None
    ICL_CONFIG: MgrConfig = None
    FAST_CONFIG: FastConfig = None
    TIED_ROWS: TiedRowConfig = None

    def __post_init__(self):
        self.FAST_CONFIG = FastConfig.coerce(self.FAST_CONFIG)
        self.TIED_ROWS = TiedRowConfig.coerce(self.TIED_ROWS)
        self._check_extensions()
        if isinstance(self.COL_CONFIG, dict):
            self.COL_CONFIG = MgrConfig(**self.COL_CONFIG)
        elif self.COL_CONFIG is None:
            self.COL_CONFIG = MgrConfig(
                # General
                device=None,
                use_amp=True,
                use_fa3=True,
                verbose=False,
                # Batching
                min_batch_size=1,
                safety_factor=0.8,
                unified_memory_safety_factor=0.5,
                # Offloading
                offload="auto",
                auto_offload_threshold=0.5,
                # CPU offloading
                cpu_safety_factor=0.85,
                max_pinned_memory_mb=32768.0,  # 32 GB
                # Disk offloading
                disk_offload_dir=None,
                disk_min_free_mb=1024.0,  # 1 GB
                disk_flush_mb=8192.0,  # 8 GB
                disk_cleanup=True,
                disk_file_prefix="",
                disk_dtype=None,
                disk_safety_factor=0.95,
                # Async transfer
                use_async=True,
                async_depth=4,
            )
        elif not isinstance(self.COL_CONFIG, MgrConfig):
            raise TypeError(f"COL_CONFIG must be a dict or MgrConfig, got {type(self.COL_CONFIG)}")

        if isinstance(self.ROW_CONFIG, dict):
            self.ROW_CONFIG = MgrConfig(**self.ROW_CONFIG)
        elif self.ROW_CONFIG is None:
            self.ROW_CONFIG = MgrConfig(
                # General
                device=None,
                use_amp=True,
                use_fa3=True,
                verbose=False,
                # Batching
                min_batch_size=1,
                safety_factor=0.8,
                unified_memory_safety_factor=0.5,
                # Offloading
                offload=False,
                auto_offload_threshold=0.5,
                # CPU offloading
                cpu_safety_factor=0.85,
                max_pinned_memory_mb=32768.0,  # 32 GB
                # Disk offloading
                disk_offload_dir=None,
                disk_min_free_mb=1024.0,  # 1 GB
                disk_flush_mb=8192.0,  # 8 GB
                disk_cleanup=True,
                disk_file_prefix="",
                disk_dtype=None,
                disk_safety_factor=0.95,
                # Async transfer
                use_async=True,
                async_depth=4,
            )
        elif not isinstance(self.ROW_CONFIG, MgrConfig):
            raise TypeError(f"ROW_CONFIG must be a dict or MgrConfig, got {type(self.ROW_CONFIG)}")

        if isinstance(self.ICL_CONFIG, dict):
            self.ICL_CONFIG = MgrConfig(**self.ICL_CONFIG)
        elif self.ICL_CONFIG is None:
            self.ICL_CONFIG = MgrConfig(
                # General
                device=None,
                use_amp=True,
                use_fa3=True,
                verbose=False,
                # Batching
                min_batch_size=1,
                safety_factor=0.8,
                unified_memory_safety_factor=0.5,
                # Offloading
                offload=False,
                auto_offload_threshold=0.5,
                # CPU offloading
                cpu_safety_factor=0.85,
                max_pinned_memory_mb=32768.0,  # 32 GB
                # Disk offloading
                disk_offload_dir=None,
                disk_min_free_mb=1024.0,  # 1 GB
                disk_flush_mb=8192.0,  # 8 GB
                disk_cleanup=True,
                disk_file_prefix="",
                disk_dtype=None,
                disk_safety_factor=0.95,
                # Async transfer
                use_async=True,
                async_depth=4,
            )
        elif not isinstance(self.ICL_CONFIG, MgrConfig):
            raise TypeError(f"ICL_CONFIG must be a dict or MgrConfig, got {type(self.ICL_CONFIG)}")

    def update_from_dict(self, config_dict: Dict[str, Dict]):
        """Update configurations from a dictionary.

        Parameters
        ----------
        config_dict : Dict[str, Dict]
            Dictionary containing configuration updates for ``COL_CONFIG``,
            ``ROW_CONFIG``, and/or ``ICL_CONFIG``.

        Raises
        ------
        KeyError
            If dictionary contains keys other than the allowed configuration
            names.
        """
        allowed_keys = {"COL_CONFIG", "ROW_CONFIG", "ICL_CONFIG", "FAST_CONFIG", "TIED_ROWS"}
        for key in config_dict:
            if key not in allowed_keys:
                raise KeyError(f"Invalid config key: {key}. Allowed keys: {allowed_keys}")

            if key == "FAST_CONFIG":
                self.FAST_CONFIG = FastConfig.coerce(config_dict[key])
                continue
            if key == "TIED_ROWS":
                self.TIED_ROWS = TiedRowConfig.coerce(config_dict[key])
                continue

            getattr(self, key).update(config_dict[key])
        self._check_extensions()

    def _check_extensions(self) -> None:
        if self.TIED_ROWS.enabled and self.FAST_CONFIG.cuda_graphs:
            raise ValueError(
                "TIED_ROWS (approximate) is not supported together with FAST_CONFIG.cuda_graphs; "
                "use a serial or eager-overlap preset."
            )

    def stage_config(self, name: str, single_batch: bool = False) -> MgrConfig:
        """Return a stage ``MgrConfig`` with the fork options applied.

        With every ``FastConfig`` option off this returns the stored config object
        itself, so the upstream path receives exactly the upstream arguments.
        """
        config = getattr(self, name)
        fast = self.FAST_CONFIG
        extra = {}
        if fast.retain_allocator_cache:
            extra["retain_allocator_cache"] = True
        if fast.strict_offload:
            extra["strict_offload"] = True
        if single_batch:
            extra["single_batch"] = True
        if not extra:
            return config
        merged = MgrConfig(**dict(config.items()))
        merged.update(extra)
        return merged
