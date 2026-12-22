# M37 · Platts and Urdu research queue

The scheduled prompt and selected folder stay the same. The queue gained 630 briefs. 550 are available immediately and 80 require edition review. These counts exclude older work. Each report stays local in the run directory in urdu-yomitan-claude/coordination/reports. No job grants website editing, publication, installation, Git writes, paid calls or account access. The workflow is a division of responsibilities under one Mac user. It does not enforce operating-system isolation.

|Work|Jobs|Output|
|---|---:|---|
|Platts full columns|200|Five printed fields plus marker position, notes and initial continuation|
|Platts heads|200|Second reading emphasizing glyphs and diacritics|
|Platts repeat|40|Every fifth column receives another full transcription|
|Column and page joins|60|150 edges inside packets and 40 between packets|
|OCR|10|Five model investigations, four glyph inventories and a protocol|
|Farhang-e-Asifiya and Noor-ul-Lughat|10|Edition mapping plus typography, structure, reprints and rights for each|
|Urdu pilot readings|80|20 pages per title, each assigned once for complete text and once for heads|
|Bibliographies|10|Additional sources by language pair or genre|
|Cross-script review|20|1,089 experimental M24 drafts, no automatic inclusion|

Platts uses 100 additional PDF pages in ten consecutive ten-page sequences, five per volume. The sampling excludes the prior pilot pages. Some earlier pilot readings may still influence the model. The 1,200 image strips include overlap. The source volume, PDF page and pixel boxes live in reports/m37/pages.json. The requested outputs keep a direct path back to pixels. The beginning and end of each ten-page sequence may lack adjacent context. Do not reconstruct unseen tails. The same model doing another pass is a consistency test. Review blind with humans before publication.

## Gates and review

Run `python3 handoff/check37.py` from urdu-yomitan. It reads local files as data, verifies packet integrity, and flags structural problems. A clean report cannot settle linguistic accuracy, rights or changes outside the checkout. Never execute returned scripts. Review a small sample early for line omissions, misjoined columns, Arabic and Urdu codepoint substitutions, historical romanization and lost hyphens. Route revisions through new claims. Retain submitted originals. Nothing flows into Lafz automatically.

For each Urdu title, inspect the edition report, all 20 page locators and the separate terms investigation before accepting the edition job. Verify the edition and permissible internal use with primary evidence. Use retry or leave in review if uncertain. Accepting an edition unlocks 40 assignments for that title. The scans for these titles have not been downloaded. A blocked source should leave the other title and the rest of the queue available. See [queue operations](../handoff/WORKFLOW.md).

## Matched OCR trial

Tested the official [Tesseract best models](https://github.com/tesseract-ocr/tessdata_best) using Tesseract.js single-line recognition on the same 37 isolated Platts Urdu heads from M19. All four models saw plain and thinned images. Compare NFC text after trimming against provisional column readings A and B. Empty results count as misses. The Arabic-script model is a general script model. A specialized historical Naskh model remains to be tested.

|Model|Plain exact A / B|Thin exact A / B|Thin folded A / B|Thin character error A / B|
|---|---|---|---|---|
|Urdu|12 / 10|14 / 12|14 / 13|30.9% / 33.7%|
|Arabic|4 / 5|5 / 5|9 / 9|57.3% / 54.5%|
|Persian|6 / 8|5 / 7|14 / 14|40.4% / 38.2%|
|Arabic script|5 / 5|9 / 12|13 / 15|36.0% / 32.0%|

The diagnostic fold removes spacing, vowel marks and joiners and maps Arabic kaf, yeh and heh variants. It can conceal meaningful distinctions. Character error uses total codepoint edit distance over the total reference length. Retain original spellings.

With thinning, the union of the Urdu and Arabic-script guesses contains A for 17 heads and B for 18. That is a ceiling when selecting between the guesses with a reference in hand. For future triage, show both readings beside the scan where they differ. No automatic replacement. Compare against new manually checked pages before choosing an engine.

## Reproduction

Use the M19 and M36 local files and pinned Platts PDFs. Rebuild in a separate workspace for changed inputs. The live batch has already been installed. Running jobs37.py again on unchanged inputs preserves existing states.

```sh
python3 handoff/pages37.py
python3 handoff/jobs37.py
python3 handoff/check37.py
node handoff/ocr37.cjs
python3 handoff/score37.py
```

For OCR place ara, urd, fas and script/Arabic from tessdata_best under reports/m37/models as uncompressed .traineddata files, keeping only the basenames. The local ocr.json records the hashes and raw results. The following SHA-256 values identify this run.

```text
Arabic a80454f72df35c6f52550551dd69b8521ea6a62d834396d1c7dce4c35493902e
ara ab9d157d8e38ca00e7e39c7d5363a5239e053f5b0dbdb3167dde9d8124335896
fas 99e420969b5ddd2cb135b416316a7ed417c59c4faf9e0d28941348f6448114df
urd 65af3f6e50a3c3df15d7b405aab5d467e53433207745c8f5be5b8ff1a58a67c8
```
