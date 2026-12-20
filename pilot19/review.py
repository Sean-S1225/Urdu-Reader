"""Generate an offline comparison and note-taking sheet in the private report."""
import json
from pathlib import Path
from score import read, align, strict, FIELDS, BLANK
from sample import OUT


def build():
    data = []
    context = {row["id"]: row for row in read("cross")}
    isolated = {(m["region"], m["index"]): n for n, m in read("u-boxes").items()}
    for tag in ["test", "validation"]:
        runs = read(tag + "-predictions")
        for region, rows in runs["A"].items():
            src = "recovered" if region == "v4" else region
            m = read(src)
            systems = {
                name: [
                    b if b is not BLANK else None
                    for a, b in align(rows, hyp[region])
                    if a is not BLANK
                ]
                for name, hyp in runs.items()
                if name != "C-replay" or region == "v4"
            }
            for i, a in enumerate(rows):
                b = runs["B"][region][i]
                n = isolated[region, i]
                diffs = [
                    f
                    for f, u, v in zip(FIELDS, a[1:6], b[1:6])
                    if strict(u) != strict(v)
                ]
                readings = {k: v[i] for k, v in systems.items()}
                data.append(
                    dict(
                        region=region,
                        id=region + "-" + str(i + 1),
                        src=src,
                        v=m["v"],
                        p=m["p"],
                        side=m["side"],
                        y=a[0],
                        xy=m["box"],
                        top=m["y"],
                        hash=m["hashes"][0],
                        diffs=diffs,
                        readings=readings,
                        context=context[n],
                        isolated=[read("shuffle" + r)[n] for r in "EF"],
                    )
                )
    shell = Path(__file__).with_name("review.html").read_text()
    (OUT / "compare.html").write_text(
        shell.replace(
            '"__PLATTS_ROWS__"',
            json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"),
        )
    )


if __name__ == "__main__":
    build()
