"""Exact stage tiling and producer-consumer scheduling for cached prediction.

Fork extension (tabicl-fast). Nothing here changes the model: the weights, the
attention operations and the complete support context are those of upstream
TabICL. Only the order in which independent work reaches the device changes.

Cached prediction runs ``column embedding -> row interaction -> ICL``. Once the
support cache is complete, a query row's column embedding depends only on that
row and the fixed cache, and row interaction is independent across rows. The
functions below therefore process query rows in tiles through the first two
stages, keep only the compact row representations, and leave ICL untouched.

Three execution modes, selected by :class:`FastConfig`:

* serial tiles (any device), memory-managed or as one forward per tile;
* eager two-stream overlap (CUDA): ``column(tile i+1)`` is submitted on a
  producer stream while ``row(tile i)`` runs on a consumer stream;
* captured tiles (CUDA): the column and row stage of one tile shape are captured
  as CUDA graphs and replayed, serially or overlapped.

The CUDA scheduling is adapted from the audited research implementation in
``autoresearch/streamattention_20261123/implementation`` of the project
repository. Serial stage tiling itself is prior art (TabICL issue 178,
TabPFN-3); the two-stream overlap is the part evaluated by that study.

Only one host thread may run prediction on a model at a time.
"""

from __future__ import annotations

import warnings
import weakref
from collections import OrderedDict
from contextlib import contextmanager
from typing import List, Optional, Tuple

import torch
from torch import Tensor

from . import ssmax
from .inference import MemoryEstimator, _OutOfMemoryError
from .inference_config import FastConfig, InferenceConfig, MgrConfig
from .kv_cache import TabICLCache
from .layers import InducedSelfAttentionBlock, SkippableLinear
from .tied_rows import tied_rows

_MISSING = object()
_LOGN_STORE: dict = {}
# Per-model scheduling state (streams, captured plans, layer lists). Kept outside
# the module so that models stay picklable and copyable.
_STATE: "weakref.WeakKeyDictionary" = weakref.WeakKeyDictionary()


def _state(model) -> dict:
    state = _STATE.get(model)
    if state is None:
        state = _STATE[model] = {}
    return state


class StagePlacementError(RuntimeError):
    """A stage output left the CUDA device inside a CUDA-only execution mode."""


class _CudaBackend:
    """The CUDA primitives the schedulers use.

    A thin indirection so that the scheduling control flow (slots, padding,
    assembly, plan reuse) can be exercised without a GPU by substituting a
    synchronous stand-in in tests. Production code always uses this class.
    """

    Stream = staticmethod(lambda device: torch.cuda.Stream(device=device))
    Event = staticmethod(lambda: torch.cuda.Event())
    stream = staticmethod(lambda s: torch.cuda.stream(s))
    current_stream = staticmethod(lambda device: torch.cuda.current_stream(device))
    synchronize = staticmethod(lambda device: torch.cuda.synchronize(device))
    empty_cache = staticmethod(lambda: torch.cuda.empty_cache())

    @staticmethod
    def is_cuda(device: torch.device) -> bool:
        return device.type == "cuda"

    @staticmethod
    def record_stream(tensor: Tensor, stream) -> None:
        tensor.record_stream(stream)

    @staticmethod
    def free_memory_mb(device: torch.device, model) -> float:
        """Memory a new allocation could use on ``device``: free plus reusable pool."""
        if device.type == "cuda":
            free, total = torch.cuda.mem_get_info(device)
            allocated = torch.cuda.memory_allocated(device)
            available = free + max(0, torch.cuda.memory_reserved(device) - allocated)
            # A per-process memory fraction (a smaller emulated GPU) bounds it as well.
            allowed = torch.cuda.get_per_process_memory_fraction(device) * total
            return max(0, min(available, allowed - allocated)) / 1024**2
        if device.type == "mps":
            return max(0, torch.mps.recommended_max_memory() - torch.mps.driver_allocated_memory()) / 1024**2
        # Host memory, container limits included (upstream's cgroup-aware reading).
        return model.row_interactor.inference_mgr.get_available_cpu_memory()

    @staticmethod
    def capture(stream, fn):
        """Capture ``fn`` as a CUDA graph on ``stream``; return ``(graph, output)``."""
        graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(graph, stream=stream):
            output = fn()
        return graph, output


