"""
Voynich atlas: every glyph and every common word - where it appears.
Usage: python3 atlas.py <data_dir> <out_dir>
Positions measured: inside the word (start / middle / end / alone), inside the line
(first word / last word), inside the paragraph (first line), Currier language A vs B,
illustration section, and labels (words written next to drawings).
"""
import sys, os, re, json, math
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
clean, valid, merge = VA['clean_voynich'], VA['valid'], VA['merge_glyphs']
NAME = {'C': 'ch', 'S': 'sh', 'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'N': 'ii', 'M': 'iii'}
SECT = {'H': 'Herbal', 'A': 'Astronomical', 'B': 'Biological', 'C': 'Cosmological',
        'P': 'Pharmaceutical', 'S': 'Recipes', 'Z': 'Zodiac', 'T': 'Text'}

LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
HEAD = re.compile(r'^<(f\w+)>\s+<!(.*)>')
meta, lines = {}, []
prev_end = defaultdict(lambda: True)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    raw = raw.rstrip('\n')
    m = HEAD.match(raw)
    if m:
        meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); continue
    m = LOC.match(raw)
    if not m:
        continue
    folio, pos, typ, text = m.group(1), m.group(3), m.group(4), m.group(6)
    md = meta.get(folio, {})
    toks = [t for t in clean(text) if valid(t)]
    par_first = typ == 'P' and (pos == '@' or prev_end[folio])
    if typ == 'P':
        prev_end[folio] = '<$>' in text
    if toks:
        lines.append(dict(folio=folio, typ=typ, par_first=par_first, lang=md.get('L', '?'),
                          sect=SECT.get(md.get('I', '?'), md.get('I', '?')), toks=toks))

P = [l for l in lines if l['typ'] == 'P']
labels = [t for l in lines if l['typ'] == 'L' for t in l['toks']]
tokens = [(t, l, i) for l in P for i, t in enumerate(l['toks'])]
NT = len(tokens)
first_share = sum(1 for t, l, i in tokens if i == 0) / NT
last_share = sum(1 for t, l, i in tokens if i == len(l['toks']) - 1) / NT

# ------------------------------------------------------------------ glyphs
g = defaultdict(Counter)
tot = Counter()
for t, l, i in tokens:
    mw = merge(t)
    for j, c in enumerate(mw):
        wp = 'alone' if len(mw) == 1 else 'start' if j == 0 else 'end' if j == len(mw) - 1 else 'middle'
        g[c][wp] += 1; g[c]['all'] += 1
        g[c]['line_first'] += i == 0; g[c]['line_last'] += i == len(l['toks']) - 1
        g[c]['par_first'] += l['par_first']; g[c]['lang_' + l['lang']] += 1; g[c]['sect_' + l['sect']] += 1
        tot['all'] += 1; tot['par_first'] += l['par_first']; tot['lang_' + l['lang']] += 1
        tot['sect_' + l['sect']] += 1; tot['line_first'] += i == 0; tot['line_last'] += i == len(l['toks']) - 1
glyph_rows = []
for c, d in sorted(g.items(), key=lambda x: -x[1]['all']):
    if d['all'] < 50:
        continue
    n = d['all']
    sect_enr = {s[5:]: (d[s] / n) / (tot[s] / tot['all']) for s in tot if s.startswith('sect_') and tot[s] > 2000}
    top_sect = max(sect_enr, key=sect_enr.get)
    glyph_rows.append(dict(
        glyph=NAME.get(c, c), count=n, share=n / tot['all'],
        word_start=d['start'] / n, word_middle=d['middle'] / n, word_end=d['end'] / n, word_alone=d['alone'] / n,
        line_first_x=(d['line_first'] / n) / (tot['line_first'] / tot['all']),
        line_last_x=(d['line_last'] / n) / (tot['line_last'] / tot['all']),
        par_first_x=(d['par_first'] / n) / (tot['par_first'] / tot['all']),
        B_vs_A=(d['lang_B'] / tot['lang_B']) / max(1e-9, d['lang_A'] / tot['lang_A']),
        top_section=top_sect, top_section_x=sect_enr[top_sect]))

