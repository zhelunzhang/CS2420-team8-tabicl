"""Verifier's independent recomputation of v2 cells from the audit npz (own code) + comparison with the builder's json."""
import sys, json, glob, os
import numpy as np
D = sys.argv[1]; OUT = sys.argv[2]; AF = AK = 0.01
def mrg(p):
    s = np.partition(np.asarray(p), -2, axis=1); return (s[:, -1] - s[:, -2]).astype(np.float64)
def klr(ref, p):
    r = np.clip(ref, 1e-15, 1); s = np.clip(p, 1e-15, 1); return (r * (np.log(r) - np.log(s))).sum(1)
def crc(m, loss, a):
    m = np.asarray(m, float); loss = np.asarray(loss, float); n = len(m)
    for tau in np.unique(m):
        if (loss[m >= tau].sum() + 1.0) / (n + 1.0) <= a: return float(tau)
    return float('inf')
def ev(p, tgt, ref):
    acc = float((p.argmax(1) == tgt).mean()); ar = float((ref.argmax(1) == tgt).mean()); k = float(klr(ref, p).mean()); ag = float((p.argmax(1) == ref.argmax(1)).mean())
    return dict(agree=ag, disagree=1 - ag, kl=k, acc=acc, dacc=acc - ar, gate=bool(ag >= 0.98 and k <= 0.02 and ar - acc <= 0.01))
res = {}; mm = []; ncmp = 0
for f in sorted(glob.glob(os.path.join(D, '*.npz'))):
    c = os.path.basename(f)[:-4]; z = np.load(f); j = json.load(open(f[:-4] + '.json'))
    tgt, ex = z['target'], z['q_exact_probs']; Q = len(tgt); ec, cc = z['cal_exact_probs'], z['cal_cheap_probs']
    m = mrg(cc); fl = cc.argmax(1) != ec.argmax(1); kc = np.minimum(klr(ec, cc), 1.0)
    tf, tk = crc(m, fl, AF), crc(m, kc, AK); tau = max(tf, tk); pruned = bool(np.isfinite(tau))
    Pf, Pc, Iq = float(z['P_full']), float(z['P_cheap']), float(z['I_q'])
    d = dict(F=int(len(z['scores'])), n=int(j['n']), ncal=len(m), Q=Q, tau_flip=tf if np.isfinite(tf) else None, tau_kl=tk if np.isfinite(tk) else None, tau_hat=tau if pruned else None, pruned=pruned,
             f_cal=float((m < tau).mean()), cal_flip_rate=float(fl.mean()), cal_loss_above_tau=float((fl & (m >= tau)).mean()), cal_kl_above_tau=float((kc * (m >= tau)).mean()),
             cal_margin_maxdiff=float(np.abs(m - z['cal_margin']).max()), cal_flip_mismatch=int((fl != z['cal_flip']).sum()), cal_klc_maxdiff=float(np.abs(kc - z['cal_klc']).max()),
             P_full=Pf, P_cheap=Pc, I_q=Iq, stock=float(z['stock_fit_s']), overhead=float(z['fit_overhead_s']), binding='kl' if tk > tf else ('flip' if tf > tk else 'tie'))
    if pruned:
        qc = z['q_cheap_probs']; mq = mrg(qc); rr = mq < tau; fin = np.where(rr[:, None], ex, qc); fr = float(rr.mean())
        d.update(f=fr, **ev(fin, tgt, ex), cheap_only=ev(qc, tgt, ex), pre=Pf / (Pc + fr * Pf), e2e=(Pf + Iq) / (Pc + Iq + fr * (Pf + Iq)),
                 rerun_mismatch=int((rr != z['rerun']).sum()), final_maxdiff=float(np.abs(fin - z['q_final_probs']).max()))
        save = ((Pf + Iq) - (Pc + Iq + fr * (Pf + Iq))) / 512; d['save_ms'] = 1000 * save; d['be'] = d['overhead'] / save if save > 0 else None
        flq = qc.argmax(1) != ex.argmax(1); d['q_flip_rate_cheap'] = float(flq.mean()); d['flips_caught'] = int((flq & rr).sum()); d['flips_total'] = int(flq.sum())
        rng = np.random.default_rng(999); k = int(rr.sum()); dis = []; gt = []
        for _ in range(500):
            mk = np.zeros(Q, bool); mk[rng.choice(Q, k, replace=False)] = True; e = ev(np.where(mk[:, None], ex, qc), tgt, ex); dis.append(e['disagree']); gt.append(e['gate'])
        d['rand_dis'] = float(np.mean(dis)); d['rand_gate'] = float(np.mean(gt)); d['oracle_f'] = float(flq.mean())
        d['oracle_gate'] = ev(np.where(flq[:, None], ex, qc), tgt, ex)['gate']
    else:
        d.update(f=1.0, **ev(ex, tgt, ex), cheap_only=None, pre=1.0, e2e=1.0, save_ms=0.0, be=None)
    res[c] = d
    pairs = [('tau_hat', d['tau_hat'], j['tau_hat'], 1e-12), ('tau_flip', d['tau_flip'], j['tau_flip'], 1e-12), ('tau_kl', d['tau_kl'], j['tau_kl'], 1e-12), ('pruned', d['pruned'], j['pruned'], 0),
             ('f', d['f'], j['f'], 1e-12), ('f_cal', d['f_cal'], j['f_cal'], 1e-12), ('disagree', d['disagree'], j['disagree'], 1e-9), ('kl', d['kl'], j['kl'], 1e-6), ('dacc', d['dacc'], j['dacc'], 1e-9),
             ('gate', d['gate'], j['pass'], 0), ('pre', d['pre'], j['pre_speedup'], 1e-9), ('e2e', d['e2e'], j['e2e_speedup'], 1e-9), ('save_ms', d['save_ms'], j['save_per_row_ms'], 1e-9), ('be', d['be'], j['break_even_rows'], 1e-3),
             ('overhead', d['overhead'], j['fit_overhead_s'], 1e-9), ('stock', d['stock'], j['stock_fit_s'], 1e-9)]
    if pruned and j['cheap_only']: pairs += [('cheap_agree', d['cheap_only']['agree'], j['cheap_only']['agree'], 1e-9), ('cheap_gate', d['cheap_only']['gate'], j['cheap_only']['pass'], 0), ('cheap_kl', d['cheap_only']['kl'], j['cheap_only']['kl'], 1e-6)]
    for nm, a, b, tol in pairs:
        ncmp += 1
        if (a is None) != (b is None) or (a is not None and (a != b if tol == 0 else abs(a - b) > tol)): mm.append((c, nm, a, b))
    if d['cal_margin_maxdiff'] > 0 or d['cal_flip_mismatch'] or d['cal_klc_maxdiff'] > 1e-12 or d.get('rerun_mismatch', 0) or d.get('final_maxdiff', 0) > 0: mm.append((c, 'stored arrays differ'))
