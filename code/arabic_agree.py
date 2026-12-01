
# ---------------------------------------------------------------- Arabic number–noun agreement
# Applied to every text node of the final HTML, so generated sentences such as
# "في 2 فقرة" or "3 تسمية" come out as "في فقرتين" and "3 تسميات".
import re as _re

# key: (singular, dual-nominative, dual-acc/gen, plural 3-10, accusative singular for 11-99, gender)
_NOUNS = {
    'فقرة':  ('فقرة', 'فقرتان', 'فقرتين', 'فقرات', 'فقرة', 'f'),
    'تسمية': ('تسمية', 'تسميتان', 'تسميتين', 'تسميات', 'تسمية', 'f'),
    'مرة':   ('مرة', 'مرتان', 'مرتين', 'مرات', 'مرة', 'f'),
    'كلمة':  ('كلمة', 'كلمتان', 'كلمتين', 'كلمات', 'كلمة', 'f'),
    'شخصية': ('شخصية', 'شخصيتان', 'شخصيتين', 'شخصيات', 'شخصية', 'f'),
    'صفحة':  ('صفحة', 'صفحتان', 'صفحتين', 'صفحات', 'صفحة', 'f'),
    'ورقة':  ('ورقة', 'ورقتان', 'ورقتين', 'ورقات', 'ورقة', 'f'),
    'نجمة':  ('نجمة', 'نجمتان', 'نجمتين', 'نجمات', 'نجمة', 'f'),
    'لغة':   ('لغة', 'لغتان', 'لغتين', 'لغات', 'لغة', 'f'),
    'فصيلة': ('فصيلة', 'فصيلتان', 'فصيلتين', 'فصائل', 'فصيلة', 'f'),
    'حلقة':  ('حلقة', 'حلقتان', 'حلقتين', 'حلقات', 'حلقة', 'f'),
    'سطر':   ('سطر', 'سطران', 'سطرين', 'أسطر', 'سطرًا', 'm'),
    'رمز':   ('رمز', 'رمزان', 'رمزين', 'رموز', 'رمزًا', 'm'),
    'بند':   ('بند', 'بندان', 'بندين', 'بنود', 'بندًا', 'm'),
    'ضعف':   ('ضعف', 'ضعفان', 'ضعفين', 'أضعاف', 'ضعفًا', 'm'),
}
_FORMS = {}
for _k, (_sg, _dn, _da, _pl, _acc, _g) in _NOUNS.items():
    for _w in (_sg, _dn, _da, _pl, _acc, _acc.replace('ًا', 'اً')):
        _FORMS.setdefault(_w, _k)
_FORMS['سطور'] = 'سطر'
_FORMS['فقرات'] = 'فقرة'
# adjectives that may follow the noun: base -> (dual-nom, dual-acc, plural-3-10, 11+ form)
_ADJ = {}
for _a in ('قصيرة', 'متتالية', 'متتابعة', 'نادرة', 'مختلفة', 'فريدة', 'متتاليتين'):
    _b = _a[:-1]
    _ADJ[_a] = (_b + 'تان', _b + 'تين', _a, _a, _a)
_ADJ['أخرى'] = ('أخريان', 'أخريين', 'أخرى', 'أخرى', 'أخرى')
_ADJ['آخر'] = ('آخران', 'آخرين', 'أخرى', 'آخر', 'آخر')
_ADJ['قصيرًا'] = ('قصيران', 'قصيرين', 'قصيرة', 'قصيرًا', 'قصير')
_ADJ['قصيراً'] = _ADJ['قصيرًا']
_PREP = {'في', 'من', 'إلى', 'على', 'عن', 'مع', 'بين', 'بعد', 'قبل', 'نحو', 'عبر', 'لكل', 'حتى', 'منها', 'منه', 'بنحو', 'بمقدار'}
_VERB = {'تتكرر', 'يتكرر', 'ترد', 'يرد', 'تظهر', 'يظهر', 'أخذنا', 'قارنا', 'قارنّا', 'حللنا', 'حلّلنا', 'وجدنا', 'نجد', 'تضم', 'يضم', 'كررنا', 'كرّرنا'}
_ar = 'ء-يـ'
_nounalt = '|'.join(sorted(_FORMS, key=len, reverse=True))
_adjalt = '|'.join(sorted(_ADJ, key=len, reverse=True))
_PAT = _re.compile(r'(?<![\w.,/٠-٩])(و?)(\d{1,3}(?:,\d{3})*|\d+)( | )(' + _nounalt + r')(?![' + _ar + r'ً-ْ])'
                   r'(?:( )((?:' + _adjalt + r')(?: (?:' + _adjalt + r'))?)(?![' + _ar + r']))?')

def _phrase(n, num, key, case, adj):
    sg, dn, da, pl, acc, g = _NOUNS[key]
    if key == 'مرة' and case == 'n':
        case = 'a'
    a = _ADJ.get(adj) if adj else None
    if n == 1:
        if a:
            base = adj if adj not in ('قصيرًا', 'قصيراً') else 'قصير'
            return f'{sg} {base}'
        if case == 'a' and g == 'm':
            return f'{acc} واحدًا'
        return f'{sg} {"واحدة" if g == "f" else "واحد"}'
    if n == 2:
        w = dn if case == 'n' else da
        return w + (f' {a[0] if case == "n" else a[1]}' if a else '')
    r = n % 100
    if 3 <= n <= 10:
        return f'{num} {pl}' + (f' {a[2]}' if a else '')
    if 11 <= r <= 99:
        return f'{num} {acc}' + (f' {a[3]}' if a else '')
    return f'{num} {sg}' + (f' {a[4]}' if a else '')   # 100, 1000, 103 … (usual practice with digits)

def _fix_text(t):
    last = [None, -999]
    def rep(m):
        waw, num, sp, noun, sp2, adj = m.groups()
        n = int(num.replace(',', ''))
        if n == 0:
            return m.group(0)
        before = t[max(0, m.start() - 40):m.start()]
        prevtok = _re.findall(r'[' + _ar + r'ً-ْ]+|[(:،؛]', before)
        prev = prevtok[-1] if prevtok else ''
        if waw and last[0] and m.start() - last[1] < 80:
            case = last[0]
        elif prev in _PREP or (prev.startswith('و') and prev[1:] in _PREP):
            case = 'g'
        elif prev in _VERB or (prev.startswith('و') and prev[1:] in _VERB):
            case = 'a'
        else:
            case = 'n'
        last[0], last[1] = case, m.end()
        out = waw + _phrase(n, num, _FORMS[noun], case, adj and adj.split(' ')[0])
        if adj and ' ' in adj:                       # second adjective
            a2 = _ADJ[adj.split(' ')[1]]
            out += ' ' + (adj.split(' ')[1] if n == 1 else a2[0 if case == 'n' else 1] if n == 2 else a2[2] if n <= 10 else a2[3])
        return out
    t = _PAT.sub(rep, t)
    t = _re.sub(r'عدة (فقرة|تسمية|كلمة|صفحة)', lambda m: 'عدة ' + _NOUNS[m.group(1)][3], t)
    t = _re.sub(r'([' + _ar + r'])اً', r'\1ًا', t)          # one tanween style throughout
    return t

def fix_counts(html):
    parts = _re.split(r'(<[^>]+>)', html)
    skip = False
    for i, s in enumerate(parts):
        if s.startswith('<'):
            low = s[:8].lower()
            if low.startswith('<style') or low.startswith('<script'):
                skip = True
            elif low.startswith('</style') or low.startswith('</scrip'):
                skip = False
            continue
        if not skip and s:
            parts[i] = _fix_text(s)
    return ''.join(parts)
