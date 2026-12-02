# The expanded reading page of each atlas unit ("قراءة موسّعة"), executed inside the atlas builder (tail_book).
# Everything here is computed for the page itself, so that no paragraph repeats from page to page;
# general explanations live once in chapter 1.
import deep_notes as DN

HERB_POOL = [
 'كتاب ديسقوريدس «المادة الطبية» (القرن الأول) وصف نحو ستمئة نبتة، وتُرجم إلى العربية في بغداد في القرن التاسع ثم نُقّح في قرطبة في القرن العاشر، فصار أساس كتب الأعشاب في الشرق والغرب.',
 'كتاب «الأعشاب» المنسوب إلى أبوليوس (القرن الرابع) نُسخ مصوّراً ألف سنة، وكان كل رسام ينسخ رسم من قبله لا النبتة نفسها، فابتعدت الرسوم عن أصلها حتى صار كثير منها لا يُعرف. وهذا أحد أسباب صعوبة تحديد نباتات فوينيتش.',
 '«أعشاب كرارة» المرسومة في بادوفا نحو 1390 إلى 1404 ترجمة إيطالية لكتاب عربي لابن سرابيون، وفيها رسوم نباتات طبيعية دقيقة. فهي من المكان والزمان نفسيهما تقريباً لرق فوينيتش، وتُظهر أن الرسم الطبيعي كان ممكناً يومها.',
 'في كتب الأعشاب الوسيطة يُرسم الجذر كبيراً في الغالب، لأن الجذر هو الدواء في نباتات كثيرة، ويُرسم الساق والورق والزهر بطريقة تخطيطية تجمع النبتة في صورة واحدة.',
 'مخطط دير القديس غال (القرن التاسع) فيه حديقة أعشاب طبية بأسمائها، وكانت حدائق الأديرة صيدليات حية يزرع فيها الرهبان ما يحتاجونه للعلاج.',
 'ابن جلجل القرطبي شرح أسماء ديسقوريدس في القرن العاشر، وابن البيطار جمع في القرن الثالث عشر أكثر من ألف وأربعمئة دواء مفرد، وانتقل كثير من هذا العلم إلى أوروبا عبر الأندلس وصقلية.',
 'ميّز الأطباء القدماء الدواء بطبعه: حار أو بارد، ورطب أو يابس، ودرجته من الأولى إلى الرابعة. فمدخل النبتة الكامل يذكر طبعها قبل منافعها.',
 'كتاب «في الأعشاب» المرسوم في لومبارديا نحو 1300 أعاد الرسم الطبيعي إلى كتب الأعشاب الأوروبية، ومنه نسخ كثيرة في القرن الخامس عشر.',
]
ROLE = {
 1: ['مدخل كامل في فقرة واحدة'],
 2: ['الاسم والوصف؟', 'المنافع والاستعمال؟'],
 3: ['الاسم والوصف؟', 'المنافع؟', 'التحضير أو التحذير؟'],
}
def _roles(n, I):
    if I == 'S':
        return ['وصفة؟'] * n
    if I == 'H' or I == 'P':
        if n in ROLE:
            return ROLE[n]
        return ['الاسم والوصف؟'] + ['تفصيل؟'] * (n - 2) + ['خاتمة أو تحذير؟']
    return [''] * n

def _T(t):
    return re.sub(r'\s*\(([^()]*)\)', r'، \1', t) if t else t
def SQ(I):
    n = SECT.get(I, '')
    return n if n.startswith('القسم') else 'قسم ' + n
SEC_PAGES = defaultdict(list)
for _p in meta:
    SEC_PAGES[_p['meta'].get('I', 'T')].append(_p['folio'])
def _idx(f, I):
    return SEC_PAGES[I].index(f) if f in SEC_PAGES[I] else 0
_SEC_WORDS = {s: len(SEC_TOK[s]) for s in SEC_TOK}
def link_shares(f):
    """Share of this page's different words that also occur in each other section (outside this page)."""
    tk = set(ptext.get(f, []))
    if not tk:
        return {}
    own = Counter(ptext.get(f, []))
    out = {}
    for s, c in SEC_TOK.items():
        n = sum(1 for w in tk if c[w] - (own[w] if SECI.get(f) == s else 0) > 0)
        out[s] = n / len(tk)
    return out
_LS = {g: link_shares(g) for g in ptext if len(ptext[g]) >= 20}
def _sec_avg(I, s):
    v = [_LS[g][s] for g in _LS if SECI.get(g) == I and s in _LS[g]]
    return sum(v) / len(v) if v else 0
_SECAVG = {(I, s): _sec_avg(I, s) for I in SEC_PAGES for s in SEC_TOK}
_WAVG = {I: (sum(len(ptext.get(g, [])) for g in SEC_PAGES[I] if ptext.get(g)) / max(1, sum(1 for g in SEC_PAGES[I] if ptext.get(g)))) for I in SEC_PAGES}

def para_map(f, I):
    pars = [pp for pp in pparl.get(f, []) if pp['toks']]
    if not pars:
        return '', []
    roles = _roles(len(pars), I)
    mx = max(len(pp['toks']) for pp in pars)
    rows = ''
    y = 0
    for k, pp in enumerate(pars[:9]):
        w = len(pp['toks']); bw = max(4, 230 * w / mx)
        rows += (f'<text x="636" y="{y + 13}" text-anchor="end" font-size="11.5" fill="#3b2f22">الفقرة {k + 1}</text>'
                 f'<rect x="{575 - bw:.1f}" y="{y + 3}" width="{bw:.1f}" height="14" rx="3" fill="{SC[I]}" opacity="0.85"/>'
                 f'<text x="335" y="{y + 14}" text-anchor="end" font-size="11" fill="#3b2f22">كلمات: {w} · أسطر: {pp["lines"]}</text>'
                 + (f'<text x="205" y="{y + 14}" text-anchor="end" font-size="10.5" fill="#7a6a55">{E(roles[k])}</text>' if roles[k] else ''))
        y += 22
    svg = f'<svg viewBox="0 0 640 {y + 2}" class="pmap" style="width:100%">{rows}</svg>'
    return svg, pars

