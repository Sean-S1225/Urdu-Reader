# Lafz reading, search and language pilots

## Start with the same word in three views

Open `artifacts/Lafz-Reading-Room.html`. The screenshots compare خیال at desktop and phone widths. The selector changes the query opened by each card. Each launcher opens the same self-contained Lafz file. Keep the launchers beside it. The developer server needs a relaunch after rebuilding. It serves the app directly with the same view switcher.

|View|What to compare|
|---|---|
|Reference|Headword in the margin, compact meanings and forms, stacked at narrow widths|
|Modern|Default green layout with numbered meanings, a single featured example, linked spelling and related information|
|Study|Center-aligned word and example first. Hide and reveal meanings for recall.|

View changes preserve the current search. Settings include the last chosen layout and explicit direction. Recent text searches remain opt-in. The optional navigation language preview is under Sources → Reading. It changes the main controls, reading direction of the header and input hint. Explanations and most of the interface remain English.

## Search tests to try

|Input|Direction|Expected behavior|
|---|---|---|
|main|Auto or English → Urdu|English translations or gloss matches|
|main|Urdu → English or Hindi → English|میں or मैं|
|phul, phuul, phool|Urdu → English|پھول first|
|pul|Urdu → English|پل first, پھول offered separately|
|kheyal, khayal, xayal|Urdu → English|خیال|
|fihrist, fehrist|Urdu → English|فہرست, using Reader or enabled English table readings|
|kitaabain, likhta hoon|Urdu → English|Attested plural or habitual form leads to the lemma|
|اَزادی, مےں|Auto|Fallback to آزادی or میں after an exact miss|
|फेहरिस्त|Auto|Offer the spelling फ़ेहरिस्त|
|پھول|Urdu → Hindi|Follow a direct link to फूल and swap back|
|went, children, books|English → Hindi|Offer go, child, book when present in enabled sources|

Auto tries English titles, strong English gloss matches and possible English base words before Roman fallback. Choose a native input direction for ambiguous Latin spellings. Switching script on submission can change the selected direction. The swap button carries a unique linked script counterpart across when available and otherwise clears the input for the new direction. A short suffix list indexes existing forms. It cannot handle arbitrary Roman sentences or reproduce every dialect. Roman readings and approximate candidates are search aids. No definitions are synthesized.

Urdu ↔ Hindi shows linked dictionary spellings. Shared glosses require matching part of speech and no explicit gender disagreement. A spelling-only result has no asserted translation. This feature does not cover every synonym or sense. English base suggestions combine spelling rules with optional WordNet 3.0 exceptions. The archive is hash-pinned and its notice appears under Sources. The literal query stays in place.

## Examples and attribution

Matching definitions with identical qualifiers and methods are grouped within a record. Identical citations can share a footer. Separate source records and homonyms remain distinct. English translation tables can be opened below a native entry. Source order, one-time reveals and AI labels remain available.

The featured sentence prioritizes an entry's own sense, moderate length, available translation, few labels and sentence punctuation. A small exclusion pattern limits some sensitive material. This heuristic cannot guarantee appropriateness or naturalness. Other articles' examples carry spelling-match labels. Linked Hindi or Urdu examples remain in their original script. For **فہرست**, use the local one-time preview to see a highlighted Tatoeba example without changing preferences. The Hindi spelling can find a Wikipedia example without nukta. Exact sentence mode retains exact normalized matching. Public preview excludes both optional collections.

## Research boundaries

- [Shared vocabulary and sentence experiments](cross24.md) cover 9,000 POS-compatible pairs. Of those, 8,233 have overlapping gloss evidence without a detected gender conflict in at least one pairing. The [offline lab builder](../lab24.py) reads the local experiments. Open `artifacts/Lafz-Script-Lab.html` to inspect 1,089 drafts and the withheld cases, filter by language and inspect token evidence. Unfiltered source text may include sensitive material. Nothing in the lab feeds the dictionary.
- [Morphology](morphology26.md) and corpus comparisons are offline diagnostics. Held-out agreement on comparable cells with changed spelling was 922/943 Urdu and 9,312/9,410 Hindi. Missing source cells remain unscored. No new predictive Yomitan rules or generated entries were released.
- [Pronunciation planning](audio28.md) covers pronunciation IDs and a proposed four-voice pilot. No synthesis or spending. Validate homographs, distribution rights, voice quality and British pronunciations before proceeding.

## New corpus and coverage audit

