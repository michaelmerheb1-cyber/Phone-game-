"""python3 tools/sculpt/characters.py <folder with the sheets> [names]      (needs: bpy scipy pillow scikit-image numba)"""
import sys, time
from sculptlib import *
import moves
DIR = sys.argv[1] if len(sys.argv) > 1 else "/home/user/sheets"
def P(n): return f"{DIR}/{n}.png"
ALL = [(0, 0, 1536, 1024)]


def biped(s, hip, neck, sh_l, sh_r, el_l, el_r, leg_l, leg_r, flame=None):
    s.bone("root", None, s.fx, s.feet, s.sx); s.bone("body", "root", *hip); s.bone("head", "body", *neck)
    s.bone("arm_l", "body", *sh_l); s.bone("fore_l", "arm_l", *el_l); s.bone("arm_r", "body", *sh_r); s.bone("fore_r", "arm_r", *el_r)
    s.bone("leg_l", "root", *leg_l); s.bone("leg_r", "root", *leg_r)
    if flame: s.bone("flame", "head", *flame)
ROOTB, BODY, HEAD, ARM_L, FORE_L, ARM_R, FORE_R, LEG_L, LEG_R, FLAME = range(10)


def mitts(s, l, r, size=44, tris=62, lod=18, ember=17):
    """A round dark mitten on each wrist, thumb inwards, a little ember in the palm. The clips swell them when the arms go up."""
    for n, c, b, sg in (("hand_l", l, "fore_l", 1), ("hand_r", r, "fore_r", -1)):
        i = s.bone(n, b, *c)
        s.part(n, i, tris, k=14, lod=lod, step=4, hull=None, paint=dict(lift=1.8, warm=(26, 14, 10), ember=(c[0], c[1], c[2] - size, ember)))
        s.ball((c[0], c[1], c[2]), size); s.ball((c[0] + sg * 6, c[1] - size * .92, c[2] - 10), size * .42)


def cinderling():
    s = Sculpt(P("04-cinderling"), "cinderling", .9 * 1.36, 295, 760, 1241, 180, 818, 512, glow=ALL)
    biped(s, (295, 745, 760), (295, 566, 760), (196, 578, 770), (394, 578, 770), (130, 640, 770), (460, 640, 770), (222, 745, 760), (370, 745, 760), (295, 300, 768))
    s.part("head", HEAD, 260, k=4, lod=70)
    s.loft([(296, 262, 335, 725, 800), (304, 222, 372, 690, 835), (345, 166, 424, 634, 884), (430, 134, 457, 601, 920), (505, 158, 434, 624, 896), (548, 206, 386, 680, 842), (571, 262, 330, 735, 790)], n=2.05, rnd=4)
    s.part("body", BODY, 180, k=4, lod=44)
    s.loft([(548, 222, 370, 690, 832), (600, 190, 400, 652, 870), (670, 166, 424, 638, 883), (722, 184, 406, 658, 864), (762, 236, 354, 706, 816)], n=2.1, rnd=8)
    for q, b, c, sg in ((0, ARM_L, FORE_L, 1), (1, ARM_R, FORE_R, -1)):
        m = (lambda x: x) if q == 0 else (lambda x: 590 - x)
        s.part("arm%d" % q, dict(a=b, b=c, axis=(-.7 * sg, 0, -.7), soft=46, at=(m(150), 626, 770)), 92, k=14, lod=24, hull=None, paint=dict(lift=1.8, warm=(26, 14, 10)))
        s.ball((m(178), 600, 772), 40); s.cap((m(170), 606, 772), (m(122), 654, 772), 34, 29)
    for q, b in ((0, LEG_L), (1, LEG_R)):
        m = (lambda x: x) if q == 0 else (lambda x: 591 - x)
        s.part("leg%d" % q, b, 80, k=16, lod=22, hull="f")
        s.loft([(728, *sorted((m(180), m(276))), 708, 822), (775, *sorted((m(168), m(277))), 690, 830), (818, *sorted((m(162), m(278))), 675, 832)], n=2.6, rnd=9)
    s.part("flame", FLAME, 130, k=10, lod=34, paint=dict(noao=1), hull=None)
    s.loft([(102, 291, 297, 788, 794), (125, 300, 326, 796, 826), (165, 306, 360, 795, 857), (200, 270, 356, 752, 846), (238, 227, 350, 711, 826), (275, 234, 362, 722, 834), (301, 262, 340, 742, 818)], n=2, rnd=3)
    mitts(s, (116, 660, 772), (474, 660, 772), 46)
    moves.small(s, 1.2, groove=True)
    s.build()


