# Divine Names Explorer

An interactive study of where and when each divine name is used in Tanakh: ה׳, אלהים, אל, שדי and their compounds, read in the Hebrew original.

**Live version:** https://thebard-ai.github.io/divine-names/

A project of Rabbi David Pardo. The theory under test, the method and the corrections are his. The tagging and the code were built with Claude.

The frame is Rav Mordechai Breuer's שיטת הבחינות. There is no source criticism here. The working rule is that observation comes first: every name is tagged, every claim is turned into a prediction that could fail, and the counts are shown.

## What is covered

| Text | Pesukim | Names |
|---|---|---|
| תורה | 5,853 | 2,300 |
| יהושע to מלכים ב׳ | 4,318 | 1,771 |
| ישעיהו to מלאכי | 4,978 | 2,447 |
| כתובים, apart from דברי הימים | 6,299 | 1,923 |
| דברי הימים | 1,765 | 764 |
| **Total (all of Tanakh)** | **23,213** | **9,205** |

Each name carries: whether it stands in a fixed formula (כה אמר ה׳, נאם ה׳, אני ה׳ and the like), and in נביאים אחרונים the audience of its oracle. It also carries: its form (ה׳, אלהים, ה׳ אלהים, אל שדי and so on), who is speaking (narrator, the divine voice, a prophet in God's name, Israel, outsiders, Adam to Noach), whether it is קודש, חול or disputed, and its grammatical role.

## Views

- **Map**: every name in text order, by parshia (פ/ס), never by chapter.
- **Switch points**: where the name changes inside one parshia.
- **Voices and verbs**: who uses which name, and with which verbs.
- **התגלויות**: each revelation, by person, with the name used.
- **בריתות and ידיעה**: covenants, oaths and "knowing" statements, with the name used.
- **Same phrase, two names**: one head word (ארון, מלאך, רוח, איש) with each name.
- **בחינות side by side**: paired narrative and legal passages in the Torah (including עבד עברי, שמיטה and מועדים), דברי הימים beside שמואל and מלכים, and twin passages (מזמור י״ד and נ״ג, שמואל ב׳ כ״ב and מזמור י״ח, and others).
- **Theory tester**: build your own query and see the result against chance.
- **Claims tested**: thirteen classical and new claims, each run as a falsifiable test: nine on divine-name usage across Tanakh, and four language and method controls (אני and אנכי, אחר and אחרי, Chazal's chronological sums, and midrashic phrase rarity). Results are reported by book and by part of Tanakh.

## Run it

View the explorer locally (no build needed, `site/data.json` and `site/words-0..3.json.gz` are committed):

```sh
cd site && python3 -m http.server 8765
# open http://localhost:8765
```

Rebuild `site/data.json` and the four gzipped word shards from the source texts. This needs Python 3.9 or later and no packages. It takes under a minute, and reproduces every committed data file byte for byte.

```sh
./build.sh
```

## Layout

| Path | What it holds |
|---|---|
| `site/` | The explorer: one HTML page, its metadata file, and four gzipped word shards |
| `pipeline/` | Scripts that turn the source texts into `site/data.json` and `site/words-0..3.json.gz` |
| `pipeline/labels*.py` | The hand work (see below) |
| `pipeline/coding/` | The hand codings behind the claims, with the shuffled lists they were coded from, and the tools used for the hand reading of נביאים אחרונים (`read_list.py`, `add_hand.py`) |
| `explore/` | One-off analysis scripts kept for the record |
| `tests/` | A browser click-through of every view |
| `sources/` | The source texts, unchanged (see [SOURCES.md](SOURCES.md)) |

## How the data is made

1. `parse.py` reads the Hebrew text with a lemma on every word.
2. `groups.py` finds each divine name by lemma and joins compounds (ה׳ אלהי ישראל is one name, not two).
3. `bhsa.py` and `align.py` load the ETCBC database across all thirty-nine books, supplying phrase-level syntax roles (subject, direct object, predicate verb) in every book and narrator-versus-speech clause tags from יהושע on.
4. `speak3.py` works out the speaker, using the hand-labelled speech introductions. In poetry the speaker is set by rule (`labels5.py`): a psalm belongs to the name in its heading.
5. Formulas are found by rule in every book (`slots.py`). In נביאים אחרונים a rule makes the first pass at the voice (`speak6.py`), and then every name outside the formulas and outside narration was read by hand: 1,342 names, of which the reading changed 351 (`labels6.HAND`). A second reader, blind to those labels, then read a random 150 names with full context and agreed on 136 (91%).
6. `build.py` assembles everything, runs the claims (`build_tests.py`) and the synoptic comparison (`synoptic.py`), and writes `site/data.json` plus `site/words-0..3.json.gz`.

## Where the hand work lives

These files are readings of the text, not computed results. They are the part most worth checking and correcting.

| File | Contents |
|---|---|
| `labels.py` | בראשית and שמות א׳–כ׳: speaker of every name, קודש/חול rulings, התגלויות, ברית episodes, paired passages |
| `labels2.py` | שמות כ״א to דברים: speakers by block, then corrected pasuk by pasuk |
| `labels3.py` | יהושע to מלכים ב׳: 466 speech introductions, קודש/חול rulings, התגלויות, ברית and oath rows |
| `labels4.py` | דברי הימים: 106 speech introductions and קודש/חול rulings |
| `labels6.py` | נביאים אחרונים: the audience of each oracle (about 70 ranges), קודש/חול rulings, and the hand reading of all fifteen books (the 351 names where the reading differs from the rule) |
| `labels7.py` | התגלויות (46 scenes; `build.py` adds 88 word-event headings by rule), ברית episodes (136 occurrences, read pasuk by pasuk), and divine vs human oaths (63 oath verbs across 57 pesukim) for נביאים אחרונים and כתובים |
| `coding/t1r_codes.py`, `coding/t13r_codes.py` | Claims 1 and 10 (אני / אנכי) in נביאים אחרונים and כתובים: 857 divine acts and 714 pronouns, coded with the name or pronoun blanked |
| `outsider_addressee.py` | To whom each outsider is speaking when they name God (348 names) |
| `know_ledger.py` | Every וידעו כי אני ה׳ (91): who is to know, and through what |
| `labels5.py` | The rest of כתובים: 101 speech introductions, the rules for poetry, and קודש/חול rulings (Aramaic included) |
| `synoptic.py` (`TWINS`) | The hand list of twin passages |
| `coding/t1*_codes.py` | Each divine act coded as help, harm, judgment or neither. The name was hidden and the order shuffled while coding |
| `coding/t13*_codes.py` | Each אני / אנכי coded by who is speaking to whom |

Rulings on קודש and חול cite their source in a Hebrew note (for example שבועות ל״ה ע״ב, תענית כ״ב ע״ב).

## Known limits

- Narrator versus speech in the Torah is hand-labelled. From יהושע on it comes from the ETCBC clause tags. The two methods agree on 1,596 of 1,603 names where they overlap (בראשית to במדבר).
- Chapter, verse and פ/ס breaks follow the Leningrad Codex as published by the Open Scriptures Hebrew Bible. The פ/ס breaks differ in a few places from the Rambam's list.
- In נביאים אחרונים the split between a prophet speaking in God's name and in his own voice was read from a few words of context around each name. The blind check suggests about one name in ten marked as the prophet's own voice is arguable as God's "I".
- Past מלכים ב׳, התגלויות lists 46 scenes chosen by hand and 88 "ויהי דבר ה׳ אל…" headings added by rule. The hand codings for Claims 1, 2 and 10 in נביאים אחרונים and כתובים were done by one reader. A blind second reader coded a random 150 of the 857 acts (`coding/t1r_blind.py`, `coding/t1r_blind_codes.py`) and agreed on 134 (89%, kappa 0.86), all 100 occurrences of וה׳ across Tanakh (`coding/c2_blind.py`, `coding/c2_blind_codes.py`) and agreed on 91 (91%, kappa 0.88), and a random 150 of the 714 pronouns in נביאים אחרונים and כתובים (`coding/t13r_blind.py`, `coding/t13r_blind_codes.py`) and agreed on 141 (94%, kappa 0.91).
- In "Claims tested", eight of the nine divine-name claims (Claims 1 to 6, 8 and 9) and two controls (Controls 10 and 11), as well as בריתות and oaths (שבע) in "בריתות and ידיעה", cover all thirty-nine books of Tanakh directly; Claim 7 tests prophetic speech inside נביאים אחרונים, Control 12 checks Chazal's Torah chronology, Control 13 checks midrashic echoes across Tanakh, and the hand-picked ידע ledger stops at מלכים ב׳ (paired with the 39-book וידעו כי אני ה׳ ledger).
- תהלים has no פ/ס breaks in this edition, so each psalm is one unit.
- Titles used as metaphors in תהלים (צור, מגן, רועה, מלך) are not counted as names.
- איוב and his companions are classed as outsiders, and רות with Israel. Both are judgment calls; see the notes in `labels5.py`.
- The first-person memoirs of עזרא, נחמיה and דניאל count as narration.
- The synoptic pairing of דברי הימים with שמואל and מלכים is by rule (shared vocabulary), not by hand.

## Tests

```sh
cd site && python3 -m http.server 8765 &
npm install playwright && npx playwright install chromium
node tests/click_through.js      # prints "errors: []" when every view renders
```

## Sources and licences

The source texts belong to their publishers and keep their own licences. See [SOURCES.md](SOURCES.md).

Because the narrator and speech tags and the clause syntax roles come from the ETCBC database (CC BY-NC 4.0), `site/data.json` and `site/words-0..3.json.gz` may not be used commercially.
