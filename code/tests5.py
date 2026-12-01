"""Further tests for the 2026 edition:
 Z. zodiac labels: are labels at the same position of different signs more alike than chance, and does their order repeat
    from month to month?
 N. Naibbe ciphertexts (Greshko 2025, published files) measured with the chapter-11 fingerprint and word-order tools
 P. position profiles of letters: Voynich glyphs vs Arabic letters vs Latin letters (first/middle/last of word)
 K. al-Kindi frequency analysis applied to the manuscript (rank mapping to Arabic letters)
Usage: python3 -I tests5.py <data_dir> <out_dir> <ext4_dir> [Z N P K]"""
import sys, os, re, json, math, random, glob
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT, EXT4 = sys.argv[1:4]
PARTS = set(sys.argv[4:]) or {'Z', 'N', 'P', 'K'}
R = random.Random(11)
RP = os.path.join(OUT, 'tests5.json')
res = json.load(open(RP)) if os.path.exists(RP) else {}
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0], VA)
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
def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]
def sim(a, b):
    ga, gb = glyphs(a), glyphs(b)
    return 1 - lev(ga, gb) / max(len(ga), len(gb), 1)

LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
lines_raw = [l.rstrip('\n') for l in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1')]

# ---------------------------------------------------------------- Z
if 'Z' in PARTS:
    ZP = ['f70v2', 'f71r', 'f71v', 'f72r1', 'f72r2', 'f72r3', 'f72v3', 'f72v2', 'f72v1', 'f73r', 'f73v']   # Pisces … Sagittarius
    rings = defaultdict(list)
    for raw in lines_raw:
        m = LOC.match(raw)
        if not m or m.group(1) not in ZP:
            continue
        f, typ, sub = m.group(1), m.group(4), m.group(5)
        toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
        if typ == 'L' and toks:
            if not rings[f] or rings[f][-1] is None:
                rings[f] = [x for x in rings[f] if x is not None] + [[]]
            rings[f][-1].append(toks[0])
        elif typ != 'L' and rings[f] and rings[f][-1] is not None:
            rings[f].append(None)          # a circle of text closes the ring of labels
    rings = {f: [r for r in rs if r] for f, rs in rings.items()}
    pages = [f for f in ZP if rings.get(f)]
    def aligned_score(rg, pairs):
        tot = n = 0
        for p, q in pairs:
            for k in range(min(len(rg[p]), len(rg[q]))):
                a, b = rg[p][k], rg[q][k]
                if len(a) < 3 or len(b) < 3:
                    continue
                for i, w in enumerate(a):
                    j = round(i / max(len(a) - 1, 1) * (len(b) - 1))
                    tot += sim(w, b[j]); n += 1
        return tot / max(n, 1)
    def prefix_agree(rg, pairs):
        tot = n = 0
        for p, q in pairs:
            for k in range(min(len(rg[p]), len(rg[q]))):
                a, b = rg[p][k], rg[q][k]
                for i, w in enumerate(a):
                    j = round(i / max(len(a) - 1, 1) * (len(b) - 1))
                    tot += w[:2] == b[j][:2]; n += 1
        return tot / max(n, 1)
    allp = [(p, q) for i, p in enumerate(pages) for q in pages[i + 1:]]
    cons = list(zip(pages, pages[1:]))
    obs = {'all_pairs_sim': aligned_score(rings, allp), 'consecutive_sim': aligned_score(rings, cons),
           'consecutive_prefix': prefix_agree(rings, cons)}
    nulls = {k: [] for k in obs}
    for _ in range(1000):
        rg = {f: [R.sample(r, len(r)) for r in rs] for f, rs in rings.items()}
        nulls['all_pairs_sim'].append(aligned_score(rg, allp))
        nulls['consecutive_sim'].append(aligned_score(rg, cons))
        nulls['consecutive_prefix'].append(prefix_agree(rg, cons))
    out = {}
    for k, v in obs.items():
        nl = nulls[k]; mu = sum(nl) / len(nl)
        out[k] = {'obs': v, 'null_mean': mu, 'p': (1 + sum(x >= v for x in nl)) / (1 + len(nl))}
    labs = [w for f in pages for r in rings[f] for w in r]
    cnt = Counter(labs)
    reuse = sum(1 for w, c in cnt.items() if c > 1)
    out['n_labels'] = len(labs); out['n_pages'] = len(pages); out['ring_sizes'] = {f: [len(r) for r in rings[f]] for f in pages}
    out['repeated_label_types'] = reuse; out['distinct'] = len(cnt)
    out['top_repeated'] = cnt.most_common(8)
    pref = Counter(w[:2] for w in labs)
    out['prefix_share'] = {k: v / len(labs) for k, v in pref.most_common(6)}
    res['zodiac_labels'] = out
    print(json.dumps(out, ensure_ascii=False)[:900])
    json.dump(res, open(RP, 'w'), indent=1)

# ---------------------------------------------------------------- N : Naibbe ciphertexts
def fingerprint(tokens):
    """h1/h2 of glyph stream (words separated), mean word length in glyphs, type-token ratio on 10k tokens, top-10 share."""
    g = []
    for w in tokens:
        g += glyphs(w) + [' ']
    c1 = Counter(g); n1 = len(g)
    h1 = -sum(v / n1 * math.log2(v / n1) for v in c1.values())
    c2 = Counter(zip(g, g[1:])); n2 = len(g) - 1
    h12 = -sum(v / n2 * math.log2(v / n2) for v in c2.values())
    wl = sum(len(glyphs(w)) for w in tokens) / len(tokens)
    t10 = tokens[:10000]
    return {'h1': h1, 'h2': h12 - h1, 'wl': wl, 'ttr10k': len(set(t10)) / len(t10), 'n': len(tokens),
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
def lines_mi(lines):
    """within-line vs across-line link between last glyph and next first glyph (shuffle-corrected MI)."""
    def mi(pairs):
        n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); c = Counter(pairs)
        return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items())
    def mic(pairs):
        xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; base = 0
        for _ in range(10):
            y2 = ys[:]; R.shuffle(y2); base += mi(list(zip(xs, y2))) / 10
        return mi(pairs) - base
    wi = [(glyphs(a)[-1], glyphs(b)[0]) for t in lines for a, b in zip(t, t[1:])]
    ac = [(glyphs(a[-1])[-1], glyphs(b[0])[0]) for a, b in zip(lines, lines[1:]) if a and b]
    k = min(len(wi), len(ac))
    return {'within': mic(R.sample(wi, k)), 'across': mic(ac), 'n_across': len(ac)}

