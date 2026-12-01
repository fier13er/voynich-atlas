# Native SVG charts in the book's style (edition 4). Executed inside build_book.py (shares globals: OUT, E, DS, SC ...).
REAL, VOY, FAKE, SHUF, GOOD, ACC, INK, MUTE, GRID = '#27406b', '#b5651d', '#9c9282', '#cfc6b6', '#3f6a37', '#7b2437', '#2b2118', '#7d6a50', '#e8dcc4'
T4 = json.load(open(os.path.join(OUT, 'tests3.json'), encoding='utf-8'))
RES = json.load(open(os.path.join(OUT, 'results.json'), encoding='utf-8'))
ARB = json.load(open(os.path.join(OUT, 'arabic_results.json'), encoding='utf-8'))
ALL = json.load(open(os.path.join(OUT, 'all_languages.json'), encoding='utf-8'))
HMM = json.load(open(os.path.join(OUT, 'hmm_results.json'), encoding='utf-8'))
BF = json.load(open(os.path.join(OUT, 'best_fake.json'), encoding='utf-8'))
NH = json.load(open(os.path.join(OUT, 'null_hunt.json'), encoding='utf-8'))
AN = json.load(open(os.path.join(OUT, 'anagram_test.json'), encoding='utf-8'))
ATL = json.load(open(os.path.join(OUT, 'atlas.json'), encoding='utf-8'))
T5 = json.load(open(os.path.join(OUT, 'tests4.json'), encoding='utf-8'))

def svg(w, h, body, width_mm=148):
    return f'<svg viewBox="0 0 {w} {h}" style="width:{width_mm}mm;max-width:100%" class="ch4">{body}</svg>'
def tx(x, y, s, size=11, anchor='end', fill=INK, ar=True, weight='normal'):
    fam = 'Noto Naskh Arabic' if ar else 'DejaVu Sans'
    if ar:   # right-to-left run: 'end' (right edge) becomes 'start' in rtl
        anchor = {'end': 'start', 'start': 'end'}.get(anchor, anchor)
        return f'<text x="{x:.1f}" y="{y:.1f}" direction="rtl" unicode-bidi="embed" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'
def num(v, d=0, pct=False):
    s = f'{v:.{d}f}'
    return s + ('%' if pct else '')

def hbars(rows, vmax=None, W=620, label_w=210, row_h=23, d=0, pct=False, title=None, note=None, ticks=None):
    """rows: (label, value, color[, extra_text]) -- RTL bars growing to the left from the label column"""
    vmax = vmax or max(r[1] for r in rows) * 1.08 or 1
    top = 30 if title else 6
    x0 = W - label_w - 10; span = x0 - 60
    out = []
    if title:
        out.append(tx(W - 4, 18, title, 13, weight='bold'))
    gl = ticks or [vmax * k / 4 for k in range(5)]
    for g in gl:
        x = x0 - span * g / vmax
        out.append(f'<line x1="{x:.1f}" y1="{top - 2}" x2="{x:.1f}" y2="{top + row_h * len(rows)}" stroke="{GRID}" stroke-width="1"/>')
        out.append(tx(x, top + row_h * len(rows) + 13, num(g, d, pct), 9, 'middle', MUTE, ar=False))
    for i, r in enumerate(rows):
        lab, v, c = r[0], r[1], r[2]
        y = top + i * row_h
        w = span * max(v, 0) / vmax
        out.append(tx(W - 4, y + row_h * 0.62, lab, 11))
        out.append(f'<rect x="{x0 - w:.1f}" y="{y + 5:.1f}" width="{w:.1f}" height="{row_h - 10:.1f}" rx="3" fill="{c}"/>')
        out.append(tx(x0 - w - 5, y + row_h * 0.62, num(v, d, pct) + (r[3] if len(r) > 3 else ''), 10, 'end', INK, ar=False, weight='bold'))
    h = top + row_h * len(rows) + 22
    if note:
        out.append(tx(W - 4, h + 4, note, 9, fill=MUTE)); h += 14
    return svg(W, h, ''.join(out))

def legend(items, W=620, y=12):
    out, x = [], W - 6
    for lab, c in items:
        out.append(f'<rect x="{x - 10}" y="{y - 8}" width="10" height="10" rx="2" fill="{c}"/>')
        out.append(tx(x - 14, y + 1, lab, 10))
        x -= 16 + 7.2 * len(lab) + 18
    return ''.join(out)

