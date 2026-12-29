"""The finished models, built from the art sheets.
python3 tools/blender/models.py <folder with the sheets> [names]      (needs: pip install bpy scipy pillow)"""
import sys
from sheetlib import *

DIR = sys.argv[1]
def P(n): return f"{DIR}/{n}.png"


def cinderling():
    s = Sheet(P("04-cinderling"), "04-cinderling", .9 * 1.36, 295, 760, 1241, 180, 818, 512, [((0, 0, 1536, 1024), "hot")])
    s.loft([(298, 265, 325, 730, 790), (312, 215, 377, 680, 840), (345, 168, 425, 636, 884), (430, 135, 456, 602, 918), (510, 160, 432, 626, 894), (550, 215, 375, 685, 838), (570, 260, 330, 730, 795)], HEAD, 570, rings=9, seg=12)
    s.loft([(552, 225, 366, 695, 828), (600, 192, 398, 655, 868), (670, 168, 422, 640, 881), (725, 185, 405, 660, 862), (760, 240, 350, 710, 812)], BODY, None, rings=6, seg=10)
    s.loft([(556, 150, 200, 745, 806), (590, 108, 214, 722, 830), (640, 82, 178, 716, 834), (675, 84, 160, 722, 830), (698, 108, 140, 752, 800)], ARM_L, 575, rings=6, seg=7)
    s.loft([(556, 390, 440, 745, 806), (590, 376, 482, 722, 830), (640, 412, 508, 716, 834), (675, 430, 506, 722, 830), (698, 450, 482, 752, 800)], ARM_R, 575, rings=6, seg=7)
    s.loft([(735, 190, 270, 710, 820), (770, 168, 277, 690, 830), (818, 162, 278, 674, 832)], LEG_L, 735, rings=4, seg=7, n=2.8, round_bottom=False)
    s.loft([(735, 320, 400, 710, 820), (770, 314, 422, 690, 830), (818, 313, 430, 674, 832)], LEG_R, 735, rings=4, seg=7, n=2.8, round_bottom=False)
    s.loft([(102, 292, 298, 768, 774), (130, 302, 330, 770, 796), (170, 300, 360, 750, 800), (205, 258, 356, 732, 806), (245, 226, 350, 726, 812), (280, 232, 362, 736, 806), (302, 262, 340, 750, 790)], FLAME, 300, rings=9, seg=6, n=2, glow=False)
    s.save()