def bellkeeper():
    s = Sculpt(P("02-bellkeeper"), "bellkeeper", 2.0, 291, 697, 1207, 190, 767, 1024, [(240, 210, 340, 312), (596, 220, 645, 310)])
    biped(s, (291, 600, 697), (291, 318, 700), (160, 335, 715), (422, 335, 715), (118, 420, 690), (462, 470, 712), (190, 660, 700), (392, 660, 700))
    s.bone("bell", "body", 291, 372, 800); s.bone("clapper", "bell", 291, 440, 840); s.bone("tail", "body", 291, 540, 700)
    BELL, CLAP, TAIL = 9, 10, 11
    s.part("torso", BODY, 900, k=10)
    s.loft([(285, 236, 346, 640, 780), (330, 205, 378, 606, 800), (400, 180, 412, 574, 804), (470, 168, 418, 563, 808), (520, 164, 424, 560, 808), (556, 170, 420, 566, 806)], n=2.35, rnd=10)
    s.loft([(498, 160, 428, 558, 812), (520, 156, 430, 555, 814), (554, 158, 430, 558, 814)], n=2.35, rnd=6, k=3)      # belt
    for x in (200, 291, 382): s.ball((x, 520 + (18 if x == 291 else 0), 556), 9, k=2)
    s.ring((289, 363, 575), 32, 9, "y", squash=.8, k=3); s.box((289, 343, 574), (14, 17, 12), 5, k=3); s.box((289, 383, 574), (14, 14, 12), 5, k=3)
    s.part("coat", TAIL, 520, k=8, step=5)
    s.loft([(530, 162, 426, 572, 806), (600, 140, 446, 570, 812), (662, 122, 460, 570, 819)], n=2.4, rnd=6)
    s.box((291, 640, 572), (5, 60, 16), 3, cut=True, k=4)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 577 - x)
        s.part("pad%d" % q, BODY if q else ARM_L, 260, k=5, hull="f" if q == 0 else "fs")
        r = lambda a, b: tuple(sorted((m(a), m(b))))
        s.loft([(290, *r(178, 212), 690, 745), (305, *r(140, 222), 660, 782), (330, *r(124, 226), 646, 794), (352, *r(118, 218), 641, 797), (372, *r(150, 205), 648, 792)], n=2.5, rnd=6)
        s.loft([(345, *r(114, 224), 636, 800), (360, *r(116, 216), 636, 800)], n=2.5, rnd=5, k=2)
    s.part("helmet", HEAD, 900, k=3, step=3.5)
    s.loft([(192, 262, 316, 680, 725), (204, 243, 337, 655, 748), (228, 228, 352, 636, 766), (262, 222, 357, 624, 776), (296, 220, 360, 626, 780)], n=2.1, rnd=6)
    s.loft([(280, 214, 364, 626, 788), (298, 210, 367, 622, 791), (316, 216, 362, 630, 786)], n=2.1, rnd=7, k=2)      # collar
    s.path([(289, 292, 780), (289, 250, 779), (289, 214, 756), (289, 192, 712), (289, 196, 668), (289, 218, 640)], 15, k=2)
    for x in (250, 329): s.path([(x, 290, 768), (x, 250, 764), (x + (3 if x < 289 else -3), 218, 742), (x + (8 if x < 289 else -8), 202, 708)], 9, k=2)
    for x in (216, 362): s.rod((289 + (x - 289) * .9, 260, 703), (x, 260, 703), 19, k=2); s.ball((x, 260, 703), 11, k=2)
    s.rod((289, 262, 650), (289, 262, 620), 43, inner=31, rnd=5, k=3)
    s.part("lens", HEAD, 70, k=2, step=4, paint=dict(noside=1)); s.ball((289, 262, 634), (33, 33, 14))
    s.part("bell", BELL, 1100, k=2, hull=None, step=4)
    A, B = (291, 368, 798), (291, 556, 872)
    s.turned(A, B, [(0, 40), (.05, 66), (.2, 84), (.45, 98), (.66, 110), (.78, 118), (.8, 126), (.9, 136), (1, 143)], squash=.72, wall=13, rnd=4)
    s.part("clapper", CLAP, 130, k=4, hull=None); s.ball((291, 574, 866), 37); s.cap((291, 470, 840), (291, 560, 862), 10)
    s.part("rope", BELL, 760, k=2, step=3, hull=None)
    s.path([(291 - 45, 372, 846), (205, 392, 850), (176, 440, 858), (168, 500, 850), (166, 540, 822)], 11, 5, 2.2); s.path([(291 + 45, 372, 846), (377, 392, 850), (406, 440, 858), (414, 500, 850), (416, 540, 822)], 11, 5, 2.2)
    s.part("shoulder_rope", BODY, 420, k=2, step=3, hull=None)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 582 - x)
        s.path([(m(246), 372, 846), (m(226), 330, 800), (m(214), 300, 740), (m(212), 300, 690), (m(222), 318, 640), (m(246), 350, 596)], 10.5, 5, 2.0)
    s.part("buckle", BELL, 300, k=3, step=3, hull=None)
    s.ring((291, 337, 858), 32, 9, "y", squash=.82); s.box((291, 312, 852), (14, 18, 13), 5); s.box((291, 364, 856), (14, 16, 13), 5)
    # the free arm
    s.part("sleeve", ARM_R, 420, k=12, hull="fs")
    s.loft([(322, 365, 432, 670, 782), (365, 382, 462, 660, 788), (420, 400, 488, 656, 784), (470, 414, 500, 662, 778)], n=2.2, rnd=12)
    for r in (392, 424): s.loft([(r - 9, 384, 492, 654, 790), (r + 9, 390, 496, 654, 790)], n=2.2, rnd=9, k=10)
    s.part("cuff", FORE_R, 180, k=3); s.loft([(440, 404, 504, 654, 780), (470, 408, 510, 656, 782), (504, 424, 508, 660, 776)], n=2.2, rnd=7)
    s.part("glove", FORE_R, 420, k=9, step=3)
    s.loft([(488, 440, 500, 668, 752), (520, 442, 514, 652, 756), (555, 450, 516, 650, 756)], n=2.3, rnd=12)
    for i, y in enumerate((668, 690, 713, 736)): s.cap((492, 548, y), (494 - i, 588 - abs(i - 1.3) * 5, y), 13, 11)
    s.cap((462, 520, 660), (456, 562, 656), 12, 10)
    # the gun arm: a sleeve that ends inside the gun
    s.part("gunsleeve", ARM_L, 340, k=14, hull=None, step=4)
    s.cap((172, 340, 716), (126, 408, 712), 46, 44); s.cap((128, 410, 712), (124, 424, 650), 42, 38)
    for a in (0, 1):
        leg = (LEG_L, LEG_R)[a]; m = (lambda x: x) if a == 0 else (lambda x: 583 - x); r = lambda p, q: tuple(sorted((m(p), m(q))))
        s.part("boot%d" % a, leg, 420, k=4)
        s.loft([(640, *r(152, 250), 655, 783), (690, *r(154, 252), 655, 783), (712, *r(142, 256), 632, 788), (742, *r(128, 258), 604, 790)], n=2.5, rnd=8)
        s.loft([(660, *r(148, 252), 650, 787), (678, *r(148, 253), 650, 787)], n=2.4, rnd=5, k=2)
        s.loft([(742, *r(125, 259), 599, 791), (767, *r(125, 259), 599, 791)], n=2.8, rnd=5, k=2)
    hero_moves(s, 2.0)
    s.far = False
    for p in s.parts: p.lod = False
    s.build()


def hero_moves(s, H):
    """He walks away from us up the hall. The gun arm stays level; the game adds the recoil."""
    S, C, T = math.sin, math.cos, math.tau
    def pose(y=0, body=(0, 0, 0), head=(0, 0, 0), ll=(0, 0, 0), lr=(0, 0, 0), ly=0, ry=0, ar=(0, 0, 0), fr=(0, 0, 0), al=(0, 0, 0), bell=(0, 0, 0), clap=(0, 0, 0), tail=(0, 0, 0), root=(0, 0, 0), sq=1, z=0, lz=0, rz=0):
        return dict(root=dict(t=(0, y * H, z * H), r=root), body=dict(r=body, s=(1 / math.sqrt(sq), sq, 1 / math.sqrt(sq))), head=dict(r=head), leg_l=dict(r=ll, t=(0, ly * H, lz * H)), leg_r=dict(r=lr, t=(0, ry * H, rz * H)), arm_r=dict(r=ar), fore_r=dict(r=fr), arm_l=dict(r=al), bell=dict(r=bell), clapper=dict(r=clap), tail=dict(r=tail))
    def walk(t):
        a = T * t; h = abs(S(a))
        return pose(y=.022 * h, sq=.975 + .04 * h, body=(7, 6 * S(a), 3.5 * S(a)), head=(-5, -5 * S(a), -3 * S(a)), ll=(-30 * S(a), 0, 0), lr=(30 * S(a), 0, 0), ly=.055 * max(0, C(a)), ry=.055 * max(0, -C(a)),
            ar=(26 * S(a) - 14, 0, 10), fr=(-32, 0, -4), bell=(7 * C(2 * a) - 4, 0, 7 * S(a - .6)), clap=(8 * C(2 * a - .8), 0, 20 * S(a - 1.1)), tail=(4 * C(2 * a), 0, 4 * S(a - .5)))
    def ring(t):
        """Heaves the bell round and lets the clapper fly."""
        w = moves.key(t, (0, 0), (.18, 1), (.42, -.7), (1, 0)); g = math.exp(-t * 3.2) * S(t * 26)
        return pose(y=-.03 * max(0, w) + .05 * max(0, -w), sq=1 - .07 * w, body=(16 * w, 0, 0), head=(-18 * w, 0, 0), ar=(-30 - 110 * max(0, -w), 0, 24), fr=(-30, 0, 0), ll=(0, 0, -7), lr=(0, 0, 7), bell=(-34 * w + 16 * g, 0, 9 * g), clap=(46 * g, 0, 34 * g), tail=(10 * w, 0, 0))
    def hurt(t):
        w = (1 - t) ** 2
        return pose(z=.05 * w, body=(-20 * w, 0, 7 * w), head=(-16 * w, 0, 0), ar=(-40 * w, 0, 34 * w), bell=(14 * S(t * 16) * w, 0, 0), clap=(0, 0, 30 * S(t * 20) * w), ll=(-12 * w, 0, 0), lr=(10 * w, 0, 0))
    def idle(t):
        a = T * t
        return pose(sq=1 + .012 * S(a), body=(3, 0, 1.5 * S(a * .5) * 0), head=(2 * S(a), 0, 0), ar=(-6 + 3 * S(a), 0, 8), fr=(-14, 0, 0), bell=(2 * S(a), 0, 0), clap=(0, 0, 5 * S(a)))
    def cheer(t):
        a = T * t; h = abs(S(a))
        return pose(y=.09 * h, sq=.94 + .1 * h, ar=(0, 0, 150), fr=(0, 0, 20 * S(2 * a)), head=(-12, 0, 8 * S(a)), bell=(10 * S(2 * a), 0, 10 * S(a)), clap=(0, 0, 34 * S(2 * a)), ll=(0, 0, -10 * h), lr=(0, 0, 10 * h))
    def fall(t):
        f = moves.ease(t * 1.3)
        return pose(y=-.20 * f, body=(24 * f, 0, 10 * f), head=(30 * f, 12 * f, 0), root=(18 * f, 0, 8 * f), ll=(70 * f, 0, -6), lr=(60 * f, 0, 10), ar=(-20 * f, 0, 14 * f), fr=(-50 * f, 0, 0), bell=(20 * S(t * 9) * (1 - t), 0, 0), clap=(0, 0, 40 * S(t * 12) * (1 - t)))
    s.clip("walk", 24, walk, beats=2); s.clip("ring", 16, ring, loop=False); s.clip("hurt", 8, hurt, loop=False); s.clip("idle", 16, idle, beats=4); s.clip("cheer", 24, cheer, beats=2); s.clip("fall", 14, fall, loop=False)


