"""Head-selective tied row attention: an opt-in *approximate* row stage.

Fork extension (tabicl-fast). Unlike everything in ``stage_pipeline`` this
changes predictions, so it has its own switch (:class:`TiedRowConfig`), its own
accuracy gates in the benchmark, and is never part of an exact preset.

Background. In the row stage each row attends over its own ``L = H + C`` tokens
(``H`` feature tokens and ``C`` class tokens). The project's ``03_tiedrow``
experiment measured how far a head's attention pattern is a property of the
*table* rather than of the row, replaced per-row attention probabilities with
one map per (layer, head) estimated from support rows, and found that tying
every head fails its accuracy gates while tying about half of the heads (those
with the largest tied fraction) passes them on six tasks at three seeds. That
experiment ran on CPU and measured accuracy, not time.

What this module does for a tied head ``h`` in block ``l``::

    native:  O_h = softmax(rope(a Wq_h) rope(a Wk_h)^T / sqrt(d)) (a Wv_h)
    tied:    O_h = M[l, h] (a Wv_h)            M[l, h]: (Lq, Lk), fixed per table

so the query and key projections, the rotary rotation, the score matrix and the
softmax of that head are not computed. Value projection, output projection,
residual and feed-forward are unchanged. Native heads use the model's own
attention kernel on their slice of the packed projection.

Calibration runs once when the cache is built: ``calibration_rows`` support
rows go through the native row stage with explicit probabilities, giving the
mean map and the tied fraction ``rho`` of every head, from which heads are
chosen (see ``TiedRowConfig.rule``).
"""

from __future__ import annotations

import contextlib
from collections import OrderedDict
from dataclasses import dataclass, field
from functools import partial
from typing import List, Optional

import torch
import torch.nn.functional as F
from torch import Tensor

from .attention import sdpa_with_flattened_batch
from .inference_config import MgrConfig, TiedRowConfig

# Row chunks during calibration keep the explicit probability tensor below this size.
_CALIBRATION_CHUNK_BYTES = 256 * 1024 * 1024


# ---------------------------------------------------------------------------
# Stored maps
# ---------------------------------------------------------------------------
@dataclass
class TiedRowGroup:
    """Tied maps of ``size`` consecutive batch elements that share one head mask.

    Attributes
    ----------
    size : int
        Number of batch elements (ensemble members) in the group.

    mask : Tensor
        Boolean ``(layers, heads)`` on the host: which heads are tied.

    maps : List[Optional[Tensor]]
        Per layer ``(size, n_tied, Lq, Lk)`` float32, or ``None`` when the layer
        has no tied head. ``Lq = Lk = L`` except in the last block, whose queries
        are the ``C`` class tokens.

    rho : Tensor
        ``(layers, heads)`` tied fraction, averaged over the group (host).

    score : Optional[Tensor]
        ``(layers, heads)`` sensitivity when ``rule="sensitivity"``, else ``None``.
    """

    size: int
    mask: Tensor
    maps: List[Optional[Tensor]]
    rho: Tensor
    score: Optional[Tensor] = None
    _index: dict = field(default_factory=dict, repr=False, compare=False)

    def index(self, layer: int, head_dim: int, device: torch.device) -> tuple:
        """For one layer: head counts and the projection rows of tied and native heads."""
        key = (layer, head_dim, str(device))
        found = self._index.get(key)
        if found is None:
            tied = [h for h, flag in enumerate(self.mask[layer].tolist()) if flag]
            native = [h for h, flag in enumerate(self.mask[layer].tolist()) if not flag]

            def dims(heads):
                return torch.tensor(
                    [h * head_dim + j for h in heads for j in range(head_dim)], dtype=torch.long, device=device
                )

            found = self._index[key] = (len(tied), len(native), dims(tied), dims(native), dims(tied + native))
        return found

    def slice(self, start: int, end: int) -> "TiedRowGroup":
        return TiedRowGroup(
            size=end - start,
            mask=self.mask,
            maps=[None if m is None else m[start:end] for m in self.maps],
            rho=self.rho,
            score=self.score,
            _index=self._index,  # same mask: share the index tensors
        )

    def to(self, device) -> "TiedRowGroup":
        return TiedRowGroup(
            size=self.size,
            mask=self.mask,
            maps=[None if m is None else m.to(device) for m in self.maps],
            rho=self.rho,
            score=self.score,
            _index=self._index,  # keyed by device
        )


