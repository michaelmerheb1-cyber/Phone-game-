"""How the Bellkeeper moves. Units are sheet pixels (288 to a game meter), time in seconds, 30 pictures a second."""
import math
import numpy as np
from rig import Rig, R, S, C, TAU, ease, ease5, key, spline
PX = 288.0; FPS = 60
BALL = np.array([98., -48, 0]); ANK = np.array([98., 8, 44]); A2 = ANK - BALL
SPR = [dict(bone="bell", tip=(0, 40, -170), k=105., c=7., g=0, max=30, stop=(0, 1, .3)), dict(bone="clap", tip=(0, 70, -130), k=120., c=5., g=0, max=26)] + \
      [dict(bone=n, tip=(26 * S(math.radians(a)), -20 * C(math.radians(a)), -118), k=150., c=13., g=0, wind=.6, max=30) for n, a in (("sk_fl", 28), ("sk_l", 90), ("sk_bl", 150), ("sk_br", -150), ("sk_r", -90), ("sk_fr", -28))]
GUN = np.array([-190., -10, 352])          # where the elbow of the gun arm sits, seen from the standing body


def foot(ph, travel, st, lift, track, kick=62, strike=-14, turn=0):
    """One foot over a whole step cycle. ph 0 = it lands. Returns ball of the foot and pitch (+ = toe down)."""
    tx, ty = travel; ph %= 1.0
    if ph < st:
        u = ph / st; x, y, z = tx * (.5 - u), ty * (u - .5), 0.0; pit = key(u, (0, strike), (.28, 0), (.55, 0), (1, kick * .72), e=ease)
        z = max(0, -math.sin(math.radians(min(pit, 0))) * 60) * .55
    else:
        u = (ph - st) / (1 - st); d = 1 - st; h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
        def her(a, b, v): return h00 * a + h10 * d * v + h01 * b + h11 * d * v
        x = her(-tx / 2, tx / 2, -tx / st * .55); y = her(ty / 2, -ty / 2, ty / st * .55)
        z = lift * (math.sin(math.pi * u ** .82) ** 1.25) + (max(0, math.sin(math.radians(-strike)) * 60) * .55 if 0 else 0) * u; z += math.sin(math.radians(-strike)) * 33 * smooth01((u - .8) / .2)
        pit = key(u, (0, kick * .72), (.18, kick), (.55, kick * .28), (.85, strike * 1.2), (1, strike))
    return np.array([track + x, BALL[1] + y, z]), pit
