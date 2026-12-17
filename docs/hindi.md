# Hindi Reader 1 and native Hindi support

Hindi Reader is an offline Devanagari-to-English dictionary for the combined Hindi and Urdu Yomitan development build. The Urdu dictionaries remain separate. No automatic transliterations or project-written definitions are used.

## Try it locally

1. Use a separate Chrome profile for this experiment. In chrome://extensions enable Developer mode, choose **Load unpacked** and select the extracted `artifacts/chrome-hindi-test` folder containing manifest.json. If starting from the locally packaged ZIP, extract `artifacts/Yomitan-Hindi-Urdu-Dev.zip` first. Avoid running two Yomitan extensions in one browser profile.
2. Select **Hindi (hi)** in Yomitan. Apply the recommended settings for word scanning and lookup, and add । and ॥ as sentence boundaries if absent. Keep grammatical filtering and dictionary inflections enabled.
3. Import `artifacts/Hindi-Reader-1.zip` without extracting it. Enable Hindi Reader EN 1. Refresh the reading tab.
4. Open [the browser checks](../hindi.html) with file URL access enabled. Hold Shift over the middle of the highlighted words. Try लड़का and लड़का, then the first word of ख़याल रखना.
5. Open the generated `reports/hindi/index.html` directly for offline source inspection. Try आम to see separate noun and adjective readings, or search by an Urdu spelling such as کتاب. Yomitan itself looks up Hindi headwords in this dictionary.

The additional extension was built and tested on a separate branch. Existing users of the earlier packaged Urdu build can continue using it. The shared source checkout on the Hindi branch also contains Urdu support.

## What is included

The pinned [English Wiktionary Hindi extract via Kaikki](https://kaikki.org/dictionary/Hindi/) provides 21,550 distinct headwords, including 2,099 multiword entries. There are 36,306 sense records, 87,255 distinct surface-to-lemma pairs and 106,930 searchable keys. The headword filter requires a Devanagari string with optional internal spaces or hyphens. Pure inflections and alternate spellings become links when a compatible gloss-bearing destination exists. Table forms can inflect compounds but cannot append extra auxiliary words to a headword. Pronouns masquerading as standalone verb forms are filtered.

Each sense retains its source article, source ID, POS, qualifiers, snapshot and license in `reports/hindi/Hindi.jsonl`. Headings show source romanization where present. For 9,793 headwords at least one reading has an explicit Urdu spelling. Both an Urdu template parameter and an extracted Urdu form must agree on that record. An Urdu spelling does not transfer to a different sense record just because the Hindi word matches. For example आम has separate mango and common senses with آم and عام respectively. Upstream mapping accuracy still needs speaker review.

The source text is adapted under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The package links to article histories via Wiktionary, names the extraction source and records adaptations. See [the source manifest](../SOURCES.toml). Compiled data stays local pending release review. Hindi Reader 1 SHA-256 is `8855e6176d93e084148380fa3a5e486dc91d358a918f5530d58b086b393ff6a7`.

## Native lookup

The [Hindi patch](../patches/hindi.patch) adds word scanning across dependent vowels, nukta, virama and nasal marks. Hindi preprocessing retains the original string and adds a canonical variant for Unicode differences or join controls within conjuncts. Nukta, vowel length and nasal distinctions are preserved. The single-step transformer proposes noun plurals and obliques, adjective agreement, habitual forms, infinitives, conjunctives, imperatives and selected perfectives. It cannot parse arbitrary syntax. The dictionary's grammatical flags constrain suggestions. In particular, an alternating ā noun must have table evidence. छात्रों points to छात्र, while छात्राओं points to छात्रा.

## Checks

Packaged Chromium passed 18 Hindi hovers and six mock Anki submissions. Tests verify exact sentence, original selected span, prefix, suffix, lemma and a gloss cue. They include both danda boundaries, a precomposed nukta letter, a join control and ख़याल रखना. The same package passed 26 Urdu hovers and six mock saves with all Reader 5 packs enabled. Transient preview frame errors occurred during settings setup. No real Anki profile, live site or Firefox installation was exercised.

Native tests passed 5,101 unit cases with 46 skips and 136 JSON checks, both TypeScript checks and changed-file lint. With every dictionary form link withheld, native rules alone recovered all nine selected noun, adjective and verb probes. The no-transform control did not recover those probe lemmas.

|Hindi-HDTB development target|Without native grammar|With native grammar|
|---|---:|---:|
|Expected lemma and POS among full-span matches, 3,975 triples|2,780|2,828|
|Correct first group, 3,975 triples|2,676|2,716|
|Expected lemma and POS, 1,395 inflected triples|1,057|1,105|
|Correct first group, 1,395 inflected triples|953|993|

These are distinct surface, lemma and POS triples from the [Hindi-HDTB development split](https://universaldependencies.org/treebanks/hi_hdtb/index.html) for nouns, verbs, adjectives, adverbs, postpositions and pronouns. The same dictionary was imported in both configurations. No previously recovered match disappeared. Four first results moved lower for सोने, झरनों, मानकों and गीतों. Some surface forms admit multiple grammatical analyses. Development examples informed rule tuning. The numbers measure lookup behavior, not accuracy of translations or population coverage. The CC BY-NC-SA 4.0 corpus is used only for local diagnostics.

## Additional source review

- [FreeDict English–Hindi 1.6](https://download.freedict.org/dictionaries/eng-hin/1.6/) supplies 25,642 English entries. Its TEI header specifies GPL v2 or later and credits the Anusaaraka dictionary. [The local audit](../hindi_sources.py) keeps only translation fields that consist of Devanagari words separated by spaces or hyphens. Among 16,227 distinct normalized Hindi strings, 10,422 were absent from the Hindi Reader search keys. Only 5,221 of those have no spaces. Of the missing strings, 844 point to multiple English headwords. Some strings paraphrase English concepts. Reversing them mechanically would misrepresent explanatory phrases as lexical entries. A separate, clearly labeled reverse index is worth evaluating under the original terms. No FreeDict definitions were imported.
- [IIT Bombay Hindi WordNet](https://www.cfilt.iitb.ac.in/wordnet/webhwn/) distinguishes the GPL v3 system and API from its GNU FDL lexicon. Investigate separately licensed sense identifiers and English mappings before importing any text. [HinglishKosh](https://github.com/apauldev/HinglishKosh) combines WordNet with Wiktionary and describes the WordNet input differently. Prefer verifying each upstream component.
- [C-DAC e-Mahashabdkosh](https://cdac.gov.in/index.aspx?id=mc_mc_emahashabdakosh) is a promising domain terminology reference. No reusable data grant was verified. [McGregor's Oxford Hindi–English dictionary](https://dsal.uchicago.edu/dictionaries/mcgregor/) displays a 1993 copyright notice. Neither was imported.
- The [FreeDict index](https://download.freedict.org/dictionaries/) and [WikDict recommended TEI index](https://download.wikdict.com/dictionaries/tei/recommended/) had no direct hin-eng package in this check.
