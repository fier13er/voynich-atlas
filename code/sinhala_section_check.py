"""The section-coherence test of the Elu-Sinhala decipherment (paper V7, section 4.20), run on the undecoded EVA words.
For the 50 most frequent word types: chi-square (df = 4) of their counts over HERBAL / BALNEO / COSMO / RECIPE / PHARMA against
expectations proportional to the section sizes. A one-to-one decoding cannot change these numbers, so whatever the decoded
words show here the EVA words already show. Also: share in BALNEO+RECIPE of the EVA words ending in -edy (the family the paper
reads as preparation-state markers keda/teda/meda/leda/peda).
Usage: python3 -I sinhala_section_check.py <data_dir> <out_dir>"""
import sys, os, re, json
from collections import Counter, defaultdict
D, OUT = sys.argv[1:3]
MAP = {'H': 'HERBAL', 'B': 'BALNEO', 'S': 'RECIPE', 'P': 'PHARMA', 'C': 'COSMO', 'A': 'COSMO', 'Z': 'COSMO'}
sec = {}; cnt = defaultdict(Counter)
for ln in open(os.path.join(D, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = re.match(r'^<(f\w+)>\s+<!.*\$I=(\w)', ln)
    if m: sec[m.group(1)] = MAP.get(m.group(2)); continue
    m = re.match(r'^<(f\w+)\.[^,]+,[@+*=&~](\w)\w*;H>\s*(.*)$', ln.rstrip('\n'))
    if not m or not sec.get(m.group(1)): continue
    t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*?]', '', m.group(3))
    for w in re.split(r'[.,\s=\-]+', t):
        if re.fullmatch(r'[a-z]+', w): cnt[w][sec[m.group(1)]] += 1
S = ['HERBAL', 'BALNEO', 'COSMO', 'RECIPE', 'PHARMA']
tot = Counter()
for w, c in cnt.items(): tot.update(c)
N = sum(tot.values()); share = {s: tot[s] / N for s in S}
top = sorted(cnt, key=lambda w: -sum(cnt[w].values()))[:50]
def chi(c):
    n = sum(c.values()); return sum((c[s] - n * share[s]) ** 2 / (n * share[s]) for s in S)
rows = [(w, sum(cnt[w].values()), round(chi(cnt[w]), 1)) for w in top]
res = {'section_shares': {s: round(share[s], 3) for s in S}, 'tokens': N,
       'top50_p001': sum(1 for _, _, x in rows if x > 18.47), 'top50_p05': sum(1 for _, _, x in rows if x > 9.49), 'top50': rows}
edy = Counter()
for w, c in cnt.items():
    if w.endswith('edy'): edy.update(c)
n = sum(edy.values())
res['edy_family'] = {'tokens': n, 'share_balneo_recipe': round((edy['BALNEO'] + edy['RECIPE']) / n, 3), 'share_herbal': round(edy['HERBAL'] / n, 3),
                     'expected_balneo_recipe': round(share['BALNEO'] + share['RECIPE'], 3)}
json.dump(res, open(os.path.join(OUT, 'sinhala_section_check.json'), 'w'), indent=1)
print({k: v for k, v in res.items() if k != 'top50'})