def smooth01(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def stand(rig, pose, feet=None, sole=((0, 0), (0, 0)), wide=(98, 98), hint=(.28, -1, 0), pit=(0, 0), yaw=(0, 0), drop=None):
    """Feet planted (or placed) by reach."""
    for n, m, w, i in (("l", 1, wide[0], 0), ("r", -1, wide[1], 1)):
        b = np.array([m * w, BALL[1], 0.]) if feet is None else feet[i]; W = R(0, 0, yaw[i]) @ R(pit[i]); a = b + W @ (A2 * [0, 1, 1]); rig.ik(pose, "thigh_" + n, "shin_" + n, "foot_" + n, a, (hint[0] * m, hint[1], hint[2]), W)
        pose["toe_" + n] = R(-max(0, pit[i]) * .75)
def skirts(rig, pose):
    """The cloth is pushed out of the way by the knees in front and the boots behind."""
    G, T, _, _ = rig.solve(pose); h = rig.i["hips"]; inv = G[h].T
    for n in ("l", "r"):
        d = pose["thigh_" + n] @ np.array([0, 0, -1.]); a = math.degrees(math.atan2(-d[1], max(-d[2], .12))); pf = max(a - 6, -4) * .80; pb = max(-a - 10, -3) * .55; ps = 0
        for f, b, r in (("sk_f" + n, -1, 46), ("sk_b" + n, 1, 52)):
            piv = rig.at[rig.i[f]] - rig.at[h]
            for bone, off in (("shin_" + n, (0, 0, 0)), ("shin_" + n, (0, 0, -34)), ("foot_" + n, (0, 0, 40)), ("foot_" + n, (0, 38 if b > 0 else -40, 10))):
                k = rig.i[bone]; p = inv @ (T[k] + G[k] @ np.array(off, float) - T[h]) - piv; low = -p[2]
                w = smooth01((low - 6) / 18) * smooth01((142 - low) / 26)      # comes and goes softly, so the cloth never jumps
                if w <= 0: continue
                need = (math.degrees(math.atan2(b * p[1] + r, low)) - 9) * w
                if b < 0: pf = max(pf, min(need, 78))
                else: pb = max(pb, min(need, 82))
        m = 1 if n == "l" else -1; piv = rig.at[rig.i["sk_" + n]] - rig.at[h]
        for bone, off, r in (("shin_" + n, (0, 0, -14), 58), ("shin_" + n, (0, 0, -40), 54), ("foot_" + n, (0, 0, 0), 60)):
            k = rig.i[bone]; p = inv @ (T[k] + G[k] @ np.array(off, float) - T[h]) - piv; low = -p[2]
            w = smooth01((low - 6) / 18) * smooth01((142 - low) / 26); ps = max(ps, min(60, math.degrees(math.atan2(m * p[0] + r, max(low, 1))) - 13) * w)
        pose["sk_f" + n] = R(-pf, -m * ps * .5); pose["sk_b" + n] = R(pb, -m * ps * .5); pose["sk_" + n] = R(-a * .18, -m * ps)
def gunarm(rig, pose, aim=R(), at=GUN, lift=0):
    """The gun arm: upper arm reaches for the elbow spot, the forearm points where the gun points."""
    G, T, _, _ = rig.solve(pose); u, f, g, c = (rig.i[n] for n in ("uarm_r", "farm_r", "gun", "chest")); A = T[u]; L = np.linalg.norm(rig.at[f] - rig.at[u]); want = T[c] + G[c] @ (np.asarray(at, float) - rig.at[c]); d = want - A; d /= np.linalg.norm(d)
    r0 = (rig.at[f] - rig.at[u]) / L; W = turnto(r0, d); r1 = rig.at[g] - rig.at[f]; r1 = r1 / np.linalg.norm(r1); fw = aim @ np.array([0, -1., 0]); W2 = turnto(W @ r1, fw) @ W
    pose["uarm_r"] = G[c].T @ W; pose["farm_r"] = W.T @ W2; pose["gun"] = W2.T @ aim; pose["pad_r"] = part(pose["uarm_r"], .30)
def turnto(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
def part(M, k):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_rotvec(Ro.from_matrix(M).as_rotvec() * k).as_matrix()
def look(rig, pose, W=R(), k=.85):
    """Keeps the head level and on its target."""
    G, _, _, _ = rig.solve(pose); c = G[rig.i["chest"]]; pose["head"] = part(c.T @ W, k)


CALM = (.68, .80)      # long coats: a lower heel kick, or the boots come out through the cloth
def gait(rig, T, travel, st, lift, bob, crouch, lean, side=0, turn=0, sway=7, arm=1.0, track=80, kick=62, strike=-14, hipyaw=9, armup=0, roll=4):
    kick, lift = kick * CALM[0], lift * CALM[1]
    def fn(p):
        a = TAU * p; low = C(2 * (a - TAU * st / 2)); late = C(2 * (a - TAU * st / 2) - .9); pose = {}
        pose["root"] = (R(0, side, 0), np.array([side * 1.6, 0, 0.]))
        pose["hips"] = (R(lean * .45, roll * S(a - .5) * .8, turn - hipyaw * C(a - .2)), np.array([sway * C(a - TAU * st / 2), 0, -crouch - bob * low]))
        pose["chest"] = R(lean * .55 + 4.0 * late, -roll * S(a - .9) * 1.5 - side * .35, -turn * .85 + hipyaw * 1.55 * C(a - .35))
        fl, pl = foot(p, travel, st, lift, track, kick, strike); fr, pr = foot(p + .5, travel, st, lift, -track, kick, strike)
        W = R(0, side, 0).T; stand(rig, pose, (fl, fr), pit=(pl, pr), yaw=(turn * .8, turn * .8), hint=(.22, -1, 0))
        sw = C(a - .25); pose["uarm_l"] = R((32 * sw + 8) * arm, -15 - 4 * S(a) - armup * .3, 0) @ R(0, 0, -8); pose["farm_l"] = R(-62 + 18 * C(a - .75) * arm, 0, 10); pose["hand_l"] = R(-8 * C(a - 1.3), 0, 0); pose["fing_l"] = R(-34, 0, 0); pose["pad_l"] = part(pose["uarm_l"], .22)
        gunarm(rig, pose, R(2.2 * late, 0, 2.0 * S(a - .6)), GUN + [0, 5 * C(a - .8), -4 * C(2 * a - 2.2)]); look(rig, pose, R(4 + 3.5 * late, 2.5 * S(a - 1.2), turn * .2), .86); skirts(rig, pose); return pose
    return fn


def clips(bones):
    rig = Rig(bones); rig.soft = .07; o = {}
    def bake(n, fn, loop, spr): return rig.bake(n * FPS // 30, fn, loop, spr, fps=FPS)
    def cyc(name, T, travel, **k):
        F = round(T * FPS); st = k["st"]; v = math.hypot(*travel) / (st * T); o[name] = rig.bake(F, gait(rig, T, travel, **k), True, SPR, speed=v if abs(travel[1]) > 1 else 0, fps=FPS, extra={"meters": round(v * T / PX, 3), "seconds": round(F / FPS, 4)})
    # travel = how far the foot goes back while it is down; the ground passes at travel / (time down)
    cyc("walk", .8, (0, 128), st=.56, lift=34, bob=5, crouch=9, lean=7, sway=10, arm=.62, track=86, kick=44, strike=-16, hipyaw=7)
    cyc("run", 17 / 30, (0, 190), st=.285, lift=80, bob=17, crouch=20, lean=14, track=90, hipyaw=17, roll=7, sway=11)
    for s, n in ((1, "l"), (-1, "r")):
        cyc("run_" + n, 17 / 30, (s * 74, 172), st=.285, lift=76, bob=16, crouch=26, lean=13, side=s * 13, turn=s * 24, track=90, hipyaw=14, roll=6, sway=9)
        cyc("side_" + n, 15 / 30, (s * 128, 0), st=.36, lift=44, bob=12, crouch=28, lean=10, side=s * 10, turn=s * 14, track=96, kick=30, strike=-4, hipyaw=4, arm=.45, sway=4)
    def idle(p):
        a = TAU * p; b = S(a); pose = {"hips": (R(3, 0, 6), np.array([5 * S(a + .6), 0, -15 - 3.0 * b])), "chest": R(5 - 2.0 * S(a - .5), 0, -5 + 1.2 * S(a))}
        stand(rig, pose, (np.array([96., -66, 0]), np.array([-100., -26, 0])), yaw=(12, -16)); pose["uarm_l"] = R(-6 + 3 * S(a - .8), -13, 0); pose["farm_l"] = R(-52 + 4 * S(a - 1.1), 0, 18); pose["fing_l"] = R(-30); pose["pad_l"] = R(0, 1.6 * S(a - .6), 0)
        gunarm(rig, pose, R(1.2 * S(a - .9), 0, 1.0 * S(a - .4)), GUN + [0, 0, 2.5 * S(a - .7)]); look(rig, pose, R(2 + 1.5 * S(a - 1.2), 0, 3 * S(a * 1)), .9); skirts(rig, pose); return pose
    o["idle"] = bake(66, idle, True, SPR)
    def home(p):      # at the title: gun at rest, looks about
        a = TAU * p; b = S(2 * a); nod = key(p, (0, 0), (.18, 0), (.30, 1), (.48, 1), (.60, -.6), (.78, -.6), (.90, 0), (1, 0)); pose = {"hips": (R(1, 1.2 * S(a), 3), np.array([7 * S(a), 0, -6 - 2.4 * b])), "chest": R(2 - 2.2 * S(2 * a - .5), -1.2 * S(a), 5 * nod)}
        stand(rig, pose, (np.array([100., -54, 0]), np.array([-100., -42, 0])), yaw=(14, -14)); pose["uarm_l"] = R(2 * S(2 * a - .8), -5 + 1.5 * S(2 * a - .6), 0); pose["farm_l"] = R(-14 + 3 * S(2 * a - 1.2), 0, 6); pose["fing_l"] = R(-12 + 8 * S(2 * a - 1)); 
        gunarm(rig, pose, R(38 + 2 * S(2 * a - .9), 0, 12), [-160, 10, 322]); look(rig, pose, R(2 - 3 * abs(nod), 5 * nod, 24 * nod), .95); skirts(rig, pose); return pose
    o["home"] = bake(150, home, True, SPR)
    def ring(t):      # swings the bell off his back with his whole body
        w = key(t, (0, 0), (.22, 1), (.42, -.9), (.66, -.25), (1, 0)); u = key(t, (0, 0), (.24, 1), (.40, 0), (1, 0)); up = key(t, (0, 0), (.16, 0), (.46, 1), (.64, .88), (1, 0)); q = key(t, (0, 0), (.24, .3), (.42, 1), (.7, .3), (1, 0))
        pose = {"hips": (R(10 + 6 * w, 0, 6 * q), np.array([0, 0, -16 - 26 * u + 10 * up])), "chest": R(6 + 24 * w, 0, 10 * q)}; stand(rig, pose, (np.array([104., -70, 0]), np.array([-104., -22, 0])), yaw=(12, -14))
        pose["uarm_l"] = R(20 * u - 150 * up, -14 - 22 * up, 0); pose["farm_l"] = R(-70 - 25 * u + 52 * up, 0, 10); pose["fing_l"] = R(-34); pose["pad_l"] = part(pose["uarm_l"], .30); pose["bell"] = R(46 * q * (1 if t < .5 else 1)); pose["clap"] = R(-30 * S(q * 6))
        gunarm(rig, pose, R(-10 * q, 0, -8 * q), GUN + [-6 * q, 0, 8 * q]); look(rig, pose, R(-14 * q + 6 * u, 0, 0), .8); skirts(rig, pose); return pose
    o["ring"] = bake(22, ring, False, SPR[1:])
    def hit(t):      # folds away from the blow, elbows in, then shoves back up
        k = key(t, (0, 0), (.13, 1), (.45, .45), (.8, -.08), (1, 0)); q = key(t, (0, 0), (.17, 1), (.55, -.2), (1, 0)); pose = {"hips": (R(6 + 10 * k, 7 * q, 14 * q), np.array([10 * k, 20 * k, -15 - 30 * k])), "chest": R(6 + 24 * k, 10 * q, 20 * q)}; stand(rig, pose, (np.array([98., -52 + 20 * k, 0]), np.array([-108., -20 + 44 * ease(t * 4) * (1 - ease(t * 1.7 - .7)), 0])))
        pose["uarm_l"] = R(-26 * k, 6 * k - 8, 26 * k); pose["farm_l"] = R(-60 - 34 * k, 0, 26); pose["fing_l"] = R(-34); pose["pad_l"] = part(pose["uarm_l"], .3); gunarm(rig, pose, R(17 * q, 0, -12 * q), GUN + [16 * k, 12 * k, -10 * k]); look(rig, pose, R(20 * q, 12 * q, -16 * q), .65); skirts(rig, pose); return pose
    o["hit"] = bake(15, hit, False, SPR)
    def boost(t):      # gathers himself, then the free fist goes straight up and his whole chest opens after it
        c = key(t, (0, 0), (.20, 1), (.34, 0), (1, 0)); u = key(t, (0, 0), (.16, 0), (.38, 1.06), (.46, 1), (.66, .96), (1, 0)); shake = u * S(t * 30) * .5 * (1 if .4 < t < .7 else 0)
        pose = {"hips": (R(6 + 5 * c - 4 * u, 0, -8 * c + 8 * u), np.array([0, 0, -15 - 14 * c + 8 * u])), "chest": R(6 + 16 * c - 15 * u, -5 * u, -16 * c + 14 * u)}; stand(rig, pose, (np.array([98., -60, 0]), np.array([-102., -24, 0])), yaw=(12, -14))
        pose["uarm_l"] = R(26 * c - 168 * u, -16 - 8 * u, 0); pose["farm_l"] = R(-96 * c - 40 * (1 - u) + 14 * u + 5 * shake, 0, 10); pose["fing_l"] = R(-40); pose["pad_l"] = part(pose["uarm_l"], .30)
        gunarm(rig, pose, R(), GUN); look(rig, pose, R(12 * c - 24 * u, 3 * shake, 6 * u), .85); skirts(rig, pose); return pose
    o["boost"] = bake(27, boost, False, SPR)
    def die(t):      # staggers back, drops to his knees, sways, topples onto his side; the bell drags him over and rolls once
        s = t * 2.2; back = key(s, (0, 0), (.20, 1), (.55, .45), (.85, 0)); kn = ease(max(0, (s - .38) / .36)); land = key(s, (.70, 0), (.78, 1), (.95, 0)); tip = max(0., min(1., (s - 1.02) / .50)) ** 2.0; b = key(s, (1.52, 0), (1.64, 1), (1.78, 0), (1.86, .22), (1.95, 0)); wob = S(s * 8.5) * (1 - ease(s / 1.15))
        pose = {}; pit = 16 * kn - 18 * back + 9 * land + 62 * tip - 4 * b; side = 52 * tip - 7 * b
        pose["root"] = (R(), np.array([26 * tip, 10 * back - 30 * tip, 0.])); pose["hips"] = (R(0, side, 0) @ R(pit * .6 + 8 * tip, 5 * wob, -8 * back), np.array([6 * wob + 10 * tip, 8 * back - 16 * tip, -15 - 88 * kn - 8 * land + 6 * tip + 9 * b])); pose["chest"] = R(pit * .4 + 4 * kn, -6 * wob + 8 * tip, 12 * back - 10 * tip)
        fb = kn; stand(rig, pose, (np.array([92. + 26 * tip, -50 + 118 * fb, 6 * fb]), np.array([-94. - 8 * tip, -26 + 100 * fb, 6 * fb + 34 * tip])), pit=(86 * fb, 86 * fb), hint=(.30, -1, -.25))
        pose["uarm_l"] = R(-24 * back + 20 * kn * (1 - tip) - 96 * tip, -34 * back - 12 - 14 * tip, 0); pose["farm_l"] = R(-44 * back - 22 + 6 * tip, 0, 10); pose["fing_l"] = R(16 - 26 * tip); pose["pad_l"] = part(pose["uarm_l"], .25)
        gunarm(rig, pose, R(0, side * .4, 0) @ R(-24 * back + 38 * kn * (1 - tip) + 24 * tip - 6 * b, 0, 24 * back - 22 * tip), GUN + [10 * tip, -10 * tip, -30 * kn + 34 * tip]); look(rig, pose, R(0, side * .75, 0) @ R(-22 * back + 24 * kn + 6 * land + 26 * tip, 8 * wob, 26 * tip), .8); skirts(rig, pose); return pose
    o["die"] = bake(66, die, False, [{**x, "k": x["k"] * .7} for x in SPR])
    def cheer(p):      # the win: legs apart, gun straight up in the air, the free fist pumps twice a bar and his whole chest goes with it
        a = TAU * p; hit = max(0., S(2 * a)) ** .6; dn = max(0., -S(2 * a)); side = S(a); pose = {"hips": (R(3 - 6 * hit, 4 * side, 6 * side), np.array([13 * side, 0, -26 * dn - 8 * (1 - hit) - 4])), "chest": R(-3 - 9 * hit + 5 * dn, 5 * side, -6 * side)}
        stand(rig, pose, (np.array([122., -50, 0]), np.array([-122., -34, 0])), yaw=(24, -24)); pose["uarm_l"] = R(-122 - 46 * hit + 10 * dn, -30 + 12 * hit, 0); pose["farm_l"] = R(-78 * (1 - hit) - 8, 0, 0); pose["fing_l"] = R(-40); pose["pad_l"] = part(pose["uarm_l"], .34)
        gunarm(rig, pose, R(-70 - 10 * hit, 8 * side, 0), [-186, -40, 392 + 20 * hit - 8 * dn]); look(rig, pose, R(-10 - 12 * hit + 4 * dn, 6 * side, 0), .85); skirts(rig, pose); return pose
    o["cheer"] = bake(36, cheer, True, SPR)
    return o
