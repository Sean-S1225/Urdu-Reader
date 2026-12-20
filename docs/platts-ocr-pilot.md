# Platts OCR pilot · Brief for a fresh chat

## Assignment

Run a bounded experiment on the 1884 Platts Urdu, Classical Hindi and English dictionary. Find a reproducible way to turn scanned pages into faithful, correctly separated, searchable entries. Implement and evaluate a pilot in this checkout. Stop with a recommendation before bulk transcription. Choose your own methods. Test the biggest uncertainty first.

This is one track of Lafz / Urdu Reader. Leave the website, morphology engine, Anki, existing source files and released dictionaries alone. Use a new output directory under reports. Keep scans, raw text, prompts containing transcriptions and generated artifacts local and out of Git. Commit useful code, tests and aggregate findings to the existing repository. No paid API calls, external OCR uploads, publishing or training runs in this pilot. Never use DSAL's transcription as input, correction or reference. The source is the [two-volume scan](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884). Public redistribution of the particular files requires separate review.

## Start here

Work in the local urdu-yomitan checkout. Read the Platts sections of [M16](milestone16.md) and [M17](milestone17.md). Inspect several source pages from both volumes at original resolution before choosing a method. Check the local paths in render17.py and fresh17.py. The offline artifacts/Platts-finder.html is useful for inspecting page locations. Existing PDF text is a noisy finding aid. Do not use it in an image-only trial.

The 1,304 pages already have local renders. The unsolved problem is reliable entry transcription. Reuse cached results where possible. Inspect benchmark16.py, platts17.py, fresh17.py, ocr17.cjs, score17.py and reports/m17/scores.tsv. The local review tool is artifacts/community/Platts-review-17.html. The references in raw/platts15.tsv, raw/platts17.tsv and raw/platts-heads.tsv are provisional AI-assisted drafts. Preserve them unchanged. If private inputs are absent, report precisely which comparisons are unavailable.

## Prior evidence

|Method and set|Normalized head found anywhere|Entire normalized output equals head|
|---|---:|---:|
|Tesseract.js mixed English + Urdu block, original|8/40|0/40|
|Isolated Urdu strip, single line, original|17/40|16/40|
|Same strip approach, wider index|156/500|147/500|
|Same approach, later sample|19/48|19/48|

The mixed block contains other text by design. Score its head separately if extracted. The 40 and 500 overlap by 22 records. Don't pool these sets. Alternate alignment and thinning reduced original head hits to 12 and 11 respectively. English-only body processing reduced normalized best-span edits from 157 to 113 per 1,390 letters. Exact excerpts stayed at 18/40. The later sample had 91 edits per 1,291 letters and 19/43 exact excerpts. Five short excerpts were excluded. These metrics ignore surrounding text, punctuation and much orthographic detail. They cannot measure completeness or whole-entry accuracy. None of these sets is a new blind test.

## Design the experiment

1. **Diagnose cheap failures.** Inspect about a dozen existing successes and failures. Compare the original page, entry crop, isolated head and raw prediction. Count clipped or missing text separately from recognition errors. Try manually bounded headwords as a diagnostic ceiling on the same cases.
2. **Freeze a small, new page-level test before tuning.** As a starting budget use four development pages and four held-out pages, both volumes represented in each. Exclude previous sample pages where identifiable. Save selection method, seed, page IDs, hashes and exclusions. Use a full column or a fixed band of consecutive entries per page if pages are too dense. Count every entry starting inside the selected area, including difficult entries. Include context beyond the boundary to capture continuations. Keep adjacent continuations in the same split. Document coverage and difficult cases. Keep test images and answers out of tuning.
3. **Build independent references.** Have two readers transcribe the same bounded sample independently from images without predictions, existing drafts, external dictionaries or each other's answers. Log disagreements and retain disputed spans for human adjudication. If using AI readers, label the result provisional even when they agree. Report unresolved counts. No gold-standard claim without independent human checking. If resources are limited, reduce the area consistently before looking at results.
4. **Compare on identical inputs.** Preserve a reproducible local baseline. Try a materially different approach, preferably direct visual transcription of complete entries, and a hybrid if warranted. Compare full context with tighter crops. Separate experiments using dictionary hints or PDF text from blind readings. Log model, configuration, prompt, preprocessing, runtime, retries, manual steps and actual costs where known. Capture raw output before normalization. A manual chat demonstration establishes feasibility only.
5. **Evaluate once on the frozen holdout after locking the method.** Report correct entry starts, missed entries, false starts, splits and merges. Report strict and normalized whole-head matches for Urdu and Devanagari separately, transliteration including diacritics, full English text character error rate including omissions and insertions, and completely correct entries. Include numerators, denominators, abstentions, unresolved spans and results per page. Count missing entries against end-to-end recall. Compare like with like. Show failure examples and estimate correction effort. Never equate a word occurring somewhere in the output with a correct entry.

## Minimal image-reading instruction

> Transcribe only what is visible in this scan, in printed reading order. Preserve original spellings, scripts, diacritics, abbreviations, punctuation, sense numbers and cross-references. Do not translate, modernize, expand or complete missing text. Identify entry starts and continuations. Mark illegible spans explicitly and flag clipping. Return the supplied page and region IDs, literal text, and separately extracted Urdu, Devanagari, romanization and English fields where present. Leave absent fields empty. Distinguish unreadable text from absent text. Do not infer a headword from its meaning.

Retain volume, PDF page, region coordinates, reading order and links to the original pixels. Store normalized search keys separately. Never generate coordinates from guesses if a region is unknown.

## Optional subagents

Use narrowly scoped subagents if available. For blind readings give each a fresh context, anonymous image crops and the same neutral instructions only. Withhold OCR, project files, guesses and reference answers. Lock both outputs before comparing. A separate engineering agent can audit segmentation or scoring. The lead owns the split, integration and decision. Same-model agreement is correlated evidence.

## Deliverable and stop point

Provide commands, a results table, a small local image-to-output comparison sheet, a failure taxonomy, estimated review minutes per page and a recommendation. If the winner consistently improves whole entries across both volumes without increasing silent omissions or invented text, propose a larger independently reviewed validation batch. Otherwise identify the next bottleneck. If measurement is inconclusive, say so. No automatic promotion to Lafz and no full-book run. The pilot should inform future work on Farhang-e-Asifiya and Noor-ul-Lughat without assuming accuracy transfers.
