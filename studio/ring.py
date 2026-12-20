"""Flat animated language donut fragment for embedding in an SVG card."""
from html import escape
import math

OUTER_R = 144
INNER_R = 104
MID_R = (OUTER_R + INNER_R) / 2
RING_W = OUTER_R - INNER_R
MASK_W = RING_W + 4
MASK_BOUND = OUTER_R + 6
CIRCUMFERENCE = math.ceil(2 * math.pi * MID_R * 1000) / 1000
GAP_COLOR = "#0b111c"
GAP_WIDTH = 2.0
EMPTY_COLOR = "#243247"
LABEL_COLOR = "#b3c4db"
SWEEP_GAP = math.ceil(CIRCUMFERENCE + 3)


def _polar(radius: float, angle: float) -> tuple[float, float]:
    return radius * math.cos(angle), radius * math.sin(angle)


def _slice_path(start: float, end: float) -> str:
    ox0, oy0 = _polar(OUTER_R, start)
    ox1, oy1 = _polar(OUTER_R, end)
    ix1, iy1 = _polar(INNER_R, end)
    ix0, iy0 = _polar(INNER_R, start)
    # Split long arcs so even a nearly complete circle cannot collapse when
    # the tiny remainder rounds below the SVG coordinate resolution.
    outer_mid = inner_mid = ""
    if end - start > math.pi:
        middle = (start + end) / 2
        x, y = _polar(OUTER_R, middle)
        outer_mid = f"A{OUTER_R} {OUTER_R} 0 0 1 {x:.3f} {y:.3f}"
        x, y = _polar(INNER_R, middle)
        inner_mid = f"A{INNER_R} {INNER_R} 0 0 0 {x:.3f} {y:.3f}"
    return (
        f"M{ox0:.3f} {oy0:.3f}{outer_mid}"
        f"A{OUTER_R} {OUTER_R} 0 0 1 {ox1:.3f} {oy1:.3f}"
        f"L{ix1:.3f} {iy1:.3f}{inner_mid}"
        f"A{INNER_R} {INNER_R} 0 0 0 {ix0:.3f} {iy0:.3f}Z"
    )


def _gap_line(angle: float, width: float) -> str:
    x1, y1 = _polar(INNER_R, angle)
    x2, y2 = _polar(OUTER_R, angle)
    stroke_w = f"{width:.2f}".rstrip("0").rstrip(".")
    return (
        f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" '
        f'stroke="{GAP_COLOR}" stroke-width="{stroke_w}" stroke-linecap="butt"/>'
    )


def _ring_art(rows: list[tuple[str, int, str]], total: int) -> str:
    if not rows or total <= 0:
        return (
            f'<circle cx="0" cy="0" r="{MID_R:g}" fill="none" '
            f'stroke="{EMPTY_COLOR}" stroke-width="{RING_W}"/>'
        )
    if len(rows) == 1:
        color = escape(rows[0][2], quote=True)
        return (
            f'<circle cx="0" cy="0" r="{MID_R:g}" fill="none" '
            f'stroke="{color}" stroke-width="{RING_W}"/>'
        )

    cum = 0
    angles = [-math.pi / 2]
    for _, count, _ in rows:
        cum += count
        angles.append(-math.pi / 2 + (2 * math.pi * cum / total))

    slices = [
        f'<path d="{_slice_path(angles[i], angles[i + 1])}" '
        f'fill="{escape(color, quote=True)}"/>'
        for i, (_, _, color) in enumerate(rows)
    ]

    n = len(rows)
    inner_arcs = [INNER_R * (angles[i + 1] - angles[i]) for i in range(n)]
    gaps = [
        _gap_line(angles[i], gap)
        for i in range(n)
        if (gap := min(GAP_WIDTH, 0.5 * min(inner_arcs[i - 1], inner_arcs[i]))) >= 0.05
    ]
    return "".join(slices) + "".join(gaps)


def ring(rows: list[tuple[str, int, str]]) -> str:
    """Return a self-contained SVG <g> fragment centered at (0, 0)."""
    total = sum(count for _, count, _ in rows)
    count = len(rows) if total > 0 else 0
    word = "language" if count == 1 else "languages"
    dash = f"{CIRCUMFERENCE:.3f}"
    size = MASK_BOUND * 2

    return (
        '<g class="ring-root">'
        "<defs>"
        f'<mask id="ring-mask" maskUnits="userSpaceOnUse" '
        f'x="{-MASK_BOUND}" y="{-MASK_BOUND}" width="{size}" height="{size}">'
        f'<circle class="ring-sweep" cx="0" cy="0" r="{MID_R:g}" fill="none" '
        f'stroke="#ffffff" stroke-width="{MASK_W}" stroke-linecap="butt" '
        'transform="rotate(-90)"/>'
        "</mask>"
        "</defs>"
        "<style>"
        "@media (prefers-reduced-motion: no-preference){"
        ".ring-prepaint{opacity:.28}"
        ".ring-reveal{mask:url(#ring-mask)}"
        f".ring-sweep{{stroke-dasharray:{dash} {SWEEP_GAP};"
        f"stroke-dashoffset:{dash};"
        "animation:ring-draw 1.6s cubic-bezier(.22,.61,.36,1) forwards}"
        f"@keyframes ring-draw{{from{{stroke-dashoffset:{dash}}}"
        "to{stroke-dashoffset:0}}"
        "}"
        "</style>"
        '<use class="ring-prepaint" href="#ring-art" opacity="0"/>'
        f'<g class="ring-reveal"><g id="ring-art">{_ring_art(rows, total)}</g></g>'
        f'<text x="0" y="5" text-anchor="middle" fill="#ffffff" '
        f'font-size="58" font-weight="700">{count}</text>'
        f'<text x="0" y="42" text-anchor="middle" fill="{LABEL_COLOR}" '
        f'font-size="24" font-weight="400">{word}</text>'
        "</g>"
    )
