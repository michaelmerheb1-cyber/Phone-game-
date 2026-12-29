"""The Cantor's gun: three brass horns spread like a fan on a wooden wind box, a bellows at the elbow, a pump wheel at the side.
Forward is -y, the middle of the forearm is 0,0,0, the outer side is -x, as on the chain gun."""
from shapes import *
from bake import Part
import paint as pt, mats
import gunbody as gb
parts = []
def add(name, pair_, mat, bone, **k): parts.append(Part(name, pair_, mat, bone, **k)); return pair_
J = dict(gun=(0, 0, 0), crank=(-62, -24, 2)); A = lambda a, x=0, z=0: np.array([x, -a, z], float); FW = (0, -1, 0)
def nick(seed, amt=1.5, sc=13): return lambda V, N: -amt * .5 * smooth(.92, .99, pt.noise(V, sc * 1.6, seed, 3)) + .4 * (pt.noise(V, 44, seed + 1, 1) - .5)
def ringp(prof, r, seg=26, at=0, arc=1): return turned(prof, r, A(at), FW, seg=seg, ring=True, arc=arc)
# ---- the horns
HN = []
for i, (g, x, z) in enumerate(((-19, -22, 0), (0, 0, 10), (19, 22, 0))): HN.append((A(74, x, z), unit((math.sin(math.radians(g)), -math.cos(math.radians(g)), .03 + .05 * (i == 1)))))
hs, rs, bs = [], [], []
for i, (b, d) in enumerate(HN):
    L = 14 if i == 1 else 0
    h = turned([(0, 0), (12, 0), (12.5, 40), (14, 92 + L), (18, 132 + L), (26, 160 + L), (38, 181 + L), (43, 186 + L), (42, 190 + L), (36, 186 + L), (22, 160 + L), (13, 130 + L), (9, 100 + L), (0, 98 + L)], [0, 1, 40, 40, 30, 24, 8, 2, 2, 8, 24, 30, 4, 0], b, d, seg=22, arc=2); hs.append(h)
    a = np.arange(24) / 24 * math.tau; R = frame(d, (0, 0, 1)); rs.append(sweep([b + d * (187 + L) + R @ np.array([42.5 * math.cos(t), 42.5 * math.sin(t), 0]) for t in a], [(-4.6, -4.6), (4.6, -4.6), (4.6, 4.6), (-4.6, 4.6)], 3, up=d, closed=True, lo=22, arc=0))
    for q, w in ((44, 6), (100 + L, 5)): r = 12.5 + q * .012; bs.append(turned([(r - 1, q - w), (r + 4, q - w), (r + 5.5, q - w + 2), (r + 5.5, q + w - 2), (r + 4, q + w), (r - 1, q + w)], [1, 1, 2, 2, 1, 1], b, d, seg=16, ring=True, arc=0))
