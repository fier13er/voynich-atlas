"""Tests of the Elu-Sinhala decipherment (Basra 2026) on its own published database (voynich_v20_corpus.db, V4 release).
None of these tests needs a Sinhala dictionary. They ask what the decoding adds to the undecoded EVA text.

 1. The six tests that the author's adversarial "Team B" calls translation-free, re-run on EVA:
    section classifier, recipe/bath enrichment, same-class chains, and the q-/ch- "allomorph".
 2. Merged spellings: how many EVA spellings become one Sinhala word, and whether the manuscript itself
    treats the merged spellings as different words (neighbours and line position, permutation within section).
 3. The repeated-word recipe line f75r L38.
 4. Word order: what their glosses put at the end of paragraphs (Sinhala is verb-final).
 5. Gloss coverage of two meaningless imitations (chapter 14) through the same database.
 6. Their own evidence tiers and vowel-final rate.
Usage: python3 -I sinhala_db_tests.py <voynich_v20_corpus.db> <out_dir>"""
import sys, os, json, math, random, sqlite3
from collections import Counter, defaultdict
import numpy as np

DB, OUT = sys.argv[1:3]
con = sqlite3.connect(f'file:{os.path.abspath(DB)}?mode=ro', uri=True)
rows = con.execute("""SELECT folio, section, paragraph, line_no, position, eva,
       COALESCE(decoded_v20, decoded_v17, decoded_v15, '') AS dec, COALESCE(cat,''), COALESCE(meaning_fixed,''),
       COALESCE(meaning,''), COALESCE(evidence_tier,''), is_label
       FROM tokens ORDER BY folio, line_no, position""").fetchall()
R = {'tokens': len(rows)}
VOW = set('aeiou')

# ---- lines exactly as Team B groups them (folio, section, line_no)
grouped = defaultdict(list)
for r in rows:
    grouped[(r[0], r[1], int(r[3]))].append(r)
lines = [{'section': k[1], 'dec': [t[6] for t in v if t[6]], 'eva': [t[5] for t in v if t[6]]} for k, v in grouped.items()]
R['lines'] = len(lines)

def nb_accuracy(seqs, labels, folds=5, alpha=0.2):
    correct = 0
    for fold in range(folds):
        tr = [(s, l) for i, (s, l) in enumerate(zip(seqs, labels)) if i % folds != fold]
        te = [(s, l) for i, (s, l) in enumerate(zip(seqs, labels)) if i % folds == fold]
        lc = Counter(l for _, l in tr); tc = defaultdict(Counter); tot = Counter(); voc = set()
        for s, l in tr:
            for f in s:
                voc.add(f); tc[l][f] += 1; tot[l] += 1
        v = len(voc) or 1
        for s, gold in te:
            best, bl = -1e300, None
            for l in lc:
                sc = math.log((lc[l] + alpha) / (len(tr) + alpha * len(lc))); den = tot[l] + alpha * v
                for f in s:
                    sc += math.log((tc[l][f] + alpha) / den)
                if sc > best:
                    best, bl = sc, l
            correct += bl == gold
    return correct / len(seqs)

lab7 = [l['section'] for l in lines]
lab2 = ['RB' if s in ('RECIPE', 'BALNEO') else 'O' for s in lab7]
R['classifier'] = {}
for name, lab in (('section_7way', lab7), ('recipe_bath_vs_other', lab2)):
    R['classifier'][name] = {'decoded': nb_accuracy([l['dec'] for l in lines], lab),
                             'eva': nb_accuracy([l['eva'] for l in lines], lab),
                             'majority': max(Counter(lab).values()) / len(lab)}

# ---- enrichment: their KALPANA forms, and the meaning-free EVA family ending in -edy / -ey
def fisher_right(a, b, c, d):
    n = a + b + c + d; r1 = a + b; c1 = a + c
    lg = lambda x: math.lgamma(x + 1)
    base = lg(r1) + lg(n - r1) + lg(c1) + lg(n - c1) - lg(n)
    return min(1.0, sum(math.exp(base - lg(x) - lg(r1 - x) - lg(c1 - x) - lg(n - r1 - c1 + x)) for x in range(a, min(r1, c1) + 1)))
def odds(a, b, c, d):
    return ((a + .5) * (d + .5)) / ((b + .5) * (c + .5))
def enrich(has):
    a = b = c = d = 0
    for l, h in zip(lines, has):
        reg = l['section'] in ('RECIPE', 'BALNEO')
        if reg and h: a += 1
        elif reg: b += 1
        elif h: c += 1
        else: d += 1
    return {'register_with': a, 'other_with': c, 'odds_ratio': odds(a, b, c, d), 'fisher_p': fisher_right(a, b, c, d)}
KCLASS = {'keda': 'DECOCTION', 'q-keda': 'DECOCTION', 'kea': 'DECOCTION', 'q-kea': 'DECOCTION', 'teda': 'OIL', 'q-teda': 'OIL',
          'tea': 'OIL', 'q-tea': 'OIL', 'meda': 'HONEY_FAT', 'mea': 'HONEY_FAT', 'geda': 'GHEE', 'gea': 'GHEE',
          'leda': 'DISEASE', 'q-leda': 'DISEASE', 'seda': 'SWEAT'}
