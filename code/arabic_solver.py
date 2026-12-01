"""
Voynich -> Arabic substitution test
Usage: python3 arabic_solver.py <data_dir> <out_dir>

Hypothesis tested: each Voynich glyph stands for exactly one Arabic letter
(simple substitution, the "abjad" hypothesis). A codebreaking algorithm
(simulated annealing over glyph->letter mappings, scored by an Arabic letter
trigram model) searches for the mapping that makes the text look most Arabic.

Fairness checks:
  1. VALIDATION  - real Arabic (held-out), encrypted by us -> must be cracked.
  2. WRONG LANG  - Latin encrypted -> shows how many "Arabic words" a solver
                   finds in a text that is certainly NOT Arabic.
  3. NULL        - Voynich letters shuffled (meaningless) -> pure-chance level.
The Voynich result means something only if it clearly beats 2 and 3.
"""
import sys, os, re, math, json, random
import numpy as np
from collections import Counter

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
rng = random.Random(7)
np.random.seed(7)

# ------------------------------------------------------------------ Arabic
NORM = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ؤ': 'و', 'ئ': 'ي'})
AR = list('ابتثجحخدذرزسشصضطظعغفقكلمنهويء')
AIDX = {c: i + 1 for i, c in enumerate(AR)}          # 0 = word boundary
K = len(AR) + 1

verses = [l.translate(NORM).split() for l in open(os.path.join(DATA, 'Arabic.txt'), encoding='utf-8')]
verses = [[w for w in v if all(c in AIDX for c in w)] for v in verses]
order = list(range(len(verses))); rng.shuffle(order)
cut = int(0.8 * len(order))
train = [w for i in order[:cut] for w in verses[i]]
held = [w for i in order[cut:] for w in verses[i]]
VOCAB = set(train)
print(f'Arabic train {len(train)} tokens / vocab {len(VOCAB)}; held-out {len(held)} tokens')

def trigram_lm(words):
    c3 = np.zeros((K, K, K)); c2 = np.zeros((K, K)); c1 = np.zeros(K)
    for w in words:
        s = [0, 0] + [AIDX[c] for c in w] + [0]
        for i in range(2, len(s)):
            c3[s[i - 2], s[i - 1], s[i]] += 1
            c2[s[i - 1], s[i]] += 1
            c1[s[i]] += 1
    p1 = (c1 + 1) / (c1 + 1).sum()
    p2 = (c2 + 0.1) / (c2 + 0.1).sum(1, keepdims=True)
    p3 = (c3 + 0.01) / (c3 + 0.01).sum(2, keepdims=True)
    p = 0.70 * p3 + 0.25 * p2[None, :, :] + 0.05 * p1[None, None, :]
    return np.log2(p)

LM = trigram_lm(train)

# ------------------------------------------------------------------ ciphertext utils
def encode(words):
    """words over any alphabet -> (symbol list, trigram arrays, encoded words)"""
    cnt = Counter(c for w in words for c in w)
    syms = [s for s, _ in cnt.most_common()]
    sidx = {s: i + 1 for i, s in enumerate(syms)}
    tri = Counter()
    enc = []
    for w in words:
        e = [sidx[c] for c in w]
        enc.append(e)
        s = [0, 0] + e + [0]
        for i in range(2, len(s)):
            tri[(s[i - 2], s[i - 1], s[i])] += 1
    keys = np.array(list(tri.keys())); vals = np.array(list(tri.values()), float)
    return syms, (keys[:, 0], keys[:, 1], keys[:, 2], vals), enc

def score(m, T):
    a, b, c, n = T
    return float((n * LM[m[a], m[b], m[c]]).sum())