def bellkeeper():
    s = Sheet(P("02-bellkeeper"), "02-bellkeeper", 2.0, 291, 697, 1207, 190, 767, 1024, [((235, 210, 345, 310), "hot"), ((600, 220, 645, 310), "hot")])
    B = "body"
    s.loft([(288, 235, 347, 640, 790), (330, 205, 380, 608, 802), (400, 178, 416, 575, 802), (500, 166, 424, 563, 806), (555, 165, 426, 562, 806)], group=B, rings=6, seg=14, round_bottom=False)
    s.loft([(535, 160, 428, 572, 800), (600, 138, 446, 572, 812), (660, 122, 460, 570, 818)], group=B, rings=4, seg=14, round_top=False, round_bottom=False)
    for a, b in ((118, 226), (355, 459)):
        out = a < 291
        s.loft([(290, a + (50 if out else 6), b - (6 if out else 50), 680, 750), (312, a + (22 if out else 0), b - (0 if out else 22), 655, 780), (345, a + 4, b - 2, 642, 795), (374, a, b - (40 if out else -2), 640, 798)], group=B, rings=5, seg=9, n=2.6, round_bottom=False)
    s.loft([(190, 270, 308, 685, 725), (200, 248, 332, 655, 748), (222, 230, 350, 636, 766), (260, 221, 358, 622, 776), (295, 216, 364, 622, 786), (312, 212, 366, 626, 790), (322, 225, 354, 640, 780)], group="head", rings=9, seg=14)
    s.tube((289, 262, 640), (289, 262, 614), 42, 40, group="head", seg=12, view="f")
    # the bell on the back, tilted like the sheet
    s.loft([(368, 250, 332, 812, 868), (385, 218, 364, 802, 880), (440, 190, 392, 794, 897), (490, 174, 408, 790, 915), (520, 158, 424, 790, 950), (560, 150, 432, 792, 938), (598, 178, 404, 800, 878), (614, 240, 342, 806, 846)], group="bell", rings=10, seg=16, n=2.1, back_bias=1.5)
    s.ball(290, 575, 868, 41, group="bell", ry=36, seg=10, back_bias=1.6)
    s.box(247, 335, 294, 372, 812, 872, group="bell", back_bias=1.4)
    # free arm
    s.loft([(335, 372, 440, 680, 770), (380, 385, 470, 662, 786), (440, 408, 498, 656, 782), (492, 420, 508, 658, 776)], group="arm", rings=6, seg=9)
    s.loft([(485, 440, 500, 660, 750), (530, 444, 514, 644, 758), (575, 455, 512, 655, 755), (598, 470, 505, 675, 735)], group="arm", rings=5, seg=8)
    # gun arm, lifted to point up the hall (front = low side px)
    s.loft([(330, 142, 214, 680, 770), (380, 100, 200, 662, 786), (440, 82, 186, 650, 780), (470, 100, 176, 670, 770)], group="gun", rings=6, seg=9)
    br, cuff = (55, 492, 150, 600), (52, 425, 165, 480)
    s.tube((128, 420, 750), (128, 420, 560), 62, 66, group="gun", seg=12, rect=(60, 440, 160, 475))
    s.tube((128, 420, 640), (128, 420, 600), 74, 74, group="gun", seg=12, rect=cuff)
    s.tube((128, 420, 758), (128, 420, 735), 70, 70, group="gun", seg=12, rect=cuff)
    s.tube((62, 420, 690), (20, 420, 690), 9, 9, group="gun", seg=6, rect=cuff)
    s.tube((22, 420, 690), (22, 370, 690), 9, 9, group="gun", seg=6, rect=cuff)
    s.ball(22, 362, 690, 17, group="gun", seg=7, rect=cuff)
    for i in range(6):
        a = math.tau * i / 6
        x, r = 128 + 36 * math.cos(a), 420 + 36 * math.sin(a)
        s.tube((x, r, 590), (x, r, 400), 17, 17, group="barrels", seg=7, rect=(1395, 1410 - 1000, 1405, 470))
    for q in (520, 425): s.tube((128, 420, q), (128, 420, q - 26), 60, 60, group="barrels", seg=12, rect=cuff)
    for a, b, g in ((126, 258, "leg_l"), (324, 457, "leg_r")):
        i0, i1 = (152, 252) if g == "leg_l" else (328, 432)
        s.loft([(640, i0, i1, 652, 786), (690, i0 + 2, i1 - 2, 656, 782), (705, a + 12, b - 8, 625, 786), (740, a, b, 602, 790), (767, a, b, 600, 791)], group=g, rings=6, seg=10, n=2.6, round_bottom=False)
    s.save({"body": (291, 600, 697), "head": (291, 318, 700), "bell": (291, 372, 820), "arm": (410, 350, 720), "gun": (170, 360, 720), "barrels": (128, 420, 560), "leg_l": (200, 640, 700), "leg_r": (385, 640, 700)}, face_away=True)


def censer():
    s = Sheet(P("05-censer"), "05-censer", 2.4, 317, 775, 1207, 78, 932, 768, [((78, 583, 184, 657), "hot"), ((566, 583, 674, 657), "hot"), ((1350, 583, 1458, 657), "hot")])
    s.loft([(78, 300, 330, 776, 808), (130, 265, 355, 745, 835), (180, 250, 365, 684, 838), (240, 234, 386, 702, 856), (272, 246, 374, 716, 858), (330, 282, 336, 722, 800)], HEAD, 290, rings=8, seg=10)
    s.loft([(265, 262, 370, 742, 845), (330, 208, 425, 728, 866), (395, 226, 418, 735, 862)], rings=5, seg=10, round_bottom=False)
    s.loft([(360, 245, 395, 738, 850), (450, 255, 376, 732, 848), (600, 226, 414, 712, 886), (800, 182, 454, 692, 926), (862, 194, 446, 700, 934)], rings=6, seg=12, round_bottom=False)
    s.tube((240, 372, 770), (165, 395, 672), 34, 40, ARM_L, 370, seg=8)
    s.ball(143, 386, 640, 28, ARM_L, 370, seg=7)
    s.tube((130, 400, 620), (130, 505, 620), 9, 9, ARM_L, 370, seg=5)
    s.loft([(500, 106, 152, 596, 642), (540, 78, 182, 568, 672), (577, 68, 191, 558, 682), (590, 82, 178, 570, 670), (645, 84, 178, 572, 668), (655, 67, 193, 557, 683), (690, 92, 168, 582, 658), (725, 116, 144, 606, 634)], ARM_L, 370, rings=9, seg=9, n=2)
    s.loft([(345, 362, 408, 765, 828), (430, 378, 440, 764, 836), (525, 388, 478, 755, 846), (560, 418, 478, 755, 830), (642, 440, 472, 768, 812)], ARM_R, 375, rings=7, seg=8)
    for a, b, p in ((195, 307, LEG_L), (328, 439, LEG_R)): s.loft([(850, a + 10, b - 4, 705, 832), (890, a + 4, b, 680, 836), (932, a, b, 660, 836)], p, 850, rings=4, seg=8, n=2.7, round_bottom=False)
    s.save()


