"""Tiled inference schemes for TabICLv2, built on the model's own sub-modules.

All functions assume a single table (batch dim B=1), classification with <=10 classes,
and are meant to be called under torch.no_grad().

Stages (see tabicl/_model/tabicl.py):
  column stage  col_embedder   [rows, F] -> [rows, G+4, 128]   (set transformer w/ 128 inducing points)
  row stage     row_interactor [rows, G+4, 128] -> [rows, 512] (3 blocks x 8 heads, RoPE, 4 CLS tokens)
  ICL stage     icl_predictor  [rows, 512] -> logits           (12 blocks, queries attend to support only)

Query rows never influence each other: in the column stage they only attend to inducing
points computed from support rows, the row stage is per-row, and in ICL they only attend
to support rows. So query rows can be processed in tiles with (mathematically) identical output.
"""
from __future__ import annotations

import math
import queue
import threading
import time
from contextlib import contextmanager

import torch
import torch.nn.functional as F
from tabicl._model.kv_cache import KVCache, KVCacheEntry, TabICLCache


class Timer:
    """Accumulates wall time per stage; synchronizes CUDA only when enabled."""

    def __init__(self, device, enabled=True):
        self.t = {}
        self.cuda = torch.device(device).type == "cuda"
        self.enabled = enabled

    @contextmanager
    def __call__(self, name):
        if not self.enabled:
            yield
            return
        if self.cuda:
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        yield
        if self.cuda:
            torch.cuda.synchronize()
        self.t[name] = self.t.get(name, 0.0) + time.perf_counter() - t0


