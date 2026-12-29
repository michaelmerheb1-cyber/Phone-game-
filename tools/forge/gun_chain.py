"""The Bellkeeper's chain gun, from art sheet 03. Forward is -y, the middle of the forearm is 0,0,0. The crank is on the outer side (-x)."""
from shapes import *
from bake import Part
import paint as pt
import gunbody as gb
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
J = dict(gun=(0, 0, 0), barrels=(0, -120, 0), crank=(-58, -22, 4), belt1=(40, -58, -26), belt2=(62, -52, -62), belt3=(40, -44, -98))
A = lambda a, x=0, z=0: np.array([x, -a, z], float); FW = (0, -1, 0)
def nick(seed, amt=1.5, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def tube(a0, a1, r, ri=None, at=(0, 0), seg=16, rnd=2.5, lip=0):
    p = [(ri or 0, a0), (r, a0), (r, a1), (ri or 0, a1)]
    return turned(p, [0, rnd, rnd, 0] if not ri else rnd, A(0, *at), FW, seg=seg, ring=bool(ri), arc=1)
# spinning part
bs = []; ms = []
Q = 27.0
for x, z in ((Q, Q), (-Q, Q), (Q, -Q), (-Q, -Q)):
    bs.append(turned([(0, 118), (21, 118), (21, 268), (14.5, 268), (14, 250), (0, 248)], [0, 1, 2, 2, 1, 0], A(0, x, z), FW, seg=12, arc=1))
    ms.append(turned([(14.5, 262), (22, 262), (23, 284), (20, 288), (14.5, 286)], [0, 1.5, 2, 2, 1.5], A(0, x, z), FW, seg=14, ring=True, arc=1))
b = group(bs); add("barrels", b, "bronze", "barrels", res=1.0); m = group(ms); m[0].push(nick(1, 1.2, 9)); add("muzzles", m, "trim", "barrels", res=1.1)
add("core", tube(116, 252, 27, seg=10), "ember", "barrels", res=.7, noao=True)      # the fire between the barrels
fl = turned([(49, 252), (54, 246), (59, 248), (61, 258), (66, 272), (71, 280), (71, 288), (66, 292), (59, 290), (52, 270)], [1, 2, 3, 6, 8, 3, 3, 3, 4, 8], A(0), FW, seg=32, ring=True, arc=1); fl[0].push(nick(2, 1.5, 13)); add("flare", fl, "trim", "barrels", res=1.15)
bd = turned([(47, 174), (56, 171), (62, 175), (62, 212), (56, 216), (47, 213)], [1, 3, 4, 4, 3, 1], A(0), FW, seg=30, ring=True, arc=1); bd[0].push(nick(3, 1.5, 11)); add("band", bd, "trim", "barrels", res=1.05)
# frame
add("drum", turned([(0, 66), (39, 66), (39, 108), (46, 110), (47, 119), (44, 123), (0, 123)], [0, 2, 3, 2, 3, 2, 0], A(0), FW, seg=20, arc=1), "bronze", "gun", res=1.0)
rail = block((20, 66, 12), 3, A(92, 0, 47)); rail[0].push(nick(5)); add("rail", rail, "trim", "gun")
lug = [block((13, 46, 26), 4, A(94, s * 43, -8)) for s in (1, -1)]; add("lugs", group(lug), "trim", "gun", res=.9)
add("slots", group([block((66, 6.5, 6), 1.5, A(a, 0, 43)) for a in (22, 36, 50)]), "ember", "gun", res=.7, noao=True)      # hot air out of the top
rc = block((84, 78, 88), 13, A(36, 0, 0)); rc[0].push(lambda V, N: -3.2 * smooth(5, 0, np.abs(V[:, 2] - 31)) * 0 - 2.0 * np.exp(-((V[:, 1] + 64) / 1.8) ** 2) - 2.0 * np.exp(-((V[:, 1] + 10) / 1.8) ** 2) + 1.4 * (pt.noise(V, 30, 7) - .5)); add("receiver", rc, "bronze", "gun", res=1.15)
for i, a in enumerate((2, 70)):
    c = block((92, 13, 96), 5.5, A(a, 0, 0)); c[0].push(nick(9 + i, 1.5, 12)); add("frame%d" % i, c, "trim", "gun", res=1.0)
for s, n in ((1, "in"), (-1, "out")):
    if s > 0 or 1:
        c0 = A(44 if s > 0 else 46, s * 42, 14 if s > 0 else 12)
        add("gem_ring_" + n, turned([(12, -4), (19, -4), (19.5, 3), (17, 7), (13.5, 7), (12, 4)], [0, 1, 2, 2, 1.5, 1], c0, (s, 0, 0), seg=16, ring=True, arc=1), "trim", "gun")
        add("gem_" + n, turned([(13, 0), (12, 4), (7, 7.5), (0, 8.5)], [0, 2, 3, 0], c0, (s, 0, 0), seg=12), "glass", "gun", noao=True)
add("rivets", group([rivet(A(a, s * 42, z), (s, 0, 0), 5) for s in (1, -1) for a in (20, 57) for z in (33, -30)] + [rivet(A(a, x, 44), (0, 0, 1), 5) for x in (-28, 28) for a in (18, 56)]), "trim", "gun")
# the cuff his arm goes into
cu = turned([(33, -46), (44, -47), (49, -44), (49, -37), (46, -35), (46, -18), (49, -16), (49, -8), (45, -4), (33, -5)], [1, 3, 2, 2, 1, 1, 2, 2, 2.5, 1], A(0), FW, seg=30, ring=True, arc=1); cu[0].push(nick(13, 1.6, 12)); add("cuff", cu, "trim", "gun", res=1.1); el = turned([(0, -78), (20, -76), (36, -66), (44, -50), (46, -34), (38, -28), (0, -28)], [0, 14, 14, 14, 3, 2, 0], A(0), FW, seg=24, arc=2); el[0].push(nick(14, 1.4, 16)); add("elbow", el, "bronze", "gun", res=.9); add("elbow_bolt", turned([(0, -84), (11, -83), (14, -78), (14, -70), (0, -70)], [0, 4, 3, 0, 0], A(0), FW, seg=14, arc=2), "trim", "gun")
# carrying handle with a wrapped grip
hp = [A(6, 0, 40), A(8, 0, 66), A(12, 0, 80), A(24, 0, 86), A(48, 0, 86), A(60, 0, 80), A(64, 0, 66), A(66, 0, 40)]
h = limb(hp, [8.5] * 8, lo=11, seg=8); h[0].push(nick(15, 1.2, 10)); add("handle", h, "trim", "gun", res=.95)
gr = limb([A(17, 0, 86), A(36, 0, 86), A(55, 0, 86)], [12, 12.5, 12], lo=4, seg=10, up=(0, 0, 1), round_=(True, True)); gr[0].push(lambda V, N: 1.7 * np.abs(np.sin((V[:, 1] + .35 * V[:, 0]) * math.pi / 9.5)) - .8); add("grip", gr, "coat", "gun", res=1.0)
add("grip_ends", group([turned([(8, -3), (14, -3), (14.5, 0), (14, 3), (8, 3)], [0, 1.5, 1.5, 1.5, 0], A(a, 0, 86), FW, seg=12, ring=True, arc=1) for a in (15, 57)]), "trim", "gun")
# crank on the outer side
K = np.array(J["crank"], float); hub = turned([(0, -14), (17, -14), (17, -4), (14, 0), (9, 2), (9, 14), (0, 14)], [0, 2, 2, 2, 1, 2, 0], K + [6, 0, 0], (-1, 0, 0), seg=14, arc=1); add("hub", hub, "trim", "gun")
arm = limb([K + [-10, 0, 0], K + [-14, 0, 2], K + [-14, 0, 22], K + [-14, 0, 40], K + [-20, 0, 45], K + [-26, 0, 45]], [7.5, 7.5, 6.8, 6.8, 6.5, 6.5], lo=8, seg=8); arm[0].push(nick(17, 1.0, 9)); add("crank", arm, "trim", "crank", res=1.0)
kn = turned([(0, 0), (8, 0), (9, 3), (8, 6), (10, 9), (14.5, 26), (13, 42), (7, 49), (0, 50)], [0, 1, 1, 1, 6, 9, 8, 6, 0], K + [-24, 0, 45], (-1, 0, 0), seg=12, arc=1); kn[0].push(lambda V, N: .8 * (pt.noise(V * [.2, 1, 1], 6, 19) - .5)); add("knob", kn, "wood", "crank", res=1.0)
# ammo belt on the inner side
bp = curve([(34, -58, -16), (56, -56, -24), (68, -54, -46), (66, -52, -74), (48, -50, -96), (24, -48, -100), (4, -46, -84), (-2, -46, -48)], 13.2)
def beltbone(V):
    d = np.linalg.norm(V[:, None] - bp[None], axis=2).argmin(1) / (len(bp) - 1); w1 = np.maximum(0, 1 - np.abs(d - .25) / .25); w2 = np.maximum(0, 1 - np.abs(d - .5) / .25); w3 = np.maximum(0, 1 - np.abs(d - .75) / .25)
    return [("gun", 1 - w1 - w2 - w3), ("belt1", w1), ("belt2", w2), ("belt3", w3)]
T = unit(np.gradient(bp, axis=0)); case, tip, lk = [], [], []
for i, p in enumerate(bp[1:-1], 1):
    n = np.cross(T[i], (0, -1, 0)); d = unit((0, -1, 0) + .10 * n); c = p
    case.append(turned([(0, -17), (6.2, -17), (6.2, -14), (5.2, -13), (5.8, -11), (5.8, 7), (0, 7)], [0, 1, .6, .6, .6, 1, 0], c, d, seg=8, arc=1)); tip.append(turned([(5.2, 6), (5.0, 11), (3.2, 15.5), (0, 17.5)], [0, 2, 2, 0], c, d, seg=7, arc=1))
    if i < len(bp) - 1: lk.append(both(block((13.6, 8, 4.0), 1.2, (0, 0, 0)), lambda m, i=i, p=p: m.move(frame((0, -1, 0), np.cross(T[i], (0, 1, 0))) @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), p + T[i] * 0 + np.cross(T[i], (0, 1, 0)) * 5.0)))