_backend = _CudaBackend()


# ---------------------------------------------------------------------------
# Runtime toggles
# ---------------------------------------------------------------------------
@contextmanager
def fast_runtime(model: torch.nn.Module, fast: Optional[FastConfig]):
    """Apply the evaluation toggles of ``fast`` to ``model`` for one call.

    Sets ``branchless_eval`` on this model's skip-value layers and activates the
    ``log(n)`` scalar cache; both are restored on exit, including on exceptions.
    With both options off this does nothing.
    """
    if fast is None or not (fast.branchless_eval or fast.cache_logn):
        yield
        return

    saved = []
    previous_logn = ssmax._LOGN_CACHE
    try:
        if fast.branchless_eval:
            state = _state(model)
            modules = state.get("branchless_modules")
            if modules is None:
                modules = state["branchless_modules"] = [
                    m for m in model.modules() if isinstance(m, (SkippableLinear, InducedSelfAttentionBlock))
                ]
            for module in modules:
                saved.append((module, module.__dict__.get("branchless_eval", _MISSING)))
                module.__dict__["branchless_eval"] = True
        if fast.cache_logn:
            ssmax._LOGN_CACHE = _LOGN_STORE
        yield
    finally:
        ssmax._LOGN_CACHE = previous_logn
        for module, previous in saved:
            if previous is _MISSING:
                module.__dict__.pop("branchless_eval", None)
            else:
                module.__dict__["branchless_eval"] = previous


# ---------------------------------------------------------------------------
# Stage calls
# ---------------------------------------------------------------------------
def _columns(model, tile: Tensor, cache: TabICLCache, config: MgrConfig, require_cuda: bool = False) -> Tensor:
    columns = model.col_embedder.forward_with_cache(
        tile,
        col_cache=cache.col_cache,
        y_train=None,
        use_cache=True,
        store_cache=False,
        mgr_config=config,
    )
    if require_cuda and not _backend.is_cuda(columns.device):
        raise StagePlacementError("Column stage output left the CUDA device.")
    return columns


def _rows(model, columns: Tensor, config: MgrConfig, require_cuda: bool = False, maps=None) -> Tensor:
    if maps is None:
        rows = model.row_interactor(columns, mgr_config=config)
    else:
        # Opt-in approximate row stage (``TiedRowConfig``); not part of any exact preset.
        rows = tied_rows(model.row_interactor, columns, maps, config)
    if require_cuda and not _backend.is_cuda(rows.device):
        raise StagePlacementError("Row stage output left the CUDA device.")
    return rows


def _tile_bounds(n_rows: int, tile: int) -> List[Tuple[int, int]]:
    return [(start, min(start + tile, n_rows)) for start in range(0, n_rows, tile)]


# ---------------------------------------------------------------------------
# Tile size
# ---------------------------------------------------------------------------
_AUTO_TILES = tuple(2**k for k in range(5, 21))  # 32 ... 1,048,576 rows


def estimate_tile_mb(model, batch: int, features: int, tile: int) -> float:
    """Estimated peak memory in MB of one tile's column and row stage.

    Uses upstream's profiled ``MemoryEstimator`` (float32, no mixed precision, so
    an over-estimate under AMP) for the two stages and adds the tile's cell
    tensor ``(batch, tile, features + C, E)``, which is alive across both.
    """
    row = model.row_interactor
    length = features + row.num_cls
    cell = batch * tile * length * row.embed_dim * 4 / 1024**2
    column = MemoryEstimator.estimate_peak_mem(batch * length, tile, "tf_col", include_inputs=False)
    rows = MemoryEstimator.estimate_peak_mem(batch * tile, length, "tf_row", include_inputs=False)
    return cell + max(column, rows)


