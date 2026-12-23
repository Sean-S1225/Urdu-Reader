# M39 · Coverage, historical sources and learner pilots

## What would a noncommercial edition buy?

[Measurement](../coverage39.py) compares enabled exact headwords, indexed forms and translation targets in the browser with the union of those keys and local IndoWordNet concept archives. English counts use distinct English translation-table labels versus English concept lookup keys. English gloss search can already find some. No extra data entered the site.

|Measurement|Urdu|Hindi|
|---|---:|---:|
|Browser keys before concepts|44,369|126,426|
|Concept headword keys|24,717|54,375|
|Additional normalized keys|18,028|39,925|
|Of those, single tokens|8,920|31,098|
|Concept records on new keys|21,737|48,698|
|Concept records on known keys|13,951|23,962|
|Additional English keys|17,278|14,236|
|News training slice|79.707% → 83.539%|90.284% → 92.699%|
|Wikipedia|80.348% → 83.644%|86.055% → 88.925%|

News token totals were 100,861 and 258,554. Wikipedia totals were 40,957,820 and 43,235,141. This is exact surface retrieval. Each input occurrence contributes once, with no credit for splitting a phrase, relaxed spellings, lemma inference or choosing the correct sense. The news data is for diagnostics only. All archived keys are passed through the browser normalization rules before comparison. Pronunciation and spelling variants can still inflate apparent novelty. The source adds no aligned example sentences in these packs. 86 local Editorial spellings overlap Urdu concepts. Replacing their definitions still requires matching the intended sense. The web candidate contains zero Editorial definitions.

For example, مقام has a useful place sense and many other links including Rama. ایل has a link to eel. A hit for the letter L in a news story could be misleading. Keep this collection optional and label concept links. Audit high-frequency misses in context first. The local top 200 new keys per sample are in reports/m39.

