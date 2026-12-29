"""Builds the six halls, each from its own sheet: python3 tools/sculpt/halls.py <folder with the sheets> [crypt choir orangery vault treasury belfry] [piece]
Same bricks, light baking and file format as hall.py. Output: game/models/hall_<hall>_<piece>.bin, game/textures/hall_<hall>.png"""
import sys, math, os
ARGS = sys.argv[1:]; sys.argv = sys.argv[:2]
import hall as B
from hall import np, Image, nd, H, where, T, L, W, side
rnd = np.random.default_rng(11); TS = 1024; DIR = B.DIR; ROOT = B.ROOT
SHEET = dict(crypt="10-ember-crypt", choir="16-drowned-choir", orangery="20-thorn-orangery", vault="25-frost-vault", treasury="33-gilded-treasury", belfry="29-belfry")
# stone: the color of plain blocks. bowl, flame: where the fire basket is painted. floor: how much of the painted floor color stays
LOOK = dict(
    crypt=dict(stone=(1.10, .88, .88), bowl=(44, 480, 174, 557), flame=(75, 412, 148, 485), vy=595, glass=[(255, 170, 60), (255, 120, 40), (255, 210, 120), (200, 60, 50), (90, 110, 220), (255, 190, 80)], stay=.5),
    choir=dict(stone=(.62, 1.08, .92), bowl=(44, 475, 174, 555), flame=(78, 408, 145, 480), vy=600, glass=[(60, 220, 180), (30, 150, 140), (120, 255, 210), (20, 90, 110), (180, 255, 200)], stay=.62),
    orangery=dict(stone=(1.22, .86, .80), bowl=(44, 478, 173, 554), flame=(66, 410, 157, 482), vy=600, glass=[(190, 120, 255), (150, 90, 230), (230, 150, 255), (255, 120, 200), (110, 80, 200)], stay=.7),
    vault=dict(stone=(.80, .98, 1.28), bowl=(47, 464, 182, 536), flame=(84, 415, 153, 468), vy=600, glass=[(150, 210, 255), (90, 160, 240), (220, 245, 255), (60, 110, 210), (190, 230, 255)], stay=.6),
    treasury=dict(stone=(1.24, .86, .58), bowl=(50, 449, 167, 514), flame=(74, 376, 145, 452), vy=610, glass=[(255, 200, 70), (255, 160, 40), (255, 230, 140), (200, 110, 30), (255, 190, 90)], stay=.6),
    belfry=dict(stone=(.96, .97, 1.04), bowl=(50, 480, 162, 550), flame=(84, 432, 130, 492), vy=610, glass=[(230, 235, 255), (160, 170, 200), (255, 250, 235), (110, 120, 150), (255, 225, 170)], stay=.5))
# painted slabs in the flattened picture of the floor (640 x 640)
SLABS = dict(crypt=[(165, 46, 454, 154), (226, 158, 554, 262), (94, 266, 388, 366), (184, 370, 490, 462), (116, 466, 537, 544), (392, 266, 622, 366)],
             choir=[(105, 60, 465, 166), (226, 175, 558, 270), (98, 278, 394, 370), (188, 376, 492, 466), (116, 470, 530, 543), (402, 278, 620, 370)],
             orangery=[(162, 46, 452, 150), (228, 158, 556, 260), (94, 268, 388, 364), (182, 372, 488, 462), (110, 466, 536, 544), (0, 160, 222, 262)],
             vault=[(186, 98, 464, 198), (240, 206, 560, 300), (106, 308, 392, 396), (188, 402, 490, 492), (116, 496, 540, 572), (396, 308, 628, 396)],
             treasury=[(162, 46, 442, 154), (224, 164, 552, 262), (90, 272, 388, 368), (180, 376, 492, 466), (112, 472, 538, 544), (396, 272, 624, 368)],
             belfry=[(4, 178, 636, 334), (4, 346, 636, 472), (4, 484, 636, 578), (4, 178, 636, 334), (4, 346, 636, 472), (4, 484, 636, 578)])


def flat_floor(im, vy):
    """The painted floor seen from straight above."""
    vx, y0, y1, hw = 512, 940, 1530, 500; k = (y0 - vy) / (y1 - vy); src = [(vx - hw * k, y0), (vx + hw * k, y0), (vx + hw, y1), (vx - hw, y1)]; A, b = [], []
    for (X, Y), (x, y) in zip([(0, 0), (640, 0), (640, 640), (0, 640)], src): A += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; b += [x, y]
    return im.transform((640, 640), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(A, float), np.array(b, float))), Image.BICUBIC)


