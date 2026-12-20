"""Suppress single-pixel dithering in display derivatives. The source PDFs stay intact."""
from pathlib import Path
import time
import numpy as np
from PIL import Image
from render17 import OUT


def clean(path):
    with Image.open(path) as im:
        a = np.asarray(im.convert("1"), dtype=bool)
    # Keep all ink with at least one eight-connected neighbor.
    v = np.pad(~a, 1)
    connected = np.zeros_like(a)
    for x in range(3):
        for y in range(3):
            if x != 1 or y != 1:
                connected |= v[y : y + a.shape[0], x : x + a.shape[1]]
    tmp = path.with_suffix(".tmp")
    Image.fromarray(a | ~connected).save(tmp, format="PNG", compress_level=3)
    tmp.replace(path)


def run():
    for part, count in [(1, 642), (2, 662)]:
        for i in range(1, count + 1):
            path = OUT / f"{part}-{i}.png"
            for _ in range(120):
                if path.exists() and time.time() - path.stat().st_mtime > 1:
                    break
                time.sleep(1)
            else:
                raise FileNotFoundError(path)
            clean(path)
            if i % 100 == 0:
                print(part, i, flush=True)
    print("Verified and filtered", 642 + 662)


if __name__ == "__main__":
    run()
