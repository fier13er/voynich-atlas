"""Additional tests requested in review (first edition, 2026):
 A. The line test on Latin manuscripts with their ORIGINAL line breaks (CREMMA Medieval LAT ground truth, ALTO XML,
    12th-16th c.), not on lines we cut ourselves; plus line-edge behaviour (first/last glyph, abbreviations at line end).
 B. Robustness of the anagram ("scrambled letters") test for Arabic and Hebrew: several solver seeds, several
    meaningless texts, a two-proportion test, and a word-length control.
 C. Word-order information of meaningless Voynich-like texts, for the list-versus-prose figure.
Usage: python3 -I tests4.py <data_dir> <out_dir> <ext_dir> <bible_xml_dir> [A|B|C ...]"""
import sys, os, re, json, math, random, glob, unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT, EXT, BIBLES = sys.argv[1:5]
PARTS = set(sys.argv[5:]) or {'A', 'B', 'C'}
R = random.Random(7)
RES_PATH = os.path.join(OUT, 'tests4.json')
res = json.load(open(RES_PATH)) if os.path.exists(RES_PATH) else {}

def mi(pairs):
    n = len(pairs); a = Counter(x for x, _ in pairs); b = Counter(y for _, y in pairs); c = Counter(pairs)
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items())
def mi_corrected(pairs, reps=20):
    xs = [x for x, _ in pairs]; ys = [y for _, y in pairs]; base = 0
    for _ in range(reps):
        y2 = ys[:]; R.shuffle(y2); base += mi(list(zip(xs, y2))) / reps
    return mi(pairs) - base
def kl(p, q):
    tp, tq = sum(p.values()), sum(q.values())
    return sum(v / tp * math.log2((v / tp) / ((q.get(k, 0) + 0.5) / (tq + 0.5 * len(p)))) for k, v in p.items())

