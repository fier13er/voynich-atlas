
# ====================================================================== EDITION 4 overrides
import hashlib
THUMBS = os.path.join(OUTA, 'thumbs')
def cn(*pairs):
    """'3 فقرة و5 تسمية' with zero counts left out (agreement is fixed later by fix_counts)."""
    return ' و'.join(f'{n} {w}' for n, w in pairs if n)
def pick(f, options, salt=''):
    h = int(hashlib.md5((f + salt).encode()).hexdigest(), 16)
    return options[h % len(options)]
HISTW = ('قديماً', 'اشتهر', 'عُرف', 'الطب القديم', 'الطب الإغريقي', 'منذ القدم', 'سُميت لاستعمالها')
def hist_use(use):
    return use if any(w in use for w in HISTW) else ''
T4 = json.load(open(os.path.join(OUT, 'tests3.json'), encoding='utf-8'))

def meaning(p, f):
    I = p['meta'].get('I', 'T')
    out = []
    if f in DP.SPECIAL:
        out.append('<b>ما يميّز هذه الصفحة:</b> ' + E(DP.SPECIAL[f]))
    if f in DP.NICK:
        out.append('<b>عن العنوان:</b> ' + E(DP.NICK[f]))
    pars = pparl.get(f, []); n = len(pars)
    if I == 'H' or (I == 'P' and f in PL.P):
        if f in PL.P:
            ar, lat, fam, use = PL.P[f]; g = DP.GENUS.get(lat)
            out.append(pick(f, [
                f'اقترح الباحثون الأوائل أن الرسم لنبتة <b>{E(ar)}</b>. إن صح ذلك، فالأرجح أن النص يتبع ترتيب كتب الأعشاب في عصره: الاسم، ثم الشكل ومكان النمو، ثم المنافع وطريقة الاستعمال.',
                f'الاسم المقترح لهذه النبتة <b>{E(ar)}</b>. ومداخل كتب الأعشاب في القرن الخامس عشر كانت تبدأ عادة بالاسم ومرادفاته، ثم تصف النبتة، ثم تذكر ما تُستعمل له.',
                f'إن كانت هذه النبتة <b>{E(ar)}</b> كما اقتُرح، فالمتوقع أن يذكر النص اسمها وصفتها ثم منافعها، على طريقة كتب الأعشاب التي ورثت تقليد ديسقوريدس.'], 'a'))
            hu = hist_use(use)
            if hu:
                out.append('ومما تذكره المصادر القديمة عن هذا النبات: ' + E(hu))
            if g and g[3] == 2:
                out.append(pick(f, ['ولأنها نبتة سامة، كانت كتب عصرها تضيف عادة تحذيراً من مقدارها، فقد تحمل الفقرة الأخيرة هذا التحذير.',
                                    'وهي سامة، والمداخل عن النباتات السامة كانت تُختم غالباً بتحذير أو بطريقة لدفع ضررها.',
                                    'ولسميتها، يُتوقع أن يتضمن المدخل تنبيهاً إلى المقدار أو إلى ما يدفع ضررها.'], 'tox'))
        elif f in DP.LOOK:
            out.append('لم يقترح الباحثون الأوائل اسماً لهذه النبتة. ' + E(DP.LOOK[f]) + ' وأياً كانت، فالمتوقع أن يذكر النص اسمها وشكلها ومنافعها.')
        else:
            out.append('المتوقع أن يذكر النص اسم النبتة وشكلها ومنافعها، كما في أي مدخل من كتب الأعشاب.')
        L = [pp['lines'] for pp in pars]; Wc = [len(pp['toks']) for pp in pars]
        if n == 1:
            out.append(pick(f, [f'النص فقرة واحدة من {L[0]} أسطر و{Wc[0]} كلمة، فهو على الأرجح مدخل قصير يجمع الاسم والوصف والمنفعة.',
                                f'كتب الناسخ هنا فقرة واحدة ({L[0]} أسطر)، وهذا حجم مدخل مختصر في كتاب أعشاب.',
                                f'نص الصفحة متصل في فقرة واحدة طولها {Wc[0]} كلمة، بلا فاصل ظاهر بين الوصف والمنفعة.'], 's1'))
        elif n == 2:
            a, b = Wc                                    # compared by words, as in the paragraph table (lines in brackets)
            la, lb = L
            if a > 1.12 * b:
                out.append(pick(f, [f'الفقرة الأولى أطول ({a} كلمة في {la} أسطر، مقابل {b} كلمة في {lb})، فقد تحمل الاسم والوصف المفصّل، وتأتي المنافع مختصرة في الثانية.',
                                    f'يغلب الجزء الأول على الصفحة ({a} كلمة، والثاني {b})، وهذا يناسب مدخلاً يطيل في وصف النبتة ثم يختصر منافعها.',
                                    (f'فقرتان، الأولى منهما ضعف الثانية تقريباً أو أكثر ({a} كلمة مقابل {b})، فالوصف على الأرجح أطول من ذكر الاستعمال.' if a >= 1.8 * b else
                                     f'فقرتان، والأولى أطول قليلاً ({a} كلمة مقابل {b})، فلعل الوصف فيها يزيد قليلاً على ذكر الاستعمال.')], 'p2a'))
            elif b > 1.12 * a:
                out.append(pick(f, [f'الفقرة الثانية أطول ({b} كلمة في {lb} أسطر، مقابل {a} كلمة في {la})، فإن كان الترتيب اسماً ثم منافع، فالمنافع هنا هي الجزء الأطول.',
                                    f'تقصر الفقرة الأولى ({a} كلمة) وتطول الثانية ({b} كلمة)، كأن المدخل يذكر الاسم باختصار ثم يفصّل الاستعمال.',
                                    f'الجزء الثاني من النص هو الأطول ({b} كلمة مقابل {a})، وفي كتب الأعشاب يطول عادة ذكر المنافع والوصفات.'], 'p2b'))
            else:
                out.append(f'فقرتان متقاربتان في الطول ({a} كلمة و{b} كلمة)، ربما وصف ثم منافع بالقدر نفسه تقريباً.')
        elif n >= 3:
            k = max(range(n), key=lambda i: Wc[i])
            out.append(pick(f, [f'النص {n} فقرات أطولها الفقرة {k + 1} ({Wc[k]} كلمة)، فهو مدخل مفصّل قد يذكر أكثر من منفعة أو طريقة تحضير.',
                                f'قسّم الناسخ النص إلى {n} فقرات مجموعها {sum(Wc)} كلمة في {sum(L)} سطراً، وأطولها رقم {k + 1}، وهذا تقسيم يناسب مدخلاً متعدد الأجزاء: وصف، ثم منافع، ثم تحضير.',
                                f'{n} فقرات في صفحة واحدة: هذا أكثر من المعتاد في قسم النباتات، فقد تجمع الصفحة أكثر من استعمال للنبتة، وأطول الفقرات رقم {k + 1} ({Wc[k]} كلمة).'], 'p3'))
        fw = pfw.get(f)
        if fw:
            gal = fw[:1] in ('p', 'f', 't', 'k') or fw[:3] in ('cth', 'ckh', 'cph', 'cfh')
            if allc[fw] == 1:
                out.append(pick(f, [f'أول كلمة {ev(fw)} لا ترد في أي موضع آخر من المخطوطة. لكن الكلمات الفريدة كثيرة في كل الأقسام، حتى في الصفحات التي لا نبات فيها، فلا يكفي تفرّدها لنعدّها اسماً.',
                                    f'تفتتح الصفحة بكلمة {ev(fw)} لا تتكرر في غيرها. وهذه صفة {100 * HAPAX_SHARE:.0f}% من مفردات المخطوطة المختلفة، فلا تدل وحدها على اسم نبتة.',
                                    f'لا نجد الكلمة الافتتاحية {ev(fw)} في أي صفحة أخرى. والتفرّد شائع في النص كله، فهو قرينة ضعيفة، لا دليل على أنها اسم.'], 'fw')
                           + (' وتبدأ بأحد حروف المشنقة التي تكثر في أول الفقرات.' if gal else ''))
            else:
                out.append(pick(f, [f'أول كلمة {ev(fw)} تتكرر {allc[fw]} مرة في المخطوطة، فهي على الأرجح كلمة عامة لا اسم نبتة.',
                                    f'الكلمة الافتتاحية {ev(fw)} شائعة ({allc[fw]} مرة)، فلا تصلح وحدها اسماً لهذه النبتة.',
                                    f'تبدأ الصفحة بكلمة متداولة {ev(fw)} ترد {allc[fw]} مرة، فاسم النبتة إن وُجد قد يكون في موضع آخر.'], 'fw2'))
    elif I == 'Z' and f in DP.ZOD:
        sign, month, mm, bab, body, note = DP.ZOD[f]
        nl = plabels[f]
        out.append(f'هذه صفحة برج <b>{E(sign)}</b>، ويقابل شهر {E(month)}. وعلى هامشها اسم الشهر بحروف لاتينية، يُقرأ تقريباً {ev(mm)}، '
                   'بهجاء غير لاتيني أقرب إلى الفرنسية القديمة، وقد يكون بيد مالك لاحق.')
        out.append(f'حول البرج {nl} شخصية أو نجمة بجانب كل منها كلمة. البرج يغطي 30 درجة أو نحو 30 يوماً، فالأرجح أن كل شخصية يوم أو درجة، '
                   'وأن الكلمة بجانبها اسم ذلك اليوم أو النجم.'
                   + (' وهذه نصف شخصيات البرج فقط، ونصفها الآخر في صفحته الثانية، فيقترب المجموع من 30.' if nl < 20 and sign in ('الحمل', 'الثور') else ''))
        lw = plabw.get(f, [])
        if lw:
            share = 100 * sum(1 for w in lw if w[:2] in ('ot', 'ok')) / len(lw)
            zo = T4['zodiac_otok']
            out.append(f'{share:.0f}% من كلمات التسميات هنا تبدأ بـ {ev("ot")} أو {ev("ok")}، مقابل {100 * zo["zodiac_text_share"]:.0f}% في نص صفحات الأبراج '
                       f'و{100 * zo["text_share"]:.0f}% في المخطوطة كلها، فهي سمة لقسم الأبراج تزيد في التسميات.')
        out.append(f'في تقاويم العصور الوسطى الطبية كان كل برج «يحكم» عضواً من الجسم، وبرج {E(sign)} يحكم <b>{E(body)}</b>، فكانوا يتجنبون علاجه أو فصده في أيام البرج. '
                   f'وأصل البرج بابلي، وسمّاه البابليون {E(bab)}. {E(note)}')
    else:
        if f == 'f116v':
            pass
        elif not (f in DP.SPECIAL and I in ('S', 'T')):
            out.append(reading(p, f))
        if I == 'S' and n:
            starts = Counter(pp['toks'][0] for pp in pars if pp['toks'])
            w, k = starts.most_common(1)[0]
            if k > 1:
                out.append(f'تبدأ {k} من فقرات هذه الصفحة بالكلمة نفسها {ev(w)}، كما تبدأ الوصفات عادة بكلمة ثابتة مثل «خذ».')
    return out

