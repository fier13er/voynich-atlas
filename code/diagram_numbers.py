"""Preregistered test I4: numbers in the diagrams, counted from the transcription.
For every astronomical and cosmological diagram, the transcription gives the number of radial texts inside and outside
(Ri, Ro: one per sector or ray), star labels (Ls), other labels (L0, La) and rings of circular text (Cc).
Hypotheses: 28 lunar mansions, 36 decans, 12 signs, 7 planets, 4 elements. For each number, the diagrams with a count equal to it
are compared with what the spread of all counts predicts near that number (exact binomial, Bonferroni over five numbers).
Zodiac: labels per sign against 30 (degrees of a sign) and against the days of the month the sign falls in.
Usage: python3 -I diagram_numbers.py <data_dir> <out_dir>"""
import sys, os, re, json, math
from collections import Counter, defaultdict
DATA, OUT = sys.argv[1:3]
LOC = re.compile(r'^<(f\w+)\.([^,]+),([@+*=&~])(\w)(\w*);H>')
c = defaultdict(Counter)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw)
    if m:
        c[m.group(1)][m.group(4) + m.group(5)] += 1
DIAG = ['f57v', 'f67r1', 'f67r2', 'f67v2', 'f67v1', 'f68r1', 'f68r2', 'f68r3', 'f68v3', 'f68v2', 'f68v1', 'f69r', 'f69v', 'f70r1', 'f70r2']
KINDS = ['Ri', 'Ro', 'Ls', 'L0', 'La', 'Cc']
counts = {f: {k: c[f][k] for k in KINDS if c[f][k]} for f in DIAG}
vals = [v for d in counts.values() for v in d.values()]
def binom_sf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
res = {'counts': counts, 'n_values': len(vals), 'diagrams': len(DIAG), 'hypotheses': {}}
for N, name in [(28, 'lunar mansions'), (36, 'decans'), (12, 'signs'), (7, 'planets'), (4, 'elements')]:
    hits = sum(1 for v in vals if v == N)
    near = sum(1 for v in vals if abs(v - N) <= 3)
    p_exact = max(near, 1) / 7 / len(vals)         # chance that a count lands exactly on N, from the counts around it
    pv = binom_sf(hits, len(vals), p_exact)
    res['hypotheses'][str(N)] = {'name': name, 'hits': hits, 'where': [f'{f}:{k}' for f, d in counts.items() for k, v in d.items() if v == N],
                                  'expected': p_exact * len(vals), 'p': pv, 'p_bonferroni': min(1.0, 5 * pv)}
ZOD = [('f70v2', 'Pisces', 31), ('f70v1+f71r', 'Aries', 30), ('f71v+f72r1', 'Taurus', 31), ('f72r2', 'Gemini', 30), ('f72r3', 'Cancer', 31),
       ('f72v3', 'Leo', 31), ('f72v2', 'Virgo', 30), ('f72v1', 'Libra', 31), ('f73r', 'Scorpio', 30), ('f73v', 'Sagittarius', 31)]
# month the sign mostly falls in (Julian calendar of the 15th century: March for Pisces, April for Aries, ...) and its days
z = []
for key, sign, days in ZOD:
    n = sum(c[f]['Lz'] for f in key.split('+'))
    z.append({'pages': key, 'sign': sign, 'labels': n, 'month_days': days})
res['zodiac'] = z
res['zodiac_equal_30'] = sum(1 for r in z if r['labels'] == 30)
res['zodiac_31_day_months'] = sum(1 for r in z if r['month_days'] == 31)
res['zodiac_31_labels_in_31_day_months'] = sum(1 for r in z if r['month_days'] == 31 and r['labels'] == 31)
json.dump(res, open(os.path.join(OUT, 'diagram_numbers.json'), 'w'), indent=1)
print(json.dumps(res['hypotheses'], indent=0)[:1500]); print(z, res['zodiac_equal_30'])
