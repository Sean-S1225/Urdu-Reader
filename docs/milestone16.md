# Milestone 16 · Lafz on the web

## Try it

On the project Mac, double-click **Lafz Dev.command**. Keep its Terminal window open while using the dedicated browser. Its bookmarks and settings live in a separate browser profile. Close the browser to stop the server. The command uses an existing Node 22 installation, the adjacent Yomitan checkout’s Playwright and installed Chromium or Google Chrome.

- Try کتاب, follow an inflection to its sentences, then return to the table.
- Search for `main` and press Enter. The first suggestion is selected only if you explicitly choose it. Use the arrow keys to select a suggestion.
- Use **Copy link** on a result. Paths such as `/word/کتاب` and `/sentences/आम?match=exact` support refresh and browser history. Language and matching options travel with the URL. Source preferences stay in the receiving browser, so results can vary.
- For the single-file version, open `artifacts/Lafz.html`. It uses fragment URLs and works without a server. File links require the same local file path and can reveal it. Loopback links require the local server. Neither is a public URL.

## Feedback

Click **Feedback** at the lower right of the development tab, including inside Sources. The launcher captures the visible Lafz page before opening the dialog. Inspect the image and expand **Included diagnostics**. Describe the problem and the expected outcome.

- **Cancel** discards the pending capture.
- **Save locally** writes a PNG and JSON in `reports/feedback/<id>/`. Tell the project chat “check my latest Lafz feedback” to have it read the report from this workspace.
- **Send to Codex** also requests a separate, ephemeral, read-only review with the local Codex CLI. It sends the image, message and diagnostics, and the reviewer may read project code. The response appears in the dialog and in `review.md`. This requires a signed-in CLI, network access and available usage. A failed request leaves the local files available. It does not post to the open chat, start an automatic fix, or open a GitHub issue.

Diagnostics include the data and page build identifiers, local route, time, browser, viewport, scroll position, query, matching mode, source settings, expanded sections and up to four recent page errors. Visible content, including saved words on screen, may appear in the screenshot. Check for sensitive material before sending. No raw browser storage, other tabs or desktop capture are requested. Copies stay on disk until removed. The inbox is ignored by Git.

The feedback bridge is attached only to the dedicated development tab. There is no feedback HTTP endpoint. A normal browser visiting the same URL and both offline files lack the bridge. Browser tests use mock delivery and temporary reports. They do not verify a live account or incur a Codex review.

## Architecture

The home page uses a custom vector landscape. The search field stays in the same place relative to the header on result pages with the large illustration removed. The cards link separately to English, Hindi and Urdu queries. The featured entry uses the active dictionary data. Existing attribution, AI labels, optional sources and exact form counts remain in the shared rendering code.

[website.py](../website.py) generates two self-contained files. [build16.py](../build16.py) derives separate local and web directories from those payloads. [serve16.cjs](../serve16.cjs) serves only the allowlisted routes and data for the chosen profile on loopback. The web profile uses port 4177 and the development profile uses 4176. The shell loads compressed, content-addressed data over HTTP. Scans load individually on demand. The first search still requires downloading and indexing the core.

|Component|Web preview|Local development|
|---|---:|---:|
|HTML, CSS, script and illustration|81 KiB|81 KiB|
|Compressed dictionary core|7.32 MB|10.39 MB|
|Tatoeba, when enabled|Excluded|0.61 MB|
|Wikipedia sentences, when enabled|Excluded|1.01 MB|
|Platts scans|Excluded|On demand|

The web profile retains the earlier exclusions. No publication or licensing clearance is implied. For production, measure cold loads on a throttled phone, divide the core into a compact lookup index and entry files, and render the first result on the server for search engines and link previews. The current shell requires JavaScript. Keep private resources off any public host.

## Translation audit

[audit16.py](../audit16.py) examined all 57,940 surviving Urdu-edition rows from M15, totaling 57,813 distinct normalized English–Urdu pairs. English Wiktionary translation tables contain 3,902 pairs. The separate [direct concept archive](../companions.py) derived from IndoWordNet and Princeton WordNet matches 6,403 pairs, including **4,519 absent from the English tables**.

Among the rows with a concept hit, 5,295 agree on a broad part of speech, 911 have an unmapped label and 226 merit grammatical review. For instance, the Wiktionary links for “accomplishment” with ہنر and مہارت carry an adjective label while the concepts are nouns. A spelling match can cross senses. No match can simply mean a gap. The overlap does not establish independent authorship or translation correctness.

The local queue is `reports/m16/links.tsv`. Filter the review column for `check POS`. No concept text or ranking signal was added to the website or Reader. Keep this noncommercial comparison separate. No new AI definitions were added.

## Platts benchmark

The [benchmark](../benchmark16.py) uses the same 40 pinned crops and AI-assisted draft excerpts as [M15](milestone15.md). They are provisional references. Tesseract.js uses the integer best models and one text block per crop. The installed Vision model listed neither Urdu nor Arabic, so its result is an English baseline.

|Engine and language order|Urdu heads found|Exact English excerpts|English letter edits / 1,390|
|---|---:|---:|---:|
|Tesseract English then Urdu|8/40|18/40|157 (11.29%)|
|Tesseract Urdu then English|8/40|17/40|158 (11.37%)|
|Apple Vision English|0/40|2/40|526 (37.84%)|

The headword test looks for a normalized token sequence anywhere in the crop. English scoring removes punctuation, spaces, case and accents, then takes the minimum edit distance against any contiguous OCR span. This lenient measure ignores extra surrounding content and cannot estimate full-page transcription quality. No OCR results were imported. Next, establish an independently double-entered sample, separate headword and definition regions, and evaluate untouched pages before expanding.

## Reproduce

Complete [M15](milestone15.md#reproduce) with its private inputs and the local Urdu Concepts archive. The generated outputs, browser profile, scans and reports stay outside Git.

```sh
python3 website.py
python3 build16.py
node serve16.cjs --dev
# Or start only the web preview
node serve16.cjs
```

When only editing the interface, run `python3 website.py --shell-only` followed by `python3 build16.py` and restart the server. Rebuild fully after data changes.

```sh
python3 audit16.py
npm install --prefix artifacts/ocr16 --ignore-scripts --no-audit --no-fund tesseract.js@6.0.1 @tesseract.js-data/urd@1.0.0 @tesseract.js-data/eng@1.0.0
node ocr16.cjs
# Optional macOS comparison
swift vision16.swift > reports/m16/vision.tsv
python3 benchmark16.py
python3 check14.py
python3 check15.py
node test16.cjs
node reading15-test.cjs
node website-test.cjs --review
```
