"""Group-token pruning core for frozen TabICLv2 (monkeypatch wrappers, no site-packages edits)."""
import sys, time
import numpy as np, torch
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h
from tabicl._model.attention import flash_attn3_toggle
from tabicl._model.rope import apply_rotary_emb
torch.set_num_threads(1)
CFG = h.inference_config()
NCLS = 4


def group_cols(F):
    """Actual grouping in embedding.py: group j = columns (j+1, j+2, j+4) mod F."""
    return [[(j + 2 ** i) % F for i in range(3)] for j in range(F)]


class SelGroups:
    def __init__(self, ce, S): self.ce, self.S = ce, S
    def __enter__(self):
        if self.S is not None:
            orig, idx = type(self.ce).feature_grouping.__get__(self.ce), torch.as_tensor(self.S, dtype=torch.long)
            self.ce.feature_grouping = lambda X: orig(X)[:, :, idx, :]
    def __exit__(self, *a):
        if self.S is not None: del self.ce.feature_grouping


class OrigPos:
    """RoPE with explicit token positions (CLS 0..3, group g at 4+g)."""
    def __init__(self, rope, pos): self.rope, self.pos = rope, pos
    def __enter__(self):
        if self.pos is None: return
        rope, pos = self.rope, torch.as_tensor(self.pos, dtype=torch.float32)
        def rot(t, seq_dim=None, offset=0, scale=None):
            seq_dim = rope.default_seq_dim if seq_dim is None else seq_dim
            n = t.shape[seq_dim]
            seq = pos[:n] / rope.interpolate_factor
            freqs = torch.einsum('n,f->nf', seq.type(rope.freqs.dtype), rope.freqs)
            if rope.interleaved: freqs = freqs.repeat_interleave(2, dim=-1)
            if seq_dim == -3: freqs = freqs[:, None, :]
            return apply_rotary_emb(freqs, t, scale=1.0 if scale is None else scale, seq_dim=seq_dim,
                                    interleaved=rope.interleaved)
        rope.rotate_queries_or_keys = rot
    def __exit__(self, *a):
        if self.pos is not None: del self.rope.rotate_queries_or_keys


def col_stage(model, xt, yt, S=None):
    with SelGroups(model.col_embedder, S):
        return model.col_embedder(xt, y_train=yt, embed_with_test=False, feature_shuffles=None,
                                  mgr_config=CFG.COL_CONFIG)  # (1,T,4+|S|,E)


def row_stage(model, emb, S=None, rope='repack'):
    pos = None
    if rope == 'orig' and S is not None:
        pos = list(range(NCLS)) + [NCLS + int(g) for g in S]
    with OrigPos(model.row_interactor.tf_row.rope, pos):
        return model.row_interactor(emb, mgr_config=CFG.ROW_CONFIG)


def icl_stage(model, rep, yt):
    return model.icl_predictor(rep, y_train=yt, return_logits=True, softmax_temperature=0.9,
                               mgr_config=CFG.ICL_CONFIG)[0].float().cpu()


def merge_adjacent(emb, k=2):
    """Average-merge k adjacent group tokens after the column stage (CLS slots kept as placeholders)."""
    g = emb[:, :, NCLS:]
    G = g.shape[2]
    parts = [g[:, :, i:i + k].mean(2, keepdim=True) for i in range(0, G, k)]
    return torch.cat([emb[:, :, :NCLS]] + parts, 2)


def forward(model, x, y, S=None, rope='repack', late=None, merge=0, times=None, pre_only=False):
    """late=None: prune before column stage. late='drop': column stage on all groups, drop before row stage.
    merge=k: column stage on all groups then average-merge k adjacent tokens."""
    xt, yt = torch.from_numpy(x)[None], torch.from_numpy(y)[None]
    with torch.inference_mode(), flash_attn3_toggle(False):
        t0 = time.perf_counter()
        if merge:
            emb = merge_adjacent(col_stage(model, xt, yt, None), merge); S_row = None
        elif late == 'drop' and S is not None:
            full = col_stage(model, xt, yt, None)
            emb = full[:, :, list(range(NCLS)) + [NCLS + int(g) for g in S]]; S_row = S
        else:
            emb = col_stage(model, xt, yt, S); S_row = S
        t1 = time.perf_counter()
        rep = row_stage(model, emb, S_row, rope)
        t2 = time.perf_counter()
        if times is not None: times.update(col=t1 - t0, row=t2 - t1, pre=t2 - t0)
        if pre_only: return None
        return icl_stage(model, rep, yt)


def greedy_cover(F, k=1):
    gc = group_cols(F); need = np.full(F, k); S = []
    while need.sum() > 0:
        best = max((g for g in range(F) if g not in S), key=lambda g: sum(need[c] > 0 for c in gc[g]))
        S.append(best)
        for c in gc[best]: need[c] = max(0, need[c] - 1)
    return sorted(S)


def gate(m, acc_ref):
    return bool(m['agreement'] >= 0.98 and m['kl_ref_to_var'] <= 0.02 and (acc_ref - m['accuracy']) <= 0.01)


def evaluate(p, target, p_ref, acc_ref):
    m = h.metrics(p, target, p_ref)
    return {'kl': m['kl_ref_to_var'], 'agree': m['agreement'], 'acc': m['accuracy'],
            'dacc': m['accuracy'] - acc_ref, 'pass': gate(m, acc_ref)}
