import { setupStubs } from "./utilities/database.js";
setupStubs();
import { test, expect } from "vitest";
import fs from "node:fs";
import { createTranslatorContext } from "./fixtures/translator-test.js";
import { createDictionaryArchiveData } from "../dev/dictionary-archive-util.js";
import { DictionaryImporter } from "../ext/js/dictionary/dictionary-importer.js";
import { DictionaryImporterMediaLoader } from "../ext/js/dictionary/dictionary-importer-media-loader.js";

const dir = "@reports/reader5/";
const read = (n) => JSON.parse(fs.readFileSync(dir + n + ".json"));
const temp = "@temp/";
test("Reader 5 isolated and combined installations", async () => {
  for (const base of ["Baseline", "Reader"]) {
    const { translator } = await createTranslatorContext(temp + base, base);
    if (base === "Reader") {
      const importer = new DictionaryImporter(
        new DictionaryImporterMediaLoader(),
      );
      for (const name of ["Terminology", "Editorial"]) {
        const archive = await createDictionaryArchiveData(temp + name, name);
        const { errors, result } = await importer.importDictionary(
          translator._database,
          archive,
          { prefixWildcardsSupported: true, yomitanVersion: "0.0.0.0" },
        );
        expect(errors).toEqual([]);
        expect(result).not.toBeNull();
      }
    }
    for (const packs of base === "Baseline"
      ? [[base]]
      : [
          ["Reader"],
          ["Editorial"],
          ["Terminology"],
          ["Reader", "Terminology"],
          ["Reader", "Terminology", "Editorial"],
        ]) {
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
        language: "ur",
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
      if (packs.length === 1 && base !== "Baseline") {
        const failures = [];
        for (const [surface, lemma] of read("test-" + packs[0])) {
          const hits = await find(surface);
          if (!hits.some((h) => h.word === lemma))
            failures.push([surface, lemma]);
        }
        fs.writeFileSync(
          dir + "misses-" + packs[0] + ".json",
          JSON.stringify(failures),
        );
      }
      if (packs[0] !== base) continue;
      const results = [];
      for (const surface of read("queries"))
        results.push({ hits: await find(surface) });
      fs.writeFileSync(
        dir + packs.join("-") + "-results.json",
        JSON.stringify(results),
      );
    }
  }
}, 180000);
