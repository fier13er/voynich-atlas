"""
Professional edition: one full page per manuscript page, front matter, part dividers,
running headers, table of contents with page numbers (two-pass).
Usage: python3 build_book2.py <data_dir> <out_dir> [pass2]
"""
import sys, os, re, json, math, html, subprocess
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, HERE)
import page_visuals as PV
import plants as PL
import deep as DP
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
E = html.escape
OUTA = os.path.abspath(OUT)
PAGES = os.path.join(OUTA, 'pages')

# ------------------------------------------------------------------ text data per page
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
ptext, plines, plabels, pfirst, ppars, pfw = defaultdict(list), Counter(), Counter(), {}, Counter(), {}
pparl, plabw, plt = defaultdict(list), defaultdict(list), defaultdict(list)
prev_end = defaultdict(lambda: True)
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    f, pos, typ, text = m.group(1), m.group(3), m.group(4), m.group(6)
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if typ == 'L':
        plabels[f] += 1
        plabw[f].extend(toks)
        continue
    if typ == 'P':
        if pos == '@' or prev_end[f]:
            ppars[f] += 1
            pparl[f].append({'lines': 0, 'toks': []})
        prev_end[f] = '<$>' in text
        if toks:
            pparl[f][-1]['lines'] += 1; pparl[f][-1]['toks'].extend(toks)
    if toks:
        plt[f].append(toks)
        ptext[f].extend(toks); plines[f] += 1
        if f not in pfirst and typ == 'P':
            pfirst[f] = ' '.join(toks); pfw[f] = toks[0]
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
folios = [p['folio'] for p in meta]
allc = Counter(t for toks in ptext.values() for t in toks)
df = Counter()
for toks in ptext.values():
    df.update(set(toks))
NP = len(ptext)
fw_pages = Counter(pfw.values())

# tf-idf similarity between pages
vec = {}
for f, toks in ptext.items():
    if len(toks) < 30:
        continue
    c = Counter(toks)
    v = {w: k * math.log(NP / df[w]) for w, k in c.items()}
    n = math.sqrt(sum(x * x for x in v.values()))
    vec[f] = {w: x / n for w, x in v.items()}
def related(f, k=3):
    if f not in vec:
        return []
    a = vec[f]
    sims = []
    for g, b in vec.items():
        if g == f:
            continue
        s = sum(x * b.get(w, 0) for w, x in a.items())
        sims.append((s, g))
    return [g for s, g in sorted(sims, reverse=True)[:k]]

PMAP = PV.build_map(folios)
F2P = {}
for pg, fs in sorted(PMAP.items()):
    for k, f in enumerate(fs):
        F2P.setdefault(f, (pg, k == 0))

SECT = {'H': 'النباتات', 'A': 'الفلك', 'C': 'الكونيات', 'Z': 'الأبراج', 'B': 'البيولوجي', 'P': 'الصيدلة', 'S': 'الوصفات', 'T': 'نص فقط'}
src_b = open(os.path.join(HERE, 'build_pdf.py'), encoding='utf-8').read()
TITLES = eval(src_b[src_b.index('TITLES = {') + len('TITLES = '):src_b.index('\n}\n', src_b.index('TITLES = {')) + 2])
SECT_DESC = eval(src_b[src_b.index('SECT_DESC = {') + len('SECT_DESC = '):src_b.index('}\n', src_b.index('SECT_DESC = {')) + 1])
COL = {'red': 'أحمر', 'green': 'أخضر', 'blue': 'أزرق', 'yellow': 'أصفر', 'tan': 'بني فاتح', 'brown': 'بني', 'stars': 'النجوم'}
def colors(s):
    s = re.sub(r'\(Reeds\)', '', s).strip()
    out = []
    for part in s.split(','):
        m = re.match(r'([a-z_]+)(?:\(([a-z_]+)\))?', part.strip())
        if m and m.group(1) in COL:
            out.append(COL[m.group(1)] + (f' ({COL[m.group(2)]})' if m.group(2) in COL else ''))
    return '، '.join(out)

def title_of(p):
    return TITLES.get(p['title'].strip('"'), ('', ''))

