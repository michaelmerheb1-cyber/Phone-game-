"""The Sexton's gun: a hand mortar of black iron with bronze bands and one huge round mouth. Behind it a drum of five fat shells
turns one place for each shot. Forward is -y, the middle of the forearm is 0,0,0, the outer side is -x, as on the chain gun."""
from shapes import *
from bake import Part
import paint as pt, mats
import gunbody as gb
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
J = dict(gun=(0, 0, 0), barrels=(0, -120, 0), crank=(-66, -14, 4), belt1=(46, -40, -34), belt2=(52, -38, -62), belt3=(52, -38, -90))
A = lambda a, x=0, z=0: np.array([x, -a, z], float); FW = (0, -1, 0); B_ = np.array
def nick(seed, amt=1.5, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .5 * (pt.noise(V, 44, seed + 1, 1) - .5)
def ringp(prof, r, seg=28, arc=1): return turned(prof, r, A(0), FW, seg=seg, ring=True, arc=arc)
# ---- the mortar: a short fat barrel, a flared lip, a deep dark bore with an ember at the bottom
br = turned([(0, 116), (52, 116), (55, 122), (51, 140), (47, 170), (48, 205), (53, 236), (61, 262), (68, 278), (70, 288), (66, 296), (56, 297), (49, 290), (46, 272), (44, 230), (43, 186), (0, 184)], [0, 4, 4, 20, 40, 40, 30, 20, 8, 5, 5, 5, 6, 14, 20, 2, 0], A(0), FW, seg=34, arc=1)
br[0].push(lambda V, N: .7 * (pt.noise(V, 34, 3, 1) - .5)); add("barrel", br, "iron", "gun", res=1.15)
add("ember", turned([(43, 188), (38, 190), (16, 194), (0, 195)], [0, 3, 8, 0], A(0), FW, seg=20, arc=1), "ember", "gun", res=.7, noao=True)
for i, (a, r, w, e) in enumerate(((144, 49, 8, 4), (206, 47, 28, 8))):
    b = ringp([(r - 4, a - w), (r + e, a - w - 1), (r + e + 4, a - w + 3), (r + e + 4, a + w - 3), (r + e, a + w + 1), (r - 4, a + w)], [1, 2.5, 2, 2, 2.5, 1], 30); b[0].push(nick(9 + i, 1.8, 11)); add("band%d" % i, b, "trim", "gun", res=1.0)
lip = ringp([(63, 268), (69, 266), (75, 272), (77, 284), (73, 294), (66, 297), (60, 293)], [1, 3, 4, 4, 4, 2, 1], 34); lip[0].push(nick(12, 2.0, 12)); add("lip", lip, "trim", "gun", res=1.1)
# ---- the drum of shells
ND = 5; an = np.arange(ND) / ND * math.tau + math.pi / 2
def drumcut(V, N):
    t = np.arctan2(V[:, 2], V[:, 0]); a = -V[:, 1]; q = np.abs(((t - math.pi / 2 + math.pi / ND) / (math.tau / ND) + .5) % 1 - .5) * math.tau / ND * 56; side = np.hypot(V[:, 0], V[:, 2]) > 48; return -6.5 * smooth(9, 5.5, np.hypot(q, np.maximum(0, np.abs(a - 86) - 12) * .8)) * side + 1.0 * (pt.noise(V, 24, 14) - .5)
dr = turned([(0, 58), (50, 58), (57, 62), (60, 68), (60, 103), (57, 109), (50, 112), (0, 112)], [0, 4, 5, 4, 4, 5, 4, 0], A(0), FW, seg=30, arc=1); dr[0].push(drumcut); add("drum", dr, "bronze", "barrels", res=1.25)
add("shells", group([turned([(0, 52), (13, 52), (15, 55), (15, 60), (0, 60)], [0, 2, 2, 0, 0], A(0, 38 * math.cos(t), 38 * math.sin(t)), FW, seg=12, arc=1) for t in an]), "trim", "barrels", res=.8)
add("tips", group([turned([(12.5, 110), (12, 116), (8, 122), (0, 125)], [0, 4, 4, 0], A(0, 44 * math.cos(t), 44 * math.sin(t)), FW, seg=10, arc=0) for t in an]), "glow", "barrels", res=.6, noao=True)
# ---- the frame: receiver, two rails that hold the mortar, a handle on top
rc = block((96, 70, 96), 14, A(22)); rc[0].push(lambda V, N: -2.4 * np.exp(-((V[:, 1] + 48) / 2) ** 2) - 2.4 * np.exp(-((V[:, 1] - 4) / 2) ** 2) + .7 * (pt.noise(V, 36, 17, 1) - .5)); add("receiver", rc, "iron", "gun", res=1.05)
for s, n in ((1, "t"), (-1, "b")):
    r = sweep([A(8, 0, s * 54), A(50, 0, s * 66), A(116, 0, s * 66), A(142, 0, s * 60), A(160, 0, s * 53)], [(-14, -6), (14, -6), (14, 6), (-14, 6)], 3, up=(0, 0, s), lo=8, arc=1); r[0].push(nick(21 + s, 1.6, 12)); add("rail_" + n, r, "bronze", "gun", res=1.0)
add("rail_rv", group([rivet(A(a, 0, s * (z + 6)), (0, 0, s), 7, 5.5, seg=8) for s in (1, -1) for a, z in ((40, 63.5), (128, 64))]), "trim", "gun", res=.8)
for i, a in enumerate((-8, 48)): c = block((106, 13, 106), 7, A(a)); c[0].push(nick(25 + i, 1.8, 12)); add("frame%d" % i, c, "trim", "gun", res=1.0)
add("rivets", group([rivet(A(a, s * 48, z), (s, 0, 0), 6.5, seg=8) for s in (1, -1) for a in (6, 36) for z in (32, -32)]), "trim", "gun", res=.8)
hd = sweep([A(-2, 0, 58), A(4, 0, 92), A(22, 0, 104), A(62, 0, 104), A(80, 0, 92), A(84, 0, 70)], [(-7, -6), (7, -6), (7, 6), (-7, 6)], 3, up=lambda p: unit(p - A(41, 0, 60)), lo=13, arc=1); add("handle", hd, "trim", "gun", res=.95)
gp = limb([A(22, 0, 104), A(42, 0, 105), A(62, 0, 104)], [11, 12, 11], lo=6, seg=10, round_=(False, False)); gp[0].push(lambda V, N: 1.8 * np.abs(np.sin((V[:, 1] + .3 * V[:, 0]) * math.pi / 11)) - .9); add("grip", gp, "wrap", "gun", res=.9)
gc = A(22, 48, 0); add("gem_ring", turned([(15, -4), (24, -4), (24.5, 4), (21, 9), (17, 9), (15, 5)], [0, 1, 2, 2, 1.5, 1], gc, (1, 0, 0), seg=18, ring=True, arc=1), "trim", "gun"); add("gem", turned([(16.5, 0), (15, 5), (9, 9), (0, 10.5)], [0, 2, 3, 0], gc, (1, 0, 0), seg=14), "glass", "gun", noao=True)
# ---- cuff and elbow: riveted iron, a leather boot
cu = ringp([(32, -42), (42, -43), (48, -39), (48, -32), (45, -29), (45, -17), (48, -14), (48, -7), (44, -3), (32, -4)], [1, 3, 2, 2, 1, 1, 2, 2, 2.5, 1]); cu[0].push(nick(33, 1.8, 12)); add("cuff", cu, "trim", "gun", res=1.0)
el = turned([(0, -78), (18, -77), (32, -67), (40, -52), (44, -34), (38, -28), (0, -28)], [0, 16, 14, 14, 3, 2, 0], A(0), FW, seg=22, arc=2); el[0].push(lambda V, N: .5 * (pt.noise(V, 30, 35, 1) - .5) - 2.2 * smooth(3, .6, np.abs(np.abs(V[:, 0]) - 15))); add("elbow", el, "iron", "gun", res=1.0)
add("elbow_rv", group([rivet(A(-46, 41 * math.cos(t), 41 * math.sin(t)), unit((math.cos(t), .35, math.sin(t))), 5.5, 4.5, seg=7) for t in np.arange(8) / 8 * math.tau + .39] + [turned([(0, 0), (13, 0), (13, 5), (8, 9), (0, 9)], [0, 2, 3, 2, 0], A(-77), (0, 1, 0), seg=12, arc=1)]), "trim", "gun", res=.8)
# ---- the crank that turns the drum
K = B_(J["crank"], float); O = B_((-1., 0, 0))
add("hubcap", turned([(0, 0), (24, 0), (24, 14), (18, 20), (0, 20)], [0, 2, 3, 2, 0], K + [22, 0, 0], O, seg=18, arc=1), "bronze", "gun")
ar = limb([K + O * 6 + [0, 0, 6], K + O * 8 + [0, 6, -14], K + O * 8 + [0, 16, -48], K + O * 8 + [0, 17, -56]], [(13, 7), (11, 6.5), (9, 6), (12, 7.5)], lo=6, seg=8, up=(-1, 0, 0), sect_n=2.6); ar[0].push(nick(41, 1.4, 9)); add("arm", ar, "iron", "crank", res=1.0)
add("axle", turned([(0, -8), (15, -8), (16, -3), (16, 9), (11, 15), (0, 16)], [0, 2, 2, 3, 2, 0], K, O, seg=14, arc=1), "trim", "crank")
kn = turned([(0, 8), (8, 8), (8.5, 14), (11, 18), (14.5, 33), (13, 46), (7, 51), (0, 52)], [0, 1, 1, 5, 8, 7, 5, 0], K + [0, 17, -54], O, seg=12, arc=1); kn[0].push(lambda V, N: .9 * (pt.noise(V * [.2, 1, 1], 6, 19) - .5)); add("knob", kn, "wood", "crank", res=1.0)
# ---- an iron ball on a chain, his spare shot
def link(c_, d, side, r=9, w=3.6): a = np.linspace(0, math.tau, 16, endpoint=False); return sweep(B_(c_, float) + np.outer(np.cos(a) * r * 1.5, d) + np.outer(np.sin(a) * r, side), [(-w, -w), (w, -w), (w, w), (-w, w)], w * .9, np.cross(d, side), closed=True, lo=8, arc=0)
j1, j2, j3 = (B_(J[k], float) for k in ("belt1", "belt2", "belt3")); dn = B_((0, 0, -1.)); xx, yy = B_((1., 0, 0)), B_((0, 1., 0))
add("eye", block((14, 14, 16), 3, j1 + [-3, 0, 8]), "trim", "gun", res=.7)
add("link1", group([link(j1 + dn * 8, dn, yy), link(j1 + dn * 24, dn, xx)]), "iron", "belt1", res=.8); add("link2", group([link(j2 + dn * 12, dn, yy)]), "iron", "belt2", res=.8)
bl = turned([(0, 22), (6, 21.5), (16, 16), (22, 5), (22, -5), (16, -16), (6, -21.5), (0, -22)], [0, 8, 9, 9, 9, 9, 8, 0], j3 + dn * 24, (0, 0, 1), seg=16, arc=1); bl[0].push(lambda V, N: .6 * (pt.noise(V, 18, 43, 1) - .5)); add("ball", bl, "iron", "belt3", res=1.0); add("ballring", group([turned([(8, 0), (11, 2), (11, 8), (7, 10), (0, 10)], [0, 2, 2, 2, 0], j3 + dn * 6, (0, 0, 1), seg=10, arc=0), link(j3 + dn * -2, dn, xx, 7, 3)]), "trim", "belt3", res=.8)
KB = 1.10; gb.fat(parts, KB, but=("cuff", "elbow", "elbow_rv", "hubcap", "arm", "axle", "knob", "eye", "link1", "link2", "ball", "ballring")); gb.fat(parts, 1.08, ("cuff", "elbow", "elbow_rv")); gc = gc * [KB, 1, KB]
SCALE = 2.0 / 576
_b = [("gun", None), ("barrels", "gun"), ("crank", "gun"), ("belt1", "gun"), ("belt2", "belt1"), ("belt3", "belt2")]; _i = {b[0]: i for i, b in enumerate(_b)}; BONES = [(n, _i[p] if p else -1, J[n]) for n, p in _b]
IRON = dict(tones=[(27, 27, 33), (52, 53, 61), (82, 84, 95), (128, 130, 140)], edge=(204, 202, 204), dark=(13, 12, 16)); IRN = lambda t: mats.metal(t, **IRON, plate=25, gloss=.72, hammer=.45, patch=.55, vein=.15, trim=1.0)
def barrelp(t):
    c, h, g, e, m = gb.IRON(t); r = np.hypot(t.p[:, 0], t.p[:, 2]); ins = pt.smooth(-.1, -.5, (t.p[:, 0] * t.n[:, 0] + t.p[:, 2] * t.n[:, 2]) / np.maximum(r, 1)); d = np.clip((-t.p[:, 1] - 186) / 100, 0, 1); hot = pt.ramp(d, (0, (255, 128, 24)), (.25, (170, 60, 14)), (.6, (54, 24, 16)), (1, (26, 20, 22))).astype(float); return pt.mix(c, hot, ins), h, g * (1 - ins), ins * pt.smooth(.45, 0, d) * .78, m
def emberp(t): r = np.hypot(t.p[:, 0], t.p[:, 2]) / 42 + .5 * (pt.noise(t.p, 12, 61, 2) - .5); return pt.ramp(r, (0, (255, 224, 110)), (.4, (255, 160, 34)), (.9, (214, 74, 10))).astype(float), None, 0 * r + .3, 0 * r + .79, 0 * r
WR = lambda t: mats.cloth(t, [(24, 26, 38), (42, 46, 64), (62, 68, 92), (94, 102, 132)], (150, 160, 190), (14, 14, 22))
PAINT = {**{p.name: gb.IRON for p in parts if p.mat in ("iron", "bronze", "trim")}, **{n: gb.WGOLD for n in ("lip", "band1", "shells", "cuff", "gem_ring", "axle")}, "barrel": barrelp, "ember": emberp, "grip": WR, "gem": lambda t: mats.glass(t, gc, (1, 0, 0), 16.5 * KB), "tips": lambda t: (np.tile([255., 176, 40], (len(t.p), 1)) * (.8 + .3 * t.n[:, 2:]), None, np.full(len(t.p), .8), np.full(len(t.p), .75), np.zeros(len(t.p)))}
if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), {p.name: len(p.lo.F) for p in parts}); look.GRAY.update(iron=(.32, .33, .38), wood=(.6, .35, .18), ember=(1, .5, .1), glow=(1, .7, .2), wrap=(.3, .32, .45))
    look.sheet(parts, [(-90, 0), (90, 12), (-145, 30), (180, 38)], "/root/w/tmp/gunh.png", px=480, ao=8)
