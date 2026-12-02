"""Do plant pages whose preferred identifications (plant_prefs.py) share a medieval use (poisons, purgatives, wound herbs, ...)
share more words than chance? Same statistic, null and power simulation as the family test of chapter 5 (tests9.py, P1).
Usage: python3 -I plant_use_test.py <data_dir> <out_dir>"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'tests9.py')).read()
G = {'__name__': 'tests9_lib', '__file__': os.path.join(HERE, 'tests9.py')}
exec(src[:src.index("# ---------------------------------------------------------------- P1")], G)
P = {}; exec(open(os.path.join(HERE, 'plant_prefs.py'), encoding='utf-8').read(), P)
blk = src[src.index("# ---------------------------------------------------------------- P1"):src.index("res['P1_observed_p'] = fam_p(T_tok)")]
blk = blk.replace("""fam_of = {}
for f, (ar, lat, fam, use) in PL.P.items():
    if len(T_tok.get(f, [])) >= 30 and SEC.get(f) == 'H':
        fam_of[f] = re.split(r' أو |و(?=ال)', fam)[0]""", """fam_of = {f: CAT(f) for f in PREF if CAT(f) and CAT(f) != 'other' and len(T_tok.get(f, [])) >= 30 and SEC.get(f) == 'H'}""")
G['CAT'] = P['cat']; G['PREF'] = P['PREF']
exec(blk, G)
res = {'pages': len(G['ids']), 'groups': len({G['fam_of'][f] for f in G['ids']})}
res['observed_p'] = G['fam_p'](G['T_tok'], 500)
exec(src[src.index("def p1(share):"):src.index("res['P1_families']")], G)
res['power'] = G['detect_curve'](G['p1'], [0.02, 0.05, 0.1])
json.dump(res, open(os.path.join(G['OUT'], 'plant_use_test.json'), 'w'), indent=1)
print(res)
