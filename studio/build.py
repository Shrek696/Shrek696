"""Run python -B studio/build.py to redraw the four generated scenes.

The instruments and bottle are hand drawn. Run studio/tech_stack.py separately
to refresh the four data-driven dashboard images. This command works offline.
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
        if image.stem in ("tech-stack", "tech-stack-mobile"):
            continue
        svg = image.read_text(encoding="utf-8")
        # All six drawings opt into animation in the last part of their styles.
        svg = re.sub(r"@media\s*\(prefers-reduced-motion:\s*no-preference\).*?(?=</style>)",
                     "", svg, flags=re.S)
        svg = re.sub(r"<style>\s*</style>|<!--.*?-->", "", svg, flags=re.S)
        svg = re.sub(r">\s+<", "><", svg)
        assert "@keyframes" not in svg and "animation:" not in svg
        (target / image.name).write_text(svg, encoding="utf-8", newline="\n")

    # A reader can also choose still water without changing their system settings.
    readme = (ART.parent / "README.md").read_text(encoding="utf-8")
    static = re.sub(r'  <source media="[^"]*prefers-reduced-motion[^"]*"[^>]*>\n', '', readme)
    static = re.sub(r'(src(?:set)?=")art/', r'\1art/still/', static)
    # Keep responsive sources on the dashboard. Ordinary stills need only an img.
    static = re.sub(r'<picture>\s*(<img [^>]+>)\s*</picture>', r'\1', static)
    static = static.replace('href="./still.md">View without animation',
                            'href="./README.md">Back to the profile')
    assert '="art/' not in static.replace('="art/still/', '')
    assert static.count('<img ') == readme.count('<img ')
    (ART.parent / "still.md").write_text(static, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
    jarvis()
    skycast()
    passforge()
    posters()
