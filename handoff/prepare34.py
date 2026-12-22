"""Run once from the primary checkout after creating the local Claude worktree."""
import csv, random, shutil, subprocess
from pathlib import Path
from queue34 import ROOT, BRANCH, require, process


def prepare():
    target = ROOT.parent / "urdu-yomitan-claude"
    require(
        subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=target, text=True
        ).strip()
        == BRANCH,
        "Wrong worktree",
    )
    live = target / "coordination"
    staging = target / "reports" / "m34-staging"
    require(
        not live.exists(), "Live queue already exists. Use add for new assignments."
    )
    staging.mkdir(parents=True)
    shutil.copytree(ROOT / "handoff/assignments", staging / "assignments")
    inputs = staging / "inputs"
    inputs.mkdir()
    (staging / "reports").mkdir()
    for image in ("ctx-UNR-0.png", "ctx-UNR-1.png"):
        shutil.copyfile(ROOT / "reports/p19" / image, inputs / image)
    rng = random.Random(34)
    cases = []
    for lang in ("hi", "ur"):
        with (ROOT / f"reports/m33/{lang}.tsv").open() as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["outcome"] not in ("conflict", "regression"):
                    continue
                pair = [r["new"], r["reference"]]
                rng.shuffle(pair)
                cases.append(
                    [
                        lang,
                        r["line"],
                        r["lemma"],
                        r["pos"],
                        r["gender"],
                        r["cell"],
                        *pair,
                    ]
                )
    require(len(cases) == 271, "M33 snapshot changed. Review assignments first.")
    rng.shuffle(cases)
    with (inputs / "cases.tsv").open("w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow("id lang source_line lemma pos gender cell A B".split())
        for i, row in enumerate(cases, 1):
            w.writerow([i, *row])
    (staging / "tasks.json").write_text("{}")
    for name in ("01-forms", "02-platts", "03-speech"):
        process(staging, "add", [name])
    process(staging, "add", ["04-forms", "01-forms"])
    staging.rename(live)
    print(process(live, "status", []))


if __name__ == "__main__":
    prepare()
