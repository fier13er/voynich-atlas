"""
Voynich Manuscript - statistical fingerprint vs. real languages
Usage: python3 voynich_analysis.py <data_dir> <out_dir>

Data:
  - Interlinear_ivtff_1.5.txt : Landini-Stolfi interlinear EVA file (v4j edition);
    we use the Takahashi transcription (;H), paragraph text only.
  - <Language>.txt : comparison corpora (Bible in Latin/Italian/Spanish/French/
    German/English; Kalila wa Dimna (Ibn al-Muqaffa, OpenITI) for Arabic).
Every corpus is cut to the same number of word tokens as the Voynich text so the
numbers are comparable.
"""
import sys, os, re, math, json, random
from collections import Counter, defaultdict

DATA, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
random.seed(42)

# ---------------------------------------------------------------- Voynich parse
LOCUS = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);(\w)>\s*(.*)$')
HEAD = re.compile(r'^<(f\w+)>\s+<!(.*)>')

def clean_voynich(text):
    text = text.replace('<->', '.')                  # plant-intrusion gap = break
    text = re.sub(r'<[^>]*>', '', text)               # inline comments
    text = re.sub(r'\{[^}]*\}', '', text)
    text = re.sub(r'\[([^|\]]*)\|[^\]]*\]', r'\1', text)  # [a|b] -> a
    text = re.sub(r'[@&]\d+;', '?', text)             # rare glyph codes
    text = text.replace('!', '').replace('%', '')
    text = re.sub(r'[=\-]', '.', text)
    toks = [t for t in re.split(r'[.,\s]+', text) if t]
    return toks

def parse_voynich(path, who='H'):
    meta, rows = {}, []          # rows: (folio, currier_lang, illustration, [tokens])
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        m = HEAD.match(line)
        if m:
            meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2)))
            continue
        m = LOCUS.match(line)
        if not m or m.group(6) != who or m.group(4) != 'P':
            continue
        folio = m.group(1)
        md = meta.get(folio, {})
        toks = clean_voynich(m.group(7))
        rows.append((folio, md.get('L', '?'), md.get('I', '?'), toks))
    return rows

def valid(tok):
    return re.fullmatch(r'[a-z]+', tok) is not None

# ---------------------------------------------------------------- languages
def load_language(path, n):
    txt = open(path, encoding='utf-8').read().lower()
    toks = []
    for w in re.split(r'\s+', txt):
        w = ''.join(c for c in w if c.isalpha())
        if w:
            toks.append(w)
        if len(toks) >= n:
            break
    return toks

# ---------------------------------------------------------------- metrics
def H(counter):
    tot = sum(counter.values())
    return -sum(c / tot * math.log2(c / tot) for c in counter.values())

