# مخطوطة فوينيتش: أطلس مصوّر وتحليل شامل — حزمة إعادة الإنتاج
# The Voynich Manuscript: An Illustrated Atlas and Comprehensive Analysis — reproducibility package

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24746123.svg)](https://doi.org/10.5281/zenodo.24746123)

المؤلف / Author: الحسين بن علي المكي (Al-Hussain bin Ali Al-Makki), 2026

استعمال الذكاء الاصطناعي: البرامج والاختبارات ومسودات النص من عمل Claude (Anthropic) بتوجيه المؤلف ومراجعته، والمؤلف مسؤول عن المحتوى. /
Use of AI tools: the code, the tests and the drafts of the text were produced by Claude (Anthropic) under the author's direction and review; the author takes responsibility for the content.

الاستشهاد / Cite as: Al-Makki, Al-Hussain bin Ali (2026). The Voynich Manuscript: An Illustrated Atlas and Comprehensive Analysis — reproducibility package (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24746123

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
- الكود برخصة MIT (`LICENSE`). نص الكتاب وصوره ليست في هذه الحزمة. بيانات الاستشهاد في `CITATION.cff` و`.zenodo.json`، والنسخة الثابتة في Zenodo: https://doi.org/10.5281/zenodo.24746123

## Open benchmark (المعيار المفتوح)

`code/benchmark.py` reads the manuscript with any full key (EVA groups or whole words → plaintext) and reports the held-out half,
a meaningless imitation and the shuffled half side by side, then appends a line to `results/leaderboard.csv`.
See the docstring for the `solution.json` format and `examples/naive_wordrank_latin.json` for a worked example.

## Building the book

`LIGHT=1` builds the shorter print edition (image and first analysis page per unit). The full edition adds, for most units,
a second analysis page and an expanded reading page, so that every image faces its analysis.
`code/measure_free.py` measures the free space at the foot of each fixed page; build once with `STRIPS=0`, measure, then build normally.

## Word structure (بنية الكلمة)

`results/voynich_lexicon.csv` lists every word type of the manuscript with its analysis (prefix-root-suffix; a word that breaks the
slot order is read as two words written together), and the "field" of its root: the section where that root is clearly over-represented,
with the observed/expected ratio. This is a description of word structure, not a translation. Chapter 16 tests it with whole quires
held out and against random word groupings of the same size: roots group words better than chance, suffixes carry no topic, but
the root does not beat the whole word once a quire is held out.

## Public challenge (التحدي المفتوح)

`results/challenge_ciphertext.txt` was made with the hand cipher of chapter 15 (`code/cipher_build.py`, `code/challenge.py`) from
1,000 consecutive words of a public-domain Latin text written before 1600 that the book never uses. The header carries
SHA-256(salt + "\n" + plaintext). Anyone who recovers the plaintext can be checked against it; the answer cannot be changed after publication.

## New tests in this package
- `code/lab3.py`: search for the homophone table of the hand cipher in Voynich itself (frozen on one half, read on the other half,
  on meaningless text and on shuffled letters), with positive controls (`lab3_diag.json`, `lab3_control*.json`).
- `code/blind.py`: blind test of the book's measures on 20 synthetic manuscripts in six writing systems; real abbreviated Latin from
  CREMMA (https://github.com/HTR-United/CREMMA-Medieval-LAT, extract the ALTO `String CONTENT` lines into `cremma_lines.json`).
- `code/tests9.py`: power of every negative test ("no effect larger than X").
- `code/tests10.py`: the hand cipher on measures it was not built for (hapax, Zipf, slots, section differences).
- `code/tests7b.py`: handwriting with whole quires held out and a same-scribe two-quire control.
- `code/ink_offset.py`: mirrored paint offsets between facing pages.

## Preregistered image and anchor tests (round 6)
The plan, criteria and thresholds were written in `prereg/PREREGISTRATION.md` and committed (with its SHA-256) before any of these ran.
- `code/plant_codes.py`, `code/plant_recode.py`: trait coding of all 124 herbal drawings (root, stem, leaf arrangement, leaf shape and
  margin, flower type, colours, fruit) and a blind recode of 30 shuffled pages for test-retest kappa.
- `code/plant_ref.py`, `code/plant_match.py`: 168 reference medicinal plants (Dioscorides, Circa instans, 15th-century herbals);
  weighted trait similarity, top 3 per page, agreement with earlier proposals at genus level against a shuffle null.
- `code/plant_family_test.py`: the chapter-5 family test with trait-derived families, with power.
- `code/pharma_link.py`: leaf-shape matching of pharmacy plants to herbal pages (validated on split herbal pages), then the
  label-in-text test against random pages.
- `code/colours.py`: paint classes (HSV, pen strokes removed) by section, scribe and quire.
- `code/diagram_numbers.py`: counts of radial texts, star labels and rings in 15 diagrams; tests for 28, 36, 12, 7 and 4.
- `code/anchors.py`: exhaustive one-key search for plant names in the first words of 16 anchor pages (Latin, Italian, both),
  frozen on half and tested on the other half, against shuffled names.
- `code/tests11.py`: per-section tables and bilingual plaintext for the hand cipher.
- `code/handwork.py`, `code/check_hand.py`: a printable worksheet for enciphering a page by hand, to time it and count errors.
- `code/preprint.py`: the English preprint.
- `docs/REPRODUCTION_BRIEF.md`: what an independent programmer should re-implement, and the numbers to match.
- `docs/FORUM_POST_voynich_ninja.md`: the challenge announcement.

The challenge plaintext, its salt and the key of the expert atlas are not in this repository.

## Reasoned plant identifications and the zodiac figures (round 7)
- `code/plant_oldid.py`: the earlier identifications with their authors (Petersen, Holm, O'Neill, E. L. Voynich), after R. Zandbergen's compilation.
- `code/plant_prefs.py`: our preferred identification for each of the 124 drawings, with confidence (strong, medium, weak, none), the reasons
  (diagnostic feature, presence and use in Dioscorides and the Circa instans, availability in Europe before 1438, drawing conventions) and what weakens it.
- `code/plant_use_test.py`: do pages whose preferred plants share a medieval use share words? (No; power reported.)
- `code/zodiac_labels.py`: figures per ring, barrels and dresses per sign (after Stolfi's notes), and the label initials ok-/ot- by sign and ring:
  they change where barrels and dresses stop (permutation p about 0.0001) and do not cluster or alternate within a ring.

## Composite plants, a March year, and anchors from the preferred names (round 8)
- `code/composite.py`: are the drawings better explained as two plants (root and stem from one, leaves and flowers from another) than real
  plants drawn with comparable noise? Also: does root type predict leaf type, flower type and arrangement, in the drawings and in real plants?
- `code/zodiac_bath.py`: do labels of the barrel signs occur in the text of the bathing section more than labels of the other signs?
- `code/anchors2.py`: one glyph-to-letter key fitted on half of the pages with preferred identifications, tested on the other half against
  names permuted among pages (Latin and Italian names, any word of the page).

## Leaf order, gradual change, and a published decipherment re-tested (round 9)
- `code/singulion.py`: Layfield & Davis's single-leaf (singulion) model. Do the two leaves of one bifolium share language, scribe and
  vocabulary more than leaves that are only neighbours in the present binding? Central bifolia are excluded.
  Run: `python3 -I code/singulion.py data ZL3b-n.txt out`.
- `code/zodiac_labels.py` now also compares one sudden change in the label prefix (ot → ok) against a gradual (logistic) drift over the
  signs, tries every cut point, and checks whether the ring texts change with the labels (`trend_vs_step`, `ring_texts`).
- `code/plant_use_test.py`: do herbal pages whose preferred plants share a medieval use share vocabulary? (They do not: p = 0.84.)
  The plant preferences in `code/plant_prefs.py` are those of a single rater and await review by botanists.
- `code/sinhala_section_check.py`: the Elu-Sinhala proposal (Basra 2026, V7, §4.20) reports that its decoded words cluster by section.
  A word-for-word decoding cannot change how words are spread over sections, so the same test is run on the undecoded EVA words.
  Result: 43 of the top 50 words at p < 0.001 (the paper reports 45 decoded); the -edy family falls 84% in the bathing and recipe
  sections (the paper reports 80%). The clustering belongs to the Voynich vocabulary itself and is not evidence for that reading.

## The Sinhala decipherment's own database re-tested (round 10)
The V4 release of the Elu-Sinhala proposal (Basra 2026, Zenodo concept DOI 10.5281/zenodo.18598229) contains its full token database
(`translation/voynich_v20_corpus.db`). The scripts read it from a path you give and change nothing; the database itself is not redistributed here.
- `code/sinhala_db_tests.py <voynich_v20_corpus.db> <out_dir>`: the tests the project's internal "Team B" calls translation-free, re-run on undecoded
  EVA (they reproduce exactly, and EVA gives the same or stronger results); how many EVA spellings each Sinhala form merges, and whether the
  manuscript treats merged spellings as different words (permutation within section, Bonferroni); the f75r line 38 template; paragraph-final words;
  and gloss coverage of a meaningless Markov imitation (84% glossed; tier A/B 25.4% vs 24.9% for the manuscript).
- `code/tuned_decoder.py <voynich_v20_corpus.db> <data_dir> <out_dir>`: their repeated-use overlap metric reproduced exactly (1,145 query forms);
  the Sinhala decoding against European prose of the same size as their pan-Indic control; and a simple context-free decoder tuned on half of a
  Latin (or Italian) text, scored on the unseen half, on other languages and on the meaningless imitation.