|Source|Decision for the beta|
|---|---|
|[CFILT English links](https://github.com/cfiltnlp/IWN-En/blob/main/LICENSE)|Keep local. CC BY-NC-SA 4.0 requires an assessment of actual use including any relationship to paid products. Removing ads alone does not establish that use. [CC explanation](https://wiki.creativecommons.org/wiki/NonCommercial_interpretation)|
|[Hindi WordNet](https://www.cfilt.iitb.ac.in/wordnet/webhwn/)|The site distinguishes software and lexicon licensing. Investigate a separate monolingual distribution and obtain the actual licensing text with the data. Do not assume this grants rights to the English mappings.|
|[CLE Urdu WordNet](https://cle.org.pk/clestore/urduwordnet.htm)|Academic access is insufficient evidence for broad public distribution. Seek separate permission before adding.|
|[Wiktionary](https://en.wiktionary.org/wiki/Wiktionary:Copyrights)|Retain per-entry attribution, changes and [share-alike](https://creativecommons.org/licenses/by-sa/4.0/) notices. Check imported examples individually before a paid course.|
|[Tatoeba](https://tatoeba.org/en/downloads)|Prioritize separately credited direct pairs for the next sentence pilot. Check per-record text and audio licenses separately. Avoid inferring that two translations illustrate the same sense.|

## Platts

[Local viewer generator](../handoff/platts39.py) pairs 1,117 main entries with available second readings and 17 opening continuations from M36. The resulting reports/m39/Platts-review.html references the pinned local strips and should stay beside the reports directory structure. Click an image to zoom. 114 records are flagged, including 30 head disagreements, 22 with explicit unreadable spans, 10 empty tails, 47 final rows and 17 continuations. Flags overlap. Volume 1 PDF page 287 right has no new entries. Its long opening continuation must survive assembly. The viewer reads reports as escaped data. Nothing is accepted from the viewer.

The 48 primary jobs logged 1.66 hours between claims and submissions in aggregate, median 121.5 seconds per column. A rough extrapolation for 200 comparable primary columns is 6.9 active hours, excluding queue gaps, repeats, notes, joins and editing. Whole-book time remains uncertain.

On the 37 controls there were 11 and 13 nonidentical definition tails versus A and B. Two and three respectively differed only in whitespace. The five comparisons that changed ASCII letter or number sequences were all in Romanized material, including Sāvan versus Sāwan. Other mismatches included Devanagari etymologies, Urdu glyphs and punctuation. I found no clear English definition rewrite among these differences. The controls cannot detect omissions common to all three readings.

[Embedded inventory check](../handoff/glyph39.py) reads the pinned model files. Both Urdu and Arabic-script Tesseract contain 17 of the 18 inspected signs including ژ ۓ ۂ ۃ. Both lack ؎. The Arabic-language model lacks all 18. This corrects the provisional conclusion based on a separate training character list. Inclusion does not prove that a glyph will be read correctly.

Next compare the [OpenITI printed Urdu](https://doi.org/10.5281/zenodo.14585602), [Arabic-script](https://doi.org/10.5281/zenodo.7050270) and [Persian](https://doi.org/10.5281/zenodo.7051644) Kraken models on matched untouched crops. I checked the Zenodo records, not the models. The record for Urdu says Apache 2.0 while Claude reported a different file-level notice. Verify this discrepancy before redistribution. Do not transfer reported error rates to Platts.

## Monolingual books

[Metadata check](../handoff/locators39.py) found all 40 proposed image indexes in range across eight volumes. In the [Toronto set](https://archive.org/details/farhangiafiyah03amaduoft), the four catalogs all say 1908. Claude read 1898 on the third title page. Fifteen Archive page labels differ from the reported printed numbers and five are absent. For [Noor](https://archive.org/details/noorullughat-v1), the four metadata dates are 1924, 1927, 1929 and 1932. All four records carry a Public Domain Mark. No proposed printed number can be confirmed from the scan XML. The [combined item](https://archive.org/details/NoorulLughatwithContents) has separate reports of mixed layouts and gaps. Keep both gates closed until direct image, edition and reuse checks are complete. No monolingual scans were added.

## Morphology

[Review-only generator](../morphology39.py) groups all 271 decisions into 117 language, lemma, POS and gender groups. It tests a gender conflict for سزا and internal agreement for कालाधन. Four slots gain alternative predictions and four unsupported slots abstain. The remaining 263 stay unchanged. Three alternatives match repeatedly supported table cells and one has single tagged evidence. The three neither judgments concern प्रातः and हरिमा. Check usage and whether those plurals are productive. No public overrides, quarantine changes or external edits.

## Core vocabulary

[Selection](../core39.py) found 308 Urdu and 2,913 Hindi distinct translated pairs after a simple short-sentence screen of public Reader data. Given the first 500 Wikipedia-ranked written forms, 43 Urdu pairs and 125 Hindi pairs had exactly one unknown normalized form. Only 17 Urdu and 38 Hindi distinct targets also matched the article head and marked span. With the news top 500 those counts were 17 and 48. At Wikipedia rank 1,000 the counts were 23 and 120. These are cross sections, not cumulative deck sizes. The current corpus cannot sustain a strict 5,000-word course.

The [10-note sample](../anki39.py) uses a stable identifier per target. Import either the APKG or the two-column [Anki text file](https://docs.ankiweb.net/importing/text-files.html) into a test profile. The sample assumes 500 familiar forms and introduces one new surface per sentence. Inflections, grammar and polysemy still need learner review. Source links and AI selection labels are on the answer. The two exports are alternatives, importing both can duplicate cards. The package passed SQLite integrity, unique ID and sequence checks. No live collection was changed.

The ten Urdu targets and sentences total 260 Unicode code points. At the [listed one-credit rate](https://elevenlabs.io/pricing), one reading each is roughly 260 credits. The same average across 5,000 would imply 130,000 credits per voice before retries. Verify actual billing, pronunciation and distribution terms before recording. No speech was purchased.

## Arabic

Twelve [research briefs](../handoff/arabic39.py) follow existing work. Start with MSA, compare [Kaikki](https://kaikki.org/dictionary/Arabic/index.html) and [CAMeL Tools](https://github.com/CAMeL-Lab/camel_tools), and separate the MIT software grant from model and lexicon rights. [PADT](https://universaldependencies.org/treebanks/ar_padt/index.html) lists CC BY-NC-SA 3.0. Keep it out of commercial builds. Test segmentation, ambiguity, roots and weak verbs before sharing the dictionary interface. No Arabic data was imported.
