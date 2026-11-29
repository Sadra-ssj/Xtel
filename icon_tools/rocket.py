"""Paper-plane glyph for the Xtel launcher icon.

A folded paper plane in the spirit of the Telegram mark: one swept wing blade,
a deeper body lobe and a notch cut into the trailing edge.  No porthole, no
fins, no flame - it must read as a send icon, never as a missile.
Proportions are our own so it is not a copy of the Telegram logo.
"""
from PIL import Image, ImageDraw, ImageFilter

S = 4          # supersample factor
L = 1024       # local design box

# nose, left wing tip, notch (concave), keel tip - design space, nose upper right
VARIANTS = {
    "A": ((0.955, 0.055), (0.050, 0.485), (0.455, 0.565), (0.665, 0.945)),
    "B": ((0.960, 0.045), (0.045, 0.455), (0.470, 0.545), (0.650, 0.960)),
    "C": ((0.945, 0.065), (0.060, 0.505), (0.430, 0.585), (0.690, 0.925)),
}

BLUR = {"A": 0.012, "B": 0.013, "C": 0.011}


def rocket_image(size, color=(255, 255, 255, 255), variant="A"):
    nose, wing, notch, keel = VARIANTS.get(variant, VARIANTS["A"])
    mask = Image.new("L", (L * S, L * S), 0)
    d = ImageDraw.Draw(mask)

    pts = [nose, wing, notch, keel]
    d.polygon([(x * L * S, y * L * S) for x, y in pts], fill=255)

    # soften the tips just enough to feel friendly at small sizes
    mask = mask.filter(ImageFilter.GaussianBlur(BLUR.get(variant, 0.012) * L * S))
    mask = mask.point(lambda v: 255 if v > 120 else 0)

    bbox = mask.getbbox()
    mask = mask.crop(bbox)
    w, h = mask.size
    side = max(w, h)
    sq = Image.new("L", (side, side), 0)
    sq.paste(mask, ((side - w) // 2, (side - h) // 2))
    sq = sq.resize((size, size), Image.LANCZOS)

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(Image.new("RGBA", (size, size), color), (0, 0), sq)
    return out
