# Sources and licences

The files under `sources/` are copied unchanged from the projects below. They are included so the build runs without downloads.

## Hebrew text with lemmas: `sources/tanakh/`

- **What:** all 39 books of Tanakh in OSIS XML, the Westminster Leningrad Codex with a lemma and a morphology code on every word, and the פ/ס markers.
- **From:** Open Scriptures Hebrew Bible, https://github.com/openscriptures/morphhb (the `wlc` folder)
- **Licence:** the text of the Westminster Leningrad Codex is in the public domain. The lemma and morphology data are licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Credit:** the Open Scriptures Hebrew Bible Project.

## Lexicon: `sources/lex/HebrewStrong.xml`

- **What:** Strong's Hebrew dictionary, used for the head word of each lemma.
- **From:** Open Scriptures Hebrew Lexicon, https://github.com/openscriptures/HebrewLexicon
- **Licence:** the file is released under CC BY 4.0. The text of Strong's dictionary is in the public domain.

## Clause tags: `sources/bhsa/`

- **What:** eleven feature files from the BHSA (Biblia Hebraica Stuttgartensia Amstelodamensis), version 2021, in Text-Fabric format: `otype`, `oslots`, `book`, `chapter`, `verse`, `g_cons`, `lex`, `sp`, `function`, `typ`, `txt`. Across all 39 books `function` and `sp` supply phrase-level grammatical roles (subject, direct object, predicate verb), and `txt` marks each clause as narration, speech or discourse.
- **From:** Eep Talstra Centre for Bible and Computer (ETCBC), Vrije Universiteit Amsterdam, https://github.com/ETCBC/bhsa
- **Licence:** Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0). **Non-commercial use only.**
- **Credit:** Eep Talstra Centre for Bible and Computer. Encoders: Constantijn Sikkel, Ulrik Petersen and Dirk Roorda.

## What this means for this repository

- `site/data.json` and `site/words-0..3.json.gz` are built from all three sources. Their narrator and speech tags for יהושע to דברי הימים, and their grammatical roles across all 39 books, come from the BHSA, so the non-commercial condition applies to those files as well.
- The scripts, the hand labels and the page are original to this project. No licence has been chosen for them yet.
