"""Anchor decoding with our preferred identifications (chapter 10): can one glyph-to-letter key make the plant's own
names appear among the words of its page, on pages not used to fit the key?
Names: Latin genus and medieval Latin names, and Italian names (at least 5 letters). A word matches if its decoding equals the
first n letters of a name (n = number of glyphs, at least 5). Several glyphs may share a letter; no nulls.
Fit: hill climbing with restarts on a random half of the pages (score = pages with at least one matching word).
Test: the frozen key on the other half, against the same key with the names permuted among the held-out pages (10,000 times).
Repeated over several random splits. Usage: python3 -I anchors2.py <data_dir> <out_dir> [splits] [restarts]"""
import sys, os, re, json, random
DATA, OUT = sys.argv[1:3]
SPLITS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
RESTARTS = int(sys.argv[4]) if len(sys.argv) > 4 else 300
HERE = os.path.dirname(os.path.abspath(__file__))
P = {}; exec(open(os.path.join(HERE, 'plant_prefs.py'), encoding='utf-8').read(), P)
N = {  # medieval Latin and Italian names by genus
 'Achillea': 'achillea millefolium millefoglio', 'Aconitum': 'aconitum napellus aconito', 'Agrimonia': 'agrimonia eupatorium agrimonia',
 'Anchusa': 'anchusa buglossa ancusa', 'Anthemis': 'camomilla chamomilla anthemis camomilla', 'Aquilegia': 'aquilegia aquileia',
 'Arctium': 'bardana lappa arcium bardana', 'Aristolochia': 'aristologia rotunda aristolochia', 'Artemisia': 'absinthium artemisia assenzio',
 'Arum': 'aronis dragontea gigaro', 'Asparagus': 'sparagus asparago', 'Aster': 'amellus astero', 'Atriplex': 'atriplex atreplice',
 'Atropa': 'solatrum belladonna strigium', 'Bellis': 'bellis consolida margherita', 'Bistorta': 'bistorta serpentaria', 'Borago': 'borago borragine borrana',
 'Botrychium': 'lunaria lunaria', 'Bryonia': 'bryonia brionia vitealba', 'Campanula': 'rapunculus raperonzolo campanula',
 'Cannabis': 'canapis cannabis canapa', 'Capparis': 'capparis cappero', 'Centaurea': 'centaurea cyanus fiordaliso', 'Centranthus': 'valeriana valeriana',
 'Cichorium': 'endivia cicorea scariola indivia', 'Colchicum': 'hermodactylus colchicum colchico', 'Convallaria': 'liliumconvallium mughetto',
 'Convolvulus': 'convolvulus vilucchio', 'Cyclamen': 'cyclamen paniporcinus ciclamino', 'Cynara': 'cardus cinara carciofo', 'Daucus': 'daucus pastinaca carota',
 'Dipsacus': 'dipsacus virgapastoris cardodeilanaioli', 'Dryopteris': 'filix felce', 'Echium': 'echium buglossa viperina', 'Eryngium': 'eryngium iringo calcatreppola',
 'Filipendula': 'filipendula filipendola', 'Gentiana': 'gentiana genziana', 'Geranium': 'geranium rostrum geranio', 'Glycyrrhiza': 'liquiritia regalicia liquirizia',
 'Helleborus': 'elleborus helleborus elleboro', 'Heracleum': 'sphondylium branca', 'Hylotelephium': 'crassula telephium fabaria',
 'Hyoscyamus': 'iusquiamus hyoscyamus giusquiamo', 'Hypericum': 'hypericum perforata iperico', 'Inula': 'enula helenium enula', 'Iris': 'iris ireos giaggiolo',
 'Knautia': 'scabiosa scabiosa', 'Lamium': 'lamium archangelica ortica', 'Lavandula': 'lavendula spigo lavanda', 'Mandragora': 'mandragora mandragola',
 'Menyanthes': 'trifolium trifoglio', 'Nasturtium': 'nasturtium crescione', 'Nigella': 'nigella melanthium gitti', 'Nymphaea': 'nenufar nymphaea ninfea',
 'Origanum': 'dictamnus dittamo', 'Osmunda': 'osmunda felceflorida', 'Papaver': 'papaver papavero', 'Paris': 'uvalupina erbaparis',
 'Persicaria': 'persicaria persicaria', 'Plantago': 'plantago arnoglossa piantaggine', 'Polemonium': 'polemonium valeriana',
 'Polygonatum': 'sigillumsalomonis poligonato', 'Prunella': 'brunella prunella', 'Rheum': 'reubarbarum rhaponticum rabarbaro',
 'Ricinus': 'cataputia ricinus ricino', 'Rosmarinus': 'rosmarinus rosmarino', 'Sambucus': 'sambucus ebulus sambuco ebbio',
 'Silene': 'silene', 'Smilax': 'smilax salsapariglia', 'Symphytum': 'consolida symphytum consolida', 'Tamus': 'bryonianigra tamaro', 'Tanacetum': 'parthenium matricaria partenio',
 'Thymus': 'serpillum thymus serpillo', 'Tragopogon': 'tragopogon barbabecco', 'Veratrum': 'elleborusalbus veratrum veratro', 'Veronica': 'veronica veronica', 'Viola': 'viola herbatrinitatis viola'}
MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for g in MULTI:
            if w.startswith(g, i):
                out.append(g); i += len(g); break
        else:
            out.append(w[i]); i += 1
    return tuple(out)
words = {}
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = re.match(r'^<(f\w+)\.([^,]+),([@+*=&~])(\w)(\w*);H>\s*(.*)$', raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*]', '', m.group(6))
        for w in re.split(r'[.,\s=\-]+', t):
            if re.fullmatch(r'[a-z]+', w):
                g = glyphs(w)
                if len(g) >= 5:
                    words.setdefault(m.group(1), set()).add(g)
pages = [f for f, v in P['PREF'].items() if v['conf'] and f in words]
names = {f: sorted({n for n in N[P['PREF'][f]['latin'].split()[0].split('/')[0]].split() if len(n) >= 5}) for f in pages}
GL = sorted({g for f in pages for w in words[f] for g in w}); LET = 'abcdefghijklmnopqrstuvwxyz'
def hit(key, f, nm=None):
    nms = names[f] if nm is None else nm
    for w in words[f]:
        d = ''.join(key[g] for g in w)
        for n in nms:
            if n.startswith(d):
                return True
    return False
def score(key, ps, nmmap=None):
    return sum(hit(key, f, None if nmmap is None else nmmap[f]) for f in ps)
def cands(f):
    out = set()
    for w in words[f]:
        for n in names[f]:
            if len(n) < len(w): continue
            m = {}
            ok = True
            for g, ch in zip(w, n):
                if m.get(g, ch) != ch: ok = False; break
                m[g] = ch
            if ok: out.add(tuple(sorted(m.items())))
    return [dict(c) for c in out]
CAND = {}
def fit(train, rng):
    for f in train:
        if f not in CAND: CAND[f] = cands(f)
    best = None
    for _ in range(RESTARTS):
        key = {}; order = train[:]; rng.shuffle(order); sat = 0
        for f in order:
            ok = [c for c in CAND[f] if all(key.get(g, l) == l for g, l in c.items())]
            if not ok: continue
            k = min(len([g for g in c if g not in key]) for c in ok)
            c = rng.choice([c for c in ok if len([g for g in c if g not in key]) == k])
            key.update(c); sat += 1
        if best is None or sat > best[0]:
            best = (sat, dict(key))
    s, key = best
    full = {g: key.get(g, '#') for g in GL}     # glyphs never constrained stay unmapped ('#' matches no name)
    return score(full, train), full
rng = random.Random(77); res = {'pages': len(pages), 'splits': []}
for sp in range(SPLITS):
    ps = pages[:]; rng.shuffle(ps); h = len(ps) // 2; train, test = ps[:h], ps[h:]
    s_train, key = fit(train, rng)
    obs = score(key, test)
    tn = []
    saved = {f: names[f] for f in train}
    for _ in range(5):                      # the same search with the names shuffled among the training pages
        perm = train[:]; rng.shuffle(perm)
        for f, g in zip(train, perm): names[f] = saved[g]
        for f in train: CAND.pop(f, None)
        tn.append(fit(train, rng)[0])
    for f in train: names[f] = saved[f]; CAND.pop(f, None)
    null = []
    for _ in range(10000):
        perm = test[:]; rng.shuffle(perm)
        null.append(score(key, test, {f: names[g] for f, g in zip(test, perm)}))
    p = sum(x >= obs for x in null) / len(null)
    res['splits'].append({'train_hits': s_train, 'train_null': tn, 'train_pages': len(train), 'test_hits': obs, 'test_pages': len(test),
                          'null_mean': round(sum(null) / len(null), 2), 'p': p})
    print(res['splits'][-1], flush=True)
ps_ = [s['p'] for s in res['splits']]
res['min_p'] = min(ps_); res['mean_test_hits'] = round(sum(s['test_hits'] for s in res['splits']) / SPLITS, 2)
res['mean_null'] = round(sum(s['null_mean'] for s in res['splits']) / SPLITS, 2)
json.dump(res, open(os.path.join(OUT, 'anchors2.json'), 'w'), indent=1)
print(res['mean_test_hits'], res['mean_null'], res['min_p'])
