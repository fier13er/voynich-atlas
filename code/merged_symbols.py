"""
Merged-symbol ("verbose cipher") test: maybe one real letter = a GROUP of Voynich glyphs
(e.g. 'qo', 'aiin', 'dy'). The computer learns which glyphs belong together (byte-pair
merging, purely from frequency), then the codebreaker maps every group to a letter of
each language.
Usage: python3 merged_symbols.py <data_dir> <bible_xml_dir> <out_dir>

Fairness, per language:
  validation : real text, encrypted with a verbose cipher (some letters = 1 symbol,
               others = 2 symbols), run through the SAME pipeline -> must be cracked
  voynich    : Voynich through the pipeline
  gibberish  : meaningless Voynich-like text through the pipeline (chance level)
Each is tried with 10 and 20 merges; the best result of each is kept.
"""
import sys, os, json, random, glob
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL

DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MERGES = (10, 20)
N = AL.N

def merge_word(w, a, b):
    out, i = [], 0
    while i < len(w):
        if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
            out.append(a + b); i += 2
        else:
            out.append(w[i]); i += 1
    return tuple(out)

def learn_bpe(words, merges):
    vocab = Counter(tuple(w) for w in words)
    rules = []
    for _ in range(merges):
        pairs = Counter()
        for w, c in vocab.items():
            for a, b in zip(w, w[1:]):
                pairs[(a, b)] += c
        if not pairs:
            break
        (a, b), _ = pairs.most_common(1)[0]
        rules.append((a, b))
        vocab = Counter({merge_word(w, a, b): c for w, c in vocab.items()})
    return rules

def apply_bpe(words, rules):
    segs = []
    for w in words:
        t = tuple(w)
        for a, b in rules:
            t = merge_word(t, a, b)
        segs.append(t)
    units = sorted({u for s in segs for u in s})
    code = {u: chr(0x4E00 + i) for i, u in enumerate(units)}
    return [''.join(code[u] for u in s) for s in segs], code

def verbose_encrypt(words, seed=13):
    rs = random.Random(seed)
    letters = sorted(set(''.join(words)))
    syms = [chr(0x41 + i) for i in range(20)]
    singles, prefixes = syms[:10], syms[10:]
    doubles = [p + s for p in prefixes for s in syms]
    rs.shuffle(letters); rs.shuffle(doubles)
    key = {}
    for i, c in enumerate(letters):
        key[c] = singles[i] if i < len(singles) else doubles[i - len(singles)]
    return [''.join(key[c] for c in w) for w in words]

def pipeline(train_words, test_words, LM, letters, freq_order, vocab, merges):
    rules = learn_bpe(train_words, merges)
    enc_words, code = apply_bpe(test_words, rules)
    m, syms, enc, bpc = AL.solve(enc_words, LM, freq_order)
    dec = [''.join(letters[m[x] - 1] for x in e) for e in enc]
    return AL.word_rate(dec, vocab), dec, len(code), rules

VALL = GIB_ALL = VW = GIB = None
def init():
    global VALL, GIB_ALL, VW, GIB
    AL.init()
    VALL = AL.voynich_words()
    VW = AL.VW
    GIB_ALL = AL.markov_gibberish(VALL, len(VALL), seed=21)
    GIB = GIB_ALL[:N]

def run(path):
    name = os.path.basename(path)[:-4]
    try:
        verses = AL.load_bible(path)
        rs = random.Random(3)
        order = list(range(len(verses))); rs.shuffle(order)
        cut = int(0.8 * len(order))
        train = [w for i in order[:cut] for w in verses[i]]
        held = [w for i in order[cut:] for w in verses[i]][:N]
        letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
        held = [w for w in held if all(c in set(letters) for c in w)]
        LM, idx = AL.build_lm(train, letters)
        vocab = set(train)
        fo = [idx[c] for c in letters]
        ct = verbose_encrypt(held)
        out = dict(language=name, alphabet=len(letters))
        for tag, tr, te in [('validation', ct, ct), ('voynich', VALL, VW), ('gibberish', GIB_ALL, GIB)]:
            best = (-1, None, None)
            for M in MERGES:
                rate, dec, U, rules = pipeline(tr, te, LM, letters, fo, vocab, M)
                if rate > best[0]:
                    best = (rate, M, dec)
            out[f'{tag}_rate'] = best[0]; out[f'{tag}_merges'] = best[1]
            if tag == 'voynich':
                out['voynich_sample'] = ' '.join(best[2][:12])
        print(f"{name:24s} A={len(letters):3d} valid {100*out['validation_rate']:5.1f}%  "
              f"voynich {100*out['voynich_rate']:5.1f}%  gibberish {100*out['gibberish_rate']:5.1f}%", flush=True)
        return out
    except Exception as e:
        print('FAILED', name, repr(e), flush=True)
        return dict(language=name, error=repr(e))

if __name__ == '__main__':
    prev = json.load(open(os.path.join(OUT, 'all_languages.json')))['languages']
    keep = {x['language'] for x in prev if x.get('validation_rate', 0) >= 0.8}
    files = sorted(p for p in glob.glob(os.path.join(BIBLES, '*.xml')) if os.path.basename(p)[:-4] in keep)
    init()
    for M in MERGES:
        print(f'Voynich units learned with {M} merges:',
              [a + b for a, b in learn_bpe(VALL, M)], flush=True)
    with Pool(2, initializer=init) as pool:
        res = pool.map(run, files, chunksize=1)
    json.dump(res, open(os.path.join(OUT, 'merged_symbols.json'), 'w'), ensure_ascii=False, indent=1)
    print('done', len(res))
