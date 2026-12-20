"""Build the cutaway. All six characters keep their own internal clock."""
import re
from draw import (HERE, INK, PAPER, Random, at, beam, box, bubbles, disc, fill,
                  gradient, group, motion, oval, save, seaweed, text, use)
from surface import SKY, sunset, waterline


def read_art(file):
    source = (HERE / file).read_text(encoding="utf-8")
    contents = source.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return re.sub(r'<(title|desc)>.*?</\1>|[^\n]*#crew-portrait[^\n]*', '', contents).strip()


WATER = (
    gradient("trench", "17cddc 1573b0:17 103779:40 101e51:67 080f30") +
    gradient("shaft", "b6fffa/.53 62efff/.11:55 65ceff/0") +
    gradient("focus", "079fff/.94 0d8de2/.48:45 1843b7/0", "r") +
    gradient("near", "0e2759 071233:64 090e29") +
    gradient("far", "0f4381 18265e:40 101842") +
    gradient("hull", "5fdbff 2e85fb 522ae2") +
    gradient("port", "0970a5 143bc4:55 4d33a2") +
    gradient("starboard", "1544c2 141773 271d77") +
    gradient("glass-top", "a3fdfb 47e4ed 448bff") +
    gradient("forge", "2afff3/.76 158df9/.28:50 4360ff/0", "r") +
    '<path id="shoal" d="M-19-7l9 5Q2-13 18 0Q5 10-10 2l-9 5 2-7Z"/>'
)

PEERS = [
    #   name      x    y   size   tint       path to the build
    ("neon",    135, 475, 1.06, "#67ffe6", "M135 484C259 358 379 437 434 509Q455 545 513 560"),
    ("helium",  326, 575, 1.07, "#ffa673", "M324 577Q398 644 507 604"),
    ("astra",   560, 410, 1.05, "#8cfaff", "M560 431V569"),
    ("luna",    795, 575, 1.10, "#d5a5ff", "M795 580Q729 638 618 603"),
    ("sol",     983, 475, 1.07, "#ffe27a", "M983 486C864 361 748 430 689 507Q662 552 609 567"),
]


def scenery():
    bg = box(0, 332, 1120, 396, "url(#trench)")
    rng = Random(31)
    light = ""
    for i in range(19):
        x = rng.randint(-80, 1190)
        w, k = rng.randint(8, 94), rng.randint(40, 100)
        offset = (x - 460) // 3
        light += fill(f"M{x} 320h{w}l{offset+k} 310h{-w-2*k}Z", "url(#shaft)",
                      f'opacity=".{rng.randint(2, 6)}"')
    bg += motion("shafts", light)
    bg += oval(560, 561, 464, 224, "url(#focus)", 'opacity=".47"')
    school = ""
    for x, y, s in [(234, 393, .66), (267, 386, .38), (276, 401, .44), (303, 397, .24),
                    (734, 399, .42), (695, 386, .7), (673, 402, .36), (760, 394, .3),
                    (60, 381, .4), (36, 393, .54), (1014, 377, .47), (1044, 390, .75)]:
        school += at(x, y, use("shoal"), s, 180 if x > 500 else 0)
    bg += motion("shoaling", group(school, extra='fill="#043561" opacity=".58"'))
    bg += fill("M0 394L31 440L51 533L130 563L186 580L211 568L258 602L353 626L432 608L514 680L722 619L793 632L894 532L937 548L1054 534L1086 410L1120 397V730H0Z", "url(#far)")
    bg += fill("M0 504L60 556L91 618L175 604L235 634L268 665L364 703L472 698L622 712L847 670L940 613L986 618L1070 563L1120 509V730H0Z", "url(#near)")
    # Baubles ride the currents in loose clusters, rather than a uniform field.
    for i, x in enumerate([43, 216, 412, 670, 867, 1060]):
        bg += motion("drift" + str(i % 3), bubbles(i+8, 7, x, 419, 36, 193))
    for j in range(60):
        bg += disc(rng.randint(0, 1120), rng.randint(355, 705),
                   rng.choice([.7, 1.1, 1.8]), "#c2ffff", 'opacity=".6"')
    return group(bg, extra='clip-path="url(#below)"')


