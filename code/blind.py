"""Blind test of the book's tools on twenty synthetic manuscripts whose writing system is known.
Six systems: simple substitution of a language; a Naibbe-like table cipher (one or two letters per cipher word, no state);
the hand cipher of chapter 15 (with its joining table and line conventions); real abbreviated Latin from medieval
manuscripts (CREMMA, graphemic transcription: every abbreviation sign kept); a syllabary (one sign per syllable);
gibberish (words drawn one by one from a letter model, no sentences).
Reference texts and blind texts come from DIFFERENT sources (different books, languages and manuscripts), so the test asks
whether the tools recognise a system, not a text. The twenty blind texts get random code names and are shuffled before
the tools see them; labels are opened only after every prediction is written.
Tools: the measures of the book (letter entropy and conditional entropy, word length, vocabulary growth, share of the top
ten words, information in word order, rigid positions, link across word boundaries and across lines, line-start effect,
hapax share, frequency curve slope). Classifier: nearest centre of each system among the reference texts.
Also: the thirteen measures on real abbreviated Latin (CREMMA) next to Voynich and plain Latin.
Usage: python3 -I blind.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file> <cremma_lines.json>"""
import sys, os, re, json, math, random, glob, hashlib, unicodedata
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
CREM = sys.argv[6]
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
exec(open(os.path.join(HERE, 'cipher_build.py')).read(), G)
DATA, OUT, EXT, EXT4 = G['DATA'], G['OUT'], G['EXT'], G['EXT4']
glyphs = G['glyphs']; R = random.Random(2026)
NTOK = 12000
LINE_LENS = [len(t) for _, l in G['paras'] for t in l]; PAR_LENS = [len(l) for _, l in G['paras']]
def lay_out(tokens, rr):
    """Cut a token stream into paragraphs of lines with the manuscript's line and paragraph lengths."""
    out, k = [], 0
    while k < len(tokens):
        par = []
        for _ in range(rr.choice(PAR_LENS)):
            n = rr.choice(LINE_LENS)
            if k >= len(tokens):
                break
            par.append(tokens[k:k + n]); k += n
        if par:
            out.append(par)
    return out
SYM = {}
def sym(u):
    """Each unit (letter, grapheme with its marks, or syllable) becomes one sign from a block no EVA group uses."""
    if u not in SYM:
        SYM[u] = chr(0x4E00 + len(SYM))
    return SYM[u]
STRIP = re.compile('[̀-ͯ]')
def plain_words(text):
    t = STRIP.sub('', unicodedata.normalize('NFD', text.lower()))
    return re.findall(r'[a-z]+', t)
