
# ====================================================================== EDITION 3: premium layout
DS = json.load(open(os.path.join(OUT, 'deep_stats.json'), encoding='utf-8'))
LEVP = os.path.join(OUT, 'levels.json')
LEV = json.load(open(LEVP)) if os.path.exists(LEVP) else {}
CROPS = os.path.join(OUTA, 'crops')
BUDGET = {'H': 7, 'P': 12, 'Z': 10, 'S': 12, 'B': 12, 'A': 12, 'C': 12, 'T': 14}
SECI = {p['folio']: p['meta'].get('I', 'T') for p in meta}
SC = {'H': '#3f6a37', 'A': '#27406b', 'Z': '#8a5a14', 'B': '#2b6c74', 'C': '#5b3d85', 'P': '#9a4527', 'S': '#7b2437', 'T': '#5a4a37'}
SCL = {'H': '#e7efdf', 'A': '#e1e7f1', 'Z': '#f3e8d2', 'B': '#dfeeee', 'C': '#e9e3f1', 'P': '#f4e3da', 'S': '#f2dfe3', 'T': '#ece6dc'}
SECT = {'H': 'النباتات', 'A': 'الفلك', 'C': 'الكونيات', 'Z': 'الأبراج', 'B': 'القسم البيولوجي', 'P': 'الصيدلة', 'S': 'الوصفات', 'T': 'نص'}
MS_MEAN_WL = sum((i + 1) * n for i, n in enumerate(DS['wl_all'])) / sum(DS['wl_all'])
WL_ALL_PCT = [100 * n / sum(DS['wl_all']) for n in DS['wl_all']]

def related_in(f, secs, k=2):
    if f not in vec:
        return []
    a = vec[f]
    out = [(sum(x * b.get(w, 0) for w, x in a.items()), g) for g, b in vec.items() if g != f and SECI.get(g) in secs]
    return [g for s, g in sorted(out, reverse=True)[:k]]

def ev(w):
    return f'<span class="eva">{E(w)}</span>'
def fref(g):
    t = title_of(next(q for q in meta if q['folio'] == g))[0]
    t = re.sub(r'\s*\(([^()]*)\)', r'، \1', t) if t else t      # no parentheses inside parentheses
    return ev(g) + (f' ({E(t)})' if t else '')

# ---------------------------------------------------------------- zodiac data
ZORD = [('الحمل', '♈', 'نار', 'المريخ'), ('الثور', '♉', 'تراب', 'الزهرة'), ('الجوزاء', '♊', 'هواء', 'عطارد'), ('السرطان', '♋', 'ماء', 'القمر'),
        ('الأسد', '♌', 'نار', 'الشمس'), ('العذراء', '♍', 'تراب', 'عطارد'), ('الميزان', '♎', 'هواء', 'الزهرة'), ('العقرب', '♏', 'ماء', 'المريخ'),
        ('القوس', '♐', 'نار', 'المشتري'), ('الجدي', '♑', 'تراب', 'زحل'), ('الدلو', '♒', 'هواء', 'زحل'), ('الحوت', '♓', 'ماء', 'المشتري')]
HUMOR = {'نار': 'الصفراء (حار يابس)', 'تراب': 'السوداء (بارد يابس)', 'هواء': 'الدم (حار رطب)', 'ماء': 'البلغم (بارد رطب)'}
def zidx(sign):
    s = sign.split(' ')[0]
    return next(i for i, z in enumerate(ZORD) if z[0] == s)

