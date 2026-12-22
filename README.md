# Urdu Reader 8 and Hindi Reader 3 for Yomitan

Offline Urdu–English and Hindi–English dictionaries and [native language patches](patches/) for Yomitan. Pick the sources you want. The repository contains the builders, tests and editorial decisions. ZIPs and raw extracts stay local pending release review.

**[M35 reading, Roman search and web preview](docs/reading35.md)** · [Local Claude and Codex collaboration](docs/handoff34.md)

**[Morphology improvements and conversational sources](docs/morphology33.md)** · [Corpus evidence, reviewed links and Wiktionary drafts](docs/corpus32.md) · [Inflection and romanization audit](docs/audit31.md) · **[Compact and the example and morphology audit](docs/quality30.md)** · [Original reading views, directional search and script experiments](docs/reading22.md) · [Cross-script evaluation](docs/cross24.md) · [Morphology](docs/morphology26.md) · [Audio plan](docs/audio28.md)

After the local build and visual tests, open `artifacts/Lafz-Reading-Room.html` to compare designs or `artifacts/Lafz-Script-Lab.html` to inspect experimental conversions.

**[Lafz reading improvements, Urdu packs and searchable Platts](docs/milestone17.md)** · [Mobile prototype and source review](docs/beta17.md)

**[Milestone 16 · Lafz website, screenshot feedback, concept audit and OCR benchmark](docs/milestone16.md)**

On the project Mac, open **Lafz Dev.command** for the development browser. Use **Feedback** to save a report locally or request a separate read-only Codex review. Offline exports still work without the launcher.

**[Milestone 15 · Form examples, Urdu-in-Urdu and historical review](docs/milestone15.md)**

**[Milestone 14 · Source previews, inflection tables and examples](docs/milestone14.md)** · [Competitor study](docs/competitors.md) · [New dictionary sources](docs/sources14.md) · [Reading checks](try7.html)

**[Milestone 13 · Frequency dictionaries, coverage review and Platts sample](docs/milestone13.md)**

**[Reader 6, source comparisons and Platts](docs/reader6.md)** · [Reader 6 browser checks](try6.html)

**[English lookup, coverage and installation](docs/english.md)** · [English browser checks](english.html)

**[Lafz offline website and optional dictionaries](docs/lafz.md)** · [Companion test page](companions.html)

Open `artifacts/Lafz.html` after building to search English, Urdu and Hindi, browse examples and save words. The Sources panel controls generated spellings, AI-assisted definitions and sentence collections. Editorial definitions are off by default. Separate ZIPs provide usage examples, a FreeDict reverse index and noncommercial IndoWordNet concept previews. Nothing is deployed.

|Archive under `artifacts/`|Distinct headwords|What it contains|
|---|---:|---|
|**Hindi-Reader-3.zip**|21,550|Devanagari entries from English Wiktionary, with sense-specific Urdu spellings where documented.|
|**Urdu-Reader-8.zip**|12,153|English Wiktionary glosses, explicit Urdu mappings and selected translations with English sense captions.|
|**Urdu-Terminology-5.zip**|231|Optional English and Urdu labels matched by Unicode CLDR 47 concept ID.|
|**Urdu-Editorial-8.zip**|171|Optional AI-assisted definitions, including 153 original glosses and 20 adaptations. Speaker review pending.|
|community/Urdu-Selected-Links-2.zip|110|Local Urdu Wiktionary pilot, including 15 more former Editorial entries.|
|community/Urdu-Phrase-Links-2.zip|2,435|Optional English verb backlinks for complete Urdu phrases. Disable edition 1 when upgrading.|
|community/Urdu-in-Urdu-2.zip|2,865|Optional Urdu Wiktionary explanations in Urdu.|
|**Hindustani-Extended-Urdu-1.zip**|3,960|Optional generated Urdu search spellings for Hindi entries.|
|**Hindustani-Extended-Hindi-1.zip**|760|Optional Hindi search spellings for Urdu entries, 561 explicit and 199 generated.|

[Extended setup, limitations and research](docs/extended.md) · [Cross-script checks](extended.html)

[Hindi installation and source review](docs/hindi.md) · [Hindi test page](hindi.html)

**For an Urdu setup without project AI-authored definitions**, install Reader and optionally Terminology. Leave Editorial and all previous Reader editions disabled. Disable earlier versions of Editorial, Selected Links and Urdu-in-Urdu when upgrading. The new dictionaries can be enabled independently. They overlap on some words, so the three Urdu packs before Extended together cover 12,549 distinct headwords plus an explicit spelling link for وزیر اعلیٰ.

