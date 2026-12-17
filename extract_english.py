"""Stream a pinned English JSONL dump. Cache only Hindi and Urdu translation records."""
import hashlib, json, subprocess, sys
from pathlib import Path
from build import sources

config = sources["english_tables"]
URL = config["url"]


def extract(stream, out):
    digest = hashlib.sha256()
    size = entries = kept = 0
    for line in stream:
        digest.update(line)
        size += len(line)
        entries += 1
        if entries % 100000 == 0:
            print(entries, size, kept, flush=True)
        if b'"translations"' not in line or not (b'"ur"' in line or b'"hi"' in line):
            continue
        r = json.loads(line)
        if r.get("lang_code") != "en":
            continue
        tr = []
        for parent in [r, *r.get("senses", [])]:
            for t in parent.get("translations", []):
                if (t.get("code") or t.get("lang_code")) not in ("ur", "hi"):
                    continue
                # Preserve the source table caption separately from any
                # machine association to a particular English definition.
                tr.append(
                    {
                        **t,
                        "location": "entry" if parent is r else "sense",
                        "parent_id": parent.get("id"),
                    }
                )
        if not tr:
            continue
        record = {k: r.get(k) for k in ("word", "pos", "etymology_number")}
        record["translations"] = tr
        out.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        kept += len(tr)
    return size, entries, kept, digest.hexdigest()


if __name__ == "__main__":
    target = Path("raw/en-bilingual.jsonl")
    target.parent.mkdir(exist_ok=True)
    temp = target.with_suffix(".part")
    with temp.open("w") as out:
        if len(sys.argv) > 1:
            with open(sys.argv[1], "rb") as f:
                result = extract(f, out)
        else:
            with subprocess.Popen(
                [
                    "curl",
                    "--fail",
                    "-LsS",
                    "--compressed",
                    "--speed-time",
                    "90",
                    "--speed-limit",
                    "1000",
                    URL,
                ],
                stdout=subprocess.PIPE,
            ) as proc:
                result = extract(proc.stdout, out)
                if proc.wait():
                    raise RuntimeError("incomplete stream")
    print(result, hashlib.sha256(temp.read_bytes()).hexdigest())
    if (
        result[-1] != config["upstream_sha256"]
        or hashlib.sha256(temp.read_bytes()).hexdigest() != config["version"]
    ):
        raise ValueError("review changed snapshot")
    temp.replace(target)