def reading(p, f):
    I = p['meta'].get('I', 'T'); n_par, n_lab, ln = ppars[f], plabels[f], plines[f]
    if I == 'B':
        return pick(f, [f'اقترح باحثون أن هذا القسم يتناول العلاج بالماء والحمامات أو جسم الإنسان وسوائله. وفي أوروبا تلك الحقبة كتب مصورة عن الحمّامات، أشهرها «حمّامات بوتزولي»، ترسم المستحمين في أحواض مع نص يشرح فائدة كل حمّام. في هذه الصفحة {cn((n_par or 1, 'فقرة'), (n_lab, 'تسمية'))}' + (' بجانب الرسوم.' if n_lab else ' من النص.'),
                        f'الأحواض والأنابيب في هذه الصفحة تشبه رسوم كتب الحمّامات العلاجية في القرنين الرابع عشر والخامس عشر. والنص هنا {ln} سطراً في {n_par or 1} فقرة' + (f'، ومعه {n_lab} تسمية، والأرجح أن التسميات أسماء الأحواض أو الأشخاص أو أجزاء الرسم.' if n_lab else '، بلا تسميات بجانب الرسوم، فالشرح كله في النص الجاري.'),
                        f'صفحة من القسم البيولوجي: {cn((ln, 'سطراً'), (n_lab, 'تسمية'))}. إن كان القسم عن الحمّامات، فالمتوقع أن يذكر النص اسم كل حمّام وصفة مائه وما يعالجه، كما في «حمّامات بوتزولي».'], 'rb')
    if I == 'P':
        return pick(f, [(f'كتب الصيدلة القديمة ترسم الجرار وأجزاء النبات المستعملة في الأدوية. في هذه الصفحة {n_lab} تسمية بجانب الرسوم، والأرجح أنها أسماء المواد، والفقرات القصيرة قد تكون طريقة التحضير.' if n_lab else 'كتب الصيدلة القديمة ترسم الجرار وأجزاء النبات المستعملة في الأدوية، ونص هذه الصفحة بلا تسميات، فالأرجح أنه طريقة التحضير أو شرح المواد المرسومة.'),
                        f'جرار وجذور وأوراق مع {cn((n_lab, "تسمية")) or "رسوم بلا تسميات"}: هذا ترتيب يشبه قوائم المواد في كتب الأدوية المركبة. والنص المكتوب هنا {ln} سطراً.',
                        f'صفحة مواد: {cn((n_lab, "تسمية بجانب أجزاء نباتات وجرار"), (n_par, "فقرة من النص"))}، كأنها قائمة مكونات ثم طريقة تحضيرها.'], 'rp')
    if I == 'S':
        return pick(f, [f'فقرات قصيرة متتالية{f" ({n_par} فقرة)" if n_par else ""}، وبجانب كل فقرة نجمة. هذا الشكل يشبه قوائم الوصفات أو التعليمات في كتب عصرها، وقد تكون كل نجمة علامة بداية لوصفة.',
                        f'{n_par} فقرة قصيرة متتابعة في {ln} سطراً، تبدأ كل منها عند نجمة، وهو ترتيب يذكّر بقوائم الوصفات المرقمة.',
                        f'هذه الصفحة سلسلة من {n_par} بنداً قصيراً، ولكل بند نجمة. قد تكون وصفات، أو تعليمات يومية، أو بنوداً في قائمة.'], 'rs')
    if I in ('A', 'C'):
        return pick(f, [f'المخططات الدائرية في كتب العصور الوسطى كانت تشرح الكون: الشمس والقمر والكواكب والنجوم والفصول. والنص المكتوب حول الرسم هنا ({cn((n_lab, 'تسمية'), (ln, 'سطراً')) or 'قليل جدًا'}) قد يكون أسماء النجوم أو شرحاً للرسم.',
                        f'رسم دائري بنص في حلقات: {cn((ln, 'سطراً'), (n_lab, 'تسمية')) or 'نص قليل'}. الرسوم المماثلة في عصرها تشرح دورات السماء والفصول والعناصر.',
                        f'في هذا المخطط {cn((ln, 'سطراً من النص'), (n_lab, 'تسمية')) or 'نص قليل'}، ومثله في الموسوعات الوسيطة يشرح نظام الكون أو حساب الزمن.'], 'ra')
    return 'صفحة نص بلا رسوم، ولا يوجد رسم نستدل به على موضوعها.'