def reading(p, f):
    """Section-level hypothesis (used for non-herbal pages)."""
    I = p['meta'].get('I', 'T')
    n_par, n_lab = ppars[f], plabels[f]
    if I == 'B':
        return ('اقترح باحثون أن هذا القسم يتناول العلاج بالماء والحمامات، أو جسم الإنسان وسوائله، بسبب النساء في الأحواض والأنابيب الشبيهة بالأعضاء. '
                'وفي أوروبا القرن الخامس عشر كتب مصورة عن الحمامات الطبية، مثل كتاب حمامات بوتزولي الإيطالي، رسمت المستحمين في أحواض مع نص يشرح فائدة كل حمام. '
                f'نص الصفحة في {n_par or 1} فقرة، ومعه {n_lab} تسمية بجانب الرسوم، والأرجح أن التسميات أسماء الأحواض أو الأشخاص أو أجزاء الرسم.')
    if I == 'P':
        return ('كتب الصيدلة القديمة كانت ترسم الجرار وأجزاء النبات (الجذور والأوراق) المستعملة في تحضير الأدوية. '
                f'في هذه الصفحة {n_lab} تسمية بجانب الرسوم، والأرجح أنها أسماء المواد أو النباتات، والفقرات القصيرة قد تكون طريقة التحضير.')
    if I == 'S':
        return (f'فقرات قصيرة متتالية ({n_par or "عدة"} فقرة)، وبجانب كل فقرة نجمة. هذا الشكل يشبه قوائم الوصفات أو التعليمات أو التنبؤات اليومية '
                'في كتب عصرها، وقد تكون كل نجمة علامة بداية لوصفة، أو لليوم من أيام السنة.')
    if I in ('A', 'C'):
        return ('المخططات الدائرية في كتب العصور الوسطى كانت تشرح الكون: الشمس والقمر والكواكب والنجوم والفصول. '
                f'النص المكتوب في حلقات حول الرسم ({n_lab} تسمية) قد يكون أسماء النجوم أو الأجرام أو شرحاً للرسم.')
    return 'صفحة نص بلا رسوم، ولا يوجد رسم نستدل به على موضوعها.'

def fam_note(fam):
    out = []
    for part in re.split(r' أو |و(?=ال)', fam):
        part = part.strip()
        if part in DP.FAM:
            out.append(f'<b>{E(part)}</b>: {E(DP.FAM[part])}')
    return ' '.join(out) if out else E(fam)

ROLES_H = {1: ['الاسم والوصف والمنفعة معاً'], 2: ['الاسم والوصف', 'المنافع وطريقة الاستعمال'],
           3: ['الاسم والوصف', 'المنافع', 'التحضير أو التحذير']}
def para_role(I, k, n):
    if I == 'H':
        r = ROLES_H.get(n)
        if r:
            return r[k]
        return ['الاسم والوصف', 'المنافع', 'استعمال آخر', 'وصفة أو تحضير'][min(k, 3)] if k < n - 1 else 'تحذير أو خلاصة'
    if I == 'S':
        return f'وصفة أو بند رقم {k + 1}'
    if I == 'P':
        return 'شرح مجموعة الرسوم المجاورة'
    if I == 'B':
        return 'شرح جزء من الرسم'
    if I in ('A', 'C', 'Z'):
        return 'شرح الرسم الدائري'
    return 'غير معروف'

def fw_sentence(w):
    k = allc[w]
    if k == 1:
        return f'أول كلمة <span class="eva">{E(w)}</span> لا تظهر في أي مكان آخر من المخطوطة'
    return f'أول كلمة <span class="eva">{E(w)}</span> تتكرر {k} مرة في المخطوطة'

# page fingerprint: four glyph habits, compared with the averages of language A and B pages
FEATS = [('qo', 'كلمات تبدأ بـ qo', lambda t: t.startswith('qo')), ('dy', 'كلمات تنتهي بـ dy', lambda t: t.endswith('dy')),
         ('ain', 'كلمات تنتهي بـ ain أو aiin', lambda t: t.endswith('ain')), ('ch', 'كلمات تبدأ بـ ch أو sh', lambda t: t[:2] in ('ch', 'sh'))]
def feat_vec(toks):
    n = max(len(toks), 1)
    return [100.0 * sum(1 for t in toks if fn(t)) / n for _, _, fn in FEATS]
LANG = {}
for L in ('A', 'B'):
    toks = [t for p in meta if p['meta'].get('L') == L for t in ptext.get(p['folio'], [])]
    LANG[L] = feat_vec(toks)
ALLV = feat_vec([t for toks in ptext.values() for t in toks])

def fingerprint(f):
    toks = ptext.get(f, [])
    if len(toks) < 40:
        return ''
    v = feat_vec(toks)
    rows = ''
    for (key, name, _), x, a, b in zip(FEATS, v, LANG['A'], LANG['B']):
        rows += (f'<div class="fr"><span class="fn">{E(name)}</span><span class="bar"><i style="width:{min(x, 60) / 60 * 100:.0f}%"></i>'
                 f'<em class="ma" style="right:{min(a, 60) / 60 * 100:.0f}%"></em><em class="mb" style="right:{min(b, 60) / 60 * 100:.0f}%"></em></span>'
                 f'<span class="fv">{x:.0f}٪</span></div>')
    dA = sum((x - a) ** 2 for x, a in zip(v, LANG['A'])); dB = sum((x - b) ** 2 for x, b in zip(v, LANG['B']))
    near = 'A' if dA < dB else 'B'
    return (f'<div class="box"><h4>بصمة الصفحة</h4>{rows}'
            f'<p class="small">الشريط: نسبة الصفحة. العلامة الداكنة: متوسط صفحات اللغة A، والفاتحة: متوسط اللغة B. '
            f'هذه الصفحة أقرب في هذه العادات إلى صفحات <b>اللغة {near}</b>.</p></div>')

