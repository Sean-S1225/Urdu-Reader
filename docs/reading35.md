# M35 · Reading and search

Open `artifacts/Lafz.html` for offline use. Compact is the new default. A saved design still takes precedence. Choose Compact in the view bar to try it. The local snapshot `artifacts/Lafz-M34.html` preserves the previous site. Both the local and public-preview dictionary payloads are byte-identical to their respective pre-change versions.

## Reading checks

* Try خیال. A source-linked example now follows its own numbered sense. Labels that apply to every sense appear beside the part of speech. Expand Wikipedia rank for counts across senses. Select an inflection to see its exact spelling in the active sources. The summary counts distinct spellings, so repeated grammatical slots do not inflate coverage.
* Try आम. The meaning shortcuts jump to mango, common and raw. A previous fallback displayed a sentence about a common chemical substance under mango. Entries sharing a spelling now require their own example for an inline preview. Spelling-only examples remain accessible through sentence search. The language and meaning of each credited source are preserved.
* Try फ़ेहरिस्त in the local build. Preview a credited Urdu example in the sidebar without turning on an entire collection. The linked spelling must have compatible part of speech, overlapping gloss and no explicit gender conflict. A sentence from another article illustrates the spelling. It may have another sense. The separate sentence-search link respects the active sources. Use browser Back to restore the first entry and direction.
* Try English main. Auto still checks English first. Shared unqualified exact glosses also credited by translation tables are folded into a disclosure. Longer definitions and labels remain visible. Qualifiers, provenance and the distinction between original and AI-assisted entries remain important.

## Search benchmark

[The test](../test35.cjs) compares the first surface returned for 32 typed readings in each of Urdu → English and Hindi → English. The old build matched 39 of 64 and the revised local and web previews each matched 64 of 64. These queries were chosen while developing the feature. This is regression coverage, with no general accuracy estimate. Separate UI checks exercise form retrieval, mistaken spellings, keyboard suggestions, homographs, source preferences, mobile widths and navigation.

* Try kitabein, ladkon, larkiyon and kutton. The index builds aliases for forms already present in a Reader entry or its visible paradigm. Both r and d can represent a documented ṛ. Nasal endings rank ahead of shorter vocatives when the user types n. Roman aliases are search aids and do not change the displayed source readings.
* Try pul and phool. Direct normalized readings outrank approximate results. An explicit Urdu or Hindi input enables one-edit suggestions after misses of 5–28 normalized characters. The reader chooses the correction. Prefix search uses a sorted key list and bounded candidate set. This can miss a popular completion outside the first 120 candidates.
* Both mohabbat and muhabbat reach محبت and मुहब्बत. The Reader supplies मुहब्बत. मोहब्बत is a fallback search alias. The site never fabricates an article for that spelling.

## Evidence and cross-script coverage

[Local audit](../audit35.py) uses the M24 headword screen and counts distinct contexts with the exact normalized single token. Each spelling pair counts once. Counts include fragments and homographs and do not imply the same meaning. Local figures include optional material even if disabled by default.

|Profile|Hindi only|Urdu only|Both|Neither|Different counts|
|---|---:|---:|---:|---:|---:|
|Web|1,835|188|520|4,735|2,409|
|Local|2,618|414|2,383|1,863|5,074|

For फ़ेहरिस्त and فہرست the local counts are 0 and 8. A sentence search can include variants and other forms.

Restricting experimental M24 conversions to a reading-supported dictionary link for every token left 254 Hindi-to-Urdu and 56 Urdu-to-Hindi drafts. Among attempted comparison pairs, normalized agreement changed from 91/115 to 43/45. The stricter test drops many difficult examples. The two differences involve ख़ोल versus खोल and بوچھار versus بوچھاڑ. A comparator may also be a variant. See the [original evaluation design](cross24.md). All drafts remain offline pending bilingual review.

The local forms.tsv separates the 10,990 changed, additional and disputed rows in the M33 comparison files. Of these, 100 source matches have repeated M32 evidence, 8,927 have source agreement without that flag, and 10 generated candidates have repeated support against the table. Another 1,953 differences or missing references stay on hold. The ten conflicts still need editorial review. None of these audit labels automatically authorizes inclusion. The M32 quarantine remains in force. A spelling hit does not verify case, number or a dictionary sense.

