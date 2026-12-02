"""The hand cipher of chapter 15 on measures it was NOT built to imitate.
The cipher was tuned on thirteen measures, and its words are Voynich word shapes, so matching those measures proves little.
Here it meets five others:
 1 hapax share (words used once) in 10,000-word windows
 2 the frequency curve (Zipf): slope of log frequency against log rank, ranks 1-1000
 3 slot coverage: share of words that follow one fixed order of twelve slots (61% in Voynich)
 4 section differences: the same table enciphers two Latin texts on two subjects (plants: Isidore XVII; cookery: Apicius).
   Do the two cipher "sections" differ as much as two Voynich sections do? (Jensen-Shannon divergence between sections,
   divided by the divergence between two halves of one section)
 5 the clerk's work per page: table lookups needed for an average Voynich page (counted, not timed)
Usage: python3 -I tests10.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file>"""
import sys, os, re, json, math, random, glob
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- S"):src.index("STRIP = re.compile")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
exec(open(os.path.join(HERE, 'cipher_build.py')).read(), G)
OUT, EXT = G['OUT'], G['EXT']; glyphs = G['glyphs']; R = random.Random(10)
def latin(path):
    t = open(path, encoding='utf-8', errors='ignore').read().lower()
    return re.sub(r'[^a-z]', '', ' '.join(re.findall(r'[a-z]+', t))).replace('j', 'i').replace('v', 'u')