def solve(words, restarts=12, iters=25000, seed=0):
    syms, T, enc = encode(words)
    G = len(syms)
    assert G <= len(AR), f'{G} symbols > {len(AR)} Arabic letters'
    total = T[3].sum()
    rs = random.Random(seed)
    ar_freq = [AIDX[c] for c, _ in Counter(ch for w in train for ch in w).most_common()]
    best_m, best_s = None, -1e18
    for r in range(restarts):
        m = np.zeros(G + 1, int)
        if r == 0:   # frequency-rank start: most common glyph -> most common letter
            m[1:] = ar_freq[:G]
        else:
            m[1:] = rs.sample(range(1, K), G)
        cur = score(m, T)
        t0, t1 = 0.6 * total / 1000, 0.002 * total / 1000
        for it in range(iters):
            temp = t0 * (t1 / t0) ** (it / iters)
            g = rs.randint(1, G)
            new = m.copy()
            if rs.random() < 0.5:                       # swap two glyphs' letters
                h = rs.randint(1, G)
                new[g], new[h] = m[h], m[g]
            else:                                        # move glyph to an unused letter
                unused = sorted(set(range(1, K)) - set(m[1:].tolist()))
                if not unused:
                    continue
                new[g] = rs.choice(unused)
            s = score(new, T)
            if s > cur or rs.random() < math.exp((s - cur) / temp):
                m, cur = new, s
        if cur > best_s:
            best_m, best_s = m.copy(), cur
    dec = [''.join(AR[best_m[x] - 1] for x in e) for e in enc]
    mapping = {syms[i]: AR[best_m[i + 1] - 1] for i in range(G)}
    return dict(mapping=mapping, decoded=dec, bits_per_char=-best_s / total)

def evaluate(dec):
    n = len(dec)
    hit = [w in VOCAB for w in dec]
    long_idx = [i for i, w in enumerate(dec) if len(w) >= 3]
    hit_long = sum(hit[i] for i in long_idx) / max(1, len(long_idx))
    matched = Counter(w for w, h in zip(dec, hit) if h)
    top_types = [w for w, _ in Counter(dec).most_common(300)]
    type_match = sum(w in VOCAB for w in top_types) / len(top_types)
    return dict(match=sum(hit) / n, match_3plus=hit_long, matched_types=len(matched), type_match=type_match,
                top_matched=matched.most_common(12), top_decoded=Counter(dec).most_common(12))

