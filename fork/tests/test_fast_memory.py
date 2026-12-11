"""tabicl-fast: allocator-cache reuse and strict placement in ``InferenceManager``.

The backend is faked, so these run without a GPU. Adapted from the regression
tests of the project's allocator-reuse patch against TabICL PR 179.
"""

from collections import OrderedDict
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import torch

from tabicl._model.inference import HostFallbackError, InferenceManager, OffloadMode, _OutOfMemoryError

GIB = 1024**3


def manager(monkeypatch, device="cuda", unified=False, safety=0.8, retain=True, **configure):
    mgr = InferenceManager(enc_name="tf_col", out_dim=4)
    mgr.configure(
        device="cpu",
        use_amp=False,
        use_fa3=False,
        unified_memory_safety_factor=safety,
        retain_allocator_cache=retain,
        **configure,
    )
    mgr.exe_device = torch.device(device)
    mgr._unified_host = unified
    state = dict(reserved=4 * GIB, allocated=2 * GIB, free=6 * GIB, host=6 * GIB, fraction=1.0)

    def set_fraction(value, device):
        state["fraction"] = value

    api = SimpleNamespace(
        synchronize=Mock(),
        empty_cache=Mock(),
        mem_get_info=lambda device: (state["free"], 16 * GIB),
        memory_reserved=lambda device: state["reserved"],
        memory_allocated=lambda device: state["allocated"],
        get_per_process_memory_fraction=lambda device: state["fraction"],
        set_per_process_memory_fraction=Mock(side_effect=set_fraction),
        get_device_properties=lambda device: SimpleNamespace(total_memory=16 * GIB),
    )
    monkeypatch.setattr(mgr, "_get_device_backend_api", lambda: api)
    monkeypatch.setattr(mgr, "get_available_cpu_memory", lambda: state["host"] / 1024**2)
    return mgr, api, state


def test_default_still_flushes_and_reports_driver_free_memory(monkeypatch):
    """With the option off the upstream behaviour is unchanged."""
    mgr, api, _ = manager(monkeypatch, retain=False)
    assert mgr.get_available_gpu_memory() == pytest.approx(6 * 1024)
    api.synchronize.assert_called()
    api.empty_cache.assert_called_once()


def test_default_cap_keeps_upstream_formula(monkeypatch):
    mgr, _, state = manager(monkeypatch, unified=True, safety=0.75, retain=False)
    state.update(reserved=1 * GIB, host=8 * GIB)
    with mgr._cap_allocator_to_host_memory():
        assert state["fraction"] == pytest.approx((1 + 8 * 0.75) / 16)
    assert state["fraction"] == 1.0


@pytest.mark.parametrize("device", ["cuda", "xpu"])
def test_query_counts_reusable_pool_once_and_stays_fresh(monkeypatch, device):
    mgr, api, state = manager(monkeypatch, device=device)
    assert mgr.get_available_gpu_memory() == pytest.approx(8 * 1024)
    state["free"] = 3 * GIB
    assert mgr.get_available_gpu_memory() == pytest.approx(5 * 1024)
    api.synchronize.assert_called()
    api.empty_cache.assert_not_called()


@pytest.mark.parametrize("unified", [True, None])
def test_host_budget_includes_only_unused_pool(monkeypatch, unified):
    mgr, api, state = manager(monkeypatch, unified=unified, safety=0.5)
    # (6 GiB host + 2 GiB reusable) * .5, not all 4 GiB reserved.
    assert mgr.get_available_gpu_memory() == pytest.approx(4 * 1024)
    state["host"] = 0
    assert mgr.get_available_gpu_memory() == pytest.approx(1024)
    api.empty_cache.assert_not_called()


def test_existing_process_cap_limits_planned_headroom(monkeypatch):
    mgr, _, state = manager(monkeypatch)
    state["fraction"] = 0.25  # 4 GiB total cap minus 2 GiB live.
    assert mgr.get_available_gpu_memory() == pytest.approx(2 * 1024)
    state["fraction"] = 0.0625  # Already below live allocations.
    assert mgr.get_available_gpu_memory() == 0


def test_no_negative_reuse_credit(monkeypatch):
    mgr, _, state = manager(monkeypatch)
    state["reserved"] = GIB
    assert mgr.get_available_gpu_memory() == pytest.approx(6 * 1024)


def test_missing_allocator_counters_keeps_driver_estimate(monkeypatch):
    mgr, api, _ = manager(monkeypatch)
    del api.memory_allocated
    assert mgr.get_available_gpu_memory() == pytest.approx(6 * 1024)
    api.empty_cache.assert_not_called()


def test_unreadable_allocator_counters_do_not_invent_reuse_credit(monkeypatch):
    mgr, api, _ = manager(monkeypatch)
    api.memory_allocated = Mock(side_effect=RuntimeError("unavailable"))
    assert mgr.get_available_gpu_memory() == pytest.approx(6 * 1024)
    api.empty_cache.assert_not_called()