def hangs(bone, amp=26, ring=True):
    """Something on a chain that swings with the music, and goes right round in the big moves."""
    def f(clip, t):
        a = math.tau * t
        if clip == "walk": return {bone: dict(r=(10 * math.sin(2 * a), 0, amp * .5 * math.sin(a - .8)))}
        if clip in ("pull", "sway"): return {bone: dict(r=(14 * math.cos(2 * a), 0, amp * 1.9 * math.sin(a - .5)))}
        if clip == "star": return {bone: dict(r=(360 * t * 2 if ring else 40 * math.sin(2 * a), 0, 0))}
        if clip == "lunge": return {bone: dict(r=(-150 * moves.ease((t - .4) * 2.5) + 40 * moves.ease(t * 2.4), 0, 0))}
        return {}
    return f


def censer():
    s = Sculpt(P("05-censer"), "censer", 2.4, 317, 775, 1207, 78, 932, 1024, ALL, glow_cut=(150, 205))
    s.glow[:560] = 0; s.glow[:, 230:560] = 0; s.glow[:, 700:1340] = 0
    biped(s, (317, 520, 790), (317, 300, 790), (256, 360, 790), (378, 360, 790), (180, 395, 690), (430, 520, 790), (250, 800, 760), (384, 800, 760))
    s.bone("lamp", "fore_l", 131, 396, 632); LAMP = 9
    s.part("robe", BODY, 620, k=8)
    s.loft([(385, 250, 382, 738, 850), (450, 256, 376, 733, 846), (520, 246, 388, 728, 856), (640, 220, 420, 708, 888), (780, 188, 450, 692, 920), (840, 172, 463, 684, 936), (868, 192, 440, 700, 928)], n=2.25, rnd=8)
    s.path([(317 + 66 * math.cos(a), 441, 790 - 58 * math.sin(a)) for a in np.linspace(0, math.tau, 20)], 11, 14, 2, k=2)
    for r, q in ((490, 17), (533, 19)): s.ball((337, r, 722), q, k=2)
    s.loft([(548, 326, 350, 712, 738), (570, 318, 360, 706, 742), (630, 318, 362, 704, 742)], rnd=4, k=2)
    s.part("cape", BODY, 420, k=6); s.loft([(258, 262, 372, 735, 845), (300, 226, 404, 722, 862), (340, 208, 424, 726, 868), (405, 212, 420, 735, 866)], n=2.2, rnd=6)
    s.part("hood", HEAD, 760, k=8, step=3.5)
    s.loft([(76, 304, 330, 778, 806), (96, 284, 336, 768, 816), (130, 268, 352, 744, 832), (170, 250, 372, 686, 838), (215, 240, 382, 690, 846), (256, 234, 388, 712, 856), (276, 244, 376, 720, 856)], n=2.1, rnd=6)
    for x, y, r0, r1 in ((288, 716, 230, 325), (344, 716, 230, 322)): s.cap((x, r0, y + 8), (x, r1, y + 14), 13, 9)
    s.loft([(178, 292, 338, 640, 742), (230, 284, 346, 640, 760), (330, 292, 338, 640, 762)], n=2, rnd=8, cut=True, k=5)
    s.part("arm0", dict(a=ARM_L, b=FORE_L, axis=(-.8, -.6, 0), soft=60, at=(200, 390, 720)), 300, k=12, hull="f")
    s.cap((262, 366, 790), (196, 392, 716), 36, 40); s.cap((200, 396, 716), (178, 440, 690), 40, 38); s.cap((186, 470, 694), (196, 545, 700), 32, 9)
    s.part("hand0", FORE_L, 200, k=8, hull="f", step=3); s.cap((168, 386, 670), (134, 382, 640), 24, 26); s.cap((124, 378, 622), (118, 404, 618), 12, 10); s.cap((142, 378, 618), (140, 406, 616), 12, 10)
    s.part("lamp", LAMP, 560, k=2, hull="f", step=3.5)
    for i in range(4): s.ring((131, 412 + 24 * i, 628), 9, 4.5, "x" if i % 2 else "y")
    s.turned((130, 494, 624), (130, 586, 624), [(0, 8), (.12, 20), (.3, 24), (.5, 48), (.85, 62), (1, 56)], rnd=3)
    s.turned((130, 640, 624), (130, 700, 624), [(0, 58), (.2, 64), (.45, 52), (.8, 28), (1, 8)], rnd=3); s.ball((130, 712, 624), 15)
    for a in range(5): s.cap((130 + 52 * math.sin(a * 1.2566 + .6), 580, 624 + 52 * math.cos(a * 1.2566 + .6)), (130 + 52 * math.sin(a * 1.2566 + .6), 648, 624 + 52 * math.cos(a * 1.2566 + .6)), 5)
    s.part("gem", LAMP, 40, k=2, hull=None, step=4, paint=dict(stamp=(103, 592, 156, 650), planar=1, noao=1)); s.cap((130, 622, 624), (130, 606, 624), 27, 14); s.cap((130, 622, 624), (130, 640, 624), 27, 14)
    s.part("arm1", ARM_R, 340, k=12, hull="f"); s.cap((376, 366, 794), (404, 440, 792), 36, 40); s.cap((404, 440, 792), (436, 520, 794), 38, 40)
    s.part("hand1", FORE_R, 220, k=7, hull="f", step=3); s.cap((446, 530, 790), (452, 580, 788), 24, 26)
    for i, y in enumerate((768, 784, 800)): s.cap((456 + i * 6, 586, y), (460 + i * 5, 636, y + 2), 10, 7)
    for q in (0, 1):
        a, b, p = ((195, 307, LEG_L), (328, 439, LEG_R))[q]; s.part("shoe%d" % q, p, 140, k=8); s.loft([(840, a + 18, b - 10, 716, 834), (884, a + 5, b, 684, 836), (930, a, b, 660, 836)], n=2.6, rnd=8)
    moves.small(s, 2.0, hop=.55, arms=(.45, .8), stretch=.2, slim=.6, extra=hangs("lamp"))
    s.build()


