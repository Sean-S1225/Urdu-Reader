# Platts native-resolution experiment

This is a bounded, local research harness. Run from the repository root, with the private M13, M16 and M17 files already installed. All generated files including reader output belong under ignored `reports/p19/`. Never feed these drafts to an export or lookup build.

## Protocol frozen after development

* Deterministic SHA-256 ranking within volume and early/late half. Draw one development and two test pages per stratum, skipping previous samples and within two PDF pages of any selection or known prior sample. The sampling frame omits the ends of both volumes. Unit of sampling is a page, one alternating column, not a randomly selected head. Use the marker center inside the assigned 440-pixel vertical band [0,440). Keep difficult cases, no-start bands and continuations. Native image from Poppler, never the PDF text. All box coordinates are local to the original image unless specified. Plan SHA-256 `e962290688352c65051d42016b46c88553c98a29e9d2eb46aba3f13f077562c9`.
* Readers A and B independently receive anonymous column images with a ruler, in fresh contexts. C receives the same images for blind prediction. D is the lead reading automatically cropped individual entries on test, with no column context or other readings. Use A as a fixed comparison string, B as sensitivity analysis. Never select the closer answer. Save raw replies before comparison. No human reference. Record disagreements even where C agrees with one reading. Same-model agreement may reflect shared inference.
* Reading instruction for A, B and C follows below. For D use the detected marker, one record per crop. A missing start cannot be recovered by D. In all runs keep the continuous transcription as the five ordered fields. Document layout such as shared braces. Do not claim to encode fonts or editorial markup. If a continuation runs beyond the provided images, supply additional pixels to full-context readers only, retaining the same assigned starts. Flag truncation for the automatic branch.
* One-to-one match by marker center within 32 pixels, never by text. Count all missed and extra starts. Exact means Unicode NFC and trim field edges only, including all punctuation, spelling, origins and diacritics. No credit for U+FFFD even when identical. Normalized diagnostic keys remove whitespace and use compatibility/case folding, Arabic kaf/yeh/heh variants and vowel marks, Nagari nukta and joiners, or roman accents as specified by score.py. Absent heads do not earn field hits. The full English-bearing tail includes grammatical labels, etymology, cross-references, variants and inline non-English text. Global character edits on the entire field, including all missing and spurious entries. No best substring. Insertions are a screen for possible inventions, not semantic labels. Separately inspect whole-word discrepancies, split and merge cases. Report a review gate requiring two full predictions C and D to agree on every field with no unknowns or notes. Never auto-promote.
* Compare plain and 3×3 white maximum filter per field with Tesseract.js and PaddleOCR. Hybrid uses plain Tesseract heads, thinned Paddle English marker and opening line, thinned Tesseract continuation. No dictionaries, paid endpoints, training or OCR text layer. Retain unmodified engine outputs separately. Test once after lock.

> Transcribe only visible print from the supplied images. Identify every main entry with origin marker centered at ruler y from 0 inclusive to 440 exclusive. Give ordered JSON arrays [integer y, origin, Urdu, Devanagari, roman, tail, note] per region. Preserve spelling, scripts, diacritics, punctuation, case, sense numbers, abbreviations and cross-references. No correction, expansion or completion. First Urdu and Devanagari heads and first roman only. Tail includes everything after first roman, including its comma or parentheses, further variants, grammar and full definition to next entry, even below 440. Attach shared braced text once to last member preceded by }. No typographic markup. Join lines with space except keep line-ending hyphen without space after. No space before comma, semicolon, colon or period or around equals and em dash. Absent fields empty strings, illegible spans �. Note uncertainties and clipping separately.

## Reproduce locally

Use Python 3.11, Pillow, SciPy, NumPy, PyYAML, onnxruntime, pdfimages, macOS Monaco, and the local M16 Tesseract.js 6 installation. Place official PaddlePaddle Hugging Face model files from `{arabic,devanagari,latin,en}_PP-OCRv5_mobile_rec_onnx` under `reports/p19/<language>.onnx` and `.yml` (upstream inference.onnx and inference.yml). Put official tessdata_best Hindi in the same folder as `hin.traineddata` and gzip a second copy as `hin.traineddata.gz`. No network needed at runtime.

