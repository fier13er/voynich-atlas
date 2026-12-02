"""Reverse decoding with the model of the hand-made cipher (chapter 15).
Hypothesis: every Voynich word stands for one or two letters of a plaintext written without spaces (a homophone table, as in
the cipher of chapter 15); the joining table and the line rules only change WHICH homophone was written, so they do not matter
for reading. The computer searches for the table (word shape -> letter or letter pair) that makes the letter stream most like
the language, on one half of the manuscript; the table is then frozen and used to read the other half and a meaningless text.
Reading is measured by how much of the decoded letter stream can be cut into real words of four letters or more.
Positive control: a Latin text enciphered with the very cipher of chapter 15, split and read the same way.
Usage: python3 -I lab3.py <data_dir> <out_dir> <ext_dir> <ext4_dir> [steps] [langs]"""
import sys, os, re, json, math, random, glob, csv, unicodedata, time
from collections import Counter, defaultdict
DATA, OUT, EXT, EXT4 = sys.argv[1:5]
STEPS = int(sys.argv[5]) if len(sys.argv) > 5 else 150000
LANGS = sys.argv[6].split(',') if len(sys.argv) > 6 else ['Latin', 'Italian', 'Occitan', 'Catalan', 'Spanish', 'French', 'German', 'Czech', 'Portuguese', 'English']
HERE = os.path.dirname(os.path.abspath(__file__))
PAIR = float(os.environ.get('PAIR', '0.5'))     # share of cipher words that stand for two letters (0 = one letter per word)
R = random.Random(31)
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
pages = defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        pages[m.group(1)] += [VA['merge_glyphs'](t) for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
order = sorted(pages)
A = [w for i, f in enumerate(order) if i % 2 == 0 for w in pages[f]]
B = [w for i, f in enumerate(order) if i % 2 == 1 for w in pages[f]]
FK = json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish'][:len(B)]

STRIP = re.compile('[̀-ͯ]')
def letters_of(text):
    t = unicodedata.normalize('NFD', text.lower())
    t = STRIP.sub('', t)
    ascii_share = len(re.findall(r'[a-z]', t)) / max(1, len(re.findall(r'[^\W\d_]', t)))
    if ascii_share > 0.5:
        return [w for w in re.findall(r'[a-z]+', t)]
    # Hebrew, Arabic, Greek: any letter; vowel points and accents were removed above; Greek final sigma joins sigma
    t = t.replace('ς', 'σ')
    return [w for w in re.findall(r'[^\W\d_]+', t)]
def lang_words(name):
    p = os.path.join(DATA, name + '.txt')
    if os.path.exists(p):
        return letters_of(open(p, encoding='utf-8').read())[:250000]
    EB = os.path.join(EXT4, 'ebible')
    meta = {r['code']: r for r in csv.DictReader(open(os.path.join(EB, 'metadata/lang_details.tsv'), encoding='utf-8'), delimiter='\t')}
    if name == 'Hebrew':                      # Maimonides (Mishneh Torah) and Genesis, unvocalised
        yh = os.path.join(os.path.dirname(EXT4.rstrip('/')), 'ext', 'yale/Corpora/Historical_texts')
        return letters_of(open(os.path.join(yh, 'Hebrew_Mishneh'), encoding='utf-8', errors='ignore').read() + ' ' +
                          open(os.path.join(yh, 'Hebrew_Bereshit'), encoding='utf-8', errors='ignore').read())[:250000]
    code = {'Occitan': 'oci', 'Catalan': 'cat', 'Czech': 'ces', 'Portuguese': 'por', 'Hungarian': 'hun', 'Dutch': 'nld', 'Polish': 'pol', 'Romanian': 'ron', 'Greek': 'grc'}.get(name)
    fs = sorted(glob.glob(os.path.join(EB, f'corpus/{code}-*.txt'))) if code else []
    if code == 'grc' and os.path.exists(os.path.join(EB, 'corpus/grc-grcbyz.txt')):
        fs = [os.path.join(EB, 'corpus/grc-grcbyz.txt')]            # Byzantine text
    if not fs:
        wk = os.path.join(os.path.dirname(EXT4.rstrip('/')), 'ext', 'yale/Corpora/Wikipedia_texts/full', name)
        if os.path.exists(wk):
            return letters_of(open(wk, encoding='utf-8', errors='ignore').read())[:250000]
        return None
    lines = [l for l in open(fs[0], encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
    return letters_of(''.join(lines[:20000]))[:250000]

NG = int(os.environ.get('NG', '4'))
class LM:
    """Interpolated character n-gram model (order NG) over the letter stream without spaces."""
    def __init__(self, words):
        st = ''.join(words); n = len(st)
        self.C = [None] + [Counter(st[i:i + k] for i in range(len(st) - k + 1)) for k in range(1, NG + 1)]
        self.p1 = {c: v / n for c, v in self.C[1].items()}
        self.c1 = self.C[1]
        self.dict = {w for w, c in Counter(words).items() if len(w) >= 4 and c >= 2}
        self.letters = [c for c, _ in self.C[1].most_common()]
        self.cache = {}
        self.W = {4: [0.05, 0.15, 0.3, 0.5], 3: [0.1, 0.3, 0.6], 2: [0.25, 0.75]}[NG]
    def lp(self, ctx, seg):
        """log-probability of the letters of seg after the letters ctx."""
        k = (ctx, seg); v = self.cache.get(k)
        if v is not None:
            return v
        t = 0.0; h = ctx[-(NG - 1):] if NG > 1 else ''
        for ch in seg:
            ps = [self.p1.get(ch, 1e-7)]; ws = [self.W[0]]
            for o in range(1, NG):
                if len(h) >= o:
                    b = self.C[o].get(h[-o:], 0)
                    if b:
                        ps.append(self.C[o + 1].get(h[-o:] + ch, 0) / b); ws.append(self.W[o])
            z = sum(ws)
            t += math.log(sum(p * w for p, w in zip(ps, ws)) / z + 1e-12)
            h = (h + ch)[-(NG - 1):]
        if len(self.cache) < 3000000:
            self.cache[k] = t
        return t
    def score(self, stream):
        t = 0.0; h = ''; n = 0
        for ch in stream:
            if ch == '?':
                h = ''; continue
            t += self.lp(h, ch); h = (h + ch)[-(NG - 1):]; n += 1
        return t / max(1, n)
def units_for(words, k2=40):
    s = ''.join(words)
    # the plaintext of the cipher is cut into one- or two-letter pieces at random, half and half
    rr = random.Random(5); toks = []; i = 0
    while i < len(s) and len(toks) < 200000:
        n = 2 if rr.random() < PAIR and i + 1 < len(s) else 1
        toks.append(s[i:i + n]); i += n
    tc = Counter(toks)
    uni = [c for c, _ in Counter(s).most_common(30)]
    bi = [g for g, _ in tc.most_common() if len(g) == 2][:k2] if PAIR > 0 else []
    units = uni + bi
    freq = {u: tc[u] / len(toks) for u in units}
    return units, freq

def solve(train, L, units, ufreq, steps, seed):
    """Gibbs search: every sweep visits each word type and redraws its letter from all candidates, in proportion to
    exp(change in log-probability / T); T falls from hot to cold. steps = number of sweeps x 1000 (kept for the old interface)."""
    rr = random.Random(seed)
    tc = Counter(train)
    types = [t for t, c in tc.most_common() if c >= 3]
    ti = {t: k for k, t in enumerate(types)}
    seq = [ti.get(w, -1) for w in train]
    occ = defaultdict(list)
    for i, k in enumerate(seq):
        if k >= 0:
            occ[k].append(i)
    U = units; NU = len(U)
    key = [0] * len(types)
    need = [ufreq[U[u]] for u in range(NU)]; have = [0.0] * NU; tot = sum(tc[t] for t in types)
    for k, t in enumerate(types):
        u = max(range(NU), key=lambda u: need[u] - have[u]) if seed == 0 else rr.randrange(NU)
        key[k] = u; have[u] += tc[t] / tot
    P1 = L.p1
    def text_at(i):
        k = seq[i]
        return '?' if k < 0 else U[key[k]]
    def ctx_before(i):
        s_ = ''; j = i - 1
        while j >= 0 and len(s_) < NG - 1:
            s_ = text_at(j) + s_; j -= 1
        s_ = s_[-(NG - 1):]
        return s_.split('?')[-1]
    def after(i):
        s_ = ''; j = i + 1
        while j < len(seq) and len(s_) < NG - 1:
            s_ += text_at(j); j += 1
        return s_[:NG - 1].split('?')[0]
    cnt = Counter()
    for i in range(len(seq)):
        for ch in text_at(i):
            if ch != '?':
                cnt[ch] += 1
    n_let = sum(cnt.values())
    LAM = float(os.environ.get('LAMKL', '1.0')) * n_let
    def kl_with(c):
        n = sum(c.values()) or 1
        return sum(v / n * math.log((v / n) / P1.get(ch, 1e-6)) for ch, v in c.items() if v > 0)
    sweeps = max(20, steps // 1000)
    T0, T1 = 4.0, 0.2
    order = list(range(len(types)))
    for sw in range(sweeps):
        T = T0 * (T1 / T0) ** (sw / max(1, sweeps - 1)) if sw < sweeps - 3 else 1e-3
        rr.shuffle(order)
        for k in order:
            pos = occ[k]
            if not pos:
                continue
            old = key[k]
            ctx = [(ctx_before(i), after(i)) for i in pos]
            m = len(pos)
            # letters removed by taking the old unit away
            base = cnt.copy()
            for ch in U[old]:
                base[ch] -= m
            sc = []
            for u in range(NU):
                lp = 0.0; seg = U[u]
                for cb, ca in ctx:
                    lp += L.lp(cb, seg + ca)
                c2 = base.copy()
                for ch in seg:
                    c2[ch] += m
                sc.append(lp - LAM * kl_with(c2))
            mx = max(sc)
            w = [math.exp((v - mx) / T) for v in sc]
            r = rr.random() * sum(w); acc = 0.0; new = NU - 1
            for u, wu in enumerate(w):
                acc += wu
                if acc >= r:
                    new = u; break
            if new != old:
                key[k] = new
                for ch in U[old]:
                    cnt[ch] -= m
                for ch in U[new]:
                    cnt[ch] += m
    return {t: U[key[ti[t]]] for t in types}
def solve_best(train, L, units, ufreq, steps, seed, restarts=None):
    restarts = restarts or int(os.environ.get('RESTARTS', '3'))
    best = None
    for r in range(restarts):
        k = solve(train, L, units, ufreq, steps, seed * 100 + r)
        sc = L.score(decode(train, k))
        if best is None or sc > best[0]:
            best = (sc, k)
    return best[1]
def decode(words, key):
    return ''.join(key.get(w, '?') for w in words)
def coverage(stream, D, minlen=4, maxlen=14):
    """Share of decoded letters that a best cut into dictionary words (4 letters or more) covers."""
    n = len(stream); best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        b = best[i + 1]
        for L_ in range(minlen, min(maxlen, n - i) + 1):
            if stream[i:i + L_] in D:
                b = max(b, L_ + best[i + L_])
        best[i] = b
    real = sum(1 for c in stream if c != '?') or 1
    return best[0] / real
def segment_sample(stream, D, k=160):
    out, i = [], 0
    s = stream[:k]
    while i < len(s):
        for L_ in range(min(14, len(s) - i), 3, -1):
            if s[i:i + L_] in D:
                out.append(s[i:i + L_].upper()); i += L_; break
        else:
            out.append(s[i]); i += 1
    return ' '.join(out)

if __name__ == '__main__':
    t0 = time.time()
    res = {'steps': STEPS, 'rows': [], 'controls': []}
    # positive control: Latin enciphered with the cipher of chapter 15 (its homophone table uses Voynich word shapes)
    sys.argv_backup = sys.argv
    if not os.environ.get('SKIPCTRL'):
        lat = lang_words('Latin')
        L = LM(lat); units, uf = units_for(lat)
        ctrl_src = letters_of(open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read())
        s = ''.join(ctrl_src)
        rr = random.Random(77); toks = []; i = 0
        while i < len(s):
            n = 2 if rr.random() < PAIR and i + 1 < len(s) else 1
            toks.append(s[i:i + n]); i += n
        tf = Counter(toks); vf = Counter(A + B)
        pool = [w for w, c in vf.most_common()][:int(os.environ.get('HPOOL', '100000'))]
        need = {t: c / len(toks) for t, c in tf.items()}; have = Counter(); H = defaultdict(list)
        vt = sum(vf.values())
        lets = [t for t, _ in tf.most_common()]
        for w, t in zip(pool, lets):
            H[t].append(w); have[t] += vf[w] / vt
        for w in pool[len(lets):]:
            t = max(need, key=lambda t_: need[t_] - have[t_]); H[t].append(w); have[t] += vf[w] / vt
        def enc(tk):
            return [rr.choices(H[t], weights=[vf[w] for w in H[t]])[0] if H.get(t) else 'o' for t in tk]
        half = len(toks) // 2
        cA, cB = enc(toks[:half]), enc(toks[half:half + len(B)])
        key = solve_best(cA, L, units, uf, STEPS, 0)
        dB = decode(cB, key)
        res['controls'].append({'lang': 'Latin (Isidore, enciphered with the chapter 15 cipher)', 'coverage_B': coverage(dB[:20000], L.dict),
                                'unknown_share': dB.count('?') / max(1, len(dB)), 'sample': segment_sample(dB.replace('?', ''), L.dict),
                                'truth': s[2 * half if False else 0:0]})
        print('control', round(res['controls'][-1]['coverage_B'], 3), res['controls'][-1]['sample'][:160], round(time.time() - t0), flush=True)
        base_real = coverage(''.join(ctrl_src)[:20000], L.dict)
        res['latin_plain_coverage'] = base_real
    for nm in LANGS:
        ws = lang_words(nm)
        if not ws:
            print('missing', nm); continue
        L = LM(ws); units, uf = units_for(ws)
        for sd in range(int(os.environ.get('NSEED', '2'))):
            key = solve_best(A, L, units, uf, STEPS, sd)
            dB, dF = decode(B, key), decode(FK, key)
            row = {'lang': nm, 'seed': sd, 'coverage_B': coverage(dB[:20000], L.dict), 'coverage_fake': coverage(dF[:20000], L.dict),
                   'unknown_B': dB.count('?') / len(dB), 'plain_coverage': coverage(''.join(ws[-6000:])[:20000], L.dict),
                   'sample_B': segment_sample(dB.replace('?', ''), L.dict), 'sample_fake': segment_sample(dF.replace('?', ''), L.dict)}
            # shuffled letters of the same decoded stream: what coverage does chance give?
            sh = list(dB.replace('?', '')[:20000]); R.shuffle(sh); row['coverage_B_shuffled'] = coverage(''.join(sh), L.dict)
            res['rows'].append(row)
            print(nm, sd, {k: round(v, 3) for k, v in row.items() if isinstance(v, float)}, row['sample_B'][:120], round(time.time() - t0), flush=True)
            json.dump(res, open(os.path.join(OUT, os.environ.get('OUTF', 'lab3.json')), 'w'), ensure_ascii=False, indent=1)
    json.dump(res, open(os.path.join(OUT, os.environ.get('OUTF', 'lab3.json')), 'w'), ensure_ascii=False, indent=1)
    print('saved', round(time.time() - t0))
