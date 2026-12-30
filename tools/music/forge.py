"""Render the original 120 BPM industrial score. Run after render.py and halls.py."""
from pathlib import Path
import json
import tempfile
import numpy as np
from scipy import signal
from render import encode, PEAK

SR = 44100
N = 32 * SR
STEP = SR / 8
ROOT = Path(__file__).resolve().parents[2]
rng = np.random.default_rng(746)
TAU = np.pi * 2


def filt(x, freq, mode="low", order=2):
    return signal.sosfilt(signal.butter(order, freq, mode, fs=SR, output="sos"), x)


def add(track, step, sound, gain=1):
    at = round(step * STEP) % N
    end = min(len(sound), N - at)
    track[at:at + end] += sound[:end] * gain
    if end < len(sound):
        track[:len(sound) - end] += sound[end:] * gain


def tline(length):
    return np.arange(round(SR * length)) / SR


def kit():
    t = tline(.6)
    noise = rng.normal(size=len(t))
    click = filt(noise, [1500, 6300], "band")
    phase = TAU * (52*t + 3.7*(1-np.exp(-95*t)) + 1.7*(1-np.exp(-22*t)))
    kick = np.tanh(1.75*np.sin(phase) + .34*np.sin(phase*2)) * np.exp(-10*t)
    kick += click * np.exp(-360*t)
    snare = np.sin(TAU*(168*t + .81*(1-np.exp(-76*t))))*np.exp(-22*t)
    snare += filt(noise, [780, 9500], "band")*np.exp(-15*t)*1.4
    snap = np.tanh(1.75*snare)*np.exp(-5*t)
    hat = filt(noise, [6000, 15300], "band")
    steel = sum(np.sin(TAU*f*t) for f in [711, 1291, 1930, 2420, 3701]) / 5
    return kick, snap, hat*np.exp(-48*t), hat*np.exp(-14*t), steel*np.exp(-16*t)


def drums(mode):
    out = np.zeros(N)
    kick, snare, hat, wash, steel = kit()
    for b in range(16):
        base = b*16
        hard = mode in ("rush", "boss")
        feet = {"clap": [], "hall": [0, 6, 8, 11], "rush": [0, 4, 8, 12], "boss": [0, 3, 6, 8, 11, 14]}[mode]
        if b % 4 == 3:
            feet = [0, 4, 8, 11, 14] if hard else [0, 4, 8, 14]
        if mode == "clap":
            for k in (4, 12):
                for delay in [0, .07, .15]:
                    add(out, base+k+delay, snare, .5)
            for k in (3, 6, 10, 15):
                add(out, base+k+.035, steel, .45 if k == 6 else .24)
            continue
        for k in feet:
            add(out, base+k, kick, 1.0 if k % 4 == 0 else .76)
        for k in ([4, 12] if mode != "boss" else [8]):
            add(out, base+k+.025, snare, .68 if hard else .42)
        for k in range(0, 16, 1 if hard else 2):
            sound = wash if k % 4 == 2 else hat
            add(out, base+k+.04*(k%2), sound, (.27 if k%4 == 2 else .11)*rng.uniform(.75, 1.0))
        for k in ([3, 7, 10, 15] if hard else [7, 14]):
            add(out, base+k, steel, .22 if k == 7 else .12)
        if b % 4 == 3:
            for k in (12, 13, 14, 15):
                add(out, base+k, snare, .16+.095*(k-12))
        if hard and b%4==3:
            t = tline(.98)
            sweep = filt(rng.normal(size=len(t)), [1500,7100],"band") * t**3
            add(out, base+8, sweep, .32)
        if b % 4 == 0 or (hard and b%2==0):
            t = tline(1.25)
            add(out, base, filt(rng.normal(size=len(t)), 3200, "high")*np.exp(-4*t), .34)
    return np.tanh(1.7*out)


def string(note, steps, style):
    t = tline(steps/8+.12)
    f = 440*2**((note-69)/12)
    phase = TAU*f*(t + .00043*(1-np.exp(-110*t)))
    wave = np.sin(phase) + .45*np.sin(2*phase) + .2*np.sin(3*phase)
    if style == "chug":
        # Detuned power chord, a pick transient, then cabinet filtering.
        phase *= 2
        p = phase*(1+.0008*np.sin(28*t))
        strings = sum(signal.sawtooth(p*r, .13) for r in [1.0, 1.006, 1.498, 2.002])
        pick = filt(rng.normal(size=len(t)), 1700, "high")*np.exp(-78*t)
        drive = filt(strings, [125, 4400], "band")
        wave = np.tanh(5*drive+2*pick)
        wave = filt(wave, [112, 4750], "band", 4)
        wave += .94*filt(wave, [760, 1680], "band")
        wave = .68*np.tanh(wave*1.8)+.27*np.sin(phase*.5)
    if style == "pad":
        wave = sum(signal.sawtooth(phase*r,.52) for r in [1.0,1.012,1.498,2.002])
        wave = filt(wave, 1700) * (1-np.exp(-13*t))
    if style == "lead":
        wave = np.tanh(1.9*(signal.sawtooth(phase,.25)+.61*signal.sawtooth(phase*1.009,.21)))
        wave = filt(wave, 2800)+.22*np.sin(phase)
    if style == "bass":
        wave = np.tanh(2.3*wave) + .29*np.sin(phase*3.002)
        wave = filt(wave, 710)
    decay = {"chug": 2.8, "pad": .45, "lead": 3.0, "bass": 2.0}[style]
    return wave * (1-np.exp(-650*t))*np.exp(-decay*t-72*np.maximum(0, t-steps/8))


