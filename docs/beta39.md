# M39 · Beta handoff

The web build remains local. Use artifacts/Lafz-web-preview.html for a self-contained public-profile preview and artifacts/Lafz-Web-M39.zip for a restricted staging deployment. Lafz.html is the separate private edition. M38 copies are preserved locally. See the [source measurements, Platts review and Anki pilot](research39.md).

## Product decisions

* Compact remains the default. The homepage now shows examples in all three scripts with a Roman Urdu lookup. Entry pages keep all four layouts. Test whether readers actually switch before removing any.
* Saved words show a meaning when the corresponding entry is enabled. Remove a bookmark from Saved. Opt-in recent searches reopen the original direction, preserving English and Urdu readings of main separately.
* About and Privacy are available in the footer. Suggest a correction prepares text locally for the reader to share. No service receives the report. Keep the developer-only screenshot workflow separate. Before launch choose a monitored contact address and confirm the host's retention terms.
* Preserve the current light theme. A dark palette needs contrast tests across four layouts, tables and three scripts. Prioritize testing the default on physical phones over another visual option.
* Keep Lafz as a working name. [Superidea](https://www.superidea.no/apps/lafz/) and [another Urdu learning app](https://apps.apple.com/om/app/lafz-urdu-vocabulary-app/id6782777063) already use it in closely related categories. Registry queries returned an existing record for lafz.com and HTTP 404 for lafzdictionary.com and readlafz.com. A missing record is neither a registration guarantee nor brand clearance. Avoid purchasing a domain until the name decision.

## Search

[The benchmark](../search39.cjs) checks explicit Urdu and Hindi input directions. It measures where the intended spelling appears, including correction suggestions. A suggested word requires selection. It does not measure meaning accuracy. The 150 [everyday cases](search39.tsv) were written separately from the generated cases, then used in development. No claim of unbiased population accuracy.

|Case family|Cases|M38 first|M39 first|M38 top five|M39 top five|
|---|---:|---:|---:|---:|---:|
|Everyday spellings|150|114|127|129|150|
|Simplified source readings|1,000|985|985|1,000|1,000|
|Missing short vowel|699|354|618|380|652|
|Inserted z|1,000|803|934|818|970|
|Dropped aspiration|127|95|96|118|119|

There are 2,976 cases and 2,952 distinct direction/input combinations. Generated cases sample 500 frequent matching headwords per language and transform their source readings. They share data with the dictionary. Everyday forms include chai, waqt, behen and sheher. Spelling hints do not add senses. New approximate aliases can collide with other readings. No previous first-place success was lost on this set. Collect independent queries from beta readers with consent before making broader claims.

## Performance and verification

The compressed web core went from 7,468,810 to 7,110,900 bytes. The full ZIP is 9,570,427 bytes. Credit links now use the existing headword index and cache only requested table matches. [Browser test](../test39.cjs) compared all 51,246 table rows with the previous credit logic, including order. It also checks the homepage at 320, 375 and 1280 CSS pixels, bookmarks, history direction, a correction draft and spelling suggestions. [Archive test](../test38.cjs) checks recovery, mobile widths, routes and privacy boundaries with requests intercepted locally.

Three fresh desktop Chromium contexts per target at a mobile viewport gave median standalone web startup of 2.285 s before and 2.028 s after, with 222 versus 191 MiB JS heap at readiness. M39 over localhost measured 1.776 s and 175 MiB. Heap varies with garbage collection. Do not compare localhost to cellular downloads. No Safari, Firefox or real handset claims.

## Deployment and rollback

Follow [the M38 checklist](launch38.md) using the **M39** archive and reports/m39/release.json hash. Do not serve the source checkout. Inspect staging response headers and routes on the actual host before allowing public access. Keep the staging noindex header. Restore the prior known-good archive as a unit if needed. Verify both a cold page load and a warm tab opening notes. Retain old hashed files during transition or require stale tabs to reload.

Use the website first. Do not claim offline installation until a service worker handles cache capacity, explicit local downloads, version changes and deletion. For public discovery later, pre-render only canonical, approved headword pages with source links, script-specific titles, self-canonical URLs and a sitemap. Keep saved words, arbitrary queries, mistakes, directional variants and private packs out of the index. Verify attribution, scope of indexing and browser history behavior before enabling crawlers.

## Local reproduction

Use the browser environment documented in the README. Use a full website.py build if lexical inputs change. Baseline measurement needs the preserved web M38 HTML. Reproduction of private research needs local source snapshots.

```sh
python3 website.py --shell-only
python3 build16.py
python3 release39.py
node test38.cjs artifacts/Lafz-Web-M39.zip
node test39.cjs
node test35.cjs
node test35.cjs Lafz-web-preview.html
node perf35.cjs --beta
node search39.cjs --baseline
node search39.cjs
python3 coverage39.py
python3 handoff/review38.py
python3 handoff/platts39.py
node test-platts39.cjs
python3 handoff/glyph39.py
python3 morphology39.py
python3 core39.py
# In a separate environment containing genanki 0.13.1
python3 anki39.py
```
