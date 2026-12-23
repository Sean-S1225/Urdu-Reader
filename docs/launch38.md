# M38 · Lafz beta readiness

**Ready for a hosted staging test. Public launch still pending.** The local candidate is artifacts/Lafz-Web-M38.zip. No account, DNS, hosting, tracking, advertising or billing changes were made. Keep the ad and pricing decisions open. Research review and holds are in [review38](review38.md).

## What ships in the candidate

The root shell loads a 7,468,810-byte core, three font subsets as needed and 32 deferred reading-note shards. The ZIP is about 10 MB. The local release report records its hash. There are 38,592 distinct headword strings across all included packs, 67,136 senses, 51,246 English translation rows, 5,870 linked example occurrences and 32,038 note records. Counts include optional generated cross-script entries. They are not counts of unique meanings or sentences.

[Packaging](../release38.py) starts with the existing manifest and content-hash checks. Only 37 site files and three host configuration or error files enter the ZIP. The web profile includes Reader, Hindi, Terminology and both Extended packs. English tables are separate. No local community packs, AI Editorial, Platts, Tatoeba, Wikipedia sentence excerpts or Claude reports. Wikipedia frequency counts remain. Extended spelling matches are generated. The text of the corresponding definition remains attributed to its original language.

The audit checks the pack inventory, every sense's source method and URL pattern, the CLDR notice, English row structure and the complete join from entry IDs to note shards and source URLs. It checks for the font, WordNet and Wiktionary notices in the shell. These structural checks cannot confirm individual upstream rights or validate meanings. Review the actual pinned sources, revisions and any imported material before making a distribution decision. Keep source links, attribution and change notices with each build. An ad-free launch alone should not change pack eligibility.

## Experience and checks

* A slow start explains the download. Inactive controls stay disabled. A failed startup gives a retry action that reloads the current deep link. Damaged saved settings no longer discard usable preferences or break startup.
* The footer focuses license notices. Sources opens at the top. Section buttons move keyboard focus. A status region announces navigation and the query. The search form has a visible focus indicator.
* Both standalone builds passed the 64 M35 transliteration cases. This is a regression set. The M14 and M15 data checks and M16, M22, M24 and M32 browser suites passed.
* [Archive test](../test38.cjs) intercepts requests locally in Chromium. It simulates a delayed failure, retries core and notes, checks malformed storage, sources, saved words, sentences, browser Back and a missing asset. The Urdu test page fits 320, 390, 768 and 1280 CSS pixels. No third-party requests in that path. The test does not emulate provider headers or a physical phone.

## Staging architecture and release checklist

1. Use a separate static Cloudflare Pages project at the origin root. Deploy only the extracted ZIP after approval. Never connect the development checkout as a public document root. No database or application server is required. No third-party scripts or development feedback bridge. Keep the archive and SHA-256 per deployment for rollback.
2. The candidate uses [Pages rewrites](https://developers.cloudflare.com/pages/configuration/redirects/) for /word, /sentences, their descendants and /saved. Keep the query string on rewrites. A [top-level 404 page](https://developers.cloudflare.com/pages/configuration/serving-pages/) prevents missing data requests from silently receiving the shell. Check both percent-encoded scripts and lang and match parameters on the host.
3. [Headers](https://developers.cloudflare.com/pages/configuration/headers/) request immutable caching for hashed assets and no indexing for the test deployment. Noindex is not access control. Use restricted staging until cleared. Keep HTML revalidating. Confirm host MIME types and test gzip with and without Content-Encoding. The largest file is below the [25 MiB asset limit](https://developers.cloudflare.com/pages/platform/limits/). Check stale open tabs across deployments because deferred notes may reference old assets.
4. Before opening the beta, test physical iOS Safari and Android Chrome on slow connections, keyboard and screen reader navigation, mixed-direction selection, reload and bookmarks. Measure cold start and memory. M35 desktop Chromium reported about 204 MiB of JS heap at readiness. Split the search index from definitions if phones reload or stall.
5. Finish the rights review and a short privacy notice covering local bookmarks, optional local history and the fact that direct-link paths can disclose searches to the host on navigation or reload. Verify host logging and retention. Choose a public correction channel with explicit submission and no automatic screenshots. Retain the existing local feedback tool only for development.
6. Verify staging before selecting a public domain, enabling indexing or announcing the beta. Keep the previous known-good archive. If routes, sources or lookup regress, restore that deployment and retest deep links, credits and a deferred note.

## Rebuild locally

Run in the prepared checkout with the M35 source snapshots and browser installation. Use the full website build when any lexical input changes. Shell-only is for an unchanged payload.

```sh
python3 website.py --shell-only
python3 build16.py
python3 check14.py
python3 check15.py
python3 release38.py
node test38.cjs
node test35.cjs Lafz-web-preview.html
node test35.cjs
node test16.cjs
node test22.cjs
node test24.cjs
node test32.cjs
```
