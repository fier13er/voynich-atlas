"""The fake-solution laboratory, part 3: richer cipher models than letter-for-letter substitution.
A key is learned on one half of the manuscript, frozen, then read on the other half and on a meaningless imitation.
Four families of models, each tried in many languages with several random restarts:
  verbose  - glyph groups of 1-3 glyphs stand for one letter; several groups may stand for the same letter; groups may be empty (nulls)
  syllable - glyph groups stand for letters, letter pairs or letter triples of the language (syllable-like units)
  abjad    - glyph groups stand for consonants only; the language is read without its vowels
  nulls    - single glyphs stand for letters, and any glyph may be a null that is not read
Every model is first tried on positive controls: a real text in a known language, enciphered with that very model and split
the same way. A model counts as able to read a cipher only if it recovers connected text on the held-out half of its control.
Usage: python3 -I lab2.py <data_dir> <out_dir> <ext_dir> <ext4_dir> [restarts] [steps] [max_langs]"""
import sys, os, re, json, math, random, glob, csv, unicodedata, time
from collections import Counter, defaultdict
DATA, OUT, EXT, EXT4 = sys.argv[1:5]
RS = int(sys.argv[5]) if len(sys.argv) > 5 else 3
STEPS = int(sys.argv[6]) if len(sys.argv) > 6 else 6000
MAXL = int(sys.argv[7]) if len(sys.argv) > 7 else 999
HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(7)

