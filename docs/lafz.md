# Lafz and Reader companions

Milestones 8–10 · local previews · December 17, 2026

For the latest English translation tables, corrected sentence highlighting and additional build steps see [Milestone 11](english.md). The counts below describe the original Milestone 10 collections.

## Try the site

Open `artifacts/Lafz.html` directly in a recent browser. It works offline without a server or account. The first entry is خیال. Its example about imagination highlights the inflected form خیالوں. Click a recognized word in an example to look it up. The sidebar links other spellings, inflections and expressions. A spelling link can lead to multiple meanings.

- Search for `book`, `كتاب`, `کتابوں`, `किताबों` and `आम`. Latin input now searches English only. Multiple matches remain separate. The site uses exported form tables, without Yomitan's runtime grammar rules.
- In **Sentences**, search the original text or English translation. A Wiktionary example stays on its source sense. Some examples are short phrases.
- In **Sources**, turn on additional collections individually. Extended labels generated search spellings. Editorial labels each AI-assisted original or adaptation, including in search suggestions. It is off by default. No new AI-written meanings or examples were added. Source credits identify the supplied texts and do not certify who wrote every upstream contribution.
- Enable Tatoeba for direct translation pairs with credits for both contributors. These appear only in sentence search. A string match does not identify a sense. Audio is excluded.
- To practise reading, hide example Romanization and reveal English translations individually. Bookmarks and settings use local browser storage when available. Moving the file or changing browsers can separate saved lists.

The local file includes 38,820 distinct headword strings across all selectable sources, including 4,265 with spaces. On the default settings some of these are hidden. The separate `artifacts/Lafz-web-preview.html` has 38,591 distinct headwords and omits Editorial, project TSV form links and Tatoeba at build time. Both builds omit FreeDict and IndoWordNet. No site is deployed. Both are prototypes pending public release review. For hosting, serve a dedicated build directory. Never serve the entire project or artifacts tree.

## Add to Yomitan

Use the [combined development build](hindi.md) and the matching language profile. Import the ZIPs directly. Keep Reader first, then Examples, then any additional sources you want. The versions of Urdu Reader 5 and Hindi Reader 1 are unchanged.

|Local path under artifacts|Distinct keys|Contents|
|---|---:|---|
|companions/Urdu-Examples-1.zip|473|717 translated usage examples|
|companions/Hindi-Examples-1.zip|3,661|5,153 translated usage examples|
|companions/Hindi-Reverse-1.zip|4,002|English heads retrieved through their Hindi translation|
|community/Urdu-Concepts-1.zip|24,717|35,688 direct concept records, noncommercial|
|community/Hindi-Concepts-1.zip|54,375|72,660 direct concept records, noncommercial|

[Try the companion test page](../companions.html). With Reader and Examples enabled, hover over خیال and किताब. The glossary contains the example, reading where available, translation and credit. Keep the separate sentence field for the text you actually read. This prototype uses the ordinary glossary export. There are no dedicated example Anki fields. A note including third-party material carries the same rights considerations when shared.

## Source decisions

[Build policy](../distribution.py) uses explicit pack dependencies. Unknown sources fail closed. The web allowlist permits only pinned Wiktionary and Unicode data with recognized definition methods. An optional local profile admits labeled Editorial data and a separate Tatoeba concordance. The noncommercial build is isolated by path. These checks classify the prototypes, not legal clearance for redistribution.

### English Wiktionary

