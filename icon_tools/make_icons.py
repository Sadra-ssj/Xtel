"""Draws the Xtel launcher icons.

The mark is our own: a pink vertical gradient plate, the "Xtel" wordmark
(Special Elite) and a large paper-plane glyph in the top-right corner so the
send-plane reading survives at small launcher sizes. Everything is drawn from
scratch at every density, so the icons stay identical in proportion.

Run:  python3 icon_tools/make_icons.py [preview.png]
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rocket

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(ROOT, "patch_files", "files", "special_elite.ttf")
OUT = os.path.join(ROOT, "patch_files", "files", "icons")

TOP = (0xFE, 0x77, 0xA9)
BOTTOM = (0xE9, 0x1E, 0x78)
CORNER = 0.1875          # corner radius as a fraction of the plate width
SS = 4                   # supersampling for the text pass

LAUNCHER_SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FOREGROUND_SIZES = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

# wordmark: width, cap height, centre (fractions of the plate width)
LAUNCHER_WORD = (0.700, 0.310, 0.500, 0.500)
FOREGROUND_WORD = (0.520, 0.234, 0.500, 0.500)
# plane: diameter, centre
LAUNCHER_PLANE = (0.215, 0.700, 0.215)
FOREGROUND_PLANE = (0.180, 0.660, 0.280)


def gradient(size):
    im = Image.new("RGB", (size, size))
    px = im.load()
    for y in range(size):
        t = y / max(1, size - 1)
        c = tuple(int(round(TOP[i] + (BOTTOM[i] - TOP[i]) * t)) for i in range(3))
        for x in range(size):
            px[x, y] = c
    return im


def wordmark(width, height):
    """White "X" with "tel" at half size on the same baseline, cropped to its ink."""
    big_px = int(round(height * SS))
    probe = 400
    f = ImageFont.truetype(FONT_PATH, probe)
    box = f.getbbox("X")
    cap = max(1, box[3] - box[1])
    size = probe * big_px / cap
    fbig = ImageFont.truetype(FONT_PATH, int(round(size)))
    fsmall = ImageFont.truetype(FONT_PATH, int(round(size * 0.5)))
    wbig = fbig.getlength("X")
    wsmall = fsmall.getlength("tel")
    total = wbig + wsmall
    canvas = Image.new("RGBA", (int(total) + big_px, int(size * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    baseline = int(size * 1.4)
    d.text((0, baseline), "X", font=fbig, fill=(255, 255, 255, 255), anchor="ls")
    d.text((wbig, baseline), "tel", font=fsmall, fill=(255, 255, 255, 255), anchor="ls")
    ink = canvas.crop(canvas.getbbox())
    scale = min(width / ink.width, height / ink.height)
    return ink.resize((max(1, int(round(ink.width * scale))), max(1, int(round(ink.height * scale)))), Image.LANCZOS)


def plate(size, round_shape):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size * SS, size * SS), 0)
    d = ImageDraw.Draw(mask)
    if round_shape:
        d.ellipse((0, 0, size * SS - 1, size * SS - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, size * SS - 1, size * SS - 1), radius=int(size * SS * CORNER), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    im.paste(gradient(size), (0, 0), mask)
    im.putalpha(mask)
    return im


def add_wordmark(im, spec):
    w, h, cx, cy = spec
    W = im.size[0]
    text = wordmark(w * W, h * W)
    im.alpha_composite(text, (int(cx * W - text.width / 2), int(cy * W - text.height / 2)))


def add_plane(im, spec):
    d, cx, cy = spec
    W = im.size[0]
    side = max(4, int(round(d * W)))
    plane = rocket.rocket_image(side, variant="A")
    im.alpha_composite(plane, (int(cx * W - side / 2), int(cy * W - side / 2)))


def launcher(size, round_shape):
    im = plate(size, round_shape)
    add_wordmark(im, LAUNCHER_WORD)
    add_plane(im, LAUNCHER_PLANE)
    return im


def foreground(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    add_wordmark(im, FOREGROUND_WORD)
    add_plane(im, FOREGROUND_PLANE)
    return im


def save(im, rel):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith(".webp"):
        im.save(path, "WEBP", quality=95, method=6)
    else:
        im.save(path, "PNG", optimize=True)
    print("wrote", rel, im.size)


count = 0
for density, size in LAUNCHER_SIZES.items():
    save(launcher(size, False), f"mipmap-{density}/ic_launcher.png")
    save(launcher(size, True), f"mipmap-{density}/ic_launcher_round.png")
    save(launcher(size, False), f"drawable-{density}/ic_launcher_dr.webp")
    count += 3
for density, size in FOREGROUND_SIZES.items():
    save(foreground(size), f"mipmap-{density}/icon_foreground.png")
    save(foreground(size), f"mipmap-{density}/icon_foreground_round.png")
    count += 2
print("wrote", count, "icons")

if len(sys.argv) > 1:
    preview = Image.new("RGBA", (640, 640), (236, 236, 236, 255))
    preview.alpha_composite(launcher(300, False), (20, 20))
    preview.alpha_composite(launcher(300, True), (320, 20))
    fg = foreground(300)
    preview.alpha_composite(fg, (20, 330))
    small = launcher(64, False)
    for i in range(4):
        preview.alpha_composite(launcher(64, False).resize((64, 64)), (330 + i * 74, 340))
    preview.save(sys.argv[1])
    print("preview", sys.argv[1])
