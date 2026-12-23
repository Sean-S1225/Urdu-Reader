# M38 · Research review before the next batch

Continue image transcription as provisional research. Keep the monolingual pilots locked. No submitted file was executed, rewritten or integrated. No changes to the schedule or the website's lexical data.

## What passed

The 90 M36 jobs have canonical outputs matching the requested schemas. The strict directory checker still flags 72 runs for 209 extra top-level files or directories, including working scripts, partial rows and six correction notes. Some notes explicitly describe post-submission changes. Preserve the originals and review corrections separately. The inventory mode in [review38](../handoff/review38.py) records the extras and reads only the specified outputs. It does not approve runs. The default checker remains strict.

The 48 full Platts columns contain 1,117 starts. 22 entries contain an explicit unreadable character in a transcription field. Each of the ten empty tails has a note describing shared text under a brace. Verify those joins against the images. I spot-checked opening passages on volume 1 PDF page 113 left and volume 2 page 485 left. The visible English openings agree in substance. The first includes a printed line break inside “in-quiry”. Preserve diplomatic text separately from any later reading version.

For 24 repeated columns, pair marker centers in order within 32 pixels. Maximize pair count and then minimize total distance. All 569 starts paired. Exact counts use trimmed NFC and exclude fields empty on both sides.

|Field|Same|Compared|
|---|---:|---:|
|Origin|565|568|
|Urdu|550|569|
|Devanagari|480|484|
|Roman|564|569|

The first left column alone shows variants of ہ, ھ and ة. Diagnostic folding raised Urdu matches to 553, leaving 16 differences. Do not collapse these distinctions automatically. Both readings can omit the same entry or make the same mistake.

On the 16 control bands, all 37 starts paired with both M19 drafts, using the recovered fourth validation band. Against A and B respectively, Urdu matched 28 and 25, Devanagari 22 and 22 of 22, Roman 34 and 34, complete tails 26 and 24. Inspect the English and embedded text before scaling publication. Character differences include punctuation. These figures do not measure meaning errors.

The unclaimed M37 Platts briefs now require specific glyph checks, notes for empty full tails and direct JSON checkpoints. Finish all corrections before submission. Check the first completed columns and repeat cohorts before publication.

## Other research

The six new reports include two proposed page lists. Each has 20 distinct URLs across four volumes. Both authors used title-prefixed IDs. The downstream briefs now recognize that format and require a matching row position. The checker verifies ordered IDs and distinct URLs. It does not verify scan identity or grant permission. The Asifiya report describes a mixed Toronto set and the Noor report flags a missing page and uncertain provenance. Treat these as leads. Independently check editions, the 40 actual images and terms before accepting either edition. Both groups of 40 dependent jobs remain locked.

Combining both earlier morphology runs and the six M36 runs gives one decision for each of 271 original disputed cells. Reversing the A/B shuffle against the M33 files gives 141 rule, 73 table, 21 both, 3 neither and 33 uncertain. Among cells with matching M32 reviewed contexts or repeated tags, Claude supported all ten corresponding rule choices and two table choices. One table choice for कालाधन remained uncertain. Review by lemma and sense, including gender and alternative spellings. These are correlated judgments, not 271 independent words. No quarantine changes.

## Repeat locally

Run from the main checkout with the corresponding worker archive intact.

```sh
python3 handoff/check36.py
python3 handoff/review38.py
python3 handoff/check37.py
```

The first command deliberately exits nonzero on the extra files. Inspect its findings separately. The second writes the discrepancy list, file inventory and case-level morphology evidence to reports/m38/review.json. Keep the report private. Do not run worker scripts.
