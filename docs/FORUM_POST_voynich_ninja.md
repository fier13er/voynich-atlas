**Title:** Blind-tested tools, preregistered decoding, and a hand-cipher challenge (preprint + code)

Hello all,

I am Al-Hussain bin Ali Al-Makki. I have just published a preprint of the computational part of my book on the manuscript,
with all code and result files.

**What it does**
- It tests one set of statistical tools on texts with a known answer before applying them to the manuscript. In a blind test,
  the tools named the writing system of 19 of 20 synthetic manuscripts in six systems.
- It compares every result with a meaningless text generated from Voynich statistics, and replicates it on the Takahashi and
  ZL transcriptions.
- It reports every negative result with the smallest effect the test could have detected.

**Results that may interest the forum**
- The glyph link across a line break almost vanishes: 0.0017 bits, against 0.173 within lines. In 21 CREMMA Latin manuscripts
  with their original line breaks, the link does not drop.
- Real abbreviated Latin (CREMMA) has higher conditional glyph entropy than plain Latin, the opposite of Voynich.
- A homophonic cipher a clerk could run with paper tables reproduces many measures, but not the vocabulary differences between
  sections. Two preregistered variants fail as well: one table per section, and two plaintext languages.
- A homophone-table solver breaks its own simplified control (99% of words) but not the full-scale cipher. So its failure on
  Voynich does not rule that cipher out.
- Plant-name anchors from pages whose drawing matches the proposed plant: one key matches no more first words than chance.

**The challenge**
- `results/challenge_ciphertext.txt` contains 3,771 cipher words made with the hand cipher of the preprint.
- The plaintext is 1,000 words of a public-domain Latin text written before 1600, and used nowhere else in the book.
- The file header carries SHA-256(salt + "\n" + plaintext), so any proposed plaintext can be checked.
- If you break it, we learn that this class of cipher is breakable today. If nobody does, failing to break Voynich is not
  evidence against this class.

Preprint: [Zenodo link]   Code and data: https://github.com/fier13er/voynich-atlas

Criticism is welcome, especially on the controls.


## Update: new results (December 2026)

1. **Zodiac labels change where the drawings change.** On the barrel signs (Pisces, Aries, Taurus) most figure labels begin ot-; from Gemini on,
   ok-. Among labels beginning ok-/ot-, ok- is 29% before and 66% after (permutation p = 0.0001).
   Gemini is the best of the eleven possible cut points, a step there beats a gradual drift, a step this strong anywhere is rare by chance
   (p = 0.0002), and the circular texts on the same pages do not change (p = 0.41).
   Either the labels were written in a separate sitting whose habit changed exactly where the drawing changed, or they describe the figures.
   A figure-by-figure test needs high-resolution images; anyone with them can run `code/zodiac_labels.py`.
2. **Bifolia are units of scribe and language** (Currier's observation, now with vocabulary): conjugate leaves share language and scribe in
   all 34 pairs, binding neighbours from different bifolia in 71%; vocabulary is closer for conjugate leaves, most clearly in the
   herbal section (p = 0.0001), which bears on Layfield and Davis's singulion hypothesis.
3. **Plant drawings combine their parts more freely than real plants**: root type predicts nothing above it in the drawings, while it predicts
   leaf, flower and arrangement in 168 real medicinal plants (noise caveats in the paper).
4. **Negative**: no glyph-to-letter key makes the Latin or Italian names of 87 preferred plant identifications appear in their own pages on
   held-out pages. Total decoding attempts so far: 4,512, none passing Bonferroni.

Questions welcome; every number can be regenerated from the repository (DOI 10.5281/zenodo.24746123).
