# Where Lafz helps a reader, and where it falls short

December 2026 · Milestone 13 baseline · [All 190 observations](lookup-probes.tsv) · [Reproduce](../benchmark14.py)

**Build for the person in the middle of a sentence.** A learner encountering عام needs to tell it apart from آم, see what the surrounding phrase means, judge whether an old sense fits, then return to the text. The strongest opportunity is to make those decisions possible from one offline lookup, backed by visible evidence. A general claim to have the largest or most accurate dictionary would be unfounded.

## What we measured

I chose 160 distinct query slots before running the comparison. The 30 English prompts run against both languages. These are diagnostic, handpicked and informed by known problems. This is neither a random sample nor a held-out evaluation. Tests reflect normalized key availability. A key may refer to a different sense, a name or an erroneous analysis.

For Lafz I counted Reader headwords, stored form links and English Wiktionary table targets in that order. English prompts count direct table headwords only. This omits gloss search, browsing, spelling suggestions, runtime deinflection and opt-in packs. For [Urdu Samajh](https://github.com/rohan-c0de/ReadUrdu-Devanagari-English/tree/4cbf70802a9ad39d14318178f489447c6af3899f) I used a local, hash-checked key inventory and a Python model of [normalization, suffix and prefix fallback](https://github.com/rohan-c0de/ReadUrdu-Devanagari-English/blob/4cbf70802a9ad39d14318178f489447c6af3899f/background.js). It removes spaces and folds several letters that Lafz distinguishes. The comparison excludes approximate character transliteration. These are modeled key hits, without testing extension selection, English field completeness, latency or translation accuracy. No competitor definitions are bundled.

|Urdu topic, 10 each|Lafz baseline|Samajh exact|Additional Samajh rules|
|---|---:|---:|---:|
|Everyday|10|10|0|
|Ambiguities|10|10|0|
|Orthography|8|6|2|
|Inflections|9|7|3|
|Verbs|9|9|1|
|News|9|9|0|
|Technology|7|3|0|
|Phrases|5|0|0|
|Literature|10|10|0|
|Rarer literary spellings|6|8|1|
|Total|83|72|7|

73 shared hits, 10 only in Lafz, 6 only in Samajh, 11 missed by both. Lafz's 83 break down into 66 headwords, 14 form links and 3 translation targets. The phrase result deserves caution. A double-click tool is optimized for single words. Splitting ویب سائٹ into two probes and testing وزیر and اعظم separately also changes the question. Try both joined and separated queries in future rounds.

* **Learn from Samajh** — خوشبوئیں reaches a stem, کیجیے has an exact key. Record the route to the lemma. A guessed stem such as the one for جنوں can be misleading. A historical source can supply a genuine literary headword such as صبا even if no modern entry is enabled.
* **Learn from the shared failures** — عہدیداروں needs spelling and inflection together. یاد آنا, نظر آنا and جان دینا need expression-level evidence. Finding each constituent cannot establish the compound meaning.
* **Check marginal value** — optional Urdu Wiktionary backlinks cover four of the 17 misses (بےخبر, ہاتھ بٹانا, مژگاں, رند). Only ہاتھ بٹانا is one of the five missing phrase probes. Review these individually. A backlink says an English article lists the Urdu expression.
* **Other directions** — baseline Hindi 28/30. English to Hindi tables 27/30, English to Urdu 20/30. The two new editions add 0, 0 and 7 previously missing keys respectively. For Urdu, the seven are main, common, principal, take care of, look after, in spite of and mobile. A missing table key can already be searchable through a definition.

### What changed after the comparison

Reader 7 adds links for ذمہدار, خوشبوئیں and کیجیے, moving the same Urdu panel from 83 to 86 matches. Hindi Reader 2 adds मुलाकात and moves from 28 to 29. These are targeted fixes to known misses. Keep those probes as regression tests and reserve new passages for independent evaluation. The [source study](sources14.md) also reports token coverage for larger corpora.

Another useful contrast emerged from [Rekhta](https://www.rekhtadictionary.com/meaning-of-vaada-karnaa) and [UrduPoint](https://www.urdupoint.com/dictionary/urdu-to-english/wada-karna-meaning-in-english/103381.html). Both give وعدہ کرنا its own landing page. The old pipeline missed it because the [Urdu Wiktionary source](https://ur.wiktionary.org/w/index.php?oldid=97994) links only the first component. The new Phrase Links pack captures the full expression from the line. It can now be selected directly while reading. Sense ordering remains a weakness, especially for less familiar English uses.

## Same task, different answers

These are public entry and product-page observations, including indexed excerpts. No sign-in, bulk querying or private API. Pages can change. Absence of evidence on one page says little about a whole service. Feature descriptions from stores and sites were not independently exercised.

|Task|Evidence|Decision for Lafz|
|---|---|---|
|Which आम?|Rekhta shows the [fruit with آم](https://www.rekhtadictionary.com/meaning-of-aam-1), separately lists [compounds of عام](https://www.rekhtadictionary.com/compound-words-containing-aam?lang=ur) and gives [multilingual treatment of خیال](https://www.rekhtadictionary.com/meaning-of-khayaal).|Use Rekhta as the benchmark for moving from word to expression. Preserve each attested mapping with its sense. Hindi spelling alone cannot establish which Urdu example to show.|
|English **main** in Urdu|[Hamariweb](https://hamariweb.com/dictionaries/main_urdu-meanings.aspx) leads with مرکزی. [UrduPoint](https://www.urdupoint.com/dictionary/english-to-urdu/main-meaning-in-urdu/58803.html) foregrounds اہم. [Urdu Wiktionary](https://ur.wiktionary.org/wiki/main) lists alternatives under separate adjective and noun headings. Its extracted labels miss both prominent choices.|A real weakness. The baseline Urdu table lacks the headword. Following principal gives a related result, and the new edition adds a direct article. Neither answers all of “main road”, “main reason” and “water main”. Seek licensed contextual evidence for each.|
|English **main** in Hindi|[Cambridge](https://dictionary.cambridge.org/dictionary/english-hindi/main) pairs मुख्य with usage. [Collins](https://www.collinsdictionary.com/dictionary/english-hindi/main) supplies examples. [Shabdkosh](https://www.shabdkosh.com/dictionary/english-hindi/main/main-meaning-in-hindi) covers specialized uses. [HinKhoj](https://dict.hinkhoj.com/main-meaning-in-hindi.words) mixes मैं into its page heading.|Keep English direction strict. Show examples attached to a specific sense ahead of unrelated sentence matches. Roman input could eventually have its own explicit mode.|
|How should I read خیال رکھنا?|[UrduPoint](https://www.urdupoint.com/dictionary/urdu-to-english/khayaal-rakhna-meaning-in-english/120205.html) highlights “take into account”. A caregiver and someone bearing a fact in mind need different explanations.|Identify the whole phrase, show the source's context, separate “care for” from “bear in mind”. Surface unaligned sentence pairs as reading evidence only.|
|Can I read Urdu in Urdu?|[Urdu Lughat Board](https://udb.gov.pk/result_details.php?word=1967) advertises 264,000 words over 22,000 pages. See also [an individual record](https://udb.gov.pk/result_details.php?word=57973).|This is the depth benchmark for historical monolingual lookup. Our small pilot cannot substitute for it. Preserve source date, printed text and page evidence.|
|What if I only know the sound?|[Lughat](https://lughat.danixsoft.com/) advertises 7,596 words with Roman, Urdu and English search. Its [source page](https://lughat.danixsoft.com/sources/) explicitly identifies English Wiktionary via Kaikki.|Clear source pages and Roman entry are useful. Importing a reprocessed copy of the same underlying lexicon adds little independent evidence.|
|Can I stay on the page?|[Urdu Samajh](https://github.com/rohan-c0de/ReadUrdu-Devanagari-English) offers double-click assistance with Devanagari and meanings. A [third-party Rekhta extension](https://github.com/bhavykhatri/RekhtaDictionaryExtension) addresses the same friction.|Our Yomitan support and offline packs are meaningful advantages for readers who use Anki. Installation, language selection and pack ordering remain real costs. Offer a minimal download path plus optional packs.|

## Patterns worth borrowing

* [Pleco](https://apps.apple.com/us/app/pleco-chinese-dictionary/id341922306) integrates reading, dictionary add-ons and study. Prioritize a per-dictionary order, temporary reveal and persistent hide. When a book needs historical vocabulary, changing one preference should suffice.
* [WordReference](https://www.wordreference.com/) makes it natural to move between dictionary evidence and discussion. Start with a correction link tied to a source revision. Moderation and private reading histories need separate design before hosting a forum.
* [Reverso Context](https://context.reverso.net/translation/about) illustrates browsing translations in use. A sentence containing a word may illustrate another sense. Keep the query highlight distinct from the original contributor's focal word.
* [Tagaini Jisho](https://tagaini.net/manual/) is a useful Japanese learner reference for search and study workflows. It is a separate product from Jisho.org, for which I could not verify a comparable live walkthrough.

## Next evaluation

1. Recruit independent Urdu and Hindi readers to score the first three answers for relevance, misleading senses and time to a useful answer on unseen passages. Include prose, poetry, news and ordinary messages.
2. Keep identical queries and capture date, direction, device, consent and failure mode. Score direct translations, suggestions, stem guesses and OCR separately. Include a negative test for عام → mango and main → میں.
3. Test installation from a clean profile and a second visit with saved preferences. Compare offline availability, keyboard operation, small screens and time to repeat lookup. No ad-density, traffic or revenue estimates were made here.
