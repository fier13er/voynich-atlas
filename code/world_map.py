"""Where does the Voynich text sit among the world's writing?  One fingerprint for every text we could obtain:
 - every language in the eBible corpus (one translation per language),
 - ancient and medieval texts (eBible, PROIEL treebank, Heimskringla/Edda, Middle High German, CBETA Chinese, CREMMA Latin MSS),
 - undeciphered scripts (Linear A, Etruscan): fingerprint only,
 - generated writing systems (syllabary, abjad, verbose cipher (Naibbe), constructed language, improvised gibberish,
   Cardan grille (Rugg), self-citation (Timm & Schinner), Markov gibberish),
 - Voynich A and B.
Features: h1, h2 (bits), mean word length (units), type-token ratio on 10,000 tokens, share of the 10 commonest words,
link between the last unit of a word and the first of the next (MI, bits).
Usage: python3 -I world_map.py <data_dir> <out_dir> <ext_dir> <ext4_dir>"""
import sys, os, re, json, math, random, glob, unicodedata, csv
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT, EXT, EXT4 = sys.argv[1:5]
R = random.Random(5)
NMAX = 40000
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
STRIP = re.compile('[̀-֑ͯ-ׇً-ٰٟؐ-ؚۖ-ۭ҃-҉]')
def words_of(text, nospace=False):
    text = unicodedata.normalize('NFC', text.lower())
    if nospace:
        return [c for c in text if unicodedata.category(c).startswith('L')]
    ws, cur = [], []
    for ch in text:                       # a word is a run of letters AND combining marks (vowel signs, points)
        if unicodedata.category(ch)[0] in 'LM':
            cur.append(ch)
        elif cur:
            ws.append(''.join(cur)); cur = []
    if cur:
        ws.append(''.join(cur))
    ws = [STRIP.sub('', w) for w in ws]
    return [w for w in ws if w and unicodedata.category(w[0])[0] == 'L']

def fp(tokens, unit=list):
    tokens = tokens[:NMAX]
    U = [unit(w) for w in tokens]
    g = []
    for u in U:
        g += list(u) + [' ']
    c1 = Counter(g); n1 = len(g)
    h1 = -sum(v / n1 * math.log2(v / n1) for v in c1.values())
    c2 = Counter(zip(g, g[1:])); n2 = len(g) - 1
    h2 = -sum(v / n2 * math.log2(v / n2) for v in c2.values()) - h1
    pairs = [(a[-1], b[0]) for a, b in zip(U, U[1:]) if a and b]
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); c = Counter(pairs)
    mi = sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items())
    ys = [y for _, y in pairs]; R.shuffle(ys); p2 = list(zip([x for x, _ in pairs], ys)); c = Counter(p2)
    mi0 = sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items())
    t10 = tokens[:10000]
    return {'h1': h1, 'h2': h2, 'wl': sum(map(len, U)) / len(U), 'ttr': len(set(t10)) / len(t10), 'n': len(tokens),
            'top10': sum(v for _, v in Counter(tokens).most_common(10)) / len(tokens), 'link': mi - mi0, 'units': len(c1) - 1}

rows = []
def add(name, group, family, tokens, unit=list, era='modern', note=''):
    if len(tokens) < 800:
        return
    r = fp(tokens, unit); r.update({'name': name, 'group': group, 'family': family, 'era': era, 'note': note})
    rows.append(r)

# ---------------------------------------------------------------- eBible: one translation per language
EB = os.path.join(EXT4, 'ebible')
# scripts that do not separate words with spaces: Han, kana, Thai, Lao, Khmer, Myanmar, Tibetan, Balinese/Javanese
NOSPACE_BLOCKS = [(0x4E00, 0x9FFF), (0x3400, 0x4DBF), (0x3040, 0x30FF), (0x0E00, 0x0E7F), (0x0E80, 0x0EFF),
                  (0x1780, 0x17FF), (0x1000, 0x109F), (0x0F00, 0x0FFF), (0x1B00, 0x1B7F), (0xA980, 0xA9DF)]