def wheel_svg(hi=None, size=62):
    import math as M
    cx = cy = 100
    parts = ['<circle cx="100" cy="100" r="96" fill="none" stroke="#b08a45" stroke-width="1.2"/>',
             '<circle cx="100" cy="100" r="60" fill="none" stroke="#b08a45" stroke-width="0.8"/>',
             '<circle cx="100" cy="100" r="30" fill="#f7efdc" stroke="#b08a45" stroke-width="0.8"/>']
    for i, (n, sym, el, pl) in enumerate(ZORD):
        a0 = M.radians(-90 - i * 30 - 15); a1 = M.radians(-90 - i * 30 + 15)
        if hi == i:
            p = (f'M{cx + 60 * M.cos(a0):.1f},{cy + 60 * M.sin(a0):.1f} L{cx + 96 * M.cos(a0):.1f},{cy + 96 * M.sin(a0):.1f} '
                 f'A96,96 0 0,1 {cx + 96 * M.cos(a1):.1f},{cy + 96 * M.sin(a1):.1f} L{cx + 60 * M.cos(a1):.1f},{cy + 60 * M.sin(a1):.1f} A60,60 0 0,0 {cx + 60 * M.cos(a0):.1f},{cy + 60 * M.sin(a0):.1f}Z')
            parts.append(f'<path d="{p}" fill="#c99a45" opacity="0.85"/>')
        parts.append(f'<line x1="{cx + 30 * M.cos(a0):.1f}" y1="{cy + 30 * M.sin(a0):.1f}" x2="{cx + 96 * M.cos(a0):.1f}" y2="{cy + 96 * M.sin(a0):.1f}" stroke="#b08a45" stroke-width="0.6"/>')
        am = M.radians(-90 - i * 30)
        col = '#fff' if hi == i else '#5a4326'
        parts.append(f'<text x="{cx + 78 * M.cos(am):.1f}" y="{cy + 78 * M.sin(am) + 5:.1f}" text-anchor="middle" font-family="DejaVu Sans" font-size="15" fill="{col}">{sym}</text>')
        parts.append(f'<text x="{cx + 45 * M.cos(am):.1f}" y="{cy + 45 * M.sin(am) + 3:.1f}" text-anchor="middle" font-family="Noto Naskh Arabic" font-size="7.5" fill="#5a4326">{n}</text>')
    parts.append('<text x="100" y="104" text-anchor="middle" font-family="DejaVu Sans" font-size="14" fill="#b08a45">☉</text>')
    return f'<svg viewBox="0 0 200 200" style="width:{size}mm;height:{size}mm">{"".join(parts)}</svg>'

# ---------------------------------------------------------------- infographics
def svg_letters(f, col):
    st = DS['page'].get(f)
    if not st:
        return ''
    rows = st['top'][:8]
    mx = max(max(a, b) for _, a, b in rows) or 1
    h = 15 * len(rows) + 6
    out = []
    for i, (g, pg, ms) in enumerate(rows):
        y = 4 + i * 15
        w = 150 * pg / mx; m = 150 * ms / mx
        out.append(f'<text x="2" y="{y + 12}" font-family="Fairfax EVA HD" font-size="16" fill="#4a3720">{E(g)}</text>'
                   f'<text x="32" y="{y + 9.5}" font-family="DejaVu Sans Mono" font-size="8.5" fill="#6d5a40">{E(g)}</text>'
                   f'<rect x="58" y="{y + 2}" width="150" height="9" rx="2" fill="#efe6d2"/>'
                   f'<rect x="58" y="{y + 2}" width="{w:.1f}" height="9" rx="2" fill="{col}"/>'
                   f'<rect x="{58 + m - 0.9:.1f}" y="{y}" width="1.8" height="13" fill="#2b2118"/>'
                   f'<text x="212" y="{y + 9.5}" font-family="DejaVu Sans" font-size="8" fill="#4a3720">{pg:.1f}%</text>')
    return f'<svg viewBox="0 0 240 {h}" class="chart">{"".join(out)}</svg>'

def svg_wl(f, col):
    st = DS['page'].get(f)
    if not st:
        return ''
    tot = sum(st['wl']) or 1
    pg = [100 * x / tot for x in st['wl']]
    mx = max(max(pg), max(WL_ALL_PCT)) or 1
    out = []
    for i in range(10):
        x = 12 + i * 22
        hgt = 70 * pg[i] / mx; hm = 70 * WL_ALL_PCT[i] / mx
        out.append(f'<rect x="{x}" y="{80 - hgt:.1f}" width="14" height="{hgt:.1f}" rx="1.5" fill="{col}"/>'
                   f'<rect x="{x - 2}" y="{80 - hm - 0.8:.1f}" width="18" height="1.6" fill="#2b2118"/>'
                   f'<text x="{x + 7}" y="92" text-anchor="middle" font-family="DejaVu Sans" font-size="8" fill="#6d5a40">{i + 1 if i < 9 else "10+"}</text>')
    return f'<svg viewBox="0 0 240 96" class="chart">{"".join(out)}</svg>'

