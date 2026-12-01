"""
Strongest possible meaningless copy: give the self-citation method EVERY chance.
Search over all its settings (where source words come from, how often words are copied
unchanged, how many changes) and keep the setting that matches the Voynich best on
ALL measures at once. If even the best setting misses some measures, those measures
are something the copy-and-modify method cannot explain.
Usage: python3 best_fake.py <data_dir> <bible_xml_dir> <out_dir>
"""
import sys, os, json, random, re, math, itertools
from collections import Counter, defaultdict
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'self_citation.py')).read()
exec(src.split('# ------------------------------------------------------------------ data')[0])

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
prep = lambda ws: [w for w in (VA['merge_glyphs'](t) for t in ws) if all(c in top22 for c in w)]
V = prep(veva)
KEYS = ['h2', 'ttr', 'mean_len', 'repeat', 'pos_entropy', 'neighbor_sim', 'clustering', 'local_order']

def gen(params, seed=0):
    w_prev, w_above, w_page, p_copy, p_more = params
    rs = random.Random(seed)
    text, prev_page = [], list(seed_words)
    for size in sizes:
        page = []
        for k in range(size):
            r = rs.random()
            if len(page) >= 3 and r < w_prev:
                w = page[-rs.randint(1, 3)]
            elif len(page) >= LINE and r < w_prev + w_above:
                c = k - LINE + rs.randint(-2, 2); w = page[min(max(c, 0), len(page) - 1)]
            elif len(page) >= 3 and r < w_prev + w_above + w_page:
                w = rs.choice(page)
            else:
                w = rs.choice(text) if text else rs.choice(prev_page)
            other = rs.choice(page) if page else rs.choice(prev_page)
            if rs.random() > p_copy:
                cand = mutate(w, other, rs)
                while rs.random() < p_more:
                    cand = mutate(cand, other, rs)
                if re.fullmatch('[a-z]{1,12}', cand):
                    w = cand
            page.append(w)
        text += page
        prev_page = page[-40:]
    return prep(text)[:len(V)]

def distance(m, t):
    d = []
    for k in KEYS:
        if k in ('clustering', 'local_order'):
            d.append(abs(m[k] - t[k]) / abs(t[k]))
        else:
            d.append(abs(math.log(max(m[k], 1e-4) / t[k])))
    return sum(d) / len(d), d

TARGET = None
def init():
    global TARGET
    TARGET = measure(V)

def evaluate(params):
    m = measure(gen(params))
    return params, m, distance(m, TARGET)

if __name__ == '__main__':
    grid = [(wp, wa, wg, pc, pm)
            for wp in (0.0, 0.1, 0.2)
            for wa in (0.2, 0.4, 0.6)
            for wg in (0.1, 0.25)
            for pc in (0.2, 0.35, 0.5, 0.65)
            for pm in (0.0, 0.3)
            if wp + wa + wg <= 0.95]
    print('settings to try:', len(grid), flush=True)
    with Pool(2, initializer=init) as pool:
        res = pool.map(evaluate, grid, chunksize=4)
    init()
    res.sort(key=lambda r: r[2][0])
    best = res[0]
    print('target  ', {k: round(TARGET[k], 3) for k in KEYS})
    for p, m, (D, parts) in res[:5]:
        print(p, f'dist {D:.3f}', {k: round(m[k], 3) for k in KEYS})
    # how close can each single measure get across all settings?
    closest = {k: min(abs(r[1][k] - TARGET[k]) / abs(TARGET[k]) for r in res) for k in KEYS}
    print('closest any setting gets on each measure (relative error):', {k: round(v, 2) for k, v in closest.items()})
    json.dump(dict(target={k: TARGET[k] for k in KEYS}, best=dict(params=best[0], measures={k: best[1][k] for k in KEYS},
                   distance=best[2][0]), closest=closest, n_settings=len(grid)),
              open(os.path.join(OUT, 'best_fake.json'), 'w'), indent=1)
