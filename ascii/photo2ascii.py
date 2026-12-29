# Turns a transparent-background photo into clean ASCII art (asciinator style) for gen_svg.py.
# Dark areas become dense glyphs (hair, beard), light areas stay sparse; used by both card themes.
# Usage: python ascii/photo2ascii.py <photo.png> ascii/photo.txt [cols]
import sys
from PIL import Image, ImageOps, ImageFilter

RAMP = ' .:-=+*#%@'  # sparse -> dense; keep in sync with RAMP in gen_svg.py
CROP = (0.1, 0.0, 0.9, 1.0)  # left, top, right, bottom fractions of the photo to keep

src, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 64
im = Image.open(src).convert('RGBA')
w, h = im.size
im = im.crop((int(w * CROP[0]), int(h * CROP[1]), int(w * CROP[2]), int(h * CROP[3])))
rows = round(cols * 0.5 * im.height / im.width)  # a glyph is 0.6em wide x 1.2em tall
small = im.resize((cols, rows), Image.LANCZOS)
alpha = small.getchannel('A')
mask = alpha.point(lambda a: 255 if a > 128 else 0)
gray = ImageOps.autocontrast(small.convert('L').filter(ImageFilter.UnsharpMask(1, 120, 2)), cutoff=1, mask=mask)

lines = []
for y in range(rows):
    line = ''
    for x in range(cols):
        line += ' ' if alpha.getpixel((x, y)) < 128 else RAMP[(255 - gray.getpixel((x, y))) * (len(RAMP) - 1) // 255]
    lines.append(line.rstrip())
assert any(l.strip() for l in lines), 'no opaque pixels: is the background transparent?'
open(out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print(f'{cols}x{rows} -> {out}')