def svg_finger(f, col):
    toks = ptext.get(f, [])
    if len(toks) < 40:
        return ''
    v = feat_vec(toks)
    names = ['qo…', '…dy', '…ain', 'ch/sh…']
    out = []
    for i, (x, a, b) in enumerate(zip(v, LANG['A'], LANG['B'])):
        y = 4 + i * 17
        sc = lambda q: 150 * min(q, 60) / 60
        out.append(f'<text x="236" y="{y + 9.5}" text-anchor="end" font-family="DejaVu Sans Mono" font-size="8.5" fill="#4a3720">{names[i]}</text>'
                   f'<rect x="4" y="{y + 2}" width="150" height="9" rx="2" fill="#efe6d2"/>'
                   f'<rect x="{154 - sc(x):.1f}" y="{y + 2}" width="{sc(x):.1f}" height="9" rx="2" fill="{col}"/>'
                   f'<rect x="{154 - sc(a) - 0.9:.1f}" y="{y}" width="1.8" height="13" fill="#2b2118"/>'
                   f'<rect x="{154 - sc(b) - 0.9:.1f}" y="{y}" width="1.8" height="13" fill="#7fa7d4"/>'
                   f'<text x="160" y="{y + 9.5}" font-family="DejaVu Sans" font-size="8" fill="#4a3720">{x:.0f}%</text>')
    return f'<svg viewBox="0 0 240 72" class="chart">{"".join(out)}</svg>'

def letters_notes(f):
    st = DS['page'].get(f)
    if not st:
        return ''
    out = []
    if st['over']:
        g, r = st['over'][0]
        out.append(f'أكثر حرف يميّز هذه الصفحة: {ev(g)}، ومعدله هنا {r:.1f} مرة قدر معدله في المخطوطة كلها.')
    if st['pf_all']:
        sh = 100 * st['pf_first'] / st['pf_all']
        out.append(f'حروف المشنقة p وf: {st["pf_all"]}، منها {sh:.0f}٪ في أول سطر من فقراتها.')
    if st['linit'] and st['lfin']:
        out.append(f'يبدأ السطر غالباً بـ {ev(st["linit"][0][0])} وينتهي بـ {ev(st["lfin"][0][0])}.')
    out.append(f'متوسط طول الكلمة {st["mean_wl"]:.1f} من الحروف (والمخطوطة كلها {MS_MEAN_WL:.1f}).')
    return ''.join(f'<li>{x}</li>' for x in out)

# ---------------------------------------------------------------- the writer's message (one line)
def summary_line(p, f):
    I = SECI.get(f, 'T')
    if I == 'H' or (I == 'P' and f in PL.P):
        if f in PL.P:
            ar, lat, fam, use = PL.P[f]
            s = f'«هذه نبتة <b>{E(ar)}</b>: شكلها وموضعها، وفائدتها: {E(use.rstrip("."))}»'
        else:
            s = '«هذه نبتة باسمها وشكلها، وهذه منافعها وطريقة استعمالها»'
        return s
    if I == 'Z' and f in DP.ZOD:
        sign, month, mm, bab, body, note = DP.ZOD[f]
        return f'«هذا شهر {E(month)} وبرجه {E(sign)}: ثلاثون يوماً بأسمائها، والبرج يحكم {E(body)}، فاختر أيام العلاج بحسبه»'
    if f in ('f68r1',):
        return '«هذه الشمس والقمر ومنازل القمر بأسمائها»'
    if f in ('f68r3',):
        return '«هذا عنقود الثريا والنجوم من حوله بأسمائها»'
    if f == 'f57v':
        return '«دائرة الحروف أو الدورات الأربع: سلسلة تتكرر أربع مرات»'
    if f == 'f116v':
        return '«ملاحظة أخيرة أو تعويذة بخط مختلط، أُضيفت في آخر الكتاب»'
    if f == 'f1r':
        return '«مقدمة الكتاب: لمن هو، وما موضوعه، وكيف يُقرأ»'
    return {'B': '«هذه الحمّامات والمياه ومجاريها، وهكذا يُعالَج الجسم بالماء»',
            'P': '«هذه المواد والجذور والأوراق، وهذه طريقة تحضيرها وحفظها في الجرار»',
            'S': '«وصفات وتعليمات قصيرة متتالية، تبدأ كل واحدة عند نجمة»',
            'A': '«هذه الشمس والقمر والنجوم ومواقيتها»',
            'C': '«هذه صورة الكون: عناصره وفصوله ودوراته»',
            'T': '«نص بلا رسم: مقدمة أو فهرس أو ملاحظة»'}.get(I, '')

