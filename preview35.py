"""Assemble a review-only static archive from the web manifest. Never upload."""
import gzip, hashlib, json, re, zipfile
from pathlib import Path

ROOT = Path("artifacts/site16/web")
DEST = Path("artifacts/Lafz-Web-M35.zip")


def assemble(root=ROOT, dest=DEST):
    shell = (root / "index.html").read_bytes()
    manifest = json.loads((root / "manifest.json").read_text())
    expected = {"core", *(f"notes{i}" for i in range(32))}
    fonts = {k for k in manifest if re.fullmatch(r"[a-f0-9]{24}\.woff2", k)}
    if len(fonts) != 3 or set(manifest) != expected | fonts:
        raise ValueError("Unexpected web manifest")
    assets = {"index.html": shell}
    for key, name in manifest.items():
        if key in fonts:
            if name != key:
                raise ValueError("Unexpected font alias")
        elif not re.fullmatch(key + r"-[a-f0-9]{16}\.json\.gz", name):
            raise ValueError("Unexpected resource name")
        data = (root / "data" / name).read_bytes()
        hash = hashlib.sha256(data).hexdigest()
        expected_name = (
            hash[:24] + ".woff2" if key in fonts else key + "-" + hash[:16] + ".json.gz"
        )
        if (
            name != expected_name
            or name.encode() not in shell
            or len(data) > 25 * 1024 ** 2
        ):
            raise ValueError("Asset mismatch " + key)
        if key == "core":
            db = json.loads(gzip.decompress(data))
            if (
                db["profile"] != "web"
                or db["parallel"]
                or db["wiki"]
                or db["extra"]
                or any(e["k"] in ("Editorial", "Selected") for e in db["entries"])
            ):
                raise ValueError("Local content in web data")
        assets["data/" + name] = data
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, content in assets.items():
            z.writestr(name, content)
    print(dest, len(assets), dest.stat().st_size)


if __name__ == "__main__":
    assemble()
