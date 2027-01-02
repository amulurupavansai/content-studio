# python thumbs.py COVERS.json FRAMES_ROOT OUT_DIR     cover pictures (1080x1920) from caption-free frames.
# COVERS.json: [{"name", "src": "p1/0264.jpg", "lines": [white, yellow], "tag": "PART 1", "y": centre of the text, "zoom", "cx", "cy"}]
# Text and faces stay between y = 260 and 1660: Instagram's profile grid cuts off what is above and below.
import sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
here = os.path.dirname(os.path.abspath(__file__)); SPEC, ROOT, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; FONTS = os.path.join(os.path.dirname(os.path.abspath(SPEC)), 'fonts')
FT = [os.path.join(FONTS, f) for f in sorted(os.listdir(FONTS)) if 'black' in f.lower()][0]
def grade(im):
    hi = im.point(lambda v: max(0, int((v - 184) * 255 / 71))).filter(ImageFilter.GaussianBlur(22)); im = Image.blend(im, ImageChops.screen(im, hi), .38)
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.1).filter(ImageFilter.UnsharpMask(3, 60, 2))
def fit(s, width, top):
    z = top
    while ImageFont.truetype(FT, z).getlength(s) > width: z -= 4
    return ImageFont.truetype(FT, z)
for c in json.load(open(SPEC, encoding='utf-8')):
    im = Image.open(os.path.join(ROOT, c['src'])).convert('RGB').resize((W, H), Image.LANCZOS); k = c.get('zoom', 1.0); w, h = W / k, H / k
    x, y = min(max(c.get('cx', .5) * W - w / 2, 0), W - w), min(max(c.get('cy', .5) * H - h / 2, 0), H - h); im = grade(im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h)))
    fs = [fit(s, 940, c.get('size', 230)) for s in c['lines']]; hs = [f.size * .98 for f in fs]; top = c['y'] - sum(hs) / 2
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.rectangle((0, top - 40, W, top + sum(hs) + 60), fill=130); im = Image.composite(Image.new('RGB', (W, H), (6, 6, 16)), im, m.filter(ImageFilter.GaussianBlur(110)))
    sh = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sh); yy = top
    for s, f, q in zip(c['lines'], fs, hs): ds.text((W / 2, yy + q / 2 + 12), s, font=f, fill=230, anchor='mm', stroke_width=20); yy += q
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im); yy = top
    for i, (s, f, q) in enumerate(zip(c['lines'], fs, hs)): d.text((W / 2, yy + q / 2), s, font=f, fill=(255, 224, 43) if i == len(fs) - 1 else (255, 255, 255), anchor='mm', stroke_width=16, stroke_fill=(0, 0, 0)); yy += q
    f = ImageFont.truetype(FT, 58); n = f.getlength(c['tag']); ty = c.get('tag_y', 330); d.rounded_rectangle((W / 2 - n / 2 - 36, ty - 50, W / 2 + n / 2 + 36, ty + 50), 50, fill=(226, 38, 44), outline=(255, 255, 255), width=6); d.text((W / 2, ty), c['tag'], font=f, fill=(255, 255, 255), anchor='mm')
    im.save(os.path.join(OUT, c['name'] + '.jpg'), quality=93); print(c['name'])