def test_missing_cap_getter_keeps_reuse_credit(monkeypatch):
    mgr, api, _ = manager(monkeypatch)
    del api.get_per_process_memory_fraction
    assert mgr.get_available_gpu_memory() == pytest.approx(8 * 1024)


def test_unreadable_cap_does_not_guess_more_headroom(monkeypatch):
    mgr, api, _ = manager(monkeypatch)
    api.get_per_process_memory_fraction = Mock(side_effect=RuntimeError("unavailable"))
    assert mgr.get_available_gpu_memory() == 0
    api.empty_cache.assert_not_called()


@pytest.mark.parametrize("device", ["cuda", "xpu"])
def test_reserving_memory_cannot_ratchet_total_cap(monkeypatch, device):
    mgr, api, state = manager(monkeypatch, device=device, unified=True)
    for reserved in (4, 5, 6):
        state["reserved"] = reserved * GIB
        state["host"] = (10 - reserved) * GIB
        with mgr._cap_allocator_to_host_memory():
            assert state["fraction"] == pytest.approx(8 / 16)
            # The planner also respects the installed cap: 8 GiB - 2 GiB live.
            assert mgr.get_available_gpu_memory() <= 6 * 1024
        assert state["fraction"] == 1.0
    api.empty_cache.assert_not_called()


def test_cap_preserves_existing_pool_but_not_at_expense_of_user_limit(monkeypatch):
    mgr, _, state = manager(monkeypatch, unified=True)
    state.update(reserved=9 * GIB, allocated=8 * GIB, host=GIB)
    with mgr._cap_allocator_to_host_memory():
        assert state["fraction"] == pytest.approx(9 / 16)
    state["fraction"] = 0.5
    with mgr._cap_allocator_to_host_memory():
        assert state["fraction"] == 0.5
        assert mgr.get_available_gpu_memory() == 0
    assert state["fraction"] == 0.5


def test_mps_never_treats_framework_allocation_as_reusable_pool(monkeypatch):
    mgr, api, state = manager(monkeypatch, device="mps", unified=True, safety=0.5)
    api.mem_get_info = None
    api.recommended_max_memory = lambda: 8 * GIB
    api.current_allocated_memory = lambda: 2 * GIB
    api.driver_allocated_memory = lambda: 7 * GIB
    state["host"] = 16 * GIB
    assert mgr.get_available_gpu_memory() == pytest.approx(6 * 1024)
    state["host"] = 2 * GIB
    assert mgr.get_available_gpu_memory() == pytest.approx(1024)
    with mgr._cap_allocator_to_host_memory():
        pass
    api.set_per_process_memory_fraction.assert_not_called()
    api.empty_cache.assert_not_called()


def test_oom_classification(monkeypatch):
    mgr, _, _ = manager(monkeypatch, device="cuda")
    assert mgr._is_oom_error(_OutOfMemoryError("CUDA out of memory"))
    assert not mgr._is_oom_error(RuntimeError("MPS backend out of memory (injected)"))
    mps, _, _ = manager(monkeypatch, device="mps")
    assert mps._is_oom_error(RuntimeError("MPS backend out of memory (injected)"))
    assert not mps._is_oom_error(RuntimeError("input shape mismatch"))
    upstream, _, _ = manager(monkeypatch, device="mps", retain=False)
    assert not upstream._is_oom_error(RuntimeError("MPS backend out of memory (injected)"))


@pytest.mark.parametrize("initial_batch", [4, 2])
def test_oom_retries_still_clear_and_reduce_batches(monkeypatch, initial_batch):
    """Out-of-memory recovery clears the cache and halves the batch, as upstream does."""
    mgr, api, _ = manager(monkeypatch, device="cuda", offload="gpu")
    mgr.exe_device = torch.device("cpu")  # run the forward on CPU ...
    monkeypatch.setattr(mgr, "_call", InferenceManager._call.__get__(mgr))
    real_call = mgr._call

    def as_accelerator(*args, **kwargs):  # ... but take the accelerator batching path
        mgr.exe_device = torch.device("cuda")
        return real_call(*args, **kwargs)

    monkeypatch.setattr(mgr, "_is_tensor_on_exe_device", lambda tensor: True)
    monkeypatch.setattr(mgr, "_to_exe_device", lambda tensor: tensor)
    monkeypatch.setattr(mgr, "_run_forward", lambda fn, inputs: fn(**inputs))
    monkeypatch.setattr(mgr, "estimate_safe_batch_size", lambda *a, **k: (1024.0, initial_batch))
    monkeypatch.setattr(
        mgr, "_allocate_output_buffer", lambda mode, shape, dtype: (torch.empty(shape, dtype=dtype), {})
    )
    clear = Mock()
    monkeypatch.setattr(mgr, "_empty_backend_cache", clear)
    sizes = []

    def forward(x):
        sizes.append(x.shape[0])
        if x.shape[0] > 1:
            raise _OutOfMemoryError("CUDA out of memory (injected)")
        return x * 2

    x = torch.randn(4, 8, 4)
    out = as_accelerator(forward, OrderedDict(x=x), True, 1)
    assert sizes == ([4, 2] if initial_batch == 4 else [2]) + [1] * 4
    assert clear.call_count == (2 if initial_batch == 4 else 1)
    assert torch.equal(out, x * 2)


