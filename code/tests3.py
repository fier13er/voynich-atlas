"""New tests for edition 4: counts, same-language/same-scribe comparisons, plant-family permutation test,
line-as-unit test, list-vs-prose comparison, and permutation/bootstrap intervals for key numbers.
Usage: python3 tests3.py <data_dir> <out_dir> <ext_dir>"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT, EXT = sys.argv[1], sys.argv[2], sys.argv[3]
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""').replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
sys.path.insert(0, HERE)
import plants as PL
R = random.Random(7)
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
M = {p['folio']: p['meta'] for p in meta}
SEC = {f: m.get('I', 'T') for f, m in M.items()}

LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
P_tok, T_tok, L_tok = defaultdict(list), defaultdict(list), defaultdict(list)
paras = []            # list of (folio, [lines]) ; line = list of tokens
cur = {}
prev_end = defaultdict(lambda: True)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    f, pos, typ, text = m.group(1), m.group(3), m.group(4), m.group(6)
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if typ == 'L':
        L_tok[f].extend(toks); continue
    if toks:
        T_tok[f].extend(toks)
    if typ == 'P':
        if pos == '@' or prev_end[f]:
            cur[f] = []; paras.append((f, cur[f]))
        prev_end[f] = '<$>' in text
        if toks:
            P_tok[f].extend(toks); cur[f].append(toks)
res = {}
res['counts'] = {'paragraph_tokens': sum(map(len, P_tok.values())), 'all_text_tokens': sum(map(len, T_tok.values())),
                 'label_tokens': sum(map(len, L_tok.values())), 'types_text': len({w for v in T_tok.values() for w in v}),
                 'pages_with_text': len(T_tok), 'paragraphs': len(paras), 'lines': sum(len(l) for _, l in paras)}
print('counts', res['counts'])

def bootstrap(vals_fn, items, reps=1000):
    out = []
    for _ in range(reps):
        s = [items[R.randrange(len(items))] for _ in items]
        out.append(vals_fn(s))
    out.sort()
    return out[int(0.025 * reps)], out[int(0.975 * reps)]

# ---------------------------------------------------------------- page vectors
def vecs(pages):
    df = Counter(w for f in pages for w in set(T_tok[f]))
    N = len(pages); V = {}
    for f in pages:
        c = Counter(T_tok[f])
        v = {w: k * math.log(N / df[w]) for w, k in c.items() if df[w] < N}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        V[f] = {w: x / n for w, x in v.items()}
    return V
def cos(a, b):
    if len(a) > len(b): a, b = b, a
    return sum(x * b.get(w, 0) for w, x in a.items())

text_pages = [f for f in T_tok if len(T_tok[f]) >= 30]
V = vecs(text_pages)
S = {}
for i, a in enumerate(text_pages):
    for b in text_pages[i + 1:]:
        S[(a, b)] = S[(b, a)] = cos(V[a], V[b])

def mean_between(g1, g2):
    v = [S[(a, b)] for a in g1 for b in g2 if a != b]
    return sum(v) / len(v) if v else float('nan')
def mean_within(g):
    v = [S[(a, b)] for i, a in enumerate(g) for b in g[i + 1:]]
    return sum(v) / len(v) if v else float('nan')

# ---------------------------------------------------------------- B. same language / same scribe
def group(sec, lang=None, hand=None):
    return [f for f in text_pages if SEC.get(f) == sec and (lang is None or M[f].get('L') == lang) and (hand is None or M[f].get('H') == hand)]
lang_hand = Counter((SEC.get(f), M[f].get('L'), M[f].get('H')) for f in text_pages)
print('section/lang/hand', sorted(lang_hand.items(), key=lambda x: -x[1])[:20])

def separation(groups, reps=2000):
    """mean within-group similarity minus mean between-group similarity, with a label-permutation p-value"""
    labels = [(f, k) for k, g in enumerate(groups) for f in g]
    def stat(lab):
        by = defaultdict(list)
        for f, k in lab: by[k].append(f)
        w = [S[(a, b)] for g in by.values() for i, a in enumerate(g) for b in g[i + 1:]]
        bt = [S[(a, b)] for i, (a, ka) in enumerate(lab) for (b, kb) in lab[i + 1:] if ka != kb]
        return sum(w) / len(w) - sum(bt) / len(bt)
    obs = stat(labels)
    fs = [f for f, _ in labels]; ks = [k for _, k in labels]
    ge = 0; null = []
    for _ in range(reps):
        R.shuffle(ks); s = stat(list(zip(fs, ks))); null.append(s)
        ge += s >= obs
    return {'obs': obs, 'null_mean': sum(null) / reps, 'p': (ge + 1) / (reps + 1), 'n': [len(g) for g in groups]}

HB, BB, SB = group('H', 'B'), group('B', 'B'), group('S', 'B')
HA, PA = group('H', 'A'), group('P', 'A')
res['same_language'] = {
    'B_groups_n': [len(HB), len(BB), len(SB)],
    'B_sim': {'herbalB_bio': mean_between(HB, BB), 'herbalB_recipes': mean_between(HB, SB), 'bio_recipes': mean_between(BB, SB),
              'within_herbalB': mean_within(HB), 'within_bio': mean_within(BB), 'within_recipes': mean_within(SB)},
    'B_sep_3groups': separation([HB, BB, SB]),
    'B_sep_bio_vs_recipes': separation([BB, SB]),
    'B_sep_herbalB_vs_bio': separation([HB, BB]),
    'A_sim': {'herbalA_pharmaA': mean_between(HA, PA), 'within_herbalA': mean_within(HA), 'within_pharmaA': mean_within(PA)},
    'A_sep_herbal_vs_pharma': separation([HA, PA]),
}
# same scribe (hand) where two sections share a hand
hands = defaultdict(lambda: defaultdict(list))
for f in text_pages:
    hands[M[f].get('H')][SEC.get(f)].append(f)
same_hand = {}
for h, d in hands.items():
    secs = [s for s, g in d.items() if len(g) >= 4]
    if len(secs) >= 2:
        same_hand[h] = {'sections': {s: len(d[s]) for s in secs}, 'sep': separation([d[s] for s in secs], reps=1000)}
res['same_hand'] = same_hand
print('same language', json.dumps(res['same_language'], ensure_ascii=False)[:900])
print('same hand', json.dumps(same_hand, ensure_ascii=False)[:600])

# ---------------------------------------------------------------- C. plant family permutation test
fam_of = {}
for f, (ar, lat, fam, use) in PL.P.items():
    if f in V and SEC.get(f) == 'H':
        fam_of[f] = re.split(r' أو |و(?=ال)', fam)[0]
famc = Counter(fam_of.values())
ids = [f for f in fam_of if famc[fam_of[f]] >= 2]
def fam_stat(lab):
    same = [S[(a, b)] for i, a in enumerate(ids) for b in ids[i + 1:] if lab[a] == lab[b]]
    diff = [S[(a, b)] for i, a in enumerate(ids) for b in ids[i + 1:] if lab[a] != lab[b]]
    return sum(same) / len(same) - sum(diff) / len(diff), len(same)
lab = {f: fam_of[f] for f in ids}
obs, npairs = fam_stat(lab)
strata = defaultdict(list)
for f in ids: strata[M[f].get('L')].append(f)
ge = 0; null = []
for _ in range(5000):
    l2 = {}
    for L, fs in strata.items():
        fl = [lab[f] for f in fs]; R.shuffle(fl); l2.update(zip(fs, fl))
    s, _ = fam_stat(l2); null.append(s); ge += s >= obs
null.sort()
res['family_test'] = {'pages': len(ids), 'families': len({lab[f] for f in ids}), 'same_family_pairs': npairs, 'obs': obs,
                      'null_mean': sum(null) / len(null), 'null_95': null[int(0.95 * len(null))], 'p': (ge + 1) / 5001}
print('family test', res['family_test'])

# ---------------------------------------------------------------- D. line as a unit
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
def mi(pairs):
    c = Counter(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); n = len(pairs)
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
def mi_corrected(pairs, reps=20):
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; base = 0
    for _ in range(reps):
        y2 = ys[:]; R.shuffle(y2); base += mi(list(zip(xs, y2))) / reps
    return mi(pairs) - base
def line_test(lines_by_para):
    within, across = [], []
    for lines in lines_by_para:
        for t in lines:
            within += [(glyphs(a)[-1], glyphs(b)[0]) for a, b in zip(t, t[1:])]
        for t1, t2 in zip(lines, lines[1:]):
            across.append((glyphs(t1[-1])[-1], glyphs(t2[0])[0]))
    k = min(len(within), len(across))
    w_s = R.sample(within, k)
    return {'within': mi_corrected(w_s), 'across': mi_corrected(across), 'n_across': len(across)}
voy_lines = [l for _, l in paras if len(l) >= 2]
res['line_test'] = {'voynich': line_test(voy_lines)}
# start-of-line distribution vs other positions (KL, bits)
def kl(p, q):
    tot_p, tot_q = sum(p.values()), sum(q.values())
    return sum(v / tot_p * math.log2((v / tot_p) / ((q.get(k, 0) + 0.5) / (tot_q + 0.5 * len(p)))) for k, v in p.items())
first_g = Counter(glyphs(t[0])[0] for _, l in paras for t in l)
other_g = Counter(glyphs(w)[0] for _, l in paras for t in l for w in t[1:])
last_g = Counter(glyphs(t[-1])[-1] for _, l in paras for t in l)
oth_last = Counter(glyphs(w)[-1] for _, l in paras for t in l for w in t[:-1])
res['line_edges_voynich'] = {'start_kl': kl(first_g, other_g), 'end_kl': kl(last_g, oth_last)}

# ---------------------------------------------------------------- E. list versus prose (Latin controls)
def latin_words(path, strip_heads=True):
    t = open(path, encoding='utf-8', errors='ignore').read().lower()
    t = re.sub(r'\[[^\]]*\]', ' ', t)
    return re.findall(r'[a-z]+', t)
CORP = {}
CORP['Apicius (recipes)'] = sum((latin_words(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt')) for i in range(1, 6)), [])
CORP['Isidore XVII (plants, entries)'] = latin_words(os.path.join(EXT, 'latlib/isidore/17.txt'))
Y = os.path.join(EXT, 'yale/Corpora/Historical_texts')
CORP['Secretum secretorum (prose treatise)'] = latin_words(os.path.join(Y, 'Secreta_Secretorum_LAT'))
CORP['Adso (prose letter)'] = latin_words(os.path.join(Y, 'Latin_Adso'))
CORP['Albert of Aix (chronicle)'] = latin_words(os.path.join(Y, 'Latin_Aix'))
vA = [w for f in text_pages if M[f].get('L') == 'A' for w in P_tok[f]]
vB = [w for f in text_pages if M[f].get('L') == 'B' for w in P_tok[f]]
CORP['Voynich A'] = vA; CORP['Voynich B'] = vB
_fk = os.path.join(OUT, 'fake_texts.json')
if os.path.exists(_fk):                      # meaningless Voynich-like texts made by tests4.py (part C)
    for _n, _t in json.load(open(_fk)).items():
        CORP[_n] = _t
NTOK = min(5000, min(len(v) for v in CORP.values()))
def order_info(tokens, top=300, reps=5):
    # ties at the cut-off are broken alphabetically: Counter.most_common keeps the EARLIER words on ties,
    # which makes '<o>' commoner late in the text and adds a spurious positive order signal
    voc = {w for w, _ in sorted(Counter(tokens).items(), key=lambda kv: (-kv[1], kv[0]))[:top]}
    seq = [w if w in voc else '<o>' for w in tokens]
    def m(s):
        pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
        return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())
    base = 0
    for _ in range(reps):
        t = seq[:]; R.shuffle(t); base += m(t) / reps
    return m(seq) - base
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def clustering(tokens, P=10, minf=10, reps=5):
    size = len(tokens) // P
    def ent(toks):
        pos = {}
        for i, w in enumerate(toks[:P * size]):
            pos.setdefault(w, Counter())[i // size] += 1
        return pos
    real = ent(tokens); words = [w for w, c in real.items() if sum(c.values()) >= minf]
    rand = Counter()
    for _ in range(reps):
        t = tokens[:]; R.shuffle(t); e = ent(t)
        for w in words: rand[w] += H(e[w]) / reps
    fr = {w: sum(real[w].values()) for w in words}
    return sum(fr[w] * (rand[w] - H(real[w])) for w in words) / max(sum(fr.values()), 1)
lp = {}
for name, toks in CORP.items():
    # five non-overlapping windows when possible -> mean and spread
    wins = [toks[i:i + NTOK] for i in range(0, len(toks) - NTOK + 1, max(NTOK, (len(toks) - NTOK) // 4 or NTOK))][:5]
    oi = [order_info(w) for w in wins]; cl = [clustering(w) for w in wins]
    ttr = [len(set(w)) / len(w) for w in wins]
    rep = [sum(1 for a, b in zip(w, w[1:]) if a == b) / len(w) * 100 for w in wins]
    lp[name] = {'windows': len(wins), 'order_info': [min(oi), sum(oi) / len(oi), max(oi)], 'clustering': [min(cl), sum(cl) / len(cl), max(cl)],
                'ttr': sum(ttr) / len(ttr), 'adjacent_repeat_pct': sum(rep) / len(rep), 'tokens': len(toks)}
    # pseudo-lines of 8 words for the line test
    if not name.startswith('Voynich') and not name.startswith('Fake'):
        pl = [[toks[i:i + 8] for i in range(j, j + 64, 8)] for j in range(0, min(len(toks), 30000) - 64, 64)]
        pl = [[[w for w in line if w] for line in para] for para in pl]
        lt = line_test([para for para in pl if all(para)])
        lp[name]['line_test'] = lt
res['list_vs_prose'] = {'ntok': NTOK, 'texts': lp}
for k, v in lp.items():
    print(f"{k:38s} order {v['order_info'][1]:.3f} [{v['order_info'][0]:.3f},{v['order_info'][2]:.3f}] clust {v['clustering'][1]:.3f} ttr {v['ttr']:.3f} rep {v['adjacent_repeat_pct']:.2f}", v.get('line_test', ''))
print('voynich line test', res['line_test'], res['line_edges_voynich'])

# ---------------------------------------------------------------- F. intervals for key numbers
PF = {'p', 'f', 'cph', 'cfh'}
def has_pf(w): return any(g in PF for g in glyphs(w))
P_items = [(l[0], [w for t in l[1:] for w in t]) for _, l in paras if len(l) >= 2]
def pf_share(items):
    a = sum(1 for first, _ in items for w in first if has_pf(w)) / max(sum(len(first) for first, _ in items), 1)
    b = sum(1 for _, rest in items for w in rest if has_pf(w)) / max(sum(len(rest) for _, rest in items), 1)
    return a / b if b else float('nan')
ratio = pf_share(P_items)
ci = bootstrap(pf_share, P_items, 1000)
# permutation: choose a random line of each paragraph as "first"
null = []
pars_full = [l for _, l in paras if len(l) >= 2]
for _ in range(1000):
    items = []
    for l in pars_full:
        k = R.randrange(len(l)); items.append((l[k], [w for j, t in enumerate(l) if j != k for w in t]))
    null.append(pf_share(items))
res['pf_first_line'] = {'ratio': ratio, 'ci': ci, 'null_mean': sum(null) / len(null), 'null_max': max(null),
                        'p': (sum(1 for x in null if x >= ratio) + 1) / 1001}
# m at line end
lines_all = [t for _, l in paras for t in l]
def m_end(ls): return sum(1 for t in ls if glyphs(t[-1])[-1] == 'm') / len(ls)
def m_elsewhere(ls):
    ws = [w for t in ls for w in t[:-1]]; return sum(1 for w in ws if glyphs(w)[-1] == 'm') / len(ws)
res['m_line_end'] = {'end': m_end(lines_all), 'ci': bootstrap(m_end, lines_all, 1000), 'elsewhere': m_elsewhere(lines_all)}
# zodiac ot/ok
zl = [w for f, ls in L_tok.items() if SEC.get(f) == 'Z' for w in ls]
txt_all = [w for v in T_tok.values() for w in v]
share = sum(1 for w in zl if w[:2] in ('ot', 'ok')) / max(len(zl), 1)   # (a transcription without zodiac labels gives 0)
se = math.sqrt(share * (1 - share) / max(len(zl), 1))
base = sum(1 for w in txt_all if w[:2] in ('ot', 'ok')) / len(txt_all)
zt = [w for f, v in T_tok.items() if SEC.get(f) == 'Z' for w in v]
base_z = sum(1 for w in zt if w[:2] in ('ot', 'ok')) / max(len(zt), 1)
res['zodiac_otok'] = {'share': share, 'ci': [share - 1.96 * se, share + 1.96 * se], 'n': len(zl), 'text_share': base, 'zodiac_text_share': base_z}
# herbal vs pharma similarity CI (section vectors from bootstrapped pages)
def sec_cos(h, p):
    a = Counter(w for f in h for w in T_tok[f]); b = Counter(w for f in p for w in T_tok[f])
    ks = set(a) & set(b)
    return sum(a[k] * b[k] for k in ks) / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())))
Hs = [f for f in text_pages if SEC.get(f) == 'H']; Ps = [f for f in text_pages if SEC.get(f) == 'P']
vals = []
for _ in range(300):
    vals.append(sec_cos([R.choice(Hs) for _ in Hs], [R.choice(Ps) for _ in Ps]))
vals.sort()
res['hp_similarity'] = {'obs': sec_cos(Hs, Ps), 'ci': [vals[7], vals[292]]}
print('pf', res['pf_first_line']); print('m', res['m_line_end']); print('zod', res['zodiac_otok']); print('hp', res['hp_similarity'])

# ---------------------------------------------------------------- G. concordance
conc = defaultdict(Counter)
for f, v in T_tok.items():
    for w in v: conc[w][f] += 1
for f, v in L_tok.items():
    for w in v: conc[w][f] += 1
order = [p['folio'] for p in meta]
pos = {f: i for i, f in enumerate(order)}
json.dump({w: sorted(c.items(), key=lambda x: pos.get(x[0], 999)) for w, c in conc.items()}, open(os.path.join(OUT, 'concordance.json'), 'w'))
json.dump(res, open(os.path.join(OUT, 'tests3.json'), 'w'), ensure_ascii=False, indent=1)
print('saved')
