"""The thirteen measures of the cipher table, on the ZL transcription (Zandbergen and Landini) instead of Takahashi.
Usage: python3 -I zl_metrics.py <data_Z_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file>"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
pls = [l for _, l in G['paras'] if len(l) >= 1]
m = G['all_metrics'](pls)
json.dump(m, open(os.path.join(G['OUT'], 'zl_cipher_measures.json'), 'w'), indent=1)
print({k: round(v, 3) for k, v in m.items()})
