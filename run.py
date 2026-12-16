import subprocess, tempfile, zipfile
from pathlib import Path
from build import source
import cases, corpus

corpus.prepare()

native = Path("../yomitan")
with tempfile.TemporaryDirectory(dir="reports") as temp:
    for label, path in [
        ("WTY", source("wty", "wty.zip")),
        ("Reader4", "artifacts/Urdu-Reader-4.zip"),
        ("Reader3", "artifacts/Urdu-Reader-3.zip"),
        ("Reader2", "artifacts/Urdu-Reader-2.zip"),
        ("Reader", "artifacts/Urdu-Reader.zip"),
    ]:
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n.endswith(".json") and Path(n).name == n:
                    z.extract(n, Path(temp, label))
    with tempfile.NamedTemporaryFile(
        mode="w", prefix="urdu-", suffix=".test.js", dir=native / "test"
    ) as test:
        test.write(
            Path("lookup.mjs")
            .read_text()
            .replace("@temp", str(Path(temp).resolve()))
            .replace("@reports", str(Path("reports").resolve()))
        )
        test.flush()
        subprocess.run(
            ["node_modules/.bin/vitest", "run", "test/" + Path(test.name).name],
            cwd=native,
            check=True,
        )
