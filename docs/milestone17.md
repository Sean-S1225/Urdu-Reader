# Lafz reading update and Platts scan finder

Close the previous development server and relaunch **Lafz Dev.command** to refresh the allowed files and routes. For offline use open `artifacts/Lafz.html`. Keep the Platts finder beside its `platts-scans` folder. Generated files, local source extracts and private review records stay outside Git.

## Reading and search · M17

- Look up **پھول** and open Word details. Identical senses share credits. Secondary results fold under Other matches. Try **کتاب** on a narrow screen and switch from Nastaliq to Naskh in Sources → Reading.
- Press / to focus search. Use arrows, Enter and Escape for suggestions. English prefixes use a sorted index. **main** remains English. **پھولل** can suggest a nearby spelling from enabled dictionaries without changing the query.
- Recent searches are opt-in, limited to ten and clearable locally. Fontsource Noto Nastaliq Urdu, Naskh Arabic and Sans Devanagari are served locally. No font CDN is needed.
- Word details require an article, language and sense match against the [Urdu](https://kaikki.org/dictionary/Urdu/) and [Hindi](https://kaikki.org/dictionary/Hindi/) Wiktionary extracts. Ambiguous joins are omitted. Origins can be excerpts. Recordings link out to Commons. No audio files were copied.

|Entry records with details|Urdu|Hindi|
|---|---:|---:|
|IPA|7,065|22,813|
|Origin|7,312|21,637|
|Recording link|444|767|
|Related terms|376|597|
|Derived terms|396|1,138|

These are per-record counts and may overlap. The served versions load details from 32 compressed parts per profile as needed. The offline file embeds them. The shell is about 111 KiB. Initial search still processes 7.47 MB of core data on the web profile or 10.61 MB locally. One Mac Chromium run reached readiness in 1.14 s web, 1.26 s local and 2.53 s from file. Desktop and 375 px browser checks cannot predict physical phone performance.

## Modern Urdu · M18

Selected Links 2 adds 67 explicitly linked Urdu Wiktionary translations to the previous 43. Of those, 52 expand the list beyond the earlier Editorial set and 15 let us retire AI-assisted entries. Examples include **عدالتی** judicial, **ذہنیت** mentality and **اعلان کرنا** announce. Only supported meanings carry over. See [the decisions](../lexicon/links18.tsv). Editorial 8 retains 171 headwords with 173 glosses, still optional and awaiting speaker review. Of the other candidates, 80 had some evidence insufficient for replacement and 91 had no matching evidence in the indexes checked. This was a screening pass.

Urdu-in-Urdu 2 adds 1,907 explanation rows from meanings and proverb sections, reaching 3,669 rows across 2,865 spellings. Try **آغاز** and **حکایت**. These Urdu Wiktionary expansions remain local pending upstream rights review. Reader 7 and Hindi Reader 2 are unchanged.

|Matched tokens without Editorial|Selected 1|Selected 2|Total|
|---|---:|---:|---:|
|News|81,271|81,639|100,861|
|Urdu Wikipedia|33,209,917|33,291,341|40,957,820|

With Reader forms, tables and local aliases held constant, 63 normalized keys were new. Form hits are an upper bound on useful readings. News informed selection and is not a held-out test.

All 226 flagged part-of-speech discrepancies were present in the pinned source. English WordNet also lists the source part of speech somewhere for 121. Prioritize the remaining 105 for review, including “accomplishment” under adjective. Agreement alone cannot verify the sense. Of 4,519 additional IndoWordNet pairs outside English tables, 3,576 had consistent POS evidence, 755 unknown only, 175 conflict only and 13 mixed. No pairs were imported from this research-only comparison.

## Reading Platts · M19

Open **Sources → Search scans**, a Platts result’s full page, or `artifacts/Platts-finder.html`. Search **flower** for 247 matching OCR lines, or **خطاب** to inspect volume 1, PDF page 513. Select a hit, zoom and move between pages. PDF numbering includes front matter.

All 1,304 PDF pages of the [two volumes](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) have checked local renders, about 213 MiB total. Poppler bounding boxes connect 308,480 text lines on 1,299 pages to the images. Search handles accents and optional partial matches within a line. English works better. A miss can reflect bad OCR, a line break or missing text. The scan is the evidence.

The separate draft index has 566 distinct records, combining 500 earlier heads, 18 more from the 40-entry pilot and 48 new samples across eight pages. The 88-item blind review in `artifacts/community/Platts-review-17.html` hides AI-assisted drafts until the reviewer submits a reading. It supports enlarged crops, page jumps, next unread and JSON export. Some excerpts are fragments. None of the new OCR was promoted to a modern dictionary.

|Recognition against provisional drafts|Exact heads|English edits / letters|Exact excerpts|
|---|---:|---:|---:|
|Earlier mixed recognition|8/40|157/1,390|18/40|
|Segmented recognition|17/40|113/1,390|18/40|
|Fresh sample|19/48|91/1,291|19/43|

Head and English body scores use separate passes. English scores compare the best normalized span, excluding five fresh snippets under ten letters. The wider 500-head check found 156 exact matches. The draft references lack independent human verification. Next obtain two independent readings per crop, resolve differences against the scan and measure whole-entry boundaries before extending transcription. No DSAL text was reused.

## Inflections · M20

**کرنا** shows past habitual forms including کرتا تھا and کرتی تھی. **पढ़ना** shows simple future forms including पढ़ूँगा and पढ़ूँगी. The additions cover 90 Urdu and 697 Hindi entries. Complete matching source pairs and grammatical tags must agree with expected regular forms. Removing evidence suppresses the pair. No missing cells were filled by prediction.

With all example sources, 4,192 of 8,168 distinct Urdu forms and 19,154 of 54,085 Hindi forms have spelling matches, previously 4,184 of 7,834 and 19,000 of 48,621. Example counts grew more slowly than paradigms. Matching text does not establish the grammatical reading. Prioritize examples for uncovered forms before adding more tables.

## Reproduce

Use the [README prerequisites](../README.md) and M14–16 builds, including OCR models and the earlier crops. These commands require local inputs including the PDFs and private `raw/platts17.tsv`. The repository alone cannot regenerate them.

```sh
mkdir -p reports/m17
python3 reader18.py
python3 website.py
python3 build16.py
python3 audit18.py
python3 portable17.py
python3 fresh17.py
python3 platts17.py
node ocr17.cjs
python3 score17.py
python3 render17.py
python3 clean17.py
python3 facsimile17.py
python3 check_paradigms.py
node test17.cjs
node test-platts17.cjs
node test16.cjs
node reading15-test.cjs
node website-test.cjs --review
node browser.cjs artifacts/chrome-hindi-test --v6=Reader --next --m18
node browser.cjs artifacts/chrome-hindi-test --hi --next
```

The browser runs passed 33 Urdu and 20 Hindi lookups with six mock notes each. A transient extension frame warning occurred during initialization. The Urdu run included the new Selected Links and Urdu-in-Urdu packs. Editorial 8 received schema validation only. See [the mobile and release review](beta17.md).