def function_line(p, f):
    I = SECI.get(f, 'T'); np_ = ppars[f]; nl = plabels[f]; ln = plines[f]
    if f == 'f1r':
        return 'صفحة افتتاحية بلا رسوم: أربع فقرات، يُرجَّح أنها مقدمة تعرّف بالكتاب وموضوعه.'
    if f == 'f116v':
        return 'الصفحة الأخيرة شبه فارغة: أسطر قليلة بخط مختلط، قد تكون ملاحظة مالك أو تعويذة.'
    if f == 'f57v':
        return 'دائرة حروف أو دورات: سلسلة من 17 رمزاً تتكرر أربع مرات، وقد تكون جدولاً أو مفتاحاً.'
    if f == 'f68r1':
        return 'صفحة فلكية: الشمس والقمر و29 نجمة بأسمائها، قد تكون أيام الشهر القمري أو منازل القمر.'
    if f == 'f68r3':
        return 'صفحة فلكية: عنقود من سبع نجوم باسم واحد، يرجّح كثيرون أنه الثريا.'
    if I == 'H' or (I == 'P' and f in PL.P):
        if f in PL.P:
            ar = PL.P[f][0]
            return pick(f, [f'مدخل نباتي يُرجَّح أنه عن نبتة تشبه {E(ar)}، في {cn((np_, 'فقرة'), (ln, 'سطراً'))}.',
                            f'صفحة نبات اقتُرح أنه {E(ar)}: رسم كامل من الجذر إلى الزهرة، ونص في {np_} فقرة.',
                            f'وصف نبتة اقترح الباحثون الأوائل أنها {E(ar)}، ويتبع على الأرجح ترتيب كتب الأعشاب: اسم، ثم صفة، ثم منفعة.'], 'fl')
        return pick(f, [f'مدخل نباتي لنبتة لم تُعرَّف بعد، في {cn((np_, 'فقرة'), (ln, 'سطراً'))}.', f'صفحة نبات مجهول الاسم: رسم كامل، ونص في {np_} فقرة.'], 'fl2')
    if I == 'Z' and f in DP.ZOD:
        sign, month = DP.ZOD[f][0], DP.ZOD[f][1]
        return f'صفحة تقويم: برج {E(sign)} وشهر {E(month)}، وحوله {nl} شخصية بأسمائها، تُقرأ على الأرجح يوماً يوماً.'
    return {'B': f'صفحة من قسم الحمّامات والجسم: {cn((nl, "تسمية بجانب الأحواض والأشخاص"), (np_, "فقرة من النص"))}.',
            'P': (f'صفحة صيدلة: {nl} تسمية بجانب الجرار وأجزاء النبات، تُقرأ على الأرجح قائمةَ مواد.' if nl else
                  f'صفحة صيدلة: جرار وأجزاء نبات، ونص في {cn((np_, "فقرة"), (ln, "سطراً")) or "أسطر قليلة"} بلا تسميات.'),
            'S': f'صفحة وصفات: {np_} فقرة قصيرة متتالية، تبدأ كل منها عند نجمة.',
            'A': f'مخطط فلكي: {cn((nl, "تسمية حول الدائرة"), (ln, "سطراً من النص")) or "رسم بلا نص يُذكر"}.',
            'C': f'مخطط كوني: {cn((nl, "تسمية"), (ln, "سطراً من النص")) or "رسم بلا نص يُذكر"}.',
            'T': f'صفحة نص بلا رسوم: {np_} فقرة.'}.get(I, '')

def plant_card3(f):
    if f in PL.P:
        ar, lat, fam, use = PL.P[f]
        g = DP.GENUS.get(lat)
        rows = [('الفصيلة', fam_note(fam))]
        tox = ''
        if g:
            look, like, ext, t = g
            rows += [('شكلها الحقيقي', E(look)), ('تشبهها', E(like)), ('يُستخلص منها', E(ext))]
            cls, tx_ = TOX[t]
            tox = f'<span class="tox {cls}">{tx_}</span>'
        hu = hist_use(use)
        if hu:
            rows.append(('ما قيل عنها قديماً', E(hu)))
        body = ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows)
        return (f'<div class="spec"><div class="sp-h">بطاقة النبتة {tox}</div><div class="sp-n">{E(ar)}</div><div class="sp-l">{E(lat)}</div>{body}</div>')
    if f in DP.LOOK:
        return (f'<div class="spec"><div class="sp-h">بطاقة النبتة</div><div class="sp-n">نبتة لم تُعرَّف</div>'
                f'<div class="sr"><b>يشبه في شكله</b><span>{E(DP.LOOK[f])}</span></div>'
                '</div>')
    return ''

def section_card(f, I):
    if f == 'f116v':
        rows = [('الموضع', 'الصفحة الأخيرة من المخطوطة'), ('المحتوى', 'أربعة أسطر في الأعلى بخط يمزج الحروف اللاتينية برموز المخطوطة'),
                ('في نسخة EVA', 'نسخة تاكاهاشي التي اعتمدناها لا تسجّل هذه الصفحة، ويسجّل ناسخون آخرون كلمتين فقط بحروف المخطوطة (oror sheey)، ويُنقل الباقي بالحروف اللاتينية'),
                ('لماذا الصفر؟', 'لذلك تظهر أعداد الفقرات والكلمات صفرًا في إحصاءاتنا، مع أن في الصورة أربعة أسطر')]
        return '<div class="spec sc"><div class="sp-h">بطاقة الصفحة</div>' + ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows) + '</div>'
    rows = [('القسم', SECT.get(I, '')), ('الفقرات', str(ppars[f])), ('التسميات', str(plabels[f])), ('الكلمات', str(len(ptext.get(f, []))))]
    labs = list(dict.fromkeys(plabw.get(f, [])))[:10]
    extra = f'<div class="sr"><b>من التسميات</b><span>{" ".join(ev(w) for w in labs)}</span></div>' if labs else ''
    return ('<div class="spec sc"><div class="sp-h">بطاقة الصفحة</div>'
            + ''.join(f'<div class="sr"><b>{k}</b><span>{v}</span></div>' for k, v in rows) + extra + '</div>')

_facts_old = facts_of
def facts_of(p):
    if p['folio'] != 'f116v':
        return _facts_old(p)
    m = p['meta']
    out = [('الكراسة', m.get('Q', '?')), ('اللغة', 'غير محددة'), ('أسطر في الصورة', '4'), ('في نسخة EVA', 'كلمتان فقط'), ('السبب', 'خط مختلط لاتيني')]
    return ''.join(f'<span class="fc"><i>{E(k)}</i>{E(v)}</span>' for k, v in out)

ZOOMD = os.path.join(OUTA, 'zoom')
STRIPS = os.environ.get('STRIPS', '1') != '0'
_fp = os.path.join(OUT, 'free_mm.json')
FREE = json.load(open(_fp)) if os.path.exists(_fp) else {}
def detail_strip(f, pg, h, fold=False):
    """Three enlarged details of the scan, chosen where the drawing is busiest (highest contrast), h = height in mm."""
    if h < 30:
        return ''
    h = min(h, 92)
    from PIL import Image as _I, ImageStat as _S
    os.makedirs(ZOOMD, exist_ok=True)
    im = _I.open(os.path.join(PAGES, f'p{pg:03d}.jpg')).convert('RGB'); W, H = im.size
    g = im.convert('L').resize((120, int(120 * H / W)))
    gw, gh = g.size
    cw = 0.36; ch = cw * W * (h - 9) / (59.0 * H)          # crop aspect = displayed cell aspect (about 59 mm wide)
    if ch > 0.6:
        cw, ch = cw * 0.6 / ch, 0.6
    cand = []
    for i in range(7):
        for j in range(7):
            x0, y0 = i * (1 - cw) / 6, j * (1 - ch) / 6
            box = (int(x0 * gw), int(y0 * gh), int((x0 + cw) * gw), int((y0 + ch) * gh))
            cand.append((_S.Stat(g.crop(box)).stddev[0], (x0, y0, x0 + cw, y0 + ch)))
    cand.sort(key=lambda c: -c[0]); chosen = []
    for s_, b in cand:
        if all(min(b[2], c[2]) - max(b[0], c[0]) < 0.25 * cw or min(b[3], c[3]) - max(b[1], c[1]) < 0.25 * ch for c in chosen):
            chosen.append(b)
        if len(chosen) == 3:
            break
    figs = ''
    for k, (a, b, c, d) in enumerate(sorted(chosen)):
        out = os.path.join(ZOOMD, f'{f}_d{k}.jpg')
        if not os.path.exists(out):
            im.crop((int(a * W), int(b * H), int(c * W), int(d * H))).save(out, quality=88)
        figs += f'<figure><img src="{out}" style="height:{h - 9}mm"></figure>'
    note_ = 'من صورة الصفحة المطوية التي يقع فيها هذا اللوح' if fold else 'اخترناها حيث الرسم أكثف'
    return f'<div class="dstrip"><h4>تفاصيل مكبّرة من الصورة <span>({note_})</span></h4><div class="dsg">{figs}</div></div>'
