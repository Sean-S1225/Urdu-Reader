# Compact and the first Lafz quality audit

Open `artifacts/Lafz-Compact.html` or choose Compact in Reading Room. Modern remains the default. Compact puts the headword, reading and grammatical labels beside the senses and examples on wider screens. The content stacks on phones.

## How many examples are there?

Count each source text once per language after collapsing whitespace. Include short phrases. Ignore repeated links to different senses. Local includes public and the optional collections. Exclude generated text and project candidates outside Lafz.

|Build|Hindi|Urdu|Total|With English|Without English|Hindi without Urdu match|Urdu without Hindi match|
|---|---:|---:|---:|---:|---:|---:|---:|
|Public preview|5,116|708|5,824|5,824|0|4,910|503|
|Full local|34,278|6,885|41,163|20,989|20,174|33,865|6,511|

A match requires at least one identical English translation after trimming. The last two columns include examples without English. Different English phrasings can hide valid matches. Different sentences can also have the same translation.

Of 5,582 distinct English translations in the preview, 4,876 occur with Hindi alone, 501 with Urdu alone and 205 with both. Those 205 connect 206 Hindi and 205 Urdu texts. Local has 17,545 distinct English translations with 350 shared. The [original trial](cross24.md) retained only the first citation per text, leaving 203 shared translations and 202 one-to-one pairs.

## What the sentence comparison measures

There are 896 Hindi-to-Urdu and 193 Urdu-to-Hindi drafts. Conversion abstained on 4,735 source examples. The 1,089 drafts remain outside dictionary entries. For the smaller comparison set, only 115 of 404 directional attempts produced a draft. 91 matched the normalized reference. No estimate of accuracy across the whole corpus follows from this.

I inspected the source, draft and comparison for all 24 differences. These are preliminary AI-assisted observations. Numbers refer to one-based rows in the pinned local M24 check files.

|Main reason to investigate|Hindi source rows|Urdu source rows|
|---|---|---|
|Source and comparison differ in word choice or construction|68, 80|7, 10, 80, 107, 116, 163|
|Number, gender, address or missing word already differs|16, 48|11, 136|
|Spacing, spelling, pronoun form or pronunciation needs review|81, 97, 189, 190|20, 29, 33, 51, 81, 88, 138, 180|

For instance, جنگل was rendered जंगल while the comparison used वन. Conversely, row 190 merits a spelling check for the last consonant in बौछार. A matching English gloss cannot decide either case. Have bilingual reviewers transcribe the same original independently and adjudicate differences, sampling agreements and abstentions as well. Retain the original, source link and review status. Do not treat a generated rendering as evidence of usage.

## Morphology

The [frozen M26 comparison](morphology26.md) had 119 disagreements for changed spellings. Including unchanged predictions gives 133 across 47 headwords. The following groups are triage labels. A disagreement can come from either side.

|Likely issue|Hindi|Urdu|
|---|---:|---:|
|Masculine ā class, 17 nouns with four disagreements each|68|0|
|Final halant before a dependent vowel|14|0|
|Final visarga|2|0|
|Unmatched singular including spelling variants|4|12|
|Plural pattern|12|2|
|Stem change|4|0|
|Final یا spelling|0|11|
|Final ع pattern|0|4|
|Total|104|29|

The generator treated देवता like लड़का. The table keeps देवता for the direct plural. Require class evidence before predicting such forms. نیا yielded نیی against نئی. No verb disagreement appeared in the comparable test cells. In development, eight verb differences involved a joiner and eight involved a truncated compound. Many cells have no reference at all.

The revised research generator drops a final Hindi halant before a vowel suffix, preserving unsuffixed forms. On replay it resolved 14 test and 36 development differences, with no prior agreement lost and nine changed cells lacking reference data. This is a post hoc check. Reserve fresh items for a new score. No predictions enter Lafz.

The site already withheld mismatched grids, but separate lookup links survived. The [lookup filter](../review30.py) withdraws 93 distinct headword–spelling associations across nine entries in each build. For example, ندی no longer points to لیکھنی. All nine entries and 15 senses remain. This precaution leaves original extracts and Yomitan packages unchanged. Revisit the filter on a source refresh. Other disputed source forms remain under review.

## Reproduction

Build both site profiles, run M24 and use the original M26 JSONL files for the baseline (generator at 8553e19). Run `python3 audit30.py` to count examples and write local conflict tables under `reports/m30`. Running the revised generator in place first will change the baseline. The audit covers 447 development and 133 test conflicts. The grid flag records whether an associated entry has any table. The links column checks for a reference spelling among its lookup links. Neither flag proves the exact disputed cell is visible. Run `python3 -m unittest test_review30 test_morphology26 check_paradigms` and the M22 browser checks after rebuilding.
