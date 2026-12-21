"""Offline evidence browser. Only source links, never edit links."""
from html import escape as esc
from evidence32 import OUT, rows
from proposals32 import url


def link(l, w):
    return f'<a href="{url(l,w)}" target="_blank" rel="noopener"><bdi lang="{l}">{esc(w)}</bdi> ↗</a>'


def item(kind, l, w, status, body):
    return f'<article data-kind="{kind}" data-lang="{l}" data-status="{esc(status)}"><section>{link(l,w)}<small>{l.upper()} · {esc(status)}</small></section><div>{body}</div></article>'


def build():
    proposals = rows(OUT / "proposals.tsv")
    forms = rows(OUT / "evidence.tsv")
    html = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lafz · Grammar review</title>
<style>
*{box-sizing:border-box}body{max-width:1060px;margin:32px auto;padding:0 20px;background:#faf8f1;color:#163c39;font:16px/1.55 system-ui}
h1,h2{font:normal 2.4rem Georgia;margin:12px 0}h2{font-size:1.45rem}
header{letter-spacing:.16em;font-weight:bold;color:#9a361e;font-size:.86rem}
a{color:#993819;text-underline-offset:4px}section a{font-size:1.36rem}bdi:lang(ur){font:1.3em/2.3 "Noto Nastaliq Urdu","Urdu Typesetting",serif}
small{display:block;color:#506365;overflow-wrap:anywhere;margin-top:6px}
nav{display:flex;gap:8px;flex-wrap:wrap;padding:12px;background:#e0eae2;border-radius:14px}
select,input{border:1px solid #b4c2bb;border-radius:7px;font:inherit;padding:8px;background:white;color:inherit;max-width:100%}input{flex:1;min-width:140px}
article{display:grid;grid-template-columns:26% 1fr;margin-bottom:10px;border:1px solid #dcded4;border-radius:13px;background:white;overflow:hidden}section,article div{padding:16px;overflow-wrap:anywhere;min-width:0}section{background:#f1f3ea}
summary{cursor:pointer;color:#913716}details{margin-top:7px}article[hidden]{display:none}p{max-width:87ch}
@media(max-width:650px){article{display:block}h1{font-size:2rem}body{padding:0 12px}nav>*{width:100%}}
</style>
<header>LAFZ / LANGUAGE NOTES &nbsp; 32</header><h1>Inflection review</h1>
<p>AI-assisted review drafts for 75 pages inspected in the previous audit and 15 Urdu entries flagged in the extract. Nothing has been sent to Wiktionary. Open a headword to check its current entry before considering an edit.</p>
<nav><select aria-label="Review" id="view"><option value="draft">Correction drafts</option><option value="form">Corpus evidence</option></select>
<select aria-label="Language" id="lang"><option value="">Both languages</option><option value="hi">Hindi</option><option value="ur">Urdu</option></select><select aria-label="Finding" id="finding"></select><input type="search" id="query" placeholder="Find a word or form" aria-label="Find a word or form"></nav>
<p id="note"></p><h2 id="count" aria-live="polite"></h2>"""
    cards = []
    for r in proposals:
        l, w = r["lang"], r["word"]
        body = f'<strong>{esc(r["issue"])}</strong><small>{esc(r["source_check"])} · {esc(r["category"])}</small><p>{esc(r["proposal"])}</p>'
        if r["gender_support"]:
            body += f'<small>Tagged noun sentences · {esc(r["gender_support"])}</small>'
            if r["sentence_ids"]:
                body += f'<details><summary>Sentence IDs</summary><small>{r["sentence_ids"]}</small></details>'
        cards.append(item("draft", l, w, r["gender_result"] or r["category"], body))
    for r in forms:
        l, w = r["lang"], r["word"]
        body = f'<strong>{esc(r["cell"].capitalize())}</strong>'
        for key, side, title in [
            ("prediction", "rule", "Rule"),
            ("reference", "table", "Source"),
        ]:
            value = esc(r[key])
            body += f'<br>{title} · <bdi lang="{l}">{value}</bdi>'
            if r["choice"] == side:
                body += " <strong> · attested</strong>"
        body += f'<small>Tagged matches, rule / source &nbsp; {r["rule_ud"]} / {r["table_ud"]}</small>'
        if r["pages"]:
            body += "Wikipedia · " + " &nbsp; ".join(
                f'<a href="https://{l}.wikipedia.org/?curid={pid}" target="_blank" rel="noopener">{pid}</a>'
                for pid in r["pages"].split()
            )
        body += "<details><summary>Evidence details</summary>"
        if r["ids"]:
            body += f'<small>Sentence IDs · {esc(r["ids"])}</small>'
        if r["others"] != "{}":
            body += f'<small>Other tagged surfaces · {esc(r["others"])}</small>'
        if r["cue"]:
            body += f'<small>Candidate articles matching the {r["cue"]} cue · {r["rule_context"]} / {r["table_context"]}</small>'
        body += f'<small>Source extract line {r["line"]}</small></details>'
        cards.append(item("form", l, w, r["status"], body))
    html += (
        "".join(cards)
        + """
<footer>Forms from English Wiktionary contributors via Kaikki, normalized and annotated. <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Context evidence from November 2023 Wikipedia and the local Hindi-HDTB and Urdu-UDTB training and development sets. Article contents may have changed.</footer>
<script>
const [view,lang,finding,query,note,count]=['view','lang','finding','query','note','count'].map(id=>document.getElementById(id));
const cards=[...document.querySelectorAll('article')];
function filter(){
 let n=0;
 for(const el of cards){
  el.hidden=el.dataset.kind!==view.value || (lang.value && el.dataset.lang!==lang.value) || (finding.value && el.dataset.status!==finding.value) || !el.textContent.normalize().toLowerCase().includes(query.value.trim().normalize().toLowerCase());
  if(!el.hidden)n++;
 }
 count.textContent=n+' '+(view.value==='form'?'grammatical cells':'drafts');
}
function switchView(){
 const states=new Set(cards.filter(el=>el.dataset.kind===view.value).map(el=>el.dataset.status));
 finding.replaceChildren(new Option('All findings',''),...[...states].sort().map(x=>new Option(x,x)));
 note.textContent=view.value==='form'?'Repeated tagged means at least two distinct annotated sentences. Reviewed context means two sampled Wikipedia articles. Single examples and competing forms need further review. A supported form may coexist with alternatives. Counts describe spelling matches in grammatical context, without sense annotation.':'Gender runs from headword to table. Support requires at least two distinct tagged sentences with no opposing label. Verify sense and register before changing either side.';
 filter();
}
view.onchange=switchView;finding.onchange=lang.onchange=query.oninput=filter;switchView();
</script></html>"""
    )
    (OUT / "review.html").write_text(html)


if __name__ == "__main__":
    build()
