"""Loudness, peaks, pictures: how the music is checked without ears."""
import numpy as np
from scipy import signal
SR = 44100
def kw(x):
    x = signal.sosfilt([[1.5308412300498355, -2.6509799951536985, 1.1690790799210682, 1, -1.6636551132560204, 0.7125954280732254]], x)
    return signal.sosfilt([[1.0, -2.0, 1.0, 1, -1.9891696736297957, 0.9891990357870394]], x)
def lufs(st, sr=SR):
    """BS.1770 gated loudness of a [2,n] loop (played twice so filters and tails settle)"""
    y = kw(np.concatenate([st, st], 1)); p = (y ** 2).sum(0); c = np.cumsum(np.concatenate([[0], p])); w = int(.4 * sr); h = int(.1 * sr)
    i = np.arange(st.shape[1], 2 * st.shape[1] - w, h); z = (c[i + w] - c[i]) / w; L = -.691 + 10 * np.log10(np.maximum(z, 1e-12))
    z = z[L > -70]; L = L[L > -70]; g = -.691 + 10 * np.log10(z.mean()) - 10
    return -.691 + 10 * np.log10(z[L > g].mean())
def tp(x): return 20 * np.log10(np.abs(signal.resample(x, x.shape[-1] * 4, axis=-1)).max())
OCT = [31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000]
def octaves(x):
    m = x.mean(0) if x.ndim == 2 else x; P = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR)
    return np.array([10 * np.log10(P[(f > c / 2 ** .5) & (f <= c * 2 ** .5)].sum() + 1e-9) for c in OCT])
def picture(x, path, title="", lo=40, hi=14000, w=1600, h=360):
    from PIL import Image, ImageDraw
    m = x.mean(0) if x.ndim == 2 else x; nf = 4096; hop = max(1, len(m) // w); f, t, S = signal.stft(m, SR, nperseg=nf, noverlap=nf - hop)
    S = 20 * np.log10(np.abs(S) + 1e-7); ys = np.geomspace(hi, lo, h); idx = np.clip(np.searchsorted(f, ys), 0, len(f) - 1); I = S[idx][:, :w]
    I = np.clip((I - (I.max() - 75)) / 75, 0, 1); rgb = np.stack([np.clip(I * 2.2 - .5, 0, 1), np.clip(I * 1.8 - .8, 0, 1), np.clip(np.sin(I * 3.1) * .7 + (I > .9) * .3, 0, 1)], -1)
    im = Image.fromarray((rgb * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for b in range(17): d.line([(b * w / 16, 0), (b * w / 16, h)], fill=(90, 90, 90))
    for q in (100, 200, 500, 1000, 2000, 5000, 10000): y = int(np.interp(-np.log(q), -np.log(ys), np.arange(h))); d.text((2, y), str(q), fill=(255, 255, 255))
    d.text((40, 2), title, fill=(255, 255, 0)); im.save(path); return im
