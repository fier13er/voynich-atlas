"""Paint offset between facing pages, from the page images.
Green and blue paint that touched the opposite page while fresh leaves a faint mirrored tint there. If the photographs
show such tint, pages that face each other in the binding should match (one page's paint, mirrored, over the other's faint
tint) better than pages that never faced each other. Then the test can be turned to the order of the leaves: for each
verso, which recto matches it best?
Usage: python3 -I ink_offset.py <out_dir> <images_dir>"""
import sys, os, re, json, random
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import page_visuals as PV
OUT, IMG = sys.argv[1:3]
R = random.Random(4)
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
folios = [p['folio'] for p in meta]
PMAP = PV.build_map(folios)
F2IMG = {fs[0]: os.path.join(IMG, f'p-{pg - 1:03d}.jpg') for pg, fs in PMAP.items() if len(fs) == 1}
GW, GH = 48, 68
def maps(path):
    im = cv2.imread(path)
    if im is None:
        return None
    b, g, r = [im[:, :, k].astype(float) for k in range(3)]
    light = (r + g + b) / 3
    # the parchment: the largest bright region; crop to its bounding box
    m = (light > 90).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = st[k, :4]
    if w * h < 0.3 * im.shape[0] * im.shape[1]:
        return None
    b, g, r = b[y:y + h, x:x + w], g[y:y + h, x:x + w], r[y:y + h, x:x + w]
    cool = np.maximum(g, b) - r                    # green or blue paint: high; bare parchment and brown ink: low
    paint = (cool > 12).astype(float)
    base = np.median(cool)
    faint = np.clip(cool - base, 0, 12)            # a slight cool tint above the page's own parchment colour
    own = cv2.dilate(paint, np.ones((15, 15), np.uint8))
    faint[own > 0] = np.nan
    def grid(a):
        a = cv2.resize(np.nan_to_num(a, nan=-1), (GW, GH), interpolation=cv2.INTER_AREA)
        return a
    P = cv2.resize(paint, (GW, GH), interpolation=cv2.INTER_AREA)
    valid = cv2.resize((own == 0).astype(float), (GW, GH), interpolation=cv2.INTER_AREA) > 0.95
    Fz = np.where(own > 0, 0, faint)
    Fg = cv2.resize(Fz, (GW, GH), interpolation=cv2.INTER_AREA)
    return P, Fg, valid
def match(src, dst, mirror=True):
    """src's paint, mirrored across the gutter, against dst's faint tint, where dst has no paint of its own."""
    P = src[0][:, ::-1] if mirror else src[0]; F, v = dst[1], dst[2]
    if v.sum() < 200 or P[v].std() < 1e-6 or F[v].std() < 1e-6:
        return None
    return float(np.corrcoef(P[v], F[v])[0, 1])
M = {}
for f, p in F2IMG.items():
    if os.path.exists(p):
        mm = maps(p)
        if mm is not None:
            M[f] = mm
print('pages', len(M), flush=True)
def num(f):
    m = re.match(r'f(\d+)([rv])$', f)
    return (int(m.group(1)), m.group(2)) if m else None
versos = [f for f in M if num(f) and num(f)[1] == 'v']
rectos = [f for f in M if num(f) and num(f)[1] == 'r']
pairs = [(v, f'f{num(v)[0] + 1}r') for v in versos if f'f{num(v)[0] + 1}r' in M]
facing, other = [], []
ranks = []
for v, r in pairs:
    for a, b in ((v, r), (r, v)):                 # paint can go either way
        s = match(M[a], M[b])
        if s is not None:
            facing.append(s)
    cands = []
    for r2 in rectos:
        s1 = match(M[v], M[r2]); s2 = match(M[r2], M[v])
        if s1 is not None and s2 is not None:
            cands.append(((s1 + s2) / 2, r2))
            if r2 != r:
                other.append(s1)
    cands.sort(reverse=True)
    pos = next((k for k, (_, r2) in enumerate(cands) if r2 == r), None)
    if pos is not None:
        ranks.append({'verso': v, 'facing': r, 'rank': pos + 1, 'of': len(cands), 'best': cands[0][1]})
# permutation: is the mean match of facing pairs above that of random pairs?
obs = float(np.mean(facing)) if facing else 0
null = [float(np.mean(R.sample(other, len(facing)))) for _ in range(2000)] if facing else []
p = (sum(1 for x in null if x >= obs) + 1) / (len(null) + 1) if null else None
mr = [x['rank'] / x['of'] for x in ranks]
res = {'pages': len(M), 'facing_pairs': len(pairs), 'facing_mean': obs, 'other_mean': float(np.mean(other)) if other else None,
       'p': p, 'median_relative_rank': float(np.median(mr)) if mr else None, 'top1': sum(1 for x in ranks if x['rank'] == 1),
       'top5pct': sum(1 for x in ranks if x['rank'] / x['of'] <= 0.05), 'n_ranked': len(ranks), 'ranks': ranks}
# stricter controls: (a) only nearby pages of the same section as "other" (same layout, same photography);
# (b) the same pages without mirroring: a real offset is a mirror image, a likeness of layout is not
SECM = {p['folio']: p['meta'].get('I', '?') for p in meta}
def near(v, r2):
    return SECM.get(r2) == SECM.get(v) and 2 <= abs(num(r2)[0] - num(v)[0]) <= 10
loc_f, loc_o = [], []
for v, r in pairs:
    for a, b in ((v, r), (r, v)):
        m1, m0 = match(M[a], M[b]), match(M[a], M[b], False)
        if m1 is not None and m0 is not None:
            loc_f.append(m1 - m0)
    for r2 in rectos:
        if near(v, r2):
            m1, m0 = match(M[v], M[r2]), match(M[v], M[r2], False)
            if m1 is not None and m0 is not None:
                loc_o.append(m1 - m0)
near_other = [match(M[v], M[r2]) for v, r in pairs for r2 in rectos if near(v, r2)]
near_other = [x for x in near_other if x is not None]
res['near_other_mean'] = float(np.mean(near_other)) if near_other else None
nl = [float(np.mean(R.sample(near_other, min(len(facing), len(near_other))))) for _ in range(2000)] if near_other else []
res['p_near'] = (sum(1 for x in nl if x >= obs) + 1) / (len(nl) + 1) if nl else None
res['mirror_gain_facing'] = float(np.mean(loc_f)) if loc_f else None
res['mirror_gain_near'] = float(np.mean(loc_o)) if loc_o else None
ml = [float(np.mean(R.sample(loc_o, min(len(loc_f), len(loc_o))))) for _ in range(2000)] if loc_o else []
res['p_mirror'] = (sum(1 for x in ml if x >= res['mirror_gain_facing']) + 1) / (len(ml) + 1) if ml else None
json.dump(res, open(os.path.join(OUT, 'ink_offset.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'ranks'})
