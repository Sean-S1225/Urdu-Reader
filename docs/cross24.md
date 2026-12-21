# M24 · Can we share examples across scripts?

The experiment uses the public web preview's Urdu Reader and Hindi Reader extracts, without Extended, private collections or a network service. Run `python3 cross24.py` after building `artifacts/Lafz-web-preview.html`, then `python3 check_cross24.py`. All drafts stay under `reports/m24/`. **Open compare.html there to inspect 115 attempted renderings**, with mismatches first. These unfiltered examples may contain offensive language.

## What the headwords tell us

There are 9,000 distinct pairs of spellings where Hindi explicitly links to an Urdu form and the two entries have matching parts of speech. For 8,233 of these, at least one entry pair also shares an exact English gloss component after lowercasing and splitting at commas and semicolons, with no observed gender contradiction. These are candidates. An English gloss can be polysemous. We never infer that every sense is shared.

The source has 10,401 linked entry pairs including homonyms. Across all of them 138 have disjoint explicit gender labels and warrant inspection. Among the 8,858 entry pairs passing the gloss and gender screen, the following fields appear on just one side. Counts repeat entries linked to several records.

|Field|Present only on Hindi side|Present only on Urdu side|
|---|---:|---:|
|IPA|4,873|145|
|Etymology|4,294|70|
|Inflection grid|3,953|102|
|Explicit sense gender tag|2,086|15|
|Example attached to an entry sense|1,507|75|
|Multiword spelling|1|483|

Differences in spacing alone can explain the last row. Compare gender with other records before editing, as labels on forms or translation tables are outside this count. Keep frequency, regional usage and pronunciation separate. Review `links.jsonl` with the sense IDs before considering a merge.

## Transliteration trial

The engine retains the source and its URL. Each unique example, including fragments, gets one record with a trace and a nullable draft. It uses explicit headword links and consults supplied Roman readings when token counts agree. Candidate target spellings for a reading come from headwords and other examples. Conflicting and ambiguous cases can trigger abstention. Without a link, require a unique target spelling repeated in at least two examples and exclude a small set of risky spellings. Never display a partial draft. These safeguards still permit mistakes, especially when word boundaries differ or the lexicon lacks an alternative. English translations are used for evaluation grouping only.

|Direction|Completed drafts|Potential additional target headword spellings in context|Agreement on attempted pairs|Agreement on attempted equal-reading subset|
|---|---:|---:|---:|---:|
|Hindi → Urdu|896 / 5,116|765|50 / 58|35 / 35|
|Urdu → Hindi|193 / 708|66|41 / 57|32 / 32|

New contexts count exact normalized target headword tokens absent from the original target examples. Some may be homonyms. They are candidates for review only.

The check holds out all 202 English glosses with one unique example per side from the token-reading example index. Dictionary readings and links remain available. The 68 pairs with matching Roman token sequences are an easier subset identified using both readings. Their results should never be generalized. Agreement compares full normalized word sequences ignoring punctuation and Urdu short vowels. Shared source material, including potentially copied transliterations, prevents an independent accuracy claim. For instance, one source uses آسمان and its counterpart uses आकाश. A faithful rendering आसमान differs from the comparator. Conversely, matching sequences can repeat source errors.

The pilot declines आम even with the reading ām. It can distinguish پل by supplied pal or pul when the target readings are unique. It does not guess from English translations or make editorial decisions. Tests also cover میں, کل, unresolved tokens, mixed scripts and punctuation.

## Next gate

Keep these out of learner-facing cards until independent bilingual readers review an unseen sample covering both successful and rejected cases. Audit spacing, names, compounds, unfamiliar vocabulary and absent vowels separately. Measure preservation of every word and the intended sense, review disagreements, and retain the original with attribution for any accepted rendering. Use `candidates-hi.jsonl` and `candidates-ur.jsonl` for all traces and `check-hi.jsonl` and `check-ur.jsonl` for comparison pairs.