def ramhorn():
    s = Sculpt(P("06-ramhorn"), "ramhorn", 1.8, 232, 800, 1310, 260, 720, 1024, [(160, 490, 305, 535), (548, 495, 590, 540)], gain=1.9)
    s.bone("root", None, 232, 720, 800); s.bone("body", "root", 232, 600, 840); s.bone("head", "body", 232, 440, 700)
    for n, c in (("leg_l", (95, 520, 745)), ("leg_r", (369, 520, 745)), ("back_l", (115, 560, 990)), ("back_r", (349, 560, 990))): s.bone(n, "root", *c)
    s.bone("tail", "body", 232, 425, 1000)
    s.part("body", 1, 900, k=16, step=5)
    s.loft([(300, 168, 296, 745, 830), (345, 110, 354, 692, 960), (440, 70, 394, 652, 1015), (540, 74, 390, 662, 1042), (600, 112, 352, 690, 1034), (640, 180, 284, 750, 985)], n=2.35, rnd=20)
    s.part("plate", 1, 460, k=4, hull="fs", step=4)
    s.loft([(300, 160, 304, 740, 830), (330, 104, 360, 700, 968), (400, 74, 390, 780, 968), (480, 66, 398, 790, 960), (494, 72, 392, 800, 950)], n=2.35, rnd=6)
    for x in (70, 394): s.ball((x, 445, 838), 15); s.ball((x, 445, 928), 15)
    s.part("head", 2, 520, k=12, step=3.5)
    s.loft([(440, 165, 299, 560, 690), (500, 148, 316, 536, 670), (560, 164, 300, 506, 640), (600, 172, 292, 503, 612), (628, 190, 274, 520, 588)], n=2.2, rnd=14)
    s.ball((232, 582, 524), (58, 42, 26)); s.ball((205, 586, 502), 12, cut=True, k=5); s.ball((259, 586, 502), 12, cut=True, k=5)
    for sg in (-1, 1): s.cap((232 + sg * 78, 478, 612), (232 + sg * 104, 470, 622), 17, 7)
    s.part("horn", 2, 1100, k=5, step=3.5, hull="s")
    # one great ram horn: a wide band rolling forward from the shoulders, over the brow, into a curl
    c, y0 = [], 520
    for i in range(34):
        u = i / 33; an = math.radians(-65 - 470 * u ** .92); r = 148 * (1 - u) ** .9 + 12
        c.append((232 + (0 if u < .5 else 14 * (u - .5)), y0 - 6 - 118 * (1 - u) ** 1.3 * .55 - r * math.sin(-an) * .82 * (1 if u < 2 else 1), 0, r, an, u))
    for i in range(30):
        u = i / 29; an = math.radians(28 + 455 * u); r = 172 * (1 - u) ** .72 + 14; w = 74 * (1 - u) + 30 * u; th = 62 * (1 - u) + 17 * u
        cx, cy = 612 - 92 * u, 432 + 20 * u
        s.box((232, cy - r * math.sin(an) * .86, cx + r * math.cos(an)), (w, th * .62, th * .62), rnd=th * .4, k=20)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 464 - x); r = lambda a, b: tuple(sorted((m(a), m(b))))
        s.part("fore%d" % q, 3 + q, 420, k=6, hull="fs")
        s.loft([(420, *r(66, 150), 690, 790), (490, *r(36, 152), 680, 800), (560, *r(46, 146), 692, 792), (640, *r(42, 150), 660, 776), (680, *r(30, 151), 620, 760), (720, *r(26, 152), 607, 764)], n=2.4, rnd=10)
        s.loft([(602, *r(34, 154), 652, 774), (642, *r(32, 156), 648, 776)], n=2.4, rnd=5, k=2); s.ball((m(90), 618, 652), 12, k=2)
        s.box((m(88), 705, 612), (4, 26, 26), 2, cut=True, k=5)
        s.part("hind%d" % q, 5 + q, 320, k=6, hull="fs")
        s.loft([(480, *r(74, 176), 900, 1040), (560, *r(66, 170), 930, 1044), (610, *r(62, 172), 945, 1054), (680, *r(62, 176), 940, 1056), (720, *r(58, 180), 936, 1057)], n=2.4, rnd=10)
        s.loft([(602, *r(58, 174), 942, 1056), (640, *r(58, 176), 942, 1056)], n=2.4, rnd=5, k=2)
    s.part("tail", 7, 90, k=8, hull=None); s.path([(232, 415, 990), (232, 470, 1040), (232, 575, 1066)], 17)
    moves.beast(s, 1.8); s.build()


def powderback():
    s = Sculpt(P("07-powderback"), "powderback", 3.4, 277, 745, 1257, 160, 842, 1024, [(270, 108, 324, 158), (775, 108, 826, 158), (1258, 108, 1306, 158), (246, 274, 316, 300), (640, 270, 662, 302)])
    biped(s, (277, 650, 745), (277, 380, 720), (120, 420, 750), (434, 420, 750), (76, 545, 750), (478, 545, 750), (175, 700, 745), (379, 700, 745), (278, 182, 780))
    s.part("body", BODY, 1100, k=14, step=5)
    s.loft([(300, 196, 358, 672, 830), (350, 150, 404, 640, 880), (420, 134, 420, 594, 892), (520, 124, 430, 567, 925), (590, 120, 436, 570, 918), (665, 116, 440, 578, 914)], n=2.2, rnd=16)
    s.loft([(575, 114, 440, 566, 916), (640, 112, 442, 566, 916)], n=2.3, rnd=5, k=3); s.box((281, 636, 570), (42, 34, 12), 7, k=2); s.box((281, 636, 556), (26, 19, 14), 4, cut=True, k=2); s.box((281, 430, 594), (38, 30, 12), 7, k=3)
    for a, b in ((165, 215), (397, 347)): s.path([(a, 352, 668), (b - (15 if a < 281 else -15), 400, 622), (b, 432, 604)], 17, k=3)
    s.part("kilt", BODY, 280, k=6, step=5); s.loft([(630, 108, 448, 608, 910), (700, 96, 460, 610, 900), (748, 116, 440, 616, 880)], n=2.3, rnd=5)
    s.part("head", HEAD, 620, k=10, step=3.5)
    s.loft([(238, 248, 312, 656, 716), (262, 226, 330, 632, 745), (310, 212, 346, 612, 744), (355, 211, 350, 612, 735), (390, 236, 322, 638, 705)], n=2.1, rnd=12)
    s.cap((232, 338, 624), (328, 338, 624), 17); s.cap((236, 334, 612), (232, 306, 606), 10, 2.5, k=2); s.cap((322, 334, 612), (328, 306, 606), 10, 2.5, k=2); s.cap((222, 262, 630), (336, 262, 630), 12)
    s.part("keg", BODY, 460, k=4, hull="fs"); s.loft([(186, 212, 344, 706, 830), (232, 202, 356, 698, 838), (292, 208, 350, 702, 834)], n=2, rnd=8)
    for r in (212, 244): s.loft([(r - 7, 200, 357, 697, 838), (r + 7, 200, 357, 697, 838)], n=2, rnd=4, k=2)
    s.loft([(180, 222, 334, 712, 826), (202, 208, 348, 702, 836)], n=2, rnd=8)
    for x, d in ((158, -1), (398, 1)):
        s.part("side%d" % (d > 0), BODY, 420, k=4, hull="f"); a, b = (x + d * 34, 290, 826), (x - d * 30, 372, 868)
        s.turned(a, b, [(0, 50), (.5, 64), (1, 52)], rnd=8); 
        for u in (.2, .8): c = [a[i] + (b[i] - a[i]) * u for i in range(3)]; e = [a[i] + (b[i] - a[i]) * (u + .12) for i in range(3)]; s.rod(tuple(c), tuple(e), 64, rnd=4, k=2)
        s.ball((x + d * 30, 276, 826), (46, 24, 44), k=12)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 554 - x)
        s.part("arm%d" % q, dict(a=(ARM_L, ARM_R)[q], b=(FORE_L, FORE_R)[q], axis=(0, 0, -1), soft=70, at=(m(80), 545, 750)), 620, k=22, hull="fs")
        s.ball((m(122), 408, 752), (54, 54, 60)); s.ball((m(92), 478, 756), (58, 58, 62)); s.ball((m(76), 548, 752), (54, 50, 58)); s.ball((m(66), 604, 736), (46, 46, 56))
        for i, y in enumerate((690, 714, 738, 762)): s.cap((m(64), 620, y), (m(78), 660, y - 4), 16, 14, k=8)
        s.cap((m(100), 590, 700), (m(116), 614, 690), 16, 13, k=8)
        leg = (LEG_L, LEG_R)[q]; r = lambda a, b: tuple(sorted((m(a), m(b)))); s.part("leg%d" % q, leg, 380, k=10)
        s.loft([(680, *r(116, 248), 672, 832), (760, *r(108, 248), 662, 836), (800, *r(96, 252), 636, 838), (840, *r(90, 252), 628, 838)], n=2.3, rnd=14)
        for i in range(4): s.ball((m(112 + 38 * i), 818, 642 + (6 if i in (0, 3) else 0)), (21, 20, 18), k=7)
    s.part("fuse", FLAME, 90, k=2, hull=None, step=3); s.path([(277, 190, 776), (276, 166, 778), (288, 150, 790), (298, 146, 798)], 6)
    s.part("spark", FLAME, 60, k=8, hull=None, step=3, paint=dict(stamp=(280, 116, 316, 156), planar=1, noao=1)); s.ball((297, 138, 800), 17); s.cap((297, 134, 800), (304, 108, 802), 13, 2)
    moves.small(s, 3.0, hop=.45, arms=(.75, .75), stretch=.15, slim=.55); s.build()


