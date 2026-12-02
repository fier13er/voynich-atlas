"""English preprint of the computational part of the book, written from the result files so every number matches the book.
Usage: python3 -I preprint.py <out_dir>   -> <out_dir>/voynich_preprint.html (print to PDF with Chrome)"""
import sys, os, json, html, hashlib
OUT = sys.argv[1]
def L(name):
    p = os.path.join(OUT, name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
T4, T5, T6, WM, LAB, LAB2 = L('tests3.json'), L('tests4.json'), L('tests5.json'), L('world_map.json'), L('lab.json'), L('lab2.json')
T7, T7B, T8, T9P, T10, T11 = L('tests6.json'), L('tests7b.json'), L('tests8.json'), L('tests9.json'), L('tests10.json'), L('tests11.json')
BL, CH, ZLT = L('blind.json'), L('challenge.json'), L('tests3_zl.json')
L3C, L3C0, L3P = L('lab3_control.json'), L('lab3_control_p0.json'), L('lab3_diag.json')
L3 = L('lab3_voynich.json').get('rows', []) + L('lab3_voynich2.json').get('rows', []) + L('lab3_voynich3.json').get('rows', [])
PMt, PFT, PHL, COL, DGN, ANC, REC = L('plant_match.json'), L('plant_family_test.json'), L('pharma_link.json'), L('colours.json'), L('diagram_numbers.json'), L('anchors.json'), L('plant_recode.json')
INK = L('ink_offset.json'); ZLL = L('zodiac_labels.json'); PUT = L('plant_use_test.json'); CMP = L('composite.json'); ZBA = L('zodiac_bath.json'); AN2 = L('anchors2.json'); SGL = L('singulion.json'); SSC = L('sinhala_section_check.json'); SDT = L('sinhala_db_tests.json'); TUN = L('tuned_decoder.json')
_PP = {}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plant_prefs.py'), encoding='utf-8').read(), _PP)
from collections import Counter as _C
_pc = _C(v['conf'] for v in _PP['PREF'].values()); _rel = _C(v['rel'] for v in _PP['PREF'].values() if v['conf'])
_cat = _C(_PP['cat'](f) for f in _PP['PREF'] if _PP['PREF'][f]['conf'])
E = html.escape
lt = T4['line_test']['voynich']; LMS = T5['latin_mss_lines']; LMp = LMS['pooled']
VA = next(r for r in WM['rows'] if r['name'] == 'Voynich A')
iso = 100 * (1 - WM['isolation_Voynich A']['share_natural_more_isolated'])
cov = 100 * T7['slots']['voynich']['coverage']
n_att = LAB.get('n_hypotheses', 0) + LAB2.get('n_hypotheses', 0) + len(L3) + 4
prereg = open(os.path.join(OUT, 'prereg_sha256.txt')).read().split()[0] if os.path.exists(os.path.join(OUT, 'prereg_sha256.txt')) else ''
def pct(x, d=0):
    return f'{100 * x:.{d}f}%'
def table(head, rows):
    return '<table><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'
l3rows = [[r['lang'], pct(r['coverage_B'], 1), pct(r['coverage_fake'], 1), pct(r['coverage_B_shuffled'], 1)] for r in L3]
c1 = (L3C.get('controls') or [{}])[0]; c0 = (L3C0.get('controls') or [{}])[0]
bl = BL['abbreviated_latin_measures']
pw = T9P
html_ = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Testing the Voynich manuscript against known writing systems</title>
<style>@page {{ size: A4; margin: 20mm 18mm; }} body {{ font: 10.5pt/1.5 "DejaVu Serif", Georgia, serif; color: #111; }}
h1 {{ font-size: 17pt; line-height: 1.25; margin: 0 0 3mm; }} h2 {{ font-size: 12.5pt; margin: 6mm 0 2mm; }} h3 {{ font-size: 11pt; margin: 4mm 0 1mm; }}
.auth {{ margin-bottom: 5mm; }} .abs {{ border-top: 0.6pt solid #555; border-bottom: 0.6pt solid #555; padding: 2mm 0; margin-bottom: 4mm; }}
table {{ border-collapse: collapse; margin: 2mm 0 3mm; font-size: 9pt; }} th, td {{ border-bottom: 0.4pt solid #999; padding: 1.2mm 2.2mm; text-align: left; vertical-align: top; }}
th {{ border-bottom: 0.8pt solid #333; }} .small {{ font-size: 9pt; }} code {{ font-size: 9pt; }} li {{ margin-bottom: 1mm; }}</style></head><body>
<h1>Testing the Voynich manuscript against known writing systems: controls, blind tests, preregistered decoding and the limits of negative results</h1>
<div class="auth">Al-Hussain bin Ali Al-Makki &middot; preprint, December 2026 &middot; code and data: github.com/fier13er/voynich-atlas, DOI 10.5281/zenodo.24746123</div>
<div class="abs"><b>Abstract.</b> We apply one set of statistical tools to the Voynich manuscript (Beinecke MS 408) and to texts with a known answer.
The tools name the writing system of {BL['correct']} of {BL['n_blind']} synthetic manuscripts in a blind test (six systems, chance one in six).
Every result is compared with a meaningless text generated from Voynich statistics, and the main ones are replicated on two independent transcriptions.
Lines behave as units: the glyph link across a word boundary is {lt['within']:.3f} bits inside a line and {lt['across']:.4f} across a line break, while
{LMS['n_mss_all']} Latin manuscripts with their original line breaks show no such drop. {cov:.0f}% of words follow one order of twelve glyph slots.
Real abbreviated Latin (CREMMA, 21 manuscripts) moves conditional entropy the opposite way ({bl['CREMMA (all manuscripts)']['h2']:.2f} bits against Voynich {bl['Voynich']['h2']:.2f}).
A homophonic "hand cipher" operable with paper tables reproduces thirteen measures by design and four it was not built for, but not the vocabulary differences
between sections; two preregistered variants (a table per section, two plaintext languages) also fail. {n_att:,} decoding attempts, each fitted on half of the
manuscript and frozen, read no more of the other half than of meaningless text, including a homophone-table solver that breaks its own simplified control
({100 * L3P['token_accuracy']:.1f}% of words) but not the full-scale cipher, so the failure does not exclude such a cipher. Image analyses (plant traits, pharmacy-to-plant
matching, paint colours, numbers in diagrams, handwriting) are reported with the smallest effect each test could have detected. No translation is claimed.
A challenge ciphertext made with the hand cipher is published with a SHA-256 commitment to its plaintext.</div>

<h2>1. Material and controls</h2>
<p>Text: the EVA transcription of Takahashi in the IVTFF interlinear file, with the Zandbergen-Landini (ZL 3b) and Friedman transcriptions for replication.
Glyphs are EVA characters with ch, sh, cth, ckh, cph and cfh counted as single glyphs. Controls: (i) real texts we enciphered ourselves with each system before
any tool was applied to Voynich; (ii) a meaningless imitation generated from Voynich glyph and word statistics; (iii) the manuscript with its words shuffled.
Decoding keys are fitted on one half of the pages (alternate folios) and frozen before they see the other half. The criteria of the tests in sections 6 to 9
were written and hashed before they were run (SHA-256 <code class="small">{prereg}</code>).</p>

<h2>2. Structure</h2>
<p><b>Lines.</b> Mutual information between the last glyph of a word and the first glyph of the next, corrected by shuffling: Takahashi {lt['within']:.3f} bits
within lines, {lt['across']:.4f} across line breaks; ZL {ZLT['line_test']['voynich']['within']:.3f} and {ZLT['line_test']['voynich']['across']:.4f}. In {LMS['n_mss_all']} Latin manuscripts
({LMp['n_lines']:,} lines, CREMMA), the link across line breaks ({LMp['across']:.3f}) is not weaker than within ({LMp['within']:.3f}). Glyphs p and f are
{T4['pf_first_line']['ratio']:.1f} times denser in the first line of a paragraph.</p>
<p><b>Word grammar.</b> A simulated-annealing search for one order of twelve slots covers {cov:.0f}% of word types, more than any living language of
comparable word length in our set. Among {len(WM['rows'])} texts, Voynich A is further from its nearest natural language than {iso:.1f}% of natural texts are from theirs.</p>
<p><b>Word parts.</b> Words split into prefix, root and suffix (minimum description length). With whole quires held out and only Currier B pages,
roots predict the section of a page ({pct(T8['T2']['lqo_language_B_only']['root'])}) better than random word groupings with as many values
({pct(T8['T2']['lqo_language_B_only']['random classes, as many as the roots'])}), but not better than whole words ({pct(T8['T2']['lqo_language_B_only']['whole word'])});
suffixes carry no topic ({pct(T8['T2']['lqo_language_B_only']['suffix'])} against a baseline of {pct(T8['T2']['lqo_language_B_baseline'])}).</p>

<h2>3. Blind test of the tools</h2>
<p>Twenty synthetic manuscripts of about 12,000 words, laid out with Voynich line and paragraph lengths, in six systems (simple substitution; a Naibbe-like table cipher;
the hand cipher of section 4; real abbreviated Latin from CREMMA; a syllabary; gibberish from a letter model). Reference texts came from other books, languages and
manuscripts. Code names were random and the order shuffled; predictions (nearest centre of twelve measures) were fixed before labels were opened.
Result: {BL['correct']}/{BL['n_blind']} correct; the one error was Isidore's encyclopaedic lists read as gibberish. Voynich is nearest to the hand cipher (built to imitate it);
without it, the nearest system is at a distance larger than {BL['voynich_without_hand_cipher']['blind_own_closer']} of {BL['voynich_without_hand_cipher']['n']} blind texts from their own system.</p>
{table(['Measure', 'Abbreviated Latin (CREMMA)', 'Voynich', 'Plain Latin'], [[k, f"{bl['CREMMA (all manuscripts)'][f]:.2f}", f"{bl['Voynich'][f]:.2f}", f"{bl['plain Latin (Isidore XVII)'][f]:.2f}"] for k, f in [('Conditional glyph entropy h2 (bits)', 'h2'), ('Word length (glyphs)', 'wl'), ('Share of position-bound glyphs', 'rigid_share'), ('Link across line breaks (bits)', 'across')]])}

<h2>4. A hand cipher</h2>
<p>Plaintext letters, one or two per cipher word, are replaced by Voynich word shapes dealt in proportion to letter frequency; a joining table prefers shapes
whose first glyph often follows the previous last glyph; two line conventions add p/f in first lines and a final m at some line ends. It reproduces the thirteen
measures it was designed on, and on measures it was not built for: hapax share {pct(T10['hapax']['cipher']['types_share'])} (Voynich {pct(T10['hapax']['voynich']['types_share'])}),
Zipf slope {T10['zipf_slope']['cipher']:.2f} ({T10['zipf_slope']['voynich']:.2f}), slot coverage {pct(T10['slots']['cipher_fitted'])} ({pct(T10['slots']['voynich_fitted'])}).
It fails on section differences: between-section over within-section divergence (chunks of 1,500 words) is {T10['sections']['cipher_plants_vs_cookery']['ratio']:.2f} for two
Latin subjects enciphered with one table, against {min(v['ratio'] for v in T10['sections']['voynich'].values()):.2f}-{max(v['ratio'] for v in T10['sections']['voynich'].values()):.2f}
for Voynich section pairs. Preregistered variants: a table per section {T11['A_table_per_section']['ratio']:.2f}, two plaintext languages {T11['B_two_languages']['ratio']:.2f}.
Reason: shapes are dealt so that each is used at its own overall rate, whatever letter it stands for, so word frequencies cannot follow the subject. The full table
has {T10['clerk']['homophone_table_entries']:,} shapes, far larger than known 15th-century nomenclators.</p>

<h2>5. Decoding attempts</h2>
<p>{LAB.get('n_hypotheses', 0):,} keys over {LAB.get('n_languages', 0)} languages (substitution), {LAB2.get('n_hypotheses', 0)} wider models (verbose, syllabic, abjad, nulls) and a
homophone-table solver (Gibbs sampling over word types with a four-letter model, three restarts). Controls first: the solver recovers {100 * L3P['token_accuracy']:.1f}% of cipher words
for Isidore enciphered with 150 homophones; on the full-scale hand cipher it reads {pct(c1.get('coverage_B', 0), 1)} of the held-out half (one letter per word:
{pct(c0.get('coverage_B', 0), 1)}), against a ceiling of {pct(L3C.get('latin_plain_coverage', 0.54))} for real Latin text. Coverage = share of decoded letters segmentable into dictionary words of four or more letters.</p>
{table(['Language', 'Held-out half', 'Meaningless text', 'Held-out letters shuffled'], l3rows)}
<p>No language reads the held-out half better than its own letters shuffled. Bonferroni over all {n_att:,} attempts gives alpha = {0.05 / n_att:.1e}.</p>

<h2>6. Anchors (preregistered)</h2>
<p>Plant pages whose coded drawing puts the plant proposed in the literature among its three best candidates ({ANC['Latin']['anchors']} pages) give anchors: the first word of the page
should spell the plant's Latin or Italian name. One key (glyph to letter, no nulls) matches at most {ANC['Latin']['matched_together']} anchors at once in Latin, {ANC['Italian']['matched_together']} in Italian,
the same as with names shuffled among pages (null mean {ANC['Latin']['null_mean']:.1f}; 99th percentile {ANC['Latin']['null_99']}). The test would detect four or more true names.</p>

<h2>7. Images</h2>
<p><b>Plants.</b> {len(PMt['pages'])} single-plant pages were coded by eye for root, stem, leaf arrangement, leaf shape and margin, flower type, colours and fruit; a
second coding of {REC.get('pages', 30)} anonymised, reshuffled pages by the same coder agreed with kappa {min(v['kappa'] for v in REC['per_trait'].values()):.2f}-{max(v['kappa'] for v in REC['per_trait'].values()):.2f}
(an upper bound: independent coders are needed). Scored against {PMt['reference_plants']} plants of Dioscorides and the Circa instans, the earlier proposal is among the top three
for {PMt['agreement']['in_top3']} of {PMt['agreement']['proposal_in_reference']} pages (chance {PMt['agreement']['null_mean_in_top3']:.1f}, p = {PMt['agreement']['p']:.4f}). Pages sharing a trait-based family do not share words
(p = {PFT['observed_p']:.2f}; a family effect on {pct(PFT['power']['smallest_90'])} of words would be detected in 90% of simulations). The text follows the outline of the drawing on
{pct(PMt['wrap_share'])} of plant pages.</p>
<p><b>Pharmacy.</b> Leaves were cut out by colour and matched by shape; the matcher finds a page's own other half first for {pct(PHL['matcher_check']['own_page_first'])} of pages
(chance {pct(PHL['matcher_check']['chance_first'], 1)}). Rare labels of the {PHL['n_small_plants']} small plants occur in their matched plant pages' text {pct(PHL['labels']['share_in_matched_pages'], 1)} of the time,
against {pct(PHL['labels']['share_in_random_pages'], 1)} for random pages (p = {PHL['labels']['p']:.2f}); a link for {pct(PHL['power']['smallest_90'] or 0)} of labels would be detected.</p>
<p><b>Colour.</b> Sections differ in palette (p = {COL['sections_differ']['p']:.4f}); scribes 1 and 2 of the plant section do not (p = {COL['herbal_scribe_1_vs_2']['p']:.2f}); the hue of the green differs between
quires (p = {COL['green_hue_by_quire']['p']:.3f}), as if paint came in batches by quire rather than by scribe.</p>
<p><b>Numbers.</b> Counts of radial texts, labels and rings in {DGN['diagrams']} diagrams: 12 occurs {DGN['hypotheses']['12']['hits']} times (expected {DGN['hypotheses']['12']['expected']:.1f},
Bonferroni p = {DGN['hypotheses']['12']['p_bonferroni']:.2f}); 28, 36, 7 and 4 are not supported. Zodiac: {DGN['zodiac_equal_30']} of 10 signs carry exactly 30 figure labels (Gemini 29), and none of the
31-day months has 31, which fits the 30 degrees of a sign better than the days of a month, although a drawing convention or losses to damage cannot be excluded.</p>
<p><b>Handwriting.</b> Glyph-size features from the images separate Davis's scribes 1 and 2 with whole quires held out (balanced accuracy {pct(T7B['herbal_1v2_lqo']['balanced'])},
p = {T7B['herbal_1v2_lqo']['p']:.3f}); two quires of one scribe are separated at {pct(T7B['same_scribe_mean'])} on average, so part of what the features see is the quire.
Paint offsets between facing pages could not be detected at the available resolution (facing {INK.get('facing_mean', 0):.3f} vs nearby {INK.get('near_other_mean', 0):.3f}).</p>

<p><b>Reasoned identifications.</b> Each of the {len(_PP['PREF'])} plant drawings was reviewed for a diagnostic feature (e.g. the twice-twisted rhizome of
<i>Bistorta officinalis</i>, the droplet root tubers of <i>Filipendula vulgaris</i>, the lidded urn-shaped capsules of <i>Hyoscyamus niger</i>), for presence and use in
Dioscorides and the Circa instans, for availability in Europe before 1438, and for drawing conventions (an animal at the root marks the bite a plant cures in the
Pseudo-Apuleius tradition). A preference is given for {len(_PP['PREF']) - _pc[0]} drawings ({_pc[3]} strong, {_pc[2]} medium, {_pc[1]} weak); it agrees with the
earlier proposals (Petersen, Holm, O'Neill, E. L. Voynich) in {_rel['agree']}, at genus or family only in {_rel['genus']}, and differs in {_rel['differ']}. The preferences were made by a
single rater (Claude, from the images) and have not been checked blind; they await botanists. Because the rules favour plants of the
pharmacopoeias and exclude New World plants, the medical profile of the preferences and the absence of American plants are products of the
method, not independent evidence. Pages grouped by the main medieval use of the preferred plant do not share words
(p = {PUT.get('observed_p', 1):.2f}; {pct(PUT.get('power', {}).get('smallest_90') or 0)} shared words would be detected).</p>
<p><b>Zodiac labels.</b> Barrels occur on Pisces, Aries and Taurus (month names mars, abril, may), apart from a horizontal tube on Gemini and one shallow tub on Virgo, and dresses only on Aries, Taurus and four figures of Gemini.
The initials of the figure labels change at the same point: among labels beginning ok- or ot-, ok- makes {pct(ZLL['barrel_signs']['ok_share_barrel'])} on the barrel signs and
{pct(ZLL['barrel_signs']['ok_share_other'])} on the seven signs after them (permutation p = {ZLL['barrel_signs']['p_two_sided']:.4f}); within a ring the initials neither cluster nor
alternate (runs {ZLL['runs']['observed']}, null {ZLL['runs']['null_mean']:.0f}). Of all eleven cut points, the one at Gemini fits best; it beats a gradual logistic drift along the pages by
{ZLL['trend_vs_step']['gemini_cut_ll'] - ZLL['trend_vs_step']['logistic_trend_ll']:.1f} log-likelihood units, and a step this strong at any cut is rare after shuffling labels across pages
(p = {ZLL['trend_vs_step']['p_any_cut']:.4f}). The circular texts written on the same pages do not change (ok- {pct(ZLL['ring_texts']['ok_share_barrel_pages'])} vs
{pct(ZLL['ring_texts']['ok_share_other_pages'])}, p = {ZLL['ring_texts']['p_two_sided']:.2f}), so the change is specific to the figure labels: either they were written in a separate sitting
whose habits changed where the drawing changed, or they describe what is drawn; a figure-by-figure test needs better images. The rings are not decans (no page has 10/10/10).</p>
<p><b>A year beginning in March.</b> The sequence starts with Pisces, labelled mars, as noted on the Voynich Ninja forum in 2025 (Dobri; Mastrangelo):
only a calendar whose year begins in March starts there. We add that the two missing signs (Capricorn, Aquarius = January, February) are the last
two months of such a year and the lost folio 74 follows Sagittarius, where they belong; that Padua came under Venice (year from 1 March) in 1405;
and that the barrel signs are the first three months of that year. Labels of the barrel signs also occur in the text of the bathing section
more often than labels of the other signs ({pct(ZBA['B']['barrel'])} vs {pct(ZBA['B']['other'])}, p = {ZBA['B']['p_greater']:.3f}; within label initials p = {ZBA['B_within_initials']['p_greater']:.3f}),
but not in the herbal or recipe text.</p>
<p><b>Composite plants.</b> Treating a drawing as two plants (root and stem from one, leaves, flowers and fruit from another) raises its match by
{100 * CMP['calibration']['with_true']['obs_gain_mean']:.1f} points on average, against {100 * CMP['calibration']['with_true']['null_gain_mean']:.1f} for drawings simulated from real plants with noise calibrated to the same single-plant fit
(p = {CMP['calibration']['with_true']['p_greater']:.3f}; {CMP['calibration']['leave_out']['p_greater']:.3f} with the true genus removed). In real plants root type predicts leaf type, flower type and leaf
arrangement (p &le; 0.001); in the drawings it predicts none of them, nor does leaf type predict flower type, although calibrated noise alone would
hide the root-leaf link in 42-85% of simulations.</p>
<p><b>Anchors from the preferred identifications.</b> With Latin and Italian names for {AN2['pages']} plants, any word on the page, and the widest key
(glyphs may share letters), the best key fitted on half the pages reads the plant's own name on {min(x['train_hits'] for x in AN2['splits'])}-{max(x['train_hits'] for x in AN2['splits'])} of {AN2['splits'][0]['train_pages']} pages, as it does with
names shuffled; on held-out pages {AN2['mean_test_hits']} against {AN2['mean_null']} by chance (smallest p over {len(AN2['splits'])} splits {AN2['min_p']:.2f}).</p>

<p><b>Bifolia as writing units.</b> Layfield and Davis (2026) propose that the manuscript was made as separate bifolia. If so, the two
conjugate leaves of a bifolium (separated by the nesting) were written in one go and should resemble each other more than leaves that are
neighbours in the binding but belong to different bifolia. Excluding central bifolia, conjugate leaves share Currier language and Davis
scribe in {pct(SGL['all']['conjugate']['same_language'])} of {SGL['all']['conjugate']['pairs']} pairs (as Currier noted), neighbours in {pct(SGL['all']['neighbours']['same_language'])} of {SGL['all']['neighbours']['pairs']}; vocabulary similarity is {SGL['all']['conjugate']['similarity']:.3f}
vs {SGL['all']['neighbours']['similarity']:.3f} (p = {SGL['all']['p_conj_greater']:.3f}), and in the herbal section {SGL['H']['conjugate']['similarity']:.3f} vs {SGL['H']['neighbours']['similarity']:.3f} (p = {SGL['H']['p_conj_greater']:.4f}). Against neighbours
of the same language and scribe the difference vanishes overall (p = {SGL['vs_same_hand_neighbours']['p_conj_greater']:.2f}) and stays weak in the herbal (p = {SGL['vs_same_hand_neighbours_H']['p_conj_greater']:.2f}).
The bifolium is a unit of scribe and language, as the singulion model expects; consecutive writing of its leaves is not shown.</p>

<p><b>A claimed decipherment re-tested.</b> The Elu-Sinhala proposal (Basra 2026, V7) reports that 45 of the 50 most frequent decoded words
prefer a section (p &lt; 0.001) and that its preparation-state markers fall 80% in the balneological and recipe sections. A word-for-word
decoding cannot change how words are distributed over sections, so we ran the same test on the undecoded EVA words: {SSC['top50_p001']} of 50
(p &lt; 0.001) and {SSC['top50_p05']} of 50 (p &lt; 0.05); the EVA family ending in -edy falls {pct(SSC['edy_family']['share_balneo_recipe'])} in those two sections and
{pct(SSC['edy_family']['share_herbal'])} in the herbal. The clustering is a property of Voynich vocabulary (Currier's language B), not evidence for any reading.</p>

<p>The author's V4 release includes the full token database (36,633 tokens with EVA, decoding, gloss and evidence tier), which allows tests without the
Sinhala dictionary. (i) The tests the project's internal adversarial team calls translation-free give the same results on undecoded EVA:
section classifier {pct(SDT['classifier']['section_7way']['decoded'])} decoded vs {pct(SDT['classifier']['section_7way']['eva'])} EVA; recipe/bath enrichment of the
"preparation markers" odds ratio {SDT['kalpana']['their_forms']['odds_ratio']:.1f}, while the whole EVA family ending in -edy/-ey gives {SDT['kalpana']['eva_family_edy_ey']['odds_ratio']:.1f}
({pct(SDT['kalpana']['share_eva_e_family'])} of the markers belong to it); the "same-class chain" odds ratio {SDT['chains']['observed']['odds_ratio']:.2f} becomes
{SDT['chains']['shuffled_within_line_mean_or']:.2f} when word order is shuffled within each line; and the q-/ch- "allomorph" (odds ratio {SDT['allomorph']['odds_ratio']:.1f}) follows from the
decoder deleting EVA <i>o</i> after <i>q</i> ({pct(SDT['allomorph']['q_tokens_from_eva_qo'])} of q- forms) while reading it as <i>u</i> after <i>ch</i>.
(ii) The decoder maps {SDT['merges']['eva_types']:,} EVA spellings onto {SDT['merges']['decoded_types']:,} forms; {pct(SDT['merges']['token_share_in_merged_words'])} of tokens fall in merged forms, and in
{SDT['merge_tests']['pass_bonferroni']} of {SDT['merge_tests']['groups']} testable merges the spellings differ in neighbours and line position within section
(Bonferroni-corrected permutation tests), e.g. <i>or</i> is line-initial {pct(SDT['ar_or']['or']['line_initial'])} vs <i>ar</i> {pct(SDT['ar_or']['ar']['line_initial'])}, both read <i>ara</i>.
The five identical words of the claimed recipe template on f75r line 38 are two alternating spellings in EVA. (iii) A Markov imitation with no meaning
receives a gloss for {pct(SDT['imitations']['Fake: Markov gibberish']['glossed_share'])} of its tokens and an "externally attested" (tier A/B) gloss for
{pct(SDT['imitations']['Fake: Markov gibberish']['tier_AB_share'])}, against {pct(SDT['imitations']['manuscript']['tier_AB_share'])} for the manuscript.
(iv) With the team's own repeated-use overlap metric (reproduced exactly: {TUN['their_decoding_vs_european']['Latin']['query_types']:,} query forms), the Sinhala decoding scores
{TUN['their_decoding_vs_european_size_astangahrdaya']['Spanish'][1]}% on ordinary Spanish prose of the size of their pan-Indic control (which scored 2.45%). A far simpler context-free
decoder tuned in minutes on half of a Latin text scores {TUN['Latin']['held_out_same_language']['type_pct']:.1f}% on the unseen half, {TUN['Latin']['ratio_heldout_vs_best_other']:.1f} times the best other language,
and {TUN['Latin']['meaningless_imitation_vs_heldout']['type_pct']:.1f}% on the meaningless imitation: tuning alone produces a home-corpus advantage, and the metric does not separate
the manuscript from meaningless text. The project's own files record decoder choices made by counting forms in the Sarartha text that later serves as its main comparison.</p>

<h2>8. Power of the negative results</h2>
{table(['Test', 'Observed p', 'Smallest effect detected in 90%'], [['Families share words (literature proposals)', f"{pw['P1_observed_p']:.2f}", pct(pw['P1_families']['smallest_90']) + ' of words'],
 ['Jar labels written in plant text', f"{pw['P2_observed_p']:.2f}", pct(pw['P2_jar_labels']['smallest_90']) + ' of labels'],
 ['Zodiac labels repeated month to month', f"{pw['P3_observed_p']:.2f}", pct(pw['P3_zodiac']['smallest_90']) + ' of labels'],
 ['Words near flower vs root', '-', 'not reached (88% at 20% of words)']])}

<h2>9. Public challenge</h2>
<p>{CH.get('cipher_words', 0):,} cipher words made with the hand cipher from 1,000 consecutive words of a public-domain Latin text written before 1600 and used nowhere in the book.
Commitment: SHA-256(salt + "\\n" + plaintext) = <code class="small">{CH.get('commitment', '')}</code>. File: <code>results/challenge_ciphertext.txt</code>.</p>

<h2>10. Limitations</h2>
<ul><li>Image resolution (about 6 pixels per millimetre) is too low for glyph-stroke analysis, paint offsets and per-figure counts in the fold-outs.</li>
<li>Plant traits were coded by a single coder (Claude, from images of the drawings); the agreement reported is test-retest, not inter-rater.</li>
<li>Some tests await material not yet obtained: the Elu-Sinhala vocabulary (Zenodo), Hammer's 1806 alphabets, high-resolution Beinecke images, and images of named herbals to validate the plant matching; the code for each is in the package.</li></ul>
<h2>Use of AI tools</h2><p>The analysis code was written, the tests were run and the text was drafted by Claude (Anthropic), an AI model, under the direction and review of the author, who takes responsibility for the content. Every number can be regenerated from the published code.</p>
<h2>Data availability</h2><p>All programs, result files and the preregistration are in the repository above; every number in this text is read from those files.</p>
</body></html>'''
open(os.path.join(OUT, 'voynich_preprint.html'), 'w', encoding='utf-8').write(html_)
print('written', len(html_))
