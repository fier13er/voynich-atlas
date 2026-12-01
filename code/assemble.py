"""Assemble build_book.py from build_book2.py (data + helpers), tail3.py (page parts) and tail_book.py (this book)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
b2 = open(os.path.join(H, 'build_book2.py'), encoding='utf-8').read()
t3 = open(os.path.join(H, 'tail3.py'), encoding='utf-8').read()
t4 = open(os.path.join(H, 'tail_book.py'), encoding='utf-8').read()
src = (b2[:b2.index('DEFAULT_T = {')]
       + t3[:t3.index('# ---------------------------------------------------------------- parts')]
       + t4)
open(os.path.join(H, 'build_book.py'), 'w', encoding='utf-8').write(src)
print('build_book.py', src.count('\n'), 'lines')