def anatomy(f, I):
    """Per paragraph: first word, words found nowhere else, words shared with the recipes, the commonest word."""
    pars = [pp for pp in pparl.get(f, []) if pp['toks']]
    if len(pars) < 1:
        return ''
    rows = []
    for k, pp in enumerate(pars[:7]):
        t = pp['toks']; c = Counter(t)
        hap = [w for w in dict.fromkeys(t) if allc[w] == 1]
        sh = sum(1 for w in set(t) if SEC_TOK['S'][w] > 0 and SECI.get(f) != 'S') / max(1, len(set(t)))
        w0, k0 = c.most_common(1)[0]
        rows.append([str(k + 1), ev(t[0]), (' '.join(ev(w) for w in hap[:2]) + (f' و{len(hap) - 2} غيرها' if len(hap) > 2 else '')) if hap else '—',
                     f'{100 * sh:.0f}%' if SECI.get(f) != 'S' else '—', f'{ev(w0)} ×{k0}' if k0 > 1 else '—'])
    head = ['#', 'أول كلمة', 'كلمات لا ترد إلا هنا', 'مشتركة مع الوصفات', 'الأكثر تكراراً']
    th = ''.join(f'<th>{h}</th>' for h in head)
    tr = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows)
    return f'<h4>تشريح الفقرات</h4><table class="dtab anat"><tr>{th}</tr>{tr}</table>'

def _top_word(f):
    tk = ptext.get(f, [])
    if not tk:
        return None
    c = Counter(tk)
    w, k = c.most_common(1)[0]
    rank = sorted(allc, key=lambda x: -allc[x]).index(w) + 1 if allc[w] > 1 else None
    return w, k, rank

def _same_family(f):
    if f not in PL.P:
        return []
    fam = PL.P[f][2]
    return [g for g in PL.P if g != f and PL.P[g][2] == fam]

def deep_hypothesis(p, f, I):
    tk = ptext.get(f, []); n = len(tk); pars = [pp for pp in pparl.get(f, []) if pp['toks']]
    avg = _WAVG.get(I, 0); ls = _LS.get(f, {})
    longer = 'أطول' if n > 1.15 * avg else 'أقصر' if n < 0.85 * avg else 'قريب'
    cmp_ = (f'{n} كلمة، {"وهذا قريب من" if longer == "قريب" else "وهو " + longer + " من"} متوسط صفحات قسمها ({avg:.0f} كلمة)') if n else ''
    out = []
    if I == 'H':
        if f in PL.P:
            ar, lat, fam, use = PL.P[f]
            out.append(f'إن كانت هذه الصفحة مدخلاً عن نبتة اقتُرح أنها <b>{E(ar)}</b> (<i>{E(lat)}</i>)، فنصها {cmp_}. '
                       + ('فالكاتب أطال في هذه النبتة أكثر من غيرها، ولعلها كانت عنده أهم أو أكثر استعمالاً.' if longer == 'أطول' else
                          'فهو مدخل مختصر، كأن النبتة معروفة لا تحتاج وصفاً طويلاً، أو أن منافعها قليلة.' if longer == 'أقصر' else
                          'فهو مدخل عادي الطول في هذا القسم.'))
        else:
            out.append(f'لم يقترح أحد اسماً مقنعاً لهذه النبتة. ونص الصفحة {cmp_}. '
                       + ('وطول المدخل يوحي بنبتة لها استعمالات كثيرة.' if longer == 'أطول' else 'وقِصره يوحي بمدخل مختصر.' if longer == 'أقصر' else ''))
    elif I == 'Z' and f in DP.ZOD:
        sign = DP.ZOD[f][0]
        sib = [g for g in DP.ZOD if g != f]
        lab = set(plabw.get(f, []))
        shared = sorted({g for g in sib for w in plabw.get(g, []) if w in lab})
        out.append(f'صفحة برج <b>{E(sign)}</b> فيها {plabels[f]} تسمية. ' +
                   (f'ومن تسمياتها ما يظهر أيضاً في صفحات أبراج أخرى ({", ".join(ev(g) for g in shared[:4])})، ' if shared else 'ولا تتكرر أي من تسمياتها في صفحات الأبراج الأخرى، ')
                   + 'وهذا مهم: لو كانت التسميات أسماء أيام الشهر أو درجاته لتكرر بعضها من برج إلى برج، ولو كانت أسماء نجوم بعينها لما تكررت.')
    elif I == 'S':
        if pars:
            ws = [len(pp['toks']) for pp in pars]
            st = Counter(pp['toks'][0] for pp in pars)
            w0, k0 = st.most_common(1)[0]
            out.append(f'في الصفحة {len(pars)} فقرة قصيرة، متوسطها {sum(ws) / len(ws):.0f} كلمة، أقصرها {min(ws)} وأطولها {max(ws)}. '
                       f'إن كانت كل فقرة وصفة، فالصفحة تجمع {len(pars)} وصفة، وتفاوت أطوالها يعني تفاوت عدد المكونات أو خطوات التحضير. '
                       + (f'و{k0} منها تبدأ بالكلمة نفسها {ev(w0)}، كما تبدأ الوصفات اللاتينية بكلمة «خذ».' if k0 > 1 else 'ولا تتكرر الكلمة الأولى بين فقراتها، فإن كانت وصفات فلا تبدأ بصيغة ثابتة.'))
    elif I == 'B':
        out.append(f'صفحة من القسم البيولوجي فيها {plabels[f]} تسمية و{n} كلمة في النص. '
                   + (f'ومفرداتها تظهر في الوصفات بنسبة {100 * ls.get("S", 0):.0f}% (متوسط القسم {100 * _SECAVG[("B", "S")]:.0f}%)، ' if ls else '')
                   + 'والقرب من الوصفات صفة هذا القسم كله، كما بيّن الفصل 5، فكأن الحمّام والوصفة يكمل أحدهما الآخر.')
    elif I == 'P':
        lw = plabw.get(f, [])
        inh = sum(1 for w in set(lw) if SEC_TOK['H'][w] > 0)
        out.append(f'صفحة صيدلة فيها {plabels[f]} تسمية بجانب الجرار وأجزاء النباتات. ' +
                   (f'{inh} من تسمياتها المختلفة ({100 * inh / max(1, len(set(lw))):.0f}%) تظهر أيضاً في نصوص قسم النباتات. ' if lw else '')
                   + 'لو كانت التسميات أسماء النباتات المرسومة لتوقعنا أن نجدها في صفحات تلك النباتات، واختبار الفصل 5 وجد التطابق في حدود الصدفة.')
    else:
        out.append(f'صفحة من {SQ(I)}. ' + (f'نصها {cmp_}.' if cmp_ else '') + (f' وفيها {plabels[f]} تسمية.' if plabels[f] else ''))
    if ls and I in ('H', 'P', 'S', 'B'):
        others = sorted(((s, v) for s, v in ls.items() if s != I and s in SECT), key=lambda x: -x[1])
        if others:
            s, v = others[0]
            d = v - _SECAVG.get((I, s), 0)
            out.append(f'وأكثر قسم يشاركها مفرداتها بعد قسمها هو {SQ(s)}: {100 * v:.0f}% من كلماتها المختلفة تظهر فيه، '
                       + ('وهذا أعلى من المعتاد في قسمها، فلعل الصفحة أقرب إلى ذلك القسم في موضوعها.' if d > 0.05 else
                          'وهذا أقل من المعتاد في قسمها.' if d < -0.05 else 'وهذا قريب من المعتاد في قسمها.'))
    return out