def strips(groups, xmin, xmax, W=620, label_w=170, row_h=40, pct=True, title=None, marks=None):
    """groups: (label, [values], color) -> dot strips"""
    import random as _r
    rr = _r.Random(3)
    top = 34 if title else 10
    x1 = W - label_w - 10; x0 = 20
    sc = lambda v: x0 + (x1 - x0) * (v - xmin) / (xmax - xmin)
    out = []
    if title:
        out.append(tx(W - 4, 18, title, 13, weight='bold'))
    for k in range(5):
        v = xmin + (xmax - xmin) * k / 4; x = sc(v)
        out.append(f'<line x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + row_h * len(groups)}" stroke="{GRID}"/>')
        out.append(tx(x, top + row_h * len(groups) + 13, num(v * (100 if pct else 1), 0 if pct else 1, pct), 9, 'middle', MUTE, ar=False))
    for i, (lab, vals, c) in enumerate(groups):
        y = top + i * row_h + row_h / 2
        out.append(tx(W - 4, y + 4, lab, 11))
        for v in vals:
            out.append(f'<circle cx="{sc(v):.1f}" cy="{y + rr.uniform(-9, 9):.1f}" r="{4 if len(vals) > 3 else 6}" fill="{c}" fill-opacity="0.75" stroke="#fff" stroke-width="0.8"/>')
        if marks and lab in marks:
            out.append(tx(sc(vals[0]), y - 12, marks[lab], 9, 'middle', INK))
    return svg(W, top + row_h * len(groups) + 22, ''.join(out))

# ---------------------------------------------------------------- 1. fingerprint (small multiples)
FP_NAMES = [('Voynich (EVA)', 'فوينيتش (EVA)', VOY), ('Voynich (merged glyphs)', 'فوينيتش (رموز مدمجة)', VOY), ('Arabic', 'العربية (كليلة ودمنة)', REAL),
            ('Latin', 'اللاتينية', REAL), ('Italian', 'الإيطالية', REAL), ('Spanish', 'الإسبانية', REAL), ('French', 'الفرنسية', REAL),
            ('German', 'الألمانية', REAL), ('English', 'الإنجليزية', REAL), ('Shuffled letters (control)', 'حروف فوينيتش مخلوطة', SHUF)]
def fig_fingerprint():
    panels = [('h2', 'صعوبة توقع الحرف التالي (بت)', 2, False), ('pos_entropy', 'حرية موضع الحرف في الكلمة (0 إلى 1)', 2, False),
              ('repeat', 'تكرار الكلمة مرتين متتاليتين', 2, True), ('neighbor_sim', 'كلمات لها توأم يختلف بحرف واحد', 0, True)]
    cells = []
    for key, title, d, pct in panels:
        rows = []
        for k, lab, c in FP_NAMES:
            v = RES['results'][k][key]
            rows.append((lab, v * 100 if pct else v, c))
        cells.append(f'<div class="cf">{hbars(rows, d=d, pct=pct, title=title, W=600, label_w=200, row_h=22)}</div>')
    return f'<div class="cgrid">{"".join(cells)}</div>'

# ---------------------------------------------------------------- 2. Arabic test
def fig_arabic():
    lab = {'Arabic, encrypted by us (validation)': ('عربي حقيقي شفّرناه بأنفسنا', REAL), 'Voynich, left-to-right': ('فوينيتش من اليسار لليمين', VOY),
           'Voynich, right-to-left': ('فوينيتش من اليمين لليسار', VOY), 'Voynich, all text (34k words)': ('فوينيتش، النص كاملاً', VOY),
           'Voynich-like gibberish (no meaning)': ('نص مزيف يقلد فوينيتش بلا معنى', FAKE), 'Shuffled Voynich letters (chance)': ('حروف فوينيتش مخلوطة', SHUF),
           'Latin, encrypted (wrong language)': ('نص لاتيني مشفّر (لغة خاطئة)', SHUF)}
    rows = [(lab[k][0], 100 * ARB[k]['match_3plus'], lab[k][1]) for k in lab if k in ARB and 'match_3plus' in ARB[k]]
    c = ARB['_consistency']
    rows2 = [('عربي حقيقي شفّرناه بأنفسنا', 100 * c['Arabic, encrypted by us (validation)'], REAL), ('فوينيتش', 100 * c['Voynich (all text)'], VOY),
             ('نص مزيف بلا معنى', 100 * c['Voynich-like gibberish (no meaning)'], FAKE)]
    return (hbars(rows, 100, pct=True, title='كم كلمة من النص المفكوك كلمة عربية حقيقية؟ (3 أحرف فأكثر)', ticks=[0, 25, 50, 75, 100])
            + hbars(rows2, 100, pct=True, title='هل المفتاح ثابت؟ نسبة الحروف التي فُكّت بالطريقة نفسها في نصفي النص', ticks=[0, 25, 50, 75, 100]))

