# Platts 1884 transcription baseline

**Decision — continue to a human-checked validation batch.** Read the full printed column at native resolution, retain the Urdu, Devanagari and roman forms together, then check them independently. Keep whole-word visual retrieval for finding similar print. None of these methods supports unattended publication.

**Zero entries were human verified.** All agreement and error counts below use provisional image-only readings. A and B are independent sessions of the same model family as the candidate C. They can infer the same missing text, share conventions or recall familiar text. The true accuracy and hallucination rate remain unknown. Complete means all five text fields under the [frozen protocol](../pilot19/README.md). Font, line layout and typographic spans need separate evaluation.

[Source scan](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) · [handoff](platts-ocr-pilot.md) · [code and replication](../pilot19/README.md). No DSAL, PDF text, dictionary correction, paid OCR, training or full transcription. The old index is used only for separate diagnostics. All readings, annotations, images, plans, source hashes, coordinates and comparison sheets stay under ignored reports/p19. No output enters Lafz or Yomitan.

## Why keep the transliteration visible?

Two fresh readers per condition copied the same 37 manually bounded Urdu images, shuffled in the same order. Every change of condition used separate sessions. Independent readers saw just roman or just Nagari. The Urdu pixels did not change. A and B had previously seen whole columns. Matching them can reward the same contextual inference. The unit is a reader–head observation with repeated heads, **not 74 independent words**.

|Visible beside Urdu|Strict vs A /74|Strict vs B /74|A=B subset /58|With Nagari present vs A /44|With Nagari present vs B /44|
|---|---:|---:|---:|---:|---:|
|Nothing|42|43|37|17|22|
|Roman|55|57|49|29|35|
|Nagari if present|52|46|43|25|24|
|Both if present|61|55|51|33|32|

Roman gave the most consistent improvement across comparison drafts. Against A the individual runs went from 23 and 19 to 27 and 28 of 37. Pairing by row and run number gives 14 gains and one loss against A, 15 gains and one loss against B. The net gain against A came from just four of 13 populated bands, including ten of the 13 additional matches on two pages. Separate readers can vary even when a cue is absent. In the 15 no-Nagari cases, Urdu-only scored 25/30 vs A and the nominal Nagari condition scored 27/30 on the same information. In another two-column Urdu-only sheet the two readers got 20 and 21/37. The isolated roman reader matched A on 26/37, the Nagari reader on 13/22. Both abstained on parts of seven words. A joint reading can mask ambiguity.

### New head-only check

Lock the comparison rules before drawing eight more disjoint bands. All 13 starts identified by the two new column readers agreed within the spatial tolerance, including 13/13 Urdu and roman and 8/8 Nagari. The fixed wider detector found all 13. Manually isolate the fields and use one fresh reader per condition. Only one head was from volume 2. Its difficult medial strokes account for the entire improvement. Three volume 2 bands contained no new head. Do not extrapolate a percentage gain.

|Method on the same 13 crops|Urdu strict /13|Urdu key /13|Nagari strict /8|Roman strict /13|
|---|---:|---:|---:|---:|
|Separate visual readers per script|11|11|4|11|
|Urdu with printed roman|12|12|—|—|
|Tesseract plain|8|8|3|1|
|Tesseract thin|10|10|1|1|
|Paddle plain|3|5|1|1|
|Paddle thin|3|6|2|1|

The roman-assisted reader resolved one abstention but still disagreed with both drafts on the form of heh. Both candidates were phonetically compatible. On the preceding 37 manually cut Urdu images Tesseract matched 12 strict heads with either treatment. Paddle matched 3 plain and 4 thin, or 12 and 14 after normalization. Thinning has no uniform benefit.

### Specialist Urdu model

