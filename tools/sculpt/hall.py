"""Builds the first hall in 8 m pieces: python3 tools/sculpt/hall.py <folder with the sheets>
Every corner stores how much lamp light, open air and moonlight reaches it (worked out here by casting rays), so the game
can light lamps one by one for almost nothing. Output: game/models/hall_*.bin, game/textures/hall.png
Vertex: position, normal, uv, light (lamp, air, moon, own glow), kind (0 stone, 1 keeps its own color, 2 cloth, 3 swings)."""
import gzip, sys, json, math, struct, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); DIR = sys.argv[1] if len(sys.argv) > 1 else "/home/user/sheets"
rnd = np.random.default_rng(7); TS = 1024; T = math.tau; L = 8.0
where = {}


def atlas():
    A = np.zeros((TS, TS, 4), np.float32); A[..., :3] = (120, 112, 116); A[..., 3] = 255
    crypt, key, gear, boss = (Image.open(f"{DIR}/{n}.png").convert("RGB") for n in ("10-ember-crypt", "01-key-scene", "03-hero-gear", "11-candlemaker"))
    def put(name, img, at, glow=None, pad=2):
        a = np.asarray(img).astype(np.float32); h, w = a.shape[:2]; al = np.full((h, w), 255.0)
        if glow is not None: al = 255 - 250 * np.clip(glow(a), 0, 1)
        A[at[1]:at[1] + h, at[0]:at[0] + w, :3] = a; A[at[1]:at[1] + h, at[0]:at[0] + w, 3] = al
        where[name] = ((at[0] + pad) / TS, (at[1] + pad) / TS, (at[0] + w - pad) / TS, (at[1] + h - pad) / TS)
    hot = lambda a: np.clip((a[..., 0] - a[..., 2] - 110) / 50, 0, 1) * np.clip((a[..., 0] - 190) / 40, 0, 1) * np.clip((a[..., 1] - 95) / 40, 0, 1)
    def quad(im, q, size): return im.transform(size, Image.QUAD, [v for p in (q[0], q[3], q[2], q[1]) for v in p], Image.BICUBIC)
    def R(x0, y0, x1, y1): return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    slabs = [((292, 1230), (746, 1230), (788, 1341), (256, 1341)), ((360, 1342), (708, 1342), (743, 1448), (331, 1448)), ((386, 1135), (669, 1135), (695, 1229), (367, 1229)),
             ((336, 1062), (567, 1062), (571, 1135), (311, 1135)), ((166, 1136), (381, 1136), (363, 1229), (130, 1229)), ((673, 1136), (874, 1136), (908, 1229), (693, 1229))]
    for i, q in enumerate(slabs):       # painted flagstones with the painted light taken back out
        a = np.asarray(quad(crypt, q, (256, 128))).astype(np.float32); g = a.mean(2)
        soft = nd.gaussian_filter(g, 34, mode="nearest"); d = g / soft; d = 1 + (d - 1) * 1.25
        hue = np.array([[1.0, .97, 1.0], [.94, .96, 1.05], [1.05, .97, .94], [.97, .95, 1.03], [1.02, 1.0, .96], [.96, .98, 1.02]][i])
        put(i, np.clip(d[..., None] * 150 * hue, 0, 255), (i % 4 * 256, i // 4 * 128), pad=3)
    put("candle", quad(key, R(48, 508, 112, 556), (92, 128)), (512, 128)); put("wax", quad(key, R(62, 1268, 112, 1296), (160, 64)), (608, 128))
    put("flame", quad(key, R(62, 442, 98, 502), (92, 128)), (768, 128), glow=lambda a: np.clip((a[..., 1] - 118) / 30, 0, 1)); put("iron", quad(crypt, R(68, 332, 112, 350), (96, 40)), (864, 128))
    put("lantern", quad(key, R(884, 146, 1000, 342), (232, 392)), (0, 256), glow=lambda a: np.clip((a[..., 1] - 135) / 40, 0, 1))
    put("bell", quad(gear, ((330, 600), (560, 600), (650, 870), (232, 870)), (256, 256)), (232, 256)); put("brass", quad(gear, R(480, 118, 640, 150), (128, 32)), (864, 176)); put("brass2", quad(gear, R(1025, 720, 1190, 850), (128, 100)), (864, 212))
    # stained glass: a tall lancet and a round window, drawn here
    def glass(w, h, inside, cells, pal, seed):
        r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w]; P = np.stack([r.uniform(0, w, cells), r.uniform(0, h, cells)], 1); C = np.array(pal)[r.integers(0, len(pal), cells)]
        d = np.sqrt((xx[..., None] - P[:, 0]) ** 2 + (yy[..., None] - P[:, 1]) ** 2); o = np.argsort(d, 2)[..., :2]
        gap = np.take_along_axis(d, o[..., 1:2], 2)[..., 0] - np.take_along_axis(d, o[..., :1], 2)[..., 0]
        img = C[o[..., 0]].astype(np.float32) * (1 + .18 * nd.gaussian_filter(r.normal(size=(h, w)), 3)[..., None] * 3) * np.clip(1.25 - np.take_along_axis(d, o[..., :1], 2) / 60, .6, 1.25)
        lead = np.clip(gap / 2.6, 0, 1) * inside(xx / w, yy / h); return np.clip(img * lead[..., None] + 14 * (1 - lead[..., None]), 0, 255), lead
    blue = [(70, 110, 230), (40, 70, 180), (110, 170, 255), (60, 50, 160), (150, 200, 255), (230, 170, 70)]
    def lancet(x, y): return ((np.abs(x - .5) < .44) & (y > .30) & (y < .97) & (np.abs(x - .5) > .02)) | ((((x - .06) / .88) ** 2 + ((y - .3) / .52) ** 2 < 1) & (((.94 - x) / .88) ** 2 + ((y - .3) / .52) ** 2 < 1) & (y <= .30) & (np.abs(x - .5) > .02))
    im, lead = glass(192, 384, lancet, 90, blue, 3); put("lancet", im, (488, 256)); A[256:640, 488:680, 3] = 255 - lead * 250
    def rose(x, y):
        r, a = np.hypot(x - .5, y - .5), np.arctan2(y - .5, x - .5); s = np.abs((a / T * 12) % 1 - .5) * r
        return ((r < .10) | ((r > .125) & (r < .30) & (s < .5 * r - .010)) | ((r > .325) & (r < .485) & (np.abs((a / T * 24) % 1 - .5) * r < .5 * r - .010)))
    im, lead = glass(344, 344, rose, 260, [(255, 170, 60), (255, 120, 40), (255, 210, 120), (200, 60, 50), (90, 110, 220), (255, 190, 80)], 5); put("rose", im, (680, 344)); A[344:688, 680:1024, 3] = 255 - lead * 250
    # plain cloth folds, dark wood and a soot-black to fade into
    x = np.linspace(0, 1, 256); f = .72 + .2 * np.sin(x * 21) + .1 * np.sin(x * 47 + 1); g = np.random.default_rng(1).normal(size=(256, 256)); cl = f[None] * (1 + nd.gaussian_filter(g, (6, 1)) * .25) * (1.05 - .25 * np.linspace(0, 1, 256)[:, None]); put("cloth", np.repeat(np.clip(cl * 215, 0, 255)[..., None], 3, 2), (0, 656))
    put("dark", np.full((32, 32, 3), 26.), (864, 312)); put("wood", quad(Image.open(f"{DIR}/08-doorman.png").convert("RGB"), R(120, 460, 440, 640), (256, 160)), (256, 656))
    keeper_paint(put, quad, R, crypt)
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(f"{ROOT}/game/textures/hall.png", optimize=True)


def keeper_paint(put, quad, R, crypt):
    """What the other four keepers carry: organ front and pipes from the organ sheet, a coffin lid from the doorman's planks, three glass panes."""
    organ, door = (Image.open(f"{DIR}/{n}.png").convert("RGB") for n in ("18-organ", "08-doorman"))
    put("organ", quad(organ, R(1112, 424, 1416, 646), (256, 192)), (256, 820))
    pipe, cap = quad(organ, R(1206, 224, 1314, 398), (96, 176)), quad(organ, R(1201, 194, 1319, 232), (96, 32)); put("pipe", pipe, (512, 692)); put("cap", cap, (512, 872))
    def patina(im):
        a = np.asarray(im).astype(np.float32); g = a.mean(2, keepdims=True) / 95; w = np.clip(1.25 - (g - 1) * .9, .35, 1); return np.clip(a * (1 - w) * 1.2 + np.array([62, 148, 132]) * g * w, 0, 255)
    put("pipe2", patina(pipe), (612, 692)); put("cap2", patina(cap) * .5 + np.asarray(cap) * .8, (612, 872))
    w = np.asarray(quad(door, R(120, 460, 440, 640), (160, 256)).convert("RGB")).astype(np.float32); g = w.mean(2, keepdims=True); w = (w * .45 + g * .55) * np.array([.62, .60, .78]); yy, xx = np.mgrid[0:256, 0:160]
    strap = np.asarray(quad(door, R(112, 656, 468, 712), (160, 26)).convert("RGB")).astype(np.float32)
    for y in (30, 206): w[y + 24:y + 32] *= .55; w[y:y + 26] = strap
    m = ((np.abs(xx - 80) < 11) & (yy > 66) & (yy < 196)) | ((np.abs(yy - 104) < 11) & (np.abs(xx - 80) < 38)); d = nd.distance_transform_edt(m); sh = nd.gaussian_filter(np.roll(m, (4, 3), (0, 1)).astype(float), 3)[..., None]; w *= 1 - .6 * sh
    gold = np.array([214, 148, 66]) * (.55 + .6 * np.clip(d / 6, 0, 1))[..., None] * (1 + .10 * nd.gaussian_filter(np.random.default_rng(4).normal(size=(256, 160)), 3)[..., None] * 5); w = np.where(m[..., None], gold, w); put("coffin", np.clip(w, 0, 255), (712, 692))
    def pane(wd, h, pal, seed, top):
        """A leaded pane: big plain cells you can still make out at phone size. top = pointed."""
        r = np.random.default_rng(seed); s = 3; yy, xx = np.mgrid[0:h, 0:wd]; cx, cy = np.meshgrid(np.arange(-1, wd // 34 + 2), np.arange(-1, h // 38 + 2)); P = np.stack([(cx.ravel() + .5 * (cy.ravel() % 2)) * 34 + r.uniform(-9, 9, cx.size), cy.ravel() * 38 + r.uniform(-9, 9, cx.size)], 1); C = np.array(pal, float)[r.integers(0, len(pal), len(P))]
        d = np.sqrt((xx[..., None] - P[:, 0]) ** 2 + (yy[..., None] - P[:, 1]) ** 2); o = np.argsort(d, 2)[..., :2]; d0, d1 = (np.take_along_axis(d, o[..., i:i + 1], 2)[..., 0] for i in (0, 1)); lead = np.clip((d1 - d0 - 1.5) / 2.5, 0, 1)
        im = C[o[..., 0]] * np.clip(1.28 - d0 / 48, .6, 1.3)[..., None] * (1 + .5 * nd.gaussian_filter(r.normal(size=(h, wd)), 4)[..., None]); return np.clip(im * lead[..., None] + np.array([26, 18, 22]) * (1 - lead[..., None]), 0, 255), lead
    B, R_, G_, A_, V_ = (58, 118, 240), (226, 52, 44), (60, 190, 110), (255, 190, 60), (150, 70, 210)
    for n, sz, pal, seed, at in (("pane1", (128, 300), [B, B, (110, 180, 255), A_, V_, R_], 2, (876, 692)), ("pane2", (100, 140), [R_, R_, (255, 120, 50), A_], 5, (236, 514)), ("pane3", (100, 140), [G_, G_, (150, 220, 90), A_, B], 9, (340, 514))):
        im, lead = pane(*sz, pal, seed, 0); put(n, im, at, glow=lambda a, l=lead: l * .92)


class H:
    def __init__(s): s.V, s.N, s.U, s.F, s.K, s.G, s.S, s.lamps, s.smooth = [], [], [], [], [], [], [], [], []; s.dusk = None
    def face(s, p, uv, kind=0, glow=0.0, shade=1.0, n=None):
        """One flat piece, corners in order. Normal comes from the order unless given."""
        p = [np.array(q, float) for q in p]; m = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(m)
        if l < 1e-9: m = np.cross(p[2] - p[0], p[3] - p[0]) if len(p) > 3 else m; l = np.linalg.norm(m)
        if l < 1e-9: return
        b = len(s.V)
        for i, q in enumerate(p): s.V.append(q); s.N.append(np.array(n[i], float) if n is not None else m / l); s.U.append(uv[i]); s.K.append(kind); s.G.append(glow); s.S.append(shade)
        for i in range(1, len(p) - 1): s.F.append((b, b + i, b + i + 1))
    def uvq(s, name, flip=False, u=(0, 1), v=(0, 1)):
        x0, y0, x1, y1 = where[name]; a, b = x0 + (x1 - x0) * u[0], x0 + (x1 - x0) * u[1]; c, d = y0 + (y1 - y0) * v[0], y0 + (y1 - y0) * v[1]
        if flip: a, b = b, a
        return [(a, d), (b, d), (b, c), (a, c)]
    def stone(s, c, h, faces="fblrt", tex=None, bev=.05, shade=None, M=None, sub=1, kind=0):
        """A chipped block. c middle, h half sizes (x, y up, z). f = toward us (+z), b away, l r sides, t top, d under."""
        shade = rnd.uniform(.84, 1.1) if shade is None else shade; c = np.array(c, float); h = np.array(h, float); bev = min(bev, h.min() * .5)
        A = dict(f=(0, 1, 2, 1), b=(0, 1, 2, -1), r=(2, 1, 0, 1), l=(2, 1, 0, -1), t=(0, 2, 1, 1), d=(0, 2, 1, -1)); tilt = rnd.uniform(-.5, .5, 3) * bev
        for f in faces:
            i, j, k, sg = A[f]; name = int(rnd.integers(6)) if tex is None else tex; fl = rnd.random() < .5
            def pt(u, v, out, ins):
                q = np.zeros(3); q[i], q[j], q[k] = u * (h[i] - ins), v * (h[j] - ins), sg * out; q = q + tilt * .3
                return (M @ q if M is not None else q) + c
            cw = (sg > 0) == ((i, j, k) in ((0, 1, 2),)) if (i, j, k) != (0, 2, 1) else sg < 0
            if (i, j, k) == (2, 1, 0): cw = sg < 0
            C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; C = C if cw else C[::-1]
            uv = dict(zip([(-1, -1), (1, -1), (1, 1), (-1, 1)], s.uvq(name, fl)))
            lerp = lambda a, b, t: tuple(np.array(a) + (np.array(b) - np.array(a)) * t)
            for q in range(sub):
                a0, a1 = -1 + 2 * q / sub, -1 + 2 * (q + 1) / sub
                E = [(a0 if u < 0 else a1, v) for u, v in C]
                U = [lerp(uv[(-1, v)], uv[(1, v)], (u + 1) / 2) for u, v in E]
                s.face([pt(u, v, h[k], bev) for u, v in E], U, kind, 0, shade)
            for a, b in zip(C, C[1:] + C[:1]):      # worn edges catch the light
                n = [pt(*a, h[k] - bev, 0), pt(*b, h[k] - bev, 0), pt(*b, h[k], bev), pt(*a, h[k], bev)]
                s.face(n, [uv[a], uv[b], lerp(uv[b], (uv[(-1, -1)][0] * .5 + uv[(1, 1)][0] * .5, uv[(-1, -1)][1] * .5 + uv[(1, 1)][1] * .5), .08), lerp(uv[a], (uv[(-1, -1)][0] * .5 + uv[(1, 1)][0] * .5, uv[(-1, -1)][1] * .5 + uv[(1, 1)][1] * .5), .08)], kind, 0, shade * 1.12)
    def lathe(s, c, prof, name, seg=8, kind=1, planar=False, glow=0.0, shade=1.0, turn=0.0, spread=0):
        """prof = [(height, radius)] bottom to top. planar: the picture is seen straight on from every side."""
        c = np.array(c, float); y0, y1 = prof[0][0], prof[-1][0]; y1 = y0 + spread if spread else y1; R = max(r for _, r in prof); x0, v0, x1, v1 = where[name]
        for (ya, ra), (yb, rb) in zip(prof, prof[1:]):
            for i in range(seg):
                a, b = turn + T * i / seg, turn + T * (i + 1) / seg; P = [(ra, a, ya), (ra, b, ya), (rb, b, yb), (rb, a, yb)]
                p = [c + (r * math.sin(q), y, r * math.cos(q)) for r, q, y in P]; sl = math.atan2(ra - rb, yb - ya + 1e-6)
                nn = [(math.sin(q) * math.cos(sl), math.sin(sl), math.cos(q) * math.cos(sl)) for _, q, _ in P]
                def U(r, q, y):
                    if planar: m = (i + .5) / seg * T + turn; f = round(m / (T / 4)) * (T / 4); return (x0 + (x1 - x0) * (.5 + .5 * r / R * math.sin(q - f) * 1.0), v1 - (v1 - v0) * (y - y0) / (y1 - y0))
                    t = (q - turn) / T * 2; t = 1 - abs(t % 2 - 1); return (x0 + (x1 - x0) * t, v1 - (v1 - v0) * (y - y0) / (y1 - y0))
                s.face(p, [U(*q) for q in P], kind, glow, shade, nn)
    def chain(s, x, z, y0, y1, r=.05, kind=1):
        n = max(1, int((y1 - y0) / (r * 5)))
        for i in range(n):
            y = y0 + (i + .5) * (y1 - y0) / n; w = (r * 1.6, r * .5) if i % 2 else (r * .5, r * 1.6)
            s.stone((x, y, z), (w[0], (y1 - y0) / n * .62, w[1]), "fblr", "iron", .01, .9, kind=kind)
    def flame(s, x, y, z, h):
        for q in (0, 1):
            w = h * .36; d = np.array([1, 0, 0]) if q == 0 else np.array([0, 0, 1]); c = np.array([x, y, z]); up = np.array([0, h, 0]); u = s.uvq("flame")
            p = [c - d * w, c + d * w, c + d * w + up, c - d * w + up]; s.face(p, u, 4, 1.0); s.face(p[::-1], u[::-1], 4, 1.0)
    def candle(s, x, y, z, h, r=.13):
        s.lathe((x, y, z), [(0, r * 1.5), (h * .18, r * 1.08), (h * .8, r), (h, r * .95), (h * .97, r * .5), (h * .93, .01)], "candle", 7, glow=.42); s.flame(x, y + h * .92, z, .42)
        s.lamps.append((x, y + h + .2, z, .55))
    def lantern(s, x, y, z, k=1.0):
        """Hangs from y."""
        s.lathe((x, y - 1.55 * k, z), [(0, .02), (.10 * k, .07 * k), (.16 * k, .16 * k), (.24 * k, .33 * k), (.34 * k, .33 * k), (.40 * k, .27 * k), (.88 * k, .27 * k), (.92 * k, .37 * k), (1.0 * k, .36 * k), (1.18 * k, .16 * k), (1.28 * k, .07 * k), (1.55 * k, .02)], "lantern", 6, planar=True, turn=T / 12)
        s.lamps.append((x, y - .9 * k, z, 1.7 * k))

    # ---- light
    def light(s, extra=(), moon=(), period=True):
        V = np.array(s.V); N = np.array(s.N); F = s.F
        reps = (-L, 0, L) if period else (0,); vs, fs = [], []
        opaque = [f for f in F if s.K[f[0]] not in (4,) and s.G[f[0]] < .5]
        for d in reps:
            b = len(vs); vs.extend(Vector(v + (0, 0, d)) for v in V); fs.extend((a + b, c + b, e + b) for a, c, e in opaque)
        tree = BVHTree.FromPolygons(vs, fs, epsilon=0.0)
        lamps = [(np.array([x, y, z + d]), q) for d in (reps if period else (0,)) for x, y, z, q in list(s.lamps) + list(extra)]
        g = (1 + 5 ** .5) / 2; dirs = np.array([[math.sqrt(1 - ((i + .5) / 26 * 2 - 1) ** 2) * math.cos(T * i / g), (i + .5) / 26 * 2 - 1, math.sqrt(1 - ((i + .5) / 26 * 2 - 1) ** 2) * math.sin(T * i / g)] for i in range(26)])
        A = np.zeros((len(V), 4)); memo = {}
        for i in range(len(V)):
            k = tuple(np.round(np.r_[V[i], N[i]], 2)); 
            if k in memo: A[i] = memo[k]; continue
            o = Vector(V[i] + N[i] * .06); a = 0.0
            for p, q in lamps:
                d = p - V[i]; r2 = d @ d; r = math.sqrt(r2); c = max(0, (N[i] @ d) / r * .8 + .2)
                if c <= 0 or r > 13: continue
                hit = tree.ray_cast(o, Vector(d / r), max(.01, r - .55))[0]
                a += q * c / (1 + r2 * .20) * (1 if hit is None else .10)
            w = 0; ao = 0
            for d in dirs:
                c = d @ N[i]
                if c <= .05: continue
                h = tree.ray_cast(o, Vector(d), 3.2); w += c; ao += c * (1 if h[0] is None else (h[3] / 3.2) ** .7)
            m = 0
            for p, q in moon:
                d = np.array(p, float) - V[i]; r2 = d @ d; r = math.sqrt(r2); c = max(0, (N[i] @ d) / r * .75 + .25)
                if c > 0: m += q * c / (1 + r2 * .06) * (1 if tree.ray_cast(o, Vector(d / r), max(.01, r - .5))[0] is None else .15)
            A[i] = memo[k] = (min(a, 2.2) / 2.2, ao / max(w, .1), min(m, 1.6) / 1.6, 0)
        A[:, 3] = s.G; return A
    def write(s, name, moon=(), period=True, extra=()):
        A = s.light(extra, moon, period); A[:, 1] *= np.array(s.S) / 1.25
        if s.dusk: y = np.array(s.V)[:, 1]; k = np.clip((y - s.dusk[0]) / (s.dusk[1] - s.dusk[0]), 0, 1); A[:, :3] *= (1 - .9 * k * k * (3 - 2 * k) * (np.array(s.K) < .5))[:, None]     # tops go up into the dark
        vert = np.concatenate([np.array(s.V), np.array(s.N), np.array(s.U), A, np.array(s.K, float)[:, None]], 1).astype("<f4")
        # shared corners are stored once
        _, first, inv = np.unique(np.round(vert, 4), axis=0, return_index=True, return_inverse=True); vert = vert[first]; F = inv.ravel()[np.array(s.F)][:, ::-1].astype("<i4")
        h = json.dumps(dict(name=name, lamps=[list(map(float, l)) for l in s.lamps], verts=len(vert), tris=len(F))).encode(); h += b" " * (-(len(h) + 4) % 4)
        open(f"{ROOT}/game/models/hall_{name}.bin", "wb").write(gzip.compress(struct.pack("<I", len(h)) + h + vert.tobytes() + F.tobytes(), 9, mtime=0)); print(name, len(F), "tris", len(vert), "verts", len(s.lamps), "lamps")


W = 4.0      # half the floor
def floor(s, gap=False, z1=-L, sides="", ragged=(0, 0)):
    rows = 8; dz = -z1 / rows
    for r in range(rows):
        x = -W - (rnd.uniform(0, .35) if ragged[0] else 0); z = -(r + .5) * dz; x1 = W + (rnd.uniform(0, .35) if ragged[1] else 0); first = True
        while x < x1 - .2:
            w = rnd.uniform(1.15, 2.1) * (.7 if first and r % 2 else 1); first = False
            if x1 - x - w < .8: w = x1 - x
            y = rnd.uniform(-.035, .02); a, b = x, x + w; x = b
            if gap and a < .75 and b > -.75 and 0 < r < rows - 1:
                for p, q in ((a, -.75), (.75, b)):
                    if q - p > .25: s.stone(((p + q) / 2, y - .2, z), ((q - p) / 2 - .012, .2, dz / 2 - .012), "tlrf", sub=1)
                continue
            s.stone(((a + b) / 2, y - .2, z), (w / 2 - .012, .2, dz / 2 - .012), "t" + ("l" if a <= -W and ragged[0] else "") + ("r" if b >= W and ragged[1] else ""), sub=2 if w > 1.3 else 1)
    if not gap: s.face([(-W, -.11, 0), (W, -.11, 0), (W, -.11, z1), (-W, -.11, z1)], s.uvq("dark"))
    else:
        for a, b in ((-W, -.75), (.75, W)): s.face([(a, -.11, 0), (b, -.11, 0), (b, -.11, z1), (a, -.11, z1)], s.uvq("dark"))
        z0, z2 = -dz, z1 + dz       # the hole has walls that go down into a glow
        for r in range(3):
            y = -.62 - r * .8; n = 5
            for i in range(n):
                zz = z0 + (z2 - z0) * (i + .5) / n; hz = abs(z2 - z0) / n / 2 - .01
                s.stone((-.95, y, zz), (.2, .39, hz), "r", None, .04, .95 - .1 * r); s.stone((.95, y, zz), (.2, .39, hz), "l", None, .04, .95 - .1 * r)
            for zz, f in ((z0 + .2, "b"), (z2 - .2, "f")): s.stone((0, y, zz), (.76, .39, .2), f, None, .04, .9 - .1 * r)
        s.face([(-.75, -2.7, z0), (.75, -2.7, z0), (.75, -2.7, z2), (-.75, -2.7, z2)], s.uvq(1), 0, 0, 1.2); s.lamps.append((0, -1.7, -2.6, .8)); s.lamps.append((0, -1.7, -5.4, .8))

def wallside(s, g):
    """g = -1 left, 1 right. Pillar, plinth with candles, lantern, blue window, upper wall."""
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    s.stone((X(4.35), .16, -L / 2), (.33, .18, L / 2), "t" + inw, 3, .05, sub=5)
    for z in (-1.0,):
        s.stone((X(5.05), .55, z), (.78, .56, .78), "fbt" + inw, None, .09)
        for i in range(6): s.stone((X(5.1) + rnd.uniform(-.02, .02), 1.62 + i * 1.02, z), (.58, .50, .58), "fb" + inw, None, .05)
        s.stone((X(5.05), 7.32, z), (.74, .24, .74), "fbd" + inw, 2, .08); s.stone((X(5.0), 7.75, z), (.90, .22, .90), "fbd" + inw, 4, .08)
        s.stone((X(4.32), 5.62, z), (.36, .07, .07), "fbtd" + inw, "iron", .02, .9, kind=1); s.lantern(X(4.02), 5.62, z, 1.0)
    s.stone((X(4.62), .66, -5.0), (.50, .66, .52), "fbt" + inw, None, .08); s.lathe((X(4.55), 1.30, -5.0), [(0, .52), (.05, .50), (.1, .30), (.12, .05)], "wax", 8, glow=.30)
    s.candle(X(4.45), 1.36, -4.86, .62, .15); s.candle(X(4.72), 1.36, -5.18, .40, .12); s.candle(X(4.28), 1.34, -5.2, .26, .11)
    z = 0.0; x = 6.1
    for r in range(10):       # wall with a tall window in the middle
        y = .6 + r * 1.2; o = .7 if r % 2 else 0; cuts = [0, -1.9 - o * .5, -3.3, -4.7, -6.1 + o * .5, -L] if 1 <= r <= 6 else [0, -1.6 - o, -3.6 - o * .6, -5.7 - o * .4, -L]
        for a, b in zip(cuts, cuts[1:]):
            if 1 <= r <= 6 and abs((a + b) / 2 + 4.0) < .75: continue
            s.stone((X(x), y, (a + b) / 2), (.22, .6 - .01, (a - b) / 2 - .01), inw, None, .05, rnd.uniform(.72, .9))
    p = [(X(6.05), 1.2, -4.75), (X(6.05), 1.2, -3.25), (X(6.05), 8.4, -3.25), (X(6.05), 8.4, -4.75)]; s.face(p if g > 0 else [p[1], p[0], p[3], p[2]], s.uvq("lancet"), 5, 1.0)
    for a in (-4.85, -3.15): s.stone((X(5.95), 4.7, a), (.2, 3.6, .14), "fb" + inw, 1, .04)
    s.stone((X(5.92), 1.16, -4.0), (.26, .12, 1.0), "tfb" + inw, 2, .04)

def openside(s, g):
    """A low broken parapet with candle posts; past it, nothing but air."""
    X = lambda x: g * x; inw = "l" if g > 0 else "r"; out = "r" if g > 0 else "l"
    for i in range(7):
        a = rnd.uniform(.16, .5) if i % 3 else rnd.uniform(.05, .2); s.stone((X(4.32), a / 2, -(i + .5) * L / 7), (.24, a / 2 + .05, L / 14 - .03), "fbt" + inw + out, None, .07)
    for i in range(4): s.stone((X(4.3), -.75 - i * .9, -L / 2), (.35 - .05 * i, .44, L / 2), out, None, .06, .8 - .12 * i)
    for z, tall in ((-1.0, True), (-5.0, False)):
        s.stone((X(4.55), -.2, z), (.5, .95, .5), "fbt" + inw + out, None, .08)
        if tall:
            s.stone((X(4.6), 2.2, z), (.10, 1.5, .10), "fblr", "iron", .02, .9, kind=1); s.stone((X(4.32), 3.72, z), (.42, .06, .06), "fbtdlr", "iron", .02, .9, kind=1); s.lantern(X(4.02), 3.72, z, 1.0)
        else: s.lathe((X(4.5), .74, z), [(0, .50), (.05, .47), (.1, .28), (.12, .05)], "wax", 8, glow=.30); s.candle(X(4.45), .8, z + .12, .55, .15); s.candle(X(4.72), .8, z - .16, .36, .12)

def side(s, p, want, name, shade=1.0, kind=0, uv=None):
    """A plain painted piece turned to face the way we want."""
    p = [np.array(q, float) for q in p]; m = np.cross(p[1] - p[0], p[2] - p[0]); u = (uv or s.uvq(name, rnd.random() < .5))[:len(p)]
    if m @ np.array(want, float) < 0: p, u = p[::-1], u[::-1]
    s.face(p, u, kind, 0, shade)
def spire(s, c, w, h, name=1, faces=((0, 0, 1), (-1, 0, 0), (1, 0, 0)), shade=.8):
    """A tapering stone point, so nothing ends in a cut edge."""
    c = np.array(c, float)
    for d in faces:
        d = np.array(d, float); k = np.array([d[2], 0, -d[0]]); side(s, [c + (d + k) * w, c + (d - k) * w, c + (0, h, 0)], d + (0, .3, 0), name, shade)

def abyss(s, g, bell):
    """Far things over the drop: a row of great pointed arches, a dark front with tall windows behind it, a bell on its chain."""
    X = lambda x: g * x; inw = (-g, 0, 0); f, dep, zp, w, y0 = 9.8, 1.5, -4.0, 1.05, 8.6; half = 4 - w; n = 4
    for i in range(5):       # the pillar: plain tall blocks, they are far away
        a, b = -7 + i * 3.12, -7 + (i + 1) * 3.12; sh = .92 - .05 * (i % 2); j = .03 * (i % 2)
        side(s, [(X(f - j), a, zp - w - j), (X(f - j), a, zp + w + j), (X(f - j), b, zp + w + j), (X(f - j), b, zp - w - j)], inw, i % 6, sh); side(s, [(X(f - j), a, zp + w + j), (X(f + dep), a, zp + w + j), (X(f + dep), b, zp + w + j), (X(f - j), b, zp + w + j)], (0, 0, 1), (i + 2) % 6, sh)
    s.stone((X(f + dep / 2), y0 + .1, zp), (dep / 2 + .22, .30, w + .22), "fd" + ("l" if g > 0 else "r"), 2, .1, .9)
    R = 2 * half; arc = lambda u: y0 + .3 + math.sqrt(max(0, R * R - (R - u) ** 2)); top = lambda u: 14.6 + 1.5 * (u / half) ** 1.5
    for sg in (-1, 1):       # half an arch to each side; the next piece brings the other half
        Z = lambda u: zp + sg * (w + u); U_ = [0, half * .12, half * .36, half * .66, half]
        side(s, [(X(f), arc(0), zp), (X(f), arc(0), Z(0)), (X(f), top(0), Z(0)), (X(f), top(0), zp)], inw, 1, .85)
        for i in range(n):
            a, b = U_[i], U_[i + 1]; side(s, [(X(f), arc(a), Z(a)), (X(f), arc(b), Z(b)), (X(f), top(b), Z(b)), (X(f), top(a), Z(a))], inw, (i + 1) % 6, .85)
            if sg < 0: side(s, [(X(f), arc(a), Z(a)), (X(f), arc(b), Z(b)), (X(f + dep), arc(b), Z(b)), (X(f + dep), arc(a), Z(a))], (0, -1, .6), 3, 1.0)
    spire(s, (X(f + .5), 14.3, zp), .85, 4.6, 1, ((0, 0, 1), inw))
    x = 15.5         # the far front
    side(s, [(X(x), -9, 0), (X(x), -9, -L), (X(x), 11, -L), (X(x), 11, 0)], inw, "dark"); side(s, [(X(x), 11, -.6), (X(x), 11, -L + .6), (X(x), 16.5, -L / 2)], inw, "dark")
    side(s, [(X(x - .1), 1.5, -2.9), (X(x - .1), 1.5, -5.1), (X(x - .1), 9.5, -5.1), (X(x - .1), 9.5, -2.9)], inw, "lancet", kind=5, uv=s.uvq("lancet"))
    if bell:
        y, z, x = 2.6, -2.5, X(7.9); s.lathe((x, y, z), [(0, 1.0), (.10, .98), (.30, .80), (.8, .64), (1.25, .52), (1.45, .34), (1.52, .02)], "bell", 12, kind=3); s.lathe((x, y - .22, z), [(0, .02), (.08, .16), (.22, .18), (.34, .05)], "brass2", 7, kind=3); s.chain(x, z, y + 1.5, 14, .09, kind=3)
        s.stone((X(8.75), 14.1, z), (1.15, .22, .22), "fd", "wood", .03, .8, kind=0); s.dusk = (9.5, 17.0)
    s.dusk = (9.5, 17.0)

def broken(s, g):
    """Above a wall with no roof left: the first stones of the fallen vault, and a jagged top that thins out."""
    r, y, n = 5.05, 7.95, 13
    for i in range(4):
        a = math.pi * (i + .5) / n; a = math.pi - a if g < 0 else a; c, d = math.cos(a), math.sin(a); M = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]); k = 1 - .13 * i
        s.stone((c * (r - .02), y + d * (r - .02), -1.0), (.48 * k, math.pi * r / n / 2 - .012, .52 * k), "fb" + "l", None, .06, M=M)
    Z, Y = [0, -.9, -1.0, -2.3, -2.5, -4.4, -5.6, -5.7, -7.1, -8], [1.5, 1.7, 1.1, .9, .35, .15, .5, 1.0, 1.35, 1.5]
    for i in range(9): side(s, [(g * 5.85, 12.1, Z[i]), (g * 5.85, 12.1, Z[i + 1]), (g * 5.85, 12.2 + Y[i + 1], Z[i + 1]), (g * 5.85, 12.2 + Y[i], Z[i])], (-g, 0, 0), i % 6, .7)

def arch(s, z=-1.0, r=5.05, y=7.95):
    n = 13
    for i in range(n):
        a = math.pi * (i + .5) / n; c, d = math.cos(a), math.sin(a); M = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]])
        s.stone((c * (r - .02), y + d * (r - .02), z), (.48, math.pi * r / n / 2 - .012, .52), "fbl", None, .06, M=M)