def deep_context(f, I):
    """One background item for the page: the suggested plant's history, the sign, or a fact about the section."""
    out, warn = [], ''
    if I == 'H' or f in PL.P:
        if f in PL.P:
            lat = PL.P[f][1]
            h = DN.PLANT_HIST.get(lat, '')
            same = [g for g in PL.P if PL.P[g][1] == lat]
            if same and same[0] != f:
                h = f'اقتُرحت النبتة نفسها للصفحة {ev(same[0])} أيضاً. ' + E(h)
            else:
                h = E(h)
            out.append(h)
            if lat in DN.TOXIC:
                warn = 'تنبيه: النبتة المقترحة سامة أو خطرة، وما يُذكر عنها هنا تاريخ لا وصفة. لا تُجرَّب.'
            if lat in DN.NEWWORLD:
                warn = 'تنبيه تاريخي: النبتة المقترحة أمريكية الأصل، فلا يمكن أن يرسمها كاتب أوروبي قبل نهاية القرن الخامس عشر إن صح تأريخ الرق.'
            out.append(E(HERB_POOL[(_idx(f, 'H') + 2) % len(HERB_POOL)]))
        else:
            out.append(E(HERB_POOL[_idx(f, 'H') % len(HERB_POOL)]))
    elif I == 'Z' and f in DP.ZOD:
        sign, month, mm, bab, body, note = DP.ZOD[f]
        el, labor = DN.ZOD_X.get(sign, ('', ''))
        out.append(f'برج {E(sign)} في الطب القديم {E(el)}. {E(labor)} ' + E(DN.BLOOD_RULE.format(part=body)))
    else:
        pool = DN.POOL.get(I) or DN.POOL['T']
        out.append(E(pool[_idx(f, I) % len(pool)]))
    return out, warn

def deep_benefits(f, I):
    out = []
    tw = _top_word(f)
    if tw:
        w, k, rank = tw
        if k > 1:
            out.append(f'أكثر كلمة تكراراً في الصفحة {ev(w)} ({k} مرات)' + (f'، وهي في المرتبة {rank} بين كلمات المخطوطة كلها.' if rank else '.'))
    tk = ptext.get(f, [])
    if tk:
        lw = max(tk, key=lambda x: (len(glyphs(x)), x))
        out.append(f'أطول كلمة في الصفحة {ev(lw)}: {len(glyphs(lw))} رموز، والمتوسط في المخطوطة نحو 4.5.')
    if I == 'H' and f in PL.P:
        lat = PL.P[f][1]
        h = DN.PLANT_HIST.get(lat, '')
        sents = [s for s in re.split(r'(?<=\.)\s+', h) if s]
        if len(sents) >= 2:
            pass                                   # the whole note is already in the context column
    if I == 'Z' and f in DP.ZOD:
        out.append(f'اسم الشهر المكتوب على الصفحة {ev(DP.ZOD[f][2])} بهجاء قريب من الفرنسية القديمة أو الأوكسيتانية، وهو من القرائن القليلة على مكان مرور المخطوطة.')
    rel = related(f, 1)
    if rel:
        g = rel[0]; t = _T(title_of(next(q for q in meta if q['folio'] == g))[0] or SECT.get(SECI.get(g, 'T'), ''))
        same = SECI.get(g) == I
        out.append(f'أقرب صفحة إليها في المفردات {ev(g)} ({E(t)})، ' + ('وهي من القسم نفسه.' if same else f'مع أنها من قسم آخر ({SECT.get(SECI.get(g), "")}): المفردات هنا تعبر حدود الأقسام.'))
    return out

