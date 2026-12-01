"""
Run the merged-symbol decoder (hmm_decoder.py) on many languages, ancient and modern.
Usage: python3 hmm_run.py <data_dir> <bible_xml_dir> <out_dir>
For each language: validation (real text, merged-symbol encrypted by us), Voynich,
and meaningless Voynich-like gibberish - all through exactly the same decoder.
"""
import sys, os, json, random
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import all_languages as AL, merged_symbols as MS, hmm_decoder as H

DATA, BIBLES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LANGS = ['Latin', 'Greek', 'Coptic-NT', 'Syriac-NT', 'Hebrew', 'Arabic', 'Farsi', 'Turkish',
         'Italian', 'German', 'Czech', 'Hungarian']
ITERS, RESTARTS = 80, 12
VW = GIB = None

def init():
    global VW, GIB
    vall = AL.voynich_words()
    VW = AL.interleave(vall)[:AL.N]
    GIB = AL.markov_gibberish(vall, AL.N, seed=41)

def run(lang):
    verses = AL.load_bible(os.path.join(BIBLES, lang + '.xml'))
    rs = random.Random(3); order = list(range(len(verses))); rs.shuffle(order); cut = int(0.8 * len(order))
    train = [w for i in order[:cut] for w in verses[i]]
    held = [w for i in order[cut:] for w in verses[i]][:AL.N]
    letters = [c for c, _ in Counter(c for w in train for c in w).most_common()]
    held = [w for w in held if all(c in set(letters) for c in w)]
    LMT = H.letter_bigram(train, letters); vocab = set(train)
    out = dict(language=lang, alphabet=len(letters))
    for tag, words in [('validation', MS.verbose_encrypt(held)), ('voynich', VW), ('gibberish', GIB)]:
        ci = H.Cipher(words)
        ll, E = H.em(ci, LMT, iters=ITERS, restarts=RESTARTS, seed=7)
        dec, vit = H.decode_tokens(ci, LMT, E, letters)
        out[f'{tag}_rate'] = AL.word_rate(dec, vocab)
        out[f'{tag}_ll_per_glyph'] = ll / sum(len(w) for w in ci.tokens)
        if tag == 'voynich':
            out['voynich_sample'] = ' '.join(dec[:14])
            # which glyph groups the decoder treated as single letters
            seg = Counter()
            for w in ci.tokens[:5000]:
                seq, segs = vit[w]
                i = 0
                for s in segs:
                    if s == 2:
                        seg[w[i:i + 2]] += 1
                    i += s
            out['voynich_pairs'] = seg.most_common(10)
            out['voynich_top'] = Counter(dec).most_common(10)
    print(f"{lang:12s} A={len(letters):3d}  valid {100*out['validation_rate']:5.1f}%  "
          f"voynich {100*out['voynich_rate']:5.1f}%  gibberish {100*out['gibberish_rate']:5.1f}%  "
          f"pairs {out['voynich_pairs'][:5]}", flush=True)
    return out

if __name__ == '__main__':
    with Pool(2, initializer=init) as pool:
        res = pool.map(run, LANGS, chunksize=1)
    json.dump(res, open(os.path.join(OUT, 'hmm_results.json'), 'w'), ensure_ascii=False, indent=1)
    print('done')