def vault(s):
    n = 10; r = 6.0; y = 7.6
    for i in range(n):
        for q in range(2):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; z0, z1 = -q * L / 2, -(q + 1) * L / 2
            s.face([(r * math.cos(b), y + r * math.sin(b), z0), (r * math.cos(b), y + r * math.sin(b), z1), (r * math.cos(a), y + r * math.sin(a), z1), (r * math.cos(a), y + r * math.sin(a), z0)][::-1], s.uvq((i + q * 2) % 6), 0, 0, .7)

def portal(s):
    """A gabled front across the hall with a great pointed doorway, where the nave meets the open air."""
    edge = lambda y: float(np.interp(y, [6.2, 12.6, 17.2], [11.4, 6.9, .9]))
    for r in range(15):
        y = .55 + r * 1.1; half = 4.75 if y < 5.4 else max(0, 4.75 * math.sqrt(max(0, 1 - ((y - 5.4) / 5.6) ** 2))); e = edge(y)
        for g in (-1, 1):
            x = half + rnd.uniform(0, .08)
            while x < e - .3:
                w = rnd.uniform(1.4, 2.5); w = e - x if e - x - w < .7 else w; s.stone((g * (x + w / 2), y, -.6), (w / 2 - .01, .54, .55), ("fb" if x < 7 else "f") + (("l" if g > 0 else "r") if x < half + .2 else "") + ("t" if x + w > e - .1 and y > 6 else ""), None, .06, rnd.uniform(.8, 1.0)); x += w
    for g in (-1, 1):
        for i in range(3): s.stone((g * 7.9, -1.1 - i * 2.2, -.6), (3.5, 1.09, .55), "f", None, .1, .75 - .15 * i)
        s.stone((g * 11.0, 7.6, -.5), (.62, 1.0, .62), "f" + ("r" if g < 0 else "l"), None, .1, .8); spire(s, (g * 11.0, 8.5, -.5), .72, 3.6); s.stone((g * 7.1, 13.3, -.5), (.5, .9, .6), "f" + ("r" if g < 0 else "l"), None, .1, .8); spire(s, (g * 7.1, 14.1, -.5), .58, 3.0)
        s.stone((g * 5.1, 1.2, .15), (.42, 1.25, .42), "flrt", None, .08); s.lathe((g * 5.0, 2.46, .15), [(0, .42), (.06, .38), (.1, .05)], "wax", 8, glow=.30); s.candle(g * 5.0, 2.5, .22, .7, .17)
    spire(s, (0, 16.4, -.5), .7, 3.6); s.dusk = (10.5, 18.5)


