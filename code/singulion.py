"""Were the bifolia written as separate units (singulions, Layfield and Davis 2026) or in the order of nested quires?
If a bifolium was written as one unit, its two conjugate leaves were written one after the other and should be more alike
(vocabulary, Currier language, scribe) than two leaves that lie next to each other in the binding but belong to different
bifolia. If the text was written after the quires were nested, the neighbours should be the more alike.
Central bifolia (whose conjugate leaves are also neighbours) are left out. Every section is reported, the herbal included.
Usage: python3 -I singulion.py <data_dir> <zl_file> <out_dir>"""
import sys, os, re, json, random, math
from collections import Counter, defaultdict
D, ZLF, OUT = sys.argv[1:4]
H = {}
for ln in open(ZLF, encoding='latin-1'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', ln)
    if m:
        H[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
tok = defaultdict(list)
for ln in open(os.path.join(D, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = re.match(r'^<(f\w+)\.[^,]+,[@+*=&~](\w)\w*;H>\s*(.*)$', ln.rstrip('\n'))
    if m and m.group(2) == 'P':
        t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*?]', '', m.group(3))
        tok[m.group(1)] += [w for w in re.split(r'[.,\s=\-]+', t) if re.fullmatch(r'[a-z]+', w)]
leaf = defaultdict(lambda: {'pages': [], 'tok': []})
for f, h in H.items():
    if 'Q' in h and 'F' in h:
        k = (h['Q'], h['F']); L = leaf[k]; L['pages'].append(f); L['tok'] += tok.get(f, [])
        L['B'] = h.get('B'); L['I'] = L.get('I') or h.get('I'); L['L'] = L.get('L') or h.get('L'); L['H'] = L.get('H') or h.get('H')
leaves = {k: v for k, v in leaf.items() if len(v['tok']) >= 40}
vocab = [w for w, c in Counter(w for v in leaves.values() for w in v['tok']).items() if c >= 3]
df = Counter(w for v in leaves.values() for w in set(v['tok']) if w in set(vocab))
N = len(leaves)
def vec(v):
    c = Counter(w for w in v['tok'] if w in df); x = {w: n * math.log(N / (1 + df[w])) for w, n in c.items()}
    s = math.sqrt(sum(a * a for a in x.values())) or 1; return {w: a / s for w, a in x.items()}
V = {k: vec(v) for k, v in leaves.items()}
def cos(a, b): return sum(V[a][w] * V[b].get(w, 0) for w in V[a])
# leaf order inside each quire follows the ZL leaf letters (a, b, c, ... from the outside in, then the second half)
byq = defaultdict(list)
for (q, f) in leaves: byq[q].append(f)
pages_order = {}
for f, h in H.items():
    if 'Q' in h and 'F' in h: pages_order.setdefault((h['Q'], h['F']), f)
def folnum(f):
    m = re.match(r'f(\d+)', f); return int(m.group(1))
conj, neigh = [], []
for q, fs in byq.items():
    fs = sorted(fs, key=lambda x: folnum(pages_order[(q, x)]))
    bif = defaultdict(list)
    for x in fs: bif[leaves[(q, x)]['B']].append(x)
    pos = {x: i for i, x in enumerate(fs)}
    central = {b for b, xs in bif.items() if len(xs) == 2 and abs(pos[xs[0]] - pos[xs[1]]) == 1}
    for b, xs in bif.items():
        if len(xs) == 2 and b not in central: conj.append(((q, xs[0]), (q, xs[1])))
    for a, b in zip(fs, fs[1:]):
        if leaves[(q, a)]['B'] != leaves[(q, b)]['B']: neigh.append(((q, a), (q, b)))
def stats(pairs):
    s = [cos(a, b) for a, b in pairs]
    lang = [leaves[a]['L'] == leaves[b]['L'] for a, b in pairs if leaves[a]['L'] and leaves[b]['L']]
    hand = [leaves[a]['H'] == leaves[b]['H'] for a, b in pairs if leaves[a]['H'] and leaves[b]['H']]
    return {'pairs': len(pairs), 'similarity': round(sum(s) / len(s), 4) if s else None,
            'same_language': round(sum(lang) / len(lang), 3) if lang else None, 'same_scribe': round(sum(hand) / len(hand), 3) if hand else None}
R = random.Random(9)
def perm_p(A, B, k=20000):
    a = [cos(x, y) for x, y in A]; b = [cos(x, y) for x, y in B]; obs = sum(a) / len(a) - sum(b) / len(b); pool = a + b; n = len(a); c = 0
    for _ in range(k):
        R.shuffle(pool)
        if sum(pool[:n]) / n - sum(pool[n:]) / len(b) >= obs: c += 1
    return round(obs, 4), c / k
res = {'leaves': N, 'all': {'conjugate': stats(conj), 'neighbours': stats(neigh)}}
res['all']['diff_conj_minus_neigh'], res['all']['p_conj_greater'] = perm_p(conj, neigh)
for sec in ('H', 'B', 'S', 'P'):
    c = [p for p in conj if leaves[p[0]]['I'] == sec and leaves[p[1]]['I'] == sec]
    n = [p for p in neigh if leaves[p[0]]['I'] == sec and leaves[p[1]]['I'] == sec]
    if len(c) >= 3 and len(n) >= 3:
        d, p = perm_p(c, n)
        res[sec] = {'conjugate': stats(c), 'neighbours': stats(n), 'diff': d, 'p_conj_greater': p}
json.dump(res, open(os.path.join(OUT, 'singulion.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
# the same comparison with neighbours of the same language and scribe only (is it more than "same scribe"?)
same = [p for p in neigh if leaves[p[0]]['L'] == leaves[p[1]]['L'] and leaves[p[0]]['H'] == leaves[p[1]]['H']]
d, p = perm_p(conj, same)
res['vs_same_hand_neighbours'] = {'neighbours': stats(same), 'diff': d, 'p_conj_greater': p}
cH = [x for x in conj if leaves[x[0]]['I'] == 'H' == leaves[x[1]]['I']]; sH = [x for x in same if leaves[x[0]]['I'] == 'H' == leaves[x[1]]['I']]
d, p = perm_p(cH, sH)
res['vs_same_hand_neighbours_H'] = {'neighbours': stats(sH), 'diff': d, 'p_conj_greater': p}
json.dump(res, open(os.path.join(OUT, 'singulion.json'), 'w'), indent=1)
print(res['vs_same_hand_neighbours']); print(res['vs_same_hand_neighbours_H'])