# ---------------------------------------------------------------- 3. 100 languages
LANGS = ALL['languages']
OK = [x for x in LANGS if x['validation_rate'] >= 0.8]
BAD = [x for x in LANGS if x['validation_rate'] < 0.8]
def fig_world():
    a = strips([('نص حقيقي من اللغة نفسها شفّرناه', [x['validation_rate'] for x in OK], REAL), ('فوينيتش', [x['voynich_rate'] for x in OK], VOY),
                ('نص مزيف بلا معنى', [x['gibberish_rate'] for x in OK], FAKE)], 0, 1,
               title=f'كسر الشفرة في {len(OK)} لغة: كم كلمة مفكوكة كلمة حقيقية؟ (كل نقطة لغة)')
    m = ALL['meaning']
    cl = [x['clustering'] for x in LANGS]; od = [x['order_info'] for x in LANGS]
    b = strips([('100 لغة حقيقية', cl, FAKE), ('فوينيتش', [m['Voynich']['clustering']], VOY), ('نص مزيف بلا معنى', [m['Voynich-like gibberish']['clustering']], INK)],
               -0.05, 0.8, pct=False, title='هل تتجمع الكلمات حسب الموضوع؟ (بت لكل كلمة، الأعلى أقوى)', row_h=36)
    c = strips([('100 لغة حقيقية', od, FAKE), ('فوينيتش', [m['Voynich']['order_info']], VOY), ('نص مزيف بلا معنى', [m['Voynich-like gibberish']['order_info']], INK)],
               -0.05, 1.4, pct=False, title='كم معلومة يحملها ترتيب الكلمات المتجاورة؟ (بت، الأعلى أقوى)', row_h=36)
    return a + b + c

# ---------------------------------------------------------------- 4. merged-glyph decoder, 12 languages
AR_LANG = {'Latin': 'اللاتينية', 'Greek': 'اليونانية', 'Coptic-NT': 'القبطية', 'Syriac-NT': 'السريانية', 'Hebrew': 'العبرية', 'Arabic': 'العربية',
           'Farsi': 'الفارسية', 'Turkish': 'التركية', 'Italian': 'الإيطالية', 'German': 'الألمانية', 'Czech': 'التشيكية', 'Hungarian': 'المجرية'}
def fig_merged():
    W, label_w, row_h, top = 620, 120, 26, 40
    x1 = W - label_w - 10; x0 = 20
    sc = lambda v: x0 + (x1 - x0) * v
    out = [tx(W - 4, 16, 'نسبة الكلمات الحقيقية (3 أحرف فأكثر) بعد فك الشفرة بأداة الدمج', 13, weight='bold'),
           legend([('نص حقيقي شفّرناه بالدمج', REAL), ('فوينيتش', VOY), ('نص مزيف بلا معنى', FAKE)], W, 32)]
    for k in range(5):
        x = sc(k / 4)
        out.append(f'<line x1="{x:.1f}" y1="{top + 4}" x2="{x:.1f}" y2="{top + 8 + row_h * len(HMM)}" stroke="{GRID}"/>' + tx(x, top + 22 + row_h * len(HMM), f'{k * 25}%', 9, 'middle', MUTE, ar=False))
    for i, r in enumerate(HMM):
        y = top + 12 + i * row_h + row_h / 2
        v, g, vo = r['validation_rate'], r['gibberish_rate'], r['voynich_rate']
        out.append(tx(W - 4, y + 4, AR_LANG.get(r['language'], r['language']), 11))
        out.append(f'<line x1="{sc(min(g, vo, v)):.1f}" y1="{y}" x2="{sc(max(g, vo, v)):.1f}" y2="{y}" stroke="{GRID}" stroke-width="3"/>')
        for val, c in ((g, FAKE), (v, REAL), (vo, VOY)):
            out.append(f'<circle cx="{sc(val):.1f}" cy="{y}" r="6" fill="{c}" stroke="#fff" stroke-width="1"/>')
        out.append(tx(sc(vo), y - 9, f'{100 * vo:.0f}%', 8.5, 'middle', VOY, ar=False, weight='bold'))
    return svg(W, top + 30 + row_h * len(HMM), ''.join(out))

# ---------------------------------------------------------------- 5. best fake
def fake_rows():
    names = [('h2', 'صعوبة توقع الحرف التالي (بت)', 2), ('pos_entropy', 'حرية موضع الحرف في الكلمة', 2), ('neighbor_sim', 'كلمات لها توأم بحرف واحد', 2),
             ('repeat', 'تكرار الكلمة مرتين متتاليتين', 4), ('ttr', 'تنوع المفردات', 2), ('mean_len', 'متوسط طول الكلمة', 2),
             ('clustering', 'تجمع الكلمات حسب الموضوع', 2), ('local_order', 'رابط الكلمة بما بعدها', 3)]
    rows = []
    for k, t, d in names:
        v, fk = BF['target'][k], BF['best']['measures'][k]
        rel = abs(fk - v) / abs(v) if v else 0
        rows.append((t, f'{v:.{d}f}', f'{fk:.{d}f}', rel <= 0.15))
    return rows
def fig_fake():
    rows = fake_rows()
    body = ''.join(f'<tr><td>{t}</td><td class="vv">{v}</td><td>{fk}</td><td><span class="jd {"ok" if c else "no"}">{"قريب" if c else "بعيد"}</span></td></tr>' for t, v, fk, c in rows)
    return ('<table class="fake"><thead><tr><th>المقياس</th><th>فوينيتش</th><th>أفضل نص مزيف</th><th>الحكم</th></tr></thead>'
            f'<tbody>{body}</tbody></table><p class="cap">«قريب»: الفرق أقل من 15% من قيمة فوينيتش.</p>')

