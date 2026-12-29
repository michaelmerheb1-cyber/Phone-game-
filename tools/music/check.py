"""Reads back the finished MP3s and tests them: loop points, seam, timing of the drums, pitch of the tune, loudness. python3 tools/music/check.py"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import meter, mix, score
G = os.path.join(HERE, "../../game"); SR = 44100; N = score.N
def decode(name, raw=False):
    """raw=True ignores the gapless note in the file, like most browsers do"""
    p = os.path.join(G, "sounds", name + ".mp3"); ch = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    b = subprocess.run(["ffmpeg", "-v", "error"] + (["-flags2", "+skip_manual"] if raw else []) + ["-i", p, "-f", "f32le", "-"], capture_output=True).stdout; return np.frombuffer(b, "<f4").reshape(-1, ch).T.astype(float)
def lag(a, b, m=4000):
    n = 1 << 18; c = np.fft.irfft(np.fft.rfft(a[:n], 2 * n) * np.conj(np.fft.rfft(b[:n], 2 * n))); c = np.concatenate([c[-m:], c[:m]]); return int(c.argmax()) - m
def onsets(x, steps, lo=1500, hi=9000):
    """when the hit really starts, against the grid, in ms"""
    e = np.abs(signal.hilbert(signal.sosfiltfilt(signal.butter(2, [lo, hi], "band", fs=SR, output="sos"), x))); e = signal.lfilter(np.ones(44) / 44, 1, e); d = np.maximum(0, e - np.roll(e, 66)); out = []
    for s in steps:
        c = int(round(s * score.STEP)); w = np.arange(c - 1100, c + 1100) % N; q = d[w]; k = q.argmax(); th = q.max() * .5; f = np.argmax(q > th); out.append((f - 1100) / SR * 1000)
    return np.array(out)
def pitches(x, notes):
    """share of tune notes whose written pitch (or its octave) is the strongest line, and how far off in cents"""
    ok = 0; cents = []
    for s, m, l, f in notes:
        i = int((s + .35) * score.STEP); n = int(max(1.4, l * .8) * score.STEP); w = x[np.arange(i, i + n) % N] * np.hanning(n); X = np.abs(np.fft.rfft(w, 1 << 17)); fr = np.fft.rfftfreq(1 << 17, 1 / SR); best = []
        for k in range(52, 100): q = score.hz(k); b = (fr > q * .985) & (fr < q * 1.015); best.append(X[b].max())
        p = 52 + int(np.argmax(best)); ok += (p - m) % 12 == 0
        q = score.hz(m); b = (fr > q * .97) & (fr < q * 1.03); cents.append(1200 * np.log2(fr[b][X[b].argmax()] / q))
    return ok / len(notes), np.median(np.abs(cents))
if __name__ == "__main__":
    J = json.load(open(os.path.join(G, "data/music.json"))); pre = int(J["pre"] * SR); tot = 0
    for c, cue in J["cues"].items():
        full = {0: 0, 1: 0}; st = {}; turns = [0, 1] if any('turn' in l for l in cue['layers']) else [0]
        for l in cue["layers"]:
            d = decode(l["file"]); r = decode(l["file"], True); sz = os.path.getsize(os.path.join(G, "sounds", l["file"] + ".mp3")); tot += sz; dl = lag(r[0], d[0]); y = d[:, pre:pre + N]
            wrap = [np.abs(d[:, pre + o + N + np.arange(-64, 64)] - d[:, pre + o + np.arange(-64, 64)]).max() for o in (0, dl, int(.5 * SR))]          # the same sound must stand 32 s later at both loop points
            step = max(np.abs(np.diff(np.concatenate([y[:, -2:], y[:, :2]], 1))[:, 1]) / np.abs(np.diff(y)).max(1)); st[l["file"]] = y
            z = mix.place(y if y.shape[0] == 2 else y[0], l["pan"]) * 10 ** (l["db"] / 20); full = {t: f + z * (l.get("turn", t) == t) for t, f in full.items()}
            print(f"{l['file']:14s} {sz/1000:5.0f} kB {d.shape[1]/SR:6.3f} s  peak {20*np.log10(np.abs(d).max()):5.1f}  raw decoders start {dl/SR*1000:4.1f} ms late  loop mismatch {20*np.log10(max(wrap)+1e-9):6.1f} dB  seam step {step:.2f}  dc {y.mean():.0e}")
        for t in turns: print(f"== {c}{' part ' + 'AB'[t] if len(turns) > 1 else ''}: {meter.lufs(full[t]):.1f} LUFS, {meter.tp(full[t]):.1f} dBTP, bars", np.round([20 * np.log10(b.std()) for b in np.split(full[t], 16, 1)], 1))
        if c == "hall":
            o = onsets(st["m_hall_pulse"][0], [k for k in score.pulse_kicks() if k % 8 == 0]); print("   kicks off the grid: mean %.1f ms, worst %.1f ms" % (o.mean(), np.abs(o).max())); print("   tune: %.0f%% of notes read back right, typical error %.0f cents" % (100 * pitches(st["m_hall_tune"][0], score.parse(score.HOOK))[0], pitches(st["m_hall_tune"][0], score.parse(score.HOOK))[1]))
            for n, q in (("call", score.CALL), ("answer", score.ANSWER)): print("   part B, %s: %.0f%% of notes read back right, typical error %.0f cents" % (n, *(a * b for a, b in zip(pitches(st["m_hall_tune2"][0], score.parse(q)), (100, 1)))))
        if c == "rush": o = onsets(st["m_rush_drive"][0], [k for k in score.rush_kicks() if k % 4 == 0]); print("   kicks off the grid: mean %.1f ms, worst %.1f ms" % (o.mean(), np.abs(o).max())); print("   riff: %.0f%% right, part B %.0f%%" % tuple(100 * pitches(st[f][0], [q for q in score.parse(t) if q[0] >= score.LAND])[0] for f, t in (("m_rush_riff", score.RIFF), ("m_rush_riff2", score.RIFFB))))
        if c == "rush": h = [[20 * np.log10(b.std()) for b in np.split(full[t], 64, 1)] for t in turns]; print("   the drop: first bar, second bar, first bar after it, dB:", ["%.1f %.1f %.1f" % tuple(np.mean(q[i:i + 4]) for i in (0, 4, 8)) for q in h])
        if c == "boss": o = onsets(st["m_boss_drums"][0], [h for h in score.boss_hits() if h % 16 in (0, 6)]); print("   hits off the grid: mean %.1f ms, worst %.1f ms" % (o.mean(), np.abs(o).max())); print("   finale tune: %.0f%% right" % (100 * pitches(st["m_boss_fast"][0], [(s + 128, m - 12, l, f) for s, m, l, f in score.parse(score.BHOOK)])[0])); print("   part B tune: %.0f%% right" % (100 * pitches(st["m_boss_fast2"][0], [(s, m - 12, l, f) for s, m, l, f in score.parse(score.SLOW) + score.parse(score.STEPUP, 8)])[0]))
        if c == "menu": st_ = st["m_menu_air"].mean(0)
    print("all music", round(tot / 1e6, 2), "MB")