def reef():
    tip = "M0 0Q14-29-2-68M2-24Q-24-34-22-58M4-39Q23-50 19-78M-18-43Q-34-41-39-55M18-59Q34-62 32-76"
    coral = beam(tip, "#582978", 9) + group(beam(tip, "#ef5c8b", 6), "translate(1 -3)")
    kelp = fill("M0 0Q-48-36-16-98Q-25-57-6-52Q36-27 0 0", "#11528a")
    side = (at(37, 661, kelp, 1.35, -10) + at(65, 682, kelp, 1.16, 29) +
            at(18, 646, coral, .77, 29) + at(125, 696, kelp, .74, 30) +
            at(166, 715, coral, .86, 22) +
            fill("M0 622L38 627L88 675L180 683L285 730H0Z", "#071332") +
            at(0, 729, seaweed(3, 26, 217)) +
            beam("M0 672Q44 662 63 718M127 730Q145 673 186 694", "#050b25", 19))
    return side + group(side, "translate(1120 9) scale(-1 1)")


def network():
    # An order dives from the duck. Helium introduces a bug. Sol quietly fixes it.
    leads, cast = "", ""
    order = "M835 336C818 391 737 337 679 375Q639 402 595 408"
    leads += beam(order, "#113774", 7) + beam(order, "#81ffef", 2)
    leads += beam(order, "#fffaca", 9, 'class="signal order" pathLength="100"')
    for who, x, y, size, color, path in PEERS:
        leads += (beam(path, "#121e53", 10) + beam(path, "#3964b3", 5) +
                  beam(path, color, 2.3) +
                  beam(path, PAPER, 9, f'class="signal {who}" pathLength="100"'))
        cast += at(x, y, motion("swim-" + who, use("crew-" + who)), size)
        cast += text(x, y + (96 if who == "astra" else 90), who.upper(), 28, color, 800,
                     'text-anchor="middle" letter-spacing="2.8" paint-order="stroke" stroke="#0a1a46" stroke-width="8"')
    return leads + cast


def cargo():
    # The most advanced rubber duck debugger ever assembled.
    duck = group(
        fill("M-30 3Q-14 10 5 0Q0-8 9-16Q27-30 34-8L42-4L33 2Q35 33 0 30Q-21 29-30 3Z", "#ffda45") +
        fill("M31-6l12 2-12 6Z", "#ff763e") +
        disc(20, -8, 3.8, INK, 'stroke="none"') +
        beam("M-15 15Q-7 22 3 16", "#ef8625", 3), extra=f'stroke="{INK}" stroke-width="3"')
    shades = (fill("M-2-14H36L33-6Q29-1 24-5L21-11H18L15-5Q9 1 4-6Z", INK) +
              beam("M14-12L10-7M30-12L27-8", "#79e9ff", 1.8))
    duck += motion("shades", shades)
    cube = (fill("M0-74L81-38L0-2L-81-38Z", "url(#glass-top)") +
            fill("M-81-38L0-2V84L-81 45Z", "url(#port)") +
            fill("M81-38L0-2V84L81 45Z", "url(#starboard)"))
    cube = group(cube, extra='stroke="#86fffc" stroke-width="3"')
    cube += (beam("M-68-38L0-66L68-38L0-9ZM-73-28L-7 1V72L-73 40ZM73-28L8 1V72L73 40Z",
                  "#7afcff", 1.5, 'opacity=".7"') +
             fill("M-68-38L0-66L23-56L-35-23Z", "#e7fff8", 'opacity=".45"'))
    cube += motion("code", beam("M-27 6l-24 8 24 27M26 6l24 8-24 27", "#e7ffff", 8))
    cube += motion("fault", disc(0, 16, 35, "#ff674b", 'stroke="#ffe3bd" stroke-width="4"') +
                   beam("M0-2V19M0 31v1", PAPER, 9))
    glints = at(-51, -12, use("spark"), .85) + at(44, -30, use("spark"), 1.18) + at(56, -19, use("spark"), .62)
    cube += motion("quack", oval(0, 12, 59, 52, "url(#forge)") +
                   at(-5, 11, duck, 1.23) + motion("twinkle", glints))
    cube += at(-81, -38, use("spark"), 1.2) + at(81, 44, use("spark"), .85)
    platform = (oval(0, 83, 163, 22, "url(#forge)") +
                oval(0, 87, 118, 14, "none", 'stroke="#6be7ff" stroke-width="1.6"') +
                oval(0, 87, 86, 9, "none", 'stroke="#7cd4ff" stroke-width="2" stroke-dasharray="27 10 6 12"'))
    return at(560, 602, oval(0, 0, 180, 118, "url(#forge)") + platform + motion("hoist", cube))


