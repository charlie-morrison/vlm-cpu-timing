"""Draw numbered boxes on checkout.png (Set-of-Mark style) for the timing run.

The boxes are measured by hand on this one made-up page; this file only tests whether the model can name the
right number, not how boxes are found. Writes marks-a.png and marks-b.png (same boxes, numbers shuffled).
"""
from PIL import Image, ImageDraw, ImageFont

BOXES = {  # element: (x1, y1, x2, y2) in checkout.png pixels (900x520)
    "full name field": (61, 133, 481, 154),
    "delivery select": (61, 192, 481, 211),
    "gift wrap checkbox": (63, 226, 216, 246),
    "back to cart button": (61, 263, 167, 297),
    "place order button": (184, 263, 288, 297),
    "order total": (562, 198, 718, 217),
}
ORDERS = {"a": list(BOXES), "b": ["place order button", "order total", "back to cart button",
                                   "full name field", "gift wrap checkbox", "delivery select"]}
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)

for tag, order in ORDERS.items():
    im = Image.open("checkout.png").convert("RGB")
    d = ImageDraw.Draw(im)
    for n, name in enumerate(order, 1):
        x1, y1, x2, y2 = BOXES[name]
        d.rectangle((x1 - 2, y1 - 2, x2 + 2, y2 + 2), outline=(220, 0, 0), width=2)
        d.rectangle((x1 - 2, y1 - 20, x1 + 16, y1 - 2), fill=(220, 0, 0))
        d.text((x1 + 2, y1 - 19), str(n), fill=(255, 255, 255), font=FONT)
    im.save(f"marks-{tag}.png")
    print(tag, {name: n for n, name in enumerate(order, 1)})
