"""Run python -B studio/build.py to redraw the four generated scenes.

The remaining two illustrations, instruments.svg and bottle.svg, are hand drawn.
No packages, account data, API calls or background jobs are needed.
"""
import re
from draw import ART
from deep import build
from projects import jarvis, skycast, passforge


def posters():
    """Keep the original artwork, dropping animation rules for picture sources."""
    target = ART / "still"
    target.mkdir(exist_ok=True)
    for image in sorted(ART.glob("*.svg")):
        svg = image.read_text(encoding="utf-8")
        # All six drawings opt into animation in the last part of their styles.
        svg = re.sub(r"@media\s*\(prefers-reduced-motion:\s*no-preference\).*?(?=</style>)",
                     "", svg, flags=re.S)
        svg = re.sub(r"<style>\s*</style>|<!--.*?-->", "", svg, flags=re.S)
        svg = re.sub(r">\s+<", "><", svg)
        assert "@keyframes" not in svg and "animation:" not in svg
        (target / image.name).write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
    jarvis()
    skycast()
    passforge()
    posters()
