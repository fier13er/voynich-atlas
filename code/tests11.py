"""Preregistered test D3: can the hand cipher of chapter 15 produce Voynich's section differences?
Variant A: one homophone table per section (the same shapes dealt to the letters in another order).
Variant B: one table, but the two sections are in two languages (Latin plants, Italian prose).
Reference: the plain single-table cipher of chapter 15 (ratio 1.04) and the Voynich pairs (1.23 to 1.53).
Usage: python3 -I tests11.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file>"""
import sys, os, re, json, math, random, glob
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
exec(open(os.path.join(HERE, 'cipher_build.py')).read(), G)
OUT, EXT, DATA = G['OUT'], G['EXT'], G['DATA']; R = random.Random(11)
def latin(t):
    t = t.lower()
    return re.sub(r'[^a-z]', '', ' '.join(re.findall(r'[a-z]+', t))).replace('j', 'i').replace('v', 'u')
plants = latin(open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read())
cook = ''.join(latin(open(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt'), encoding='utf-8', errors='ignore').read()) for i in range(1, 6))
import unicodedata
ital = unicodedata.normalize('NFD', open(os.path.join(DATA, 'Italian.txt'), encoding='utf-8', errors='ignore').read())
ital = latin(re.sub('[̀-ͯ]', '', ital))
n = min(len(plants), len(cook), len(ital))
plants, cook, ital = plants[:n], cook[:n], ital[:n]
def jsd(a, b):
    ca, cb = Counter(a), Counter(b); na, nb = len(a), len(b); t = 0.0
    for w in set(ca) | set(cb):
        p, q = ca[w] / na, cb[w] / nb; m = (p + q) / 2
        if p: t += 0.5 * p * math.log2(p / m)
        if q: t += 0.5 * q * math.log2(q / m)
    return t
def sec_ratio(a, b, size=1500, reps=40):
    ca = [a[i:i + size] for i in range(0, len(a) - size + 1, size)]; cb = [b[i:i + size] for i in range(0, len(b) - size + 1, size)]
    rs = []
    for _ in range(reps):
        a1, a2 = R.sample(ca, 2); b1, b2 = R.sample(cb, 2)
        rs.append(jsd(a1, b1) / ((jsd(a1, a2) + jsd(b1, b2)) / 2))
    rs.sort()
    return {'ratio': sum(rs) / len(rs), 'lo': rs[int(0.05 * reps)], 'hi': rs[int(0.95 * reps) - 1]}
flat = lambda pls: [w for l in pls for t in l for w in t]
def cut_tokens(toks_all, n):
    acc = 0
    for k, t in enumerate(toks_all):
        acc += len(t)
        if acc >= n:
            return k + 1
    return len(toks_all)
res = {}
# reference: one table, two subjects in Latin (chapter 15)
make, H, owner, toks = G['build'](plants + cook)
c = cut_tokens(toks, n)
P1, P2 = make(True, True, 3, toks[:c]), make(True, True, 4, toks[c:])
res['one_table_latin'] = sec_ratio(flat(P1), flat(P2))
# variant A: a table for each section
mA1, HA1, oA1, tA1 = G['build'](plants, deal_seed=101)
mA2, HA2, oA2, tA2 = G['build'](cook, deal_seed=202)
A1, A2 = mA1(True, True, 5), mA2(True, True, 6)
res['A_table_per_section'] = sec_ratio(flat(A1), flat(A2))
res['A_all_measures'] = {'plants': G['all_metrics'](A1), 'cookery': G['all_metrics'](A2)}
shared = len(set(HA1.get('e', [])) & set(HA2.get('e', [])))
res['A_shapes_shared_by_letter_e'] = {'shared': shared, 'section1': len(HA1.get('e', [])), 'section2': len(HA2.get('e', []))}
# variant B: one table, two languages
mB, HB, oB, tB = G['build'](plants + ital)
c = cut_tokens(tB, n)
B1, B2 = mB(True, True, 7, tB[:c]), mB(True, True, 8, tB[c:])
res['B_two_languages'] = sec_ratio(flat(B1), flat(B2))
res['B_all_measures'] = {'latin': G['all_metrics'](B1), 'italian': G['all_metrics'](B2)}
# Voynich pairs, same chunks, for reference (from tests10)
res['voynich_pairs'] = json.load(open(os.path.join(OUT, 'tests10.json')))['sections']['voynich']
res['voynich_metrics'] = G['all_metrics']([l for _, l in G['paras']])
json.dump(res, open(os.path.join(OUT, 'tests11.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if 'measures' not in k and k not in ('voynich_pairs', 'voynich_metrics')})
