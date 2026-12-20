"""Three instruments from the same dive. Each project has its own moving scene."""
from draw import (INK, PAPER, Random, at, beam, box, bubbles, cos, disc, fill,
                  fixed, gradient, group, motion, oval, radians, save, sin, text, use)

WIDTH, HEIGHT = 1120, 224
PANEL = gradient("shade", "0a1036 10183e/.98:25 10183e/.84:46 10183e/0:70",
                 'x2="1" y2="0"')
COMMON = """
.float{animation:float 6s ease-in-out infinite}
.swell{animation:swell 6s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
@keyframes swell{0%,100%{transform:translateX(-11px)}50%{transform:translateX(11px)}}
"""


def title(name, category, tint):
    strokes = "".join(fill(f'M{x} 47h10l-8 22h-10Z', tint, f'opacity="{a}"')
                      for x, a in [(63, .42), (79, .72), (95, 1)])
    sub = text(123, 69, category.upper(), 28, tint, 700, 'letter-spacing="2.3"')
    length = {"Jarvis Desktop": 544, "SkyCast": 316, "PassForge": 407}[name]
    letters = text(0, 0, name, 76, PAPER, 900,
                   f'paint-order="stroke" stroke="#0a1133" stroke-width="2.5" letter-spacing="-2" textLength="{length}" lengthAdjust="spacingAndGlyphs"')
    return strokes + sub + group(letters, "translate(50 157) skewX(-7)")


def waves(y, a, b):
    path = f"M-65 {y}" + ("q30-11 60 0t60 0" * 11)
    return fill(path + "V265H-65Z", a) + beam(path, b, 3)


def jarvis():
    defs = (PANEL + gradient("water", "0b1957 0861ae:60 0c2259") +
            gradient("aura", "26eeff 245cff/.53 2f70ff/0", "r") +
            gradient("voice", "0c1046 1035bb:58 0096ff:80 42ffff:96 05184a", "r") +
            gradient("belt", "161755 1541ab 4beaf4"))
    art = box(0, 0, WIDTH, HEIGHT, "url(#water)") + oval(864, 112, 316, 219, "url(#aura)")
    art += bubbles(51, 26, 420, 10, 695, 200)
    art += waves(185, "#0b286f", "#137db8") + motion("swell", waves(206, "#09194a", "#196498"))
    art += box(0, 0, WIDTH, HEIGHT, "url(#shade)")
    # The orb and its concentric wireframe follow the contours of the desktop assistant.
    dial = disc(0, 0, 102, "#052659", 'stroke="#127ae9" stroke-width="3"') + disc(0, 0, 85, "url(#voice)")
    ring = ""
    for k in range(60):
        length = 11 if k % 5 == 0 else 5
        ring += group(beam("M0-102v" + str(length), "#87fff5" if k % 5 == 0 else "#2685d9", 2),
                      f"rotate({k * 6})")
    dial += motion("scan", ring)
    traces = ""
    for a in range(-65, 66, 13):
        traces += oval(0, round(80 * sin(radians(a)), 2), round(81*cos(radians(a)), 2),
                       round(17*cos(radians(a)), 2), "none",
                       'stroke="#75edff" stroke-width="1.5" stroke-dasharray=".1 4.1"')
    dial += motion("tilt", group(traces, "rotate(-25)"))
    dial += beam("M-74-34Q-54-78 3-81M56 59Q37 79 9 81", "#cdfff5", 3)
    dial += at(-60, -57, use("spark"), 1.42)
    dial += group(oval(0, 0, 127, 40, "none", 'stroke="#72f5ff" stroke-width="1.8"'), 'rotate(-18)')
    bars = ""
    for i in range(-19, 21):
        h = [28, 17, 26, 9, 14, 6, 3, 5, 3, 9, 21, 33, 17, 11, 6, 8, 13, 6, 4, 3, 1][abs(i)]
        c = "#fffdf2" if abs(i) < 7 else "#7bfff5"
        bars += motion(f"beat{(i+20)%6}", beam(f"M{i*11} {-h}v{h*2}", c, 5))
    art += at(862, 112, motion("float", dial) + bars)
    art += title("Jarvis Desktop", "Windows assistant", "#75f8f6")
    css = """
.scan{animation:sonar 12s linear infinite}
.tilt{animation:tilt 6s ease-in-out infinite}
@keyframes sonar{to{transform:rotate(360deg)}}
@keyframes tilt{0%,100%{transform:rotate(0)}50%{transform:rotate(25deg)}}
@keyframes voice{0%,100%{transform:scaleY(1)}22%,65%{transform:scaleY(.45)}40%{transform:scaleY(1.3)}82%{transform:scaleY(.8)}}
"""
    for i in range(6):
        css += f'.beat{i}{{animation:voice 3s ease-in-out -{i*.36:.2f}s infinite}}\n'
    save("jarvis.svg", HEIGHT, "Jarvis Desktop", "A blue voice orb and sound wave above the water.",
         defs, COMMON + css, art)


