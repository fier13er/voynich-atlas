"""Handwriting from the page images alone, without any transcription choices.
 1. Every page image is binarised; glyph-sized ink marks are cut out as connected components.
 2. Each page gets a handwriting profile: size, width, stroke thickness, slant, spacing, ink density of its marks.
 3. Test: do these profiles recover the five scribes that Lisa Fagin Davis distinguished by eye?
    (leave-one-out nearest-centroid, and k-means against her labels, both with permutation tests;
     and the cleanest case: hand 1 against hand 2 inside the plant pages only, where layout is the same)
 4. Test: how many separate ink marks does each EVA glyph produce? Regressing the number of marks on a page
    on the EVA glyph counts of that page estimates it (about 1 = one connected shape, about 2 = two shapes).
Usage: python3 -I tests7.py <data_dir> <out_dir> <images_dir> <zl_file>"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
import numpy as np, cv2
DATA, OUT, IMG, ZLF = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(5)
sys.path.insert(0, HERE)
import page_visuals as PV
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
folios = [p['folio'] for p in meta]
PMAP = PV.build_map(folios)
ZH = {}
for l in open(ZLF, encoding='utf-8', errors='ignore'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', l)
    if m:
        ZH[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
TOK = defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m:
        TOK[m.group(1)] += [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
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

def page_profile(path):
    im = cv2.imread(path)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    bg = cv2.medianBlur(g, 51)
    diff = cv2.subtract(bg, g)
    ink = ((diff > 28) & (hsv[:, :, 1] < 150)).astype(np.uint8)        # dark, not strongly coloured (paint)
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
    keep = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 6 <= h <= 34 and 2 <= w <= 40 and a >= 12 and w * h <= 900:
            keep.append(i)
    if len(keep) < 150:
        return None
    # keep marks that sit in text lines: marks with at least 3 neighbours on the same height within 60 px
    cy = np.array([cen[i][1] for i in keep]); cx = np.array([cen[i][0] for i in keep])
    good = []
    for k, i in enumerate(keep):
        near = np.sum((np.abs(cy - cy[k]) < 5) & (np.abs(cx - cx[k]) < 60)) - 1
        if near >= 3:
            good.append(i)
    if len(good) < 120:
        return None
    dt = cv2.distanceTransform(ink, cv2.DIST_L2, 3)
    H, W, S, D, A_ = [], [], [], [], []
    for i in good:
        x, y, w, h, a = st[i]
        m_ = (lab[y:y + h, x:x + w] == i)
        H.append(h); W.append(w); D.append(a / (w * h))
        sw = dt[y:y + h, x:x + w][m_]
        S.append(2 * float(np.median(sw)) if sw.size else 0)
        ys, xs = np.nonzero(m_)
        if h > w and len(xs) > 8:
            c = np.cov(xs, ys)
            A_.append(math.degrees(math.atan2(2 * c[0, 1], c[0, 0] - c[1, 1])) / 2)
    gx = []
    order = sorted(good, key=lambda i: (round(cen[i][1] / 8), cen[i][0]))
    for a, b in zip(order, order[1:]):
        if abs(cen[a][1] - cen[b][1]) < 5:
            d = st[b][0] - (st[a][0] + st[a][2])
            if 0 < d < 40:
                gx.append(d)
    return {'n_marks': len(good), 'h': float(np.median(H)), 'w': float(np.median(W)), 'aspect': float(np.median(np.array(W) / np.array(H))),
            'stroke': float(np.median(S)), 'density': float(np.median(D)), 'slant': float(np.median(A_)) if A_ else 0.0,
            'gap': float(np.median(gx)) if gx else 0.0, 'h_iqr': float(np.percentile(H, 75) - np.percentile(H, 25))}

rows = []
for pg, fs in sorted(PMAP.items()):
    if len(fs) != 1:
        continue
    f = fs[0]
    path = os.path.join(IMG, f'p-{pg - 1:03d}.jpg')
    if not os.path.exists(path) or len(TOK.get(f, [])) < 60:
        continue
    pr = page_profile(path)
    if not pr:
        continue
    pr.update({'folio': f, 'hand': ZH.get(f, {}).get('H', '?'), 'section': ZH.get(f, {}).get('I', '?'), 'lang': ZH.get(f, {}).get('L', '?'),
               'glyphs': dict(Counter(g for w in TOK[f] for g in glyphs(w)))})
    rows.append(pr)
print('pages profiled', len(rows), Counter(r['hand'] for r in rows), flush=True)
FEAT = ['h', 'w', 'aspect', 'stroke', 'density', 'slant', 'gap', 'h_iqr']
def zmat(rs):
    X = np.array([[r[k] for k in FEAT] for r in rs], float)
    return (X - X.mean(0)) / (X.std(0) + 1e-9)
def loo_acc(rs, labels):
    X = zmat(rs); y = np.array(labels); ok = 0
    for i in range(len(rs)):
        m = np.ones(len(rs), bool); m[i] = False
        cents = {c: X[m & (y == c)].mean(0) for c in set(y[m])}
        pred = min(cents, key=lambda c: np.sum((X[i] - cents[c]) ** 2))
        ok += pred == y[i]
    return ok / len(rs)
def perm_p(rs, labels, obs, reps=300):
    ge = 0
    for _ in range(reps):
        lab = labels[:]; R.shuffle(lab)
        ge += loo_acc(rs, lab) >= obs
    return (ge + 1) / (reps + 1)
res = {'n_pages': len(rows), 'features': FEAT}
H5 = [r for r in rows if r['hand'] in '12345']
lab = [r['hand'] for r in H5]
acc = loo_acc(H5, lab)
base = max(Counter(lab).values()) / len(lab)
res['five_hands'] = {'n': len(H5), 'counts': dict(Counter(lab)), 'accuracy': acc, 'majority_baseline': base, 'p': perm_p(H5, lab, acc)}
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
km = KMeans(5, n_init=20, random_state=0).fit(zmat(H5))
ari = adjusted_rand_score(lab, km.labels_)
null = []
for _ in range(500):
    l2 = lab[:]; R.shuffle(l2); null.append(adjusted_rand_score(l2, km.labels_))
res['five_hands']['kmeans_ari'] = ari
res['five_hands']['kmeans_p'] = (sum(1 for x in null if x >= ari) + 1) / 501
# confusion
X = zmat(H5); y = np.array(lab); conf = defaultdict(Counter)
for i in range(len(H5)):
    m = np.ones(len(H5), bool); m[i] = False
    cents = {c: X[m & (y == c)].mean(0) for c in set(y[m])}
    conf[y[i]][min(cents, key=lambda c: np.sum((X[i] - cents[c]) ** 2))] += 1
res['five_hands']['confusion'] = {k: dict(v) for k, v in conf.items()}
# the clean case: plant pages only, hand 1 against hand 2
HP = [r for r in rows if r['section'] == 'H' and r['hand'] in ('1', '2')]
lab2 = [r['hand'] for r in HP]
acc2 = loo_acc(HP, lab2)
res['herbal_1_vs_2'] = {'n': len(HP), 'counts': dict(Counter(lab2)), 'accuracy': acc2, 'majority_baseline': max(Counter(lab2).values()) / len(lab2),
                        'p': perm_p(HP, lab2, acc2, 500),
                        'means': {h: {k: float(np.mean([r[k] for r in HP if r['hand'] == h])) for k in FEAT} for h in ('1', '2')}}
print('hands', res['five_hands']['accuracy'], res['five_hands']['p'], 'ari', ari, 'herbal 1v2', acc2, res['herbal_1_vs_2']['p'], flush=True)
# marks per glyph: least squares of n_marks on glyph counts (pages of text, few drawings: recipes, text, and biological)
G = ['ch', 'sh', 'e', 'i', 'o', 'a', 'y', 'd', 'l', 'k', 't', 'r', 'n', 'q', 's', 'cth', 'ckh', 'p', 'f', 'm']
TP = [r for r in rows if r['section'] in ('S', 'T', 'B')]
if len(TP) >= 25:
    Xg = np.array([[r['glyphs'].get(g, 0) for g in G] for r in TP], float)
    yv = np.array([r['n_marks'] for r in TP], float)
    coef, *_ = np.linalg.lstsq(Xg, yv, rcond=None)
    bs = []
    for _ in range(300):
        ix = [R.randrange(len(TP)) for _ in TP]
        c_, *_ = np.linalg.lstsq(Xg[ix], yv[ix], rcond=None); bs.append(c_)
    bs = np.array(bs)
    res['marks_per_glyph'] = {g: {'coef': float(coef[k]), 'lo': float(np.percentile(bs[:, k], 5)), 'hi': float(np.percentile(bs[:, k], 95))}
                              for k, g in enumerate(G)}
    res['marks_per_glyph_pages'] = len(TP)
    res['marks_ratio'] = float(yv.sum() / sum(sum(r['glyphs'].values()) for r in TP))
    print('marks per glyph', {g: round(v['coef'], 2) for g, v in res['marks_per_glyph'].items()}, flush=True)
res['pages'] = [{k: r[k] for k in ['folio', 'hand', 'section', 'lang', 'n_marks'] + FEAT} for r in rows]
json.dump(res, open(os.path.join(OUT, 'tests7.json'), 'w'), indent=1)
print('saved')
