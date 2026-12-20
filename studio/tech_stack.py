"""Redraw the dashboard from GitHub with python -B studio/tech_stack.py."""
from datetime import datetime, timezone
from html import escape
import math
import re
import xml.etree.ElementTree as ET

from draw import ART, HERE, beam, box, disc, gradient, group, text
from languages import collect, percentage, size_label
from ring import ring


# GitHub Linguist colors. Lift dark swatches on navy and differentiate the two blues.
PALETTE = {
    "JavaScript": "#f1e05a", "TypeScript": "#599dff", "Rust": "#dea584",
    "CSS": "#bd89ff", "Python": "#52ced3", "HTML": "#f06748",
    "Shell": "#89e051", "C++": "#f6596c", "C#": "#aa93e7", "Java": "#da9b6b",
    "Go": "#00add8", "Vue": "#41b883", "Ruby": "#fc6c54", "Swift": "#ff795b",
    "Kotlin": "#a97bff", "SCSS": "#dd7cb2", "Dart": "#00b4ab", "PHP": "#a4afea",
    "C": "#b6c1cc", "PowerShell": "#54a4ec", "Jupyter Notebook": "#ec8538",
}
FALLBACK = ("#8edba4", "#ffa4ca", "#8d9af3", "#f7ba6e", "#c5e0ee", "#62d1b3")
WHITE = "#f4f7fc"
MUTED = "#a9bad1"
EDGE = "#29374b"
AQUA = "#62dff3"
CENTER = 'text-anchor="middle"'
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def language_rows(totals):
    pairs = sorted(totals.items(), key=lambda item: (-item[1], item[0].casefold()))
    return [(name, amount, PALETTE.get(name, FALLBACK[i % len(FALLBACK)]))
            for i, (name, amount) in enumerate(pairs) if amount]


def fitted(label, limit, font_size):
    """Constrain long future language labels to their column without cutting them off."""
    if len(label) * font_size * 0.57 > limit:
        return f'textLength="{limit}" lengthAdjust="spacingAndGlyphs"'
    return ""


def badge(name, color, index, width):
    border = f'fill-opacity=".085" stroke="{color}" stroke-width="1.6" stroke-opacity=".44"'
    pill = box(0, 0, width, 57, color, 28.5, border)
    pill += box(1, 1, width - 2, 55, color, 27.5, f'class="glint phase-{index % 6}" opacity="0"')
    pill += disc(29, 28.5, 14, color, f'class="beacon phase-{index % 6}" opacity="0"')
    pill += disc(29, 28.5, 8.5, color)
    pill += text(49, 37, name, 25.5, color, 700, fitted(name, width - 63, 25.5))
    return pill


def badge_width(name):
    widths = {"JavaScript": 218, "TypeScript": 222, "Rust": 148,
              "CSS": 124, "Python": 184, "HTML": 168}
    return widths.get(name, max(122, min(226, 73 + 16 * len(name))))


def badges(rows):
    result = ""
    for i, (name, _, color) in enumerate(rows):
        if i % 3 == 0:
            x = 40
        y = 156 + i // 3 * 76
        width = badge_width(name)
        result += group(badge(name, color, i, width), f"translate({x} {y})")
        x += width + 16
    return result


def card(h):
    return box(1, 1, 798, h - 2, "url(#card)", 22,
               f'stroke="{EDGE}" stroke-width="1.6"')


def left_card(rows, h):
    # Embed the same hand-drawn duck in both layouts without an external image URL.
    tide = (HERE / "tide.svg").read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0]
    content = card(h)
    content += text(40, 67, "Professional Vibe Coder", 30, WHITE, 700,
                    'textLength="346" lengthAdjust="spacingAndGlyphs"')
    content += text(402, 66, "|", 31, "#8899ad", 400)
    content += text(426, 67, "Full Stack Subscriber", 30, "#c8d3e2", 400,
                    'textLength="293" lengthAdjust="spacingAndGlyphs"')
    content += text(40, 130, "CORE TECHNOLOGIES", 21, MUTED, 700, 'letter-spacing="3.1"')
    content += badges(rows)
    content += group(group(tide, f"translate(0 {h - 178})"), extra='clip-path="url(#water)"')
    return content


