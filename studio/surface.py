"""A sunset above the thermocline. The lettering is drawn on an 80-unit grid."""
from draw import (INK, Random, at, beam, box, disc, fill, gradient,
                  group, motion, oval, stars, text, use)

GLYPH = {
    'S': 'M72 0H15L0 15V46H47V60H0V80H56L71 65V31H24V20H72Z',
    'H': 'M0 0H24V29H47V0H71V80H47V51H24V80H0Z',
    'R': 'M0 0H58L71 13V38L57 51L74 80H47L31 52H24V80H0ZM24 19V33H47V19Z',
    'E': 'M0 0H65V20H24V30H59V49H24V60H66V80H0Z',
    'K': 'M0 0H24V30L45 0H73L44 39L73 80H44L24 50V80H0Z',
    '6': 'M70 0H20L0 21V66L14 80H58L71 67V43L58 30H24V25L30 19H70ZM24 48V61H47V48Z',
    '9': 'M1 80H51L71 59V14L57 0H13L0 13V37L13 50H47V55L41 61H1ZM47 32V19H24V32Z',
}
SKY = (
    gradient("dusk", "101538 292075:44 9546ad:72 ff9683:93 ffc779") +
    gradient("afterglow", "ffde77 ff685f/.94:45 c74a8a/.65:70 aa4b9f/0",
             'r cx=".78" cy=".87" r=".65"') +
    gradient("violet", "111646 19185b/.95:30 16155f/0:70", 'x2="1" y2="0"') +
    gradient("horizon", "ffeb8c ff9782:22 945399:54 2845a5:75 0b9acf") +
    gradient("solar", "fffcd5 ffe778 ffaf68") +
    gradient("name", "fffff3 fff6dc:74 ffdac2") +
    gradient("numbers", "fffac1 ffe652:24 ffbb25:75 ff8a23") +
    gradient("ripple", "09bbe1 0ebdda:28 1694c8/0")
)


def wordmark():
    cuts, top, under = "", "", ""
    x = 0
    for i, char in enumerate("SHREK696"):
        letter = GLYPH[char]
        cuts += f'<path transform="translate({x})" d="{letter}"/>'
        top += group(fill(letter, "url(#name)" if i < 5 else "url(#numbers)"),
                     f"translate({x})")
        under += group(fill(letter, "#cc7797" if i < 5 else "#e04a33"),
                       f"translate({x})")
        x += 77 if char != "E" else 71
    stamp = group(cuts, "translate(0 8)", f'fill="{INK}" stroke="{INK}" stroke-width="9"')
    stamp += group(cuts, "", f'fill="{INK}" stroke="{INK}" stroke-width="9"')
    stamp += group(under, "translate(0 7)")
    stamp += group(top, "", f'stroke="{INK}" stroke-width="2.5"')
    mark = group(stamp, "translate(66 99) skewX(-11) scale(.99 1.2)", 'fill-rule="evenodd"')
    # Three slashes are echoed in the cover art of the projects.
    tag = "".join(fill(f'M{x} 51h11l-9 24h-11Z', c)
                  for x, c in zip([70, 87, 104], ["#27b7ff", "#64f6eb", "#fff4c4"]))
    tag += text(129, 75, "PROFESSIONAL VIBE CODER", 29, "#fff5db", 800,
                'letter-spacing="2.4" textLength="500" lengthAdjust="spacingAndGlyphs"')
    return (tag + mark + at(65, 110, use("spark"), 1.75) +
            at(658, 186, use("spark"), 1.45) +
            at(677, 175, use("spark"), .58))


def palm(x, y, scale, angle, color):
    trunk = fill("M-12 0Q-16-93 26-190Q-5-86 10 0Z", color)
    leaf = fill("M0 0Q42-52 113 12Q96 4 78 1L62-10 67 0 46-3 32-10 35-3Q21-6 0 0", color)
    crown = "".join(at(25, -185, leaf, s, a) for s, a in
                    [(1.0, 5), (.7, 45), (.86, -46), (.82, 196), (1.1, 150), (.7, 115)])
    return at(x, y, trunk + crown, scale, angle)