# ---------------------------------------------------------------- the manuscript, split into two halves by alternate pages
VA = {}
src = open(os.path.join(HERE, 'voynich_analysis.py'), encoding='utf-8').read()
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
order = sorted(pages)
half_a = keep([w for i, f in enumerate(order) if i % 2 == 0 for w in pages[f]])
half_b = keep([w for i, f in enumerate(order) if i % 2 == 1 for w in pages[f]])
fake = keep(json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish'])
TRAIN_N, TEST_N = 4000, 3000
A, B, Fk = half_a[:TRAIN_N], half_b[:TEST_N], fake[:TEST_N]
PAGE_B = [f for i, f in enumerate(order) if i % 2 == 1]

# ---------------------------------------------------------------- languages
STRIP = re.compile('[̀-֑ͯ-ׇً-ٰٟؐ-ؚۖ-ۭ҃-҉]')
def words_of(text):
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
VOW = set('aeiouyàáâãäåæèéêëìíîïòóôõöøùúûüýÿœāēīōūăĕĭŏŭαεηιουωάέήίόύώаеёиоуыэюяіїє')

class Lang:
    def __init__(self, name, words, abjad=False):
        if abjad:
            words = [''.join(c for c in w if c not in VOW) for w in words]
            words = [w for w in words if w]
        self.name, self.abjad = name, abjad
        self.words = words
        self.vocab = Counter(words); N = sum(self.vocab.values())
        self.logp = {w: math.log(c / N) for w, c in self.vocab.items()}
        lc = Counter(c for w in words for c in w); NL = sum(lc.values())
        self.letters = [c for c, _ in lc.most_common(32)]
        self.lp1 = {c: math.log(v / NL) for c, v in lc.items()}
        ln = Counter(min(len(w), 15) for w in words)
        self.lplen = {k: math.log(v / len(words)) for k, v in ln.items()}
        tri = Counter(); bi = Counter(); c2 = Counter(); c1 = Counter(); u = Counter()
        for w in words[:300000]:
            s = '^^' + w + '$'
            for i in range(2, len(s)):
                tri[s[i - 2:i + 1]] += 1; bi[s[i - 2:i]] += 1; c2[s[i - 1:i + 1]] += 1; c1[s[i - 1]] += 1; u[s[i]] += 1
        NU = sum(u.values())
        self.tri, self.bi, self.c2, self.c1 = tri, bi, c2, c1
        self.p1 = {c: v / NU for c, v in u.items()}          # unigram over letters and the end of word
        g2 = Counter(); g3 = Counter()
        for w in words[:300000]:
            for i in range(len(w) - 1):
                g2[w[i:i + 2]] += 1
            for i in range(len(w) - 2):
                g3[w[i:i + 3]] += 1
        self.units_syll = self.letters[:28] + [g for g, _ in g2.most_common(60)] + [g for g, _ in g3.most_common(30)]
        self.big = set(zip(words, words[1:]))
        self.cache = {}
    def lm(self, w):
        """Interpolated letter trigram model (with word start and end), and the same text under letter frequencies alone."""
        s = '^^' + w + '$'; t = t0 = 0.0
        for i in range(2, len(s)):
            c = s[i]; p1 = self.p1.get(c, 1e-7)
            b2 = self.bi[s[i - 2:i]]; b1 = self.c1[s[i - 1]]
            p3 = self.tri[s[i - 2:i + 1]] / b2 if b2 else 0.0
            p2 = self.c2[s[i - 1:i + 1]] / b1 if b1 else 0.0
            t += math.log(0.6 * p3 + 0.3 * p2 + 0.1 * p1 if b2 else (0.75 * p2 + 0.25 * p1 if b1 else p1))
            t0 += math.log(p1)
        return t, t0
    def score_dict(self, w):
        """Dictionary-first score for the syllable model: real words count, letter-likely non-words do not."""
        v = self.cache2.get(w) if hasattr(self, 'cache2') else None
        if v is None:
            if not hasattr(self, 'cache2'):
                self.cache2 = {}
            if not w:
                v = -12.0
            else:
                lw = self.logp.get(w)
                if lw is not None:
                    v = 6.0 + 0.5 * (lw + 10)
                else:
                    lm, p0 = self.lm(w)
                    v = 0.2 * (lm - p0) - 6.0
            if len(self.cache2) < 400000:
                self.cache2[w] = v
        return v
    def score(self, w):
        """How much better this decoded word is than random letters of the same length (log-likelihood ratio)."""
        v = self.cache.get(w)
        if v is None:
            if not w:
                v = -12.0
            else:
                lw = self.logp.get(w)
                lm, p0 = self.lm(w)
                p = math.log(0.8 * math.exp(lw) + 0.2 * math.exp(lm)) if lw is not None else math.log(0.2) + lm
                v = p - p0
            if len(self.cache) < 400000:
                self.cache[w] = v
        return v

def load_langs():
    out = []
    for nm in ['Latin', 'Italian', 'German', 'French', 'Spanish', 'English', 'Arabic']:
        p = os.path.join(DATA, nm + '.txt')
        if os.path.exists(p):
            out.append((nm, words_of(open(p, encoding='utf-8').read())[:200000]))
    EB = os.path.join(EXT4, 'ebible')
    meta = {r['code']: r for r in csv.DictReader(open(os.path.join(EB, 'metadata/lang_details.tsv'), encoding='utf-8'), delimiter='\t')}
    for code in ['hbo', 'heb', 'grc', 'cop', 'ces', 'pol', 'hun', 'hrv', 'lit', 'ron', 'nld', 'por', 'als', 'tur', 'uig', 'pes', 'ckb', 'urd',
                 'hin', 'tam', 'som', 'hau', 'swh', 'tgl', 'zlm', 'vie', 'quh', 'azz', 'rmy']:
        fs = sorted(glob.glob(os.path.join(EB, f'corpus/{code}-*.txt')))
        if not fs:
            continue
        lines = [l for l in open(fs[0], encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
        ws = words_of(''.join(lines[:15000]))
        if len({c for w in ws[:5000] for c in w}) > 70:
            continue
        out.append((meta.get(code, {}).get('lang', code), ws))
    # more living languages, picked at random from the rest of eBible (cheaper models only, one start each)
    NEXTRA = int(os.environ.get('NEXTRA', '0'))
    if NEXTRA:
        have = {n for n, _ in out}
        fps = sorted(glob.glob(os.path.join(EB, 'corpus/*.txt'))); rr = random.Random(11); rr.shuffle(fps)
        seen = set(); k = 0
        for fp in fps:
            code = os.path.basename(fp).split('-')[0]
            if code in seen or k >= NEXTRA:
                continue
            seen.add(code)
            nm = meta.get(code, {}).get('lang', code)
            if nm in have:
                continue
            lines = [l for l in open(fp, encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
            if len(lines) < 5000:
                continue
            ws = words_of(''.join(lines[:12000]))
            if not ws or sum(map(len, ws)) / len(ws) > 12 or len({c for w in ws[:5000] for c in w}) > 60:
                continue
            out.append(('+' + nm, ws)); k += 1
    return out[:MAXL]

# ---------------------------------------------------------------- glyph groups and the decoder
def inventory(words, n2=40, n3=20):
    c2 = Counter(w[i:i + 2] for w in words for i in range(len(w) - 1))
    c3 = Counter(w[i:i + 3] for w in words for i in range(len(w) - 2))
    return sorted(set(SYM) | {g for g, _ in c2.most_common(n2)} | {g for g, _ in c3.most_common(n3)}, key=lambda g: (-len(g), g))
def prefix_glyphs(words):
    """Glyphs that (almost) never end a word: read as the first half of a two- or three-glyph group."""
    tot = Counter(c for w in words for c in w); end = Counter(w[-1] for w in words if w)
    return {c for c, n in tot.items() if n >= 40 and end[c] / n < 0.03}
def segment_rule(w, pre):
    out, i = [], 0
    while i < len(w):
        j = i + 1
        while w[j - 1] in pre and j < len(w) and j - i < 3:
            j += 1
        out.append(w[i:j]); i = j
    return out
def segment(w, inv):
    if isinstance(inv, set):
        return segment_rule(w, inv)
    out, i = [], 0
    while i < len(w):
        for g in inv:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out

def solve(train, L, units, inv, steps, seed, dict_first=False):
    """Simulated annealing over the key (glyph group -> unit); score = sum over word tokens of L.score(decoded word)."""
    rr = random.Random(seed)
    types = Counter(train)
    if sum(1 for v in types.values() if v >= 2) >= 300:     # repeated words carry the statistics; single words only slow the search
        types = Counter({t: v for t, v in types.items() if v >= 2})
    tl = list(types); tc = [types[t] for t in tl]
    segs = [segment(t, inv) for t in tl]
    groups = sorted({g for s in segs for g in s})
    gi = {g: i for i, g in enumerate(groups)}
    sid = [[gi[g] for g in s] for s in segs]
    where = defaultdict(list)
    for k, s in enumerate(sid):
        for g in set(s):
            where[g].append(k)
    gfreq = Counter(g for k, s in enumerate(sid) for g in s for _ in range(tc[k]))
    U = units + ['']
    # start: frequency rank of groups against frequency rank of units (restart 0), random otherwise
    ranked = [g for g, _ in gfreq.most_common()] + [g for g in range(len(groups)) if g not in gfreq]
    key = [len(U) - 1] * len(groups)
    for r_, g in enumerate(ranked):
        key[g] = (r_ % len(units)) if seed == 0 else rr.randrange(len(U))
    SCORE = L.score_dict if dict_first else L.score
    dec = [''.join(U[key[g]] for g in s) for s in sid]
    sc = [SCORE(d) * c for d, c in zip(dec, tc)]
    total = sum(sc); ntok = sum(tc)
    # letter-frequency guard: the decoded letters must keep the language's letter frequencies (no collapse onto a few letters)
    P1 = {c: p for c, p in L.p1.items() if c != '$'}
    cnt = Counter()
    for d, c in zip(dec, tc):
        for ch in d:
            cnt[ch] += c
    def kl(cn):
        n = sum(cn.values()) or 1
        return sum(v / n * math.log((v / n) / P1.get(ch, 1e-6)) for ch, v in cn.items() if v > 0)
    LAM = 12.0
    pen = LAM * ntok * kl(cnt)
    T = 2.0
    weights = [gfreq[g] + 1 for g in range(len(groups))]
    cum = []; acc = 0
    for wv in weights:
        acc += wv; cum.append(acc)
    import bisect
    for it in range(steps):
        g = bisect.bisect_left(cum, rr.random() * acc)
        if rr.random() < 0.4:
            h = bisect.bisect_left(cum, rr.random() * acc)
            if h == g:
                continue
            changes = [(g, key[h]), (h, key[g])]
        else:
            changes = [(g, rr.randrange(len(U)))]
        old = [(x, key[x]) for x, _ in changes]
        for x, v in changes:
            key[x] = v
        aff = set()
        for x, _ in changes:
            aff.update(where[x])
        delta = 0.0; new = {}; cn2 = cnt.copy()
        for k in aff:
            d = ''.join(U[key[gg]] for gg in sid[k]); s_ = SCORE(d) * tc[k]
            new[k] = (d, s_); delta += s_ - sc[k]
            for ch in dec[k]:
                cn2[ch] -= tc[k]
            for ch in d:
                cn2[ch] += tc[k]
        pen2 = LAM * ntok * kl(cn2)
        delta -= pen2 - pen
        if delta >= 0 or rr.random() < math.exp(delta / (T * ntok / 400)):
            for k, (d, s_) in new.items():
                dec[k] = d; sc[k] = s_
            total += delta; cnt = cn2; pen = pen2
        else:
            for x, v in old:
                key[x] = v
        T = max(0.02, T * (0.02 / 2.0) ** (1 / steps))
    return {g: U[key[gi[g]]] for g in groups}, sum(sc) / ntok

def decode(words, keymap, inv):
    return [''.join(keymap.get(g, '') for g in segment(w, inv)) for w in words]

def evaluate(dec, L, minlen):
    dec = [d for d in dec if d]
    if len(dec) < 120:
        return {'strict': 0, 'pairs': 0, 'best_window': 0, 'best_at': 0}
    n3 = sum(1 for w in dec if len(w) >= minlen) or 1
    strict = sum(1 for w in dec if len(w) >= minlen and w in L.vocab) / n3
    pairs = sum(1 for a, b in zip(dec, dec[1:]) if (a, b) in L.big) / (len(dec) - 1)
    best, at = 0, 0
    for i in range(0, len(dec) - 100, 10):
        win = dec[i:i + 100]
        kw = sum(1 for w in win if len(w) >= minlen and w in L.vocab) / 100
        kp = sum(1 for a, b in zip(win, win[1:]) if (a, b) in L.big and len(a) + len(b) >= 2 * minlen) / 99
        if min(kw, 2 * kp) > best:
            best, at = min(kw, 2 * kp), i
    return {'strict': strict, 'pairs': pairs, 'best_window': best, 'best_at': at}

MODELS = ['verbose', 'syllable', 'abjad', 'nulls']
def setup(model, L_plain):
    """The language model and units each cipher model reads into."""
    if model == 'abjad':
        La = Lang(L_plain.name, L_plain.words, abjad=True)
        return La, La.letters[:26], 3
    if model == 'syllable':
        if not hasattr(L_plain, 'units_ranked'):
            inv = sorted(set(L_plain.units_syll), key=lambda g: (-len(g), g))
            uc = Counter(u for w in L_plain.words[:60000] for u in segment(w, inv))
            L_plain.units_ranked = [u for u, _ in uc.most_common()] + [u for u in L_plain.units_syll if u not in uc]
        return L_plain, L_plain.units_ranked, 3
    return L_plain, L_plain.letters[:30], 3
def inv_for(model, train):
    if model == 'nulls':
        return list(SYM)
    if model in ('verbose', 'syllable'):
        return prefix_glyphs(train)
    return inventory(train)

# ---------------------------------------------------------------- positive controls: real text enciphered with each model
def encipher(words, model, L, rr):
    sy = SYM[:]; rr.shuffle(sy)
    if model == 'abjad':
        ws = [''.join(c for c in w if c not in VOW) for w in words]
        ws = [w for w in ws if w]
        lets = [c for c, _ in Counter(c for w in ws for c in w).most_common()]
        k = {c: sy[i % len(sy)] for i, c in enumerate(lets)}
        return [''.join(k[c] for c in w) for w in ws]
    if model == 'nulls':
        lets = [c for c, _ in Counter(c for w in words for c in w).most_common()]
        nulls = sy[-3:]; body = sy[:-3]
        k = {c: body[i % len(body)] for i, c in enumerate(lets)}
        out = []
        for w in words:
            s = ''
            for c in w:
                if rr.random() < 0.15:
                    s += rr.choice(nulls)
                s += k[c]
            out.append(s)
        return out
    # verbose and syllable: prefix-free codes of one or two glyphs
    singles, firsts = sy[:9], sy[9:15]
    codes = singles + [a + b for a in firsts for b in singles]
    if model == 'syllable':
        inv = sorted(set(L.units_syll), key=lambda g: (-len(g), g))
        units = [u for w in words for u in segment(w, inv)]
    else:
        units = [c for w in words for c in w]
    ranked = [u for u, _ in Counter(units).most_common()]
    k = {}
    ci = 0
    for i, u in enumerate(ranked):
        n_h = 2 if (model == 'verbose' and i < 4) else 1          # the four commonest letters get two homophones
        k[u] = codes[ci:ci + n_h]; ci += n_h
        if ci >= len(codes):
            ci = len(singles)
    out = []
    inv = sorted(set(L.units_syll), key=lambda g: (-len(g), g)) if model == 'syllable' else None
    for w in words:
        us = segment(w, inv) if model == 'syllable' else list(w)
        out.append(''.join(rr.choice(k[u]) for u in us))
    return out

if __name__ == '__main__':
    t0 = time.time()
    SH, NSH = [int(x) for x in os.environ.get('SHARD', '0/1').split('/')]
    CORE = os.environ.get('CORE', '').split(',') if os.environ.get('CORE') else None
    langs = load_langs()
    if CORE:
        langs = [(n, w) for n, w in langs if n in CORE or n.split(',')[0] in CORE or n.startswith('+')]
    print('languages', len(langs), [n for n, _ in langs], flush=True)
    res = {'n_languages': len(langs), 'restarts': RS, 'steps': STEPS, 'models': MODELS, 'controls': [], 'rows': [], 'train_words': len(A), 'test_words': len(B)}
    # positive controls in three languages
    ctrl_texts = {'Latin': words_of(open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read())}
    for nm, ws in langs:
        if nm in ('Italian',):
            ctrl_texts[nm] = ws[len(ws) // 2:]
    for nm, plain in (ctrl_texts.items() if (SH == 0 and not os.environ.get('NO_CTRL')) else []):
        Lp = Lang(nm, dict(langs).get(nm, plain) if nm != 'Latin' else dict(langs)['Latin'])
        for model in MODELS:
            rr = random.Random(hash((nm, model)) % 10000)
            enc = encipher(plain[:2 * TRAIN_N + 400], model, Lp, rr)
            ca, cb = enc[:TRAIN_N], enc[TRAIN_N:TRAIN_N + TEST_N]
            Lm, units, ml = setup(model, Lp)
            inv = inv_for(model, ca)
            best = None
            for sd in range(RS):
                key, tr = solve(ca, Lm, units, inv, STEPS * (2 if model == 'syllable' else 1), sd, dict_first=(model == 'syllable'))
                ev = evaluate(decode(cb, key, inv), Lm, ml)
                if not best or tr > best[0]:
                    best = (tr, ev, key)
            tr, ev, key = best
            sample = decode(cb[ev['best_at']:ev['best_at'] + 30], key, inv)
            res['controls'].append({'lang': nm, 'model': model, 'train_score': tr, 'B': ev, 'sample': sample})
            print('control', nm, model, round(tr, 2), {k: round(v, 3) for k, v in ev.items()}, ' '.join(sample[:14]), round(time.time() - t0), flush=True)
    if os.environ.get('CTRL_ONLY'):
        sys.exit(0)
    # the manuscript
    for li, (nm, ws) in enumerate(langs):
        if li % NSH != SH:
            continue
        Lp = Lang(nm.lstrip('+'), ws)
        for model in (MODELS if not nm.startswith('+') else ['verbose', 'abjad', 'nulls']):
            Lm, units, ml = setup(model, Lp)
            inv = inv_for(model, A)
            for sd in range(RS if nm in ('Latin', 'Italian', 'German') else 1):
                key, tr = solve(A, Lm, units, inv, STEPS * (2 if model == 'syllable' else 1), sd, dict_first=(model == 'syllable'))
                evB = evaluate(decode(B, key, inv), Lm, ml)
                evF = evaluate(decode(Fk, key, inv), Lm, ml)
                res['rows'].append({'lang': nm, 'model': model, 'seed': sd, 'train_score': tr, 'B': evB, 'fake': evF,
                                    'sample_B': decode(B[evB['best_at']:evB['best_at'] + 24], key, inv),
                                    'source_B': B[evB['best_at']:evB['best_at'] + 24],
                                    'key': {g: v for g, v in key.items() if len(g) <= 3}})
        print(nm, len(res['rows']), 'hypotheses', round(time.time() - t0), 's', flush=True)
        json.dump(res, open(os.path.join(OUT, f'lab2_{SH}.json'), 'w'), ensure_ascii=False)
    rows = res['rows']
    for model in MODELS:
        rm = [r for r in rows if r['model'] == model]
        if rm:
            b = max(rm, key=lambda r: r['B']['best_window'])
            print(model, 'best B window', round(b['B']['best_window'], 3), b['lang'], 'max fake', round(max(r['fake']['best_window'] for r in rm), 3))
    json.dump(res, open(os.path.join(OUT, f'lab2_{SH}.json'), 'w'), ensure_ascii=False)
    print('saved', round(time.time() - t0), 's')
