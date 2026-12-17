from integration import run_test
from build import source
import cases, corpus

corpus.prepare()

run_test(
    "lookup.mjs",
    [
        ("WTY", source("wty", "wty.zip")),
        ("Reader4", "artifacts/Urdu-Reader-4.zip"),
        ("Reader3", "artifacts/Urdu-Reader-3.zip"),
        ("Reader2", "artifacts/Urdu-Reader-2.zip"),
        ("Reader", "artifacts/Urdu-Reader.zip"),
    ],
)
