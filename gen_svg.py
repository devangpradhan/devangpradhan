# Generates dark_mode.svg / light_mode.svg. Edit ROWS / MARQUEE (photo: ascii/photo2ascii.py), rerun: python gen_svg.py <repo_dir>
# Layout: every row spans the card (key on the left, value on the right); the ASCII photo sits in the middle
# on the same grid at half size; each row's dots stop where the photo's outline starts, so rows run into it and out again.
import sys, os, random
from xml.sax.saxutils import escape as e

CARD_W = 985
FS = 14  # text font size; a glyph is 0.6em wide
CHAR_W = 0.6 * FS
W = int((CARD_W - 30) / CHAR_W)  # chars per row (113); today.py's ROW_W must match
LS = FS * 1.2  # line spacing; the photo uses half of it, so 2 photo lines fill exactly 1 text row
RAMP = ' .:-=+*#%@'  # same sparse -> dense ramp as ascii/photo2ascii.py
FRAMES = 3  # ASCII shimmer frames for the photo (1 = no shimmer)
NAME = 'devang@pradhan'
ROWS = [  # ('header', title) | (key path, value) | ('stat', label, id, css class, suffix) | None = blank line
    ('header', NAME),
    (['OS'], 'TODO: Windows 11, Android'),
    ('stat', 'Uptime', 'age_data', 'value', ''),  # filled daily by today.py
    (['Host'], 'TODO: company / university'),
    (['Kernel'], 'TODO: job title'),
    (['IDE'], 'TODO: VSCode, ...'),
    None,
    (['Languages', 'Programming'], 'TODO: Python, JavaScript'),
    (['Languages', 'Computer'], 'TODO: HTML, CSS, JSON'),
    (['Languages', 'Real'], 'TODO: English, Hindi'),
    None,
    (['Hobbies', 'Software'], 'TODO: hobby'),
    (['Hobbies', 'Hardware'], 'TODO: hobby'),
    ('header', '- Contact'),
    (['Email', 'Personal'], 'devangpradhan@zohomail.in'),
    (['LinkedIn'], 'in/devangpradhan'),
    (['GitHub'], 'devangpradhan'),
    ('header', '- GitHub Stats'),
    ('stat', 'Repos', 'repo_data', 'value', ''),
    ('stat', 'Contributed', 'contrib_data', 'value', ''),
    ('stat', 'Stars', 'star_data', 'value', ''),
    ('stat', 'Commits', 'commit_data', 'value', ''),
    ('stat', 'Followers', 'follower_data', 'value', ''),
    ('stat', 'Lines of Code', 'loc_data', 'value', ''),
    ('stat', 'Added', 'loc_add', 'addColor', '++'),
    ('stat', 'Deleted', 'loc_del', 'delColor', '--'),
]
MAX_VALUE = 28  # widest value today.py writes ("26 years, 11 months, 28 days"); the photo must not cover it
MARQUEE = 'TODO: Python ✦ JavaScript ✦ React ✦ your tagline here ✦ '  # scrolling strip at the bottom
THEMES = {
    'dark_mode.svg': dict(key='#ffa657', value='#a5d6ff', add='#3fb950', dele='#f85149', cc='#616e7f', bg='#161b22', fg='#c9d1d9', glow=1.2),
    'light_mode.svg': dict(key='#953800', value='#0a3069', add='#1a7f37', dele='#cf222e', cc='#c2cfde', bg='#f6f8fa', fg='#24292f', glow=0),
}

def load_art(name):  # ASCII art made by ascii/photo2ascii.py
    return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ascii', name), encoding='utf-8').read().rstrip('\n').split('\n')

def header(y, title):
    return f'<tspan x="15" y="{y}">{e(title)}</tspan> -{"—" * (W - len(title) - 5)}-—-'

