# Data sources
- Voynich transcription (Landini–Stolfi interlinear, Takahashi readings): https://github.com/mzattera/v4j
- 100-language parallel corpus: https://github.com/christos-c/bible-corpus
- Arabic comparison text: Kalila wa Dimna (Ibn al-Muqaffa), OpenITI: https://github.com/OpenITI/0150AH
- Latin comparison texts: Yale Voynich corpora https://github.com/chirila/Voynich-public ; Latin Library https://github.com/cltk/lat_text_latin_library (Apicius, Isidore XVII)
- Page images: Beinecke Rare Book & Manuscript Library, Yale University (digital facsimile of MS 408) — check terms of use before redistribution.
- Fonts (SIL OFL): Amiri, Noto Naskh Arabic, Noto Kufi Arabic, Reem Kufi, EB Garamond (github.com/google/fonts); Fairfax EVA HD (github.com/kreativekorp/voynich-unicode).
- Latin manuscripts with their original line breaks (line test): HTR-United, CREMMA Medieval LAT, ALTO ground truth, 12th–16th c. https://github.com/HTR-United/CREMMA-Medieval-LAT (transcription guidelines: Pinche 2022, HAL hal-03697382). Only the XML files are needed: `git clone --filter=blob:none --sparse ...` then `git sparse-checkout set --no-cone '*.xml'`, into `ext/cremma`.