def ramhorn():
    s = Sheet(P("06-ramhorn"), "06-ramhorn", 1.8, 232, 800, 1310, 260, 720, 768, [((165, 490, 208, 535), "hot"), ((262, 490, 305, 535), "hot"), ((548, 495, 590, 540), "hot")], gain=1.75)
    s.loft([(312, 160, 304, 740, 820), (345, 108, 358, 690, 950), (450, 76, 390, 650, 1012), (540, 90, 380, 660, 1045), (610, 125, 340, 690, 1030), (640, 190, 275, 760, 960)], rings=8, seg=14, n=2.5)
    s.loft([(260, 178, 288, 570, 715), (300, 168, 298, 500, 752), (350, 158, 306, 466, 740), (430, 152, 310, 448, 690), (490, 168, 300, 470, 605), (522, 200, 268, 505, 560)], HEAD, 480, rings=8, seg=12, n=2.8)
    s.loft([(440, 165, 305, 560, 670), (500, 148, 316, 540, 665), (560, 160, 304, 506, 655), (600, 174, 293, 503, 635), (632, 200, 264, 530, 590)], HEAD, 480, rings=6, seg=10)
    L = [(440, 60, 150, 690, 790), (490, 32, 150, 680, 800), (560, 44, 146, 690, 792), (640, 34, 156, 648, 776), (680, 28, 151, 614, 760), (720, 26, 152, 607, 764)]
    s.loft(L, LEG_L, 500, rings=7, seg=8, n=2.6, round_bottom=False)
    s.loft([(r, 464 - b, 464 - a, c, d) for r, a, b, c, d in L], LEG_R, 500, rings=7, seg=8, n=2.6, round_bottom=False)
    B = [(560, 65, 165, 930, 1044), (610, 62, 172, 945, 1054), (680, 62, 176, 940, 1056), (720, 58, 180, 936, 1057)]
    s.loft(B, LEG_R, 560, rings=5, seg=8, n=2.6, round_bottom=False)
    s.loft([(r, 464 - b, 464 - a, c, d) for r, a, b, c, d in B], LEG_L, 560, rings=5, seg=8, n=2.6, round_bottom=False)
    s.tube((232, 425, 1000), (232, 575, 1068), 24, 7, seg=6)
    s.save()


