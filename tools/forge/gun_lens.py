"""The Glazier's gun: a long brass spyglass. Light is gathered in a glass bottle, squeezed through a row of glowing lenses, each smaller than the last.
Sheet 03 shows no lens gun, so its metal, cuff and rivets are the chain gun's. Forward is -y, the forearm is 0,0,0, the outer side is -x."""
from shapes import *
from bake import Part
import paint as pt, mats
import gunbody as gb
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
J = dict(gun=(0, 0, 0), barrels=(0, -120, 0), crank=(-56, -34, 0), belt1=(40, -58, -26), belt2=(62, -52, -62), belt3=(40, -44, -98))
A = lambda a, x=0, z=0: np.array([x, -a, z], float); FW = (0, -1, 0)
def nick(seed, amt=1.5, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def ringp(prof, r, seg=26, at=0, arc=1): return turned(prof, r, A(at), FW, seg=seg, ring=True, arc=arc)
# ---- the row of lenses, in a cage of four rods
LENS = [(118, 45), (163, 40), (208, 34), (253, 28)]      # place, radius of the glass
for i, (a, r) in enumerate(LENS):
    rg = ringp([(r - 3, a - 8), (r + 5, a - 9), (r + 9, a - 6), (r + 9, a + 6), (r + 5, a + 9), (r - 3, a + 8)], [1, 2, 2.5, 2.5, 2, 1], 24); rg[0].push(nick(5 + i, 1.3, 10)); add(f"ring{i}", rg, "trim", "gun", res=1.05)
    add(f"lens{i}", turned([(0, a - 13), (r * .55, a - 10.5), (r - 1, a - 3), (r - 1, a + 3), (r * .55, a + 10.5), (0, a + 13)], [0, 8, 1, 1, 8, 0], A(0), FW, seg=18, arc=0), "glass", "gun", res=1.0, noao=True)
rods = []
for t in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
    d = np.array([math.cos(t), 0, math.sin(t)]); rods.append(limb([A(96) + d * 55, A(118) + d * 52, A(163) + d * 47, A(208) + d * 41, A(253) + d * 35, A(270) + d * 32], [4.6] * 6, lo=6, seg=6, round_=(False, True), up=(0, 0, 1) if abs(d[2]) < .99 else (1, 0, 0)))
add("rods", group(rods), "steel", "gun", res=.9)
add("lens_core", turned([(0, 98), (39, 104), (40, 118), (35, 163), (29, 208), (23, 253), (17, 268), (0, 270)], [0, 3, 0, 0, 0, 0, 0, 0], A(0), FW, seg=20, arc=0), "glass", "gun", res=1.0, noao=True)      # one long burning glass behind the rings
# ---- muzzle: a small bell mouth with the last bright glass inside
mz = ringp([(15, 264), (26, 262), (27, 268), (23, 274), (23, 284), (28, 296), (28, 301), (24, 303), (20, 299), (16, 286)], [1, 2, 2, 3, 4, 2, 2, 2, 3, 3], 22); mz[0].push(nick(12, 1.2, 9)); add("mouth", mz, "trim", "gun", res=1.1); add("spark", turned([(0, 272), (17, 272), (17, 286), (9, 291), (0, 293)], [0, 0, 2, 3, 0], A(0), FW, seg=14, arc=1), "glass", "gun", res=.9, noao=True)
# ---- turret: three small colored filters that turn as they fire
TR_ = 15
tu = ringp([(24, 76), (51, 76), (56, 80), (56, 94), (51, 98), (24, 98)], [1, 3, 3, 3, 3, 1], 26); tu[0].push(lambda V, N: -2.4 * smooth(4, 1, np.abs(((np.arctan2(V[:, 2], V[:, 0]) / math.tau * 18) % 1 - .5) * 19)) * (np.hypot(V[:, 0], V[:, 2]) > 52)); add("turret", tu, "bronze", "barrels", res=1.05)
JW = [turned([(0, 0), (9.5, 0), (9, 5), (5, 9), (0, 10)], [0, 1, 3, 3, 0], A(87, 55 * math.cos(t), 55 * math.sin(t)), (math.cos(t), 0, math.sin(t)), seg=10, arc=1) for t in np.arange(6) / 6 * math.tau]
for i, n in enumerate(("ruby", "blue", "green")): add("jw_" + n, group([JW[i], JW[i + 3]]), n, "barrels", res=1.0, noao=True)
add("jw_ring", group([turned([(9, -2), (13, -2), (13.5, 3), (9.5, 4)], [0, 1.5, 1.5, 0], A(87, 55 * math.cos(t), 55 * math.sin(t)), (math.cos(t), 0, math.sin(t)), seg=12, ring=True, arc=0) for t in np.arange(6) / 6 * math.tau]), "trim", "barrels", res=.8)
# ---- body: a glass bottle of light held by brass ribs
add("bottle", turned([(0, 4), (30, 4), (40, 12), (42, 36), (40, 60), (30, 70), (0, 72)], [0, 6, 10, 20, 10, 4, 0], A(0), FW, seg=22, arc=1), "bottle", "gun", res=1.15, noao=True)
for i, (a, r) in enumerate(((2, 42), (72, 46))): c = ringp([(24, a - 7), (r, a - 8), (r + 6, a - 5), (r + 6, a + 5), (r, a + 8), (24, a + 7)], [1, 2.5, 3, 3, 2.5, 1], 26); c[0].push(nick(14 + i, 1.5, 11)); add("collar%d" % i, c, "trim", "gun", res=1.0)
rb = []
for t in np.arange(5) / 5 * math.tau + .3 + math.pi / 5 * 0: d = np.array([math.cos(t), 0, math.sin(t)]); rb.append(sweep([A(0) + d * 43, A(16) + d * 47.5, A(37) + d * 49, A(58) + d * 48, A(74) + d * 46], [(-6, -3), (6, -3), (6, 2), (3, 4), (-3, 4), (-6, 2)], [1, 1, 1, 2, 2, 1], up=d, lo=5, arc=0))
rb = group(rb); rb[0].push(nick(19, 1.2, 9)); add("ribs", rb, "bronze", "gun", res=1.0)
# ---- a sighting glass on top
SG = A(30, 0, 70); add("sight_foot", group([block((12, 16, 26), 3, A(a, 0, 58)) for a in (12, 48)]), "trim", "gun", res=.8)
st = ringp([(10, -14), (15, -15), (18, -12), (18, -4), (14.5, -1), (14.5, 58), (19, 62), (21, 70), (21, 80), (17, 83), (13, 82), (10, 70)], [1, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2], 18); [m.move(None, (0, 0, 78)) for m in st]; st[0].push(nick(22, 1.1, 9)); add("sight", st, "bronze", "gun", res=1.0)
sl = [turned([(0, a), (12.5, a), (11, a + 3 * s), (0, a + 5 * s)], [0, 1, 2, 0], A(0, 0, 78), FW, seg=14, arc=1) for a, s in ((-9, -1), (76, 1))]; add("sight_g", group(sl), "glass", "gun", res=.9, noao=True)
# ---- focus wheel on the outer side, turned by hand
K = np.array(J["crank"], float); O = (-1, 0, 0)
add("hub", turned([(0, 0), (15, 0), (15, 14), (11, 18), (0, 18)], [0, 2, 3, 2, 0], K + [16, 0, 0], O, seg=14, arc=1), "trim", "gun", res=.8)
wl = turned([(18, -6), (28, -6), (31, -3), (31, 3), (28, 6), (18, 6), (16, 0)], [1, 2, 2, 2, 2, 1, 1], K + [-5, 0, 0], O, seg=24, ring=True, arc=1); wl[0].push(lambda V, N: -1.8 * smooth(3, .6, np.abs(((np.arctan2(V[:, 2], V[:, 1] + 34) / math.tau * 16) % 1 - .5) * 12)) * (np.hypot(V[:, 2], V[:, 1] + 34) > 29)); add("wheel", wl, "steel", "crank", res=1.0)
add("wheel_x", group([sweep([K + [-5, 0, 0] + np.array([0, math.cos(t), math.sin(t)]) * 3, K + [-5, 0, 0] + np.array([0, math.cos(t), math.sin(t)]) * 20], [(-4, -3), (4, -3), (4, 3), (-4, 3)], 0, up=O, lo=2, arc=0) for t in np.arange(4) / 4 * math.tau] + [rivet(K + [-7, 0, 0], O, 8, 6, seg=8), turned([(0, 0), (5, 0), (7, 8), (5, 15), (0, 16)], [0, 1, 3, 3, 0], K + [-10, 0, 23], O, seg=8, arc=0)]), "trim", "crank", res=.8)
# ---- cuff, elbow and a coil of lead strip on the inner side
cu = ringp([(30, -42), (37, -43), (42, -40), (42, -33), (39, -31), (39, -18), (42, -16), (42, -9), (38, -5), (30, -6)], [1, 3, 2, 2, 1, 1, 2, 2, 2.5, 1], 24); cu[0].push(nick(13, 1.6, 12)); add("cuff", cu, "trim", "gun", res=1.0)
el = turned([(0, -68), (15, -67), (27, -60), (34, -48), (37, -34), (33, -28), (0, -28)], [0, 14, 14, 14, 3, 2, 0], A(0), FW, seg=20, arc=2); el[0].push(lambda V, N: 1.2 * np.abs(np.sin((V[:, 1] + .25 * V[:, 2]) * math.pi / 13)) - .6); add("elbow", el, "wrap", "gun", res=.9); add("elbow_b", turned([(0, -72), (12, -71), (17, -66), (17, -60), (0, -60)], [0, 3, 3, 0, 0], A(0), FW, seg=14, arc=1), "trim", "gun", res=.8)
gr = sweep([A(12, 0, -44), A(14, 0, -64), A(24, 0, -72), A(50, 0, -72), A(60, 0, -64), A(62, 0, -46)], [(-7, -4), (7, -4), (7, 4), (-7, 4)], 3, up=lambda p: unit(p - A(37, 0, -50) + [0, 0, 1e-3]), lo=9, arc=1); add("guard", gr, "steel", "gun", res=.8)
KL = 1.20; gb.fat(parts, KL, [p.name for p in parts if p.name.startswith(("ring", "lens")) or p.name in ("rods", "rod_rv", "mouth", "spark")]); KB = 1.12
gb.fat(parts, KB, ("turret", "jw_ruby", "jw_blue", "jw_green", "jw_ring", "bottle", "collar0", "collar1", "ribs", "guard", "sight_foot")); gb.grow(parts, 1.10, ("sight", "sight_g"), (0, 0, 78), (0, 0, 9)); gb.thicker(parts, 1.28, ("sight", "sight_g"), [(np.array([0., 0, 87]), np.array([0., -1, 0]))]); gb.fat(parts, 1.10, ("cuff", "elbow", "elbow_b"))
SCALE = 2.0 / 576
_b = [("gun", None), ("barrels", "gun"), ("crank", "gun"), ("belt1", "gun"), ("belt2", "belt1"), ("belt3", "belt2")]; _i = {b[0]: i for i, b in enumerate(_b)}; BONES = [(n, _i[p] if p else -1, J[n]) for n, p in _b]
STEEL = dict(tones=[(44, 44, 50), (84, 86, 94), (128, 132, 140), (182, 186, 192)], edge=(240, 238, 230), dark=(22, 20, 24)); STL = lambda t: mats.metal(t, **STEEL, plate=24, gloss=.88, hammer=.3, patch=.4, vein=.25, trim=1.0)
WR = lambda t: mats.cloth(t, [(18, 18, 26), (34, 34, 48), (54, 54, 74), (86, 88, 114)], (150, 156, 186), (8, 8, 12))
def disc(t):
    """A lit lens: white heart, amber rim, and a pale streak across."""
    r = np.hypot(t.p[:, 0], t.p[:, 2]); R_ = np.interp(-t.p[:, 1], [118, 163, 208, 253, 280], [44, 39, 33, 27, 17]) * KL; d = r / R_ + .08 * (pt.noise(t.p, 18, t.seed) - .5); c = pt.ramp(d, (0, (255, 250, 206)), (.35, (255, 226, 110)), (.70, (255, 172, 30)), (1, (226, 92, 8))).astype(float)
    s = pt.smooth(.10, .04, np.abs((t.p[:, 0] * .7 + t.p[:, 2] * .7) / R_ - .42)) * (d < .9); return pt.mix(c, np.array([255., 252, 226]), s * .7), None, .9 + 0 * d, pt.smooth(1.12, .95, d) * .79, 0 * d
def bottlep(t):
    a = -t.p[:, 1]; w = pt.noise(t.p + [0, 0, 0], 22, 31, 3); sw = pt.noise(np.c_[t.p[:, 0] + a * .5, a * .4, t.p[:, 2] - a * .3], 11, 32, 2); v = .55 * w + .45 * sw + .10 * t.n[:, 2]; c = pt.ramp(v, (.1, (190, 62, 4)), (.35, (244, 128, 10)), (.55, (255, 188, 40)), (.75, (255, 232, 120)), (.95, (255, 250, 210))).astype(float)
    e = pt.smooth(.62, .74, pt.noise(np.c_[t.p[:, 0], a * .3, t.p[:, 2]], 9, 33, 1)); return pt.mix(c, np.array([255., 250, 220]), e * .35), None, .92 + 0 * v,   .72 + .08 * pt.smooth(.3, .7, v), 0 * v
def gem(cols): 
    def f(t): d = np.hypot(np.hypot(t.p[:, 0], t.p[:, 2]) - 62, 0); v = .5 + .5 * t.n[:, 2] + .3 * (pt.noise(t.p, 8, t.seed, 2) - .5); return pt.ramp(v, (0, cols[0]), (.5, cols[1]), (1, cols[2])).astype(float), None, .95 + 0 * v, .55 + 0 * v, 0 * v
    return f
PAINT = {**{p.name: disc for p in parts if p.name.startswith("lens") or p.name == "spark"}, **{p.name: gb.BLUED for p in parts if p.mat in ("trim", "bronze", "steel")}, **{n: gb.BRASS for n in ("mouth", "ring0", "collar1", "jw_ring", "cuff", "elbow_b")}, "bottle": bottlep, "lens_core": bottlep, "elbow": WR, "sight_g": lambda t: (np.tile([255., 206, 84], (len(t.p), 1)) * (.8 + .3 * np.abs(t.n[:, 1:2])), None, .9 + 0 * t.ao,   .78 + 0 * t.ao, 0 * t.ao),
         "jw_ruby": gem([(120, 6, 14), (226, 28, 34), (255, 128, 110)]), "jw_blue": gem([(8, 30, 120), (32, 98, 226), (140, 200, 255)]), "jw_green": gem([(4, 84, 48), (20, 170, 92), (150, 250, 180)])}
if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), sorted(((len(p.lo.F), p.name) for p in parts), reverse=True)[:12]); look.GRAY.update(steel=(.6, .62, .66), wrap=(.7, .6, .45), bottle=(1, .65, .15), ruby=(.9, .1, .1), blue=(.1, .3, .9), green=(.1, .7, .3))
    look.sheet(parts, [(-90, 0), (90, 12), (-145, 30), (180, 38)], "/root/w/tmp/gunl.png", px=460)
