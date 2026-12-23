"""Optional genanki 0.13.1 export of reviewed M39 sample selections."""
from pathlib import Path
import html, json, sqlite3, tempfile, zipfile
import genanki

PILOT = [
    "خیال",
    "اکثر",
    "میاں",
    "افسوس",
    "پتا",
    "اکیلا",
    "مٹھاس",
    "خیریت",
    "بکواس",
    "مقبوض",
]
FRONT = """<main><small>URDU · READING</small>
<div lang="ur" dir="rtl">{{Sentence}}</div>
<span>What does <bdi lang="ur">{{Word}}</bdi> mean here?</span></main>"""
BACK = """<main><div lang="ur" dir="rtl">{{Sentence}}</div>
<p>{{Translation}}</p><hr id="answer">
<bdi lang="ur">{{Word}}</bdi> <i>{{Reading}}</i>
<p>{{Meaning}}</p>
<details><summary>Source</summary>{{Credit}}</details></main>"""
CSS = """
.card{font:18px/1.5 system-ui;text-align:center;color:#123d39;background:#faf8f2}
main{max-width:34em;margin:6vh auto;padding:16px}
[lang=ur]{font-family:'Noto Nastaliq Urdu','Urdu Typesetting','Geeza Pro',serif;font-size:1.4em;line-height:2.25}
div[lang=ur]{font-size:1.85em;margin:22px 0}
small,summary,a{color:#a13c23}small{letter-spacing:.14em;font-size:12px}
hr{border:0;border-top:1px solid #b7bbb4;margin:24px auto}
details{font-size:13px;margin-top:28px}
.nightMode.card,.night_mode .card{background:#112a28;color:#f9f5ed}
.nightMode :is(small,summary,a),.night_mode :is(small,summary,a){color:#f6ce86}
"""


def build():
    options = json.loads(Path("reports/m39/candidates.json").read_text())
    cards = {c["word"]: c for c in options["cards"]}
    known = set(options["start"])
    deck = genanki.Deck(1765139248, "Lafz · Urdu reading pilot")
    model = genanki.Model(
        1765139249,
        "Lafz Urdu · Context 1",
        fields=[
            {"name": x}
            for x in "Sentence Word Reading Meaning Translation Credit".split()
        ],
        templates=[dict(name="Reading", qfmt=FRONT, afmt=BACK)],
        css=CSS,
    )
    for n, w in enumerate(PILOT, 1):
        c = cards[w]
        assert set(c["tokens"]) - known == {c["target"]}
        known.add(c["target"])
        assert c["source"].startswith("https://en.wiktionary.org/wiki/")
        fields = [
            html.escape(c[k]) for k in ["src", "word", "reading", "meaning", "en"]
        ]
        fields.append(
            '<a href="'
            + html.escape(c["source"])
            + '">English Wiktionary contributors</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a><br>Selected and reformatted with AI assistance. Experimental reading sample.'
        )
        deck.add_note(
            genanki.Note(
                model=model,
                fields=fields,
                guid=genanki.guid_for("lafz-ur-pilot-1", w),
                due=n,
                tags=["lafz::pilot"],
            )
        )
    dest = Path("artifacts/Lafz-Urdu-Pilot.apkg")
    genanki.Package(deck).write_to_file(str(dest))
    with zipfile.ZipFile(dest) as z, tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "verify.db"
        path.write_bytes(z.read("collection.anki2"))
        with sqlite3.connect(path) as con:
            assert con.execute("pragma integrity_check").fetchone() == ("ok",)
            assert con.execute("select count(distinct guid) from notes").fetchone() == (
                10,
            )
            assert [
                r[0].split("\x1f")[1]
                for r in con.execute(
                    "select flds from notes join cards on cards.nid=notes.id order by due"
                )
            ] == PILOT
    print(dest, dest.stat().st_size)


if __name__ == "__main__":
    build()
