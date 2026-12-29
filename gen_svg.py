# Generates dark_mode.svg / light_mode.svg. Edit ROWS/CONTACT/ART, rerun: python gen_svg.py <repo_dir>
import sys, os
from xml.sax.saxutils import escape as e
W = 60  # every right-hand row is 60 monospace chars wide
NAME = 'devang@pradhan'
ROWS = [  # (key path, value); None = blank spacer line
    (['OS'], 'TODO: Windows 11, Android'),
    (['Uptime'], None),  # filled daily by today.py (id=age_data)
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
]
CONTACT = [
    (['Email', 'Personal'], 'TODO: you@example.com'),
    (['LinkedIn'], 'TODO: handle'),
    (['GitHub'], 'devangpradhan'),
]
ART = r'''
 ██████╗ ██████╗ 
 ██╔══██╗██╔══██╗
 ██║  ██║██████╔╝
 ██║  ██║██╔═══╝ 
 ██████╔╝██║     
 ╚═════╝ ╚═╝     
'''.strip('\n').split('\n')
MARQUEE = 'TODO: Python ✦ JavaScript ✦ React ✦ your tagline here ✦ '  # scrolling strip at the bottom
THEMES = {
    'dark_mode.svg': dict(key='#ffa657', value='#a5d6ff', add='#3fb950', dele='#f85149', cc='#616e7f', bg='#161b22', fg='#c9d1d9'),
    'light_mode.svg': dict(key='#953800', value='#0a3069', add='#1a7f37', dele='#cf222e', cc='#c2cfde', bg='#f6f8fa', fg='#24292f'),
}

def header(y, title):
    return f'<tspan x="390" y="{y}">{e(title)}</tspan> -{"—" * (W - len(title) - 4)}-—-'

def row(y, keys, value):
    keytxt = '.'.join(keys)
    k = '.'.join(f'<tspan class="key">{e(x)}</tspan>' for x in keys)
    if value is None:  # uptime row: today.py rewrites the dots and value
        return (f'<tspan x="390" y="{y}" class="cc">. </tspan>{k}:<tspan class="cc" id="age_data_dots"> ... </tspan>'
                f'<tspan class="value" id="age_data">0 years</tspan>')
    dots = W - 2 - len(keytxt) - 1 - len(value) - 2
    assert dots >= 1, f'value too long for one row: {value}'
    return f'<tspan x="390" y="{y}" class="cc">. </tspan>{k}:<tspan class="cc"> {"." * dots} </tspan><tspan class="value">{e(value)}</tspan>'

STATS = '''<tspan x="390" y="{y0}" class="cc">. </tspan><tspan class="key">Repos</tspan>:<tspan class="cc" id="repo_data_dots"> .... </tspan><tspan class="value" id="repo_data">0</tspan> {{<tspan class="key">Contributed</tspan>: <tspan class="value" id="contrib_data">0</tspan>}} | <tspan class="key">Stars</tspan>:<tspan class="cc" id="star_data_dots"> ........... </tspan><tspan class="value" id="star_data">0</tspan>
<tspan x="390" y="{y1}" class="cc">. </tspan><tspan class="key">Commits</tspan>:<tspan class="cc" id="commit_data_dots"> ................. </tspan><tspan class="value" id="commit_data">0</tspan> | <tspan class="key">Followers</tspan>:<tspan class="cc" id="follower_data_dots"> ....... </tspan><tspan class="value" id="follower_data">0</tspan>
<tspan x="390" y="{y2}" class="cc">. </tspan><tspan class="key">Lines of Code on GitHub</tspan>:<tspan class="cc" id="loc_data_dots">. </tspan><tspan class="value" id="loc_data">0</tspan> ( <tspan class="addColor" id="loc_add">0</tspan><tspan class="addColor">++</tspan>, <tspan id="loc_del_dots"> </tspan><tspan class="delColor" id="loc_del">0</tspan><tspan class="delColor">--</tspan> )'''

def build(t):
    lines, y = [header(30, NAME)], 50
    for r in ROWS:
        lines.append(f'<tspan x="390" y="{y}" class="cc">. </tspan>' if r is None else row(y, *r)); y += 20
    y += 20; lines.append(header(y, '- Contact')); y += 20
    for r in CONTACT: lines.append(row(y, *r)); y += 20
    y += 20; lines.append(header(y, '- GitHub Stats')); y += 20
    lines.append(STATS.format(y0=y, y1=y + 20, y2=y + 40)); y += 40
    h = max(530, y + 20)
    my = h + 26; h += 40  # marquee strip below the card body
    text = MARQUEE
    while len(text) * 10 < 985: text += MARQUEE  # one copy must be wider than the card
    n = len(text) * 10  # textLength pins each copy to exactly n px, so shifting by n loops seamlessly
    copies = ''.join(f'<text x="{x}" y="{my}" textLength="{n}" lengthAdjust="spacing" class="value">{e(text)}</text>' for x in (0, n))
    art_top = (h - 40 * len(ART)) // 2 + 30
    art = '\n'.join(f'<tspan x="15" y="{art_top + 40 * i}">{e(l)}</tspan>' for i, l in enumerate(ART))
    lines = [l for chunk in lines for l in chunk.split('\n')]  # STATS holds 3 lines
    # each line is its own <text>: opacity animations don't apply to a bare <tspan>
    rows = '\n'.join(f'<text class="row" style="animation-delay:{0.3 + 0.08 * i:.2f}s">{l}</text>' for i, l in enumerate(lines))
    return f'''<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,monospace" width="985px" height="{h}px" font-size="16px">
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
.ascii {{animation: glow 6s ease-in-out infinite;}}
@keyframes show {{from {{opacity: 0; transform: translateX(-8px);}} to {{opacity: 1; transform: none;}}}}
@keyframes glow {{0%, 100% {{fill: {t['fg']};}} 33% {{fill: {t['key']};}} 66% {{fill: {t['value']};}}}}
.marquee {{animation: scroll {n / 60:.1f}s linear infinite;}}
@keyframes scroll {{from {{transform: translateX(0);}} to {{transform: translateX(-{n}px);}}}}
@media (prefers-reduced-motion: reduce) {{.row, .ascii, .marquee {{animation: none;}}}}
</style>
<rect width="985px" height="{h}px" fill="{t['bg']}" rx="15"/>
<text x="15" y="30" fill="{t['fg']}" class="ascii" font-size="32px">
{art}
</text>
{rows}
<clipPath id="strip"><rect y="{h - 40}" width="985" height="40" rx="15"/></clipPath>
<line x1="15" x2="970" y1="{h - 40}" y2="{h - 40}" stroke="{t['cc']}" stroke-dasharray="4 4"/>
<g clip-path="url(#strip)"><g class="marquee">{copies}</g></g>
</svg>'''

out = sys.argv[1] if len(sys.argv) > 1 else '.'
for name, t in THEMES.items():
    with open(os.path.join(out, name), 'w', encoding='utf-8') as f: f.write(build(t))
print('ok')