def apse(s):
    """The boss's round floor over the drop, under a burning window."""
    for ring, (r0, r1, n) in enumerate(((0, 2.2, 8), (2.2, 4.6, 14), (4.6, 7.2, 20), (7.2, 10.0, 28))):
        for i in range(n):
            a, b = T * i / n, T * (i + 1) / n; g = .012; sh = rnd.uniform(.85, 1.1); y = rnd.uniform(-.03, .02); sub = 2 if n < 20 else 1
            for q in range(sub):
                a0, b0 = a + (b - a) * q / sub, a + (b - a) * (q + 1) / sub; P = [(r0 + g, a0), (r1 - g, a0), (r1 - g, b0), (r0 + g, b0)]
                u = s.uvq(int(rnd.integers(6)) if q == 0 else 1); s.face([(math.sin(t) * r, y, -19 + math.cos(t) * r) for r, t in P], [u[0], u[1], u[2], u[3]], 0, 0, sh, [(0, 1, 0)] * 4)
    s.face([(math.sin(T * i / 20) * 9.9, -.1, -19 + math.cos(T * i / 20) * 9.9) for i in range(20)], [s.uvq("dark")[0]] * 20)
    for i in range(28):
        a = T * (i + .5) / 28
        if math.cos(a) > .86: continue
        M = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); c = np.array([math.sin(a) * 10.1, 0, -19 + math.cos(a) * 10.1]); h = rnd.uniform(.2, .45) if i % 3 else 1.0
        s.stone(c + (0, h / 2 - .05, 0), (1.1, h / 2, .28), "fbtlr", None, .07, M=M); s.stone(c + (0, -1.6, 0), (1.12, 1.5, .3), "f", None, .08, .7, M=M)
        if i % 3 == 0 and i % 2 == 0: s.lathe(c + (0, h - .05, 0), [(0, .42), (.06, .38), (.1, .05)], "wax", 8, glow=.30); s.candle(c[0], h, c[2], .8, .19)
    floorpart = H(); st = rnd.integers(1)
    for r in range(10):       # the walk in
        x = -W
        while x < W - .2:
            w = rnd.uniform(1.2, 2.1); w = W - x if W - x - w < .8 else w; s.stone((x + w / 2, -.21, -(r + .5)), (w / 2 - .012, .2, .488), "t", None, .05); x += w
    for g in (-1, 1):
        for i in range(8): s.stone((g * 4.3, .14, -(i + .5) * 1.05), (.24, .2, .48), "fbtlr", None, .07)
        for k, z in enumerate((-12, -21, -30)):
            X0 = g * (12.5 - k * 1.2)
            for i in range(9): s.stone((X0, -4 + i * 2.5, z), (1.15, 1.22, 1.15), "f" + ("l" if g > 0 else "r"), None, .12, .9)
            s.stone((X0, 18.6, z), (1.6, .5, 1.6), "fd" + ("l" if g > 0 else "r"), 2, .12); s.lantern(X0 - g * 1.9, 9.0, z, 2.2); s.stone((X0 - g * 1.4, 9.05, z), (.7, .10, .10), "fbtd", "iron", .02, .9, kind=1)
    for r in range(17):     # back wall round the window
        y = -5 + r * 2.0
        for i in range(9):
            x = -13.5 + i * 3 + (1.5 if r % 2 else 0)
            if math.hypot(x, y - 12.5) < 6.4: continue
            s.stone((x, y, -34), (1.48, .98, .5), "f", None, .1, rnd.uniform(.7, .9))
    n = 32
    for i in range(n): a, b = T * i / n, T * (i + 1) / n; x0, y0, x1, y1 = where["rose"]; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; s.face([(0, 12.5, -33.4), (6.6 * math.cos(a), 12.5 + 6.6 * math.sin(a), -33.4), (6.6 * math.cos(b), 12.5 + 6.6 * math.sin(b), -33.4)], [(cx, cy), (cx + rx * math.cos(a), cy - ry * math.sin(a)), (cx + rx * math.cos(b), cy - ry * math.sin(b))], 5, 1.0)
    for i in range(24): a = T * (i + .5) / 24; c, d = math.cos(a), math.sin(a); s.stone((c * 7.0, 12.5 + d * 7.0, -33.3), (.55, 7.0 * math.pi / 24 - .02, .5), "fbl", None, .1, M=np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]))


