"""The Grinder's gun: eight thin steel barrels, a spoked flywheel that spins as he cranks, a big flat drum of shots on top.
Forward is -y, the middle of the forearm is 0,0,0, the outer side is -x, as on the chain gun."""
from shapes import *
from bake import Part
import paint as pt, mats
import gunbody as gb
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
J = dict(gun=(0, 0, 0), barrels=(0, -120, 0), crank=(-62, -24, 2), belt1=(40, -58, -26), belt2=(62, -52, -62), belt3=(40, -44, -98))
A = lambda a, x=0, z=0: np.array([x, -a, z], float); FW = (0, -1, 0)
def nick(seed, amt=1.5, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def ringp(prof, r, seg=26, at=0, arc=1): return turned(prof, r, A(at), FW, seg=seg, ring=True, arc=arc)
# ---- spinning barrels
NB = 8; ang = np.arange(NB) / NB * math.tau + .2; bs, ms = [], []
for t in ang:
    x, z = 29 * math.cos(t), 29 * math.sin(t); bs.append(turned([(0, 112), (9.4, 112), (9.4, 268), (6.2, 268), (5.8, 254), (0, 252)], [0, 1, 1.5, 1, 1, 0], A(0, x, z), FW, seg=10, arc=0)); ms.append(turned([(6.2, 276), (10.4, 276), (10.4, 286), (6.6, 287)], [0, 1.5, 1.5, 1], A(0, x, z), FW, seg=12, ring=True, arc=0))
b = group(bs); b[0].push(lambda V, N: .5 * (pt.noise(V, 16, 3) - .5)); add("barrels", b, "steel", "barrels", res=1.05); add("muzzles", group(ms), "trim", "barrels", res=1.0)
add("core", turned([(0, 112), (15, 112), (15, 262), (9, 280), (0, 282)], [0, 1, 6, 4, 0], A(0), FW, seg=10, arc=1), "dark", "barrels", res=.6)
for n, a, w, e in (("band_f", 206, 11, 0), ("band_m", 150, 11, 0)):
    bd = ringp([(33, a - w), (43, a - w - 1), (46, a - w + 2), (46, a + w - 2), (43, a + w + 1), (33, a + w)], [1, 2, 2, 2, 2, 1], 24); bd[0].push(nick(5 + w, 1.4, 10)); add(n, bd, "trim", "barrels", res=1.0); add(n + "_in", turned([(0, a - 5), (36, a - 5), (36, a + 5), (0, a + 5)], 0, A(0), FW, seg=12), "dark", "barrels", res=.35)
fl = ringp([(37, 250), (43, 244), (48, 248), (50, 262), (58, 278), (58, 287), (53, 291), (46, 288), (40, 270)], [1, 3, 3, 6, 6, 3, 3, 3, 6], 30); fl[0].push(nick(6, 1.4, 12)); add("flare", fl, "trim", "barrels", res=1.1)
# ---- body
hs = turned([(0, 62), (47, 62), (52, 68), (52, 92), (47, 98), (44, 110), (38, 118), (0, 118)], [0, 4, 5, 5, 4, 5, 3, 0], A(0), FW, seg=24, arc=1); hs[0].push(lambda V, N: -2.6 * smooth(4, 1, np.abs(((np.arctan2(V[:, 2], V[:, 0]) / math.tau * 12) % 1 - .5) * 26)) * (np.abs(-V[:, 1] - 80) < 9)); add("housing", hs, "bronze", "gun", res=1.1)
rc = block((78, 84, 82), 12, A(26)); rc[0].push(lambda V, N: -2.0 * np.exp(-((V[:, 1] + 58) / 1.8) ** 2) - 2.0 * np.exp(-((V[:, 1] - 2) / 1.8) ** 2) + 1.2 * (pt.noise(V, 30, 7) - .5)); add("receiver", rc, "redplate", "gun", res=1.1)
for i, a in enumerate((-6, 58)): c = block((88, 13, 92), 5.5, A(a)); c[0].push(nick(9 + i, 1.5, 12)); add("frame%d" % i, c, "trim", "gun", res=1.0)
add("rivets", group([rivet(A(a, s * 39, z), (s, 0, 0), 5, seg=8) for s in (1, -1) for a, z in ((10, 30), (42, -30))] + [rivet(A(a, x, -46), (0, 0, -1), 5, seg=8) for x in (-26, 26) for a in (-6, 58)]), "trim", "gun", res=.8)
gc = A(26, 40, 0); add("gem_ring", turned([(13, -4), (20, -4), (20.5, 3), (18, 7), (14.5, 7), (13, 4)], [0, 1, 2, 2, 1.5, 1], gc, (1, 0, 0), seg=16, ring=True, arc=1), "trim", "gun"); add("gem", turned([(14, 0), (13, 4), (7.5, 7.5), (0, 8.5)], [0, 2, 3, 0], gc, (1, 0, 0), seg=12), "glass", "gun", noao=True)
# ---- the drum: a flat pan of shots, glowing tips showing round its edge
DC = A(34, 0, 46); UP = (0, .10, 1); UPn = unit(UP); RD = frame(UPn, (0, -1, 0))
dr = turned([(0, 0), (45, 0), (49, 4), (49, 8), (45, 11), (45, 22), (49, 25), (49, 30), (45, 34), (32, 37), (29, 41), (17, 43), (14, 47), (0, 48)], [0, 3, 2, 2, 1, 1, 2, 2, 3, 4, 3, 3, 3, 0], DC, UPn, FW, seg=30, arc=1)
def spiral(V, N):
    q = (V - DC) @ RD; r = np.hypot(q[:, 0], q[:, 1]); t = np.arctan2(q[:, 1], q[:, 0]); top = q[:, 2] > 32; return -2.0 * np.exp(-((((t / math.tau * 10) % 1) - .5) * r * .628 / 1.7) ** 2) * (r > 31) * (r < 46) * top + .9 * (pt.noise(V, 24, 12) - .5)
dr[0].push(spiral); add("drum", dr, "bronze", "gun", res=1.3)
sh_, tp_ = [], []
for t in np.arange(15) / 15 * math.tau: d = RD @ np.array([math.cos(t), math.sin(t), 0]); p = DC + UPn * 16.5; tp_.append(turned([(6, 0), (5.6, 3), (3.2, 6.5), (0, 8)], [0, 1, 2, 0], p + d * 43.5, d, seg=9, arc=0))
add("tips", group(tp_), "glass", "gun", res=.8, noao=True)
add("drum_nut", group([turned([(0, 0), (11, 0), (11, 7), (8, 10), (0, 10)], [0, 1, 2, 2, 0], DC + UPn * 46, UPn, FW, seg=6, arc=0)] + [rivet(DC + UPn * 38 + RD @ np.array([23 * math.cos(t), 23 * math.sin(t), 0]), UPn, 4.5, 4, seg=7) for t in np.arange(6) / 6 * math.tau]), "trim", "gun", res=.9)
add("drum_foot", block((44, 50, 14), 4, A(34, 0, 42)), "dark", "gun", res=.4)
# ---- cuff and elbow
cu = ringp([(30, -40), (38, -41), (43, -38), (43, -32), (40, -30), (40, -17), (43, -15), (43, -8), (40, -4), (30, -5)], [1, 3, 2, 2, 1, 1, 2, 2, 2.5, 1], 28); cu[0].push(nick(13, 1.6, 12)); add("cuff", cu, "trim", "gun", res=1.05)
el = turned([(0, -70), (15, -69), (28, -61), (35, -48), (39, -32), (34, -26), (0, -26)], [0, 14, 14, 14, 3, 2, 0], A(0), FW, seg=22, arc=2); el[0].push(lambda V, N: 1.2 * np.abs(np.sin((V[:, 1] + .25 * V[:, 2]) * math.pi / 13)) - .6); add("elbow", el, "wrap", "gun", res=.95); add("elbow_bolt", turned([(0, -70), (7, -70), (9, -73), (18, -71), (21, -65), (19, -58), (0, -58)], [0, 1, 2, 3, 3, 0, 0], A(0), FW, seg=16, arc=1), "trim", "gun")
# ---- grinding wheel on the outer side: it spins with the crank and throws light
K = np.array(J["crank"], float); O = (-1, 0, 0)
add("hubcap", turned([(0, 0), (22, 0), (22, 14), (17, 19), (0, 19)], [0, 2, 3, 2, 0], K + [24, 0, 0], O, seg=16, arc=1), "bronze", "gun")
wl = turned([(37, -8), (47, -8), (50, -5), (50, 5), (47, 8), (37, 8), (35, 4), (35, -4)], [1, 2, 2, 2, 2, 1, 1, 1], K, O, seg=28, ring=True, arc=1); wl[0].push(nick(17, 1.3, 10)); add("wheel", wl, "steel", "crank", res=1.1)
add("spokes", group([sweep([K + np.array([0, math.cos(t), math.sin(t)]) * 8, K + np.array([0, math.cos(t), math.sin(t)]) * 38], [(-5, -3), (5, -3), (5, 3), (-5, 3)], 0, up=O, lo=3, arc=0, size=lambda k: (1.25 - .4 * k, 1)) for t in np.arange(5) / 5 * math.tau]), "trim", "crank", res=.95)
add("axle", turned([(0, -10), (13, -10), (14, -6), (14, 8), (10, 13), (0, 14)], [0, 2, 2, 3, 2, 0], K, O, seg=14, arc=1), "trim", "crank")
kn = turned([(0, 4), (7, 4), (8, 7), (7.5, 10), (10, 14), (13.5, 28), (12, 42), (7, 47), (0, 48)], [0, 1, 1, 1, 5, 8, 7, 5, 0], K + [0, 0, 41], O, seg=12, arc=1); kn[0].push(lambda V, N: .8 * (pt.noise(V * [.2, 1, 1], 6, 19) - .5)); add("knob", kn, "wood", "crank", res=1.0)
# ---- shot chute and a wrapped strap handle on the inner side
ch = sweep([A(30, 34, 44), A(34, 52, 30), A(40, 54, 4), A(46, 40, -22)], [(-15, -8), (15, -8), (15, 8), (-15, 8)], 3, up=(0, -1, 0), lo=7, arc=1); ch[0].push(nick(23, 1.2, 10)); add("chute", ch, "bronze", "gun", res=.95)
vs = group([block((50, 7, 9), 2.5, A(a, 0, -48)) for a in (4, 20, 36, 52)]); add("vents", vs, "steel", "gun", res=.7)
KB = 1.14; gb.fat(parts, KB, but=("cuff", "elbow", "elbow_bolt", "drum", "tips", "drum_nut", "drum_foot", "hubcap", "wheel", "spokes", "axle", "knob", "chute")); gb.fat(parts, 1.10, ("cuff", "elbow", "elbow_bolt"))
gb.grow(parts, 1.10, ("drum", "tips", "drum_nut", "drum_foot"), DC, (0, 0, 7)); gc = gc * [KB, 1, KB]
SCALE = 2.0 / 576
_b = [("gun", None), ("barrels", "gun"), ("crank", "gun"), ("belt1", "gun"), ("belt2", "belt1"), ("belt3", "belt2")]; _i = {b[0]: i for i, b in enumerate(_b)}; BONES = [(n, _i[p] if p else -1, J[n]) for n, p in _b]
STEEL = dict(tones=[(44, 44, 50), (84, 86, 94), (128, 132, 140), (182, 186, 192)], edge=(240, 238, 230), dark=(22, 20, 24)); STL = lambda t: mats.metal(t, **STEEL, plate=24, gloss=.88, hammer=.3, patch=.4, vein=.25, trim=1.0)
def redp(t): c, h, g, e, m = mats.metal(t, [(52, 14, 11), (100, 30, 22), (144, 48, 34), (188, 76, 50)], (246, 150, 92), (28, 8, 7), plate=22, gloss=.55, hammer=.5, vein=.3, trim=1.0); return c, h, g, e, m
WR = lambda t: mats.cloth(t, [(18, 20, 28), (34, 38, 52), (54, 60, 80), (88, 96, 120)], (150, 160, 186), (8, 8, 12))
RED = gb.met([(96, 10, 10), (172, 22, 18), (224, 48, 32), (255, 116, 84)], (255, 176, 140), (40, 4, 6), plate=22, gloss=.7)
PAINT = {**{p.name: gb.BLUED for p in parts if p.mat in ("trim", "bronze")}, **{n: gb.STEEL for n in ("barrels", "wheel", "vents", "receiver", "housing", "flare", "chute")}, "drum": RED, "drum_nut": gb.BRASS, "elbow_bolt": gb.STEEL, "elbow": WR, "gem_ring": gb.BRASS, "gem": lambda t: mats.glass(t, gc, (1, 0, 0), 14 * KB), "tips": lambda t: (np.tile([255., 176, 40], (len(t.p), 1)) * (.8 + .3 * t.n[:, 2:]), None, np.full(len(t.p), .8), np.full(len(t.p), .75), np.zeros(len(t.p)))}
if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), {p.name: len(p.lo.F) for p in parts}); look.GRAY.update(wood=(.6, .35, .18), steel=(.6, .62, .66), redplate=(.55, .2, .15), wrap=(.4, .15, .12))
    look.sheet(parts, [(-90, 0), (90, 12), (-145, 30), (180, 38)], "/root/w/tmp/gunr.png", px=480)
