"""Run cascade v2 (V2_SPEC.md) on a list of cells; writes per-cell json + audit npz.
usage: python run.py [--device cpu] [--sanity] --out <dir> <cell> [<cell> ...]   cell = task:<name>:<seed> | extra:<name>
Every section takes an exclusive file lock, so all timings are taken while the other process (if any) is idle."""
import sys, json, time, argparse, fcntl
import numpy as np, torch
torch.set_num_threads(1)
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cascade as cz
h, gp = cz.h, cz.gp
ap = argparse.ArgumentParser()
ap.add_argument('--device', default='cpu'); ap.add_argument('--out', required=True); ap.add_argument('--sanity', action='store_true')
ap.add_argument('cells', nargs='+'); args = ap.parse_args()
out_dir = h.Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
import tempfile; LOCK = os.path.join(tempfile.gettempdir(), 'cascade_v2.lock')


class _Lock:
    def __init__(self, mode): self.mode = mode
    def __enter__(self): self.f = open(LOCK, 'a'); fcntl.flock(self.f, self.mode)
    def __exit__(self, *a): fcntl.flock(self.f, fcntl.LOCK_UN); self.f.close()


# every section (fit, timing, predict) takes the exclusive lock: the two processes alternate, so stock-fit, overhead and
# query timings are all taken while my other process is idle
cz.COMPUTE = lambda: _Lock(fcntl.LOCK_EX); cz.QUIET = lambda: _Lock(fcntl.LOCK_EX)
with cz.COMPUTE(): model = h.load_model(args.device)

for spec in args.cells:
    t0 = time.perf_counter(); parts = spec.split(':')
    if parts[0] == 'task': t = h.load_task(parts[1], int(parts[2])); cid = f'{parts[1]}_s{parts[2]}'
    else: t = h.load_extra(parts[1]); cid = f'extra_{parts[1]}'
    x, y, tgt, n = t['x'], t['y'], t['target'], t['n']
    o = cz.fit_predict(x, y, n, device=args.device, model=model)
    exact = o['exact_probs']; acc_ref = h.metrics(exact, tgt)['accuracy']; tm = o['timing']; f = o['f']
    ev = gp.evaluate(o['probs'], tgt, exact, acc_ref)
    Pf, Pc, Iq = tm['P_full'], tm['P_cheap'], tm['I_q']
    res = {'cell': cid, 'F': o['F'], 'n': n, 'q': len(tgt), 'classes': o['classes'], 'acc_ref': acc_ref, 'n_tok': len(o['S']),
           'tau_hat': o['tau_hat'] if o['pruned'] else None, 'tau_flip': o['tau_flip'] if np.isfinite(o['tau_flip']) else None,
           'tau_kl': o['tau_kl'] if np.isfinite(o['tau_kl']) else None, 'pruned': o['pruned'], 'f': f, 'f_cal': o['f_cal'],
           'disagree': 1.0 - ev['agree'], **ev, 'cheap_only': gp.evaluate(o['cheap_probs'], tgt, exact, acc_ref) if o['pruned'] else None,
           'stock_fit_s': o['stock_fit_s'], 'fit_overhead_s': o['fit_overhead_s'], 'overhead': o['overhead'], 'timing': tm,
           'sanity_rowattn_maxabs': o['sanity_rowattn_maxabs'], 'I_q_suspect': bool(Iq <= 0)}
    if o['pruned']:
        res['pre_speedup'] = Pf / (Pc + f * Pf); res['e2e_speedup'] = (Pf + Iq) / (Pc + Iq + f * (Pf + Iq))
        save = ((Pf + Iq) - (Pc + Iq + f * (Pf + Iq))) / cz.TIME_ROWS      # seconds saved per query row, second ICL pass costed
    else:
        res['pre_speedup'] = res['e2e_speedup'] = 1.0; save = 0.0
    res['save_per_row_ms'] = 1000 * save; res['break_even_rows'] = (o['fit_overhead_s'] / save) if save > 0 else None
    if args.sanity:
        with cz.COMPUTE():
            nat = h.probs(h.native_logits(model, x, y), o['classes']); res['sanity_exact_vs_native_maxabs'] = float(np.abs(nat - exact).max())
    npz = {'target': tgt, 'q_exact_probs': exact, 'q_final_probs': o['probs'], 'rerun': o['rerun'], 'cal_idx': o['cal']['idx'],
           'cal_exact_probs': o['cal']['exact_probs'], 'cal_cheap_probs': o['cal']['cheap_probs'], 'cal_margin': o['cal']['margin'],
           'cal_flip': o['cal']['flip'], 'cal_klc': o['cal']['klc'], 'tau_flip': o['tau_flip'], 'tau_kl': o['tau_kl'], 'tau_hat': o['tau_hat'],
           'P_full': Pf, 'P_cheap': Pc, 'I_q': Iq, 'fit_overhead_s': o['fit_overhead_s'], 'stock_fit_s': o['stock_fit_s'],
           'scores': o['scores'], 'S': np.array(o['S'])}
    if o['pruned']: npz.update(q_cheap_probs=o['cheap_probs'], q_margin=o['margin'])
    res['t_cell'] = time.perf_counter() - t0
    np.savez_compressed(out_dir / f'{cid}.npz', **npz)
    json.dump(res, open(out_dir / f'{cid}.json', 'w'), indent=1, default=float)
    be = res['break_even_rows']
    print(cid, o['F'], 't=%.0fs' % res['t_cell'], 'stock=%.1f overhead=%.1f' % (o['stock_fit_s'], o['fit_overhead_s']),
          {k: round(v, 2) for k, v in o['overhead'].items()}, 'P_full=%.3f P_cheap=%.3f I_q=%.3f' % (Pf, Pc, Iq), flush=True)
    print('   tau=%s (flip %s, kl %s) f=%.3f disagree=%.4f kl=%.4f dacc=%+.4f pass=%s cheap_only=%s pre=%.2fx e2e=%.2fx break_even=%s sanity=%s' % (
        None if res['tau_hat'] is None else round(res['tau_hat'], 3), None if res['tau_flip'] is None else round(res['tau_flip'], 3),
        None if res['tau_kl'] is None else round(res['tau_kl'], 3), f, res['disagree'], ev['kl'], ev['dacc'], ev['pass'],
        None if res['cheap_only'] is None else (round(res['cheap_only']['agree'], 3), res['cheap_only']['pass']),
        res['pre_speedup'], res['e2e_speedup'], None if be is None else int(be),
        (res['sanity_rowattn_maxabs'], res.get('sanity_exact_vs_native_maxabs'))), flush=True)