plants = latin(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0])
cook = ''.join(latin(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt')) for i in range(1, 6))
n = min(len(plants), len(cook))
plants, cook = plants[:n], cook[:n]
make, H, owner, toks_all = G['build'](plants + cook)
half = len(toks_all) // 2
# the cut between the two texts in token units
acc, cut = 0, 0
for k, t in enumerate(toks_all):
    acc += len(t)
    if acc >= n:
        cut = k + 1; break
ct_plants = make(True, True, seed=3, toks=toks_all[:cut]); ct_cook = make(True, True, seed=4, toks=toks_all[cut:])
flat = lambda pls: [w for l in pls for t in l for w in t]
cP, cC = flat(ct_plants), flat(ct_cook)
cipher = cP + cC
# Voynich, by section (ZL $I) and language
ZH = G['ZH']; LINES = G['LINES']
vsec = defaultdict(list)
for f, ls in LINES.items():
    vsec[(ZH.get(f, {}).get('I', '?'), ZH.get(f, {}).get('L', '?'))] += [w for t in ls for w in t]
voy = [w for _, l in G['paras'] for t in l for w in t]
res = {}
def hapax(toks, win=10000):
    vals = []
    for i in range(0, len(toks) - win + 1, win):
        c = Counter(toks[i:i + win]); vals.append((sum(1 for v in c.values() if v == 1) / len(c), sum(1 for v in c.values() if v == 1) / win))
    return {'types_share': sum(a for a, _ in vals) / len(vals), 'tokens_share': sum(b for _, b in vals) / len(vals), 'windows': len(vals)}
def zipf(toks, lo=1, hi=1000):
    c = sorted(Counter(toks).values(), reverse=True)[lo - 1:hi]
    xs = [math.log(r) for r in range(lo, lo + len(c))]; ys = [math.log(v) for v in c]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return b
def curve(toks):
    c = sorted(Counter(toks).values(), reverse=True); N = len(toks)
    return [[r, c[r - 1] / N] for r in (1, 2, 3, 5, 10, 20, 50, 100, 200, 500, 1000, 2000) if r <= len(c)]
lat_words = re.findall(r'[a-z]+', open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read().lower())
L = min(len(voy), len(cipher))
res['hapax'] = {'voynich': hapax(voy), 'cipher': hapax(cipher[:L]), 'latin_plain': hapax(lat_words)}
res['zipf_slope'] = {'voynich': zipf(voy), 'cipher': zipf(cipher[:L]), 'latin_plain': zipf(lat_words),
                     'voynich_10_1000': zipf(voy, 10), 'cipher_10_1000': zipf(cipher[:L], 10), 'latin_10_1000': zipf(lat_words, 10)}
res['zipf_curve'] = {'voynich': curve(voy), 'cipher': curve(cipher[:L]), 'latin_plain': curve(lat_words)}
res['types'] = {'voynich': len(set(voy)), 'cipher': len(set(cipher[:L])), 'tokens': L}
print('hapax', res['hapax'], 'zipf', res['zipf_slope'], flush=True)
# slots: fitted on the text itself (as in chapter 15), and with the Voynich slot order fixed
SL = json.load(open(os.path.join(OUT, 'tests6.json')))['slots']['voynich']['slots']
fitc, _ = G['slot_fit'](cipher[:L], glyphs, steps=15000)
fixc, _ = G['slot_fit'](cipher[:L], glyphs, fixed={g: int(v) for g, v in SL.items()})
fixv, _ = G['slot_fit'](voy, glyphs, fixed={g: int(v) for g, v in SL.items()})
res['slots'] = {'voynich_fitted': json.load(open(os.path.join(OUT, 'tests6.json')))['slots']['voynich']['coverage'], 'cipher_fitted': fitc,
                'voynich_fixed_order': fixv, 'cipher_fixed_order': fixc}
print('slots', res['slots'], flush=True)
# sections
def jsd(a, b):
    ca, cb = Counter(a), Counter(b); na, nb = len(a), len(b); t = 0.0
    for w in set(ca) | set(cb):
        p, q = ca[w] / na, cb[w] / nb; m = (p + q) / 2
        if p: t += 0.5 * p * math.log2(p / m)
        if q: t += 0.5 * q * math.log2(q / m)
    return t
def sec_ratio(a, b, size=1500, reps=40):
    """Divergence between two sections over divergence inside each section, on chunks of the same size; 40 random draws."""
    ca = [a[i:i + size] for i in range(0, len(a) - size + 1, size)]; cb = [b[i:i + size] for i in range(0, len(b) - size + 1, size)]
    rs = []
    for _ in range(reps):
        a1, a2 = R.sample(ca, 2); b1, b2 = R.sample(cb, 2)
        rs.append(jsd(a1, b1) / ((jsd(a1, a2) + jsd(b1, b2)) / 2))
    rs.sort()
    return {'ratio': sum(rs) / len(rs), 'lo': rs[int(0.05 * reps)], 'hi': rs[int(0.95 * reps) - 1], 'chunks': [len(ca), len(cb)]}
size = 1500          # one size for every pair: the divergence of two samples depends on their size
pairs = {}
for x, y in [(('H', 'A'), ('H', 'B')), (('H', 'B'), ('B', 'B')), (('H', 'B'), ('S', 'B')), (('B', 'B'), ('S', 'B')), (('H', 'A'), ('P', 'A'))]:
    if len(vsec[x]) >= 2 * size and len(vsec[y]) >= 2 * size:
        pairs[f'{x[0]}{x[1]} vs {y[0]}{y[1]}'] = sec_ratio(vsec[x], vsec[y], size)
res['sections'] = {'voynich': pairs, 'cipher_plants_vs_cookery': sec_ratio(cP, cC, size)}
pw = re.findall(r'[a-z]+', open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read().lower())
cw = sum((re.findall(r'[a-z]+', open(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt'), encoding='utf-8', errors='ignore').read().lower()) for i in range(1, 6)), [])
res['sections']['latin_plain_plants_vs_cookery'] = sec_ratio(pw, cw, size)
res['sections']['size'] = size
print('sections', json.dumps(res['sections']), flush=True)
# the clerk's work for one page
pages = [len([w for t in ls for w in t]) for ls in LINES.values()]
pages.sort(); med = pages[len(pages) // 2]
toks_per_word = len(toks_all) / len(toks_all)            # one table entry per cipher word
letters_per_word = sum(len(t) for t in toks_all) / len(toks_all)
res['clerk'] = {'median_words_per_page': med, 'letters_per_word': letters_per_word,
                'plaintext_letters_per_median_page': med * letters_per_word,
                'lookups_per_median_page': {'homophone table': med, 'joining table': med, 'line conventions': sum(len(ls) for ls in LINES.values()) / len(LINES)},
                'homophone_table_entries': len(owner), 'plaintext_units': len(H)}
print('clerk', res['clerk'], flush=True)
json.dump(res, open(os.path.join(OUT, 'tests10.json'), 'w'), indent=1)
print('saved')
