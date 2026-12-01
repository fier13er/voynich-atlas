"""
Testing a famous AI claim (Hauer & Kondrak, 2016/2018): the Voynich text is Hebrew whose
letters were scrambled inside each word (anagrams). They reported that most decoded words
were in a Hebrew dictionary. We apply the same idea - match each decoded word to ANY
Hebrew word with the same letters - and, unlike the original, compare against
(a) real Hebrew that we scrambled and encrypted ourselves, and (b) meaningless
Voynich-like gibberish. Also done for Arabic, Latin and Italian.
Usage: python3 anagram_test.py <data_dir> <bible_xml_dir> <out_dir>
"""
import sys, os, json, random
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL
DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
srt = lambda w: ''.join(sorted(w))

import numpy as np, math

def pair_model(words, letters):
    idx = {c: i for i, c in enumerate(letters)}; K = len(letters)
    C2 = np.full((K, K), 0.01); C1 = np.full(K, 0.1)
    for w in words:
        e = [idx[c] for c in w]
        for c in e:
            C1[c] += 1
        for i in range(len(e)):
            for j in range(i + 1, len(e)):
                C2[e[i], e[j]] += 1; C2[e[j], e[i]] += 1
    return np.log2(C2 / C2.sum()), np.log2(C1 / C1.sum())

def solve_bag(words, L2, L1, restarts=6, iters=20000, seed=0):
    """Order-free codebreaker: scores which letters occur TOGETHER in a word, ignoring order."""
    cnt = Counter(c for w in words for c in w); syms = [s for s, _ in cnt.most_common()]
    si = {s: i for i, s in enumerate(syms)}; G, K = len(syms), L2.shape[0]
    pc = Counter()
    for w in words:
        e = [si[c] for c in w]
        for i in range(len(e)):
            for j in range(i + 1, len(e)):
                pc[(e[i], e[j])] += 1
    k = np.array(list(pc.keys())); n2 = np.array(list(pc.values()), float)
    a, b = k[:, 0], k[:, 1]; g1 = np.array([cnt[s] for s in syms], float)
    sc = lambda m: float((n2 * L2[m[a], m[b]]).sum() + (g1 * L1[m]).sum())
    rs = random.Random(seed); inj = G <= K; best = (-1e18, None)
    order = list(np.argsort(-L1))
    for r in range(restarts):
        m = np.array(order[:G] if (r == 0 and inj) else (rs.sample(range(K), G) if inj else [rs.randrange(K) for _ in range(G)]))
        cur = sc(m); tot = n2.sum() + g1.sum(); t0, t1 = 0.6 * tot / 1000, 0.002 * tot / 1000
        for it in range(iters):
            temp = t0 * (t1 / t0) ** (it / iters); new = m.copy(); g = rs.randrange(G)
            if rs.random() < 0.5:
                h = rs.randrange(G); new[g], new[h] = m[h], m[g]
            elif inj:
                free = [x for x in range(K) if x not in set(m.tolist())]
                if not free: continue
                new[g] = rs.choice(free)
            else:
                new[g] = rs.randrange(K)
            s2 = sc(new)
            if s2 > cur or rs.random() < math.exp((s2 - cur) / temp):
                m, cur = new, s2
        if cur > best[0]:
            best = (cur, m.copy())
    return best[1], syms

AL.init()
res = {}
for L in ['Hebrew', 'Arabic', 'Latin', 'Italian']:
    verses = AL.load_bible(os.path.join(BIBLES, L + '.xml'))
    rs = random.Random(3); order = list(range(len(verses))); rs.shuffle(order); cut = int(0.8 * len(order))
    train = [w for i in order[:cut] for w in verses[i]]
    held = [w for i in order[cut:] for w in verses[i]][:AL.N]
    letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
    held = [w for w in held if all(c in set(letters) for c in w)]
    L2, L1 = pair_model(train, letters); vocab = {srt(w) for w in train}
    hl = sorted(set(''.join(held)))
    key = dict(zip(hl, random.Random(9).sample(hl, len(hl))))
    shuffle = random.Random(11)
    ct = [''.join(shuffle.sample([key[c] for c in w], len(w))) for w in held]   # scramble + encrypt
    out = {}
    for tag, words in [('validation', ct), ('voynich', AL.VW), ('gibberish', AL.GIB)]:
        m, syms = solve_bag(words, L2, L1)
        mp = {s: letters[m[i]] for i, s in enumerate(syms)}
        dec = [srt(''.join(mp[c] for c in w)) for w in words]
        out[tag] = dict(rate_all=sum(w in vocab for w in dec) / len(dec),
                        rate_3plus=sum(len(w) >= 3 and w in vocab for w in dec) / max(1, sum(len(w) >= 3 for w in dec)))
    res[L] = out
    print(f"{L:8s} words found in dictionary (any letter order), all / 3+ letters:  "
          f"validation {100*out['validation']['rate_all']:.0f}% / {100*out['validation']['rate_3plus']:.0f}%   "
          f"Voynich {100*out['voynich']['rate_all']:.0f}% / {100*out['voynich']['rate_3plus']:.0f}%   "
          f"gibberish {100*out['gibberish']['rate_all']:.0f}% / {100*out['gibberish']['rate_3plus']:.0f}%", flush=True)
json.dump(res, open(os.path.join(OUT, 'anagram_test.json'), 'w'), indent=1)
