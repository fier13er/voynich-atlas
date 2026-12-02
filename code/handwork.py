"""A worksheet for enciphering one manuscript page by hand with a reduced table of the chapter 15 cipher (about 500 shapes),
so that the time and the errors of a human clerk can be measured. Writes hand_cipher_worksheet.html (print it to PDF) and
hand_cipher_table.json (used by check_hand.py to count the errors in the finished page).
Usage: python3 -I handwork.py <data_dir> <out_dir> <ext_dir> <ext4_dir> <zl_file> [entries]"""
import sys, os, re, json, random, glob, html
HERE = os.path.dirname(os.path.abspath(__file__))
ENTRIES = int(sys.argv[6]) if len(sys.argv) > 6 else 500
G = {'__name__': 'tests6_lib', '__file__': os.path.join(HERE, 'tests6.py')}
sys.argv = sys.argv[:6] + ['NONE']
src = open(os.path.join(HERE, 'tests6.py')).read()
exec(src[:src.index("# ---------------------------------------------------------------- F")], G)
exec(src[src.index("# ---------------------------------------------------------------- C"):src.index("if 'C' in PARTS:")], G)
exec(open(os.path.join(HERE, 'cipher_build.py')).read(), G)
OUT, EXT = G['OUT'], G['EXT']
txt = open(glob.glob(os.path.join(EXT, 'latlib/isidore/17*'))[0], encoding='utf-8', errors='ignore').read().lower()
words = re.findall(r'[a-z]+', txt)
plain_all = ''.join(words).replace('j', 'i').replace('v', 'u')
make, H, owner, toks = G['build'](plain_all)
vf = G['Counter'](w for _, l in G['paras'] for t in l for w in t)
# keep the most used shapes of each token, in proportion to the token's frequency, about ENTRIES in all
tf = G['Counter'](toks); tot = sum(tf.values())
small = {}
for t, n in tf.most_common():
    k = max(1, round(ENTRIES * n / tot))
    small[t] = sorted(H[t], key=lambda w: -vf[w])[:k]
n_entries = sum(len(v) for v in small.values())
# the page to encipher: about 150 letters of Isidore on mallow (book XVII), cut into one- and two-letter pieces
i = txt.find('malua') if 'malua' in txt else txt.find('malva')
passage = ' '.join(re.findall(r'[a-z]+', txt[i:i + 1200]))[:220]
p = re.sub(r'[^a-z]', '', passage).replace('j', 'i').replace('v', 'u')[:150]
R = random.Random(8); pieces, k = [], 0
while k < len(p):
    n = 2 if R.random() < 0.5 and k + 1 < len(p) and p[k:k + 2] in small else 1
    if p[k:k + n] not in small:
        n = 1
    pieces.append(p[k:k + n]); k += n
json.dump({'table': small, 'pieces': pieces, 'passage': passage}, open(os.path.join(OUT, 'hand_cipher_table.json'), 'w'), indent=1)
E = html.escape
rows = ''.join(f'<tr><td class="t">{E(t)}</td><td>{" &nbsp; ".join(E(w) for w in ws)}</td></tr>' for t, ws in sorted(small.items(), key=lambda x: (len(x[0]), x[0])))
pc = ' &middot; '.join(E(x) for x in pieces)
doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Hand encipherment worksheet</title><style>
@page {{ size: A4; margin: 14mm; }} body {{ font: 10pt/1.4 "DejaVu Serif", serif; }} h1 {{ font-size: 15pt; margin: 0 0 4mm; }}
h2 {{ font-size: 11.5pt; margin: 5mm 0 2mm; }} table {{ border-collapse: collapse; width: 100%; font-size: 8.4pt; }}
td {{ border-bottom: 0.3pt solid #bbb; padding: 1px 3px; vertical-align: top; }} td.t {{ font-weight: bold; width: 9mm; }}
.box {{ border: 0.5pt solid #444; height: 9mm; margin: 1.5mm 0; }} .lines div {{ border-bottom: 0.4pt solid #888; height: 8mm; }}
.cols {{ column-count: 2; column-gap: 6mm; }}</style></head><body>
<h1>Enciphering one page by hand: worksheet</h1>
<p>This sheet tests whether the hand cipher of chapter 15 is practical for a clerk. The table below is a reduced version of the
cipher ({n_entries} shapes instead of several thousand). Encipher the passage piece by piece, write the cipher words in lines of
eight to ten words, and record the time. Then type your page into a text file and run <code>check_hand.py</code>, which counts the errors.</p>
<h2>Rules</h2><ol>
<li>Each piece of the plaintext (one or two letters, already marked below) becomes one cipher word: choose any shape listed for that piece.</li>
<li>Prefer a shape whose first glyph often follows the last glyph of the previous word (for example after a word ending in -y,
a word beginning with q-, ch- or d-). This is the "joining" rule; use your judgement, it is not checked.</li>
<li>First line of a paragraph: about one word in two, replace t by p and k by f (cth by cph, ckh by cfh).</li>
<li>End of a line: about one line in six, end the last word with m (for example -dy becomes -dam).</li></ol>
<h2>The passage (Isidore, Etymologies XVII, on mallow), already cut into pieces</h2>
<p style="font-size:10.5pt">{pc}</p><p>{len(pieces)} pieces = {len(pieces)} cipher words.</p>
<h2>Record</h2><p>Start time: ________ &nbsp; End time: ________ &nbsp; Minutes: ______ &nbsp; Corrections made while writing: ______</p>
<h2>Your page</h2><div class="lines">{"<div></div>" * 14}</div>
<h2 style="break-before: page">The table: plaintext piece and its shapes</h2><div class="cols"><table>{rows}</table></div>
</body></html>'''
open(os.path.join(OUT, 'hand_cipher_worksheet.html'), 'w').write(doc)
print(n_entries, len(pieces), passage[:80])
