"""Tests added in the fourth edition.
 F  positional forms: Arabic written with one symbol for each positional form of each letter (isolated/initial/medial/final)
 S  slot grammar: how many words follow one fixed order of "slots"; Voynich against hundreds of languages, sections and hands
 C  a stateful verbose cipher that 15th-century tools allow, built to imitate every measured property at once
 O  the original order of the leaves: bifolios re-nested and quires re-ordered by vocabulary, tested on independent labels
 D  word position and the drawing: top lines (flowers, leaves) against bottom lines (roots) on plant pages,
    and words that touch the drawing in the ZL transcription
Usage: python3 -I tests6.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file> [parts]"""
import sys, os, re, json, math, random, glob, csv, unicodedata, time
from collections import Counter, defaultdict
DATA, OUT, EXT, EXT4, ZLF = sys.argv[1:6]
PARTS = set(sys.argv[6:]) or {'F', 'S', 'C', 'O', 'D'}
HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(2027)
RP = os.path.join(OUT, 'tests6.json')
res = json.load(open(RP)) if os.path.exists(RP) else {}
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for m in MULTI:
            if w.startswith(m, i):
                out.append(m); i += len(m); break
        else:
            out.append(w[i]); i += 1
    return out
def save():
    json.dump(res, open(RP, 'w'), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- the manuscript: paragraphs of lines (Takahashi), page metadata (ZL)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
paras, cur, prev_end = [], {}, defaultdict(bool)
T_tok, L_tok, LINES = defaultdict(list), defaultdict(list), defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    f, pos, typ, text = m.group(1), m.group(3), m.group(4), m.group(6)
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if typ == 'L':
        L_tok[f] += toks; continue
    T_tok[f] += toks
    if typ == 'P':
        if pos == '@' or prev_end[f] or f not in cur:
            cur[f] = []; paras.append((f, cur[f]))
        prev_end[f] = '<$>' in text
        if toks:
            cur[f].append(toks); LINES[f].append(toks)
ZH = {}
order_zl = []
for l in open(ZLF, encoding='utf-8', errors='ignore'):
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', l)
    if m:
        ZH[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); order_zl.append(m.group(1))
P_all = [w for _, l in paras for t in l for w in t]
print('paragraphs', len(paras), 'tokens', len(P_all), 'zl pages', len(ZH), flush=True)

def profile(words, unit):
    pos = defaultdict(Counter)
    for w in words:
        u = unit(w)
        if len(u) < 2:
            continue
        for i, c in enumerate(u):
            pos[c]['b' if i == 0 else 'e' if i == len(u) - 1 else 'm'] += 1
    tot = sum(sum(v.values()) for v in pos.values())
    rigid = sum(sum(v.values()) for v in pos.values() if max(v.values()) / sum(v.values()) >= 0.8) / tot
    pc = Counter(); [pc.update(v) for v in pos.values()]
    mi = sum(n / tot * math.log2(n * tot / (sum(pos[c].values()) * pc[p])) for c, v in pos.items() for p, n in v.items())
    return {'rigid_share': rigid, 'mi_bits': mi, 'n_symbols': len(pos)}
def n_for(counter, share):
    tot = sum(counter.values()); acc = 0
    for i, (_, v) in enumerate(counter.most_common(), 1):
        acc += v
        if acc >= share * tot:
            return i
    return len(counter)

# ---------------------------------------------------------------- F
if 'F' in PARTS:
    NOJOIN = set('اأإآدذرزوؤةىء')
    def forms(w):
        out = []
        for i, c in enumerate(w):
            a = i > 0 and w[i - 1] not in NOJOIN and c != 'ء'
            b = i < len(w) - 1 and c not in NOJOIN and w[i + 1] != 'ء'
            out.append(c + ('M' if a and b else 'F' if a else 'I' if b else 'S'))
        return out
    ar = re.findall(r'[ء-ي]+', open(os.path.join(DATA, 'Arabic.txt'), encoding='utf-8').read())[:40000]
    fl = Counter(s for w in ar for s in forms(w)); ll = Counter(c for w in ar for c in w)
    vg = Counter(g for w in P_all for g in glyphs(w))
    res['forms'] = {'letters': profile(ar, list), 'forms': profile(ar, forms), 'voynich': profile(P_all, glyphs),
                    'n_forms': len(fl), 'n_forms_99': n_for(fl, 0.99), 'n_forms_95': n_for(fl, 0.95),
                    'n_letters': len(ll), 'n_voynich_99': n_for(vg, 0.99), 'n_voynich_95': n_for(vg, 0.95), 'n_voynich': len(vg)}
    print('F', {k: v for k, v in res['forms'].items()}, flush=True)
    save()

# ---------------------------------------------------------------- S
def runs(u):
    out = []
    for c in u:
        if not out or out[-1] != c:
            out.append(c)
    return tuple(out)
def slot_fit(words, unit, K=12, steps=15000, seed=0, fixed=None):
    """Largest share of word tokens whose units follow one fixed order of K slots (each unit has one slot)."""
    types = Counter(runs(unit(w)) for w in words)
    types = Counter(dict(types.most_common(int(os.environ.get('NTYPES', '3000')))))
    tl = list(types); tc = [types[t] for t in tl]; tot = sum(tc)
    syms = sorted({s for t in tl for s in t})
    if fixed is not None:
        slot = {s: fixed.get(s, -1) for s in syms}
        return sum(c for t, c in zip(tl, tc) if all(slot[a] >= 0 and slot[a] < slot[b] for a, b in zip(t, t[1:]))) / tot, slot
    rr = random.Random(seed)
    mp = defaultdict(list)
    for t, c in zip(tl, tc):
        for i, s in enumerate(t):
            mp[s].append(i / max(1, len(t) - 1))
    ranked = sorted(syms, key=lambda s: sum(mp[s]) / len(mp[s]))
    slot = {s: min(K - 1, int(i * K / len(ranked))) for i, s in enumerate(ranked)}
    if seed:
        for s in syms:
            if rr.random() < 0.3:
                slot[s] = rr.randrange(K)
    where = defaultdict(list)
    for k, t in enumerate(tl):
        for s in set(t):
            where[s].append(k)
    def ok(t):
        return all(slot[a] < slot[b] for a, b in zip(t, t[1:]))
    good = [ok(t) for t in tl]
    cov = sum(c for g, c in zip(good, tc) if g)
    T = tot * 0.002
    for it in range(steps):
        s = rr.choice(syms); old = slot[s]; slot[s] = rr.randrange(K)
        if slot[s] == old:
            continue
        d = 0; ch = []
        for k in where[s]:
            g = ok(tl[k])
            if g != good[k]:
                d += tc[k] if g else -tc[k]; ch.append((k, g))
        if d >= 0 or rr.random() < math.exp(d / T):
            cov += d
            for k, g in ch:
                good[k] = g
        else:
            slot[s] = old
        T = max(tot * 1e-5, T * 0.9995)
    return cov / tot, slot
def shuffled(words, unit, rr):
    out = []
    for w in words:
        u = list(unit(w)); rr.shuffle(u); out.append(tuple(u))
    return out
STRIP = re.compile('[̀-֑ͯ-ׇً-ٰٟؐ-ؚۖ-ۭ҃-҉]')
def words_of(text):
    text = unicodedata.normalize('NFC', text.lower())
    ws, cur_ = [], []
    for ch in text:
        if unicodedata.category(ch)[0] in 'LM':
            cur_.append(ch)
        elif cur_:
            ws.append(''.join(cur_)); cur_ = []
    if cur_:
        ws.append(''.join(cur_))
    ws = [STRIP.sub('', w) for w in ws]
    return [w for w in ws if w and unicodedata.category(w[0])[0] == 'L']
if 'S' in PARTS:
    t0 = time.time()
    S = {'texts': []}
    best = None
    for sd in range(3):
        cv, sl = slot_fit(P_all[:30000], glyphs, seed=sd, steps=25000)
        if not best or cv > best[0]:
            best = (cv, sl)
    vcov, vslot = best
    sh = shuffled(P_all[:30000], glyphs, R)
    vsh, _ = slot_fit(sh, lambda t: t, steps=25000)
    S['voynich'] = {'coverage': vcov, 'shuffled': vsh, 'slots': {s: v for s, v in sorted(vslot.items(), key=lambda kv: kv[1])}}
    print('voynich slots', round(vcov, 3), 'shuffled', round(vsh, 3), round(time.time() - t0), flush=True)
    # sections and hands, with the slots learned on the whole manuscript
    SEC = {f: ZH.get(f, {}).get('I', '?') for f in T_tok}
    HAND = {f: ZH.get(f, {}).get('H', '?') for f in T_tok}
    sub = {}
    for lab, key_ in [('section', SEC), ('hand', HAND)]:
        groups = defaultdict(list)
        for f_, l in paras:
            groups[key_.get(f_, '?')] += [w for t in l for w in t]
        for g, ws in groups.items():
            if len(ws) >= 800:
                cv, _ = slot_fit(ws, glyphs, fixed=vslot)
                cv_own, _ = slot_fit(ws, glyphs, steps=8000)
                sub[f'{lab}:{g}'] = {'n': len(ws), 'coverage_fixed': cv, 'coverage_own': cv_own}
    S['subsets'] = sub
    print('subsets', {k: (round(v['coverage_fixed'], 3), round(v['coverage_own'], 3)) for k, v in sub.items()}, flush=True)
    # languages: the seven reference languages, then eBible languages (one translation each)
    texts = []
    for nm in ['Latin', 'Italian', 'German', 'French', 'Spanish', 'English', 'Arabic']:
        p = os.path.join(DATA, nm + '.txt')
        if os.path.exists(p):
            texts.append((nm, 'living' if nm != 'Latin' else 'ancient', words_of(open(p, encoding='utf-8').read())[:30000]))
    fk = json.load(open(os.path.join(OUT, 'fake_texts.json')))
    for k, v in fk.items():
        texts.append((k, 'generated', v[:30000]))
    nb = glob.glob(os.path.join(EXT4, 'naibbe/encrypted/nathist_output_ciphertext.txt'))
    if nb:
        texts.append(('Naibbe cipher', 'generated', re.findall(r'[a-z]+', open(nb[0]).read())[:30000]))
    EB = os.path.join(EXT4, 'ebible')
    meta = {r['code']: r for r in csv.DictReader(open(os.path.join(EB, 'metadata/lang_details.tsv'), encoding='utf-8'), delimiter='\t')}
    seen = set(); fps = []
    for fp in sorted(glob.glob(os.path.join(EB, 'corpus/*.txt'))):
        code = os.path.basename(fp).split('-')[0]
        if code not in seen:
            seen.add(code); fps.append(fp)
    R.shuffle(fps)
    NLANG = int(os.environ.get('NLANG', '120'))
    for fp in fps:
        if sum(1 for t in texts if t[1] == 'living') >= NLANG:
            break
        lines = [l for l in open(fp, encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
        if len(lines) < 3000:
            continue
        ws = words_of(''.join(lines[:6000]))
        if not ws or sum(map(len, ws)) / len(ws) > 12 or len({c for w in ws[:5000] for c in w}) > 60:
            continue
        code = os.path.basename(fp).split('-')[0]
        texts.append((meta.get(code, {}).get('lang', code), 'living', ws[:30000]))
    for nm, grp, ws in texts:
        unit = glyphs if grp == 'generated' else list
        cv, _ = slot_fit(ws, unit, steps=8000)
        cs, _ = slot_fit(shuffled(ws, unit, R), lambda t: t, steps=8000)
        wl = sum(len(runs(unit(w))) for w in ws) / len(ws)
        nsym = len({s for w in ws[:20000] for s in unit(w)})
        S['texts'].append({'name': nm, 'group': grp, 'coverage': cv, 'shuffled': cs, 'wl_runs': wl, 'n_symbols': nsym})
        if len(S['texts']) % 25 == 0:
            print(len(S['texts']), 'texts', round(time.time() - t0), flush=True)
            res['slots'] = S; save()
    liv = [t for t in S['texts'] if t['group'] == 'living']
    S['share_living_at_or_above'] = sum(1 for t in liv if t['coverage'] >= vcov) / max(1, len(liv))
    S['max_living'] = max(liv, key=lambda t: t['coverage']) if liv else None
    res['slots'] = S; save()
    print('slots done', round(vcov, 3), 'living >=', S['share_living_at_or_above'], S['max_living'], flush=True)

# ---------------------------------------------------------------- C
def line_metrics(par_lines):
    """The line measures of chapter 5, on paragraphs given as lists of lines (lists of words)."""
    def mi(pairs):
        c = Counter(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); n = len(pairs)
        return sum(k / n * math.log2(k * n / (a[x] * b[y])) for (x, y), k in c.items())
    def mic(pairs, reps=20):
        xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; base = 0
        for _ in range(reps):
            y2 = ys[:]; R.shuffle(y2); base += mi(list(zip(xs, y2))) / reps
        return mi(pairs) - base
    within, across = [], []
    for lines in par_lines:
        for t in lines:
            within += [(glyphs(a)[-1], glyphs(b)[0]) for a, b in zip(t, t[1:])]
        for t1, t2 in zip(lines, lines[1:]):
            across.append((glyphs(t1[-1])[-1], glyphs(t2[0])[0]))
    k = min(len(within), len(across))
    def kl(p, q):
        tp, tq = sum(p.values()), sum(q.values())
        return sum(v / tp * math.log2((v / tp) / ((q.get(x, 0) + 0.5) / (tq + 0.5 * len(p)))) for x, v in p.items())
    first_g = Counter(glyphs(t[0])[0] for l in par_lines for t in l)
    other_g = Counter(glyphs(w)[0] for l in par_lines for t in l for w in t[1:])
    PF = {'p', 'f', 'cph', 'cfh'}
    hp = lambda w: any(g in PF for g in glyphs(w))
    items = [(l[0], [w for t in l[1:] for w in t]) for l in par_lines if len(l) >= 2]
    a = sum(1 for fl_, _ in items for w in fl_ if hp(w)) / max(1, sum(len(fl_) for fl_, _ in items))
    b = sum(1 for _, rest in items for w in rest if hp(w)) / max(1, sum(len(rest) for _, rest in items))
    ls = [t for l in par_lines for t in l]
    m_end = sum(1 for t in ls if glyphs(t[-1])[-1] == 'm') / len(ls)
    ws = [w for t in ls for w in t[:-1]]
    m_else = sum(1 for w in ws if glyphs(w)[-1] == 'm') / len(ws)
    return {'within': mic(R.sample(within, k)), 'across': mic(across), 'start_kl': kl(first_g, other_g),
            'pf_ratio': a / b if b else float('nan'), 'm_end': m_end, 'm_else': m_else}
def fingerprint(tokens):
    g = []
    for w in tokens:
        g += glyphs(w) + [' ']
    c1 = Counter(g); n1 = len(g)
    h1 = -sum(v / n1 * math.log2(v / n1) for v in c1.values())
    c2 = Counter(zip(g, g[1:])); n2 = len(g) - 1
    h12 = -sum(v / n2 * math.log2(v / n2) for v in c2.values())
    t10 = tokens[:10000]
    return {'h1': h1, 'h2': h12 - h1, 'wl': sum(len(glyphs(w)) for w in tokens) / len(tokens), 'ttr10k': len(set(t10)) / len(t10),
            'top10': sum(v for _, v in Counter(tokens).most_common(10)) / len(tokens)}
def order_info(tokens, top=300, reps=5):
    voc = {w for w, _ in sorted(Counter(tokens).items(), key=lambda kv: (-kv[1], kv[0]))[:top]}
    seq = [w if w in voc else '<o>' for w in tokens]
    def m(s):
        pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
        return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())
    base = 0
    for _ in range(reps):
        t = seq[:]; R.shuffle(t); base += m(t) / reps
    return m(seq) - base
def all_metrics(par_lines):
    toks = [w for l in par_lines for t in l for w in t]
    out = fingerprint(toks); out.update(line_metrics(par_lines))
    wins = [toks[i:i + 1939] for i in range(0, 5 * 1939, 1939) if len(toks[i:i + 1939]) == 1939]
    out['order_info'] = sum(order_info(w) for w in wins) / max(1, len(wins))
    out['rigid_share'] = profile(toks, glyphs)['rigid_share']
    return out
if 'C' in PARTS:
    # what a cipher clerk could keep on the desk: (1) a homophone table built like a nomenclator, (2) a small "joining" table
    # saying which word beginnings follow which endings, (3) two line conventions (fresh start on each line; p/f for t/k in the
    # first line of a paragraph; an m-ending at the end of a line) - all of them simple lookups, no arithmetic.
    pls = [l for _, l in paras if len(l) >= 1]
    vt = [w for l in pls for t in l for w in t]
    vf = Counter(vt)
    first = Counter(glyphs(w)[0] for w in vt); last = Counter(glyphs(w)[-1] for w in vt)
    pairs = Counter((glyphs(a)[-1], glyphs(b)[0]) for l in pls for t in l for a, b in zip(t, t[1:]))
    np_ = sum(pairs.values())
    link = {(x, y): (pairs[(x, y)] / np_) / ((last[x] / len(vt)) * (first[y] / len(vt))) for (x, y) in pairs}
    ls_first = Counter(glyphs(t[0])[0] for l in pls for t in l)
    plain = re.sub(r'[^a-z]', '', ' '.join(re.findall(r'[a-z]+', open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0],
                                                                         encoding='utf-8', errors='ignore').read().lower())))
    plain = plain.replace('j', 'i').replace('v', 'u')
    toks_p, i = [], 0
    while i < len(plain):                 # as in Naibbe: each cipher word carries one or two plaintext letters
        n = 2 if (R.random() < 0.5 and i + 1 < len(plain)) else 1
        toks_p.append(plain[i:i + n]); i += n
    tf = Counter(toks_p)
    # homophones: real Voynich word shapes, dealt to plaintext tokens so that each token's share matches its frequency;
    # p/f and m-final shapes are kept out, they are made by the line conventions
    pool = [w for w, c in vf.most_common() if c >= 1 and not any(g in ('p', 'f', 'cph', 'cfh') for g in glyphs(w)) and glyphs(w)[-1] != 'm']
    need = {t: c / len(toks_p) for t, c in tf.items()}
    have = Counter(); H = defaultdict(list)
    vtot = sum(vf[w] for w in pool)
    rare_first = [t for t, _ in tf.most_common()][::-1]
    for t, w in zip(rare_first, pool[::-1]):        # every token gets at least one shape (rare tokens take rare shapes)
        H[t].append(w); have[t] += vf[w] / vtot
    pool = pool[:len(pool) - len(rare_first)]
    for w in pool:
        t = max(need, key=lambda t_: need[t_] - have[t_])
        H[t].append(w); have[t] += vf[w] / vtot
    owner = {w: t for t, ws in H.items() for w in ws}
    PFMAP = {'t': 'p', 'k': 'f', 'cth': 'cph', 'ckh': 'cfh'}
    def to_pf(w):
        g = glyphs(w)
        return ''.join(PFMAP.get(x, x) for x in g)
    def to_m(w):
        g = glyphs(w)
        if g[-1] in ('n', 'r', 'l', 'y') and len(g) >= 2:
            return ''.join(g[:-1]) + ('m' if g[-1] != 'y' else 'am')
        return w + 'm'
    def decode_word(w, line_end, first_line):
        return owner.get(w)
    line_lens = [len(t) for l in pls for t in l]
    par_lens = [len(l) for l in pls]
    def make(state_rules=True, line_rules=True, seed=1):
        rr = random.Random(seed)
        out, k = [], 0
        while k < len(toks_p):
            nl = rr.choice(par_lens); par = []; prev = None
            for li in range(nl):
                n = rr.choice(line_lens); line = []
                if line_rules:
                    prev = None
                for j in range(n):
                    if k >= len(toks_p):
                        break
                    cand = H.get(toks_p[k]) or ['o']; k += 1
                    wts = []
                    for w in cand:
                        x = vf[w]
                        if state_rules:
                            g0 = glyphs(w)[0]
                            if j == 0 and line_rules:
                                x *= ((ls_first[g0] / sum(ls_first.values())) / (first[g0] / len(vt))) ** 1.6
                            elif prev is not None:
                                x *= link.get((prev, g0), 0.05) ** 1.4
                        wts.append(x)
                    w = rr.choices(cand, weights=wts)[0]
                    if line_rules and rr.random() < (0.55 if li == 0 else 0.03):
                        w = to_pf(w)
                    line.append(w); prev = glyphs(w)[-1]
                if line_rules and line and rr.random() < 0.16:
                    line[-1] = to_m(line[-1])
                if line_rules and len(line) > 2 and rr.random() < 0.06:
                    j_ = rr.randrange(len(line) - 1); line[j_] = to_m(line[j_])      # the same abbreviation, rarely, inside a line
                if line:
                    par.append(line)
            if par:
                out.append(par)
        return out
    variants = {'voynich': pls, 'stateful cipher': make(True, True), 'without joining table': make(False, True),
                'without line conventions': make(True, False)}
    C = {k: all_metrics(v) for k, v in variants.items()}
    # decryption check: the clerk's reader recovers the plaintext exactly
    ct = make(True, True, seed=9)
    inv_pf = {'p': 't', 'f': 'k', 'cph': 'cth', 'cfh': 'ckh'}
    rec = []
    for par in ct:
        for li, line in enumerate(par):
            for j, w in enumerate(line):
                cands = [w, ''.join(inv_pf.get(x, x) for x in glyphs(w))]
                if glyphs(w)[-1] == 'm':
                    g = glyphs(w)
                    if g[-1] == 'm':
                        base = ''.join(g[:-1])
                        cands += [base + e for e in ('n', 'r', 'l', '')] + ([base[:-1] + 'y'] if base.endswith('a') else [])
                        cands += [''.join(inv_pf.get(x, x) for x in glyphs(c)) for c in list(cands)]
                rec.append(next((owner[c] for c in cands if c in owner), '?'))
    C['decryption_check'] = {'letters': len(plain), 'recovered_share': sum(1 for a, b in zip(rec, toks_p) if a == b) / len(toks_p),
                             'homophones': len(owner), 'tokens': len(tf)}
    C['sample'] = [' '.join(l) for l in variants['stateful cipher'][3][:4]]
    res['stateful_cipher'] = C; save()
    for k, v in C.items():
        print('C', k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()} if isinstance(v, dict) else v, flush=True)

