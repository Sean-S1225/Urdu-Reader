# Milestone 11 · English lookup and sentence search

Open the regenerated `artifacts/Lafz.html` or `artifacts/Lafz-web-preview.html` file offline. Reload a previously open tab. Both versions contain the English Wiktionary tables. Neither website includes FreeDict or IndoWordNet. The optional Editorial collection remains off by default and is available only in the local edition.

## How to read a result

- Try **water**. The first section shows what English Wiktionary lists for each English part of speech and sense caption. Click a translation to look it up. A word without its own Reader entry still shows the English articles that list it.
- **Matching definitions** and **Related definitions** search the English wording of existing entries. Exact glosses rank first, followed by comma or semicolon separated equivalents, qualified equivalents, shorter phrases and longer descriptions. The full gloss and source remain visible. A mention in a description does not establish a translation.
- Try **main**. Latin input searches English only in [Milestone 12](reader6.md). Select Urdu or Hindi for a single target language. The search uses exact English headwords and whole words in glosses. It does not generate translations or infer missing senses. The Sources switch can hide English tables while keeping reverse gloss search.
- In Sentences, try **आम**, then **"आम का दाम"**. Choose Words and forms, Exact word or phrase, or Partial text. Quotation marks force the exact mode. Search highlights come from the displayed strings. The original entry credit appears below each example. Dictionary pages still use source emphasis. Romanization remains available for display.
- Search **خیال** to see inflected examples. Examples of the source headword rank ahead of incidental matches. Partial matches are opt-in. Phrase matching normalizes whitespace and script variants. The form expansion covers recorded single-token inflections.

Open `artifacts/English-coverage.html` to inspect the additions by language, filter to single words, hide English name records, and follow links to Lafz and the original English entries. Keep this file next to Lafz.html.

For Reader 6 use Urdu-Table-Supplement-2.zip. The counts and original archives below describe Milestone 11.

## Measuring additional coverage

The [Kaikki English extract](https://kaikki.org/dictionary/English/index.html) contained 1,499,161 English records in 3,431,211,190 bytes. We retained 51,960 Hindi and Urdu translation records, including 45,956 nested in senses and 6,004 at entry level. We use the translation's own caption, preserving qualifiers and readings. The extraction's automatic sense association does not supply a new meaning. The normalized and deduplicated index contains 51,246 links from 19,425 distinct English headword strings. Blank targets, inconsistent language labels and strings outside the target script pattern are excluded. Some entries lack a sense caption. Individual translations have not been independently reviewed.

|Measure|Urdu|Hindi|
|---|---:|---:|
|Translation links after filtering|13,801|37,445|
|English headwords with at least one translation|7,679|18,627|
|Distinct normalized target spellings|10,320|24,276|
|Absent from the raw language article titles|5,948|11,336|
|Absent from Reader headwords|5,144|11,792|
|Absent from Reader keys including form links|5,059|11,283|
|Already resolved through native full-word lookup among those missing keys|6|6|
|Remaining project holds|30|0|
|**Keys shipped in the supplement**|**5,023**|**11,277**|
|Single tokens excluding hyphenated spellings|2,674|7,862|
|Single tokens with at least one English POS other than name|1,898|5,369|
|Supplement keys absent from all earlier compared packs|3,865|9,133|

The baselines are Urdu Reader 5 and Hindi Reader 1. Normalization also strips Urdu U+0658 and U+0670 for comparisons. The native translator was tested with each Reader alone, then again with its supplement. The last row compares normalized key sets including Extended, Urdu Terminology and Editorial, the Hindi FreeDict reverse index, and the corresponding noncommercial concept packs. It does not re-run grammar across that combined installation. The noncommercial comparison is diagnostic only. The web dictionary uses source table rows independently of Yomitan supplement exclusions. Existing headwords can gain additional senses even when they contribute zero new keys.

### Practical limits

Examples previously absent from the core search keys include رپورٹ (report), سرکاری (official), برقیات (electronics), विश्वकोष (encyclopedia) and आपराधिक (criminal, adjective). Some entries replace the need for an AI-assisted gloss for that sense. For example, the English article for police lists پولیس. This does not convert an existing editorial entry into a sourced definition.

Matching normalized surfaces in the prior development splits gave 407 of 13,537 eligible Urdu token occurrences and 368 of 32,131 Hindi occurrences for the supplements. Of those matches 120 and 164 respectively were proper nouns. After excluding keys in all earlier options, 110 Urdu and 177 Hindi occurrences remained. These figures measure spelling overlap only. For example سی appears as the programming language C and والی as governor. Neither meaning necessarily applies in a given passage. Diagnostics exclude punctuation, symbols, numbers and X. The dev sets are small and not representative of general usage.

## Optional Yomitan archives

Import ZIPs directly from `artifacts/english/` unless otherwise specified. Use only the language profile specified. The first two English dictionaries can be installed together. Keep the Reader above its supplement. Other optional dictionaries may supply overlapping results.

|Profile|Archive|Distinct searchable strings|
|---|---|---:|
|English|English-Urdu-Tables-1.zip|7,679|
|English|English-Hindi-Tables-1.zip|18,627|
|Urdu|Urdu-Table-Supplement-1.zip|5,023|
|Hindi|Hindi-Table-Supplement-1.zip|11,277|
|English|English-Hindi-FreeDict-1.zip|17,201|
|English|../community/English-Urdu-Concepts-1.zip|21,398|
|English|../community/English-Hindi-Concepts-1.zip|21,360|

All archives are local previews. [English Wiktionary](https://en.wiktionary.org/wiki/Wiktionary:Copyrights) text via Kaikki / Wiktextract uses CC BY-SA 4.0. Results link to source articles and the archives include attribution. FreeDict 1.6 retains the original English direction, groups translations by TEI sense and includes only script-compatible targets. The source header and GPL notice are included. The separate noncommercial IndoWordNet indexes use each English synonym from the [previously verified concept links](lafz.md), retaining the English gloss, concept IDs and notices. A concept may have several possible synonyms. The counts overlap across archives.

## Reproduction and tests

Follow [the existing setup](lafz.md) first, including the original companion ZIPs and the adjacent Yomitan checkout. The English extract is streamed once unless the filtered file is already cached. The optional argument to extract_english.py is a local uncompressed English JSONL path. Hash changes require review. Run from the repository root.

```sh
python3 extract_english.py
python3 english.py
python3 english_extras.py
python3 reader6.py
python3 check6.py
python3 frequency.py  # see Milestone 13 for Python dependencies and corpus inputs
python3 website.py
python3 english_coverage.py
python3 check_english.py
python3 check_companions.py
node website-test.cjs
node browser.cjs artifacts/chrome-hindi-test --en
node browser.cjs artifacts/chrome-hindi-test --supplement
node browser.cjs artifacts/chrome-hindi-test --supplement --hi
```

See [the browser checks](../english.html). All seven archives were schema validated and imported in isolated Chromium profiles. Tests included the English mango popup with both scripts and a mock Anki export. Setup logged transient CSS and network warnings in the isolated environment. No personal Anki data was used. The coverage output, native exclusions and per-spelling candidate records are local under `reports/english/`. The two additional JSONL lists are before native and hold exclusions. The final supplement keys are in queries.json.