HERB = {p['folio'] for p in meta if p['meta'].get('I') == 'H'}
def label_links(f):
    """Label words of this page that also occur inside herbal-page text."""
    hits = []
    for w in dict.fromkeys(plabw.get(f, [])):
        if len(w) < 4:
            continue
        where = [g for g in HERB if g != f and w in ptext.get(g, [])]
        if where:
            hits.append((w, where))
    return hits

def meaning(p, f):
    I = p['meta'].get('I', 'T')
    out = []
    if f in DP.SPECIAL:
        out.append('<b>ما يميّز هذه الصفحة:</b> ' + E(DP.SPECIAL[f]))
    pars = pparl.get(f, [])
    n = len(pars)
    if I == 'H' or (I == 'P' and f in PL.P):
        if f in PL.P:
            ar, lat, fam, use = PL.P[f]
            g = DP.GENUS.get(lat)
            out.append(f'إن صحّ أن الرسم لنبتة <b>{E(ar)}</b>، فالأرجح أن الكاتب كتب عنها ما كانت تكتبه كتب الأعشاب في عصره: اسمها، وشكلها ومكان نموها، ثم منافعها. '
                       f'وكانت هذه النبتة معروفة قديماً بما يلي: {E(use)}')
            if g and g[3] == 2:
                out.append('ولأنها نبتة سامة، كانت كتب عصرها تضيف عادة تحذيراً من مقدارها، فقد تحمل الفقرة الأخيرة هذا التحذير.')
        elif f in DP.LOOK:
            out.append('لم يقترح الباحثون الأوائل اسماً لهذه النبتة. ' + E(DP.LOOK[f]) +
                       ' وأياً كانت، فالأرجح أن الكاتب كتب عنها ما يُكتب عن أي نبتة في كتب الأعشاب: اسمها، وشكلها، ومنافعها.')
        else:
            out.append('الأرجح أن الكاتب كتب عن هذه النبتة ما يُكتب عن أي نبتة في كتب الأعشاب: اسمها، وشكلها، ومنافعها.')
        if n == 1:
            out.append('النص فقرة واحدة، فالأرجح أنه مدخل قصير يجمع الاسم والوصف والمنفعة معاً.')
        elif n == 2:
            out.append('النص فقرتان: الأرجح أن الأولى للاسم والوصف، والثانية للمنافع وطريقة الاستعمال.')
        elif n >= 3:
            out.append(f'النص {n} فقرات: مدخل مفصّل، ربما يذكر الاسم والوصف ثم أكثر من منفعة أو طريقة تحضير.')
        fw = pfw.get(f)
        if fw:
            s = fw_sentence(fw)
            if allc[fw] == 1:
                out.append(s + '، وهذا ما نتوقعه من اسم نبتة لا يتكرر، فهي أقوى مرشح لاسم النبتة في هذه الصفحة.')
            else:
                out.append(s + '، والكلمة المتكررة أقرب لأن تكون كلمة عامة منها لاسم نبتة.')
    elif I == 'Z' and f in DP.ZOD:
        sign, month, mm, bab, body, note = DP.ZOD[f]
        nl = plabels[f]
        out.append(f'هذه صفحة برج <b>{E(sign)}</b>، ويقابل شهر {E(month)}. وعلى هامشها كتب أحدهم اسم الشهر بحروف لاتينية: <span class="eva">{E(mm)}</span>. '
                   'هذا الهجاء ليس لاتينياً فصيحاً، بل يشبه لهجات جنوب فرنسا أو شمال إسبانيا، وقد يكون أُضيف بعد كتابة المخطوطة.')
        out.append(f'حول البرج {nl} شخصية أو نجمة بجانب كل منها كلمة. البرج يغطي 30 درجة أو نحو 30 يوماً، فالأرجح أن كل شخصية يوم أو درجة، '
                   'وأن الكلمة بجانبها اسم ذلك اليوم أو النجم أو القديس.'
                   + (' وهذه نصف شخصيات البرج فقط، ونصفها الآخر في صفحته الثانية، فيقترب المجموع من 30.' if nl < 20 and sign in ('الحمل', 'الثور') else ''))
        lw = [w for w in plabw.get(f, [])]
        if lw:
            share = 100 * sum(1 for w in lw if w[:2] in ('ot', 'ok')) / len(lw)
            out.append(f'{share:.0f}٪ من كلمات التسميات هنا تبدأ بـ <span class="eva">ot</span> أو <span class="eva">ok</span>. '
                       'تكرار البداية نفسها مع اختلاف النهايات يشبه طريقة كتابة الأرقام الترتيبية أو أسماء من نوع واحد.')
        out.append(f'في تقاويم العصور الوسطى الطبية، كان كل برج «يحكم» جزءاً من الجسم، و{E(sign)} يحكم <b>{E(body)}</b>، فكانوا يتجنبون علاج ذلك الجزء أو فصده في أيام البرج. '
                   f'أصل هذا البرج بابلي، وسمّاه البابليون {E(bab)}. {E(note)}')
    else:
        if not (f in DP.SPECIAL and I in ('S', 'T')):
            out.append(reading(p, f))
        if I == 'P':
            hits = label_links(f)
            if hits:
                ex = '، '.join(f'<span class="eva">{E(w)}</span> ({E(wh[0])})' for w, wh in hits[:3])
                out.append(f'{len(hits)} من كلمات التسميات هنا تظهر أيضاً داخل نصوص صفحات النباتات، مثل: {ex}. '
                           'وهذا يدعم أن التسميات أسماء نباتات أو مواد، وأن القسمين يتحدثان عن الأشياء نفسها.')
        if I == 'S' and n:
            starts = Counter(pp['toks'][0] for pp in pars if pp['toks'])
            w, k = starts.most_common(1)[0]
            if k > 1:
                out.append(f'تبدأ {k} من فقرات هذه الصفحة بالكلمة نفسها <span class="eva">{E(w)}</span>، كما تبدأ الوصفات عادة بكلمة مثل «خذ».')
    return out