# ---------------------------------------------------------------- O
if 'O' in PARTS:
    import numpy as np
    pages = [f for f in order_zl if f in ZH]
    leaves = defaultdict(list)
    for f in pages:
        leaves[(ZH[f]['Q'], ZH[f].get('F', f))].append(f)
    quires = []
    for f in pages:
        q = ZH[f]['Q']
        if not quires or quires[-1] != q:
            quires.append(q)
    struct = {}
    for q in quires:
        lv = []
        for f in pages:
            if ZH[f]['Q'] == q and (q, ZH[f].get('F', f)) not in lv:
                lv.append((q, ZH[f].get('F', f)))
        bif = defaultdict(list)
        for x in lv:
            b = ZH[leaves[x][0]].get('B', '0')
            bif[b].append(x)
        nest = sorted(bif, key=lambda b: lv.index(bif[b][0]))
        struct[q] = [bif[b] for b in nest]
    def sequence(state):
        qorder, qst = state
        out = []
        for q in qorder:
            first, second = [], []
            for bl, flip in qst[q]:
                if len(bl) == 2:
                    a, b = (bl[1], bl[0]) if flip else (bl[0], bl[1])
                    pa = leaves[a][::-1] if flip else leaves[a]
                    pb = leaves[b][::-1] if flip else leaves[b]
                    first.append(pa); second.append(pb)
                else:
                    first.append([p for x in bl for p in leaves[x]])
            out += [p for x in first for p in x] + [p for x in second[::-1] for p in x]
        return out
    cur_state = (quires[:], {q: [(bl, False) for bl in struct[q]] for q in quires})
    cur_seq = sequence(cur_state)
    voc = [w for w, c in Counter(w for f in pages for w in T_tok.get(f, [])).items() if c >= 3]
    vi = {w: i for i, w in enumerate(voc)}
    X = np.zeros((len(pages), len(voc)))
    pi = {f: i for i, f in enumerate(pages)}
    for f in pages:
        for w in T_tok.get(f, []):
            if w in vi:
                X[pi[f], vi[w]] += 1
    df = (X > 0).sum(0); X = X * np.log(len(pages) / (1 + df))
    X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9)
    S_ = X @ X.T
    def score(seq):
        ix = [pi[f] for f in seq]
        return float(sum(S_[a, b] for a, b in zip(ix, ix[1:])))
    def switches(seq, key_):
        v = [ZH[f].get(key_, '?') for f in seq]
        return sum(1 for a, b in zip(v, v[1:]) if a != b)
    def anneal(seed, steps=30000):
        rr = random.Random(seed)
        st = (quires[:], {q: [(bl, rr.random() < 0.5 if seed else False) for bl in struct[q]] for q in quires})
        for q in quires:
            if seed:
                rr.shuffle(st[1][q])
        if seed:
            rr.shuffle(st[0])
        sc = score(sequence(st)); T = 0.5
        for it in range(steps):
            qo, qs = st
            mv = rr.random()
            if mv < 0.15:
                i, j = rr.sample(range(len(qo)), 2); qo[i], qo[j] = qo[j], qo[i]; undo = ('q', i, j)
            else:
                q = rr.choice(quires)
                if len(qs[q]) < 2 or mv < 0.45:
                    k = rr.randrange(len(qs[q])); bl, fl = qs[q][k]; qs[q][k] = (bl, not fl); undo = ('f', q, k)
                else:
                    i, j = rr.sample(range(len(qs[q])), 2); qs[q][i], qs[q][j] = qs[q][j], qs[q][i]; undo = ('s', q, i, j)
            s2 = score(sequence(st))
            if s2 >= sc or rr.random() < math.exp((s2 - sc) / T):
                sc = s2
            else:
                if undo[0] == 'q':
                    qo[undo[1]], qo[undo[2]] = qo[undo[2]], qo[undo[1]]
                elif undo[0] == 'f':
                    bl, fl = qs[undo[1]][undo[2]]; qs[undo[1]][undo[2]] = (bl, not fl)
                else:
                    a_, b_ = undo[2], undo[3]; qs[undo[1]][a_], qs[undo[1]][b_] = qs[undo[1]][b_], qs[undo[1]][a_]
            T = max(0.002, T * 0.9997)
        return sc, (st[0][:], {q: list(v) for q, v in st[1].items()})
    best = None
    for sd in range(4):
        sc, st = anneal(sd)
        if not best or sc > best[0]:
            best = (sc, st)
    best_seq = sequence(best[1])
    rnd = []
    for k in range(300):
        rr = random.Random(1000 + k)
        st = (quires[:], {q: [(bl, rr.random() < 0.5) for bl in struct[q]] for q in quires})
        rr.shuffle(st[0])
        for q in quires:
            rr.shuffle(st[1][q])
        sq = sequence(st)
        rnd.append({'score': score(sq), 'I': switches(sq, 'I'), 'L': switches(sq, 'L'), 'H': switches(sq, 'H')})
    def summ(seq):
        return {'score': score(seq), 'I': switches(seq, 'I'), 'L': switches(seq, 'L'), 'H': switches(seq, 'H')}
    O = {'current': summ(cur_seq), 'proposed': summ(best_seq),
         'random_mean': {k: sum(r[k] for r in rnd) / len(rnd) for k in rnd[0]},
         'random_p_score_ge_current': sum(1 for r in rnd if r['score'] >= score(cur_seq)) / len(rnd),
         'quire_order': best[1][0], 'n_pages': len(pages), 'n_quires': len(quires),
         'moved_bifolios': [], 'flipped': []}
    for q in quires:
        orig = [tuple(bl) for bl in struct[q]]
        new = [(tuple(bl), fl) for bl, fl in best[1][1][q]]
        for k, (bl, fl) in enumerate(new):
            if orig.index(bl) != k:
                O['moved_bifolios'].append({'quire': q, 'leaves': [leaves[x][0] for x in bl], 'from': orig.index(bl) + 1, 'to': k + 1})
            if fl:
                O['flipped'].append({'quire': q, 'leaves': [leaves[x][0] for x in bl]})
    res['leaf_order'] = O; save()
    print('O', {k: v for k, v in O.items() if k in ('current', 'proposed', 'random_mean', 'random_p_score_ge_current')}, 'quires', O['quire_order'], flush=True)