meta = {}
for row in csv.DictReader(open(os.path.join(EB, 'metadata/lang_details.tsv'), encoding='utf-8'), delimiter='\t'):
    meta.setdefault(row['code'], row)
seen = set()
for fpth in sorted(glob.glob(os.path.join(EB, 'corpus/*.txt'))):
    fn = os.path.basename(fpth); code = fn.split('-')[0]
    if code in seen:
        continue
    lines = [l for l in open(fpth, encoding='utf-8', errors='ignore') if l.strip() and l.strip() != '<range>']
    if len(lines) < 2000:
        continue
    txt = ''.join(lines[:6000])
    ws = words_of(txt)
    letters = [c for c in txt if c.isalpha()]
    ns_share = sum(1 for c in letters if any(lo <= ord(c) <= hi for lo, hi in NOSPACE_BLOCKS)) / max(1, len(letters))
    nospace = ws and (sum(map(len, ws)) / len(ws) > 12 or ns_share > 0.5)
    if nospace:
        ws = words_of(txt, True)
    m = meta.get(code, {})
    era = 'ancient' if code in ('grc', 'hbo', 'lat', 'cop', 'san') else 'modern'
    add(m.get('lang', code), 'living' if era == 'modern' else 'ancient', m.get('family', '?'), ws, era=era,
        note=('characters as units' if nospace else '') + ('' if era == 'modern' else ' (eBible)'))
    seen.add(code)
print('eBible languages', len(rows), flush=True)

# ---------------------------------------------------------------- ancient and medieval texts outside eBible
PR = os.path.join(EXT4, 'proiel-treebank')
for f, name, fam in [('gothic-nt.xml', 'Gothic', 'Indo-European'), ('marianus.xml', 'Old Church Slavonic', 'Indo-European'),
                     ('armenian-nt.xml', 'Classical Armenian', 'Indo-European'), ('hdt.xml', 'Ancient Greek (Herodotus)', 'Indo-European')]:
    p = os.path.join(PR, f)
    if os.path.exists(p):
        forms = re.findall(r'form="([^"]+)"', open(p, encoding='utf-8').read())
        add(name, 'ancient', fam, words_of(' '.join(forms)), era='ancient', note='PROIEL')
norse = ' '.join(open(x, encoding='utf-8', errors='ignore').read() for x in glob.glob(os.path.join(EXT4, 'old_norse_texts_heimskringla/**/complete.txt'), recursive=True))
add('Old Norse (Edda)', 'ancient', 'Indo-European', words_of(norse), era='medieval')
mhg = ' '.join(re.findall(r'<tok_dipl[^>]*utf="([^"]*)"', ' '.join(open(x, encoding='utf-8').read() for x in glob.glob(os.path.join(EXT4, 'middle_high_german_texts/*.xml')))))
add('Middle High German (Nibelungenlied)', 'ancient', 'Indo-European', words_of(mhg), era='medieval')
cb = ''
for x in sorted(glob.glob(os.path.join(EXT4, 'cbeta/cltk_json/*.json'))):
    d = json.load(open(x, encoding='utf-8')); cb += ''.join(d['text'].values())
add('Classical Arabic (Kalila wa Dimna)', 'ancient', 'Afro-Asiatic', words_of(open(os.path.join(DATA, 'Arabic.txt'), encoding='utf-8').read()), era='medieval')
add('Classical Chinese (CBETA)', 'ancient', 'Sino-Tibetan', words_of(cb, True), era='medieval', note='characters as units')
# Latin manuscripts with their abbreviations (graphematic transcription)
import xml.etree.ElementTree as ET
NS = '{http://www.loc.gov/standards/alto/ns-v4#}'
lat_ms = []
for d in sorted(glob.glob(os.path.join(EXT, 'cremma/data/*'))):
    xs = sorted(glob.glob(os.path.join(d, '*.chocomufin.xml'))) or sorted(glob.glob(os.path.join(d, '*.xml')))
    for x in xs:
        for st in ET.parse(x).getroot().iter(NS + 'String'):
            lat_ms += [w for w in unicodedata.normalize('NFC', st.get('CONTENT', '').lower()).split() if re.search(r'[^\W\d_]', w)]
