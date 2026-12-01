"""
Self-citation test (after Timm & Schinner): can a MEANINGLESS method - copying
earlier words from the same page and changing them slightly - produce a text that
looks like the Voynich manuscript on every measure we used?
Usage: python3 self_citation.py <data_dir> <bible_xml_dir> <out_dir>

Generator (simplified from the published description):
  each new word = a word already written on the same page, then 0-3 changes:
    * swap a glyph for a similar-looking one (o/a/y, ch/sh, k/t/p/f, d/s/l/r, e/ee, iin/in/ir...)
    * add or drop a prefix (qo, o, ch, y...) or a suffix (dy, y, n, l, r, aiin...)
    * glue the start of one word to the end of another
Only two settings are tuned, and only so that word length and vocabulary size match
the Voynich; all test measures are left untouched by the tuning.
"""
import sys, os, json, random, math, re
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL

DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

# Voynich helpers (parser + metrics) from the first script
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)

UNITS = sorted(['iiin', 'iin', 'iir', 'ckh', 'cth', 'cph', 'cfh', 'ch', 'sh', 'ee', 'in', 'ir'] +
               list('abcdefghijklmnopqrstuvwxyz'), key=len, reverse=True)
GROUPS = [['o', 'a', 'y'], ['ch', 'sh'], ['k', 't', 'p', 'f'], ['d', 's', 'l', 'r'], ['e', 'ee'],
          ['iin', 'in', 'iiin', 'ir', 'iir'], ['ckh', 'cth', 'cph', 'cfh']]
G_OF = {u: g for g in GROUPS for u in g}
PREF = ['qo', 'o', 'ch', 'sh', 'y', 'd', 's', 'q']
SUFF = ['dy', 'y', 'n', 'l', 'r', 'm', 's', 'aiin', 'ain', 'iin', 'ey', 'edy']

def units(w):
    out, i = [], 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                out.append(u); i += len(u); break
    return out

def mutate(w, other, rs):
    r = rs.random()
    if r < 0.55:                                   # similar-glyph swap
        us = units(w); pos = [i for i, u in enumerate(us) if u in G_OF]
        if pos:
            i = rs.choice(pos); us[i] = rs.choice([x for x in G_OF[us[i]] if x != us[i]])
            return ''.join(us)
        return w
    if r < 0.75:                                   # prefix: drop / replace / add (never stack)
        p = next((p for p in PREF if w.startswith(p) and len(w) > len(p) + 1), None)
        if p:
            return w[len(p):] if rs.random() < 0.5 else rs.choice([x for x in PREF if x != p]) + w[len(p):]
        return rs.choice(PREF) + w
    if r < 0.93:                                   # suffix: drop / replace / add (never stack)
        s = next((s for s in SUFF if w.endswith(s) and len(w) > len(s) + 1), None)
        if s:
            return w[:-len(s)] if rs.random() < 0.5 else w[:-len(s)] + rs.choice([x for x in SUFF if x != s])
        return w + rs.choice(SUFF)
    i = rs.randint(1, max(1, len(w) - 1))          # glue start of one word to end of another
    j = max(0, len(other) - (len(w) - i))
    return w[:i] + other[j:]

LINE = 9   # words per line, as in the Voynich paragraphs
ALLOWED = None   # set of allowed letter-trigrams (Voynich spelling rules); None = no filter

def spelled_ok(w):
    if ALLOWED is None:
        return True
    m = '^^' + VA['merge_glyphs'](w) + '$'
    return all(m[i:i + 3] in ALLOWED for i in range(len(m) - 2))

def generate(page_sizes, seed_words, p_copy, p_more, seed=0):
    """Source word: one of the previous 1-3 words (20%), the line above near the same
    position (40%), anywhere on the page (30%), anywhere earlier in the book (10%)."""
    rs = random.Random(seed)
    text, prev_page = [], list(seed_words)
    for size in page_sizes:
        page = []
        for k in range(size):
            r = rs.random()
            if len(page) >= 3 and r < 0.2:
                w = page[-rs.randint(1, 3)]
            elif len(page) >= LINE and r < 0.6:
                c = k - LINE + rs.randint(-2, 2)
                w = page[min(max(c, 0), len(page) - 1)]
            elif len(page) >= 3 and r < 0.9:
                w = rs.choice(page)
            else:
                w = rs.choice(text) if text else rs.choice(prev_page)
            other = rs.choice(page) if page else rs.choice(prev_page)
            if rs.random() > p_copy:
                for _ in range(10):                       # retry until spelling rules are met
                    cand = mutate(w, other, rs)
                    while rs.random() < p_more:
                        cand = mutate(cand, other, rs)
                    if re.fullmatch('[a-z]{1,12}', cand) and spelled_ok(cand):
                        w = cand
                        break
            page.append(w)
        text += page
        prev_page = page[-40:]
    return text

def mi(s):
    pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())

def local_order(tokens, top=300, win=10, reps=5, seed=4):
    rs = random.Random(seed)
    voc = {w for w, _ in Counter(tokens).most_common(top)}
    seq = [w if w in voc else '<other>' for w in tokens]
    base = 0
    for _ in range(reps):
        t = []
        for i in range(0, len(seq), win):
            blk = seq[i:i + win]; rs.shuffle(blk); t += blk
        base += mi(t) / reps
    return mi(seq) - base