def resolve_tile_size(model, X_test: Tensor, cache: TabICLCache, config: InferenceConfig) -> int:
    """The tile length used for ``X_test``: the configured one, or the ``"auto"`` choice.

    ``"auto"`` takes the largest power-of-two tile whose estimate fits in
    ``auto_tile_fraction`` of the free device memory, at least 32 rows. The choice
    is remembered per (cache, batch, features, device), so later calls reuse it
    and captured graph plans stay valid while free memory fluctuates.
    """
    fast = config.FAST_CONFIG
    n_rows = X_test.shape[1]
    if fast.query_tile_size != "auto":
        return min(fast.query_tile_size, n_rows)
    key = (_cache_key(cache), X_test.shape[0], X_test.shape[2], str(X_test.device), fast.auto_tile_fraction)
    tiles = _state(model).setdefault("auto_tiles", {})
    tile = tiles.get(key)
    if tile is None:
        budget = _backend.free_memory_mb(X_test.device, model) * fast.auto_tile_fraction
        tile = _AUTO_TILES[0]
        for candidate in _AUTO_TILES:
            if estimate_tile_mb(model, X_test.shape[0], X_test.shape[2], candidate) > budget:
                break
            tile = candidate
        tiles[key] = tile
        _state(model)["last_auto_tile"] = dict(tile=tile, budget_mb=budget)
    return min(tile, n_rows)


# ---------------------------------------------------------------------------
# Serial tiles (any device)
# ---------------------------------------------------------------------------
def _serial_rows(
    model, X_test: Tensor, cache: TabICLCache, config: InferenceConfig, tile: int, single_batch: bool, maps=None
) -> Tensor:
    """Column then row stage per tile on the caller's stream; compact rows are kept.

    Row representations are written into one preallocated output, so at most one
    tile's cell tensor and one tile's rows exist besides it.

    With ``reuse_tile_plan`` (memory-managed tiles), the managers plan the first
    tile; if both stages ran it as a single batch on the device, the following
    full tiles run without device-memory queries. An out-of-memory error returns
    to per-tile planning for the rest of the call.
    """
    fast = config.FAST_CONFIG
    col_config = config.stage_config("COL_CONFIG", single_batch=single_batch)
    row_config = config.stage_config("ROW_CONFIG", single_batch=single_batch)
    reuse = fast.reuse_tile_plan and not single_batch
    planned = False
    if reuse:
        fixed_col = config.stage_config("COL_CONFIG", single_batch=True)
        fixed_row = config.stage_config("ROW_CONFIG", single_batch=True)
    state = _state(model)
    bounds = _tile_bounds(X_test.shape[1], tile)
    output = None
    for index, (start, stop) in enumerate(bounds):
        rows = None
        if planned:
            try:
                rows = _rows(model, _columns(model, X_test[:, start:stop], cache, fixed_col), fixed_row, maps=maps)
                state["reused_tiles"] = state.get("reused_tiles", 0) + 1
            except RuntimeError as error:
                if not _is_oom(error):
                    raise
                planned = reuse = False  # plan again for this and all later tiles
        if rows is None:
            columns = _columns(model, X_test[:, start:stop], cache, col_config)
            rows = _rows(model, columns, row_config, maps=maps)
            del columns
            if reuse and index == 0:
                planned = (
                    model.col_embedder.inference_mgr.last_single_batch
                    and model.row_interactor.inference_mgr.last_single_batch
                )
        if len(bounds) == 1:
            return rows
        if output is None:
            output = rows.new_empty((rows.shape[0], X_test.shape[1], *rows.shape[2:]))
        output[:, start:stop].copy_(rows)
        del rows
    return output


# ---------------------------------------------------------------------------
# Eager two-stream overlap (CUDA)
# ---------------------------------------------------------------------------
def _stream_pair(model, device: torch.device) -> tuple:
    """One persistent (producer, consumer) stream pair per model and device.

    New streams per call would change stream-local allocator reuse between calls.
    """
    pairs = _state(model).setdefault("streams", {})
    key = str(device)
    if key not in pairs:
        pairs[key] = (_backend.Stream(device), _backend.Stream(device))
    return pairs[key]