lat_ms = [re.sub(r'[\W\d_]', '', w) or w for w in lat_ms]
add('Latin manuscripts, abbreviated (CREMMA)', 'ancient', 'Indo-European', [w for w in lat_ms if w], era='medieval', note='real scribal abbreviations')
print('ancient and medieval added', flush=True)

# ---------------------------------------------------------------- undeciphered scripts
s = open(os.path.join(EXT4, 'lineara.xyz/LinearAInscriptions.js'), encoding='utf-8').read()
la_words = []
for blk in re.findall(r'"words":\s*\[(.*?)\]', s, flags=re.S):
    for w in re.findall(r'"([^"]*)"', blk):
        w2 = ''.join(c for c in w if 0x10600 <= ord(c) <= 0x1077F)
        if len(w2) >= 1:
            la_words.append(w2)
add('Linear A (undeciphered)', 'undeciphered', 'unknown', la_words, era='ancient', note='signs as units; small corpus')
et = []
for row in csv.DictReader(open(os.path.join(EXT4, 'Larth-Etruscan-NLP/Data/Etruscan.csv'), encoding='utf-8')):
    et += words_of(row.get('Etruscan', ''))
add('Etruscan (read, not understood)', 'undeciphered', 'unknown', et, era='ancient', note='small corpus')

# ---------------------------------------------------------------- generated writing systems
base = words_of(open(os.path.join(DATA, 'Latin.txt'), encoding='utf-8').read())[:NMAX]
V = 'aeiouy'
def syllables_cv(w):
    """Latin word -> CV signs, codas dropped (as Linear B did with Greek)."""
    out = re.findall(r'[^aeiouy]*[aeiouy]+', w)
    return out or [w]
add('Generated: syllabary (Latin in CV signs)', 'generated', 'generated', ['|'.join(syllables_cv(w)) for w in base], unit=lambda w: w.split('|'))
add('Generated: abjad (Latin without vowels)', 'generated', 'generated', [re.sub('[aeiouy]', '', w) for w in base if re.sub('[aeiouy]', '', w)])
nb = open(os.path.join(EXT4, 'naibbe/encrypted/nathist_output_ciphertext.txt'), encoding='utf-8').read()
add('Generated: verbose cipher (Naibbe, Greshko 2025)', 'generated', 'generated', re.findall(r'[a-z]+', nb), unit=glyphs, note='published ciphertext')
# constructed language: prefix + root + suffix, Zipf-distributed roots, suffix agreement inside phrases
cons, vows = 'ptkbdgmnlrsfvz', 'aeiou'
syl = lambda: R.choice(cons) + R.choice(vows)
pref = [syl() for _ in range(12)] + [''] * 12
roots = list({syl() + syl() + R.choice(['', 'n', 'r', 'l']) for _ in range(900)})[:600]
suf = [R.choice(vows) + R.choice('nsmrt') for _ in range(10)] + [R.choice(vows) for _ in range(5)]
rw = [1 / (i + 1) for i in range(len(roots))]
cl = []
while len(cl) < NMAX:
    s_ = R.choice(suf)
    for _ in range(R.randint(2, 5)):
        cl.append(R.choice(pref) + R.choices(roots, rw)[0] + (s_ if R.random() < .7 else R.choice(suf)))
add('Generated: constructed language (prefix-root-suffix)', 'generated', 'generated', cl)
# improvised gibberish: a small stock of syllables, strong tendency to reuse what was just written
stock = [syl() + R.choice(['', '', 'n', 'l', 'r']) for _ in range(60)]
gb, recent = [], []
while len(gb) < NMAX:
    n = R.choice([1, 2, 2, 3, 3, 4])
    w = ''.join(R.choice(recent[-12:]) if recent and R.random() < .55 else R.choice(stock) for _ in range(n))
    gb.append(w); recent += [w[i:i + 2] for i in range(0, len(w), 2)]
