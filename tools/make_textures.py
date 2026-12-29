"""Makes game/textures/digits.png from the title font. Letters: 0-9 . K M B T -"""
import io, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/")
f = TTFont(G + "fonts/lilita-one.woff2"); f.flavor = None
b = io.BytesIO(); f.save(b); b.seek(0)
font = ImageFont.truetype(b, 104)
im = Image.new("RGBA", (512, 512))
for i, c in enumerate("0123456789.KMBT-"):
    cell = Image.new("L", (128, 128)); edge = Image.new("L", (128, 128))
    w = font.getlength(c)
    s = min(1.0, 74 / w)
    ft = font if s == 1 else font.font_variant(size=int(104 * s))
    x, y = 64 - ft.getlength(c) / 2, 108
    ImageDraw.Draw(cell).text((x, y), c, 255, ft, anchor="ls")
    ImageDraw.Draw(edge).text((x, y), c, 255, ft, anchor="ls", stroke_width=9, stroke_fill=255)
    im.paste(Image.merge("RGBA", (cell, cell, cell, edge)), (i % 4 * 128, i // 4 * 128))
im.save(G + "textures/digits.png")