def deep_questions(f, I):
    out = []
    if I == 'H' and f in PL.P:
        sf = _same_family(f)
        fam = PL.P[f][2]
        if sf:
            out.append(f'اقتُرحت نباتات من الفصيلة نفسها ({E(fam)}) للصفحات {"، ".join(ev(g) for g in sf[:4])}. هل تشترك هذه الصفحات في كلمات أكثر مما تشترك مع غيرها؟ '
                       'اختبار الفصل 5 قال «لا» للمخطوطة كلها، لكن قارن أنت كلماتها النادرة بعينك.')
        else:
            out.append(f'لم تُقترح الفصيلة {E(fam)} لأي صفحة أخرى. فإن صح الاقتراح، فكلمات هذه الصفحة النادرة يجب ألا تتكرر في صفحات نباتات بعيدة عنها.')
    tw = _top_word(f)
    if tw and tw[1] > 2:
        w = tw[0]
        pages = [g for g in ptext if g != f and w in ptext[g]]
        out.append(f'الكلمة {ev(w)} تتكرر هنا كثيراً، وتظهر في {len(pages)} صفحة أخرى. لو كانت اسماً خاصاً بهذه الصفحة لقلّ ظهورها في غيرها؛ '
                   + ('وظهورها الواسع يرجّح أنها كلمة وظيفية أو صيغة متكررة.' if len(pages) > 20 else 'وظهورها المحدود يستحق أن تقارن الصفحات التي تظهر فيها.'))
    if I == 'Z':
        out.append('هل تختلف تسميات الحلقة الخارجية عن الداخلية؟ إن كانت الحلقات أياماً متتابعة، فالمتوقع أن تتشابه التسميات المتجاورة، واختبار الفصل 8 لم يجد ذلك.')
    if I == 'S':
        out.append('إن كانت النجوم بجانب الفقرات علامات وصفات، فعدد النجوم يجب أن يساوي عدد الفقرات. عُدّها في الصورة وقارنها بخريطة الفقرات.')
    if I == 'B':
        out.append('هل تتكرر تسميات هذه الصفحة بجانب الأحواض أم بجانب الشخصيات؟ مكان التسمية في الرسم يدل على ما تسمّيه.')
    if I == 'P':
        out.append('هل تظهر تسمية الجرة في الصفحة التي رُسمت فيها النبتة نفسها؟ هذا هو الاختبار المباشر لفكرة أن التسميات أسماء نباتات.')
    return out[:3]

def top_words_chart(f, I, k=7):
    tk = ptext.get(f, [])
    if len(tk) < 15:
        return ''
    c = Counter(tk); n = len(tk)
    items = c.most_common(k)
    mx = max(max(v, n * allc[w] / NTOK_ALL) for w, v in items)
    rows = ''; y = 0
    for w, v in items:
        e = n * allc[w] / NTOK_ALL
        rows += (f'<text x="396" y="{y + 14}" text-anchor="end" font-size="13" font-family="monospace" fill="#3b2f22">{E(w)}</text>'
                 f'<rect x="{318 - 270 * v / mx:.1f}" y="{y + 3}" width="{270 * v / mx:.1f}" height="15" rx="3" fill="{SC[I]}" opacity="0.85"/>'
                 f'<line x1="{318 - 270 * e / mx:.1f}" x2="{318 - 270 * e / mx:.1f}" y1="{y + 1}" y2="{y + 20}" stroke="#3b2f22" stroke-width="2.2"/>'
                 f'<text x="{311 - 270 * max(v, e) / mx:.1f}" y="{y + 15}" text-anchor="end" font-size="12.5" fill="#3b2f22">{v}</text>')
        y += 23
    return (f'<div class="twc"><h4>أكثر كلمات الصفحة</h4><svg viewBox="0 0 400 {y + 2}" style="width:100%">{rows}</svg>'
            '<p class="cap">العمود: مرات الكلمة في الصفحة. الخط الداكن: المتوقع لو كانت الصفحة مثل المخطوطة كلها.</p></div>')

def compare_nearest(f, I):
    rel = related(f, 1)
    if not rel:
        return ''
    g = rel[0]; a, b = set(ptext.get(f, [])), set(ptext.get(g, []))
    if not a or not b:
        return ''
    sh = sorted((w for w in a & b if allc[w] <= 12), key=lambda w: allc[w])[:6]
    t = _T(title_of(next(q for q in meta if q['folio'] == g))[0] or SECT.get(SECI.get(g, 'T'), ''))
    return (f'<div class="cmpn"><h4>مقارنة بأقرب صفحة: {ev(g)} ({E(t)})</h4>'
            f'<p>في هذه الصفحة {len(ptext.get(f, []))} كلمة، وفي {ev(g)} {len(ptext.get(g, []))}. تشتركان في {len(a & b)} كلمة مختلفة، '
            + (f'منها كلمات نادرة في المخطوطة كلها: {" ".join(ev(w) for w in sh)}. والكلمات النادرة المشتركة أقوى دليل على قرب الموضوع من الكلمات الشائعة.' if sh else 'وكلها كلمات شائعة.')
            + '</p></div>')