if 'N' in PARTS:
    files = sorted(glob.glob(os.path.join(EXT4, 'naibbe/encrypted/*.txt')) + glob.glob(os.path.join(EXT4, 'naibbe/encrypted/examples/*.txt')))
    nb = {}
    for fp in files:
        txt = open(fp, encoding='utf-8', errors='ignore').read()
        ls = [[w for w in re.split(r'[.\s]+', l.strip()) if re.fullmatch(r'[a-z]+', w)] for l in txt.split('\n')]
        ls = [l for l in ls if l]
        toks = [w for l in ls for w in l]
        if len(toks) < 3000:
            continue
        name = os.path.basename(fp).replace('.txt', '')
        r = fingerprint(toks)
        wins = [toks[i:i + 1939] for i in range(0, min(len(toks), 5 * 1939) - 1938, 1939)]
        r['order_info'] = sum(order_info(w) for w in wins) / len(wins)
        r['lines'] = lines_mi(ls) if len(ls) > 200 else None
        r['mean_line_words'] = len(toks) / len(ls)
        nb[name] = r
        print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != 'lines'}, r['lines'] and {k: round(v, 4) for k, v in r['lines'].items()})
    # Voynich reference with the same functions
    T = defaultdict(list); Ls = defaultdict(list)
    for raw in lines_raw:
        m = LOC.match(raw)
        if m and m.group(4) == 'P':
            toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
            if toks:
                T[m.group(1)].extend(toks); Ls[m.group(1)].append(toks)
    vt = [w for f in T for w in T[f]]
    vr = fingerprint(vt)
    wins = [vt[i:i + 1939] for i in range(0, 5 * 1939, 1939)]
    vr['order_info'] = sum(order_info(w) for w in wins) / len(wins)
    vr['lines'] = lines_mi([l for f in Ls for l in Ls[f]])
    nb['Voynich (paragraph text)'] = vr
    print('voynich', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in vr.items() if k != 'lines'}, vr['lines'])
    res['naibbe'] = nb
    json.dump(res, open(RP, 'w'), indent=1)

