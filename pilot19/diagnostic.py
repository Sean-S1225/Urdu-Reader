"""Manual pixel bounds on the historical, nonblind M17 diagnostic subset."""
from sample import OUT, save
from PIL import Image, ImageOps

# Local x,y,right,bottom in M17 fresh PNGs, exclusive right/bottom
boxes = {
    1000: (22, 6, 89, 51),
    1002: (25, 6, 120, 45),
    1007: (23, 7, 114, 49),
    1012: (16, 9, 104, 54),
    1013: (16, 14, 91, 49),
    1019: (59, 9, 107, 44),
    1025: (22, 8, 113, 46),
    1024: (19, 8, 91, 48),
    1030: (14, 8, 57, 47),
    1041: (14, 13, 103, 46),
    1036: (13, 10, 92, 48),
    1043: (19, 10, 87, 49),
}
if __name__ == "__main__":
    rows = {}
    for i, b in boxes.items():
        im = Image.open(OUT.parent / "m17" / f"fresh/{i}.png").convert("L").crop(b)
        im = im.resize((im.width * 2, im.height * 2), Image.Resampling.LANCZOS)
        ImageOps.expand(im, 14, 255).save(OUT / f"{i}-ur-plain.png")
        rows[str(i)] = dict(boxes=dict(ur=b))
    save(OUT / "old-boxes.json", rows)