# ---------------------------------------------------------------- 6. nulls + anagram
def fig_nulls():
    vl, vi, vv = NH['validation_Latin'], NH['validation_Italian'], NH['voynich_glyphs']
    def best(d): return max(r['dorder'] for r in d['rows'])
    rows = [('لاتيني فيه رمز تضليل خبّأناه', best(vl), REAL), ('إيطالي فيه رمز تضليل خبّأناه', best(vi), REAL), ('فوينيتش: أفضل رمز مرشّح', best(vv), VOY)]
    a = hbars(rows, d=3, title='هل فيه رمز وُضع للتضليل؟ كم يزيد ترابط الكلمات لو حذفنا الرمز المشتبه')
    rows2 = []
    AR_ = T5['anagram_robust']
    for L, lab in (('Hebrew', 'العبرية'), ('Arabic', 'العربية')):
        d = AN[L]; r = AR_[L]
        vr, gr = r['voynich_runs'], r['gibberish_runs']
        rows2 += [(f'{lab}: نص حقيقي مخلوط الحروف', 100 * d['validation']['rate_3plus'], REAL),
                  (f'{lab}: فوينيتش (3 تشغيلات)', 100 * sum(vr) / len(vr), VOY, f'  ({100 * min(vr):.0f}–{100 * max(vr):.0f})'),
                  (f'{lab}: {len(gr)} نصوص مزيفة بلا معنى', 100 * sum(gr) / len(gr), FAKE, f'  ({100 * min(gr):.0f}–{100 * max(gr):.0f})')]
    b = hbars(rows2, 100, pct=True, title='اختبار ادعاء «لغة بحروف مخلوطة»: كم كلمة توجد في القاموس لو سُمح بأي ترتيب للحروف؟', ticks=[0, 25, 50, 75, 100])
    return a + b

# ---------------------------------------------------------------- 7. glyph atlas as a native table
def fig_atlas():
    G = ATL['glyphs']
    if isinstance(G, str):
        import ast
        G = ast.literal_eval(G)
    def cell(v, mx=1.0, base='39,64,107'):
        a = min(abs(v) / mx, 1)
        col = '#fff' if a > 0.55 else INK
        return f'<td style="background:rgba({base},{0.08 + 0.8 * a:.2f});color:{col}">'
    def xcell(v):
        if v >= 1:
            a = min((v - 1) / 3, 1); return f'<td style="background:rgba(181,101,29,{0.08 + 0.8 * a:.2f});color:{"#fff" if a > .55 else INK}">'
        a = min((1 - v) / 0.9, 1); return f'<td style="background:rgba(39,64,107,{0.08 + 0.8 * a:.2f});color:{"#fff" if a > .55 else INK}">'
    rows = ''
    for g in G[:22]:
        rows += (f'<tr><td><span class="vgl">{E(g["glyph"])}</span> <span class="eva">{E(g["glyph"])}</span></td>'
                 + cell(g['word_start']) + f'{100 * g["word_start"]:.0f}%</td>' + cell(g['word_middle']) + f'{100 * g["word_middle"]:.0f}%</td>'
                 + cell(g['word_end']) + f'{100 * g["word_end"]:.0f}%</td>'
                 + xcell(g['line_first_x']) + f'×{g["line_first_x"]:.1f}</td>' + xcell(g['line_last_x']) + f'×{g["line_last_x"]:.1f}</td>'
                 + xcell(g['par_first_x']) + f'×{g["par_first_x"]:.1f}</td></tr>')
    return ('<table class="heat"><thead><tr><th>الرمز</th><th>أول الكلمة</th><th>وسطها</th><th>آخرها</th><th>أول السطر</th><th>آخر السطر</th><th>أول الفقرة</th></tr></thead>'
            f'<tbody>{rows}</tbody></table><p class="cap">الأعمدة الثلاثة الأولى: أين يقع الرمز داخل الكلمة. الأعمدة الثلاثة الأخيرة: كم مرة يزيد (برتقالي) أو يقل (أزرق) عن المتوقع في أول السطر وآخره وأول الفقرة.</p>')

# ---------------------------------------------------------------- new figures
def fig_same_language():
    s = T4['same_language']['B_sim']
    rows = [('داخل القسم البيولوجي', s['within_bio'], SC['B']), ('داخل الوصفات', s['within_recipes'], SC['S']), ('داخل نباتات اللغة B', s['within_herbalB'], SC['H']),
            ('البيولوجي والوصفات', s['bio_recipes'], ACC), ('نباتات B والبيولوجي', s['herbalB_bio'], FAKE), ('نباتات B والوصفات', s['herbalB_recipes'], FAKE)]
    return hbars(rows, d=2, title='داخل «اللغة B» وحدها: متوسط تشابه المفردات بين الصفحات', label_w=200)
