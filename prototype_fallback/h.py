"""Shared harness for CLAUDEAUTO experiments on the frozen TabICLv2 checkpoint.

Mirrors the load/forward conventions of autoresearch/experiments/round2/benchmark.py:
pinned checkpoint (hash-asserted), FP32, eval mode, FA3 disabled, single view.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import torch
try:
    from huggingface_hub import hf_hub_download
except Exception:  # offline: set TABICL_CKPT
    hf_hub_download = None
from tabicl._model.attention import flash_attn3_toggle
from tabicl._model.inference_config import InferenceConfig, MgrConfig
from tabicl._model.tabicl import TabICL

import os
# Dataset root: the research repository (set CS2420_REPO), or ./data with the same sub-paths.
REPO = Path(os.environ.get("CS2420_REPO", Path(__file__).resolve().parent / "data"))
PREPARED = REPO / "autoresearch/results/engineer/round2/prepared"
CKPT_REPO, CKPT_FILE = "jingang/TabICL", "tabicl-classifier-v2-20260212.ckpt"
CKPT_REV = "4dcd344ece2c00be9e831fdd35bed57b5ad83e19"
CKPT_SHA = "bdc7dbd5e4ff21f8f0456fcf90c6b7cdf72dbea960f2d05b19bec19f9b3d4ed0"
TASKS = ["adult", "bank_marketing", "credit_default", "phishing", "satimage", "spambase"]
SEEDS = [101, 202, 303]
TEMPERATURE = 0.9


def checkpoint_path() -> str:
    if os.environ.get("TABICL_CKPT"):
        return os.environ["TABICL_CKPT"]  # local checkpoint file (no Hugging Face access needed)
    path = hf_hub_download(CKPT_REPO, CKPT_FILE, revision=CKPT_REV)
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == CKPT_SHA
    return path


def load_model(device: str = "cpu") -> TabICL:
    torch.manual_seed(0)
    ckpt = torch.load(checkpoint_path(), map_location="cpu", weights_only=True)
    model = TabICL(**ckpt["config"]).eval()
    model.load_state_dict(ckpt["state_dict"])
    return model.to(device)


def load_task(name: str, seed: int = 101) -> dict:
    """Frozen round-2 arrays: x (N+Q,H) f32 support-first, y (N,), target (Q,)."""
    (path,) = PREPARED.glob(f"{name}-n2048-f*-s{seed}.npz")
    z = np.load(path)
    x, y, target = z["x"], z["y"], z["target"]
    return {"name": name, "seed": seed, "x": x, "y": y, "target": target,
            "n": len(y), "q": len(target), "classes": int(max(y.max(), target.max())) + 1}


def inference_config(device: str = "cpu") -> InferenceConfig:
    mgr = lambda: MgrConfig(device=device, use_amp=False, use_fa3=False, offload=False)
    return InferenceConfig(COL_CONFIG=mgr(), ROW_CONFIG=mgr(), ICL_CONFIG=mgr())


def native_logits(model: TabICL, x: np.ndarray, y: np.ndarray, device: str = "cpu") -> torch.Tensor:
    """Single-view native forward; returns raw query logits (Q, max_classes)."""
    xt = torch.from_numpy(x)[None].to(device)
    yt = torch.from_numpy(y)[None].to(device)
    with torch.inference_mode(), flash_attn3_toggle(False):
        return model(xt, yt, inference_config=inference_config(device))[0].float().cpu()


def probs(logits: torch.Tensor, classes: int) -> np.ndarray:
    return (logits[:, :classes] / TEMPERATURE).softmax(-1).numpy()


def metrics(p: np.ndarray, target: np.ndarray, ref: np.ndarray | None = None) -> dict:
    eps = 1e-15
    out = {"accuracy": float((p.argmax(1) == target).mean()),
           "log_loss": float(-np.log(np.clip(p[np.arange(len(target)), target], eps, 1)).mean())}
    if ref is not None:
        r, s = np.clip(ref, eps, 1), np.clip(p, eps, 1)
        out["kl_ref_to_var"] = float((r * (np.log(r) - np.log(s))).sum(1).mean())
        out["agreement"] = float((p.argmax(1) == ref.argmax(1)).mean())
        out["max_abs_prob"] = float(np.abs(p - ref).max())
    return out


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, allow_nan=False))
    tmp.replace(path)


if __name__ == "__main__":
    model = load_model()
    for name in TASKS:
        t = load_task(name)
        t0 = time.perf_counter()
        p = probs(native_logits(model, t["x"], t["y"]), t["classes"])
        print(name, t["x"].shape, metrics(p, t["target"]), f"{time.perf_counter() - t0:.2f}s")


# --- added for the 11 Dec 2026 sprint: extra held-out families already in the repo ---
EXTRA_DIR = Path(os.environ.get("CS2420_EXTRA", REPO / "autoresearch/streamattention_20261123/evaluation/inputs"))
EXTRA = ["covertype-n2048", "splice-n2048", "coupon-n1024", "sdss-n1024", "shoppers-n1024", "students-n1024"]


def load_extra(name: str) -> dict:
    """Same dict layout as load_task; one fixed split per family."""
    z = np.load(EXTRA_DIR / f"{name}.npz")
    x, y, target = z["x"].astype(np.float32), z["y"], z["target"]
    return {"name": name, "seed": 0, "x": x, "y": y, "target": target,
            "n": len(y), "q": len(target), "classes": int(max(y.max(), target.max())) + 1}