class TiledTabICL:
    def __init__(self, model, device="cuda", amp=False):
        self.m = model.to(device).eval()
        self.col, self.row, self.icl = model.col_embedder, model.row_interactor, model.icl_predictor
        self.device = torch.device(device)
        self.amp = amp
        self.ncls_tok = self.row.num_cls
        self.cache = None
        self.shared = None  # calibrated shared attention maps

    def autocast(self):
        return torch.autocast(self.device.type, enabled=self.amp)

    # ------------------------------------------------------------------ stages
    def _features(self, X):
        """[rows, F] -> [1, G+4, rows, 3] grouped input with reserved CLS slots."""
        Xg = self.col.feature_grouping(X.unsqueeze(0))
        Xg = F.pad(Xg, (0, 0, self.ncls_tok, 0), value=-100.0)
        return Xg.transpose(1, 2)

    def _row(self, emb):
        """[1, rows, G+4, 128] -> [1, rows, 512]. Overwrites the CLS slots in place."""
        emb[:, :, : self.ncls_tok] = self.row.cls_tokens.to(emb.dtype)
        if self.shared is not None:
            return self._row_shared(emb)
        return self.row._aggregate_embeddings(emb)

    def col_tile(self, Xt):
        feats = self._features(Xt)
        emb = self.col._compute_embeddings_with_cache(feats, self.cache.col_cache, use_cache=True, store_cache=False)
        return emb.transpose(1, 2)

    def icl_cached(self, R):
        out = self.icl._icl_predictions_with_cache(R, self.cache.icl_cache, use_cache=True, store_cache=False)
        return out[0, :, : self.cache.num_classes].float()

    # ---------------------------------------------------------------- baseline
    def untiled(self, Xs, ys, Xq, timer=None):
        """One pass over support+query, no caches, no tiling (the model's plain forward)."""
        timer = timer or Timer(self.device, False)
        S = Xs.shape[0]
        ncls = int(ys.max().item()) + 1
        with self.autocast():
            with timer("col"):
                feats = self._features(torch.cat([Xs, Xq]))
                y_exp = ys.view(1, 1, S).expand(1, feats.shape[1], S)
                emb = self.col._compute_embeddings(feats, S, y_exp).transpose(1, 2)
            with timer("row"):
                R = self._row(emb)
                del emb
            with timer("icl"):
                out = self.icl._icl_predictions(R, ys.view(1, S))
        return out[0, S:, :ncls].float()

    # ------------------------------------------------------------ support pass
    def support_pass(self, Xs, ys, timer=None, n_fix=None, select=None):
        """Runs all three stages on support rows once and keeps the two caches:
        inducing-point K/V for the column stage and per-layer K/V for ICL.

        n_fix: if set, calibrate shared attention maps on the first 64 support rows and use
        them for every later support row too (and for all query tiles afterwards), so that
        support and query rows are treated the same way.
        select: alternative to n_fix; a function (self) -> bool mask [blocks, heads] of heads to
        fix, called after the per-head scores of the calibration tile are available."""
        self.shared = None
        timer = timer or Timer(self.device, False)
        S = Xs.shape[0]
        ncls = int(ys.max().item()) + 1
        self.cache = TabICLCache(train_shape=(1, S, Xs.shape[1]), num_classes=ncls)
        with self.autocast():
            with timer("support"):
                feats = self._features(Xs)
                y_exp = ys.view(1, 1, S).expand(1, feats.shape[1], S)
                # columns (feature groups) are independent in the column stage, so the support
                # pass can go over groups in chunks; this only bounds memory on wide tables
                embs, parts = [], []
                for g in range(0, feats.shape[1], 256):
                    part = KVCache()
                    embs.append(self.col._compute_embeddings_with_cache(
                        feats[:, g : g + 256], part, train_size=S, y_train=y_exp[:, g : g + 256],
                        use_cache=False, store_cache=True))
                    parts.append(part)
                for b in parts[0].kv:
                    self.cache.col_cache.kv[b] = KVCacheEntry(
                        key=torch.cat([p.kv[b].key for p in parts], dim=1),
                        value=torch.cat([p.kv[b].value for p in parts], dim=1))
                emb = torch.cat(embs, dim=1).transpose(1, 2)
                del embs, parts
                # rows 0..63: shared-map calibration tile; rows 64..127: held-out tile for the error proxy;
                # rows 0..511: small in-context problem for the prediction-level proxy (mini_kl)
                self._support_emb_calib = emb[:, :512].clone()
                self._support_y_calib = ys[:512].clone()
                # row stage is per-row, so chunking it only bounds memory (matters for wide tables)
                self._set_cls(emb)
                if n_fix is None and select is None:
                    R = torch.cat([self.row._aggregate_embeddings(emb[:, i : i + 256]) for i in range(0, S, 256)], dim=1)
                else:
                    Rs = [self.row._aggregate_embeddings(emb[:, :64])]  # calibration tile: unchanged row stage
                    if select is None:
                        self.calibrate_shared(n_fix)
                    else:
                        self.calibrate_scores()
                        self.set_fixed(select(self))
                    Rs += [self._row_shared(emb[:, i : i + 256]) for i in range(64, S, 256)]
                    R = torch.cat(Rs, dim=1)
                del emb
                self.icl._icl_predictions_with_cache(
                    R, self.cache.icl_cache, y_train=ys.view(1, S), use_cache=False, store_cache=True
                )
        return self.cache

    def _set_cls(self, emb):
        emb[:, :, : self.ncls_tok] = self.row.cls_tokens.to(emb.dtype)
        return emb

    # ----------------------------------------------------------- tiled schemes
    def serial(self, Xq, tile=128, icl_per_tile=False, timer=None):
        """Query tiles one at a time: column stage -> row stage (-> ICL per tile, or once at the end)."""
        timer = timer or Timer(self.device, False)
        outs = []
        with self.autocast():
            for i in range(0, Xq.shape[0], tile):
                with timer("col"):
                    emb = self.col_tile(Xq[i : i + tile])
                with timer("row"):
                    R = self._row(emb)
                if icl_per_tile:
                    with timer("icl"):
                        outs.append(self.icl_cached(R))
                else:
                    outs.append(R)
            if icl_per_tile:
                return torch.cat(outs)
            with timer("icl"):
                return self.icl_cached(torch.cat(outs, dim=1))

    def two_stream(self, Xq, tile=128, slots=True):
        """Column stage of tile i+1 (producer thread, CUDA stream 1) overlaps the row
        stage of tile i (consumer, CUDA stream 2).

        slots=True: the producer copies each tile into one of two preallocated buffers and
        may only overwrite a buffer after the consumer's row-stage kernels that read it have
        finished (event recorded on the consumer stream).
        slots=False: naive handoff of the freshly allocated tensor. This is NOT safe: when the
        consumer drops the tensor, PyTorch's allocator returns the block to the producer
        stream's pool while row-stage kernels reading it may still be queued, so the producer
        can overwrite it. Kept only to demonstrate the race."""
        s_prod, s_cons = torch.cuda.Stream(self.device), torch.cuda.Stream(self.device)
        torch.cuda.synchronize()
        q: queue.Queue = queue.Queue(maxsize=1)
        free: queue.Queue = queue.Queue()
        err = []
        stop = threading.Event()  # set when the consumer fails, so the producer does not block forever

        def put(item):
            while not stop.is_set():
                try:
                    return q.put(item, timeout=0.2)
                except queue.Full:
                    pass

        def get_free():
            while not stop.is_set():
                try:
                    return free.get(timeout=0.2)
                except queue.Empty:
                    pass
            raise RuntimeError("consumer stopped")

        def producer():
            emb = buf = None
            try:
                with torch.no_grad(), torch.cuda.stream(s_prod), self.autocast():
                    for i in range(0, Xq.shape[0], tile):
                        if stop.is_set():
                            break
                        emb = self.col_tile(Xq[i : i + tile])
                        if slots:
                            if i == 0:  # two buffers in the column stage's output dtype, alive for the whole run
                                for _ in range(2):
                                    free.put((torch.empty(1, tile, *emb.shape[2:], device=emb.device, dtype=emb.dtype), None))
                            buf, done = get_free()
                            if done is not None:
                                s_prod.wait_event(done)
                            n = emb.shape[1]
                            buf[:, :n].copy_(emb)
                            put((buf, n, s_prod.record_event()))
                        else:
                            put((emb, emb.shape[1], s_prod.record_event()))
            except BaseException as e:  # noqa: BLE001
                err.append(e)
            finally:
                del emb, buf
                put(None)

        th = threading.Thread(target=producer, daemon=True)
        th.start()
        Rs = []
        try:
            with torch.cuda.stream(s_cons), self.autocast():
                while (item := q.get()) is not None:
                    buf, n, ev = item
                    s_cons.wait_event(ev)
                    Rs.append(self._row(buf[:, :n]))
                    if slots:
                        free.put((buf, s_cons.record_event()))
                    del buf, item
                if not err:
                    R = torch.cat(Rs, dim=1)
                    ev = s_cons.record_event()
        finally:
            stop.set()
            th.join()
            torch.cuda.synchronize()
        if err:
            raise err[0]
        torch.cuda.current_stream(self.device).wait_event(ev)
        with self.autocast():
            out = self.icl_cached(R)
        torch.cuda.synchronize()  # everything from the side streams is done before buffers are freed
        return out

    def store_then_row(self, Xq, tile=128, host=True):
        """Baseline for 'recompute per tile': run the column stage for all query tiles first
        and keep its full output [Q, G+4, 128] (on the host if host=True, as TabICL's
        offload does), then run the row stage tile by tile, then ICL once."""
        store = []
        with self.autocast():
            for i in range(0, Xq.shape[0], tile):
                emb = self.col_tile(Xq[i : i + tile])
                store.append(emb.cpu() if host else emb)
            store = torch.cat(store, dim=1)
            Rs = [self._row(store[:, i : i + tile].to(self.device)) for i in range(0, Xq.shape[0], tile)]
            return self.icl_cached(torch.cat(Rs, dim=1))

    # ------------------------------------------------- shared attention maps
    def _attn_probs(self, blk, xq, x):
        """Attention probabilities [rows, heads, Lq, L] of a row-stage block (pre-norm inputs)."""
        at, rope = blk.attn, self.row.tf_row.rope
        E, nh = at.embed_dim, at.num_heads
        W, b = at.in_proj_weight, at.in_proj_bias
        q = F.linear(xq, W[:E], b[:E]).unflatten(-1, (nh, -1)).transpose(-3, -2)
        k = F.linear(x, W[E : 2 * E], b[E : 2 * E]).unflatten(-1, (nh, -1)).transpose(-3, -2)
        q, k = rope.rotate_queries_or_keys(q), rope.rotate_queries_or_keys(k)
        return torch.softmax(q.float() @ k.float().transpose(-1, -2) / math.sqrt(E // nh), dim=-1)

    def calibrate_shared(self, n_fix=12, emb=None):
        """Use one calibration tile (first 64 support rows) to pick the n_fix row-stage heads
        (out of 3 blocks x 8 heads) whose attention maps are best explained by one
        table-level map, and keep their row-averaged maps."""
        scores = self.calibrate_scores(emb)
        return self.set_fixed(self.top_mask(scores.flatten().argsort(descending=True), n_fix))

    def top_mask(self, order, n):
        """Bool mask [blocks, heads] with the first n entries of a flat head order set."""
        nb, nh = len(self.row.tf_row.blocks), self.row.tf_row.blocks[0].attn.num_heads
        fixed = torch.zeros(nb * nh, dtype=torch.bool, device=self.device)
        fixed[order[:n]] = True
        return fixed.view(nb, nh)

    def calibrate_scores(self, emb=None):
        """Row-averaged attention map and rho score of every row-stage head on the calibration tile."""
        self.shared = None
        emb = self._set_cls((self._support_emb_calib[:, :64] if emb is None else emb).clone())[0]
        blocks = self.row.tf_row.blocks
        maps, scores = [], []
        with self.autocast():
            x = emb
            for bi, blk in enumerate(blocks):
                xn = blk.norm1(x)
                last = bi == len(blocks) - 1
                # two chunked passes over the calibration rows: the averaged map, then the
                # share of attention energy it explains (the team's "tied fraction"):
                # rho = ||mean - uniform||^2 / mean_i ||A_i - uniform||^2
                C, ch = self.ncls_tok, 4
                probs = lambda i: self._attn_probs(blk, xn[i : i + ch, :C] if last else xn[i : i + ch], xn[i : i + ch])
                mean = sum(probs(i).sum(0) for i in range(0, len(xn), ch)) / len(xn)  # [heads, Lq, L]
                u = 1.0 / xn.shape[1]
                den = sum(((probs(i) - u) ** 2).sum(dim=(0, 2, 3)) for i in range(0, len(xn), ch)) / len(xn)
                scores.append(((mean - u) ** 2).sum(dim=(1, 2)) / den)
                maps.append(mean)
                if not last:
                    x = blk(x, rope=self.row.tf_row.rope)
        scores = torch.stack(scores)  # [blocks, heads]
        self._calib = {"maps": maps, "scores": scores}
        return scores

    def set_fixed(self, fixed):
        """Build the shared-map row stage for a bool mask [blocks, heads] of fixed heads."""
        maps, scores = self._calib["maps"], self._calib["scores"]
        blocks = self.row.tf_row.blocks
        # Precompute per-block weights with heads reordered as [fixed..., dynamic...]
        plan = []
        for bi, blk in enumerate(blocks):
            at = blk.attn
            E, nh = at.embed_dim, at.num_heads
            hd = E // nh
            W, b = at.in_proj_weight, at.in_proj_bias
            fx, dy = fixed[bi].nonzero().flatten(), (~fixed[bi]).nonzero().flatten()
            dims = lambda h: (h[:, None] * hd + torch.arange(hd, device=h.device)).flatten()
            perm, dd = dims(torch.cat([fx, dy])), dims(dy)
            Wq, bq = W[:E][dd], b[:E][dd]
            Wk, bk = W[E : 2 * E][dd], b[E : 2 * E][dd]
            Wv, bv = W[2 * E :][perm], b[2 * E :][perm]
            plan.append({
                "nf": len(fx), "nd": len(dy), "hd": hd,
                "Wq": Wq, "bq": bq,
                "Wkv": torch.cat([Wk, Wv]), "bkv": torch.cat([bk, bv]),
                "Wqkv": torch.cat([Wq, Wk, Wv]), "bqkv": torch.cat([bq, bk, bv]),
                "Wo": at.out_proj.weight[:, perm].contiguous(), "bo": at.out_proj.bias,
                "map": maps[bi][fx].contiguous(),
            })
        self.shared = {"fixed": fixed, "maps": maps, "scores": scores, "plan": plan}
        return self.shared

    def _row_shared(self, emb):
        """Row stage where the calibrated heads use their kept map (map @ values: no query/key
        projection, no softmax) and the remaining heads run normal attention."""
        blocks, rope = self.row.tf_row.blocks, self.row.tf_row.rope
        x = emb[0]
        C = self.ncls_tok
        for bi, blk in enumerate(blocks):
            p = self.shared["plan"][bi]
            nf, nd, hd = p["nf"], p["nd"], p["hd"]
            last = bi == len(blocks) - 1
            xn = blk.norm1(x)
            if last:  # only the CLS tokens are queries
                kv = F.linear(xn, p["Wkv"], p["bkv"])
                q = F.linear(xn[:, :C], p["Wq"], p["bq"]) if nd else None
                res = x[:, :C]
            else:
                qkv = F.linear(xn, p["Wqkv"], p["bqkv"])
                q, kv = qkv[..., : nd * hd], qkv[..., nd * hd :]
                res = x
            k, v = kv[..., : nd * hd], kv[..., nd * hd :]
            v = v.unflatten(-1, (nf + nd, hd)).transpose(-3, -2)  # [rows, heads(fixed first), L, hd]
            parts = []
            if nf:
                # out[r,h,q,:] = sum_l map[h,q,l] v[r,h,l,:], as one bmm over heads (no broadcast copy)
                r, L = v.shape[0], v.shape[2]
                vf = v[:, :nf].permute(1, 2, 0, 3).reshape(nf, L, r * hd)
                o = torch.bmm(p["map"].to(v.dtype), vf)
                parts.append(o.view(nf, -1, r, hd).permute(2, 0, 1, 3))
            if nd:
                q = q.unflatten(-1, (nd, hd)).transpose(-3, -2)
                k = k.unflatten(-1, (nd, hd)).transpose(-3, -2)
                # RoPE acts within each head's dims, so rotating a subset of heads is unchanged
                q, k = rope.rotate_queries_or_keys(q), rope.rotate_queries_or_keys(k)
                parts.append(F.scaled_dot_product_attention(q, k, v[:, nf:]))
            out = parts[0] if len(parts) == 1 else torch.cat(parts, dim=1)
            x = res + F.linear(out.transpose(-3, -2).flatten(-2), p["Wo"], p["bo"])
            x = x + blk._ff_block(blk.norm2(x))
        return self.row.out_ln(x).flatten(-2).unsqueeze(0)

    # ------------------------------------------ adaptive choice of fixed heads
    def proxy_err(self, fixed=None):
        """Relative error of the row-stage output on the held-out support tile (rows 64..127)
        when the heads in `fixed` (default: the current choice) use their kept maps.
        Needs no labels and no query rows; costs one row-stage pass over 64 rows."""
        if fixed is not None:
            self.set_fixed(fixed)
        emb = self._set_cls(self._support_emb_calib[:, 64:128].clone())
        if not hasattr(self, "_held_R") or self._held_R[0] is not self._support_emb_calib:
            with self.autocast():
                self._held_R = (self._support_emb_calib, self.row._aggregate_embeddings(emb).float())
        with self.autocast():
            Rs = self._row_shared(emb).float()
        Re = self._held_R[1]
        return float(((Rs - Re).norm(dim=-1) / Re.norm(dim=-1)).mean())

    def head_order(self, kind="rho"):
        """Flat head indices, most shareable first.
        rho : by the rho score of the calibration tile (the team's criterion).
        sens: by the held-out row-output error each head causes when it alone is fixed."""
        scores = self._calib["scores"]
        if kind == "rho":
            return scores.flatten().argsort(descending=True)
        if "sens" not in self._calib:
            n = scores.numel()
            self._calib["sens"] = torch.tensor(
                [self.proxy_err(self.top_mask(torch.tensor([h], device=self.device), 1)) for h in range(n)],
                device=self.device)
        return self._calib["sens"].argsort()

    def auto_select(self, eps, kind="sens"):
        """Largest prefix of the head order whose held-out row-output error stays <= eps
        (binary search; the error grows with the number of fixed heads)."""
        order = self.head_order(kind)
        lo, hi = 0, len(order)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.proxy_err(self.top_mask(order, mid)) <= eps:
                lo = mid
            else:
                hi = mid - 1
        return self.top_mask(order, lo)

    def mini_kl(self, fixed=None, n_ctx=256):
        """Prediction-level proxy, in the same unit as the fidelity gate: a small in-context
        problem made of support rows only (rows 0..n_ctx-1 as context, the rest of the first
        512 as queries), solved once with the exact row stage and once with the shared maps on
        both context and query rows. Returns (mean KL at T=0.9, prediction agreement)."""
        if fixed is not None:
            self.set_fixed(fixed)
        emb = self._set_cls(self._support_emb_calib.clone())
        y = self._support_y_calib[:n_ctx].view(1, -1)
        ncls = self.cache.num_classes
        run = lambda R: self.icl._icl_predictions(R, y)[0, n_ctx:, :ncls].float()
        chunks = range(0, emb.shape[1], 128)
        with self.autocast():
            if not hasattr(self, "_mini_ref") or self._mini_ref[0] is not self._support_emb_calib:
                R = torch.cat([self.row._aggregate_embeddings(emb[:, i : i + 128]) for i in chunks], dim=1)
                self._mini_ref = (self._support_emb_calib, run(R))
            out = run(torch.cat([self._row_shared(emb[:, i : i + 128]) for i in chunks], dim=1))
        ref = self._mini_ref[1]
        lp, lq = torch.log_softmax(ref / 0.9, -1), torch.log_softmax(out / 0.9, -1)
        return float((lp.exp() * (lp - lq)).sum(-1).mean()), float((ref.argmax(-1) == out.argmax(-1)).float().mean())

    def auto_select_kl(self, delta, kind="sens"):
        """Largest prefix of the head order whose mini_kl stays <= delta (binary search)."""
        order = self.head_order(kind)
        lo, hi = 0, len(order)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.mini_kl(self.top_mask(order, mid))[0] <= delta:
                lo = mid
            else:
                hi = mid - 1
        return self.top_mask(order, lo)