def zoom_grid(f, pg, small=False):
    """Enlarged details of the scan, for pages whose text gives no statistics to show."""
    from PIL import Image as _I
    os.makedirs(ZOOMD, exist_ok=True)
    im = _I.open(os.path.join(PAGES, f'p{pg:03d}.jpg')); W, H = im.size
    boxes = [(0, 0, .5, .32), (.5, 0, 1, .32)] if f == 'f116v' else [(0, 0, .52, .52), (.48, 0, 1, .52), (0, .48, .52, 1), (.48, .48, 1, 1)]
    figs = ''
    for i, (a, b, c, d) in enumerate(boxes):
        out = os.path.join(ZOOMD, f'{f}_{i}.jpg')
        if not os.path.exists(out):
            im.crop((int(a * W), int(b * H), int(c * W), int(d * H))).save(out, quality=88)
        figs += f'<figure><img src="{out}"></figure>'
    return f'<div class="zoomg{" two" if len(boxes) == 2 else ""}{" sm" if small else ""}"><h4>تفاصيل الصورة مكبّرة</h4><div class="zg">{figs}</div></div>'

def rel_strip(f, k=4, small=False):
    rel = related(f, k)
    items = ''
    for g in rel:
        pg = F2P.get(g, (None,))[0]
        if not pg:
            continue
        t = title_of(next(q for q in meta if q['folio'] == g))[0] or SECT.get(SECI.get(g, 'T'), '')
        items += f'<figure><img src="{os.path.join(THUMBS, f"p{pg:03d}.jpg")}"><figcaption>{ev(g)} {E(t)}</figcaption></figure>'
    return f'<div class="rel{" sm" if small else ""}"><h4>أقرب الصفحات إليها في المفردات</h4><div class="relg">{items}</div></div>' if items else ''

# ---------------------------------------------------------------- filler: where do this page's words occur elsewhere?
SEC_ORDER = ['H', 'Z', 'A', 'C', 'B', 'P', 'S']
SECW = defaultdict(Counter); SECN = Counter()
for _g, _toks in ptext.items():
    _s = SECI.get(_g, 'T'); SECN[_s] += len(_toks)
    for _t in _toks:
        SECW[_t][_s] += 1
def where_words(f, I, compact=False):
    """Distinctive words of the page and their rate (per 1000 words) in each section of the manuscript.
    compact: three words, no legend (used when the full block does not fit)."""
    toks = ptext.get(f, [])
    if len(toks) < 15:
        return ''
    c = Counter(toks)
    cand = [w for w, _ in sorted(((w, k * math.log(NP / df[w])) for w, k in c.items() if k >= 2 and allc[w] >= 8), key=lambda x: -x[1])][:5]
    if len(cand) < 4:
        cand += [w for w, _ in c.most_common(10) if allc[w] >= 8 and w not in cand][:5 - len(cand)]
    if len(cand) < 3:
        return ''
    if compact:
        cand = cand[:3]
    rows, other = '', 0
    for w in cand:
        rate = {s: 1000 * SECW[w][s] / SECN[s] for s in SEC_ORDER if SECN[s]}
        tot = sum(rate.values()) or 1
        segs = ''.join(f'<i style="width:{100 * v / tot:.1f}%;background:{SC[s]}"></i>' for s, v in rate.items() if v / tot >= 0.01)
        top_s = max(rate, key=rate.get)
        other += top_s != I
        rows += (f'<div class="ww"><span class="eva">{E(w)}</span><b>{allc[w]}</b><div class="wbar">{segs}</div>'
                 f'<span class="wt">{SECT[top_s]} ({100 * rate[top_s] / tot:.0f}%)</span></div>')
    n = len(cand); home = SECT.get(I, '') if I != 'T' else 'صفحات النص'
    qh = home if home.startswith('القسم') else 'قسم ' + home
    if I == 'T':
        sent = 'صفحة النص هذه بلا رسوم، والشريط يبيّن أي الأقسام المصوّرة أقرب إليها في كلماتها.'
    elif other == 0:
        sent = f'كل هذه الكلمات أكثر ما تكون في {qh} نفسه، فهي مفردات خاصة بموضوعه.'
    elif other == n:
        sent = f'كل هذه الكلمات أكثر ما تكون خارج {qh}، فالصفحة تشارك أقساماً أخرى في مفرداتها، كأنها جسر بين موضوعين.'
    else:
        sent = f'{n - other} من هذه الكلمات أكثر ما تكون في {qh} نفسه، و{other} أكثر ما تكون في أقسام أخرى.'
    leg = ''.join(f'<span class="wl"><i style="background:{SC[s]}"></i>{SECT[s]}</span>' for s in SEC_ORDER)
    if compact:
        return (f'<div class="wwbox sm"><h4>أين تظهر كلمات هذه الصفحة في بقية المخطوطة؟</h4>{rows}'
                f'<p class="wcap">{sent} الشريط: نصيب كل قسم من ورود الكلمة بعد مراعاة حجمه، بألوان الأقسام في رأس الصفحة.</p></div>')
    return (f'<div class="wwbox"><h4>أين تظهر كلمات هذه الصفحة في بقية المخطوطة؟</h4>{rows}'
            f'<p class="wcap">{sent} الشريط لكل كلمة: نصيب كل قسم من ورودها بعد مراعاة حجمه (لكل ألف كلمة)، والرقم بجانبها عدد مراتها في المخطوطة كلها.</p>'
            f'<div class="wleg">{leg}</div></div>')

# ---------------------------------------------------------------- "what is special about this page"
_MULTI = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']
def glyphs(w):
    out, i = [], 0
    while i < len(w):
        for m_ in _MULTI:
            if w.startswith(m_, i):
                out.append(m_); i += len(m_); break
        else:
            out.append(w[i]); i += 1
    return out
HAPAX_SHARE = sum(1 for w, c in allc.items() if c == 1) / len(allc)
PLINE = defaultdict(list)          # f -> [(line number on page, paragraph number or None, tokens)]
_pe = defaultdict(lambda: True); _pn = Counter(); _ln = Counter()
for _raw in open(os.path.join(DATA, 'Interlinear_ivtff_1.5.txt'), encoding='latin-1'):
    _m = LOC.match(_raw.rstrip('\n'))
    if not _m or _m.group(4) == 'L':
        continue
    _f, _pos, _typ, _tx = _m.group(1), _m.group(3), _m.group(4), _m.group(6)
    _tk = [x for x in VA['clean_voynich'](_tx) if VA['valid'](x)]
    if _typ == 'P':
        if _pos == '@' or _pe[_f]:
            _pn[_f] += 1
        _pe[_f] = '<$>' in _tx
    if _tk:
        _ln[_f] += 1
        PLINE[_f].append((_ln[_f], _pn[_f] if _typ == 'P' else None, _tk))
SEC_TOK = defaultdict(Counter)
for _g, _toks in ptext.items():
    SEC_TOK[SECI.get(_g, 'T')].update(_toks)