# ---- the bell tower on the home screen: a base, floors that stack, a ruined end and the finished top
def turned(q): a = q * T / 4; return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])


def tower_wall(s, y0, rows, rh, w, window=True, door=False, broken=None):
    """Four sides of dressed stone round a square of half width w."""
    for q in range(4):
        M = turned(q); P = lambda x, y, z: M @ np.array([x, y, z], float)
        for r in range(rows):
            y = y0 + (r + .5) * rh; n = 4; off = .5 if r % 2 else 0
            for i in range(n + (r % 2)):
                a, b = max(-w, -w + (i - off) * 2 * w / n), min(w, -w + (i + 1 - off) * 2 * w / n); x = (a + b) / 2
                if b - a < .2 or (broken and y - y0 > broken(q, x)): continue
                if window and abs(x) < .62 and .12 * rows * rh < y - y0 < .86 * rows * rh: continue
                if door and q == 0 and abs(x) < 1.0 and y - y0 < 2.4: continue
                s.stone(P(x, y, w), ((b - a) / 2 - .012, rh / 2 - .012, .24), "ftlr" if broken else "f", None, .05, rnd.uniform(.72, 1.0), M=M)
        if window and not (broken and broken(q, 0) < rows * rh):
            h0, h1 = y0 + .16 * rows * rh, y0 + .86 * rows * rh; s.face([P(-.55, h0, w - .05), P(.55, h0, w - .05), P(.55, h1, w - .05), P(-.55, h1, w - .05)], s.uvq("lancet"), 5, 1.0)
            for x in (-.66, .66): s.stone(P(x, (h0 + h1) / 2, w + .14), (.11, (h1 - h0) / 2, .16), "flr", 1, .04, M=M)
            s.stone(P(0, h0 - .1, w + .18), (.85, .09, .24), "ftlrd", 2, .04, M=M); s.stone(P(0, h1 + .08, w + .16), (.80, .11, .20), "ftlrd", 4, .04, M=M)
        for r in range(int(rows * rh / .8)):        # corner buttress
            y = y0 + (r + .5) * .8
            if broken and y - y0 > broken(q, w): continue
            s.stone(P(w, y, w), (.42 - .02 * (r % 2), .39, .42), "flrtb", None, .06, M=M)