def powderback():
    s = Sheet(P("07-powderback"), "07-powderback", 3.4, 277, 745, 1257, 160, 842, 768, [((275, 112, 320, 156), "hot"), ((780, 112, 822, 156), "hot"), ((1262, 112, 1302, 156), "hot"), ((246, 274, 272, 300), "hot"), ((290, 274, 316, 300), "hot")])
    s.loft([(320, 180, 376, 660, 830), (400, 140, 416, 602, 880), (520, 126, 430, 567, 925), (590, 122, 436, 570, 916), (665, 118, 440, 578, 912)], rings=7, seg=14, round_bottom=False)
    s.loft([(640, 106, 450, 608, 908), (715, 95, 462, 611, 896), (742, 130, 428, 618, 870)], rings=4, seg=14, round_top=False, round_bottom=False)
    s.loft([(240, 245, 315, 655, 715), (265, 224, 332, 632, 745), (320, 204, 356, 610, 742), (360, 211, 352, 614, 735), (392, 240, 318, 640, 705)], HEAD, 390, rings=8, seg=12)
    s.loft([(183, 230, 326, 725, 812), (200, 205, 351, 702, 834), (290, 205, 352, 702, 834)], rings=4, seg=11, n=2, round_bottom=False)
    for x in (158, 398): s.ball(x, 330, 846, 58, ry=64, rz=62, seg=9, back_bias=1.4)
    L = [(365, 95, 170, 690, 812), (450, 36, 152, 700, 822), (540, 20, 132, 690, 816), (620, 19, 126, 656, 796), (678, 58, 104, 685, 770)]
    s.loft(L, ARM_L, 410, rings=7, seg=9)
    s.loft([(r, 554 - b, 554 - a, c, d) for r, a, b, c, d in L], ARM_R, 410, rings=7, seg=9)
    for a, b, p in ((90, 252, LEG_L), (302, 464, LEG_R)): s.loft([(690, a + 25 if p == LEG_L else a + 2, b - 2 if p == LEG_L else b - 25, 680, 830), (770, a + 12, b - 4, 655, 835), (842, a, b, 628, 839)], p, 710, rings=5, seg=9, n=2.6, round_bottom=False)
    s.tube((278, 188, 775), (292, 152, 795), 6, 6, FLAME, 188, seg=5)
    s.loft([(118, 298, 304, 802, 807), (138, 284, 311, 787, 812), (157, 288, 302, 790, 804)], FLAME, 188, rings=5, seg=6, n=2, stamp=(280, 118, 314, 156))
    s.save()


def doorman():
    s = Sheet(P("08-doorman"), "08-doorman", 1.8, 283, 800, 1243, 138, 890, 768, [((236, 370, 268, 410), "hot"), ((304, 370, 337, 410), "hot")])
    s.loft([(138, 225, 345, 602, 676), (160, 175, 398, 602, 676), (190, 138, 430, 602, 676), (225, 118, 450, 602, 676), (270, 102, 465, 602, 676), (786, 100, 467, 602, 676)], BODY, None, rings=7, seg=12, n=7, round_top=False, round_bottom=False)
    for a, b in ((276, 344), (655, 716)): s.box(86, 480, a, b, 588, 670, BODY, None)
    s.box(196, 380, 340, 438, 592, 640, BODY, None)
    s.loft([(410, 170, 398, 705, 900), (440, 150, 416, 692, 910), (600, 140, 428, 682, 935), (755, 106, 460, 686, 950)], rings=5, seg=11, round_bottom=False, back_bias=1.3)
    s.loft([(258, 250, 318, 775, 832), (290, 196, 372, 702, 876), (350, 166, 402, 684, 902), (432, 172, 398, 692, 904)], HEAD, 420, rings=7, seg=11, back_bias=1.3)
    for x, y in ((82, 78), (486, 490)):
        s.ball(x, 545, 730, 40, BODY, None, ry=82, rz=52, seg=8)
        s.ball(y, 478, 830, 46, BODY, None, ry=66, rz=54, seg=8)
    for a, b, p in ((112, 270, LEG_L), (303, 460, LEG_R)): s.loft([(745, a + 28, b - 6, 735, 876), (830, a + 12, b - 4, 712, 880), (890, a, b, 688, 884)], p, 745, rings=5, seg=8, n=2.6, round_bottom=False)
    s.save()