def _overlap_rows(model, X_test: Tensor, cache: TabICLCache, config: InferenceConfig, tile: int, maps=None) -> Tensor:
    """``column(tile i+1)`` on a producer stream while ``row(tile i)`` runs on a consumer stream.

    At most ``overlap_depth`` column outputs are in flight; the host waits at that
    bound so intermediates cannot queue without limit.
    """
    fast = config.FAST_CONFIG
    col_config = config.stage_config("COL_CONFIG", single_batch=True)
    row_config = config.stage_config("ROW_CONFIG", single_batch=True)
    bounds = _tile_bounds(X_test.shape[1], tile)
    depth = fast.overlap_depth

    caller = _backend.current_stream(X_test.device)
    # Lazy scalar and positional state is created on the caller's stream first.
    start, stop = bounds[0]
    first = _rows(model, _columns(model, X_test[:, start:stop], cache, col_config, True), row_config, True, maps)
    if len(bounds) == 1:
        return first
    # One preallocated output; tiles are copied into it on the consumer stream.
    output = first.new_empty((first.shape[0], X_test.shape[1], *first.shape[2:]))
    output[:, start:stop].copy_(first)
    del first

    producer, consumer = _stream_pair(model, X_test.device)
    producer.wait_stream(caller)
    consumer.wait_stream(caller)
    _backend.record_stream(X_test, producer)
    _backend.record_stream(output, consumer)
    completions = []
    try:
        for index, (start, stop) in enumerate(bounds[1:]):
            if index >= depth:
                completions[index - depth].synchronize()
            ready = _backend.Event()
            done = _backend.Event()
            with _backend.stream(producer):
                columns = _columns(model, X_test[:, start:stop], cache, col_config, True)
                ready.record(producer)
            with _backend.stream(consumer):
                consumer.wait_event(ready)
                _backend.record_stream(columns, consumer)
                row = _rows(model, columns, row_config, True, maps)
                output[:, start:stop].copy_(row)
                done.record(consumer)
            del columns, row
            completions.append(done)
        caller.wait_stream(consumer)
        return output
    except BaseException:
        # Let outstanding work finish before the caller can release model or cache.
        try:
            producer.synchronize()
        finally:
            consumer.synchronize()
        raise


# ---------------------------------------------------------------------------
# Captured tiles (CUDA graphs)
# ---------------------------------------------------------------------------
class _CapturedTile:
    """Static input, column output and row output of one tile slot with their graphs."""

    __slots__ = ("input", "columns", "rows", "column_graph", "row_graph")