def fig_line_test():
    lt = T4['line_test']['voynich']; LM = T5['latin_mss_lines']['pooled']
    W, label_w, row_h, top = 620, 230, 40, 44
    x0 = W - label_w - 10; span = x0 - 60
    vmax = 0.2
    out = [tx(W - 4, 16, 'الترابط بين آخر حرف في الكلمة وأول حرف في التي تليها (بت)', 13, weight='bold'),
           legend([('داخل السطر', REAL), ('عبر نهاية السطر', VOY)], W, 34)]
    items = [('فوينيتش: كل الفقرات', lt['within'], lt['across']),
             (f'{T5["latin_mss_lines"]["n_mss_all"]} مخطوطة لاتينية بأسطرها الأصلية', LM['within'], LM['across']),
             ('المخطوطات نفسها: الفواصل بين كلمتين تامتين فقط', LM['within_k2'], LM['across_whole'])]
    for i, (lab, a, b) in enumerate(items):
        y = top + i * row_h
        out.append(tx(W - 4, y + 22, lab, 11))
        for j, (v, c) in enumerate(((a, REAL), (b, VOY))):
            w = span * max(v, 0) / vmax
            out.append(f'<rect x="{x0 - w:.1f}" y="{y + 6 + j * 15}" width="{max(w, 1.5):.1f}" height="12" rx="2" fill="{c}"/>' + tx(x0 - w - 4, y + 16 + j * 15, f'{v:.3f}', 9, 'end', INK, ar=False))
    return svg(W, top + row_h * len(items) + 8, ''.join(out))
ANC = '#3f6a37'
def fig_list_prose():
    LP = dict(T4['list_vs_prose']['texts'])
    for k_, v_ in T5.get('latin_ms_lists', {}).items():
        LP['MS ' + k_] = {'order_info': v_['order_info']}
    nm = {'MS H318': ('مخطوطة طبية: مونبلييه H318', ANC), 'MS Latin16195': ('مخطوطة طبية: باريس 16195', ANC), 'MS CLM13027': ('مخطوطة طبية: ميونخ 13027', ANC),'Apicius (recipes)': ('أبيكيوس: وصفات طبخ', REAL), 'Isidore XVII (plants, entries)': ('إيسيدور: مداخل نباتات', REAL), 'Secretum secretorum (prose treatise)': ('سر الأسرار: نثر', REAL),
          'Adso (prose letter)': ('أدسو: رسالة نثرية', REAL), 'Albert of Aix (chronicle)': ('ألبرت الإكسي: تاريخ', REAL), 'Voynich A': ('فوينيتش A', VOY), 'Voynich B': ('فوينيتش B', VOY),
          'Fake: self-citation': ('مزيف: نسخ وتعديل', FAKE), 'Fake: Markov gibberish': ('مزيف: سلاسل حروف عشوائية', FAKE)}
    W, label_w, row_h, top = 620, 170, 26, 34
    x1 = W - label_w - 10; x0 = 30; vmin, vmax = -0.05, 0.9
    sc = lambda v: x0 + (x1 - x0) * (v - vmin) / (vmax - vmin)
    out = [tx(W - 4, 16, f'معلومات ترتيب الكلمات (بت) في نوافذ من {T4["list_vs_prose"]["ntok"]:,} كلمة: النقطة المتوسط، والخط من أقل نافذة لأعلاها', 12, weight='bold')]
    for k in range(4):
        x = sc(k * 0.3)
        out.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + row_h * len(LP)}" stroke="{GRID}" stroke-width="{1.6 if k == 0 else 1}"/>' + tx(x, top + row_h * len(LP) + 13, f'{k * 0.3:.1f}', 9, 'middle', MUTE, ar=False))
    for i, (k, v) in enumerate(sorted(LP.items(), key=lambda kv: kv[1]['order_info'][1])):
        y = top + i * row_h + row_h / 2
        lab, c = nm[k]
        lo, mid, hi = v['order_info']
        lo = max(lo, vmin)
        out.append(tx(W - 4, y + 4, lab, 11) + f'<line x1="{sc(lo):.1f}" y1="{y}" x2="{sc(hi):.1f}" y2="{y}" stroke="{c}" stroke-width="3"/>'
                   + f'<circle cx="{sc(mid):.1f}" cy="{y}" r="6" fill="{c}" stroke="#fff"/>' + tx(sc(hi) + 6, y + 4, f'{mid:.2f}', 9, 'start', INK, ar=False))
    return svg(W, top + row_h * len(LP) + 22, ''.join(out))