def doorman():
    s = Sculpt(P("08-doorman"), "doorman", 1.8, 283, 800, 1243, 138, 890, 1024, [(230, 366, 342, 414)])
    biped(s, (283, 740, 790), (283, 420, 790), (110, 470, 830), (456, 470, 830), (82, 545, 730), (486, 545, 730), (190, 760, 790), (380, 760, 790))
    s.part("door", BODY, 700, k=3, hull="f", step=4)
    s.loft([(138, 225, 345, 604, 672), (152, 184, 388, 602, 674), (190, 138, 430, 602, 676), (232, 114, 452, 602, 676), (280, 102, 465, 602, 676), (786, 100, 467, 602, 676)], n=9, rnd=5)
    for a, b in ((280, 338), (658, 712)):
        s.box((283, (a + b) / 2, 637), (201, (b - a) / 2, 48), 7, k=2)
        for x in (153, 285, 415): s.ball((x, (a + b) / 2, 590), 16, k=2)
    s.box((285, 388, 612), (92, 50, 24), 9, k=2); s.box((285, 388, 588), (70, 28, 22), 6, cut=True, k=3)
    for x, r in ((190, 180), (380, 180)): s.path([(x - 55, 200, 604), (x, 160, 603), (x + 45, 158, 603)] if x < 283 else [(x - 45, 158, 603), (x, 165, 603), (x + 50, 205, 604)], 20, k=8)
    s.part("eyes", BODY, 24, k=2, hull=None, step=4, paint=dict(stamp=(236, 372, 268, 408), planar=1, noao=1)); s.ball((251, 390, 612), (13, 15, 6)); s.ball((321, 390, 612), (13, 15, 6))
    s.part("coat", BODY, 560, k=8, step=5)
    s.loft([(412, 172, 396, 704, 895), (450, 150, 416, 692, 910), (580, 140, 428, 682, 925), (640, 128, 440, 682, 940), (755, 106, 460, 684, 950)], n=2.3, rnd=10); s.loft([(582, 134, 434, 684, 930), (632, 130, 440, 684, 936)], n=2.3, rnd=5, k=2); s.path([(200, 424, 868), (283, 420, 902), (366, 424, 868)], 13, k=5)
    s.part("head", HEAD, 420, k=16, hull="b")
    s.loft([(256, 250, 318, 775, 835), (290, 200, 368, 706, 880), (350, 168, 398, 688, 902), (432, 172, 396, 694, 900)], n=2.1, rnd=14)
    for x, r, y in ((180, 380, 850), (386, 385, 855), (230, 405, 895), (340, 402, 895), (285, 396, 905)): s.ball((x, r, y), 24)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 566 - x)
        s.part("arm%d" % q, (ARM_L, ARM_R)[q], 380, k=14, hull="f"); s.ball((m(98), 470, 832), (48, 52, 60)); s.cap((m(98), 505, 800), (m(84), 548, 742), 38, 36); s.cap((m(84), 548, 735), (m(84), 545, 668), 36, 32)
        for i, r in enumerate((512, 534, 556, 578)): s.cap((m(92), r, 660), (m(110), r, 640), 13, 12, k=5)
        a, b, p = ((112, 270, LEG_L), (303, 460, LEG_R))[q]; s.part("leg%d" % q, p, 260, k=10); s.loft([(745, a + 30, b - 10, 738, 874), (820, a + 18, b - 8, 716, 878), (850, a + 4, b, 692, 882), (890, a, b, 688, 884)], n=2.3, rnd=12)
    moves.small(s, 1.7, hop=.6, arms=(0, 0), stretch=0, slim=.6); s.build()


def raiser():
    s = Sculpt(P("09-raiser"), "raiser", 2.6, 265, 785, 1255, 245, 900, 1024, [(80, 38, 128, 108), (552, 38, 602, 108), (1416, 38, 1470, 108)], gain=1.3)
    s.glow = np.maximum(s.glow, ((s.paint[..., 1] > 190) & (s.paint[..., 0] < 215) & (s.paint[..., 2] < 120)) * (np.arange(s.H)[:, None] < 110))
    biped(s, (265, 760, 790), (265, 400, 740), (150, 470, 740), (408, 470, 810), (100, 500, 640), (440, 610, 790), (195, 800, 770), (361, 800, 770)); s.bone("staff", "fore_l", 106, 480, 580)
    s.part("coat", BODY, 900, k=12, step=5)
    s.loft([(318, 206, 330, 700, 846), (380, 146, 392, 674, 896), (470, 116, 420, 656, 932), (560, 122, 424, 655, 938), (660, 114, 434, 658, 944), (740, 94, 446, 655, 952), (804, 104, 440, 654, 952)], n=2.2, rnd=12)
    s.loft([(545, 116, 430, 650, 942), (580, 116, 432, 650, 944)], n=2.2, rnd=6, k=3); s.box((275, 590, 650), (24, 20, 10), 5, k=2); s.box((360, 620, 668), (42, 46, 22), 12, k=3); s.cap((228, 628, 640), (228, 690, 640), 28, 26, k=3)
    s.path([(180, 372, 690), (150, 350, 790), (265, 340, 880), (380, 350, 790), (350, 372, 690)], 30, k=16)
    s.part("head", HEAD, 760, k=8, step=3.5)
    s.loft([(244, 240, 290, 655, 715), (262, 222, 308, 640, 745), (300, 206, 324, 628, 762), (326, 198, 334, 606, 764)], n=2.1, rnd=5); s.loft([(312, 194, 338, 602, 768), (330, 190, 342, 598, 768)], n=2.1, rnd=6, k=2)
    s.rod((265, 278, 655), (265, 270, 634), 32, inner=20, rnd=4, k=2); s.ball((265, 275, 648), 22, k=2)
    s.loft([(325, 216, 316, 622, 745), (360, 210, 320, 616, 732), (400, 216, 314, 618, 700)], n=2.1, rnd=10); s.ball((265, 380, 606), (17, 20, 17), k=6)
    s.loft([(388, 206, 324, 612, 690), (430, 212, 318, 612, 690), (465, 226, 304, 618, 676), (492, 252, 278, 632, 660)], n=2, rnd=8)
    s.part("arm0", ARM_L, 320, k=14, hull="f"); s.cap((150, 470, 740), (92, 508, 660), 54, 48); s.cap((92, 508, 660), (100, 500, 640), 52, 46)
    s.part("fist", FORE_L, 180, k=7, hull=None, step=3); s.ball((104, 474, 586), (30, 34, 34))
    for i, r in enumerate((452, 468, 484, 500)): s.cap((86, r, 562), (122, r, 556), 10, 9, k=4)
    s.part("staff", 9, 420, k=2, hull="f", step=3.5)
    s.rod((106, 150, 578), (106, 860, 578), 8); s.turned((106, 108, 578), (106, 142, 578), [(0, 33), (.4, 30), (.8, 14), (1, 11)]); s.turned((106, 176, 578), (106, 236, 578), [(0, 9), (.3, 15), (.7, 13), (1, 9)]); s.turned((106, 832, 578), (106, 900, 578), [(0, 13), (.35, 18), (.55, 13), (.7, 24), (1, 27)]); s.path([(136, 128, 578), (152, 118, 578), (148, 102, 578), (140, 100, 578)], 5)
    s.part("green", 9, 90, k=8, hull=None, step=3, paint=dict(stamp=(86, 42, 122, 104), planar=1, noao=1)); s.ball((104, 90, 578), 17); s.cap((104, 84, 578), (105, 42, 578), 14, 2)
    s.part("arm1", ARM_R, 380, k=14, hull="fs"); s.loft([(420, 372, 428, 764, 872), (500, 390, 456, 750, 858), (570, 404, 480, 742, 852), (625, 410, 500, 735, 846)], n=2.1, rnd=14); s.loft([(572, 404, 500, 732, 850), (636, 408, 502, 734, 846)], n=2.1, rnd=12, k=4)
    s.part("hand1", FORE_R, 220, k=8, hull="fs", step=3); s.cap((456, 640, 780), (456, 672, 780), 30, 28)
    for i, y in enumerate((752, 770, 788, 804)): s.cap((456, 676, y), (456 - 4, 716, y), 11, 8)
    for i, (x, r, y) in enumerate(((168, 476, 668), (194, 548, 652), (142, 632, 652), (162, 712, 650), (396, 716, 668), (362, 484, 670), (418, 452, 800), (180, 372, 838), (368, 382, 842), (150, 440, 890), (258, 352, 890), (400, 470, 900), (330, 480, 936), (265, 620, 948), (170, 720, 944), (380, 720, 940))):
        s.part("candle%d" % i, BODY if i != 6 else ARM_R, 60, k=2, hull=None, step=4, lod=14, paint=dict(stamp=(143, 452, 193, 510), planar=1, noao=1)); s.rod((x, r, y), (x, r - 34, y), 16, rnd=4); s.rod((x, r + 14, y), (x, r - 4, y), 24, rnd=3)
    for q in (0, 1): a, b, p = ((139, 252, LEG_L), (301, 421, LEG_R))[q]; s.part("shoe%d" % q, p, 180, k=8); s.loft([(780, a + 12, b - 6, 736, 850), (840, a + 6, b - 3, 700, 850), (866, a, b, 676, 854), (900, a, b, 670, 854)], n=2.4, rnd=8)
    def extra(c, t):
        a = math.tau * t
        if c in ("pull", "sway"): return dict(arm_l=dict(r=(-22 - 22 * math.cos(2 * a), 0, 0)), staff=dict(r=(20 + 20 * math.cos(2 * a), 0, 0), t=(0, .12 * (1 - math.cos(2 * a)), 0)))
        if c == "star": return dict(arm_l=dict(r=(-70, 0, 0)), staff=dict(r=(50, 0, 0)))
        return dict(staff=dict(r=(0, 0, 0)))
    moves.small(s, 2.0, hop=.5, arms=(.2, .8), stretch=.1, slim=.6, extra=extra); s.build()


