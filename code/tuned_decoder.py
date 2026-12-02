"""Does a decoder tuned to a language produce the "home-corpus advantage" the Sinhala decipherment reports?
The Sinhala team's own control test (Team B, RIVAL_THEORY_CONTROL_TESTS) ranks corpora by "repeated-use" overlap:
decoded base forms of length >= 4 that occur at least twice in the manuscript and at least twice in the control text.
Their best Sri Lankan text scores 14.24% of types (49.77% of tokens); the best pan-Indic text 2.45% (8.10%), a ratio of 5.82.

Here a much simpler decoder of the same kind (each EVA glyph group -> a fixed letter string, no context rules, no meanings)
is tuned by hill-climbing on one half of a Latin or Italian text (138,572 tokens, the size of their Sarartha text), then scored with
their metric on the other, unseen half and on texts in other languages of the same size, and on a meaningless imitation of the manuscript.
Usage: python3 -I tuned_decoder.py <voynich_v20_corpus.db> <data_dir> <out_dir>"""
import sys, os, re, json, random, sqlite3, unicodedata
from collections import Counter

DB, DATA, OUT = sys.argv[1:4]
con = sqlite3.connect(f'file:{os.path.abspath(DB)}?mode=ro', uri=True)
eva_tokens = [r[0] for r in con.execute('SELECT eva FROM tokens ORDER BY token_id')]
dec_tokens = [r[0] or '' for r in con.execute("SELECT COALESCE(decoded_v20, decoded_v17, decoded_v15, '') FROM tokens ORDER BY token_id")]
N = 138572                                   # size of the Sarartha Sangrahaya text in their test
UNITS = ['cth', 'ckh', 'cph', 'cfh', 'iii', 'ch', 'sh', 'ii', 'ee', 'q', 'o', 'a', 'e', 'y', 'd', 'l', 'r', 's', 'n', 'm', 'k', 't', 'p', 'f',
         'g', 'i', 'x', 'c', 'h', 'v', 'z', 'b', 'u', 'j']
def seg(w):
    out, i = [], 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                out.append(u); i += len(u); break
        else:
            i += 1
    return tuple(out)
def fold(t):
    t = unicodedata.normalize('NFKD', t)
    return ''.join(ch for ch in t if not unicodedata.combining(ch)).lower()
def words(path):
    return re.findall(r'[a-z]+', fold(open(path, encoding='utf-8', errors='ignore').read()))
CAND = [''] + list('abcdefghilmnopqrstuvx') + ['us', 'um', 'is', 'am', 'em', 'er', 'or', 'in', 'en', 'an', 'ar', 'es', 'ti', 'qu', 'ae', 'it',
                                               'at', 're', 'ri', 'ni', 'li', 'te', 'de', 'di', 'la', 'le', 'ne', 'na', 'ta', 'co', 'con', 'per']
types = Counter(eva_tokens)
segd = {w: seg(w) for w in types}
used = sorted({u for s in segd.values() for u in s}, key=lambda u: -sum(types[w] for w, s in segd.items() if u in s))

def decode_counts(mp, tokcount):
    base = Counter()
    for w, c in tokcount.items():
        base[''.join(mp[u] for u in segd.get(w) or seg(w))] += c
    return base
def metric(base, ctrl2):
    long = {k: v for k, v in base.items() if v >= 2 and len(k) >= 4}
    m = [k for k in long if k in ctrl2]
    tt = sum(long.values()) or 1
    return {'query_types': len(long), 'query_tokens': sum(long.values()), 'type_pct': 100 * len(m) / max(1, len(long)),
            'weighted_pct': 100 * sum(long[k] for k in m) / tt, 'matched_tokens': sum(long[k] for k in m),
            'top': sorted(m, key=lambda k: -long[k])[:12]}
def ctrl_set(ws):
    c = Counter(ws); return {k for k, v in c.items() if v >= 2}

MIN_TYPES = 3745          # distinct base forms in their decoding (Team B); a tuned decoder may not merge more than theirs
def score(mp, train_set):
    base = decode_counts(mp, types)
    if len(base) < MIN_TYPES: return -1
    m = metric(base, train_set)
    return m['type_pct'] * m['query_types'] / 100      # matched distinct long forms
def tune(train_set, seed):
    rng = random.Random(seed)
    mp = {u: rng.choice(CAND[1:22]) for u in UNITS}
    while score(mp, train_set) < 0:
        mp = {u: rng.choice(CAND[1:22]) for u in UNITS}
    best = score(mp, train_set)
    for _ in range(8):
        improved = False
        for u in used:
            cur = mp[u]
            for c in CAND:
                if c == cur: continue
                mp[u] = c
                s = score(mp, train_set)
                if s > best:
                    best, cur, improved = s, c, True
            mp[u] = cur
        if not improved: break
    return mp, best

R = {'their_numbers': {'sarartha_type_pct': 14.24, 'sarartha_weighted_pct': 49.77, 'astangahrdaya_type_pct': 2.45,
                       'astangahrdaya_weighted_pct': 8.10, 'ratio': 5.82, 'voynich_long_query_types': 1145, 'voynich_long_query_tokens': 21312}}
langs = ['Latin', 'Italian', 'Spanish', 'French', 'English', 'German']
corp = {l: words(os.path.join(DATA, f'{l}.txt')) for l in langs}
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
fake = [''.join(UNM.get(ch, ch) for ch in w) for w in json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish']]
fake = Counter(fake)
for w in fake:
    if w not in segd: segd[w] = seg(w)
# their own decoded forms scored against the same European texts (prefixes stripped as in their script)
their_base = Counter(re.sub(r'[^a-z]', '', d.split('-', 1)[1] if d.startswith(('q-', 'ch-')) else d) for d in dec_tokens if d)
R['their_decoding_vs_european'] = {l: metric(their_base, ctrl_set(corp[l][N:2 * N])) for l in langs}
for target in ('Latin', 'Italian'):
    train = ctrl_set(corp[target][:N])
    runs = [tune(train, s) for s in (1, 2, 3)]
    mp, sc = max(runs, key=lambda r: r[1])
    base = decode_counts(mp, types)
    res = {'mapping': {u: mp[u] for u in used}, 'decoded_types': len(base), 'train': metric(base, train),
           'held_out_same_language': metric(base, ctrl_set(corp[target][N:2 * N]))}
    for l in langs:
        if l != target:
            res[l] = metric(base, ctrl_set(corp[l][N:2 * N]))
    others = [res[l]['type_pct'] for l in langs if l != target]
    res['ratio_heldout_vs_best_other'] = res['held_out_same_language']['type_pct'] / max(others) if max(others) > 0 else None
    res['meaningless_imitation_vs_heldout'] = metric(decode_counts(mp, fake), ctrl_set(corp[target][N:2 * N]))
    res['restart_scores'] = [r[1] for r in runs]
    R[target] = res
    print(target, json.dumps({k: (v if not isinstance(v, dict) or 'type_pct' not in v else {kk: v[kk] for kk in ('type_pct', 'weighted_pct', 'query_types', 'query_tokens', 'top')}) for k, v in res.items() if k != 'mapping'}, ensure_ascii=False)[:3000])
json.dump(R, open(os.path.join(OUT, 'tuned_decoder.json'), 'w'), ensure_ascii=False, indent=1)
print({l: (round(v['type_pct'], 2), round(v['weighted_pct'], 2)) for l, v in R['their_decoding_vs_european'].items()})