# ---------------------------------------------------------------- D
if 'D' in PARTS:
    def js(c1, c2):
        t1, t2 = sum(c1.values()), sum(c2.values())
        keys = set(c1) | set(c2); d = 0
        for k in keys:
            p, q = c1.get(k, 0) / t1, c2.get(k, 0) / t2; m = (p + q) / 2
            d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
        return d / 2
    def topbottom(fs, rr, perm=False):
        top, bot = Counter(), Counter()
        for f in fs:
            ls = [t[1:] for t in LINES[f]]              # the first word of each line is left out (line-start effects)
            ls = [t for t in ls if t]
            if len(ls) < 6:
                continue
            if perm:
                ls = ls[:]; rr.shuffle(ls)
            k = len(ls) // 3
            for t in ls[:k]:
                top.update(glyphs(w)[-1] for w in t); top.update('^' + glyphs(w)[0] for w in t)
            for t in ls[-k:]:
                bot.update(glyphs(w)[-1] for w in t); bot.update('^' + glyphs(w)[0] for w in t)
        return js(top, bot) if top and bot else 0
    D = {}
    for lab, sec in [('plants', 'H'), ('recipes (no drawing)', 'S'), ('biological', 'B')]:
        fs = [f for f in LINES if ZH.get(f, {}).get('I') == sec]
        obs = topbottom(fs, R)
        null = sorted(topbottom(fs, R, perm=True) for _ in range(300))
        D[lab] = {'pages': len(fs), 'obs': obs, 'null_mean': sum(null) / len(null), 'null_95': null[int(0.95 * len(null))],
                  'ratio': obs / (sum(null) / len(null)), 'p': (sum(1 for x in null if x >= obs) + 1) / 301}
    # words that touch the drawing: ZL marks a plant interrupting a line with <->
    near, far = Counter(), Counter(); nn = nf = 0
    for l in open(ZLF, encoding='utf-8', errors='ignore'):
        m = re.match(r'^<(f\w+)\.\w+,[@+*=]P\w*>\s+(.*)$', l)
        if not m or ZH.get(m.group(1), {}).get('I') != 'H' or '<->' not in m.group(2):
            continue
        t = re.sub(r'<![^>]*>|<[%$]>', '', m.group(2))
        parts_ = t.split('<->')
        segs = [[w for w in re.split(r'[.,]', re.sub(r'<[^>]*>|\[([^:\]]*):[^\]]*\]', r'\1', s)) if re.fullmatch(r'[a-z]+', w)] for s in parts_]
        for k, sg in enumerate(segs):
            for j, w in enumerate(sg):
                is_near = (j == len(sg) - 1 and k < len(segs) - 1) or (j == 0 and k > 0)
                feats = [glyphs(w)[-1], '^' + glyphs(w)[0]]
                if is_near:
                    near.update(feats); nn += 1
                else:
                    far.update(feats); nf += 1
    obs = js(near, far)
    # null: random relabelling of the same number of words as "near"
    words_all = []
    for l in open(ZLF, encoding='utf-8', errors='ignore'):
        m = re.match(r'^<(f\w+)\.\w+,[@+*=]P\w*>\s+(.*)$', l)
        if m and ZH.get(m.group(1), {}).get('I') == 'H' and '<->' in m.group(2):
            t = re.sub(r'<![^>]*>|<[%$]>|<->', '.', m.group(2))
            words_all += [w for w in re.split(r'[.,]', re.sub(r'<[^>]*>|\[([^:\]]*):[^\]]*\]', r'\1', t)) if re.fullmatch(r'[a-z]+', w)]
    null = []
    for _ in range(300):
        idx = set(R.sample(range(len(words_all)), min(nn, len(words_all))))
        a, b = Counter(), Counter()
        for i, w in enumerate(words_all):
            (a if i in idx else b).update([glyphs(w)[-1], '^' + glyphs(w)[0]])
        null.append(js(a, b))
    null.sort()
    D['touching_drawing'] = {'near_words': nn, 'other_words': nf, 'obs': obs, 'null_mean': sum(null) / len(null),
                             'null_95': null[int(0.95 * len(null))], 'p': (sum(1 for x in null if x >= obs) + 1) / 301,
                             'near_top_end': Counter(dict((k, v) for k, v in near.items() if not k.startswith('^'))).most_common(5),
                             'far_top_end': Counter(dict((k, v) for k, v in far.items() if not k.startswith('^'))).most_common(5)}
    res['drawing_position'] = D; save()
    for k, v in D.items():
        print('D', k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()}, flush=True)