def candlemaker():
    s = Sculpt(P("11-candlemaker"), "candlemaker", 6.4, 303, 790, 1238, 180, 831, 1024, [(272, 276, 334, 338), (704, 280, 733, 335), (222, 412, 395, 500), (636, 420, 688, 500),
        (40, 170, 170, 330), (580, 170, 700, 315), (1370, 170, 1485, 318), (220, 178, 385, 254), (720, 178, 872, 258), (1138, 180, 1305, 262), (345, 596, 425, 708)], gain=1.25)
    biped(s, (303, 700, 790), (303, 345, 790), (150, 440, 800), (450, 430, 820), (60, 490, 720), (500, 540, 810), (206, 720, 790), (407, 720, 790)); s.bone("ladle", "fore_l", 97, 460, 645); LAD = 9
    s.part("belly", BODY, 800, k=8, step=6)
    s.loft([(360, 190, 416, 690, 890), (430, 142, 464, 662, 926), (540, 116, 480, 642, 956), (650, 126, 478, 640, 946), (712, 152, 466, 660, 910)], n=2.15, rnd=14)
    s.loft([(534, 112, 484, 640, 960), (566, 112, 484, 640, 960)], n=2.15, rnd=5, k=2); s.loft([(672, 128, 482, 642, 942), (704, 138, 474, 650, 930)], n=2.15, rnd=5, k=2)
    s.loft([(348, 160, 446, 688, 878), (386, 156, 450, 684, 880)], n=2.05, rnd=7, k=2)
    for i in range(12): a = math.tau * i / 12; s.ball((303 + 146 * math.cos(a), 368, 782 + 97 * math.sin(a)), 8, k=1)
    s.part("apron", BODY, 520, k=6, hull="fs", step=5); s.loft([(540, 180, 440, 636, 700), (640, 166, 458, 624, 712), (732, 156, 466, 619, 716)], n=4, rnd=8)
    s.part("furnace", BODY, 420, k=4, hull=None, step=4)
    s.loft([(402, 262, 348, 676, 740), (424, 236, 376, 660, 740), (470, 220, 394, 648, 740), (516, 214, 402, 640, 740)], n=4, rnd=6); s.loft([(424, 262, 350, 630, 690), (450, 244, 372, 620, 684), (498, 232, 384, 620, 676)], n=4, rnd=6, cut=True, k=3)
    s.rod((214, 506, 646), (402, 506, 646), 10, k=3)
    s.part("fire", BODY, 150, k=6, hull=None, step=5, paint=dict(stamp=(226, 452, 392, 498), planar=1, noao=1)); s.box((308, 484, 678), (76, 18, 18), 8)
    for x, r in ((268, 466), (306, 462), (342, 468)): s.ball((x, r, 672), 14, k=4)
    s.part("tap", BODY, 280, k=6, hull="f", step=3.5); s.rod((308, 570, 646), (308, 570, 626), 32, rnd=5); s.cap((308, 566, 640), (308, 568, 604), 19); s.cap((308, 568, 604), (308, 602, 600), 18, 15); s.cap((276, 526, 612), (342, 526, 612), 9); s.ball((276, 526, 612), 13); s.ball((342, 526, 612), 13); s.cap((308, 526, 612), (308, 556, 612), 12)
    s.part("straps", BODY, 440, k=3, hull=None, step=4)
    for q in (0, 1):
        m = (lambda x: x) if q == 0 else (lambda x: 606 - x)
        s.path([(m(190), 540, 640), (m(200), 470, 662), (m(222), 400, 690), (m(228), 372, 760), (m(224), 380, 860), (m(214), 440, 930), (m(208), 520, 958), (m(206), 580, 955)], 15); s.ball((m(190), 545, 636), 17); s.ring((m(188), 528, 634), 20, 6, "y"); s.ring((m(214), 505, 952), 22, 7, "y")
    s.part("head", HEAD, 650, k=4, step=4)
    s.loft([(262, 232, 376, 724, 860), (330, 228, 384, 720, 866), (350, 214, 392, 712, 872)], n=2.05, rnd=6); s.loft([(258, 222, 383, 717, 870), (282, 222, 383, 717, 870)], n=2.05, rnd=8, k=2)
    s.rod((303, 307, 735), (303, 307, 704), 34, inner=24, rnd=4, k=2); s.ball((303, 307, 728), 27, k=2)
    s.part("crown", HEAD, 850, k=9, step=3.5, hull=None, paint=dict(stamp=(281, 218, 323, 262), planar=0, rep=5, axis=2, flip=1, noao=1))
    s.ring((303, 256, 794), 70, 15, "z")
    C = []
    for i in range(9):
        a = math.tau * i / 9 - math.pi / 2; x, y = 303 + 66 * math.cos(a), 794 + 64 * math.sin(a); h = 46 if i % 2 == 0 else 26
        s.rod((x, 262, y), (x, 262 - h, y), 19, rnd=5); s.cap((303 + 82 * math.cos(a + .3), 262, 794 + 80 * math.sin(a + .3)), (303 + 82 * math.cos(a + .3), 292 + 14 * (i % 3), 794 + 80 * math.sin(a + .3)), 9, 6); C.append((x, 262 - h, y))
    for i, c in enumerate(C):
        s.part("flame%d" % i, HEAD, 50, k=8, hull=None, step=3.5, paint=dict(stamp=(287, 180, 317, 220), planar=1, noao=1)); s.ball((c[0], c[1] - 12, c[2]), 11); s.cap((c[0], c[1] - 14, c[2]), (c[0], c[1] - 40, c[2]), 9, 1.5)
    s.part("arm0", ARM_L, 480, k=16, hull="f", step=5); s.cap((160, 440, 805), (84, 486, 740), 58, 52); s.cap((84, 486, 740), (66, 490, 700), 54, 50); s.rod((70, 488, 726), (52, 492, 694), 64, rnd=8, k=4)
    s.part("fist0", FORE_L, 420, k=8, hull=None, step=4); s.ball((92, 458, 664), (46, 54, 40))
    for i, r in enumerate((424, 446, 468, 490)): s.cap((78, r, 624), (124, r, 616), 14, 13, k=5)
    s.part("ladle", LAD, 620, k=3, hull=None, step=4)
    s.rod((94, 290, 646), (94, 645, 642), 15); s.rod((94, 380, 646), (94, 402, 646), 23, rnd=5); s.rod((94, 624, 642), (94, 645, 642), 22, rnd=5); s.ring((97, 672, 642), 28, 9, "y"); s.turned((93, 288, 648), (93, 262, 648), [(0, 18), (1, 24)])
    s.ball((93, 206, 650), (74, 74, 68)); s.ball((93, 178, 638), (62, 62, 58), cut=True, k=4)
    s.box((93, 116, 640), (110, 38, 110), 2, rot=(16, 0, 0), cut=True, k=4)
    s.part("molten", LAD, 160, k=8, hull=None, step=4, paint=dict(stamp=(60, 200, 150, 250), planar=1, noao=1)); s.ball((94, 206, 640), (58, 16, 54)); s.cap((132, 224, 612), (134, 300, 606), 13, 9); s.ball((134, 306, 606), 11)
    s.part("arm1", ARM_R, 520, k=18, hull="fs", step=5); s.loft([(385, 424, 470, 780, 880), (470, 436, 528, 752, 886), (560, 474, 561, 746, 882)], n=2.1, rnd=20); s.loft([(504, 456, 556, 744, 890), (550, 470, 562, 742, 888)], n=2.1, rnd=7, k=4)
    s.part("fist1", FORE_R, 360, k=9, hull="fs", step=4); s.loft([(560, 484, 556, 742, 850), (600, 484, 564, 730, 846), (635, 488, 566, 728, 842)], n=2.1, rnd=16)
    for i, y in enumerate((742, 768, 794, 820)): s.cap((538, 630, y), (528, 672 - 4 * abs(i - 1.5), y), 15, 12)
    s.cap((498, 600, 736), (494, 640, 730), 14, 11)
    for x, y in ((166, 800), (470, 806)): s.part("ring%d" % (x > 300), BODY, 160, k=3, hull=None, step=4, paint=dict(stamp=(135, 385, 195, 425))); s.path([(x - 28, 400, y), (x, 386, y + 44), (x + 26, 408, y + 50), (x + 24, 430, y + 10), (x - 4, 428, y - 20), (x - 28, 402, y - 6)], 11)
    for q in (0, 1):
        a, b = ((132, 280), (332, 482))[q]; s.part("leg%d" % q, (LEG_L, LEG_R)[q], 420, k=4, step=5)
        s.loft([(690, a + 18, b - 8, 725, 858), (780, a + 8, b - 6, 714, 862)], n=2.3, rnd=8); s.loft([(770, a, b, 706, 868), (806, a, b, 706, 868)], n=2.3, rnd=6, k=2); s.loft([(806, a - 1, b + 1, 703, 870), (831, a - 1, b + 1, 703, 870)], n=2.4, rnd=5, k=2)
    # the heavy pieces that make him wide: iron shoulder caps with brass rims, a thick riveted collar
    for n, sh, arm in (("cap0", (126, 418, 806), ARM_L), ("cap1", (482, 414, 818), ARM_R)):
        d = -1 if sh[0] < 300 else 1; s.part(n, arm, 270, k=5, hull=None, step=5)
        s.ball(sh, (84, 68, 86)); s.box((sh[0] - d * 6, sh[1] + 66, sh[2]), (120, 40, 120), 6, rot=(0, 0, d * -16), cut=True, k=5)
        s.path([(sh[0] + 85 * math.cos(u), sh[1] + 20 + d * 20 * math.cos(u), sh[2] + 86 * math.sin(u)) for u in np.linspace(0, math.tau, 13)], 11, k=3)
    s.part("collar", BODY, 300, k=3, hull=None, step=5); s.ring((303, 368, 784), 152, 17, "z", squash=.69)
    for i in range(10): u = math.tau * (i + .5) / 10; s.ball((303 + 158 * math.cos(u), 362, 784 + 111 * math.sin(u)), 13, k=2)
    # the front: a rolled brass arch round the pot, wax running over its lip, a hem and wax spills that stand off the leather
    s.part("mouth", BODY, 260, k=3, hull=None, step=4, paint=dict(noside=1)); s.path([(212, 508, 640), (214, 462, 640), (236, 424, 646), (272, 402, 652), (308, 395, 654), (344, 402, 652), (380, 424, 646), (402, 462, 640), (404, 508, 640)], 13)
    s.part("spill", BODY, 150, k=9, hull=None, step=4, paint=dict(stamp=(226, 452, 392, 498), planar=1, noao=1))
    for x, r, w in ((232, 552, 10), (256, 520, 8), (384, 572, 11)): s.cap((x, 500, 632), (x, r, 624), w, w * .75); s.ball((x, r, 624), w * 1.15)
    s.cap((236, 500, 636), (380, 500, 636), 9)
    s.part("hem", BODY, 240, k=6, hull=None, step=5, paint=dict(noside=1)); s.path([(172, 600, 632), (160, 700, 622), (166, 728, 618), (308, 734, 612), (450, 728, 618), (460, 700, 622), (446, 600, 632)], 9)
    s.cap((399, 618, 624), (399, 682, 616), 11, 13); s.cap((384, 640, 622), (414, 640, 622), 9); s.ball((362, 672, 616), 11)
    boss_moves(s, 6.4)
    for p in s.parts: p.lod = False
    s.build()


