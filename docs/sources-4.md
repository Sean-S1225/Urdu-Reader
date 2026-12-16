# Modern Urdu vocabulary review · 16 December 2026

## Data selected for Reader 4

[Unicode CLDR release 47](https://github.com/unicode-org/cldr/tree/release-47/common) supplies parallel terminology. [Unicode License v3](https://github.com/unicode-org/cldr/blob/release-47/LICENSE) permits adaptation and redistribution with its notice. The archive includes the complete pinned notice in index.json attribution. The manifest pins the license and four XML inputs by SHA-256. No standards text or artwork is included.

[cldr.py](../cldr.py) aligns the two locales by concept ID. It takes long singular unit patterns, place and language names, and selected short annotation names. The [allowlist](../lexicon/cldr-ids.txt) contains 86 units, 58 geographic or regional labels, seven languages and 80 everyday labels such as mobile phone and ambulance. CLDR labels give a single interpretation. The build ignores annotation keyword lists, alternate labels and unmatched IDs. Run `python3 cldr.py` to inspect the broader candidate list locally.

The separate [editorial list](../lexicon/current.tsv) contains 187 original English glosses covering public affairs, everyday services, technology and connective expressions. Gaps in local development diagnostics helped select some headwords. The list contains no corpus sentences or frequency estimates. [Form links](../lexicon/current-forms.tsv) cover 47 reviewed inflections. Entries are AI-assisted and await fluent-speaker review.

New terms use exact dictionary matches plus native spelling normalization and explicit forms. They have no automatic suffix flags pending noun-class review. This avoids proposing productive plurals of measurements or place names. Existing bank contents stay byte-identical. Adding a compound can change how much text is selected. The browser tests check this on مصنوعی ذہانت. The build rejects normalized collisions with old entries or other additions.

## Other sources screened

* [PanLex](https://dev.panlex.org/assimilation-principle/) offers translation facts under CC0. Its [snapshot and API options](https://dev.panlex.org/interface-strategy/) merit a separate Urdu sample. Before importing, check the source dictionary behind each pair, direct versus inferred translations, Urdu script and homographs. No PanLex content or coverage estimate is included here.
* The [FreeDict index](https://download.freedict.org/dictionaries/) and [WikDict recommended TEI index](https://download.wikdict.com/dictionaries/tei/recommended/) yielded no direct urd-eng or eng-urd package in this check.
* [Lughat](https://lughat.danixsoft.com/sources/) points back to English Wiktionary and Kaikki. Do not count this as independent evidence for a sense already sourced from that pipeline.

See [SOURCES.toml](../SOURCES.toml) for the inherited restrictions. Builds remain local pending review of the combined data and individual source notices.