add("horns", group(hs), "brass", "gun", res=1.25); add("horn_rims", group(rs), "gold", "gun", res=1.05); add("horn_rings", group(bs), "gold", "gun", res=.95)
def yoke(a, up): pts = [HN[i][0] + HN[i][1] * a + np.array([0, 0, up]) for i in range(3)]; pts = [pts[0] + (pts[0] - pts[1]) * .22] + pts + [pts[2] + (pts[2] - pts[1]) * .22]; return sweep(pts, [(-7, -3.5), (7, -3.5), (7, 3.5), (-7, 3.5)], 2.5, up=(0, 0, 1), lo=9, arc=1)
yk = group([yoke(104, 19), yoke(104, -19)]); yk[0].push(nick(7, 1.2, 10)); add("yoke", yk, "gold", "gun", res=.95); 
# ---- wind box: polished wood, teal panels, gold frames
wb = block((84, 92, 78), 9, A(26)); wb[0].push(lambda V, N: 1.0 * (pt.noise(V * [1, .15, 1], 6, 7) - .5)); add("box", wb, "wood", "gun", res=1.1)
for i, a in enumerate((-16, 68)): c = block((94, 13, 88), 5, A(a)); c[0].push(nick(9 + i, 1.5, 12)); add("frame%d" % i, c, "gold", "gun", res=1.0)
mn = turned([(0, 66), (40, 66), (41, 72), (38, 84), (28, 92), (0, 92)], [0, 3, 5, 7, 5, 0], A(0, 0, 3), FW, seg=22, squash=(1.18, .82), arc=1); add("manifold", mn, "brass", "gun", res=1.0)
add("panels", group([block((4, 54, 48), 1.5, A(26, s * 42.5)) for s in (1, -1)]), "teal", "gun", res=1.0)
def fr4(c, w, h, b, R): p = outline([(-w, -h), (w, -h), (w, h), (-w, h)], 6, True, False, arc=1); p = np.c_[p, 0 * p[:, 0]]; return moved(sweep(p, [(-b, -b * .8), (b, -b * .8), (b, b * .8), (-b, b * .8)], b * .4, up=(0, 0, 1), closed=True, smooth_=False, arc=0), R, c)
add("panel_fr", group([fr4(A(26, 45, 0), 31, 28, 3.6, frame((1, 0, 0), (0, 0, 1)))]), "gold", "gun", res=.95)
gc = A(26, 44, 0); add("gem_ring", turned([(13, -4), (20, -4), (20.5, 3), (18, 7), (14.5, 7), (13, 4)], [0, 1, 2, 2, 1.5, 1], gc, (1, 0, 0), seg=16, ring=True, arc=1), "gold", "gun"); add("gem", turned([(14, 0), (13, 4), (7.5, 7.5), (0, 8.5)], [0, 2, 3, 0], gc, (1, 0, 0), seg=12), "glass", "gun", noao=True)
# ---- three short speaking pipes on top, one for each horn, lit from within, and a carrying handle
PP = [(A(46, x, 38), h) for x, h in ((-25, 26), (0, 36), (25, 26))]
add("stubs", group([turned([(13, 0), (13, 4), (10, 7), (10, h), (12.5, h + 1), (12.5, h + 6), (8.5, h + 6), (8.5, h - 4), (0, h - 4)], [0, 1, 2, 1, 1, 1, 1, 1, 0], p, (0, 0, 1), seg=14, arc=0) for p, h in PP]), "brass", "gun", res=1.0)
add("stub_glow", group([turned([(8.6, h - 2), (7.5, h + 4), (4, h + 8), (0, h + 9)], [0, 2, 3, 0], p, (0, 0, 1), seg=11, arc=1) for p, h in PP]), "glass", "gun", res=.8, noao=True)
hd = sweep([A(20, 0, 36), A(20, 0, 58), A(10, 0, 66), A(-14, 0, 66), A(-24, 0, 58), A(-24, 0, 34)], [(-6, -5), (6, -5), (6, 5), (-6, 5)], 3, up=(1, 0, 0), lo=12, arc=1); add("handle", hd, "gold", "gun", res=.95); add("grip", turned([(0, 0), (9, 0), (10.5, 4), (10.5, 22), (9, 26), (0, 26)], [0, 2, 3, 3, 2, 0], A(-15, 0, 66), FW, seg=12, arc=1), "wrap", "gun", res=.9)
# ---- the bellows round the forearm
cu = ringp([(30, -34), (40, -35), (44, -32), (44, -24), (40, -21), (30, -20)], [1, 3, 2, 2, 2, 1], 26); cu[0].push(nick(13, 1.6, 12)); add("cuff", cu, "gold", "gun", res=1.0)
bp = [(24, -82)]
for k in range(4): bp += [(44 - 2.0 * k, -40 - k * 11.5), (33 - 1.6 * k, -46 - k * 11.5)]
bp = [(0, -34), (32, -34)] + bp[1:] + [(20, -86), (0, -87)]; bw = turned(bp, [0, 2] + [2.5, 1.5] * 4 + [4, 0], A(0), FW, seg=22, squash=(1.0, .94), arc=0); add("bellows", bw, "bell_", "gun", res=1.1)
add("elbow_bolt", turned([(0, -82), (20, -82), (23, -85), (20, -92), (9, -94), (7, -91), (0, -91)], [0, 1, 3, 3, 2, 0, 0], A(0), FW, seg=16, arc=1), "gold", "gun", res=.9)
add("vents", group([block((52, 7, 8), 2.5, A(a, 0, -41)) for a in (4, 20, 36, 52)]), "gold", "gun", res=.7)
# ---- pump wheel on the outer side
K = np.array(J["crank"], float); O = (-1, 0, 0)
add("hubcap", turned([(0, 0), (22, 0), (22, 14), (17, 19), (0, 19)], [0, 2, 3, 2, 0], K + [24, 0, 0], O, seg=16, arc=1), "brass", "gun")
wl = turned([(32, -6), (39, -6), (41, -3), (41, 3), (39, 6), (32, 6), (30, 3), (30, -3)], [1, 2, 2, 2, 2, 1, 1, 1], K, O, seg=24, ring=True, arc=0); wl[0].push(nick(17, 1.2, 10)); add("wheel", wl, "gold", "crank", res=1.0)
add("spokes", group([limb([K + np.array([0, math.cos(t), math.sin(t)]) * 8, K + np.array([0, math.cos(t), math.sin(t)]) * 20, K + np.array([0, math.cos(t), math.sin(t)]) * 34], [4, 5.4, 3.6], lo=3, seg=6, round_=(False, False)) for t in np.arange(6) / 6 * math.tau]), "wood", "crank", res=.9); add("axle", turned([(0, -10), (13, -10), (14, -6), (14, 8), (10, 13), (0, 14)], [0, 2, 2, 3, 2, 0], K, O, seg=14, arc=1), "gold", "crank")
kn = turned([(0, 4), (7, 4), (8, 7), (7.5, 10), (10, 14), (13.5, 26), (12, 38), (7, 43), (0, 44)], [0, 1, 1, 1, 5, 8, 7, 5, 0], K + [0, 0, 34], O, seg=12, arc=1); add("knob", kn, "wood", "crank", res=1.0)
KH = 1.18; gb.thicker(parts, KH, ("horns", "horn_rims", "horn_rings"), HN)
KB = 1.12; gb.fat(parts, KB, ("box", "frame0", "frame1", "manifold", "panels", "panel_fr", "gem_ring", "gem", "handle", "grip", "vents", "yoke")); gb.grow(parts, 1.16, ("stubs", "stub_glow"), A(46, 0, 38), (0, 0, 5)); gb.fat(parts, 1.08, ("cuff", "bellows", "elbow_bolt")); gc = gc * [KB, 1, KB]
SCALE = 2.0 / 576; BONES = [("gun", -1, J["gun"]), ("crank", 0, J["crank"]), ("spare1", 0, J["gun"]), ("spare2", 0, J["gun"])]      # four bones, the least the file format takes
GOLD = dict(tones=[(116, 60, 14), (184, 110, 30), (234, 162, 58), (255, 210, 112)], edge=(255, 220, 132), dark=(60, 27, 6)); GLD = lambda t: mats.metal(t, **GOLD, plate=20, gloss=.86, hammer=.35, patch=.45, vein=.3, trim=1.0)
def hornp(t):
    c, h, g, e, m = mats.metal(t, [(140, 90, 26), (212, 154, 52), (250, 208, 98), (255, 240, 170)], (255, 250, 214), (56, 30, 8), plate=34, gloss=.95, hammer=.2, patch=.34, vein=.25, trim=1.0); ins = np.zeros(len(c)); dp = np.zeros(len(c))
    for i, (b, d) in enumerate(HN): w = t.p - b; q = w @ d; r = w - np.outer(q, d); rr = np.linalg.norm(r, axis=1); on = (rr < 46 * KH) & (q > 90) & (q < 210); inn = (r * t.n).sum(1) < -.2 * rr; k = on & inn; ins = np.where(k, 1., ins); dp = np.where(k, pt.smooth(190, 120, q), dp)
    c = pt.mix(c, pt.mix(np.tile(A3([120., 48, 16]), (len(c), 1)) * (.8 + .3 * pt.noise(t.p, 20, 5, 2))[:, None], A3([10., 4, 4]), dp), ins * .92); return c, h, g * (1 - .7 * ins * dp), e, m
