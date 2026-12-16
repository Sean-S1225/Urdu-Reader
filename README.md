# Urdu Reader 4 for Yomitan

An experimental offline Urdu–English dictionary builder and [native Urdu patch](patches/) for Yomitan. Source only. Builds, raw extracts, treebank data and generated reports stay local. The dictionary is provisional pending speaker and licensing review.

[Reading checks](try.html) · [Editorial decisions](lexicon/) · [Audit](docs/audit.md) · [Sources](SOURCES.toml)

**Testing Reader 4** — Keep the same native extension. Import `artifacts/Urdu-Reader-4.zip`, enable **Urdu Reader EN 4**, disable older versions and refresh the reading tab. Open `artifacts/try4.html` and try section 6. The original `try.html` still works for Reader 3. For a fresh checkout, [build first](#reproduce).

## Install and check

1. Use a separate Chrome profile with one Yomitan extension. In chrome://extensions enable Developer mode and choose **Load unpacked**. Select the already extracted **artifacts/chrome-test** folder containing manifest.json. This is the exact packaged build tested here. Alternatively unzip the development build `../yomitan/builds/yomitan-chrome-dev.zip` into a new folder and load it. If already using the sibling yomitan/ext source directory, reload that extension instead.
2. In Yomitan settings select **Urdu (ur)** and apply the recommended settings. They select **Word** for both scan and search resolution and append ۔ and ؟ to sentence terminators. Skip the punctuation item if previously added. For an existing Urdu test profile, switch away and back to see the prompt. Refresh your reading tab.
3. Import `artifacts/Urdu-Reader-4.zip` directly as a ZIP under Dictionaries. Check **1 enabled** in the isolated profile. In the browser tests import completed with 0 enabled until we toggled the dictionary. Keep POS filtering and dictionary deinflections on. Disable other dictionaries for comparison. The old Reader ZIP can coexist under its original title.
4. Open the generated `artifacts/try4.html`. Chrome requires Allow access to file URLs for local pages. Hold Shift over the middle of the highlighted word. In the second section كتاب should show کتاب first. The spelling with Arabic kaf has no exact bank key. The fully marked کِتَابوں already has one, so success there alone does not demonstrate normalization. Try کریں for a native-only check and انتخابات for the added formal plurals.
5. If the first section fails, inspect the enabled dictionary and page access. If only normalization fails, confirm the active extension and language. If hovering at the right edge works but the middle fails, check word scanning, reload the updated build and refresh the tab. No original browser profile was inspected.

## Browser verification

Playwright 1.49.1 launched bundled headless Chromium 131 with a temporary profile. The test opened the extension settings, applied recommendations, imported the compressed ZIP through the file input, enabled it, and loaded the exact test HTML on an intercepted HTTPS origin. It used real Shift and pointer events. The extracted development build passed 22/22 midpoint hovers and 4/4 mock note submissions with Reader 4. Local evidence is in `reports/v4-browser.json` and the two v4 screenshots.

The popup save action rendered and posted expression, glossary, sentence, cloze prefix, body and suffix to a disposable loopback mock on a random port. Tests assert source preservation for كتاب, کِتَابوں, کتابوں and کریں. In a three-sentence line the last target produced only براہ کرم یہ کام کریں۔ and the lemma کرنا. The screenshot captures RTL prose and an English popup. Full phrases پڑھتی ہے and گئی ہیں legitimately outrank the single words in these fixtures and are selected with their auxiliaries. The configured popup preview logged transient displaySetCustomCss frame errors during setup. Lookup and mock saves passed. Live Anki, installed Chrome, Firefox, real-site layouts and the user's personal settings remain untested. No existing data was changed.

For a live check use a separate unsynced Anki profile and temporary deck. Map fields to {expression}, {sentence}, {cloze-prefix}, {cloze-body}, {cloze-suffix}, {glossary}. Use dir="rtl" lang="ur" on Urdu fields. Verify prefix + body + suffix reproduces the sentence. For وہ کتابوں کا مطالعہ کرتا ہے۔ expect کتاب, کتابوں and an English book gloss.

## Reader 4 expansion

[Source review and selection criteria](docs/sources-4.md) · [Editorial entries](lexicon/current.tsv) · [Inflections](lexicon/current-forms.tsv)

Reader 4 adds 231 selected Unicode CLDR labels, 187 editorial entries and 47 explicit forms. It has 8,686 gloss-bearing keys and 58,775 searchable keys. All 465 additions returned their intended first headword through Yomitan. This verifies lookup mechanics. A fluent speaker still needs to check the meanings. ZIP SHA-256 is `02dc32e9dfb2f85f53ce14486bf46cc8c7c7a13c608471accb8563d2b0c5f6ea`.

On 2,119 development triples, matches rose from 1,055 to 1,169 and first results from 1,041 to 1,155. On the 495 inflected triples, matches rose from 285 to 292 and first results from 271 to 278. No earlier correct first results or matches were lost in those sets. Vocabulary selection used these development gaps. These are targeted checks and should not be extrapolated to new reading material.

## Native support and Reader 3 baseline

Yomitan master base 93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b. [Native patch](patches/urdu.patch) against that base. The shared DOM scanner and word-search boundary regex now preserve Arabic combining marks and join controls inside words. The shared logic can also affect other scripts using joiners. The Arabic transform rules were left unchanged.

The Urdu transformer uses a single step and final grammar flags n, v or adj. It handles habitual participles, oblique infinitives, imperative and subjunctive candidates, noun plural/oblique endings, variable adjective forms and nine irregular perfectives. Productive rules require a single Urdu stem of 2–40 letters. They do not parse syntax or all Urdu paradigms. Dictionary membership and POS checks remain essential. WTY has empty rules and cannot use the POS-gated candidates with standard filtering.

Reader 3 has 59,712 rows, 58,310 searchable keys, 9,446 gloss-bearing rows on 8,268 keys and 50,606 links. Compared with Reader 2 this adds 341 distinct gloss-bearing keys on balance. The SHA-256 of the tested archive is `9bc56c6a2898f6248f57a1d319bb6794189f5d84cd2586edb02d8cca8633dd74`.

The builder corrects verb tags where both a verb template and a conjugation table exist. It checks the destination and grammatical category for explicit forms. Plural-only references for ممالک and انتخابات give way to their gloss-bearing lemmas. Short ranking preferences favor table-backed readings, verb infinitives and selected common senses while keeping alternatives. These preferences cannot use sentence context.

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
|Reader 3, Any|100|95|47|
|Reader 3, normalization only|106|101|47|
|Reader 3, full Urdu|108|103|48|
|Reader 4, full Urdu|108|103|48|

These 109 positives are regression targets. Some directly informed the additions. A useful result matches the complete span, lemma, part of speech and English cue within the first three groups. All six artificial negatives were rejected. Five ambiguous targets still rank lower, including verbal کیا. The remaining miss is a boundary problem involving گروہ_واری. See the generated `reports/index.html`.

On the Urdu-UDTB development split, excluding regression surfaces, we compared identical native settings on 2,119 distinct single-word surface, lemma and part-of-speech triples. Expected lemma and category appeared in 945 results with Reader 2 and 1,055 with Reader 3. First results improved from 928 to 1,041. The overlapping subset of 495 inflected nouns, verbs and adjectives improved from 253 to 285 matches and from 236 to 271 first results. No previously recovered target or correct first result was lost in either comparison. These diagnostics informed ranking changes. They do not measure sense accuracy or general reading coverage.

## Source investigation

[sources_check.py](sources_check.py) cross-checks Urdu-tagged forms from the [Kaikki Hindi extract](https://kaikki.org/dictionary/Hindi/) against Urdu-UDTB training tokens. Among 7,445 unique spellings in the selected categories, 3,569 were unindexed in Reader 2 and 378 appeared in training prose. The local `reports/source-review.tsv` includes counts, Hindi words, source sense IDs and candidate glosses. High-frequency examples include تک, دوران, علاوہ and مطابق. Attestation of spelling does not establish sense or grammatical equivalence. For instance دوران has multiple unrelated candidate senses. The [review](lexicon/) retains 322 senses across 286 spellings and holds back the proposed senses of 92 others. Native review is pending.

UD Urdu-UDTB, IIIT-H and Bhat et al., CC BY-NC-SA 4.0, revision f2a5fc0980bb2d6bfd2e152d5a04953addec3881. Keep diagnostic data and training counts separate from releases. See [manifest](SOURCES.toml) for input hashes, obligations and unresolved rights. Local builds only.

## Reproduce

Python 3.11, Node 24.19, npm, Git, curl and unzip. Use sibling Yomitan and UD_Urdu-UDTB checkouts at the revisions above. Apply the patch in a fresh checkout as below. Do not apply twice. Preserve raw snapshots because rolling downloads are hash-checked.

```sh
reader="$PWD"
git clone https://github.com/UniversalDependencies/UD_Urdu-UDTB.git ../UD_Urdu-UDTB
git -C ../UD_Urdu-UDTB checkout f2a5fc0980bb2d6bfd2e152d5a04953addec3881
git clone https://github.com/yomidevs/yomitan.git ../yomitan
cd ../yomitan
git checkout 93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b
git apply "$reader/patches/urdu.patch"
npm ci --ignore-scripts --no-audit --no-fund
npm run build -- chrome-dev
node_modules/.bin/eslint ext/js/language/ur/*.js ext/js/language/language-descriptors.js ext/js/dom/dom-text-scanner.js ext/js/language/translator.js test/dom-text-scanner.test.js test/language/urdu-*.js ext/data/recommended-settings.json
npm run test:ts:main
npm run test:ts:test
npm run test:unit
npm run test:json:types
export PLAYWRIGHT_BROWSERS_PATH=/private/tmp/urdu-playwright
node_modules/.bin/playwright install chromium --no-shell
cd "$reader"
python3 build.py --v1
python3 build.py --v2
python3 build.py
python3 reader4.py
python3 audit.py
python3 run.py
python3 corpus.py
python3 compare.py
python3 report.py
python3 check.py
python3 sources_check.py
python3 modern.py
node browser.cjs
unzip ../yomitan/builds/yomitan-chrome-dev.zip -d artifacts/chrome-test
node browser.cjs artifacts/chrome-test --v4
```

Changed-file lint, both TypeScript checks, 5,064 unit tests (46 skipped), 136 JSON checks, build, schema validation and importer integration passed. The harness creates a transient Vitest file in the sibling checkout. Run separately from full-suite tests. The browser script uses the test runtime under PLAYWRIGHT_BROWSERS_PATH. Generated artifacts and raw data are ignored. [Earlier milestone notes](docs/milestones-0-2.md) describe the original results.
