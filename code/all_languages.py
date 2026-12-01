"""
Voynich vs ~100 world languages
Usage: python3 all_languages.py <data_dir> <bible_xml_dir> <out_dir>

Part A - codebreaking test in every language (simple substitution: one Voynich
glyph = one letter / syllable sign of that language). For each language:
  validation : real text of that language, encrypted by us  -> must be cracked
  voynich    : Voynich text                                  -> real words found?
  gibberish  : meaningless text built from Voynich letter habits -> chance level
Part B - language-independent tests of meaning (no decipherment needed):
  topic clustering : do words gather in particular parts of the text (topics)?
  word order       : does each word depend on the word before it (grammar)?
"""
import sys, os, re, math, json, random, unicodedata, glob
import numpy as np
from collections import Counter
from multiprocessing import Pool

DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
N = 12000          # words per codebreaking experiment
NB = 30000         # words per meaning test
SKIP = {'Chinese', 'Chinese-tok', 'Japanese', 'Japanese-tok', 'Thai-tok', 'Vietnamese-tok',
        'English-WEB', "K'iche'-NT-SIL"}   # logographic scripts / duplicate editions

# ------------------------------------------------------------------ corpora
def load_bible(path):
    txt = open(path, encoding='utf-8').read()
    verses = []
    for s in re.findall(r'<seg[^>]*>(.*?)</seg>', txt, flags=re.S):
        s = unicodedata.normalize('NFD', s.lower())
        s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
        ws = [''.join(c for c in w if c.isalpha()) for w in s.split()]
        ws = [w for w in ws if w]
        if ws:
            verses.append(ws)
    cnt = Counter(c for v in verses for w in v for c in w)
    tot, keep, acc = sum(cnt.values()), set(), 0
    for c, n in cnt.most_common():          # letters covering 99.8% of text, max 120
        if acc / tot >= 0.998 or len(keep) >= 120:
            break
        keep.add(c); acc += n
    verses = [[w for w in v if all(c in keep for c in w)] for v in verses]
    return [v for v in verses if v]