def tower_floor(s):
    H_ = 3.2; tower_wall(s, 0, 4, .7, 2.3)
    for q in range(4):
        M = turned(q); P = lambda x, y, z: M @ np.array([x, y, z], float)
        s.stone(P(0, 2.98, 2.42), (2.75, .20, .36), "ftd", 2, .06, M=M, sub=3); s.stone(P(2.3, 2.98, 2.3), (.58, .24, .58), "flrtbd", 4, .06, M=M)
        s.stone(P(2.75, 2.70, 2.75), (.07, .07, .55), "flrtd", "iron", .02, .9, kind=1, M=M @ turned(.5)); c = P(3.05, 2.70, 3.05); s.lantern(*c, .85)


def tower_base(s):
    for i, (r, y) in enumerate(((5.6, .14), (4.8, .42), (4.1, .70))):
        for q in range(4):
            M = turned(q)
            for k in range(5): s.stone(M @ np.array([-r + (k + .5) * 2 * r / 5, y, r - .5]), (r / 5 - .015, .16, .52), "ft" + ("l" if k == 0 else "") + ("r" if k == 4 else ""), None, .05, M=M)
    for i in range(-9, 9):      # the square in front: worn paving that thins out into grass-dark ground
        for k in range(-5, 13):
            x, z = i * 2.2 + 1.1 + (.6 if k % 2 else 0), k * 1.5 + .75; r = math.hypot(x, z)
            if abs(x) < 4.6 and abs(z) < 4.6: continue
            if r < 17: s.stone((x, -.14 + rnd.uniform(-.03, .03), z), (1.08, .14, .73), "tf", None, .05, max(.35, 1.05 - r / 26))
    for k in range(20):         # and the road that leads back to where we stand
        for i in range(-5, 5):
            x, z = i * 2.6 + 1.3 + (.8 if k % 2 else 0), 17.6 + k * 1.6
            if math.hypot(x * 1.0, z) >= 17: s.stone((x, -.14 + rnd.uniform(-.03, .03), z), (1.28, .14, .78), "t", None, .05, max(.3, .62 - abs(x) / 40))
    tower_wall(s, .84, 5, .72, 2.9, window=False, door=True); z = 2.9
    s.face([(-.95, .86, z), (.95, .86, z), (.95, 3.1, z), (-.95, 3.1, z)], s.uvq("wood"), 1); s.stone((0, 3.28, z + .1), (1.4, .2, .4), "ftlrd", 4, .06)
    for x in (-1.12, 1.12): s.stone((x, 2.0, z + .1), (.17, 1.2, .34), "flrt", 1, .05)
    for q in range(4): M = turned(q); s.stone(M @ np.array([0, 4.55, 2.95]), (3.3, .22, .42), "ftd", 2, .06, M=M, sub=3)
    for x in (-3.6, 3.6):
        s.stone((x, 1.35, 3.9), (.42, .55, .42), "fblrt", None, .07); s.candle(x - .12, 1.9, 3.95, .7, .17); s.candle(x + .2, 1.9, 3.8, .42, .13)
    for x, z, h in ((-1.9, 4.9, .4), (1.7, 5.1, .55), (2.3, 4.8, .3), (-2.5, 5.2, .3)): s.candle(x, .30, z, h, .12)


