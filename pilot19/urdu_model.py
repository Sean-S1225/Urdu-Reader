"""Exploratory offline Urdu TrOCR, public weights only, fixed decoding cap."""
import os, sys, time
from score import read, exact, editops, strict
from cross_score import matched
from verify import check
from sample import OUT, save, sha
from PIL import Image


def run(control=False):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    # Use the PIL image processor. Avoid loading optional native A/V extensions.
    sys.modules["torchaudio"] = None
    sys.modules["torchvision"] = None
    import torch
    from transformers import VisionEncoderDecoderModel
    from tokenizers import ByteLevelBPETokenizer
    import numpy as np

    torch.set_num_threads(4)
    directory = OUT / "trocr"
    tokenizer = ByteLevelBPETokenizer(
        str(directory / "vocab.json"), str(directory / "merges.txt")
    )
    for token in ["<s>", "<pad>", "</s>", "<unk>", "<mask>"]:
        assert tokenizer.token_to_id(token) is not None
    tokenizer.add_special_tokens(["<s>", "<pad>", "</s>", "<unk>", "<mask>"])
    assert tokenizer.decode(tokenizer.encode("ب ت").ids) == "ب ت"
    model = VisionEncoderDecoderModel.from_pretrained(
        directory, local_files_only=True, use_safetensors=True
    ).eval()
    for variant in ["control"] if control else ["plain", "thin"]:
        ids = (
            [f"control{i}" for i in range(len(read("control")))]
            if control
            else list(read("u-boxes")) + list(read("z-boxes"))
        )
        result = {}
        start = time.monotonic()
        for i in range(0, len(ids), 5):
            group = ids[i : i + 5]
            images = [
                Image.open(
                    OUT / (f"{n}.png" if control else f"{n}-ur-{variant}.png")
                ).convert("RGB")
                for n in group
            ]
            # Checkpoint processor uses square bilinear, RGB, mean and stdev 0.5.
            pixels = np.stack(
                [
                    np.asarray(
                        im.resize((384, 384), Image.Resampling.BILINEAR),
                        dtype="float32",
                    )
                    for im in images
                ]
            )
            inputs = (
                torch.from_numpy(pixels / 127.5 - 1).permute(0, 3, 1, 2).contiguous()
            )
            with torch.inference_mode():
                seq = model.generate(
                    inputs, num_beams=4, max_new_tokens=40, use_cache=True
                )
            decoded = [
                tokenizer.decode(t, skip_special_tokens=True) for t in seq.tolist()
            ]
            for n, y, t in zip(group, decoded, seq.tolist(), strict=True):
                result[n] = [y, 2 not in t[1:]]
            print(
                variant, i + len(group), round(time.monotonic() - start, 2), flush=True
            )
        save(OUT / f"trocr-{variant}.json", result)
    if control:
        return
    save(
        OUT / "trocr-hashes.json", {p.name: sha(p) for p in sorted(directory.glob("*"))}
    )


def score():
    for variant in ["plain", "thin"]:
        result = read("trocr-" + variant)
        for src in ["cross", "new-cross"]:
            rows = read(src)
            for ref in "AB":
                pairs = [(r["values"][ref][0], result[r["id"]][0]) for r in rows]
                print(
                    variant,
                    src,
                    ref,
                    len(pairs),
                    "strict",
                    sum(exact(x, y) for x, y in pairs),
                    "key",
                    sum(matched(x, y, "ur") for x, y in pairs),
                    "edits/chars",
                    sum(sum(editops(strict(x), strict(y)).values()) for x, y in pairs),
                    sum(len(strict(x)) for x, y in pairs),
                    "multiword",
                    sum(len(y.split()) > 1 for _, y in pairs),
                    "capped",
                    sum(result[r["id"]][1] for r in rows),
                    "compatible",
                    sum(
                        check(y, r["values"]["R1" if src == "cross" else "R"][2])[
                            "status"
                        ]
                        == "compatible"
                        for r, (_, y) in zip(rows, pairs)
                    ),
                )


if __name__ == "__main__":
    if "control" in sys.argv:
        run(True)
        pred = read("trocr-control")
        print(
            "Control matches",
            sum(
                exact(pred[f"control{i}"][0], s) for i, s in enumerate(read("control"))
            ),
        )
    else:
        if "run" in sys.argv:
            run()
        score()
