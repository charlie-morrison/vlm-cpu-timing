"""Can plain OCR find the buttons? tesseract on the five unmarked layouts, against the boxes the page reported.

    python3 ocr_boxes.py      # needs the tesseract command; reads layouts/truth.json
For every «Place order» button: is there a «Place» word directly followed by «order» whose centre lies inside it?
Also prints every word read inside any button of the page.
"""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageOps


def words(png, scale, invert):
    big = png.with_suffix(f".x{scale}.png")
    im = Image.open(png).convert("L")
    if invert:  # button labels are light on dark, the rest of the page is dark on light
        im = ImageOps.invert(im)
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    if invert == "binary":  # white labels become black, the mid-tone buttons around them white
        im = im.point(lambda v: 0 if v < 60 else 255)
    im.save(big)
    tsv = subprocess.run(["tesseract", str(big), "-", "--psm", "11", "tsv"], capture_output=True, text=True, check=True).stdout
    big.unlink()
    rows = [ln.split("\t") for ln in tsv.splitlines()[1:]]
    return [(r[11], *(int(v) / scale for v in r[6:10])) for r in rows if len(r) > 11 and r[11].strip()]


truth = json.loads(Path("layouts/truth.json").read_text())
for scale, invert in ((1, False), (2, False), (3, False), (2, True), (3, True), (2, "binary"), (3, "binary")):
    for name, t in truth.items():
        w = words(Path(f"layouts/{name}.png"), scale, invert)
        hits = [(a[1], a[2], b[1] + b[3], b[2] + b[4]) for a, b in zip(w, w[1:]) if (a[0], b[0]) == ("Place", "order")]
        want = [t["boxes"][n - 1] for n in t["place_order"]]
        inside = sum(any(x1 <= (h[0] + h[2]) / 2 <= x2 and y1 <= (h[1] + h[3]) / 2 <= y2 for h in hits) for _, x1, y1, x2, y2 in want)
        # every word whose centre is inside any button, so «not found» is not just my word-order test failing
        btn = [b for b in t["boxes"] if b[0] in ("Place order", "Save draft", "Back to cart")]
        def inside_any(boxes):
            return [r[0] for r in w if any(b[1] <= r[1] + r[3] / 2 <= b[3] and b[2] <= r[2] + r[4] / 2 <= b[4] for b in boxes)]
        in_btn = inside_any(btn)
        in_rest = inside_any([b for b in t["boxes"] if b not in btn])  # control: the fields must not come out empty
        # words read is the control: a zero for the button only means something if the rest of the page was read
        print(json.dumps({"scale": scale, "invert": invert, "layout": name, "buttons": len(want), "found": inside,
                          "extra": len(hits) - inside, "words_read": len(w), "all_buttons": len(btn), "words_in_buttons": in_btn, "words_in_fields": in_rest}, ensure_ascii=False))

# the other use of OCR: read the label of a box that is already known, from its crop
for name, t in truth.items():
    im = Image.open(f"layouts/{name}.png").convert("L")
    for i, (label, x1, y1, x2, y2) in enumerate(t["boxes"], 1):
        crop = im.crop((round(x1) + 3, round(y1) + 3, round(x2) - 3, round(y2) - 3))
        crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS).save("crop.png")
        got = subprocess.run(["tesseract", "crop.png", "-", "--psm", "7"], capture_output=True, text=True, check=True).stdout.strip()
        print(json.dumps({"crop": name, "box": i, "label": label, "ocr": got, "same": got == label}, ensure_ascii=False))
Path("crop.png").unlink()