def tower_ruin(s):
    """Where the building stopped: broken courses, poles and a hoist with a small bell."""
    e = [np.random.default_rng(q + 3).uniform(.2, 2.6, 7) for q in range(4)]; tower_wall(s, 0, 4, .7, 2.3, window=False, broken=lambda q, x: float(np.interp(x, np.linspace(-2.3, 2.3, 7), e[q])))
    for q in range(4):
        M = turned(q); P = lambda x, y, z: M @ np.array([x, y, z], float)
        for x in (-2.9, 0.4): s.stone(P(x, 1.5, 3.15), (.07, 2.3, .07), "flrb", "wood", .02, .9, kind=1, M=M)
        for y in (.9, 2.6): s.stone(P(-.2, y, 3.15), (3.4, .06, .06), "ftdb", "wood", .02, .9, kind=1, M=M)
        s.stone(P(-1.2, 1.0, 2.95), (1.7, .04, .30), "ftdb", "wood", .02, .8, kind=1, M=M)
    s.stone((1.6, 3.6, 1.6), (.12, 2.6, .12), "fblr", "wood", .02, .9, kind=1); s.stone((2.6, 6.0, 1.6), (2.0, .10, .10), "fbtdlr", "wood", .02, .9, kind=1); s.chain(4.3, 1.6, 3.7, 6.0, .06); s.lathe((4.3, 2.7, 1.6), [(0, .62), (.06, .60), (.3, .46), (.7, .34), (.9, .2), (1.0, .02)], "bell", 10)
    s.lantern(4.3 - 1.6, 5.9, 1.6, .9)