@dataclass
class TiedRowMaps:
    """Tied-row maps of a fitted cache, one :class:`TiedRowGroup` per calibration batch."""

    groups: List[TiedRowGroup]
    apply_to: str = "all"

    @property
    def batch_size(self) -> int:
        return sum(g.size for g in self.groups)

    @property
    def tied_fraction(self) -> float:
        total = sum(g.size * g.mask.numel() for g in self.groups)
        return sum(g.size * int(g.mask.sum()) for g in self.groups) / max(total, 1)

    def nbytes(self) -> int:
        return sum(m.numel() * m.element_size() for g in self.groups for m in g.maps if m is not None)

    def slice_batch(self, start: int, end: int) -> "TiedRowMaps":
        groups, offset = [], 0
        for group in self.groups:
            lo, hi = max(start, offset), min(end, offset + group.size)
            if lo < hi:
                whole = lo == offset and hi == offset + group.size
                groups.append(group if whole else group.slice(lo - offset, hi - offset))
            offset += group.size
        return TiedRowMaps(groups=groups, apply_to=self.apply_to)

    def to(self, device) -> "TiedRowMaps":
        # Maps stay float32 whatever the cache dtype: they are probabilities.
        return TiedRowMaps(groups=[g.to(device) for g in self.groups], apply_to=self.apply_to)

    @staticmethod
    def concat(parts: List["TiedRowMaps"]) -> "TiedRowMaps":
        return TiedRowMaps(groups=[g for part in parts for g in part.groups], apply_to=parts[0].apply_to)

    def summary(self) -> dict:
        """Host-side description for logs and benchmark records."""
        return dict(
            apply_to=self.apply_to,
            tied_fraction=self.tied_fraction,
            map_mb=self.nbytes() / 1024**2,
            groups=[
                dict(
                    size=g.size,
                    mask=g.mask.int().tolist(),
                    rho=[[round(float(v), 4) for v in row] for row in g.rho.tolist()],
                    score=None if g.score is None else [[float(v) for v in row] for row in g.score.tolist()],
                )
                for g in self.groups
            ],
        )


# ---------------------------------------------------------------------------
# Support checks
# ---------------------------------------------------------------------------
def _check_supported(row) -> None:
    blocks = row.tf_row.blocks
    for block in blocks:
        attn = block.attn
        if not block.norm_first:
            raise NotImplementedError("Tied row attention requires a pre-norm row stage.")
        if getattr(attn, "ssmax_layer", None) is not None:
            raise NotImplementedError("Tied row attention does not support scalable softmax in the row stage.")
        if getattr(attn, "in_proj_weight", None) is None:
            raise NotImplementedError("Tied row attention requires a packed attention in-projection.")
    if row.tf_row.rope is None:
        raise NotImplementedError("Tied row attention expects rotary position encoding in the row stage.")
    if row.training:
        raise RuntimeError("Tied row attention is an inference feature; call model.eval().")


