"""
Letter shapes: are some Voynich glyphs decorative variants (allographs) of others?
Usage: python3 allographs.py <data_dir> <bible_xml_dir> <out_dir>
Two glyphs that are the same letter in different dress should (a) appear in the same
company - the same glyphs before and after them - and (b) differ only in WHERE they
are used (e.g. a fancy form at the start of a paragraph, like a capital letter).
Validation: in German text we turn 'k' into a fancy 'K' on the first line of each verse
(our "paragraph") and check that the method pairs K with k.
"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL
DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NAME = {'C': 'ch', 'S': 'sh', 'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'N': 'ii', 'M': 'iii'}

def profiles(words):
    L, R = defaultdict(Counter), defaultdict(Counter)
    for w in words:
        s = '^' + w + '$'
        for i in range(1, len(s) - 1):
            L[s[i]][s[i - 1]] += 1; R[s[i]][s[i + 1]] += 1
    return L, R

def cos(a, b):
    keys = set(a) | set(b)
    na = math.sqrt(sum(v * v for v in a.values())); nb = math.sqrt(sum(v * v for v in b.values()))
    return sum(a[k] * b[k] for k in keys) / (na * nb) if na and nb else 0

def nearest(words, targets, top=3, min_count=50):
    L, R = profiles(words)
    cnt = Counter(''.join(words))
    pool = [g for g, n in cnt.items() if n >= min_count]
    out = {}
    for t in targets:
        sims = sorted(((g, (cos(L[t], L[g]) + cos(R[t], R[g])) / 2) for g in pool if g != t), key=lambda x: -x[1])
        out[t] = sims[:top]
    return out

res = {}
# validation: German, 'k' -> 'K' in the first 8 words of every verse
verses = AL.load_bible(os.path.join(BIBLES, 'German.xml'))[:6000]
words = []
for v in verses:
    for i, w in enumerate(v):
        words.append(w.replace('k', 'K') if i < 8 else w)
nv = nearest(words, ['K'])
print('VALIDATION German, fancy K hidden at verse starts -> nearest:', nv['K'])
res['validation'] = nv['K']

# Voynich
rows = []
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
V = [VA['merge_glyphs'](t) for r in VA['parse_voynich'](os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
     for t in r[3] if VA['valid'](t)]
nn = nearest(V, ['p', 'f', 'P', 'F', 'k', 't', 'K', 'T'], top=3, min_count=60)
for t, l in nn.items():
    print(f'VOYNICH {NAME.get(t, t):4s} keeps company like:', [(NAME.get(g, g), round(s, 3)) for g, s in l])
res['voynich'] = {NAME.get(t, t): [(NAME.get(g, g), s) for g, s in l] for t, l in nn.items()}
json.dump(res, open(os.path.join(OUT, 'allographs.json'), 'w'), indent=1)
