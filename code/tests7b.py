"""Handwriting, second pass, on the page profiles of tests7 (out/tests7.json):
 - ink density is dropped (it depends on the drawing and on the photograph, not on the hand); constant features too;
 - leave one quire out: the classifier never sees a page of the quire it is tested on, so a quire's own look
   (its vellum, its photograph, its batch of ink) cannot be mistaken for a scribe;
 - same-scribe control: two quires written by the same scribe are classified exactly like two scribes. If the profiles
   separate them as well as they separate scribes, the profiles see quires, not hands.
Usage: python3 -I tests7b.py <out_dir> <zl_file>"""
import sys, os, re, json, random
from collections import Counter, defaultdict
import numpy as np
OUT, ZLF = sys.argv[1:3]
R = random.Random(7)
ZH = {}
for l in open(ZLF, encoding='utf-8', errors='ignore'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', l)
    if m:
        ZH[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
T = json.load(open(os.path.join(OUT, 'tests7.json')))
rows = T['pages']
for r in rows:
    r['quire'] = ZH.get(r['folio'], {}).get('Q', '?')
FEAT = [k for k in T['features'] if k != 'density' and np.std([r[k] for r in rows]) > 1e-6]
def Z(rs):
    X = np.array([[r[k] for k in FEAT] for r in rs], float)
    return (X - X.mean(0)) / (X.std(0) + 1e-9)
def balanced(y, p):
    cl = sorted(set(y)); return float(np.mean([np.mean([pp == c for yy, pp in zip(y, p) if yy == c]) for c in cl]))
def predict_lqo(rs, labels):
    X = Z(rs); y = np.array(labels); q = np.array([r['quire'] for r in rs]); pred = []
    for i in range(len(rs)):
        m = q != q[i]
        cl = [c for c in set(y[m])]
        if len(cl) < 2:
            pred.append(None); continue
        cents = {c: X[m & (y == c)].mean(0) for c in cl}
        pred.append(min(cents, key=lambda c: np.sum((X[i] - cents[c]) ** 2)))
    return pred
def predict_loo(rs, labels):
    X = Z(rs); y = np.array(labels); pred = []
    for i in range(len(rs)):
        m = np.ones(len(rs), bool); m[i] = False
        cents = {c: X[m & (y == c)].mean(0) for c in set(y[m])}
        pred.append(min(cents, key=lambda c: np.sum((X[i] - cents[c]) ** 2)))
    return pred
def test(rs, labels, fn, reps=300):
    keep = [i for i, p in enumerate(fn(rs, labels)) if p is not None]
    pred = fn(rs, labels)
    obs = balanced([labels[i] for i in keep], [pred[i] for i in keep])
    # null: shuffle the labels between whole quires? no: between pages, as before, but scored the same way
    ge = 0; null = []
    for _ in range(reps):
        lab = labels[:]; R.shuffle(lab)
        p2 = fn(rs, lab); k2 = [i for i, p in enumerate(p2) if p is not None]
        v = balanced([lab[i] for i in k2], [p2[i] for i in k2]); null.append(v); ge += v >= obs
    return {'balanced': obs, 'p': (ge + 1) / (reps + 1), 'null_mean': float(np.mean(null)), 'n': len(keep),
            'quires': dict(Counter(rs[i]['quire'] for i in keep))}
res = {'features': FEAT}
HP = [r for r in rows if r['section'] == 'H' and r['hand'] in ('1', '2')]
H4 = [r for r in rows if r['hand'] in ('1', '2', '3', '5')]
res['herbal_1v2_loo'] = test(HP, [r['hand'] for r in HP], predict_loo)
res['herbal_1v2_lqo'] = test(HP, [r['hand'] for r in HP], predict_lqo)
res['four_hands_loo'] = test(H4, [r['hand'] for r in H4], predict_loo)
res['four_hands_lqo'] = test(H4, [r['hand'] for r in H4], predict_lqo)
# same-scribe control: pairs of quires of hand 1 (herbal), each quire a "class"; leave one page out
q1 = Counter(r['quire'] for r in rows if r['hand'] == '1' and r['section'] == 'H')
qs = [q for q, c in q1.most_common() if c >= 6]
ctl = []
for i in range(len(qs)):
    for j in range(i + 1, len(qs)):
        rs = [r for r in rows if r['hand'] == '1' and r['section'] == 'H' and r['quire'] in (qs[i], qs[j])]
        t = test(rs, [r['quire'] for r in rs], predict_loo, reps=200)
        ctl.append({'quires': [qs[i], qs[j]], 'n': t['n'], 'balanced': t['balanced'], 'p': t['p']})
res['same_scribe_quire_pairs'] = ctl
res['same_scribe_mean'] = float(np.mean([c['balanced'] for c in ctl])) if ctl else None
res['same_scribe_significant'] = sum(1 for c in ctl if c['p'] < 0.05)
# the matched comparison: one quire of hand 1 against one quire of hand 2, same section, same sizes
q2 = Counter(r['quire'] for r in rows if r['hand'] == '2' and r['section'] == 'H')
cross = []
for a in qs:
    for b in [q for q, c in q2.items() if c >= 6]:
        rs = [r for r in rows if r['section'] == 'H' and ((r['hand'] == '1' and r['quire'] == a) or (r['hand'] == '2' and r['quire'] == b))]
        t = test(rs, [r['hand'] for r in rs], predict_loo, reps=200)
        cross.append({'quires': [a, b], 'n': t['n'], 'balanced': t['balanced'], 'p': t['p']})
res['cross_scribe_quire_pairs'] = cross
res['cross_scribe_mean'] = float(np.mean([c['balanced'] for c in cross])) if cross else None
json.dump(res, open(os.path.join(OUT, 'tests7b.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if 'pairs' not in k}, indent=0)[:1500])
print('same-scribe pairs', [(c['quires'], round(c['balanced'], 2), round(c['p'], 3)) for c in ctl])
print('cross pairs', [(c['quires'], round(c['balanced'], 2), round(c['p'], 3)) for c in cross])