def raiser():
    s = Sheet(P("09-raiser"), "09-raiser", 2.6, 265, 785, 1255, 245, 900, 768, [((80, 40, 128, 106), "hot"), ((554, 40, 600, 106), "hot"), ((1420, 40, 1466, 106), "hot")], gain=1.25)
    s.loft([(320, 200, 335, 700, 850), (400, 130, 402, 672, 905), (520, 112, 424, 650, 940), (600, 126, 430, 660, 936), (740, 90, 446, 655, 952), (806, 108, 440, 654, 952)], rings=8, seg=14, round_bottom=False)
    s.loft([(245, 240, 290, 650, 705), (270, 214, 316, 632, 752), (320, 200, 332, 607, 762), (350, 200, 330, 604, 735), (400, 205, 328, 610, 718), (450, 214, 316, 612, 694), (490, 248, 284, 630, 662)], HEAD, 400, rings=9, seg=11)
    s.loft([(425, 378, 430, 770, 870), (520, 386, 470, 746, 850), (612, 408, 501, 734, 846), (650, 428, 492, 742, 814), (724, 442, 480, 758, 802)], ARM_R, 450, rings=7, seg=8)
    s.loft([(435, 68, 160, 592, 740), (520, 47, 150, 592, 712), (578, 76, 140, 602, 690)], ARM_L, 470, rings=5, seg=8)
    s.ball(105, 473, 586, 34, ARM_L, 470, seg=7)
    s.tube((106, 230, 580), (106, 842, 580), 9, 9, ARM_L, 470, seg=5)
    s.loft([(835, 92, 120, 567, 595), (870, 90, 122, 566, 598), (900, 80, 133, 557, 613)], ARM_L, 470, rings=3, seg=7, n=2, round_top=False, round_bottom=False)
    s.loft([(108, 74, 136, 546, 608), (142, 88, 124, 558, 596), (160, 92, 118, 565, 592), (205, 91, 120, 565, 594), (232, 94, 118, 567, 592)], ARM_L, 470, rings=6, seg=8, n=2, round_top=False)
    s.loft([(42, 102, 108, 574, 580), (82, 88, 121, 560, 593), (106, 95, 115, 568, 588)], ARM_L, 470, rings=5, seg=6, n=2, stamp=(86, 42, 122, 104))
    for x, r, y in ((182, 366, 830), (368, 380, 840), (418, 470, 890), (150, 400, 890), (258, 380, 906), (330, 480, 940), (165, 500, 936)):
        s.tube((x, r, y), (x, r - 32, y), 18, 15, seg=7, stamp=(148, 456, 188, 486))
        s.tube((x, r + 14, y), (x, r - 4, y), 25, 25, seg=7, stamp=(143, 484, 193, 508))
    for a, b, p in ((139, 252, LEG_L), (301, 421, LEG_R)): s.loft([(790, a + 8, b - 4, 732, 850), (850, a + 3, b - 2, 694, 850), (900, a, b, 670, 854)], p, 800, rings=5, seg=8, n=2.6, round_bottom=False)
    s.save()