[Browser checks](try6.html) · [Provenance and evaluation](docs/reader5.md) · [Source manifest](SOURCES.toml) · [Dictionary audit](docs/audit.md) · [Reader 4 baseline](https://github.com/Sean-S1225/Urdu-Reader/tree/8f0c5a8)

## Install and check Urdu

1. Use a separate Chrome profile with one Yomitan extension. In chrome://extensions enable Developer mode and choose **Load unpacked**. Select the already extracted **artifacts/chrome-hindi-test** folder containing manifest.json. This is the exact packaged build tested here. Alternatively unzip the development build `../yomitan/builds/yomitan-chrome-dev.zip` into a new folder and load it. If already using the sibling yomitan/ext source directory, reload that extension instead.
2. In Yomitan settings select **Urdu (ur)** and apply the recommended settings. They select **Word** for both scan and search resolution and append ۔ and ؟ to sentence terminators. Skip the punctuation item if previously added. For an existing Urdu test profile, switch away and back to see the prompt. Refresh your reading tab.
3. Import each chosen ZIP directly under Dictionaries. Confirm the enabled count. Give Reader the highest priority, followed by Terminology, the optional link packs and then Editorial. Keep POS filtering and dictionary deinflections on.
4. Refresh your tab. Open [try7.html](try7.html) for the latest tests or [try6.html](try6.html) for the baseline with extension access to file URLs and hold Shift over a highlighted word. Try the middle of كتاب to verify spelling normalization and the first word of گیند باز to check phrase selection. The new link packs cite the corresponding Urdu Wiktionary revisions.
5. After building, inspect `reports/reader6/audit.tsv` for the old AI wording, review decision and source evidence. The earlier index under reader5 describes the baseline.

## Build the baseline dictionaries

With Python 3.11, curl, unzip, Node and dependencies installed in the sibling Yomitan checkout below, run `python3 hindi.py` for Hindi or run `python3 reader5.py`, `python3 extract_english.py`, `python3 reader6.py` and `python3 check6.py` in order for Urdu. Reader 6 uses the Reader 5 baseline metadata and requires the pinned English translation subset. No AI service is needed. A changed upstream snapshot causes a hash error and needs an explicit source review. Keep the pinned local files under `raw/`.

For the new editions, build both baselines. Before building the website, install the pinned local fonts.

```sh
mkdir -p artifacts/fonts17
cp site/fonts/package*.json artifacts/fonts17/
npm ci --prefix artifacts/fonts17 --ignore-scripts --no-audit --no-fund
```

Follow [the M14 build order](docs/milestone14.md#reproduce) and [M15 steps](docs/milestone15.md#reproduce). Continue with [M16](docs/milestone16.md) and [the latest build](docs/milestone17.md#reproduce).

## Reproduce

Python 3.11, Node 24.19, npm, Git, curl and unzip. Use sibling Yomitan and UD_Urdu-UDTB checkouts at the pinned revisions below. Apply the patch in a fresh checkout as below. Do not apply twice. Preserve raw snapshots because rolling downloads are hash-checked.

```sh
reader="$PWD"
git clone https://github.com/UniversalDependencies/UD_Urdu-UDTB.git ../UD_Urdu-UDTB
git -C ../UD_Urdu-UDTB checkout f2a5fc0980bb2d6bfd2e152d5a04953addec3881
git clone https://github.com/yomidevs/yomitan.git ../yomitan
cd ../yomitan
git checkout 93f66dd291bf3ed82a8841ed3cc8bc12c7141f0b
git apply "$reader/patches/urdu.patch"
git apply "$reader/patches/hindi.patch"
npm ci --ignore-scripts --no-audit --no-fund
npm run build -- chrome-dev
node_modules/.bin/eslint ext/js/language/ur/*.js ext/js/language/hi/*.js test/language/hindi-*.js ext/js/language/language-descriptors.js ext/js/dom/dom-text-scanner.js ext/js/language/translator.js test/dom-text-scanner.test.js test/language/urdu-*.js ext/data/recommended-settings.json
npm run test:ts:main
npm run test:ts:test
npm run test:unit
npm run test:json:types
export PLAYWRIGHT_BROWSERS_PATH=/private/tmp/urdu-playwright
node_modules/.bin/playwright install chromium --no-shell
cd "$reader"
python3 reader5.py
python3 extract_english.py
python3 reader6.py
python3 check6.py
python3 hindi.py
python3 check_hindi.py
python3 evaluate_hindi.py
# Optional local FreeDict source audit
python3 hindi_sources.py
# Rebuild the comparison baseline only in a fresh checkout.
python3 build.py
python3 reader4.py
python3 evaluate5.py
python3 check5.py
node index-test.cjs
unzip ../yomitan/builds/yomitan-chrome-dev.zip -d artifacts/chrome-hindi-test
node browser.cjs artifacts/chrome-hindi-test --hi
node browser.cjs artifacts/chrome-hindi-test --v6=Reader
node browser.cjs artifacts/chrome-hindi-test --v6=all
for pack in Reader Terminology Editorial all
do
  node browser.cjs artifacts/chrome-hindi-test --v5="$pack"
done
```

The evaluations use local Hindi-HDTB or Urdu-UDTB and a transient Vitest file in the Yomitan checkout. Run it separately from upstream unit tests. Browser tests use isolated Chromium profiles and a temporary mock Anki endpoint. See the [historical setup](https://github.com/Sean-S1225/Urdu-Reader/blob/8f0c5a8/README.md) for the original four versions.
