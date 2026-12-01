"""
How are Voynich words built? Two tests borrowed from successful decipherments.
Usage: python3 word_building.py <data_dir> <bible_xml_dir> <out_dir>

1. FIXED ORDER: give every letter (or glyph) a rank = its average position inside words.
   What share of words keep their letters in rank order (never stepping back)?
   A script whose words are assembled from slots in a fixed order scores high.
2. KOBER GRID (the method Alice Kober used before Linear B was read): find stems that
   take several different endings, as Latin domin-us / domin-i / domin-o do. A rich grid
   = inflection (grammar); we measure how many stems take 3+ endings and how freely
   endings combine with stems.
Each measure is run on the Voynich, on meaningless Voynich-like gibberish, and on
real languages, so the numbers can be compared.
"""
import sys, os, json, math, re
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL
DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
NAME = {'C': 'ch', 'S': 'sh', 'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'N': 'ii', 'M': 'iii'}

def fixed_order(words):
    pos = defaultdict(list)
    for w in words:
        if len(w) < 2:
            continue
        for i, c in enumerate(w):
            pos[c].append(i / (len(w) - 1))
    rank = {c: sum(v) / len(v) for c, v in pos.items()}
    multi = [w for w in words if len(w) >= 3]
    ok = sum(all(rank[a] <= rank[b] for a, b in zip(w, w[1:])) for w in multi)
    return ok / len(multi), sorted(rank, key=rank.get)

def kober(words, n_end=12, min_stem=2):
    types = Counter(words)
    # candidate endings = most common word-final strings of length 1-3
    ends = Counter()
    for w, c in types.items():
        for k in (1, 2, 3):
            if len(w) > k + min_stem - 1:
                ends[w[-k:]] += c
    top_ends = [e for e, _ in ends.most_common(n_end)]
    stems = defaultdict(set)
    for w in types:
        for e in top_ends:
            if w.endswith(e) and len(w) - len(e) >= min_stem:
                stems[w[:-len(e)]].add(e)
    common = [s for s, _ in Counter({s: sum(types[s + e] for e in es) for s, es in stems.items()}).most_common(200)]
    rich = sum(len(stems[s]) >= 3 for s in common) / len(common)
    avg = sum(len(stems[s]) for s in common) / len(common)
    best = sorted(common, key=lambda s: (-len(stems[s]), -sum(types[s + e] for e in stems[s])))[:8]
    return dict(share_stems_3plus_endings=rich, avg_endings_per_stem=avg, endings=top_ends,
                examples=[(s, sorted(stems[s], key=lambda e: -types[s + e])) for s in best])

res = {}
V = [VA['merge_glyphs'](t) for r in VA['parse_voynich'](os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
     for t in r[3] if VA['valid'](t)]
GIB = AL.markov_gibberish(V, len(V), seed=17)
texts = {'Voynich': V, 'Voynich-like gibberish': GIB}
for L in ['Latin', 'Italian', 'German', 'Arabic', 'Hebrew', 'Turkish', 'Hungarian', 'Greek', 'Finnish', 'Czech']:
    texts[L] = [w for v in AL.load_bible(os.path.join(BIBLES, L + '.xml')) for w in v][:len(V)]
for name, words in texts.items():
    fo, order = fixed_order(words)
    kb = kober(words)
    res[name] = dict(fixed_order=fo, order=order, **kb)
    print(f"{name:24s} words in fixed letter order {100*fo:5.1f}%   stems with 3+ endings {100*kb['share_stems_3plus_endings']:5.1f}%   "
          f"endings/stem {kb['avg_endings_per_stem']:.2f}")
v = res['Voynich']
print('\nVoynich glyph order (start -> end of word):', ' < '.join(NAME.get(c, c) for c in v['order']))
print('Voynich common endings:', [''.join(NAME.get(c, c) for c in e) for e in v['endings']])
for s, es in v['examples']:
    print('  stem', ''.join(NAME.get(c, c) for c in s), '+', ['-' + ''.join(NAME.get(c, c) for c in e) for e in es])
print('Latin examples:', [(s, es) for s, es in res['Latin']['examples'][:4]])
json.dump(res, open(os.path.join(OUT, 'word_building.json'), 'w'), ensure_ascii=False, indent=1)