def skycast():
    defs = (PANEL + gradient("sky", "293f9c 4598ed:42 ffa48a:72 ffd65e") +
            gradient("sun", "fffcd5 ffdd54 ff9939") +
            gradient("cloud", "fffde2 fffdeb:52 ebe1fc:54 87c1f4") +
            gradient("rain", "13194a 354d98 5f7fb0") +
            gradient("lake", "74e3f7 278de6 3253ae") +
            gradient("glare", "ffe293/.9 ffaf50/0", "r"))
    art = box(0, 0, WIDTH, HEIGHT, "url(#sky)")
    art += motion("overcast", box(0, 0, WIDTH, HEIGHT, "url(#rain)", extra='opacity=".7"'))
    sun = (disc(0, 0, 122, "url(#glare)") + disc(0, 0, 49, "url(#sun)", 'stroke="#fff7bf" stroke-width="3"') +
           "".join(group(beam("M0 -63v-11", "#fff1a3", 4), f"rotate({a})") for a in range(0, 360, 30)))
    art += at(836, 85, motion("sunny", sun))
    art += fill("M0 160L420 67L602 130L710 84L813 145L880 97L946 133L1060 72L1120 96V201H0Z", "#726bb6")
    art += fill("M462 158L609 103L687 145L772 169L957 138L1082 98L1120 107V195H462Z", "#305290")
    art += fill("M564 119L609 103L639 120L617 114L604 117L598 112ZM665 104L710 84L740 102L704 93L682 104Z", "#ffc9b1")
    strip = ""
    for i in range(30):
        strip += fill(f"M{954+i*6} 174l8 {-i-5-(i%4)*4}l9 {i+5+(i%4)*4}Z", "#122955")
    art += strip + box(0, 168, 1120, 56, "url(#lake)")
    art += group("".join(oval(836, 170+i*5, w, 1.75, "#ffea98") for i, w in
                         enumerate([86, 75, 58, 42, 69, 34, 48, 23])))
    cloud = fixed(fill("M-73 14Q-95 11-95-7Q-95-30-63-31C-56-74 7-89 26-40Q63-50 67-17C98-21 100 16 73 16Z", "url(#cloud)") +
                  beam("M-64-30Q-45-32-37-15M24-39L28-27M50-10Q57-18 68-17", "#b2c5f3", 4))
    art += at(641, 85, motion("swell", cloud), .48)
    art += at(1068, 40, motion("swell", cloud), .36)
    drops = ""
    for i in range(9):
        x = i*15-67
        drops += motion(f"rain{i%3}", beam(f"M{x} {20+(i%3)*7}l-9 17", "#acfaff", 4))
    art += at(931, 93, motion("weather", cloud + motion("shower", drops)), .98)
    boat = fixed(fill("M-31 0H35L21 13H-13Z", "#ff6752") +
                 fill("M-5-53V-7H-32ZM2-44L25-7H2Z", PAPER) +
                 fill("M1-60l18 7L1-48Z", "#ffd83c"))
    art += at(735, 181, motion("sail", boat), .92)
    art += motion("swell", waves(201, "#1c60bc", "#68e5f0")) + waves(219, "#182e79", "#357cdd")
    art += box(0, 0, WIDTH, HEIGHT, "url(#shade)") + title("SkyCast", "Weather dashboard", "#ffda65")
    css = """
.weather{animation:cloud 12s ease-in-out infinite}
.sunny{animation:sunlight 12s ease-in-out infinite}
.overcast,.shower{animation:rainfall 12s ease-in-out infinite}
.sail{animation:sailing 4s ease-in-out infinite}
.rain0,.rain1,.rain2{animation:fall 1.5s linear infinite}
.rain1{animation-delay:-.5s}.rain2{animation-delay:-1s}
@keyframes fall{0%{opacity:0}27%,60%{opacity:1}100%{transform:translate(-12px,27px);opacity:0}}
@keyframes sailing{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(4px) rotate(4deg)}}
@keyframes cloud{0%,100%{transform:translateX(22px)}45%,62%{transform:translateX(-62px)}}
@keyframes sunlight{0%,100%{opacity:1}43%,68%{transform:translateY(17px) rotate(15deg);opacity:.5}}
@keyframes rainfall{0%,19%,90%,100%{opacity:0}40%,68%{opacity:.95}}
"""
    save("skycast.svg", HEIGHT, "SkyCast", "A sailboat rides out a passing shower on a mountain lake.",
         defs, COMMON + css, art)