def deep_page(p, f, I, title_ar, lev=0):
    hyp = deep_hypothesis(p, f, I)
    ctx, warn = deep_context(f, I)
    ben = deep_benefits(f, I)
    qs = deep_questions(f, I)
    svg, pars = para_map(f, I)
    if lev >= 1:
        ben = ben[:2]
    if lev >= 2:
        qs = qs[:1]
    if lev >= 3:
        hyp = hyp[:1]
    if lev >= 4:
        svg = ''
    pm = f'<div class="dmap"><h4>خريطة الفقرات</h4>{svg}</div>' if svg else ''
    strip = ''
    fr = FREE.get(f + '#c', 0)
    pg = F2P.get(f, (None,))[0]
    if STRIPS and pg and fr >= 34 and not LEV.get('E-' + f + '#c', 0):
        strip = detail_strip(f, pg, fr - 16, fold=not F2P.get(f, (None, True))[1])
    corners = '<i class="k1"></i><i class="k2"></i><i class="k3"></i><i class="k4"></i>'
    ctx_html = (f'<div class="dctx"><h4>{"ما تقوله كتب العصر" if I != "Z" else "البرج في كتب العصر"}</h4>'
                f'{"".join(f"<p>{x}</p>" for x in ctx)}{f"<p class=dw>{warn}</p>" if warn else ""}</div>')
    tw = top_words_chart(f, I) if lev < 1 else ''
    mid = (f'<div class="row2"><div class="c50">{tw}</div><div class="c50">{ctx_html}</div></div>' if tw else ctx_html)
    if lev >= 5:
        mid = ''
    if lev >= 6:
        ben, qs = [], []
    return (f'<section class="fp pc s{I}" data-f="{E(f)}#c">{corners}{band(f, I, "قراءة موسّعة: " + E(title_ar))}<div class="deep">'
            f'<h3>ما الذي ترجّحه الأدلة هنا؟</h3>{"".join(f"<p>{x}</p>" for x in hyp)}{evidence_html(p, f, I)}{plant_box(f, lev >= 4) if I == "H" else ""}{(zodiac_box(f, lev >= 4) + "".join(zodiac_box(g, lev >= 3, True) for g in ZCOMP.get(f, ()))) if I == "Z" else ""}{pm}{mid}'
            + (anatomy(f, I) if lev < 2 else '')
            + (first_line_gloss(f) if lev < 3 else '')
            + (compare_nearest(f, I) if lev < 1 else '')
            + (f'<h4>فوائد من هذه الصفحة</h4><ul class="ben">{"".join(f"<li>{x}</li>" for x in ben)}</ul>' if ben else '')
            + (f'<h4>أسئلة مفتوحة، وكيف تختبرها</h4><ol class="oq">{"".join(f"<li>{x}</li>" for x in qs)}</ol>' if qs else '')
            + f'{strip}</div></section>')

def what_specific(p, f, I, note):
    """'What is on the page', for the side column: specific to the page, not the section."""
    if f in PL.P:
        ar, lat, fam, use = PL.P[f]
        return f'اقتُرح أن الرسم لنبتة {ar} ({lat})، من الفصيلة {fam}. ' + (note or '')
    bits = []
    i = _idx(f, I); n = len(SEC_PAGES[I])
    bits.append(f'الصفحة {i + 1} من {n} في {SQ(I)}.')
    if note:
        bits.append(note)
    return ' '.join(bits)

def side_fact(f, I):
    if I == 'H' and f not in PL.P:
        return HERB_POOL[(_idx(f, 'H') + 4) % len(HERB_POOL)]
    if I == 'H':
        return HERB_POOL[_idx(f, 'H') % len(HERB_POOL)]
    pool = DN.POOL.get(I) or DN.POOL['T']
    return pool[(_idx(f, I) + 1) % len(pool)]

