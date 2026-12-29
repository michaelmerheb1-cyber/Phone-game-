"""Numbers for a phone speaker: what is left when nothing under 200 Hz is heard.  python3 tools/music/measure.py [game folder]
Compares a game folder (sounds + data) against itself or against an older copy. Nothing is written."""
import json, os, subprocess, sys, wave
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import meter
SR = 44100; N = SR * 32; ST = 5512.5
PH = signal.butter(4, 200, "high", fs=SR, output="sos")
def phone(x): return signal.sosfilt(PH, x)
def loop(G, l):
    p = os.path.join(G, "sounds", l["file"] + ".mp3"); ch = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-"], capture_output=True).stdout, "<f4").reshape(-1, ch).T.astype(float)[:, SR:SR + N]
    if ch == 1: x = np.concatenate([x * min(1, 1 - l["pan"]), x * min(1, 1 + l["pan"])])
    return x * 10 ** (l["db"] / 20)
def share(x, lo, hi):
    P = np.abs(np.fft.rfft(x.mean(0))) ** 2; f = np.fft.rfftfreq(x.shape[1], 1 / SR); return P[(f >= lo) & (f < hi)].sum() / P.sum()
def flux(x, hop=441):
    f, t, S = signal.stft(phone(x.mean(0)), SR, nperseg=1024, noverlap=1024 - hop); S = np.log10(np.abs(S[4:]) + 2e-4); return np.maximum(0, np.diff(S, axis=1)).mean(0)
def hits(x):
    """separate attacks a second"""
    e = flux(x); return len(signal.find_peaks(e, height=.10, distance=5, prominence=.05)[0]) / 32
def off16(x):
    """how strong the in-between sixteenths are against the beats and half beats (1 = just as strong): double time shows here"""
    f, t, S = signal.stft(phone(x.mean(0)), SR, nperseg=512, noverlap=512 - 110); S = np.sqrt((np.abs(S[20:]) ** 2).sum(0)); e = np.maximum(0, S[4:] - S[:-4]); g = lambda s: np.mean([e[int(k * ST / 110) - 8:int(k * ST / 110) + 14].max() for k in range(s, 254, 2) if k > 1]); return g(1) / g(0)
def centroid(x):
    P = np.abs(np.fft.rfft(phone(x.mean(0)))) ** 2; f = np.fft.rfftfreq(x.shape[1], 1 / SR); k = f > 150; return np.exp((np.log(f[k]) * P[k]).sum() / P[k].sum())
def chroma(x):
    """16 bars x 16 steps x 12 notes, for comparing the two halves"""
    m = phone(x.mean(0)); w = int(ST * 2); out = []; f = np.fft.rfftfreq(1 << 15, 1 / SR); ok = (f > 250) & (f < 4200); pc = np.round(12 * np.log2(f[ok] / 440)).astype(int) % 12
    for s in range(256): X = np.abs(np.fft.rfft(m[np.arange(int(s * ST), int(s * ST) + w) % N] * np.hanning(w), 1 << 15))[ok]; out.append(np.bincount(pc, X ** 2, 12))
    c = np.sqrt(np.array(out)); return c - c.mean(0)
