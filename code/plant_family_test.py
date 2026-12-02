"""Preregistered test I2 (second part): do plant pages whose drawings point to the same family (top candidate of
plant_match.py) share more words than chance? Same statistic, null and power simulation as the family test of chapter 5.
Usage: python3 -I plant_family_test.py <data_dir> <out_dir> <sims>"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'tests9.py')).read()
G = {'__name__': 'tests9_lib', '__file__': os.path.join(HERE, 'tests9.py')}
exec(src[:src.index("# ---------------------------------------------------------------- P1")], G)
blk = src[src.index("# ---------------------------------------------------------------- P1"):src.index("res['P1_observed_p'] = fam_p(T_tok)")]
blk = blk.replace("""fam_of = {}
for f, (ar, lat, fam, use) in PL.P.items():
    if len(T_tok.get(f, [])) >= 30 and SEC.get(f) == 'H':
        fam_of[f] = re.split(r' أو |و(?=ال)', fam)[0]""", """PM = json.load(open(os.path.join(OUT, 'plant_match.json')))
fam_of = {f: fam for f, fam in PM['top_family'].items() if len(T_tok.get(f, [])) >= 30 and SEC.get(f) == 'H'}""")
exec(blk, G)
res = {'pages': len(G['ids']), 'families': len({G['fam_of'][f] for f in G['ids']})}
res['observed_p'] = G['fam_p'](G['T_tok'], 500)
exec(src[src.index("def p1(share):"):src.index("res['P1_families']")], G)
res['power'] = G['detect_curve'](G['p1'], [0.02, 0.05, 0.1])
json.dump(res, open(os.path.join(G['OUT'], 'plant_family_test.json'), 'w'), indent=1)
print(res)
