#!/usr/bin/env python3
"""Generate every Xtel launcher icon variant from the approved reference geometry.
Uses only Python's standard library; run from repository root.
"""
import pathlib, struct, zlib

ROOT = pathlib.Path("TMessagesProj/src/main/res")
STANDALONE = pathlib.Path("TMessagesProj_AppStandalone/src/main/res")
PINK = (233, 30, 120, 255)
WHITE = (255, 255, 255, 255)
DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
POLYS = [
    [(122,96),(120,98),(120,103),(128,114),(294,296),(300,301),(304,301),(304,276),(303,281),(301,277),(291,157),(289,150),(265,140),(261,140),(241,132),(212,124),(192,116),(157,106),(136,98)],
    [(484,96),(477,96),(318,148),(315,154),(310,222),(308,230),(306,267),(304,276),(304,301),(307,300),(454,140),(454,138),(482,109),(486,102)],
    [(304,308),(300,308),(294,313),(259,353),(121,503),(120,511),(122,513),(135,511),(150,505),(154,505),(198,491),(200,489),(210,487),(237,478),(239,476),(240,477),(255,471),(285,462),(289,459),(291,453),(290,450),(295,406),(300,337),(303,328),(304,332)],
    [(304,308),(304,332),(308,363),(308,377),(313,423),(312,425),(315,455),(317,459),(326,464),(327,463),(359,475),(452,504),(454,506),(455,505),(477,513),(484,513),(486,508),(482,500),(313,315)]
]

def inside(x, y, poly):
    hit = False
    j = len(poly) - 1
    for i, (xi, yi) in enumerate(poly):
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi+1e-12)+xi:
            hit = not hit
        j = i
    return hit

def pixel(x, y, circle=False):
    if not (0 <= x <= 609 and 0 <= y <= 609):
        return (0,0,0,0)
    if circle:
        if (x-304.5)**2 + (y-304.5)**2 > 304.5**2:
            return (0,0,0,0)
    else:
        r = 47
        cx = min(max(x, r), 609-r)
        cy = min(max(y, r), 609-r)
        if (x-cx)**2 + (y-cy)**2 > r*r:
            return (0,0,0,0)
    return WHITE if any(inside(x, y, p) for p in POLYS) else PINK

def png(size, circle=False):
    rows = bytearray()
    for py in range(size):
        rows.append(0)
        for px in range(size):
            rgba = [0,0,0,0]
            for dy in (0.25,0.75):
                for dx in (0.25,0.75):
                    c = pixel((px+dx)*609/size, (py+dy)*609/size, circle)
                    for k in range(4):
                        rgba[k] += c[k]
            rows.extend(v//4 for v in rgba)
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,6,0,0,0)) +
            chunk(b"IDAT",zlib.compress(bytes(rows),9)) +
            chunk(b"IEND",b""))

def write_vector(path, monochrome=False):
    paths = [
        "M24.75,22.75 L24.45,23.05 L24.45,23.80 L25.65,25.45 L50.10,52.80 L51.00,53.55 L51.60,53.55 L51.60,49.80 L51.45,50.55 L51.15,49.95 L49.35,31.05 L49.05,30.00 L45.75,28.50 L45.15,28.50 L42.15,27.30 L37.80,26.10 L34.80,24.90 L29.10,23.40 L25.80,22.95 Z",
        "M97.20,22.75 L95.55,22.75 L63.30,37.20 L62.70,38.10 L61.80,49.05 L61.20,50.10 L60.90,55.05 L60.60,56.40 L60.60,60.15 L61.05,60.00 L88.20,26.10 L88.20,25.80 L93.90,24.15 L94.50,23.55 Z",
        "M51.60,55.20 L51.00,55.20 L50.10,56.10 L44.85,62.10 L21.15,93.15 L21.00,94.20 L21.30,94.50 L23.25,94.20 L25.50,93.30 L25.95,93.30 L32.70,90.90 L33.00,90.60 L34.50,90.30 L38.55,88.65 L38.85,88.20 L39.00,88.35 L41.25,87.45 L45.75,85.80 L46.35,85.35 L46.65,84.45 L46.50,84.00 L47.25,77.40 L48.00,64.50 L48.45,62.10 L48.60,62.70 Z",
        "M51.60,55.20 L51.60,59.85 L52.20,65.25 L52.20,67.35 L53.10,73.95 L52.95,74.25 L53.25,78.75 L53.55,79.35 L54.90,80.10 L55.05,79.95 L59.85,82.05 L76.20,90.60 L76.50,90.90 L76.65,90.75 L81.75,92.25 L82.50,92.25 L82.80,91.50 L82.20,90.30 L54.15,56.25 Z"
    ]
    color = "#FFFFFFFF"
    content = ['<?xml version="1.0" encoding="utf-8"?>',
               '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">']
    for d in paths:
        content.append(f'<path android:fillColor="{color}" android:pathData="{d}"/>')
    content.append('</vector>')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(content)+"\n", encoding="utf-8")

def write_adaptive(res, names):
    anydpi = res / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    for name in names:
        xml = f'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/xtel_icon_background"/>
    <foreground android:drawable="@drawable/ic_xtel_fg"/>
    <monochrome android:drawable="@drawable/xtel_icon_monochrome"/>
</adaptive-icon>
'''
        (anydpi / f"{name}.xml").write_text(xml, encoding="utf-8")

def generate(res, standalone=False):
    suffix = "_sa" if standalone else ""
    names = [f"ic_launcher{suffix}"] + [f"icon_{i}_launcher{suffix}" for i in range(2,7)]
    for density, size in DENSITIES.items():
        folder = res / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        square = png(size, False)
        round_png = png(size, True)
        for name in names:
            (folder / f"{name}.png").write_bytes(square)
            round_name = name.replace("_launcher", "_launcher_round")
            (folder / f"{round_name}.png").write_bytes(round_png)
    drawable = res / "drawable"
    write_vector(drawable / "ic_xtel_fg.xml")
    write_vector(drawable / "xtel_icon_monochrome.xml", True)
    (res / "values").mkdir(parents=True, exist_ok=True)
    colors = res / "values" / "xtel_icon_colors.xml"
    colors.write_text('''<?xml version="1.0" encoding="utf-8"?>
<resources><color name="xtel_icon_background">#E91E78</color></resources>
''', encoding="utf-8")
    write_adaptive(res, names + [n.replace("_launcher", "_launcher_round") for n in names])
    print("XTEL_ICON_FLAVOR_OK", "standalone" if standalone else "main")

generate(ROOT, False)
generate(STANDALONE, True)
print("XTEL_ALL_LAUNCHER_ICONS_OK")
