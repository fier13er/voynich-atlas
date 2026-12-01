"""
Builds the printable Arabic book: chapters + one card per manuscript page.
Usage: python3 build_pdf.py <data_dir> <out_dir>   -> <out_dir>/voynich_book.html (then print to PDF)
"""
import sys, os, re, json, math, html
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = sys.argv[1], sys.argv[2]
src = open(os.path.join(HERE, 'voynich_analysis.py')).read()
VA = {}
exec(src.split('# ---------------------------------------------------------------- run')[0]
     .replace('DATA, OUT = sys.argv[1], sys.argv[2]', 'DATA, OUT = "", ""')
     .replace('os.makedirs(OUT, exist_ok=True)', ''), VA)
E = html.escape
sys.path.insert(0, HERE)
import page_visuals as PV

# ------------------------------------------------------------------ per-page data
LOC = re.compile(r'^<(f\w+)\.([^,]+),(.)(\w)(\w*);H>\s*(.*)$')
order, ptext, plines, plabels, pfirst = [], defaultdict(list), Counter(), Counter(), {}
for raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    m = LOC.match(raw.rstrip('\n'))
    if not m:
        continue
    f, typ, text = m.group(1), m.group(4), m.group(6)
    toks = [t for t in VA['clean_voynich'](text) if VA['valid'](t)]
    if f not in pfirst:
        pfirst[f] = None
    if typ == 'L':
        plabels[f] += 1
        continue
    if toks:
        ptext[f].extend(toks); plines[f] += 1
        if pfirst[f] is None and typ == 'P':
            pfirst[f] = ' '.join(toks)
meta = json.load(open(os.path.join(OUT, 'page_meta.json')))
folios = [p['folio'] for p in meta]
PMAP = PV.build_map(folios)
F2P = {}
for pg, fs in sorted(PMAP.items()):
    for k, f in enumerate(fs):
        F2P.setdefault(f, (pg, k == 0))
THUMBS = os.path.join(os.path.abspath(OUT), 'thumbs')
df = Counter()
for f, toks in ptext.items():
    df.update(set(toks))
allc = Counter(t for toks in ptext.values() for t in toks)
NP = max(1, len(ptext))

SECT = {'H': 'النباتات', 'A': 'الفلك', 'C': 'الكونيات', 'Z': 'الأبراج', 'B': 'البيولوجي',
        'P': 'الصيدلة', 'S': 'الوصفات', 'T': 'نص فقط'}
SECT_DESC = {
    'H': 'صفحة من قسم النباتات: رسم نبتة في الغالب، والنص مكتوب حولها أو بجانبها. لم يتعرّف الباحثون يقيناً على معظم هذه النباتات.',
    'A': 'صفحة فلكية: رسم دائري فيه شمس أو قمر أو نجوم، مع نص في حلقات دائرية أو تسميات.',
    'C': 'صفحة كونيات: رسوم دائرية كبيرة ونص مكتوب في حلقات.',
    'Z': 'صفحة أبراج: في المركز رمز البرج، وحوله شخصيات تمسك نجوماً، وبجانب كل شخصية كلمة واحدة.',
    'B': 'صفحة من القسم البيولوجي: نساء في أحواض تربطها أنابيب، مع فقرات نص وتسميات.',
    'P': 'صفحة صيدلانية: جرار أو أوعية وأجزاء نباتات (جذور وأوراق) مع تسميات قصيرة.',
    'S': 'صفحة وصفات: فقرات قصيرة متتالية، وبجانب كل فقرة نجمة في الهامش.',
    'T': 'صفحة نص بدون رسوم.'}
COL = {'red': 'أحمر', 'green': 'أخضر', 'blue': 'أزرق', 'yellow': 'أصفر', 'tan': 'بني فاتح', 'brown': 'بني',
       'stars': 'النجوم', 'mouths': 'الأفواه', 'some_pipes': 'بعض الأنابيب', 'sparingly': 'قليلاً'}