def _heads(x: Tensor, n_heads: int) -> Tensor:
    """``(..., L, n_heads * d) -> (..., n_heads, L, d)``."""
    *lead, length, width = x.shape
    return x.view(*lead, length, n_heads, width // n_heads).transpose(-3, -2)


def _bias(bias: Optional[Tensor], index) -> Optional[Tensor]:
    return None if bias is None else bias[index]


# ---------------------------------------------------------------------------
# One block with some heads tied
# ---------------------------------------------------------------------------
def _tied_block(block, rope, xq: Tensor, xk: Tensor, index: tuple, maps: Tensor) -> Tensor:
    """Pre-norm attention block where the heads in ``index`` use fixed probability maps.

    ``xq``: ``(b, T, Lq, E)`` queries, ``xk``: ``(b, T, Lk, E)`` keys and values,
    ``maps``: ``(b, n_tied, Lq, Lk)``.
    """
    n_tied, n_native, tied_dims, native_dims, out_cols = index
    attn = block.attn
    width = attn.embed_dim
    head_dim = width // attn.num_heads
    weight, bias = attn.in_proj_weight, attn.in_proj_bias

    aq = block.norm1(xq)
    ak = aq if xk is xq else block.norm1(xk)
    batch, n_rows, n_keys, _ = ak.shape

    # Tied heads: O[b, t, h] = M[b, h] V[b, t, h]. The map is shared by all rows, so the
    # rows are folded into the right-hand side and each (b, h) is one matrix product
    # (Lq x Lk)(Lk x T*d); a broadcast matmul would expand the map once per row instead.
    values = F.linear(ak, weight.index_select(0, tied_dims + 2 * width), _bias(bias, tied_dims + 2 * width))
    folded = values.view(batch, n_rows, n_keys, n_tied, head_dim).permute(0, 3, 2, 1, 4)
    mixed = torch.matmul(maps.to(values.dtype), folded.reshape(batch, n_tied, n_keys, n_rows * head_dim))
    parts = [mixed.view(batch, n_tied, maps.shape[-2], n_rows, head_dim).permute(0, 3, 1, 2, 4)]
    if n_native:
        # Native heads: their rows of the packed projection, then the model's kernel.
        q = F.linear(aq, weight.index_select(0, native_dims), _bias(bias, native_dims))
        k = F.linear(ak, weight.index_select(0, native_dims + width), _bias(bias, native_dims + width))
        v = F.linear(ak, weight.index_select(0, native_dims + 2 * width), _bias(bias, native_dims + 2 * width))
        q = rope.rotate_queries_or_keys(_heads(q, n_native))
        k = rope.rotate_queries_or_keys(_heads(k, n_native))
        parts.append(sdpa_with_flattened_batch(q, k, _heads(v, n_native), None, 0.0, ssmax_layer=None))
    heads = parts[0] if len(parts) == 1 else torch.cat(parts, dim=-3)  # head order: tied, then native

    # Output projection with its input columns permuted to that head order, which
    # equals reordering the (much larger) activations back to the original order.
    length = heads.shape[-2]
    merged = heads.transpose(-3, -2).reshape(batch, n_rows, length, width)
    x = xq + F.linear(merged, attn.out_proj.weight.index_select(1, out_cols), attn.out_proj.bias)
    return x + block._ff_block(block.norm2(x))


def _aggregate_tied(
    row, group: TiedRowGroup, embeddings: Tensor, element: Tensor, first_layer: int = 0
) -> Tensor:
    """Row stage over ``(b, T, L, E)`` with the group's tied heads; returns ``(b, T, C*E)``.

    ``element`` ``(b, T)`` holds each row's batch-element index within the group,
    so that the manager may split the batch and the maps still line up.
    ``first_layer`` starts the stage at a later block with that block's input.
    """
    blocks, rope = row.tf_row.blocks, row.tf_row.rope
    head_dim = blocks[0].attn.embed_dim // blocks[0].attn.num_heads
    # A slice as long as the group is the whole group (the manager cuts contiguous ranges).
    ids = None if element.shape[0] == group.size else element[:, 0]
    x = embeddings
    for layer in range(first_layer, len(blocks)):
        block = blocks[layer]
        last = layer == len(blocks) - 1
        xq = x[..., : row.num_cls, :] if last else x
        maps = group.maps[layer]
        if maps is None:
            x = block(q=xq, k=x, v=x, rope=rope) if last else block(x, rope=rope)
            continue
        if ids is not None:
            maps = maps.index_select(0, ids)
        x = _tied_block(block, rope, xq, x, group.index(layer, head_dim, x.device), maps)
    return row.out_ln(x).flatten(-2)


# ---------------------------------------------------------------------------
# Row stage entry point
# ---------------------------------------------------------------------------
def tied_rows(row, embeddings: Tensor, maps: TiedRowMaps, mgr_config: MgrConfig) -> Tensor:
    """Row representations ``(B, T, C*E)`` of ``embeddings`` ``(B, T, L, E)`` with tied heads.

    Runs through the row stage's own ``InferenceManager`` so that memory planning,
    mixed precision and the attention backend behave as in the native stage.
    """
    _check_supported(row)
    if maps.batch_size != embeddings.shape[0]:
        raise ValueError(
            f"Tied-row maps cover {maps.batch_size} batch elements but the input has {embeddings.shape[0]}."
        )
    row.inference_mgr.configure(**mgr_config)
    n_rows = embeddings.shape[1]
    embeddings[:, :, : row.num_cls] = row.cls_tokens.to(embeddings.device)

    outputs, offset = [], 0
    for group in maps.groups:
        part = embeddings[offset : offset + group.size]
        offset += group.size
        if not bool(group.mask.any()):
            outputs.append(row.inference_mgr(row._aggregate_embeddings, inputs=OrderedDict([("embeddings", part)])))
            continue
        element = torch.arange(group.size, device=part.device).unsqueeze(1).expand(group.size, n_rows)
        outputs.append(
            row.inference_mgr(
                partial(_aggregate_tied, row, group),
                inputs=OrderedDict([("embeddings", part), ("element", element)]),
            )
        )
    if len(outputs) == 1:
        return outputs[0]
    device = outputs[0].device
    return torch.cat([o.to(device) for o in outputs], dim=0)


# ---------------------------------------------------------------------------
# Calibration
# ---------------------------------------------------------------------------
def _probabilities(block, rope, xq: Tensor, xk: Tensor) -> Tensor:
    """Explicit float32 attention probabilities ``(b, m, heads, Lq, Lk)`` of one block."""
    attn = block.attn
    width, n_heads = attn.embed_dim, attn.num_heads
    weight, bias = attn.in_proj_weight, attn.in_proj_bias
    aq = block.norm1(xq)
    ak = aq if xk is xq else block.norm1(xk)
    q = _heads(F.linear(aq, weight[:width], _bias(bias, slice(0, width))), n_heads)
    k = _heads(F.linear(ak, weight[width : 2 * width], _bias(bias, slice(width, 2 * width))), n_heads)
    q = rope.rotate_queries_or_keys(q)
    k = rope.rotate_queries_or_keys(k)
    scores = torch.matmul(q, k.transpose(-1, -2)) / (width // n_heads) ** 0.5
    return scores.float().softmax(dim=-1)


def _full_precision(device: torch.device):
    """Calibration statistics are computed in float32 whatever the caller's autocast state."""
    if device.type in ("cuda", "cpu"):
        return torch.autocast(device_type=device.type, enabled=False)
    return contextlib.nullcontext()


def _select(config: TiedRowConfig, rho: Tensor, score: Optional[Tensor]) -> Tensor:
    """Boolean ``(layers, heads)`` mask of the heads to tie."""
    if config.rule == "mask":
        mask = torch.tensor(config.head_mask, dtype=torch.bool)
        if mask.shape != rho.shape:
            raise ValueError(f"head_mask must have shape {tuple(rho.shape)}, got {tuple(mask.shape)}")
        return mask
    if config.rule == "rho" and config.rho_threshold is not None:
        return rho >= config.rho_threshold
    count = int(round(config.tied_fraction * rho.numel()))
    mask = torch.zeros(rho.numel(), dtype=torch.bool)
    if count > 0:
        # "rho": most shared first. "sensitivity": least damaging first.
        order = torch.argsort(rho.flatten(), descending=True) if config.rule == "rho" else torch.argsort(score.flatten())
        mask[order[:count]] = True
    return mask.view_as(rho)


@torch.no_grad()
def calibrate(row, embeddings: Tensor, train_size: int, config: TiedRowConfig, device: torch.device) -> TiedRowMaps:
    """Estimate tied maps and choose heads from support rows of one calibration batch.

    Parameters
    ----------
    row : RowInteraction
        The model's row stage.

    embeddings : Tensor
        Column-stage output ``(B, T, L, E)``; only ``calibration_rows`` of its
        first ``train_size`` rows are read (and copied, the input is not modified).

    Returns
    -------
    TiedRowMaps
        One group covering the ``B`` batch elements. The head mask is shared by
        the batch (chosen from batch-averaged statistics); maps are per element.
    """
    _check_supported(row)
    blocks, rope = row.tf_row.blocks, row.tf_row.rope
    n_layers, n_heads = len(blocks), blocks[0].attn.num_heads
    generator = torch.Generator().manual_seed(config.seed)
    count = min(config.calibration_rows, train_size)
    rows = torch.randperm(train_size, generator=generator)[:count].sort().values
    sample = embeddings[:, rows.to(embeddings.device)].to(device=device, dtype=torch.float32)
    sample[:, :, : row.num_cls] = row.cls_tokens.to(device=device, dtype=torch.float32)
    batch, _, length, _ = sample.shape

    means, rho, inputs = [], torch.zeros(n_layers, n_heads), []
    with _full_precision(device):
        x = sample
        for layer, block in enumerate(blocks):
            last = layer == n_layers - 1
            inputs.append(x)
            n_queries = row.num_cls if last else length
            # One ensemble member and a few rows at a time: the explicit probabilities are
            # (rows, heads, Lq, Lk) and would not fit for wide tables otherwise.
            chunk = max(1, _CALIBRATION_CHUNK_BYTES // (n_heads * n_queries * length * 4))
            total = torch.zeros(batch, n_heads, n_queries, length, device=device)
            energy = torch.zeros(batch, n_heads, device=device)
            for element in range(batch):
                for start in range(0, count, chunk):
                    part = x[element : element + 1, start : start + chunk]
                    p = _probabilities(block, rope, part[..., : row.num_cls, :] if last else part, part)
                    total[element] += p.sum(dim=(0, 1))
                    energy[element] += (p - 1.0 / length).square().sum(dim=(0, 1, 3, 4))
                    del p
            mean = total / count
            shared = (mean - 1.0 / length).square().sum(dim=(2, 3))
            rho[layer] = (shared / (energy / count).clamp_min(1e-30)).mean(dim=0).cpu()
            means.append(mean)
            if not last:
                x = block(x, rope=rope)

        score = None
        if config.rule == "sensitivity":
            reference = row.out_ln(blocks[-1](q=x[..., : row.num_cls, :], k=x, v=x, rope=rope)).flatten(-2)
            norm = reference.square().sum().clamp_min(1e-30)
            score = torch.zeros(n_layers, n_heads)
            for layer in range(n_layers):
                for head in range(n_heads):
                    mask = torch.zeros(n_layers, n_heads, dtype=torch.bool)
                    mask[layer, head] = True
                    probe = TiedRowGroup(
                        size=batch,
                        mask=mask,
                        maps=[means[l][:, head : head + 1] if l == layer else None for l in range(n_layers)],
                        rho=rho,
                    )
                    element = torch.arange(batch, device=device).unsqueeze(1).expand(batch, count)
                    # Only the layers from ``layer`` on change; start from its native input.
                    tied = _aggregate_tied(row, probe, inputs[layer], element, layer)
                    score[layer, head] = float(((tied - reference).square().sum() / norm).cpu())

    mask = _select(config, rho, score)
    maps = []
    for layer in range(n_layers):
        heads = torch.nonzero(mask[layer]).flatten().to(device)
        maps.append(means[layer].index_select(1, heads).contiguous() if heads.numel() else None)
    return TiedRowMaps(
        groups=[TiedRowGroup(size=batch, mask=mask, maps=maps, rho=rho, score=score)], apply_to=config.apply_to
    )
