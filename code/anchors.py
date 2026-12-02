"""Preregistered test D1: plant-name anchors.
Anchors: plant pages whose drawing (trait coding) puts the plant proposed in the literature among its three best candidates.
A key maps every Voynich glyph to one letter (several glyphs may share a letter, no nulls). A page's first word matches if its
decoding equals the first n letters of one of the plant's Latin or Italian names (n = number of glyphs, at least 4).
Statistic: the largest number of anchors one key matches together (exact search). Null: names shuffled among anchors (500 times).
Held-out: a key fitted on half of the anchors is applied to the other half. Languages: Latin, Italian, both.
Usage: python3 -I anchors.py <data_dir> <out_dir>"""
import sys, os, re, json, random
DATA, OUT = sys.argv[1:3]
R = random.Random(41)
NAMES = {  # Latin names (medieval spellings included) | Italian names
 'f2r': (['cyanus', 'centaurea', 'baptisecula'], ['fiordaliso', 'ciano']),
 'f2v': (['nymphaea', 'nenufar', 'colocasia'], ['ninfea', 'nenufaro']),
 'f6v': (['ricinus', 'cataputia', 'palmachristi'], ['ricino']),
 'f9r': (['delphinium', 'staphisagria', 'consolida'], ['speronella', 'stafisagria']),
 'f13v': (['sedum', 'semperviva', 'crassula'], ['sempreviva', 'erbagrassa']),
 'f17v': (['tamus', 'bryonianigra', 'vitisnigra'], ['tamaro', 'vitenera']),
 'f18r': (['calendula', 'solsequium', 'caltha'], ['calendola', 'fiorrancio']),
 'f32v': (['malva', 'malvaviscus'], ['malva', 'malvavischio']),
 'f39r': (['colchicum', 'hermodactylus', 'crocus'], ['colchico', 'croco', 'zafferano']),
 'f45r': (['liquiritia', 'glycyrrhiza', 'regalicia'], ['liquirizia', 'regolizia']),
 'f49r': (['convolvulus', 'scamonea', 'volubilis'], ['vilucchio', 'scamonea']),
 'f53r': (['enula', 'helenium', 'inula'], ['enula', 'elenio']),
 'f53v': (['hieracium', 'pilosella'], ['pelosella', 'ieracio']),
 'f56r': (['borago', 'buglossa'], ['borragine', 'borrana']),
 'f95v1': (['absinthium', 'artemisia', 'absinthum'], ['assenzio', 'artemisia']),
 'f96v': (['smilax', 'chenopodium'], ['salsapariglia', 'stracciabraghe'])}
MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for g in MULTI:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return out
first = {}
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = re.match(r'^<(f\w+)\.([^,]+),([@+*=&~])(\w)(\w*);H>\s*(.*)$', raw.rstrip('\n'))
    if m and m.group(4) == 'P' and m.group(1) not in first:
        t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*]', '', m.group(6))
        toks = [w for w in re.split(r'[.,\s=\-]+', t) if re.fullmatch(r'[a-z]+', w)]
        if toks:
            first[m.group(1)] = toks[0]
PM = json.load(open(os.path.join(OUT, 'plant_match.json')))
anchors = sorted([f for f, v in PM['pages'].items() if v['proposal_rank'] and v['proposal_rank'] <= 3 and f in NAMES and f in first],
                 key=lambda f: (int(re.search(r'\d+', f).group()), f))
def options(word, names):
    g = glyphs(word); n = len(g); out = []
    if n < 4:
        return out
    for nm in names:
        if len(nm) < n:
            continue
        cons = {}
        ok = True
        for gi, ch in zip(g, nm[:n]):
            if cons.get(gi, ch) != ch:
                ok = False; break
            cons[gi] = ch
        if ok:
            out.append((nm, cons))
    return out
def best_set(opts):
    """largest set of anchors whose chosen names agree on one key (exact branch and bound)"""
    keys = list(opts); best = [0, None]
    def rec(i, key, chosen):
        if len(chosen) + (len(keys) - i) <= best[0]:
            return
        if i == len(keys):
            if len(chosen) > best[0]:
                best[0], best[1] = len(chosen), (dict(key), list(chosen))
            return
        f = keys[i]
        for nm, cons in opts[f]:
            if all(key.get(g, c) == c for g, c in cons.items()):
                new = {g: c for g, c in cons.items() if g not in key}
                key.update(new); chosen.append((f, nm))
                rec(i + 1, key, chosen)
                chosen.pop()
                for g in new:
                    del key[g]
        rec(i + 1, key, chosen)
    rec(0, {}, [])
    return best
def run(lang):
    names = {f: (NAMES[f][0] if lang == 'Latin' else NAMES[f][1] if lang == 'Italian' else NAMES[f][0] + NAMES[f][1]) for f in anchors}
    opts = {f: options(first[f], names[f]) for f in anchors}
    obs, sol = best_set(opts)
    null = []
    pool = [names[f] for f in anchors]
    for _ in range(500):
        sh = pool[:]; R.shuffle(sh)
        null.append(best_set({f: options(first[f], nm) for f, nm in zip(anchors, sh)})[0])
    null.sort()
    # held-out: key from the first half of the anchors, applied to the second half
    half = len(anchors) // 2; A, B = anchors[:half], anchors[half:]
    def held(names_):
        k = best_set({f: options(first[f], names_[f]) for f in A})
        key = k[1][0] if k[1] else {}
        hit = 0
        for f in B:
            g = glyphs(first[f])
            if all(x in key for x in g):
                dec = ''.join(key[x] for x in g)
                hit += any(nm.startswith(dec) for nm in names_[f]) and len(g) >= 4
        return hit
    h_obs = held(names)
    h_null = []
    for _ in range(500):
        sh = pool[:]; R.shuffle(sh); h_null.append(held(dict(zip(anchors, sh))))
    return {'anchors': len(anchors), 'matched_together': obs, 'key': sol[0] if sol else {}, 'chosen': sol[1] if sol else [],
            'null_mean': sum(null) / len(null), 'null_99': null[int(0.99 * len(null))], 'p': (sum(1 for x in null if x >= obs) + 1) / 501,
            'heldout_hits': h_obs, 'heldout_null_share_ge': sum(1 for x in h_null if x >= max(1, h_obs)) / 500,
            'success': obs > null[int(0.99 * len(null))] and h_obs >= 1 and sum(1 for x in h_null if x >= h_obs) / 500 < 0.05}
res = {'anchors': {f: {'first_word': first[f], 'proposal': PM['pages'][f]['proposal']} for f in anchors}}
for lang in ['Latin', 'Italian', 'both']:
    res[lang] = run(lang)
    print(lang, {k: v for k, v in res[lang].items() if k not in ('key',)}, flush=True)
json.dump(res, open(os.path.join(OUT, 'anchors.json'), 'w'), indent=1)
