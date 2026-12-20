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

Use Python 3.11, Pillow, SciPy, NumPy, PyYAML, onnxruntime, pdfimages, macOS Monaco, and the local M16 Tesseract.js 6 installation. Place official PaddlePaddle Hugging Face model files from `{arabic,devanagari,latin,en}_PP-OCRv5_mobile_rec_onnx` under `reports/p19/<language>.onnx` and `.yml` (upstream inference.onnx and inference.yml). Put official tessdata_best Hindi in the same folder as `hin.traineddata.gz`. No network needed at runtime.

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

After observing the initial test geometry failure, add two further pages per stratum in exactly the same rank order, avoiding prior neighbors. The first twelve assignments are unchanged. Use `python3 pilot19/sample.py plan-v` and then the same commands with `v`, reading files named validationA.json to validationD.json. SHA-256 of the extended plan is `649b0c4153f03ac8836158de6634a3677809ed4e0d9c142bc09c41616e0858a6`. Only the automatic marker detector changes. Search 1,050 pixels into the column instead of 580, permit four isolated ink pixels on either side of the marker. Preserve original d/t behavior. Never pool repaired development results with unseen validation.

## Cross-script follow-up lock

Use the first 37 evaluated heads for exploratory comparisons. The Urdu crop stays fixed as adjacent evidence changes. Two fresh readers for each of Urdu alone (U), plus roman (UR), plus Nagari (UN), and both (UNR) receive identical instructions to copy the first column with uncertainty notes. R and N are separate readers shown only those script pixels. Compare like for like on the 22 with Nagari. A and B are independent column drafts from the original experiment. This is a context ablation on previously studied material. Keep ink, annotation and comparison keys separate.

The additional x split uses two more ranked pages per stratum, same bands and exclusions, for heads only. Plan SHA-256 `adcb65b1c33328c2d2a50f84544e0cff0db9438e0b04ddcfacdd2123733ca768`. Re-render if less than 1% foreground in the first PDF object. Test the fixed verifier on manually isolated corresponding printed fields. Use fresh whole-context head drafts A/B, a separate Urdu-only reading and a reading with the printed roman beside it, plus independent roman-only and available Nagari-only readings. Compare those with offline OCR on the same manually bounded fields. No correction, no substitutions. Evaluate whole-head NFC agreement against both drafts and on their common subset. For detecting disagreements, report flags among misses, flags among matches, unknowns and incompatible candidates that escape detection. Conflict takes precedence over unknown. A compatibility result only says the observed consonants and carriers could correspond under a lossy mapping. Never fill in a recorded field with the implied form.