The [Kaikki Urdu](https://kaikki.org/dictionary/Urdu/) and [Hindi](https://kaikki.org/dictionary/Hindi/) snapshots supply the examples under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Article links lead to contributor histories. Only translated examples from non-pointer senses are selected. Of 720 Urdu and 5,166 Hindi candidates, the script and content checks held back 3 and 13 respectively. Quotations and unclassified material stay out. Records retain the original sense ID, article, English gloss, example, translation, reading, labels, source highlights and snapshot hash. The website joins on language, article, sense ID and gloss. It never copies examples across a spelling match.

### English concept links

[CFILT IWN-En](https://github.com/cfiltnlp/IWN-En) is credited to CFILT and [Kanojia, Patel and Bhattacharyya](https://aclanthology.org/L18-1728/). Its [CC BY-NC-SA 4.0 license](https://github.com/cfiltnlp/IWN-En/blob/main/LICENSE) excludes commercial reuse under that grant. The [IIT Bombay site](https://www.cfilt.iitb.ac.in/wordnet/webhwn/) describes GNU FDL for the lexicon separately. Confirm the underlying lexicon terms before redistribution. These are local noncommercial tests.

The pinned multilingual table has 22,619 rows. Exclude 6,556 hypernym links because a broader category can mislead. The English numeric identifiers do not reliably correspond to Princeton 3.0 byte offsets. For each direct row require the same part of speech, ordered English synonym string and complete gloss to identify a unique Princeton 3.0 record. The check accepted 13,986 and excluded 2,077. English concept labels and glosses come from these matched records. Each result carries its IWN ID and verified PWN offset. Both archives include the [Princeton notice](https://wordnet.princeton.edu/license-and-commercial-use). A concept can include rare synonyms, names or senses that do not apply in the sentence. The check verifies alignment, not linguistic correctness.

### FreeDict

[FreeDict English–Hindi 1.6](https://download.freedict.org/dictionaries/eng-hin/1.6/) is a separate local reverse index. The TEI header identifies GPL v2 or later. Each match points back to its source entry ordinal and original English head. The part of speech belongs to the English entry. A single source article and one token on each side reduce ambiguity but cannot prove reversibility. The ZIP includes the source header and GPL notice. Retain the pinned original source and conversion scripts for any later redistribution review.

### Parallel texts and further candidates

- [Tatoeba](https://en.wiki.tatoeba.org/articles/show/using-the-tatoeba-corpus) states CC BY 2.0 France by default for text. The [per-language exports](https://downloads.tatoeba.org/exports/per_language/) yielded 2,392 credited Urdu–English pairs from 2,491 links and 13,321 Hindi–English pairs from 13,795 links. The separate 243 Hindi–Urdu links with both names were counted only. No pivot translations, inferred sense assignments or audio. Confirm individual exceptions and attribution before publication.
- [IIT Bombay English–Hindi via OPUS](https://opus.nlpl.eu/datasets/IITB) describes CC BY-NC 4.0 and separate upstream terms. Keep outside the web preview. [PanLex](https://dev.panlex.org/assimilation-principle/) describes CC0 translation data. Its [data model](https://dev.panlex.org/database-design/) allows inference. Evaluate directly attested, source-identifiable pairs separately before importing anything.
- The [1884 Platts scan](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) is a Google scan with an Internet Archive public-domain mark. Both OCR downloads matched the archive SHA-1 checksums. Their SHA-256 values are recorded in the manifest. Spot checks showed mixed-script recognition errors, broken lines and damaged headwords. No DSAL transcription or OCR text was imported. Review scanning terms and proofread against pages before any reuse.

## Reading diagnostics

These counts are incremental exact normalized surface matches in [Urdu-UDTB](https://universaldependencies.org/treebanks/ur_udtb/index.html) and [Hindi-HDTB](https://universaldependencies.org/treebanks/hi_hdtb/index.html) development files. Exclude punctuation, symbols, numerals and X. Each new pack is compared with the union of the earlier ones, including optional packs. This test does not run runtime grammar or assess which meanings were correct.

|Language|Eligible tokens|Existing Readers and options including Extended|Added by FreeDict|Added by Concepts|
|---|---:|---:|---:|---:|
|Urdu|13,537|10,447|—|541 including 115 proper nouns|
|Hindi|32,131|28,218|138 including 17 proper nouns|845 including 210 proper nouns|

The local gap lists still include Urdu spellings مےں and ہےں and Hindi forms इसके and उनके. Investigate normalization and pronoun analyses before adding new definitions for these strings.

## Reproduce

Build Reader 5, Hindi Reader 1 and both Extended dictionaries first. Use the existing adjacent Yomitan setup with Python 3.11 and Node. From the repository root run

```sh
python3 companions.py
python3 examples.py
python3 parallel.py
python3 extract_english.py  # only if the pinned English subset is absent
python3 english.py
python3 reader6.py
python3 check6.py
python3 frequency.py  # see Milestone 13 for Python dependencies and corpus inputs
python3 website.py
python3 english_coverage.py
python3 check_companions.py
python3 evaluate_companions.py
node browser.cjs artifacts/chrome-hindi-test --companions
node browser.cjs artifacts/chrome-hindi-test --companions --hi
node website-test.cjs
```

Use the Playwright browser path for your installation. The coverage diagnostic requires the two development treebanks. Source hashes are pinned, including the rotating Tatoeba exports. A changed upstream file requires review and a new pin. Use the original local snapshots to reproduce these numbers. The optional Platts review files are never fetched by the builders.

All five ZIPs passed Yomitan schemas. Disposable Chromium profiles exercised five hovers and two mock Anki saves with the companions and Readers. Extension logs included setup CSS frame warnings and a failed external resource request during the isolated test. Lookup and mock note assertions passed. Browser tests covered both offline HTML files, a 390 px mobile viewport, source filtering, hiding translations, bookmarks, mixed scripts, morphology and separate senses of آم and आम.