def links_pars(f, I):
    out = []
    rel = {'B': ({'S'}, 'أقرب صفحات الوصفات إليها في المفردات', 'وقد تتناول موضوعاً قريباً'),
           'S': ({'B'}, 'أقرب صفحات القسم البيولوجي إليها في المفردات', 'وقد تتناول موضوعاً قريباً'),
           'P': ({'H'}, 'أقرب صفحات النباتات إليها في المفردات', 'وقد تتناول موضوعاً قريباً'),
           'A': ({'Z', 'C', 'A'}, 'أقرب الصفحات الفلكية إليها', 'فهي من سلسلة واحدة على الأرجح'),
           'C': ({'Z', 'C', 'A'}, 'أقرب الصفحات الفلكية إليها', 'فهي من سلسلة واحدة على الأرجح'),
           'Z': ({'Z'}, 'أقرب صفحات الأبراج إليها', 'وتسميات الأبراج تتشابه بينها')}.get(I)
    if rel:
        r = related_in(f, rel[0], 2)
        if r:
            out.append(f'<b>{rel[1]}:</b> {"، ".join(fref(g) for g in r)}، {rel[2]}.')
    return out

def label_links(f):
    return []   # tested: rare pharma labels are not over-represented in herbal text, so no per-page claim

# ---------------------------------------------------------------- cards
def plant_card3(f):
    if f in PL.P:
        ar, lat, fam, use = PL.P[f]
        g = DP.GENUS.get(lat)
        rows = [('الفصيلة', fam_note(fam))]
        tox = ''
        if g:
            look, like, ext, t = g
            rows += [('شكلها الحقيقي', E(look)), ('تشبهها', E(like)), ('يُستخلص منها', E(ext))]
            cls, tx = TOX[t]
            tox = f'<span class="tox {cls}">{tx}</span>'
        body = ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
        return (f'<div class="spec"><div class="sp-h">بطاقة النبتة {tox}</div><div class="sp-n">{E(ar)}</div><div class="sp-l">{E(lat)}</div>{body}'
                '<div class="sp-f">اقتراح مبدئي غير مؤكد (بيترسن، هولم، أونيل، إيثيل فوينيتش). الاستعمالات تاريخية، وليست وصفة علاجية.</div></div>')
    if f in DP.LOOK:
        return (f'<div class="spec"><div class="sp-h">بطاقة النبتة</div><div class="sp-n">نبتة لم تُعرَّف</div>'
                f'<div class="sr"><b>يشبه في شكله</b><span>{E(DP.LOOK[f])}</span></div>'
                '<div class="sp-f">ملاحظة شكلية منّا بعد النظر إلى الرسم، وليست تعريفاً.</div></div>')
    return ''

def zodiac_card(f):
    sign, month, mm, bab, body, note = DP.ZOD[f]
    i = zidx(sign); n, sym, el, pl = ZORD[i]
    rows = [('الشهر', f'{E(month)} · على الهامش: {ev(mm)}'), ('يحكم من الجسم', E(body)), ('العنصر والمزاج', f'{el}، {HUMOR[el]}'),
            ('كوكبه', pl), ('اسمه البابلي', E(bab)), ('شخصيات حوله', str(plabels[f]))]
    body_h = ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
    return f'<div class="spec zc"><div class="sp-h">بطاقة البرج</div><div class="zw">{wheel_svg(i, 46)}</div><div class="sp-n">{sym} {E(sign)}</div>{body_h}</div>'

