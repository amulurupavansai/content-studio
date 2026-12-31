"""Make a 1280x720 thumbnail: one rendered frame with a short headline over it.

Usage: python thumbnail.py --still <png> --line "He said 7..." --line "only 5 leaves!" --out <jpg>

Latin text only for now: the headline is drawn with Pillow, which does not shape Devanagari or Telugu.
"""
import argparse
import io
import os

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "fonts", "noto-sans-latin-700-normal.woff2")
SIZE = (1280, 720)


def _font(px: int) -> ImageFont.FreeTypeFont:
    f = TTFont(FONT)
    f.flavor = None                      # woff2 -> plain ttf, in memory
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, px)


def make(still: str, lines: list[str], out: str, colors=("#ffffff", "#ffd23f")) -> None:
    img = Image.open(still).convert("RGB")
    k = max(SIZE[0] / img.width, SIZE[1] / img.height)
    img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    left, top = (img.width - SIZE[0]) // 2, (img.height - SIZE[1]) // 2
    img = img.crop((left, top, left + SIZE[0], top + SIZE[1]))
    draw = ImageDraw.Draw(img)
    px = 90
    while px > 40 and max(draw.textlength(t, font=_font(px)) for t in lines) > SIZE[0] * 0.86:
        px -= 6
    font = _font(px)
    y = 10
    for i, text in enumerate(lines):
        w = draw.textlength(text, font=font)
        draw.text(((SIZE[0] - w) / 2, y), text, font=font, fill=colors[i % len(colors)],
                  stroke_width=max(6, px // 12), stroke_fill="#14261f")
        y += round(px * 1.08)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, quality=92)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", required=True)
    ap.add_argument("--line", action="append", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    make(a.still, a.line, a.out)
    print("wrote", a.out)