```sh
python3 pilot19/test_score.py
python3 pilot19/sample.py plan
python3 pilot19/diagnostic.py
node pilot19/ocr.cjs old
python3 pilot19/paddle.py old
# Run d first. Do not use t for tuning.
python3 pilot19/sample.py d
python3 pilot19/layout.py d
node pilot19/ocr.cjs d
python3 pilot19/paddle.py d
# Supply private devA.json, devB.json, devC.json from independent readings
python3 pilot19/score.py d
# Repeat these five d commands with t and testA.json through testD.json.
```

Images ending in a and b overlap by 100 px. Each region metadata file links them to volume, PDF page, native page hash and box. In entry filenames the number after the hyphen is y relative to the assigned band. For the old diagnostic only, pixel coordinates refer to M17 fresh crops. Use a clean output directory for changed configurations. The harness refuses to replace changed result JSON. CPU/library differences can affect floating-point output. The readers are interactive trials, not reproducible batch inference.

## Second lock

After observing the initial test geometry failure, add two further pages per stratum in exactly the same rank order, avoiding prior neighbors. The first twelve assignments are unchanged. Use `python3 pilot19/sample.py plan-v` and then the same commands with `v`, reading files named validationA.json to validationD.json. SHA-256 of the extended plan is `649b0c4153f03ac8836158de6634a3677809ed4e0d9c142bc09c41616e0858a6`. For the anomalous blank v4 object preserve the original empty readings, then run `python3 pilot19/sample.py recover` before scoring. Read recoveredA.json, recoveredB.json and recoveredC.json from independent passes on the rerender. Only the automatic marker detector changes between t and v. Search 1,050 pixels into the column instead of 580, permit four isolated ink pixels on either side of the marker. Preserve original d/t behavior. Never pool repaired development results with unseen validation.

## Cross-script follow-up lock

Use the first 37 evaluated heads for exploratory comparisons. The Urdu crop stays fixed as adjacent evidence changes. Two fresh readers for each of Urdu alone (U), plus roman (UR), plus Nagari (UN), and both (UNR) receive identical instructions to copy the first column with uncertainty notes. R and N are separate readers shown only those script pixels. Compare like for like on the 22 with Nagari. A and B are independent column drafts from the original experiment. This is a context ablation on previously studied material. Keep ink, annotation and comparison keys separate.

The additional x split uses two more ranked pages per stratum, same bands and exclusions, for heads only. Plan SHA-256 `adcb65b1c33328c2d2a50f84544e0cff0db9438e0b04ddcfacdd2123733ca768`. Re-render if less than 1% foreground in the first PDF object. Test the fixed verifier on manually isolated corresponding printed fields. Use fresh whole-context head drafts A/B, a separate Urdu-only reading and a reading with the printed roman beside it, plus independent roman-only and available Nagari-only readings. Compare those with offline OCR on the same manually bounded fields. No correction, no substitutions. Evaluate whole-head NFC agreement against both drafts and on their common subset. For detecting disagreements, report flags among misses, flags among matches, unknowns and incompatible candidates that escape detection. Conflict takes precedence over unknown. A compatibility result only says the observed consonants and carriers could correspond under a lossy mapping. Never fill in a recorded field with the implied form.

## Post-lock runs

See [the results and limitations](../docs/platts-ocr-baseline.md). Work from the repo root. Keep all private reader files, model files, scan patches and logs in the ignored folder. The first trial needs poppler's pdfimages and the fallback needs pdftoppm. Independent readings are manual inputs. To avoid contamination, complete all anonymous readings for a split before examining its scores. A new set of readers will not reproduce the old answers exactly.