def section_card(f, I):
    rows = [('القسم', SECT.get(I, '')), ('الفقرات', str(ppars[f])), ('التسميات', str(plabels[f])), ('الكلمات', str(len(ptext.get(f, []))))]
    labs = list(dict.fromkeys(plabw.get(f, [])))[:8]
    extra = f'<div class="sr"><b>من التسميات</b><span>{" ".join(ev(w) for w in labs)}</span></div>' if labs else ''
    return (f'<div class="spec sc"><div class="sp-h">بطاقة الصفحة</div>'
            + ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows) + extra + '</div>')

# ---------------------------------------------------------------- pages
def facts_of(p):
    f = p['folio']; m = p['meta']; toks = ptext.get(f, [])
    c = Counter(toks)
    unique = sum(1 for w in c if allc[w] == c[w])
    out = [('الكراسة', m.get('Q', '?')), ('اللغة', m.get('L', '؟')), ('الناسخ', m.get('H') or '؟')]
    col = colors(p['colors'])
    if col:
        out.append(('الألوان', col))
    out += [('فقرات', str(ppars[f])), ('أسطر', str(plines[f])), ('كلمات', str(len(toks))), ('تسميات', str(plabels[f])), ('كلمات فريدة', str(unique))]
    return ''.join(f'<span class="fc"><i>{E(k)}</i>{E(v)}</span>' for k, v in out)

def band(f, I, sub):
    return (f'<div class="band" style="background:{SC[I]}"><span class="bs">{SECT.get(I, "")}</span><span class="bsub">{sub}</span>'
            f'<span class="bf">{E(f)}</span><span class="mk">XQ{E(f)}QX</span></div>')

def vline(f):
    first = plt.get(f, [[]])[0] if plt.get(f) else []
    if not first:
        return ''
    t = ' '.join(first[:9])
    return (f'<div class="vl"><div class="vg">{E(t)}</div><div class="ve">{E(t)}</div>'
            '<div class="vc">أول سطر في الصفحة بخط المخطوطة، وتحته نقله بحروف EVA</div></div>')