isfam = lambda e: e.endswith(('edy', 'ey', 'eo', 'ed'))
ktok = [(e, d) for l in lines for e, d in zip(l['eva'], l['dec']) if d in KCLASS]
R['kalpana'] = {'tokens': len(ktok), 'share_eva_e_family': sum(isfam(e) for e, _ in ktok) / len(ktok),
                'eva_sources': {k: Counter(e for e, d in ktok if d == k).most_common(4) for k in ('q-keda', 'meda', 'teda', 'leda')},
                'their_forms': enrich([bool(set(l['dec']) & set(KCLASS)) for l in lines]),
                'eva_family_edy_ey': enrich([any(isfam(e) for e in l['eva']) for l in lines])}

# ---- chains: observed, and with word order shuffled inside each line (same words, adjacency destroyed)
def max_chain(forms):
    best = cur = 0; prev = None
    for cl in (KCLASS[f] for f in forms if f in KCLASS):
        cur = cur + 1 if cl == prev else 1; best = max(best, cur); prev = cl
    return best
def chain_or(seqs, th=2):
    return enrich([max_chain(s) >= th for s in seqs])
rng = random.Random(20261202)
obs = chain_or([l['dec'] for l in lines])
nulls = []
for _ in range(200):
    sh = []
    for l in lines:
        s = l['dec'][:]; rng.shuffle(s); sh.append(s)
    nulls.append(chain_or(sh)['odds_ratio'])
R['chains'] = {'observed': obs, 'shuffled_within_line_mean_or': float(np.mean(nulls)),
               'shuffled_within_line_range': [float(min(nulls)), float(max(nulls))],
               'note': 'the classes count only adjacent class words (other words are skipped), so shuffling keeps the class order statistics except for line composition'}

# ---- q-/ch- "allomorph": how the decoder treats EVA o
qc = qv = cc = cv = 0; q_from_qo = q_tot = 0; ch_after = Counter(); q_after = Counter()
for l in lines:
    for e, d in zip(l['eva'], l['dec']):
        if d.startswith(('q-', 'ch-')):
            p, base = d.split('-', 1)
            if not base: continue
            v = base[0] in VOW
            if p == 'q':
                q_tot += 1; q_from_qo += e.startswith('qo'); q_after[e[2:3] if e.startswith('qo') else '?'] += 1
                qv += v; qc += not v
            else:
                cv += v; cc += not v; ch_after[e[2:3] if e.startswith('ch') else '?'] += 1
R['allomorph'] = {'q_consonant': qc, 'q_vowel': qv, 'ch_consonant': cc, 'ch_vowel': cv, 'odds_ratio': odds(qc, qv, cc, cv),
                  'q_tokens_from_eva_qo': q_from_qo / q_tot, 'eva_glyph_after_qo': q_after.most_common(8),
                  'eva_glyph_after_ch': ch_after.most_common(8),
                  'if_o_after_q_read_as_after_ch': {'q_vowel_share': q_from_qo / q_tot}}

# ---- merged spellings
alltok = [r for r in rows if r[6]]
d2e = defaultdict(Counter)
for r in alltok: d2e[r[6]][r[5]] += 1
R['merges'] = {'eva_types': len({r[5] for r in alltok}), 'decoded_types': len(d2e),
               'token_share_in_merged_words': sum(sum(c.values()) for c in d2e.values() if len(c) >= 2) / len(alltok),
               'largest': [(d, len(c), sum(c.values())) for d, c in sorted(d2e.items(), key=lambda kv: -len(kv[1]))[:10]]}
# context of each token: previous / next word within the line, line position
ctx = []
for k, v in grouped.items():
    toks = [t for t in v if t[6]]
    for i, t in enumerate(toks):
        ctx.append((t[1], t[5], t[6], toks[i - 1][5] if i else '#', toks[i + 1][5] if i + 1 < len(toks) else '#',
                    0 if i == 0 else (2 if i + 1 == len(toks) else 1)))
topw = {w for w, _ in Counter(c[1] for c in ctx).most_common(40)} | {'#'}
def cls(w): return w if w in topw else '~'
def chi(a, b):
    ia = {x: i for i, x in enumerate(sorted(set(a)))}; ib = {x: i for i, x in enumerate(sorted(set(b)))}
    t = np.zeros((len(ia), len(ib)))
    for x, y in zip(a, b): t[ia[x], ib[y]] += 1
    e = t.sum(1, keepdims=True) * t.sum(0, keepdims=True) / t.sum()
    m = e > 0
    return float(((t - e)[m] ** 2 / e[m]).sum())
groups = []
for d, c in d2e.items():
    sp = [e for e, n in c.items() if n >= 20]
    if len(sp) >= 2: groups.append((d, sp))
