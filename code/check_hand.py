"""Counts the errors in a page enciphered by hand with hand_cipher_worksheet.html.
Every cipher word must be a shape listed for its plaintext piece (after undoing the p/f and m conventions of chapter 15).
Usage: python3 -I check_hand.py <hand_cipher_table.json> <your_page.txt>"""
import sys, json, re
T = json.load(open(sys.argv[1])); words = re.findall(r'[a-z]+', open(sys.argv[2]).read().lower())
owner = {}
for t, ws in T['table'].items():
    for w in ws:
        owner.setdefault(w, set()).add(t)
UNPF = [('cph', 'cth'), ('cfh', 'ckh'), ('p', 't'), ('f', 'k')]
def variants(w):
    out = {w}
    for a, b in UNPF:
        out |= {v.replace(a, b) for v in list(out)}
    if w.endswith('m'):
        for v in list(out):
            out |= {v[:-1] + e for e in ('n', 'r', 'l', 'y')} | {v[:-2] + 'y'} | {v[:-1]}
    return out
errs = []
for k, (w, piece) in enumerate(zip(words, T['pieces'])):
    if not any(piece in owner.get(v, ()) for v in variants(w)):
        errs.append((k + 1, w, piece))
missing = max(0, len(T['pieces']) - len(words))
print(f'words: {len(words)} of {len(T["pieces"])}; wrong shape: {len(errs)}; missing: {missing}')
for k, w, p in errs[:30]:
    print(f'  word {k}: "{w}" is not a shape of "{p}"')