# ---------------------------------------------------------------- the derived language (chapter 16) and the evidence behind each reading
import csv as _csv
# trait coding of the drawings and the three nearest plants (chapter 15, section 11)
_PMT = json.load(open(os.path.join(OUT, 'plant_match.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'plant_match.json')) else {'pages': {}}
_PRG = {}
exec(open(os.path.join(HERE, 'plant_ref.py'), encoding='utf-8').read(), _PRG)
_PREF = {r['latin']: r for r in _PRG['load']()}
_TAR = {'root': ('الجذر', {'T': 'وتدي', 'B': 'بصلي', 'R': 'جذمور أفقي', 'U': 'درني', 'F': 'ليفي', 'X': 'غير مألوف'}),
        'arr': ('الأوراق', {'A': 'متبادلة', 'O': 'متقابلة', 'W': 'في تاج أو سوار', 'Bas': 'وردة قاعدية', 'One': 'ورقة واحدة'}),
        'leaf': ('شكلها', {'lin': 'شريطية', 'lan': 'رمحية', 'ov': 'بيضوية', 'rnd': 'مستديرة', 'hrt': 'قلبية أو سهمية', 'palm': 'كفية مفصصة', 'pinn': 'مركبة ريشية', 'dis': 'عميقة التقطيع', 'none': 'لا أوراق'}),
        'margin': ('حافتها', {'E': 'ملساء', 'T': 'مسننة', 'L': 'مفصصة'}),
        'flower': ('الزهرة', {'umb': 'خيمية', 'comp': 'رأس مركّب', 'bell': 'جرسية', 'spike': 'سنبلة', 'single': 'مفردة', 'cluster': 'عنقود', 'none': 'بلا زهرة'}),
        'fruit': ('ثمر ظاهر', {'1': 'نعم', '0': 'لا'})}
_COL = {'b': 'أزرق', 'r': 'أحمر', 'w': 'أبيض', 'y': 'أصفر أو بني', 'g': 'أخضر', 'n': ''}
_PP = {}
exec(open(os.path.join(HERE, 'plant_prefs.py'), encoding='utf-8').read(), _PP)
_OLDP = {}
exec(open(os.path.join(HERE, 'plant_oldid.py'), encoding='utf-8').read(), _OLDP)
_WHO = {'Petersen': 'بيترسن', "O'Neill": 'أونيل', 'Holm': 'هولم', 'ELV-G': 'إيثيل فوينيتش', 'ELV-B': 'إيثيل فوينيتش', 'ELV': 'إيثيل فوينيتش'}
_CONF = {3: 'قوي', 2: 'متوسط', 1: 'ضعيف'}
_CMP = json.load(open(os.path.join(OUT, 'composite.json'), encoding='utf-8'))['pages'] if os.path.exists(os.path.join(OUT, 'composite.json')) else {}
def old_ids(f):
    """Earlier identifications grouped by scholar, in Arabic order of mention."""
    out = {}
    for who, what in _OLDP['OLD'].get(f, []):
        k = _WHO.get(who.strip(), who.strip())
        out.setdefault(k, []).append(what.strip())
    return '؛ '.join(f'{k}: <span class="lat" dir="ltr">{E(", ".join(v))}</span>' for k, v in out.items())
def plant_box(f, compact=False):
    d = _PMT['pages'].get(f)
    pr = _PP['PREF'].get(f)
    if not d or not pr:
        return ''
    t = d['traits']
    tr = '، '.join(f'{_TAR[k][0]} {_TAR[k][1].get(t[k], t[k])}' for k in ('root', 'arr', 'leaf', 'margin', 'flower')) + ('، وفيها ثمر ظاهر' if t['fruit'] == '1' else '')
    col = ' و'.join(x for x in (_COL.get(c, '') for c in t['fcol']) if x)
    tops = '، '.join(f'{E(c["arabic"])} {c["score"]:.2f}' for c in d['top3'])
    old = old_ids(f)
    head = f'<p><b>رجّح السابقون:</b> {old}.</p>' if old else '<p><b>رجّح السابقون:</b> لم يقترح أحد منهم اسماً لهذا الرسم.</p>'
    if pr['conf']:
        rel = {'agree': 'ويتفق مع ترجيحهم', 'genus': 'ويتفق معهم في الجنس أو الفصيلة ويختلف في النوع', 'differ': 'ويختلف عن ترجيحهم',
               'none': ''}[pr['rel']]
        mine = (f'<p class="pmine"><b>ونرجّح:</b> {E(pr["ar"])} <span class="lat" dir="ltr">{E(pr["latin"])}</span>'
                f' <span class="pconf c{pr["conf"]}">ترجيح {_CONF[pr["conf"]]}</span>{("، " + rel) if rel else ""}.</p>')
        why = '<p><b>لماذا:</b> ' + '؛ '.join(pr['why']) + '.</p>'
        use = f'<p><b>في الطب الوسيط:</b> {pr["use"]}.</p>' if pr.get('use') and not compact else ''
    else:
        mine = '<p class="pmine"><b>ونرجّح:</b> لا نرجّح اسماً؛ الأدلة لا تكفي.</p>'
        why = '<p><b>ما في الرسم:</b> ' + '؛ '.join(pr['why']) + '.</p>'
        use = ''
    ag = f'<p><b>{"وما يضعف ترجيحنا" if pr["conf"] else "لماذا لا نقبل اقتراحاتهم"}:</b> {pr["against"]}.</p>' if pr.get('against') else ''
    c = _CMP.get(f)
    mix = ''
    if c and c['gain'] >= 0.10 and not compact:
        an = lambda x: E(_PREF[x]['arabic']) if x in _PREF else E(x)
        mix = f'<p><b>قراءة مركّبة:</b> جذره وساقه أقرب إلى {an(c["below"])}، وأوراقه وزهرته أقرب إلى {an(c["above"])}؛ يرتفع التطابق {100 * c["gain"]:.0f} نقطة إن عددناه نبتتين (الفصل 10).</p>'
    tail = '' if compact else (f'<p class="pp">صفات الرسم: {tr}' + (f'، ولون الزهرة {col}' if col else '') + f'. وأقرب ثلاث نباتات بالصفات: {tops}.</p>')
    return f'<div class="pbox"><h4>رجّح السابقون، ونرجّح</h4>{head}{mine}{why}{use}{ag}{mix}{tail}</div>'

# ---------------------------------------------------------------- the zodiac figures, sign by sign (chapter 8)
_ZL = json.load(open(os.path.join(OUT, 'zodiac_labels.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'zodiac_labels.json')) else {'pages': {}}
# element and qualities, season and humour of the Galenic calendar, and what the drawing adds, per page
ZINFO = {
 'f70v2': ('مائي بارد رطب', 'آخر الشتاء، وفصل البلغم', 'كل الأشخاص في براميل أو أحواض، ولا ثياب. وفي الوسط بين السمكتين نجمتان، فعدد النجوم في الصفحة 31 مع أن الأشخاص 29.'),
 'f70v1': ('ناري حار يابس', 'أول الربيع، وفصل الدم الذي يبدأ فيه الفصد', 'نصف البرج فقط في هذه الصفحة (15 شخصاً)، وكثير من النساء بثياب مخططة داخل براميل مزخرفة.'),
 'f71r': ('ناري حار يابس', 'أول الربيع، وفصل الدم الذي يبدأ فيه الفصد', 'النصف الثاني من الحمل (15 شخصاً)، بثياب وبراميل أبسط زخرفة من الصفحة الأولى.'),
 'f71v': ('ترابي بارد يابس', 'قلب الربيع، فصل الدم', 'نصف البرج (15 شخصاً). البراميل تقل، والثياب باقية.'),
 'f72r1': ('ترابي بارد يابس', 'قلب الربيع، فصل الدم', 'النصف الثاني من الثور (15 شخصاً). البراميل في الحلقة الداخلية وحدها، ثم تختفي من المخطوطة بعد هذه الحلقة تقريباً.'),
 'f72r2': ('هوائي حار رطب', 'آخر الربيع وأول الصيف', 'أول برج بلا براميل؛ بقيت أربعة أشخاص بثياب، وأحدهم يقف على أنبوب أفقي. وفي الوسط رجل وامرأة بدل التوأمين.'),
 'f72r3': ('مائي بارد رطب', 'أول الصيف، وفصل الصفراء', 'ثلاث حلقات (7 و11 و12)، وكل الأشخاص عراة. وتسمياته أبعد التسميات عن البادئتين ok وot.'),
 'f72v3': ('ناري حار يابس', 'قلب الصيف: «أيام الكلب» التي نهت كتب الطب الوسيط عن الفصد والدواء فيها', 'حلقتان (12 و18)، والأشخاص عراة.'),
 'f72v2': ('ترابي بارد يابس', 'آخر الصيف وأول الخريف، وفصل السوداء', 'حلقتان، ونجمة في الوسط، ونجمة ممحوة؛ ويعود فيها برميل ضحل واحد عودة نادرة.'),
 'f72v1': ('هوائي حار رطب', 'الخريف، وفصل السوداء', 'حلقتان (10 و20) تماماً، وفي الوسط ميزان بكفتين.'),
 'f73r': ('مائي بارد رطب', 'آخر الخريف', 'ثلاث حلقات (10 و16 و4)، ونجمة في الوسط فوق الحيوان، والحيوان أقرب إلى السحلية منه إلى العقرب.'),
 'f73v': ('ناري حار يابس', 'أول الشتاء، وفصل البلغم', 'ثلاث حلقات (10 و16 و4)، والرامي بقوس مستعرض (نشّاب) لا بقوس الأقدمين، واسم الشهر محشور كأنه أُضيف بعد الرسم.')}
ZCOMP = {'f70v2': ('f70v1',), 'f72r1': ('f72r2', 'f72r3'), 'f72v3': ('f72v2',)}   # fold-out panels without an expanded reading page of their own
def zodiac_box(f, compact=False, other=False):
    z = _ZL['pages'].get(f); info = ZINFO.get(f)
    if not z or not info or f not in DP.ZOD:
        return ''
    sign, month, mm, bab, body, note = DP.ZOD[f]
    rings = ' و'.join(str(x) for x in z['stolfi_bands'])
    bar = {'all': 'كلهم في براميل أو أحواض', 'some': 'بعضهم في براميل', 'inner': 'أهل الحلقة الداخلية في براميل', 'one': 'برميل واحد أو أنبوب',
           0: 'لا براميل'}[z['barrels']]
    dr = {'many': 'وكثير منهم بثياب', 0: 'وكلهم عراة', 4: 'وأربعة منهم بثياب'}[z['dressed']]
    n_ok, n_ot, n_x = z['ok'], z['ot'], z['other']
    head = (f'برج {E(sign)} في اللوحة المجاورة ({f})' if other else 'من حول البرج؟ وماذا كانوا يرون فيه؟')
    return (f'<div class="zbox"><h4>{head}</h4>'
            f'<p><b>الأشخاص:</b> {sum(z["stolfi_bands"])} في حلقات من الداخل إلى الخارج: {rings}؛ {bar}، {dr}. '
            f'وتسمياتهم: {n_ot} تبدأ بـ<span class="eva">ot</span> و{n_ok} بـ<span class="eva">ok</span> و{n_x} بغيرهما.</p>'
            f'<p><b>البرج في طب العصر:</b> {info[0]}، يحكم {body}، وموسمه {info[1]}.' + ('' if other else ' وكان الطبيب لا يفصد العضو الذي يحكمه البرج إذا كان القمر فيه.') + '</p>'
            + ('' if compact else f'<p><b>ما يضيفه الرسم:</b> {info[2]}</p>') + '</div>')
LEXA = {}
_lp = os.path.join(OUT, 'voynich_lexicon.csv')
if os.path.exists(_lp):
    for _r in _csv.DictReader(open(_lp, encoding='utf-8')):
        LEXA[_r['word']] = (_r['analysis'], _r['root_field'].split('|')[0], _r['root'].split('|')[0])
_FIELD_OF_SEC = {'H': 'النبات', 'B': 'الحمّامات والجسم', 'S': 'الوصفات', 'P': 'الصيدلة', 'Z': 'الأبراج', 'A': 'الفلك', 'C': 'الكون', 'T': 'النص'}
def root_fields(f):
    tk = ptext.get(f, [])
    c = Counter(LEXA[w][1] for w in tk if w in LEXA and LEXA[w][1])
    return c, len(tk)
def first_line_gloss(f):
    ls = plt.get(f) or []
    first = None
    for l in PLINE.get(f, []):
        if l[1] is not None and l[2]:
            first = l[2]; break
    if not first:
        return ''
    rows = ''.join(f'<tr><td>{ev(w)}</td><td dir="ltr">{E(LEXA.get(w, ("", ""))[0])}</td><td>{E(LEXA.get(w, ("", ""))[1]) or "عام"}</td></tr>' for w in first[:9])
    return (f'<h4>السطر الأول محللاً ببنية الكلمة</h4><table class="dtab gl1"><tr><th>الكلمة</th><th>بادئة - جذر - لاحقة</th><th>حقل الجذر</th></tr>{rows}</table>'
            '<p class="cap">التحليل والحقول من بنية الكلمات المستنبطة في الفصل 16: الحقل هو القسم الذي يكثر فيه الجذر، لا معنى مترجم.</p>')
_STR = {3: ('قوي ومستقل', 'st3'), 2: ('داعم', 'st2'), 1: ('ضعيف', 'st1')}
def evidence(p, f, I):
    """The reasons behind the page's reading, each with its strength."""
    ev_ = []
    draw = {'H': 'رسم نبتة كاملة من الجذر إلى الزهرة', 'Z': 'رسم برج في وسط دائرة من الشخصيات والنجوم', 'B': 'رسم نساء في أحواض تصلها أنابيب',
            'P': 'رسم جرار وأجزاء نباتات بجانبها تسميات', 'C': 'رسم دوائر ومخطط كوني', 'A': 'رسم دوائر فلكية: شمس أو قمر أو نجوم', 'S': 'نجوم في الهامش بجانب فقرات قصيرة',
            'T': 'نص بلا رسم'}.get(I)
    if draw:
        ev_.append((3 if I not in ('T',) else 1, 'الرسم', draw + '، وهذا ما يحدد نوع الصفحة قبل قراءة أي كلمة.'))
    c, n = root_fields(f)
    if n >= 20 and c:
        own = c.get(_FIELD_OF_SEC.get(I, ''), 0) / n
        top, tv = c.most_common(1)[0]
        st = 2 if own >= 0.12 else 1          # derived from the section itself: it can support, never prove
        ev_.append((st, 'الجذور', f'{100 * own:.0f}% من كلمات الصفحة جذورها من «حقل {_FIELD_OF_SEC.get(I, "")}»، أي من الجذور التي تكثر في هذا القسم'
                    + (f'، وأكثر الحقول فيها «{top}» ({100 * tv / n:.0f}%).' if top != _FIELD_OF_SEC.get(I, '') else '.')))
    ls = _LS.get(f, {})
    if ls and I in ('H', 'B', 'P', 'S'):
        others = sorted(((s, v) for s, v in ls.items() if s != I and s in SECT), key=lambda x: -x[1])
        if others:
            s, v = others[0]; d = v - _SECAVG.get((I, s), 0)
            ev_.append((2 if d > 0.05 else 1, 'المفردات المشتركة', f'{100 * v:.0f}% من كلماتها المختلفة تظهر في {SQ(s)} (المعتاد في قسمها {100 * _SECAVG.get((I, s), 0):.0f}%).'))
    tk = ptext.get(f, [])
    if tk:
        avg = _WAVG.get(I, 0)
        ev_.append((1, 'طول النص', f'{len(tk)} كلمة في {len([pp for pp in pparl.get(f, []) if pp["toks"]])} فقرة، ومتوسط قسمها {avg:.0f} كلمة. الطول يصف المدخل ولا يحدد موضوعه.'))
    if f in PL.P:
        ev_.append((1, 'اسم النبتة', f'اقتراح قديم، «{E(PL.P[f][0])}»، لم يؤكده اختبار الفصائل في الفصل 5، فهو أضعف الأدلة.'))
    if f in DP.ZOD:
        ev_.append((3, 'اسم الشهر', f'مكتوب على الصفحة نفسها ({ev(DP.ZOD[f][2])})، وإن كان بيد لاحقة، ويتفق مع البرج المرسوم.'))
    if plabels[f] and I in ('P', 'Z', 'B'):
        ev_.append((2, 'التسميات', f'{plabels[f]} تسمية بجانب أجزاء الرسم، فالكلمات هنا أسماء لما يُرى، أياً كانت لغتها.'))
    return ev_
def evidence_html(p, f, I, compact=False):
    ev_ = evidence(p, f, I)
    if not ev_:
        return ''
    if compact:
        items = ''.join(f'<li><span class="stg {_STR[s][1]}">{_STR[s][0]}</span> {E(k)}</li>' for s, k, _ in ev_[:5])
        return f'<div class="sn evs"><h4>على ماذا تقوم القراءة؟</h4><ul>{items}</ul></div>'
    rows = ''.join(f'<tr><td><b>{E(k)}</b></td><td>{t}</td><td><span class="stg {_STR[s][1]}">{_STR[s][0]}</span></td></tr>' for s, k, t in ev_)
    n3 = sum(1 for s, _, _ in ev_ if s == 3); n2 = sum(1 for s, _, _ in ev_ if s == 2)
    verdict = ('نوع الصفحة ثابت بدليلين مستقلين عن النص (الرسم واسم الشهر)، وما سواهما يدعمهما.' if n3 >= 2 else
               'نوع الصفحة ثابت بدليل مستقل عن النص هو الرسم، والأدلة الداعمة مأخوذة من النص نفسه فهي تسنده ولا تثبته وحدها.' if n3 == 1 else
               'لا دليل مستقلاً عن النص هنا، فالقراءة احتمال لا أكثر.')
    return (f'<h4>لماذا نقول هذا؟ الأدلة وقوتها</h4><table class="dtab evt"><tr><th>الدليل</th><th>ما يقوله</th><th>قوته</th></tr>{rows}</table>'
            f'<p class="evv">{verdict}</p>')
