# Independent reproduction brief

This brief is for a programmer who has **not** seen the code of this repository. Please rebuild the five results below from the
description alone, with your own code, then compare your numbers with ours (listed at the end, sealed in `results/`).
Report every difference, including the ones you think are trivial; a result that an independent team reproduces is worth far
more than one that nobody has rebuilt.

## Data
- Takahashi transcription, EVA alphabet, IVTFF interlinear file version 1.5 (`data/Interlinear_ivtff_1.5.txt`), lines whose
  locus ends in `;H>`. Paragraph text only (locus type `P`), labels excluded.
- Zandbergen-Landini transcription ZL 3b (IVTFF 2.0) for replication.
- Glyphs: EVA characters, with `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` counted as single glyphs. Words are separated by `.` or `,`.
- Remove `{...}`, `<...>`, and the characters `! % *`; keep only words made of the letters a-z.

## Result 1: lines as units
For every pair of consecutive words inside a line, take (last glyph of the first word, first glyph of the second). For every pair
of consecutive lines inside a paragraph, take (last glyph of the last word of line 1, first glyph of the first word of line 2).
Draw as many within-line pairs at random as there are across-line pairs. Mutual information in bits, minus the mean mutual
information after shuffling the second element 20 times. Report both numbers.

## Result 2: twelve slots
Assign each glyph type one of twelve slots (integers 0-11). A word "fits" if the slots of its glyphs never decrease.
Maximise the share of word types that fit, by simulated annealing over the assignment (moves: change one glyph's slot).
Report the best share.

## Result 3: section vocabulary inside one language
Using the $I (section) and $L (Currier language) variables of the ZL page headers, take Currier B pages only. Classify each page's
section from its words with naive Bayes (add-one smoothing), training on all pages of the other quires ($Q) and testing on the
pages of the quire left out, for every quire. Report the pooled accuracy and the accuracy of always guessing the commonest section.

## Result 4: a frozen key does not read the other half
Pick any decoding method you like (substitution, homophonic, verbose). Fit it on the odd folios only. Freeze it. Decode
(a) the even folios, (b) a meaningless text generated from Voynich word-length and glyph-bigram statistics of the odd folios,
(c) the even folios with their glyphs shuffled inside each word. Score each decoding as the share of letters that can be segmented
into dictionary words of four or more letters. The question is only whether (a) beats (b) and (c).

## Result 5: blind identification
Generate texts with known systems (at least: letter substitution of a natural language, a verbose table cipher, gibberish from a letter
model, a syllabary). Give them random code names, shuffle them, and classify them with conditional glyph entropy, word length,
vocabulary growth, top-ten word share, information in word order, position-bound glyph share, the line link of Result 1, hapax share
and the slope of the frequency curve, using reference texts from different sources. Report how many you identify.

## Our numbers
They are in `results/tests3.json` (Result 1), `results/tests6.json` (Result 2), `results/tests8.json` (Result 3, key
`T2.lqo_language_B_only`), `results/lab.json`, `results/lab2.json` and `results/lab3_*.json` (Result 4), `results/blind.json` (Result 5).
Please look at them only after you have your own.
