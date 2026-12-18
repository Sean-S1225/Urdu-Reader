const Ajv = require("../yomitan/node_modules/ajv");
const { execFileSync } = require("node:child_process");
const zip = process.argv[2] ?? "artifacts/Urdu-Reader-3.zip";
const unzip = (...args) =>
  execFileSync("unzip", args, { encoding: "utf8", maxBuffer: 64000000 });
const ajv = new Ajv({ strict: false });
const schemas = {};
for (const name of unzip("-Z1", zip).trim().split("\n")) {
  const type =
    name === "index.json"
      ? "index"
      : name.startsWith("term_meta_")
        ? "term-meta-bank-v3"
        : name.startsWith("term_")
          ? "term-bank-v3"
          : "tag-bank-v3";
  const check = (schemas[type] ??= ajv.compile(
    require("../yomitan/ext/data/schemas/dictionary-" + type + "-schema.json"),
  ));
  if (!check(JSON.parse(unzip("-p", zip, name))))
    throw Error(name + JSON.stringify(check.errors.slice(-3)));
}
console.log("All banks and index passed Yomitan schemas");