WORD_SECS = defaultdict(set)
for _s, _c in SEC_TOK.items():
    for _w in _c:
        WORD_SECS[_w].add(_s)
GLY_ALL = Counter(g for toks in ptext.values() for w in toks for g in glyphs(w))
GLY_N = sum(GLY_ALL.values())
def _hapax_share(f):
    tk = ptext.get(f, [])
    return sum(1 for w in tk if allc[w] == 1) / len(tk) if tk else 0
SEC_HAPAX = {}
for _s in set(SECI.values()):
    _v = [_hapax_share(g) for g in ptext if SECI.get(g) == _s and len(ptext[g]) >= 20]
    SEC_HAPAX[_s] = sum(_v) / len(_v) if _v else 0
NTOK_ALL = sum(allc.values())
def spaced(w):
    return ' · '.join(glyphs(w))
def distinct_box(f, I, lv=0):
    """Hapax words of the page (in the script and letter by letter, with line and paragraph), words found only in this
    section, rare glyphs, words repeated here far more than usual, and the share of unique words against the section."""
    tk = ptext.get(f, [])
    if len(tk) < 8:
        return ''
    where = {}
    for ln, pn, toks in PLINE.get(f, []):
        for w in toks:
            where.setdefault(w, (ln, pn))
    hap = [w for w in dict.fromkeys(tk) if allc[w] == 1]
    nmax = 6 if lv < 2 else 4 if lv < 4 else 3
    rows = ''
    for w in hap[:nmax]:
        ln, pn = where.get(w, (None, None))
        loc = f'السطر {ln}' + (f'، الفقرة {pn}' if pn else '، نص دائري أو حلقة') if ln else ''
        rows += f'<tr><td class="vgc">{E(w)}</td><td class="evs">{E(spaced(w))}</td><td>{loc}</td></tr>'
    more = f'<p class="dsm">و{len(hap) - nmax} كلمة فريدة أخرى في الصفحة.</p>' if len(hap) > nmax else ''
    hap_html = (f'<table class="dtab"><tr><th>بخط المخطوطة</th><th>حرفاً حرفاً (EVA)</th><th>موضعها</th></tr>{rows}</table>{more}'
                if rows else '<p class="dsm">لا توجد في هذه الصفحة كلمة فريدة: كل كلماتها ترد في صفحات أخرى.</p>')
    sec_only = [w for w, _ in Counter(tk).most_common() if WORD_SECS[w] == {I} and allc[w] >= 2][:5]
    sec_html = ('، '.join(f'{ev(w)} ({allc[w]} مرة)' for w in sec_only) + '.') if sec_only else 'لا شيء: كل كلماتها المتكررة ترد في أقسام أخرى أيضاً.'
    pg = Counter(g for w in tk for g in glyphs(w))
    rare = [g for g, c in pg.items() if GLY_ALL[g] / GLY_N < 0.004]
    rare_html = ('، '.join(f'{ev(g)} ({c} مرة هنا من {GLY_ALL[g]} في المخطوطة كلها)' for g, c in sorted(((g, pg[g]) for g in rare), key=lambda x: -x[1])[:4]) + '.') if rare else 'لا رموز نادرة في هذه الصفحة.'
    pc = Counter(tk); n = len(tk)
    over = sorted(((w, c, c / (n * allc[w] / NTOK_ALL)) for w, c in pc.items() if c >= 3 and c / (n * allc[w] / NTOK_ALL) >= 4), key=lambda x: -x[2])[:3]
    def _exp(c, r):
        e = c / r
        return 'والمتوقع في صفحة بحجمها أقل من مرة واحدة' if e < 1 else f'والمتوقع في صفحة بحجمها نحو {round(e)} مرات'
    over_html = ('؛ '.join(f'{ev(w)} {c} مرات، {_exp(c, r)}' for w, c, r in over) + '.') if over else 'لا كلمة تتكرر هنا أكثر من المعتاد بفارق كبير.'
    hs = _hapax_share(f); avg = SEC_HAPAX.get(I, 0)
    cmp_ = ('أعلى من' if hs > avg * 1.15 else 'أقل من' if hs < avg * 0.85 else 'قريبة من')
    ratio_html = (f'<div class="dbar"><div class="dlab">الكلمات الفريدة في الصفحة</div><div class="dtrack"><i style="width:{min(100, 100 * hs / 0.5):.0f}%"></i></div><b>{100 * hs:.0f}%</b></div>'
                  f'<div class="dbar avg"><div class="dlab">متوسط صفحات قسمها</div><div class="dtrack"><i style="width:{min(100, 100 * avg / 0.5):.0f}%"></i></div><b>{100 * avg:.0f}%</b></div>'
                  f'<p class="dsm">نسبة الكلمات الفريدة هنا {cmp_} المعتاد في {SECT.get(I, "") if SECT.get(I, "").startswith("القسم") else "قسم " + SECT.get(I, "")}.</p>')
    return (f'<div class="dbox"><h4>ما يميّز هذه الصفحة</h4>'
            f'<div class="dgrid"><div class="dcol"><h5>كلمات لا تظهر في المخطوطة إلا هنا</h5>{hap_html}</div>'
            f'<div class="dcol"><h5>نسبة الكلمات الفريدة</h5>{ratio_html}'
            f'<h5>كلمات لا تظهر إلا في هذا القسم</h5><p>{sec_html}</p>'
            f'<h5>رموز نادرة في الصفحة</h5><p>{rare_html}</p>'
            f'<h5>كلمات تتكرر هنا أكثر من المعتاد</h5><p>{over_html}</p></div></div></div>')

# ---------------------------------------------------------------- deeper reading of every page
FOL_ORDER = [p['folio'] for p in meta]
META_OF = {p['folio']: p['meta'] for p in meta}
SEC_WORDS_AVG = {}
for _s in set(SECI.values()):
    _v = [len(ptext[g]) for g in ptext if SECI.get(g) == _s and ptext[g]]
    SEC_WORDS_AVG[_s] = sum(_v) / len(_v) if _v else 0
LOOK_GUIDE = {
    'H': ['ابدأ من الجذر في أسفل الرسم: كتب الأعشاب كانت تهتم بالجزء المستعمل في الدواء، والجذر كثيراً ما يكون هو المقصود.',
          'انظر إلى الأوراق وطريقة اتصالها بالساق، فهي أول ما يعتمد عليه علماء النبات في التعريف، ثم إلى الزهرة ولونها.',
          'لاحظ كيف يلتف النص حول الرسم: الناسخ رسم النبتة أولاً ثم كتب في الفراغ الباقي، وهذا ترتيب كتب الأعشاب في عصره.'],
    'Z': ['ابدأ من المركز حيث رمز البرج، ثم انتقل إلى الحلقات: كل حلقة صف من الشخصيات، وبجانب كل شخصية كلمة.',
          'عُدّ الشخصيات في كل حلقة وانظر هل تحمل نجوماً، فعددها قريب من عدد أيام الشهر في كثير من صفحات الأبراج.'],
    'A': ['اقرأ الدائرة من مركزها إلى حافتها: المركز في مخططات العصر هو الأرض أو الشمس، والحلقات من حوله أفلاك أو أشهر.',
          'تتبّع النص المكتوب على الحلقات: يُقرأ بتدوير الصفحة، وهو أسلوب مألوف في مخططات الفلك الوسيطة.'],
    'C': ['ابحث عن الدوائر المتراكزة والقطاعات والوجوه: هذه هي مفردات المخطوطات الكونية في القرن الخامس عشر.',
          'لاحظ الخطوط الواصلة بين الدوائر، فهي في مثل هذه المخططات طرق أو أنهار أو مجاري للسوائل.'],
    'B': ['تتبّع الأنابيب من حوض إلى حوض: اتجاه الجريان يوحي بأن الصفحة تشرح انتقال شيء من موضع إلى آخر.',
          'لاحظ أوضاع النساء وما يحملنه، وقارن بين الأحواض: لون الماء وشكل الحوض يختلفان من صفحة إلى أخرى.'],
    'P': ['اقرأ الصفحة عموداً عموداً: جرّة في الأعلى، ثم أجزاء نبات تحتها، وبجانب كل جزء تسمية قصيرة.',
          'قارن أجزاء النبات هنا برسوم قسم النباتات: بعضها يشبه جذوراً وأوراقاً رُسمت كاملة في صفحات سابقة.'],
    'S': ['انظر إلى النجوم في الهامش: كل نجمة تقابل فقرة، فالصفحة قائمة من المداخل القصيرة لا نص متصل.',
          'قارن طول الفقرات: تقاربها في الطول يناسب الوصفات أو الأقوال القصيرة المرقّمة.'],
    'T': ['هذه صفحة نص بلا رسم، فالقراءة هنا للنص وحده: أوله وآخره وطريقة تقسيمه إلى فقرات.']}
