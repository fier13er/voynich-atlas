"""
Hunting for decoy symbols ("nulls"), the trick that hid the Copiale cipher.
Usage: python3 null_hunt.py <data_dir> <bible_xml_dir> <out_dir>

Idea: if a glyph (or a word) is a meaningless filler, deleting it should make the rest
look MORE like real language:
  - letters less predictable (h2 rises toward the 3.1-3.6 bits of real languages)
  - more grammar between neighbouring words (local word-order information rises)
Validation first: we hide a null symbol inside real Latin and Italian (encrypted), and
check that the method points at it.
"""
import sys, os, json, random, math
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL
DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def h2(words):
    s = ' '.join(words)
    uni = Counter(s[:-1]); bi = Counter(s[i:i + 2] for i in range(len(s) - 1))
    H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
    return H(bi) - H(uni)

def mi(s):
    pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())

def local_order(tokens, top=300, win=10, reps=3, seed=4):
    rs = random.Random(seed)
    voc = {w for w, _ in Counter(tokens).most_common(top)}
    seq = [w if w in voc else '<o>' for w in tokens]
    base = 0
    for _ in range(reps):
        t = []
        for i in range(0, len(seq), win):
            blk = seq[i:i + win]; rs.shuffle(blk); t += blk
        base += mi(t) / reps
    return mi(seq) - base

def scan(words, label):
    """Remove each frequent glyph in turn; report change in h2 and local order."""
    base_h, base_o = h2(words), local_order(words)
    rows = []
    for g, n in Counter(''.join(words)).most_common(22):
        w2 = [w.replace(g, '') for w in words]
        w2 = [w for w in w2 if w]
        rows.append(dict(glyph=g, count=n, dh2=h2(w2) - base_h, dorder=local_order(w2) - base_o))
    rows.sort(key=lambda r: -(r['dh2'] / 0.5 + r['dorder'] / 0.05))
    print(f'\n{label}: base h2 {base_h:.2f}, local order {base_o:.3f}')
    for r in rows[:6]:
        print(f"   remove {r['glyph']!r:6s} (n={r['count']:5d})  h2 {r['dh2']:+.2f}  order {r['dorder']:+.3f}")
    return dict(base_h2=base_h, base_order=base_o, rows=rows)

res = {}
# ---------------- validation: hide a null inside real text
for L in ['Latin', 'Italian']:
    words = [w for v in AL.load_bible(os.path.join(BIBLES, L + '.xml')) for w in v][:30000]
    rs = random.Random(5)
    with_null = []
    for w in words:                                  # insert '#' at a random spot in 30% of words
        if rs.random() < 0.3:
            i = rs.randint(0, len(w)); w = w[:i] + '#' + w[i:]
        with_null.append(w)
    letters = sorted(set(''.join(with_null)))
    key = dict(zip(letters, [chr(0x2460 + i) for i in random.Random(8).sample(range(len(letters)), len(letters))]))
    ct = [''.join(key[c] for c in w) for w in with_null]
    r = scan(ct, f'VALIDATION {L} with a hidden null (true null = {key["#"]!r})')
    r['true_null'] = key['#']; r['rank_of_true_null'] = [x['glyph'] for x in r['rows']].index(key['#']) + 1
    print(f"   -> the real null ranks #{r['rank_of_true_null']}")
    res[f'validation_{L}'] = r

# ---------------- Voynich
V = AL.voynich_words()[:30000]
res['voynich_glyphs'] = scan(V, 'VOYNICH glyphs')

# ---------------- whole words as possible nulls
base_h, base_o = h2(V), local_order(V)
wrows = []
for w, n in Counter(V).most_common(25):
    w2 = [x for x in V if x != w]
    wrows.append(dict(word=w, count=n, dh2=h2(w2) - base_h, dorder=local_order(w2) - base_o))
wrows.sort(key=lambda r: -r['dorder'])
print('\nVOYNICH words removed (biggest gain in word order first):')
for r in wrows[:6]:
    print(f"   remove {r['word']!r:10s} (n={r['count']:4d})  h2 {r['dh2']:+.3f}  order {r['dorder']:+.4f}")
res['voynich_words'] = wrows
json.dump(res, open(os.path.join(OUT, 'null_hunt.json'), 'w'), indent=1)
