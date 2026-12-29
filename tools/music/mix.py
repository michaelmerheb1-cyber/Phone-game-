"""Balance of every cue. rel = how loud each layer sits against the others (LUFS); the overall level is solved so each full cue lands on its TARGET (the rush is louder than the hall)."""
import numpy as np, meter
CUES = {   # file, function, stereo, relative loudness, from light, pan, turn (0 = part A, 1 = part B, none = always)
    "hall": [("pulse", "hall_pulse", 0.0, 0.0, 0), ("bass", "hall_bass", -1.0, .15, 0, 0), ("clap", "hall_clap", -.5, .35, .1), ("tune", "hall_tune", 2.4, .55, 0, 0), ("choir", "hall_choir", 2.6, .8, 0, 0),
             ("bass2", "hall_bass2", -1.0, .15, 0, 1), ("tune2", "hall_tune2", 2.4, .55, 0, 1), ("choir2", "hall_choir2", 2.6, .8, 0, 1)],
    "rush": [("drive", "rush_drive", 0.0, 0.0, 0), ("riff", "rush_riff", -2.5, 0.0, 0), ("high", "rush_high", -5.0, .5, 0)],
    "boss": [("drums", "boss_drums", 0.0, 0.0, 0), ("low", "boss_low", -3.0, 0.0, 0), ("choir", "boss_choir", -4.5, .3, 0), ("fast", "boss_fast", -2.5, .6, 0)],
    "shop": [("room", "shop_room", 0.0, 0.0, 0)],
    "menu": [("air", "menu_air", 0.0, 0.0, 0)]}
TARGET = {"hall": -16.0, "rush": -14.8, "boss": -15.5, "shop": -16.0, "menu": -16.0}
def place(x, pan):
    """mono plays at full level in both ears; pan only turns the far ear down"""
    if x.ndim == 2: return x
    return np.stack([x * min(1, 1 - pan), x * min(1, 1 + pan)])
def turn(l): return l[5] if len(l) > 5 else None
def solve(cue, stems):
    """stems: {layer: array}. returns {layer: dB} and the summed cue, one for each turn. Every turn lands on TARGET: what always plays is set by turn 0"""
    L = CUES[cue]; g = {l[0]: l[2] - meter.lufs(place(stems[l[0]], l[4])) for l in L}; out = []
    def total(t): return sum(place(stems[l[0]], l[4]) * 10 ** (g[l[0]] / 20) for l in L if turn(l) in (None, t))
    for t in sorted({turn(l) for l in L} - {None}) or [0]:
        for _ in range(12):
            k = TARGET[cue] - meter.lufs(total(t))
            for l in L:
                if turn(l) == t or t == 0: g[l[0]] += k
        out.append(total(t))
    return g, out