def lev1(a, b):
    """True if Levenshtein distance between a and b is exactly 1."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 1 or a == b:
        return False
    if la == lb:
        return sum(x != y for x, y in zip(a, b)) == 1
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]

def metrics(tokens):
    stream = ' '.join(tokens)
    uni = Counter(stream)
    bi = Counter(stream[i:i + 2] for i in range(len(stream) - 1))
    h1 = H(uni)
    h2 = H(bi) - H(Counter(stream[:-1]))           # H(X_i | X_{i-1})
    wc = Counter(tokens)
    n = len(tokens)
    lens = [len(t) for t in tokens]
    mean_len = sum(lens) / n
    sd_len = math.sqrt(sum((l - mean_len) ** 2 for l in lens) / n)
    len_dist = [sum(1 for l in lens if l == k) / n for k in range(1, 16)]
    # Zipf slope on ranks 1..1000
    freqs = sorted(wc.values(), reverse=True)[:1000]
    xs = [math.log10(r + 1) for r in range(len(freqs))]
    ys = [math.log10(f) for f in freqs]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    # immediate repetition ("qokedy qokedy")
    rep = sum(1 for a, b in zip(tokens, tokens[1:]) if a == b) / (n - 1)
    # positional rigidity: entropy of each letter's position (initial/medial/final/alone)
    pos = defaultdict(Counter)
    for t in tokens:
        if len(t) == 1:
            pos[t]['alone'] += 1
            continue
        for i, c in enumerate(t):
            pos[c]['ini' if i == 0 else 'fin' if i == len(t) - 1 else 'med'] += 1
    tot = sum(sum(v.values()) for v in pos.values())
    pos_ent = sum(sum(v.values()) / tot * H(v) for v in pos.values()) / 2.0  # /log2(4)
    # similarity of frequent words: share of the 300 most frequent types of length >= 4
    # that have another such type at edit distance 1 (length filter avoids short-word bias)
    top = [w for w, _ in wc.most_common() if len(w) >= 4][:300]
    sim = sum(1 for w in top if any(lev1(w, o) for o in top)) / len(top)
    return dict(tokens=n, types=len(wc), ttr=len(wc) / n,
                hapax=sum(1 for c in wc.values() if c == 1) / len(wc),
                alphabet=len(uni) - 1, h1=h1, h2=h2, mean_len=mean_len, sd_len=sd_len,
                len_dist=len_dist, zipf=slope, repeat=rep, pos_entropy=pos_ent,
                neighbor_sim=sim, top20=wc.most_common(20))

GLYPHS = [('cth', 'T'), ('ckh', 'K'), ('cph', 'P'), ('cfh', 'F'),
          ('ch', 'C'), ('sh', 'S'), ('iii', 'M'), ('ii', 'N')]
def merge_glyphs(tok):
    for a, b in GLYPHS:
        tok = tok.replace(a, b)
    return tok

# ---------------------------------------------------------------- run
rows = parse_voynich(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'))
vtok = [t for r in rows for t in r[3]]
v_all = len(vtok)
vtok = [t for t in vtok if valid(t)]
N = len(vtok)
print(f'Voynich (Takahashi, paragraph text): {v_all} tokens, {N} clean')

results = {'Voynich (EVA)': metrics(vtok)}
results['Voynich (merged glyphs)'] = metrics([merge_glyphs(t) for t in vtok])
langs = ['Latin', 'Italian', 'Spanish', 'French', 'German', 'English', 'Arabic']
for L in langs:
    results[L] = metrics(load_language(os.path.join(DATA, L + '.txt'), N))

# baselines: same Voynich letters, meaning destroyed
letters = list(''.join(vtok)); random.shuffle(letters)
shuf, i = [], 0
for t in vtok:
    shuf.append(''.join(letters[i:i + len(t)])); i += len(t)
results['Shuffled letters (control)'] = metrics(shuf)

# Currier A vs B
for lang in 'AB':
    sub = [t for r in rows if r[1] == lang for t in r[3] if valid(t)]
    results[f'Voynich Currier {lang}'] = metrics(sub)

# sections by illustration type
SECT = {'H': 'Herbal', 'A': 'Astronomical', 'B': 'Biological', 'C': 'Cosmological',
        'P': 'Pharmaceutical', 'S': 'Stars (recipes)', 'Z': 'Zodiac', 'T': 'Text only'}
sect_tokens = defaultdict(list)
for f, l, ill, toks in rows:
    sect_tokens[SECT.get(ill, ill)].extend(t for t in toks if valid(t))
sect_top = {s: Counter(t).most_common(8) for s, t in sect_tokens.items() if len(t) > 500}

json.dump({'N': N, 'results': results, 'sections': sect_top},
          open(os.path.join(OUT, 'results.json'), 'w'), ensure_ascii=False, indent=1)

hdr = f"{'corpus':28s} {'h1':>5s} {'h2':>5s} {'len':>5s} {'sd':>5s} {'TTR':>5s} {'zipf':>6s} {'rep%':>5s} {'posH':>5s} {'sim%':>5s}"
print(hdr)
for k, m in results.items():
    print(f"{k:28s} {m['h1']:5.2f} {m['h2']:5.2f} {m['mean_len']:5.2f} {m['sd_len']:5.2f} "
          f"{m['ttr']:5.3f} {m['zipf']:6.2f} {100*m['repeat']:5.2f} {m['pos_entropy']:5.2f} {100*m['neighbor_sim']:5.1f}")
print('\nTop Voynich words:', results['Voynich (EVA)']['top20'])
for s, t in sect_top.items():
    print(s, t)
