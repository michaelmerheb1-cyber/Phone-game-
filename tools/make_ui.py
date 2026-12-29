"""Cuts the screen parts and shop paintings to phone size. python3 tools/make_ui.py <folder with the sheets>"""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent.parent / "game/textures"
im = Image.open(src / "15-screen-parts.png").convert("RGB")
a = np.asarray(im).astype(float)
bg = np.median(a[:, :8], axis=(0, 1))
m = nd.binary_fill_holes(nd.binary_opening(np.abs(a - bg).max(2) > 22, iterations=2))
lab, n = nd.label(m)
for name, at, w in (("orb", (287, 224), 256), ("plate", (697, 226), 256)):
    part = lab == lab[at[1], at[0]]
    ys, xs = np.where(part)
    al = nd.gaussian_filter(nd.binary_erosion(part, iterations=1).astype(float), .8) * 255
    c = Image.fromarray(np.dstack([a, al]).astype("uint8"), "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    c.resize((w, round(w * c.height / c.width)), Image.LANCZOS).save(out / f"15-{name}.png", optimize=True)
    print(name, c.size)
for f in sorted(src.glob("*-shop-*.png")):
    Image.open(f).convert("RGB").resize((640, 960), Image.LANCZOS).save(out / f"{f.stem}.jpg", quality=86)
    print(f.stem)