def boss_moves(s, H):
    S, C, T, K, E = math.sin, math.cos, math.tau, moves.key, moves.ease
    def P(y=0, z=0, r=(0, 0, 0), b=(0, 0, 0), h=(0, 0, 0), al=(0, 0, 0), fl=(0, 0, 0), ar=(0, 0, 0), fr=(0, 0, 0), ll=(0, 0, 0), lr=(0, 0, 0), ly=0, ry=0, sq=1, lad=(0, 0, 0)):
        w = 1 / math.sqrt(sq); return dict(root=dict(t=(0, y * H, z * H), r=r), body=dict(r=b, s=(w, sq, w)), head=dict(r=h), arm_l=dict(r=al), fore_l=dict(r=fl), arm_r=dict(r=ar), fore_r=dict(r=fr), leg_l=dict(r=ll, t=(0, ly * H, 0)), leg_r=dict(r=lr, t=(0, ry * H, 0)), ladle=dict(r=lad))
    def walk(t):
        a = T * t
        return P(y=.02 * abs(S(a)), r=(0, 0, 5 * S(a)), b=(5, 7 * S(a), 0), h=(-4, -6 * S(a), -5 * S(a)), ll=(-24 * S(a), 0, 0), lr=(24 * S(a), 0, 0), ly=.05 * max(0, C(a)), ry=.05 * max(0, -C(a)), al=(8 * S(a), 0, 0), ar=(-26 * S(a), 0, 12), sq=.98 + .03 * abs(S(a)))
    def dance(t):
        """Conducts the hall: ladle up on one, belly low on two."""
        a = T * t; k = K(t * 2 % 1, (0, 0), (.5, 1), (1, 0)); q = 1 if t < .5 else -1
        return P(y=.03 * k, r=(0, 0, 7 * q * k), b=(0, 9 * q * k, 0), h=(-6 * k, 0, -8 * q * k), al=(-50 * k, 0, -30 * k), ar=(0, 0, 30 + 90 * k), fr=(0, 0, 20 * k), ly=.05 * k * (q < 0), ry=.05 * k * (q > 0), sq=.93 + .10 * k, lad=(20 * k, 0, 0))
    def slam(t):
        w = K(t, (0, 0), (.5, 1), (.62, 0), (1, 0)); g = K(t, (0, 0), (.5, 0), (.64, 1), (.8, 1), (1, 0))
        return P(y=.03 * w - .02 * g, b=(-14 * w + 26 * g, -12 * w, 0), h=(-10 * w + 12 * g, 0, 0), al=(-120 * w - 40 * g, 0, -14 * w), lad=(-14 * w + 92 * g, 0, 0), ar=(-20 * w, 0, 30 * w + 40 * g), sq=1 + .05 * w - .08 * g)
    def pour(t):
        w = K(t, (0, 0), (.3, 1), (.8, 1), (1, 0)); q = K(t, (0, -1), (.3, -1), (.8, 1), (1, 0))
        return P(b=(4 * w, 26 * q * w, 0), h=(0, -10 * q * w, 0), al=(-70 * w, 24 * q * w, -10 * w), lad=(40 * w, 0, 50 * w), ar=(-10 * w, 0, 24 * w))
    def roar(t):
        w = K(t, (0, 0), (.25, .6), (.4, -1), (.85, -1), (1, 0)); sh = S(t * 60) * max(0, -w) * 2
        return P(y=.02 * max(0, -w), b=(18 * max(0, w) - 14 * max(0, -w), sh, 0), h=(-24 * max(0, -w) + sh, 0, 0), al=(-30 * max(0, -w), 0, -60 * max(0, -w)), ar=(0, 0, 100 * max(0, -w)), fr=(0, 0, 20 * max(0, -w)), sq=1 - .1 * max(0, w) + .07 * max(0, -w))
    def die(t):
        f = E(t * 1.2 - .2); return P(y=-.30 * f, r=(-14 * S(T * min(.5, t)), 0, 10 * S(t * 18) * (1 - t)), b=(30 * f, 0, 14 * f), h=(40 * f, 20 * f, 0), al=(-60 * (1 - f) * S(t * 9), 0, -20 * f), ar=(40 * f, 0, 30 * f), ll=(60 * f, 0, -10), lr=(50 * f, 0, 14), sq=1 - .5 * f, lad=(80 * f, 0, 0))
    def dazed(t): a = T * t; return P(y=-.02, r=(0, 0, 5 * S(a)), b=(18, 0, 6 * C(a)), h=(20 + 6 * S(a), 16 * S(a), 12 * C(a)), al=(20, 0, 0), ar=(20, 0, 6), sq=.93)
    s.clip("walk", 24, walk, beats=4); s.clip("dance", 24, dance, beats=4); s.clip("slam", 24, slam, loop=False); s.clip("pour", 20, pour, loop=False); s.clip("roar", 24, roar, loop=False); s.clip("die", 24, die, loop=False); s.clip("stun", 12, dazed, beats=2)


