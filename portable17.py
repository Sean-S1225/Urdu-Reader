"""Research-only SQLite lookup prototype. Only index the release-candidate web payload."""
from pathlib import Path
import sqlite3, json, csv, time, statistics, os, hashlib
from check14 import payload
from frequency import norm
from collections import Counter

OUT = Path("reports/m17")


def dump(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False)


def build():
    OUT.mkdir(exist_ok=True, parents=True)
    web = payload("Lafz-web-preview.html")
    assert web["profile"] == "web" and not (
        web["extra"] or web["wiki"] or web["parallel"]
    )
    assert all(
        e["k"] in ("Reader", "Hindi", "ExtendedUrdu", "ExtendedHindi", "Terminology")
        for e in web["entries"]
    )
    dest = OUT / "preview.sqlite"
    pending = dest.with_suffix(".pending")
    if pending.exists():
        raise ValueError("Check interrupted build at " + str(pending))
    db = sqlite3.connect(pending)
    db.executescript(
        """
        PRAGMA foreign_keys=ON;
        PRAGMA user_version=1;
        CREATE TABLE records(id INTEGER PRIMARY KEY, pack TEXT, body TEXT);
        CREATE TABLE lookup(lang TEXT, spelling TEXT, priority INTEGER, record INTEGER REFERENCES records(id), PRIMARY KEY(lang,spelling,priority,record)) WITHOUT ROWID;
        CREATE TABLE metadata(name TEXT PRIMARY KEY, value TEXT);
    """
    )

    def add(pack, body, keys):
        i = db.execute(
            "INSERT INTO records(pack,body) VALUES (?,?)", (pack, dump(body))
        ).lastrowid
        db.executemany(
            "INSERT OR IGNORE INTO lookup VALUES(?,?,?,?)",
            [(l, w, k, i) for l, w, k in keys],
        )

    for e in web["entries"]:
        l = e["l"]
        if "notes" in e:
            e["notes"] = web["notes"][str(e["notes"])]
        add(
            e["k"],
            e,
            [(l, norm(l, e["w"]), 0)] + [(l, norm(l, w), 1) for w, _ in e["f"]],
        )
    for t in web["tables"]:
        add("tables", t, [("en-" + t[3], t[0].lower(), 0), (t[3], norm(t[3], t[4]), 2)])
    db.executemany(
        "INSERT INTO metadata VALUES(?,?)",
        [
            ("cldr", web["notice"]),
            (
                "build",
                hashlib.sha256(
                    Path("artifacts/Lafz-web-preview.html").read_bytes()
                ).hexdigest(),
            ),
            (
                "scope",
                "Private experiment. See Lafz web preview credits. Do not redistribute.",
            ),
        ],
    )
    db.commit()
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
    db.close()
    os.replace(pending, dest)
    db = sqlite3.connect(f"file:{dest}?mode=ro", uri=True)
    query = """SELECT priority,body FROM lookup JOIN records ON records.id=lookup.record
    WHERE lang=? AND spelling=? AND pack IN ('Reader','Hindi','tables') ORDER BY priority LIMIT 25"""

    def search(l, target, w):
        lang = "en-" + target if l == "en" else l
        k = w.lower() if l == "en" else norm(l, w)
        return [(i, json.loads(body)) for i, body in db.execute(query, (lang, k))]

    probes = list(csv.reader(open("docs/lookup-probes.tsv"), delimiter="\t"))[1:]
    assert len(probes) == 190
    counts = Counter()
    elapsed = []
    with (OUT / "probes.tsv").open("w") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(
            ["input", "target", "class", "query", "M13", "web hit", "first match"]
        )
        for l, t, c, w, old, *_ in probes:
            start = time.perf_counter()
            found = search(l, t, w)
            elapsed.append((time.perf_counter() - start) * 1000)
            counts[l, t, bool(found)] += 1
            writer.writerow(
                [
                    l,
                    t,
                    c,
                    w,
                    old,
                    bool(found),
                    ("table" if l == "en" else ["head", "form", "table"][found[0][0]])
                    if found
                    else "",
                ]
            )
    assert any(
        x.get("w") == "کتاب"
        for _, x in search("ur", "ur", "كتاب")
        if isinstance(x, dict)
    )
    assert search("en", "hi", "main")
    assert all(row[3] == "hi" for _, row in search("en", "hi", "main"))
    print(counts)
    print(
        "bytes",
        dest.stat().st_size,
        "median ms",
        round(statistics.median(elapsed), 3),
        "p95",
        round(sorted(elapsed)[180], 3),
    )
    print(
        "records",
        db.execute("select count(*) from records").fetchone(),
        "keys",
        db.execute("select count(*) from lookup").fetchone(),
    )
    db.close()


if __name__ == "__main__":
    build()