def fig_family():
    ft = T4['family_test']
    return stat_tiles([(f'{ft["obs"]:+.4f}', 'فرق التشابه: صفحات الفصيلة نفسها مقابل غيرها'), (f'{ft["null_95"]:+.4f}', 'الحد الذي تتجاوزه الصدفة 5٪ من المرات'),
                       (f'{ft["p"]:.2f}', 'قيمة p (احتمال أن تعطي الصدفة نتيجة مثلها أو أقوى)')])
def stat_tiles(items):
    return '<div class="tiles">' + ''.join(f'<div class="tile"><b>{v}</b><span>{t}</span></div>' for v, t in items) + '</div>'

# ---------------------------------------------------------------- 2026 additions
def _load(name):
    p = os.path.join(OUT, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
T6 = _load('tests5.json'); WM = _load('world_map.json'); LAB = _load('lab.json'); T7_ = _load('tests6.json')
ANC, GEN, UND = '#3f6a37', '#c47a1c', '#6b4c8a'
def _shape(kind, x, y, c, r=3.2):
    if kind == 'sq':
        return f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="{c}" stroke="#fff" stroke-width="0.8"/>'
    if kind == 'tri':
        return f'<path d="M{x},{y - r * 1.25} L{x + r * 1.15},{y + r * 0.85} L{x - r * 1.15},{y + r * 0.85} Z" fill="{c}" stroke="#fff" stroke-width="0.8"/>'
    if kind == 'dia':
        return f'<path d="M{x},{y - r * 1.3} L{x + r * 1.1},{y} L{x},{y + r * 1.3} L{x - r * 1.1},{y} Z" fill="{c}" stroke="#fff" stroke-width="0.8"/>'
    if kind == 'star':
        import math as _m
        pts = ' '.join(f'{x + (r * 2.2 if i % 2 == 0 else r) * _m.sin(i * _m.pi / 5):.1f},{y - (r * 2.2 if i % 2 == 0 else r) * _m.cos(i * _m.pi / 5):.1f}' for i in range(10))
        return f'<polygon points="{pts}" fill="{c}" stroke="#fff" stroke-width="0.9"/>'
    return f'<circle cx="{x}" cy="{y}" r="{r * 0.62}" fill="{c}" fill-opacity="0.55"/>'
AR_NAMES = {'Voynich A': 'فوينيتش A', 'Voynich B': 'فوينيتش B', 'Generated: verbose cipher (Naibbe, Greshko 2025)': 'شفرة نايبي',
            'Latin manuscripts, abbreviated (CREMMA)': 'مخطوطات لاتينية بالاختصارات', 'Classical Arabic (Kalila wa Dimna)': 'العربية الفصحى (كليلة ودمنة)',
            'Linear A (undeciphered)': 'الخطية أ', 'Etruscan (read, not understood)': 'الإتروسكية', 'Latin': 'اللاتينية (الفولغاتا)',
            'Hebrew, Ancient': 'العبرية القديمة', 'Greek, Ancient': 'اليونانية القديمة', 'Gothic': 'القوطية', 'Old Church Slavonic': 'السلافية الكنسية',
            'Old Norse (Edda)': 'النوردية القديمة', 'Middle High German (Nibelungenlied)': 'الألمانية الوسيطة', 'Coptic': 'القبطية', 'Sanskrit': 'السنسكريتية',
            'Classical Armenian': 'الأرمنية الكلاسيكية', 'Ancient Greek (Herodotus)': 'يونانية هيرودوت', 'Fore': 'فوري (بابوا)', 'Shawi': 'شاوي (البيرو)',
            'Generated: syllabary (Latin in CV signs)': 'كتابة مقطعية', 'Generated: abjad (Latin without vowels)': 'أبجدية بلا حروف علة',
            'Generated: constructed language (prefix-root-suffix)': 'لغة مصطنعة', 'Generated: improvised gibberish (simulated)': 'كلام مرتجل بلا معنى',
            'Generated: Cardan grille (after Rugg 2004)': 'شبكة كاردان (رغ)', 'Generated: self-citation (after Timm & Schinner)': 'النسخ والتعديل',
            'Generated: Markov gibberish from Voynich words': 'سلاسل من كلمات فوينيتش', 'Czech': 'التشيكية (1613)', 'Italian': 'الإيطالية (1885)',
            'Arabic, Standard': 'العربية الحديثة'}
def fig_world_map():
    rows = [r for r in WM['rows'] if 'characters as units' not in r.get('note', '')]
    W, H, L, B, T = 620, 430, 52, 46, 34
    x0, x1, y0, y1 = 1.9, 4.0, 1.6, 11.4
    X = lambda v: L + (W - L - 14) * (min(max(v, x0), x1) - x0) / (x1 - x0)
    Y = lambda v: H - B - (H - B - T) * (min(max(v, y0), y1) - y0) / (y1 - y0)
    out = [tx(W - 4, 16, 'كل نص نقطة: أفقياً سهولة توقّع الحرف التالي، وعمودياً طول الكلمة', 12.5, weight='bold')]
    for k in range(0, 5):
        v = x0 + k * (x1 - x0) / 4; xx = X(v)
        out.append(f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{H - B}" stroke="{GRID}"/>' + tx(xx, H - B + 13, f'{v:.1f}', 9, 'middle', MUTE, ar=False))
    for v in range(2, 12, 2):
        yy = Y(v); out.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W - 14}" y2="{yy:.1f}" stroke="{GRID}"/>' + tx(L - 5, yy + 3, str(v), 9, 'end', MUTE, ar=False))
    out.append(tx((L + W) / 2, H - 12, '← الحرف التالي أسهل توقعاً          المعلومات في كل حرف (بت)          الحرف التالي أصعب توقعاً →', 9.5, 'middle', MUTE))
    out.append(f'<text x="14" y="{(T + H - B) / 2}" font-size="9.5" fill="{MUTE}" text-anchor="middle" transform="rotate(-90 14 {(T + H - B) / 2})" direction="rtl" unicode-bidi="embed">طول الكلمة (حروف)</text>')
    style = {'living': ('dot', REAL), 'ancient': ('sq', ANC), 'generated': ('tri', GEN), 'undeciphered': ('dia', UND), 'voynich': ('star', ACC)}
    for grp in ['living', 'ancient', 'undeciphered', 'generated', 'voynich']:
        for r in rows:
            if r['group'] != grp:
                continue
            kind, c = style[grp]
            out.append(_shape(kind, X(r['h2']), Y(r['wl']), c, 3.2 if grp != 'living' else 3.0))
    lab = ['Voynich A', 'Voynich B', 'Generated: verbose cipher (Naibbe, Greshko 2025)', 'Latin manuscripts, abbreviated (CREMMA)', 'Classical Arabic (Kalila wa Dimna)',
           'Linear A (undeciphered)', 'Latin', 'Hebrew, Ancient', 'Generated: abjad (Latin without vowels)', 'Generated: syllabary (Latin in CV signs)',
           'Generated: constructed language (prefix-root-suffix)', 'Generated: Cardan grille (after Rugg 2004)', 'Generated: self-citation (after Timm & Schinner)']
    placed = []
    for nm in lab:
        r = next((q for q in rows if q['name'] == nm), None)
        if not r:
            continue
        xx, yy = X(r['h2']), Y(r['wl'])
        dy = -9
        while any(abs(yy + dy - py) < 10 and abs(xx - px) < 80 for px, py in placed):
            dy += 11 if dy > 0 else -11
            if abs(dy) > 50: dy = 12
        placed.append((xx, yy + dy))
        out.append(f'<line x1="{xx:.1f}" y1="{yy:.1f}" x2="{xx:.1f}" y2="{yy + dy + (3 if dy < 0 else -8):.1f}" stroke="{MUTE}" stroke-width="0.5"/>')
        out.append(tx(xx + (4 if xx < W / 2 else -4), yy + dy, AR_NAMES.get(nm, nm), 8.6, 'start' if xx < W / 2 else 'end', INK, weight='bold' if 'Voynich' in nm else 'normal')
                   .replace('<text ', '<text stroke="#f5eedd" stroke-width="3.4" stroke-linejoin="round" paint-order="stroke" ', 1))
    n = {g: sum(1 for r in rows if r['group'] == g) for g in style}
    leg = [(f'لغات حية ({n["living"]})', REAL), (f'قديمة ووسيطة ({n["ancient"]})', ANC), (f'غير مفكوكة ({n["undeciphered"]})', UND), (f'أنظمة مولّدة ({n["generated"]})', GEN), ('فوينيتش', ACC)]
    xx = W - 8
    for lb, c in leg:
        kind = next(k for g, (k, cc) in style.items() if cc == c)
        out.append(_shape(kind, xx - 4, 29, c, 3.2)); out.append(tx(xx - 12, 32, lb, 9))
        xx -= 26 + 6.4 * len(lb)
    return svg(W, H, ''.join(out))

def fig_lab():
    W, row_h, top = 620, 27, 40
    rows = [('نص لاتيني حقيقي مشفّر (اختبار للأداة)', max(LAB['control']['B_window']), GOOD),
            (f'فوينيتش، النصف الثاني: أفضل فرضية من {LAB["n_hypotheses"]:,}', LAB['B']['max_window'], VOY),
            ('فوينيتش: الفرضية رقم 99 في المئة', LAB['B']['p99_window'], VOY),
            (f'نص مزيف بلا معنى: أفضل فرضية من {LAB["n_hypotheses"]:,}', LAB['fake']['max_window'], FAKE),
            ('نص مزيف: الفرضية رقم 99 في المئة', LAB['fake']['p99_window'], FAKE)]
    return hbars([(a, 100 * b, c) for a, b, c in rows], vmax=100, pct=True,
                 title='أفضل مقطع من 100 كلمة: نسبة الكلمات الحقيقية المترابطة بعد فك النص بمفتاح مجمّد')

def fig_positions():
    P = T6['positions']
    rows = [('رموز فوينيتش', 100 * P['Voynich']['rigid_share'], VOY), ('حروف اللاتينية', 100 * P['Latin']['rigid_share'], REAL), ('حروف العربية', 100 * P['Arabic']['rigid_share'], REAL)]
    return hbars(rows, vmax=100, pct=True, title='نسبة الحروف التي يلتزم 80% منها على الأقل موضعاً واحداً في الكلمة (أول أو وسط أو آخر)')

def fig_kindi():
    K = T6['alkindi']
    v = [x[1] for x in K['voynich_rank'][:18]]; a = [x[1] for x in K['arabic_rank'][:18]]
    W, H, L, B, T = 620, 250, 40, 40, 36
    n = len(v); bw = (W - L - 20) / n
    vmax = max(v + a) * 1.1
    Y = lambda val: H - B - (H - B - T) * val / vmax
    out = [tx(W - 4, 16, 'تكرار الرموز مرتبة من الأكثر إلى الأقل: فوينيتش والعربية', 12.5, weight='bold'),
           legend([('رموز فوينيتش', VOY), ('حروف العربية (كليلة ودمنة)', REAL)], W, 32)]
    for k in range(0, 4):
        val = k * 0.05
        if val > vmax: break
        yy = Y(val); out.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W - 10}" y2="{yy:.1f}" stroke="{GRID}"/>' + tx(L - 4, yy + 3, f'{100 * val:.0f}%', 9, 'end', MUTE, ar=False))
    for i in range(n):
        x = L + i * bw
        out.append(f'<rect x="{x + 2:.1f}" y="{Y(v[i]):.1f}" width="{bw / 2 - 2.5:.1f}" height="{H - B - Y(v[i]):.1f}" rx="1.5" fill="{VOY}"/>')
        out.append(f'<rect x="{x + bw / 2:.1f}" y="{Y(a[i]):.1f}" width="{bw / 2 - 2.5:.1f}" height="{H - B - Y(a[i]):.1f}" rx="1.5" fill="{REAL}"/>')
        out.append(f'<text x="{x + bw / 4 + 1:.1f}" y="{H - B + 13}" font-size="10" font-family="Fairfax EVA HD" fill="{INK}" text-anchor="middle">{K["voynich_rank"][i][0]}</text>')
        out.append(tx(x + 3 * bw / 4 - 1, H - B + 26, K['arabic_rank'][i][0], 10, 'middle'))
    return svg(W, H, ''.join(out))

