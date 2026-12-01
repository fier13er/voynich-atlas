"""An open yardstick for proposed Voynich solutions.
Give it a full key and a dictionary; it reads the manuscript with that key and reports, side by side:
  - the half of the manuscript the key was (presumably) not built on  (pages alternating: even = half A, odd = half B)
  - a meaningless imitation made from Voynich word statistics (no message at all)
  - half B with its words shuffled (same words, no sentences)
A real reading should give many real words AND many real word pairs on half B, clearly more than on the imitation,
and its word pairs should collapse when the words are shuffled. The result is appended to a leaderboard.

solution.json:
  {"name": "...", "author": "...", "unit": "eva" | "word",
   "key": {"qo": "ca", "k": "t", ...}            (unit eva: EVA letters or groups -> plaintext, longest match first)
          {"daiin": "dies", ...}                (unit word: whole Voynich words -> plaintext words)
   "language": "Latin",                          (one of the texts in data/, used for words and word pairs) or
   "dictionary": "words.txt", "corpus": "text.txt"   (your own word list, and a running text for word pairs)}
Usage: python3 -I benchmark.py <data_dir> <out_dir> <solution.json> [leaderboard.csv]"""
import sys, os, re, json, random, csv, unicodedata
from collections import Counter, defaultdict
DATA, OUT, SOL = sys.argv[1:4]
BOARD = sys.argv[4] if len(sys.argv) > 4 else os.path.join(OUT, 'leaderboard.csv')
HERE = os.path.dirname(os.path.abspath(__file__))
VA = {}
exec(open(os.path.join(HERE, 'voynich_analysis.py')).read().split('# ---------------------------------------------------------------- run')[0], VA)
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
pages = defaultdict(list)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if m and m.group(4) == 'P':
        pages[m.group(1)] += [t for t in VA['clean_voynich'](m.group(6)) if VA['valid'](t)]
order = sorted(pages)
A = [w for i, f in enumerate(order) if i % 2 == 0 for w in pages[f]]
B = [w for i, f in enumerate(order) if i % 2 == 1 for w in pages[f]]
fk = json.load(open(os.path.join(OUT, 'fake_texts.json')))['Fake: Markov gibberish']
# fake_texts.json stores merged glyphs; turn them back into EVA so that any key applies to them
UNM = {'T': 'cth', 'K': 'ckh', 'P': 'cph', 'F': 'cfh', 'C': 'ch', 'S': 'sh', 'M': 'iii', 'N': 'ii'}
Fk = [''.join(UNM.get(c, c) for c in w) for w in fk][:len(B)]
R = random.Random(3)
Bs = B[:]; R.shuffle(Bs)

sol = json.load(open(SOL, encoding='utf-8'))
def words_of(text):
    text = unicodedata.normalize('NFC', text.lower())
    return re.findall(r'[^\W\d_]+', text)
if sol.get('language'):
    ws = words_of(open(os.path.join(DATA, sol['language'] + '.txt'), encoding='utf-8').read())
    vocab, corpus = set(ws), ws
else:
    vocab = set(w.strip().lower() for w in open(sol['dictionary'], encoding='utf-8') if w.strip())
    corpus = words_of(open(sol['corpus'], encoding='utf-8').read()) if sol.get('corpus') else []
pairs = set(zip(corpus, corpus[1:]))
key = {k: v for k, v in sol['key'].items()}
groups = sorted(key, key=len, reverse=True)
def decode(w):
    if sol.get('unit') == 'word':
        return key.get(w, '?')
    out, i = '', 0
    while i < len(w):
        for g in groups:
            if w.startswith(g, i):
                out += key[g]; i += len(g); break
        else:
            out += '?'; i += 1
    return out
def score(tokens):
    d = [decode(w) for w in tokens]
    n = len(d) or 1
    known = sum(1 for x in d if x in vocab and len(x) >= 2) / n
    kp = sum(1 for a, b in zip(d, d[1:]) if (a, b) in pairs) / max(1, n - 1)
    best = 0
    for i in range(0, max(1, len(d) - 100), 10):
        win = d[i:i + 100]
        kw = sum(1 for x in win if x in vocab and len(x) >= 2) / 100
        kq = sum(1 for a, b in zip(win, win[1:]) if (a, b) in pairs) / 99
        best = max(best, min(kw, 2 * kq))
    return {'known_words': round(known, 3), 'known_pairs': round(kp, 3), 'best_100_window': round(best, 3), 'sample': ' '.join(d[:20])}
res = {'name': sol.get('name', '?'), 'author': sol.get('author', '?'), 'half_A': score(A), 'half_B': score(B),
       'meaningless_imitation': score(Fk), 'half_B_shuffled': score(Bs)}
b, f_, s_ = res['half_B'], res['meaningless_imitation'], res['half_B_shuffled']
res['verdict'] = ('reads connected text' if b['best_100_window'] >= 0.6 and b['best_100_window'] >= 2 * max(f_['best_100_window'], 0.05)
                  and b['known_pairs'] >= 2 * max(s_['known_pairs'], 0.005) else 'no connected text beyond what meaningless text gives')
print(json.dumps(res, ensure_ascii=False, indent=1))
new = not os.path.exists(BOARD)
with open(BOARD, 'a', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(['name', 'author', 'B_words', 'B_pairs', 'B_window', 'fake_window', 'B_shuffled_pairs', 'verdict'])
    w.writerow([res['name'], res['author'], b['known_words'], b['known_pairs'], b['best_100_window'], f_['best_100_window'], s_['known_pairs'], res['verdict']])
