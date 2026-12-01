"""The test the Sinhala decipherment invites (chapter 12): apply its published decoded vocabulary to
   (1) the manuscript, (2) a meaningless imitation built from Voynich word statistics, (3) the manuscript with words shuffled.
If the vocabulary "glosses" the meaningless text almost as well, the gloss rate is not evidence of a reading.
Place the vocabulary file (TSV from the author's Zenodo record, first column = EVA word) in the data folder.
Usage: python3 -I sinhala_test.py <data_dir> <out_dir> <vocabulary.tsv>"""
import sys, os, re, json, csv, random
from collections import defaultdict
DATA, OUT, TSV = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
toks = []
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        toks += [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
fake = [''.join(UNM.get(c, c) for c in w) for w in json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish']]
vocab = {}
for row in csv.reader(open(TSV, encoding='utf-8'), delimiter='\t'):
    if row and re.fullmatch(r'[a-z]+', row[0].strip()):
        vocab[row[0].strip()] = row[1:] if len(row) > 1 else []
def rate(ws):
    return sum(1 for w in ws if w in vocab) / max(1, len(ws))
sh = toks[:]; random.Random(1).shuffle(sh)
res = {'vocabulary_entries': len(vocab), 'manuscript': rate(toks), 'meaningless_imitation': rate(fake), 'shuffled': rate(sh)}
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(OUT, 'sinhala_test.json'), 'w'), indent=1)