# ------------------------------------------------------------------ corpora
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voynich_analysis.py')).read()
ns = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), ns)
rows = ns['parse_voynich'](os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
vwords = [ns['merge_glyphs'](t) for r in rows for t in r[3] if ns['valid'](t)]
gc = Counter(''.join(vwords))
vwords = [w for w in vwords if all(gc[c] >= 60 for c in w)]     # drop ultra-rare glyphs (x, z)
f1r_lines = [[ns['merge_glyphs'](t) for t in r[3] if ns['valid'](t)] for r in rows if r[0] == 'f1r']

N = len(held)
def random_cipher(words):
    letters = sorted(set(''.join(words)))
    glyphs = [chr(0x2460 + i) for i in range(len(letters))]
    rs = random.Random(99); rs.shuffle(glyphs)
    key = dict(zip(letters, glyphs))
    return [''.join(key[c] for c in w) for w in words], key

latin = ns['load_language'](os.path.join(DATA, 'Latin.txt'), N)
latin = [w for w in latin if re.fullmatch('[a-z]+', w)]
letters = list(''.join(vwords[:N])); rng.shuffle(letters)
shuf, i = [], 0
for w in vwords[:N]:
    shuf.append(''.join(letters[i:i + len(w)])); i += len(w)

# Voynich-like gibberish: letters generated by a trigram model trained on Voynich
# (same letter habits, zero meaning). If this scores like the real Voynich, the
# "Arabic words" found in Voynich come from its letter structure, not from meaning.
def markov_gibberish(words, n, seed=5):
    rs = random.Random(seed)
    tr = {}
    for w in words:
        s = '^^' + w + '$'
        for i in range(2, len(s)):
            tr.setdefault(s[i - 2:i], Counter())[s[i]] += 1
    out = []
    while len(out) < n:
        ctx, w = '^^', ''
        while True:
            c = tr[ctx]; ch = rs.choices(list(c), weights=list(c.values()))[0]
            if ch == '$' or len(w) > 15:
                break
            w += ch; ctx = ctx[1] + ch
        if w:
            out.append(w)
    return out

experiments = {}
held_ct, key = random_cipher(held)
experiments['Arabic, encrypted by us (validation)'] = held_ct
experiments['Voynich, left-to-right'] = vwords[:N]
experiments['Voynich, right-to-left'] = [w[::-1] for w in vwords[:N]]
experiments['Voynich, all text (34k words)'] = vwords
experiments['Latin, encrypted (wrong language)'] = random_cipher(latin)[0]
experiments['Shuffled Voynich letters (chance)'] = shuf
experiments['Voynich-like gibberish (no meaning)'] = markov_gibberish(vwords, N)

results = {}
for name, words in experiments.items():
    r = solve(words)
    ev = evaluate(r['decoded'])
    if name.startswith('Arabic'):
        inv = {v: k for k, v in key.items()}
        ok = sum(cnt for g, cnt in Counter(''.join(held_ct)).items() if r['mapping'][g] == inv[g])
        ev['letter_accuracy'] = ok / len(''.join(held_ct))
    results[name] = dict(n_words=len(words), bits_per_char=r['bits_per_char'], mapping=r['mapping'], **ev)
    print(f"\n== {name}  ({len(words)} words)")
    print(f"   real-Arabic-word rate {100*ev['match']:.1f}%  | 3+ letters {100*ev['match_3plus']:.1f}%  | top-300 types {100*ev['type_match']:.1f}%"
          f"  | bits/char {r['bits_per_char']:.2f}" + (f"  | letters correct {100*ev['letter_accuracy']:.1f}%" if 'letter_accuracy' in ev else ''))
    print('   top decoded:', ev['top_decoded'][:10])
    print('   top matched:', ev['top_matched'][:10])
    if name == 'Voynich, left-to-right':
        results[name]['f1r'] = [[' '.join(t for t in line), ' '.join(''.join(r['mapping'].get(c, '?') for c in t) for t in line)]
                                for line in f1r_lines]
        for orig, arab in results[name]['f1r'][:6]:
            print('   ', orig, ' => ', arab)

# ------------------------------------------------------------------ split-half key consistency
# A real cipher has ONE key: solving two different halves must give the same key.
def halves(words, block=500):
    a, b = [], []
    for i in range(0, len(words), block):
        (a if (i // block) % 2 == 0 else b).extend(words[i:i + block])
    return a, b

def agreement(words):
    a, b = halves(words)
    ma, mb = solve(a, seed=1)['mapping'], solve(b, seed=2)['mapping']
    cnt = Counter(''.join(words))
    tot = sum(cnt.values())
    same = sum(n for g, n in cnt.items() if g in ma and g in mb and ma[g] == mb[g])
    return same / tot, ma, mb

consistency = {}
for name, words in [('Arabic, encrypted by us (validation)', held_ct),
                    ('Voynich (all text)', vwords),
                    ('Voynich-like gibberish (no meaning)', experiments['Voynich-like gibberish (no meaning)'])]:
    ag, ma, mb = agreement(words)
    consistency[name] = ag
    print(f'\nKEY CONSISTENCY  {name}: {100*ag:.1f}% of letters decoded the same way in both halves')
    if name.startswith('Voynich ('):
        diff = [(g, ma[g], mb[g]) for g, _ in Counter(''.join(words)).most_common(12)]
        print('   glyph: half1 vs half2 ->', diff)
        results['_voynich_halves'] = dict(half1=ma, half2=mb)
results['_consistency'] = consistency

json.dump(results, open(os.path.join(OUT, 'arabic_results.json'), 'w'), ensure_ascii=False, indent=1)
