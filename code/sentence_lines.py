
# ---------------------------------------------------------------- one sentence per line, and a full stop at the end of every item
# Applied to the final HTML (author's style request): in running Arabic text each sentence ends with a full stop and the
# next sentence starts on a new line; list items, captions, card rows and notes always end with a full stop.
import re as _re2

_BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'section', 'figure', 'figcaption', 'table', 'tr', 'td', 'th', 'thead', 'tbody',
          'h1', 'h2', 'h3', 'h4', 'body', 'html', 'head', 'title', 'blockquote', 'svg'}
_VOID = {'br', 'img', 'meta', 'hr', 'input', 'link', 'source', 'wbr'}
_PROT_TAGS = {'svg', 'style', 'script', 'title', 'table', 'h1', 'h2', 'h3', 'h4'}
_PROT_CLASS = _re2.compile(r'(?:^|\s)(eva|abstract|refs|toc|vg|ve|tx|no|conc|idx|cover|half|imprint|mk|lat|fc|bs|bsub|bf|pq|'
                           r'sp-h|sp-n|sp-l|tn|pg|cv-[a-z]+|dots|zs|vgl|wt|wl|ww|tox[^"\s]*)(?:\s|$)')
_PUNCT_DIV = {'sr', 'pcap', 'vc', 'sp-f', 'pt'}
_PUNCT_TAGS = {'li', 'figcaption', 'p'}
_AR = 'ء-ي'
_ENDOK = _re2.compile('[' + _AR + r'ً-ْ\d٠-٩)»%]$')
_SPLIT = _re2.compile(r'([.؟!])[  ]+(?=[«(\[]?[' + _AR + '])')
_TAG = _re2.compile(r'<\s*(/?)\s*([a-zA-Z0-9]+)([^>]*)>')

def _split_text(t, prev):
    out = []
    # a sentence that ended in an earlier inline element (…</b> وتبدأ)
    m = _re2.match(r'[  ]+(?=[«(\[]?[' + _AR + '])', t)
    if m and prev in '.؟!' and prev:
        t = '<br>' + t[m.end():]
    def rep(mm):
        before = t[:mm.start()].split()
        last = before[-1] if before else ''
        if len(_re2.sub('[^' + _AR + ']', '', last)) == 1 and len(last) <= 2:   # one-letter abbreviation such as «ص.»
            return mm.group(0)
        return mm.group(1) + '<br>'
    return _SPLIT.sub(rep, t)

def sentence_lines(html, split=False):
    parts = _re2.split(r'(<[^>]+>)', html)
    stack = []            # [name, protected, punct, last_text_index]
    prev = ''
    n_br = n_dot = 0
    for i, s in enumerate(parts):
        if not s:
            continue
        if s.startswith('<'):
            m = _TAG.match(s)
            if not m or s.startswith('<!'):
                continue
            closing, name, attrs = m.group(1) == '/', m.group(2).lower(), m.group(3)
            if name in _BLOCK or name == 'br':
                prev = ''
            if closing:
                for k in range(len(stack) - 1, -1, -1):
                    if stack[k][0] == name:
                        node = stack[k]; del stack[k:]
                        if node[2] and node[3] is not None:
                            txt = parts[node[3]].rstrip()
                            if _ENDOK.search(txt):
                                parts[node[3]] = txt + '.' + parts[node[3]][len(txt):]
                                n_dot += 1
                        break
                continue
            if name in _VOID or attrs.rstrip().endswith('/'):
                continue
            cm = _re2.search(r'class="([^"]*)"', attrs)
            cls = cm.group(1) if cm else ''
            parent_prot = stack[-1][1] if stack else False
            prot = parent_prot or name in _PROT_TAGS or bool(_PROT_CLASS.search(cls))
            punct = (not prot) and (name in _PUNCT_TAGS or (name == 'div' and cls in _PUNCT_DIV))
            stack.append([name, prot, punct, None, cls])
            continue
        if not s.strip():
            continue
        prot = stack[-1][1] if stack else False
        if not prot and split:
            new = _split_text(s, prev)
            n_br += new.count('<br>') - s.count('<br>')
            parts[i] = s = new
        for e in stack:
            if e[2]:
                e[3] = i
        tail = s.rstrip()
        if tail:
            prev = tail[-1]
    return ''.join(parts), n_br, n_dot
