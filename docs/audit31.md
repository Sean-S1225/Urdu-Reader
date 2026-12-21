# M31 · Checking inflection tables against their sources

The automated pass covers all Hindi and Urdu forms with a table source in the pinned English Wiktionary extracts. It also reconstructs every displayed grid from the corresponding source record and checks that the local and public grids agree. This establishes traceability. A faithful copy can still contain errors.

|Coverage|Hindi|Urdu|
|---|---:|---:|
|Source entries with inflection data|17,983|2,279|
|Table markers, including multiple sections per entry|20,060|3,224|
|Form records after metadata removal|510,527|61,814|
|Spelling and reading pairs screened|509,357|57,126|
|Broken template records|0|1,260|
|Tagged spellings without a usable pairing|475|1,937|
|Other records, including headers and separate readings|695|1,491|
|Displayed Lafz tables|12,609|2,042|
|Displayed form cells|82,658|12,654|
|Cells with a reading for the same spelling in that source entry|82,658|12,641|
|Comparable grammatical predictions|52,313|6,696|
|Disagreements with predictions|431|91|

A spelling can occupy several grammatical slots. A reading on the same spelling can come from another slot. The 13 cells without this evidence belong to بھجن, عرق, عمر and بچنا. Romanizations in source tables are separate from the readings beside Lafz headwords.

## What could be verified on Wiktionary?

[Reviewed findings](../reviewed31.tsv) records one primary issue per page. This AI-assisted inspection compared candidates to rendered English Wiktionary pages, including cached versions. It identifies 75 distinct page-level inconsistencies. They may share templates and pages may change. Only selected flags received source inspection. The sample cannot estimate a dictionary-wide error rate.

|Main issue|Hindi pages|Urdu pages|
|---|---:|---:|
|Headword gender conflicts with table heading|42|0|
|Spelling, truncation or leaked markup|6|15|
|Mismatched or partial romanization|3|3|
|Unexpanded template parameter|0|6|

For [गेंद](https://en.wiktionary.org/wiki/गेंद#Hindi) the noun is feminine but the table heading is masculine. [स्थान](https://en.wiktionary.org/wiki/स्थान#Hindi) has the opposite problem. Which field needs correction requires further evidence. Of these 42 entries, 38 have the disputed direct plural in a Lafz grid. An additional 15 Urdu noun entries have a conflict between head gender and template name in the extract. These are separately queued for review. Rendered Urdu tables generally lack an explicit gender caption.

[لیکھنی](https://en.wiktionary.org/wiki/لیکھنی#Urdu) has an unrelated spelling alongside the expected reading. [विलायती पानी](https://en.wiktionary.org/wiki/विलायती_पानी#Hindi) loses the first word while retaining its reading. [طے کرنا](https://en.wiktionary.org/wiki/طے_کرنا#Urdu) adds an extra syllable to a habitual reading. [چلانا](https://en.wiktionary.org/wiki/چلانا#Urdu) exposes a parameter placeholder. Seven Urdu extract entries have 180 affected records each. Six were verified on rendered pages. بچانا remains unconfirmed.

Eleven Urdu entries have suspect spelling hits in lookup keys. They warrant a targeted filter after inspection. The current grid renderer only shows native spellings. No source, lookup, table or Yomitan package changed during this audit.

## Reproduction

With both builds and the pinned extracts available, run the following.

```sh
python3 audit31.py
python3 review31.py
python3 -m unittest test_audit31 test_review30 test_morphology26 check_paradigms
```

Open `reports/m31/review.html` for source links and site impact. The accompanying reviewed.tsv includes extract line numbers. The language TSV files hold raw alerts, including missing readings, with zero-based form indexes after metadata removal. The rules TSV files hold grammatical conflicts. Grid and alias flags track matching spelling in associated entries. The review step joins the manually inspected list to local evidence. It does not fetch new revisions. Recheck the linked pages on refresh.

The spelling check compares simplified consonant sequences, Hindi vowel signs and selected Urdu long vowels. It tolerates common differences in nasals, aspiration, nukta use and Urdu vowel carriers. It misses some sound contrasts. It can also flag legitimate variants and compounds. Alternative blocks with equal counts and identical grammatical tags are aligned in order. Incomplete blocks stay unpaired. Morphology uses the scoped M26 rules with the M30 halant correction. Missing cells do not count as mismatches. The grammar and reading checks overlap. Neither can independently establish the correct form.

Selected forms are from English Wiktionary contributors via Kaikki under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The report links each entry and its history. Observations are paraphrased and spellings may be normalized.