def sunset():
    sky = (box(0, 0, 1120, 308, "url(#dusk)") +
           box(0, 0, 1120, 308, "url(#afterglow)") +
           box(0, 0, 1120, 308, "url(#violet)") +
           stars(104, 28, 38) +
           group(stars(218, 37, 178, 432, 35), "translate(678 0)") +
           disc(882, 199, 193, "#ffaa74", 'opacity=".12"') +
           disc(882, 199, 167, "#ffcb62", 'opacity=".18"') +
           disc(882, 199, 146, "url(#solar)"))
    sky += motion("clouds", group(
        fill("M537 143h204q-16-6-48-7-13-8-27-6-15-13-35 3-66-1-94 10M613 160h110l-61-5Z", "#ffae91") +
        fill("M936 123h245v-31q-34-5-52 9-45-24-80 5-30-10-47 7ZM917 147h180l-101-7Z", "#ffd899") +
        fill("M407 225h317l-43-10q-24-24-62-14-26-14-57 3-12-5-34 2Z", "#ff9b86"),
        extra='opacity=".45"'))
    sky += group("".join(beam(f"M{x} {y}q6-5 12 3 4-10 13-9", "#432253", s)
                         for x, y, s in [(721, 99, 3.2), (760, 76, 2.4), (694, 85, 2)]))
    sky += box(0, 258, 1120, 94, "url(#horizon)")
    sky += fill("M0 234L79 208L132 229L144 223L210 243L266 237L347 248L392 233L410 235L453 221L478 227L505 219L558 244L589 247L630 239L693 259H0Z", "#52428d")
    sky += fill("M0 220L41 216L86 240L104 232L197 256L255 246L289 251L336 245L390 255L475 238L523 256L574 261H0Z", "#282263")
    sky += fill("M0 233Q67 234 155 258L308 264H0ZM951 258L1003 239L1022 241L1077 201L1120 193V265Z", "#18194a")
    sky += palm(1097, 251, .92, -30, "#201749") + palm(1120, 245, .64, -8, "#211747")
    sky += palm(1026, 249, .33, -19, "#261845") + palm(38, 244, .42, -37, "#151847")
    sky += palm(80, 252, .22, -9, "#171749")
    sky += group("".join(oval(867, y, w, 2, '#fff3ac')
                         for y, w in [(265, 178), (272, 141), (280, 95), (286, 128)]))
    rng = Random(87)
    for i in range(83):
        x, y = rng.randrange(1120), rng.randrange(264, 331)
        color = rng.choice(["#17265a", "#fbacc4", "#bc8ffc", "#67e4ff", "#fff199"])
        sky += oval(x, y, rng.randrange(5, 65), rng.choice([.7, 1, 2]), color, 'opacity=".6"')
    sky += fill("M0 295Q96 308 214 293T422 308Q569 286 671 307T944 301T1120 303V351H0Z", "#1666ac")
    sky += beam("M0 295Q96 308 214 293T422 308Q569 286 671 307T944 301T1120 303", "#ffa5a1", 3)
    sky += wordmark()
    sky += oval(868, 326, 202, 25, "#161c58", 'opacity=".8"')
    sky += at(862, 324, motion("afloat", use("captain")), 1.04)
    return sky


def waterline():
    crest = "M-60 325Q37 303 107 322T262 324T466 328Q517 310 636 327T848 329Q946 313 1030 329T1190 320"
    sequence = (fill(crest + "V384H-60Z", "url(#ripple)") +
                beam(crest, "#25edec", 10) + beam(crest, "#edffed", 4))
    sequence += beam("M688 322q32-20 67-6m-60 11 102 2m99 5q70-12 132-7m-169-7q33-7 54-3", "#f7ffe2", 5)
    sequence += beam("M29 335q33-3 52 3m40-4q29 8 68 3m55-21q42-10 98-3m56 23q18 5 57-1m38-16q32-7 68-1m451 18q38 8 113 2", "#98fff4", 3)
    sequence += group("".join(at(x, y, use("spark"), s) for x, y, s in [
        (72, 312, .9), (461, 324, 1.1), (663, 312, .7), (728, 328, 1.2),
        (991, 316, .8), (1030, 305, 1.4), (376, 290, .72)]))
    return motion("tide", sequence)
