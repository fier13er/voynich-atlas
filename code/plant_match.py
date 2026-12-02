"""Trait-based candidates for every herbal page (preregistered test I2).
Each page's coded traits (plant_codes.py) are scored against every plant of plant_ref.py; the three best candidates and
their scores are kept, and compared with the proposals compiled from the literature (plants.py).
Usage: python3 -I plant_match.py <out_dir>"""
import sys, os, json, random, re
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plant_codes as PC, plant_ref as PR, plants as PL
OUT = sys.argv[1]
V = PC.load(); REF = PR.load()
W = {'root': 1.0, 'stem': 0.5, 'arr': 1.5, 'leaf': 2.0, 'margin': 1.0, 'flower': 2.0, 'fcol': 1.0, 'fruit': 1.0}
NEAR = {('root', 'T', 'U'): .5, ('root', 'R', 'U'): .5, ('root', 'F', 'T'): .3, ('root', 'R', 'F'): .3, ('root', 'B', 'U'): .5,
        ('stem', 'S', 'Br'): .5, ('stem', 'Br', 'M'): .5, ('stem', 'S', 'N'): .5, ('stem', 'M', 'N'): .5,
        ('arr', 'W', 'Bas'): .5, ('arr', 'One', 'Bas'): .5, ('arr', 'W', 'O'): .3,
        ('leaf', 'dis', 'pinn'): .5, ('leaf', 'dis', 'palm'): .5, ('leaf', 'ov', 'lan'): .5, ('leaf', 'ov', 'rnd'): .5,
        ('leaf', 'hrt', 'ov'): .5, ('leaf', 'lin', 'lan'): .5, ('leaf', 'hrt', 'rnd'): .5, ('leaf', 'palm', 'rnd'): .3,
        ('margin', 'T', 'L'): .5,
        ('flower', 'bell', 'single'): .5, ('flower', 'spike', 'cluster'): .5, ('flower', 'umb', 'cluster'): .5,
        ('flower', 'comp', 'single'): .3, ('flower', 'umb', 'comp'): .3, ('flower', 'none', 'single'): .2}
def sim(field, a, b):
    if field == 'fcol':
        A, B = set(a) - {'n'}, set(b) - {'n'}
        if not A or not B:
            return 1.0 if A == B else 0.3
        return len(A & B) / len(A | B)
    if a == b:
        return 1.0
    return NEAR.get((field, a, b), NEAR.get((field, b, a), 0.0))
def score(v, r):
    return sum(W[k] * sim(k, v[k], r[k]) for k in W) / sum(W.values())
def genus_tokens(name):
    return {t.lower() for t in re.split(r'[\s/,?]+', name) if t and t[0].isupper()}
def matches(prop, latin):
    a = genus_tokens(prop); b = genus_tokens(latin)
    return bool(a & b) or (prop.startswith('Umbelliferae') and latin in [r['latin'] for r in REF if r['family'] == 'Apiaceae'])
res = {'pages': {}, 'reference_plants': len(REF)}
in3 = in10 = haveprop = 0; rank_of_prop = []
for f, v in V.items():
    sc = sorted(((score(v, r), r) for r in REF), key=lambda x: -x[0])
    top = [{'latin': r['latin'], 'arabic': r['arabic'], 'family': r['family'], 'score': round(s, 3)} for s, r in sc[:3]]
    prop = PL.P.get(f, (None, None, None, None))[1]
    pr = None
    if prop:
        haveprop += 1
        pr = next((k + 1 for k, (s, r) in enumerate(sc) if matches(prop, r['latin'])), None)
        if pr:
            rank_of_prop.append(pr)
            in3 += pr <= 3; in10 += pr <= 10
    res['pages'][f] = {'traits': v, 'top3': top, 'proposal': prop, 'proposal_rank': pr,
                       'proposal_in_reference': pr is not None, 'gap12': round(sc[0][0] - sc[1][0], 3)}
# chance: shuffle the proposals among the pages, same ranking
R = random.Random(5)
pages = [f for f in V if PL.P.get(f)]
props = [PL.P[f][1] for f in pages]
ranked = {f: [r['latin'] for s, r in sorted(((score(V[f], r), r) for r in REF), key=lambda x: -x[0])] for f in pages}
def count_in3(assign):
    return sum(1 for f, p in assign.items() if any(matches(p, l) for l in ranked[f][:3]))
obs = count_in3(dict(zip(pages, props)))
null = []
for _ in range(2000):
    sh = props[:]; R.shuffle(sh); null.append(count_in3(dict(zip(pages, sh))))
res['agreement'] = {'pages_with_proposal': haveprop, 'proposal_in_reference': len(rank_of_prop), 'in_top3': in3, 'in_top10': in10,
                    'median_rank': sorted(rank_of_prop)[len(rank_of_prop) // 2] if rank_of_prop else None,
                    'null_mean_in_top3': sum(null) / len(null), 'null_95': sorted(null)[int(0.95 * len(null))],
                    'p': (sum(1 for x in null if x >= obs) + 1) / (len(null) + 1)}
res['top_family'] = {f: d['top3'][0]['family'] for f, d in res['pages'].items()}
res['family_counts'] = dict(Counter(res['top_family'].values()).most_common())
res['wrap_share'] = sum(int(v['wrap']) for v in V.values()) / len(V)
res['trait_counts'] = {k: dict(Counter(v[k] for v in V.values()).most_common()) for k in PC.FIELDS}
json.dump(res, open(os.path.join(OUT, 'plant_match.json'), 'w'), ensure_ascii=False, indent=1)
print(res['agreement']); print(res['family_counts']); print('wrap', res['wrap_share'])
for f in list(V)[:8]:
    d = res['pages'][f]; print(f, [(t['latin'], t['score']) for t in d['top3']], d['proposal'], d['proposal_rank'])