def source(name):
    if name.startswith('data:'):
        return plain_words(open(os.path.join(DATA, name[5:] + '.txt'), encoding='utf-8', errors='ignore').read())
    if name == 'isidore17':
        return plain_words(open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read())
    if name == 'isidore16':
        return plain_words(open(glob.glob(os.path.join(EXT, 'latlib/isidore/16*'))[0], encoding='utf-8', errors='ignore').read())
    if name == 'apicius':
        return sum((plain_words(open(os.path.join(EXT, 'latlib/apicius', f'apicius{i}.txt'), encoding='utf-8', errors='ignore').read()) for i in range(1, 6)), [])
    if name.startswith('wiki:'):
        return plain_words(open(os.path.join(EXT, 'yale/Corpora/Wikipedia_texts/full', name[5:]), encoding='utf-8', errors='ignore').read())
    if name.startswith('eb:'):
        fs = sorted(glob.glob(os.path.join(EXT4, 'ebible/corpus', name[3:] + '-*.txt')))
        lines = [l for l in open(fs[0], encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
        return plain_words(''.join(lines[:30000]))
    raise ValueError(name)
def substitution(words, rr):
    letters = sorted({c for w in words for c in w}); perm = letters[:]; rr.shuffle(perm)
    mp = dict(zip(letters, perm))
    return [''.join(sym('S' + mp[c]) for c in w) for w in words[:NTOK]]
def syllables(w):
    return re.findall(r'[^aeiouy]*[aeiouy]+(?:[^aeiouy]+$)?', w) or [w]
def syllabary(words, rr):
    return [''.join(sym('Y' + s) for s in syllables(w)) for w in words[:NTOK]]
def gibberish(words, rr):
    """Words drawn independently from the letter model (trigram) and word lengths of the source: no grammar, no meaning."""
    c3 = defaultdict(Counter)
    for w in words:
        s = '^^' + w + '$'
        for i in range(2, len(s)):
            c3[s[i - 2:i]][s[i]] += 1
    out = []
    while len(out) < NTOK:
        h, w = '^^', ''
        while len(w) < 20:
            ks, vs = zip(*c3[h].items()); ch = rr.choices(ks, weights=vs)[0]
            if ch == '$':
                break
            w += ch; h = h[1:] + ch
        if w:
            out.append(''.join(sym('G' + c) for c in w))
    return out
def cipher_text(words, rr, state):
    plain = ''.join(words).replace('j', 'i').replace('v', 'u')[:NTOK * 2]
    make, H, owner, toks = G['build'](plain)
    pls = make(state, state, seed=rr.randrange(10 ** 6))
    return pls
CRL = json.load(open(CREM))
def graphemes(s):
    out = []
    for ch in unicodedata.normalize('NFC', s):
        if unicodedata.combining(ch) and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out
def cremma(mss, rr):
    """Real lines of abbreviated Latin, in manuscript order; every letter with its abbreviation marks is one sign."""
    pls, par = [], []
    for ms in mss:
        for line in CRL[ms]:
            toks = []
            for w in line.split():
                g = [x for x in graphemes(w) if x.strip() and not unicodedata.combining(x[0]) and not unicodedata.category(x[0]).startswith('P') and x[0] not in '¶⁋.,:;·¬‸=/']
                if g:
                    toks.append(''.join(sym('L' + x.lower()) for x in g))
            if toks:
                par.append(toks)
            if len(par) >= rr.choice(PAR_LENS):
                pls.append(par); par = []
    if par:
        pls.append(par)
    # keep about NTOK tokens
    out, n = [], 0
    for p in pls:
        out.append(p); n += sum(len(t) for t in p)
        if n >= NTOK:
            break
    return out
MS = sorted(CRL, key=lambda m: -len(CRL[m]))
crem_ref = [MS[0:3], MS[6:9], MS[12:16]]
crem_blind = [MS[3:6], MS[9:12], MS[16:21]]
REF = {'substitution': ['data:Latin', 'data:English', 'data:German'],
       'naibbe': ['data:Latin', 'data:German', 'eb:deu'],
       'hand cipher': ['data:Latin', 'data:English', 'data:German'],
       'abbreviated Latin': crem_ref,
       'syllabary': ['data:Latin', 'data:English', 'data:German'],
       'gibberish': ['data:Latin', 'data:English', 'data:German']}
BLIND = {'substitution': ['isidore17', 'data:Italian', 'wiki:Occitan', 'data:Spanish'],
         'naibbe': ['apicius', 'data:Italian', 'wiki:Catalan'],
         'hand cipher': ['isidore16', 'data:French', 'wiki:Occitan'],
         'abbreviated Latin': crem_blind,
         'syllabary': ['apicius', 'data:Italian', 'data:Spanish', 'eb:por'],
         'gibberish': ['isidore17', 'data:French', 'wiki:Catalan']}
def make_text(system, src_, rr):
    if system == 'abbreviated Latin':
        return cremma(src_, rr)
    ws = source(src_)
    off = rr.randrange(0, max(1, len(ws) - 3 * NTOK))
    ws = ws[off:]
    if system == 'naibbe':
        return cipher_text(ws, rr, False)
    if system == 'hand cipher':
        return cipher_text(ws, rr, True)
    toks = {'substitution': substitution, 'syllabary': syllabary, 'gibberish': gibberish}[system](ws, rr)
    return lay_out(toks, rr)
def hapax(toks, win=10000):
    t = toks[:win]; c = Counter(t)
    return sum(1 for v in c.values() if v == 1) / len(c)
def zipf(toks, hi=1000):
    c = sorted(Counter(toks).values(), reverse=True)[:hi]
    xs = [math.log(r) for r in range(1, len(c) + 1)]; ys = [math.log(v) for v in c]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
FEAT = ['h1', 'h2', 'wl', 'ttr10k', 'top10', 'order_info', 'rigid_share', 'within', 'across', 'start_kl', 'hapax', 'zipf']
def measures(pls):
    m = G['all_metrics'](pls)
    toks = [w for p in pls for t in p for w in t]
    m['hapax'] = hapax(toks); m['zipf'] = zipf(toks); m['tokens'] = len(toks)
    return {k: (float(v) if isinstance(v, (int, float)) and not (isinstance(v, float) and math.isnan(v)) else 0.0) for k, v in m.items()}
res = {'features': FEAT, 'reference': [], 'blind': []}
t0 = __import__('time').time()
for system, srcs in REF.items():
    for s_ in srcs:
        m = measures(make_text(system, s_, R))
        res['reference'].append({'system': system, 'source': s_ if isinstance(s_, str) else '+'.join(s_), 'm': m})
        print('ref', system, s_, round(__import__('time').time() - t0), flush=True)
# blind: code names, shuffled; truth kept apart until the end
items = [(system, s_) for system, srcs in BLIND.items() for s_ in srcs]
R.shuffle(items)
truth = {}
blind = []
for k, (system, s_) in enumerate(items):
    code = hashlib.sha256(f'{k}-{R.random()}'.encode()).hexdigest()[:8]
    truth[code] = (system, s_ if isinstance(s_, str) else '+'.join(s_))
    blind.append((code, measures(make_text(system, s_, R))))
    print('blind', k, code, round(__import__('time').time() - t0), flush=True)
# classifier: z-scores from the reference texts, nearest system centre
import statistics as st
mu = {f: st.mean(r['m'][f] for r in res['reference']) for f in FEAT}
sd = {f: (st.pstdev(r['m'][f] for r in res['reference']) or 1.0) for f in FEAT}
z = lambda m: [(m[f] - mu[f]) / sd[f] for f in FEAT]
cent = {}
for system in REF:
    vs = [z(r['m']) for r in res['reference'] if r['system'] == system]
    cent[system] = [sum(v[i] for v in vs) / len(vs) for i in range(len(FEAT))]
def classify(m):
    v = z(m)
    d = {s: math.sqrt(sum((a - b) ** 2 for a, b in zip(v, c))) for s, c in cent.items()}
    best = min(d, key=d.get)
    return best, d
preds = {code: classify(m) for code, m in blind}       # every prediction is fixed here, before the labels are opened
ok = 0; conf = defaultdict(Counter)
for code, m in blind:
    p, d = preds[code]; t = truth[code][0]
    ok += p == t; conf[t][p] += 1
    res['blind'].append({'code': code, 'predicted': p, 'true': t, 'source': truth[code][1], 'm': m, 'dist': d})
res['correct'] = ok; res['n_blind'] = len(blind); res['confusion'] = {k: dict(v) for k, v in conf.items()}
res['chance'] = 1 / len(REF)
# leave-one-out among the references (a check on the tool itself)
loo = 0
for i, r in enumerate(res['reference']):
    others = [x for j, x in enumerate(res['reference']) if j != i]
    cc = {}
    for system in REF:
        vs = [z(x['m']) for x in others if x['system'] == system]
        cc[system] = [sum(v[k] for v in vs) / len(vs) for k in range(len(FEAT))]
    v = z(r['m'])
    loo += min(cc, key=lambda s: sum((a - b) ** 2 for a, b in zip(v, cc[s]))) == r['system']
res['reference_loo'] = loo / len(res['reference'])
# Voynich through the same tool
voy = G['paras']
vm = measures([l for _, l in voy])
vp, vd = classify(vm)
res['voynich'] = {'m': vm, 'predicted': vp, 'dist': vd}
# how far is Voynich from the nearest system, compared with how far blind texts are from their own system?
own = [b['dist'][b['true']] for b in res['blind']]
vd2 = {k: v for k, v in vd.items() if k != 'hand cipher'}
res['voynich_without_hand_cipher'] = {'nearest': min(vd2, key=vd2.get), 'dist': min(vd2.values()),
                                      'blind_own_closer': sum(1 for x in own if x < min(vd2.values())), 'n': len(own)}
res['voynich_distance_vs_blind'] = {'voynich_nearest': min(vd.values()), 'blind_own_median': sorted(own)[len(own) // 2], 'blind_own_max': max(own)}
# the thirteen measures on real abbreviated Latin, beside Voynich and plain Latin
res['abbreviated_latin_measures'] = {'CREMMA (all manuscripts)': measures(cremma(MS, random.Random(1))),
                                    'plain Latin (Isidore XVII)': measures(lay_out(substitution(source('isidore17'), random.Random(2)), random.Random(3))),
                                    'Voynich': vm}
crem_all = [x for ms in MS for line in CRL[ms] for x in graphemes(line) if x.strip()]
cc = Counter(crem_all)
res['cremma_signs'] = {'graphemes': len(cc), 'tokens_lines': sum(len(CRL[m]) for m in MS),
                       'abbreviation_share': sum(v for g, v in cc.items() if any(unicodedata.combining(c) for c in g) or ord(g[0]) > 0x24F) / sum(cc.values())}
json.dump(res, open(os.path.join(OUT, 'blind.json'), 'w'), ensure_ascii=False, indent=1)
print('correct', ok, 'of', len(blind), 'loo', res['reference_loo'], 'voynich ->', vp, {k: round(v, 2) for k, v in vd.items()})
print(json.dumps(res['confusion']))
