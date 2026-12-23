"""Inspect the embedded LSTM character inventory of the four pinned M37 models."""
from pathlib import Path
import struct, hashlib, json


def main():
    root = Path("reports/m37")
    pins = json.loads((root / "ocr.json").read_text())
    for model in ["urd", "ara", "fas", "Arabic"]:
        b = (root / "models" / (model + ".traineddata")).read_bytes()
        assert hashlib.sha256(b).hexdigest() == pins[model]["model"]
        assert struct.unpack_from("<I", b)[0] == 24
        offsets = struct.unpack_from("<24q", b, 4)
        count, *lines = b[offsets[21] : offsets[22]].decode().splitlines()
        assert len(lines) == int(count)
        symbols = {line.split(" ", 1)[0] for line in lines}
        print(
            model,
            count,
            "missing",
            " ".join(x for x in "ٹڈڑںےپچژگکہھیۓۂۃ۔؎" if x not in symbols),
        )


if __name__ == "__main__":
    main()