# ------------------------------------------------------------------ words
wc = Counter(t for t, l, i in tokens)
lab = Counter(labels)
sect_tot = Counter(l['sect'] for t, l, i in tokens)
lang_tot = Counter(l['lang'] for t, l, i in tokens)
pf_tot = sum(1 for t, l, i in tokens if l['par_first'] and i == 0)
by = defaultdict(Counter)
for t, l, i in tokens:
    by[t]['sect_' + l['sect']] += 1; by[t]['lang_' + l['lang']] += 1
    by[t]['first'] += i == 0; by[t]['last'] += i == len(l['toks']) - 1
    by[t]['par_start'] += l['par_first'] and i == 0
top500 = [w for w, _ in wc.most_common(500)]
def lev1(a, b):
    if abs(len(a) - len(b)) > 1 or a == b: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b): a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]
word_rows = []
for w, n in wc.most_common(80):
    d = by[w]
    enr = {s: (d['sect_' + s] / n) / (sect_tot[s] / NT) for s in sect_tot if sect_tot[s] > 1500}
    ts = max(enr, key=enr.get)
    word_rows.append(dict(
        word=w, count=n, per_1000=1000 * n / NT, labels=lab[w],
        currier_A=d['lang_A'], currier_B=d['lang_B'],
        B_vs_A=(d['lang_B'] / lang_tot['B']) / max(1e-9, d['lang_A'] / lang_tot['A']),
        top_section=ts, top_section_x=enr[ts],
        line_first_x=(d['first'] / n) / first_share, line_last_x=(d['last'] / n) / last_share,
        paragraph_starts=d['par_start'],
        twins=sum(lev1(w, o) for o in top500)))

# strongest position preferences among words seen >= 30 times
pos_pref = []
for w, n in wc.items():
    if n < 30:
        continue
    d = by[w]
    pos_pref.append((w, n, (d['first'] / n) / first_share, (d['last'] / n) / last_share))
line_start_words = sorted(pos_pref, key=lambda x: -x[2])[:12]
line_end_words = sorted(pos_pref, key=lambda x: -x[3])[:12]
label_only = [(w, c, wc[w]) for w, c in lab.most_common(400) if c >= 3 and wc[w] == 0][:15]

res = dict(n_tokens=NT, n_lines=len(P), n_label_tokens=len(labels), first_share=first_share,
           glyphs=glyph_rows, words=word_rows, line_start_words=line_start_words,
           line_end_words=line_end_words, label_only_words=label_only)
json.dump(res, open(os.path.join(OUT, 'atlas.json'), 'w'), indent=1)

print(f'{NT} words in {len(P)} lines; {len(labels)} label words')
print('glyph  count  start  mid   end  alone | lineFirst lineLast parFirst | B/A | top section')
for r in glyph_rows:
    print(f"{r['glyph']:5s} {r['count']:6d} {r['word_start']:.2f} {r['word_middle']:.2f} {r['word_end']:.2f} {r['word_alone']:.2f} | "
          f"{r['line_first_x']:5.2f} {r['line_last_x']:5.2f} {r['par_first_x']:5.2f} | {r['B_vs_A']:5.2f} | {r['top_section']} x{r['top_section_x']:.1f}")
print('\nline-start words:', [(w, n, round(x, 1)) for w, n, x, _ in line_start_words])
print('line-end words:', [(w, n, round(y, 1)) for w, n, _, y in line_end_words])
print('label-only words:', label_only)
print('\nword  count  B/A  topSect  lineFirst lineLast parStarts labels twins')
for r in word_rows[:30]:
    print(f"{r['word']:9s} {r['count']:4d} {r['B_vs_A']:6.2f} {r['top_section']:14s} x{r['top_section_x']:.1f} "
          f"{r['line_first_x']:5.2f} {r['line_last_x']:5.2f} {r['paragraph_starts']:3d} {r['labels']:3d} {r['twins']:2d}")