class GraphPlan:
    """Captured column and row stage for one (cache, query batch, tile length).

    Two slots are captured so that the producer may fill slot ``i+1`` while the
    consumer still reads slot ``i``. Columns are captured on the producer stream
    and rows on the consumer stream, each capture with its own private pool.
    A final partial tile is padded with copies of its last row to the captured
    length; rows are independent, and the padded rows are discarded.

    The plan reads model parameters and cache tensors by address. It keeps the
    cache tensors alive; parameters must stay on the same device.
    """

    @torch.no_grad()
    def __init__(self, model, sample: Tensor, cache: TabICLCache, config: InferenceConfig, tile: int):
        assert _backend.is_cuda(sample.device) and sample.ndim == 3 and tile > 0 and sample.shape[1] > 0
        if model.training:
            raise RuntimeError("cuda_graphs requires the model in eval mode.")
        self._model = weakref.ref(model)  # the plan is stored per model; avoid a cycle
        self.cache = cache  # keeps the captured cache tensors alive
        self.tile = tile
        self.batch, self.features = sample.shape[0], sample.shape[2]
        self.dtype, self.device = sample.dtype, sample.device
        self.col_config = config.stage_config("COL_CONFIG", single_batch=True)
        self.row_config = config.stage_config("ROW_CONFIG", single_batch=True)
        self.producer = _backend.Stream(self.device)
        self.consumer = _backend.Stream(self.device)
        self.slots: List[Optional[_CapturedTile]] = [None, None]
        self.last_done = None
        self.row_shape = None
        self.row_dtype = None
        _backend.synchronize(self.device)
        self._capture(0, sample)

    def _padded(self, sample: Tensor) -> Tensor:
        """First ``tile`` rows of ``sample``, repeating its last row if it is shorter."""
        length = min(self.tile, sample.shape[1])
        if length == self.tile:
            return sample[:, : self.tile]
        pad = sample[:, length - 1 : length].expand(-1, self.tile - length, -1)
        return torch.cat([sample[:, :length], pad], dim=1)

    @torch.no_grad()
    def _capture(self, slot: int, sample: Tensor) -> None:
        model, cache = self._model(), self.cache
        captured = _CapturedTile()
        captured.input = torch.empty((self.batch, self.tile, self.features), dtype=self.dtype, device=self.device)
        padded = self._padded(sample)
        _backend.synchronize(self.device)
        with _backend.stream(self.producer):
            captured.input.copy_(padded)
            # Warm the exact shape and the producer's library workspaces.
            for _ in range(2):
                warm = _columns(model, captured.input, cache, self.col_config, True)
        self.producer.synchronize()
        del warm
        captured.column_graph, captured.columns = _backend.capture(
            self.producer, lambda: _columns(model, captured.input, cache, self.col_config, True)
        )
        with _backend.stream(self.producer):
            captured.column_graph.replay()
        self.producer.synchronize()
        with _backend.stream(self.consumer):
            for _ in range(2):
                warm = _rows(model, captured.columns, self.row_config, True)
        self.consumer.synchronize()
        del warm
        captured.row_graph, captured.rows = _backend.capture(
            self.consumer, lambda: _rows(model, captured.columns, self.row_config, True)
        )
        with _backend.stream(self.consumer):
            captured.row_graph.replay()
        self.consumer.synchronize()
        self.slots[slot] = captured
        state = _state(model)
        state["captures"] = state.get("captures", 0) + 2
        if self.row_shape is None:
            self.row_shape = tuple(captured.rows.shape[2:])
            self.row_dtype = captured.rows.dtype

    @torch.no_grad()
    def predict_rows(self, queries: Tensor, overlap: bool) -> Tensor:
        """Return compact row representations for ``queries`` in query order.

        ``overlap=False`` replays both stages of every tile on the caller's
        stream. ``overlap=True`` lets the producer write slot ``i`` once the row
        copy that last used that slot has completed. No timed path waits on the host.
        """
        assert queries.ndim == 3 and queries.shape[0] == self.batch and queries.shape[2] == self.features
        assert queries.dtype == self.dtype and queries.device == self.device
        n_rows = queries.shape[1]
        bounds = _tile_bounds(n_rows, self.tile)
        if len(bounds) > 1 and self.slots[1] is None:
            self._capture(1, queries)
        caller = _backend.current_stream(self.device)
        if self.last_done is not None:
            caller.wait_event(self.last_done)
        output = torch.empty((self.batch, n_rows, *self.row_shape), dtype=self.row_dtype, device=self.device)
        completions = []
        if overlap:
            self.producer.wait_stream(caller)
            self.consumer.wait_stream(caller)
            _backend.record_stream(queries, self.producer)
            _backend.record_stream(output, self.consumer)
        try:
            for index, (start, stop) in enumerate(bounds):
                tile = self.slots[index % 2]
                length = stop - start
                producer = self.producer if overlap else caller
                consumer = self.consumer if overlap else caller
                ready = _backend.Event()
                done = _backend.Event()
                with _backend.stream(producer):
                    if overlap and index >= 2:
                        producer.wait_event(completions[index - 2])
                    tile.input[:, :length].copy_(queries[:, start:stop])
                    if length < self.tile:
                        tile.input[:, length:].copy_(queries[:, stop - 1 : stop])
                    tile.column_graph.replay()
                    ready.record(producer)
                with _backend.stream(consumer):
                    if overlap:
                        consumer.wait_event(ready)
                    tile.row_graph.replay()
                    output[:, start:stop].copy_(tile.rows[:, :length])
                    done.record(consumer)
                completions.append(done)
            if overlap:
                caller.wait_stream(self.consumer)
            self.last_done = _backend.Event()
            self.last_done.record(caller)
        except BaseException:
            try:
                self.producer.synchronize()
            finally:
                try:
                    self.consumer.synchronize()
                finally:
                    if not overlap:
                        caller.synchronize()
            raise
        return output


def _cache_key(cache: TabICLCache) -> tuple:
    """Addresses and shapes of the column-cache tensors a captured graph reads."""
    key = []
    for index in sorted(cache.col_cache.kv):
        entry = cache.col_cache.kv[index]
        for tensor in (entry.key, entry.value):
            key.append((index, tensor.data_ptr(), tuple(tensor.shape), str(tensor.dtype)))
    return tuple(key)


