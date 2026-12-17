"""Shared lexical records. No Yomitan bank layout or file I/O in this layer."""
from dataclasses import dataclass, asdict, field
from hashlib import sha256
import json
from collections import defaultdict


@dataclass(frozen=True)
class Sense:
    source: str
    snapshot: str
    source_id: str
    source_language: str
    article: str
    original_pos: str
    source_spelling: str
    spelling_method: str
    gloss: str
    definition_method: str
    license: str
    url: str
    review: str = "speaker review pending"
    qualifiers: tuple = ()

    @property
    def editorial(self):
        return self.definition_method in (
            "AI-assisted original",
            "AI-assisted adaptation",
        )


@dataclass
class Lexeme:
    language: str
    word: str
    pos: str
    heading: str
    score: int = 0
    grammar: str = ""
    senses: list[Sense] = field(default_factory=list)

    def add(self, sense):
        if not sense.source_id or not sense.gloss.strip() or not self.word.strip():
            raise ValueError(sense)
        if sense not in self.senses:
            self.senses.append(sense)


@dataclass(frozen=True, order=True)
class Form:
    surface: str
    lemma: str
    pos: str
    analysis: str
    source: str


def identifier(*parts):
    return sha256(
        json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()[:24]


class Lexicon:
    def __init__(self):
        self.entries = {}
        self.forms = set()

    def entry(self, language, word, pos, heading, origin, score=0, grammar=""):
        key = identifier(language, word, pos, heading, origin)
        return self.entries.setdefault(
            key, Lexeme(language, word, pos, heading, score, grammar)
        )

    def heads(self):
        return {(e.word, e.pos) for e in self.entries.values()}

    def inventory(self, pack):
        targets = defaultdict(list)
        for key, e in self.entries.items():
            targets[e.word, e.pos].append(key)
            assert e.senses
            for s in e.senses:
                yield dict(
                    pack=pack,
                    kind="sense",
                    entry_id=key,
                    word=e.word,
                    pos=e.pos,
                    language=e.language,
                    heading=e.heading,
                    sense_id=identifier(
                        key,
                        s.source,
                        s.source_id,
                        s.source_spelling,
                        s.definition_method,
                    ),
                    **asdict(s)
                )
        for f in sorted(self.forms):
            ids = targets[f.lemma, f.pos]
            if not ids or f.surface == f.lemma:
                raise ValueError(f)
            yield dict(pack=pack, kind="form", target_ids=ids, **asdict(f))