def row(y, keys, value):
    keytxt = '.'.join(keys)
    k = '.'.join(f'<tspan class="key">{e(x)}</tspan>' for x in keys)
    dots = W - 2 - len(keytxt) - 1 - len(value) - 2
    assert len(value) <= MAX_VALUE, f'value too long, the photo would cover it: {value}'
    return f'<tspan x="15" y="{y}" class="cc">. </tspan>{k}:<tspan class="cc"> {"." * dots} </tspan><tspan class="value">{e(value)}</tspan>'

def stat(y, label, eid, cls, suffix):  # today.py rewrites the value and its dots; start at 0
    dots = W - len(f'. {label}:') - 1 - len(suffix) - 2
    sfx = f'<tspan class="{cls}">{suffix}</tspan>' if suffix else ''
    return (f'<tspan x="15" y="{y}" class="cc">. </tspan><tspan class="key">{label}</tspan>:<tspan class="cc" id="{eid}_dots"> {"." * dots} </tspan>'
            f'<tspan class="{cls}" id="{eid}">0</tspan>{sfx}')

def build(t):
    body = LS * len(ROWS) + 50  # card height above the marquee strip
    lines = []
    for i, r in enumerate(ROWS):
        y = 35 + LS * i
        if r is None: continue
        lines.append(header(y, r[1]) if r[0] == 'header' else stat(y, *r[1:]) if r[0] == 'stat' else row(y, *r))
    # each line is its own <text>: opacity animations don't apply to a bare <tspan>
    rows = '\n'.join(f'<text class="row" style="animation-delay:{0.3 + 0.05 * i:.2f}s">{l}</text>' for i, l in enumerate(lines))

    # photo: glyphs exactly half a text glyph (FS/2), lines exactly half a row (LS/2), so it sits on the text grid
    ART = load_art('photo.txt')
    cols = max(map(len, ART))
    afs, lh, aw = FS / 2, LS / 2, CHAR_W / 2
    tl = aw * cols
    key_end = 15 + CHAR_W * max(len('. ' + '.'.join(r[0]) + ': ') for r in ROWS if r and r[0] not in ('header', 'stat'))
    value_start = 15 + CHAR_W * (W - MAX_VALUE - 1)
    assert len(ART) <= 2 * len(ROWS), f'photo has {len(ART)} lines, max {2 * len(ROWS)}: use fewer columns in photo2ascii.py'
    art_x = 15 + CHAR_W * round((CARD_W / 2 - tl / 2 - 15) / CHAR_W)  # start on a text column
    off = (2 * len(ROWS) - 1 - len(ART)) // 2  # first photo line, in half rows: centred, baselines on the grid
    base = lambda i: 35 + lh * (off + i)
    art_box = (base(0) - lh, lh * len(ART) + lh)
    # per text row: hide the dots between the photo's leftmost and rightmost glyph on the lines that row overlaps
    mask = []
    for r in range(len(ROWS)):
        near = [ART[i] for i in (2 * r - off - 1, 2 * r - off, 2 * r - off + 1) if 0 <= i < len(ART) and ART[i].strip()]
        if not near: continue
        x0 = art_x + aw * (min(len(l) - len(l.lstrip()) for l in near) - 1)
        x1 = art_x + aw * (max(len(l.rstrip()) for l in near) + 1)
        x0, x1 = 15 + CHAR_W * ((x0 - 15) // CHAR_W), 15 + CHAR_W * -(-(x1 - 15) // CHAR_W)  # snap to whole text glyphs
        assert key_end <= x0 and x1 <= value_start, 'photo too wide: it would cover a key or value; use fewer columns'
        y = 35 + LS * r
        mask.append(f'<rect x="{x0:.1f}" y="{y - LS * 0.75:.1f}" width="{x1 - x0:.1f}" height="{LS:.1f}" fill="{t["bg"]}"/>')
    mask = '\n'.join(mask)
    # shimmer frames (0.2s each): frame 0 is the original; others move ~12% of glyphs one step along the ramp
    rnd = random.Random(1)
    def nudge(c):
        i = RAMP.find(c)
        return c if i < 1 or rnd.random() > 0.12 else RAMP[max(1, min(len(RAMP) - 1, i + rnd.choice((-1, 1))))]
    frames = [ART] + [[''.join(map(nudge, l)) for l in ART] for _ in range(FRAMES - 1)]
    art = '\n'.join(f'<text class="ascii f{n}" font-size="{afs}px">'
                    + ''.join(f'<tspan x="{art_x:.1f}" y="{base(i):.1f}" textLength="{aw * len(l):.1f}" lengthAdjust="spacingAndGlyphs">{e(l)}</tspan>' for i, l in enumerate(f) if l)
                    + '</text>' for n, f in enumerate(frames))

    h = body + 40  # marquee strip below the card body
    my = body + 26
    text = MARQUEE
    while len(text) * 10 < CARD_W: text += MARQUEE  # one copy must be wider than the card
    n = len(text) * 10  # textLength pins each copy to exactly n px, so shifting by n loops seamlessly
    copies = ''.join(f'<text x="{x}" y="{my}" textLength="{n}" lengthAdjust="spacing" class="value">{e(text)}</text>' for x in (0, n))
    glow = (f'<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="{t["glow"]}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>') if t['glow'] else ''
    return f'''<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="{CARD_W}px" height="{h}px" font-size="{FS}px">
<style>
@font-face {{
src: local('Consolas'), local('Consolas Bold');
font-family: 'ConsolasFallback';
font-display: swap;
-webkit-size-adjust: 109%;
size-adjust: 109%;
}}
.key {{fill: {t['key']};}}
.value {{fill: {t['value']};}}
.addColor {{fill: {t['add']};}}
.delColor {{fill: {t['dele']};}}
.cc {{fill: {t['cc']};}}
text, tspan {{white-space: pre;}}
text {{fill: {t['fg']};}}
.row {{animation: show .4s ease-out both;}}
@keyframes show {{from {{opacity: 0; transform: translateX(-8px);}} to {{opacity: 1; transform: none;}}}}
.marquee {{animation: scroll {n / 60:.1f}s linear infinite;}}
@keyframes scroll {{from {{transform: translateX(0);}} to {{transform: translateX(-{n}px);}}}}
.ascii:not(.f0) {{visibility: hidden;}}
{''.join(f'.f{i} {{animation: frame {0.2 * FRAMES:.2f}s steps(1) {-0.2 * i:.2f}s infinite;}}' for i in range(FRAMES)) if FRAMES > 1 else ''}
@keyframes frame {{0% {{visibility: visible;}} {100 / FRAMES:.2f}%, 100% {{visibility: hidden;}}}}
.scan {{animation: scan 1.8s ease-out both;}}
@keyframes scan {{from {{transform: scaleY(0);}} to {{transform: none;}}}}
@media (prefers-reduced-motion: reduce) {{.row, .ascii, .marquee, .scan {{animation: none;}}}}
</style>
<rect width="{CARD_W}px" height="{h}px" fill="{t['bg']}" rx="15"/>
{rows}
{mask}
<clipPath id="scan"><rect class="scan" x="{art_x - 12:.1f}" y="{art_box[0]:.1f}" width="{tl + 24:.1f}" height="{art_box[1]:.1f}" style="transform-origin: 0 {art_box[0]:.1f}px"/></clipPath>
{glow}
<g clip-path="url(#scan)"{' filter="url(#glow)"' if t['glow'] else ''}>
{art}
</g>
<clipPath id="strip"><rect y="{body}" width="{CARD_W}" height="40" rx="15"/></clipPath>
<line x1="15" x2="970" y1="{body}" y2="{body}" stroke="{t['cc']}" stroke-dasharray="4 4"/>
<g clip-path="url(#strip)"><g class="marquee">{copies}</g></g>
</svg>'''

out = sys.argv[1] if len(sys.argv) > 1 else '.'
svgs = {name: build(t) for name, t in THEMES.items()}  # build both first, so an error never leaves a half-written SVG
for name, svg in svgs.items():
    with open(os.path.join(out, name), 'w', encoding='utf-8') as f: f.write(svg)
print('ok')
