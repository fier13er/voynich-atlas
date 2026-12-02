"""Zodiac labels: do the initial glyphs of the figure labels (ok- / ot-) differ between signs, between bands, or between
signs with and without barrels, and do they form runs around a band (clustered, as blocks of degrees would) or alternate?
Bands are the groups of labels between two circular texts, in the transcription order of the loci (clockwise).
Figure counts per band, barrels and dresses follow Stolfi's notes (Notes/040).
Usage: python3 -I zodiac_labels.py <data_dir> <out_dir>"""
import sys, os, re, json, random
from collections import Counter, defaultdict
D, OUT = sys.argv[1], sys.argv[2]
PAGES = [('f70v2', 'Pisces', 'الحوت', 'mars'), ('f70v1', 'Aries1', 'الحمل (1)', 'abril'), ('f71r', 'Aries2', 'الحمل (2)', 'abril'),
         ('f71v', 'Taurus1', 'الثور (1)', 'may'), ('f72r1', 'Taurus2', 'الثور (2)', 'may'), ('f72r2', 'Gemini', 'الجوزاء', 'yony'),
         ('f72r3', 'Cancer', 'السرطان', 'jollet'), ('f72v3', 'Leo', 'الأسد', 'augst'), ('f72v2', 'Virgo', 'العذراء', 'setembre'),
         ('f72v1', 'Libra', 'الميزان', 'octembre'), ('f73r', 'Scorpio', 'العقرب', 'nouembre'), ('f73v', 'Sagittarius', 'القوس', 'decembre')]
# Stolfi, Notes/040: nymphs per band (inner to outer), barrels/dustbins, dressed figures
STOLFI = {'f70v2': ([10, 19], 'all', 0), 'f70v1': ([5, 10], 'all', 'many'), 'f71r': ([5, 10], 'all', 'many'), 'f71v': ([5, 10], 'some', 'many'),
          'f72r1': ([5, 10], 'inner', 'many'), 'f72r2': ([9, 16, 5], 'one', 4), 'f72r3': ([7, 11, 12], 0, 0), 'f72v3': ([12, 18], 0, 0),
          'f72v2': ([11, 18], 'one', 0), 'f72v1': ([10, 20], 0, 0), 'f73r': ([10, 16, 4], 0, 0), 'f73v': ([10, 16, 4], 0, 0)}
