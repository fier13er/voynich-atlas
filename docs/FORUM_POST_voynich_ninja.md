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
