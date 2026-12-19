# Milestone 14 · New dictionaries and the evidence behind them

December 2026 · [Competitor study](competitors.md) · [Build and test](milestone14.md)

## What I would prioritize

1. **Review Urdu Wiktionary's English entries first.** They cover real gaps at low extraction cost. Start with a sample weighted by actual missed words, plus a random sample of the long tail. Score the English sense and part of speech separately. The edition can be a useful second witness even when a reverse lookup is incomplete.
2. **Build a modern Urdu-in-Urdu collection.** The current pilot is small and idiom-heavy. Compare its definitions with Urdu Lughat Board and Farhang-e-Asifiya on the same words. Seek explicit reuse terms for modern editorial work. Use a separate historical collection for older senses.
3. **Keep history and cross-script evidence accessible.** Dated dictionaries are valuable for literary reading. A link between spellings cannot establish every English sense, even with a matching part of speech.
4. **Scale by measured usefulness.** The encyclopedia token results below make the case for inspecting Urdu Wiktionary. For Hindi, the larger near-term gain in news is careful spelling coverage. Investigate a separate transcription pipeline for Hindi Shabdsagar.

## What the files actually contain

[Extraction code and SHA-256 pins](../editions.py) use Wikimedia article snapshots from December 2026. The parser examines namespace zero, includes redirects in page counts, and accepts only particular section formats. Counts describe the extraction, never total dictionary size. Source URLs containing latest can change. Keep the local pinned downloads. Local records carry article revision IDs where the XML provided one.

