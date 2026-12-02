"""Preregistered test D2: pharmacy plants linked to plant pages by the images alone, then a test on the words.
1. Every green-painted leaf on every page is cut out by colour and described by its shape (Hu moments, solidity, aspect,
   lobes and teeth from convexity defects, outline complexity) and its paint colour.
2. On the pharmacy pages the leaves are grouped into plants by proximity; each small plant is matched to the plant page whose
   leaves are nearest in shape (mean, over the small plant's leaves, of the distance to the closest leaf of that page).
3. Check of the matcher: leaves of the left half of a plant page must find their own page among all plant pages.
4. Test on the words: the rare labels of a pharmacy image (5 glyphs or more, at most 15 times in the text) are looked for in the
   text of the plant pages matched to that image, against random sets of plant pages of the same size (5,000 draws).
5. Power: labels planted in the text of their matched plant pages at a given share; detection rate in 40 simulations.
Usage: python3 -I pharma_link.py <data_dir> <out_dir> <images_dir>"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import page_visuals as PV
DATA, OUT, IMG = sys.argv[1:4]
R = random.Random(29)
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
SEC = {p['folio']: p['meta'].get('I', '?') for p in meta}
PM = PV.build_map([p['folio'] for p in meta])
herb_img = {fs[0]: os.path.join(IMG, f'p-{pg - 1:03d}.jpg') for pg, fs in PM.items() if len(fs) == 1 and SEC.get(fs[0]) == 'H'}
ph_img = {tuple(fs): os.path.join(IMG, f'p-{pg - 1:03d}.jpg') for pg, fs in PM.items() if any(SEC.get(f) == 'P' for f in fs)}
# words of the transcription (Takahashi), text and labels per folio
LOC = re.compile(r'^<(f\w+)\.([^,]+),([@+*=&~])(\w)(\w*);H>\s*(.*)$')
TXT, LBL = defaultdict(list), defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*]', '', m.group(6))
    toks = [w for w in re.split(r'[.,\s=\-]+', t) if re.fullmatch(r'[a-z]+', w)]
    (LBL if m.group(4) == 'L' else TXT)[m.group(1)] += toks
allw = Counter(w for v in TXT.values() for w in v)
def leaves(path):
    im = cv2.imread(path)
    b, g, r = [im[:, :, k].astype(float) for k in range(3)]
    cool = (np.maximum(g, b) - r > 12) & ((r + g + b) / 3 > 40)
    m = cv2.morphologyEx(cool.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for k in range(1, n):
        a = st[k, cv2.CC_STAT_AREA]
        if a < 250 or a > 0.25 * m.size:
            continue
        x, y, w, h = st[k, :4]
        sub = (lab[y:y + h, x:x + w] == k).astype(np.uint8)
        cs, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        hull = cv2.convexHull(c); ha = cv2.contourArea(hull) or 1
        per = cv2.arcLength(c, True)
        hu = cv2.HuMoments(cv2.moments(sub, True)).ravel()
        hu = -np.sign(hu) * np.log10(np.abs(hu) + 1e-30)
        (_, _), (rw, rh), _ = cv2.minAreaRect(c)
        hi = cv2.convexHull(c, returnPoints=False)
        try:
            d = cv2.convexityDefects(c, hi)
            deep = int(sum(1 for dd in d.reshape(-1, 4) if dd[3] / 256 > 0.08 * math.sqrt(a))) if d is not None else 0
        except cv2.error:
            deep = 0
        sel = lab[y:y + h, x:x + w] == k
        col = [float(np.mean(ch[y:y + h, x:x + w][sel])) for ch in (b, g, r)]
        out.append({'f': np.concatenate([hu[:4], [a / ha, max(rw, rh) / (min(rw, rh) + 1), math.log(per * per / a), deep,
                                                   col[0] - col[2], col[1] - col[2]]]),
                    'cx': x + w / 2, 'cy': y + h / 2, 'area': a, 'box': (x, y, w, h)})
    return out, im.shape[1]
H = {}
for f, p in herb_img.items():
    if os.path.exists(p):
        H[f], _ = leaves(p)
H = {f: v for f, v in H.items() if len(v) >= 2}
allf = np.array([l['f'] for v in H.values() for l in v]); mu, sd = allf.mean(0), allf.std(0) + 1e-9
for v in H.values():
    for l in v:
        l['z'] = (l['f'] - mu) / sd
def page_dist(ls, f):
    P = np.array([l['z'] for l in H[f]])
    return float(np.mean([np.min(np.sqrt(((P - l['z']) ** 2).sum(1))) for l in ls]))
res = {'plant_pages': len(H), 'leaves_on_plant_pages': int(len(allf))}
# 3. check of the matcher: left-half leaves of each page against the right-half leaves of every page
hits1 = hits5 = n = 0
for f, v in H.items():
    xs = sorted(l['cx'] for l in v); mid = xs[len(xs) // 2]
    left = [l for l in v if l['cx'] < mid]
    if len(left) < 2:
        continue
    def dist_half(g):
        right = [l for l in H[g] if l['cx'] >= sorted(x['cx'] for x in H[g])[len(H[g]) // 2]] or H[g]
        P = np.array([l['z'] for l in right])
        return float(np.mean([np.min(np.sqrt(((P - l['z']) ** 2).sum(1))) for l in left]))
    order = sorted(H, key=dist_half)
    n += 1; hits1 += order[0] == f; hits5 += f in order[:5]
res['matcher_check'] = {'pages': n, 'own_page_first': hits1 / n, 'own_page_top5': hits5 / n, 'chance_first': 1 / len(H), 'chance_top5': 5 / len(H)}
print('matcher check', res['matcher_check'], flush=True)
# 2. pharmacy plants
links = {}
for fs, p in ph_img.items():
    ls, W = leaves(p)
    for l in ls:
        l['z'] = (l['f'] - mu) / sd
    # group leaves into plants: leaves closer than 6% of the page width belong together
    groups, used = [], set()
    for i, l in enumerate(ls):
        if i in used:
            continue
        grp, stack = [], [i]; used.add(i)
        while stack:
            j = stack.pop(); grp.append(ls[j])
            for k2, l2 in enumerate(ls):
                if k2 not in used and math.hypot(l2['cx'] - ls[j]['cx'], l2['cy'] - ls[j]['cy']) < 0.06 * W + 0.5 * math.sqrt(l2['area'] + ls[j]['area']):
                    used.add(k2); stack.append(k2)
        if sum(x['area'] for x in grp) > 1500:
            groups.append(grp)
    best = []
    for grp in groups:
        d = sorted(((page_dist(grp, f), f) for f in H))
        best.append({'page': d[0][1], 'dist': d[0][0], 'second': d[1][1], 'leaves': len(grp)})
    links['+'.join(fs)] = best
res['links'] = links
res['n_small_plants'] = sum(len(v) for v in links.values())
# 4. the words
def rare_labels(fs):
    return sorted({w for f in fs for w in LBL.get(f, []) if len(w) >= 5 and allw[w] <= 15})
herb_pages = [f for f in H if TXT.get(f)]
def stat(text):
    hit = tot = 0
    for key, best in links.items():
        labs = rare_labels(key.split('+'))
        M = {b['page'] for b in best}
        words = set(w for f in M for w in text.get(f, []))
        hit += sum(1 for w in labs if w in words); tot += len(labs)
    return hit / max(1, tot), tot
obs, ntot = stat(TXT)
def null_stat(text, reps):
    vals = []
    for _ in range(reps):
        hit = tot = 0
        for key, best in links.items():
            labs = rare_labels(key.split('+'))
            M = R.sample(herb_pages, len({b['page'] for b in best}))
            words = set(w for f in M for w in text.get(f, []))
            hit += sum(1 for w in labs if w in words); tot += len(labs)
        vals.append(hit / max(1, tot))
    return vals
null = null_stat(TXT, 5000)
res['labels'] = {'rare_labels': ntot, 'share_in_matched_pages': obs, 'share_in_random_pages': sum(null) / len(null),
                 'p': (sum(1 for x in null if x >= obs) + 1) / (len(null) + 1)}
print('labels', res['labels'], flush=True)
# 5. power: plant each label into the text of one of its matched plant pages with probability s
def planted(s):
    text = defaultdict(list, {f: list(v) for f, v in TXT.items()})
    for key, best in links.items():
        M = sorted({b['page'] for b in best})
        for w in rare_labels(key.split('+')):
            if M and R.random() < s:
                text[R.choice(M)].append(w)
    o, _ = stat(text)
    nl = null_stat(text, 300)
    return (sum(1 for x in nl if x >= o) + 1) / (len(nl) + 1)
curve = {}
for s in [0.05, 0.1, 0.2, 0.3]:
    curve[str(s)] = sum(1 for _ in range(40) if planted(s) < 0.05) / 40
res['power'] = {'detection': curve, 'smallest_90': next((float(s) for s, v in curve.items() if v >= 0.9), None)}
json.dump(res, open(os.path.join(OUT, 'pharma_link.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'links'})
