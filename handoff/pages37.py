import scans36 as s
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor


def draw(pair):
    v, p = pair
    s.OUT = Path("reports/m37/scans")
    return {
        k: dict(volume=v, page=p, side=k[-1], tiles=t)
        for k, t in s.render(s.page(v, p), f"p{v}-{p}")
    }


if __name__ == "__main__":
    out = Path("reports/m37")
    (out / "scans").mkdir(exist_ok=True, parents=True)
    plan = json.loads((s.P / "plan-x.json").read_text())
    used = (
        set(map(tuple, plan["excluded"]))
        | {(r["v"], r["p"]) for r in plan["rows"].values()}
        | {
            (r["volume"], r["page"])
            for r in json.loads(Path("reports/m36/pages.json").read_text()).values()
        }
    )
    batch = []
    for v in (1, 2):
        assert s.digest(Path(f"raw/platts{v}.pdf")) == plan["pdf"][str(v)]
        for start in (42, 152, 262, 372, 482):
            a = next(
                i
                for i in range(start, start + 88)
                if all((v, j) not in used for j in range(i - 2, i + 12))
            )
            batch.extend((v, p) for p in range(a, a + 10))
    inventory = {}
    with ProcessPoolExecutor(3) as pool:
        for r in pool.map(draw, batch):
            inventory.update(r)
            (out / "pages.json").write_text(json.dumps(inventory))
