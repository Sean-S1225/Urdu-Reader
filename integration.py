import subprocess, tempfile, zipfile
from pathlib import Path


def run_test(template, archives):
    native = Path("../yomitan")
    with tempfile.TemporaryDirectory(dir="reports") as temp:
        for label, path in archives:
            with zipfile.ZipFile(path) as z:
                for n in z.namelist():
                    if n.endswith(".json") and Path(n).name == n:
                        z.extract(n, Path(temp, label))
        with tempfile.NamedTemporaryFile(
            mode="w", prefix="urdu-", suffix=".test.js", dir=native / "test"
        ) as test:
            test.write(
                Path(template)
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