```sh
python3 -m unittest discover -s pilot19
python3 pilot19/replay.py cut
node pilot19/ocr.cjs r
python3 pilot19/paddle.py r
python3 pilot19/replay.py report
python3 pilot19/prose.py cut
node pilot19/ocr.cjs p
python3 pilot19/paddle.py p
# proseA to proseC map p1 to p3 to arrays of nine literal lines each
python3 pilot19/prose.py score
python3 pilot19/styles.py
# stylesA and stylesB map each specimen to entries, brace, lines,
# italic and underlines arrays in reading order, and note
python3 pilot19/styles.py score
python3 pilot19/isolated.py cut
node pilot19/ocr.cjs u
python3 pilot19/paddle.py u
# shuffleE and shuffleF map row numbers to Urdu strings only
python3 pilot19/isolated.py score
python3 pilot19/context.py
# U1 U2 UR1 UR2 UN1 UN2 UNR1 UNR2 R1 N1 each read only the indicated sheets
python3 pilot19/sample.py plan-x
python3 pilot19/sample.py x
# xrefA and xrefB map x1 to x8 to lists of [y, Urdu, Nagari, roman, note]
python3 pilot19/heads.py
node pilot19/ocr.cjs z
python3 pilot19/paddle.py z
# trialU trialUR trialR trialN each read one anonymous sheet
python3 pilot19/cross_score.py
python3 pilot19/coverage.py
python3 pilot19/spot.py
python3 pilot19/probes.py
python3 pilot19/prior.py cut
node pilot19/ocr.cjs q
python3 pilot19/prior.py score
python3 pilot19/audit.py
python3 pilot19/review.py
node pilot19/test_review.cjs
```

All named readers supply JSON files with the corresponding basename. For context and trial sheets use numbered string IDs mapping to [literal first-column string, uncertainty note]. Tell readers to transcribe visible ink only, ignore scraps of adjacent lines, leave absent fields empty, use � for unreadable spans, retain historical marks and report clipping. For roman use U+035F for a joined underline and omit following punctuation. Do not let adjacent evidence override the visible spelling. The cross_score log prints strict, diagnostic and available counts. Its final section has three blocks per row against A, B and A=B respectively. Within each block the first three numbers count conflicts, unknowns and compatibles among mismatches, the last three among matches. T and P denote manually isolated Tesseract and Paddle. Lowercase tess and hybrid denote automatic cuts.

The optional Urdu-only diagnostic uses the public [SI-26 TrOCR checkpoint](https://huggingface.co/qandeelasim13/urdu-ocr-trocr-si26/tree/a9ef072320b50014f6df7ed9db807810157a410e). Put config.json, generation_config.json, preprocessor_config.json, tokenizer_config.json, special_tokens_map.json, merges.txt, vocab.json and model.safetensors in reports/p19/trocr. Run `python3 pilot19/urdu_model.py run` with PyTorch and transformers. Only local files are read. No third-party model code is loaded. Omit run to rescore saved drafts.

The optional browser check uses Chrome and Playwright in the neighboring yomitan checkout. Open reports/p19/compare.html alongside the local PNGs. Readers can hide answers, inspect native pixels and export notes. No notes persist automatically. Research notes do not mark a row verified. Use the local page manifests, models.json, readers-all.json, geometry-breakdown.json, per-page TSVs and raw engine logs to audit runs. The official Paddle and Tesseract files used here are pinned in [models.sha256](models.sha256). Verify from the repo root with `shasum -a 256 -c pilot19/models.sha256`.

For a synthetic positive control, `node pilot19/control.cjs` uses local Chrome and the system Noto Nastaliq Urdu font to render five invented examples. Then run `python3 pilot19/urdu_model.py control`. Compare the saved output with control.json. The same image transformation and decoding settings apply. No historical material is sent to a service. The pilot used Python 3.11, PyTorch 2.6.0 and transformers 5.15.1. The installed optional audio extension was incompatible with PyTorch and the automatic processor could not load the legacy tokenizer. The standalone process skips optional audio/video imports, applies the checkpoint's RGB square resampling and normalization with Pillow, and decodes the supplied RoBERTa vocabulary and merges using byte-level BPE. No shared packages were changed.
