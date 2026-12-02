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
