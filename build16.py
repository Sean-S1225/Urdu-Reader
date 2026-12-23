"""Split each self-contained export into a shell and immutable HTTP resources."""
import gzip, json, hashlib, base64, re
from pathlib import Path
from check14 import payload


def build(profile):
    filename = "Lafz.html" if profile == "local" else "Lafz-web-preview.html"
    db = payload(filename)
    assert db["profile"] == profile
    root = Path("artifacts/site16") / profile
    (root / "data").mkdir(parents=True, exist_ok=True)
    packs = {}

    def write(name, obj):
        data = gzip.compress(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode(),
            compresslevel=9 if profile == "web" else 5,
            mtime=0,
        )
        file = name + "-" + hashlib.sha256(data).hexdigest()[:16] + ".json.gz"
        packs[name] = file
        (root / "data" / file).write_bytes(data)
        print(profile, file, len(data))

    for k in ("parallel", "wiki"):
        if db[k]:
            write(k, db[k])
            db[k] = []
    scans = {}
    for row in db["extra"].get("platts", []):
        png = base64.b64decode(row[6], validate=True)
        name = hashlib.sha256(png).hexdigest()[:24] + ".png"
        (root / "data" / name).write_bytes(png)
        scans[name] = name
        row[6] = name
    notes = db.pop("notes", {})
    for i in range(32):
        shard = {k: v for k, v in notes.items() if int(k) % 32 == i}
        if shard:
            write("notes" + str(i), shard)
    write("core", db)
    html = (Path("artifacts") / filename).read_text()
    start = html.index('<script type="application/octet-stream"')
    end = html.index("</script>", start) + 9
    html = (
        (html[:start] + html[end:])
        .replace("/*MANIFEST*/ null", json.dumps(packs))
        .replace("img-src data:", "img-src data: 'self'")
        .replace("default-src 'none';", "default-src 'none'; connect-src 'self';")
    )
    # Reuse font subset URLs across pages and fetch only the chosen script.
    def font(match):
        raw = base64.b64decode(match[1], validate=True)
        assert raw.startswith(b"wOF2")
        name = hashlib.sha256(raw).hexdigest()[:24] + ".woff2"
        (root / "data" / name).write_bytes(raw)
        scans[name] = name
        return "/data/" + name

    html, count = re.subn(r"data:font/woff2;base64,([A-Za-z0-9+/=]+)", font, html)
    assert count == 3
    html = html.replace("font-src data:", "font-src data: 'self'")
    assert packs["core"] in html
    (root / "index.html").write_text(html)
    (root / "manifest.json").write_text(json.dumps({**packs, **scans}))


if __name__ == "__main__":
    for profile in ["web", "local"]:
        build(profile)
