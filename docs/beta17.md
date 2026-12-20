# Mobile feasibility and release review · M21

## What can travel to a phone

The existing build can produce a portable search database. [portable17.py](../portable17.py) reads the web preview and writes a local SQLite prototype at `reports/m17/preview.sqlite`. The 76,148,736-byte file holds 94,602 records and 266,025 index rows. It excludes private packs, historical scans and Editorial. Extended records are stored but filtered out of the test queries.

|[Fixed lookup probes](lookup-probes.tsv)|At least one hit|
|---|---:|
|Urdu|83/100|
|Hindi|28/30|
|English to Hindi|27/30|
|English to Urdu|20/30|

The test covers exact entries, inflected forms and English table targets. It omits local aliases and full gloss search. Results measure presence, never correct ranking or sense. One warm Mac pass measured 0.022 ms median and 0.084 ms p95 for queries. This excludes installation, launch, rendering, input handling and real phone storage latency.

**Recommendation** Keep the web reader free and test a downloadable offline edition on a physical phone. Reuse ingestion, sense IDs, provenance, indexes and regression fixtures. First close the 32 misses or explain them individually. Compare top results against the website. Test a cold launch in airplane mode, Urdu keyboard composition, mixed-direction text selection, dynamic type and long entry scrolling. Add share-to-lookup from a reading app, local bookmarks and offline source controls. A versioned package needs interrupted-download recovery, atomic updates and bookmark migration. Offer large historical scans separately only after rights review.

A one-time $2.99–$4.99 purchase is a hypothesis to test with readers. Measure repeat offline and share-sheet use before choosing a price. Apple's [minimum functionality guideline](https://developer.apple.com/app-store/review/guidelines/#minimum-functionality) favors functionality beyond a repackaged site. Keep developer feedback and local shell integration out of production. No app submission, live deployment or pricing decision has been made.

## Source decisions

These are screening decisions. A release still needs an inventory by source, edition, attribution, modifications, license, distribution channel and ability to redistribute covered material.

- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) permits commercial use subject to conditions including credit, share-alike for adaptations and no additional restrictions. Check store terms and DRM for each package. Review upstream content separately. Include [OFL](https://openfontlicense.org/open-font-license-official-text/) notices for the bundled [Fontsource fonts](https://fontsource.org/fonts/noto-nastaliq-urdu). Keep recordings as outbound links until individual licenses are recorded.
- [DSAL Platts](https://dsal.uchicago.edu/dictionaries/platts/) links to [BY-NC-ND 2.0](https://creativecommons.org/licenses/by-nc-nd/2.0/). Keep the independent scan workflow. Review the actual scan files and target jurisdictions before distributing them. The age of the underlying book alone does not settle every input.
- The [CLE glossary](https://cle.org.pk/software/localization/OSS/ossGlossary.html) distinguishes NLA rights from [noncommercial terms](https://cle.org.pk/software/license/CreativeCommons.html). The [CLE lexical resources](https://www.cle.org.pk/clestore/lexicalresource.htm) and [Urdu UKC lexicon](https://datascientiafoundation.github.io/LiveLanguage/datasets/urd-ukc-lexicon-/) remain research leads. Exclude noncommercial material from a paid or ad-supported build.
- [CIIL Urdu Hindi Shabdkosh](https://sanchika.ciil.org/items/8e433a75-ff26-4f78-a4e4-f584ca1ba501/full) names a rights holder. Redistribution remains unresolved, as it does for the specific [Farhang Asifiya](https://archive.org/details/FarhangAsifiya) and [Noor-ul-Lughat](https://archive.org/details/NoorulLughatwithContents) files. Keep [Hindi Shabdsagar](https://dsal.uchicago.edu/dictionaries/dasa-hindi/) as a comparison resource. No new Arabic or Persian dataset cleared this review.
- Next measure [Wikidata Lexemes](https://www.wikidata.org/wiki/Wikidata:Lexicographical_data/Statistics) against existing headwords. [Structured data is CC0](https://www.wikidata.org/wiki/Wikidata:Licensing). Prefer direct sense links with script and grammatical evidence. Avoid inferring translations from a shared English label.

## What comparable sites suggest

These are page-level observations. They do not establish relative dictionary size or accuracy.

|Example|Design implication for Lafz|
|---|---|
|[Rekhta پھول](https://www.rekhtadictionary.com/meaning-of-phuul) gives literary examples, compounds and many senses. Lafz currently surfaces flower and blossom.|Prioritize documented figurative meanings and compounds. Keep historical evidence dated and inspectable.|
|[Hindwi कली](https://www.hindwidictionary.com/meaning-of-kalii) offers a Hindi explanation. [UrduPoint](https://www.urdupoint.com/dictionary/urdu-to-english/phool-meaning-in-english/39854.html) presents bilingual equivalents.|Keep the short bilingual answer easy to scan and let readers expand monolingual explanations.|
|[Shabdkosh फूल](https://www.shabdkosh.com/hi/pronunciation/hindi/%E0%A4%AB%E0%A5%82%E0%A4%B2) emphasizes pronunciation. [Lughat](https://lughat.danixsoft.com/sources/) documents Wiktionary and Commons sources.|Show recording provenance and distinguish IPA from transliteration.|
|[Cambridge main](https://dictionary.cambridge.org/dictionary/english-hindi/main) illustrates मुख्य in context. [WordReference flower](https://www.wordreference.com/es/translation.asp?forumtitles=1&tranword=FLOWER) links to usage discussions.|Separate English senses and show examples with clear evidence. Keep user discussion separate from dictionary claims.|
