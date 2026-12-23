#!/usr/bin/env python3
"""Side-by-side check sheet for a drawing against its pose reference.

Measures nothing for you and draws nothing: it only lays the two images out at the
same scale so they can be compared, with the views that get past a tired eye.

    python side_by_side.py reference.png drawing.png -o sheet.png
        [--crop x,y,w,h ...]   4x crops of small parts (hands, face), in the
                               reference's own pixels after scaling (see below)
        [--height 900]         height both images are scaled to

Rows of the sheet:
  1. reference | drawing | drawing over reference (outlines: reference blue,
     drawing red, both black)
  2. drawing mirrored | drawing blurred (squint) | drawing as a flat silhouette
  3. one pair per --crop: reference crop above drawing crop, at 4x

Both images are scaled to the same height first; give the two images the same
framing (same canvas, same pose position) or the overlay means nothing.
Needs Pillow and numpy (the cutout skill's venv has both).
"""
import argparse
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw


def load(path, height):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, im).convert("RGB")
    w = round(im.width * height / im.height)
    return im.resize((w, height), Image.BILINEAR)


def edges(im):
    g = np.asarray(im.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.uint8) > 40
    g[:2, :] = g[-2:, :] = False   # the filter marks the image's own border
    g[:, :2] = g[:, -2:] = False
    return g


def silhouette(im):
    a = np.asarray(im.convert("L"), dtype=np.int16)
    corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
    ground = int(np.median(corners))
    mask = np.abs(a - ground) > 18
    return Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).convert("RGB")


def overlay(ref, drw):
    w = max(ref.width, drw.width)
    er = np.zeros((ref.height, w), bool)
    ed = np.zeros((ref.height, w), bool)
    er[:, :ref.width] = edges(ref)
    ed[:, :drw.width] = edges(drw)
    out = np.full((ref.height, w, 3), 255, np.uint8)
    out[er] = (40, 90, 230)
    out[ed] = (230, 50, 40)
    out[er & ed] = (0, 0, 0)
    return Image.fromarray(out)


def row(images, gap=16):
    h = max(i.height for i in images)
    w = sum(i.width for i in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), "white")
    x = 0
    for i in images:
        out.paste(i, (x, 0))
        x += i.width + gap
    return out


def label(im, text):
    out = Image.new("RGB", (im.width, im.height + 28), "white")
    out.paste(im, (0, 28))
    ImageDraw.Draw(out).text((6, 6), text, fill=(0, 0, 0))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("reference")
    p.add_argument("drawing")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--height", type=int, default=900)
    p.add_argument("--crop", action="append", default=[])
    a = p.parse_args()

    ref = load(a.reference, a.height)
    drw = load(a.drawing, a.height)
    rows = [
        row([label(ref, "reference"), label(drw, "drawing"),
             label(overlay(ref, drw), "outlines: reference blue, drawing red, both black")]),
        row([label(ImageOps.mirror(drw), "drawing mirrored"),
             label(drw.filter(ImageFilter.GaussianBlur(a.height / 90)), "squint"),
             label(silhouette(drw), "silhouette")]),
    ]
    for c in a.crop:
        x, y, w, h = (int(v) for v in c.split(","))
        pair = []
        for name, im in (("reference", ref), ("drawing", drw)):
            cr = im.crop((x, y, x + w, y + h)).resize((w * 4, h * 4), Image.NEAREST)
            pair.append(label(cr, f"{name} {c} at 4x"))
        rows.append(row(pair))

    W = max(r.width for r in rows)
    H = sum(r.height for r in rows) + 24 * (len(rows) - 1)
    sheet = Image.new("RGB", (W, H), "white")
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height + 24
    sheet.save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
