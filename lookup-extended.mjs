import { setupStubs } from "./utilities/database.js";
setupStubs();
import { test, expect } from "vitest";
import fs from "node:fs";
import { createTranslatorContext } from "./fixtures/translator-test.js";
import { createDictionaryArchiveData } from "../dev/dictionary-archive-util.js";
import { DictionaryImporter } from "../ext/js/dictionary/dictionary-importer.js";
import { DictionaryImporterMediaLoader } from "../ext/js/dictionary/dictionary-importer-media-loader.js";

const temp = "@temp/";
const tableCheck = !fs.existsSync(temp + "ur1");
const dir = tableCheck ? "@reports/english/" : "@reports/extended/";
const queries = JSON.parse(fs.readFileSync(dir + "queries.json"));
const verify = fs.existsSync(temp + "ur");
test("Full-span protection and cross-script coverage", async () => {
  const protectedKeys = {};
  for (const [language, keys] of Object.entries(queries)) {
    const base = language + "0";
    const packs = tableCheck
      ? [base]
      : language === "ur"
        ? ["ur0", "ur1", "ur2"]
        : ["hi0"];
    if (verify) packs.push(language);
    const { translator } = await createTranslatorContext(temp + base, base);
    {
      const importer = new DictionaryImporter(
        new DictionaryImporterMediaLoader(),
      );
      for (const name of packs.slice(1)) {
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

    protectedKeys[language] = [];
    for (const key of keys) {
      const found = await find(key);
      if (verify) {
        expect(
          found.map((x) => x.word),
          key,
        ).toEqual([key]);
      } else if (found.length) protectedKeys[language].push(key);
    }
  }
  if (!verify)
    fs.writeFileSync(dir + "protected.json", JSON.stringify(protectedKeys));
}, 240000);
