# Technical discovery and source decisions

## Checkouts inspected on 16 December 2026

|Repository|Revision|
|---|---|
|[Yomitan master](https://github.com/yomidevs/yomitan)|93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b|
|Local prototype/urdu|81003575bc58d0b5f29e9641795845b258ac827a|
|[Wiktionary to Yomitan](https://github.com/yomidevs/wiktionary-to-yomitan)|752e382ae24a46041405927ad4fbaf81c7169539|
|[Yomitan Import](https://github.com/yomidevs/yomitan-import)|d2d4722ed2a22086be4dad214711012112a66706|
|[Read Urdu](https://github.com/rohan-c0de/ReadUrdu-Devanagari-English)|4cbf70802a9ad39d14318178f489447c6af3899f|
|[Urdu UDTB](https://github.com/UniversalDependencies/UD_Urdu-UDTB)|f2a5fc0980bb2d6bfd2e152d5a04953addec3881|
|[Apertium Urdu](https://github.com/apertium/apertium-urd)|8d83e85d124c20697d1a44f0089a93fe34777c5a|
|[UniMorph Urdu](https://github.com/unimorph/urd)|17b2fb34fac79ba7bc4b90f8e10e6a25bac3d396|

Downloaded WTY revision 2026.12.13 and Kaikki Urdu JSONL are independently pinned in ../SOURCES.toml. The [Kaikki overview](https://kaikki.org/dictionary/Urdu/) reports an October 1 dump extracted October 30. Hashes identify the actual inputs. Different extraction snapshots and filtering confound attribution of lexical gains.

## Yomitan

No Urdu descriptor, processor or transform in upstream master. A media label is unrelated. [WTY issue 277](https://github.com/yomidevs/wiktionary-to-yomitan/issues/277) closed as completed for the generator. Organization issue search and web searches for discussions, PRs and forks surfaced no competing native implementation. This cannot exclude private or unindexed work. [Arabic transforms #1958](https://github.com/yomidevs/yomitan/pull/1958) and [preprocessors #2321](https://github.com/yomidevs/yomitan/pull/2321) address distinct stages.

- Follow CONTRIBUTING.md and docs/development/language-features.md. The Dutch example, current Ukrainian and Vietnamese registrations demonstrate descriptor/type pairing. The executable JS uses a string array processor API, unlike the older options example in the guide. The prototype registers ur / urd and پڑھنا in ext/js/language/language-descriptors.js and types/ext/language-descriptors.d.ts. languages.js defaults lookup eligibility to true. No hardcoded profile, recommendation, CSS or global Arabic change. Dictionary sourceLanguage is metadata. Use Any / Unknown (xxx) as a neutral control.
- ext/js/language/translator.js takes progressively shorter source spans. Word resolution uses a Unicode letter/number boundary regex, so combining marks deserve DOM testing. Each span undergoes replacements, preprocessing, language transformations and postprocessing. Equal variant strings coalesce in maps, unique queries are batched. MAX_PROCESS_VARIANTS is 4096 per processor result, not a global chain limit. language-transformer.js chains matching input/output bitsets, rejecting repeats of the same transform, rule index and input in the trace. Unbounded growth still needs rule design tests.
- Arabic uses multiple processors and explicit prefix and verb conditions. Its mark list includes hamza and maddah. Urdu keeps those, ی/ے, ہ/ھ and ن/ں distinct. The new single processor returns the original plus at most one projection. It expands Arabic presentation forms only, strips common vowel marks, tatweel and selected formatting characters, composes NFC and maps ك ي ه to ک ی ہ. Heh mapping and joiner removal need review in Arabic quotations or mixed text. No generic Arabic transforms run for Urdu.
- Format 3 positions are headword, reading, definition tags, grammar rules, score, glossary, sequence, term tags. Nested [target, labels] glossary elements trigger a second literal lookup when useDeinflections is enabled. The source string is preserved. Array definitions are then removed. Broken links can therefore yield an empty result. An algorithmic condition of zero permits any entry. With POS filtering, nonzero conditions need an overlapping entry mask. Empty grammar cannot satisfy those restrictions. Dictionary links reset conditions to zero, so even a POS-verified destination can surface homographs.
- Sorting considers primary reading, longest original match, shortest processing chain, shortest inflection chain, exact count, frequency, dictionary priority, score and textual tie breaks. A valid direct reading can outrank an intended linked lemma. Keep both. text-scanner.js uses originalTextLength before extractSentence. anki-note-data-creator.js exposes rawSource, transformed source and expression separately, slicing cloze from original context. Tests cover note data for plain and vocalized کتابوں. Browser bidi, DOM selection, template rendering and AnkiConnect remain manual checks. No Urdu-specific popup direction handling was found. The local report isolates RTL spans.
- WTY src/lang.rs registers Ur. src/dict/main/ir/mod.rs gives Ar and Fa special canonical and mark handling. src/dict/rules/valid.rs lists Arabic rules such as n, v, pv and iv. No matching Urdu scheme found. Propose n, v, adj in field four, separately from displayed tags. Reader emits these on 7,328 records. No native productive rules yet consume them. Yomitan Import primarily addresses established formats such as JMdict, SQLite and EPWING. Direct JSONL to version 3 is simpler here.

## Data audit

|Metric|WTY|Reader|
|---|---:|---:|
|Rows / distinct search keys|55,171 / 52,465|58,922 / 57,539|
|Gloss-bearing rows / distinct keys|8,842 / 7,691|9,100 / 7,927|
|Form rows / individual links|46,329 / 57,258|49,822 / 50,157|
|Links with exact gloss-bearing destination|53,923|50,157|
|Noun / verb / adjective rows|5,189 / 504 / 1,415|5,387 / 509 / 1,432|
|Name / pronoun / adverb rows|1,010 / 39 / 277|1,043 / 45 / 280|
|Multiword gloss rows / multiword form rows|1,310 / 26,062|1,337 / 36,452|

Counts include alternate and residual form glosses. They are not verified unique lemmas. Surface variants can duplicate one inflection. All WTY reading, grammar and term-tag fields were empty. POS and gender appear in definition tags. Structured panels include vocalization and romanization, etymology, ordered senses and backlinks. 8,794 gloss rows contain Grammar-content and 637 contain example-sentence. Pronunciation is not a reliable search field. Some glosses only point elsewhere. کتابوں links to کِتاب while the headword is کتاب. Applying the prototype key projection to all WTY targets gives 55,400 exact destinations, still short of 57,258. Preserve working links first.

Reader uses 10,507 source articles. It keeps separate POS and gloss lists, gender, canonical spelling, first romanization and a contributor-history route via each article. Identical rendered articles are deduplicated. Pure pointers with resolved targets become links. Headings are plain glossary lines, which may appear in Anki glossaries. The compact conversion omits examples, audio, etymologies and some alternate spellings. Table tags can be noisy and links can be linguistically wrong despite referential integrity. No translation service is used.

## Other sources

- Read Urdu's July 4 snapshot contains 56,616 final keys. data/curated.json and curated_core.json contain 583 and 399 rows. sources/platts.jsonl has 56,103 lines and names.json has 15,492 candidates. DICTIONARY_ROADMAP.md reports 6,450 Urdu, 30,627 Platts, 2,652 Hindi and 11,930 name additions. The arithmetic leaves 3,975 new keys for forms if all counts are additive. Its approximate 6,500 figure may include appended notes. Exact per-sense counts cannot be reconstructed from the flattened triples alone.
- scripts/build_dictionary.py prioritizes curated items, Urdu with Hindi spelling, historical supplements, Hindi gaps, names and form notes. parse_platts.py trims glosses. background.js strips marks and punctuation, folds hamza and other letters and tries suffix alternatives. tests cover lookup, coverage and resilience. scripts/coverage_report.py measures Leipzig frequency hits, without sense verification. Samples include a useful curated book gloss, a solar-only کورونا, and administrative geography. In the apparent Hindi insertion range تیلگو references Devanagari and ریستراں needs spelling review. Source assignments by position are tentative. Human review is needed before accepting Hindi-derived forms. No evidence supports treating every generated spelling as native vocabulary.
- MIT code does not resolve the composite data claim. [DSAL Platts](https://dsal.uchicago.edu/dictionaries/platts/) links [BY-NC-ND 2.0](https://creativecommons.org/licenses/by-nc-nd/2.0/). The 1884 original is a promising US public-domain candidate. Its digitization requires a separate assessment. Historical senses and compounds would suit an independent dictionary. No Read Urdu or DSAL records were compiled. [Qureshi](https://dsal.uchicago.edu/dictionaries/qureshi/) states 1971 copyright. Excluded.
- GoldenDict archive contains a gzip-compatible UTF-16 DSL and forum note. 24,578 non-indented head lines, 24,575 unique after trimming. Sampled entries have abbreviated POS and terse English equivalents, including duplicated forms distinguished by whitespace. The note claims 27,000 words and educational use. No verified adaptation grant. No converter needed to inspect.
- [Lughat](https://lughat.danixsoft.com/sources/) also credits Wiktionary via Kaikki. [Feham](https://github.com/tmnin/feham) depends on online translation. [CLE WordNet](https://cle.org.pk/clestore/urduwordnet.htm) lists 6,000 words and licensing requirements. Wikidata names add little to the measured gap. IndoWordNet, other toolkits and CLE analyzer rights remain unverified.
- Apertium credits Humayoun's UrduMorph. The monolingual XML contains 123 lines matching pardef declarations and 14,259 matching lm attributes, with analysis fixtures in test/. Treat as an offline paradigm candidate subject to GPL review. UniMorph has 12,572 triples across 182 lemmas, 11,816 verb and 756 noun rows. No local license file. Validate against reviewed prose before using generated tests. Neither analyzer was run or bundled.

## Validation and upstream sequence

Executed npm ci --ignore-scripts --no-audit --no-fund and npm run build before running the import fixture. The build generates required libraries. The harness unpacks JSON and uses Yomitan's own createTranslatorContext to repackage uncompressed banks, import with fake IndexedDB and run Translator.findTerms in group mode. This does not test browser ZIP decompression. An initial missing generated module and missing Window stub were resolved by building and using upstream setupStubs. The grouped Anki test reads definitions rather than the single-entry glossary. Final commands in the Yomitan checkout passed.

```sh
node_modules/.bin/eslint ext/js/language/ur/*.js ext/js/language/language-descriptors.js types/ext/language-descriptors.d.ts test/language/urdu-processors.test.js
npm run test:ts:main
npm run test:json:types
npm run test:unit
npm run build -- chrome-dev
```

136 JSON tests passed. Unit tests passed in 48 files with 5,033 passed and 46 skipped, including Arabic regression coverage. Existing CSS fallback warnings appeared. No full Playwright, cross-browser or heap profiling run. See README for dictionary commands. The developer build and patch are local only.

**Draft proposal for WTY** — Resolve Urdu form targets to existing lexical keys. Preserve exact matches, then try conservative normalization under compatible POS. Include regression fixtures for both spelling variants of کتابوں, productive table forms such as پڑھتی, and ambiguous کیا. Review missing forms before adding explicit exceptions. Coordinate n, v and adj in a separate patch.

**Draft proposal for Yomitan** — Register Urdu and retain original spans during optional normalization. Add ur/urd and processor tests without changing Arabic defaults. Validate word selection, joiners and bidi rendering with Urdu readers. Discuss broader transforms before coding. After grammar interoperability tests, try one-step habitual and oblique rules, restricted irregular links and a fresh unseen news sample. Do not publish dictionary recommendations until attribution and redistribution review.
