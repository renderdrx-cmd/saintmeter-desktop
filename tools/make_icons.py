#!/usr/bin/env python3
"""draw the saintmeter icon and write every file tauri needs."""

import io
import os
import struct

from PIL import Image, ImageDraw

S = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src-tauri", "icons")

BG = (27, 27, 27, 255)
EDGE = (44, 44, 44, 255)
DASH = (74, 74, 74, 255)
LINE = (233, 233, 233, 255)


def base():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad, rad = 64, 190
    d.rounded_rectangle([pad, pad, S - pad, S - pad], radius=rad, fill=BG)
    d.rounded_rectangle([pad, pad, S - pad, S - pad], radius=rad, outline=EDGE, width=6)

    x, x1, ty = 220, S - 220, 402
    while x < x1:
        d.line([x, ty, min(x + 22, x1), ty], fill=DASH, width=6)
        x += 46

    pts = [(220, 690), (340, 545), (445, 625), (555, 395), (660, 500), (804, 442)]
    d.line(pts, fill=LINE, width=15, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=LINE)

    return img


def resized(img, size):
    r = img.resize((size, size), Image.LANCZOS)
    alpha = r.getchannel("A")
    p = r.convert("RGB").quantize(colors=16, method=Image.MEDIANCUT, dither=Image.NONE)
    out = p.convert("RGBA")
    out.putalpha(alpha)
    return out


def png(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def main():
    os.makedirs(OUT, exist_ok=True)
    img = base()
    sizes = {s: resized(img, s) for s in (16, 24, 32, 48, 64, 128, 256, 512, 1024)}

    sizes[32].save(os.path.join(OUT, "32x32.png"), optimize=True)
    sizes[128].save(os.path.join(OUT, "128x128.png"), optimize=True)
    sizes[256].save(os.path.join(OUT, "128x128@2x.png"), optimize=True)
    sizes[512].save(os.path.join(OUT, "icon.png"), optimize=True)
    sizes[256].save(
        os.path.join(OUT, "icon.ico"),
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    entries = [(b"icp4", 16), (b"icp5", 32), (b"ic07", 128),
               (b"ic08", 256), (b"ic09", 512), (b"ic10", 1024)]
    body = b""
    for kind, size in entries:
        data = png(sizes[size])
        body += kind + struct.pack(">I", len(data) + 8) + data
    with open(os.path.join(OUT, "icon.icns"), "wb") as f:
        f.write(b"icns" + struct.pack(">I", len(body) + 8) + body)

    print("icons written to", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