print('saved', RP)

# ---------------------------------------------------------------- D2: is a drawing break read like a line break?
if 'D2' in PARTS:
    def js(c1, c2):
        t1, t2 = sum(c1.values()), sum(c2.values()); d = 0
        for k in set(c1) | set(c2):
            p, q = c1.get(k, 0) / t1, c2.get(k, 0) / t2; m = (p + q) / 2
            d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
        return d / 2
    seg_end, seg_start, line_end, line_start, middle = Counter(), Counter(), Counter(), Counter(), Counter()
    for l in open(ZLF, encoding='utf-8', errors='ignore'):
        m = re.match(r'^<(f\w+)\.\w+,[@+*=]P\w*>\s+(.*)$', l)
        if not m or ZH.get(m.group(1), {}).get('I') != 'H':
            continue
        t = re.sub(r'<![^>]*>|<[%$]>', '', m.group(2))
        segs = [[w for w in re.split(r'[.,]', re.sub(r'<[^>]*>|\[([^:\]]*):[^\]]*\]', r'\1', s)) if re.fullmatch(r'[a-z]+', w)] for s in t.split('<->')]
        segs = [s for s in segs if s]
        for k, sg in enumerate(segs):
            for j, w in enumerate(sg):
                g = glyphs(w)
                if k == 0 and j == 0:
                    line_start['^' + g[0]] += 1
                elif j == 0:
                    seg_start['^' + g[0]] += 1
                if k == len(segs) - 1 and j == len(sg) - 1:
                    line_end[g[-1]] += 1
                elif j == len(sg) - 1:
                    seg_end[g[-1]] += 1
                if 0 < j < len(sg) - 1:
                    middle[g[-1]] += 1; middle['^' + g[0]] += 1
    mid_end = Counter({k: v for k, v in middle.items() if not k.startswith('^')})
    mid_start = Counter({k: v for k, v in middle.items() if k.startswith('^')})
    res['drawing_break'] = {'end: drawing vs line': js(seg_end, line_end), 'end: drawing vs middle': js(seg_end, mid_end),
                            'end: line vs middle': js(line_end, mid_end),
                            'start: drawing vs line': js(seg_start, line_start), 'start: drawing vs middle': js(seg_start, mid_start),
                            'start: line vs middle': js(line_start, mid_start),
                            'n': {'seg_end': sum(seg_end.values()), 'line_end': sum(line_end.values()), 'seg_start': sum(seg_start.values()),
                                  'line_start': sum(line_start.values())},
                            'm_share': {'before drawing': seg_end['m'] / max(1, sum(seg_end.values())), 'line end': line_end['m'] / max(1, sum(line_end.values())),
                                        'middle': mid_end['m'] / max(1, sum(mid_end.values()))}}
    save()
    print('D2', res['drawing_break'], flush=True)
