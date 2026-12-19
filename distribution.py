"""Local build policy. Eligibility for testing is never release approval."""
from build import sources

WEB = {
    "english_tables": {"source table"},
    "kaikki": {"source text"},
    "hindi": {"source text"},
    "cldr": {"parallel label"},
}
PACKS = {
    "EnglishTables": {"english_tables"},
    "Reader": {"kaikki", "hindi", "english_tables"},
    "Hindi": {"hindi"},
    "Terminology": {"cldr"},
    "ExtendedHindi": {"kaikki"},
    "ExtendedUrdu": {"hindi"},
    "ExamplesUrdu": {"kaikki"},
    "ExamplesHindi": {"hindi"},
    "ReverseHindi": {"freedict_eng_hin"},
    "ForwardHindi": {"freedict_eng_hin"},
    "ConceptsUrdu": {"iwn_links", "pwn"},
    "ConceptsHindi": {"iwn_links", "pwn"},
}
EDITORIAL = {"lexicon/current.tsv", "lexicon/modern.tsv", "lexicon/supplement.tsv"}


def allow(pack, profile):
    if profile not in ("web", "community", "local"):
        raise ValueError(profile)
    if pack in ("Editorial", "Selected") and profile == "local":
        return
    deps = PACKS[pack]
    if profile == "web" and not deps <= WEB.keys():
        raise ValueError(pack)
    for source in deps:
        if sources[source]["commercial"] is not True and not (
            source == "iwn_links" and profile == "community"
        ):
            raise ValueError(source)


def verify(row, profile):
    pack = row["pack"]
    allow(pack, profile)
    source = row["source"]
    if pack == "Editorial":
        if row["kind"] == "form":
            return
        if source in EDITORIAL and row["definition_method"] == "AI-assisted original":
            return
        if (
            source == "hindi"
            and row["definition_method"] == "AI-assisted adaptation"
            and row["snapshot"] == sources[source]["version"]
        ):
            return
        raise ValueError(source)
    if row["kind"] == "form":
        if source.split(":")[0] not in PACKS[pack]:
            raise ValueError(source)
        return
    if (
        source not in PACKS[pack]
        or row["snapshot"] != sources[source]["version"]
        or row["definition_method"] not in WEB[source]
    ):
        raise ValueError((source, row["definition_method"]))