def groove(mode, style, alt=0, voice=0):
    out = np.zeros(N)
    notes = [0, 0, 3, 1, 0, 7, 5, 1, 8, 8, 5, 7, 3, 1, 0, 0]
    for b in range(16):
        root = 29 + notes[b]
        if alt:
            root = 29 + [0, 0, 1, 5, 0, 3, 7, 8, 5, 5, 3, 1, 8, 7, 1, 0][b]
        if style == "pad":
            add(out, 16*b, string(root+12, 15.5, style), .72)
            continue
        if style == "lead":
            phrase = [(2, 12, 2), (6, 19, 1), (9, 15, 2), (14, 12, 1)]
            if b%2: phrase = [(0, 7, 3), (6, 12, 3), (11, 10, 1)]
            if voice%2: phrase = [(1, 15, 2), (4, 12, 3), (10, 7, 3), (15, 10, 1)]
            if voice >= 2:
                phrase = [(k, a + (12 if (i+voice)%3 == 0 else 0), d) for i,(k,a,d) in enumerate(phrase)]
            if b%4 == 3: phrase = [(1, 7, 2), (5, 12, 5)]
            if mode == "hall" and b % 4 == 2: phrase = [(6, 12, 3)]
            if mode == "rush":
                phrase = [(3,19,3),(7,15,1),(10,12,4)] if b%2 == 0 else [(2,7,2),(6,12,6)]
                if b%4==0: phrase=[]
            if mode == "boss": phrase = [(0, 12, 6), (10, 7, 4)]
            for k, a, d in phrase:
                add(out, 16*b+k, string(root+12+a,d,style), .86 if k%4 else 1)
            continue
        seq = [(0, 0, 2.5), (3, 0, .85), (6, 0, 1.6), (8, 0, 2), (11, 7, 1), (14, 0, 1.65)]
        if mode == "hall":
            seq = [(0, 0, 3), (6, 0, 1.5), (8, 0, 2.4), (11, 12, 1.4), (14, 7, 1.2)]
        if mode == "boss":
            seq = [(0, 0, 2), (3, 0, 2), (6, 0, 1.4), (8, 12, 2), (11, 0, 1.5), (14, 7, 1.6)]
        if b%2:
            seq = seq[:3] + [(10, 0, 1.2), (12, 7, 1.2), (15, 0, .85)]
        if b%4 == 3: seq = seq[:3] + [(11, 0, 1), (14, 0, .85)]
        if style=="chug" and b%4==2: seq=[(0,0,5.5),(7,7,3.5),(11,3,4.5)]
        if mode=="rush" and b%2==1: seq=[(0,0,1.4),(2,0,1.4),(4,0,1.4),(7,7,3),(11,3,1.5),(14,0,1.8)]
        for k, a, d in seq:
            add(out, 16*b+k, string(root+a, d, style), 1 if k in (0,8) else .8)
    if style == "lead":
        out += .28*np.roll(out,round(3*STEP)) + .13*np.roll(out,round(6*STEP))
    return out


def render(name):
    mode, part = name[2:].split("_",1)
    if part in ("pulse","drive","drums","clap"):
        return drums("clap" if part=="clap" else mode)
    if mode == "tune":
        voice = ["choir","orangery","vault","treasury","belfry"].index(part)+1
        lead = groove("hall", "lead", 0, voice)
        return filt(lead, [1500, 3400, 1100, 4800, 1900][voice-1]) + .32*groove("hall", "pad")
    alt = int(part.endswith("2"))
    role = part.rstrip("2")
    if role in ("bass","low","riff"):
        if mode == "hall": return groove(mode,"bass",alt)+.24*groove(mode,"chug",alt)
        return groove(mode,"chug",alt)+.68*groove(mode,"bass",alt)
    if role == "choir":
        return groove(mode, "pad", alt)
    if role == "fast":
        return groove(mode,"lead",alt)+.38*drums("clap")
    if mode == "menu": return .52*groove("hall","bass")+.5*groove("hall","lead")+ .36*drums("hall")
    if mode == "shop": return .55*groove("hall","bass",1)+.44*groove("hall","lead",1,3)
    return groove(mode,"lead",alt,alt)


if __name__ == "__main__":
    config = ROOT / "game/data/music.json"
    layers = json.loads(config.read_text())["cues"]
    names = dict.fromkeys(l["file"] for c in layers.values() for l in c["layers"])
    with tempfile.TemporaryDirectory() as scratch:
        for name in names:
            if name.startswith("m_tune_return_"):
                continue  # Rendered by returns.py after the hall bass.
            x = np.tanh(1.6*filt(render(name), 32, "high"))
            x *= PEAK / np.abs(signal.resample(x, N*2)).max()
            # Leave headroom for MP3 transient overshoot. Hall cues return 2 dB.
            if name == "m_hall_clap": x *= 10 ** (-2 / 20)
            encode((name, x, scratch))
            print(name, round(10*np.log10(np.mean(x*x)),1), flush=True)