def candlemaker():
    s = Sheet(P("11-candlemaker"), "11-candlemaker", 6.4, 303, 790, 1238, 180, 831, 1024, [((272, 276, 334, 338), "hot"), ((704, 280, 733, 335), "hot"), ((222, 412, 395, 500), "hot"), ((636, 420, 688, 500), "hot"),
        ((40, 170, 160, 328), "hot"), ((583, 170, 690, 312), "hot"), ((1375, 170, 1480, 318), "hot"), ((220, 178, 385, 254), "hot"), ((720, 178, 872, 258), "hot"), ((1138, 180, 1305, 262), "hot")], gain=1.3)
    B = "body"
    s.loft([(375, 200, 408, 690, 890), (430, 142, 464, 662, 926), (540, 116, 480, 642, 958), (650, 130, 478, 640, 946), (708, 150, 470, 642, 920)], group=B, rings=8, seg=18, round_bottom=False)
    s.loft([(345, 160, 446, 690, 872), (390, 158, 448, 687, 876)], group=B, rings=2, seg=18, n=2, round_top=False, round_bottom=False)
    s.loft([(530, 178, 440, 630, 720), (640, 166, 458, 622, 716), (732, 156, 465, 619, 716)], group=B, rings=4, seg=12, n=4, round_top=False, round_bottom=False)
    s.loft([(400, 262, 350, 660, 720), (430, 232, 384, 645, 720), (515, 214, 402, 628, 720)], group=B, rings=5, seg=12, n=4, round_bottom=False)
    s.tube((308, 572, 640), (308, 572, 600), 32, 20, group=B, seg=9)
    s.loft([(555, 288, 328, 590, 625), (608, 294, 326, 590, 618)], group=B, rings=3, seg=7, round_bottom=False)
    s.tube((272, 526, 610), (346, 526, 610), 9, 9, group=B, seg=6)
    for a, b in ((132, 280), (332, 482)):
        s.loft([(690, a + 18, b - 8, 725, 858), (770, a + 10, b - 8, 716, 860)], group=B, rings=3, seg=12, round_top=False, round_bottom=False)
        s.loft([(768, a, b, 704, 870), (831, a, b, 703, 870)], group=B, rings=3, seg=12, n=2.4, round_top=False, round_bottom=False)
    s.loft([(262, 228, 378, 722, 864), (345, 230, 386, 722, 868)], group="head", rings=4, seg=14, n=2, round_top=False, round_bottom=False)
    s.loft([(244, 236, 370, 732, 856), (256, 222, 382, 718, 869), (282, 222, 382, 718, 869)], group="head", rings=4, seg=14, n=2, round_top=False, round_bottom=False)
    for i in range(8):
        a = math.tau * i / 8 + .2; x, y = 303 + 60 * math.cos(a), 793 + 60 * math.sin(a); t = 224 if i % 2 else 236
        s.tube((x, 262, y), (x, t, y), 19, 17, group="head", seg=7, stamp=(281, 222, 323, 256))
        s.loft([(t - 42, x - 2, x + 2, y - 2, y + 2), (t - 14, x - 12, x + 12, y - 12, y + 12), (t - 2, x - 5, x + 5, y - 5, y + 5)], group="head", rings=4, seg=6, n=2, stamp=(288, 181, 316, 219))
    s.tube((303, 308, 740), (303, 308, 706), 33, 33, group="head", seg=14, view="f")
    A = "arm_l"
    s.tube((150, 440, 800), (52, 490, 690), 50, 46, group=A, seg=10)
    s.tube((62, 485, 712), (42, 495, 684), 60, 58, group=A, seg=10)
    s.ball(98, 456, 640, 50, group=A, ry=40, rz=54, seg=10)
    s.tube((95, 402, 648), (95, 282, 648), 15, 15, group=A, seg=8)
    s.tube((97, 505, 640), (97, 640, 640), 16, 16, group=A, seg=8)
    s.ball(97, 670, 640, 36, group=A, ry=11, seg=9)
    s.loft([(152, 40, 150, 598, 705), (165, 22, 166, 582, 717), (205, 20, 166, 584, 716), (250, 44, 138, 606, 692), (283, 74, 118, 626, 670)], group=A, rings=7, seg=12, n=2)
    s.loft([(385, 432, 470, 780, 880), (470, 438, 528, 752, 886), (560, 474, 561, 746, 882), (575, 486, 560, 736, 850), (640, 488, 566, 727, 842), (682, 512, 544, 762, 820)], group="arm_r", rings=8, seg=10)
    s.save({"body": (303, 831, 790), "head": (303, 345, 790), "arm_l": (150, 440, 800), "arm_r": (455, 430, 820)})


