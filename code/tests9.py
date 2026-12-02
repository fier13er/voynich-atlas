"""Power of the negative tests: how large an effect would each test have found, had it been there?
For each test that found nothing, an effect of known size is planted in the real manuscript, the test is run again,
and the share of runs that detect it (p < 0.05) is recorded. The smallest effect detected in 90% of runs is the
"smallest detectable effect": the test does not say "nothing", it says "nothing larger than this".
 P1 plant families: pages of the same proposed family share extra words (a share of their words drawn from a family pool)
 P2 pharmacy labels: a share of the jar labels also written in the text of a plant page
 P3 zodiac labels: a share of each month's labels repeated, in place, from the previous month
 P4 drawing position: a share of the words in the top third of plant pages drawn from a "flower" pool, bottom third from a "root" pool
Usage: python3 -I tests9.py <data_dir> <out_dir> [sims]"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
DATA, OUT = sys.argv[1:3]
SIMS = int(sys.argv[3]) if len(sys.argv) > 3 else 40
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plants as PL
R = random.Random(9)
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
meta = {p['folio']: p['meta'] for p in json.load(open(os.path.join(OUT, 'page_meta.json')))}
SEC = {f: m.get('I', '?') for f, m in meta.items()}
LANG = {f: m.get('L', '?') for f, m in meta.items()}
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
T_tok, LBL, LINES = defaultdict(list), defaultdict(list), defaultdict(list)
raw_lines = [l.rstrip('\n') for l in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1')]
for raw in raw_lines:
    m = LOC.match(raw)
    if not m:
        continue
    toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
    if m.group(4) == 'L':
        LBL[m.group(1)] += toks
    else:
        T_tok[m.group(1)] += toks
        if m.group(4) == 'P' and toks:
            LINES[m.group(1)].append(toks)
allw = Counter(w for f in T_tok for w in T_tok[f])
res = {'sims': SIMS}
def detect_curve(run_once, sizes):
    out = {}
    for s in sizes:
        hits = sum(1 for _ in range(SIMS) if run_once(s) < 0.05)
        out[str(s)] = hits / SIMS
    smallest = next((s for s in sizes if out[str(s)] >= 0.9), None)
    return {'detection': out, 'smallest_90': smallest}

# ---------------------------------------------------------------- P1 plant families
def vecs(tok, pages):
    df = Counter(w for f in pages for w in set(tok[f])); N = len(pages); V = {}
    for f in pages:
        c = Counter(tok[f]); v = {w: k * math.log(N / df[w]) for w, k in c.items() if df[w] < N}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        V[f] = {w: x / n for w, x in v.items()}
    return V
def cos(a, b):
    if len(a) > len(b): a, b = b, a
    return sum(x * b.get(w, 0) for w, x in a.items())
fam_of = {}
for f, (ar, lat, fam, use) in PL.P.items():
    if len(T_tok.get(f, [])) >= 30 and SEC.get(f) == 'H':
        fam_of[f] = re.split(r' أو |و(?=ال)', fam)[0]
famc = Counter(fam_of.values())
ids = [f for f in fam_of if famc[fam_of[f]] >= 2]
text_pages = [f for f in T_tok if len(T_tok[f]) >= 30]
def fam_p(tok, perms=200):
    V = vecs(tok, text_pages)
    S = {(a, b): cos(V[a], V[b]) for i, a in enumerate(ids) for b in ids[i + 1:]}
    def stat(lab):
        same = [S[(a, b)] for i, a in enumerate(ids) for b in ids[i + 1:] if lab[a] == lab[b]]
        diff = [S[(a, b)] for i, a in enumerate(ids) for b in ids[i + 1:] if lab[a] != lab[b]]
        return sum(same) / len(same) - sum(diff) / len(diff)
    lab = {f: fam_of[f] for f in ids}; obs = stat(lab)
    strata = defaultdict(list)
    for f in ids:
        strata[LANG.get(f)].append(f)
    ge = 0
    for _ in range(perms):
        l2 = {}
        for L, fs in strata.items():
            fl = [lab[f] for f in fs]; R.shuffle(fl); l2.update(zip(fs, fl))
        ge += stat(l2) >= obs
    return (ge + 1) / (perms + 1)
res['P1_observed_p'] = fam_p(T_tok)
def p1(share):
    tok = {f: list(v) for f, v in T_tok.items()}
    pools = {fam: R.sample([w for w, c in allw.items() if 2 <= c <= 20], 12) for fam in set(fam_of.values())}
    for f in ids:
        t = tok[f]
        for i in range(len(t)):
            if R.random() < share:
                t[i] = R.choice(pools[fam_of[f]])
    return fam_p(tok)
res['P1_families'] = {'pages': len(ids), 'families': len({fam_of[f] for f in ids}), **detect_curve(p1, [0.02, 0.05, 0.1, 0.15, 0.2])}
print('P1', res['P1_families'], flush=True)

# ---------------------------------------------------------------- P2 pharmacy labels in plant text
# the test of chapter 5, exactly: rare labels (5 glyphs or more, at most 15 times in the text) against rare words of the
# same length and frequency band taken from the biological section
herb = [f for f in T_tok if SEC.get(f) == 'H']
herb_words = Counter(w for f in herb for w in T_tok[f])
plab = sorted({w for f, ls in LBL.items() if SEC.get(f) == 'P' for w in ls if len(w) >= 5 and allw[w] <= 15})
bio_rare = sorted({w for f in T_tok if SEC.get(f) == 'B' for w in T_tok[f] if len(w) >= 5 and 1 <= allw[w] <= 15})
def p2_stat(hw, labs):
    a = sum(1 for w in labs if hw[w] > 0) / len(labs)
    null = []
    for _ in range(300):
        smp = R.sample(bio_rare, len(labs)); null.append(sum(1 for w in smp if hw[w] > 0) / len(smp))
    return (sum(1 for x in null if x >= a) + 1) / 301
res['P2_observed_p'] = p2_stat(herb_words, plab)
res['P2_observed'] = {'labels_in_herb': sum(1 for w in plab if herb_words[w] > 0) / len(plab),
                      'bio_in_herb': sum(1 for w in bio_rare if herb_words[w] > 0) / len(bio_rare)}
def p2(share):
    hw = Counter(herb_words)
    for w in plab:
        if R.random() < share:
            hw[w] += 1
    return p2_stat(hw, plab)
res['P2_jar_labels'] = {'labels': len(plab), **detect_curve(p2, [0.02, 0.05, 0.1, 0.15, 0.2, 0.3])}
print('P2', res['P2_observed_p'], res['P2_observed'], res['P2_jar_labels'], flush=True)

# ---------------------------------------------------------------- P3 zodiac labels from month to month
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1]
def sim(a, b):
    return 1 - lev(a, b) / max(len(a), len(b), 1)
ZP = ['f70v2', 'f71r', 'f71v', 'f72r1', 'f72r2', 'f72r3', 'f72v3', 'f72v2', 'f72v1', 'f73r', 'f73v']
rings = defaultdict(list)
for raw in raw_lines:
    m = LOC.match(raw)
    if not m or m.group(1) not in ZP:
        continue
    f, typ = m.group(1), m.group(4)
    toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
    if typ == 'L' and toks:
        if not rings[f] or rings[f][-1] is None:
            rings[f] = [x for x in rings[f] if x is not None] + [[]]
        rings[f][-1].append(toks[0])
    elif typ != 'L' and rings[f] and rings[f][-1] is not None:
        rings[f].append(None)
rings = {f: [r for r in rs if r] for f, rs in rings.items()}
zp = [f for f in ZP if rings.get(f)]
cons = list(zip(zp, zp[1:]))
def aligned(rg):
    tot = n = 0
    for p, q in cons:
        for k in range(min(len(rg[p]), len(rg[q]))):
            a, b = rg[p][k], rg[q][k]
            if len(a) < 3 or len(b) < 3:
                continue
            for i, w in enumerate(a):
                j = round(i / max(len(a) - 1, 1) * (len(b) - 1)); tot += sim(w, b[j]); n += 1
    return tot / max(n, 1)
def p3_p(rg, reps=200):
    obs = aligned(rg); ge = 0
    for _ in range(reps):
        r2 = {f: [R.sample(r, len(r)) for r in rs] for f, rs in rg.items()}
        ge += aligned(r2) >= obs
    return (ge + 1) / (reps + 1)
res['P3_observed_p'] = p3_p(rings)
def p3(share):
    rg = {f: [list(r) for r in rs] for f, rs in rings.items()}
    for p, q in cons:
        for k in range(min(len(rg[p]), len(rg[q]))):
            a, b = rg[p][k], rg[q][k]
            for i in range(len(b)):
                if R.random() < share:
                    j = round(i / max(len(b) - 1, 1) * (len(a) - 1)); b[i] = a[j]
    return p3_p(rg)
res['P3_zodiac'] = {'pages': len(zp), **detect_curve(p3, [0.02, 0.05, 0.1, 0.15, 0.2])}
print('P3', res['P3_zodiac'], flush=True)

# ---------------------------------------------------------------- P4 words near the flower and near the root
MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for g in MULTI:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out
def js(c1, c2):
    t1, t2 = sum(c1.values()), sum(c2.values()); d = 0
    for k in set(c1) | set(c2):
        p, q = c1.get(k, 0) / t1, c2.get(k, 0) / t2; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2
plant_pages = [f for f in LINES if SEC.get(f) == 'H' and len(LINES[f]) >= 6]
def feats(t):
    out = []
    for w in t:
        g = glyphs(w); out += [g[-1], '^' + g[0]]
    return out
def tb(lines_of, pages, perm=False):
    top, bot = Counter(), Counter()
    for f in pages:
        ls = [t[1:] for t in lines_of[f] if len(t) > 1]
        if len(ls) < 6:
            continue
        if perm:
            ls = ls[:]; R.shuffle(ls)
        k = len(ls) // 3
        for t in ls[:k]:
            top.update(feats(t))
        for t in ls[-k:]:
            bot.update(feats(t))
    return js(top, bot)
def ratio(lines_of, pages, reps=40):
    null = sum(tb(lines_of, pages, True) for _ in range(reps)) / reps
    return tb(lines_of, pages) / null
base_ratio = ratio(LINES, plant_pages)
boot = sorted(ratio(LINES, [R.choice(plant_pages) for _ in plant_pages], 20) for _ in range(60))
T95 = boot[int(0.95 * len(boot))]
res['P4_base'] = {'plant_ratio': base_ratio, 'bootstrap_95': T95}
def p4(share):
    flower = R.sample([w for w, c in allw.items() if 3 <= c <= 30], 15); root = R.sample([w for w, c in allw.items() if 3 <= c <= 30], 15)
    L2 = {}
    for f in plant_pages:
        ls = [list(t) for t in LINES[f]]; k = len(ls) // 3
        for li, t in enumerate(ls):
            pool = flower if li < k else root if li >= len(ls) - k else None
            if pool:
                for i in range(1, len(t)):
                    if R.random() < share:
                        t[i] = R.choice(pool)
        L2[f] = ls
    return 0.0 if ratio(L2, plant_pages, 20) > T95 else 1.0
res['P4_drawing_position'] = {'pages': len(plant_pages), **detect_curve(p4, [0.02, 0.05, 0.1, 0.2])}
print('P4', res['P4_drawing_position'], res['P4_base'], flush=True)
json.dump(res, open(os.path.join(OUT, 'tests9.json'), 'w'), indent=1)
print('saved')
