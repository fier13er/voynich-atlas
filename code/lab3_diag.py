import sys, os, json, math, random, glob, time
from collections import Counter, defaultdict
sys.argv = ['lab3.py', 'data', 'out', 'ext', 'ext4', sys.argv[1] if len(sys.argv) > 1 else '100000', 'NONE']
G = {'__name__': 'lab3', '__file__': 'work/lab3.py'}
exec(open('work/lab3.py').read(), G)
lat = G['lang_words']('Latin'); L = G['LM'](lat); units, uf = G['units_for'](lat)
src = G['letters_of'](open(glob.glob('ext/latlib/isidore/17*')[0], encoding='utf-8', errors='ignore').read())
s = ''.join(src); A, B = G['A'], G['B']
rr = random.Random(77); toks = list(s)
tf = Counter(toks); vf = Counter(A + B)
pool = [w for w, c in vf.most_common()][:int(os.environ.get('HPOOL', '150'))]
need = {t: c / len(toks) for t, c in tf.items()}; have = Counter(); H = defaultdict(list); vt = sum(vf.values())
lets = [t for t, _ in tf.most_common()]
for w, t in zip(pool, lets):
    H[t].append(w); have[t] += vf[w] / vt
for w in pool[len(lets):]:
    t = max(need, key=lambda t_: need[t_] - have[t_]); H[t].append(w); have[t] += vf[w] / vt
inv = {w: t for t, ws in H.items() for w in ws}
print('letters', len(tf), 'with homophones', len(H), 'pool', len(pool), 'text', len(toks))
print({t: len(H[t]) for t in sorted(H, key=lambda t: -tf[t])})
enc = [rr.choices(H[t], weights=[vf[w] for w in H[t]])[0] if H.get(t) else 'o' for t in toks]
half = len(toks) // 2; cA = enc[:half]
missing = [t for t in tf if t not in H]; print('letters without homophone', missing, sum(tf[t] for t in missing) / len(toks))
def score(key, seq):
    st = ''.join(key.get(w, '?') for w in seq)
    t = 0; h = ''
    for ch in st:
        if ch == '?': h = ''; continue
        t += L.lp(h, ch); h = (h + ch)[-2:]
    return t / len(st)
true_key = {w: inv.get(w, '?') for w in set(cA)}
print('true key score', round(L.score(G['decode'](cA, true_key)), 4))
t0 = time.time()
k = G['solve_best'](cA, L, units, uf, int(sys.argv[5]), 0)
print('solved score', round(L.score(G['decode'](cA, k)), 4), 'acc by tokens', sum(1 for w in cA if k.get(w) == inv.get(w)) / len(cA), round(time.time() - t0))
top = Counter(cA).most_common(25)
print([(w, inv.get(w), k.get(w)) for w, _ in top])
print(''.join(k.get(w, '?') for w in cA[:120]))
print(''.join(inv.get(w, '?') for w in cA[:120]))
