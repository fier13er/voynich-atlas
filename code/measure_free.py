"""Measure the free space (mm) at the bottom of every fixed page, for the fillers of the next build."""
import subprocess, re, json, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
HTML = sys.argv[2] if len(sys.argv) > 2 else 'voynich_book.html'
dom = subprocess.run(['timeout', '400', 'google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
                      '--virtual-time-budget=60000', '--dump-dom', f'file://{OUT}/{HTML}'], capture_output=True, text=True).stdout
free = {}
for m in re.finditer(r'<section class="fp[^"]*" data-f="([^"]+)"([^>]*)>', dom):
    fr = re.search(r'data-free="([-\d.]+)"', m.group(2))
    if fr:
        free[m.group(1)] = float(fr.group(1))
json.dump(free, open(os.path.join(OUT, 'free_mm.json'), 'w'))
print('measured', len(free), 'pages; median free', sorted(free.values())[len(free) // 2] if free else None)
