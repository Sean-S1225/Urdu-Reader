"""Inventory only the existing web preview and verify its current resource allowlist."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from build import sources
from distribution import allow

ROOT = Path("artifacts/site16/web")
REPORT = Path("reports/m29")


def inventory():
    manifest = json.loads((ROOT / "manifest.json").read_text())
    html = (ROOT / "index.html").read_bytes()
    packs = {"core"} | {"notes" + str(i) for i in range(32)}
    assert packs <= manifest.keys()
    assert len(manifest) == len(packs) + 3
    assert b"lafzReport(" not in html and b"WordNet Release 3.0" in html
    files = {"index.html": {"bytes": len(html), "sha256": sha256(html).hexdigest()}}
    for key, name in manifest.items():
        if key in packs:
            assert re.fullmatch(key + r"-[0-9a-f]{16}\.json\.gz", name)
        else:
            assert key == name and re.fullmatch(r"[a-f0-9]{24}\.woff2", name)
        assert name.encode() in html
        data = (ROOT / "data" / name).read_bytes()
        digest = sha256(data).hexdigest()
        if key in packs:
            assert digest[:16] == name.split("-")[1][:16]
            payload = json.loads(gzip.decompress(data))
            if key == "core":
                assert payload["profile"] == "web"
                assert not any(payload[k] for k in ("wiki", "parallel", "extra"))
                for pack in {e["k"] for e in payload["entries"]}:
                    allow(pack, "web")
        else:
            assert digest[:24] == name[:24] and data.startswith(b"wOF2")
        files["data/" + name] = {"bytes": len(data), "sha256": digest}
    return files


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    files = inventory()
    REPORT.mkdir(exist_ok=True, parents=True)
    (REPORT / "web-files.json").write_text(json.dumps(files, indent=2) + "\n")
    with (REPORT / "rights.tsv").open("w") as f:
        print(
            "key",
            "snapshot",
            "license",
            "license_url",
            "commercial_flag",
            sep="\t",
            file=f,
        )
        for k, v in sorted(sources.items()):
            print(
                k,
                *(
                    v.get(field, "unknown")
                    for field in ("version", "license", "license_url", "commercial")
                ),
                sep="\t",
                file=f
            )
    print(
        len(files),
        "allowlisted files",
        sum(x["bytes"] for x in files.values()),
        "bytes",
    )
    print(
        "Shell + core",
        sum(
            x["bytes"]
            for k, x in files.items()
            if k.startswith(("index", "data/core-"))
        ),
    )
    print(
        "Unlisted files in data directory",
        sum("data/" + p.name not in files for p in (ROOT / "data").iterdir()),
    )