def choreography():
    css = """
.afloat{animation:bob 6s ease-in-out infinite}
.eyelids{transform-origin:0 2px;animation:blink 6s ease-in-out infinite}
.clouds{animation:haze 12s ease-in-out infinite}
.shoaling{animation:haze 12s ease-in-out infinite reverse}
.tide{animation:swell 4s ease-in-out infinite}
.shafts{animation:light 6s ease-in-out infinite}
.drift0,.drift1,.drift2{animation:rise 6s linear infinite}
.drift1{animation-delay:-2s}.drift2{animation-delay:-4s}
.hoist{animation:lift 12s ease-in-out infinite}
.code{animation:compile 12s ease-in-out infinite}
.fault{animation:error 12s ease-in-out infinite}
.quack{animation:debug 12s ease-in-out infinite}
.shades{animation:cool 12s ease-in-out infinite}
.twinkle{animation:polish 12s ease-in-out infinite}
@keyframes cool{0%,67%,94%,100%{opacity:0;transform:translateY(-28px)}69%{opacity:1}72%{transform:translateY(2px)}74%,90%{opacity:1;transform:translateY(0)}}
@keyframes polish{0%,71%,86%,100%{opacity:0;transform:scale(.7)}75%{opacity:1;transform:scale(1.05)}82%{opacity:.6;transform:scale(1)}}
@keyframes bob{0%,100%{transform:translateY(0) rotate(-.6deg)}50%{transform:translateY(-7px) rotate(1deg)}}
@keyframes blink{0%,43%,47%,100%{transform:scaleY(1)}45%{transform:scaleY(.08)}}
@keyframes haze{0%,100%{transform:translateX(-12px)}50%{transform:translateX(15px)}}
@keyframes swell{0%,100%{transform:translate(-9px,0)}50%{transform:translate(13px,-4px)}}
@keyframes light{0%,100%{opacity:.6}50%{opacity:1;transform:translateX(-26px)}}
@keyframes rise{0%{opacity:0;transform:translate(0,30px)}22%,74%{opacity:.9}100%{opacity:0;transform:translate(7px,-45px)}}
@keyframes lift{0%,100%{transform:translateY(0)}27%{transform:translateY(-7px)}38%{transform:translateY(-2px) rotate(4deg)}50%{transform:translateY(2px) rotate(-2deg)}65%,80%{transform:translateY(-9px)}}
@keyframes compile{0%,28%,92%,100%{opacity:1}32%,89%{opacity:0}}
@keyframes error{0%,30%,56%,100%{opacity:0;transform:scale(.6)}34%,53%{opacity:1;transform:scale(1)}}
@keyframes debug{0%,58%,91%,100%{opacity:0;transform:scale(.7)}64%,86%{opacity:1;transform:scale(1)}76%{transform:translateY(-4px) rotate(-6deg)}}
.signal{stroke-dasharray:8 110;animation:send 12s linear infinite backwards}
@keyframes send{0%{stroke-dashoffset:10}12%,100%{stroke-dashoffset:-108}}
.order{animation-delay:-.1s}.astra{animation-delay:-10.95s}.helium{animation-delay:-9.76s}
.neon{animation-delay:-8.15s}.sol{animation-delay:-6.9s}.luna{animation-delay:-6.22s}
"""
    for who, duration, dy, angle, delay in [
        ("neon", 4, -8, 4, 1), ("helium", 6, -16, -6, .2),
        ("astra", 6, 6, 0, 3), ("luna", 6, -10, 4, 2),
        ("sol", 12, -6, -4, .5)]:
        css += (f".swim-{who}{{animation:move-{who} {duration}s ease-in-out -{delay}s infinite}}\n"
                f"@keyframes move-{who}{{0%,100%{{transform:translateY(0)}}"
                f"50%{{transform:translateY({dy}px) rotate({angle}deg)}}}}\n")
    return css


def build():
    scene = sunset() + scenery() + waterline() + network() + cargo() + reef()
    # Inline the resting state as presentation attributes so CSS is optional.
    scene = re.sub(r'class="(quack|fault)"', r'class="\1" opacity="0"', scene)
    scene = scene.replace('class="signal ', 'opacity="0" class="signal ')
    css = choreography().replace(".signal{", ".signal{opacity:1;")
    save("the-deep-end.svg", 720, "Shrek696 · Professional Vibe Coder",
         "A very confident astronaut floats on an inflatable duck. Underwater, Neon, Helium, Astra, Luna and Sol turn a software error into a rubber duck.",
         SKY + WATER + '<clipPath id="below"><rect y="332" width="1120" height="400"/></clipPath>' +
         read_art("captain.svg") + read_art("crew.svg"), css, scene)


if __name__ == "__main__":
    build()