As a post-hoc challenge we ran [Urdu TrOCR SI-26](https://huggingface.co/qandeelasim13/urdu-ocr-trocr-si26) locally on the same 37 + 13 isolated heads. The authors target clean single-line print. Both plain and thinned inputs gave **0/50 strict and 0/50 relaxed** against either draft. The plain outputs included multiple tokens on 24 single-word images, the thinned outputs on 22. Against A the distances were 259 and 247 edits per 250 Urdu characters. No sequence hit the 40-token limit. These are particularly poor candidates for faithful transcription.

A five-string Noto Nastaliq Urdu synthetic control got 1/5 exact. A tokenizer round trip passed, but the poor control leaves uncertainty about implementation compatibility as well as model quality and print mismatch. The stock loader failed on the local optional audio library and legacy tokenizer. The working path uses the checkpoint's RGB 384-pixel square preprocessing, byte-level BPE, four beams, CPU and batches of five. See the replication notes. This rules out this particular setup. It does not test every Urdu-specific model.

### What the verifier can confirm

The [checker](../pilot19/verify.py) uses the printed preface tables (volume 1, PDF 12–13). Compare consonants, long-vowel carriers, retroflexion, aspiration and marked digraphs. Allow specified collisions, doubling, nasal variation and optional boundary letters. Unsupported or uncertain symbols yield unknown where possible. A conflicting usable cue overrides unknown. Missing fields provide no evidence. This deliberately lossy screen never writes into a transcription.

Counts below use A. A disagreement is a different literal Urdu field, including missing fields. C, U and M here stand for conflict, unknown and compatible match to the cue. A compatible disagreement is a missed warning.

|Candidate|Cue read independently|Disagree C / U / M|Agree C / U / M|
|---|---|---:|---:|
|37 automatic Tesseract plain|Roman|19 / 8 / 0|1 / 1 / 8|
|Same|Roman + available Nagari|22 / 5 / 0|1 / 2 / 7|
|37 direct column reads|Roman + available Nagari|0 / 0 / 2|5 / 11 / 19|
|13 new Tesseract plain|Roman|4 / 1 / 0|0 / 1 / 7|
|13 new Tesseract thin|Roman|3 / 0 / 0|1 / 2 / 7|
|13 new Tesseract thin|Roman + available Nagari|3 / 0 / 0|2 / 2 / 6|
|13 new Urdu with roman|Separate roman|0 / 0 / 1|1 / 2 / 9|

On the 29 old Urdu heads where A and B agree, the two-cue screen on automatic Tesseract found 15 conflicts and five unknowns among 20 mismatches. It also flagged one conflict and one unknown among nine matches. For direct C both disagreements still passed. Both concern the four-dot retroflex glyph, which the checker collapses onto the same sound. A similar loss of distinction occurs for two heh forms. A human encoding policy must resolve these cases.

Using Tesseract’s **own** automatic cues yielded only one compatible candidate on 37, itself a disagreement. In the new 13, none of the four local engine and preprocessing combinations accepted a single head with its own cues. In a post-hoc shortlist test the four outputs together contained an exact A candidate on just 16/37 and 10/13. Independent roman left a single distinct compatible string on 19/37 and 4/13, of which 11 and 4 respectively matched A. This is useful evidence for review. Confidence cannot recover a spelling absent from the candidate set.

## Does the shape of a whole word help?

[Tesseract’s neural engine](https://github.com/tesseract-ocr/tesseract/blob/main/README.md) recognizes lines. The [PP-OCRv5 models](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.en.md) were given a complete word or line and decoded as a sequence with CTC. Neither required us to cut out letters. A different question, inspired by [word spotting](https://arxiv.org/abs/1604.00187), is whether one occurrence can retrieve another before decoding any letters. We tried a simple pixel method, without training PHOCNet.

For each crop remove small peripheral fragments, normalize its ink box to 160 × 56, blur, and rank every other crop by cosine similarity times the smaller-to-larger aspect ratio. Exclude the query itself. Compare labels only after ranking. At the exploratory 0.85 cutoff, count each query direction, including misleading matches for singletons. Counts are identical for strict and diagnostic Urdu labels in each set.

|Gallery|Queries with a repeat|Correct nearest, detail blur 1.25|Above cutoff, correct / wrong|Above cutoff, heavier blur 4, correct / wrong|
|---|---:|---:|---:|---:|
|50 manual heads from both trials|10|8|8 / 2|8 / 8|
|500 existing M17 index cuts|61|28|4 / 16|16 / 70|
|Same 500, 475 re-cut at native resolution|61|40|36 / 45|38 / 125|

All repeats were on the same page. No cross-page retrieval claim follows. In the 500, retain the old crops for 25 unmatched locations in the retrieval test. Separately, count all 25 as misses in the new OCR trial. Tesseract strict/legacy-normalized scores were 134/147 before, 141/149 after, 136/149 thinned, all out of 500. Even requiring equal nonempty plain OCR on both high-similarity crops left only 7/11 matching draft labels.

On the manual set, if the neighbor spelling were already verified, independent roman evidence for the query would keep all eight correct links and mark the two wrong directions conflict and unknown. This is a tiny retrospective simulation using neighbor draft A. **Four of the eight correct links led to a different roman reading.** Use matching to show a second view of the ink, never to transfer an entry, vowel, sense or origin. Larger galleries need indexed or locally restricted search, since this prototype compares every pair.

## Complete entries

We drew four development pages, eight test pages, eight further validation pages after changing the detector, and eight later head-only pages. Each draw balances volumes and early/late halves, excludes known prior samples and neighbors, and uses a fixed 440-pixel band in one column. Include every start whose origin center falls inside the band and transcribe through the end of the entry. Include no-start bands. Pages are the sampling units. This covers a range of print conditions but misses the ends of books and underrepresents very long entries crossing boundaries. The 37 full test and validation entries are too few for precise population estimates.

A and B read anonymous ruler-marked columns separately, without each other, prior drafts or machine output. C was another blind column reader. D was the lead reading the automatically detected individual crops. These were interactive Codex GPT-6 sessions. Preserve raw notes and original failed predictions. A is the fixed reference, B the alternate. Never choose whichever agrees. Detection pairs by y within 32 pixels, one-to-one. Compare trimmed NFC strings exactly, including punctuation. An illegible marker never earns credit. The full tail comprises everything following the first roman form, including punctuation, variants, grammar, etymology, cross-references, sense numbers and English. The protocol joins physical lines, retains line-end hyphens and puts shared braced matter once on the last member. A five-field match does not certify a facsimile.

### Frozen evaluations

Counts against A except where marked. The tail edit ratio is global character Levenshtein distance including every missed and extra entry. Blank fields receive no hits. The Nagari denominator counts entries with that printed field. No prediction introduced an extra main start. We observed no additional split or merged main starts among returned entries. That does not establish correct grouping of braces, variants or continuations.

|Split and prediction|Starts|Urdu|Nagari|Roman|Tail exact|Complete vs A|Complete vs B|Tail edits / characters|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Development C|13/13|13|11/11|12|9|8|8|7/1,597|
|Test C|20/20|18|12/12|20|18|16|17|3/1,296|
|Test D|7/20|7|3/12|7|5|4|4|659/1,296|
|Test Tesseract plain|7/20|3|1/12|0|0|0|0|795/1,296|
|Test hybrid|7/20|3|1/12|0|0|0|0|807/1,296|
|Validation C|14/17|14|10/10|14|10|10|6|415/1,466|
|Validation D|14/17|14|10/10|12|9|9|6|415/1,466|
|Validation Tesseract plain|14/17|5|2/10|1|0|0|0|719/1,466|
|Validation hybrid|14/17|5|2/10|0|0|0|0|683/1,466|

* The initial detector lost **13/20** starts because its search strip missed deeply inset left-column markers. On returned test entries D matched 4/7 and made 11 edits in 648 tail characters. The plain Tesseract result on those same tails was 147/648. Wider search with minor dust tolerance was locked for the next eight pages.
* On volume 2 PDF 492 the first embedded image was completely white. All frozen methods lost three starts and 407 tail characters. Independent readers read the same band of a composite render to restore the reference denominator. C matched 10/14 returned entries with 8 edits in 1,059 characters. D matched 9/14 with the same edit count. Re-reading only that band after recovery raised C to 17/17 starts and 12/17 complete vs A, 6/17 vs B. The third draw used a low-ink fallback. Inspect all page layers, including possible problems on PDF 506, before future sampling.
* On 38 historical pages the narrow detector matched 399/708 existing marker coordinates and the wider one 573/708. Among 566 with previous draft labels the counts were 372 and 540, the latter including 282/296 in volume 1 and 258/270 in volume 2. Extra overlap at the gutter gave no further gain. These are proxies against imperfect existing coordinates. They cannot measure the precision of all detected starts.
* A prior nonrandom check of 12 M17 cases found a missing head, neighboring script contamination and clipped ink. With M16 normalization, Tesseract matched 3/12 old strips and 1/12 by hand. Paddle reached 4/12 plain and 6/12 thinned on manual strips. Those findings did not transfer consistently.

### Per-page record

Each row is one frozen band. Read counts as matches against A. The local dev, test and validation page TSVs include every system and field. The last column is the number of entries with exact A/B agreement.

|Band|Volume / PDF / column / y|Entries|C starts|D starts|C whole vs A|C whole vs B|C tail edits / chars|A=B|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|d1|1 / 91 R 1400|4|4|—|2|4|1/220|2|
|d2|1 / 375 L 2400|2|2|—|2|2|0/67|2|
|d3|2 / 103 L 3400|3|3|—|2|2|1/638|3|
|d4|2 / 580 R 1920|4|4|—|2|0|5/672|0|
|t1|1 / 246 L 2400|3|3|0|3|3|0/78|3|
|t2|1 / 441 R 3400|2|2|2|1|2|2/184|1|
|t3|2 / 305 R 1920|2|2|2|0|0|0/145|2|
|t4|2 / 344 L 1400|2|2|0|2|1|0/135|1|
|t5|1 / 182 R 3400|3|3|3|3|3|0/319|3|
|t6|1 / 518 L 1920|4|4|0|4|4|0/267|4|
|t7|2 / 278 L 1400|4|4|0|3|4|1/168|3|
|t8|2 / 502 R 2400|0|0|0|0|0|—|0|
|v1|1 / 298 L 1920|2|2|2|1|1|4/162|1|
|v2|1 / 457 R 1400|0|0|0|0|0|—|0|
|v3|2 / 297 R 2400|0|0|0|0|0|—|0|
|v4|2 / 492 L 3400|3|0|0|0|0|407/407|0|
|v5|1 / 101 R 1400|4|4|4|4|1|0/109|1|
|v6|1 / 371 L 2400|2|2|2|1|2|2/457|1|
|v7|2 / 76 L 3400|4|4|4|3|2|1/74|3|
|v8|2 / 446 R 1920|2|2|2|1|0|1/257|0|

Head-only x1–x8 volumes and PDF pages in order were 1/160, 1/339, 2/52, 2/328, 1/212, 1/422, 2/142, 2/464. Starts were 4, 2, 0, 0, 4, 2, 0, 1. Both Urdu conditions differed from the drafts once on x6. Only the Urdu-only reading differed on x8.

### Repaired comparison, exploratory

Use the wider detector and composite fallback across the same 16 test and validation bands. Reuse the column readings with the v4 recovery only. D was not rerun. All listed methods have 37 starts. Every automated method used the same cuts. U, N and R give strict and relaxed whole-field hits. Denominators are 37, 22 and 37. Relaxed keys can erase distinctions and only diagnose variation.

|Reader or algorithm|Origin|U strict / key|N strict / key|R strict / key|Exact tail|Whole vs A|Tail edits / 2,762|
|---|---:|---:|---:|---:|---:|---:|---:|
|B|37|29 / 33|22 / 22|35 / 35|28|23|17|
|C|37|35 / 35|22 / 22|37 / 37|30|28|13|
|Tesseract plain|10|10 / 10|4 / 4|2 / 6|0|0|994|
|Tesseract thin|19|12 / 12|3 / 3|4 / 8|0|0|982|
|Paddle Latin plain|21|4 / 12|2 / 2|4 / 12|0|0|1,076|
|Paddle Latin thin|26|4 / 14|1 / 1|4 / 11|0|0|1,050|
|Paddle English plain|21|4 / 12|2 / 2|4 / 11|0|0|1,156|
|Paddle English thin|26|4 / 14|1 / 1|2 / 8|0|0|1,126|
|Hybrid|26|10 / 10|4 / 4|2 / 8|0|0|909|

Tesseract.js 6 used LSTM single-line heads, single-character origin, opening line and remaining block. Paddle used separate Arabic-script, Devanagari, English and Latin PP-OCRv5 mobile recognition models in ONNX Runtime on CPU. Roman and tail splitting is a simple first-token heuristic. Thinning is a 3 × 3 white maximum filter. The hybrid uses plain Tesseract for both heads, thinned Paddle English for origin and opening line, and thinned Tesseract for the rest. Field segmentation, decoding and reading order all contribute. These are results for this implementation.

C matched 28/37 (75.7%) vs A and 23/37 (62.2%) vs B, with tail edits 13/2,762 (0.47%) and 14/2,761 (0.51%). Against B, Urdu falls to 27 strict and 31 relaxed, Nagari stays 22, roman falls to 35 and tail stays 30. Against A, C matched 11/12 and 5/8 in test volumes 1 and 2, then 6/8 and 4/9 in frozen validation, rising to 6/9 in repaired volume 2. Reader differences are as important as small model differences.

## Omissions, unsupported readings and typography

* A and B differed on **14/37 entire entries and 19 fields**. C matched 20/23 on the A=B subset. Reference disagreements or notes affect 28/37. C left notes on 26/37 after recovery but no explicit illegible characters. Of 21 starts recovered by both C and D, they agreed fully on 12. Five of those 12 were disputed between A and B. The prespecified screen requiring C and D to agree everywhere with no notes or unknowns passed **one of 37**. Treat all cases as drafts.
* Against A, C’s repaired tails have four character deletions, zero insertions and nine substitutions. Whitespace token alignment gives two deletions, no insertions and eight substitutions per 454 tokens. Spacing can change these counts. The hybrid has 167 character deletions, 406 insertions and 336 substitutions (32.91% total edits), plus two false Nagari fields and one blank Urdu, three blank Nagari and one blank roman field. No confirmed invented complete sense surfaced. Insertions can be bleed or misalignment, and hallucinations can occur without a single insertion.
* Nine lines apiece from t8, v2 and v3 exercise dense continuations separately. C matched 23/27 physical lines with six edits per 1,476 characters and two illegible markers. B matched 24/27 with five edits and one marker. Tesseract plain matched 6/27 with 88 edits (5.96%), thinned 2/27 with 107. Paddle Latin plain matched 3/27 with 112, English plain 6/27 with 113. This explains why a good excerpt result can coexist with poor complete-entry performance. It does not test stitching across pages.
* Two additional readers examined four selected typography specimens covering six heads. Both identified the two shared braces, line counts and four underlined digraphs. They agreed without unknowns on 13/15 italic strings and on all counted content of 2/4 specimens. On v5 both abstained on a blotted syllable at a line break. All three earlier column readers supplied the same complete roman form there, with different levels of caution. This is a concrete risk of shared completion. The ink alone has not established whether that text is correct. Keep the line break, ink and any proposed expansion distinct.

### Local examples

Open reports/p19/compare.html with adjacent PNGs. Choose t3-2 for the four-dot glyph and conflicting Unicode encodings, v4-1 for the failed image layer, v5-2 for the shared brace and blot, t6-2 for underlining and v6-1 for dense text. Expand the script comparison to see how context changes readings. The page link opens the native page used for that reading. For the new head experiment compare row 3 and row 6 in trial-UR.png and trial-U.png. The first shows a gain, the second a remaining heh ambiguity. Word-pair examples are in word-pairs.png. Files ending in -comparison.png are saved offline browser views.

## Processing and review scenarios

The 38 historical pages produced 1,722 candidate markers, around 45 per page. Scaling the 37 test and validation starts over two roughly 4,800-pixel columns gives about 50 per page. Including the sparse head-only draw lowers that second estimate to about 45. Use **45–51 starts per page**, about 59,000–66,500 across 1,304 PDF pages, solely to budget. This is neither a census nor a statistical interval. Front matter, missed markers, long entries and false detections matter.

|Operation|Measured locally|Rough full-book scenario|
|---|---|---|
|Native image extraction|About 0.84 s/page over 38 old pages|About 18 min, plus slow composite pages|
|Automatic cuts and PNGs|2.64 s for 37 replay entries across 16 bands|About an hour at this rate, sensitive to I/O and repeated page loads|
|Tesseract, three scripts|6.43 s plain or 6.32 s thin for 37 entries, warmed|About 3.0–3.2 h per variant, excluding extraction. Allow 3–6 h for denser prose|
|Paddle CPU|22.62 s for 37, all four recognizers and both treatments|About 10–11 h for the full sweep, much less for a single configuration|
|Urdu TrOCR CPU|100 s plain and 215 s thinned for 50 heads. The latter overlapped the control job|About 33–37 h for plain heads only. Avoid projecting from the contended run|
|Word retrieval|About 0.7 s per 500 for both blur levels, excluding extraction|Use blocked search or a local index. A dense 66,000² float32 matrix alone needs about 17 GB|
|Direct visual reading|Interactive trials around 84–180 s per 20 test heads and 60–74 s per 14 validation heads|At 4–9 s/entry about 66–166 serial hours per reader before orchestration and usage limits|
|Human review|No human timing study|20–40 s per entry plus 30–60 s extra for 14/37 disputed cases gives about 24–53 min/page or 510–1,150 person-hours|

These are scenarios, not throughput guarantees. Review is likely higher if notes also require adjudication, and two complete expert readings would need separate budgets. Interactive timings are session observations, not a local deployable model benchmark. Parallelism, context limits, quota pauses, model loading and unreadable print prevent predicting a number of future usage windows. No paid API expenses were initiated. A usage interruption affected a typography task, which was completed on resumption. Raw images, engine outputs and disputed readings are retained.

## Recommended next experiment

1. Have an Urdu/Hindi historical-print specialist read the 37 entries, 13 extra heads and selected continuations from pixels before revealing predictions. Get a second independent reading of uncertain spans and record unresolved alternatives. Preserve meaningful historical glyphs, vocalization, line-end hyphens, underlines, italics, braces and uncertain spans in a transcription layer separate from search keys. Record person-time.
2. Freeze that encoding guide and a small new whole-column test balanced by volume, including continuations across columns or pages. Audit starts and page coverage separately from content. Require a page inventory, fallback renders and a visible warning for missing, blank or clipped regions. Check every unmatched region, every suspected insertion and a random sample of agreements.
3. Compare full-context drafts with independent roman and script readings. Use local OCR and whole-word neighbors to surface differences. Retain each observation and its coordinates. Measure false reassurance, unresolved spans and review speed against human references before considering any acceptance threshold. Continue to require a human decision before release.
4. For Farhang-e-Asifiya and Noor-ul-Lughat reuse image provenance, page checks, held-out sampling, independent annotation, retrieval and review. Relearn entry boundaries and typography separately, with script-specific evidence actually printed in each work. Do not assume a roman or Nagari cue exists.
