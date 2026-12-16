> Historical snapshot. Use the [current guide](../README.md) for the updated build.

# Urdu Reader EN

Local evaluation build, 16 December 2026. [Open the report](../reports/before/index.html) · [Try the reading page](../try.html) · [Technical audit](audit.md) · [Source register](../SOURCES.toml)

## Try the dictionary

1. Use a fresh browser profile with Yomitan to isolate its dictionary database. Choose **Any / Unknown** for the reference test. Under Settings → Dictionaries → Import, select **artifacts/Urdu-Reader.zip** as a ZIP. Enable Urdu Reader EN and leave dictionary deinflections enabled. Test one dictionary at a time. Its title differs from wty-ur-en so both can be installed.
2. Search کتابوں, پڑھتی, گئی and کیا in Yomitan Search. Look for کتاب (book), پڑھنا (read), جانا (go) and both کیا (what) and کرنا (do). For a page test open try.html with extension access to local files, or paste into a page you control. Scan from the rightmost letter. Use word resolution and enough scan length for a whole phrase.
3. For spelling normalization, use a separate Chrome profile. Open chrome://extensions, turn on Developer mode, choose Load unpacked and select the sibling yomitan/ext directory after the build below. Alternatively extract ../yomitan/builds/yomitan-chrome-dev.zip to a new folder and load the folder containing manifest.json. Select **Urdu** and import the same ZIP. Try كتاب, کِتَابوں and پاني. Check that highlight boundaries include all marks. This development build is local.
4. For a live Anki check, use a separate unsynced Anki profile, temporary deck and temporary note type. Confirm the active profile before enabling AnkiConnect. Map separate fields to {sentence}, {cloze-prefix}, {cloze-body}, {cloze-suffix}, {expression} and {glossary}. Wrap the sentence and expression fields in an element with dir="rtl" lang="ur" and leave the English gloss LTR. With وہ کتابوں کا مطالعہ کرتا ہے۔ select the book entry. Expect the entire unchanged sentence, body کتابوں, expression کتاب and a book gloss. Check prefix + body + suffix equals the sentence. Repeat with کِتَابوں. No live cards or settings were changed during development.

The import test uses current master, its importer and a simulated database. Browser store builds, rendered popup, scanning and live AnkiConnect have not been exercised. An older release without dictionary deinflections may show fewer results. Retain WTY for its examples and longer articles.

## Results

|Single enabled dictionary and profile|Full hit|Lemma|Useful / top 3|Useful first|News useful / 49|Median / p95 ms|
|---|---:|---:|---:|---:|---:|---:|
|WTY, Any|52|49|49|45|25|0.21 / 0.94|
|Reader, Any|81|79|78|71|33|0.33 / 0.69|
|WTY, Urdu|58|55|55|51|25|0.17 / 0.46|
|Reader, Urdu|87|85|84|77|33|0.36 / 0.65|

109 positives, 6 additional synthetic negatives, zero negative matches in all four configurations. On Reader Urdu, ten of 87 returned first groups failed the strict test, including seven cases with a useful group lower down. The six negatives are too few to estimate field error rates. None of the 49 baseline successes was lost with Reader Any on this sample.

60 positive constructed occurrences emphasize morphology. The 49 held-out news targets come from 12 consecutive Urdu-UDTB test sentences selected before scoring. No rules or lexical patches were designed around those news words. This is a diagnostic sample with related occurrences, not a random coverage estimate. Retire these targets as a blind test before tuning further. Review is by the assistant, with native review pending. UD tags are retained in generated cases, with editorial infinitive lemmas and English cues. A single context-specific analysis was scored per target. Other readings can still appear.

A useful group must span the entire query and contain the expected headword with matching POS and an English cue in that POS's gloss. WTY examples, etymology and grammar panels are excluded from cue matching. This tests availability within a group, not sense ordering. For example بڑی reaches بڑا but its entry lacks the intended elder sense. The news annotation گروہ_واری contains a tokenization artifact. Failure categories are diagnostic hypotheses based on inventory and target class. The HTML shows full-span groups and longest matched length. Numbers are from one local run, including database calls and excluding user interface, network and scanning. Database key counts include prefixes and linked forms.

The 25 Reader Urdu misses divide into 13 absent lemmas, four absent compounds, four missing irregular links, two occurrences of کریں, one boundary issue and one missing sense. Prioritize modern vocabulary such as پولیس and مطالبہ, then validate broken plural links including انتخابات and ممالک. Improve ranking only with evidence that alternate readings remain available. The six normalization gains all came from deliberate spelling tests.

## Reproduce

Tested with Python 3.11, Node 24.19, npm, curl, unzip and Git. Paths assume the sibling checkouts in this workspace. Only Yomitan and UD_Urdu-UDTB are required alongside this repository. See the audit for revisions. For a fresh clone of upstream Yomitan, check out the recorded base and apply artifacts/yomitan-urdu.patch with git am before building. The local branch already contains this patch.

```sh
cd ../yomitan
npm ci --ignore-scripts --no-audit --no-fund
npm run build
cd ../urdu-yomitan
python3 build.py
python3 audit.py
python3 run.py
python3 report.py
python3 check.py
```

build.py accepts raw/ur.jsonl, audit.py and run.py use raw/wty.zip. Missing files are fetched from the manifest. The published endpoints roll forward. A changed hash stops the build. Preserve the local snapshots for exact offline reproduction. The Kaikki postprocessed export is deprecated. Migrate to its successor after comparing forms. The checksum file test.sha256 pins the UD test split. The test harness writes a transient Vitest file under the sibling test directory. Run the harness separately from full-suite tests. The report expects the patched checkout for both profiles.

The ZIP SHA-256 is 38126adbc0d58d69593926bfe4858ab459972b4d3a68e02ec1d405b4f7ddca2f. The build reproduced it twice. Data, reports, generated ZIP and patch are local and ignored by Git. The patch can be regenerated from the native commit with git format-patch -1 --stdout. The only build input is the pinned Kaikki file. Public mode is blocked unconditionally pending rights review. No release has been authorized.
