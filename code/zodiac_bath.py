"""Do the labels of the barrel signs (Pisces, Aries, Taurus) share vocabulary with the bathing (biological) section more than
the labels of the other signs do? For every label word: does it occur in the running text of the biological section, and of the
other sections? Statistic: difference between the two groups of signs in the share of labels found in the biological text,
against labels permuted between the groups. Usage: python3 -I zodiac_bath.py <data_dir> <out_dir>"""
import sys, os, re, json, random
from collections import Counter, defaultdict
D, OUT = sys.argv[1:3]
sec = {}; text = defaultdict(Counter); labels = defaultdict(list)
BARREL = {'f70v2', 'f70v1', 'f71r', 'f71v', 'f72r1'}
ZOD = BARREL | {'f72r2', 'f72r3', 'f72v3', 'f72v2', 'f72v1', 'f73r', 'f73v'}
for ln in open(os.path.join(D, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = re.match(r'^<(f\w+)>\s+<!.*\$I=(\w)', ln)
    if m: sec[m.group(1)] = m.group(2); continue
    m = re.match(r'^<(f\w+)\.[^,]+,[@+*=&~](\w)\w*;H>\s*(.*)$', ln.rstrip('\n'))
    if not m: continue
    f, typ, t = m.groups(); t = re.sub(r'\{[^}]*\}|<[^>]*>|[!%*?]', '', t)
    ws = [w for w in re.split(r'[.,\s=\-]+', t) if re.fullmatch(r'[a-z]+', w)]
    if f in ZOD and typ == 'L':
        labels[f] += ws
    elif typ == 'P':
        text[sec.get(f, '?')].update(ws)
def found(w, s):
    return text[s][w] > 0
res = {'sections': {k: sum(v.values()) for k, v in text.items()}}
bar = [w for f in BARREL for w in labels[f]]; oth = [w for f in ZOD - BARREL for w in labels[f]]
R = random.Random(3)
for s in ('B', 'H', 'S'):
    share = lambda g: sum(found(w, s) for w in g) / len(g)
    obs = share(bar) - share(oth); pool = bar + oth; nb = len(bar); null = []
    for _ in range(20000):
        R.shuffle(pool); null.append(share(pool[:nb]) - share(pool[nb:]))
    res[s] = {'barrel': round(share(bar), 3), 'other': round(share(oth), 3), 'p_greater': sum(x >= obs for x in null) / len(null)}
json.dump(res, open(os.path.join(OUT, 'zodiac_bath.json'), 'w'), indent=1)
print(res)
# control: the barrel signs favour labels beginning ot-; permute within initial classes (ok / ot / other)
def cls(w): return 'ok' if w.startswith('ok') else 'ot' if w.startswith('ot') else 'x'
for s in ('B',):
    share = lambda g: sum(found(w, s) for w in g) / len(g)
    obs = share(bar) - share(oth)
    items = [(w, 1) for w in bar] + [(w, 0) for w in oth]
    bycls = defaultdict(list)
    for i, (w, b) in enumerate(items): bycls[cls(w)].append(i)
    null = []
    for _ in range(20000):
        lab = [b for _, b in items]
        for idx in bycls.values():
            v = [lab[i] for i in idx]; R.shuffle(v)
            for i, x in zip(idx, v): lab[i] = x
        g1 = [items[i][0] for i in range(len(items)) if lab[i]]; g0 = [items[i][0] for i in range(len(items)) if not lab[i]]
        null.append(share(g1) - share(g0))
    res[s + '_within_initials'] = {'p_greater': sum(x >= obs for x in null) / len(null)}
    # and by initial class: share found in B
    res[s + '_by_initial'] = {c: round(sum(found(w, s) for w in [items[i][0] for i in idx]) / len(idx), 3) for c, idx in bycls.items()}
json.dump(res, open(os.path.join(OUT, 'zodiac_bath.json'), 'w'), indent=1)
print(res['B_within_initials'], res['B_by_initial'])
