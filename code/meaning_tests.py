"""
Language-independent "does it carry meaning?" tests, Voynich vs world languages.
Usage: python3 meaning_tests.py <data_dir> <bible_xml_dir> <out_dir>

1. Topic clustering  - extra bits per word from WHERE in the text a word appears
                       (real texts: words gather where their topic is discussed).
2. Local word order  - bits of information between neighbouring words that are
                       lost when words are shuffled inside small 10-word windows
                       (grammar / syntax), so topic effects cannot explain it.
Controls: meaningless Voynich-like gibberish (same letter habits) -> ~0 on both.
"""
import sys, os, json, random, math, glob
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL

DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def mi(s):
    pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())

def local_order(tokens, top=300, win=10, reps=5, seed=4):
    rs = random.Random(seed)
    voc = {w for w, _ in Counter(tokens).most_common(top)}
    seq = [w if w in voc else '<other>' for w in tokens]
    base = 0
    for _ in range(reps):
        t = []
        for i in range(0, len(seq), win):
            blk = seq[i:i + win]; rs.shuffle(blk); t += blk
        base += mi(t) / reps
    return mi(seq) - base

res = {}
vall = AL.voynich_words()
gib = AL.markov_gibberish(vall, AL.NB, seed=11)
res['Voynich'] = dict(clustering=AL.clustering(vall[:AL.NB]), local_order=local_order(vall[:AL.NB]))
res['Voynich-like gibberish'] = dict(clustering=AL.clustering(gib), local_order=local_order(gib))
# Voynich with word order shuffled inside each 10-word window: should lose local order only
print('Voynich', res['Voynich'], '\ngibberish', res['Voynich-like gibberish'], flush=True)
for p in sorted(glob.glob(os.path.join(BIBLES, '*.xml'))):
    name = os.path.basename(p)[:-4]
    if name in AL.SKIP:
        continue
    words = [w for v in AL.load_bible(p) for w in v][:AL.NB]
    res[name] = dict(clustering=AL.clustering(words), local_order=local_order(words))
    print(f"{name:24s} clust {res[name]['clustering']:.3f}  local-order {res[name]['local_order']:.3f}", flush=True)
json.dump(res, open(os.path.join(OUT, 'meaning_tests.json'), 'w'), indent=1)
