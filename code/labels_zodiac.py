"""
Text <-> picture links: the zodiac (months) pages and the labels written beside drawings.
Usage: python3 labels_zodiac.py <data_dir> <out_dir>

Tests
 1. Are the ~30 labels per zodiac month day-numbers? If they were, the same ~30 words
    would come back every month.
 2. Do labels name things the page's own text talks about? For every labelled page we
    count how many of its labels also occur in that page's own text, and compare with
    the same labels checked against other pages of the same section (permutation test).
 3. Section keywords: words most tied to one kind of picture (candidate "topic words").
"""
import sys, os, re, json, random
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
SECT = {'H': 'Herbal', 'A': 'Astronomical', 'B': 'Biological', 'C': 'Cosmological',
        'P': 'Pharmaceutical', 'S': 'Recipes', 'Z': 'Zodiac', 'T': 'Text'}
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
HEAD = re.compile(r'^<(f\w+)>\s+<!(.*)>')
meta = {}
page_text = defaultdict(list); page_labels = defaultdict(list); page_sect = {}
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    raw = raw.rstrip('\n')
    m = HEAD.match(raw)
    if m:
        meta[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); continue
    m = LOC.match(raw)
    if not m:
        continue
    f, typ, text = m.group(1), m.group(4), m.group(6)
    page_sect[f] = SECT.get(meta.get(f, {}).get('I', '?'), '?')
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if typ == 'L':
        if toks:
            page_labels[f].append('.'.join(toks))      # multi-word label kept as one
    else:
        page_text[f].extend(toks)

res = {}
# ---------------------------------------------------------------- 1. zodiac labels
zod = [f for f in page_labels if page_sect.get(f) == 'Zodiac']
zl = {f: page_labels[f] for f in zod}
allz = [l for f in zod for l in zl[f]]
cnt = Counter(allz)
pages_with = Counter()
for f in zod:
    for l in set(zl[f]):
        pages_with[l] += 1
res['zodiac'] = dict(pages=len(zod), labels=len(allz), distinct=len(cnt),
                     labels_per_page={f: len(zl[f]) for f in zod},
                     share_unique=sum(1 for l in allz if cnt[l] == 1) / len(allz),
                     most_repeated=cnt.most_common(8),
                     max_pages_for_one_label=max(pages_with.values()),
                     prefix=Counter(l[:2] for l in allz).most_common(6))
# expectation if labels were day numbers: every label type on (almost) every page
all_text = Counter(t for f in page_text for t in page_text[f])
res['zodiac']['found_in_running_text'] = sum(1 for l in allz if '.' not in l and all_text[l] > 0) / len(allz)

# ---------------------------------------------------------------- 2. labels vs own page text
rs = random.Random(1)
by_sect = defaultdict(list)
for f in page_labels:
    if len(page_text[f]) >= 20:
        by_sect[page_sect[f]].append(f)
label_test = {}
for s, pages in by_sect.items():
    if len(pages) < 4:
        continue
    def hits(assign):
        h = n = 0
        for f, g in assign.items():
            tx = set(page_text[g])
            for l in page_labels[f]:
                if '.' in l:
                    continue
                n += 1; h += l in tx
        return h, n
    own_h, n = hits({f: f for f in pages})
    null = []
    for _ in range(2000):
        perm = pages[:]; rs.shuffle(perm)
        null.append(hits(dict(zip(pages, perm)))[0])
    p = (1 + sum(x >= own_h for x in null)) / (1 + len(null))
    label_test[s] = dict(pages=len(pages), labels=n, own_page_hits=own_h,
                         expected=sum(null) / len(null), p_value=p)
res['labels_vs_own_page'] = label_test

# ---------------------------------------------------------------- 3. section keywords
sect_words = defaultdict(Counter)
for f, toks in page_text.items():
    sect_words[page_sect[f]].update(toks)
tot = Counter(); [tot.update(c) for c in sect_words.values()]
N = sum(tot.values())
kw = {}
for s, c in sect_words.items():
    n_s = sum(c.values())
    if n_s < 1500:
        continue
    score = []
    for w, k in c.items():
        if k < 12:
            continue
        enr = (k / n_s) / (tot[w] / N)
        score.append((w, k, round(enr, 2), round(k / tot[w], 2)))
    score.sort(key=lambda x: -(x[2] * min(x[1], 60)))
    kw[s] = score[:8]
res['section_keywords'] = kw
json.dump(res, open(os.path.join(OUT, 'labels_zodiac.json'), 'w'), indent=1)

z = res['zodiac']
print(f"ZODIAC: {z['pages']} pages, {z['labels']} labels, {z['distinct']} distinct; "
      f"{100*z['share_unique']:.0f}% appear only once; one label is on at most {z['max_pages_for_one_label']} pages")
print('  most repeated:', z['most_repeated']); print('  first two letters:', z['prefix'])
print(f"  {100*z['found_in_running_text']:.0f}% of zodiac labels also occur in the running text somewhere")
print('  labels per page:', z['labels_per_page'])
print('\nLABELS FOUND IN THEIR OWN PAGE TEXT vs other pages of same section:')
for s, d in label_test.items():
    print(f"  {s:14s} pages {d['pages']:2d} labels {d['labels']:4d}  own page {d['own_page_hits']:3d}  "
          f"expected {d['expected']:6.1f}  p={d['p_value']:.4f}")
print('\nSECTION KEYWORDS (word, count in section, times more frequent than elsewhere, share of all uses):')
for s, l in kw.items():
    print(' ', s, l[:6])