SIDE_FACT = {
    'H': 'كتب الأعشاب في القرن الخامس عشر كانت كتب صيدلة قبل أن تكون كتب نبات: الغاية أن يعرف القارئ النبتة ليجمعها ويستعملها.',
    'Z': 'في التقاويم الطبية كان لكل شهر برج، ولكل برج عضو من الجسم يُتجنّب علاجه حين يمر القمر به.',
    'A': 'مخططات الفلك في عصر المخطوطة كانت أدوات تعليم: تشرح دورة الشمس والقمر وتوزيع الأشهر والفصول.',
    'C': 'المخططات الكونية الوسيطة تجمع الفلك والجغرافيا والطب في صورة واحدة: العالم الكبير وصورته في جسم الإنسان.',
    'B': 'كتب الحمّامات العلاجية، مثل قصيدة بطرس الإيبولي عن حمّامات بوتزولي، رسمت المرضى في الأحواض وبجانب كل حوض منافعه.',
    'P': 'كتب الصيدلة الوسيطة رتّبت المواد في جرار مسمّاة، وذكرت مع كل مادة الجزء المستعمل وطريقة تحضيره.',
    'S': 'كتب الوصفات تبدأ كل وصفة بعلامة في الهامش، ثم تذكر الدواء ومكوناته وطريقة استعماله في سطور قليلة.',
    'T': 'صفحات النص الخالص في المخطوطات العلمية كانت مقدمات أو فهارس أو خلاصات.'}
def side_notes(p, f, I, seen, what, lev=0):
    """Text beside the image: what we see, what the page is, a fact from the period, and key numbers in plain words."""
    tk = ptext.get(f, [])
    nums = []
    if tk:
        nums.append(f'<li><b>{len(tk)}</b> كلمة في النص</li>')
    if plines[f]:
        nums.append(f'<li><b>{plines[f]}</b> سطراً</li>')
    if plabels[f]:
        nums.append(f'<li><b>{plabels[f]}</b> تسمية بجانب الرسوم</li>')
    hp = sum(1 for w in tk if allc[w] == 1)
    if tk:
        nums.append(f'<li><b>{hp}</b> كلمة لا ترد إلا هنا</li>')
    out = (f'<div class="sn"><h4>ما نراه في الصورة</h4><p>{E(seen)}</p></div>'
           f'<div class="sn"><h4>ماذا في الصفحة</h4><p>{E(what)}</p></div>')
    if lev < 1:
        out += f'<div class="sn fact"><h4>من كتب عصرها</h4><p>{E(side_fact(f, I))}</p></div>'
    if nums:
        out += f'<div class="sn nums"><h4>الصفحة بالأرقام</h4><ul>{"".join(nums)}</ul></div>'
    if lev < 2:
        out += evidence_html(p, f, I, compact=True)
    return out
def deep_pars(p, f, I):
    out = []
    g = LOOK_GUIDE.get(I)
    if g:
        out.append('<b>كيف تقرأ هذه الصفحة؟</b> ' + pick(f, g, 'look'))
    m = META_OF.get(f, {})
    i = FOL_ORDER.index(f) if f in FOL_ORDER else -1
    prev_, next_ = (FOL_ORDER[i - 1] if i > 0 else None), (FOL_ORDER[i + 1] if 0 <= i < len(FOL_ORDER) - 1 else None)
    q, L_, h = m.get('Q', '?'), m.get('L'), m.get('H')
    lang = {'A': 'اللغة A، وهي أسلوب الكتابة الغالب على قسم النباتات الأول', 'B': 'اللغة B، وهي أسلوب الكتابة الغالب على القسم البيولوجي والوصفات'}.get(L_, '')
    pos = f'تقع الصفحة في الكراسة {q}' + (f'، بين {ev(prev_)} و{ev(next_)}' if prev_ and next_ else '') + '.'
    if lang:
        pos += f' ونصها بأسلوب {lang}.'
    if h and h.isdigit():
        pos += f' وكتبها الناسخ رقم {h} بحسب تصنيف ديفيس.'
    out.append('<b>موقعها من المخطوطة:</b> ' + pos)
    tk = ptext.get(f, [])
    if tk and SEC_WORDS_AVG.get(I):
        av = SEC_WORDS_AVG[I]; r = len(tk) / av
        size = ('أطول من' if r > 1.2 else 'أقصر من' if r < 0.8 else 'قريب من')
        wl = sum(len(glyphs(w)) for w in tk) / len(tk)
        out.append(f'<b>ماذا تقول الأرقام؟</b> في الصفحة {len(tk)} كلمة، وهذا {size} متوسط صفحات قسمها ({av:.0f} كلمة). '
                   f'ومتوسط طول الكلمة {wl:.1f} من الرموز، وكل رقم من هذه يساعد على مقارنة الصفحة بجاراتها، لا على قراءتها.')
    return out

