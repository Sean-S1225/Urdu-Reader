# Milestone 15 · Reading inflected forms and checking sources

Open the local `artifacts/Lafz.html`. In Sources, enable Wikipedia under Examples. Open a word with an inflection table, follow a sentence count and use **Back to inflections** to return. For monolingual lookup, try آنکنا with the Urdu Wiktionary explanations. The optional Yomitan archives are listed in the [README](../README.md). Reader 7 and Hindi Reader 2 are unchanged.

## How many forms have examples?

The local build adds 3,840 Urdu and 16,335 Hindi sentences. Wikipedia and Tatoeba are independently optional and initially off. The inline Wikipedia control saves the preference.

|Language|Distinct table spellings|Wiktionary|With Tatoeba|With both optional sources|
|---|---:|---:|---:|---:|
|Urdu|7,834|427|920 (11.7%)|4,184 (53.4%)|
|Hindi|48,621|3,982|5,308 (10.9%)|19,000 (39.1%)|

Counts measure spellings across tables, including shared forms. A sentence can match several forms. A spelling match alone cannot establish grammatical function or meaning. These examples add no new conjugations or translations. The corpus audit uses normalized script tokens and adjacent pairs. Browser counts use Unicode word boundaries from the active sentence index, so mixed-script boundaries can differ.

[examples15.py](../examples15.py) reads the pinned 20231101 [Wikimedia snapshots](https://huggingface.co/datasets/wikimedia/wikipedia). It selects short sentences of 5–22 tokens, preferring lengths near ten words and breaking ties by character length. Repeated selections within an article collapse. The original text stays linked to the article by ID, with title and CC BY-SA 3.0 attribution. Links may open a later revision. Check the [Wikimedia terms](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) and revision attribution before distribution. Expect names, technical language and occasional poor segmentation.

## Urdu Wiktionary evidence

The [Urdu dump](https://dumps.wikimedia.org/urwiktionary/latest/) contains English translation links and separate Urdu explanations. [audit15.py](../audit15.py) samples pairs absent from the English Wiktionary translation baseline using stable hash ordering. The frequent group targets words outside the M13 baseline seen in at least five Wikipedia articles. Each decision binds to a specific source record and revision. [Decisions](../lexicon/screen15.tsv) are AI-assisted editorial judgments. The local report at `reports/m15/audit.tsv` has the source links.

|Sample|Plausible|Needs context|Withhold|
|---|---:|---:|---:|
|48 labels|17|26|5|
|24 phrases|11|8|5|
|20 frequent spellings|4|8|8|
|92 total|32|42|18|

The sample deliberately emphasizes gaps. It cannot estimate overall accuracy. For example, the link from “printer” to طبع confuses a person or device with printing. The noun entry for “while” links to the connective جبکہ. Both were withheld. The link from “property” to صفت needs the attribute sense.

Lafz removes the 18 records in both directions and displays AI context notes on 42. Phrase Links 2 excludes the five withheld phrase records and identifies screening in its metadata. Individual notes are only in Lafz. Most links remain unscreened. No link was promoted to the core and no AI definitions were added.

The resulting 52,996 label rows and 4,944 phrase rows yield 57,813 normalized pairs. Of these, 53,911 are absent from the English tables, adding 17,304 English keys. These are candidate links, often without a specific sense.

[mono15.py](../mono15.py) recovers more Urdu definition formats, including material before section headings. It adds 840 explanations across 624 new spellings, bringing the pilot to 1,762 rows for 1,543 spellings. The expansion is skewed toward the beginning of the alphabet, with 494 added rows starting with alef variants. Short glosses may be synonyms. This pilot needs a separate speaker review.

## Historical dictionaries

[Platts (1884)](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) now has 40 AI-assisted draft excerpts tied to exact scan crops, covering 22 existing records and 18 additions. There are 537 local historical records overall, including index-only records. Historical results remain optional. Try لچک or تقطیع.

Open `artifacts/community/Platts-review.html` to enter a headword and reading before revealing the draft, or mark an uncertain reading. The page preserves the first reading and later notes locally where browser storage is available. Export JSON to keep a durable copy. Drafts are embedded in the page. Hiding them helps independent review but does not enforce it. No review automatically publishes a reading.

[historical15.py](../historical15.py) checks five pinned Internet Archive OCR files against the top 100,000 normalized Urdu Wikipedia tokens occurring in at least five articles.

|Scan|Tokens|Vocabulary overlap|Overlap for tokens of 3+ letters|
|---|---:|---:|---:|
|[Farhang-e-Asifiya](https://archive.org/details/FarhangAsifiya) I|284,187|74.97%|51.52%|
|II|177,451|71.71%|47.21%|
|III|289,325|70.20%|44.53%|
|IV|426,219|71.85%|47.24%|
|[Noor-ul-Lughat](https://archive.org/details/NoorulLughatwithContents)|1,179,822|71.55%|47.97%|

Historical vocabulary and other scripts depress overlap. These percentages cannot measure OCR accuracy. Spot checks found broken words. Neither collection was imported. Next, match title pages to editions, establish reuse rights and compare a small set of independently transcribed pages against the OCR. [Rekhta’s 1918 volume](https://rekhta.org/ebooks/detail/farhang-e-asafiyya-volume-001-syed-ahmad-dehlvii-ebooks-3?lang=ur) offers a bibliographic lead. The [Urdu Lughat Board](https://udb.gov.pk/result_details.php?word=71850) remains a comparison resource pending permission.

## Website design and release boundary

Following the [competitor study](competitors.md), the reading flow keeps source controls accessible on mobile and returns readers from examples to the table. English queries still search English meanings. [reading.js](../site/reading.js) builds one lazy index of active words and adjacent pairs for sentence lookup and table counts. Changing language or relevant source preferences invalidates it.

The local file is about 24 MB. The separate web preview excludes the experimental evidence, historical scans and optional sentence collections. Neither was deployed. For a hosted version, keep a small search index, fetch records by language and source on demand, and require provenance and distribution checks per collection before making it available. Test on slower mobile connections before moving away from the offline build.

## Reproduce

Complete the [M14 build](milestone14.md#reproduce) first, including the local Lafz file for form selection. Preserve the private scan crops and `raw/platts15.tsv` alongside the earlier private inputs. Raw data and generated artifacts are outside Git. A fresh clone alone cannot regenerate the private historical review.

```sh
python3 audit15.py
python3 mono15.py
python3 historical15.py
python3 examples15.py
python3 platts15.py
python3 website.py
python3 check15.py
python3 check14.py
python3 check_paradigms.py
python3 check_companions.py
python3 check_english.py
python3 check13.py
node reading15-test.cjs
node website-test.cjs --review
node browser.cjs artifacts/chrome-hindi-test --v6=Reader --next --m15
```

The native test uses temporary browser data and a mock note endpoint. The review test exercises the export with test data.
