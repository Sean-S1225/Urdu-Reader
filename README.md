# Urdu Reader 2 and native Yomitan support

Local experiment · 16 December 2026 · Milestone 3 and initial Milestone 4

[Reading checks](try.html) · [Lookup report](reports/index.html) · [Browser evidence](reports/browser.json) · [Audit](docs/audit.md) · [Sources](SOURCES.toml)

## Install and check

1. Use a separate Chrome profile with one Yomitan extension. In chrome://extensions enable Developer mode and choose **Load unpacked**. Select the already extracted **artifacts/chrome-test** folder containing manifest.json. This is the exact packaged build tested here. Alternatively unzip [the development build](../yomitan/builds/yomitan-chrome-dev.zip) into a new folder and load it. If already using the sibling yomitan/ext source directory, reload that extension instead.
2. In Yomitan settings select **Urdu (ur)** and apply the recommended settings. They select **Word** for both scan and search resolution and append ۔ and ؟ to sentence terminators. Skip the punctuation item if previously added. For an existing Urdu test profile, switch away and back to see the prompt. Refresh your reading tab.
3. Import [Urdu-Reader-2.zip](artifacts/Urdu-Reader-2.zip) directly as a ZIP under Dictionaries. Check **1 enabled** in the isolated profile. In the browser tests import completed with 0 enabled until we toggled the dictionary. Keep POS filtering and dictionary deinflections on. Disable other dictionaries for comparison. The old Reader ZIP can coexist under its original title.
4. Open [try.html](try.html). Chrome requires Allow access to file URLs for local pages. Hold Shift over the middle of the highlighted word. In the second section كتاب should show کتاب first. The spelling with Arabic kaf has no exact bank key. The fully marked کِتَابوں already has one, so success there alone does not demonstrate normalization. Try کریں for a native-only check and انتخابات for the added formal plurals.
5. If the first section fails, inspect the enabled dictionary and page access. If only normalization fails, confirm the active extension and language. If hovering at the right edge works but the middle fails, check word scanning, reload the updated build and refresh the tab. No original browser profile was inspected.

## Browser verification

Playwright 1.49.1 launched bundled headless Chromium 131 with a temporary profile. The test opened the extension settings, applied recommendations, imported the compressed ZIP through the file input, enabled it, and loaded the exact test HTML on an intercepted HTTPS origin. It used real Shift and pointer events. Both the source directory and the extracted development build passed 11/11 midpoint hovers and 4/4 mock note submissions. [Arabic kaf screenshot](reports/kaf.png) · [Verb screenshot](reports/verb.png) · [Packaged run](reports/packaged.log)

The popup save action rendered and posted expression, glossary, sentence, cloze prefix, body and suffix to a disposable loopback mock on a random port. Tests assert source preservation for كتاب, کِتَابوں, کتابوں and کریں. In a three-sentence line the last target produced only براہ کرم یہ کام کریں۔ and the lemma کرنا. The screenshot captures RTL prose and an English popup. Full phrases پڑھتی ہے and گئی ہیں legitimately outrank the single words in these fixtures and are selected with their auxiliaries. The configured popup preview logged transient displaySetCustomCss frame errors during setup. Lookup and mock saves passed. Live Anki, installed Chrome, Firefox, real-site layouts and the user's personal settings remain untested. No existing data was changed.

For a live check use a separate unsynced Anki profile and temporary deck. Map fields to {expression}, {sentence}, {cloze-prefix}, {cloze-body}, {cloze-suffix}, {glossary}. Use dir="rtl" lang="ur" on Urdu fields. Verify prefix + body + suffix reproduces the sentence. For وہ کتابوں کا مطالعہ کرتا ہے۔ expect کتاب, کتابوں and an English book gloss.

## What changed

Yomitan master base 93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b. Local branch prototype/urdu has commits 8100357, 76c1f4b and 33c71db. [Full patch series](artifacts/yomitan-urdu-series.patch). The shared DOM scanner and word-search boundary regex now preserve Arabic combining marks and join controls inside words. The shared logic can also affect other scripts using joiners. The Arabic transform rules were left unchanged.

The Urdu transformer uses a single step and final grammar flags n, v or adj. It handles habitual participles, oblique infinitives, imperative and subjunctive candidates, noun plural/oblique endings, variable adjective forms and nine irregular perfectives. Productive rules require a single Urdu stem of 2–40 letters. They do not parse syntax or all Urdu paradigms. Dictionary membership and POS checks remain essential. WTY has empty rules and cannot use the POS-gated candidates with standard filtering.

