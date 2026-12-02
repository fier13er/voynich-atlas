def build(plain_src, deal_seed=None):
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
    plain = plain_src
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
    if deal_seed is not None:            # another clerk, another table: the same shapes dealt in another order
        rd = random.Random(deal_seed); pool = pool[:]; rd.shuffle(pool)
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
    def make(state_rules=True, line_rules=True, seed=1, toks=None):
        rr = random.Random(seed)
        tp = toks_p if toks is None else toks
        out, k = [], 0
        while k < len(tp):
            nl = rr.choice(par_lens); par = []; prev = None
            for li in range(nl):
                n = rr.choice(line_lens); line = []
                if line_rules:
                    prev = None
                for j in range(n):
                    if k >= len(tp):
                        break
                    cand = H.get(tp[k]) or ['o']; k += 1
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
                    if not sum(wts):                 # no candidate fits here: take any of them by its frequency
                        wts = [vf[w] or 1 for w in cand]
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
    return make, H, owner, toks_p