# ---------------------------------------------------------------- P : position profiles
if 'P' in PARTS:
    def profile(words, unit):
        pos = defaultdict(Counter)
        for w in words:
            u = unit(w)
            if len(u) < 2:
                continue
            for i, c in enumerate(u):
                pos[c]['b' if i == 0 else 'e' if i == len(u) - 1 else 'm'] += 1
        tot = sum(sum(v.values()) for v in pos.values())
        # "positional rigidity": share of letter tokens whose letter is >=80% in one position
        rigid = sum(sum(v.values()) for v in pos.values() if max(v.values()) / sum(v.values()) >= 0.8) / tot
        # mutual information between letter identity and position
        pc = Counter(); [pc.update(v) for v in pos.values()]
        mi = sum(n / tot * math.log2(n * tot / (sum(pos[c].values()) * pc[p])) for c, v in pos.items() for p, n in v.items())
        return {'rigid_share': rigid, 'mi_bits': mi, 'n_letters': len(pos),
                'table': {c: {k: v[k] / sum(v.values()) for k in 'bme'} for c, v in sorted(pos.items(), key=lambda kv: -sum(kv[1].values()))[:30]}}
    T = []
    for raw in lines_raw:
        m = LOC.match(raw)
        if m and m.group(4) == 'P':
            T += [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
    ar = re.findall(r'[ء-ي]+', open(os.path.join(DATA, 'Arabic.txt'), encoding='utf-8').read())
    la = re.findall(r'[a-z]+', open(os.path.join(DATA, 'Latin.txt'), encoding='utf-8').read().lower())
    res['positions'] = {'Voynich': profile(T, glyphs), 'Arabic': profile(ar[:40000], list), 'Latin': profile(la[:40000], list)}
    print({k: (round(v['rigid_share'], 3), round(v['mi_bits'], 3), v['n_letters']) for k, v in res['positions'].items()})
    json.dump(res, open(RP, 'w'), indent=1)

# ---------------------------------------------------------------- K : al-Kindi frequency analysis
if 'K' in PARTS:
    T = []; first_line = None
    for raw in lines_raw:
        m = LOC.match(raw)
        if m and m.group(4) == 'P':
            toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
            T += toks
            if first_line is None and m.group(1) == 'f1r' and toks:
                first_line = toks
    gv = Counter(g for w in T for g in glyphs(w))
    ar_txt = open(os.path.join(DATA, 'Arabic.txt'), encoding='utf-8').read()
    ga = Counter(c for c in ar_txt if 'ء' <= c <= 'ي')
    rv = [g for g, _ in gv.most_common()]; ra = [c for c, _ in ga.most_common()]
    mp = {g: ra[i] if i < len(ra) else '?' for i, g in enumerate(rv)}
    dec = [''.join(mp[g] for g in glyphs(w)) for w in first_line]
    vocab = Counter(re.findall(r'[ء-ي]+', ar_txt))
    allw = [''.join(mp[g] for g in glyphs(w)) for w in T]
    hit = sum(1 for w in allw if len(w) >= 3 and vocab[w]) / max(1, sum(1 for w in allw if len(w) >= 3))
    # control: Arabic text encrypted with a random simple substitution, then decoded by the same rank method
    words_ar = re.findall(r'[ء-ي]+', ar_txt)
    half = len(words_ar) // 2
    letters = sorted(ga)
    perm = letters[:]; R.shuffle(perm); key = dict(zip(letters, perm))
    enc = [''.join(key.get(c, c) for c in w) for w in words_ar[half:half + 20000]]
    ge = Counter(c for w in enc for c in w)
    ga_train = Counter(c for w in words_ar[:half] for c in w)
    re_ = [c for c, _ in ge.most_common()]; rt = [c for c, _ in ga_train.most_common()]
    mpc = {c: rt[i] for i, c in enumerate(re_)}
    decc = [''.join(mpc[c] for c in w) for w in enc]
    letter_ok = sum(1 for c in letters if c in key and mpc.get(key[c]) == c) / len(letters)
    hit_c = sum(1 for w in decc if len(w) >= 3 and vocab[w]) / max(1, sum(1 for w in decc if len(w) >= 3))
    res['alkindi'] = {'voynich_rank': [(g, gv[g] / sum(gv.values())) for g in rv[:20]], 'arabic_rank': [(c, ga[c] / sum(ga.values())) for c in ra[:20]],
                      'first_line_eva': first_line, 'first_line_decoded': dec, 'voynich_hit_3plus': hit,
                      'control_letters_right': letter_ok, 'control_hit_3plus': hit_c,
                      'n_glyph_types': len(gv), 'n_arabic_letters': len(ga)}
    print('alkindi', {k: v for k, v in res['alkindi'].items() if k not in ('voynich_rank', 'arabic_rank')})
    json.dump(res, open(RP, 'w'), indent=1)
