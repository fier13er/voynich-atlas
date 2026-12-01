"""The fake-solution laboratory.
 Part 1 (how claimed solutions are born): a decoder with every freedom that published "solutions" use -
   free many-to-one glyph->letter key, merged glyphs, letters rearranged inside the word, one wrong letter tolerated,
   and the best of several languages - applied in the same way to a Voynich passage and to a meaningless imitation.
 Part 2 (the scientific version): for each of hundreds of languages (eBible word lists) and several random restarts,
   a key is learned on one half of the manuscript only, frozen, then applied to the other half, to a meaningless text,
   and (as a control) to a real Latin text encrypted with a simple substitution and split the same way.
   A hypothesis would count as a real reading only if it gives connected text (known words AND known word pairs) on the
   held-out half, clearly more than on the meaningless text.
Usage: python3 -I lab.py <data_dir> <out_dir> <ext_dir> <ext4_dir> [n_languages] [restarts]"""
import sys, os, re, json, math, random, glob, csv, unicodedata, time
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT, EXT, EXT4 = sys.argv[1:5]
NL = int(sys.argv[5]) if len(sys.argv) > 5 else 300
RS = int(sys.argv[6]) if len(sys.argv) > 6 else 3
R = random.Random(2026)
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0], VA)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
pages = defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        pages[m.group(1)] += [VA['merge_glyphs'](t) for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
allv = [w for f in pages for w in pages[f]]
SYM = [c for c, _ in Counter(c for w in allv for c in w).most_common(22)]
keep = lambda ws: [w for w in ws if all(c in SYM for c in w)]
order = sorted(pages); half_a = keep([w for i, f in enumerate(order) if i % 2 == 0 for w in pages[f]])
half_b = keep([w for i, f in enumerate(order) if i % 2 == 1 for w in pages[f]])
fake = keep(json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish'])
TRAIN_N, TEST_N = 3000, 3000
A, B, Fk = half_a[:TRAIN_N], half_b[:TEST_N], fake[:TEST_N]

STRIP = re.compile('[\u0300-\u036f\u0591-\u05c7\u064b-\u065f\u0670\u0610-\u061a\u06d6-\u06ed\u0483-\u0489]')
def words_of(text):
    """Words = runs of letters and combining marks; optional diacritics (Latin, Greek, Hebrew, Arabic, Cyrillic) removed."""
    text = unicodedata.normalize('NFC', text.lower())
    ws, cur = [], []
    for ch in text:
        if unicodedata.category(ch)[0] in 'LM':
            cur.append(ch)
        elif cur:
            ws.append(''.join(cur)); cur = []
    if cur:
        ws.append(''.join(cur))
    ws = [STRIP.sub('', w) for w in ws]
    return [w for w in ws if w and unicodedata.category(w[0])[0] == 'L']
class Lang:
    def __init__(self, name, words, loose=True):
        self.name = name
        self.vocab = Counter(words)
        self.letters = [c for c, _ in Counter(c for w in words for c in w).most_common(32)]
        self.big = set(zip(words, words[1:]))
        keys = {''.join(sorted(w)) for w in self.vocab if len(w) >= 3} if loose else set()
        self.keys = keys
        self.del1 = {k[:i] + k[i + 1:] for k in keys for i in range(len(k))}
        # letter-bigram model with word boundaries, for the frequency-style key search of Part 2
        import numpy as np
        ix = {c: i for i, c in enumerate(self.letters)}; n = len(self.letters) + 1
        M = np.ones((n, n))
        for w in words[:200000]:
            seq = [n - 1] + [ix[c] for c in w if c in ix] + [n - 1]
            for a, b in zip(seq, seq[1:]):
                M[a, b] += 1
        self.LP = np.log(M / M.sum(1, keepdims=True))
    def found_strict(self, w):
        return len(w) >= 3 and w in self.vocab
    def found_loose(self, w):
        if len(w) < 3:
            return False
        k = ''.join(sorted(w))
        return k in self.keys or k in self.del1 or any(k[:i] + k[i + 1:] in self.keys for i in range(len(k)))

def climb(tokens, L, loose, iters, seed):
    rr = random.Random(seed)
    cnt = Counter(tokens); types = list(cnt)
    fs = L.found_loose if loose else L.found_strict
    # start from al-Kindi's frequency ranking, perturbed by the seed
    rank = [c for c, _ in Counter(c for w in tokens for c in w).most_common()]
    key = {s: L.letters[min(i, len(L.letters) - 1)] for i, s in enumerate(rank)}
    for s in SYM:
        key.setdefault(s, rr.choice(L.letters))
    for _ in range(seed % 7):
        a = rr.choice(SYM); key[a] = rr.choice(L.letters)
    def score(k):
        return sum(cnt[t] for t in types if fs(''.join(k[c] for c in t)))
    best = score(key)
    for _ in range(iters):
        s = rr.choice(SYM); old = key[s]; key[s] = rr.choice(L.letters)
        sc = score(key)
        if sc >= best:
            best = sc
        else:
            key[s] = old
    return dict(key), best / len(tokens)

def climb_lm(tokens, L, iters, seed):
    """Classical key search: maximise the letter-pair likelihood of the decoded text (many-to-one key allowed)."""
    import numpy as np
    rr = random.Random(seed)
    si = {c: i for i, c in enumerate(SYM)}; ns = len(SYM) + 1
    C = np.zeros((ns, ns))
    for w in tokens:
        seq = [ns - 1] + [si[c] for c in w] + [ns - 1]
        for a, b in zip(seq, seq[1:]):
            C[a, b] += 1
    nl = len(L.letters)
    rank = [si[c] for c, _ in Counter(c for w in tokens for c in w).most_common()]
    k = np.array([rr.randrange(nl) for _ in SYM] + [nl])
    for i, s_ in enumerate(rank):
        k[s_] = min(i, nl - 1) if seed == 0 else rr.randrange(nl)
    def score(k):
        return (C * L.LP[np.ix_(k, k)]).sum()
    # one-to-one key (each glyph its own letter): start from the frequency ranking or a random permutation
    order_ = list(range(nl)); rr.shuffle(order_)
    for i, s_ in enumerate(rank):
        k[s_] = min(i, nl - 1) if seed == 0 else order_[i % nl]   # languages with fewer letters than glyphs share the rarest
    best = score(k); T = 20.0
    for it in range(iters):
        a_ = rr.randrange(ns - 1)
        if rr.random() < 0.7:                      # swap the letters of two glyphs
            b_ = rr.randrange(ns - 1); k[a_], k[b_] = k[b_], k[a_]
            sc = score(k)
            if sc >= best or rr.random() < math.exp((sc - best) / T):
                best = sc
            else:
                k[a_], k[b_] = k[b_], k[a_]
        else:                                      # give a glyph a letter no other glyph uses
            free = [x for x in range(nl) if x not in set(k[:-1].tolist())]
            if not free:
                continue
            old = k[a_]; k[a_] = rr.choice(free)
            sc = score(k)
            if sc >= best or rr.random() < math.exp((sc - best) / T):
                best = sc
            else:
                k[a_] = old
        T = max(0.05, T * 0.999)
    key = {c: L.letters[k[si[c]]] for c in SYM}
    dec = [''.join(key[c] for c in w) for w in tokens]
    return key, sum(1 for w in dec if L.found_strict(w)) / max(1, sum(1 for w in dec if len(w) >= 3))

def evaluate(tokens, L, key):
    dec = [''.join(key[c] for c in w) for w in tokens]
    n3 = sum(1 for w in dec if len(w) >= 3) or 1
    strict = sum(1 for w in dec if L.found_strict(w)) / n3
    loose = sum(1 for w in dec if L.found_loose(w)) / n3
    pairs = sum(1 for a, b in zip(dec, dec[1:]) if (a, b) in L.big) / max(len(dec) - 1, 1)
    # best 100-word window: share of known words (strict) and of known word pairs
    best_win = 0
    for i in range(0, len(dec) - 100, 20):
        win = dec[i:i + 100]
        kw = sum(1 for w in win if L.found_strict(w)) / 100
        kp = sum(1 for a, b in zip(win, win[1:]) if (a, b) in L.big) / 99
        best_win = max(best_win, min(kw, 2 * kp))
    return {'strict': strict, 'loose': loose, 'pairs': pairs, 'best_window': best_win}

# ---------------------------------------------------------------- languages
langs = {}
for nm in ['Latin', 'Italian', 'German', 'French', 'Spanish', 'English', 'Arabic']:
    p = os.path.join(DATA, nm + '.txt')
    if os.path.exists(p):
        langs[nm] = Lang(nm, words_of(open(p, encoding='utf-8').read())[:150000])
EB = os.path.join(EXT4, 'ebible')
meta = {r['code']: r for r in csv.DictReader(open(os.path.join(EB, 'metadata/lang_details.tsv'), encoding='utf-8'), delimiter='\t')}
cands = []
seen = set()
for fp in sorted(glob.glob(os.path.join(EB, 'corpus/*.txt'))):
    code = os.path.basename(fp).split('-')[0]
    if code in seen:
        continue
    seen.add(code); cands.append(fp)
R.shuffle(cands)
def eb_lang_iter():
    """Languages are built one at a time (keeping hundreds of word-pair tables in memory at once is too heavy)."""
    n = 0
    for fp in cands:
        if n >= NL:
            break
        lines = [l for l in open(fp, encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
        if len(lines) < 5000:
            continue
        ws = words_of(''.join(lines[:12000]))
        if not ws or sum(map(len, ws)) / len(ws) > 12 or len({c for w in ws[:5000] for c in w}) > 60:
            continue
        code = os.path.basename(fp).split('-')[0]
        n += 1
        yield Lang(meta.get(code, {}).get('lang', code), ws, loose=False)
print('languages', len(langs), flush=True)

# control: a real Latin text (Isidore, book XVII on plants) in a simple substitution, split the same way
iso = words_of(open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read())
la_letters = sorted({c for w in iso for c in w})
perm = SYM[:]; R.shuffle(perm)
la_freq = [c for c, _ in Counter(c for w in iso for c in w).most_common()]
ctrl_key = {c: perm[min(i, len(perm) - 1)] for i, c in enumerate(la_freq)}   # the rarest letters share one symbol
enc = [''.join(ctrl_key[c] for c in w) for w in iso]
CA, CB = enc[:TRAIN_N], enc[len(enc) // 2:len(enc) // 2 + TEST_N]

# ---------------------------------------------------------------- Part 1: every freedom, best of several languages
t0 = time.time()
part1 = {}
for label, toks in [] if os.environ.get("SKIP1") else [('voynich', B[:600]), ('fake', Fk[:600]), ('control_latin_cipher', CB[:600])]:
    best = None
    for nm, L in langs.items():
        for sd in range(2):
            key, sc = climb(toks, L, True, 2500, sd)
            if not best or sc > best[0]:
                best = (sc, nm, key)
    sc, nm, key = best
    L = langs[nm]
    sample = [''.join(key[c] for c in w) for w in toks[:12]]
    part1[label] = {'best_language': nm, 'found_loose': sc, 'sample_decoded': sample, 'sample_source': toks[:12]}
    print('part1', label, nm, round(sc, 3), sample[:8], flush=True)
print('part 1 time', round(time.time() - t0), flush=True)

# ---------------------------------------------------------------- Part 2: learn on half A, freeze, test on half B
rows = []
t0 = time.time()
import itertools
n_langs = 0
for L in itertools.chain(langs.values(), eb_lang_iter()):
    n_langs += 1
    for sd in range(RS):
        key, tr = climb_lm(A, L, 4000, sd)
        rows.append({'lang': L.name, 'seed': sd, 'train_strict': tr, 'B': evaluate(B, L, key), 'fake': evaluate(Fk, L, key)})
    if len(rows) % 60 == 0:
        print(len(rows), 'hypotheses', round(time.time() - t0), 's', flush=True)
# the control: the right language (Latin) learned on the control's first half
ctrl = []
for sd in range(RS):
    key, tr = climb_lm(CA, langs['Latin'], 4000, sd)
    ctrl.append({'train_strict': tr, 'B': evaluate(CB, langs['Latin'], key)})
# an invented language: the vocabulary of half A itself, read as words of a new language
invA = Counter(A)
inv = {'B_known': sum(1 for w in B if invA[w]) / len(B), 'fake_known': sum(1 for w in Fk if invA[w]) / len(Fk),
       'B_pairs': sum(1 for p in zip(B, B[1:]) if p in set(zip(A, A[1:]))) / (len(B) - 1),
       'fake_pairs': sum(1 for p in zip(Fk, Fk[1:]) if p in set(zip(A, A[1:]))) / (len(Fk) - 1)}
def summ(key):
    v = sorted(r[key]['best_window'] for r in rows)
    s = sorted(r[key]['strict'] for r in rows)
    return {'max_window': v[-1], 'p99_window': v[int(.99 * len(v))], 'median_strict': s[len(s) // 2], 'max_strict': s[-1],
            'n_window_ge_0_5': sum(1 for x in v if x >= 0.5)}
better = sum(1 for r in rows if r['B']['best_window'] > r['fake']['best_window'])
out = {'n_hypotheses': len(rows), 'n_languages': n_langs, 'restarts': RS, 'train_tokens': len(A), 'test_tokens': len(B),
       'part1': part1, 'B': summ('B'), 'fake': summ('fake'), 'B_beats_fake_share': better / len(rows),
       'control': {'train_strict': [c['train_strict'] for c in ctrl], 'B_strict': [c['B']['strict'] for c in ctrl],
                   'B_window': [c['B']['best_window'] for c in ctrl], 'B_pairs': [c['B']['pairs'] for c in ctrl]},
       'invented': inv,
       'top': sorted(({'lang': r['lang'], 'B_window': r['B']['best_window'], 'fake_window': r['fake']['best_window'],
                       'B_strict': r['B']['strict'], 'fake_strict': r['fake']['strict']} for r in rows), key=lambda x: -x['B_window'])[:10]}
json.dump(out, open(os.path.join(OUT, 'lab.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('part1', 'top')}, ensure_ascii=False)[:1500])
print('top', out['top'][:5])
