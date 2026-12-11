"""v2 (see V2_SPEC.md) of the conformal margin cascade on calibrated query-side group-token pruning, frozen TabICLv2.
v2 vs v1: token order = attention rollout through the three row blocks (cheapfit implementation); keep ratio fixed 0.5;
ridge lam fixed 1e-5; no A/B split (all calibration rows calibrate); tau_hat = max(flip-risk tau, capped-KL-risk tau).


Support side is exact (full tokens, exact row embeddings, exact ICL context). Every query first takes a cheap path:
column+row stage on a kept subset S of group tokens, a per-table ridge map W back to the full-token embedding space,
then the unchanged ICL stage. Queries whose cheap top-2 probability margin is below tau_hat are re-run exactly.
tau_hat comes from conformal risk control on held-out support rows; everything is fitted on support rows only.

Entry point: fit_predict(x, y, n_support, alpha, device='cpu').  Constants below are frozen (see FROZEN.md).
"""
import sys, time
import contextlib
import numpy as np, torch
import torch.nn.functional as Fn
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h, gp
from tabicl._model.attention import flash_attn3_toggle
from tabicl._model.kv_cache import KVCache

RATIO = 0.5                              # fixed keep ratio (kept tokens = round(RATIO * F))
LAM = 1e-5                               # fixed ridge strength, relative to the mean eigenvalue of the pruned Gram matrix
ALPHA_FLIP, ALPHA_KL, KL_CLIP = 0.01, 0.01, 1.0
NC = 4                                   # CLS tokens in the row stage
ROLL_SEED, ROLL_ROWS = 11, 256           # rows used for the attention rollout (as in cheapfit/cf.py)
SPLIT_SEED = 7                           # calibration split: C = first n//4 rows of the permutation, K = rest
TIME_ROWS, TIME_REPS = 512, 3            # timings: min of 3
COMPUTE = contextlib.nullcontext         # hooks: run.py replaces these with a shared / exclusive file lock so that
QUIET = contextlib.nullcontext           # timing sections run while the other process is idle
pc = time.perf_counter


def _sync(device):
    if str(device).startswith('cuda'): torch.cuda.synchronize()


def _idx(a, device):
    return torch.as_tensor(np.asarray(a), dtype=torch.long, device=device)


def _col(model, cfg, xt, yt, S=None):
    with gp.SelGroups(model.col_embedder, S):
        return model.col_embedder(xt, y_train=yt, embed_with_test=False, feature_shuffles=None, mgr_config=cfg.COL_CONFIG)


def _row(model, cfg, emb, S=None):
    """row stage on (1,T,4+G,E) column embeddings restricted to kept groups (re-packed positions) -> (T,512)."""
    e = emb if S is None else emb[:, :, _idx(list(range(NC)) + [NC + int(g) for g in S], emb.device)]
    return model.row_interactor(e, mgr_config=cfg.ROW_CONFIG)[0]


def _icl_logits(model, cfg, rep_sup, yt_sup, qs):
    rep = torch.cat([rep_sup] + list(qs)).float()[None]
    return model.icl_predictor(rep, y_train=yt_sup, return_logits=True, softmax_temperature=0.9, mgr_config=cfg.ICL_CONFIG)[0]


def _icl(model, cfg, rep_sup, yt_sup, qs, C):
    """one ICL forward for several query sets (query rows attend to support rows only) -> list of (m,C) prob arrays."""
    p = h.probs(_icl_logits(model, cfg, rep_sup, yt_sup, qs).float().cpu(), C)
    out, o = [], 0
    for q in qs:
        out.append(p[o:o + len(q)]); o += len(q)
    return out


def kl_rows(ref, p):
    r, s = np.clip(ref, 1e-15, 1), np.clip(p, 1e-15, 1)
    return (r * (np.log(r) - np.log(s))).sum(1)


def margin(p):
    """top-1 minus top-2 probability, float64 (computed from the float32 probabilities)."""
    s = np.sort(p, 1)
    return (s[:, -1] - s[:, -2]).astype(np.float64)


def crc_tau(m, flip, alpha):
    """Conformal risk control threshold: smallest tau over observed margins (else +inf) with
    (sum_i loss_i * 1[m_i >= tau] + 1) / (n + 1) <= alpha.  Rows with m < tau are re-run exactly.
    loss_i is the flip indicator (primary) or any per-row loss bounded by 1 (clipped KL in the '+kl' variant)."""
    m = np.asarray(m, dtype=np.float64); flip = np.asarray(flip).astype(np.float64)
    o = np.argsort(m, kind='stable'); ms, fl = m[o], flip[o]
    suffix = np.cumsum(fl[::-1])[::-1]
    n = len(ms)
    for k in range(n):
        if k > 0 and ms[k] == ms[k - 1]: continue
        if (suffix[k] + 1) / (n + 1) <= alpha: return float(ms[k])
    return float('inf')