DEFAULT_T = {'S': 'صفحة وصفات', 'B': 'صفحة من القسم البيولوجي', 'P': 'صفحة صيدلة', 'A': 'مخطط فلكي', 'C': 'مخطط كوني', 'H': 'نبتة', 'T': 'صفحة نص'}
VCOUNT = Counter(PV.V.get(F2P.get(q['folio'], (None,))[0], '') for q in meta if not DP.PANEL.get(q['folio']))
exec(open(os.path.join(HERE, 'deep_page.py'), encoding='utf-8').read())
def folio_page(p):
    f = p['folio']; I = p['meta'].get('I', 'T')
    lev = LEV.get(f, 0)
    title_ar, note = title_of(p)
    if f == 'f116v':
        title_ar = 'الصفحة الأخيرة'
    if not title_ar:
        title_ar = ('برج ' + DP.ZOD[f][0]) if f in DP.ZOD else DEFAULT_T.get(I, '')
    pg, first_unit = F2P.get(f, (None, False))
    seen = DP.PANEL.get(f) or (PV.V.get(pg, '') if pg else '')
    if not DP.PANEL.get(f) and VCOUNT.get(seen, 0) > 1:
        bits = []
        if ppars[f]: bits.append(f'{ppars[f]} فقرة')
        if plines[f]: bits.append(f'{plines[f]} سطراً')
        if plabels[f]: bits.append(f'{plabels[f]} تسمية')
        if bits: seen += ' في هذه الصفحة ' + ' و'.join(bits) + '.'
        if pfw.get(f): seen += f' وأول كلمة فيها {pfw[f]}.'
    if pg and not first_unit:
        seen = 'هذا اللوح جزء من صفحة مطوية، وصورتها في صفحة سابقة. ' + seen
    if pg in PV.APPROX and f not in DP.PANEL:
        seen += ' (مطابقة الصورة بهذه الصفحة تقريبية)'
    what = what_specific(p, f, I, note)
    if f == 'f116v':
        what = 'آخر صفحة في المخطوطة، شبه فارغة إلا من أسطر قليلة في أعلاها.'
    fl = function_line(p, f)
    pull = (f'<div class="pull" style="border-color:{SC[I]}"><div class="pq">الوظيفة المرجّحة للصفحة</div><div class="pt">{fl}</div></div>' if fl else '')
    col = SC[I]
    mpars = meaning(p, f) + links_pars(f, I) + (deep_pars(p, f, I) if lev < 6 else deep_pars(p, f, I)[:1])
    if lev >= 8:
        mpars = mpars[:3]
    dbox = distinct_box(f, I, lev)
    mean_html = ''.join(f'<p>{x}</p>' for x in mpars)
    card = plant_card3(f) if (I == 'H' or f in PL.P) else (zodiac_card(f) if f in DP.ZOD else section_card(f, I))
    letters = svg_letters(f, col)
    infog = ''
    if letters:
        wl = svg_wl(f, col) if lev < 7 else ''
        fp_ = svg_finger(f, col)
        infog = (f'<div class="row3"><div class="ig"><h4>الحروف: الصفحة مقابل المخطوطة</h4>{letters}</div>'
                 + (f'<div class="ig"><h4>طول الكلمات (بالحروف)</h4>{wl}</div>' if wl else '')
                 + (f'<div class="ig"><h4>بصمة الكتابة</h4>{fp_}</div>' if fp_ else '')
                 + '</div>' + f'<ul class="ln3">{letters_notes(f)}</ul>')
    def make_bottom(lv, parts=False):
        global BUDGET
        ptab = para_table(f, I)
        if lv >= 6 and ptab:
            ptab = re.sub(r'(<tr><td>[5-9]</td>.*?</tr>)', '', ptab)
        wbox = words_box(f, ptext.get(f, [])) if lv < 7 else ''
        thumbs = rel_strip(f, small=(lv == 1)) if lv < 2 else ''
        if wbox and thumbs:
            wbox = re.sub(r'<p><b>صفحات قريبة منها في المفردات:</b>.*?</p>', '', wbox)
        if lv >= 5 and wbox:
            wbox = re.sub(r'<p><b>(كلمات لا تظهر إلا هنا|من كلمات التسميات|كلمة تتكرر مرتين متتاليتين):</b>.*?</p>', '', wbox)
        _b = BUDGET
        if lv == 3:
            BUDGET = {k: max(v // 2, 2) for k, v in _b.items()}
        lines = lines_box(f, I, True, alone=False) if lv < 4 else ''
        BUDGET = _b
        ig = infog if lv < 7 else re.sub(r'<div class="ig"><h4>طول الكلمات.*?</div>', '', infog)
        rest = f'<div class="row2 b">{f"<div class=c50>{ptab}</div>" if ptab else ""}{f"<div class=c50>{wbox}</div>" if wbox else ""}</div>{lines}{thumbs}'
        return (ig, rest) if parts else ig + rest
    top = (f'<div class="row2"><div class="c60"><div class="mean"><h3>قراءة مرجّحة للصفحة</h3>{mean_html}'
           '</div></div>'
           f'<div class="c40">{card}</div></div>')
    bottom = make_bottom(lev)
    corners = '<i class="k1"></i><i class="k2"></i><i class="k3"></i><i class="k4"></i>'
    if pg and first_unit:
        from PIL import Image as _I
        w, h = _I.open(os.path.join(PAGES, f'p{pg:03d}.jpg')).size
        wide = w > 1.2 * h
        cap = f'النسخة الرقمية، صورة {pg}' + (' · صفحة مطوية فيها: ' + '، '.join(PMAP[pg]) if len(PMAP[pg]) > 1 else '')
        short = ' short' if LEV.get('A-' + f, 0) else ''
        fa = FREE.get('A-' + f, 0) if (STRIPS and not short and not LEV.get('P-' + f, 0)) else 0
        pstyle = f' style="height:{140 + min(36, fa - 5)}mm"' if (not wide and fa >= 10) else ''
        astrip = detail_strip(f, pg, fa - 16) if (wide and fa >= 34) else ''
        if wide:
            A = (f'<section class="fp pa s{I}" data-f="A-{E(f)}">{corners}{band(f, I, "الصورة")}<h1 class="ft">{E(title_ar)}</h1>'
                 f'<figure class="plate wide{short}"{pstyle}><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"></figure><div class="pcap">{E(cap)}</div>'
                 f'{pull}{vline(f)}<div class="facts">{facts_of(p)}</div>'
                 f'<div class="row2"><div class="c50"><div class="seen"><h4>ما نراه في الصورة</h4><p>{E(seen)}</p></div></div>'
                 f'<div class="c50"><div class="seen"><h4>ماذا في الصفحة</h4><p>{E(what)}</p></div></div></div>{astrip}</section>')
        else:
            side = side_notes(p, f, I, seen, what, lev=LEV.get('A-' + f, 0))
            sstyle = f' style="height:{168 + min(30, fa - 6)}mm"' if fa >= 12 else ''
            A = (f'<section class="fp pa s{I}" data-f="A-{E(f)}">{corners}{band(f, I, "الصورة")}<h1 class="ft">{E(title_ar)}</h1>'
                 f'<div class="pside"><figure class="plate side{short}"{sstyle}><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"></figure>'
                 f'<aside class="sidec">{side}</aside></div><div class="pcap">{E(cap)}</div>'
                 f'{pull}{vline(f)}<div class="facts">{facts_of(p)}</div></section>')
        zoom = zoom_grid(f, pg, small=lev >= 1) if not letters and lev < 3 else ''
        filler = where_words(f, I, LEV.get('X-' + f, 0) == 1) if LEV.get('X-' + f, 0) < 2 else ''
        if LEV.get('B2-' + f, 0):          # the analysis runs over two pages: reading and features, then figures and tables
            lv2 = LEV.get(f + '#b', 0)
            zoom2 = zoom_grid(f, pg, small=lv2 >= 1) if not letters and lv2 < 3 else ''
            strip1 = detail_strip(f, pg, FREE.get(f, 0) - 16) if (STRIPS and not LEV.get('E-' + f, 0)) else ''
            B = (f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "التحليل: " + E(title_ar))}{top}{dbox}{strip1}</section>'
                 f'<section class="fp pb s{I}" data-f="{E(f)}#b">{corners}{band(f, I, "التحليل، تتمة: " + E(title_ar))}{make_bottom(lv2)}{zoom2}{filler}</section>'
                 + deep_page(p, f, I, title_ar, LEV.get('C-' + f, 0)))
            if LIGHT:
                B = f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "التحليل: " + E(title_ar))}{top}{dbox}{strip1}</section>'
        else:
            B = f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, "التحليل: " + E(title_ar))}{top}{dbox}{bottom}{zoom}{filler}</section>'
        return A + B
    head = (f'<h1 class="ft sm">{E(title_ar)}</h1>{pull}<div class="facts">{facts_of(p)}</div>'
            f'<div class="seen one"><h4>ما نراه</h4><p>{E(seen)} {E(what)}</p></div>')
    sub = 'لوح من صفحة مطوية' if pg else 'صفحة بلا صورة مستقلة'
    if not LEV.get('S-' + f, 0):     # try everything on one page first
        filler = where_words(f, I, LEV.get('X-' + f, 0) == 1) if LEV.get('X-' + f, 0) < 2 else ''
        return f'<section class="fp pb s{I}" data-f="S-{E(f)}">{corners}{band(f, I, sub)}{head}{top}{dbox}{make_bottom(LEV.get(f + "#1", 0))}{filler}</section>'
    ig2, rest2 = make_bottom(LEV.get(f + '#2', 0), parts=True)
    first_ig = LEV.get('S-' + f, 0) == 1 and LEV.get(f, 0) == 0
    filler = where_words(f, I, LEV.get('X-' + f, 0) == 1) if LEV.get('X-' + f, 0) < 2 else ''
    strip2 = detail_strip(f, pg, FREE.get(f + '#2', 0) - 16, fold=True) if (pg and STRIPS and not LEV.get('D-' + f, 0)) else ''
    return (f'<section class="fp pb s{I}" data-f="{E(f)}">{corners}{band(f, I, sub)}{head}{top}{ig2 if first_ig else ""}{filler}</section>'
            f'<section class="fp pb s{I}" data-f="{E(f)}#2">{corners}{band(f, I, "التحليل: " + E(title_ar))}{dbox}{"" if first_ig else ig2}{rest2}{strip2}</section>')