def tower_top(s):
    for q in range(4):
        M = turned(q); P = lambda x, y, z: M @ np.array([x, y, z], float)
        for r in range(5): s.stone(P(2.15, .45 + r * .86, 2.15), (.46, .42, .46), "flrb", None, .06, M=M)
        s.stone(P(0, 4.5, 2.3), (2.9, .30, .45), "ftdb", 2, .06, M=M, sub=3); s.stone(P(0, .30, 2.35), (2.1, .28, .14), "ftb", 3, .05, M=M, sub=2)
        n = 5
        for r in range(n):       # steep roof in courses
            a, b = 2.95 * (1 - r / n), 2.95 * (1 - (r + 1) / n); y, y2 = 4.8 + r * .95, 4.8 + (r + 1) * .95; s.face([P(-a, y, a), P(a, y, a), P(b, y2 + .06, b), P(-b, y2 + .06, b)], s.uvq(r % 6), 0, 0, .55 + .1 * (r % 2))
    s.lathe((0, .95, 0), [(0, 1.62), (.14, 1.58), (.5, 1.28), (1.3, 1.02), (2.0, .84), (2.4, .55), (2.55, .03)], "bell", 16, kind=3); s.lathe((0, .55, 0), [(0, .02), (.12, .26), (.36, .30), (.6, .06)], "brass2", 8, kind=3); s.chain(0, 0, 3.5, 4.6, .08)
    s.lathe((0, 9.5, 0), [(0, .10), (.3, .22), (.6, .10), (1.3, .02)], "brass", 8); s.lantern(0, 4.5, 2.0, .7); s.lamps.append((0, 3.0, 0, 3.4))


# ---- what each keeper wears, in the hero's own space (2 m tall, looks toward +z, bell on the back), and what monsters drop
# ---- what each keeper wears, seen from behind and a little above. x > 0 is the side away from the gun, z < 0 is behind.
def along(a, b, c=None):
    """Turns y into the way from a to b."""
    d = np.array(b, float) - np.array(a, float); l = np.linalg.norm(d); d /= l; k = np.array([0, 0, 1.0]) if abs(d[2]) < .9 else np.array([1.0, 0, 0]); u = np.cross(d, k); u /= np.linalg.norm(u); return np.stack([u, d, np.cross(u, d)], 1), l
def tube(s, a, b, prof, name, seg=10, **k):
    """Turned along the line a to b. prof = [(0..1, radius)]"""
    M, l = along(a, b); i = len(s.V); s.lathe((0, 0, 0), [(q * l, r) for q, r in prof], name, seg, **k); place(s, i, M, a)
def place(s, i, M, c):
    for q in range(i, len(s.V)): s.V[q] = M @ s.V[q] + np.array(c, float); s.N[q] = M @ s.N[q]
def snug(s, i, k, c=(0, 1.35, -.6), up=0.0, back=0.0):
    """Draws the load in towards his back, so boots, arms and gun stay in sight."""
    c = np.array(c, float); place(s, i, np.eye(3) * k, c * (1 - k) + np.array([0, up, back]))
def bar(s, a, b, w, d=None, name="wood", shade=1.0, bev=.012):
    M, l = along(a, b); s.stone((np.array(a, float) + np.array(b, float)) / 2, (w, l / 2, d or w), "fbtdlr", name, bev, shade, M=M, kind=1)
def hoop(s, c, R, r, w, name, seg=18, M=np.eye(3)):
    """A wheel rim round z: R middle, r half its thickness, w half its width."""
    i = len(s.V); s.lathe((0, 0, 0), [(-w * 1.001, R - r), (-w * .6, R + r), (w * .6, R + r), (w, R - r), (w * .6, R - r * 1.6), (-w * .6, R - r * 1.6), (-w, R - r)], name, seg, spread=w * 2); X = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); place(s, i, M @ X, c)
def pipe(s, a, b, r, pat="", seg=10, flare=1.0):
    tube(s, a, b, [(0, r * .82), (.08, r), (1, r)], "pipe" + pat, seg); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
    tube(s, b - d * r * .25, b + d * r * .62, [(0, r), (.12, r * 1.24 * flare), (.85, r * 1.28 * flare), (1, r * 1.12 * flare)], "cap" + pat, seg); tube(s, b + d * r * .54, b + d * r * .56, [(0, r * 1.14 * flare), (1, .004)], "dark", seg)


def gear_grinder(s):
    """A street organ on his back: carved front, three fat pipes, and a great crank wheel out to the side."""
    s.stone((0, 1.02, -.86), (.60, .44, .30), "tlrd", "wood", .05, 1, kind=1); u = s.uvq("organ"); z = -1.17
    s.face([(.60, .58, z), (-.60, .58, z), (-.60, 1.46, z), (.60, 1.46, z)], u, 1)
    bar(s, (-.68, .56, -.87), (.68, .56, -.87), .07, .36, "brass"); bar(s, (-.66, 1.48, -.87), (.66, 1.48, -.87), .055, .35, "brass")
    for x in (-.52, .52): tube(s, (x, .50, -1.0), (x, .36, -1.0), [(0, .09), (.5, .10), (1, .03)], "brass", 8)
    for x, h, r in ((-.37, .30, .15), (0, .56, .19), (.37, .40, .16)): pipe(s, (x, 1.44, -.84), (x, 1.58 + h, -.84), r)
    M = np.array([[math.cos(.42), 0, math.sin(.42)], [0, 1, 0], [-math.sin(.42), 0, math.cos(.42)]]); c = np.array([1.02, 1.02, -.92]); W_ = lambda x, y, zz: c + M @ np.array([x, y, zz])
    bar(s, (.55, 1.02, -.80), W_(0, 0, .02), .055, name="iron"); hoop(s, c, .46, .055, .06, "brass", 20, M)
    for i in range(3): a = math.pi * i / 3 + .3; bar(s, W_(-.43 * math.cos(a), -.43 * math.sin(a), 0), W_(.43 * math.cos(a), .43 * math.sin(a), 0), .038, name="brass")
    tube(s, W_(0, 0, .10), W_(0, 0, -.13), [(0, .10), (.6, .13), (1, .05)], "brass", 10); h = (.46 * math.cos(.95), .46 * math.sin(.95)); tube(s, W_(*h, 0), W_(*h, -.34), [(0, .035), (.25, .035), (.35, .075), (.8, .10), (1, .03)], "wood", 8)
    snug(s, 0, .80, up=.02)


def gear_cantor(s):
    """A peacock fan of tall green organ pipes, a wide ruff and a crown of candles."""
    s.lathe((0, 1.50, -.02), [(0, .30), (.05, .50), (.09, .52), (.13, .34)], "cloth", 14, kind=1); s.lathe((0, 1.92, -.02), [(0, .29), (.06, .31), (.12, .28), (.13, .10)], "brass", 12)
    for i in range(5): a = T * i / 5; s.candle(.22 * math.sin(a), 2.02, -.02 + .22 * math.cos(a), .26 if i % 2 else .34, .06)
    i0 = len(s.V); o = np.array([0, .74, -1.02])
    for i, (a, l, r) in enumerate(((-50, 1.02, .10), (-29, 1.38, .115), (-9.5, 1.62, .13), (10.5, 1.70, .13), (30, 1.46, .115), (51, 1.12, .10))):
        d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0]); zz = np.array([0, 0, -.05 * (i % 2)]); pipe(s, o + d * .34 + zz, o + d * l + zz, r, "2", 9)
    for r, zz, w in ((.62, -1.16, .05), (.98, -1.18, .04)):       # two brass bands hold the fan together
        P_ = [o + np.array([r * math.sin(q), r * math.cos(q), zz - o[2]]) for q in np.radians(np.linspace(-57, 57, 6))]
        for a, b in zip(P_, P_[1:]): bar(s, a, b, w, .03, "brass")
    tube(s, (0, .78, -.62), (0, .78, -1.26), [(0, .27), (.75, .27), (.88, .24), (.9, .19), (1, .17)], "cap", 14); tube(s, (0, .78, -1.2), (0, .78, -1.36), [(0, .20), (.5, .17), (1, .02)], "brass", 12)
    snug(s, i0, .78, up=.03)


