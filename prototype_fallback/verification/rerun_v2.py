"""Verifier's end-to-end re-run of one v2 cell: v2 cascade.fit_predict called here (no timing step), compared with the builder's
audit npz when present; then a REAL two-pass deployment through the model's KV cache, timed wall-clock against the exact cached query pass.
usage: python rerun_v2.py <cell spec> <npz_dir or -> <out_json> [native]"""
import sys, json, time, os
import numpy as np, torch
torch.set_num_threads(1)
sys.path.insert(0, '/home/claude/sprint'); sys.path.insert(0, '/home/claude/sprint/cascade_v2')
import cascade as cz
assert cz.__file__.startswith('/home/claude/sprint/cascade_v2/'), cz.__file__
h, gp = cz.h, cz.gp
from tabicl._model.attention import flash_attn3_toggle
from tabicl._model.kv_cache import KVCache
spec, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; DO_NATIVE = len(sys.argv) > 4
parts = spec.split(':'); pc = time.perf_counter; REPS = 3
if parts[0] == 'task': t = h.load_task(parts[1], int(parts[2])); cid = f'{parts[1]}_s{parts[2]}'
else: t = h.load_extra(parts[1]); cid = f'extra_{parts[1]}'
x, y, tgt, n = t['x'], t['y'], t['target'], t['n']; C = int(y.max()) + 1; F = x.shape[1]; Q = len(tgt)
zp = f'{D}/{cid}.npz'; z = np.load(zp) if os.path.exists(zp) else None
R = {'cell': cid, 'F': F, 'n': n, 'Q': Q, 'loadavg_start': os.getloadavg()[0]}
model = h.load_model(); cfg = h.inference_config()

def kl(ref, p):
    r, s = np.clip(ref, 1e-15, 1), np.clip(p, 1e-15, 1); return float((r * (np.log(r) - np.log(s))).sum(1).mean())
def ev(p, ref):
    acc, accr = float((p.argmax(1) == tgt).mean()), float((ref.argmax(1) == tgt).mean()); ag = float((p.argmax(1) == ref.argmax(1)).mean()); k = kl(ref, p)
    return dict(agree=ag, disagree=1 - ag, kl=k, dacc=acc - accr, gate=bool(ag >= 0.98 and k <= 0.02 and accr - acc <= 0.01), maxabs=float(np.abs(p - ref).max()))

captured = []; _R = cz.Ridge
class CapRidge(_R):
    def __init__(self, P, Fu): super().__init__(P, Fu); captured.append(self)
cz.Ridge = CapRidge
t0 = pc(); o = cz.fit_predict(x, y, n, model=model, do_timing=False); R['t_fit_predict_wall'] = pc() - t0
R['stock_fit_s_internal'] = o['stock_fit_s']; R['fit_overhead_s_internal'] = o['fit_overhead_s']; R['overhead_parts'] = o['overhead']; R['predict_eval_s'] = o['predict_eval_s']
ex = o['exact_probs']; R['pruned'] = o['pruned']; R['tau_hat'] = o['tau_hat'] if np.isfinite(o['tau_hat']) else None
R['tau_flip'] = o['tau_flip'] if np.isfinite(o['tau_flip']) else None; R['tau_kl'] = o['tau_kl'] if np.isfinite(o['tau_kl']) else None
R['f'] = o['f']; R['f_cal'] = o['f_cal']; R['n_tok'] = len(o['S']); R['sanity_rowattn'] = o['sanity_rowattn_maxabs']
R['cascade_vs_own_exact'] = ev(o['probs'], ex); R['cheap_only_vs_own_exact'] = ev(o['cheap_probs'], ex) if o['pruned'] else None
if z is not None:
    R['vs_builder_npz'] = dict(q_exact_equal=bool(np.array_equal(ex, z['q_exact_probs'])), q_exact_maxabs=float(np.abs(ex - z['q_exact_probs']).max()),
        S_equal=bool(np.array_equal(np.array(o['S']), z['S'])), scores_maxabs=float(np.abs(o['scores'] - z['scores']).max()),
        cal_idx_equal=bool(np.array_equal(o['cal']['idx'], z['cal_idx'])), cal_exact_maxabs=float(np.abs(o['cal']['exact_probs'] - z['cal_exact_probs']).max()),
        cal_cheap_maxabs=float(np.abs(o['cal']['cheap_probs'] - z['cal_cheap_probs']).max()), tau_equal=bool(float(z['tau_hat']) == o['tau_hat']),
        rerun_diff=int((o['rerun'] != z['rerun']).sum()), final_equal=bool(np.array_equal(o['probs'], z['q_final_probs'])), final_maxabs=float(np.abs(o['probs'] - z['q_final_probs']).max()))
if DO_NATIVE:
    t0 = pc(); nat = h.probs(h.native_logits(model, x, y), C); R['t_native_forward'] = pc() - t0
    R['exact_vs_native'] = dict(maxabs=float(np.abs(ex - nat).max()), argmax_diff=int((ex.argmax(1) != nat.argmax(1)).sum()))
