"""Load pinned inflection exceptions for *suggestions*, never for automatic redirects."""
import hashlib
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile


@lru_cache
def exceptions():
    path = Path("raw/wordnet.zip")
    if not path.is_file():
        return {"forms": {}, "license": ""}
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
    ):
        raise ValueError("Review the WordNet revision and license before rebuilding")
    forms = {}
    with ZipFile(path) as archive:
        for pos in ("noun", "verb", "adj", "adv"):
            for row in archive.read(f"wordnet/{pos}.exc").decode().splitlines():
                word, *lemmas = row.replace("_", " ").split()
                if "_" in row:
                    continue
                for lemma in lemmas:
                    if lemma != word and lemma.isalpha() and word.isalpha():
                        forms.setdefault(word, set()).add(lemma)
        return dict(
            forms={k: sorted(v) for k, v in forms.items()},
            license=archive.read("wordnet/LICENSE").decode(),
        )