res = []
rng2 = np.random.default_rng(7)
for d, sp in groups:
    sel = [x for x in ctx if x[2] == d and x[1] in sp]
    lab = np.array([x[1] for x in sel]); sec = np.array([x[0] for x in sel])
    feats = [[cls(x[3]) for x in sel], [cls(x[4]) for x in sel], [x[5] for x in sel]]
    stat = lambda L: sum(chi(L, f) for f in feats)
    o = stat(lab)
    idx = {s: np.where(sec == s)[0] for s in sorted(set(sec))}
    def perm_p(NP):
        ge = 0
        for _ in range(NP):
            L = lab.copy()
            for s, ii in idx.items(): L[ii] = rng2.permutation(L[ii])
            ge += stat(L) >= o
        return (ge + 1) / (NP + 1)
    pv = perm_p(300)
    if pv <= 3 / 301: pv = perm_p(10000)         # refine only where the coarse run hits the floor
    res.append({'decoded': d, 'spellings': {e: d2e[d][e] for e in sp}, 'p': pv})
bonf = 0.05 / max(1, len(res))
R['merge_tests'] = {'groups': len(res), 'p_lt_0.01': sum(r['p'] < .01 for r in res), 'bonferroni_threshold': bonf,
                    'pass_bonferroni': sum(r['p'] < bonf for r in res),
                    'tokens_in_groups_pass_bonferroni': sum(sum(r['spellings'].values()) for r in res if r['p'] < bonf),
                    'tokens_in_groups': sum(sum(r['spellings'].values()) for r in res),
                    'permutations': '300, then 10000 where p <= 3/301; labels permuted within section; statistic = chi-square of spelling vs previous word, next word (top 40 words) and line position',
                    'examples': sorted(res, key=lambda r: (r['p'], -sum(r['spellings'].values())))[:12]}

# ---- ar / or, the largest merged pair: how differently the manuscript uses them
def prof(w):
    xs = [x for x in ctx if x[1] == w]
    return {'n': len(xs), 'line_initial': sum(x[5] == 0 for x in xs) / len(xs), 'line_final': sum(x[5] == 2 for x in xs) / len(xs),
            'prev_top': Counter(x[3] for x in xs).most_common(3), 'next_top': Counter(x[4] for x in xs).most_common(3),
            'sections': {k: v / len(xs) for k, v in Counter(x[0] for x in xs).most_common(3)}}
R['ar_or'] = {'ar': prof('ar'), 'or': prof('or')}

# ---- f75r line 38
R['f75r_38'] = [(r[5], r[6]) for r in rows if r[0] == 'f75r' and int(r[3]) == 38]

# ---- paragraph endings
par = defaultdict(list)
for r in rows:
    if r[11] == 0 and r[6]: par[(r[0], r[2])].append(r)
last = [v[-1] for v in par.values() if len(v) >= 4]
alln = [r for r in rows if r[11] == 0 and r[6]]
share = lambda L, c: sum(r[7] == c for r in L) / len(L)
lc = Counter(r[6] for r in last).most_common(6)
R['paragraph_end'] = {'paragraphs': len(last), 'verb_share_final': share(last, 'process_verb'), 'verb_share_all': share(alln, 'process_verb'),
                      'top_final_words': [(d, n, Counter(r[8] or r[9] for r in last if r[6] == d).most_common(1)[0][0][:70]) for d, n in lc]}

# ---- meaningless imitations through the same database
eva_gloss = defaultdict(Counter); eva_tier = defaultdict(Counter)
for r in rows:
    eva_gloss[r[5]][bool(r[8] or r[9])] += 1; eva_tier[r[5]][r[10]] += 1
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
fk = json.load(open(os.path.join(OUT, 'fake_texts.json')))
def cover(words):
    n = len(words); known = [w for w in words if w in eva_gloss]
    gl = sum(eva_gloss[w][True] / sum(eva_gloss[w].values()) for w in known)
    ab = sum((eva_tier[w]['A'] + eva_tier[w]['B']) / sum(eva_tier[w].values()) for w in known)
    return {'tokens': n, 'known_types_share': len(known) / n, 'glossed_share': gl / n, 'tier_AB_share': ab / n}
real = [r[5] for r in rows]
R['imitations'] = {'manuscript': cover(real)}
for k, ws in fk.items():
    R['imitations'][k] = cover([''.join(UNM.get(ch, ch) for ch in w) for w in ws])

# ---- their own labels
tiers = Counter(r[10] for r in rows)
R['tiers'] = {t: tiers[t] / len(rows) for t in 'ABCDX'}
bases = [r[6].split('-')[-1] for r in rows if r[6] and r[6].split('-')[-1]]
R['vowel_final'] = sum(b[-1] in VOW for b in bases) / len(bases)

json.dump(R, open(os.path.join(OUT, 'sinhala_db_tests.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ('classifier', 'chains', 'allomorph', 'merges', 'merge_tests', 'f75r_38', 'paragraph_end', 'imitations', 'tiers', 'vowel_final')}, ensure_ascii=False, indent=1)[:9000])
print(json.dumps(R['kalpana'], indent=1)[:2500])