# ---------------------------------------------------------------- parts
PARTS = [('f1r', 'H', 'الجزء الأول', 'النباتات', 'من الورقة 1 إلى الورقة 66: نبتة كبيرة في كل صفحة تقريباً، ونص يلتف حولها.', 'dragon_f25v.jpg'),
         ('f67r1', 'Z', 'الجزء الثاني', 'الفلك والأبراج', 'من الورقة 67 إلى الورقة 73: شموس وأقمار ونجوم، ودوائر الأبراج.', 'aries_f71r.jpg'),
         ('f75r', 'B', 'الجزء الثالث', 'القسم البيولوجي', 'من الورقة 75 إلى الورقة 84: نساء في أحواض تربطها أنابيب.', 'pool_f79v.jpg'),
         ('f85r1', 'C', 'الجزء الرابع', 'الكونيات والوردات التسع', 'الورقتان 85 و86: أكبر صفحة مطوية في المخطوطة.', None),
         ('f87r', 'P', 'الجزء الخامس', 'الصيدلة', 'من الورقة 87 إلى الورقة 102: جرار وأجزاء نباتات مع تسميات.', None),
         ('f103r', 'S', 'الجزء السادس', 'الوصفات', 'من الورقة 103 إلى الورقة 116: فقرات قصيرة بجانب كل منها نجمة.', None)]
def part_stats(lo, hi):
    fs = [p['folio'] for p in meta[lo:hi]]
    toks = [t for f in fs for t in ptext.get(f, [])]
    langs = Counter(next(q for q in meta if q['folio'] == f)['meta'].get('L', '?') for f in fs)
    return len(fs), len(toks), langs, Counter(toks).most_common(5)
part_idx = [next(i for i, p in enumerate(meta) if p['folio'] == f) for f, *_ in PARTS] + [len(meta)]
def part_page(k):
    f, I, a, b, c, crop_ = PARTS[k]
    n, nw, langs, top_ = part_stats(part_idx[k], part_idx[k + 1])
    lang = '، '.join(f'{L}: {v}' for L, v in langs.most_common() if L in 'AB')
    if crop_:
        vig = f'<div class="pv"><img src="{os.path.join(CROPS, crop_)}"></div>'
    else:
        pg = F2P.get(f, (None,))[0]
        vig = f'<div class="pv"><img src="{os.path.join(PAGES, f"p{pg:03d}.jpg")}"></div>' if pg else ''
    stats = (f'<div class="pst"><div><b>{n}</b><span>صفحة</span></div><div><b>{nw:,}</b><span>كلمة</span></div>'
             f'<div><b>{" ".join(ev(w) for w, _ in top_[:3])}</b><span>أكثر الكلمات</span></div></div>')
    return (f'<section class="part" style="background:{SC[I]}"><div class="pin"><div class="pn">{a}</div><div class="ptt">{b}</div>'
            f'<div class="orn">✦</div>{vig}<div class="pd">{c}</div>{stats}<div class="pl">صفحاته بحسب لغة كورييه: {lang or "غير محددة"}</div></div>'
            f'<span class="mk">XQpart_{f}QX</span></section>')
part_at = {f: k for k, (f, *_) in enumerate(PARTS)}
ONLY = os.environ.get('ONLY')
atlas = []
LIGHT = os.environ.get('LIGHT') == '1'          # the shorter print edition: image and first analysis page only
_TOCF = os.path.join(OUT, 'toc_pages_light.json' if LIGHT else 'toc_pages.json')
PG = json.load(open(_TOCF)) if len(sys.argv) > 3 and os.path.exists(_TOCF) else {}
PAGE0 = PG.get('part-f1r', 0)            # page number of the first part page (known after the first pass)
npg = 0; prev = None; cur_part = 0; _used_pc = set()
def _pages(h):
    return h.count('<section class="fp') + h.count('<section class="part"') + h.count('<section class="pnote"')
def part_contents(k):
    f0, I0, a0, b0, *_ = PARTS[k]
    lo, hi = part_idx[k], part_idx[k + 1]
    items = ''.join(f'<li><span class="pcf">{ev(q["folio"])}</span><span class="pct">{E(title_of(q)[0] or ("برج " + DP.ZOD[q["folio"]][0] if q["folio"] in DP.ZOD else DEFAULT_T.get(q["meta"].get("I", "T"), "")))}</span>'
                    f'<span class="pcp">{PG.get(q["folio"], "")}</span></li>' for q in meta[lo:hi])
    return (f'<section class="pnote" style="border-color:{SC[I0]}"><h3>{a0}: {b0}، صفحة صفحة</h3><ol class="pcl">{items}</ol></section>')
for p in meta:
    if ONLY and p['folio'] not in ONLY.split(','):
        continue
    f_ = p['folio']
    if f_ in part_at:
        cur_part = part_at[f_]
        h = part_page(cur_part); atlas.append(h); npg += _pages(h); prev = None
    unit = folio_page(p)
    is_img = 'class="fp pa' in unit
    if is_img and (PAGE0 + npg) % 2 == 1:
        if prev is not None and not prev[3] and not LIGHT:
            pp_, pf_, pI_, pt_ = prev[:4] if False else (prev[0], prev[1], prev[2], prev[4])
            h = deep_page(pp_, pf_, pI_, pt_, LEV.get('C-' + pf_, 0))
        elif cur_part not in _used_pc:
            h = part_contents(cur_part); _used_pc.add(cur_part)
        else:
            h = '<section class="pnote blank"><div class="orn">✦</div></section>'
        atlas.append(h); npg += _pages(h); prev = None
    atlas.append(unit); npg += _pages(unit)
    I_ = p['meta'].get('I', 'T')
    t_ = title_of(p)[0] or (('برج ' + DP.ZOD[f_][0]) if f_ in DP.ZOD else DEFAULT_T.get(I_, ''))
    prev = (p, f_, I_, 'class="fp pc' in unit, t_)
print('atlas pages', npg, 'first part page', PAGE0)

exec(open(os.path.join(HERE, 'chapters.py'), encoding='utf-8').read())
css = open(os.path.join(HERE, 'style_base.css'), encoding='utf-8').read() + open(os.path.join(HERE, 'style_book.css'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>مخطوطة فوينيتش: أطلس مصوّر وتحليل شامل</title>
<style>{css}</style></head><body>{FRONT}{CHAPTERS_BEFORE}<div class="atlas">{"".join(atlas)}</div>{CHAPTERS_AFTER}{BACK}
<script>window.addEventListener('load',()=>{{document.querySelectorAll('section.fp').forEach(e=>{{if(e.scrollHeight>e.clientHeight+2)e.setAttribute('data-of','1');
let b=e.getBoundingClientRect().top+18;for(const c of e.children){{if(c.tagName==='I')continue;const r=c.getBoundingClientRect();if(r.height>0)b=Math.max(b,r.bottom)}}
e.setAttribute('data-free',((e.getBoundingClientRect().bottom-b)/3.7795).toFixed(1))}})}});</script>
</body></html>'''
exec(open(os.path.join(HERE, 'arabic_agree.py'), encoding='utf-8').read())
doc = fix_counts(doc)
exec(open(os.path.join(HERE, 'sentence_lines.py'), encoding='utf-8').read())
doc, _nbr, _ndot = sentence_lines(doc)
open(os.path.join(OUT, 'voynich_book_light.html' if LIGHT else 'voynich_book.html'), 'w', encoding='utf-8').write(doc)
print('ok', len(atlas), 'atlas sections; toc known:', len(PG), 'figures:', FIGN[0])
