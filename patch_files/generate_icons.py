#!/usr/bin/env python3
"""Deterministic Xtel launcher icon generator. Requires Pillow and the tracked Special Elite font."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "files", "special_elite.ttf")
OUT = os.path.join(HERE, "files", "icons")
TOP, BOTTOM = (254, 119, 169), (233, 30, 120)
SS, CORNER = 4, 0.1875
LAUNCHER_SIZES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FOREGROUND_SIZES = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}
LAUNCHER_WORD, FOREGROUND_WORD = (0.700, 0.310, 0.500, 0.500), (0.520, 0.234, 0.500, 0.500)
# Larger plane, shifted toward the center of the mark in every launcher/foreground density.
LAUNCHER_PLANE = (0.255, 0.655, 0.245)
FOREGROUND_PLANE = (0.225, 0.625, 0.300)
PLANE_POINTS = ((0.955, 0.055), (0.050, 0.485), (0.455, 0.565), (0.665, 0.945))

def plane_image(size):
    box, scale = 1024, SS
    mask = Image.new("L", (box * scale, box * scale), 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(x * box * scale, y * box * scale) for x, y in PLANE_POINTS], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(0.012 * box * scale))
    mask = mask.point(lambda value: 255 if value > 120 else 0)
    bounds = mask.getbbox()
    if not bounds:
        raise RuntimeError("paper-plane mask is empty")
    mask = mask.crop(bounds)
    width, height = mask.size
    side = max(width, height)
    square = Image.new("L", (side, side), 0)
    square.paste(mask, ((side - width) // 2, (side - height) // 2))
    square = square.resize((size, size), Image.Resampling.LANCZOS)
    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(Image.new("RGBA", (size, size), (255, 255, 255, 255)), (0, 0), square)
    return result

def gradient(size):
    image = Image.new("RGB", (size, size))
    pixels = image.load()
    for y in range(size):
        t = y / max(1, size - 1)
        color = tuple(int(round(TOP[i] + (BOTTOM[i] - TOP[i]) * t)) for i in range(3))
        for x in range(size):
            pixels[x, y] = color
    return image

def wordmark(width, height):
    big_px = int(round(height * SS))
    probe = ImageFont.truetype(FONT, 400)
    bounds = probe.getbbox("X")
    cap = max(1, bounds[3] - bounds[1])
    size = 400 * big_px / cap
    large = ImageFont.truetype(FONT, int(round(size)))
    small = ImageFont.truetype(FONT, int(round(size * 0.5)))
    large_width, small_width = large.getlength("X"), small.getlength("tel")
    canvas = Image.new("RGBA", (int(large_width + small_width) + big_px, int(size * 2)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    baseline = int(size * 1.4)
    draw.text((0, baseline), "X", font=large, fill=(255, 255, 255, 255), anchor="ls")
    draw.text((large_width, baseline), "tel", font=small, fill=(255, 255, 255, 255), anchor="ls")
    ink = canvas.crop(canvas.getbbox())
    factor = min(width / ink.width, height / ink.height)
    return ink.resize((max(1, round(ink.width * factor)), max(1, round(ink.height * factor))), Image.Resampling.LANCZOS)

def add_wordmark(image, spec):
    width, height, cx, cy = spec
    mark = wordmark(width * image.width, height * image.width)
    image.alpha_composite(mark, (int(cx * image.width - mark.width / 2), int(cy * image.width - mark.height / 2)))

def add_plane(image, spec):
    diameter, cx, cy = spec
    side = max(4, int(round(diameter * image.width)))
    glyph = plane_image(side)
    image.alpha_composite(glyph, (int(cx * image.width - side / 2), int(cy * image.width - side / 2)))

def plate(size, round_shape):
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size * SS, size * SS), 0)
    draw = ImageDraw.Draw(mask)
    if round_shape:
        draw.ellipse((0, 0, size * SS - 1, size * SS - 1), fill=255)
    else:
        draw.rounded_rectangle((0, 0, size * SS - 1, size * SS - 1), radius=int(size * SS * CORNER), fill=255)
    mask = mask.resize((size, size), Image.Resampling.LANCZOS)
    image.paste(gradient(size), (0, 0), mask)
    image.putalpha(mask)
    return image

def launcher(size, round_shape):
    image = plate(size, round_shape)
    add_wordmark(image, LAUNCHER_WORD)
    add_plane(image, LAUNCHER_PLANE)
    return image

def foreground(size):
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    add_wordmark(image, FOREGROUND_WORD)
    add_plane(image, FOREGROUND_PLANE)
    return image

def save(image, relative):
    destination = os.path.join(OUT, relative)
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    if destination.endswith(".webp"):
        image.save(destination, "WEBP", quality=95, method=6)
    else:
        image.save(destination, "PNG", optimize=True)
    print("wrote", relative, image.size)

def main():
    if not os.path.isfile(FONT):
        raise SystemExit("missing tracked Special Elite font: " + FONT)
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
    if count != 25:
        raise SystemExit(f"expected 25 icon assets, generated {count}")
    print(f"generated {count} Xtel launcher assets")

if __name__ == "__main__":
    main()
