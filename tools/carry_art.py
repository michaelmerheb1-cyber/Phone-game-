"""Draws the five signs that hang over carriers: a health box, a shield, a bullet, a crank and a bell. Out: game/textures/carry.png"""
from PIL import Image, ImageDraw, ImageFilter
import math
S = 4; N = 192 * S
out = Image.new("RGBA", (N * 5, N))
def base(c, hi, lo):
    im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im); p = 14 * S
    d.rounded_rectangle([p, p, N - p, N - p], 34 * S, fill=(26, 10, 14, 255))
    d.rounded_rectangle([p + 7 * S, p + 7 * S, N - p - 7 * S, N - p - 7 * S], 28 * S, fill=lo)
    d.rounded_rectangle([p + 7 * S, p + 7 * S, N - p - 7 * S, N - p - 17 * S], 28 * S, fill=c)
    d.rounded_rectangle([p + 16 * S, p + 14 * S, N - p - 16 * S, p + 26 * S], 6 * S, fill=hi)
    return im, d
W = (255, 250, 238, 255); K = (26, 10, 14, 255); m = N // 2
def poly(d, pts, fill, w=6):
    q = [(m + x * S, m + y * S) for x, y in pts]
    d.line(q + [q[0], q[1]], fill=K, width=w * 2 * S, joint="curve"); d.polygon(q, fill=fill)
im, d = base((52, 184, 92, 255), (150, 240, 170, 255), (24, 112, 56, 255))
poly(d, [(-15, -46), (15, -46), (15, -15), (46, -15), (46, 15), (15, 15), (15, 46), (-15, 46), (-15, 15), (-46, 15), (-46, -15), (-15, -15)], W)
out.paste(im, (0, 0))
im, d = base((104, 128, 172, 255), (190, 208, 240, 255), (58, 74, 110, 255))
sh = [(-42, -40), (0, -50), (42, -40), (40, 4), (26, 32), (0, 52), (-26, 32), (-40, 4)]
poly(d, sh, W); d.polygon([(m + x * S, m + y * S) for x, y in [(0, -38), (31, -31), (30, 2), (19, 24), (0, 39)]], fill=(150, 170, 206, 255))
out.paste(im, (N, 0))
im, d = base((206, 52, 42, 255), (255, 150, 130, 255), (126, 22, 20, 255))
bl = [(-20, 48), (-20, -10)] + [(-20 * math.cos(a), -10 - 44 * math.sin(a)) for a in [i * math.pi / 14 for i in range(1, 14)]] + [(20, -10), (20, 48)]
poly(d, bl, W); d.rectangle([m - 20 * S, m + 18 * S, m + 20 * S, m + 27 * S], fill=(214, 150, 70, 255)); d.rectangle([m - 20 * S, m + 34 * S, m + 20 * S, m + 48 * S], fill=(214, 150, 70, 255))
out.paste(im, (N * 2, 0))
im, d = base((236, 134, 26, 255), (255, 210, 130, 255), (150, 74, 8, 255))
for ox in (-26, 14): poly(d, [(ox - 14, -44), (ox + 12, -44), (ox + 34, 0), (ox + 12, 44), (ox - 14, 44), (ox + 8, 0)], W)
out.paste(im, (N * 3, 0))
im, d = base((222, 176, 34, 255), (255, 240, 150, 255), (140, 100, 8, 255))
poly(d, [(-46, 28), (-34, 14), (-29, -18), (-17, -40), (0, -46), (17, -40), (29, -18), (34, 14), (46, 28)], W); d.ellipse([m - 12 * S, m + 30 * S, m + 12 * S, m + 52 * S], fill=W, outline=K, width=5 * S)
out.paste(im, (N * 4, 0))
out.resize((192 * 5, 192), Image.LANCZOS).save("game/textures/carry.png")
