# Milestone 13 · Frequency, coverage and historical evidence

## Using the dictionaries

Reload `artifacts/Lafz.html`. **Sources → Use Wikipedia frequency** controls both the rank labels and the ranking signal. A lower number means a more frequent surface spelling in this snapshot. Open a headword for counts and article spread. Search **water** for an example. A rank covers all uses of a spelling, including proper names. Readings and individual senses have no frequency estimate.

For Yomitan keep Reader 6 or Hindi Reader 1 enabled. Import the corresponding frequency ZIP in Dictionaries. A frequency archive provides metadata for existing results and cannot define an unknown word. Check کتاب and किताब in the appropriate profile.

|Archive under artifacts|Ranked spellings|Book rank|
|---|---:|---:|
|frequency/Urdu-Wikipedia-Frequency-1.zip|77,386|188|
|frequency/Hindi-Wikipedia-Frequency-1.zip|91,930|1,874|
|community/Urdu-News-Frequency-1.zip|8,591|2,446|
|community/Hindi-News-Frequency-1.zip|15,925|2,810|

The two news archives, study pages and news reports are for noncommercial local use. The offline Lafz files use only Wikipedia counts. No deployment or release approval is implied. The pre-existing extension works unchanged.

## Corpora

- [Wikimedia Wikipedia](https://huggingface.co/datasets/wikimedia/wikipedia) November 2023, both complete language subsets. 200,154 Urdu articles yielded 40,957,820 tokens. 163,093 Hindi articles yielded 43,235,141. The dataset card identifies CC BY-SA 3.0 and GFDL, with possible exceptions. [Wikimedia terms](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) describe current reuse requirements. Use the conservative attribution and share-alike route and check notices before release. No article prose is embedded in Lafz.
- [Urdu UDTB](https://universaldependencies.org/treebanks/ur_udtb/) and [Hindi HDTB](https://universaldependencies.org/treebanks/hi_hdtb/) by IIIT Hyderabad, Bhat et al., CC BY-NC-SA 4.0. The separate frequency previews use training splits only. The Urdu evaluation split remains untouched. Both the genres and the small samples limit what frequency tells us about conversation or recent usage.
- Wikipedia uses contiguous runs of letters and marks in the target script. Arabic-script quotations in other languages can enter the Urdu counts. News uses matching whole annotated tokens. Both follow project normalization. Rank equals one plus the number of spellings with a higher token count. Wikipedia ranks are assigned before restricting display to rank 100,000 or better and five or more distinct articles. Ties and filtered ranks leave gaps.

## Modern vocabulary

Open `artifacts/community/Vocabulary-review.html` to filter the evidence by source and gap type. The queues are ordered by news occurrences. Try मुलाकात and عہدیداروں. Bare Hindi spellings can lead to Reader entries with a nukta, and joined Urdu spellings can lead to spaced entries. Lafz offers these as suggestions only when ordinary lookup fails.

|Language and corpus|Reader and its form keys|With English tables|
|---|---:|---:|
|Urdu Wikipedia|76.77%|80.61%|
|Urdu news, 100,861 tokens|77.29%|79.88%|
|Hindi Wikipedia|84.04%|86.04%|
|Hindi news, 258,554 tokens|88.93%|90.28%|

These percentages measure normalized key hits. They can overstate correct sense coverage and understate Yomitan's runtime grammar coverage. The coverage check excludes Editorial, Extended and all optional concept dictionaries. For unmatched news tokens we separate known lemmas and likely proper names using the most frequent lemma and POS pair. The remaining spellings found in five or more Wikipedia articles include 1,745 Urdu and 2,224 Hindi candidates. Of those, 24 Urdu and 224 Hindi spellings have spacing or dot hints. 201 Urdu and 339 Hindi spellings differ from their annotated lemma. The groups may overlap.

## English evidence

Within an English table sense the ranking uses usage labels, Reader gloss matches, encyclopedia rank and dictionary examples. Reverse gloss results consider exactness, register and source before frequency. Unranked compounds can be disadvantaged. No translations were generated. With Urdu selected, **main** still has no Urdu translation in the pinned English table. The English caption supplies navigation to **principal**, which has a separate sourced result for بنیادی. This avoids promoting a chain of related senses into a direct translation.

The separate [FreeDict English–Hindi 1.6](https://download.freedict.org/dictionaries/eng-hin/1.6/) archive has 23,429 distinct normalized pairs. 19,812 are absent from the Hindi translation-table pairs, including 10,886 English headwords absent from those tables. This compares exact strings only. Some are variants or additional senses. See `reports/m13/freedict-additions.tsv` for the source entry and sense numbers. Keep the existing GPL archive separate.

[PanLex](https://dev.panlex.org/assimilation-principle/) is a potential additional source. Its [registration model](https://dev.panlex.org/source-registration/) tracks source identity. Before importing any records, inspect source IDs, distinguish direct from [inferred translations](https://dev.panlex.org/panlex-swadesh-corpus/) and check for recycled Wiktionary or historical content. No PanLex translations enter this build.

## Platts experiment

Open `artifacts/community/Platts-500.html`. Filter to promising sense matches and inspect the scan and raw OCR. The two [1884 scan parts](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) were pinned separately. This workflow uses no DSAL text.

We sampled PDF pages 30, 70, …, 590 in each volume. The marker detector proposed 22 positions per page. The 500 retained visual headword drafts span 30 pages and 467 distinct normalized spellings. The selection favors legibility. Similar entries and homographs remain separate. A detected entry ends at the next estimated marker in its column. Printed text can cross columns or merge across missing markers. English prose and other scripts in the expandable OCR are uncorrected. These are research drafts, not 500 verified transcriptions.

|Check|Records out of 500|
|---|---:|
|Arabic-script headword recovered by the PDF text extraction heuristic|86|
|Normalized OCR and visual AI draft agree|46|
|Any Urdu Wikipedia token|303|
|At least five articles|216|
|News token|49|
|Reader or English table spelling|119|
|Absent from both dictionaries with five articles and a news token|15|

The 46 agreements measure the combined extraction and recognition pipeline against an AI draft. A credible accuracy estimate still needs blind human transcription. Neither zero hits nor a mismatch proves obsolescence.

The 15 shortlisted records cover 13 spellings. A first AI-assisted comparison of one news context per spelling with the original images found six plausible sense matches, three name occurrences by record, three differing uses and three unclear cases. See the [review notes](../lexicon/platts-context.tsv). The six need independent review and may overlap optional project content. No Platts record was promoted to a modern definition. The selection and corpus biases rule out extrapolating this yield to the whole book.

## Reproduce

Use the [Reader setup](../README.md), [companion data](lafz.md), [English extract](english.md) and [Reader 6](reader6.md). Python 3.11 with PyArrow handles the Parquet files. Install NumPy, SciPy, Pillow and Poppler for scan work. Use the pinned sibling Urdu UDTB checkout. The three Wikimedia shards total about 405 MB. Source hashes are in SOURCES.toml and frequency.py. Keep the project snapshots local.

```sh
python3 frequency.py
python3 coverage13.py
python3 website.py
python3 check_companions.py
python3 check_english.py
node website-test.cjs
node browser.cjs artifacts/chrome-hindi-test --v6=Reader --freq
node browser.cjs artifacts/chrome-hindi-test --hi --freq
```

The scan and transcription files stay local. Preserve `raw/platts-heads.tsv` with the two PDFs. On a fresh checkout, `sample13.py` creates numbered contact sheets and crops under `reports/m13`. Reproducing this exact study requires the matching private TSV of crop ID and draft spelling, tab separated without a header. The build checks the marker coordinates and context decisions to guard against misalignment. A new independent transcription requires fresh decisions. The final browser review also expects the earlier populated Platts pilot and source comparison.

```sh
python3 sample13.py
python3 platts13.py
python3 check13.py
node website-test.cjs --review
```
