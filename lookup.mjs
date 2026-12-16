import { setupStubs } from "./utilities/database.js";
setupStubs();
import { test, expect } from "vitest";
import fs from "node:fs";
import { createTranslatorContext } from "./fixtures/translator-test.js";
import { createAnkiNoteData } from "../ext/js/data/anki-note-data-creator.js";
import { getAllLanguageTextProcessors } from "../ext/js/language/languages.js";
const dir = "@reports/";
const cases = JSON.parse(fs.readFileSync(dir + "cases.json"));
const modes = ["xxx"];
if (getAllLanguageTextProcessors().some((x) => x.iso === "ur"))
  modes.push("ur");
test("Import dictionary archives and query full spans", async () => {
  for (const dictionary of ["WTY", "Reader", "Reader2", "Reader3","Reader4"]) {
    const { translator } = await createTranslatorContext(
      "@temp/" + dictionary,
      dictionary,
    );
    let count = 0;
    const db = translator._database;
    if (db) {
      const original = db.findTermsBulk.bind(db);
      db.findTermsBulk = (terms, ...rest) => {
        count += terms.length;
        return original(terms, ...rest);
      };
    }
    const modules = translator._multiLanguageTransformer._languageTransformers;
    const native = modules.get("ur");
    expect(native).toBeDefined();
    const modesToRun =
      ["Reader2","Reader3","Reader4"].includes(dictionary)
        ? [...modes, "norm", "dev-norm", "dev-ur","dev-modern"]
        : modes;
    if (dictionary === "Reader4") modesToRun.push("additions");
    for (const mode of modesToRun) {
      const diagnostic = mode.startsWith("dev-");
      const language = mode === "xxx" ? "xxx" : "ur";
      if (mode.endsWith("norm")) modules.delete("ur");
      else modules.set("ur", native);
      const targets = mode === "additions"
        ? JSON.parse(fs.readFileSync(dir + "reader4-inventory.json")).map(
          ([surface,pos,value]) => ({surface,lemma:pos==="non-lemma"?value[0]:surface})
        ) : diagnostic
        ? JSON.parse(fs.readFileSync(dir + (mode==="dev-modern"?"modern-dev.json":"dev.json")))
        : cases;
      const results = [];
      for (const c of targets) {
        const options = {
          matchType: "exact",
          deinflect: true,
          mainDictionary: dictionary,
          sortFrequencyDictionary: null,
          sortFrequencyDictionaryOrder: "descending",
          removeNonJapaneseCharacters: false,
          primaryReading: "",
          textReplacements: [null],
          enabledDictionaryMap: new Map([
            [
              dictionary,
              {
                index: 0,
                alias: dictionary,
                allowSecondarySearches: false,
                partsOfSpeechFilter: true,
                useDeinflections: true,
              },
            ],
          ]),
          excludeDictionaryDefinitions: null,
          searchResolution: "word",
          language,
          useAllFrequencyDictionaries: false,
        };
        count = 0;
        const t = performance.now();
        const { dictionaryEntries, originalTextLength } =
          await translator.findTerms("group", c.surface, options);
        const ms = performance.now() - t;
        const hits = dictionaryEntries.filter(
          (e) => e.maxOriginalTextLength === c.surface.length,
        );
        const match = hits.find((e) => e.headwords[0].term === c.lemma);
        if (
          dictionary.startsWith("Reader") &&
          (c.surface === "کتابوں" ||
            (language === "ur" && c.surface === "کِتَابوں"))
        ) {
          expect(match).toBeDefined();
          const { definition } = createAnkiNoteData("cloze-body", {
            dictionaryEntry: match,
            resultOutputMode: "group",
            context: { sentence: { text: c.sentence, offset: c.start } },
            dictionaryStylesMap: new Map(),
          });
          expect(definition.expression).toBe("کتاب");
          expect(definition.rawSource).toBe(c.surface);
          expect(definition.cloze.body).toEqual(c.surface);
          expect(definition.cloze.sentence).toEqual(c.sentence);
          expect(JSON.stringify(definition.definitions)).toContain("book");
        }
        results.push({
          ms,
          count,
          originalTextLength,
          hits: hits.map((e) => ({
            word: e.headwords[0].term,
            defs: e.definitions.map((d) => [
              d.tags.map((t) => t.name),
              d.entries,
            ]),
            chains: e.inflectionRuleChainCandidates.map((t) =>
              t.inflectionRules.map((r) => r.name),
            ),
            pre: e.textProcessorRuleChainCandidates,
          })),
        });
      }
      fs.writeFileSync(
        dir + (diagnostic && dictionary==="Reader2" ? mode : dictionary + "-" + mode) + ".json",
        JSON.stringify(results),
      );
    }
  }
}, 180000);