def fig_slots():
    """Share of word tokens that follow one fixed order of twelve slots, against mean word length (in runs of glyphs/letters)."""
    S = T7_['slots']
    pts = [t for t in S['texts']]
    W, H, L, B, T = 620, 360, 52, 46, 34
    x0, x1, y0, y1 = 2.0, 7.0, 0.1, 1.0
    X = lambda v: L + (W - L - 14) * (min(max(v, x0), x1) - x0) / (x1 - x0)
    Y = lambda v: H - B - (H - B - T) * (min(max(v, y0), y1) - y0) / (y1 - y0)
    out = [tx(W - 4, 16, 'كم كلمة تتبع ترتيباً واحداً ثابتاً من اثنتي عشرة خانة؟', 12.5, weight='bold')]
    for k in range(6):
        v = x0 + k; xx = X(v)
        out.append(f'<line x1="{xx:.1f}" y1="{T}" x2="{xx:.1f}" y2="{H - B}" stroke="{GRID}"/>' + tx(xx, H - B + 13, str(int(v)), 9, 'middle', MUTE, ar=False))
    for v in (0.2, 0.4, 0.6, 0.8, 1.0):
        yy = Y(v); out.append(f'<line x1="{L}" y1="{yy:.1f}" x2="{W - 14}" y2="{yy:.1f}" stroke="{GRID}"/>' + tx(L - 5, yy + 3, f'{100 * v:.0f}%', 9, 'end', MUTE, ar=False))
    for t in pts:
        c = REAL if t['group'] == 'living' else ANC if t['group'] == 'ancient' else GEN
        out.append(_shape('dot' if t['group'] == 'living' else 'tri' if t['group'] == 'generated' else 'sq', X(t['wl_runs']), Y(t['coverage']), c, 3.4))
    vw = S['voynich'].get('wl_runs', 4.0)
    out.append(_shape('star', X(vw), Y(S['voynich']['coverage']), VOY, 4.2))
    out.append(tx(X(vw) - 9, Y(S['voynich']['coverage']) - 6, 'فوينيتش', 10.5, 'end', INK, weight='bold'))
    out.append(tx((L + W) / 2, H - 12, 'متوسط طول الكلمة (بالحروف، بعد دمج الحرف المكرر)', 10, 'middle', MUTE))
    out.append(legend([('لغات حية', REAL), ('نصوص مولّدة', GEN), ('فوينيتش', VOY)], W, H - 4))
    return svg(W, H, ''.join(out))
