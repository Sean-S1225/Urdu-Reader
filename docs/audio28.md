# Pronunciation pilot and English coverage

The [offline inventory](../audio28.py) consumes only the public candidate preview. No speech requests, credentials, purchases or voice selections were made. Keep the manifests and CMU data in ignored research storage. No website audio was enabled.

## Results

|Voice|Word spellings|Multiple reading candidates|Candidate word clips|Sentence clips|All input characters|
|---|---:|---:|---:|---:|---:|
|Urdu PK|21,290|1,334|22,755|708|158,760|
|Hindi IN|34,023|498|34,522|5,116|419,449|
|English US|19,425|1,370|20,922|5,582|395,293|
|English GB|19,425|unmeasured|19,425|5,582|383,955|

The 114,612 candidates total 1,357,457 characters, up 22,815 from spelling-only estimates. This includes optional Extended entries, English translation table titles and targets, and deduplicated examples per voice. It excludes private sources, individual lookup forms, definitions and paid content. The candidate count is a planning scenario. Alternate romanizations can describe a single reading, while one romanization can conceal multiple pronunciations. UK homographs remain unresolved. Source pointers describe spelling provenance only. They must never be used to assign a particular reading to a sense without checking it.

For Urdu پل the script retains both pal and pul with distinct IPA evidence. For फ़ेहरिस्त one fehrist key carries multiple IPA alternatives. Review such cases before synthesis. Each ID hashes the version, type, locale, NFC text with normalized spaces, reading source type and reading. Separate the eventual rendered audio cache key by provider, model version, approved voice ID, exact input, pronunciation overrides, codec and settings too. Never upload individual user searches. Cache approved files on a static origin and offer separate offline packs after clearance. At 64 kbps and an assumed 1.5 s per word and 4 s per sentence this would require roughly 1.71 GB before container overhead.

## English learning resources

[CMUdict](https://github.com/cmusphinx/cmudict) matched 11,168 of the 19,425 English titles directly using lowercase keys. Another 3,000 have all whitespace-separated components covered. Phrase stress and context still need checking. Of the direct matches, 1,370 have multiple ARPAbet options including read. The US inventory cannot resolve tense or assign British pronunciation. Retain the [CMU notice and conditions](https://github.com/cmusphinx/cmudict/blob/master/LICENSE) for future redistributed derivatives. For the next English extract, preserve source sounds, accent labels and etymology alongside senses before filtering translation rows. Prioritize UK evidence and part-of-speech ambiguity. The current extract discards sounds.

## Voice evaluation

The 1,000-item pilot samples 200 word candidates and 50 sentences per locale. It prioritizes known homographs, alternative readings, missing evidence and phrases, pairing US and UK sentence texts. This is a diagnostic sample. It cannot estimate population error. Pilot input totals 13,423 bare characters. First have speakers verify intended readings and flag fragments, invented spellings, and context-dependent entries. Then, with separate authorization, compare a small set of voices on identical prompts, randomizing playback. Rate segmental accuracy, stress, accent, speed, truncation and naturalness. Include full sentences for ambiguous forms. Hold anything with unresolved pronunciation and mark approved synthetic audio clearly. Preserve original recordings as separately attributed links.

[ElevenLabs lists Urdu and Hindi](https://elevenlabs.io/docs/help-center/other/what-languages-do-you-support/) and documents [pronunciation dictionaries](https://elevenlabs.io/docs/eleven-api/guides/how-to/text-to-speech/pronunciation-dictionaries). Test aliases, vowel marks and supported phoneme overrides by language and model. At the displayed [API prices](https://elevenlabs.io/pricing/api) of $0.08 or $0.04 per thousand characters, the full pass models $108.60 or $54.30 respectively before context, retries, voice surcharges or plan minimums. Compare billed pilot usage before any scale decision. [Non-EEA terms](https://elevenlabs.io/terms-of-use) distinguish free and paid commercial permissions. Check applicable terms, input attribution and adaptation obligations, voice conditions and permission for offline redistribution separately before use.

## Reproduction

Run from the repository with a built public preview. The script checks the dictionary SHA-256 and requires a local license. If upstream changes, review the revision before updating the pin.

```sh
mkdir -p reports/m28
curl -fsSL https://raw.githubusercontent.com/cmusphinx/cmudict/master/LICENSE -o reports/m28/cmudict-LICENSE
curl -fsSL https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict -o reports/m28/cmudict.dict
python3 audio28.py
python3 check_audio28.py
```

Outputs are reports/m28/manifest.jsonl and reports/m28/pilot.jsonl. All records await review.