## Performance and release preparation

[Perf test](../perf35.cjs) ran three fresh browser contexts per target in desktop Chromium with a 390-pixel mobile viewport. Each context performed ten native-script navigations. Figures are medians. Ready includes parsing and indexing. Lookup includes routing to a rendering frame. Heap is JavaScript memory sampled at readiness and can vary with garbage collection. The timings preceded the final English disclosure and raw gzip fallback.

|Build|Ready|JS heap|Lookup|
|---|---:|---:|---:|
|Earlier offline|3.30 s|262 MiB|33 ms|
|Updated offline|2.38 s|263 MiB|33 ms|
|Web profile on localhost|1.79 s|204 MiB|17 ms|

The standalone decoder avoids a large intermediate array. Steady memory remains a concern. Before a mobile release, profile on physical Android and iOS devices and split definition bodies from the search index. Keep language direction and the existing URL contract across clients. Native headwords use /word/ plus the encoded spelling, with lang for explicit directions. /sentences/ uses the same scheme and adds match where needed.

[Packaging](../preview35.py) checks the web profile, current asset names, hashes and size limits. The review ZIP contains the HTML shell, three fonts, one core and 32 deferred note shards. Serve at the site root with an index fallback for dictionary routes. Support either raw gzip assets or Content-Encoding gzip. The [archive test](../test-preview35.cjs) intercepts browser requests locally. No hosting account, deployment or network sharing was involved.

A static-only pilot could cost $0 for asset requests under [Cloudflare Workers static asset pricing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/). The 7.47 MB compressed core fits its [25 MiB per-file cap](https://developers.cloudflare.com/workers/platform/limits/). A custom domain and dynamic services would be separate costs. At 10,000 cold starts the core alone would transfer about 75 GB. Keep the domain root and deep links cache-aware. Before publishing, audit source notices and attribution against the [distribution rules](../distribution.py), check that only the web manifest is served, test slow networks and assistive technology, and confirm current hosting terms. Never serve the development directory.

## First Claude handoff

Reviewed all three research reports. Accepted the work as provisional research. The next batch of 60 forms is ready for the next Claude run. The pilot contained the expected 15 cases per language. Against the shuffled input, 17 decisions favored the generator, eight the source table, two allowed both and three were uncertain. Both cases with repeated M32 evidence agreed. These counts are too small to estimate accuracy.

The 37 image readings agreed with provisional Platts draft A on 32 Urdu headwords exactly and 37 after folding Arabic yeh to Urdu yeh. Against B these figures were 27 and 31. Strict Devanagari agreement was 20/22 against each. Roman readings agreed on 8/37 against A and 7/37 against B. Neither draft is a human reference. No transcriptions entered the dictionary.

The [CSaLT paper](https://arxiv.org/html/2409.11252v3) describes 471 recorded Urdu conversations or segments totaling 1.3 hours. The [dataset listing](https://huggingface.co/datasets/urdu-asr/csalt-voice) and [Josh Talks Hindi catalogue](https://ai.joshtalks.com/catalogue/conversational-audio-hindi) did not establish excerpt permissions for Lafz. [EMILLE restrictions](https://www.lancaster.ac.uk/fass/projects/corpus/emille/LICENCE.HTM) also warrant a hold. Keep [IndicVoices](https://huggingface.co/datasets/ai4bharat/IndicVoices) first for a future access and rights review. No material imported.

## Reproduce locally

Use the existing M32 standalone builds, M24 and M33 reports, Node 22 and the sibling Yomitan Playwright install. Preserve the old offline build once if benchmarking. Use a full website.py build instead of shell-only if source data changes.

```sh
cp -n artifacts/Lafz.html artifacts/Lafz-M34.html
python3 website.py --shell-only
python3 build16.py
python3 preview35.py
python3 audit35.py
python3 check14.py
python3 check15.py
node test35.cjs Lafz-M34.html
node test35.cjs
node test35.cjs Lafz-web-preview.html
node test-preview35.cjs
node perf35.cjs
node test16.cjs
node test22.cjs
node test24.cjs
node test32.cjs
```
