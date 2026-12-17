import { setupStubs } from "./utilities/database.js";
setupStubs();
import { test, expect } from "vitest";
import fs from "node:fs";
import { createTranslatorContext } from "./fixtures/translator-test.js";

const dir = "@reports/hindi/";
const queries = JSON.parse(fs.readFileSync(dir + "queries.json"));
test("Hindi native lookup and grammar controls", async () => {
  for (const name of ["Hindi", "WithoutLinks"]) {
    const { translator } = await createTranslatorContext("@temp/" + name, name);
    const packs = [name];
    const transformers =
      translator._multiLanguageTransformer._languageTransformers;
    const native = transformers.get("hi");
    expect(native).toBeDefined();
    for (const mode of ["any", "normalized", "native"]) {
      const language = mode === "any" ? "xxx" : "hi";
      if (mode === "normalized") transformers.delete("hi");
      else transformers.set("hi", native);
      const options = {
        matchType: "exact",
        deinflect: true,
        mainDictionary: packs[0],
        sortFrequencyDictionary: null,
        sortFrequencyDictionaryOrder: "descending",
        removeNonJapaneseCharacters: false,
        primaryReading: "",
        textReplacements: [null],
        enabledDictionaryMap: new Map(
          packs.map((name, index) => [
            name,
            {
              index,
              alias: name,
              allowSecondarySearches: false,
              partsOfSpeechFilter: true,
              useDeinflections: true,
            },
          ]),
        ),
        excludeDictionaryDefinitions: null,
        searchResolution: "word",
        language,
        useAllFrequencyDictionaries: false,
      };
      const find = async (surface) => {
        const { dictionaryEntries } = await translator.findTerms(
          "group",
          surface,
          options,
        );
        return dictionaryEntries
          .filter((e) => e.maxOriginalTextLength === surface.length)
          .map((e) => ({
            word: e.headwords[0].term,
            defs: e.definitions.map((d) => [
              d.tags.map((t) => t.name),
              d.entries,
            ]),
          }));
      };

      const words = async (q) => (await find(q)).map((r) => r.word);
      if (name === "WithoutLinks") {
        for (const [q, lemma] of [
          ["किताबों", "किताब"],
          ["लड़कियों", "लड़की"],
          ["लड़कों", "लड़का"],
          ["छात्रों", "छात्र"],
          ["पढ़ती", "पढ़ना"],
          ["अच्छी", "अच्छा"],
          ["करें", "करना"],
          ["गई", "जाना"],
          ["लिखकर", "लिखना"],
        ]) {
          expect((await words(q)).includes(lemma), q).toBe(mode === "native");
        }
        continue;
      }
      expect((await words("लड़का")).includes("लड़का")).toBe(mode !== "any");
      if (mode === "native") {
        for (const [input, lemma] of [
          ["किताबें", "किताब"],
          ["लड़का", "लड़का"],
          ["हिन्दी", "हिंदी"],
          ["ख़याल रखना", "ख़याल रखना"],
          ["शक्‍ति", "शक्ति"],
          ["छात्राओं", "छात्रा"],
          ["छात्रों", "छात्र"],
        ]) {
          expect(await words(input), input).toContain(lemma);
        }
        expect(await words("छात्रों")).not.toContain("छात्रा");
        for (const text of [
          "छात्रोंx",
          "abcती",
          "किताब।",
          "१२३ों",
          "کتاب",
          "✦✦",
        ])
          expect(await words(text), text).toEqual([]);
      }
      const results = [];
      for (const q of queries) results.push({ hits: await find(q) });
      fs.writeFileSync(dir + mode + ".json", JSON.stringify(results));
    }
  }
}, 180000);