gm = lambda a: float(np.exp(np.mean(np.log(a))))
V = list(res.values()); pr = [v for v in V if v['pruned']]
S = dict(cells=len(V), pruned=len(pr), gate=sum(v['gate'] for v in V), cheap_gate=sum(v['cheap_only']['gate'] for v in pr), dis_gt_alpha=sum(v['disagree'] > AF for v in V), mean_dis=float(np.mean([v['disagree'] for v in V])),
         max_dis=max(v['disagree'] for v in V), mean_kl=float(np.mean([v['kl'] for v in V])), max_kl=max(v['kl'] for v in V), min_dacc=min(v['dacc'] for v in V), mean_f=float(np.mean([v['f'] for v in V])), max_f=max(v['f'] for v in V),
         geo_pre=gm([v['pre'] for v in V]), geo_e2e=gm([v['e2e'] for v in V]), mean_overhead=float(np.mean([v['overhead'] for v in V])), mean_stock=float(np.mean([v['stock'] for v in V])),
         rand_dis=float(np.mean([v['rand_dis'] for v in pr])), rand_gate=float(np.mean([v['rand_gate'] for v in pr])), oracle_f=float(np.mean([v['oracle_f'] for v in pr])), oracle_gate=sum(v['oracle_gate'] for v in pr),
         flips_caught=sum(v['flips_caught'] for v in pr), flips_total=sum(v['flips_total'] for v in pr), binding={b: sum(v['binding'] == b for v in V) for b in ('flip', 'kl', 'tie')},
         extra_mean_dis=float(np.mean([v['disagree'] for c, v in res.items() if c.startswith('extra')])), seeds_mean_dis=float(np.mean([v['disagree'] for c, v in res.items() if not c.startswith('extra')])),
         extra_gt=sum(v['disagree'] > AF for c, v in res.items() if c.startswith('extra')), cal_loss_mean=float(np.mean([v['cal_loss_above_tau'] for v in V])),
         be_median=float(np.median([v['be'] for v in pr if v['be']])), I_q_min=min(v['I_q'] for v in V), I_q_max=max(v['I_q'] for v in V))
json.dump(dict(cells=res, summary=S, mismatches=mm, n_compared=ncmp), open(OUT, 'w'), indent=1, default=float)
print('compared', ncmp, 'values; mismatches', len(mm), mm[:10]); print(json.dumps(S, default=float))
print('cell F ncal tau(flip/kl) bind f dis kl dacc gate cheap_dis/gate pre e2e ovh stock be')
for c, v in res.items():
    co = v['cheap_only']; print(c, v['F'], v['ncal'], '%.3f/%.3f' % (v['tau_flip'] or -1, v['tau_kl'] or -1), v['binding'], '%.3f %.4f %.4f %+.4f %s' % (v['f'], v['disagree'], v['kl'], v['dacc'], 'P' if v['gate'] else 'F'),
          '%.4f/%s' % (co['disagree'], 'P' if co['gate'] else 'F') if co else '-', '%.2f %.2f %.1f %.1f' % (v['pre'], v['e2e'], v['overhead'], v['stock']), None if v['be'] is None else int(v['be']))