def right_card(rows, h, repos):
    total = sum(v for _, v, _ in rows)
    cy = (h - 40) / 2
    content = card(h) + group(ring(rows), f"translate(190 {cy})")
    for idx, (name, amount, color) in enumerate(rows):
        y = cy + (idx - (len(rows)-1) / 2) * 49.5
        content += disc(388, y - 9, 9.5, color)
        content += text(416, y, name, 27, WHITE, 400, fitted(name, 208, 27))
        content += text(756, y, percentage(amount, total), 26.5, "#e2eaf7", 700,
                        'text-anchor="end"')
    noun = "repository" if repos == 1 else "repositories"
    summary = f"{size_label(total)} of code  ·  {repos} public {noun}"
    return content + text(400, h - 30, summary, 25, MUTED, 400, CENTER)


def header(width, date):
    icon = beam("M55 35L40 50L55 65M82 35L97 50L82 65M75 29L62 71", AQUA, 5.2)
    title = text(120, 63, "Tech Stack & Languages", 39, WHITE, 700,
                 'textLength="461" lengthAdjust="spacingAndGlyphs"')
    stamp = f"{date.day} {MONTHS[date.month-1]} {date.year}"
    return icon + title + text(width-40, 60, stamp, 24, MUTED, 400, 'text-anchor="end"')


def dashboard(repos, totals, date, mobile=False):
    rows = language_rows(totals)
    n = len(rows)
    # Both cards expand for new languages. Give the duck enough room beside the last badge.
    last_row = rows[((n - 1) // 3) * 3:]
    right_edge = 40 + sum(badge_width(name) + 16 for name, _, _ in last_row) - 16
    clearance = 278 if right_edge > 580 else 242
    h = max(394, math.ceil(n * 49.5) + 97, math.ceil(n / 3) * 76 + clearance)
    width = 848 if mobile else 1672
    height = 124 + h + (h + 24 if mobile else 0)
    x, y = (24, 124+h) if mobile else (848, 100)
    total = sum(totals.values())
    description = (f"Updated {date.isoformat()} UTC. {total:,} bytes in {repos} public, non-fork "
                   "repositories owned by Shrek696. " +
                   ", ".join(f"{name} {percentage(v,total)} ({v:,} bytes)" for name,v,_ in rows))
    panel = gradient("card", "0e1522 090e16", 'x1="0" y1="0" x2=".95" y2="1"')
    connector = f"M424 {100+h}v24" if mobile else f"M824 {100+h/2}h24"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="Arial, Helvetica, sans-serif" stroke-linecap="round" stroke-linejoin="round">
<title>Tech Stack &amp; Languages</title>
<desc>{escape(description)}</desc>
<defs>{panel}<clipPath id="water"><rect x="1" y="1" width="798" height="{h-2}" rx="21"/></clipPath></defs>
<style>
@media (prefers-reduced-motion: no-preference) {{
  .beacon {{transform-origin:center;transform-box:fill-box;animation:ping 6s ease-out infinite}}
  .glint {{animation:badge-light 6s ease-in-out infinite}}
  .phase-1 {{animation-delay:-5s}}.phase-2 {{animation-delay:-4s}}.phase-3 {{animation-delay:-3s}}
  .phase-4 {{animation-delay:-2s}}.phase-5 {{animation-delay:-1s}}
  @keyframes ping {{
    0% {{opacity:.65;transform:scale(.6)}}
    19%,100% {{opacity:0;transform:scale(1.34)}}
  }}
  @keyframes badge-light {{0%,25%,100% {{opacity:0}} 10% {{opacity:.10}}}}
}}
</style>
{box(0, 0, width, height, "#05070b", 28)}
{header(width,date)}
{beam(connector, "#305369", 5)}{beam(connector, AQUA, 1.6)}
{group(left_card(rows,h), "translate(24 100)")}
{group(right_card(rows,h,repos), f"translate({x} {y})")}
</svg>
'''


def render_all(repos, totals, date):
    """Validate all four images in memory before changing any output files."""
    if not repos or not totals:
        raise ValueError("No public language data. Keeping the last successful dashboard.")
    images = {}
    for mobile, name in [(False, "tech-stack.svg"), (True, "tech-stack-mobile.svg")]:
        animated = dashboard(repos, totals, date, mobile)
        # All motion is opt-in. The unstyled drawing is the finished chart.
        still = re.sub(r"<style>.*?</style>", "", animated, flags=re.S)
        for key, image in [(name, animated), ("still/" + name, still)]:
            ET.fromstring(image)
            images[key] = image
    return images


def update():
    repos, totals = collect()
    outputs = render_all(repos, totals, datetime.now(timezone.utc).date())
    for name, svg in outputs.items():
        (ART / name).write_text(svg, encoding="utf-8", newline="\n")
    print(f"{repos} public repositories, {len(totals)} languages, {sum(totals.values())} bytes")


if __name__ == "__main__":
    update()