def measure(words):
    m = VA['metrics'](words)
    return dict(h2=m['h2'], mean_len=m['mean_len'], ttr=m['ttr'], repeat=m['repeat'],
                pos_entropy=m['pos_entropy'], neighbor_sim=m['neighbor_sim'],
                clustering=AL.clustering(words[:AL.NB]), local_order=local_order(words[:AL.NB]))

# ------------------------------------------------------------------ data
rows = VA['parse_voynich'](os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
page_tokens = defaultdict(list); order = []
for f, l, ill, toks in rows:
    if f not in page_tokens:
        order.append(f)
    page_tokens[f].extend(t for t in toks if VA['valid'](t))
sizes = [len(page_tokens[f]) for f in order if page_tokens[f]]
veva = [t for f in order for t in page_tokens[f]]
seed_words = page_tokens['f1r'][:8]
top22 = {g for g, _ in Counter(''.join(VA['merge_glyphs'](t) for t in veva)).most_common(22)}
def prep(eva_words):
    mw = [VA['merge_glyphs'](t) for t in eva_words]
    return [w for w in mw if all(c in top22 for c in w)]

V = prep(veva)
target = VA['metrics'](V)
print(f'Voynich: {len(V)} words, mean length {target["mean_len"]:.2f}, TTR {target["ttr"]:.3f}', flush=True)

# tune only word length + vocabulary size
def tuned(label):
    best = None
    for p_copy in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
        for p_more in (0.0, 0.15, 0.3):
            sc = prep(generate(sizes, seed_words, p_copy, p_more))[:len(V)]
            m = VA['metrics'](sc)
            err = abs(m['mean_len'] - target['mean_len']) / target['mean_len'] + abs(m['ttr'] - target['ttr']) / target['ttr']
            if best is None or err < best[0]:
                best = (err, p_copy, p_more, sc)
    print(f'{label}: p_copy={best[1]} p_more={best[2]} (fit error {best[0]:.3f})', flush=True)
    return best[3], dict(p_copy=best[1], p_more=best[2], fit_error=best[0])

SC, set1 = tuned('self-citation')
tri = set()
for w in V:
    m = '^^' + w + '$'
    tri.update(m[i:i + 3] for i in range(len(m) - 2))
ALLOWED = tri
SC2, set2 = tuned('self-citation + Voynich spelling rules')
p_copy, p_more = set1['p_copy'], set1['p_more']

AL.init()
GIB = AL.markov_gibberish(V, len(V), seed=31)
res = {'Voynich': measure(V), 'Self-citation (meaningless)': measure(SC),
       'Self-citation + spelling rules (meaningless)': measure(SC2),
       'Letter-chain gibberish (meaningless)': measure(GIB)}

# languages: same measures on 30k words of each (a representative spread)
langs = ['Latin', 'Italian', 'German', 'Czech', 'Hebrew', 'Arabic', 'Greek', 'Turkish', 'Hungarian', 'Finnish',
         'Syriac-NT', 'Nahuatl-NT', 'Farsi', 'Vietnamese', 'Korean']
lang_m = {}
for L in langs:
    w = [x for v in AL.load_bible(os.path.join(BIBLES, L + '.xml')) for x in v][:len(V)]
    lang_m[L] = measure(w)
res['_languages'] = lang_m

# codebreaking (simple substitution) on the same 5 languages for all three texts
for L in ['Latin', 'Italian', 'Arabic', 'Hebrew', 'Czech']:
    verses = AL.load_bible(os.path.join(BIBLES, L + '.xml'))
    train = [w for v in verses for w in v]
    letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
    LM, idx = AL.build_lm(train, letters); vocab = set(train); fo = [idx[c] for c in letters]
    for name, words in [('Voynich', V), ('Self-citation (meaningless)', SC),
                        ('Self-citation + spelling rules (meaningless)', SC2),
                        ('Letter-chain gibberish (meaningless)', GIB)]:
        sample = AL.interleave(words)[:AL.N]
        m, syms, enc, bpc = AL.solve(sample, LM, fo)
        dec = [''.join(letters[m[x] - 1] for x in e) for e in enc]
        res[name][f'crack_{L}'] = AL.word_rate(dec, vocab)

res['_settings'] = dict(plain=set1, spelling=set2)
res['_sample'] = ' '.join(SC[200:230]); res['_sample2'] = ' '.join(SC2[200:230])
json.dump(res, open(os.path.join(OUT, 'self_citation.json'), 'w'), ensure_ascii=False, indent=1)
for k in ['Voynich', 'Self-citation (meaningless)', 'Self-citation + spelling rules (meaningless)', 'Letter-chain gibberish (meaningless)']:
    print(k, {a: round(b, 3) for a, b in res[k].items()})
print('languages median:', {key: round(sorted(v[key] for v in lang_m.values())[len(lang_m) // 2], 3)
                            for key in next(iter(lang_m.values()))})
print('sample:', res['_sample']); print('sample2:', res['_sample2'])