with torch.inference_mode(), flash_attn3_toggle(False):
    xt = torch.from_numpy(x)[None]; yt = torch.from_numpy(y)[None]; xs, xq = xt[:, :n], xt[:, n:]; ce = model.col_embedder
    ts = []
    for _ in range(2 if F <= 64 else 1):
        t0 = pc(); model.forward_with_cache(X_train=xs, y_train=yt, store_cache=True, inference_config=cfg); ts.append(pc() - t0)
    R['t_stock_fit_cache'] = min(ts)
    def exact_q(xq_):
        return model.forward_with_cache(X_test=xq_, return_logits=True, softmax_temperature=0.9, use_cache=True, store_cache=False, inference_config=cfg)[0].float()
    def icl_q(rep):
        return model.icl_predictor.forward_with_cache(rep, icl_cache=model._cache.icl_cache, num_classes=model._cache.num_classes, return_logits=True,
                                                      softmax_temperature=0.9, use_cache=True, store_cache=False, mgr_config=cfg.ICL_CONFIG)[0].float()
    ts = []
    for _ in range(REPS):
        t0 = pc(); lg = exact_q(xq); ts.append(pc() - t0)
    T_exact = min(ts); pe = h.probs(lg, C); R['T_exact_cached_query_pass'] = T_exact
    R['own_exact_vs_cached_exact'] = dict(maxabs=float(np.abs(ex - pe).max()), argmax_diff=int((ex.argmax(1) != pe.argmax(1)).sum()))
    ts1, ts2 = [], []
    for _ in range(REPS):
        t0 = pc(); e = ce.forward_with_cache(xq, model._cache.col_cache, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)
        rep = model.row_interactor(e, mgr_config=cfg.ROW_CONFIG); t1 = pc(); icl_q(rep); ts1.append(t1 - t0); ts2.append(pc() - t1)
    R['my_P_full'], R['my_I_q_cached'] = min(ts1), min(ts2)
    if z is not None: R['builder_P_full'], R['builder_P_cheap'], R['builder_I_q'] = float(z['P_full']), float(z['P_cheap']), float(z['I_q'])
    if o['pruned']:
        S, fit, tau = o['S'], captured[0], o['tau_hat']; cacheS = KVCache()
        with gp.SelGroups(ce, S):
            t0 = pc(); ce.forward_with_cache(xs, cacheS, y_train=yt, store_cache=True, mgr_config=cfg.COL_CONFIG); t_cacheS = pc() - t0
        def cascade_q():
            tt = {}; t0 = pc()
            with gp.SelGroups(ce, S):
                e = ce.forward_with_cache(xq, cacheS, use_cache=True, store_cache=False, mgr_config=cfg.COL_CONFIG)
            rep = model.row_interactor(e, mgr_config=cfg.ROW_CONFIG); tt['pre_cheap'] = pc() - t0
            t0 = pc(); rep2 = fit.apply(rep[0], cz.LAM).float()[None]; tt['ridge'] = pc() - t0
            t0 = pc(); p = h.probs(icl_q(rep2), C); tt['icl_cheap'] = pc() - t0
            t0 = pc(); m = cz.margin(p); rr = m < tau
            if rr.any():
                p = p.copy(); p[rr] = h.probs(exact_q(xq[:, torch.from_numpy(rr)]), C)
            tt['rerun_pass'] = pc() - t0
            return p, rr, tt
        best = None
        for _ in range(REPS):
            t0 = pc(); p, rr, tt = cascade_q(); T = pc() - t0
            if best is None or T < best[0]: best = (T, tt)
        fr = float(rr.mean()); st = best[1]
        R['deploy'] = dict(f=fr, T_cascade=best[0], stages=st, measured_speedup=T_exact / best[0],
            my_pre_speedup=R['my_P_full'] / (st['pre_cheap'] + st['ridge'] + fr * R['my_P_full']), my_c=(st['pre_cheap'] + st['ridge']) / R['my_P_full'],
            rerun_diff_vs_fit_predict=int((rr != o['rerun']).sum()), probs_maxabs_vs_fit_predict=float(np.abs(p - o['probs']).max()),
            argmax_diff_vs_fit_predict=int((p.argmax(1) != o['probs'].argmax(1)).sum()), vs_cached_exact=ev(p, pe),
            saving_per_query_s=(T_exact - best[0]) / Q, t_extra_col_cache_S=t_cacheS)
        if z is not None:
            Pf, Pc, Iq = R['builder_P_full'], R['builder_P_cheap'], R['builder_I_q']
            R['deploy'].update(builder_formula_e2e=(Pf + Iq) / (Pc + Iq + fr * (Pf + Iq)), builder_formula_pre=Pf / (Pc + fr * Pf))
R['loadavg_end'] = os.getloadavg()[0]
json.dump(R, open(OUT, 'w'), indent=1, default=float)
d = R.get('deploy', {})
print(cid, F, 'pruned', R['pruned'], 'f %.3f' % R['f'], 'dis %.4f kl %.4f gate %s' % (R['cascade_vs_own_exact']['disagree'], R['cascade_vs_own_exact']['kl'], R['cascade_vs_own_exact']['gate']),
      'npz', R.get('vs_builder_npz', {}).get('final_equal'), 'stock %.1f/%.1f ovh %.1f' % (R['t_stock_fit_cache'], R['stock_fit_s_internal'], R['fit_overhead_s_internal']),
      'T_exact %.3f T_casc %.3f measured %.2fx builder %s pre %.2fx' % (T_exact, d.get('T_cascade', float('nan')), d.get('measured_speedup', float('nan')), d.get('builder_formula_e2e'), d.get('my_pre_speedup', float('nan'))), flush=True)
