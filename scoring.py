import re


def plain(v):
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return " ".join(map(plain, v))
    if v.get("tag") == "details":
        return ""
    return plain(v.get("content", ""))


def gloss(d):
    tags, entries = d
    if isinstance(entries[0], str):
        return plain(entries[1:-1])
    return plain(
        [
            node
            for entry in entries
            for node in entry.get("content", [])
            if isinstance(node, dict) and node.get("tag") == "ol"
        ]
    )


def accepts(c, d):
    tags = d[0]
    pos = c["pos"]
    if not set(tags) & {pos, {"noun": "n", "verb": "v"}.get(pos, pos)}:
        return False
    keywords = {
        "after": "after|subsequent",
        "steps": "step|measure",
        "elements": "element",
        "incidents": "incident",
        "relations": "relation",
        "arrangements": "arrangements?",
        "so_that": "so that",
        "parents": "parents",
        "election": "election",
        "elder": "elder|older",
    }
    return bool(
        re.search(
            r"\b(?:" + keywords.get(c["meaning"], re.escape(c["meaning"])) + r")\b",
            gloss(d),
            re.I,
        )
    )