def voynich_words():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voynich_analysis.py')).read()
    ns = {}
    exec(src.split('# ---------------------------------------------------------------- run')[0]
         .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
         .replace('os.makedirs(OUT, exist_ok=True)', ''), ns)
    rows = ns['parse_voynich'](os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
    vw = [ns['merge_glyphs'](t) for r in rows for t in r[3] if ns['valid'](t)]
    top = {g for g, _ in Counter(''.join(vw)).most_common(22)}
    return [w for w in vw if all(c in top for c in w)]

def markov_gibberish(words, n, seed=5):
    rs = random.Random(seed); tr = {}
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

def interleave(words, block=500):
    a, b = [], []
    for i in range(0, len(words), block):
        (a if (i // block) % 2 == 0 else b).extend(words[i:i + block])
    return a + b

# ------------------------------------------------------------------ language model + solver
def build_lm(words, letters):
    idx = {c: i + 1 for i, c in enumerate(letters)}
    K = len(letters) + 1
    seq = []
    for w in words:
        seq += [0, 0] + [idx[c] for c in w] + [0]
    s = np.array(seq, dtype=np.int64)
    a, b, c = s[:-2], s[1:-1], s[2:]
    ok = ~((c == 0) & (b == 0))                       # skip "0 0 0"-like padding artefacts
    c3 = np.bincount((a * K + b) * K + c, weights=ok.astype(float), minlength=K ** 3).reshape(K, K, K)
    c2 = c3.sum(0); c1 = c2.sum(0)
    p1 = (c1 + 1) / (c1 + 1).sum()
    p2 = (c2 + 0.1) / (c2 + 0.1).sum(1, keepdims=True)
    p3 = (c3 + 0.01) / (c3 + 0.01).sum(2, keepdims=True)
    return np.log2(0.70 * p3 + 0.25 * p2[None] + 0.05 * p1[None, None]), idx

def solve(words, LM, letter_freq_order, restarts=6, iters=20000, seed=0):
    cnt = Counter(c for w in words for c in w)
    syms = [s for s, _ in cnt.most_common()]
    sidx = {s: i + 1 for i, s in enumerate(syms)}
    tri = Counter()
    enc = []
    for w in words:
        e = [sidx[c] for c in w]; enc.append(e)
        s = [0, 0] + e + [0]
        for i in range(2, len(s)):
            tri[(s[i - 2], s[i - 1], s[i])] += 1
    k = np.array(list(tri.keys())); n = np.array(list(tri.values()), float)
    A_, B_, C_ = k[:, 0], k[:, 1], k[:, 2]
    G, K = len(syms), LM.shape[0]
    A = K - 1
    injective = G <= A
    total = n.sum()
    rs = random.Random(seed)
    sc = lambda m: float((n * LM[m[A_], m[B_], m[C_]]).sum())
    best_m, best = None, -1e18
    for r in range(restarts):
        m = np.zeros(G + 1, int)
        if r == 0:
            m[1:] = [letter_freq_order[i % A] for i in range(G)]
        elif injective:
            m[1:] = rs.sample(range(1, K), G)
        else:
            m[1:] = [rs.randint(1, A) for _ in range(G)]
        cur = sc(m)
        t0, t1 = 0.6 * total / 1000, 0.002 * total / 1000
        for it in range(iters):
            temp = t0 * (t1 / t0) ** (it / iters)
            g = rs.randint(1, G); new = m.copy()
            if rs.random() < 0.5:
                h = rs.randint(1, G); new[g], new[h] = m[h], m[g]
            elif injective:
                used = set(m[1:].tolist())
                free = [x for x in range(1, K) if x not in used]
                if not free:
                    continue
                new[g] = rs.choice(free)
            else:
                new[g] = rs.randint(1, A)
            s = sc(new)
            if s > cur or rs.random() < math.exp((s - cur) / temp):
                m, cur = new, s
        if cur > best:
            best_m, best = m.copy(), cur
    return best_m, syms, enc, -best / total

def word_rate(dec, vocab):
    L = [w for w in dec if len(w) >= 3]
    return sum(w in vocab for w in L) / max(1, len(L))

# ------------------------------------------------------------------ meaning tests
def H(c):
    t = sum(c.values()); return -sum(v / t * math.log2(v / t) for v in c.values())

def clustering(tokens, P=16, minf=15, reps=5, seed=1):
    """Average extra 'topic information' (bits per word) from where words appear in the text."""
    rs = random.Random(seed)
    def ent(toks):
        size = len(toks) // P
        pos = {}
        for i, w in enumerate(toks[:P * size]):
            pos.setdefault(w, Counter())[i // size] += 1
        return pos
    real = ent(tokens)
    words = [w for w, c in real.items() if sum(c.values()) >= minf]
    rand = Counter()
    for _ in range(reps):
        t = tokens[:]; rs.shuffle(t); e = ent(t)
        for w in words:
            rand[w] += H(e[w]) / reps
    f = {w: sum(real[w].values()) for w in words}
    return sum(f[w] * (rand[w] - H(real[w])) for w in words) / sum(f.values())

def order_info(tokens, top=300, reps=5, seed=2):
    """Information (bits) carried by word order: MI(adjacent words) minus shuffled baseline."""
    rs = random.Random(seed)
    voc = {w for w, _ in Counter(tokens).most_common(top)}
    seq = [w if w in voc else '<other>' for w in tokens]
    def mi(s):
        pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
        return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())
    base = 0
    for _ in range(reps):
        t = seq[:]; rs.shuffle(t); base += mi(t) / reps
    return mi(seq) - base

# ------------------------------------------------------------------ per language
VW = None; GIB = None; GIB_B = None
def init():
    global VW, GIB, GIB_B
    vall = voynich_words()
    VW = interleave(vall)[:N]
    GIB = markov_gibberish(vall, N)
    GIB_B = markov_gibberish(vall, NB, seed=11)

def run_language(path):
    name = os.path.basename(path)[:-4]
    try:
        verses = load_bible(path)
        rs = random.Random(3)
        order = list(range(len(verses))); rs.shuffle(order)
        cut = int(0.8 * len(order))
        train = [w for i in order[:cut] for w in verses[i]]
        held = [w for i in order[cut:] for w in verses[i]][:N]
        letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
        held = [w for w in held if all(c in set(letters) for c in w)]
        LM, idx = build_lm(train, letters)
        vocab = set(train)
        freq_order = [idx[c] for c in letters]
        out = dict(language=name, alphabet=len(letters), train_tokens=len(train))
        # validation: encrypt held-out text with a random key
        hl = sorted(set(''.join(held)))
        key = dict(zip(hl, random.Random(9).sample(hl, len(hl))))
        ct = [''.join(key[c] for c in w) for w in held]
        m, syms, enc, bpc = solve(ct, LM, freq_order)
        dec = [''.join(letters[m[x] - 1] for x in e) for e in enc]
        inv = {v: k for k, v in key.items()}
        out['validation_rate'] = word_rate(dec, vocab)
        out['validation_letters'] = sum(n for g, n in Counter(''.join(ct)).items()
                                        if letters[m[syms.index(g) + 1] - 1] == inv[g]) / len(''.join(ct))
        for tag, words in [('voynich', VW), ('gibberish', GIB)]:
            m, syms, enc, bpc = solve(words, LM, freq_order)
            dec = [''.join(letters[m[x] - 1] for x in e) for e in enc]
            out[f'{tag}_rate'] = word_rate(dec, vocab)
            out[f'{tag}_bpc'] = bpc
            if tag == 'voynich':
                out['voynich_sample'] = ' '.join(dec[:12])
                out['voynich_top'] = Counter(dec).most_common(8)
        allw = [w for v in verses for w in v][:NB]
        out['clustering'] = clustering(allw)
        out['order_info'] = order_info(allw)
        print(f"{name:24s} A={len(letters):3d}  valid {100*out['validation_rate']:5.1f}%  "
              f"voynich {100*out['voynich_rate']:5.1f}%  gibberish {100*out['gibberish_rate']:5.1f}%  "
              f"clust {out['clustering']:.3f}  order {out['order_info']:.3f}", flush=True)
        return out
    except Exception as e:
        print('FAILED', name, repr(e), flush=True)
        return dict(language=name, error=repr(e))

if __name__ == '__main__':
    files = sorted(p for p in glob.glob(os.path.join(BIBLES, '*.xml'))
                   if os.path.basename(p)[:-4] not in SKIP)
    init()
    vall = voynich_words()
    meaning = {'Voynich': dict(clustering=clustering(vall[:NB]), order_info=order_info(vall[:NB])),
               'Voynich-like gibberish': dict(clustering=clustering(GIB_B), order_info=order_info(GIB_B))}
    print('meaning tests:', meaning, flush=True)
    with Pool(2, initializer=init) as pool:
        res = pool.map(run_language, files, chunksize=1)
    json.dump(dict(meaning=meaning, languages=res), open(os.path.join(OUT, 'all_languages.json'), 'w'),
              ensure_ascii=False, indent=1)
    print('done', len(res))
