"""Small, dependency-free drawing tools for the ocean illustrations."""
from html import escape
from pathlib import Path
from random import Random
from math import sin, cos, radians

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art"
INK = "#080f30"
PAPER = "#fff6db"


def group(content, move="", extra=""):
    t = f' transform="{move}"' if move else ""
    return f'<g{t}{(" " + extra) if extra else ""}>{content}</g>\n'


def at(x, y, content, scale=1, angle=0):
    return group(content, f'translate({x} {y}) rotate({angle}) scale({scale})')


def motion(name, content):
    return group(content, extra=f'class="{name}"')


def use(ref, x=0, y=0, more=""):
    return f'<use href="#{ref}" x="{x}" y="{y}" {more}/>'


def gradient(name, colors, direction=""):
    kind = "radialGradient" if direction.startswith("r") else "linearGradient"
    if kind == "radialGradient":
        direction = direction[1:]
    elif not direction:
        direction = 'x2="0" y2="1"'
    stops = ""
    for i, stop in enumerate(colors.split()):
        color, _, position = stop.partition(":")
        color, _, alpha = color.partition("/")
        opacity = f' stop-opacity="{alpha}"' if alpha else ""
        pos = position or str(round(i * 100 / (len(colors.split()) - 1), 2))
        stops += f'<stop offset="{pos}%" stop-color="#{color}"{opacity}/>'
    return f'<{kind} id="{name}" {direction}>{stops}</{kind}>\n'


def text(x, y, words, size, color=PAPER, weight=700, extra=""):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" {extra}>{escape(words)}</text>\n')


def beam(path, color, width, extra=""):
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" {extra}/>'


def fill(path, color, extra=""):
    return f'<path d="{path}" fill="{color}" {extra}/>'


def fixed(items, transform=""):
    return group(items, transform, f'stroke="{INK}" stroke-width="4"')


def disc(x, y, r, color, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {extra}/>'


def oval(x, y, w, h, color, extra=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="{color}" {extra}/>'


def box(x, y, w, h, color, radius=0, extra=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{color}" {extra}/>')


def stars(seed, count, y_end, x_end=1120, y_start=10):
    rng = Random(seed)
    lights = ""
    for i in range(count):
        x, y = rng.randrange(8, x_end), rng.randrange(y_start, y_end)
        if i % 11 == 0:
            lights += at(x, y, use('spark'), rng.choice([.42, .65, .9, 1.15]))
        else:
            lights += disc(x, y, rng.choice([.6, 1, 1.25, 1.65]), '#efeeff',
                           f'opacity=".{rng.randint(3, 9)}"')
    return lights


def seaweed(seed, count, edge):
    rng = Random(seed)
    leaves = ""
    for i in range(count):
        x, w, h = rng.randrange(0, edge), rng.randrange(4, 17), rng.randrange(14, 110)
        tilt = rng.randrange(-65, 66)
        leaves += at(x, 0, fill(f'M0 12Q{-2*w} {-h//2} 0 {-h}Q{w*2} {-h//2} 0 12',
                                rng.choice(["#050e2c", "#08173b", "#061131"])), 1, tilt)
    return leaves


def bubbles(seed, count, x, y, w, h):
    rng = Random(seed)
    return "".join(at(rng.randrange(x, x+w), rng.randrange(y, y+h),
                      use("bubble"), rng.choice([.24, .33, .6, .9, 1.3]))
                   for _ in range(count))


def save(file, height, title, description, defs, css, art, radius=26):
    ART.mkdir(exist_ok=True)
    symbols = """
<path id="spark" fill="#fff9d6" d="M0-10Q1-1 8 0Q1 1 0 10Q-1 1-8 0Q-1-1 0-10"/>
<g id="bubble"><circle r="6" fill="#8efaff" fill-opacity=".08" stroke="#90fbff" stroke-width=".95" stroke-opacity=".65"/><path d="M-3-2Q-2-4 0-4" stroke="#d4ffff" fill="none" stroke-width="1.6"/></g>"""
    result = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}" font-family="Arial, Helvetica, sans-serif" stroke-linecap="round" stroke-linejoin="round">
<title>{escape(title)}</title>
<desc>{escape(description)}</desc>
<defs>
<clipPath id="frame"><rect width="1120" height="{height}" rx="{radius}"/></clipPath>
{symbols}
{defs}
</defs>
<style>
@media (prefers-reduced-motion: no-preference) {{
{css.strip()}
}}
</style>
<g clip-path="url(#frame)">
{art}
</g>
</svg>
'''
    (ART / file).write_text(result, encoding="utf-8", newline="\n")
