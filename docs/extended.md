# Hindustani Extended 1

Use the pack named for the script you **read**. Each is an independent English-gloss dictionary. Keep the corresponding Reader first in Yomitan, enable the optional pack below it, and use Word scan and search resolution with POS filtering on. Use separate Hindi and Urdu profiles. No extension update is needed for the [combined development build](hindi.md). Try [the browser examples](../extended.html).

|Lookup language|Original articles|Explicit keys|Generated keys|Source senses|
|---|---|---:|---:|---:|
|Urdu|Hindi|0|3,960|5,870|
|Hindi|Urdu|561|199|1,398|

**Generated** marks a proposed spelling. For example, چیتاونی points to चेतावनी, with the reading cetāvnī and a sense of warning. In the other direction तौहीद points to توحید, monotheism. **Explicit** means a literal spelling parameter agrees with the extracted form on the same article record, as with मेयार for معیار. Neither label establishes which sense applies in a sentence. Leave Extended disabled to avoid all project-generated search spellings. The Hindi lookup pack currently bundles both categories.

All meanings and qualifiers come from [English Wiktionary](https://en.wiktionary.org/) via the pinned Kaikki snapshots under CC BY-SA 4.0. Each result credits and links to the original language section. No AI-generated definitions, FreeDict, WordNet or corpus entries are included. The English text describes the original headword. When mining, the Word field contains the lookup key. Preserve the glossary on your card to keep the label and source.

## Selection and limits

- The builder reads single-word nouns, verbs, adjectives and adverbs with exactly one extracted romanization. It excludes pointers to other forms and alternative spellings. The romanization may itself come from a template. This avoids reconstructing vowels from unmarked Urdu at lookup time.
- Existing explicit Hindi-to-Urdu mappings remain subject to Reader 5 decisions. A literal target parameter anywhere for the same source word blocks generation. An extracted tag alone can corroborate a generated form but cannot promote it to explicit. Conflicting tagged spellings prevent generation.
- Deterministic conversion handles long vowels, dependent vowel signs, aspirates, retroflex consonants and nukta distinctions. Unsupported input and adjacent vowel tokens are skipped. Additional filters avoid common errors such as Hindi consonant clusters caused by schwa deletion and ambiguous Urdu spellings of Arabic loans. Short keys under four code points and readings under five are excluded.
- Reserve target article titles, existing dictionary keys including inflections, and Urdu holds. Reject competing source words or inconsistent readings and methods for a proposed key. The collision check excluded 234 Urdu and 8 Hindi candidate keys before the final filters. A native Yomitan pass against all existing packs then excluded another 8 Urdu and 1 Hindi full-word matches. The new rows have negative scores and no grammar flags or inflection links. Previously unknown homographs, other installed dictionaries and different settings can still produce conflicts.

### Spelling check

The converter receives only a romanization and the target language. Compare its normalized output against distinct source word, reading and explicit spelling triples. The filtered column applies length and sound-pattern restrictions before dictionary overlap checks. These are development examples used to tune the rules. The shipped generated entries lack the same explicit evidence, so these percentages cannot establish their accuracy.

|Target|Explicit triples|Exact among attempted conversions|Exact after filters|
|---|---:|---:|---:|
|Urdu|8,060|5,776 / 7,353|2,565 / 2,875 (89.2%)|
|Hindi|3,476|1,564 / 2,891|570 / 633 (90.0%)|

### Reading checks

Every one of the 4,720 new keys returned its expected full-length headword through the native translator with the existing packs enabled. The local audit compared all 7,268 sense records against the pinned articles and rendered glosses. Chromium 131 tested three hovers per profile and one mock Anki save each, including the spelling label. Urdu آم kept mango without ordinary. Hindi आम kept both readings. The extension logged transient displaySetCustomCss frame warnings during setup. All lookup and note assertions passed.

Separate, post-build diagnostics compare normalized strings only. The [Urdu-UDTB](https://universaldependencies.org/treebanks/ur_udtb/index.html) development split had 32 matching types across 131 of 14,581 token occurrences. [Hindi-HDTB](https://universaldependencies.org/treebanks/hi_hdtb/index.html) had 7 across 15 of 35,217. Proper nouns accounted for 40 and 10 occurrences respectively. For example, कुमार can supply a sense of youth even where کمار is a name. Treat these as opportunities for review. Contextual correctness was not scored.

## Additional sources

[FreeDict English–Hindi 1.6](https://download.freedict.org/dictionaries/eng-hin/1.6/) credits Anusaaraka and states GPL v2 or later in the TEI header. Of the [previously identified gaps](hindi.md), 4,002 single-token Hindi strings point to one English article with a single alphabetic English headword. The English POS breakdown includes 2,520 nouns and 1,242 adjectives. In an analogous overlapping sample, 1,589 of 2,738 English heads occurred literally in existing glosses. Different wording can miss valid equivalents and matching words can hide different senses. Keep reverse links in a separate review queue with the original direction and POS. Only 13 queue strings overlap the new Hindi pack. The Hindi WordNet list contains 1,660 and the development split contains 70.

IIT Bombay provides three distinct resources.

- The [Hindi WordNet site](https://www.cfilt.iitb.ac.in/wordnet/webhwn/) describes a GNU FDL lexicon and GPL v3 software. Its [mobile page](https://www.cfilt.iitb.ac.in/MobileHindiWordnet/) also directs commercial users to contact IIT Bombay. Verify the actual distribution notices before reuse.
- CFILT's [IWN-En](https://github.com/cfiltnlp/IWN-En) provides manually linked Hindi and English concepts and includes Urdu links. The [mapping license](https://github.com/cfiltnlp/IWN-En/blob/master/LICENSE) is CC BY-NC-SA 4.0. Keep this separate from the broadly reusable packs.
- The [CFILT word lists](https://huggingface.co/datasets/cfilt/iwn_wordlists/blob/main/README.md) by Shivam Mhaskar and Diptesh Kanojia are also CC BY-NC-SA 4.0. In local diagnostics, splitting comma-separated strings and normalizing yielded 50,987 Urdu and 105,402 Hindi spellings. They matched 580 generated Urdu keys, 112 explicit Hindi keys and 38 generated Hindi keys. These lists carry no English sense alignment. Neither presence nor absence settles a spelling's meaning.

## Reproduce

Build both base Readers first using the [repository setup](../README.md) with the combined native checkout and its dependencies. Run from the repository root.

```sh
python3 extended.py
python3 check_extended.py
node browser.cjs artifacts/chrome-hindi-test --extended --v5=Reader
node browser.cjs artifacts/chrome-hindi-test --extended --hi
```

Local files under reports/extended include benchmark triples, protected native matches, sense inventories, screenshots and mock notes. For optional noncommercial diagnostics, run python3 hindi_sources.py and then python3 evaluate_extended.py with the two development corpora in the same locations as the Reader evaluations. The FreeDict review TSV stays under reports/hindi. Diagnostic files never feed the builder.