def alike(a, b): return float((a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum()))
def tidy(v): return " ".join(f"{q:6.1f}" for q in v)
def wav(G, n, d, rate=1.0):
    with wave.open(os.path.join(G, "sounds", n + ".wav")) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; sr = w.getframerate()
    return signal.resample_poly(x, SR // 100, sr // 100) * 10 ** (d / 20)
CB = 10 ** (np.arange(2.5, 3.96, .1))                      # third octaves 316 Hz to 8 kHz
def bands(x, w):
    """level in dB in each third octave, in windows of w seconds"""
    out = []
    for c in CB: y = signal.sosfilt(signal.butter(2, [c / 2 ** (1 / 6), c * 2 ** (1 / 6)], "band", fs=SR, output="sos"), x) ** 2; k = int(w * SR); q = np.concatenate([[0], np.cumsum(y)]); i = np.arange(0, max(1, len(y) - k), k // 4); out.append(10 * np.log10((q[np.minimum(i + k, len(y))] - q[i]) / k + 1e-12))
    return np.array(out)
def loud(x, w=.05):
    """loudest 50 ms, phone filter and ear weighting"""
    y = meter.kw(phone(np.concatenate([x, np.zeros(int(w * SR) + 1)]))) ** 2; q = np.concatenate([[0], np.cumsum(y)]); k = int(w * SR); return 10 * np.log10((q[k:] - q[:-k]).max() / k + 1e-12)
def limiter(x):
    """how hard the page's limiter is pushed (threshold -5, ratio 16): average and worst gain reduction in dB"""
    e = np.abs(x).max(0); a = np.exp(-1 / (.003 * SR)); r = np.exp(-1 / (.16 * SR)); e = e[:len(e) // 8 * 8].reshape(-1, 8).max(1); a **= 8; r **= 8; s = 0.; out = []
    for v in e: o = max(0., 20 * np.log10(max(v, 1e-6)) + 5) * (1 - 1 / 16); c = a if o > s else r; s = o + (s - o) * c; out.append(s)
    return np.mean(out), np.max(out)
if __name__ == "__main__":
    G = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../../game")
    M = json.load(open(os.path.join(G, "data/music.json"))); D = json.load(open(os.path.join(G, "data/sounds.json"))); L = {c: [loop(G, l) for l in q["layers"] if l.get("turn", 0) == 0] for c, q in M["cues"].items()}; TWO = any("turn" in l for l in M["cues"]["hall"]["layers"])
    ALL = ()
    for c in ("hall", "rush", "boss"):          # each cue, then its part B if it has one
        q = M["cues"][c]["layers"]; ALL += (c,)
        if any("turn" in l for l in q): M["cues"][c + "_b"] = {"layers": [l for l in q if l.get("turn", 1) == 1]}; L[c + "_b"] = [loop(G, l) for l in M["cues"][c + "_b"]["layers"]]; M["cues"][c] = {"layers": [l for l in q if l.get("turn", 0) == 0]}; ALL += (c + "_b",)
    print("1  layer            under120Hz  under200Hz  lost on a phone (LU)")
    for c in ALL:
        for l, x in zip(M["cues"][c]["layers"], L[c]): print(f"   {l['file']:14s} {100*share(x,0,120):8.0f}% {100*share(x,0,200):10.0f}% {meter.lufs(x)-meter.lufs(phone(x)):10.1f}")
    print("2  hall, adding layers one by one: LUFS, LUFS on phone, attacks/s, brightness Hz, 10-90% energy range Hz")
    s = 0
    for i, x in [q for c in ALL[:1 + TWO] for q in enumerate(sorted(L[c], key=lambda x, c=c: [l["from"] for l, y in zip(M["cues"][c]["layers"], L[c]) if y is x][0]))]:
        s = s * (i > 0) + x; P = np.cumsum(np.abs(np.fft.rfft(phone(s.mean(0)))) ** 2); f = np.fft.rfftfreq(N, 1 / SR); lo, hi = (f[np.searchsorted(P, q * P[-1])] for q in (.1, .9))
        print(f"   {meter.lufs(s):6.1f} {meter.lufs(phone(s)):6.1f} {hits(s):5.1f} {centroid(s):6.0f}   {lo:.0f}-{hi:.0f}")
    for i, n in ((3, "tune"), (4, "choir")):
        a = chroma(L["hall"][i]); print(f"   {n}: notes of bars 9-16 match bars 1-8 {alike(a[:128], a[128:]):.2f}; bars 5-8 match 1-4 {alike(a[:64], a[64:128]):.2f}; brightness {centroid(L['hall'][i][:, :N//2]):.0f} -> {centroid(L['hall'][i][:, N//2:]):.0f} Hz")
    full = {c: sum(q) for c, q in L.items()}; h = np.array([10 * np.log10((phone(b) ** 2).mean()) for b in np.split(full["hall"], 32, 1)]); print("   half-bars on phone, dB:", tidy(h))
    print("3  cue   LUFS  phone  off-16ths  brightness   share 200-700  700-2500  2500+")
    for c in ALL: x = phone(full[c]); print(f"   {c}: {meter.lufs(full[c]):6.1f} {meter.lufs(x):6.1f} {off16(full[c]):8.2f} {centroid(full[c]):8.0f} {100*share(x,200,700):12.0f}% {100*share(x,700,2500):8.0f}% {100*share(x,2500,20000):6.0f}%")
    r = sum(L["rush"][:2]); print(f"   rush without its last layer: {meter.lufs(r):.1f} LUFS, off-16ths {off16(r):.2f}, {centroid(r):.0f} Hz")
    print("4  effect      dB   loudest 50 ms over full hall / rush / boss     bands (of 15) 6 dB over the hall, boss   best band over hall, boss")
    mu = {c: 10 * np.log10((meter.kw(phone(full[c])) ** 2).mean()) for c in ("hall", "rush", "boss")}; mb = {c: np.median(bands(full[c].mean(0), .02), 1) for c in mu}
    for n in ("shot", "heavy", "laser", "flame", "hit", "kill1", "kill2", "kill3", "kill4", "kill5", "die", "zap", "bell", "bell_perfect", "windup", "slam", "gate", "die_big", "bell_ready"):
        x = wav(G, n, D[n]["db"]); v = loud(x); d = 20 * np.log10(.62) if n == "bell_perfect" else 0; b = bands(np.concatenate([np.zeros(900), x, np.zeros(2000)]), .02).max(1)
        print(f"   {n:12s} {D[n]['db']:5.0f}   {v-mu['hall']-d:6.1f} {v-mu['rush']-d:6.1f} {v-mu['boss']-d:6.1f}          {(b-mb['hall']-d>6).sum():3d} {(b-mb['boss']-d>6).sum():3d}          {(b-mb['hall']-d).max():6.1f} {(b-mb['boss']-d).max():6.1f}")
    def edge(x): return signal.sosfilt(signal.butter(4, [2000, 4000], "band", fs=SR, output="sos"), x)
    def peak(x, w=.02): q = np.concatenate([[0], np.cumsum(edge(np.concatenate([x, np.zeros(int(w * SR) + 1)])) ** 2)]); k = int(w * SR); return 10 * np.log10((q[k:] - q[:-k]).max() / k + 1e-12)
    print("5  2 to 4 kHz: loudest 20 ms of the sound over the middle 20 ms of the full music"); e = {}
    for c in ALL: q = np.concatenate([[0], np.cumsum(edge(full[c].mean(0)) ** 2)]); k = int(.02 * SR); e[c] = 10 * np.log10(np.median((q[k:] - q[:-k])[::k // 2]) / k + 1e-12)
    for n in ("shot", "laser", "flame", "heavy", "hit"): v = peak(wav(G, n, D[n]["db"])); print(f"   {n:6s}", "  ".join(f"{c} {v - q:5.1f}" for c, q in e.items()))
    print("   8 s against the next 8 s, notes:", "; ".join(f"{c} " + " ".join(f"{alike(h[i:i+64], h[i+64:i+128]):.2f}" for i in (0, 64, 128)) for c in ALL for h in [chroma(full[c])]))
    print("   part A against part B, notes:", ", ".join(f"{c} {alike(chroma(full[c]), chroma(full[c + '_b'])):.2f}" for c in ("hall", "rush", "boss") if c + "_b" in full))
    p = phone(L["hall"][0].mean(0)); k = 441; q = np.sqrt((p[:N // k * k].reshape(-1, k) ** 2).mean(1)).reshape(16, -1); f, t, S = signal.stft(p, SR, nperseg=2048, noverlap=2048 - 441); i = np.searchsorted(f, np.geomspace(200, 8000, 25)); S = np.stack([np.sqrt((np.abs(S[a:b]) ** 2).sum(0)) for a, b in zip(i, i[1:])]); w = S.shape[1] // 16
    for n, F in (("loudness every 10 ms", q), ("the same in 24 bands", np.stack([S[:, a * w:(a + 1) * w].ravel() for a in range(16)]))): F = F / np.linalg.norm(F, axis=1, keepdims=True); C = F @ F.T; print(f"6  pulse, bar against bar ({n}): next bar {np.diag(C, 1).mean():.2f}, two bars on {np.diag(C, 2).mean():.2f} (closest {np.diag(C, 2).max():.2f}), any two bars {C[np.triu_indices(16, 1)].mean():.2f}")
    y = np.zeros(N + SR); R = np.random.default_rng(1)
    def fire(n, every, t0=0.):
        x = wav(G, n, D[n]["db"]); t = t0
        while t < 32: i = int(t * SR); y[i:i + len(x)] += x; t += every * R.uniform(.9, 1.1)
    fire("shot", .1); a = y[:N].copy(); fire("hit", .07); fire("kill2", .4); fire("kill4", .4, .2); z = np.stack([y[:N]] * 2)
    print(f"   10 shots a second: {meter.lufs(np.stack([a]*2)):.1f} LUFS; shots+hits+kills {meter.lufs(z):.1f} LUFS; share over 6 kHz in the shots {100*share(np.stack([a]*2),6000,20000):.0f}%")
    for c in mu: print(f"   limiter, {c}: music alone %.1f / %.1f dB, with the fight %.1f / %.1f dB" % (*limiter(full[c]), *limiter(full[c] + z)))
    print("size of sounds: %.2f MB" % (sum(os.path.getsize(os.path.join(G, "sounds", f)) for f in os.listdir(os.path.join(G, "sounds"))) / 1e6))
