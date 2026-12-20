"""Exploratory typography annotation on four preselected specimens."""
from score import read, exact
from sample import OUT, Image, save
import sys

CFG = {
    "style1": ("t6", 245, 458),
    "style2": ("v5", -53, 246),
    "style3": ("v6", -55, 201),
    "style4": ("t3", 330, 453),
}


def cut():
    coords = {}
    for k, (reg, t, b) in CFG.items():
        m = read(reg)
        x, _, r, _ = m["box"]
        y = m["y"]
        box = [x, y + t, r, y + b]
        coords[k] = dict(region=reg, box=box)
        Image.open(OUT / f"{reg}.png").crop(box).save(OUT / (k + ".png"))
    save(OUT / "styles.json", coords)


if __name__ == "__main__":
    if "score" in sys.argv:
        for k, a in read("stylesA").items():
            b = read("stylesB")[k]
            print(
                k,
                "structure",
                all(a[z] == b[z] for z in ["entries", "brace", "lines", "underlines"]),
                "italic",
                sum(exact(s, t) for s, t in zip(a["italic"], b["italic"], strict=True)),
                len(a["italic"]),
            )
    else:
        cut()