TITLES = {
    'First page': ('الصفحة الأولى', 'أربع فقرات، تبدأ فقرتان منها برمزين كبيرين غريبين لا يشبهان بقية الحروف. وعليها توقيع الصيدلي هورتشيتسكي الذي كُشف بالأشعة فوق البنفسجية.'),
    "Petersen's belladonna": ('بلادونا بيترسن', 'اقترح الباحث بيترسن أنها نبتة البلادونا (ست الحسن). نبتة واحدة في وسط الصفحة بجذر عقدي مسطح.'),
    "Petersen's cornflower": ('قنطريون بيترسن', 'اقترح بيترسن أنها زهرة القنطريون الزرقاء. جذرها متناظر يشبه شكل إنسان بذراعين ممدودتين.'),
    'Water lily': ('زنبق الماء', 'لقب أطلقه الباحثون: جذمور طويل مستقيم مغطى بقشور، وساق واحدة.'),
    'Tennis racket plant': ('نبتة مضرب التنس', 'لقب أطلقه الباحثون بسبب شكل أوراقها. جذران داكنان يشبهان البطاطس.'),
    'The Bat-Plant': ('نبتة الخفاش', 'نبتة بورقة واحدة كبيرة غريبة الشكل، تمتد من أعلى الصفحة إلى أسفلها.'),
    'Viola tricolor': ('البنفسج ثلاثي الألوان', 'من النباتات القليلة التي يتفق كثير من الباحثين على تشابهها مع نبتة معروفة.'),
    'Spiny carrots': ('الجزر الشوكي', 'ثلاث نبتات متشابكة الأوراق بجذور تشبه الجزر، تشغل ثلاثة أرباع الصفحة.'),
    'Roots with eyes': ('جذور بعيون', 'نبتة واحدة على الحافة اليمنى، جذورها تبدو كأن فيها عيوناً.'),
    'Snake roots': ('جذور الأفاعي', 'نبتة كبيرة بأربعة جذور داكنة على شكل قطرات.'),
    'The 4 times 17 sequence': ('متتالية 4 × 17', 'مخطط دائري بأربع حلقات نص مقسومة إلى أربعة أرباع، وفيها تسلسل يتكرر من 17 رمزاً.'),
    'Three-column table': ('جدول بثلاثة أعمدة', 'النص مرتب في ثلاثة أعمدة، في العمود الأيسر كلمة واحدة أو فراغ.'),
    'The seven planets': ('الكواكب السبعة', 'مخطط دائري من سبع دوائر متحدة المركز رُسمت بأداة.'),
    'Four constellations with faces': ('أربع مجموعات نجمية بوجوه', 'مخطط دائري تلمسه أربع دوائر صغيرة في الزوايا.'),
    'Happy sun': ('الشمس السعيدة', 'شمس كبيرة في المركز بثمانية عشر شعاعاً متموجاً ووجه.'),
    'Sun over Moon': ('الشمس فوق القمر', 'مخطط دائري فوقه فقرة من ثلاثة أسطر ونصف، وفيه 29 نجمة موزعة.'),
    'Moon over Sun': ('القمر فوق الشمس', 'مخطط دائري في وسط الصفحة تعلوه فقرة من خمسة أسطر.'),
    'The Pleiades': ('الثريا', 'مخطط دائري فيه عنقود من النجوم يشبه نجوم الثريا.'),
    'Spiral Nebula': ('السديم الحلزوني', 'مخطط دائري فيه شكل حلزوني، تعلوه فقرة نص.'),
    'Pisces': ('برج الحوت', 'سمكتان في المركز، وفوقهما نجمة بتسمية فوينيتشية، وبين السمكتين كلمة بخط غير فوينيتشي يُعتقد أنها اسم شهر أُضيف لاحقاً.'),
    'Aries dark': ('برج الحمل (الداكن)', 'نصف برج الحمل: 15 شخصية حول الحمل، والنصف الآخر في الصفحة التالية.'),
    'Aries light': ('برج الحمل (الفاتح)', 'النصف الثاني من برج الحمل: 15 شخصية أخرى.'),
    'Taurus light': ('برج الثور (الفاتح)', 'نصف برج الثور: 15 شخصية حول الثور.'),
    'Taurus dark': ('برج الثور (الداكن)', 'النصف الثاني من برج الثور: حيوان بقرنين في المركز.'),
    'Gemini': ('برج الجوزاء', 'شخصيتان في المركز، وحولهما الشخصيات التي تمسك النجوم.'),
    'Cancer': ('برج السرطان', 'أربع حلقات من النص حول رمز البرج.'),
    'Leo': ('برج الأسد', 'ثلاث حلقات من النص حول رمز الأسد.'),
    'Virgo': ('برج العذراء', 'ثلاث حلقات من النص، وتعبر الحلقة الخارجية طية الصفحة.'),
    'Libra': ('برج الميزان', 'ثلاث حلقات من النص حول رمز الميزان.'),
    'Scorpio': ('برج العقرب', 'ثلاث حلقات من النص حول رمز العقرب.'),
    'Sagittarius': ('برج القوس', 'آخر صفحات الأبراج، وبعدها يبدأ القسم البيولوجي.'),
    'Ten showers': ('الزخات العشر', 'لقب للباحثين: أحواض ونساء تنزل عليهن عشرة تيارات.'),
    'Kidneys and bladder': ('الكلى والمثانة', 'لقب للباحثين بسبب أشكال تشبه الأعضاء، ونساء داخل أنابيب.'),
    'Mermaid and Big Fish': ('الحورية والسمكة الكبيرة', 'لقب للباحثين لرسوم هذه الصفحة.'),
    'Bathing queens': ('الملكات المستحمات', 'نساء بتيجان في أحواض.'),
    'Covered pool': ('البركة المغطاة', 'حوض مغطى مع نساء ونص.'),
    'The four ages of Man': ('أعمار الإنسان الأربعة', 'مخطط دائري فقط، يحيط به نص في حلقة.'),
    'nine-rosette diagram': ('مخطط الوردات التسع', 'أكبر رسم في المخطوطة على صفحة تنطوي: تسع دوائر كبيرة تربطها أشكال تشبه الطرق أو الأنهار.'),
    'T-O Map and': ('خريطة T-O', 'نص ورسوم حتى حواف الصفحة، وأربعة أشكال مزخرفة تنمو من الزوايا نحو المركز.'),
    'Lion root': ('جذر الأسد', 'لقب للباحثين لنبتة في قسم الصيدلة.'),
    'Sunflower': ('عباد الشمس', 'لقب أطلقه بعض الباحثين، ويستخدمه أصحاب نظرية الأصل الأمريكي.'),
    'Last page': ('الصفحة الأخيرة', 'شبه فارغة: أربعة أسطر في الأعلى ورسوم صغيرة في الزاوية العليا اليسرى.'),
}

