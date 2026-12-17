# Reader 5 · source boundaries and validation

## What a source label means

Reader publishes English Wiktionary text from the pinned Kaikki extracts. Urdu headwords retain their source spelling. A Hindi record needs both a literal Urdu parameter in its Hindi headword template and a matching Urdu-tagged spelling on the same record after bounded normalization. These are two fields from one article, not independent attestations. The popup shows the Devanagari headword and links to the Hindi article. This records what Wiktionary reports. It cannot establish how a spelling is used across Urdu-speaking communities.

No minimum frequency is required. The build skips collisions with Urdu entries and form keys, previous holds, unselected senses of previously reviewed spellings, names and several deferred categories. Form-only and alternative-only Hindi references are excluded. The 4,178 Hindi mappings include 674 multiword spellings. New mappings get exact lookup with spelling normalization. Previously reviewed ones can also use native grammar. No automatic transliterations were added.

Editorial contains AI-assisted originals and edited definitions. The original Hindi wording can also appear in Reader under the source grammatical category if it qualifies. For example, دوران is a noun meaning duration or period in Reader, and Editorial adds a postpositional reading. The earlier sibling sense for بڑا moved out of Reader. غریبی lacked explicit template confirmation for its earlier Hindi mapping. Its edited definition is only in Editorial.

Terminology retains the CLDR notice and concept identifiers. See [the earlier source review](sources-4.md). Source-only here describes the definitions added by this project. Selection, normalization, ranking, grammatical corrections and manual form links still involve editorial judgment. Upstream authorship is not independently verified.

## Shared records

[lexical.py](../lexical.py) models lexemes, senses and grammatical links separately from Yomitan output. [reader5.py](../reader5.py) ingests pinned sources, resolves destinations in each pack, and exports schema-validated Yomitan v3 archives. The legacy builders remain available. Reader 4 is a comparison target only.

Each pack has a local inventory in `reports/reader5/{Reader,Editorial,Terminology}.jsonl`. Sense records contain an entry ID, sense ID, headword, article, source language, original and rendered POS, snapshot or file hash, upstream ID or project line reference, source spelling, mapping method, definition method, gloss, qualifiers, license, source URL where available and review status. Entry IDs identify a spelling and grammatical grouping within an origin. Sense IDs also include the upstream identifier and mapping method. Source edits can change IDs. Form records reference their destination IDs and record the table, normalization or manual annotation that supplied them. Multiple analyses may share one rendered link. The offline index searches senses. Consult JSONL for links and `excluded.json` for logged Hindi screening decisions.

No project license is asserted for original editorial definitions. English Wiktionary adaptations retain CC BY-SA 4.0 obligations. Corpus text and frequencies stay out of the dictionaries. Review [SOURCES.toml](../SOURCES.toml) before any public distribution.

## Imported dictionary results

|Enabled dictionaries|Useful / 109|First / 109|Lemma + POS / 2,119|First / 2,119|
|---|---:|---:|---:|---:|
|Reader 4|108|103|1,169|1,155|
|Reader 5|92|87|1,053|1,039|
|Reader 5 + Terminology|92|87|1,054|1,040|
|All three Reader 5 packs|108|102|1,183|1,169|

The combined packs preserve every Reader 4 gloss-bearing key and form-to-lemma pair, with 3,864 new distinct headwords. A usable group for بڑی still resolves to بڑا but the sibling sense now ranks second behind the sourced group. Across the overlapping 495 inflected triples, Reader 4 and the combined packs both matched 292 with 278 first. All six artificial negatives remained empty.

The 109 regression positives require the surface span, expected lemma, POS and an English cue. Several were used to write now-optional editorial entries. The larger development test checks only lemma and POS. These targeted cases informed development. None of these numbers estimates accuracy for arbitrary reading.

The importer tests separately checked 4,214 Reader, 348 Editorial and 231 Terminology headword or form targets with no misses. This verifies the intended lemma appears somewhere among the full-span results. It does not validate every sense. The archive audit compares each core gloss with its source and checks that each pack resolves its own links.

Packaged Chromium passed 20 Reader hovers, two Terminology hovers, four Editorial hovers and 26 with all enabled. Reader and the combined profile each saved six mock notes, including both words of گیند باز and the original sentence. Transient settings preview frame errors appeared during setup. No live Anki profile or personal browser settings were tested.