def passforge():
    defs = (PANEL + gradient("depth", "181957 45248c:62 100d37") +
            gradient("lamp", "bb85ff/.8 872cff/0", "r") +
            gradient("iron", "d3baff 5e58bd 3c287a") +
            gradient("metal", "fff9df 91befe 6564b4") +
            gradient("gold", "fffaac ffc841:40 fa7824") +
            gradient("copper", "ffd04c e6742c a9403b") +
            '<clipPath id="wheels"><rect x="-104" y="-13" width="208" height="50" rx="8"/></clipPath>')
    art = box(0, 0, WIDTH, HEIGHT, "url(#depth)") + oval(863, 119, 300, 235, "url(#lamp)")
    art += bubbles(23, 30, 458, 5, 660, 208)
    chain = ""
    for i in range(6):
        link = box(-25, -14, 50, 28, "none", 14, f'stroke="{INK}" stroke-width="17"')
        link += box(-25, -14, 50, 28, "none", 14, 'stroke="url(#iron)" stroke-width="9"')
        link += beam("M-12-14H8", "#e7d8ff", 2)
        chain += at(135+43*i, -14-i*13, link, 1, -17)
        if i:
            chain += at(114+43*i, -8-i*13, beam("M-17 0H17", INK, 14) +
                        beam("M-17 0H17", "#9984f5", 7), 1, -17)
    art += at(864, 151, chain + group(chain, "scale(-1 1)"))
    vault = (disc(0, 0, 132, "#17154a", 'stroke="#080e32" stroke-width="6"') +
             disc(0, 0, 119, "#262067", 'stroke="url(#iron)" stroke-width="9"'))
    teeth = "".join(group(beam("M0 -108v11", "#816adc" if a%45 else "#fac047", 5),
                           f"rotate({a})") for a in range(0, 360, 9))
    art += at(864, 112, vault + motion("dial", teeth))
    shackle = "M-56 4V-46C-56-112 56-112 56-46V6"
    lock = motion("latch", beam(shackle, INK, 35) + beam(shackle, "url(#metal)", 24) +
                  beam("M-65-43Q-64-88-13-102", "#fffce7", 5))
    lock += fixed(box(-128, -29, 256, 113, "url(#copper)", 20) +
                  box(-128, -35, 256, 101, "url(#gold)", 18) +
                  box(-111, -21, 222, 66, INK, 13))
    wheels = ""
    for i, char in enumerate("7#b*Q"):
        glyphs = "".join(text(0, j*48+26, c, 36, "#8cfff3" if j else PAPER, 800,
                              'text-anchor="middle"') for j, c in enumerate([char, "9!$p@"[i], "m4&A2"[i]]))
        wheels += at(i*42-84, 0, box(-19, -20, 38, 64, "#272255", 4) + motion(f"wheel{i}", glyphs))
    lock += group(wheels, extra='clip-path="url(#wheels)"') + beam("M-92-29H-36", "#fffad8", 4)
    for x in [-117, 117]:
        lock += disc(x, 12, 4, "#a05440")
    art += at(864, 124, motion("body", lock), .96) + at(782, 40, use("spark"), 1.4) + at(1005, 159, use("spark"))
    art += box(0, 0, WIDTH, HEIGHT, "url(#shade)") + title("PassForge", "Offline passwords", "#c5abff")
    css = """
.latch{animation:lock 12s ease-in-out infinite}
.body{animation:click 12s ease-in-out infinite}
.dial{animation:turn 12s ease-in-out infinite}
@keyframes lock{0%,13%,53%,100%{transform:translateY(0)}18%,49%{transform:translateY(-15px)}}
@keyframes click{0%,51%,58%,100%{transform:translateY(0)}54%{transform:translateY(4px)}}
@keyframes turn{0%,16%,78%,100%{transform:rotate(0)}45%,55%{transform:rotate(45deg)}}
@keyframes spin{0%,17%,62%,100%{transform:translateY(0)}26%,53%{transform:translateY(-48px)}34%,45%{transform:translateY(-96px)}}
"""
    for i in range(5):
        css += f'.wheel{i}{{animation:spin 12s ease-in-out -{i*.3:.1f}s infinite}}\n'
    save("passforge.svg", HEIGHT, "PassForge", "Five brass tumblers change characters and a padlock clicks shut.",
         defs, COMMON + css, art)