def colors(s):
    s = re.sub(r'\(Reeds\)', '', s).strip()
    if not s or '?' in s:
        return ''
    out = []
    for part in s.split(','):
        m = re.match(r'([a-z_]+)(?:\(([a-z_]+)\))?', part.strip())
        if not m or m.group(1) not in COL:
            continue
        c = COL[m.group(1)]
        if m.group(2) in COL:
            c += f' ({COL[m.group(2)]})'
        out.append(c)
    return '، '.join(out)

def plants(desc):
    d = desc.strip()
    for k, v in [('One plant', 'نبتة واحدة'), ('A large plant', 'نبتة واحدة كبيرة'), ('One branching plant', 'نبتة واحدة متفرعة'),
                 ('Two plants', 'نبتتان'), ('Three plants', 'ثلاث نبتات'), ('Four plants', 'أربع نبتات')]:
        if d.startswith(k):
            return v
    return ''

def card(p):
    f = p['folio']; m = p['meta']; I = m.get('I', 'T')
    toks = ptext.get(f, [])
    c = Counter(toks)
    top = c.most_common(5)
    dist = sorted(((w, k * math.log(NP / df[w])) for w, k in c.items() if k >= 2), key=lambda x: -x[1])
    dist = [w for w, _ in dist if w not in dict(top)][:4]
    unique = sum(1 for w in c if allc[w] == c[w])
    t = p['title'].strip('"')
    title_ar, note = TITLES.get(t, ('', ''))
    what = SECT_DESC.get(I, '')
    pl = plants(p['desc']) if I == 'H' else ''
    if pl:
        what += f' حسب وصف الباحثين: {pl}.'
    if note:
        what += ' ' + note
    if I == 'Z' and plabels[f]:
        what += f' عدد الكلمات المكتوبة بجانب الشخصيات: {plabels[f]}.'
    hand = m.get('H')
    rows = [f"الكراسة {E(m.get('Q', '?'))}",
            f"لغة كورييه {E(m.get('L', '?'))}" if m.get('L') else 'لغة كورييه غير محددة',
            f'الناسخ {E(hand)}' if hand else 'الناسخ غير محدد']
    col = colors(p['colors'])
    if col:
        rows.append('الألوان: ' + col)
    stats = f"{plines[f]} سطر نص · {len(toks)} كلمة · {plabels[f]} تسمية · {unique} كلمة لا تظهر إلا هنا"
    first = pfirst.get(f) or ''
    if len(first) > 70:
        first = first[:70].rsplit(' ', 1)[0] + ' …'
    pg, first_unit = F2P.get(f, (None, False))
    pic = ''
    wide = False
    if pg:
        others = [x for x in PMAP[pg] if x != f]
        if first_unit:
            from PIL import Image as _I
            w, h = _I.open(os.path.join(THUMBS, f'p{pg:03d}.jpg')).size
            wide = w > 1.2 * h
            cap = f'صورة النسخة الرقمية، صفحة {pg}' + ('، صفحة مطوية تضم ' + '، '.join(PMAP[pg]) if len(PMAP[pg]) > 1 else '')
            pic = f'<div class="pic"><img src="{os.path.join(THUMBS, f"p{pg:03d}.jpg")}"><div class="cap">{E(cap)}</div></div>'
    parts = [f'<div class="card{" wide" if wide else ""}">' + pic + f'<div class="body"><div class="card-h"><span class="folio">{E(f)}</span>'
             f'<span class="ttl">{E(title_ar)}</span><span class="chip s{I}">{SECT.get(I, "")}</span></div>',
             f'<div class="meta">{" · ".join(rows)}</div><div class="stats">{stats}</div>',
             ]
    if pg and pg in PV.V:
        seen = PV.V[pg]
        if not first_unit:
            seen = 'جزء من صفحة مطوية صورتها في البطاقة السابقة. ' + seen
        if pg in PV.APPROX:
            seen += ' (مطابقة الصورة بهذه الورقة تقريبية)'
        parts.append(f'<p><b>ما نراه في الصورة:</b> {E(seen)}</p>')
    parts.append(f'<p><b>ماذا في الصفحة:</b> {E(what)}</p>')
    if first:
        parts.append(f'<p><b>أول سطر:</b> <span class="eva line" dir="ltr">{E(first)}</span></p>')
    if top:
        parts.append('<p><b>أكثر الكلمات:</b> ' + ' '.join(f'<span class="eva" dir="ltr">{E(w)} ({k})</span>' for w, k in top) + '</p>')
    if dist:
        parts.append('<p><b>كلمات تميّز الصفحة:</b> ' + ' '.join(f'<span class="eva" dir="ltr">{E(w)}</span>' for w in dist) + '</p>')
    parts.append('</div></div>')
    return ''.join(parts)