A3 = lambda x: np.array(x, float)
def bel(t):
    q = -t.p[:, 1]; k = np.abs((((-q - 40) / 11.5) + .5) % 1 - .5) * 2; c, h, g, e, m = mats.leather(t, [(66, 20, 14), (112, 38, 26), (150, 60, 40), (196, 96, 64)], (238, 150, 104), (30, 8, 7), grain=14, gloss=.36); return c * (1.12 - .55 * k)[:, None], h, g, e, m
WR = lambda t: mats.cloth(t, [(10, 40, 40), (18, 72, 68), (30, 104, 95), (62, 146, 130)], (128, 196, 172), (6, 24, 28)); WD = lambda t: mats.woods(t, [(24, 12, 14), (46, 22, 22), (74, 36, 30), (116, 62, 46)], (180, 110, 76), (12, 5, 6), axis=1, ring=6)
def panp(t): c, h, g, e, m = WR(t); a = np.abs(((t.p[:, 1] + t.p[:, 2]) / 12) % 1 - .5) * 12; b = np.abs(((t.p[:, 1] - t.p[:, 2]) / 12) % 1 - .5) * 12; l = pt.smooth(1.6, .8, np.minimum(a, b)); return pt.mix(c, A3([222., 164, 78]), l * .8), h, g + .3 * l, e, m
def topg(t): z = (t.p[:, 2] - 62) / 20; c = pt.ramp(z, (0, (255, 170, 30)), (.5, (255, 214, 90)), (1, (255, 246, 180))).astype(float); return c, None, .9 + 0 * z, .78 + 0 * z, 0 * z
KEY = gb.met([(6, 70, 70), (14, 130, 122), (40, 190, 172), (140, 240, 216)], (210, 255, 240), (3, 30, 34), plate=16)
_M = {"gold": GLD, "brass": hornp, "wood": WD, "teal": panp, "wrap": WR, "bell_": bel}; PAINT = {p.name: _M[p.mat] for p in parts if p.mat in _M}; PAINT.update(gem=lambda t: mats.glass(t, gc, (1, 0, 0), 14 * KB), stub_glow=topg, stubs=KEY)
if __name__ == "__main__":
    import look; print("light", sum(len(p.lo.F) for p in parts), {p.name: len(p.lo.F) for p in parts}); look.GRAY.update(wood=(.5, .28, .15), gold=(.9, .68, .32), brass=(.8, .52, .26), teal=(.12, .42, .38), wrap=(.12, .42, .38), bell_=(.5, .2, .14))
    look.sheet(parts, [(-90, 0), (0, 0), (-145, 30), (180, 38)], "/root/w/tmp/gunf.png", px=440, ao=6)
