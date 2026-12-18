# Milestone 12 · Source review and search

## Choose a setup

Open `artifacts/Lafz.html` again to load the new offline build. New sessions start with Editorial off. A saved preference can re-enable it. The web preview excludes that pack entirely.

For Yomitan, disable Reader 5, Editorial 5 and the first Urdu table supplement before upgrading. The existing combined Hindi and Urdu extension works unchanged. Use [try6.html](../try6.html) with the Urdu profile.

|What you want|Archives under artifacts|
|---|---|
|Core dictionary without AI-authored definitions|Urdu-Reader-6.zip|
|Additional English table matches|english/Urdu-Table-Supplement-2.zip|
|Optional AI-assisted definitions|Urdu-Editorial-6.zip|
|Selected noncommercial concepts|community/Urdu-Selected-Concepts-1.zip|
|Smaller AI layer when using those concepts|community/Urdu-Editorial-Community-6.zip|

Pick at most one Editorial pack. The selected concepts also occur in the full Urdu Concepts dictionary. Choose one of those two to avoid duplicates. Terminology 5, Hindi Reader 1 and the English lookup archives are unchanged. The community files are local study previews. Keep them out of any commercial or ad-supported deployment.

## What changed

Of 296 editorial records, 94 across 93 spellings were retired. They include 66 originals and 28 adaptations. This is an AI-assisted review of existing source evidence, pending human review. A replacement covers the principal sense. It may use a shorter gloss, omit an explanatory example or retain a source's narrower scope.

|Evidence used|Retired records|
|---|---:|
|Existing Reader glosses alone|36|
|English translation tables alone|54|
|Both|3|
|Additional explicitly mapped Hindi entry|1|

All four routes use English Wiktionary via Kaikki. A second view of Wiktionary does not count as independent lexicography. Reader 6 preserves every Reader 5 source record and adds 64 table rows and one Hindi sense. This brings Reader to 23,395 records and 12,153 headwords, a gain of 51 headwords within the core. The spellings were already in optional content. The spelling وزیر اعلیٰ links to وزیر اعلی. The revised supplement removes 51 duplicate translation rows and retains 4,982 spellings including additional senses for shared words.

- Police now links to the English police article with its law enforcement caption. English captions describe the source sense. They are not newly authored Urdu definitions.
- For خطاب the explicit Hindi mapping supports rank or title. The speech sense remains in Editorial.
- The adjective آن لائن has source evidence. The independent adverbial use remains in Editorial.
- The table entry for کوچ describes a shield. The optional concept selection uses a sports trainer concept, excluding carriage and railcar.

The [decision ledger](../lexicon/replacements.tsv) checks the full original record, linked source evidence and normalized spelling. The local `reports/reader6/audit.tsv` places each former AI gloss alongside the decision, source text and links. The remaining 202 records include 27 partial matches, 14 different uses and 161 without a match in the main comparison. These categories describe the reviewed inputs only. All remaining definitions carry AI labels. Project form links, source selection and grammatical assignments include editorial decisions.

## Search

Latin input searches English only, including suggestions and example translations. Urdu and Devanagari input search native text. Readings are still visible. With Urdu selected, **main** finds مکھیہ through the Hindi article's explicit Urdu spelling and English gloss. The pinned English table supplies Hindi for this adjective. No everyday Urdu equivalent is inferred. Incidental mentions such as “main road” are collapsed when stronger results exist.

English table groups place proper names later. Within each sense and language, usage labels demote rare or dated translations. A matching Reader gloss and then the number of distinct Wiktionary example sentences containing the spelling break ties. Counts concern exact tokens, favor single words and can mix homographs. They are not population frequencies. “Same gloss” links use spelling, language, part of speech and an English gloss component. They do not establish sense identity. Reverse results retain full glosses. Use the Sources panel to disable tables, including their native lookup links.

The Milestone 11 coverage explorer retains its original baseline and adds filters for marked variants and multiple English headwords. These are screening aids. Unlabelled variants and names can remain.

## Independent comparisons

Open `artifacts/community/Compare.html` to inspect 3,408 Urdu and 9,385 Hindi pairs matching an English table and a linked IndoWordNet concept or FreeDict translation. Matching requires the same normalized target and exact English label. The 3,617 Hindi pairs with FreeDict evidence can overlap concept matches. Captions and concept descriptions stay separate.

For the remaining 202 records, exact label matching found 53 candidates. The [community review](../lexicon/community-review.tsv) selects 27 concept records for 26 of those. Selected Concepts keeps their original WordNet labels, definitions and identifiers. Its paired Editorial subset has 176 AI-assisted records. Neither contributes definitions to the main build. Inspect `artifacts/community/Editorial-candidates.tsv` for selected and held matches. See the [source notes](lafz.md) and archive notices for terms.

## Platts pilot

Run `python3 platts.py` with Poppler installed. The [1884 facsimile](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) is pinned by SHA-256 in the manifest. Printed page 7 is page 21 of part 1. The local pilot pairs 19 selected excerpts with crops, including three entries written اپ and two written آپ. Search `artifacts/Platts.html` by spelling, reading or English text.

AI-assisted transcription can misread historical letterforms. Check Urdu, Devanagari, Romanization, punctuation, boundaries and meanings before use. Excerpts omit portions of entries. Prefix labels are descriptive. No DSAL text was used. The facsimile, draft TSV and generated pages stay local. A fresh checkout creates a blank `raw/platts-pilot.tsv` aligned with the crops. Preserve the working TSV when moving machines. A human second pass and scan terms review are pending.

## Reproduce

Follow [the baseline setup](../README.md) and [English setup](english.md) including companion archives. The optional comparison needs the community concept and FreeDict inputs. Keep previously pinned snapshots. Run the following in the project directory with the Playwright browser path configured.

```sh
python3 reader6.py
python3 check6.py
python3 english_coverage.py
python3 frequency.py  # see Milestone 13 for Python dependencies and corpus inputs
python3 website.py
python3 check_companions.py
python3 check_english.py
python3 concordance.py
python3 platts.py
node website-test.cjs
node browser.cjs artifacts/chrome-hindi-test --v6=Reader
node browser.cjs artifacts/chrome-hindi-test --v6=all
node browser.cjs artifacts/chrome-hindi-test --v6=community
```

The optional `node website-test.cjs --review` also requires the study files from [Milestone 13](milestone13.md). Browser runs use disposable profiles and mock Anki. Nothing is published by these scripts.