def test_unrelated_runtime_errors_escape_without_retry(monkeypatch):
    mgr, _, _ = manager(monkeypatch, device="cuda", offload="gpu")
    monkeypatch.setattr(mgr, "_is_tensor_on_exe_device", lambda tensor: True)
    monkeypatch.setattr(mgr, "_run_forward", lambda fn, inputs: fn(**inputs))
    monkeypatch.setattr(mgr, "_prepare_inputs", lambda inputs: dict(inputs))
    monkeypatch.setattr(mgr, "estimate_safe_batch_size", lambda *a, **k: (1024.0, 4))
    clear = Mock()
    monkeypatch.setattr(mgr, "_empty_backend_cache", clear)
    error = RuntimeError("input shape mismatch")
    forward = Mock(side_effect=error)
    with pytest.raises(RuntimeError) as caught:
        mgr._call(forward, OrderedDict(x=torch.zeros(4, 8, 4)), True, 1)
    assert caught.value is error
    forward.assert_called_once()
    clear.assert_not_called()


# ---------------------------------------------------------------------------
# Strict placement
# ---------------------------------------------------------------------------
def test_gpu_request_falls_back_to_host_by_default(monkeypatch):
    mgr, _, _ = manager(monkeypatch, offload="gpu")
    mode, reason = mgr._resolve_offload_mode(output_mb=4096, gpu_free_mb=1024, cpu_free_mb=65536, disk_free_mb=0)
    assert mode == OffloadMode.CPU and reason.key == "user_gpu_fails"


def test_strict_offload_rejects_host_fallback(monkeypatch):
    mgr, _, _ = manager(monkeypatch, offload="gpu", strict_offload=True)
    with pytest.raises(HostFallbackError, match="query_tile_size"):
        mgr._resolve_offload_mode(output_mb=4096, gpu_free_mb=1024, cpu_free_mb=65536, disk_free_mb=0)
    mode, _ = mgr._resolve_offload_mode(output_mb=512, gpu_free_mb=1024, cpu_free_mb=65536, disk_free_mb=0)
    assert mode == OffloadMode.GPU


def test_strict_offload_leaves_auto_mode_alone(monkeypatch):
    mgr, _, _ = manager(monkeypatch, offload="auto", strict_offload=True)
    mode, _ = mgr._resolve_offload_mode(output_mb=4096, gpu_free_mb=1024, cpu_free_mb=65536, disk_free_mb=0)
    assert mode == OffloadMode.CPU


def fail_gpu_allocations(monkeypatch):
    """Make every allocation on the (fake) CUDA device raise as an exhausted GPU would."""
    real_empty = torch.empty

    def empty(*args, device=None, **kwargs):
        if device is not None and torch.device(device).type == "cuda":
            raise _OutOfMemoryError("CUDA out of memory (injected)")
        return real_empty(*args, device=device, **kwargs)

    monkeypatch.setattr(torch, "empty", empty)


def test_failed_gpu_allocation_reports_the_host_placement(monkeypatch):
    mgr, _, _ = manager(monkeypatch, offload="gpu", max_pinned_memory_mb=0.0)
    fail_gpu_allocations(monkeypatch)
    out, info = mgr._allocate_output_buffer(OffloadMode.GPU, (2, 3), torch.float32)
    assert out.device.type == "cpu"
    assert info["mode"] == "CPU" and info["fallback_from"] == "GPU"


def test_strict_offload_rejects_failed_gpu_allocation(monkeypatch):
    mgr, _, _ = manager(monkeypatch, offload="gpu", strict_offload=True)
    fail_gpu_allocations(monkeypatch)
    with pytest.raises(HostFallbackError):
        mgr._allocate_output_buffer(OffloadMode.GPU, (2, 3), torch.float32)


def test_single_batch_skips_memory_queries(monkeypatch):
    mgr, api, _ = manager(monkeypatch, single_batch=True)
    monkeypatch.setattr(mgr, "_is_tensor_on_exe_device", lambda tensor: True)
    monkeypatch.setattr(mgr, "_run_forward", lambda fn, inputs: fn(**inputs))
    monkeypatch.setattr(mgr, "_prepare_inputs", lambda inputs: dict(inputs))
    estimate = Mock()
    monkeypatch.setattr(mgr, "estimate_safe_batch_size", estimate)
    x = torch.randn(4, 8, 4)
    assert torch.equal(mgr._call(lambda x: x + 1, OrderedDict(x=x), True, 1), x + 1)
    estimate.assert_not_called()
    api.synchronize.assert_not_called()