The [Google FLEURS dataset card](https://huggingface.co/datasets/google/fleurs) lists Urdu, Hindi and English and labels the dataset CC BY 4.0. We inspected text only. Readings by different speakers were collapsed by prompt ID. Every repeated ID in one language had consistent raw text across the inspected files. There were 1,374 IDs shared by all three languages. Equal IDs identify candidate parallel material. They do not establish word-level alignment or sentence suitability.

|Prompt audit|Urdu|Hindi|
|---|---:|---:|
|Unique prompts|1,644|1,702|
|IDs also in English|1,615|1,671|
|Additional public headword spellings appearing in aligned contexts|1,744|1,179|
|Pairs with 3–12 space-separated words on both sides|44|64|
|Additional headword spellings in short pairs|69|55|

The headword comparison uses whole normalized tokens absent from current public native examples. The longer material is better suited to a secondary reading collection. Inspect the short pairs individually first. Keep the splits out of any model training that will use the same benchmark. No transcripts have been imported.

|UD news training tokens, ordered buckets|Urdu|Hindi|
|---|---:|---:|
|Exact public headword|54,592|157,028|
|Reader form|22,409|72,907|
|English table target|3,353|3,494|
|Remaining majority proper name|6,136|10,756|
|New morphology candidate with matching majority lemma|592|24|
|Other known majority lemma|3,669|4,293|
|Other gap|10,110|10,052|

This local diagnostic uses public headwords, stored form links and translation targets before UI fallbacks. It excludes Extended. Surface buckets use the most frequent annotated lemma and POS per spelling. The Urdu spelling مےں alone accounts for 1,638 tokens in the gap bucket. The new search fallback is separate. Across the pinned Wikipedia counts, unscored or agreeing morphological predictions added possible surface hits for 338,468 Urdu tokens and 8,097 Hindi tokens. Homography can inflate those counts. The noncommercial news training material and resulting queues remain local.

## Release checklist

[release29.py](../release29.py) exports the source registry flags and a file allowlist with digests. The current web build lists 37 files totaling 10,231,898 bytes. HTML and the core pack together account for 7,747,889 bytes. The audit found one unlisted data file from prior builds. Stage from the allowlist only. Serve compressed JSON with gzip content encoding, cache immutable filenames and route word and sentence URLs to the shell. Never expose the development feedback bridge, private profile, scripts, reports or scans.

1. Review Wiktionary and Wikipedia attribution and share-alike obligations, CLDR, WordNet and bundled OFL notices. Check each recording independently before downloading or redistributing. The project registry flags are a screening aid. See [earlier source review](beta17.md).
2. Check spelling and gender conflicts with speakers. Independently verify a blind sample of conversions before release. Validate tense and POS classes separately before extending Yomitan.
3. Test keyboard composition, navigation, playback when available, bookmarks, contrast and slow first loads on physical phones. One Chromium desktop run reached readiness in 1.86 s web, 1.96 s local and 3.32 s file. The first search still depends on processing the core and building indexes.
4. Preserve separate opt-ins for research sources. Resolve upstream rights, attribution, privacy and hosting before any deployment.

## Reproduce

Use the [existing pinned inputs, fonts and Yomitan checkout](../README.md). The WordNet exception archive `raw/wordnet.zip` is optional for normal builds and required for this exact test suite. Use the project's Playwright browser path. For UI changes alone, `python3 website.py --shell-only` reuses both existing embedded dictionary payloads.

```sh
python3 website.py
python3 build16.py
python3 check14.py
python3 check15.py
python3 cross24.py
python3 lab24.py
python3 morphology26.py both
python3 -m unittest check_paradigms test_morphology26 check_audio28 check_cross24
node test22.cjs
node test24.cjs
node test-gallery22.cjs
node test17.cjs
node test16.cjs
node reading15-test.cjs
node website-test.cjs --review
python3 release29.py
```

Run the [audio inventory steps](audio28.md#reproduction) before the audio tests. Test22 captures the six screenshots needed by the comparison page. The nine FLEURS text files are optional, used only for the coverage experiment. The builder checks [the pinned hashes](fleurs29.json).

```sh
mkdir -p reports/m29
for locale in ur_pk hi_in en_us; do
  for split in train dev test; do
    curl -fsSL "https://huggingface.co/datasets/google/fleurs/resolve/main/data/$locale/$split.tsv" -o "reports/m29/$locale-$split.tsv"
  done
done
python3 coverage29.py
```
