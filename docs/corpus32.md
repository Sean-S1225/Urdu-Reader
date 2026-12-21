# M32 · Corpus evidence and correction drafts

Open `reports/m32/review.html` locally. Switch between correction drafts and corpus evidence. Filters cover language, decision and free text. All drafts and context selections are AI-assisted and await independent review. No changes were submitted to Wiktionary.

## What the corpus settles

Of 522 original disputed cells, 113 across 65 headwords have repeated support for one candidate. These include 47 with explicit grammatical tags and 66 with reviewed contexts. Attestation supports a form in use. It cannot establish exclusive correctness across all senses and registers.

|Evidence|Supports source|Supports rule|Total|
|---|---:|---:|---:|
|At least two distinct tagged sentences|45|2|47|
|Two reviewed Wikipedia articles|58|8|66|
|Only one matching tagged sentence|17|1|18|
|Both candidates in plausible contexts|||10|
|Remaining, including unusable comparisons|||381|

The last group includes 107 vocative conflicts. There are also five source blanks and four embedded romanizations misread as differences. Literal searches of Hindi news and Wikipedia did not find the eight disputed compound verb pairs. The broken headword in those source forms is independently evident.

The training and development files of Hindi-HDTB and Urdu-UDTB are checked against pinned hashes. Count a sentence once after exact text deduplication. Require the same normalized lemma, part of speech, number, case and any gender requested by the slot. Direct maps to Nom, oblique to Acc and vocative to Voc. Noun gender is evaluated separately. Ambiguous tags fail exact matching. The data does not label dictionary senses. A tag can itself be erroneous. For example, train-s525 uses ضلع inside a title, so that direct plural remains open.

For the pinned November 2023 Wikipedia extracts, count each cue once per article and candidate. Preceding numerals or quantifiers and following plural auxiliaries suggest plural contexts. Following postpositions suggest oblique contexts. A preceding address particle suggests a vocative. These cues are noisy. Honorific singulars, names, sentence boundaries and homographs can fool them. The first four snippets per cue stay local. Only the [reviewed article IDs](../contexts32.tsv) contribute Wikipedia decisions. The 10 dual attestations can include infrequent spellings or mistakes. Article IDs are distinct but articles may share text. Current pages can differ from the snapshot.

For example, the proposed form पापों for पापा had 210 postposition hits, including contexts about sins. These do not establish a plural of daddy. For دیوار the distinct form دیواریں occurs in 343 articles, with 34 plural cues. The reviewed contexts support that plural. For ضلع both ضلع and ضلعے occur before postpositions.

## Safeguards

The [filter](../quarantine32.py) keeps the previous withdrawals and withholds tables with contradictory gender evidence. It also removes direct plural labels from those entries and screens malformed spelling families. The mismatched دھمکی کرنا series attached to دھمکی دینا is an additional extract-only hold. No substitute forms were published. The website retains 14,599 grids after 38 Hindi and 14 Urdu tables were withheld. Against the preceding builds, 10 Hindi and 592 Urdu lookup associations were removed per profile. Original senses, examples and other fields were compared before and after. The optional Wikipedia concordance retains its original selection vocabulary independently of display decisions.

Urdu Reader 8 and Hindi Reader 3 are separate local upgrades from versions 7 and 2. Disable previous editions when testing. They drop 388 and 48 form targets respectively. Archive and website counts differ because of aggregation and the earlier website-only filter. Headword rows are identical. The files remain local.

## Correction queue

The 75 previously inspected pages and 15 additional Urdu template conflicts yield 90 drafts. The latter require page verification. Among 57 gender reports, 13 favor the head gender and two favor the table class. Four have mixed labels and 38 lack repeated evidence. This uses the same lemma and noun tag and requires two distinct sentences with no opposing gender. The results overlap the 522 comparisons. Before submitting, check the current page, correct etymology and sense, preview the template, and verify each spelling and reading. The scripts contain no submission mechanism.

## Reproduce locally

After the prerequisite M31 build, with both training and development sets and the original Reader archives available, run the following from the repository root.

```sh
python3 quarantine32.py
python3 website.py
python3 build16.py
python3 audit31.py
python3 contexts32.py
python3 compounds32.py
python3 evidence32.py
python3 proposals32.py
python3 report32.py
python3 check14.py
python3 check15.py
python3 -m unittest test_quality32 test_audit31 test_morphology26 test_review30 check_paradigms
node test32.cjs
node test22.cjs
```

Keep the local concordances, UD evidence, reports and archives out of Git. Revisit the policy and reviewed IDs on a source refresh. The figures in M31 describe the earlier build. Source credits and license boundaries remain as documented in the repository manifest.
