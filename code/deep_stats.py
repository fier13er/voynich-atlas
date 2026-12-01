"""Letter-level and cross-section statistics for the book. Usage: python3 deep_stats.py <data_dir> <out_dir>"""
import sys, os, re, json, math
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)

LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
words, lines, labels, lineinit, linefin = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
parfirst = defaultdict(list)   # tokens of first lines of paragraphs
prev_end = defaultdict(lambda: True)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    f, pos, typ, text = m.group(1), m.group(3), m.group(4), m.group(6)
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if not toks:
        continue
    if typ == 'L':
        labels[f].extend(toks); continue
    words[f].extend(toks); lines[f].append(toks)
    if typ == 'P':
        first = pos == '@' or prev_end[f]
        prev_end[f] = '<$>' in text
        if first:
            parfirst[f].extend(toks)

meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
SEC = {p['folio']: p['meta'].get('I', 'T') for p in meta}

# ---------------------------------------------------------------- glyph segmentation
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

ALL = Counter()
POS = defaultdict(Counter)       # glyph -> initial / medial / final / alone
BEFORE, AFTER = defaultdict(Counter), defaultdict(Counter)
EXW = defaultdict(Counter)
for f, ws in words.items():
    for w in ws:
        g = glyphs(w)
        ALL.update(g)
        for k, x in enumerate(g):
            p = 'alone' if len(g) == 1 else ('init' if k == 0 else ('fin' if k == len(g) - 1 else 'med'))
            POS[x][p] += 1
            if k > 0: BEFORE[x][g[k - 1]] += 1
            if k < len(g) - 1: AFTER[x][g[k + 1]] += 1
            EXW[x][w] += 1
LINIT, LFIN = Counter(), Counter()
for f, L in lines.items():
    for t in L:
        LINIT[glyphs(t[0])[0]] += 1; LFIN[glyphs(t[-1])[-1]] += 1
TOT = sum(ALL.values())
GALLOWS = {'t', 'k', 'p', 'f', 'cth', 'ckh', 'cph', 'cfh'}

alphabet = []
for g, n in ALL.most_common():
    if n < 30:
        continue
    pos = POS[g]; s = sum(pos.values())
    alphabet.append({'g': g, 'n': n, 'pct': 100 * n / TOT,
                     'init': 100 * pos['init'] / s, 'med': 100 * pos['med'] / s, 'fin': 100 * pos['fin'] / s, 'alone': 100 * pos['alone'] / s,
                     'linit': 100 * LINIT[g] / max(sum(LINIT.values()), 1), 'lfin': 100 * LFIN[g] / max(sum(LFIN.values()), 1),
                     'before': [x for x, _ in BEFORE[g].most_common(3)], 'after': [x for x, _ in AFTER[g].most_common(3)],
                     'ex': [w for w, _ in EXW[g].most_common(4)]})

# gallows p/f concentration in paragraph-first lines (manuscript-wide)
def count_g(ws, gs):
    return sum(1 for w in ws for x in glyphs(w) if x in gs)
pf_first = sum(count_g(parfirst[f], {'p', 'f', 'cph', 'cfh'}) for f in words)
pf_all = sum(count_g(words[f], {'p', 'f', 'cph', 'cfh'}) for f in words)
w_first = sum(len(parfirst[f]) for f in words); w_all = sum(len(words[f]) for f in words)

# ---------------------------------------------------------------- per page
WL_ALL = Counter(min(len(glyphs(w)), 10) for ws in words.values() for w in ws)
page = {}
for f, ws in words.items():
    c = Counter(x for w in ws for x in glyphs(w)); n = sum(c.values())
    if n < 20:
        continue
    top = [(g, 100 * k / n, 100 * ALL[g] / TOT) for g, k in c.most_common(10)]
    over = sorted(((g, (k / n) / (ALL[g] / TOT)) for g, k in c.items() if k >= 5), key=lambda x: -x[1])[:3]
    li = Counter(glyphs(t[0])[0] for t in lines[f]); lf = Counter(glyphs(t[-1])[-1] for t in lines[f])
    gal = {g: c[g] for g in ['t', 'k', 'p', 'f', 'cth', 'ckh', 'cph', 'cfh'] if c[g]}
    pfF = count_g(parfirst[f], {'p', 'f', 'cph', 'cfh'}); pfA = count_g(ws, {'p', 'f', 'cph', 'cfh'})
    wl = Counter(min(len(glyphs(w)), 10) for w in ws)
    page[f] = {'n': n, 'top': top, 'over': over, 'linit': li.most_common(3), 'lfin': lf.most_common(3), 'gal': gal,
               'pf_first': pfF, 'pf_all': pfA, 'first_words': len(parfirst[f]), 'words': len(ws),
               'wl': [wl.get(i, 0) for i in range(1, 11)], 'mean_wl': sum(len(glyphs(w)) for w in ws) / len(ws)}

