"""RERUN: python3 tools/ui_art.py /path/to/sheets     (needs pillow, numpy, scipy)
Cuts the parts of the menus out of the art sheets: bronze plate, candle frame, the six bosses, and a tall picture of every hall."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
S = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/textures")
sheet = lambda n: Image.open([os.path.join(S, f) for f in os.listdir(S) if f.startswith(n)][0]).convert("RGB")

def cut(im, box, inside=True, tol=26):
    """takes the gray paper away: what is close to the paper's gray and hangs together with the edge (or fills a hole)"""
    a = np.asarray(im.crop(box)).astype(float); big = np.asarray(im).astype(float)
    paper = ndimage.gaussian_filter(np.median(big[:12].reshape(-1, 3), 0)[None, None] * np.ones_like(a), 0)
    d = np.abs(a - paper).max(-1); sat = a.max(-1) - a.min(-1)
    near = (d < tol) & (sat < 22)
    lab, n = ndimage.label(near); keep = np.zeros_like(near)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    size = ndimage.sum(near, lab, range(n + 1))
    for i in range(1, n + 1):
        if i in edge or (inside and size[i] > 700): keep |= lab == i
    solid = ndimage.binary_opening(~keep, iterations=1); solid = ndimage.binary_erosion(solid, iterations=1)
    al = np.clip(ndimage.gaussian_filter(solid.astype(float), .9) * 1.15, 0, 1)
    # the edge keeps the color of what lies inside it
    idx = ndimage.distance_transform_edt(~ndimage.binary_erosion(solid, iterations=2), return_distances=False, return_indices=True)
    a = np.where((al < .98)[..., None], a[idx[0], idx[1]], a)
    return Image.fromarray(np.dstack([a, al * 255]).round().astype("uint8"), "RGBA")

ui = sheet("15")
cut(ui, (896, 108, 1498, 356), False).resize((451, 186), Image.LANCZOS).save(f"{OUT}/ui_plate.png")
f = cut(ui, (30, 446, 630, 912)); f.save(f"{OUT}/ui_frame.png")
for n, id, x1 in (("11", "candlemaker", .36), ("18", "organ", .37), ("22", "gardeners", .37), ("27", "warden", .36), ("35", "paymaster", .37), ("31", "silence", .37)):
    im = sheet(n); w, h = im.size; c = cut(im, (0, 0, int(w * x1), h), True); c = c.crop(c.getbbox())
    lab, k = ndimage.label(np.asarray(c)[..., 3] > 40); s = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1)); m = lab == 1 + int(np.argmax(s))
    a = np.asarray(c).copy(); a[..., 3] = np.where(ndimage.binary_dilation(m, iterations=3), a[..., 3], 0); c = Image.fromarray(a); c = c.crop(c.getbbox())
    c.resize((int(620 * c.width / c.height), 620), Image.LANCZOS).save(f"{OUT}/boss-{id}.png"); print(id, c.size)
for n, id in (("10", "crypt"), ("16", "choir"), ("20", "orangery"), ("25", "vault"), ("33", "treasury"), ("29", "belfry")):
    im = sheet(n); w, h = im.size; k = int(h * .475); im.crop(((w - k) // 2, 0, (w + k) // 2, h)).resize((520, int(520 / .475)), Image.LANCZOS).save(f"{OUT}/bg-{id}.jpg", quality=84)
# a round face of every boss, for the top of the road
from PIL import ImageDraw
for id, x, y, w in (("candlemaker", .50, .17, .46), ("organ", .50, .66, .62), ("gardeners", .50, .16, .56), ("warden", .50, .12, .46), ("paymaster", .50, .34, .66), ("silence", .50, .16, .56)):
    b = Image.open(f"{OUT}/boss-{id}.png"); r = w * b.width / 2; cx, cy = x * b.width, max(y * b.height, r * .92)
    f = b.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((112, 112), Image.LANCZOS); o = Image.new("RGBA", (112, 112), (58, 24, 34, 255)); o.alpha_composite(f)
    m = Image.new("L", (448, 448), 0); ImageDraw.Draw(m).ellipse((6, 6, 442, 442), fill=255); o.putalpha(m.resize((112, 112), Image.LANCZOS)); o.save(f"{OUT}/face-{id}.png")
