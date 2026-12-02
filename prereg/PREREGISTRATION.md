# Preregistration: anchor-based decoding and image tests (written before any of these runs)

Author: Al-Hussain bin Ali Al-Makki. Written 2 December 2026, before running the tests below.
The SHA-256 of this file is printed in the book (chapter 15) and kept in the git history of the package,
so it can be checked that criteria were not changed after the results were seen.

## General rules
- Every key, table or model is fitted on one half of the material only (odd folios when a split is needed) and frozen.
- It is then scored on the other half, on the meaningless Voynich-like text (`fake_texts.json`, "Markov gibberish"),
  and on the other half with its words shuffled.
- Every test is counted. The book reports the total number of attempts and corrects significance by Bonferroni
  over all attempts in this file (alpha = 0.05 / number of attempts).
- A result that fails its criterion is reported as a negative result together with the smallest effect the test could detect.
- Nothing is called a "solution" in the book, even if a criterion is met; it is reported as a candidate for independent review.

## D1. Plant-name anchors
- Anchor pages: herbal pages whose trait-based top three candidates (image coding, test I2) include the plant proposed
  earlier in the literature (voynich.nu compilation). The anchors are fixed by the coding, before any decoding is run.
- For each anchor the candidate names are the Latin and the Italian names of that plant (two to six spellings).
- Key: every Voynich glyph (EVA, with ch, sh, cth, ckh, cph, cfh as single glyphs) maps to exactly one letter; several glyphs may
  share a letter; no nulls. A page's first word "matches" if its decoding equals the first n letters of one of its names
  (n = number of glyphs, n >= 4).
- Statistic: the largest number of anchors that one key can match at the same time (exact search).
- Null: the same search after shuffling the names among the anchor pages (500 shuffles).
- Success: observed statistic above the 99th percentile of the null AND the key found on half of the anchors matches at least
  one anchor of the other half that the shuffled null matches in fewer than 5% of shuffles. Languages: Latin, Italian.

## D2. Pharmacy labels linked to plant pages
- Each small plant in the pharmacy pages is matched to a plant page by image similarity only (test I3), with no use of the text.
- Statistic: share of matched labels that occur in the text of their matched plant page.
- Null: the same share with the matches shuffled among plant pages (5,000 shuffles).
- Success: p < 0.05 after Bonferroni. Power: the smallest share of planted label-in-page links detected in 90% of 40 simulations.

## D3. The hand cipher's one failure (section differences)
- Variant A: one homophone table per section. Variant B: the same table, but the two sections are written in two languages
  (Latin plants, Italian cookery).
- Success: the between/within divergence ratio of the two cipher "sections" reaches the lowest Voynich pair (1.23), with
  chunks of 1,500 words, 40 draws. Reported with every other measure of chapter 15 for the same variant.

## D4. More languages for the homophone-table search
- Hebrew (Mishneh Torah and Genesis, unvocalised), Arabic, Greek (Byzantine text), Czech (1613 Bible).
- Same program and settings as chapter 15 (4-letter model, Gibbs sweeps, 80 sweeps, 3 restarts, one or two letters per word).
- Success: coverage of the held-out half above both the meaningless text and the shuffled letters by at least 2 points AND at
  least 25% (half the ceiling of real Latin).

## I1. Colour
- Pixels classed as blue, green, red and brown paint. Test: does the palette differ between scribes inside one section more
  than between pages of one scribe (permutation of scribe labels inside the section, 5,000 shuffles)?

## I2. Plant traits
- Root, stem, leaf arrangement, leaf shape and margin, flower type, colours, fruit, coded by eye from the images.
- A second, blind coding of a random 25% of pages, in a different order, gives the agreement (Cohen's kappa) per trait.
- Each page is scored against a table of medicinal plants known in Europe and the Mediterranean in the 15th century; the top
  three candidates and their scores are reported.
- Test: do pages with the same top family share more words than chance? Same statistic and null as chapter 5; with power.

## I4. Numbers in the diagrams
- Hypotheses: 28 (lunar mansions), 36 (decans), 12 (signs), 7 (planets), 4 (elements).
- Counts of rings, rays, stars, sectors and labels per diagram. A hypothesis is supported only if a count equals the number in
  more diagrams than expected from the distribution of counts across all diagrams (exact binomial, Bonferroni over 5 numbers).
- Zodiac "one figure per day": figures per sign compared with 30 (and with the days of each month).