Reader 2 keeps 9,100 gloss-bearing rows and indexes source-listed noun plurals outside inflection tables. Its 59,332 rows have 57,936 distinct keys and 50,569 verified links, 412 more links than v1. The source remains the [Kaikki Urdu extract](https://kaikki.org/dictionary/Urdu/). No Hindi-derived additions or restricted historical records were shipped. The reproducible ZIP SHA-256 is e962864edc8ec1c757a46327f1dfd5b38b6988f954560ae766db529784a89000.

## Results

|Configuration|Useful out of 109|First|News subset out of 49|
|---|---:|---:|---:|
|WTY, Any|49|45|25|
|WTY, Urdu|55|51|25|
|Reader 1, Any|78|71|33|
|Reader 1, Urdu with new rules|86|78|34|
|Reader 2, Any|82|73|36|
|Reader 2, normalization only|88|79|36|
|Reader 2, full Urdu|90|80|37|

The original Reader 1 normalization-only run gave 84 useful and 77 first. The 109 positives are now regression cases. English cue matching accepts singular arrangement for plural arrangements, a scoring correction for انتظامات. Results require a full-span lemma, expected POS and English cue in the same group. Six artificial negatives gave zero full matches. Reader 2 with Urdu returned 91 full-span hits, 90 useful within three groups and 80 useful first. Median / p95 translator times were 0.44 / 0.89 ms in simulated IndexedDB, up to six keys queried. These times exclude the browser UI. [All cases and definitions](reports/index.html)

The new [UD development diagnostic](reports/diagnostic.json) compares the same Reader 2 dictionary and normalization with and without the native transformer. It selects every distinct single-word noun, verb or adjective (surface, lemma, POS) triple differing from its lemma in the development split, excluding surfaces already tested. On 495 cases exact corpus lemma and POS recovery rose from 216 to 253, including 29 more nouns and eight more verbs. No previous matches were lost. There were nine additional same-POS analyses differing from the corpus, including ناموں → نامہ. Some corpus labels are noisy. These are neither reviewed sense scores nor a population estimate. The 19 adjective cases showed no improvement. [Diagnostic summary](reports/diagnostic.txt)

Remaining problems include 13 missing lemmas, four missing compounds, one sense gap and one token boundary artifact. Ten useful groups rank below the first result. In particular اچھی now splits readings of اچھا by inflection chain, placing the adjective below other senses. Explicit links can return every homograph even when the native rule has the correct POS. Prioritize disambiguating linked targets and validating noun classes before broadening suffix rules.

## Source investigation

[sources_check.py](sources_check.py) cross-checks Urdu-tagged forms from the [Kaikki Hindi extract](https://kaikki.org/dictionary/Hindi/) against Urdu-UDTB training tokens. Among 7,445 unique spellings in the selected categories, 3,569 were unindexed in Reader 2 and 378 appeared in training prose. [Local review queue](reports/source-review.tsv) includes counts, Hindi words, source sense IDs and candidate glosses. High-frequency examples include تک, دوران, علاوہ and مطابق. Attestation of spelling does not establish sense or grammatical equivalence. For instance دوران has multiple unrelated candidate senses. Native review is needed. No candidate was added to the ZIP.

UD Urdu-UDTB, IIIT-H and Bhat et al., CC BY-NC-SA 4.0, revision f2a5fc0980bb2d6bfd2e152d5a04953addec3881. Keep diagnostic data and training counts separate from releases. See [manifest](SOURCES.toml) for input hashes, obligations and unresolved rights. Local builds only.

## Reproduce

Python 3.11, Node 24.19, npm, Git, curl and unzip. Use sibling Yomitan and UD_Urdu-UDTB checkouts at the revisions above. In a fresh clone apply the full series with git am on the base revision. Do not apply twice. Preserve raw snapshots because rolling downloads are hash-checked.

```sh
cd ../yomitan
npm ci --ignore-scripts --no-audit --no-fund
npm run build -- chrome-dev
node_modules/.bin/eslint ext/js/language/ur/*.js ext/js/language/language-descriptors.js ext/js/dom/dom-text-scanner.js ext/js/language/translator.js test/dom-text-scanner.test.js test/language/urdu-*.js ext/data/recommended-settings.json
npm run test:ts:main
npm run test:ts:test
npm run test:unit
npm run test:json:types
export PLAYWRIGHT_BROWSERS_PATH=/private/tmp/urdu-playwright
node_modules/.bin/playwright install chromium --no-shell
cd ../urdu-yomitan
python3 build.py --v1
python3 build.py
python3 audit.py
python3 run.py
python3 corpus.py
python3 report.py
python3 check.py
python3 sources_check.py
node browser.cjs
# To verify a packaged build, extract it into a fresh folder first.
node browser.cjs artifacts/chrome-test
```

Changed-file lint, both TypeScript checks, 5,064 unit tests (46 skipped), 136 JSON checks, build, schema validation and importer integration passed. The harness creates a transient Vitest file in the sibling checkout. Run separately from full-suite tests. The browser script uses the test runtime under PLAYWRIGHT_BROWSERS_PATH. Generated artifacts and raw data are ignored. [Earlier milestone notes](docs/milestones-0-2.md) describe the original results.