def para_table(f, I):
    pars = pparl.get(f, [])
    if not pars:
        return ''
    rows = ''
    for k, pp in enumerate(pars[:9]):
        t = pp['toks']
        fw = t[0] if t else ''
        uniq = '، فريدة' if fw and allc[fw] == 1 else ''
        rows += (f'<tr><td>{k + 1}</td><td>{pp["lines"]}</td><td>{len(t)}</td><td><span class="eva">{E(fw)}</span>{uniq}</td>'
                 f'<td>{E(para_role(I, k, len(pars)))}</td></tr>')
    more = f'<p class="small">و{len(pars) - 9} فقرات أخرى.</p>' if len(pars) > 9 else ''
    return (f'<div class="box"><h4>بنية النص فقرة فقرة</h4><table class="pt2"><tr><th>#</th><th>أسطر</th><th>كلمات</th><th>أول كلمة</th><th>دورها المرجّح</th></tr>{rows}</table>{more}'
            '<p class="small">«فريدة»: لا تظهر في أي مكان آخر من المخطوطة. «دورها المرجّح» مبني على ترتيب الكتب المماثلة في عصرها.</p></div>')

TOX = {0: ('t0', 'غير سامة في الاستعمال المعتاد'), 1: ('t1', 'تحتاج إلى حذر'), 2: ('t2', 'سامة أو خطرة')}
def plant_card(f, I):
    if f in PL.P:
        ar, lat, fam, use = PL.P[f]
        g = DP.GENUS.get(lat)
        rows = f'<tr><th>الاسم المقترح</th><td><b>{E(ar)}</b> <span class="lat">{E(lat)}</span></td></tr>'
        rows += f'<tr><th>الفصيلة</th><td>{fam_note(fam)}</td></tr>'
        if g:
            look, like, ext, tox = g
            cls, tx = TOX[tox]
            rows += (f'<tr><th>شكل النبتة الحقيقية</th><td>{E(look)}</td></tr><tr><th>نباتات تشبهها</th><td>{E(like)}</td></tr>'
                     f'<tr><th>ما يُستخلص منها</th><td>{E(ext)}</td></tr><tr><th>السمية</th><td><span class="tox {cls}">{tx}</span></td></tr>')
        return (f'<div class="box plant"><h4>النبتة</h4><table class="pt">{rows}</table>'
                '<p class="small">الاسم اقتراح مبدئي من بيترسن أو هولم أو أونيل أو إيثيل فوينيتش، وغير مؤكد. قارن «شكل النبتة الحقيقية» بالرسم لتحكم بنفسك. '
                'الاستعمالات تاريخية، وليست وصفة علاجية.</p></div>')
    if f in DP.LOOK:
        return (f'<div class="box plant"><h4>النبتة</h4><table class="pt"><tr><th>الاسم المقترح</th><td>لم يقترح الباحثون الأوائل اسماً.</td></tr>'
                f'<tr><th>يشبه في شكله</th><td>{E(DP.LOOK[f])}</td></tr></table>'
                '<p class="small">ملاحظة شكلية منّا بعد النظر إلى الرسم، وليست تعريفاً للنبتة.</p></div>')
    return ''