def folio_page(p):
    f = p['folio']; I = p['meta'].get('I', 'T')
    lev = LEV.get(f, 0)
    title_ar, note = title_of(p)
    if not title_ar:
        title_ar = ('برج ' + DP.ZOD[f][0]) if f in DP.ZOD else DEFAULT_T.get(I, '')
    pg, first_unit = F2P.get(f, (None, False))
    seen = PV.V.get(pg, '') if pg else ''
    if pg and not first_unit:
        seen = 'هذه الورقة جزء من صفحة مطوية، وصورتها في صفحة سابقة. ' + seen
    if pg in PV.APPROX:
        seen += ' (مطابقة الصورة بهذه الورقة تقريبية)'
    what = SECT_DESC.get(I, '') + (' ' + note if note else '')
    summ = summary_line(p, f)
    pull = (f'<div class="pull" style="border-color:{SC[I]}"><div class="pq">ما يريد الكاتب قوله، على الأرجح</div><div class="pt">{summ}</div></div>'
            if summ else '')
    col = SC[I]
    # ---------- analysis
    mpars = meaning(p, f) + links_pars(f, I)
    if lev >= 6:
        mpars = mpars[:3]
    mean_html = ''.join(f'<p>{x}</p>' for x in mpars)
    card = plant_card3(f) if (I == 'H' or f in PL.P) else (zodiac_card(f) if f in DP.ZOD else section_card(f, I))
    letters = svg_letters(f, col)
    infog = ''
    if letters:
        wl = svg_wl(f, col) if lev < 4 else ''
        fp_ = svg_finger(f, col)
        infog = (f'<div class="row3"><div class="ig"><h4>الحروف: الصفحة مقابل المخطوطة</h4>{letters}<p class="cap">الشريط: نسبة الحرف في الصفحة. الخط الداكن: نسبته في المخطوطة كلها.</p></div>'
                 + (f'<div class="ig"><h4>طول الكلمات (بالحروف)</h4>{wl}<p class="cap">الأعمدة: الصفحة. الخط الداكن: المخطوطة كلها.</p></div>' if wl else '')
                 + (f'<div class="ig"><h4>بصمة الكتابة</h4>{fp_}<p class="cap">نسبة الكلمات التي تبدأ أو تنتهي بهذه المقاطع. العلامة الداكنة: متوسط اللغة A، والزرقاء: اللغة B.</p></div>' if fp_ else '')
                 + '</div>'
                 + f'<ul class="ln3">{letters_notes(f)}</ul>')
    ptab = para_table(f, I)
    if lev >= 4 and ptab:
        ptab = re.sub(r'(<tr><td>[5-9]</td>.*?</tr>)', '', ptab)
    wbox = words_box(f, ptext.get(f, [])) if lev < 5 else ''
    if lev >= 3 and wbox:
        wbox = re.sub(r'<p><b>(كلمات لا تظهر إلا هنا|من كلمات التسميات|كلمة تتكرر مرتين متتاليتين):</b>.*?</p>', '', wbox)
    global BUDGET
    _b = BUDGET
    if lev == 1:
        BUDGET = {k: max(v // 2, 2) for k, v in _b.items()}
    lines = lines_box(f, I, True, alone=False) if lev < 2 else ''
    BUDGET = _b
    top = (f'<div class="row2"><div class="c60"><div class="mean"><h3>شرح المعنى: ما الذي أراد الكاتب قوله؟</h3>{mean_html}'
           '<p class="cav">قراءة منطقية مبنية على الرسم وبنية النص وكتب عصرها، وليست ترجمة.</p></div></div>'
           f'<div class="c40">{card}</div></div>')
    bottom = (f'{infog}<div class="row2 b">{f"<div class=c50>{ptab}</div>" if ptab else ""}{f"<div class=c50>{wbox}</div>" if wbox else ""}</div>{lines}')
    analysis = top + bottom
    corners = '<i class="k1"></i><i class="k2"></i><i class="k3"></i><i class="k4"></i>'
    if pg and first_unit:
        from PIL import Image as _I
        w, h = _I.open(os.path.join(PAGES, f'p{pg:03d}.jpg')).size
        wide = w > 1.2 * h
        cap = f'النسخة الرقمية، صورة {pg}' + (' · صفحة مطوية: ' + '، '.join(PMAP[pg]) if len(PMAP[pg]) > 1 else '')
        short = ' short' if LEV.get('A-' + f, 0) else ''
        A = (f'<section class="fp pa s{I}" data-f="A-{E(f)}">{corners}{band(f, I, "الصورة")}<h1 class="ft">{E(title_ar)}</h1>'
             f'<figure class="plate{" wide" if wide else ""}{short}"><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"></figure><div class="pcap">{E(cap)}</div>'
             f'{pull}{vline(f)}<div class="facts">{facts_of(p)}</div>'
             f'<div class="row2"><div class="c50"><div class="seen"><h4>ما نراه في الصورة</h4><p>{E(seen)}</p></div></div>'
             f'<div class="c50"><div class="seen"><h4>ماذا في الصفحة</h4><p>{E(what)}</p></div></div></div></section>')
        B = f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "التحليل: " + E(title_ar))}{analysis}</section>'
        return A + B
    head = (f'<h1 class="ft sm">{E(title_ar)}</h1>{pull}<div class="facts">{facts_of(p)}</div>'
            f'<div class="seen one"><h4>ما نراه</h4><p>{E(seen)} {E(what)}</p></div>')
    return (f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "ورقة من صفحة مطوية")}{head}{top}</section>'
            f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "التحليل: " + E(title_ar))}{bottom}</section>')

DEFAULT_T = {'S': 'صفحة وصفات', 'B': 'صفحة من القسم البيولوجي', 'P': 'صفحة صيدلة', 'A': 'مخطط فلكي', 'C': 'مخطط كوني', 'H': 'نبتة', 'T': 'صفحة نص'}