cards = ''.join(card(p) for p in meta)
sect_counts = Counter(p['meta'].get('I', 'T') for p in meta)

def img(name, cap):
    return f'<figure><img src="{os.path.join(os.path.abspath(OUT), name)}"><figcaption>{cap}</figcaption></figure>'

CHAPTERS = open(os.path.join(HERE, 'book_chapters.html'), encoding='utf-8').read()
CHAPTERS = CHAPTERS.replace('{{IMG_FINGERPRINT}}', img('voynich_fingerprint_ar.png', 'الشكل 1: البصمة الإحصائية لنص فوينيتش مقارنة بسبع لغات'))
CHAPTERS = CHAPTERS.replace('{{IMG_ARABIC}}', img('voynich_arabic_test.png', 'الشكل 2: محاولة تحويل الرموز إلى حروف عربية'))
CHAPTERS = CHAPTERS.replace('{{IMG_WORLD}}', img('voynich_world_languages.png', 'الشكل 3: فوينيتش مقابل 100 لغة'))
CHAPTERS = CHAPTERS.replace('{{IMG_MERGED}}', img('voynich_merged_decoder.png', 'الشكل 4: أداة دمج الرموز في 12 لغة'))
CHAPTERS = CHAPTERS.replace('{{IMG_FAKE}}', img('voynich_best_fake.png', 'الشكل 5: أقوى نص مزيف بلا معنى مقابل فوينيتش'))
CHAPTERS = CHAPTERS.replace('{{IMG_NULLS}}', img('voynich_nulls_anagram.png', 'الشكل 6: رموز التضليل واختبار ادعاء العبرية المخلوطة'))
CHAPTERS = CHAPTERS.replace('{{IMG_ATLAS}}', img('voynich_glyph_atlas.png', 'الشكل 7: خريطة أماكن الرموز داخل الكلمة والسطر'))
CHAPTERS = CHAPTERS.replace('{{N_PAGES}}', str(len(meta)))
CHAPTERS = CHAPTERS.replace('{{COVER_IMG}}', f'<img src="{os.path.join(THUMBS, "p128.jpg")}">')
legend = ''.join(f'<li><span class="chip s{k}">{v}</span> {sect_counts.get(k, 0)} صفحة: {SECT_DESC[k]}</li>' for k, v in SECT.items())
CHAPTERS = CHAPTERS.replace('{{SECTION_LEGEND}}', legend)

REFS = open(os.path.join(HERE, 'book_refs.html'), encoding='utf-8').read()
CSS = open(os.path.join(HERE, 'book.css'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>مخطوطة فوينيتش: أطلس الصفحات وتحليل شامل</title>
<style>{CSS}</style></head><body>{CHAPTERS}<section class="atlas"><div class="cards">{cards}</div></section>{REFS}</body></html>'''
open(os.path.join(OUT, 'voynich_book.html'), 'w', encoding='utf-8').write(doc)
print('pages in atlas:', len(meta), dict(sect_counts))
