"""Build the book, then raise per-page reduction levels until no fixed page overflows."""
import subprocess, json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out'); LEVP = f'{OUT}/levels.json'
extra = sys.argv[1:]
lev = json.load(open(LEVP)) if os.path.exists(LEVP) else {}
for rnd in range(8):
    subprocess.run(['python3', '-I', os.path.join(HERE, 'build_book.py'), os.path.join(ROOT, 'data'), OUT] + extra, check=True, env=dict(os.environ))
    dom = subprocess.run(['timeout', '400', 'google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
                          '--virtual-time-budget=60000', '--dump-dom', f'file://{OUT}/voynich_book.html'], capture_output=True, text=True).stdout
    over = re.findall(r'<section class="fp[^"]*" data-f="([^"]+)" data-of="1"', dom)
    print('round', rnd, 'overflowing:', len(over), over[:12], flush=True)
    if not over:
        break
    for f in over:
        if f.startswith('A-') and lev.get('P-' + f[2:], 0) == 0:
            lev['P-' + f[2:]] = 1; continue          # image page: drop the enlargement / detail strip first
        if f.endswith('#2') and lev.get('D-' + f[:-2], 0) == 0:
            lev['D-' + f[:-2]] = 1; continue         # second page of a split: drop the detail strip first
        base = f[2:] if f.startswith('S-') else f.split('#')[0]
        if not f.startswith('A-') and lev.get('X-' + base, 0) < 2:
            lev['X-' + base] = lev.get('X-' + base, 0) + 1   # shrink, then drop, the optional filler block first
        else:
            lev[f] = lev.get(f, 0) + 1
            if f.startswith('S-') and lev[f] == 1:
                lev['X-' + base] = 0                  # page now splits in two: give the filler another chance on page 2
    json.dump(lev, open(LEVP, 'w'))
print('levels', {k: v for k, v in lev.items() if v})