def _graph_plan(model, X_test: Tensor, cache: TabICLCache, config: InferenceConfig, tile: int) -> GraphPlan:
    fast = config.FAST_CONFIG
    col, row = config.COL_CONFIG, config.ROW_CONFIG
    key = (
        _cache_key(cache),
        X_test.shape[0],
        X_test.shape[2],
        str(X_test.dtype),
        str(X_test.device),
        tile,
        bool(col.get("use_amp", True)),
        bool(row.get("use_amp", True)),
        bool(col.get("use_fa3", True)),
        bool(row.get("use_fa3", True)),
    )
    plans = _state(model).setdefault("plans", OrderedDict())
    plan = plans.get(key)
    if plan is None:
        while len(plans) >= fast.max_graph_plans:
            plans.popitem(last=False)
        plan = plans[key] = GraphPlan(model, X_test, cache, config, tile)
    else:
        plans.move_to_end(key)
    return plan


def stage_stats(model) -> dict:
    """Counters for diagnostics: live plans, graph captures so far and fallbacks.

    A capture during a timed prediction means the plan was not reused (for
    example because ``max_graph_plans`` is too small for the workload).
    """
    state = _STATE.get(model) or {}
    return dict(
        plans=len(state.get("plans", ())),
        captures=state.get("captures", 0),
        oom_fallbacks=state.get("oom_fallbacks", 0),
        reused_tiles=state.get("reused_tiles", 0),
        last_tile=state.get("last_tile"),
        last_auto_tile=state.get("last_auto_tile"),
    )


def clear_stage_plans(model) -> None:
    """Drop captured graphs and persistent streams held on ``model``.

    Call this after moving the model to another device, and to release the
    private memory pools of captured graphs.
    """
    state = _STATE.get(model)
    if state is not None:
        for name in ("plans", "streams", "auto_tiles"):
            if name in state:
                state[name].clear()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def _is_oom(error: BaseException) -> bool:
    return isinstance(error, _OutOfMemoryError) or (
        isinstance(error, RuntimeError) and str(error).startswith("MPS backend out of memory")
    )


def execution_mode(fast: FastConfig, device: torch.device) -> str:
    """Name the path :func:`query_rows` takes for ``fast`` on ``device``."""
    if fast.query_tile_size is None:
        return "full"
    if not fast.fixed_plan:
        return "tiled_managed"
    if _backend.is_cuda(device):
        if fast.cuda_graphs:
            return "graph_overlap" if fast.stage_overlap else "graph_serial"
        if fast.stage_overlap:
            return "eager_overlap"
    return "tiled_fixed"


def query_rows(model, X_test: Tensor, cache: TabICLCache, config: InferenceConfig, maps=None) -> Tensor:
    """Compact row representations of the query rows, shape ``(B, test_size, C*E)``.

    Equivalent to ``row_interactor(col_embedder.forward_with_cache(X_test))`` run
    over tiles of ``FastConfig.query_tile_size`` rows. A fixed-plan mode that runs
    out of memory falls back to memory-managed serial tiles with a warning.

    ``maps`` selects the opt-in approximate row stage (tied row attention); it is
    not available with captured graphs.
    """
    fast = config.FAST_CONFIG
    mode = execution_mode(fast, X_test.device)
    tile = resolve_tile_size(model, X_test, cache, config)
    _state(model)["last_tile"] = tile
    if mode == "tiled_managed":
        return _serial_rows(model, X_test, cache, config, tile, single_batch=False, maps=maps)
    try:
        if mode in ("graph_serial", "graph_overlap"):
            if maps is not None:
                raise ValueError("Tied row attention is not supported with cuda_graphs.")
            plan = _graph_plan(model, X_test, cache, config, tile)
            return plan.predict_rows(X_test, overlap=mode == "graph_overlap")
        if mode == "eager_overlap":
            return _overlap_rows(model, X_test, cache, config, tile, maps=maps)
        return _serial_rows(model, X_test, cache, config, tile, single_batch=True, maps=maps)
    except RuntimeError as error:
        if not _is_oom(error):
            raise
        message = str(error).splitlines()[0]
    # Out of memory in a fixed plan: release what we hold and let the managers batch.
    clear_stage_plans(model)
    state = _state(model)
    state["oom_fallbacks"] = state.get("oom_fallbacks", 0) + 1
    if _backend.is_cuda(X_test.device):
        _backend.empty_cache()
    warnings.warn(
        f"tabicl-fast: '{mode}' ran out of memory with a tile of {tile} query rows ({message}); "
        "falling back to memory-managed serial tiles. Use a smaller query_tile_size.",
        RuntimeWarning,
        stacklevel=2,
    )
    return _serial_rows(model, X_test, cache, config, tile, single_batch=False, maps=maps)
