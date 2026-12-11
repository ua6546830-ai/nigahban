"""Make the mascot cuter without redrawing him.

Uzair's character is identity-locked: the rule in his studio playbook is that
the art is used exactly as drawn, and procedurally rebuilt 3D versions were
rejected outright. So this does not generate a new character. It performs one
measured edit to the art he already has -- the single change that moves a
figure from "cartoon adult" to "adorable": the eyes get bigger.

Each eye is lifted as an ellipse, scaled about its own centre, and feathered
back into the face. Nothing else is touched: same hair, same lab coat, same
palette, same pose. It also writes rig.json -- the eye boxes, the skin colour
sampled under each eye, and the head box -- which is what the animation rig
and any future tool needs to blink him or move his gaze.
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

SRC = Path(__file__).parent / "src"
OUT = Path(__file__).parent / "cute"

# centre x, centre y, radius x, radius y -- measured by eye off each pose at 4x
EYES = {
    "present":     [(145, 132, 22, 17), (203, 133, 22, 17)],
    "wave":        [(105, 132, 20, 15), (164, 130, 20, 15)],
    "tablet":      [(88,  128, 18, 12), (148, 131, 17, 12)],
    "ai":          [(126, 149, 18, 11), (186, 143, 18, 11)],
    "point-right": [(112, 129, 17, 11), (163, 126, 15, 11)],
    "idea":        [(96,  129, 19, 15), (152, 127, 19, 15)],
}
K = 1.28          # how much bigger. 1.4 tips into uncanny; 1.2 is not worth doing.
FEATHER = 6


def grow_eye(im, cx, cy, rx, ry, k=K, feather=FEATHER):
    pad = 4
    box = (int(cx - rx - pad), int(cy - ry - pad), int(cx + rx + pad), int(cy + ry + pad))
    patch = im.crop(box)
    big = patch.resize((int(patch.width * k), int(patch.height * k)), Image.LANCZOS)
    bx = (int(cx - big.width / 2), int(cy - big.height / 2))
    mask_small = Image.new("L", big.size, 0)
    d = ImageDraw.Draw(mask_small)
    mrx, mry = big.width / 2 - feather, big.height / 2 - feather
    d.ellipse([big.width / 2 - mrx, big.height / 2 - mry,
               big.width / 2 + mrx, big.height / 2 + mry], fill=255)
    mask_small = mask_small.filter(ImageFilter.GaussianBlur(feather))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    layer.paste(big, bx)
    mask = Image.new("L", im.size, 0)
    mask.paste(mask_small, bx)
    merged = Image.composite(layer, im, mask)
    merged.putalpha(im.split()[3])          # never paint outside the figure
    return merged


def skin_under(im, cx, cy, ry):
    """The colour a closed eyelid is.

    Sampled just under the eye rather than above it: above is brow, and the
    brow is almost black on this character. The cheek sample is a touch
    brighter than lid skin, so it is taken down 6%; left as sampled, a closed
    eye reads as a pale disc stuck on the face."""
    y = cy + int(ry * 1.25)
    box = im.crop((cx - 5, y - 2, cx + 5, y + 3)).convert("RGB")
    px = list(box.getdata())
    n = len(px)
    rgb = [min(255, int(sum(c[i] for c in px) / n * 0.94)) for i in range(3)]
    return "#%02X%02X%02X" % tuple(rgb)


def bbox_of_alpha(im):
    a = im.split()[3]
    return a.getbbox()


def main():
    OUT.mkdir(exist_ok=True)
    rig = {"scale_factor": K, "note": "coordinates are in the source pose's own pixels", "poses": {}}
    for name, eyes in EYES.items():
        src = SRC / f"{name}.webp"
        if not src.exists():
            print("skip (missing)", name); continue
        im = Image.open(src).convert("RGBA")
        grown = [(cx, cy, int(rx * K), int(ry * K)) for (cx, cy, rx, ry) in eyes]
        skins = [skin_under(im, cx, cy, ry) for (cx, cy, rx, ry) in eyes]
        for (cx, cy, rx, ry) in eyes:
            im = grow_eye(im, cx, cy, rx, ry)
        im.save(OUT / f"{name}.webp", lossless=True)
        rig["poses"][name] = {
            "file": f"cute/{name}.webp",
            "size": list(im.size),
            "figure_bbox": list(bbox_of_alpha(im)),
            "eyes": [{"cx": cx, "cy": cy, "rx": rx, "ry": ry, "lid": skin}
                     for (cx, cy, rx, ry), skin in zip(grown, skins)],
        }
        print(f"{name:12s} {im.size}  eyes x{K}  lid {skins}")
    (Path(__file__).parent / "rig.json").write_text(json.dumps(rig, indent=2))
    print("wrote rig.json")


if __name__ == "__main__":
    main()