# ---------------------------------------------------------------- A. Latin manuscripts, original lines
if 'A' in PARTS:
    NS = '{http://www.loc.gov/standards/alto/ns-v4#}'
    KEEP_SYM = set('⁊ꝯꝰꝫꝭꝝꝛꝑꝓꝗꝙꝟ')
    def norm_line(s):
        """-> list of (word, abbreviated?) ; combining marks and special abbreviation letters flag an abbreviation."""
        out = []
        for raw in s.split():
            d = unicodedata.normalize('NFD', raw.lower())
            ab = any(unicodedata.category(c) == 'Mn' for c in d) or any(c in KEEP_SYM for c in d)
            w = ''.join(c for c in d if (unicodedata.category(c).startswith('L') and c.isalpha()) or c in KEEP_SYM)
            if w:
                out.append((w, ab))
        return out
    mss = {}
    for d in sorted(glob.glob(os.path.join(EXT, 'cremma/data/*'))):
        blocks_all = []
        xs = sorted(glob.glob(os.path.join(d, '*.chocomufin.xml'))) or sorted(glob.glob(os.path.join(d, '*.xml')))
        for x in xs:
            root = ET.parse(x).getroot()
            tags = {t.get('ID'): t.get('LABEL') for t in root.iter(NS + 'OtherTag')}
            for b in root.iter(NS + 'TextBlock'):
                if tags.get(b.get('TAGREFS'), 'MainZone') != 'MainZone':
                    continue
                lines = []
                for tl in b.iter(NS + 'TextLine'):
                    if tags.get(tl.get('TAGREFS'), 'DefaultLine') != 'DefaultLine':
                        lines.append(None); continue
                    s = ' '.join(st.get('CONTENT', '') for st in tl.iter(NS + 'String'))
                    lines.append(norm_line(s))
                blocks_all.append(lines)
        mss[os.path.basename(d)] = blocks_all
    tokfreq = Counter(w for bl in mss.values() for b in bl for t in b if t for w, _ in t[1:-1])
    def is_split(t1, t2):
        """A line break that cuts a word: the two fragments joined form a word seen whole elsewhere in the corpus,
        and are not both common words on their own."""
        a, b = t1[-1][0], t2[0][0]
        return tokfreq[a + b] >= 2 and min(tokfreq[a], tokfreq[b]) < tokfreq[a + b]
    def latin_line_test(blocks_list):
        within, across, across_whole = [], [], []
        n_split = 0
        first_g, other_g, last_g, oth_last = Counter(), Counter(), Counter(), Counter()
        ab_end = ab_else = n_end = n_else = 0
        for lines in blocks_list:
            for t in lines:
                if not t:
                    continue
                within += [(a[0][-1], b[0][0]) for a, b in zip(t, t[1:])]
                first_g[t[0][0][0]] += 1; last_g[t[-1][0][-1]] += 1
                for w, ab in t[1:]: other_g[w[0]] += 1
                for w, ab in t[:-1]:
                    oth_last[w[-1]] += 1; ab_else += ab; n_else += 1
                ab_end += t[-1][1]; n_end += 1
            for t1, t2 in zip(lines, lines[1:]):
                if t1 and t2:
                    across.append((t1[-1][0][-1], t2[0][0][0]))
                    if is_split(t1, t2):
                        n_split += 1
                    else:
                        across_whole.append((t1[-1][0][-1], t2[0][0][0]))
        k = min(len(within), len(across))
        if k < 200:
            return None
        ws = R.sample(within, k)
        kw = min(len(within), len(across_whole))
        return {'within': mi_corrected(ws), 'across': mi_corrected(across), 'n_across': len(across), 'n_lines': n_end,
                'across_whole': mi_corrected(across_whole), 'within_k2': mi_corrected(R.sample(within, kw)), 'split_share': n_split / max(len(across), 1),
                'start_kl': kl(first_g, other_g), 'end_kl': kl(last_g, oth_last),
                'abbr_line_end': ab_end / max(n_end, 1), 'abbr_elsewhere': ab_else / max(n_else, 1)}
    per = {}
    for name, bl in mss.items():
        r = latin_line_test(bl)
        if r:
            per[name] = r
            print(f'{name:28s} lines {r["n_lines"]:5d}  within {r["within"]:.3f}  across {r["across"]:.3f}  '
                  f'whole {r["across_whole"]:.3f} split {100*r["split_share"]:.0f}%  start_kl {r["start_kl"]:.2f} end_kl {r["end_kl"]:.2f}  abbr end {100*r["abbr_line_end"]:.0f}% else {100*r["abbr_elsewhere"]:.0f}%')
    pooled = latin_line_test([b for bl in mss.values() for b in bl])
    # bootstrap over manuscripts for the across/within ratio
    names = list(per); ratios = sorted(per[n]['across'] / per[n]['within'] for n in names)
    res['latin_mss_lines'] = {'pooled': pooled, 'per_ms': per, 'n_mss': len(per), 'n_mss_all': sum(1 for bl in mss.values() if any(any(t for t in b) for b in bl)),
                              'ratio_min': ratios[0], 'ratio_median': ratios[len(ratios) // 2], 'ratio_max': ratios[-1],
                              'source': 'HTR-United/CREMMA-Medieval-LAT (ALTO ground truth, 12th-16th c.)'}
    # stability of the pooled ratio across/within: 200 random halves of the text blocks
    allb = [b for bl in mss.values() for b in bl]
    def pairs_of(blocks):
        w, a = [], []
        for lines in blocks:
            for t in lines:
                if t: w += [(x[0][-1], y[0][0]) for x, y in zip(t, t[1:])]
            for t1, t2 in zip(lines, lines[1:]):
                if t1 and t2 and not is_split(t1, t2): a.append((t1[-1][0][-1], t2[0][0][0]))
        return w, a
    boots = []
    for _ in range(200):
        smp = R.sample(allb, len(allb) // 2)   # half-samples without replacement (duplicated pairs would inflate MI)
        w, a = pairs_of(smp)
        k = min(len(w), len(a)); wi = mi_corrected(R.sample(w, k), 5); ac = mi_corrected(a, 5)
        boots.append((wi, ac))
    rr = sorted(a / w for w, a in boots if w > 0)
    pooled['ratio_whole'] = pooled['across_whole'] / pooled['within_k2']
    pooled['ratio_ci'] = [rr[int(.025 * len(rr))], rr[int(.975 * len(rr))]]
    print('pooled', pooled)
    print('across/within ratio over manuscripts: min %.2f median %.2f max %.2f' % (ratios[0], ratios[len(ratios) // 2], ratios[-1]))
    json.dump(res, open(RES_PATH, 'w'), indent=1)

# ---------------------------------------------------------------- B. anagram test robustness
if 'B' in PARTS:
    sys.path.insert(0, HERE)
    import all_languages as AL
    src = open(os.path.join(HERE, 'anagram_test.py')).read()
    ns = {}
    exec(src.split('AL.init()')[0].split('DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]')[1], {'__builtins__': __builtins__}, ns)
    exec('import numpy as np, math, random\nfrom collections import Counter\n' + src.split('import numpy as np, math')[1].split('AL.init()')[0], ns)
    pair_model, solve_bag, srt = ns['pair_model'], ns['solve_bag'], (lambda w: ''.join(sorted(w)))
    AL.init()
    vall = AL.VW
    out_b = {}
    for L in ['Arabic', 'Hebrew']:
        verses = AL.load_bible(os.path.join(BIBLES, L + '.xml'))
        rs = random.Random(3); order = list(range(len(verses))); rs.shuffle(order); cut = int(0.8 * len(order))
        train = [w for i in order[:cut] for w in verses[i]]
        letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
        L2, L1 = pair_model(train, letters); vocab = {srt(w) for w in train}
        def run(words, seed):
            m, syms = solve_bag(words, L2, L1, seed=seed)
            mp = {s: letters[m[i]] for i, s in enumerate(syms)}
            dec = [srt(''.join(mp[c] for c in w)) for w in words]
            hits = [len(w) >= 3 and w in vocab for w in dec]
            n3 = sum(len(w) >= 3 for w in dec)
            bylen = defaultdict(lambda: [0, 0])
            for w, h in zip(dec, hits):
                if len(w) >= 3:
                    bylen[min(len(w), 9)][0] += h; bylen[min(len(w), 9)][1] += 1
            return sum(hits) / max(n3, 1), n3, {k: v for k, v in bylen.items()}
        voy = [run(AL.VW, s) for s in (0, 1, 2)]
        gibs = [run(AL.markov_gibberish(AL.interleave(AL.VW) if False else AL.VW, AL.N, seed=g), 0) for g in (5, 21, 37, 53)]
        # word-length control: gibberish hit rates re-weighted to the Voynich length distribution
        vlen = Counter();
        for k, (h, n) in voy[0][2].items(): vlen[k] += n
        tot = sum(vlen.values())
        def reweight(bylen):
            return sum(vlen[k] / tot * (bylen[k][0] / bylen[k][1] if bylen.get(k) and bylen[k][1] else 0) for k in vlen)
        vr = [v[0] for v in voy]; gr = [g[0] for g in gibs]; gw = [reweight(g[2]) for g in gibs]
        # two-proportion z-test, best Voynich run vs best gibberish run (as in the figure)
        p1, n1 = voy[0][0], voy[0][1]; p2, n2 = gibs[0][0], gibs[0][1]
        pp = (p1 * n1 + p2 * n2) / (n1 + n2); z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
        out_b[L] = {'voynich_runs': vr, 'gibberish_runs': gr, 'gibberish_len_matched': gw, 'z_first': z, 'n_voy': n1, 'n_gib': n2,
                    'voy_len_dist': {k: vlen[k] / tot for k in sorted(vlen)},
                    'gib_len_dist': {k: gibs[0][2][k][1] / sum(v[1] for v in gibs[0][2].values()) for k in sorted(gibs[0][2])}}
        print(L, 'voynich', [round(x, 3) for x in vr], 'gibberish', [round(x, 3) for x in gr], 'len-matched', [round(x, 3) for x in gw], 'z', round(z, 1), flush=True)
    res['anagram_robust'] = out_b
    json.dump(res, open(RES_PATH, 'w'), indent=1)

# ---------------------------------------------------------------- C. word order of meaningless texts
if 'C' in PARTS:
    T3 = json.load(open(os.path.join(OUT, 'tests3.json')))
    NTOK = T3['list_vs_prose']['ntok']
    def order_info(tokens, top=300, reps=5):
        voc = {w for w, _ in sorted(Counter(tokens).items(), key=lambda kv: (-kv[1], kv[0]))[:top]}
        seq = [w if w in voc else '<o>' for w in tokens]
        def m(s):
            pairs = Counter(zip(s, s[1:])); a = Counter(s[:-1]); b = Counter(s[1:]); n = len(s) - 1
            return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in pairs.items())
        base = 0
        for _ in range(reps):
            t = seq[:]; R.shuffle(t); base += m(t) / reps
        return m(seq) - base
    def windows(toks):
        return [toks[i:i + NTOK] for i in range(0, len(toks) - NTOK + 1, max(NTOK, (len(toks) - NTOK) // 4 or NTOK))][:5]
    sys.argv = [sys.argv[0], DATA, BIBLES, OUT]
    bsrc = open(os.path.join(HERE, 'best_fake.py')).read().split("if __name__ == '__main__':")[0]
    g = {'__file__': os.path.join(HERE, 'best_fake.py'), '__name__': 'bf'}
    exec(bsrc, g)
    BF = json.load(open(os.path.join(OUT, 'best_fake.json')))
    fake_sc = g['gen'](BF['best']['params'], seed=0)
    import all_languages as AL
    fake_mk = AL.markov_gibberish(g['V'], len(g['V']), seed=31)
    json.dump({'Fake: self-citation': fake_sc, 'Fake: Markov gibberish': fake_mk}, open(os.path.join(OUT, 'fake_texts.json'), 'w'))
    out_c = {}
    for name, toks in [('self-citation fake', fake_sc), ('Markov gibberish', fake_mk)]:
        oi = [order_info(w) for w in windows(toks)]
        out_c[name] = {'order_info': [min(oi), sum(oi) / len(oi), max(oi)], 'windows': len(oi),
                       'adjacent_repeat_pct': sum(1 for a, b in zip(toks, toks[1:]) if a == b) / len(toks) * 100}
        print(name, out_c[name])
    res['fake_order'] = out_c
    json.dump(res, open(RES_PATH, 'w'), indent=1)
