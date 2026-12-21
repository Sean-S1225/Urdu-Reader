"""Join the human-readable source review to pinned audit rows without changing Lafz."""
import csv
from collections import Counter
from html import escape
from urllib.parse import quote
from audit31 import OUT
from pathlib import Path


def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def findings():
    seen = set()
    for l in ["hi", "ur"]:
        suspect = rows(OUT / (l + ".tsv"))
        rules = rows(OUT / (l + "-rules.tsv"))
        for r in rows("reviewed31.tsv"):
            if r["lang"] != l:
                continue
            w, c = r["word"], r["category"]
            assert (l, w) not in seen
            seen.add((l, w))
            matches = [
                a for a in suspect if a["word"] == w and a["flags"] != "unpaired"
            ]
            evidence = r["observation"]
            if c == "Gender":
                matches = [
                    a for a in rules if a["word"] == w and a["cell"] == "direct plural"
                ]
                assert len(matches) == 1 and matches[0]["family"][0] == evidence[0], w
                evidence += " · plural in table " + matches[0]["reference"]
            assert matches, w
            url = (
                "https://en.wiktionary.org/wiki/"
                + quote(w.replace(" ", "_"))
                + ("#Hindi" if l == "hi" else "#Urdu")
            )
            grid = any(a["grid"] == "1" for a in matches)
            alias = any(a.get("alias") == "1" for a in matches)
            if c == "Gender":
                impact = "Disputed plural in grid" if grid else "No matching grid"
            elif c == "Reading":
                impact = (
                    "Spelling in grid"
                    if grid
                    else "Spelling in lookup"
                    if alias
                    else "No matching grid or lookup"
                )
            else:
                impact = (
                    "Spelling in grid"
                    if grid
                    else "Check lookup"
                    if alias
                    else "No flagged spelling matched"
                )
            yield [
                l,
                w,
                c,
                evidence,
                impact,
                ", ".join(sorted({a["line"] for a in matches})),
                url,
            ]


def report():
    data = list(findings())
    counts = Counter((r[0], r[2]) for r in data)
    print(counts, Counter(r[4] for r in data))
    with (OUT / "reviewed.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(
            "language word category observation Lafz extract_line source".split()
        )
        w.writerows(data)
    body = []
    for group in ["Gender", "Spelling", "Reading", "Template"]:
        group_rows = [x for x in data if x[2] == group]
        body.append(
            f'<h2 id="{group}">{group} · {len(group_rows)}</h2><table><thead><tr><th>Entry</th><th>Source observation</th><th>Lafz</th><th>Extract line</th></tr></thead><tbody>'
        )
        for l, w, _, obs, impact, line, url in group_rows:
            body.append(
                f'<tr><td><a href="{url}"><bdi lang="{l}">{escape(w)}</bdi> ↗</a></td><td>{escape(obs)}</td><td>{impact}</td><td>{line}</td></tr>'
            )
        body.append("</tbody></table>")
    html = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lafz · Source audit</title>
<style>
body{margin:3rem auto;padding:0 5%;max-width:1020px;background:#faf8f1;color:#183d37;font:16px/1.6 system-ui}
h1,h2{font:normal 2.3rem Georgia}h2{font-size:1.6rem;margin-top:2em}p{max-width:80ch}a{color:#9e3618;text-underline-offset:4px}nav a{margin-right:1.3em}
table{width:100%;border-collapse:collapse;background:white;text-align:left}th,td{border-bottom:1px solid #dcdcd4;padding:12px;overflow-wrap:anywhere}th{background:#e8ede4}
bdi{font-size:1.25rem}bdi:lang(ur){font-family:"Noto Nastaliq Urdu","Urdu Typesetting",serif;line-height:2.4}
@media(max-width:650px){tr,td{display:block}td{padding:4px 12px;border:none}tr{padding:8px;border-bottom:1px solid #ccc}thead{display:none}td:last-child:before{content:"Extract line "}}
</style><header>LAFZ / SOURCE REVIEW</header>"""
    html += f"<h1>{len(data)} Wiktionary pages to review</h1>"
    html += """<p>Follow a headword to its Wiktionary entry. These are source inconsistencies observed in retrieved page versions. Pages may change. AI-assisted review, pending independent linguistic confirmation.</p>
<nav><a href="#Gender">Gender</a><a href="#Spelling">Spelling</a><a href="#Reading">Reading</a><a href="#Template">Template</a></nav>
<p>Gender runs from headword to table. The plural shown comes from the source. A conflict alone cannot tell us which label to correct. For readings and broken templates, a match concerns the native spelling only. Lafz does not display the table romanization. Check lookup means a flagged spelling is present among the entry’s lookup keys.</p>
<p>Line numbers refer to the corresponding local Hindi or Urdu Kaikki extract. Multiple issues on one page are counted once. These checks did not edit any entries.</p>"""
    html += (
        "".join(body)
        + '<p>Selected forms from <a href="https://en.wiktionary.org/">English Wiktionary contributors</a> via Kaikki. <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Linked pages include revision histories.</p></html>'
    )
    (OUT / "review.html").write_text(html)


if __name__ == "__main__":
    report()
