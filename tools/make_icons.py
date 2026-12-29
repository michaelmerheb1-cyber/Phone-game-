"""Cuts the icon sheets (4 x 3 on a dark background) into tidy atlases with clear backgrounds.
python3 tools/make_icons.py <folder with the sheets>  ->  game/textures/<sheet>.png, 128 px a cell"""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(__file__).parent.parent / "game/textures"
CELL = 128
for f in sorted(src.glob("*-icons-*.png")):
    a = np.asarray(Image.open(f).convert("RGB")).astype(float)
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    d = np.abs(a - bg).max(axis=2)
    solid = d > 34
    lab, n = nd.label(nd.binary_dilation(solid, iterations=5))
    boxes = nd.find_objects(lab)
    atlas = Image.new("RGBA", (CELL * 4, CELL * 3))
    for c in range(12):
        cx, cy = (c % 4 + .5) * w / 4, (c // 4 + .5) * h / 3
        mine = np.zeros((h, w), bool)
        for i, (sy, sx) in enumerate(boxes, 1):
            mx, my = (sx.start + sx.stop) / 2, (sy.start + sy.stop) / 2
            if abs(mx - cx) < w / 8 and abs(my - cy) < h / 6: mine |= lab == i
        inside = nd.binary_fill_holes(mine & (d > 34))
        ys, xs = np.where(inside)
        if len(ys) == 0:
            print("empty cell", f.name, c); continue
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        alpha = np.clip((d - 14) / 50, 0, 1) * nd.binary_dilation(mine, iterations=3)
        alpha = np.maximum(alpha, nd.gaussian_filter(inside.astype(float), .8))
        im = Image.fromarray(np.dstack([a, alpha * 255]).astype("uint8"), "RGBA").crop((x0, y0, x1, y1))
        k = (CELL - 8) / max(im.size)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        atlas.paste(im, (c % 4 * CELL + (CELL - im.width) // 2, c // 4 * CELL + (CELL - im.height) // 2))
    atlas.save(out / f.name, optimize=True)
    print(f.name, n)
