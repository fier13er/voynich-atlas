"""Are the plant drawings composites (root and stem of one plant, leaves and flowers of another)?
For each drawing: S1 = best single reference plant; S2 = best root+stem plant plus best leaves+flowers plant; gain = S2 - S1.
Null: drawings simulated from reference plants with coding noise, calibrated so that their S1 matches the manuscript's S1,
matched both with the true plant in the list and with its genus left out (the true plant unknown, as for most drawings).
Usage: python3 -I composite.py <out_dir>"""
import sys, os, json, random, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'plant_match.py')).read().split('def genus_tokens')[0].replace("OUT = sys.argv[1]\n", '')
G = {'__file__': os.path.join(HERE, 'plant_match.py')}; exec(src, G)
OUT = sys.argv[1]
V, REF, W, sim = G['V'], G['REF'], G['W'], G['sim']
BELOW, ABOVE = ['root', 'stem'], ['arr', 'leaf', 'margin', 'flower', 'fcol', 'fruit']
TOT = sum(W.values())
def part(v, r, keys):
    return sum(W[k] * sim(k, v[k], r[k]) for k in keys)
def best(v, ref):
    s1 = max((part(v, r, BELOW) + part(v, r, ABOVE), r['latin']) for r in ref)
    b = max((part(v, r, BELOW), r['latin']) for r in ref); a = max((part(v, r, ABOVE), r['latin']) for r in ref)
    return s1[0] / TOT, (b[0] + a[0]) / TOT, s1[1], b[1], a[1]
res = {'pages': {}}
for f, v in V.items():
    s1, s2, n1, nb, na = best(v, REF)
    res['pages'][f] = {'s1': round(s1, 3), 's2': round(s2, 3), 'gain': round(s2 - s1, 3), 'single': n1, 'below': nb, 'above': na}
ms1 = [d['s1'] for d in res['pages'].values()]; mg = [d['gain'] for d in res['pages'].values()]
# marginal distribution of codes for the noise
marg = {k: [v[k] for v in V.values()] for k in W}
R = random.Random(5)
def noisy(r, q):
    return {k: (r[k] if R.random() < q else R.choice(marg[k])) for k in W}
def sim_null(q, leave_out, n=2000):
    s1s, gains = [], []
    for _ in range(n):
        r = R.choice(REF); d = noisy(r, q)
        ref = [x for x in REF if x['latin'].split()[0] != r['latin'].split()[0]] if leave_out else REF
        s1, s2, *_ = best(d, ref); s1s.append(s1); gains.append(s2 - s1)
    return st.mean(s1s), gains
calib = {}
for leave_out in (False, True):
    bestq = None
    for q in [i / 20 for i in range(4, 20)]:
        m, g = sim_null(q, leave_out, 600)
        if bestq is None or abs(m - st.mean(ms1)) < abs(bestq[1] - st.mean(ms1)):
            bestq = (q, m)
    q = bestq[0]; m, g = sim_null(q, leave_out, 4000)
    obs = st.mean(mg)
    # sampling distribution of the mean gain over 124 drawings under the null
    means = [st.mean(R.sample(g, len(mg))) for _ in range(4000)]
    calib['leave_out' if leave_out else 'with_true'] = {'q': q, 'null_s1': round(m, 3), 'null_gain_mean': round(st.mean(g), 4),
        'obs_gain_mean': round(obs, 4), 'p_greater': sum(x >= obs for x in means) / len(means),
        'share_gain_ge_0.10_null': round(sum(x >= 0.10 for x in g) / len(g), 3), 'share_gain_ge_0.10_obs': round(sum(x >= 0.10 for x in mg) / len(mg), 3)}
res['calibration'] = calib; res['obs_s1_mean'] = round(st.mean(ms1), 3)
res['top'] = sorted(((f, d) for f, d in res['pages'].items()), key=lambda x: -x[1]['gain'])[:15]
json.dump(res, open(os.path.join(OUT, 'composite.json'), 'w'), indent=1)
print(json.dumps(calib, indent=1)); print('obs s1', res['obs_s1_mean'])
for f, d in res['top'][:12]: print(f, d)
# Does the root go with the rest of the plant? Association between root type and leaf / flower type, in the drawings and in real plants.
import math
from collections import Counter
def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); ab = Counter(pairs)
    return sum(c / n * math.log2((c / n) / ((a[x] / n) * (b[y] / n))) for (x, y), c in ab.items())
def mi_perm(pairs, k=2000):
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; obs = mi(pairs); null = []
    for _ in range(k):
        R.shuffle(ys); null.append(mi(list(zip(xs, ys))))
    return obs, st.mean(null), sum(x >= obs for x in null) / k
assoc = {}
for other in ('leaf', 'flower', 'arr'):
    vo, vn, vp = mi_perm([(v['root'], v[other]) for v in V.values()])
    ro, rn, rp = mi_perm([(r['root'], r[other]) for r in REF])
    assoc[other] = {'drawings': [round(vo, 3), round(vn, 3), vp], 'reference': [round(ro, 3), round(rn, 3), rp]}
res['root_association'] = assoc
json.dump(res, open(os.path.join(OUT, 'composite.json'), 'w'), indent=1)
print(assoc)
# Controls: (1) is the top of the drawing coherent (leaf with flower, arrangement with leaf)? (2) would coding noise alone erase the root link?
ctrl = {}
for a_, b_ in (('leaf', 'flower'), ('arr', 'leaf'), ('margin', 'leaf')):
    vo, vn, vp = mi_perm([(v[a_], v[b_]) for v in V.values()])
    ctrl[f'{a_}-{b_}'] = [round(vo, 3), round(vn, 3), vp]
res['top_coherence'] = ctrl
sim_ps = {}
for q in (calib['with_true']['q'], calib['leave_out']['q']):
    hits = {o: 0 for o in ('leaf', 'flower', 'arr')}
    for _ in range(60):
        d = [noisy(R.choice(REF), q) for _ in range(len(V))]
        for o in hits:
            if mi_perm([(x['root'], x[o]) for x in d], 300)[2] < 0.05:
                hits[o] += 1
    sim_ps[str(q)] = {o: round(h / 60, 2) for o, h in hits.items()}
res['noise_power'] = sim_ps
json.dump(res, open(os.path.join(OUT, 'composite.json'), 'w'), indent=1)
print(ctrl); print(sim_ps)
refc = {}
for a_, b_ in (('leaf', 'flower'), ('arr', 'leaf'), ('margin', 'leaf')):
    ro, rn, rp = mi_perm([(r[a_], r[b_]) for r in REF])
    refc[f'{a_}-{b_}'] = [round(ro, 3), round(rn, 3), rp]
res['top_coherence_reference'] = refc
json.dump(res, open(os.path.join(OUT, 'composite.json'), 'w'), indent=1)
print(refc)