# ---------------------------------------------------------------- parts
PARTS = [('f1r', 'H', 'الجزء الأول', 'النباتات', 'من الورقة 1 إلى 66: نبتة كبيرة في كل صفحة تقريباً، ونص يلتف حولها.', 'dragon_f25v.jpg'),
         ('f67r1', 'Z', 'الجزء الثاني', 'الفلك والأبراج', 'من الورقة 67 إلى 73: شموس وأقمار ونجوم، ودوائر الأبراج.', 'aries_f71r.jpg'),
         ('f75r', 'B', 'الجزء الثالث', 'القسم البيولوجي', 'من الورقة 75 إلى 84: نساء في أحواض تربطها أنابيب.', 'pool_f79v.jpg'),
         ('f85r1', 'C', 'الجزء الرابع', 'الكونيات والوردات التسع', 'الورقتان 85 و86: أكبر صفحة مطوية في المخطوطة.', None),
         ('f87r', 'P', 'الجزء الخامس', 'الصيدلة', 'من الورقة 87 إلى 102: جرار وأجزاء نباتات مع تسميات.', None),
         ('f103r', 'S', 'الجزء السادس', 'الوصفات', 'من الورقة 103 إلى 116: فقرات قصيرة بجانب كل منها نجمة.', None)]
def part_stats(lo, hi):
    fs = [p['folio'] for p in meta[lo:hi]]
    toks = [t for f in fs for t in ptext.get(f, [])]
    langs = Counter(next(q for q in meta if q['folio'] == f)['meta'].get('L', '?') for f in fs)
    top = Counter(toks).most_common(5)
    return len(fs), len(toks), langs, top
part_idx = [next(i for i, p in enumerate(meta) if p['folio'] == f) for f, *_ in PARTS] + [len(meta)]
def part_page(k):
    f, I, a, b, c, crop = PARTS[k]
    n, nw, langs, top = part_stats(part_idx[k], part_idx[k + 1])
    lang = '، '.join(f'{L}: {v}' for L, v in langs.most_common() if L in 'AB')
    vig = f'<div class="pv"><img src="{os.path.join(CROPS, crop)}"></div>' if crop else ''
    if not crop:
        pg = F2P.get(f, (None,))[0]
        if pg:
            vig = f'<div class="pv"><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"></div>'
    stats = (f'<div class="pst"><div><b>{n}</b><span>ورقة</span></div><div><b>{nw:,}</b><span>كلمة</span></div>'
             f'<div><b>{" ".join(ev(w) for w, _ in top[:3])}</b><span>أكثر الكلمات</span></div></div>')
    return (f'<section class="part" style="background:{SC[I]}"><div class="pin"><div class="pn">{a}</div><div class="ptt">{b}</div>'
            f'<div class="orn">✦</div>{vig}<div class="pd">{c}</div>{stats}<div class="pl">لغة كورييه في صفحاته: {lang or "غير محددة"}</div></div>'
            f'<span class="mk">XQpart_{f}QX</span></section>')
part_at = {f: k for k, (f, *_ ) in enumerate(PARTS)}
ONLY = os.environ.get('ONLY')
atlas = []
for p in meta:
    if ONLY and p['folio'] not in ONLY.split(','):
        continue
    if p['folio'] in part_at:
        atlas.append(part_page(part_at[p['folio']]))
    atlas.append(folio_page(p))

exec(open(os.path.join(HERE, 'chapters3.py'), encoding='utf-8').read())

css = open(os.path.join(HERE, 'style_base.css'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>مخطوطة فوينيتش: الأطلس الكامل والتحليل الشامل</title>
<style>{css}</style></head><body>{FRONT}{CHAPTERS_BEFORE}<div class="atlas">{"".join(atlas)}</div>{CHAPTERS_AFTER}{BACK}
<script>window.addEventListener('load',()=>{{document.querySelectorAll('section.fp').forEach(e=>{{if(e.scrollHeight>e.clientHeight+2)e.setAttribute('data-of','1')}})}});</script>
</body></html>'''
open(os.path.join(OUT, 'voynich_book3.html'), 'w', encoding='utf-8').write(doc)
print('ok', len(atlas), 'atlas sections; toc known:', len(PG))