src = open(os.path.join(D, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1').read().splitlines()
lines = defaultdict(list)
for ln in src:
    m = re.match(r'<(f7[0-3][rv]\d?)\.(\d+),([@&+=*])(\w\w);H>\s+(.*)', ln)
    if m:
        lines[m.group(1)].append((int(m.group(2)), m.group(4), re.sub(r'[!*%?{}<>\[\]]|<[^>]*>', '', m.group(5))))
def cls(w):
    w = w.split('.')[0]
    return 'ok' if w.startswith('ok') else 'ot' if w.startswith('ot') else 'x'
res = {'pages': {}}
allbands = []
for f, en, ar, month in PAGES:
    bands, cur = [], []
    for n, typ, txt in lines[f]:
        if typ.startswith('C'):
            if cur: bands.append(cur)
            cur = []
        elif typ.startswith('L'):
            cur.append((n, cls(txt), txt))
    if cur: bands.append(cur)
    bands = [sorted(b) for b in bands if len(b) >= 3]
    labs = [c for b in bands for _, c, _ in b]
    cnt = Counter(labs)
    res['pages'][f] = {'sign': en, 'ar': ar, 'month': month, 'labels': len(labs), 'ok': cnt['ok'], 'ot': cnt['ot'], 'other': cnt['x'],
                       'band_sizes': [len(b) for b in bands], 'stolfi_bands': STOLFI[f][0], 'barrels': STOLFI[f][1], 'dressed': STOLFI[f][2]}
    for b in bands:
        allbands.append((f, [c for _, c, _ in b]))
def runs(seq):                      # cyclic runs of ok/ot, ignoring other labels
    s = [c for c in seq if c != 'x']
    if len(s) < 2: return 0, len(s)
    r = sum(1 for i in range(len(s)) if s[i] != s[i - 1])
    return max(r, 1), len(s)
obs = sum(runs(b)[0] for _, b in allbands)
rng = random.Random(7); null = []
for _ in range(20000):
    t = 0
    for _, b in allbands:
        s = [c for c in b if c != 'x']; rng.shuffle(s); t += runs(s)[0]
    null.append(t)
res['runs'] = {'observed': obs, 'null_mean': round(sum(null) / len(null), 2), 'p_fewer': sum(n <= obs for n in null) / len(null),
               'p_more': sum(n >= obs for n in null) / len(null), 'bands': len(allbands)}
# heterogeneity of ok share between pages (permutation of labels across pages)
def chi(groups):
    tot_ok = sum(g.count('ok') for g in groups); tot = sum(len([c for c in g if c != 'x']) for g in groups); p = tot_ok / tot
    s = 0
    for g in groups:
        n = len([c for c in g if c != 'x']); k = g.count('ok')
        if n: s += (k - n * p) ** 2 / (n * p * (1 - p))
    return s
pg = defaultdict(list)
for f, b in allbands: pg[f] += b
groups = list(pg.values()); obs_chi = chi(groups); pool = [c for g in groups for c in g]; sizes = [len(g) for g in groups]
nc = []
for _ in range(20000):
    rng.shuffle(pool); i = 0; gs = []
    for s in sizes: gs.append(pool[i:i + s]); i += s
    nc.append(chi(gs))
res['pages_differ'] = {'chi': round(obs_chi, 2), 'p': sum(x >= obs_chi for x in nc) / len(nc)}
bar = [c for f, b in allbands if STOLFI[f][1] in ('all', 'inner', 'some') for c in b]
nob = [c for f, b in allbands if STOLFI[f][1] not in ('all', 'inner', 'some') for c in b]
def share(g): g = [c for c in g if c != 'x']; return g.count('ok') / len(g)
obs_d = share(bar) - share(nob); pool = bar + nob; nb = len(bar); nd = []
for _ in range(20000):
    rng.shuffle(pool); nd.append(share(pool[:nb]) - share(pool[nb:]))
res['barrel_signs'] = {'ok_share_barrel': round(share(bar), 3), 'ok_share_other': round(share(nob), 3), 'p_two_sided': sum(abs(x) >= abs(obs_d) for x in nd) / len(nd)}
inner = [c for f, b in allbands for c in b if b is not None]
json.dump(res, open(os.path.join(OUT, 'zodiac_labels.json'), 'w'), ensure_ascii=False, indent=1)
for f in res['pages']: print(f, res['pages'][f])
print(res['runs'], res['pages_differ'], res['barrel_signs'])
# ---- Is the change a step at Gemini (where barrels stop) or a drift along the pages? And do the ring texts change too?
import math
order = [f for f, *_ in PAGES]
def ll_for(groups):            # Bernoulli log-likelihood with one ok-share per group (MLE)
    t = 0.0
    for g in groups:
        k = sum(1 for c in g if c == 'ok'); n = sum(1 for c in g if c in ('ok', 'ot'))
        for x, m in ((k, n), ):
            if 0 < x < m: t += x * math.log(x / m) + (m - x) * math.log(1 - x / m)
    return t
lab_by_page = {f: [c for g, b in allbands if g == f for c in b] for f in order}
cuts = {}
for i in range(1, len(order)):
    cuts[order[i]] = round(ll_for([sum((lab_by_page[f] for f in order[:i]), []), sum((lab_by_page[f] for f in order[i:]), [])]), 2)
# logistic trend in page index (fitted by a fine grid search on the two parameters)
pts = [(i, 1 if c == 'ok' else 0) for i, f in enumerate(order) for c in lab_by_page[f] if c in ('ok', 'ot')]
best = None
for a10 in range(-40, 41):
    for b100 in range(-60, 61, 2):
        a, b = a10 / 10, b100 / 100; s = 0
        for i, y in pts:
            p = 1 / (1 + math.exp(-(a + b * i))); s += math.log(p if y else 1 - p)
        if best is None or s > best[0]: best = (s, a, b)
res['trend_vs_step'] = {'step_ll_by_cut': cuts, 'best_cut': max(cuts, key=cuts.get), 'gemini_cut_ll': cuts['f72r2'],
                        'logistic_trend_ll': round(best[0], 2), 'trend_slope_per_page': best[2]}
# the ring texts (circular lines) of the same pages: words beginning ok- or ot-
ring = defaultdict(list)
for f in order:
    for n, typ, txt in lines[f]:
        if typ.startswith('C'):
            ring[f] += [cls(w) for w in txt.split('.') if w]
rb = [c for f in order[:5] for c in ring[f]]; ra = [c for f in order[5:] for c in ring[f]]
def sh(g): g = [c for c in g if c != 'x']; return (sum(c == 'ok' for c in g) / len(g)) if g else float('nan')
pool = rb + ra; nb = len(rb); obs = sh(rb) - sh(ra); nd = []
for _ in range(20000):
    rng.shuffle(pool); nd.append(sh(pool[:nb]) - sh(pool[nb:]))
res['ring_texts'] = {'ok_share_barrel_pages': round(sh(rb), 3), 'ok_share_other_pages': round(sh(ra), 3),
                     'n_okot_barrel': sum(c != 'x' for c in rb), 'n_okot_other': sum(c != 'x' for c in ra),
                     'p_two_sided': sum(abs(x) >= abs(obs) for x in nd) / len(nd)}
json.dump(res, open(os.path.join(OUT, 'zodiac_labels.json'), 'w'), ensure_ascii=False, indent=1)
print(res['trend_vs_step']); print(res['ring_texts'])
# a step as strong as the one at Gemini, at any cut point, after shuffling labels across pages (page sizes kept)
base = ll_for([sum((lab_by_page[f] for f in order), [])])
obs_gain = cuts['f72r2'] - base
allc = [c for f in order for c in lab_by_page[f]]; sizes = [len(lab_by_page[f]) for f in order]; ng = []
for _ in range(5000):
    rng.shuffle(allc); i = 0; pp = []
    for s_ in sizes: pp.append(allc[i:i + s_]); i += s_
    ng.append(max(ll_for([sum(pp[:k], []), sum(pp[k:], [])]) for k in range(1, len(order))) - base)
res['trend_vs_step']['gain_over_no_change'] = round(obs_gain, 2)
res['trend_vs_step']['p_any_cut'] = sum(x >= obs_gain for x in ng) / len(ng)
json.dump(res, open(os.path.join(OUT, 'zodiac_labels.json'), 'w'), ensure_ascii=False, indent=1)
print(res['trend_vs_step']['gain_over_no_change'], res['trend_vs_step']['p_any_cut'])