# ---------------------------------------------------------------- cross-section vocabulary
secw = defaultdict(Counter)
for f, ws in words.items():
    secw[SEC.get(f, 'T')].update(ws)
def cos(a, b):
    ks = set(a) & set(b)
    num = sum(a[k] * b[k] for k in ks)
    return num / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())))
SECS = ['H', 'A', 'Z', 'B', 'C', 'P', 'S']
matrix = [[round(cos(secw[a], secw[b]), 3) for b in SECS] for a in SECS]

# herbal page -> pharma labels found in its text
TXT = Counter(w for ws in words.values() for w in ws)
pharma_labels = defaultdict(set)
for f, ls in labels.items():
    if SEC.get(f) == 'P':
        for w in ls:
            if len(w) >= 5 and TXT[w] <= 15:
                pharma_labels[w].add(f)
# baseline: rare words (same frequency band) taken from biological-section text instead of pharma labels
import random
random.seed(1)
herb_words = set(w for f, ws in words.items() if SEC.get(f) == 'H' for w in ws)
bio_rare = [w for w in set(w for f, ws in words.items() if SEC.get(f) == 'B' for w in ws) if len(w) >= 5 and 1 <= TXT[w] <= 15]
lab_rare = list(pharma_labels)
def share_in_herb(ws):
    return 100 * sum(1 for w in ws if w in herb_words) / max(len(ws), 1)
link_stats = {'labels': len(lab_rare), 'labels_in_herb': share_in_herb(lab_rare), 'bio_rare': len(bio_rare), 'bio_in_herb': share_in_herb(bio_rare)}
herb_ph = {}
for f, ws in words.items():
    if SEC.get(f) != 'H':
        continue
    hits = []
    for w in dict.fromkeys(ws):
        if w in pharma_labels:
            hits.append((w, sorted(pharma_labels[w])))
    if hits:
        herb_ph[f] = hits[:4]
# zodiac label prefixes
zlab = [w for f, ls in labels.items() if SEC.get(f) == 'Z' for w in ls]
zpref = Counter(w[:2] for w in zlab).most_common(6)

json.dump({'alphabet': alphabet, 'page': page, 'matrix': matrix, 'secs': SECS, 'herb_ph': herb_ph,
           'pf': {'first': pf_first, 'all': pf_all, 'w_first': w_first, 'w_all': w_all},
           'wl_all': [WL_ALL.get(i, 0) for i in range(1, 11)], 'zpref': zpref, 'zlab_n': len(zlab),
           'tot': TOT, 'link_stats': link_stats, 'n_words': w_all, 'n_types': len(set(w for ws in words.values() for w in ws)),
           'linit': LINIT.most_common(8), 'lfin': LFIN.most_common(8)},
          open(os.path.join(OUT, 'deep_stats.json'), 'w'), ensure_ascii=False)
print('glyphs', len(alphabet), 'pages', len(page), 'herb->pharma', len(herb_ph))
print('p/f gallows: %.1f%% of first-line words carry them vs %.1f%% overall' % (100 * pf_first / w_first, 100 * pf_all / w_all))
print('matrix', SECS); [print(r) for r in matrix]
print('links', link_stats, len(herb_ph)); print('zodiac label prefixes', zpref, len(zlab))
print('line-initial', LINIT.most_common(6), 'line-final', LFIN.most_common(6))
for a in alphabet[:22]:
    print(a['g'], a['n'], '%.1f' % a['pct'], 'init %.0f med %.0f fin %.0f alone %.0f' % (a['init'], a['med'], a['fin'], a['alone']), 'L0 %.0f Lend %.0f' % (a['linit'], a['lfin']), a['ex'])
