"""Merge the shards of lab2.py, score every frozen key again with one rule per model, and decode one whole page
of the held-out half with the best key of each model (to show what the "best reading" actually looks like).
Usage: python3 -I lab2_merge.py <data_dir> <out_dir> <ext_dir> <ext4_dir>"""
import sys, os, json, glob, re
from collections import Counter, defaultdict
sys.argv = [sys.argv[0]] + sys.argv[1:5] + ['1', '1000', '999']
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'lab2.py'), encoding='utf-8').read().split("if __name__ == '__main__':")[0]
G = {'__file__': os.path.join(HERE, 'lab2.py'), '__name__': 'lab2'}
exec(src, G)
OUT = sys.argv[2]
shards = sorted(glob.glob(os.path.join(OUT, 'lab2_[0-9].json')))
rows, controls = [], []
for fp in shards:
    d = json.load(open(fp))
    rows += d['rows']; controls += d['controls']
MINLEN = {'verbose': 3, 'syllable': 3, 'abjad': 2, 'nulls': 3}
words = dict(G['load_langs']())
os.environ['NEXTRA'] = '150'
words.update({n.lstrip('+'): w for n, w in G['load_langs']()})
B, Fk = G['B'], G['Fk']
by_lang = defaultdict(list)
for r in rows:
    r['lang'] = r['lang'].lstrip('+')
    by_lang[r['lang']].append(r)
import gc
for nm, rs in by_lang.items():          # one language at a time: keeping many language models in memory at once is too heavy
    if nm not in words:
        continue
    for ab in (False, True):
        sub = [r for r in rs if (r['model'] == 'abjad') == ab]
        if not sub:
            continue
        L = G['Lang'](nm, words[nm], abjad=ab)
        for r in sub:
            inv = G['inv_for'](r['model'], G['A'])
            r['B'] = G['evaluate'](G['decode'](B, r['key'], inv), L, MINLEN[r['model']])
            r['fake'] = G['evaluate'](G['decode'](Fk, r['key'], inv), L, MINLEN[r['model']])
        del L; gc.collect()
def lang(nm, model):
    return G['Lang'](nm, words[nm], abjad=(model == 'abjad'))
summary = {}
for m in G['MODELS']:
    rm = [r for r in rows if r['model'] == m]
    if not rm:
        continue
    wb = sorted(r['B']['best_window'] for r in rm); wf = sorted(r['fake']['best_window'] for r in rm)
    best = max(rm, key=lambda r: r['B']['best_window'])
    ctrl = [c for c in controls if c['model'] == m]
    summary[m] = {'n': len(rm), 'languages': len({r['lang'] for r in rm}), 'B_max': wb[-1], 'B_p99': wb[int(0.99 * (len(wb) - 1))],
                  'fake_max': wf[-1], 'B_beats_fake': sum(1 for r in rm if r['B']['best_window'] > r['fake']['best_window']) / len(rm),
                  'best_lang': best['lang'], 'best_sample': best['sample_B'][:14], 'best_source': best['source_B'][:14],
                  'controls': [{'lang': c['lang'], 'window': c['B']['best_window'], 'strict': c['B']['strict'], 'sample': c['sample'][:14]} for c in ctrl]}
    # one whole page of the held-out half, read with the best key of this model
    inv = G['inv_for'](m, G['A'])
    page = max(G['PAGE_B'], key=lambda f: len(G['pages'][f]) if 150 <= len(G['pages'][f]) <= 400 else 0)
    toks = G['keep'](G['pages'][page])
    dec = G['decode'](toks, best['key'], inv)
    L = lang(best['lang'], m)
    summary[m]['page'] = {'folio': page, 'eva': toks[:60], 'decoded': dec[:60], 'known': sum(1 for d in dec if d in L.vocab and len(d) >= MINLEN[m]) / max(1, len(dec))}
    print(m, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in summary[m].items() if k not in ('controls', 'best_sample', 'best_source', 'page')},
          [round(c['window'], 3) for c in summary[m]['controls']], flush=True)
json.dump({'summary': summary, 'n_hypotheses': len(rows), 'n_languages': len({r['lang'] for r in rows}),
           'rows': [{k: r[k] for k in ('lang', 'model', 'seed', 'train_score', 'B', 'fake')} for r in rows]},
          open(os.path.join(OUT, 'lab2.json'), 'w'), ensure_ascii=False)
print('saved', len(rows))
