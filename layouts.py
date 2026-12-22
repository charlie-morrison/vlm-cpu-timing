"""Draw five layouts of a made-up checkout page, with and without numbered boxes, plus the right answers.

    python3 layouts.py        # needs playwright + Pillow; writes layouts/<name>.png, <name>-marks.png, truth.json
original, mirrored (columns and buttons swapped), rearranged (order of the fields and buttons changed), missing (no
«Place order» button) and twins (two identical «Place order» buttons). The boxes come from the page itself, so this
tests only whether the model names the right number, not how boxes are found. ocr_boxes.py tests that part.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

NAME = '<label>Full name<br><input class="m" value="Jane Example"></label>'
DELIVERY = '<label>Delivery<br><select class="m"><option>Standard (3-5 days)</option></select></label>'
GIFT = '<label class="m"><input type="checkbox"> Gift wrap (+$4.00)</label>'
BACK, PLACE = '<button class="m grey">Back to cart</button>', '<button class="m green">Place order</button>'
SAVE = '<button class="m green">Save draft</button>'
LAYOUTS = {  # name: (page direction, form parts)
    "original": ("row", [NAME, DELIVERY, GIFT, BACK + PLACE]),
    "mirrored": ("row-reverse", [NAME, DELIVERY, GIFT, PLACE + BACK]),
    "rearranged": ("row", [PLACE + SAVE + BACK, GIFT, DELIVERY, NAME]),
    "missing": ("row", [NAME, DELIVERY, GIFT, BACK + SAVE]),
    "twins": ("row", [PLACE, NAME, DELIVERY, GIFT, BACK + PLACE]),
}
CSS = """body{margin:40px;background:#f6f7f9;font:16px Arial,Helvetica,sans-serif}.r{display:flex;gap:40px}
.c{background:#fff;border:1px solid #ccc;padding:20px;box-sizing:border-box}.f{width:462px}.s{width:302px}
p{margin:0 0 14px}input:not([type]),select{width:100%;margin-top:6px}
button{border:0;color:#fff;padding:10px 18px;margin-right:32px}.grey{background:#888}.green{background:#2a7}"""
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)


def main():
    out, truth = Path("layouts"), {}
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 900, "height": 520})
        for name, (direction, parts) in LAYOUTS.items():
            pg.set_content(f"<style>{CSS}</style><h2>Acme Garden Supplies — Checkout (fictional)</h2>"
                           f"<div class='r' style='flex-direction:{direction};justify-content:flex-end'><div class='c f'>"
                           + "".join(f"<p>{x}</p>" for x in parts) + "</div><div class='c s'><b>Order summary</b>"
                           "<p></p>Seed pack x3 ........ $9.00<br>Watering can ....... $14.50<hr>Total .............. $23.50"
                           "</div></div>")
            pg.screenshot(path=str(out / f"{name}.png"))
            boxes = pg.eval_on_selector_all(".m", """es => es.map(e => { const r = e.getBoundingClientRect();
                return [e.innerText.trim() || e.value, r.left, r.top, r.right, r.bottom].map(x => typeof x === 'number' ? Math.round(x) : x); })""")
            im = Image.open(out / f"{name}.png").convert("RGB")
            d = ImageDraw.Draw(im)
            for n, (_, x1, y1, x2, y2) in enumerate(boxes, 1):
                d.rectangle((x1 - 2, y1 - 2, x2 + 2, y2 + 2), outline=(220, 0, 0), width=2)
                d.rectangle((x1 - 22, y1 - 2, x1 - 3, y1 + 16), fill=(220, 0, 0))
                d.text((x1 - 18, y1 - 1), str(n), fill=(255, 255, 255), font=FONT)
            im.save(out / f"{name}-marks.png")
            truth[name] = {"boxes": boxes, "place_order": [n for n, x in enumerate(boxes, 1) if x[0] == "Place order"]}
        b.close()
    (out / "truth.json").write_text(json.dumps(truth, indent=1))
    print({k: v["place_order"] for k, v in truth.items()})


if __name__ == "__main__":
    main()
