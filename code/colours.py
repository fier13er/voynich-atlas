"""Preregistered test I1: the colours of the paint, by section, scribe and quire.
For every page image, pixels are classed as blue, green, red or brown paint against the page's own parchment colour; the
share of the page covered by each, and the mean hue of the green and of the blue, are measured.
Tests (permutation, 5,000 shuffles): inside the plant section, do scribe 1 and scribe 2 pages differ in palette more than
chance? Do sections differ? Do the greens and blues of different quires differ (different batches of paint)?
Usage: python3 -I colours.py <out_dir> <images_dir> <zl_file>"""
import sys, os, re, json, random
from collections import defaultdict
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import page_visuals as PV
OUT, IMG, ZLF = sys.argv[1:4]
R = random.Random(31)
ZH = {}
for l in open(ZLF, encoding='utf-8', errors='ignore'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', l)
    if m:
        ZH[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
PM = PV.build_map([p['folio'] for p in meta])
F2I = {fs[0]: os.path.join(IMG, f'p-{pg - 1:03d}.jpg') for pg, fs in PM.items() if len(fs) == 1}
rows = []
for f, p in F2I.items():
    im = cv2.imread(p)
    if im is None:
        continue
    b0, g0, r0 = [im[:, :, k].astype(float) for k in range(3)]
    light = (r0 + g0 + b0) / 3
    ys, xs = np.where(light > 90)
    if len(ys) < 0.3 * light.size:
        continue
    y0, y1 = np.percentile(ys, [2, 98]).astype(int); x0, x1 = np.percentile(xs, [2, 98]).astype(int)
    im = im[y0:y1, x0:x1]                       # the page itself, dark paint included
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    hh, ss, vv = [hsv[:, :, k].astype(float) for k in range(3)]
    page = np.ones(hh.shape, bool)
    K = np.ones((7, 7), np.uint8)
    wide = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, K).astype(bool)   # painted areas, not pen strokes
    blue = wide((hh >= 95) & (hh <= 135) & (ss > 60) & (vv > 25))
    green = wide((hh >= 35) & (hh < 95) & (ss > 45) & (vv > 25))
    red = wide(((hh <= 8) | (hh >= 165)) & (ss > 100) & (vv > 60))
    brown = wide((hh > 8) & (hh < 25) & (ss > 90) & (vv > 60) & (vv < 215))
    n = page.sum()
    row = {'folio': f, 'section': ZH.get(f, {}).get('I', '?'), 'hand': ZH.get(f, {}).get('H', '?'), 'quire': ZH.get(f, {}).get('Q', '?'),
           'blue': blue.sum() / n, 'green': green.sum() / n, 'red': red.sum() / n, 'brown': brown.sum() / n}
    row['green_hue'] = float(np.mean(hh[green])) if green.sum() > 300 else None
    row['blue_hue'] = float(np.mean(hh[blue])) if blue.sum() > 300 else None
    row['green_sat'] = float(np.mean(ss[green])) if green.sum() > 300 else None
    rows.append(row)
COLS = ['blue', 'green', 'red', 'brown']
def palette(r):
    t = sum(r[c] for c in COLS) or 1
    return np.array([r[c] / t for c in COLS])
def between_within(groups):
    """mean distance between group centres of the palette, the statistic of the permutation test"""
    cs = [np.mean([palette(r) for r in g], 0) for g in groups if g]
    return float(np.mean([np.abs(a - b).sum() for i, a in enumerate(cs) for b in cs[i + 1:]])) if len(cs) > 1 else 0.0
def perm_test(rs, key, reps=5000):
    labs = [r[key] for r in rs]
    def stat(ls):
        gs = defaultdict(list)
        for r, l in zip(rs, ls):
            gs[l].append(r)
        return between_within(list(gs.values()))
    obs = stat(labs); ge = 0
    for _ in range(reps):
        sh = labs[:]; R.shuffle(sh); ge += stat(sh) >= obs
    return {'stat': obs, 'p': (ge + 1) / (reps + 1), 'n': len(rs), 'groups': dict((k, labs.count(k)) for k in set(labs))}
res = {'pages': len(rows)}
byS = defaultdict(list)
for r in rows:
    byS[r['section']].append(r)
res['by_section'] = {s: {c: float(np.mean([r[c] for r in v])) for c in COLS} | {'pages': len(v)} for s, v in byS.items()}
main = [r for r in rows if r['section'] in ('H', 'B', 'P', 'S', 'Z', 'C', 'A')]
res['sections_differ'] = perm_test(main, 'section')
herb = [r for r in rows if r['section'] == 'H' and r['hand'] in ('1', '2')]
res['herbal_scribe_1_vs_2'] = perm_test(herb, 'hand')
res['herbal_by_scribe'] = {h: {c: float(np.mean([r[c] for r in herb if r['hand'] == h])) for c in COLS} for h in ('1', '2')}
# paint batches: hue of the green by quire, inside the plant section
hq = [r for r in rows if r['section'] == 'H' and r['green_hue'] is not None]
def hue_test(rs, key, field, reps=5000):
    labs = [r[key] for r in rs]; vals = np.array([r[field] for r in rs])
    def stat(ls):
        gs = defaultdict(list)
        for v, l in zip(vals, ls):
            gs[l].append(v)
        ms = [np.mean(v) for v in gs.values() if len(v) >= 3]
        return float(np.std(ms)) if len(ms) > 1 else 0.0
    obs = stat(labs); ge = 0
    for _ in range(reps):
        sh = labs[:]; R.shuffle(sh); ge += stat(sh) >= obs
    return {'spread_of_quire_means': obs, 'p': (ge + 1) / (reps + 1), 'n': len(rs)}
res['green_hue_by_quire'] = hue_test(hq, 'quire', 'green_hue')
res['green_hue_by_scribe'] = hue_test([r for r in hq if r['hand'] in ('1', '2')], 'hand', 'green_hue')
res['green_hue_quire_means'] = {q: float(np.mean([r['green_hue'] for r in hq if r['quire'] == q])) for q in sorted({r['quire'] for r in hq})}
res['rows'] = rows
json.dump(res, open(os.path.join(OUT, 'colours.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'rows'})
