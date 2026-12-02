"""A language derived from the manuscript itself.
Every Voynich word is cut into a prefix, a root and a suffix by the twelve-slot order of chapter 15 (the cut points are chosen by
minimum description length); a word that breaks the order is read as two words written together. So every word of the manuscript
gets an analysis, and every morpheme gets a "meaning" of the only kind the data can give: where it is used (section, Currier
language, place in the line) and what it combines with.
Then the derived language is tested, as any proposed language should be:
 T1 generalisation: morphemes learned on half of the pages analyse the words of the other half (and of meaningless text?)
 T2 meaning:   does the root of a word tell the topic (section) of an unseen page better than its suffix, as in natural languages,
               where roots carry the subject and endings carry the grammar? The same test on five Latin texts of five subjects.
 T3 grammar:   does the suffix of a word depend on the prefix of the next one (agreement), beyond chance?
Writes out/tests8.json and out/voynich_lexicon.csv (every word type with its analysis).
Usage: python3 -I tests8.py <data_dir> <out_dir> <ext_dir> <zl_file>"""
import sys, os, re, json, math, random, csv
from collections import Counter, defaultdict
DATA, OUT, EXT, ZLF = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(8)
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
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
ZH = {}
for l in open(ZLF, encoding='utf-8', errors='ignore'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', l)
    if m:
        ZH[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
meta = {p['folio']: p['meta'] for p in json.load(open(os.path.join(OUT, 'page_meta.json')))}
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
LINES = defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        t = [x for x in VA['clean_voynich'](m.group(6)) if VA['valid'](x)]
        if t:
            LINES[m.group(1)].append(t)
SEC = {f: meta.get(f, {}).get('I', ZH.get(f, {}).get('I', '?')) for f in LINES}
LANG = {f: meta.get(f, {}).get('L', '?') for f in LINES}
slots = json.load(open(os.path.join(OUT, 'tests6.json')))['slots']['voynich']['slots']
SL = {g: int(v) for g, v in slots.items()}

def runs_ok(gs):
    return all(SL.get(a, 99) < SL.get(b, -1) for a, b in zip(gs, gs[1:]))
def pieces(w):
    """Split a word into pieces that each follow the slot order (a word that breaks the order = several words written together)."""
    gs = glyphs(w); out = [[gs[0]]]
    for a, b in zip(gs, gs[1:]):
        if SL.get(a, 99) < SL.get(b, -1) or (a == b and a in ('e', 'i')):   # repeated e/i (ee, ii) stay together
            out[-1].append(b)
        else:
            out.append([b])
    return out
def cut(gs, a, b):
    v = [SL.get(g, (a + b) // 2) for g in gs]          # a rare glyph without a slot is read as part of the root
    pre = [g for g, x in zip(gs, v) if x < a]
    suf = [g for g, x in zip(gs, v) if x >= b]
    root = [g for g, x in zip(gs, v) if a <= x < b]
    if not root and gs:                       # keep a word that has only affixes readable: its longest part is the root
        if len(suf) >= len(pre) and suf:
            root, suf = suf[:1], suf[1:]
        elif pre:
            root, pre = pre[-1:], pre[:-1]
    return ''.join(pre), ''.join(root), ''.join(suf)
all_tok = [w for f in LINES for l in LINES[f] for w in l]
def mdl(a, b, toks):
    lex = defaultdict(Counter)
    for w in toks:
        for pc in pieces(w):
            p, r, s = cut(pc, a, b)
            lex['p'][p] += 1; lex['r'][r] += 1; lex['s'][s] += 1
    cost = 0
    for k, c in lex.items():
        n = sum(c.values())
        cost += sum(len(m) + 1 for m in c) * 5                     # each morpheme in the dictionary costs its letters
        cost += -sum(v * math.log2(v / n) for v in c.values())     # and each use costs its surprise
    return cost
best = min(((mdl(a, b, all_tok[:15000]), a, b) for a in range(1, 7) for b in range(a + 1, 12)))
_, A_, B_ = best
print('cut points', A_, B_, flush=True)

def analyse(w):
    return [cut(pc, A_, B_) for pc in pieces(w)]
# ---------------------------------------------------------------- the lexicon with distributional meanings
tok_info = []      # (word, folio, line position)
for f, ls in LINES.items():
    for l in ls:
        for k, w in enumerate(l):
            tok_info.append((w, f, 'b' if k == 0 else 'e' if k == len(l) - 1 else 'm'))
secN = Counter(SEC[f] for _, f, _ in tok_info); N = len(tok_info)
langN = Counter(LANG[f] for _, f, _ in tok_info)
posN = Counter(p for _, _, p in tok_info)
M = {'p': defaultdict(lambda: {'n': 0, 'sec': Counter(), 'lang': Counter(), 'pos': Counter(), 'words': set()}),
     'r': defaultdict(lambda: {'n': 0, 'sec': Counter(), 'lang': Counter(), 'pos': Counter(), 'words': set()}),
     's': defaultdict(lambda: {'n': 0, 'sec': Counter(), 'lang': Counter(), 'pos': Counter(), 'words': set()})}
for w, f, pos in tok_info:
    for p, r, s in analyse(w):
        for k, m in (('p', p), ('r', r), ('s', s)):
            d = M[k][m]; d['n'] += 1; d['sec'][SEC[f]] += 1; d['lang'][LANG[f]] += 1; d['pos'][pos] += 1; d['words'].add(w)
SECNAME = {'H': 'النبات', 'B': 'الحمّامات والجسم', 'S': 'الوصفات', 'P': 'الصيدلة', 'Z': 'الأبراج', 'A': 'الفلك', 'C': 'الكون', 'T': 'النص'}
def field(d):
    """The section where this morpheme is most over-represented, if clearly so (binomial z > 3); also observed/expected there."""
    bestz, bests, beste = 0, None, 1.0
    for s_, c in d['sec'].items():
        p0 = secN[s_] / N; e = d['n'] * p0
        z = (c - e) / math.sqrt(max(e * (1 - p0), 1e-9))
        if z > bestz:
            bestz, bests, beste = z, s_, c / e if e else 0
    return (bests, bestz, beste) if bestz > 3 else (None, bestz, beste)
def lang_pref(d):
    a, b = d['lang']['A'], d['lang']['B']
    if a + b < 8:
        return None
    ra = a / langN['A']; rb = b / langN['B']
    return 'A' if ra > 3 * rb else 'B' if rb > 3 * ra else None
def pos_pref(d):
    if d['n'] < 15:
        return None
    for p in ('b', 'e'):
        if d['pos'][p] / d['n'] > 2.2 * posN[p] / N:
            return p
    return None
lexicon = {}
for k in 'prs':
    for m, d in M[k].items():
        fs, z, oe = field(d)
        lexicon[(k, m)] = {'n': d['n'], 'types': len(d['words']), 'field': fs, 'z': round(z, 1), 'oe': round(oe, 2), 'lang': lang_pref(d), 'pos': pos_pref(d)}
def gloss(k, m):
    if not m:
        return ''
    e = lexicon[(k, m)]
    bits = []
    if e['field']:
        bits.append('حقل ' + SECNAME.get(e['field'], e['field']))
    if e['lang']:
        bits.append('لغة ' + e['lang'])
    if e['pos']:
        bits.append('أول السطر' if e['pos'] == 'b' else 'آخر السطر')
    return '، '.join(bits) or 'عام'
wc = Counter(all_tok)
with open(os.path.join(OUT, 'voynich_lexicon.csv'), 'w', newline='', encoding='utf-8') as fh:
    wr = csv.writer(fh)
    wr.writerow(['word', 'count', 'analysis', 'prefix', 'root', 'suffix', 'root_field', 'gloss'])
    for w, c in wc.most_common():
        an = analyse(w)
        wr.writerow([w, c, ' + '.join('-'.join(x for x in t if x) for t in an), '|'.join(t[0] for t in an), '|'.join(t[1] for t in an),
                     '|'.join(t[2] for t in an), '|'.join(SECNAME.get(lexicon[('r', t[1])]['field'], '') or '' for t in an),
                     ' ; '.join(f"[{t[0] or '-'}: {gloss('p', t[0]) or '-'}] [{t[1]}: {gloss('r', t[1])}] [{t[2] or '-'}: {gloss('s', t[2]) or '-'}]" for t in an)])
res = {'cut_points': [A_, B_], 'n_word_types': len(wc), 'n_tokens': len(all_tok),
       'single_word_share': sum(c for w, c in wc.items() if len(pieces(w)) == 1) / len(all_tok),
       'two_piece_share': sum(c for w, c in wc.items() if len(pieces(w)) == 2) / len(all_tok),
       'n_prefixes': len(M['p']), 'n_roots': len(M['r']), 'n_suffixes': len(M['s']),
       'top': {k: [[m, lexicon[(k, m)]['n'], lexicon[(k, m)]['types'], lexicon[(k, m)]['field'], lexicon[(k, m)]['z'], lexicon[(k, m)]['lang'], lexicon[(k, m)]['pos'], lexicon[(k, m)]['oe']]
                   for m, _ in sorted(((m, d['n']) for m, d in M[k].items()), key=lambda x: -x[1])[:25]] for k in 'prs'},
       'roots_with_field': sum(1 for (k, m), e in lexicon.items() if k == 'r' and e['field']),
       'root_token_share_with_field': sum(e['n'] for (k, m), e in lexicon.items() if k == 'r' and e['field']) / sum(e['n'] for (k, m), e in lexicon.items() if k == 'r'),
       'field_oe_median': sorted(e['oe'] for (k, m), e in lexicon.items() if k == 'r' and e['field'])[len([1 for (k, m), e in lexicon.items() if k == 'r' and e['field']]) // 2],
       'examples': [[w, ' + '.join('-'.join(x for x in t if x) for t in analyse(w)),
                     ' ; '.join(f"{t[0] or '-'} | {t[1]} ({gloss('r', t[1])}) | {t[2] or '-'}" for t in analyse(w))] for w, _ in wc.most_common(40)]}
print('lexicon', res['n_prefixes'], res['n_roots'], res['n_suffixes'], 'single', round(res['single_word_share'], 3), flush=True)

# ---------------------------------------------------------------- T1 generalisation
pages = sorted(LINES)
half = {f: i % 2 for i, f in enumerate(pages)}
def lex_of(toks):
    L = {'p': set(), 'r': set(), 's': set()}
    for w in toks:
        for p, r, s in analyse(w):
            L['p'].add(p); L['r'].add(r); L['s'].add(s)
    return L
trainA = [w for f in pages if half[f] == 0 for l in LINES[f] for w in l]
testB = [w for f in pages if half[f] == 1 for l in LINES[f] for w in l]
LA = lex_of(trainA)
def coverage(toks, L):
    ok = sum(1 for w in toks if all(p in L['p'] and r in L['r'] and s in L['s'] for p, r, s in analyse(w)))
    return ok / len(toks)
known_words = sum(1 for w in testB if w in set(trainA)) / len(testB)
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
fake = [''.join(UNM.get(c, c) for c in w) for w in json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish']][:len(testB)]
res['T1'] = {'half_B_words_seen_in_A': known_words, 'half_B_analysed_with_A_morphemes': coverage(testB, LA),
             'fake_analysed_with_A_morphemes': coverage(fake, LA)}
print('T1', res['T1'], flush=True)

# ---------------------------------------------------------------- T2 meaning: what tells the topic of an unseen page?
def nb_accuracy(items, feat, labels_ok):
    """items: (label, train?, tokens). Multinomial naive Bayes on the chosen feature; accuracy on the test items."""
    cnt = defaultdict(Counter); prior = Counter()
    for lab, tr, toks in items:
        if tr:
            prior[lab] += 1
            cnt[lab].update(feat(w) for w in toks)
    V = len({x for c in cnt.values() for x in c})
    labs = [l for l in prior if l in labels_ok]
    ok = n = 0
    for lab, tr, toks in items:
        if tr or lab not in labs:
            continue
        sc = {}
        for l in labs:
            tot = sum(cnt[l].values())
            sc[l] = math.log(prior[l]) + sum(math.log((cnt[l][feat(w)] + 0.5) / (tot + 0.5 * V)) for w in toks)
        ok += max(sc, key=sc.get) == lab; n += 1
    return ok / max(1, n), n
def feats_v():
    first = lambda w: analyse(w)[0]
    return {'whole word': lambda w: w, 'root': lambda w: first(w)[1], 'suffix': lambda w: first(w)[2], 'prefix': lambda w: first(w)[0]}
items = [(SEC[f], half[f] == 0, [w for l in LINES[f] for w in l]) for f in pages if SEC[f] in ('H', 'B', 'S', 'P') and len([w for l in LINES[f] for w in l]) >= 30]
base = max(Counter(l for l, tr, _ in items if not tr).values()) / sum(1 for _, tr, _ in items if not tr)
T2 = {'voynich_sections': {k: nb_accuracy(items, fn, {'H', 'B', 'S', 'P'})[0] for k, fn in feats_v().items()}, 'voynich_baseline': base}
# controls: is the slot root special, or would any trimming of the word do as well?
ctl = {'word minus its last glyph': lambda w: ''.join(glyphs(w)[:-1]) or w, 'word minus its first glyph': lambda w: ''.join(glyphs(w)[1:]) or w,
       'first three glyphs': lambda w: ''.join(glyphs(w)[:3]), 'last three glyphs': lambda w: ''.join(glyphs(w)[-3:])}
T2['voynich_sections_controls'] = {k: nb_accuracy(items, fn, {'H', 'B', 'S', 'P'})[0] for k, fn in ctl.items()}
# within Currier language B only (herbal B, biological, recipes): topic without the dialect difference
itB = [x for x, f in zip(items, [f for f in pages if SEC[f] in ('H', 'B', 'S', 'P') and len([w for l in LINES[f] for w in l]) >= 30]) if LANG[f] == 'B']
T2['voynich_language_B_only'] = {k: nb_accuracy(itB, fn, {'H', 'B', 'S'})[0] for k, fn in feats_v().items()}
T2['voynich_language_B_only_controls'] = {k: nb_accuracy(itB, fn, {'H', 'B', 'S'})[0] for k, fn in ctl.items()}
T2['voynich_language_B_baseline'] = max(Counter(l for l, tr, _ in itB if not tr).values()) / max(1, sum(1 for _, tr, _ in itB if not tr))
# which part tells the Currier language (the "dialect")?
itL = [(LANG[f], half[f] == 0, [w for l in LINES[f] for w in l]) for f in pages if LANG[f] in ('A', 'B') and len([w for l in LINES[f] for w in l]) >= 30]
T2['voynich_currier_language'] = {k: nb_accuracy(itL, fn, {'A', 'B'})[0] for k, fn in feats_v().items()}
# the same in Latin: five texts of five subjects cut into "pages" of 250 words; root = word without its last two letters
def latin_words(path):
    t = open(path, encoding='utf-8', errors='ignore').read().lower()
    return re.findall(r'[a-z]+', re.sub(r'\[[^\]]*\]', ' ', t))
Y = os.path.join(EXT, 'yale/Corpora/Historical_texts')
LAT = {'recipes (Apicius)': sum((latin_words(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt')) for i in range(1, 6)), []),
       'plants (Isidore XVII)': latin_words(os.path.join(EXT, 'latlib/isidore/17.txt')),
       'stones (Isidore XVI)': latin_words(os.path.join(EXT, 'latlib/isidore/16.txt')),
       'treatise (Secretum)': latin_words(os.path.join(Y, 'Secreta_Secretorum_LAT')),
       'chronicle (Albert of Aix)': latin_words(os.path.join(Y, 'Latin_Aix'))}
lit = []
for lab, ws in LAT.items():
    for k in range(0, min(len(ws), 250 * 40) - 250, 250):
        lit.append((lab, (k // 250) % 2 == 0, ws[k:k + 250]))
lf = {'whole word': lambda w: w, 'root': lambda w: w[:-2] if len(w) > 3 else w, 'suffix': lambda w: w[-2:] if len(w) > 3 else '#', 'prefix': lambda w: w[:2]}
T2['latin_subjects'] = {k: nb_accuracy(lit, fn, set(LAT))[0] for k, fn in lf.items()}
T2['latin_baseline'] = 1 / len(LAT)
QU = {f: ZH.get(f, {}).get('Q', '?') for f in pages}
def nb_lqo(items_q, feat, labels_ok):
    """Leave one quire out: train on all other quires, test on the pages of the quire left out; pooled accuracy."""
    ok = n = 0
    for q in sorted({q for _, q, _ in items_q}):
        its = [(lab, qq != q, toks) for lab, qq, toks in items_q]
        if not any(not tr for _, tr, _ in its):
            continue
        a, m = nb_accuracy(its, feat, labels_ok)
        ok += a * m; n += m
    return ok / max(1, n)
fol = [f for f in pages if SEC[f] in ('H', 'B', 'S', 'P') and len([w for l in LINES[f] for w in l]) >= 30]
itq = [(SEC[f], QU[f], [w for l in LINES[f] for w in l]) for f in fol]
itqB = [(SEC[f], QU[f], [w for l in LINES[f] for w in l]) for f in fol if LANG[f] == 'B']
# equal numbers of values: a random grouping of whole words into as many classes as there are roots (or suffixes)
vocab = sorted({w for _, _, t in itq for w in t})
nroot = len({analyse(w)[0][1] for w in vocab}); nsuf = len({analyse(w)[0][2] for w in vocab}); npre = len({analyse(w)[0][0] for w in vocab})
rnd = random.Random(16)
def hashed(K):
    mp = {w: rnd.randrange(K) for w in vocab}
    return lambda w: mp.get(w, 0)
EQN = 10        # ten different random groupings; their average is reported
eqs = {'random classes, as many as the roots': [hashed(nroot) for _ in range(EQN)], 'random classes, as many as the suffixes': [hashed(nsuf) for _ in range(EQN)]}
eq = {k: v[0] for k, v in eqs.items()}
T2['n_values'] = {'root': nroot, 'suffix': nsuf, 'prefix': npre, 'whole word': len(vocab)}
allf = dict(feats_v()); allf.update(ctl)
T2['lqo_sections'] = {k: nb_lqo(itq, fn, {'H', 'B', 'S', 'P'}) for k, fn in allf.items()}
T2['lqo_language_B_only'] = {k: nb_lqo(itqB, fn, {'H', 'B', 'S'}) for k, fn in allf.items()}
for k, fns in eqs.items():
    T2['lqo_sections'][k] = sum(nb_lqo(itq, fn, {'H', 'B', 'S', 'P'}) for fn in fns) / EQN
    T2['lqo_language_B_only'][k] = sum(nb_lqo(itqB, fn, {'H', 'B', 'S'}) for fn in fns) / EQN
T2['equal_values_halves'] = {k: sum(nb_accuracy(items, fn, {'H', 'B', 'S', 'P'})[0] for fn in fns) / EQN for k, fns in eqs.items()}
# majority guess under leave-one-quire-out
def lqo_base(itq_):
    ok = n = 0
    for q in {q for _, q, _ in itq_}:
        tr = Counter(l for l, qq, _ in itq_ if qq != q)
        if not tr:
            continue
        g = tr.most_common(1)[0][0]
        for l, qq, _ in itq_:
            if qq == q:
                ok += l == g; n += 1
    return ok / max(1, n)
T2['lqo_baseline'] = lqo_base(itq); T2['lqo_language_B_baseline'] = lqo_base(itqB)
T2['n_quires'] = len({q for _, q, _ in itq})
# information about the section carried by each part, corrected for the number of its values (page labels shuffled)
def info(feat, its, reps=30):
    pairs = [(feat(w), lab) for lab, _, toks in its for w in toks]
    def mi_(ps):
        c = Counter(ps); a = Counter(x for x, _ in ps); b = Counter(y for _, y in ps); n = len(ps)
        return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
    obs = mi_(pairs)
    labs = [lab for lab, _, _ in its]; base = 0
    for _ in range(reps):
        sh = labs[:]; rnd.shuffle(sh)
        base += mi_([(feat(w), l2) for l2, (_, _, toks) in zip(sh, its) for w in toks]) / reps
    hx = -sum(v / len(pairs) * math.log2(v / len(pairs)) for v in Counter(x for x, _ in pairs).values())
    return {'raw': obs, 'chance': base, 'corrected': obs - base, 'per_bit_of_feature': (obs - base) / hx if hx else 0, 'H_feature': hx}
T2['info'] = {k: info(fn, itq) for k, fn in feats_v().items()}
for k, fns in eqs.items():
    rs_ = [info(fn, itq, 10) for fn in fns[:5]]
    T2['info'][k] = {x: sum(r[x] for r in rs_) / len(rs_) for x in rs_[0]}
T2['info_B'] = {k: info(fn, itqB) for k, fn in feats_v().items()}
for k, fns in eqs.items():
    rs_ = [info(fn, itqB, 10) for fn in fns[:5]]
    T2['info_B'][k] = {x: sum(r[x] for r in rs_) / len(rs_) for x in rs_[0]}
res['T2'] = T2
print('T2', json.dumps(T2), flush=True)

# ---------------------------------------------------------------- T3 grammar: does a suffix call for the next prefix (or suffix)?
def mi(pairs):
    c = Counter(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); n = len(pairs)
    return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
def mic(pairs, reps=20):
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; base = 0
    for _ in range(reps):
        y2 = ys[:]; R.shuffle(y2); base += mi(list(zip(xs, y2))) / reps
    return mi(pairs) - base
sp, ss, rr_ = [], [], []
for f, ls in LINES.items():
    for l in ls:
        an = [analyse(w) for w in l]
        for a, b in zip(an, an[1:]):
            sp.append((a[-1][2], b[0][0])); ss.append((a[-1][2], b[-1][2])); rr_.append((a[-1][1], b[0][1]))
def H_(xs):
    c = Counter(xs); n = len(xs)
    return -sum(v / n * math.log2(v / n) for v in c.values())
def nmi(pairs):
    return mic(pairs) / min(H_([x for x, _ in pairs]), H_([y for _, y in pairs]))
res['T3'] = {'suffix_to_next_prefix': mic(sp), 'suffix_to_next_suffix': mic(ss), 'root_to_next_root': mic(rr_), 'pairs': len(sp),
             'normalised': {'suffix_to_next_prefix': nmi(sp), 'suffix_to_next_suffix': nmi(ss), 'root_to_next_root': nmi(rr_)}}
print('T3', res['T3'], flush=True)
# a full page analysed word by word (for the book)
pg = 'f78r' if 'f78r' in LINES else pages[0]
res['page'] = {'folio': pg, 'lines': [[[w, ' + '.join('-'.join(x for x in t if x) for t in analyse(w)), SECNAME.get(lexicon[('r', analyse(w)[0][1])]['field'], '') or ''] for w in l] for l in LINES[pg][:8]]}
json.dump(res, open(os.path.join(OUT, 'tests8.json'), 'w'), ensure_ascii=False, indent=1)
print('saved')