add('Generated: improvised gibberish (simulated)', 'generated', 'generated', gb)
# Cardan grille (Rugg 2004): a table of Voynich-like prefixes, middles and suffixes read through a moving grille
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0], VA)
meta_p = {p['folio']: p['meta'] for p in json.load(open(os.path.join(OUT, 'page_meta.json')))}
VAt, VBt = [], []
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
        (VAt if meta_p.get(m.group(1), {}).get('L') == 'A' else VBt if meta_p.get(m.group(1), {}).get('L') == 'B' else []).extend(toks)
parts = [glyphs(w) for w in VAt + VBt if len(glyphs(w)) >= 3]
P1 = [''.join(g[:1]) for g in parts]; P2 = [''.join(g[1:-1]) for g in parts]; P3 = [''.join(g[-1:]) for g in parts]
table = [(R.choice(P1 + [''] * 300), R.choice(P2 + [''] * 300), R.choice(P3)) for _ in range(40)]
rg = []
for k in range(NMAX):
    r0 = k % 40
    a_, b_ = [(0, 0), (1, 3), (2, 7), (5, 11)][(k // 40) % 4]
    w = table[r0][0] + table[(r0 + a_) % 40][1] + table[(r0 + b_) % 40][2]
    rg.append(w or 'o')
add('Generated: Cardan grille (after Rugg 2004)', 'generated', 'generated', rg, unit=glyphs)
fk = json.load(open(os.path.join(OUT, 'fake_texts.json')))
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
unmerge = lambda w: ''.join(UNM.get(c, c) for c in w)
add('Generated: self-citation (after Timm & Schinner)', 'generated', 'generated', [unmerge(w) for w in fk['Fake: self-citation']], unit=glyphs)
add('Generated: Markov gibberish from Voynich words', 'generated', 'generated', [unmerge(w) for w in fk['Fake: Markov gibberish']], unit=glyphs, note='built from Voynich words')
add('Voynich A', 'voynich', 'voynich', VAt, unit=glyphs, era='medieval')
add('Voynich B', 'voynich', 'voynich', VBt, unit=glyphs, era='medieval')

# ---------------------------------------------------------------- distances
F = ['h1', 'h2', 'wl', 'ttr', 'top10', 'link']
nat = [r for r in rows if r['group'] in ('living', 'ancient')]
mu = {f: sum(r[f] for r in nat) / len(nat) for f in F}
sd = {f: math.sqrt(sum((r[f] - mu[f]) ** 2 for r in nat) / len(nat)) for f in F}
for r in rows:
    r['z'] = {f: (r[f] - mu[f]) / sd[f] for f in F}
def dist(a, b):
    return math.sqrt(sum((a['z'][f] - b['z'][f]) ** 2 for f in F))
out = {'features': F, 'mean': mu, 'sd': sd, 'rows': rows}
for v in [r for r in rows if r['group'] == 'voynich']:
    near = sorted(((dist(v, r), r['name'], r['group']) for r in rows if r['group'] != 'voynich'))
    out['nearest_' + v['name']] = near[:15]
    out['rank_of_first_natural_' + v['name']] = next(i for i, x in enumerate(near) if x[2] in ('living', 'ancient'))
    # how unusual is Voynich: share of natural texts whose own nearest natural neighbour is farther than Voynich's
    nn_nat = sorted(min(dist(r, q) for q in nat if q is not r) for r in nat)
    dv = min(dist(v, q) for q in nat)
    out['isolation_' + v['name']] = {'dist_nearest_natural': dv, 'share_natural_more_isolated': sum(x > dv for x in nn_nat) / len(nn_nat)}
json.dump(out, open(os.path.join(OUT, 'world_map.json'), 'w'), ensure_ascii=False, indent=0)
print('rows', len(rows), Counter(r['group'] for r in rows))
for k in out:
    if k.startswith(('nearest', 'rank', 'isolation')):
        print(k, out[k] if not k.startswith('nearest') else [(round(d, 2), n) for d, n, g in out[k][:10]])
