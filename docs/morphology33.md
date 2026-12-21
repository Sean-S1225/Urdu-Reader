# M33 · Better inflections and conversational evidence

The [new generator](../morphology33.py) matches the candidate favored by repeated corpus evidence in **110 of 113** previously reviewed disputes. This includes all 10 where the older rule had stronger support and 100 of 103 where the source table did. We used these cases during development. They measure progress on known problems. See the [M32 evidence criteria](corpus32.md) for limitations.

The three remaining cases illustrate different problems. कालाधन has internal agreement in कालेधन. Generalizing that to every compound would be risky. For سزا the input says masculine, while reviewed plurals سزائیں and سزاؤں follow the feminine rule. Preserve the input conflict for editorial review. Generated forms and variants stay offline. Existing safeguards on published inflections remain in effect.

## Changes and checks

* Hindi masculine nouns such as पिता, नाना and compounds ending in कर्ता retain ā. जूता still gives जूते. See the [declension overview](https://tplsites.s3.amazonaws.com/resources/HINin-ENGus/grammar/Number_Case_and_Types_of_Declension.htm).
* New coverage includes Hindi masculine i and u endings, Urdu masculine ی and feminine ā in both languages. Ambiguous feminine endings such as चिड़िया remain outside this rule.
* Urdu نیا produces نئے and نئی. Regular long ā verbs gain perfectives such as کھائی and खायी. Existing irregulars take priority. Secondary spellings such as खाई and variable noun forms are recorded separately and omitted from primary scoring and reverse lookup.

|Comparison with the same normalized Wiktionary extract|Hindi|Urdu|Total|
|---|---:|---:|---:|
|Previously disputed|431|91|522|
|Now matching|268|7|275|
|New differences on previously matching cells|24|0|24|
|Remaining differences on the original 59,009 cells|187|84|271|
|Additional predictions with matching reference|8,342|410|8,752|
|Additional predictions with different reference|43|22|65|
|Additional predictions without comparable reference|763|864|1,627|

This replay measures agreement, including possible source errors. The 24 new differences are four slots on each of six Hindi compounds. In Wikipedia the new oblique plurals have 38, 30, 18, 5, 1 and 0 occurrences respectively for अपहरणकर्ता, परामर्शदाता, प्रस्तुतकर्ता, जन्मदाता, आंदोलनकर्ता and आयातकर्ता. All six previous plurals have zero. Token counts alone cannot settle other slots or senses.

A separate news comparison uses [Hindi HDTB](https://github.com/UniversalDependencies/UD_Hindi-HDTB/tree/r2.16) and [Urdu UDTB](https://github.com/UniversalDependencies/UD_Urdu-UDTB) test data locally. Remove exact repeated sentences including matches in training and development, then count each distinct lemma, part of speech, gender, slot and observed form once. Of 24 changed analyses, 23 now match. Neither prediction fits the remaining नेता tagged oblique plural. Of 395 newly covered analyses, 333 match the primary spelling, 24 match an explicit alternative and 38 differ. These news files have prior project use. Neither replay establishes conversational accuracy.

## Conversational material

**First choice for both languages** is [AI4Bharat IndicVoices](https://huggingface.co/datasets/ai4bharat/IndicVoices). Its [metadata](https://huggingface.co/datasets/ai4bharat/IndicVoices/blob/main/README.md) lists 450,690 Hindi and 259,009 Urdu train and validation records across speech types. The collection-wide 15% conversational figure cannot establish language-specific transcript counts. [Collection methods](https://ai4bharat.iitm.ac.in/blog/indic-voices/) include prompted role-play in India. Check coverage of regional usage separately.

The card lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), which allows commercial reuse subject to credit, license link and change notices. Access requires sharing account information. No request was submitted. After access, count usable turns by language, task and scenario, inspect speaker boundaries and exclude identifying material. Keep sanitized verbatim and normalized text separate. Check address forms in context across different speakers. Preserve source, clip ID and attribution for every selected example. Check privacy and third-party rights before display.

|Additional source|Decision for a potentially paid or ad-supported Lafz|
|---|---|
|[UrduSpeech](https://huggingface.co/datasets/ASLP-lab/UrduSpeech)|Promising Pakistan coverage, 156 hours including interviews and code-switching. Card lists CC BY 4.0. Hold excerpts and audio pending underlying broadcast and online media rights checks. Model-assisted transcriptions need verification.|
|[IndicDialogue](https://data.mendeley.com/datasets/wcb4bxbyxx/2)|Exclude Hindi and Urdu film subtitles under CC BY-NC 3.0. Underlying film rights also need checking.|
|[MagicData Hindi](https://magichub.com/datasets/hind-spontaneous-speech-corpus/), [Vartalaap](https://huggingface.co/datasets/kapturecx/Vartalaap), [Silencio](https://huggingface.co/datasets/SilencioNetwork/indic-languages-speech)|Exclude for commercial reuse under the listed noncommercial or research terms.|
|[SpeechDataAI Urdu](https://huggingface.co/datasets/SpeechDataAI/urdu-conversational-speech)|Commercial training access does not establish permission to display excerpts.|

### Open text pilot

[Hindi](https://en.wikivoyage.org/w/index.php?title=Hindi_phrasebook&oldid=5347102) and [Urdu](https://en.wikivoyage.org/w/index.php?title=Urdu_phrasebook&oldid=5320526) Wikivoyage contributors provide travel prompts. Under [Wikivoyage copyleft](https://en.wikivoyage.org/wiki/Wikivoyage:Copyleft) keep attribution, revision links, change notices and [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for shared adaptations. Keep them separately identifiable. The pilot selected 3–18 token phrases and excluded obvious blanks and alternatives. Extracted text can be truncated or misaligned. Review each bilingual pair before inclusion.

|Language|Candidates|New against local examples|Distinct local Tatoeba texts|Disputed vocatives|
|---|---:|---:|---:|---:|
|Hindi|44|39|12,797|94|
|Urdu|75|74|2,334|13|

None of the 119 prompts matched either spelling of a disputed vocative. Two Hindi forms occurred in Tatoeba. दातो is a title in sentence 3621289. पियो means “drink” in 511175, 485851, 3937148 and 4060985. No confirmed vocatives. Preserve [Tatoeba attribution](https://en.wiki.tatoeba.org/articles/show/using-the-tatoeba-corpus) and individual licenses on both sides of each pair.

## Reproduction

Use the local M31–32 inputs, Lafz.html and BeautifulSoup 4. Run from the repository root. Raw inputs and row-level reports stay local. The scripts pin test data and HTML by SHA-256. If the live pages change, recover the recorded snapshots or review the revision, layout and credits before updating pins.

```sh
python3 morphology33.py
python3 evaluate33.py
curl -fsSL https://raw.githubusercontent.com/UniversalDependencies/UD_Hindi-HDTB/r2.16/hi_hdtb-ud-test.conllu -o reports/m33/hi-test.conllu
python3 testset33.py
curl -fsSL https://en.wikivoyage.org/wiki/Hindi_phrasebook -o reports/m33/hi-phrase.html
curl -fsSL https://en.wikivoyage.org/wiki/Urdu_phrasebook -o reports/m33/ur-phrase.html
python3 conversation33.py
python3 -m unittest test_morphology33 test_morphology26 test_audit31 test_review30 test_quality32 check_paradigms
```

See reports/m33 for summary.json, test.json, conversation.json, per-language TSVs and generated split files.
