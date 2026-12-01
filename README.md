# مخطوطة فوينيتش: أطلس مصوّر وتحليل شامل — حزمة إعادة الإنتاج
# The Voynich Manuscript: An Illustrated Atlas and Comprehensive Analysis — reproducibility package

المؤلف / Author: الحسين بن علي المكي (Al-Hussain bin Ali Al-Makki), 2026

## المحتوى / Contents
- `code/` — كل برامج Python التي أخرجت أرقام الكتاب وأشكاله، وبرنامج بناء الكتاب نفسه.
- `results/` — نتائج كل اختبار بصيغة JSON، والفهرس الكامل لكلمات المخطوطة `concordance_full.csv`.
- `data_sources/SOURCES.md` — روابط البيانات المفتوحة المستعملة (لا نعيد توزيع النصوص ولا الصور).

## التشغيل / How to run (Python 3.11+, matplotlib, Pillow)
1. ضع ملف النسخ `Interlinear_ivtff_1.5.txt` في مجلد `data/` (من github.com/mzattera/v4j).
2. ضع نصوص المقارنة في `data/` و`ext/` كما في SOURCES.md.
3. شغّل بالترتيب (أرقام الأشكال كما في الكتاب):
```
python3 code/voynich_analysis.py data out      # Figure 9   (text fingerprint)
python3 code/arabic_solver.py data out         # Figure 10  (Arabic substitution test)
python3 code/all_languages.py data bibles out  # Figure 11  (100 languages)
python3 code/hmm_run.py data bibles out        # Figure 12  (merged-glyph decoder)
python3 code/best_fake.py data bibles out      # Figure 13  (best meaningless imitation)
python3 code/null_hunt.py data out; python3 code/anagram_test.py data bibles out   # Figure 14
python3 code/atlas.py data out                 # Figure 6   (glyph atlas)
python3 code/deep_stats.py data out            # Figure 2   (section similarity) + per-page glyph statistics
python3 -I code/tests4.py data out ext bibles C   # meaningless texts for Figure 15 (writes out/fake_texts.json)
python3 -I code/tests3.py data out ext         # Figures 3, 4, 5, 15: same language/scribe, plant family,
                                               # line-as-unit, list vs prose, intervals, concordance
python3 -I code/tests4.py data out ext bibles A B C  # Latin manuscripts with original lines (Fig. 4),
                                               # anagram robustness (Fig. 14), fake texts (Fig. 15)
python3 -I code/tests3.py data_F out_F ext      # same tests on the Friedman (FSG) transcription -> results/tests3_fsg.json
python3 -I code/tests5.py data out ext4        # zodiac labels, Naibbe cipher, glyph positions, al-Kindi (results/tests5.json)
python3 -I code/world_map.py data out ext ext4 # 861 texts: 835 living languages, ancient/medieval texts, generated systems
python3 -I code/lab.py data out ext ext4 800 5 # fake-solution lab: flexible decoder + 4000 frozen-key hypotheses
python3 -I code/tests3.py data_Z out_Z ext      # the same tests on the Zandbergen-Landini 3b transcription -> results/tests3_zl.json
python3 -I code/tests6.py data out ext ext4 ZL3b-n.txt   # Arabic letter-forms, slot grammar, stateful cipher, leaf order, drawing position
python3 -I code/tests7.py data out ms/img ZL3b-n.txt     # handwriting measured from the page images
SHARD=0/2 NEXTRA=150 python3 -I code/lab2.py data out ext ext4 2 20000 &   # wider cipher models (verbose, syllable, abjad, nulls)
SHARD=1/2 NEXTRA=150 python3 -I code/lab2.py data out ext ext4 2 20000; python3 -I code/lab2_merge.py data out ext ext4
python3 -I code/benchmark.py data out examples/naive_wordrank_latin.json   # the open yardstick for any proposed solution
python3 -I code/tests8.py data out ext ZL3b-n.txt   # the derived language: every word as prefix-root-suffix -> results/voynich_lexicon.csv
python3 code/assemble.py                       # assemble code/build_book.py
python3 -I code/fit.py pass2                   # build the book HTML and fit every fixed page
```
4. اطبع `out/voynich_book.html` إلى PDF بمتصفح Chrome (headless) مع تفعيل الوصول للملفات المحلية، ثم شغّل `code/toc_scan.py` لتثبيت أرقام صفحات الفهرس وأعد البناء حتى تثبت.
5. الملف `results/free_mm.json` قياس للمساحة الحرة في كل صفحة من الأطلس، يستعمله البناء لتكبير الصور وإضافة التفاصيل المكبّرة؛ انسخه إلى `out/`.

## ملاحظات / Notes
- كل أداة فك شفرة تُختبر أولاً على نص حقيقي نشفّره بأنفسنا، وكل نتيجة تُقارن بنص مزيف بلا معنى.
- البذور العشوائية ثابتة في البرامج، فتعطي النتائج نفسها عند إعادة التشغيل.
- لا يدّعي الكتاب ولا الحزمة ترجمة للمخطوطة.
- `data_Z/` مثله لنسخة زاندبيرغن ولانديني 3b بعد تحويلها إلى صيغة الملف التداخلي (طريقة التحويل في README عند كل نسخة).
- `data_F/` نسخة من مجلد `data/` يوضع فيها ملف النسخ نفسه مع قراءات فريدمان (`;F`) بدل تاكاهاشي (`;H`)، لإعادة الاختبارات على نسخة ثانية مستقلة.
- `code/arabic_agree.py` يصحّح مطابقة العدد والمعدود في النص العربي النهائي، و`code/sentence_lines.py` يضع نقطة في نهاية كل بند.
- عند رفع الحزمة على GitHub وZenodo: أضف رخصة للكود (مثل MIT)، ويمكن إضافة رابط المستودع ورقم DOI إلى الملحق د في طبعة لاحقة.

## Open benchmark (المعيار المفتوح)

`code/benchmark.py` reads the manuscript with any full key (EVA groups or whole words → plaintext) and reports the held-out half,
a meaningless imitation and the shuffled half side by side, then appends a line to `results/leaderboard.csv`.
See the docstring for the `solution.json` format and `examples/naive_wordrank_latin.json` for a worked example.

## Building the book

`LIGHT=1` builds the shorter print edition (image and first analysis page per unit). The full edition adds, for most units,
a second analysis page and an expanded reading page, so that every image faces its analysis.
`code/measure_free.py` measures the free space at the foot of each fixed page; build once with `STRIPS=0`, measure, then build normally.

## The derived language (اللغة المستنبطة)

`results/voynich_lexicon.csv` lists every word type of the manuscript with its analysis (prefix-root-suffix; a word that breaks the
slot order is read as two words written together), and the "field" of its root: the section where that root is clearly over-represented.
This is a description of word structure, not a translation. Chapter 16 tests it: roots, not endings, predict the topic of unseen pages.