def atlas(name):
    look = LOOK[name]; A = np.zeros((TS, TS, 4), np.float32); A[..., :3] = 110; A[..., 3] = 255; where.clear()
    crypt, key, gear, own = (Image.open(f"{DIR}/{n}.png").convert("RGB") for n in ("10-ember-crypt", "01-key-scene", "03-hero-gear", SHEET[name]))
    tint = np.array(look["stone"])
    def put(n, img, at, glow=None, pad=2):
        a = np.asarray(img).astype(np.float32)[..., :3]; h, w = a.shape[:2]; al = np.full((h, w), 255.0) if glow is None else 255 - 250 * np.clip(glow(a), 0, 1)
        A[at[1]:at[1] + h, at[0]:at[0] + w, :3] = a; A[at[1]:at[1] + h, at[0]:at[0] + w, 3] = al; where[n] = ((at[0] + pad) / TS, (at[1] + pad) / TS, (at[0] + w - pad) / TS, (at[1] + h - pad) / TS)
    def quad(im, q, size): return im.transform(size, Image.QUAD, [v for p in (q[0], q[3], q[2], q[1]) for v in p], Image.BICUBIC)
    def R(x0, y0, x1, y1): return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    slabs = [((292, 1230), (746, 1230), (788, 1341), (256, 1341)), ((360, 1342), (708, 1342), (743, 1448), (331, 1448)), ((386, 1135), (669, 1135), (695, 1229), (367, 1229)),
             ((336, 1062), (567, 1062), (571, 1135), (311, 1135)), ((166, 1136), (381, 1136), (363, 1229), (130, 1229)), ((673, 1136), (874, 1136), (908, 1229), (693, 1229))]
    for i, q in enumerate(slabs):       # plain blocks for the walls
        g = np.asarray(quad(crypt, q, (256, 128))).astype(np.float32).mean(2); d = 1 + (g / nd.gaussian_filter(g, 34, mode="nearest") - 1) * 1.25
        put(i, np.clip(d[..., None] * 146 * tint * (.95 + .02 * i), 0, 255), (i % 4 * 256, i // 4 * 128), pad=3)
    put("candle", quad(key, R(48, 508, 112, 556), (92, 128)), (512, 128)); put("wax", quad(key, R(62, 1268, 112, 1296), (160, 64)), (608, 128))
    f = look["flame"]; put("flame", quad(own, R(*f), (92, 128)), (768, 128), glow=lambda a: np.clip((a.max(2) - (168 if name != "belfry" else 150)) / 34, 0, 1) * np.clip((np.abs(np.linspace(-1, 1, 92))[None] < .92) * 1.0, 0, 1))
    put("cflame", quad(key, R(62, 442, 98, 502), (92, 128)), (912, 128), glow=lambda a: np.clip((a[..., 1] - 118) / 30, 0, 1))
    metal = quad(own, R(*look["bowl"]), (256, 128)); put("bowl", metal, (512, 384), glow=lambda a: np.clip((a.max(2) - 205) / 30, 0, 1) * (np.linspace(0, 1, 128)[:, None] > .28))
    iron = np.asarray(quad(crypt, R(68, 332, 112, 350), (96, 40))).astype(np.float32); put("iron", np.clip(iron.mean(2, keepdims=True) * 1.15 * (tint * .5 + .5), 0, 255), (608, 200))
    flat = flat_floor(own, look["vy"]); flat.save(f"/tmp/flat_{name}.png")
    for i, b in enumerate(SLABS[name]):      # the painted floor itself, its streaks of light taken half out
        a = np.asarray(flat.crop(b).resize((256, 128), Image.LANCZOS)).astype(np.float32); soft = nd.gaussian_filter(a, (30, 18, 0), mode="nearest"); g = soft.mean((0, 1), keepdims=True)
        a = a / np.maximum(soft, 12) * (soft * .35 + g * .65); m = a.mean(2, keepdims=True); k = 158 / max(1.0, m.mean()); a = (a * look["stay"] + m * (1 - look["stay"])) * k; put(f"f{i}", np.clip(a, 0, 255), (i % 4 * 256, 256 + i // 4 * 128), pad=3)
    put("dark", np.full((32, 32, 3), 22.), (864, 200)); w = np.asarray(quad(Image.open(f"{DIR}/08-doorman.png").convert("RGB"), R(120, 460, 440, 640), (256, 160))).astype(np.float32); put("wood", np.clip(w * 1.1, 0, 255), (768, 384 + 0))
    def grain(h, w, seed, c0, c1, sx=2, sy=2, k=1.0):
        g = nd.gaussian_filter(np.random.default_rng(seed).normal(size=(h, w)), (sy, sx), mode="wrap"); g = (g - g.min()) / (g.max() - g.min()); g = np.clip((g - .5) * 1.7 * k + .5, 0, 1)[..., None]; return np.array(c0) * (1 - g) + np.array(c1) * g
    yy, xx = np.mgrid[0:128, 0:128] / 127.0
    put("leaf", grain(128, 128, 1, (74, 110, 30), (150, 178, 58), 3, 9) * (1.12 - .55 * np.exp(-((xx - .5) / .05) ** 2) * .7)[..., None] * (.75 + .5 * yy)[..., None], (344, 560)); put("petal", grain(128, 128, 2, (150, 34, 200), (222, 96, 255), 8, 3) * (.65 + .5 * yy)[..., None], (472, 560)); put("vine", grain(128, 128, 3, (54, 74, 22), (132, 146, 58), 12, 3), (600, 560)); put("snow", grain(128, 128, 4, (176, 208, 246), (250, 253, 255), 9, 9), (728, 560))
    put("ice", grain(128, 128, 5, (96, 170, 246), (222, 244, 255), 5, 16) * (1.1 - .35 * yy)[..., None], (856, 560)); g = grain(128, 128, 6, (210, 120, 18), (255, 206, 84), 10, 10); put("gold", g * (1.15 - .5 * yy)[..., None], (344, 688))
    coins = np.asarray(Image.open(f"{DIR}/{SHEET['treasury']}.png").convert("RGB").crop((4, 868, 84, 988)).resize((128, 192), Image.LANCZOS)).astype(np.float32); put("coins", np.clip(coins * 1.05, 0, 255), (472, 688))
    r_ = np.hypot(xx - .5, yy - .5) * 2; put("coin", np.clip(np.array([255, 196, 70]) * (.62 + .42 * (np.abs(r_ - .72) > .09) + .18 * (yy < .45))[..., None], 0, 255), (600, 688))
    rope = np.asarray(Image.open(f"{DIR}/{SHEET['belfry']}.png").convert("RGB").crop((126, 470, 148, 600)).resize((64, 256), Image.LANCZOS)).astype(np.float32); put("rope", np.clip(rope * 1.25, 0, 255), (728, 688))
    bell = quad(Image.open(f"{DIR}/{SHEET['belfry']}.png").convert("RGB"), ((455, 184), (575, 184), (630, 346), (400, 346)), (192, 192)); put("bell", bell, (792, 688)); put("brass2", quad(gear, R(1025, 720, 1190, 850), (32, 32)), (900, 200)); put("brass", quad(gear, R(480, 118, 640, 150), (128, 32)), (704, 200))
    steel = np.asarray(flat_floor(Image.open(f"{DIR}/{SHEET['belfry']}.png").convert("RGB"), 610).crop((40, 360, 250, 460)).resize((128, 128))).astype(np.float32); put("steel", np.clip(steel * 1.9, 0, 255), (344, 816))
    s_ = grain(144, 232, 9, (60, 44, 140), (176, 120, 240), 30, 22); put("sky", s_, (792, 880)); p = np.clip(grain(168, 256, 8, (84, 58, 34), (168, 122, 74), 3, 26), 0, 255); put("plank", p, (0, 856))
    # the round window behind the boss, in the colors of the hall
    pal = np.array(look["glass"], float); q = np.random.default_rng(5); y2, x2 = np.mgrid[0:344, 0:344]; P = q.uniform(0, 344, (260, 2)); C = pal[q.integers(0, len(pal), 260)]; d = np.sqrt((x2[..., None] - P[:, 0]) ** 2 + (y2[..., None] - P[:, 1]) ** 2); o = np.argsort(d, 2)[..., :2]
    gap = np.take_along_axis(d, o[..., 1:2], 2)[..., 0] - np.take_along_axis(d, o[..., :1], 2)[..., 0]; r, a = np.hypot(x2 / 344 - .5, y2 / 344 - .5), np.arctan2(y2 / 344 - .5, x2 / 344 - .5)
    ins = (r < .10) | ((r > .125) & (r < .30) & (np.abs((a / T * 12) % 1 - .5) * r < .5 * r - .010)) | ((r > .325) & (r < .485) & (np.abs((a / T * 24) % 1 - .5) * r < .5 * r - .010)); lead = np.clip(gap / 2.6, 0, 1) * ins
    put("rose", np.clip(C[o[..., 0]] * lead[..., None] + 14 * (1 - lead[..., None]), 0, 255), (0, 512)); A[512:856, 0:344, 3] = 255 - lead * 250
    if name == "crypt":      # tall windows, moonlight behind them
        def lancet(x, y): return ((np.abs(x - .5) < .44) & (y > .30) & (y < .97) & (np.abs(x - .5) > .02)) | ((((x - .06) / .88) ** 2 + ((y - .3) / .52) ** 2 < 1) & (((.94 - x) / .88) ** 2 + ((y - .3) / .52) ** 2 < 1) & (y <= .30) & (np.abs(x - .5) > .02))
        q = np.random.default_rng(3); yy, xx = np.mgrid[0:256, 0:96]; P = np.stack([q.uniform(0, 96, 60), q.uniform(0, 256, 60)], 1); C = np.array([(70, 110, 230), (40, 70, 180), (110, 170, 255), (60, 50, 160), (150, 200, 255), (230, 170, 70)])[q.integers(0, 6, 60)]; d = np.sqrt((xx[..., None] - P[:, 0]) ** 2 + (yy[..., None] - P[:, 1]) ** 2); o = np.argsort(d, 2)[..., :2]
        lead = np.clip((np.take_along_axis(d, o[..., 1:2], 2)[..., 0] - np.take_along_axis(d, o[..., :1], 2)[..., 0]) / 2.4, 0, 1) * lancet(xx / 96, yy / 256); put("lancet", np.clip(C[o[..., 0]] * lead[..., None] * 1.1 + 14 * (1 - lead[..., None]), 0, 255), (928, 560)); A[560:816, 928:1024, 3] = 255 - lead * 250
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(f"{ROOT}/game/textures/hall_{name}.png", optimize=True)


# ---- things to build with
def box(s, c, h, name, faces="fblrt", shade=1.0, kind=0, glow=0.0, uv=None):
    """A plain box without worn edges: for small things."""
    c, h = np.array(c, float), np.array(h, float); D = dict(f=((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), b=((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), r=((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), l=((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), t=((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), d=((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)))
    for f in faces: s.face([c + h * np.array(q) for q in D[f]], uv or s.uvq(name), kind, glow, shade * (1.12 if f == "t" else 1.0))


def cone(s, p, h, r, name="ice", seg=5, kind=0, shade=1.0, glow=0.0):
    """Hangs down from p (h > 0) or stands on it (h < 0)."""
    p = np.array(p, float); x0, y0, x1, y1 = where[name]; t = rnd.uniform(0, T)
    for i in range(seg):
        a, b = t + T * i / seg, t + T * (i + 1) / seg; A, C = (p + (r * math.sin(q), 0, r * math.cos(q)) for q in (a, b)); tip = p + (rnd.uniform(-.02, .02), -h, 0); u = [(x0 + (x1 - x0) * i / seg, y0), (x0 + (x1 - x0) * (i + 1) / seg, y0), (x0 + (x1 - x0) * (i + .5) / seg, y1)]
        n = [(math.sin(a), .1, math.cos(a)), (math.sin(b), .1, math.cos(b)), (math.sin((a + b) / 2), .1, math.cos((a + b) / 2))]
        P, U = ([C, A, tip], [u[1], u[0], u[2]]) if h > 0 else ([A, C, tip], u); n = [n[1], n[0], n[2]] if h > 0 else n; s.face(P, U, kind, glow, shade, n)


def tube(s, pts, r, name, seg=7, kind=0, shade=1.0, rep=1.2):
    """A round stem along points. r: one size or one for each point."""
    P = [np.array(p, float) for p in pts]; r = [r] * len(P) if np.isscalar(r) else r; x0, y0, x1, y1 = where[name]; rings = []; up = np.array([.31, .2, .93])
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, up); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u); rings.append([(p + (u * math.cos(T * k / seg) + v * math.sin(T * k / seg)) * r[i], u * math.cos(T * k / seg) + v * math.sin(T * k / seg)) for k in range(seg + 1)])
    for i in range(len(P) - 1):
        va, vb = (i * rep) % 1, (i * rep) % 1 + min(rep, 1)
        vb = min(vb, 1.0)
        for k in range(seg):
            q = [rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]]; u = [(x0 + (x1 - x0) * a / seg, y0 + (y1 - y0) * b) for a, b in ((k, va), (k + 1, va), (k + 1, vb), (k, vb))]; m = np.cross(q[1][0] - q[0][0], q[3][0] - q[0][0])
            if m @ q[0][1] < 0: q, u = q[::-1], u[::-1]
            s.face([a for a, _ in q], u, kind, 0, shade, [b for _, b in q])


def leaf(s, p, d, up, ln, wd, name="leaf", shade=1.0, kind=1, bend=.35):
    """A leaf or petal: four pieces with a fold, seen from both sides."""
    p, d, up = (np.array(q, float) for q in (p, d, up)); d /= np.linalg.norm(d); sd = np.cross(d, up); sd /= np.linalg.norm(sd) + 1e-9; up = np.cross(sd, d); x0, y0, x1, y1 = where[name]
    mid = [p, p + d * ln * .45 + up * ln * bend * .30, p + d * ln * 1.0 - up * ln * bend * .15]; e = [mid[1] + sd * g * wd - up * wd * .25 for g in (-1, 1)]
    for g, q in zip((0, 1), e):
        P = [mid[0], q, mid[2], mid[1]]; U = [((x0 + x1) / 2, y1), (x0 if g == 0 else x1, (y0 + y1) / 2), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, (y0 + y1) / 2)]
        s.face(P, U, kind, 0, shade); s.face(P[::-1], U[::-1], kind, 0, shade * .8)


def flower(s, p, out, r, shade=1.0):
    p, out = np.array(p, float), np.array(out, float); out /= np.linalg.norm(out); a = np.cross(out, (0, 1, .1)); a /= np.linalg.norm(a); b = np.cross(out, a)
    for i in range(5): q = T * i / 5 + .3; d = a * math.cos(q) + b * math.sin(q); leaf(s, p, d + out * .35, out, r, r * .42, "petal", shade)
    box(s, p + out * r * .22, (r * .10,) * 3, "gold", "fblrt", 1.1, 1)


def gear(s, c, R, th, teeth, name="steel", back=False, kind=3, shade=1.0):
    """A cog standing across the hall."""
    c = np.array(c, float); r0, r1, r2 = R * .56, R * .82, R; x0, y0, x1, y1 = where[name]; U = lambda x, y: (x0 + (x1 - x0) * (.5 + .5 * x / R), y0 + (y1 - y0) * (.5 + .5 * y / R)); pt = lambda r, a, z: c + (r * math.cos(a), r * math.sin(a), z); n = teeth * 2
    for i in range(n):
        a, b = T * i / n, T * (i + 1) / n; ro = r2 if i % 2 == 0 else r1
        q = [(r0, a), (ro, a + (.05 if i % 2 == 0 else 0)), (ro, b - (.05 if i % 2 == 0 else 0)), (r0, b)]; s.face([pt(r, t, th) for r, t in q], [U(r * math.cos(t), r * math.sin(t)) for r, t in q], kind, 0, shade)
        m = (a + b) / 2; e = [pt(ro, a, -th), pt(ro, b, -th), pt(ro, b, th), pt(ro, a, th)]; s.face(e, s.uvq(name), kind, 0, shade * .7) if math.sin(m) < .35 else None
        if i % 2 == 0 and math.sin(m) < .8:
            for t, o in ((a, 1), (b, -1)): e = [pt(r1, t, -th), pt(r2, t, -th), pt(r2, t, th), pt(r1, t, th)]; s.face(e if o > 0 else e[::-1], s.uvq(name), kind, 0, shade * .6)
        i2 = [pt(r0, b, -th), pt(r0, a, -th), pt(r0, a, th), pt(r0, b, th)]; s.face(i2, s.uvq(name), kind, 0, shade * .55) if math.sin(m) > -.2 else None
    for i in range(4):
        t = T * i / 4 + .4; d = np.array([math.cos(t), math.sin(t), 0]); k = np.array([-d[1], d[0], 0]); q = [d * r0 * 1.05 + k * R * .09, k * R * .13, -k * R * .13, d * r0 * 1.05 - k * R * .09]; s.face([c + v + (0, 0, th * .7) for v in q][::-1], [U(v[0], v[1]) for v in q][::-1], kind, 0, shade * .9)
    P = [(R * .2 * math.cos(T * i / 10), R * .2 * math.sin(T * i / 10)) for i in range(10)]; s.face([c + (x, y, th * 1.5) for x, y in P], [U(x, y) for x, y in P], kind, 0, shade * 1.25)


def basket(s, x, y, z, k=1.0):
    """The fire bowl from the sheets, on three chains. y = where it hangs from."""
    yb = y - 1.55 * k; s.lathe((x, yb, z), [(0, .03), (.05 * k, .14 * k), (.16 * k, .30 * k), (.34 * k, .42 * k), (.46 * k, .46 * k), (.58 * k, .47 * k), (.60 * k, .40 * k)], "bowl", 10, planar=True, glow=0.0)
    s.lathe((x, yb + .50 * k, z), [(0, .39 * k), (.02, .01)], "flame", 10, kind=1, glow=.9)
    for i in range(3):
        a = T * i / 3 + .5; A = np.array([x + .44 * k * math.sin(a), yb + .58 * k, z + .44 * k * math.cos(a)]); C = np.array([x, y - .15, z]); tube(s, [A, C], .022, "iron", 4, 1, 1.0, 1)
    f0 = len(s.V); s.flame(x, yb + .42 * k, z, .95 * k); s.lamps.append((x, yb + .8 * k, z, 1.8 * k))


def bracket(s, g, x, y, z):
    inw = "l" if g > 0 else "r"; s.stone((g * (x + .30), y + .05, z), (.05, .30, .13), "fbtd" + inw, "iron", .02, 1.1, kind=1); s.stone((g * (x + .42), y, z), (.72, .07, .07), "fbtd" + inw, "iron", .02, 1.5, kind=1); tube(s, [np.array([g * (x + 1.0), y - .75, z]), np.array([g * (x + .1), y - .05, z])], .05, "iron", 5, 1, 1.4, 1); basket(s, g * (x - .22), y - .02, z, 1.0)


def candles(s, x, y, z, g):
    s.lathe((x, y, z), [(0, .44), (.05, .42), (.1, .26), (.12, .04)], "wax", 8, glow=.30); fl = where["flame"]; where["flame"] = where["cflame"] if "cflame" in where else fl
    s.candle(x - g * .08, y + .05, z + .10, .56, .14); s.candle(x + g * .16, y + .05, z - .16, .34, .11); s.candle(x - g * .24, y + .04, z - .14, .22, .10); where["flame"] = fl


def floor(s, name):
    """Broad flagstones, or steel plates in the bell tower."""
    if name == "belfry":
        for r in range(4):
            for a, b in ((-W, -1.5), (-1.5, 1.5), (1.5, W)):
                z = -(r + .5) * 2; s.stone(((a + b) / 2, -.2, z), ((b - a) / 2 - .015, .2, .985), "t", f"f{int(rnd.integers(3))}", .035, rnd.uniform(.95, 1.05), sub=2)
                for q in (-1, 1):
                    for w in (-1, 1): s.lathe(((a + b) / 2 + q * ((b - a) / 2 - .16), -.01, z + w * .84), [(0, .07), (.03, .055), (.045, .01)], "steel", 6, kind=0)
    else:
        rows = 7; dz = L / rows
        for r in range(rows):
            x = -W; first = True
            while x < W - .2:
                w = rnd.uniform(1.9, 3.0) * (.55 if first and r % 2 else 1); first = False; w = W - x if W - x - w < 1.0 else w; y = rnd.uniform(-.03, .015)
                s.stone((x + w / 2, y - .2, -(r + .5) * dz), (w / 2 - .02, .2, dz / 2 - .02), "t", f"f{int(rnd.integers(6))}", .05, rnd.uniform(.92, 1.08), sub=2 if w > 1.5 else 1); x += w
    s.face([(-W, -.12, 0), (W, -.12, 0), (W, -.12, -L), (-W, -.12, -L)], s.uvq("dark"))


def pillar(s, g, z, name):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    s.stone((X(4.95), .42, z), (.72, .44, .66), "fbt" + inw, None, .09)
    for i in range(5): s.stone((X(5.0) + rnd.uniform(-.02, .02), 1.5 + i * 1.24, z), (.54, .61, .50), "fb" + inw, None, .06, rnd.uniform(.92, 1.08))
    s.stone((X(4.95), 7.36, z), (.70, .22, .66), "fbd" + inw, 2, .08); s.stone((X(4.9), 7.76, z), (.84, .20, .78), "fbd" + inw, 4, .08)
    s.stone((X(4.42), .34, z + .06), (.50, .40, .50), "fbt" + inw, None, .07); s.stone((X(4.46), .98, z + .06), (.40, .30, .40), "fbt" + inw, None, .07); candles(s, X(4.42), 1.28, z + .08, g)


def buttress(s, g, z):
    """A heavy support that leans on the wall: broad at its foot, thin at the top, with a sloping shoulder half way. No lights on it."""
    X = lambda x: g * x; inw = "l" if g > 0 else "r"; lean = .10; c, e = math.cos(lean), g * math.sin(lean); M = np.array([[c, e, 0], [-e, c, 0], [0, 0, 1]])
    s.stone((X(4.72), .30, z), (.80, .34, .84), "fbt" + inw, 3, .10)
    for i in range(6):
        k = 1 - .055 * i; y = .55 + i * 1.18; big = i < 3
        s.stone((X(4.66 + y * .10), y + .59, z), ((.66 if big else .50) * k, .585, (.68 if big else .52) * k), "fb" + ("t" if i == 2 else "") + inw, None, .07, rnd.uniform(.88, 1.06), M=M)
    s.stone((X(5.0), 7.76, z), (.80, .20, .74), "fbd" + inw, 4, .08)


def niche(s, g, z, deep=6.55, half=1.02, spring=3.3, top=9.2, side_=.52):
    """A deep pointed recess in the wall between two supports."""
    X = lambda x: g * x; inw = "l" if g > 0 else "r"; f = 5.45; R = 2 * half; tip = spring + math.sqrt(R * R - half * half); arc = lambda q: spring + math.sqrt(max(0, R * R - (abs(q) + half) ** 2)); n = 8
    side(s, [(X(deep), 0, z - half), (X(deep), 0, z + half), (X(deep), tip, z + half), (X(deep), tip, z - half)], (-g, 0, 0), "dark", .7)
    for k in (-1, 1):
        for r in range(3): s.stone((X((f + deep) / 2), .55 + r * 1.1, z + k * (half + .22)), ((deep - f) / 2, .54, .22), "fb" + inw, None, .06, rnd.uniform(.85, 1.05))
        for r in range(8): s.stone((X(f + .22), .6 + r * 1.2, z + k * (half + .44 + side_ / 2)), (.2, .59, side_ / 2), inw, None, .05, rnd.uniform(.6, .8))
    Q = [-half + 2 * half * i / n for i in range(n + 1)]
    for a, b in zip(Q, Q[1:]):      # the pointed arch, its thickness and the wall above it
        side(s, [(X(f), arc(a), z + a), (X(f), arc(b), z + b), (X(f), arc(b) + .36, z + b * 1.24), (X(f), arc(a) + .36, z + a * 1.24)], (-g, 0, 0), int(rnd.integers(6)), rnd.uniform(1.0, 1.2))
        side(s, [(X(f), arc(a), z + a), (X(f), arc(b), z + b), (X(deep), arc(b), z + b), (X(deep), arc(a), z + a)], (0, -1, 0), 2, .8)
        side(s, [(X(f + .06), arc(a) + .3, z + a * 1.24), (X(f + .06), arc(b) + .3, z + b * 1.24), (X(f + .06), top, z + b * 1.24), (X(f + .06), top, z + a * 1.24)], (-g, 0, 0), int(rnd.integers(6)), .7)


def great_arch(s, g, z):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    niche(s, g, z, 7.4, 2.35, 1.9, 9.2, .5)
    for q in range(3): s.stone((X(6.9 - q * .38), .14 + .0 * q, z), (.5, .16 + .15 * (2 - q), 2.2), "tfb" + inw, None, .05, 1.0, sub=3)       # broad steps up into it
    s.stone((X(6.75), 1.25, z), (.42, .85, .42), "fbt" + inw, 1, .07, 1.0); s.lathe((X(6.75), 2.1, z), [(0, .40), (.5, .46), (1.0, .34), (1.35, .20), (1.5, .24), (1.75, .20), (1.88, .03)], 1, 8, kind=0, shade=.9)      # someone in stone stands in it


def bays(s, name, alt):
    """What stands between the pillars, 4 m apart."""
    for g in (-1, 1):
        X = lambda x: g * x; inw = "l" if g > 0 else "r"; out = (-g, 0, 0)
        s.stone((X(4.5), .05, -L / 2), (.42, .12, L / 2), "t" + inw, 3, .05, sub=4)
        for q in range(4): s.stone((X(5.85), -.04, -1.0 - q * 2), (.95, .12, .99), "t", None, .04, rnd.uniform(.8, 1.0))
        for z0 in (-1.0, -5.0):
            great = alt and g > 0 and name != "orangery"      # every second stretch has one great arch on one side, two bays wide, with cold light behind it
            lamp = (z0 == -1.0) == (g > 0)      # lights and heavy supports take turns, and never stand across from each other
            if lamp: pillar(s, g, z0, name); bracket(s, g, 4.36, 5.3, z0)
            elif not great: buttress(s, g, z0)
            if great:
                if not lamp: great_arch(s, g, z0)
                continue
            zc = z0 - 2.0      # the middle of the bay
            if name in ("crypt", "choir", "belfry"): niche(s, g, zc)
            elif name != "orangery":
                for r in range(7):
                    y = .7 + r * 1.3; o = .5 if r % 2 else -.3
                    for a, b in ((-1.55, o * .6), (o * .6, 1.55)): s.stone((X(6.0), y, zc - (a + b) / 2), (.2, .64, (b - a) / 2 - .01), inw, None, .05, rnd.uniform(.55, .75))
            BAY[name](s, g, zc, alt, z0)


def bay_crypt(s, g, z, alt, z0):
    """Stone coffins between the pillars, and in every second stretch a tall window behind them."""
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    if alt:
        p = [(X(6.4), 1.5, z - .8), (X(6.4), 1.5, z + .8), (X(6.4), 5.2, z + .8), (X(6.4), 5.2, z - .8)]; side(s, p, (-g, 0, 0), "lancet", 1.0, 5, s.uvq("lancet"))
    if (z0 == -1.0) == (g > 0) or alt: s.stone((X(5.25), .42, z), (.46, .44, 1.18), "fbt" + inw, 1, .07, 1.0, sub=2); s.stone((X(5.25), .98, z + .05), (.54, .13, 1.28), "fbtd" + inw, 0, .07, 1.15, sub=2); s.stone((X(5.25), 1.16, z + .05), (.16, .07, .9), "fbt" + inw, 2, .05, 1.2); s.stone((X(5.25), 1.16, z - .30), (.36, .07, .15), "fbt" + inw, 2, .05, 1.2)
    else:
        for q in range(7): w = rnd.uniform(.16, .36); s.stone((X(5.3 + rnd.uniform(-.35, .3)), w * .7, z + rnd.uniform(-1.2, 1.2)), (w, w * .7, w * rnd.uniform(.7, 1.2)), "fbt" + inw, None, .06, rnd.uniform(.8, 1.1))


def bay_choir(s, g, z, alt, z0):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"; t = -1 if (z0 == -1.0) == (g > 0) else 1
    if (z0 == -1.0) != (g > 0) or alt:       # a broken pew, half under water
        y = .06; ry = rnd.uniform(-.12, .12); n = 6; ln = 2.3; k = lambda q: -ln / 2 + ln * (q + .5) / n; keep = np.clip(1.0 - np.linspace(0, .62, n) + rnd.uniform(-.1, .1, n), .3, 1)[::t]
        for q in range(n): box(s, (X(5.35), y + .55 + keep[q] * .42, z + k(q)), (.05, keep[q] * .48, ln / n / 2 - .012), "plank", "fbt" + inw, rnd.uniform(.75, 1.05))
        for w in (0, 1): box(s, (X(4.98 - w * .27), y + .55, z + rnd.uniform(-.05, .05)), (.12, .045, ln / 2 * rnd.uniform(.85, 1)), "plank", "fbtd" + inw, 1.05 - .1 * w)
        e = z + t * ln / 2; s.stone((X(5.05), y + .45, e), (.42, .48, .08), "fbt" + inw, "plank", .03, 1.0)
        s.stone((X(5.36), y + 1.05, e), (.13, .62, .09), "fbt" + inw, "plank", .04, 1.0); box(s, (X(4.76), y + .98, e), (.16, .10, .11), "plank", "fbt" + inw, 1.1); box(s, (X(4.95), y + .25, z - t * .6), (.22, .28, .07), "plank", "fb" + inw, .8)
    for q in range(3): tube(s, [(X(5.0 - .5 * q), 12.55 - .12 * q, z + rnd.uniform(-1, 1))] * 1 + [(X(5.0 - .5 * q), 11.2 - rnd.uniform(0, 1.0), z)], [.05, .015], "ice", 5, 0, .9) if alt else None


def bay_orangery(s, g, z, alt, z0):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    s.stone((X(5.7), .55, z), (.34, .56, 1.5), "t" + inw, None, .07, .9)       # a low wall, glass above it
    p = [(X(5.9), 1.1, z - 1.6), (X(5.9), 1.1, z + 1.6), (X(5.9), 8.2, z + 1.6), (X(5.9), 8.2, z - 1.6)]; side(s, p, (-g, 0, 0), "sky", 1.0, 5, s.uvq("sky", u=(0, .5)))
    for k in (-.8, 0, .8): box(s, (X(5.82), 4.6, z + k), (.04, 3.5, .035), "iron", "fb" + inw, 1.1, 1)
    for y in (2.6, 4.4, 6.2): box(s, (X(5.82), y, z), (.04, .04, 1.55), "iron", "td" + inw, 1.1, 1)
    # a thorny vine up the pillar and over the arch
    n = 12; P = []; R = []
    for i in range(n): q = i / (n - 1); a = q * T * 1.35 + (0 if g > 0 else 2); P.append((X(4.95 - .72 * math.cos(a) * (1 - .3 * q)), .2 + q * 7.6, z0 + .62 * math.sin(a) + .05)); R.append(.17 * (1 - .45 * q))
    tube(s, P, R, "vine", 6, 0, 1.0, .8)
    for i in range(1, n - 1, 2): d = np.array([-g * .6, .3, .8]) + rnd.normal(size=3) * .4; s_ = np.array(P[i]) + d / np.linalg.norm(d) * R[i] * .8; tip = s_ + d / np.linalg.norm(d) * .2; side(s, [s_ + (0, .06, .04), s_ - (0, .06, .04), tip], (-g, .2, .7), "gold", .8)
    for i in range(2, n, 2 if alt else 3): leaf(s, P[i], (-g * rnd.uniform(.3, .9), rnd.uniform(-.7, .1), rnd.uniform(.2, .9)), (0, .4, 1), rnd.uniform(.5, .75), .20, "leaf", rnd.uniform(.85, 1.1))
    # leaves and flowers at its foot
    for q in range(9 if alt else 7): a = rnd.uniform(-1.3, 1.3); leaf(s, (X(5.1 + rnd.uniform(-.2, .3)), .15 + rnd.uniform(0, .7), z + a), (-g * rnd.uniform(.4, 1.0), rnd.uniform(.0, .8), rnd.uniform(-.2, .9)), (0, 1, .3), rnd.uniform(.6, .95), rnd.uniform(.20, .28), "leaf", rnd.uniform(.8, 1.15))
    for q in range(3 if alt else 2): flower(s, (X(4.72 + rnd.uniform(-.1, .2)), .55 + .55 * q, z + (-.8, .7, 0)[q]), (-g * .7, .35, .75), rnd.uniform(.34, .44))
    flower(s, (X(4.35), 3.2 + (1.6 if z0 < -3 else 0), z0 + .62), (-g * .5, .1, .9), .30)


def bay_vault(s, g, z, alt, z0):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    # an arched cell gate, iced over
    side(s, [(X(5.78), .2, z - 1.35), (X(5.78), .2, z + 1.35), (X(5.78), 5.3, z + 1.35), (X(5.78), 5.3, z - 1.35)], (-g, 0, 0), "dark")
    top = lambda q: 3.6 + 1.5 * math.sqrt(max(0, 1 - (q / 1.36) ** 2))
    for q in np.linspace(-1.1, 1.1, 6): box(s, (X(5.55), (top(q) + .1) / 2 + .1, z + q), (.045, (top(q) - .1) / 2, .045), "iron", "fb" + inw, 1.5, 1)
    for y in (1.2, 3.2): box(s, (X(5.50), y, z), (.05, .12, 1.3), "iron", "td" + inw, 1.6, 1)
    for i in range(8): a = math.pi * (i + .5) / 8; q = -math.cos(a) * 1.5; y = 3.6 + math.sin(a) * 1.6; s.stone((X(5.6), y, z + q), (.24, .30, .30), "fbt" + inw + "d", None, .06, .95)
    for y in (.8, 1.9, 3.0):
        for k in (-1, 1): s.stone((X(5.6), y, z + k * 1.5), (.24, .54, .22), "fb" + inw, None, .05, .95)
    for q in np.linspace(-1.2, 1.2, 7): cone(s, (X(5.36), top(q) + .22, z + q), rnd.uniform(.25, .8), .07, "ice", 5, 1)
    # snow on the ledges and against the wall
    for q in range(4): r = rnd.uniform(.5, .85); s.lathe((X(5.2), -.02, z - 1.2 + q * .8), [(0, r), (r * .22, r * .8), (r * .38, r * .42), (r * .43, .02)], "snow", 8, kind=0, shade=1.15)
    s.lathe((X(4.95), .84, z0), [(0, .74), (.08, .62), (.13, .3)], "snow", 8, kind=0, shade=1.15); s.stone((X(4.88), 7.98, z0), (.9, .09, .84), "tfb" + inw, "snow", .08, 1.2)
    for q in np.linspace(-.6, .6, 5): cone(s, (X(4.12), 7.58, z0 + q), rnd.uniform(.3, .95), .07, "ice", 5, 1)
    for i in range(3, 16):
        a = math.pi * i / 18 if g > 0 else math.pi - math.pi * i / 18
        if i > 9: continue
        cone(s, (4.56 * math.cos(a), 7.95 + 4.56 * math.sin(a), z0 + rnd.uniform(-.3, .3)), rnd.uniform(.3, 1.15), .09, "ice", 5, 1)


def bay_treasury(s, g, z, alt, z0):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    side(s, [(X(5.76), .0, z - 1.45), (X(5.76), .0, z + 1.45), (X(5.76), 7.2, z + 1.45), (X(5.76), 7.2, z - 1.45)], (-g, 0, 0), "wood", .45)
    for k in (-1, 1): box(s, (X(5.45), 3.6, z + k * 1.42), (.34, 3.6, .08), "wood", "fb" + inw, .9)
    for i, y in enumerate((1.7, 2.9, 4.1, 5.3, 6.5)):
        box(s, (X(5.42), y, z), (.36, .06, 1.36), "wood", "td" + inw, 1.0)
        q = -1.15
        while q < 1.0:
            if rnd.random() < .55:      # bars in a pile
                m = int(rnd.integers(2, 4)); w = .19
                for r in range(m):
                    for c in range(m - r): box(s, (X(5.32), y + .06 + .085 + r * .17, z + q + .1 + (c + r * .5) * w * 1.12), (.17, .08, w / 2), "gold", "t" + inw + "f", rnd.uniform(.9, 1.15), 1)
                q += m * w * 1.12 + .14
            else:
                hgt = rnd.uniform(.2, .7); s.lathe((X(5.30), y + .06, z + q + .15), [(0, .14), (hgt, .14), (hgt + .01, .01)], "gold", 7, kind=1, shade=rnd.uniform(.9, 1.1)); q += .42
    # a slope of coins against the shelf
    k = 1.45 if alt else 1.1; s.lathe((X(5.35), -.05, z), [(0, 1.35 * k), (.25 * k, 1.0 * k), (.62 * k, .62 * k), (.95 * k, .30 * k), (1.08 * k, .03)], "coins", 11, kind=1, shade=1.0)
    for i in range(26 if alt else 18):
        a = rnd.uniform(-1.5, 1.5) + (math.pi if g > 0 else 0) + math.pi / 2; r = rnd.uniform(.35, 1.4) * k; y = max(.02, (1.05 - r / k * .80) * k * .92) if r < 1.3 * k else .02; c = np.array([X(5.35) + r * math.cos(a), y, z + r * math.sin(a) * .9])
        c[0] = X(5.35 - abs(r * math.cos(rnd.uniform(-1.1, 1.1)))); tilt = np.array([-g * rnd.uniform(.1, .7), 1, rnd.uniform(-.4, .6)]); tilt /= np.linalg.norm(tilt); u = np.cross(tilt, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(tilt, u); x0, y0, x1, y1 = where["coin"]; n = 8; rr = .15
        P = [(math.cos(T * j / n), math.sin(T * j / n)) for j in range(n)]; f = [c + tilt * .03 + (u * p + v * q) * rr for p, q in P]; U = [(x0 + (x1 - x0) * (.5 + .48 * p), y0 + (y1 - y0) * (.5 + .48 * q)) for p, q in P]
        if np.cross(f[1] - f[0], f[2] - f[1]) @ tilt < 0: f, U = f[::-1], U[::-1]
        s.face(f, U, 1, 0, rnd.uniform(.95, 1.25))


def bay_belfry(s, g, z, alt, z0):
    X = lambda x: g * x; inw = "l" if g > 0 else "r"
    # the bell rope, its clamp and the winch it runs over
    if (z0 == -1.0) == (g > 0):
        tube(s, [(X(4.98), y, z + .1) for y in (.9, 3.0, 5.2, 7.4, 10.5)], .13, "rope", 8, 0, 1.15, 1); s.stone((X(5.05), 3.4, z + .1), (.24, .16, .24), "fbtd" + inw, "steel", .04, 1.0); s.stone((X(5.05), 6.7, z + .1), (.24, .16, .24), "fbtd" + inw, "steel", .04, 1.0)
        for k in (-1, 1): s.stone((X(5.0), .62, z + .1 + k * .42), (.50, .50, .07), "fbt" + inw, "steel", .12, .9); s.stone((X(5.0), .12, z + .1 + k * .42), (.6, .14, .14), "fbt" + inw, "steel", .04, .8)
        for q in (-.24, -.08, .08, .24): M = 8; ring = [(X(5.0) + .40 * math.cos(T * i / M), .68 + .40 * math.sin(T * i / M), z + .1 + q) for i in range(M + 1)]; tube(s, ring, .10, "rope", 5, 0, 1.1, .5)
    # side bells on their beams
    if (z0 == -1.0) == (g > 0) or alt: s.stone((X(4.9), 7.0, z), (.75, .12, .12), "fbd" + inw, "steel", .03, 1.0); bell(s, (X(4.35), 5.35, z), .62)
    s.stone((X(5.75), 4.6, z - 1.1), (.10, 4.4, .16), "fb" + inw, "steel", .03, .8)


def bell(s, c, k):
    x, y, z = c; s.lathe(c, [(0, k), (.10 * k, .98 * k), (.32 * k, .80 * k), (.85 * k, .62 * k), (1.30 * k, .52 * k), (1.52 * k, .32 * k), (1.58 * k, .02)], "bell", 12, kind=3, planar=True); s.lathe((x, y - .20 * k, z), [(0, .02), (.08 * k, .17 * k), (.24 * k, .19 * k), (.38 * k, .05 * k)], "steel", 7, kind=3); s.chain(x, z, y + 1.55 * k, y + 1.55 * k + .8, .07, kind=3)


H.lantern = lambda s, x, y, z, k=1.0: basket(s, x, y, z, k)
BAY = dict(crypt=bay_crypt, choir=bay_choir, orangery=bay_orangery, vault=bay_vault, treasury=bay_treasury, belfry=bay_belfry)


def roof(s, name, alt):
    r, y = 6.0, 7.6
    if name == "orangery":      # iron ribs and purple glass
        n = 10
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n
            for q in range(2): z0, z1 = -q * 4.0, -(q + 1) * 4.0; P = [(r * math.cos(b), y + r * math.sin(b), z0), (r * math.cos(b), y + r * math.sin(b), z1), (r * math.cos(a), y + r * math.sin(a), z1), (r * math.cos(a), y + r * math.sin(a), z0)][::-1]; s.face(P, s.uvq("sky", (i + q) % 2 == 0, (.0, .6), (.1 * i, .1 * i + .1)), 5, 1.0)
        for i in range(1, n): a = math.pi * i / n; c, d = math.cos(a), math.sin(a); M = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]); box_m(s, (c * (r - .08), y + d * (r - .08), -4.0), (.07, .05, 4.0), "iron", M)
        for zz in (-3.0, -7.0): rib(s, zz, r - .1, y, .08, .06)
        for q in range(3 if alt else 2):       # vines that cross the glass
            x0 = rnd.uniform(-3, 3); P = [((r - .35) * math.cos(a) , y + (r - .35) * math.sin(a), -1.0 - q * 2.6 - 1.4 * math.sin(a * 3 + x0)) for a in np.linspace(.1 if q % 2 else math.pi - .1, math.pi * (.62 if q % 2 else .4), 9)]; tube(s, P, [.14 * (1 - .07 * i) for i in range(9)], "vine", 6, 0, 1.0, .8)
            for i in range(1, 9, 2): leaf(s, P[i], (rnd.uniform(-1, 1), -.9, rnd.uniform(.0, .8)), (0, .3, 1), rnd.uniform(.5, .8), .2, "leaf", rnd.uniform(.85, 1.1))
            flower(s, np.array(P[5]) + (0, -.15, .1), (0, -.5, .8), .3)
        return
    n = 10
    for i in range(n):
        for q in range(2):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; z0, z1 = -q * L / 2, -(q + 1) * L / 2
            s.face([(r * math.cos(b), y + r * math.sin(b), z0), (r * math.cos(b), y + r * math.sin(b), z1), (r * math.cos(a), y + r * math.sin(a), z1), (r * math.cos(a), y + r * math.sin(a), z0)][::-1], s.uvq((i + q * 2) % 6), 0, 0, .55)
    if name == "belfry":
        gear(s, (-1.0 if not alt else 1.0, 12.2, -2.6), 2.5, .16, 14); gear(s, (3.2 if not alt else -3.2, 11.0, -3.4), 1.6, .14, 11, shade=.8); gear(s, (-3.7 if not alt else 3.6, 10.6, -6.6), 1.5, .14, 10, shade=.8)
        if alt: s.stone((0, 11.2, -5.8), (4.6, .16, .16), "fbd", "steel", .04, .9); bell(s, (0, 8.1, -5.8), 1.35)
    if name == "choir":
        for q in range(7): x = rnd.uniform(-4.2, 4.2); z = -1.0 - 4.0 * int(rnd.integers(2)) + rnd.uniform(-.3, .3); yy = 7.95 + math.sqrt(max(0, 4.55 ** 2 - x * x)); h = rnd.uniform(.4, 1.5); cone(s, (x, yy + .05, z), h, .05, "ice", 5, 1)


def box_m(s, c, h, name, M):
    for q in ((0, -1), (1, -1), (1, 1)):
        k, sg = q; o = 1 - k; a = np.zeros(3); a[k] = sg * h[k]; e = np.zeros(3); e[o] = h[o]; z = np.array([0, 0, h[2]]); P = [np.array(c) + M @ (a + e * i + z * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; side(s, P, M @ (a / h[k]), name, 1.0, 1)


def rib(s, z, r, y, w, d):
    n = 14
    for i in range(n): a = math.pi * (i + .5) / n; c, e = math.cos(a), math.sin(a); M = np.array([[c, -e, 0], [e, c, 0], [0, 0, 1]]); s.stone((c * r, y + e * r, z), (w, math.pi * r / n / 2 + .01, d), "fbl", "iron", .01, 1.2, M=M, kind=1)


def piece(s, name, alt):
    floor(s, name); bays(s, name, alt); roof(s, name, alt)
    for z in (-1.0, -5.0): B.arch(s, z, 5.05, 7.95)


def apse(s, name):
    """The boss's round floor, laid with the painted slabs of its hall."""
    keep = {i: where[i] for i in range(6)}
    for i in range(6): where[i] = where[f"f{i}"]
    B.apse(s); where.update(keep)


if __name__ == "__main__":
    who = [a for a in ARGS[1:] if a in SHEET] or list(SHEET); only = [a for a in ARGS[1:] if a not in SHEET]
    for name in who:
        atlas(name); B.rnd = np.random.default_rng(7)
        def make(p, fn, **k):
            if only and p not in only: return
            s = H(); fn(s); s.write(f"{name}_{p}", **k)
        out = [((-5.7, 6, -3.0), .8), ((5.7, 6, -3.0), .8), ((0, 13.0, -2.0), 1.4), ((0, 13.0, -6.0), 1.4)] if name == "orangery" else []
        make("nave", lambda s: piece(s, name, False), moon=out); make("alt", lambda s: piece(s, name, True), moon=out or [((6.3, 5.0, -4.0), 2.6), ((6.3, 5.0, -6.0), 2.6)])
        make("apse", lambda s: apse(s, name), period=False, extra=[(-5.5, 5, -5, 2.2), (5.5, 5, -5, 2.2), (-6, 6, -15, 2.6), (6, 6, -15, 2.6), (0, 9, -24, 2.6)], moon=[((0, 12.5, -31), 3.2), ((-14, 12, -10), 1.6), ((14, 12, -10), 1.6)])
        make("portal", B.portal, period=False, moon=[((0, 9, 14), 2.0)])      # the great door before the boss