def gear_sexton(s):
    """A coffin lid with a brass cross, a spade and a pick crossed behind it, a lantern swinging from the spade, a wide black hat."""
    s.lathe((0, 1.86, -.02), [(0, .49), (.03, .51), (.06, .33), (.10, .29), (.31, .25), (.34, .22), (.35, .02)], "dark", 14); s.lathe((0, 1.93, -.02), [(0, .325), (.07, .315)], "brass", 14)
    i0 = len(s.V); O = [(-.27, .42), (.27, .42), (.50, 1.52), (.27, 1.96), (-.27, 1.96), (-.50, 1.52)]; zb, zf = -1.16, -.98; x0, y0, x1, y1 = where["coffin"]
    U = lambda x, y: (x0 + (x1 - x0) * (.5 - x / 1.0), y1 - (y1 - y0) * (y - .42) / 1.54)
    q = [(x * .90, 1.18 + (y - 1.18) * .93, zb - .05) for x, y in O][::-1]; s.face(q, [U(x, y) for x, y, _ in q], 1)
    for (ax, ay), (bx, by) in zip(O, O[1:] + O[:1]):
        k = lambda x, y, m, z: (x * m, 1.18 + (y - 1.18) * (1 - (1 - m) * .7), z); s.face([k(bx, by, 1, zb), k(ax, ay, 1, zb), k(ax, ay, .90, zb - .05), k(bx, by, .90, zb - .05)], s.uvq("brass"), 1); s.face([(ax, ay, zb), (bx, by, zb), (bx, by, zf), (ax, ay, zf)], s.uvq("wood"), 1)
    a, b = np.array([-.62, .52, -.92]), np.array([.72, 2.06, -.92]); d = (b - a) / np.linalg.norm(b - a); bar(s, a, b, .042); M, _ = along(a, b)
    s.stone(b + d * .20, (.19, .24, .035), "fbtdlr", 1, .03, 1, M=M, kind=1); s.stone(b + d * .48, (.12, .07, .03), "fbtdlr", 1, .03, 1, M=M, kind=1); bar(s, a - M[:, 0] * .15, a + M[:, 0] * .15, .04)
    a, b = np.array([.62, .52, -.86]), np.array([-.70, 2.16, -.86]); d = (b - a) / np.linalg.norm(b - a); bar(s, a, b, .042); M, _ = along(a, b); e = b - d * .06
    for g in (-1, 1): tube(s, e, e + M[:, 0] * g * .46 - d * .13, [(0, .075), (.5, .06), (1, .012)], 1, 6)
    s.chain(.80, -1.0, 1.60, 1.98, .035); i = len(s.V); s.lantern(0, 0, 0, .62); s.lamps.clear(); place(s, i, np.eye(3), (.80, 1.64, -1.0))
    snug(s, i0, .80, up=.04)


def gear_glazier(s):
    """The glass he carries to the windows: a tall pointed pane between two lower ones, in a wooden rack."""
    s.lathe((0, 1.97, -.02), [(0, .33), (.03, .35), (.10, .30), (.13, .28)], "brass", 12)
    i0 = len(s.V); z = -1.10
    def pane(name, P, bend, c, frame=.045):
        """P = corners seen from the front, left foot first. bend turns the pane round the upright at x = c."""
        M = np.array([[math.cos(bend), 0, math.sin(bend)], [0, 1, 0], [-math.sin(bend), 0, math.cos(bend)]]); at = lambda x, y, d=0.0: np.array([c, 0, z]) + M @ np.array([x - c, y, d]); xs, ys = [p[0] for p in P], [p[1] for p in P]; x0, y0, x1, y1 = where[name]
        U = lambda x, y: (x0 + (x1 - x0) * (x - min(xs)) / (max(xs) - min(xs)), y1 - (y1 - y0) * (y - min(ys)) / (max(ys) - min(ys))); s.face([at(x, y) for x, y in P], [U(x, y) for x, y in P], 1); s.face([at(x, y) for x, y in P[::-1]], [U(x, y) for x, y in P[::-1]], 1)
        for a, b in zip(P, P[1:] + P[:1]): bar(s, at(*a), at(*b), frame, .05, "wood", 1.0)
    pane("pane1", [(-.33, .62), (.33, .62), (.33, 1.86), (.22, 2.22), (0, 2.52), (-.22, 2.22), (-.33, 1.86)], 0, 0, .05)
    pane("pane2", [(.40, .70), (.92, .70), (.92, 1.66), (.66, 1.98), (.40, 1.66)], .50, .38)
    pane("pane3", [(-.86, .70), (-.40, .70), (-.40, 1.52), (-.63, 1.80), (-.86, 1.52)], -.50, -.38)
    bar(s, (-.80, .60, -.98), (.84, .60, -.98), .07, .16); bar(s, (-.36, 1.30, -1.16), (.36, 1.30, -1.16), .035, .03, "brass")
    for x in (-.30, .30): bar(s, (x, .60, -.92), (x, 1.72, -.62), .05); s.lathe((x, 1.30, -1.20), [(0, .03), (.03, .055), (.06, .03)], "brass", 6)
    snug(s, i0, .78, up=.04)


def drop_gem(s): s.lathe((0, -.34, 0), [(0, .02), (.36, .30), (.50, .24), (.56, .02)], "brass", 6)
def drop_seal(s):      # a wax seal with a bell pressed into it
    M = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); n = 14
    for sg in (1, -1):
        for i in range(n):
            a, b = T * i / n, T * (i + 1) / n; r = lambda k: .34 + .035 * math.sin(k * 5 * T / n * 3 + 1); p = lambda t, k, rr, z: (rr * math.cos(t), rr * math.sin(t), z * sg); f = [p(a, i, r(i % n), .02), p(b, i + 1, r((i + 1) % n), .02), p(b, i, .24, .09), p(a, i, .24, .09)]; g = [p(a, i, .24, .09), p(b, i, .24, .09), p(b, i, .21, .05), p(a, i, .21, .05)]; c = [(0, 0, .05 * sg), p(a, i, .21, .05), p(b, i, .21, .05)]
            for q in (f, g, c): s.face(q if sg > 0 else q[::-1], s.uvq("brass")[:len(q)])
        bell = [(-.13, -.10), (.13, -.10), (.09, -.04), (.07, .08), (0, .14), (-.07, .08), (-.09, -.04)]; q = [(x, y, .085 * sg) for x, y in bell]; s.face(q if sg > 0 else q[::-1], [s.uvq("brass")[0]] * 7)
def drop_ember(s): s.lathe((0, -.36, 0), [(0, .03), (.10, .20), (.26, .25), (.44, .16), (.62, .07), (.78, .01)], "brass", 9); s.lathe((.10, -.30, .02), [(0, .03), (.10, .12), (.28, .10), (.44, .01)], "brass", 7)


if __name__ == "__main__":
    atlas(); only = sys.argv[2:]
    def make(name, fn, **k):
        if only and name not in only: return
        s = H(); fn(s); s.write(name, **k)
    OPEN = [((x, 9, z), 1.1) for x in (-14, 14) for z in (0, -8)]
    WM = lambda g: (g * 6.0, 5.0, -4.0); OM = lambda g: (g * 12, 9, -4)
    make("nave", lambda s: (floor(s), wallside(s, -1), wallside(s, 1), arch(s), vault(s)), moon=[(*WM(-1)[:1], 5, -4.0, .9), (6, 5, -4, .9)] and [((-5.8, 5, -4), .9), ((5.8, 5, -4), .9)])
    make("bridge", lambda s: (floor(s, ragged=(1, 1)), openside(s, -1), openside(s, 1), abyss(s, -1, True), abyss(s, 1, False)), moon=OPEN)
    make("fork", lambda s: (floor(s, gap=True, ragged=(1, 1)), openside(s, -1), openside(s, 1), abyss(s, -1, False), abyss(s, 1, True)), moon=OPEN)
    make("navefork", lambda s: (floor(s, gap=True), wallside(s, -1), wallside(s, 1), arch(s), vault(s)), moon=[((-5.8, 5, -4), .9), ((5.8, 5, -4), .9)])
    make("gallery", lambda s: (floor(s, ragged=(0, 1)), wallside(s, -1), openside(s, 1), abyss(s, 1, True), broken(s, -1)), moon=[((-5.8, 5, -4), .7), ((14, 9, 0), 1.2), ((14, 9, -8), 1.2)])
    make("portal", portal, period=False, moon=[((0, 9, 14), 2.0)])
    make("apse", apse, period=False, moon=[((0, 12.5, -31), 3.2), ((-14, 12, -10), 1.6), ((14, 12, -10), 1.6)])
    N4 = [((9, 12, 9), 2.4)]
    make("tower_floor", tower_floor, period=False, moon=N4)
    make("tower_base", tower_base, period=False, moon=[((9, 14, 9), 3.0)])
    make("tower_ruin", tower_ruin, period=False, moon=N4)
    make("tower_top", tower_top, period=False, moon=N4)
    for g in ("grinder", "cantor", "sexton", "glazier"): make("gear_" + g, globals()["gear_" + g], period=False, moon=[((2, 4, 3), 1.2)])
    for g in ("gem", "seal", "ember"): make("drop_" + g, globals()["drop_" + g], period=False)
