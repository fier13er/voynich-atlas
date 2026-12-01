"""Build the book, then raise per-page reduction levels until no fixed page overflows."""
import subprocess, json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out'); LEVP = f'{OUT}/levels.json'
extra = sys.argv[1:]
lev = json.load(open(LEVP)) if os.path.exists(LEVP) else {}
for rnd in range(12):
    subprocess.run(['python3', '-I', os.path.join(HERE, 'build_book.py'), os.path.join(ROOT, 'data'), OUT] + extra, check=True, env=dict(os.environ))
    dom = subprocess.run(['timeout', '400', 'google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
                          '--virtual-time-budget=60000', '--dump-dom', f'file://{OUT}/voynich_book.html'], capture_output=True, text=True).stdout
    over = re.findall(r'<section class="fp[^"]*" data-f="([^"]+)" data-of="1"', dom)
    print('round', rnd, 'overflowing:', len(over), over[:12], flush=True)
    if not over:
        break
    for f in over:
        if f.startswith('A-'):
            if lev.get('P-' + f[2:], 0) == 0:
                lev['P-' + f[2:]] = 1           # image page: drop the enlargement / detail strip first
            else:
                lev[f] = lev.get(f, 0) + 1
            continue
        if f.endswith('#2'):
            if lev.get('D-' + f[:-2], 0) == 0:
                lev['D-' + f[:-2]] = 1          # second page of a split fold-out: drop the detail strip first
            else:
                lev[f] = lev.get(f, 0) + 1
            continue
        if f.endswith('#c'):                    # expanded reading page: drop the detail strip, then trim
            if lev.get('E-' + f, 0) == 0:
                lev['E-' + f] = 1
            else:
                lev['C-' + f[:-2]] = lev.get('C-' + f[:-2], 0) + 1
            continue
        if f.endswith('#b'):                    # second analysis page: shrink the filler, then trim
            base = f[:-2]
            if lev.get('X-' + base, 0) < 2:
                lev['X-' + base] = lev.get('X-' + base, 0) + 1
            else:
                lev[f] = lev.get(f, 0) + 1
            continue
        if f.startswith('S-'):
            base = f[2:]
            if lev.get('X-' + base, 0) < 2:
                lev['X-' + base] = lev.get('X-' + base, 0) + 1
            else:
                lev[f] = lev.get(f, 0) + 1
                if lev[f] == 1:
                    lev['X-' + base] = 0        # page now splits in two: give the filler another chance on page 2
            continue
        if lev.get('S-' + f, 0) >= 1:           # first page of a split fold-out
            if lev.get('X-' + f, 0) < 2:
                lev['X-' + f] = lev.get('X-' + f, 0) + 1
            else:
                lev[f] = lev.get(f, 0) + 1
            continue
        # analysis page of an ordinary folio
        if not lev.get('B2-' + f, 0):
            if lev.get('X-' + f, 0) < 2:
                lev['X-' + f] = lev.get('X-' + f, 0) + 1
            elif lev.get(f, 0) < 1:
                lev[f] = 1
            else:
                lev['B2-' + f] = 1; lev[f] = 0; lev['X-' + f] = 0   # run the analysis over two pages
            continue
        if lev.get('E-' + f, 0) == 0:
            lev['E-' + f] = 1                   # first analysis page: drop the detail strip first
        else:
            lev[f] = lev.get(f, 0) + 1
    json.dump(lev, open(LEVP, 'w'))
print('levels', {k: v for k, v in lev.items() if v})
