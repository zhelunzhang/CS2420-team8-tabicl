"""v2: recompute tau_flip, tau_kl, tau_hat, the re-run mask and all metrics of every cell from the audit npz alone
(no model) and compare with the stored json.  usage: python verify.py <dir>"""
import sys, json, numpy as np
from pathlib import Path
d = Path(sys.argv[1]); bad = 0; ncell = 0


def crc_tau(m, loss, alpha):
    o = np.argsort(m, kind='stable'); ms, ls = m[o], loss[o].astype(float); n = len(ms)
    for k in range(n):
        if k > 0 and ms[k] == ms[k - 1]: continue
        if (ls[k:].sum() + 1) / (n + 1) <= alpha: return float(ms[k])
    return float('inf')


def margin(p):
    s = np.sort(p, 1); return (s[:, -1] - s[:, -2]).astype(np.float64)


def klr(ref, p):
    r_, s_ = np.clip(ref, 1e-15, 1), np.clip(p, 1e-15, 1); return (r_ * (np.log(r_) - np.log(s_))).sum(1)


for f in sorted(d.glob('*.npz')):
    z = np.load(f); j = json.load(open(f.with_suffix('.json'))); ncell += 1
    ex_c, ch_c = z['cal_exact_probs'], z['cal_cheap_probs']; m = margin(ch_c); fl = ch_c.argmax(1) != ex_c.argmax(1)
    assert np.array_equal(m, z['cal_margin']) and np.array_equal(fl, z['cal_flip'])
    tf, tk = crc_tau(m, fl, 0.01), crc_tau(m, np.minimum(klr(ex_c, ch_c), 1.0), 0.01); tau = max(tf, tk)
    exact, tgt = z['q_exact_probs'], z['target']
    if np.isfinite(tau):
        qc = z['q_cheap_probs']; rr = margin(qc) < tau; final = np.where(rr[:, None], exact, qc); frac = float(rr.mean())
    else:
        final, frac = exact, 1.0
    dis = float((final.argmax(1) != exact.argmax(1)).mean()); kl = float(klr(exact, final).mean())
    dacc = float((final.argmax(1) == tgt).mean() - (exact.argmax(1) == tgt).mean())
    gate = (1 - dis) >= 0.98 and kl <= 0.02 and -dacc <= 0.01
    ok = ((j['tau_hat'] is None) == (not np.isfinite(tau)) and (j['tau_hat'] is None or abs(j['tau_hat'] - tau) < 1e-12)
          and abs(j['f'] - frac) < 1e-12 and abs(j['disagree'] - dis) < 1e-9 and abs(j['kl'] - kl) < 1e-6 and abs(j['dacc'] - dacc) < 1e-9
          and j['pass'] == gate and np.array_equal(final, z['q_final_probs']))
    if not ok: bad += 1; print('MISMATCH', f.name, j['tau_hat'], tau, j['f'], frac, j['disagree'], dis)
print(f'verified {ncell} cells from npz alone: {bad} mismatches')