def gun(kind):
    """The chain gun from the gear sheet and the shapes it grows into. Muzzle to the left on the sheet; the game turns it up the hall."""
    s = Sculpt(P("03-hero-gear"), "gun_" + kind, 1.35, 560, 200, 560, 0, 740, 512, [(545, 150, 622, 228), (424, 228, 694, 440)], glow_cut=(150, 215))
    s.mask[:, 900:] = False; s.sd = (nd.distance_transform_edt(~s.mask) - nd.distance_transform_edt(s.mask)).astype(np.float32); s.feet = 200
    s.views = {"f": (0, s.fx, 1, 1, -1), "b": (0, s.fx, 1, 1, 1)}
    s.bone("body", None, 560, 200, 200); s.bone("barrels", "body", 300, 200, 200); s.bone("crank", "body", 716, 195, 200)
    metal = dict(stamp=(340, 128, 470, 172), rep=3, axis=0)
    s.part("receiver", 0, 700, k=4, hull="f", step=4)
    s.box((545, 196, 200), (88, 88, 74), 16); s.rod((630, 190, 200), (690, 190, 200), 70, rnd=8, k=3); s.box((590, 300, 200), (46, 50, 40), 10, k=6); s.box((440, 230, 200), (80, 40, 52), 10, k=4)
    for d in (-1, 1):
        s.rod((582, 188, 200 + d * 66), (582, 188, 200 + d * 86), 42, inner=28, rnd=4, k=2); s.ball((582, 188, 200 + d * 72), 29, k=2)
        for x in (536, 634):
            for r in (150, 232): s.ball((x, r, 200 + d * 73), 11, k=2)
    s.path([(405, 130, 200), (402, 70, 200), (425, 56, 200), (570, 56, 200), (584, 74, 200), (582, 125, 200)], 17, k=3); s.cap((440, 57, 200), (550, 57, 200), 27, k=3)
    s.part("crank", 2, 260, k=4, hull="f", step=4); s.rod((688, 170, 200), (722, 170, 200), 17); s.cap((722, 160, 200), (722, 265, 200), 17); s.cap((745, 262, 200), (838, 258, 200), 21, 35); s.cap((722, 262, 200), (760, 262, 200), 12)
    s.part("belt", 0, 620, k=3, hull=None, step=4)
    s.path([(442, 250, 150), (470, 330, 138), (530, 412, 140), (610, 432, 150), (665, 370, 160), (650, 280, 170)], 20)
    s.part("rounds", 0, 520, k=1, hull="f", step=4)
    for x, r, a in ((470, 262, 10), (482, 306, 6), (500, 348, -12), (522, 384, -24), (552, 412, -34), (592, 424, -52)):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); s.cap((x - 24 * c, r - 24 * d * .5, 122), (x + 26 * c, r - 26 * d + 8 * d, 122), 15, 16)
    B = lambda n=500: s.part("barrel", 1, n, k=3, hull=None, step=4, paint=metal)
    def tube(y, r, sy, R, inner, a=130, b=360): s.rod((a, r, sy), (b, r, sy), R, inner=0, rnd=4); s.rod((a - 8, r, sy), (a + 26, r, sy), R + 7, rnd=5, k=2); s.rod((a - 30, r, sy), (a + 70, r, sy), inner, rnd=2, cut=True, k=2)
    if kind in ("chain", "rapid"):
        n, off, R = (4, 48, 36) if kind == "chain" else (7, 72, 27)
        B(3400 if kind == "chain" else 4600)
        for i in range(n): a = math.tau * (i + .5) / n; tube(0, 200 + off * math.sin(a), 200 + off * math.cos(a), R, R * .62, 130 if kind == "chain" else 90)
        s.rod((248, 200, 200), (340, 200, 200), off + R + 14, rnd=8, k=3); s.rod((120, 200, 200), (440, 200, 200), 30, k=3)
        if kind == "rapid": s.rod((150, 200, 200), (178, 200, 200), off + R + 10, rnd=5, k=2)
        for i in range(8): a = math.tau * i / 8; s.ball((294, 200 + (off + R + 13) * math.sin(a), 200 + (off + R + 13) * math.cos(a)), 13, k=2)
    elif kind == "fan":       # three flared horns, spread like fingers
        B(3400)
        for i, d in enumerate((-1, 0, 1)):
            a0, a1 = (360, 200, 200 + d * 34), (110 + 26 * abs(d), 200, 200 + d * 128)
            s.turned(a0, a1, [(0, 34), (.55, 36), (.8, 48), (1, 78)], rnd=5, wall=10)
        s.rod((330, 200, 200), (400, 200, 200), 86, rnd=10, k=6)
    elif kind == "heavy":     # one great bell-mouthed cannon
        B(3000); s.turned((420, 200, 200), (70, 200, 200), [(0, 92), (.2, 98), (.5, 84), (.72, 90), (.9, 122), (1, 134)], rnd=8, wall=30)
        for x in (360, 250, 170): s.rod((x, 200, 200), (x + 26, 200, 200), 102, rnd=7, k=3)
    elif kind == "lens":      # brass rails round a burning lens
        B(2600)
        for i in range(3): a = math.tau * i / 3 + math.pi / 2; s.cap((400, 200 + 50 * math.sin(a), 200 + 50 * math.cos(a)), (120, 200 + 84 * math.sin(a), 200 + 84 * math.cos(a)), 20, 14)
        s.ring((170, 200, 200), 84, 15, "x"); s.ring((290, 200, 200), 66, 13, "x"); s.rod((360, 200, 200), (420, 200, 200), 74, rnd=8, k=4)
        s.part("glass", 1, 160, k=2, hull=None, step=5, paint=dict(stamp=(556, 164, 608, 212), planar=1, noao=1)); s.ball((170, 200, 200), (26, 70, 70)); s.ball((300, 200, 200), (20, 44, 44))
    for p in s.parts: p.lod = False
    s.clip("still", 1, lambda t: {}); s.build()
def gun_chain(): gun("chain")
def gun_rapid(): gun("rapid")
def gun_fan(): gun("fan")
def gun_heavy(): gun("heavy")
def gun_lens(): gun("lens")


if __name__ == "__main__":
    for n in sys.argv[2:] or ["cinderling"]:
        t = time.time(); globals()[n](); print(f"  {time.time() - t:.1f}s")
