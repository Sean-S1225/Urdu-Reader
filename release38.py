"""Build a local static Pages candidate. No uploads or account operations."""
from pathlib import Path
import gzip, json, hashlib, tempfile, zipfile
from collections import Counter
from preview35 import assemble

DEST = Path("artifacts/Lafz-Web-M38.zip")
HEADERS = """/*
  Referrer-Policy: no-referrer
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Permissions-Policy: microphone=(), camera=(), geolocation=()
  X-Robots-Tag: noindex
/data/*
  Cache-Control: public, max-age=31536000, immutable
"""
ROUTES = ("/word", "/word/*", "/sentences", "/sentences/*", "/saved")
WIKI = "https://en.wiktionary.org/wiki/"
CLDR = "https://github.com/unicode-org/cldr/blob/release-47/LICENSE"


def require(value, reason):
    if not value:
        raise ValueError(reason)


def audit(db, notes):
    require(
        set(db)
        == set(
            "frequency tableForms tables entries profile extra parallel wiki notice".split()
        ),
        "Unexpected database fields",
    )
    require(
        db["profile"] == "web"
        and not any(db[k] for k in ("parallel", "wiki", "extra", "tableForms")),
        "Private material",
    )
    require("UNICODE" in db["notice"].upper(), "Unicode notice")
    entries = db["entries"]
    counts = Counter(e["k"] for e in entries)
    require(
        set(counts)
        == {"Reader", "Hindi", "Terminology", "ExtendedUrdu", "ExtendedHindi"},
        "Pack inventory",
    )
    links = examples = 0
    for e in entries:
        require(e["s"] and e["l"] in ("ur", "hi"), "Incomplete entry")
        for s in e["s"]:
            if e["k"] == "Terminology":
                require(
                    s["m"] == "parallel label" and s["u"] == CLDR, "Terminology source"
                )
            else:
                require(
                    s["m"] == "source text" and s["u"].startswith(WIKI),
                    "Definition source",
                )
            links += 1
            examples += len(s["x"])
    require(
        db["tables"]
        and all(
            len(t) == 8 and t[0] and t[3] in ("hi", "ur") and t[4] for t in db["tables"]
        ),
        "English table",
    )
    ids = [str(e["notes"]) for e in entries if "notes" in e]
    require(
        len(set(ids)) == len(ids) and set(ids) == set(notes), "Unmatched reading notes"
    )
    require(all(n["url"].startswith(WIKI) for n in notes.values()), "Reading source")
    return dict(
        packs=dict(counts),
        headwords=len({e["w"] for e in entries}),
        senses=links,
        linked_examples=examples,
        english_rows=len(db["tables"]),
        notes=len(notes),
    )


def build(dest=DEST, report_dir=Path("reports/m38")):
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        archive = Path(folder) / "release.zip"
        assemble(dest=archive)
        with zipfile.ZipFile(archive, "a", compression=zipfile.ZIP_DEFLATED) as z:
            shell = z.read("index.html").decode()
            for marker in (
                "CC BY-SA 4.0",
                "WordNet 3.0",
                "SIL OPEN FONT LICENSE",
                "Unicode CLDR",
                "Kaikki",
            ):
                require(marker.lower() in shell.lower(), marker)
            require(
                not any(
                    token in shell
                    for token in (
                        "__ORIGIN__",
                        "reportBtn",
                        "file://",
                        "/Users/",
                        "localhost:",
                        "127.0.0.1:",
                    )
                ),
                "Development shell",
            )
            notes = {}
            for name in z.namelist():
                if name.startswith("data/core-"):
                    db = json.loads(gzip.decompress(z.read(name)))
                    size = z.getinfo(name).file_size
                if name.startswith("data/notes"):
                    shard = int(name.split("-")[0][10:])
                    chunk = json.loads(gzip.decompress(z.read(name)))
                    require(
                        all(int(k) % 32 == shard for k in chunk), "Wrong note shard"
                    )
                    notes.update(chunk)
            report = audit(db, notes)
            z.writestr("_headers", HEADERS)
            z.writestr(
                "_redirects", "".join(f"{route} /index.html 200\n" for route in ROUTES)
            )
            z.writestr(
                "404.html",
                '<!doctype html><html lang="en"><meta charset="utf-8"><title>Page not found · Lafz</title><h1>Page not found</h1><a href="/">Search Lafz</a></html>',
            )
        archive.replace(dest)
    report.update(
        core_bytes=size,
        archive_bytes=dest.stat().st_size,
        sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
    )
    path = report_dir / "release.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2))
    print(report)


if __name__ == "__main__":
    build()