def words_box(f, toks):
    c = Counter(toks)
    top = c.most_common(6)
    dist = sorted(((w, k * math.log(NP / df[w])) for w, k in c.items() if k >= 2), key=lambda x: -x[1])
    dist = [w for w, _ in dist if w not in dict(top)][:5]
    uniq = [w for w in c if allc[w] == c[w]][:8]
    reps = sum(1 for a, b in zip(toks, toks[1:]) if a == b)
    first = pfirst.get(f, '')
    h = ''
    if first:
        h += f'<p><b>أول سطر:</b> <span class="eva line">{E(first[:90])}{" …" if len(first) > 90 else ""}</span></p>'
    if top:
        h += '<p><b>أكثر الكلمات:</b> ' + ' '.join(f'<span class="eva">{E(w)} ({k})</span>' for w, k in top) + '</p>'
    if dist:
        h += '<p><b>كلمات تميّز الصفحة:</b> ' + ' '.join(f'<span class="eva">{E(w)}</span>' for w in dist) + '</p>'
    if uniq:
        h += '<p><b>كلمات لا تظهر إلا هنا:</b> ' + ' '.join(f'<span class="eva">{E(w)}</span>' for w in uniq) + '</p>'
    if reps:
        h += f'<p><b>كلمة تتكرر مرتين متتاليتين:</b> {reps} مرة في هذه الصفحة. هذا نادر في اللغات المعروفة، ومألوف في فوينيتش.</p>'
    labs = list(dict.fromkeys(plabw.get(f, [])))
    if labs:
        h += '<p><b>من كلمات التسميات:</b> ' + ' '.join(f'<span class="eva">{E(w)}</span>' for w in labs[:10]) + '</p>'
    rel = related(f)
    if rel:
        def t(g):
            x = title_of(next(q for q in meta if q['folio'] == g))[0]
            x = re.sub(r'\s*\(([^()]*)\)', r'، \1', x) if x else x
            return f'<span class="eva">{E(g)}</span>' + (f' ({E(x)})' if x else '')
        h += '<p><b>صفحات قريبة منها في المفردات:</b> ' + '، '.join(t(g) for g in rel) + '</p>'
    return f'<div class="box"><h4>الكلمات</h4>{h}</div>' if h else ''

