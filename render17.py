"""Render local facsimiles only. The scans are outside both release profiles."""
from pathlib import Path
import subprocess
from build import source
from PIL import Image
import io

OUT = Path("artifacts/platts-scans")


def render():
    OUT.mkdir(exist_ok=True, parents=True)
    for vol, count in [(1, 642), (2, 662)]:
        pdf = source(f"platts_scan_{vol}", f"platts{vol}.pdf")
        for start in range(1, count + 1, 10):
            end = min(start + 9, count)
            if all((OUT / f"{vol}-{i}.png").exists() for i in range(start, end + 1)):
                continue
            data = subprocess.check_output(
                [
                    "pdftoppm",
                    "-mono",
                    "-scale-to",
                    "2650",
                    "-f",
                    str(start),
                    "-l",
                    str(end),
                    str(pdf),
                ]
            )
            stream = io.BytesIO(data)
            for page in range(start, end + 1):
                assert stream.readline().strip() == b"P4"
                w, h = map(int, stream.readline().split())
                im = Image.frombytes(
                    "1", (w, h), stream.read(((w + 7) // 8) * h), "raw", "1;I"
                )
                im.save(OUT / f"{vol}-{page}.png", compress_level=2)
            assert not stream.read()
            if start % 100 == 1:
                print(vol, start, flush=True)


if __name__ == "__main__":
    render()