|Snapshot|Pages examined|Pilot output|Try in local Lafz|
|---|---:|---|---|
|[Urdu Wiktionary](https://dumps.wikimedia.org/urwiktionary/latest/)|31,348|53,009 English label rows under 20,131 article titles. 922 monolingual rows across 919 normalized spellings.|[پانی](https://ur.wiktionary.org/wiki/پانی), اپنے منہ میاں مٹھو, main|
|[Hindi Wiktionary](https://dumps.wikimedia.org/hiwiktionary/latest/)|197,595|722 English labels under 549 titles. 1,346 Hindi rows across 815 spellings. Historical sections handled separately.|भाषा, राज्य|
|[Arabic Wiktionary](https://dumps.wikimedia.org/arwiktionary/latest/)|459,845|68 readable glosses under 54 Urdu spellings, extracted from Urdu sections. Eight translation-template matches held out.|[عدل](https://ar.wiktionary.org/wiki/عدل), اسلام|
|[Persian Wiktionary](https://dumps.wikimedia.org/fawiktionary/latest/)|157,355|24 glosses under 19 Urdu spellings. 36 template matches held out.|خدا, راہداری|
|[Punjabi Wiktionary](https://dumps.wikimedia.org/pawiktionary/latest/)|15,656|One matching Urdu section under the tested convention. Too little for a pack.|No import|
|[German Wiktionary via Kaikki](https://kaikki.org/dewiktionary/Urdu/)|Language subset|1,885 glosses under 1,643 Urdu spellings.|کتاب, پانی|
|[French Wiktionary via Kaikki](https://kaikki.org/frwiktionary/Hindi/)|Language subset|1,495 glosses under 1,258 Hindi spellings.|किताब, पानी|

The Arabic and Persian pilots read definitions inside an explicitly identified Urdu section. A word shared by Arabic and Urdu on a page with several language sections does not by itself qualify. The German and French pilots use the extracted language code, reject form-of senses, retain complete gloss paths and link to the live article. Some glosses are labels, short equivalents or cross-references. The scripts do not assess register, plausibility or speaker acceptance.

### English queries and reverse links

|New source|Normalized pairs|Absent from existing English translation tables|Additional English keys|Additional target spellings beyond Reader forms and tables|
|---|---:|---:|---:|---:|
|Urdu edition, whole linked labels|52,895|49,090|16,558|13,099|
|Hindi edition, whole linked labels|720|251|37|62|
|Urdu verb phrases alone|4,936|4,839|—|2,205|
|Combined Urdu labels and phrases|57,831|53,929|17,307|15,274|

The comparison uses lowercased English headword and normalized target text. This ignores grammatical duplicates, capitalization and English sense distinctions. The baseline is the project's pinned English Wiktionary **translation tables**. An absent pair may already be searchable through a Reader gloss. The final column compares target spellings to the M13 inventories. 2,175 of the 2,205 additional phrases are also absent among first-pass labels.

The direct source direction matters. For example, [Urdu Wiktionary's promise revision](https://ur.wiktionary.org/w/index.php?oldid=97994) lists وعدہ کرنا under an English verb. A search for the Urdu phrase returns a list of English articles containing that label. The underlying article does not supply a ranked, comprehensive Urdu definition. The [separate phrase extractor](../compounds14.py) requires an English section, verb heading and verb template, then accepts a complete delimited label containing a linked base and a listed final verb outside the link. It copies the actual verb. No Cartesian product of nouns and verbs is generated.

The second pass recovered 4,949 rows under 2,649 English titles, representing 2,436 Urdu phrases. For وعدہ کرنا the sources include pledge, plight and promise. The unusual English senses illustrate why raw backlinks need context and should be optional. For comparison see [Rekhta](https://www.rekhtadictionary.com/meaning-of-vaada-karnaa) and [UrduPoint](https://www.urdupoint.com/dictionary/urdu-to-english/wada-karna-meaning-in-english/103381.html). No competitor text was imported.

### How much does that help in running text?

|Normalized token hits|M13 Reader and tables|With new spelling and form links|Also counting every English article label from the new edition|
|---|---:|---:|---:|
|Urdu Wikipedia|80.609%|80.638%|83.763%|
|Urdu news|79.877%|79.953%|83.252%|
|Hindi Wikipedia|86.041%|86.222%|86.526%|
|Hindi news|90.282%|91.087%|91.094%|

[Measurement](../check14.py) uses the [M13 corpora](milestone13.md). The final column is a hypothetical lookup ceiling for these sets of single-token keys. It includes labels with unrelated senses. No phrase credit, automatic approval or judgment about the correct meaning of each occurrence. News informed the spelling queue, so it cannot serve as a blind effectiveness test.

[Queue classification](../gaps14.py) covers all 1,745 Urdu and 2,224 Hindi candidates. These are exclusive first-match buckets in the order shown. Only a subset received individual editorial review.

|Route|Urdu|Hindi|
|---|---:|---:|
|Existing optional pack|120|7|
|Spacing or nukta variant|21|224|
|English entry in the new edition|515|4|
|Variant of annotated lemma|2|87|
|Platts sample or Shabdsagar|1|415|
|Still unresolved|1,086|1,487|

94 distinct Editorial spellings had some evidence in the Urdu edition. Only 14 had selected exact English equivalents with compatible grammatical labels. For example [available](https://ur.wiktionary.org/w/index.php?oldid=84260) lists دستیاب. Two further string matches, فی الحال and برخلاف, had problematic source labels. An exact string alone cannot resolve that mismatch. The new Selected Links pilot contains the 14 replacements and 29 further manually selected links. AI assisted selection. These are independent of the project's generated wording, but copying between underlying dictionaries remains possible.

## Historical and monolingual sources

* [Hindi Shabdsagar notice on Hindi Wiktionary](https://hi.wiktionary.org/wiki/साँचा:Shabdsagar) identifies the 1929 edition as a possible public-domain source. The extractor retained 123,607 readable sections beginning with the article title. The offline preview includes 16,721 whose spellings also occur in at least five Hindi Wikipedia articles within the first 100,000 ranks. This limits size and does not certify modern usage. Check the actual scan edition, transcription errors and later edits before publication.
* [Platts 1884](https://archive.org/details/platts-a-dictionary-of-urdu-classical-hindi-and-english-1884) contributes 19 pilot records with working English excerpts and 500 additional scan crops with raw OCR. Each headword is an AI-assisted draft. Compare the image and page before relying on it. The pilot's Hindi spellings are searchable. The additional 500 use Urdu script only. No material from the [DSAL transcription](https://dsal.uchicago.edu/dictionaries/platts/) has been merged.
* [Farhang-e-Asifiya](https://www.maktabah.org/en/item/2370-farhang-asfiya-ur) and [Noor-ul-Lughat](https://archive.org/details/NoorulLughatwithContents) are promising Urdu historical scan leads. Identify edition, editor, year, scan provider and reproduction terms for each volume. Start with a dispersed sample and compare against two independent readings before estimating production cost.
* [Urdu Lughat Board](https://udb.gov.pk/result_details.php?word=1967) is the strongest institutional lead for historical Urdu definitions. [Feroz-ul-Lughat](https://stage.islamhouse.com/ar/books/582813/) is another Urdu dictionary lead. The latter's Arabic catalogue entry does not make it an Urdu-to-Arabic dictionary. No usable bulk redistribution grant was verified for these editions.

## Additional bilingual sources

**Apertium.** The [separate Urdu–Hindi pair repository](https://github.com/apertium/apertium-urd-hin) carries [GPL v3 text](https://github.com/apertium/apertium-urd-hin/blob/master/COPYING). The [bilingual XML](https://github.com/apertium/apertium-urd-hin/blob/master/apertium-urd-hin.urd-hin.dix) contains 4,943 entries. Our [audit](../crosswalk14.py) retains 4,300 distinct simple tagged rows, of which 3,831 are bidirectional, 300 Urdu to Hindi only and 169 Hindi to Urdu only. Respecting directions leaves 4,064 unique forward pairs and 3,960 reverse pairs. 1,269 Urdu and 819 Hindi query spellings lie outside the respective M13 key sets. None of this is English sense coverage.

It distinguishes आम as a noun paired with آم and as an adjective paired with عام. It also contains a suspect قطب to किताब link. The standalone viewer preserves the source directions for inspection. The audit found 37 exact spelling pairs among 3,960 generated Urdu pairs and seven among 199 generated Hindi pairs in Extended, using each lookup direction. A translation pair cannot validate a borrowed gloss or license a separate derivative automatically. Keep GPL-derived output isolated pending a complete distribution package.

**PanLex.** Its [catalogue](https://panlex.org/source-list/) explicitly includes unprocessed sources. The retrieved HTML ended partway through a record. I inspected 4,877 complete catalogue records before that cutoff. Examples from the retrieved portion follow. The numbers are catalogue denotations, not unique English headwords or confirmed reusable translation pairs.

|Catalogue identifier|Lead|Catalogue count|
|---|---|---:|
|eng-urd:Siddiqi|Waseem Siddiqi, [English to Urdu Dictionary](https://www.scribd.com/doc/8509778/English-to-Urdu-Dictionary), 2008|121,386|
|eng-hin:Chaitanya|Vineet Chaitanya and colleagues, [IIIT Hyderabad](http://ltrc.iiit.ac.in/onlineServices/Dictionaries/Dict_Frame.html)|61,832|
|urd-ita:Questa|Franco Questa and Dinesh Prabhu, [Dizionario generale Urdu](http://dizionario.dejudicibus.it/)|14,030|
|urd-hin:Rathi|Apertium Urdu–Hindi, independently audited above|9,392|
|fra-urd:DFFO|FREELANG French–Urdu|4,300|
|eng-urd:ApniUrdu|ApniUrdu dictionary|Unknown|

PanLex [describes its assimilated data as CC0](https://dev.panlex.org/assimilation-principle/). This does not assign CC0 to the books or websites in the catalogue. The [interface page](https://dev.panlex.org/interface-strategy/) pointed to a snapshot URL that returned the general site in this check. Obtain a versioned extract with source IDs, inspect actual directly co-listed expressions and quantify duplicate sources. No PanLex pairs or Scribd text entered the product.

**Other candidates.** [CLE Urdu WordNet](https://cle.org.pk/clestore/urduwordnet.htm) advertises 6,000 words with academic noncommercial access and separate commercial licensing. [Urdu UKC](https://datascientiafoundation.github.io/LiveLanguage/datasets/urd-ukc-lexicon-/) lists noncommercial share-alike terms. [Lexicala](https://lexicala.com/urdu-language-data/) is a potential negotiated English–Urdu supply route. [Quran word-by-word data](https://github.com/Mushaf-Learning/quran-word-by-word) is a specialized Arabic reading lead. Inspect rights for each language's translation separately from the code license. [Makhzan](https://github.com/zeerakahmed/makhzan) is an Urdu corpus lead with restrictions on republishing text. None was imported.

## Release boundary

The [Wikimedia terms](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use) describe attribution, change notices, share-alike and exceptions. Keep links to articles and histories, identify extraction and reformatting and preserve applicable [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) notices. Verify third-party imports separately. The new pilots remain local. For a possible ad-supported website keep noncommercial sources outside the deployment build, document rights for each edition, and resolve source and corresponding-code obligations before distributing copyleft derivatives. No source owner was contacted.
