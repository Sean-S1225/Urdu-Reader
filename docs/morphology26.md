# M26 · Morphology pilot

**Keep these predictions in research until individual rule families pass review.** The strongest result is agreement on habitual and perfective participles. Urdu adjective coverage is thin. Hindi masculine nouns ending in ा account for 68 of 104 held-out noun discrepancies. A general suffix rule cannot tell whether a noun inflects like लड़का or परमात्मा.

## Method

[The offline generator](../morphology26.py) uses normalized spelling, part of speech and head-template gender. Predictions are made before reading table cells. Scope includes four nominal classes (masculine long ā, feminine long ī and consonant-final nouns of both genders), ā-final adjectives, habitual participles, selected perfectives, irregular stems and multiword verbs inflected at the final component. It skips unspecified noun gender, unsupported endings and ambiguous multiple templates. It records the presence of a plural argument separately. Preserve sourced alternative plurals rather than treating them as predictions. No sentence-level agreement, mass noun restrictions, invariant adjective classification or full conjugations are claimed.

The pinned Kaikki extracts are partitioned by a deterministic hash of language and final word, with one bucket of five reserved for testing. Compounds sharing a final verb stay together. This produces uneven cell counts. Prior project work and hand-written examples have touched both languages, so the split measures extrapolation within familiar sources. It is not an independent human benchmark. Development conflicts led to explicit Urdu آنا handling and a spelling change for the Hindi जाना family before scoring the test split.

|Held-out cells|Urdu agreement / comparable|Urdu unscored|Hindi agreement / comparable|Hindi unscored|
|---|---:|---:|---:|---:|
|Noun|1,103 / 1,125|1,759|7,425 / 7,529|959|
|Adjective|77 / 84|126|462 / 462|301|
|Habitual|64 / 64|304|2,272 / 2,272|68|
|Perfective|60 / 60|252|1,936 / 1,936|56|
|Only cells changing spelling, across categories|922 / 943|1,778|9,312 / 9,410|1,046|

A cell agrees if the normalized predicted spelling occurs among the spellings for the same grammatical tags. A missing or differently tagged cell is unscored. Discrepancies may reflect class selection, ambiguous extraction, source variation or actual errors. Repeated senses can contribute duplicate predictions. The compound subset has only 16 comparable cells for Urdu and 2,632 for Hindi, all agreeing. Many share the same verb. Do not infer equivalent certainty across languages.

## Corpus checks

|Distinct held-out changed single-token predictions|Urdu|Hindi|
|---|---:|---:|
|Predicted spellings|2,087|6,649|
|Match in pinned Wikipedia counts|1,013|2,670|
|Match in UD news training text|117|357|
|UD also has a matching lemma and part of speech|93|286|

Among changed single-token **cells** with missing table evidence, Wikipedia contains 689/1,482 Urdu and 281/966 Hindi predicted spellings counted per cell. UD agrees on lemma and part of speech for 54 and 4 respectively. Inspect Urdu گھوڑے in train-s2962 or Hindi पुलों in train-s179. These are candidates for review. The corpus doesn't establish grammatical features or word sense. Lack of attestation isn't a veto. Reverse indexing preserves competing analyses, including ambiguous cases such as singular oblique and plural direct लड़के.

## Reproduction

Use the local M13 pinned source files, Wikipedia frequency TSVs and UD Urdu-UDTB and Hindi-HDTB news training files. Keep all UD material and reverse indexes private. No website or Yomitan builds consume these results.

```sh
python3 -m unittest test_morphology26
python3 morphology26.py both
```

Under reports/m26, each language and split has a summary JSON, per-cell JSONL including up to three UD sentence IDs when available, and a reverse JSON mapping spellings to all analyses in that split. The two splits must be combined for a complete reverse lookup. Before enabling any generated family, check held-out noun classes and variable adjectives against independent examples, audit unexpected homographs, and compare unmatched predictions against existing Reader forms.