def hall():
    """One bay, 6 long, repeated down the hall. Its paint is cut from the hall sheet: six flagstones, a candle, a fire basket."""
    im = Image.open(P("10-ember-crypt")).convert("RGB")
    A = Image.new("RGBA", (1024, 512), (128, 110, 100, 255))
    where = {}
    def cut(name, quad, at, size, stone=False, glow=False):
        c = im.transform(size, Image.QUAD, [v for p in (quad[0], quad[3], quad[2], quad[1]) for v in p], Image.BICUBIC)
        a = np.asarray(c).astype(float)
        if stone:   # take most of the painted light back out, so each hall can light it its own way
            g = a.mean(2, keepdims=True)
            soft = nd.gaussian_filter(g[..., 0], 40, mode="nearest")[..., None]
            a = (a * .12 + g * .88 * np.array([1.0, .97, .98])) / soft * 150
        al = np.full(a.shape[:2], 255.0)
        if glow: al = 255 - 250 * np.clip((a[..., 0] - a[..., 2] - 110) / 50, 0, 1) * np.clip((a[..., 0] - 190) / 40, 0, 1) * np.clip((a[..., 1] - 95) / 40, 0, 1)
        A.paste(Image.fromarray(np.dstack([np.clip(a, 0, 255), al]).astype("uint8"), "RGBA"), at)
        where[name] = (at[0] / 1024, at[1] / 512, (at[0] + size[0]) / 1024, (at[1] + size[1]) / 512)
    def R(x0, y0, x1, y1): return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    slabs = [((292, 1230), (746, 1230), (788, 1341), (256, 1341)), ((360, 1342), (708, 1342), (743, 1448), (331, 1448)), ((386, 1135), (669, 1135), (695, 1229), (367, 1229)),
             ((336, 1062), (567, 1062), (571, 1135), (311, 1135)), ((166, 1136), (381, 1136), (363, 1229), (130, 1229)), ((673, 1136), (874, 1136), (908, 1229), (693, 1229))]
    for i, q in enumerate(slabs): cut(i, q, (i % 4 * 256, i // 4 * 128), (256, 128), stone=True)
    cut("candle", R(56, 690, 97, 742), (512, 128), (96, 128))
    cut("wax", R(44, 738, 130, 764), (608, 128), (160, 64))
    cut("flame", R(64, 652, 91, 692), (768, 128), (96, 128), glow=True)
    cut("bowl", R(46, 482, 172, 552), (0, 256), (256, 144), glow=True)
    cut("fire", R(74, 418, 158, 484), (256, 256), (192, 144), glow=True)
    cut("iron", R(68, 332, 112, 350), (448, 256), (96, 40))
    A.save(f"{ROOT}/game/textures/10-ember-crypt.png", optimize=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V, F, U, C = [], [], [], []
    def quad(p, name, shade=1.0, flip=False):
        u0, v0, u1, v1 = where[name]
        n = len(V); V.extend(p); F.append((n, n + 1, n + 2, n + 3))
        if flip: u0, u1 = u1, u0
        U.append([(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)]); C.append(shade)
    def block(x0, x1, y0, y1, z0, z1, name, shade=1.0, faces="fblrt"):
        """f = toward the camera (-y), b = away, l and r = sides, t = top"""
        if "f" in faces: quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], name, shade)
        if "b" in faces: quad([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], name, shade)
        if "l" in faces: quad([(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], name, shade)
        if "r" in faces: quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], name, shade)
        if "t" in faces: quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], name, shade)
    def round_(cx, cy, keys, name, seg=8, shade=1.0):
        u0, v0, u1, v1 = where[name]
        zs = [k[0] for k in keys]
        for (za, ra), (zb, rb) in zip(keys, keys[1:]):
            va, vb = (v1 - (v1 - v0) * (z - zs[0]) / (zs[-1] - zs[0]) for z in (za, zb))
            for i in range(seg):
                a, b = math.tau * i / seg, math.tau * (i + 1) / seg
                n = len(V)
                V.extend([(cx + ra * math.cos(a), cy + ra * math.sin(a), za), (cx + ra * math.cos(b), cy + ra * math.sin(b), za), (cx + rb * math.cos(b), cy + rb * math.sin(b), zb), (cx + rb * math.cos(a), cy + rb * math.sin(a), zb)])
                F.append((n, n + 1, n + 2, n + 3)); C.append(shade)
                ua, ub = ((u0 + (u1 - u0) * (.5 + .48 * math.cos(q))) for q in (a, b))
                U.append([(ua, 1 - va), (ub, 1 - va), (ub, 1 - vb), (ua, 1 - vb)])
    def done(name):
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        a, b = me.uv_layers.new(name="UVMap"), me.uv_layers.new(name="Part"); col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for p, u, c in zip(me.polygons, U, C):
            for li, q in zip(p.loop_indices, u): a.data[li].uv = q; b.data[li].uv = (0 if max(q[1] for q in u) > .501 and not (min(q[0] for q in u) > .499 and max(q[1] for q in u) < .76) else 1, 0); col.data[li].color = (c, c, c, 1)     # UV2.x = 1: a prop, keeps its own color
        me.color_attributes.render_color_index = 0
        me.materials.append(bpy.data.materials.get("paint") or bpy.data.materials.new("paint"))
        for l in (V, F, U, C): l.clear()
    rnd = np.random.default_rng(5)
    L, W, T = 6.0, 4.55, 14.0
    for r in range(4):
        y0 = -L / 2 + r * L / 4
        cuts = [[-4.6, -2.7, -.5, 1.9, 4.6], [-4.6, -3.5, -1.3, .9, 3.0, 4.6], [-4.6, -2.2, .1, 2.4, 4.6], [-4.6, -3.1, -1.0, 1.5, 3.4, 4.6]][r]
        for a, b in zip(cuts, cuts[1:]): quad([(a, y0, 0), (b, y0, 0), (b, y0 + L / 4, 0), (a, y0 + L / 4, 0)], int(rnd.integers(6)), rnd.uniform(.86, 1.08), rnd.random() < .5)
    done("floor")
    for s in (-1, 1):
        for r in range(9):
            z = r * 1.55
            cy = [-3, -.6, 1.6, 3] if r % 2 else [-3, -1.6, .5, 3]
            for a, b in zip(cy, cy[1:]):
                p = [(s * W, b, z), (s * W, a, z), (s * W, a, z + 1.55), (s * W, b, z + 1.55)]
                quad(p if s < 0 else [p[1], p[0], p[3], p[2]], int(rnd.integers(6)), rnd.uniform(.5, .66))
        side = "fbr" if s < 0 else "fbl"
        def B(x0, x1, *a, **k): block(*((x0, x1) if s > 0 else (-x1, -x0)), *a, **k)
        for r in range(8):
            z = .9 + r * 1.35
            B(3.85, W, -3.5, -2.5, z, z + 1.35, int(rnd.integers(6)), rnd.uniform(.88, 1.06), faces=side)
        B(3.7, W, -3.65, -2.35, 0, .9, 1, 1.0, faces=side + "t")
        B(3.6, W, -3.75, -2.25, 11.7, 12.3, 3, 1.0, faces=side)
    done("walls")
    for i in range(10):
        a, b = math.pi * i / 10, math.pi * (i + 1) / 10
        for r0, r1, y in ((1.0, 1.0, 0),):
            pa, pb = [(-math.cos(q) * 4.3, 12.3 + math.sin(q) * 2.6) for q in (a, b)]
            oa, ob = [(-math.cos(q) * 5.4, 12.3 + math.sin(q) * 3.7) for q in (a, b)]
            quad([(pa[0], -3.5, pa[1]), (pb[0], -3.5, pb[1]), (ob[0], -3.5, ob[1]), (oa[0], -3.5, oa[1])], i % 6, .9)
            quad([(pa[0], -2.5, pa[1]), (pb[0], -2.5, pb[1]), (pb[0], -3.5, pb[1]), (pa[0], -3.5, pa[1])], i % 6, 1.0)
    done("arch")
    for s in (-1, 1):
        x = s * 3.72; y = -1.15
        block(x - .5, x + .5, y - .5, y + .5, 0, .28, 2, .95, faces="flrt")
        block(x - .4, x + .4, y - .4, y + .4, .28, 1.15, 4, 1.02, faces="flrt")
        round_(x, y, [(1.0, .5), (1.12, .47), (1.22, .3)], "wax", 9)
        for dx, dy, r, h in ((-.1 * s, .08, .2, .75), (.17 * s, -.14, .14, .42)):
            round_(x + dx, y + dy, [(1.15, r), (1.15 + h, r * .94), (1.16 + h, .02)], "candle", 8)
            round_(x + dx, y + dy, [(1.15 + h, .03), (1.25 + h, r * .55), (1.45 + h, r * .34), (1.68 + h, .01)], "flame", 6)
        x = s * 3.35; y = -3.0
        block(min(x, s * 3.9), max(x, s * 3.9), y - .06, y + .06, 5.55, 5.7, "iron", 1, faces="flrt")
        for a in range(3):
            q = math.tau * a / 3 + .5
            p, t = (x + .42 * math.cos(q), y + .42 * math.sin(q), 4.35), (x, y, 5.55)
            quad([(p[0] - .025, p[1], p[2]), (p[0] + .025, p[1], p[2]), (t[0] + .025, t[1], t[2]), (t[0] - .025, t[1], t[2])], "iron")
        round_(x, y, [(3.75, .06), (3.88, .3), (4.12, .46), (4.32, .52), (4.4, .5)], "bowl", 10)
        round_(x, y, [(4.3, .42), (4.5, .36), (4.75, .2), (5.05, .02)], "fire", 7)
    done("lights")
    bpy.ops.export_scene.gltf(filepath=f"{ROOT}/game/models/10-ember-crypt.glb", export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_active_vertex_color_when_no_material=True, export_animations=False)
    print("hall", sum(len(p.vertices) - 2 for o in bpy.context.scene.objects for p in o.data.polygons), "triangles")


if __name__ == "__main__":
    only = sys.argv[2:]
    for f in [v for k, v in list(globals().items()) if callable(v) and getattr(v, "__module__", "") == "__main__" and k != "P"]:
        if not only or f.__name__ in only: f()