class Ridge:
    """full ~ pruned + (mu_f - mu_p) + (pruned - mu_p) W ;  W = argmin |Pc W - R|^2 + lam * scale * |W|^2."""
    def __init__(self, P, Fu):
        P, Fu = P.double(), Fu.double()
        self.mp, self.mf = P.mean(0), Fu.mean(0)
        Pc = P - self.mp; R = (Fu - self.mf) - Pc
        e, self.V = torch.linalg.eigh(Pc.T @ Pc)
        self.e = e.clamp_min(0); self.VtB = self.V.T @ (Pc.T @ R); self.scale = self.e.mean()

    def apply(self, P, lam):
        P = P.double()
        W = self.V @ (self.VtB / (self.e + lam * self.scale)[:, None])
        return P + (self.mf - self.mp) + (P - self.mp) @ W


def row_attn(model, emb_rows):
    """explicit row stage on (B,4+G,128) column-stage rows -> (rep (B,512), head-averaged attention maps per block).
    Copied from cheapfit/cf.py (Builder-3)."""
    ri = model.row_interactor; blocks, rope = ri.tf_row.blocks, ri.tf_row.rope
    X = emb_rows.clone().float(); X[:, :NC] = ri.cls_tokens
    maps = []
    for l, block in enumerate(blocks):
        xq = X[:, :NC] if l == len(blocks) - 1 else X
        aq, ak = block.norm1(xq), block.norm1(X)
        B, Lq, E = aq.shape; Lk = ak.shape[1]; nh = block.attn.num_heads
        q, k, v = Fn._in_projection_packed(aq, ak, ak, block.attn.in_proj_weight, block.attn.in_proj_bias)
        hd = lambda z, L: z.view(B, L, nh, E // nh).transpose(1, 2)
        q, k, v = hd(q, Lq), hd(k, Lk), hd(v, Lk)
        q, k = rope.rotate_queries_or_keys(q), rope.rotate_queries_or_keys(k)
        P = ((q @ k.transpose(-1, -2)) / ((E // nh) ** 0.5)).softmax(-1)
        maps.append(P.mean(1))
        o = (P @ v).transpose(1, 2).reshape(B, Lq, E)
        x = xq + block.attn.out_proj(o)
        X = x + block._ff_block(block.norm2(x))
    return ri.out_ln(X).flatten(-2), maps


def rollout_scores(model, emb_rows):
    """attention rollout from the 4 CLS read-out tokens through the 3 row blocks -> per-group score (G,), cheapfit 'roll'."""
    rep, (A0, A1, A2) = row_attn(model, emb_rows)
    I = torch.eye(A0.shape[-1], device=A0.device, dtype=A0.dtype)
    R = (0.5 * A2 + 0.5 * I[:NC]) @ (0.5 * A1 + 0.5 * I) @ (0.5 * A0 + 0.5 * I)
    return R[:, :, NC:].sum(1).mean(0).double().cpu().numpy(), rep


def _tmin(fn, device, reps=TIME_REPS):
    ts = []
    for _ in range(reps):
        _sync(device); t0 = pc(); fn(); _sync(device); ts.append(pc() - t0)
    return float(min(ts))


def fit_predict(x, y, n_support, alpha=ALPHA_FLIP, device='cpu', model=None, alpha_kl=ALPHA_KL, do_timing=True):
    """x: (N+Q, F) float32, support rows first; y: (N,) int labels.  Returns the cascade probabilities for the Q query
    rows plus audit information.  Device-agnostic (only tested on CPU)."""
    if model is None: model = h.load_model(device)
    cfg = h.inference_config(device); n = int(n_support); ce = model.col_embedder; ov = {}
    with torch.inference_mode(), flash_attn3_toggle(False):
        xt = torch.as_tensor(np.asarray(x, dtype=np.float32), device=device)[None]
        yt = torch.as_tensor(np.asarray(y), device=device)[None]
        xs, xq = xt[:, :n], xt[:, n:]; F = xt.shape[2]; C = int(np.asarray(y).max()) + 1
        # ---- stock fit: one exact support pass through column stage (KV store), row stage and ICL (one dummy query) ----
        with COMPUTE():
            _sync(device); t0 = pc(); cache = KVCache()
            e_sup = ce.forward_with_cache(xs, cache, y_train=yt, store_cache=True, mgr_config=cfg.COL_CONFIG)
            rep_sup = _row(model, cfg, e_sup); del e_sup
            _icl_logits(model, cfg, rep_sup, yt, [rep_sup[:1]]); _sync(device); stock = pc() - t0
        # ---- fit overhead 1: support rows again as pseudo-queries (query-style column embeddings, full tokens) ----
        with COMPUTE():
            t0 = pc(); e_cal = ce.forward_with_cache(xs, cache, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)
            _sync(device); ov['col_pseudo'] = pc() - t0
            # ---- 2: token order by attention rollout on ROLL_ROWS pseudo-query rows ----
            t0 = pc(); sub = np.random.default_rng(ROLL_SEED).permutation(n)[:ROLL_ROWS]
            scores, rep_a = rollout_scores(model, e_cal[0, _idx(sub, device)])
            S = sorted(np.argsort(-scores)[:int(round(RATIO * F))].tolist()); _sync(device); ov['select'] = pc() - t0
            # ---- 3: row stage on pseudo-queries, full and pruned ----
            t0 = pc(); Rf = _row(model, cfg, e_cal); P = _row(model, cfg, e_cal, S); del e_cal
            _sync(device); ov['row_pseudo'] = pc() - t0
            sanity_rowattn = float((rep_a - Rf[_idx(sub, device)]).abs().max())
        with COMPUTE():
            # ---- 4: split, ridge map on K only ----
            t0 = pc(); perm = np.random.default_rng(SPLIT_SEED).permutation(n); ncal = n // 4
            Ci, Ki = perm[:ncal], perm[ncal:]; Ct, Kt = _idx(Ci, device), _idx(Ki, device)
            fit = Ridge(P[Kt], Rf[Kt]); Zc = fit.apply(P[Ct], LAM); _sync(device); ov['ridge'] = pc() - t0
            # ---- 5: exact and cheap pseudo-queries through ONE ICL pass against context K; thresholds on all of C ----
            t0 = pc(); exact_cal, cheap_cal = _icl(model, cfg, rep_sup[Kt], yt[:, Kt], [Rf[Ct], Zc], C)
            m_cal = margin(cheap_cal); flip = cheap_cal.argmax(1) != exact_cal.argmax(1)
            klc = np.minimum(kl_rows(exact_cal, cheap_cal), KL_CLIP)
            tau_flip, tau_kl = crc_tau(m_cal, flip, alpha), crc_tau(m_cal, klc, alpha_kl)
            tau_hat = max(tau_flip, tau_kl); _sync(device); ov['cal_icl'] = pc() - t0
        pruned = bool(np.isfinite(tau_hat))
        # ---- measured query costs (512 support rows as pseudo-queries; no real query touched) ----
        timing = {}
        if do_timing:
            with QUIET():
                Tt = _idx(perm[:TIME_ROWS], device); xT = xs[:, Tt]; RT = Rf[Tt]
                timing['P_full'] = _tmin(lambda: _row(model, cfg, ce.forward_with_cache(
                    xT, cache, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)), device)
                with gp.SelGroups(ce, S):
                    cacheS = KVCache(); ce.forward_with_cache(xs, cacheS, y_train=yt, store_cache=True, mgr_config=cfg.COL_CONFIG)
                    timing['P_cheap'] = _tmin(lambda: fit.apply(_row(model, cfg, ce.forward_with_cache(
                        xT, cacheS, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)), LAM), device)
                    del cacheS
                t_many = _tmin(lambda: _icl_logits(model, cfg, rep_sup, yt, [RT]), device)
                t_one = _tmin(lambda: _icl_logits(model, cfg, rep_sup, yt, [RT[:1]]), device)
                timing.update(I_q=t_many - t_one, icl_support_plus_rows=t_many, icl_support_plus_one=t_one)
        # ---- predict: cheap path for all queries, exact re-run below tau_hat ----
        with COMPUTE():
            t0 = pc(); e_q = ce.forward_with_cache(xq, cache, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)
            qs = [_row(model, cfg, e_q)] + ([fit.apply(_row(model, cfg, e_q, S), LAM)] if pruned else [])
            ps = _icl(model, cfg, rep_sup, yt, qs, C); exact = ps[0]; t_pred = pc() - t0
    out = {'exact_probs': exact, 'timing': timing, 'S': S, 'scores': scores, 'F': F, 'n': n, 'classes': C,
           'stock_fit_s': stock, 'overhead': ov, 'fit_overhead_s': float(sum(ov.values())), 'predict_eval_s': t_pred,
           'sanity_rowattn_maxabs': sanity_rowattn, 'tau_flip': tau_flip, 'tau_kl': tau_kl, 'tau_hat': tau_hat, 'pruned': pruned,
           'cal': {'idx': Ci, 'exact_probs': exact_cal, 'cheap_probs': cheap_cal, 'margin': m_cal, 'flip': flip, 'klc': klc},
           'f_cal': float((m_cal < tau_hat).mean())}
    if pruned:
        cheap = ps[1]; m = margin(cheap); rr = m < tau_hat
        out.update(probs=np.where(rr[:, None], exact, cheap), cheap_probs=cheap, margin=m, rerun=rr, f=float(rr.mean()))
    else:
        out.update(probs=exact, cheap_probs=None, margin=None, rerun=np.ones(len(exact), bool), f=1.0)
    return out
