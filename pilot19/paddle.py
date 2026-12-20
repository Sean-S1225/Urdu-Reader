"""CPU-only script-specific CTC recognition, without dictionary correction."""
from sample import OUT, save
import json, sys, time, yaml
import numpy as np
from PIL import Image, ImageOps, ImageFilter
import onnxruntime as ort

ort.disable_telemetry_events()


class Recognizer:
    def __init__(self, lang):
        self.lang = lang
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        opts.intra_op_num_threads = 2
        self.s = ort.InferenceSession(
            (OUT / f"{lang}.onnx").read_bytes(),
            opts,
            providers=["CPUExecutionProvider"],
        )
        self.chars = (
            [""]
            + yaml.safe_load((OUT / f"{lang}.yml").read_text())["PostProcess"][
                "character_dict"
            ]
            + [" "]
        )
        assert self.s.get_outputs()[0].shape[-1] == len(self.chars)

    def predict(self, im):
        w = max(8, round(im.width * 48 / im.height))
        a = np.zeros((1, 3, 48, max(320, w)), dtype="float32")
        a[:, :, :, :w] = (
            np.asarray(im.resize((w, 48), Image.Resampling.BILINEAR)) / 127.5 - 1
        )
        p = self.s.run(None, {self.s.get_inputs()[0].name: a})[0][0]
        ids = p.argmax(axis=1)
        keep = (ids != 0) & (ids != np.r_[-1, ids[:-1]])
        raw = "".join(self.chars[i] for i in ids[keep])
        return [raw, round(float(p.max(1)[keep].mean()), 4) if keep.any() else 0]


def patches(im, field):
    if field != "rest":
        return [im]
    n = max(1, round(im.height / 49))
    return [
        im.crop((0, round(i * im.height / n), im.width, round((i + 1) * im.height / n)))
        for i in range(n)
    ]


def run(split):
    log = {}
    boxes = json.loads((OUT / f"{split}-boxes.json").read_text())
    for lang, fields in [
        ("arabic", ["ur"]),
        ("devanagari", ["hi"]),
        ("latin", ["body", "rest"]),
        ("en", ["body", "rest", "mark"]),
    ]:
        if not any(f in m["boxes"] for f in fields for m in boxes.values()):
            continue
        start = time.monotonic()
        model = Recognizer(lang)
        init = time.monotonic()
        for key, m in boxes.items():
            for f in fields:
                if f not in m["boxes"]:
                    continue
                for kind in ("plain", "thin"):
                    im = Image.open(
                        OUT / f"{key}-{f}.png"
                        if split != "old"
                        else OUT / f"{key}-{f}-plain.png"
                    )
                    if kind == "thin":
                        im = im.filter(ImageFilter.MaxFilter(3))
                    seq = []
                    for part in patches(im, f):
                        box = ImageOps.invert(part).getbbox()
                        seq.append(
                            model.predict(ImageOps.expand(part.crop(box), 5, 255))
                            if box
                            else ["", 0]
                        )
                    log[f"{key}-{f}-{lang}-{kind}"] = seq
        print(split, lang, round(init - start, 3), round(time.monotonic() - init, 3))
    save(OUT / f"{split}-paddle.json", log)


if __name__ == "__main__":
    run(sys.argv[1])
