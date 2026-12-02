"""Power of the negative tests: how large an effect would each test have found, had it been there?
For each test that found nothing, an effect of known size is planted in the real manuscript, the test is run again,
and the share of runs that detect it (p < 0.05) is recorded. The smallest effect detected in 90% of runs is the
"smallest detectable effect": the test does not say "nothing", it says "nothing larger than this".
 P1 plant families: pages of the same proposed family share extra words (a share of their words drawn from a family pool)
 P2 pharmacy labels: a share of the jar labels also written in the text of a plant page
 P3 zodiac labels: a share of each month's labels repeated, in place, from the previous month
 P4 drawing position: a share of the words in the top third of plant pages drawn from a "flower" pool, bottom third from a "root" pool
Usage: python3 -I tests9.py <data_dir> <out_dir> [sims]"""
import sys, os, re, json, math, random
from collections import Counter, defaultdict
DATA, OUT = sys.argv[1:3]
SIMS = int(sys.argv[3]) if len(sys.argv) > 3 else 40
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plants as PL
R = random.Random(9)
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
meta = {p['folio']: p['meta'] for p in json.load(open(os.path.join(OUT, 'page_meta.json')))}
SEC = {f: m.get('I', '?') for f, m in meta.items()}
LANG = {f: m.get('L', '?') for f, m in meta.items()}
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
T_tok, LBL, LINES = defaultdict(list), defaultdict(list), defaultdict(list)
raw_lines = [l.rstrip('\n') for l in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1')]
for raw in raw_lines:
    m = LOC.match(raw)
    if not m:
        continue
    toks = [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
    if m.group(4) == 'L':
        LBL[m.group(1)] += toks
    else:
        T_tok[m.group(1)] += toks
        if m.group(4) == 'P' and toks:
            LINES[m.group(1)].append(toks)
allw = Counter(w for f in T_tok for w in T_tok[f])
res = json.load(open(os.path.join(OUT, 'tests9.json')))
def detect_curve(run_once, sizes):
    out = {}
    for s in sizes:
        hits = sum(1 for _ in range(SIMS) if run_once(s) < 0.05)
        out[str(s)] = hits / SIMS
    smallest = next((s for s in sizes if out[str(s)] >= 0.9), None)
    return {'detection': out, 'smallest_90': smallest}

# ---------------------------------------------------------------- P2 pharmacy labels in plant text
# the test of chapter 5, exactly: rare labels (5 glyphs or more, at most 15 times in the text) against rare words of the
# same length and frequency band taken from the biological section
herb = [f for f in T_tok if SEC.get(f) == 'H']
herb_words = Counter(w for f in herb for w in T_tok[f])
plab = sorted({w for f, ls in LBL.items() if SEC.get(f) == 'P' for w in ls if len(w) >= 5 and allw[w] <= 15})
bio_rare = sorted({w for f in T_tok if SEC.get(f) == 'B' for w in T_tok[f] if len(w) >= 5 and 1 <= allw[w] <= 15})
def p2_stat(hw, labs):
    a = sum(1 for w in labs if hw[w] > 0) / len(labs)
    null = []
    for _ in range(300):
        smp = R.sample(bio_rare, len(labs)); null.append(sum(1 for w in smp if hw[w] > 0) / len(smp))
    return (sum(1 for x in null if x >= a) + 1) / 301
res['P2_observed_p'] = p2_stat(herb_words, plab)
res['P2_observed'] = {'labels_in_herb': sum(1 for w in plab if herb_words[w] > 0) / len(plab),
                      'bio_in_herb': sum(1 for w in bio_rare if herb_words[w] > 0) / len(bio_rare)}
def p2(share):
    hw = Counter(herb_words)
    for w in plab:
        if R.random() < share:
            hw[w] += 1
    return p2_stat(hw, plab)
res['P2_jar_labels'] = {'labels': len(plab), **detect_curve(p2, [0.02, 0.05, 0.1, 0.15, 0.2, 0.3])}
print('P2', res['P2_observed_p'], res['P2_observed'], res['P2_jar_labels'], flush=True)

json.dump(res, open(os.path.join(OUT, 'tests9.json'), 'w'), indent=1)
