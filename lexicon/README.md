# Reader 3 editorial review

These working annotations were prepared with AI assistance. They still need review by a fluent Urdu speaker. A matching spelling can represent a different sense or a grammatical form. No corpus frequency enters the scoring rules.

* `senses.tsv` selects 322 senses for 286 spellings. The source is [English Wiktionary contributors via Kaikki](https://kaikki.org/dictionary/Hindi/), Hindi entries with an Urdu form, pinned in [SOURCES.toml](../SOURCES.toml). Read each ID between `en-` and `-hi-` as the source article title. For example [ऑस्ट्रेलियन](https://en.wiktionary.org/wiki/ऑस्ट्रेलियन#Hindi) links to a [contributor history](https://en.wiktionary.org/w/index.php?title=ऑस्ट्रेलियन&action=history). The build links each adaptation to its article. Changes include selecting Urdu equivalents, reassigning grammatical categories and editing glosses. An empty final field keeps the source gloss.
* `holds.tsv` records reasons for declining the proposed senses of 92 spellings. Other readings of the same spelling can still be useful. For example میچ gets a sports sense and نکل links to نکلنا.
* `modern.tsv` adds 60 editorial glosses, including compound verbs and technology terms. `forms.tsv` specifies 33 analyses whose destination and part of speech must exist. `preferences.tsv` records three ranking exceptions.

Wiktionary text adaptations are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [Urdu-UDTB](https://github.com/UniversalDependencies/UD_Urdu-UDTB) training split (IIIT-H and Bhat et al., [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)) was used locally to prioritize review. No training sentences or frequencies are bundled. See the manifest for restrictions before any redistribution.

Run `python3 sources_check.py` followed by `python3 modern.py` after building Reader 2. The local `reports/reviewed.tsv` records individual choices and omissions. Building Reader 3 resolves approved references directly from the pinned extract and writes `reports/additions.json`. No treebank is required for the dictionary build.