BUDGET = {'H': 0, 'P': 10, 'Z': 8, 'S': 9, 'B': 9, 'A': 10, 'C': 10, 'T': 12}
def lines_box(f, I, has_card, alone=False):
    budget = BUDGET.get(I, 9) if not (I == 'H' and not has_card) else 5
    if len(pparl.get(f, [])) > 8 or len(ptext.get(f, [])) > 350:
        budget -= 5
    if alone:
        return ''
    L = plt.get(f, [])
    if budget < 2 or not L:
        return ''
    top = {w for w, _ in Counter(ptext[f]).most_common(3)}
    def wd(w):
        cls = 'hx' if allc[w] == 1 else ('tp' if w in top else '')
        return f'<span class="{cls}">{E(w)}</span>' if cls else E(w)
    rows, used, shown = '', 0, 0
    for i, t in enumerate(L):
        n = max(1, -(-len(' '.join(t)) // 95))
        cut = t
        if used + n > budget:
            if shown:
                break
            k, acc = 0, 0
            while k < len(t) and acc + len(t[k]) + 1 <= budget * 95:
                acc += len(t[k]) + 1; k += 1
            cut = t[:max(k, 1)]
        rows += f'<div class="ln"><span class="no">{i + 1}</span><span class="tx">{" ".join(wd(w) for w in cut)}{" …" if len(cut) < len(t) else ""}</span></div>'
        used += n; shown += 1
    more = f'<p class="small">و{len(L) - shown} سطراً آخر.</p>' if len(L) > shown else ''
    return (f'<div class="box"><h4>النص المنسوخ سطراً سطراً</h4><div class="lines">{rows}</div>{more}'
            '<p class="small">بحروف EVA (نسخة تاكاهاشي). <span class="hx">تحتها خط منقط</span>: كلمة لا تظهر في أي مكان آخر من المخطوطة. '
            '<span class="tp">بلون ذهبي</span>: أكثر ثلاث كلمات تكراراً في هذه الصفحة.</p></div>')

DEFAULT_T = {'S': 'صفحة وصفات', 'B': 'صفحة من القسم البيولوجي', 'P': 'صفحة صيدلة', 'A': 'مخطط فلكي', 'C': 'مخطط كوني', 'H': 'نبتة', 'T': 'صفحة نص'}
def folio_page(p):
    f = p['folio']; m = p['meta']; I = m.get('I', 'T')
    toks = ptext.get(f, [])
    title_ar, note = title_of(p)
    if not title_ar:
        title_ar = ('برج ' + DP.ZOD[f][0]) if f in DP.ZOD else DEFAULT_T.get(I, '')
    pg, first_unit = F2P.get(f, (None, False))
    img = ''
    if pg and first_unit:
        from PIL import Image as _I
        w, h = _I.open(os.path.join(PAGES, f'p{pg:03d}.jpg')).size
        wide = w > 1.2 * h
        cap = f'صورة النسخة الرقمية، صفحة {pg}' + (' · صفحة مطوية: ' + '، '.join(PMAP[pg]) if len(PMAP[pg]) > 1 else '')
        img = f'<figure class="fp-img{" wide" if wide else ""}"><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"><figcaption>{E(cap)}</figcaption></figure>'
    seen = PV.V.get(pg, '') if pg else ''
    if pg and not first_unit:
        seen = 'هذه الورقة جزء من صفحة مطوية، وصورتها في صفحة سابقة. ' + seen
    if pg in PV.APPROX:
        seen += ' (مطابقة الصورة بهذه الورقة تقريبية)'
    what = SECT_DESC.get(I, '') + (' ' + note if note else '')
    unique = sum(1 for w in Counter(toks) if allc[w] == Counter(toks)[w])
    facts = [('الكراسة', m.get('Q', '?')), ('لغة كورييه', m.get('L', 'غير محددة')), ('الناسخ', m.get('H') or 'غير محدد')]
    col = colors(p['colors'])
    if col:
        facts.append(('الألوان', col))
    facts += [('فقرات', str(ppars[f])), ('أسطر النص', str(plines[f])), ('كلمات', str(len(toks))), ('تسميات', str(plabels[f])), ('كلمات لا تظهر إلا هنا', str(unique))]
    fact_html = ''.join(f'<div class="fact"><span>{E(k)}</span><b>{E(v)}</b></div>' for k, v in facts)
    head = (f'<header class="fp-h"><span class="fid">{E(f)}</span><span class="ftitle">{E(title_ar)}</span>'
            f'<span class="chip s{I}">{SECT.get(I, "")}</span><span class="mk">XQ{E(f)}QX</span></header>')
    seen_box = f'<div class="box seen"><h4>ما نراه في الصورة</h4><p>{E(seen)}</p></div>' if seen else ''
    what_box = f'<div class="box"><h4>ماذا في الصفحة</h4><p>{E(what)}</p></div>'
    mean = ''.join(f'<p>{x}</p>' for x in meaning(p, f))
    mean_box = (f'<div class="box reading"><h4>شرح المعنى: ما الذي أراد الكاتب قوله؟</h4>{mean}'
                '<p class="small">قراءة منطقية مبنية على الرسم وبنية النص وكتب عصرها، وليست ترجمة. لا أحد يملك ترجمة مقبولة للمخطوطة حتى اليوم.</p></div>')
    card = plant_card(f, I)
    analysis = (f'{mean_box}{card}'
                f'<div class="cols"><div class="col">{para_table(f, I)}{fingerprint(f)}</div><div class="col">{words_box(f, toks)}</div></div>'
                f'{lines_box(f, I, bool(card), alone=not img)}')
    if img:
        return (f'<section class="fp">{head}{img}<div class="facts">{fact_html}</div><div class="cols"><div class="col">{seen_box}</div><div class="col">{what_box}</div></div></section>'
                f'<section class="fp fp2"><header class="fp-h2"><span class="fid">{E(f)}</span><span class="ftitle">تحليل الصفحة</span></header>{analysis}</section>')
    return f'<section class="fp">{head}<div class="facts">{fact_html}</div>{seen_box}{what_box}{analysis}</section>'

PARTS = [('f1r', 'الجزء الأول', 'النباتات', 'من الورقة 1 إلى 66: نبتة كبيرة في كل صفحة تقريباً، ونص حولها.'),
         ('f67r1', 'الجزء الثاني', 'الفلك والأبراج', 'من الورقة 67 إلى 73: شموس وأقمار ونجوم، ودوائر الأبراج.'),
         ('f75r', 'الجزء الثالث', 'القسم البيولوجي', 'من الورقة 75 إلى 84: نساء في أحواض تربطها أنابيب.'),
         ('f85r1', 'الجزء الرابع', 'الكونيات والوردات التسع', 'الورقتان 85 و86: أكبر صفحة مطوية في المخطوطة.'),
         ('f87r', 'الجزء الخامس', 'الصيدلة', 'من الورقة 87 إلى 102: جرار وأجزاء نباتات مع تسميات.'),
         ('f103r', 'الجزء السادس', 'الوصفات', 'من الورقة 103 إلى 116: فقرات قصيرة بجانب كل منها نجمة.')]
part_at = {f: (a, b, c) for f, a, b, c in PARTS}
atlas = []
for p in meta:
    if p['folio'] in part_at:
        a, b, c = part_at[p['folio']]
        key = 'part-' + p['folio']
        atlas.append(f'<section class="part"><div class="pn">{a}</div><div class="pt">{b}</div><div class="pd">{c}</div><span class="mk">XQ{key.replace("-", "_")}QX</span></section>')
    atlas.append(folio_page(p))

# ------------------------------------------------------------------ chapters (from v1, restyled)
ch = open(os.path.join(HERE, 'book_chapters.html'), encoding='utf-8').read()
ch = ch[ch.index('<section class="chapter">\n<h2>1.'):]
ch = ch.replace('<li><b>ما نراه في الصورة:</b> وصف كتبناه بعد النظر إلى صورة الصفحة في النسخة الرقمية.</li>',
                '<li><b>ما نراه في الصورة:</b> وصف كتبناه بعد النظر إلى صورة الصفحة في النسخة الرقمية.</li>'
                '<li><b>شرح المعنى: ما الذي أراد الكاتب قوله؟</b> قراءة منطقية لكل صفحة، مبنية على الرسم وبنية النص وترتيب الكتب المماثلة في عصرها، مثل كتب الأعشاب والتقاويم الطبية. ليست ترجمة.</li>'
                '<li><b>النبتة:</b> في صفحات النباتات، الاسم الذي اقترحه الباحثون الأوائل (بيترسن وهولم وأونيل وإيثيل فوينيتش) مع الاسم العلمي، ثم الفصيلة وما يجمع أفرادها، وشكل النبتة الحقيقية لتقارنه بالرسم، والنباتات التي تشبهها، وما يُستخلص منها، ودرجة سميتها. الاقتراحات غير مؤكدة، والاستعمالات تاريخية وليست وصفات علاجية.</li>'
                '<li><b>بنية النص فقرة فقرة:</b> عدد أسطر كل فقرة وكلماتها، وأول كلمة فيها، ودورها المرجّح (الاسم والوصف، المنافع، التحضير…).</li>'
                '<li><b>بصمة الصفحة:</b> أربع عادات في الكتابة نقيسها في الصفحة ونقارنها بمتوسط «لغتي» المخطوطة A وB.</li>'
                '<li><b>صفحات قريبة في المفردات:</b> الصفحات التي تشترك معها في كلماتها المميزة أكثر من غيرها، فقد تتناول موضوعاً قريباً.</li>')
ch = ch.replace('لكل صفحة من صفحات المخطوطة بطاقة في الفصل السادس، فيها صورة الصفحة ووصف ما فيها وأرقام عن نصها.',
                'لكل صفحة من صفحات المخطوطة صفحتان في هذا الكتاب: الأولى لصورتها ووصفها، والثانية لتحليلها: شرح المعنى المحتمل، والنبتة، وبنية النص، وبصمة الكتابة، والكلمات.')
ch = ch.replace('<section class="chapter">\n<h2>6. أطلس الصفحات</h2>', '<section class="chapter atlas-intro">\n<h2>6. أطلس الصفحات</h2>')
for i, t in enumerate(['1. كيف تقرأ هذا الكتاب', '2. المخطوطة في سطور', '3. رحلة المخطوطة عبر البلدان', '4. الأساطير والقصص، وما نعرفه اليوم',
                       '5. ملخص تحليلاتنا الحاسوبية', '6. أطلس الصفحات'], 1):
    num, name = t.split('. ', 1)
    ch = ch.replace(f'<h2>{t}</h2>', f'<div class="opener"><div class="cn">{num}</div><h2>{name}</h2><span class="mk">XQch{num}QX</span></div>')
def img(name, cap):
    return f'<figure class="fig"><img src="{os.path.join(OUTA, name)}"><figcaption>{cap}</figcaption></figure>'
for k, (fn, cap) in {'FINGERPRINT': ('voynich_fingerprint_ar.png', 'الشكل 1: البصمة الإحصائية لنص فوينيتش مقارنة بسبع لغات'),
                     'ARABIC': ('voynich_arabic_test.png', 'الشكل 2: محاولة تحويل الرموز إلى حروف عربية'),
                     'WORLD': ('voynich_world_languages.png', 'الشكل 3: فوينيتش مقابل 100 لغة'),
                     'MERGED': ('voynich_merged_decoder.png', 'الشكل 4: أداة دمج الرموز في 12 لغة'),
                     'FAKE': ('voynich_best_fake.png', 'الشكل 5: أقوى نص مزيف بلا معنى مقابل فوينيتش'),
                     'NULLS': ('voynich_nulls_anagram.png', 'الشكل 6: رموز التضليل واختبار ادعاء العبرية المخلوطة'),
                     'ATLAS': ('voynich_glyph_atlas.png', 'الشكل 7: خريطة أماكن الرموز داخل الكلمة والسطر')}.items():
    ch = ch.replace('{{IMG_' + k + '}}', img(fn, cap))
sect_counts = Counter(p['meta'].get('I', 'T') for p in meta)
ch = ch.replace('{{SECTION_LEGEND}}', ''.join(f'<li><span class="chip s{k}">{v}</span> {sect_counts.get(k, 0)} صفحة: {SECT_DESC[k]}</li>' for k, v in SECT.items()))
ch = ch.replace('{{N_PAGES}}', str(len(meta)))
refs = open(os.path.join(HERE, 'book_refs.html'), encoding='utf-8').read()
refs = refs.replace('<h2>7. المراجع</h2>', '<div class="opener"><div class="cn">7</div><h2>المراجع</h2><span class="mk">XQch7QX</span></div>')

# ------------------------------------------------------------------ front matter + TOC
pages_json = os.path.join(OUT, 'toc_pages.json')
PG = json.load(open(pages_json)) if len(sys.argv) > 3 and os.path.exists(pages_json) else {}
toc_items = [('ch1', 'كيف تقرأ هذا الكتاب'), ('ch2', 'المخطوطة في سطور'), ('ch3', 'رحلة المخطوطة عبر البلدان'),
             ('ch4', 'الأساطير والقصص، وما نعرفه اليوم'), ('ch5', 'ملخص تحليلاتنا الحاسوبية'), ('ch6', 'أطلس الصفحات')]
toc_items += [('part-' + f, f'{a}: {b}') for f, a, b, c in PARTS] + [('ch7', 'المراجع')]
toc = ''.join(f'<li class="{"sub" if k.startswith("part") else ""}"><span>{E(t)}</span><span class="dots"></span><span class="pg">{PG.get(k, "")}</span></li>' for k, t in toc_items)
front = f'''
<section class="cover"><div class="cv-in">
<div class="cv-top">دراسة حاسوبية وأطلس مصوّر</div>
<div class="cv-title">مخطوطة فوينيتش</div>
<div class="cv-sub">أطلس الصفحات وتحليل شامل للغة والرموز والصور</div>
<img src="{os.path.join(PAGES, 'p128.jpg')}">
<div class="cv-author">إعداد: ..............................</div>
</div></section>
<section class="half"><div class="ht">مخطوطة فوينيتش</div><div class="hs">أطلس الصفحات وتحليل شامل</div></section>
<section class="imprint">
<p><b>مخطوطة فوينيتش: أطلس الصفحات وتحليل شامل للغة والرموز والصور</b></p>
<p>إعداد: ..............................</p><p>الطبعة الأولى، 2026</p>
<p>المخطوطة الأصلية: Beinecke MS 408، مكتبة بينيكي للكتب النادرة والمخطوطات، جامعة ييل.</p>
<p>صور الصفحات من النسخة الرقمية للمخطوطة. قبل البيع أو النشر التجاري، تحقّق من شروط استخدام صور مكتبة بينيكي.</p>
<p>النص المنسوخ: نسخة تاكاهاشي بحروف EVA. الأرقام والرسوم البيانية من برامج أعدّها المؤلف ويمكن إعادة تشغيلها.</p>
<p class="small">تنبيه: هذا الكتاب لا يقدّم ترجمة للمخطوطة. الأوصاف والاقتراحات النباتية والقراءات المحتملة فرضيات موضّحة المصدر.</p>
</section>
<section class="toc"><div class="opener"><h2>المحتويات</h2></div><ul>{toc}</ul></section>
<section class="preface"><div class="opener"><h2>مقدمة</h2></div>
<p>مخطوطة فوينيتش أشهر كتاب لم يُقرأ في العالم. كُتبت قبل نحو ستة قرون بخط لا يعرفه أحد، وزُيّنت برسوم نباتات ونجوم ونساء في أحواض.</p>
<p>هذا الكتاب يجمع بين أمرين: أطلس يعرض كل صفحة من المخطوطة مع صورتها ووصفها وتحليل نصها، ودراسة حاسوبية اختبرت أشهر الفرضيات عن لغتها على أكثر من مئة لغة.</p>
<p>لم نصل إلى ترجمة، ولا يملك أحد ترجمة مقبولة حتى اليوم. لكن ما ستجده هنا أدق صورة ممكنة لما نعرفه وما لا نعرفه، صفحة صفحة.</p>
</section>'''

css = open(os.path.join(HERE, 'book2.css'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>مخطوطة فوينيتش: أطلس الصفحات وتحليل شامل</title>
<style>{css}</style></head><body>{front}{ch}<div class="atlas">{"".join(atlas)}</div>{refs}</body></html>'''
open(os.path.join(OUT, 'voynich_book2.html'), 'w', encoding='utf-8').write(doc)
print('ok', len(meta), 'pages; toc known:', len(PG))
