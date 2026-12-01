"""
Which Voynich glyphs behave like vowels? Sukhotin's algorithm (1962): vowels and
consonants tend to alternate, so the letters that most often sit next to many others
are vowels. Validated first on ~30 languages written in the Latin alphabet.
Usage: python3 sukhotin.py <data_dir> <bible_xml_dir> <out_dir>
"""
import sys, os, json, glob
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL
DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def sukhotin(words):
    M = defaultdict(Counter); letters = set()
    for w in words:
        letters.update(w)
        for a, b in zip(w, w[1:]):
            if a != b:
                M[a][b] += 1; M[b][a] += 1
    s = {c: sum(M[c].values()) for c in letters}
    vowels, cons = [], set(letters)
    while True:
        c = max(cons, key=lambda x: s[x], default=None)
        if c is None or s[c] <= 0:
            break
        vowels.append(c); cons.remove(c)
        for k in cons:
            s[k] -= 2 * M[k][c]
    return vowels

TRUE_V = set('aeiouy')
acc = {}
for p in sorted(glob.glob(os.path.join(BIBLES, '*.xml'))):
    name = os.path.basename(p)[:-4]
    if name in AL.SKIP:
        continue
    words = [w for v in AL.load_bible(p) for w in v][:30000]
    cnt = Counter(''.join(words))
    if not set(cnt) <= set('abcdefghijklmnopqrstuvwxyz') or len(cnt) < 15:
        continue                                   # Latin-alphabet languages only
    found = set(sukhotin(words))
    tot = sum(cnt.values())
    acc[name] = sum(n for c, n in cnt.items() if (c in found) == (c in TRUE_V)) / tot
print(f'VALIDATION on {len(acc)} Latin-alphabet languages: letters (by frequency) classified correctly '
      f'median {100*sorted(acc.values())[len(acc)//2]:.0f}%, worst {100*min(acc.values()):.0f}%')

NAME = {'C': 'ch', 'S': 'sh', 'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'N': 'ii', 'M': 'iii'}
V = AL.voynich_words()
vv = sukhotin(V)
cnt = Counter(''.join(V)); tot = sum(cnt.values())
share = sum(cnt[c] for c in vv) / tot
print('VOYNICH vowel-like glyphs:', [NAME.get(c, c) for c in vv], f'= {100*share:.0f}% of all glyphs')
# for comparison: vowel share in languages
vs = []
for p in ['Latin', 'Italian', 'German', 'Czech', 'Hungarian', 'Turkish']:
    words = [w for v in AL.load_bible(os.path.join(BIBLES, p + '.xml')) for w in v][:30000]
    c = Counter(''.join(words)); vs.append(sum(c[x] for x in 'aeiouy') / sum(c.values()))
print(f'vowel share in 6 European languages: {100*min(vs):.0f}-{100*max(vs):.0f}%')
# alternation: how often a word alternates vowel/consonant at each step
def alternation(words, V):
    a = n = 0
    for w in words:
        for x, y in zip(w, w[1:]):
            n += 1; a += (x in V) != (y in V)
    return a / n
print(f'vowel/consonant alternation: Voynich {100*alternation(V, set(vv)):.0f}%')
json.dump(dict(validation=acc, voynich_vowels=[NAME.get(c, c) for c in vv], voynich_vowel_share=share,
               european_vowel_share=[min(vs), max(vs)], voynich_alternation=alternation(V, set(vv))),
          open(os.path.join(OUT, 'sukhotin.json'), 'w'), indent=1)