add("cases", group(case), "bronze", beltbone, res=.95); add("tips", group(tip), "glass", beltbone, res=.8, noao=True); add("links", group(lk), "dark", beltbone, res=.6)
BODY = ("drum", "rail", "lugs", "slots", "receiver", "frame0", "frame1", "gem_ring_in", "gem_ring_out", "gem_in", "gem_out", "rivets", "handle", "grip", "grip_ends"); KB = 1.14
gb.fat(parts, KB, BODY); gb.fat(parts, 1.10, ("cuff", "elbow", "elbow_bolt"))
SCALE = 2.0 / 576
_b = [("gun", None), ("barrels", "gun"), ("crank", "gun"), ("belt1", "gun"), ("belt2", "belt1"), ("belt3", "belt2")]; _i = {b[0]: i for i, b in enumerate(_b)}; BONES = [(n, _i[p] if p else -1, J[n]) for n, p in _b]
import mats
PAINT = {**{p.name: {"bronze": gb.BLUED, "trim": gb.BRASS, "ember": gb.ember()}[p.mat] for p in parts if p.mat in ("bronze", "trim", "ember")}, **{n: gb.BLUED for n in ("barrels", "frame0", "frame1", "handle", "lugs", "rail")}, "cases": gb.BRASS,
         "gem_in": lambda t: mats.glass(t, A(44, 42 * KB, 14 * KB), (1, 0, 0), 13 * KB), "gem_out": lambda t: mats.glass(t, A(46, -42 * KB, 12 * KB), (-1, 0, 0), 13 * KB), "tips": lambda t: (np.tile([255., 176, 40], (len(t.p), 1)) * (.8 + .3 * t.n[:, 2:]), None, np.full(len(t.p), .8), np.full(len(t.p), .75), np.zeros(len(t.p)))}

if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), {p.name: len(p.lo.F) for p in parts}); look.GRAY.update(wood=(.6, .35, .18), ember=(1, .5, .1))
    look.sheet(parts, [(-90, 0), (90, 12), (-145, 30), (180, 38)], "/root/w/tmp/gun.png", px=480)
