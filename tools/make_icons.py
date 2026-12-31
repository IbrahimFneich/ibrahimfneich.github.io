"""Draws the project icons: one small scene for each project, saved as assets/icons/<slug>.svg.

    python3 tools/make_icons.py        (from the repo's folder; needs nothing but Python)

Each icon is a backdrop and a few shapes in a 120 x 120 box, clipped to a rounded tile:
  back   the backdrop, as SVG markup
  parts  the shapes on it, back to front: (colour, kind, markup)
           colour  which colour of the icon's own `pal` it takes
           kind    f = filled shape, r<width> = filled with a rounded edge, s<width> = a line of that width
           markup  one SVG element, with @ where the paint goes
  tilt   degrees the shapes are turned
  fit    where the shapes sit on the tile: centre x, centre y, scale

A project with no entry here keeps the two letters from site.json: build.py uses a drawing only when its file exists.
"""
import math
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "icons"


def sparkle(cx, cy, r):
    """A four-point star with hollow sides."""
    return f"M{cx} {cy - r}Q{cx} {cy} {cx + r} {cy}Q{cx} {cy} {cx} {cy + r}Q{cx} {cy} {cx - r} {cy}Q{cx} {cy} {cx} {cy - r}Z"


def star(cx, cy, outer, inner, points, turn=-90):
    pts = []
    for i in range(points * 2):
        a = math.radians(turn + i * 180 / points)
        rad = outer if i % 2 == 0 else inner
        pts.append(f"{cx + rad * math.cos(a):.1f} {cy + rad * math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


def crescent(c1, r1, c2, r2, steps=360):
    """The part of circle 1 that lies outside circle 2, as one closed outline."""
    def run(c, r, keep):
        pts = [(c[0] + r * math.cos(2 * math.pi * i / steps), c[1] + r * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
        ok = [keep(p) for p in pts]
        start = next(i for i in range(steps) if not ok[i] and ok[(i + 1) % steps]) + 1
        out = []
        for k in range(steps):
            i = (start + k) % steps
            if not ok[i]:
                break
            out.append(pts[i])
        return out
    far = lambda p, c: math.hypot(p[0] - c[0], p[1] - c[1])
    outer = run(c1, r1, lambda p: far(p, c2) >= r2)
    inner = run(c2, r2, lambda p: far(p, c1) <= r1)
    if far(inner[0], outer[-1]) > far(inner[-1], outer[-1]):
        inner.reverse()
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in outer + inner) + "Z"


# ---------- the icons ----------
P = {}

P["harir-kashan"] = dict(
    pal=["#e2ad3f", "#7c1a2a", "#f6e3b0"], tilt=-8,
    parts=[
        (0, "s3", '<path @ d="M35 15v9M43.3 15v9M51.6 15v9M60 15v9M68.3 15v9M76.6 15v9M85 15v9M35 96v9M43.3 96v9M51.6 96v9M60 96v9M68.3 96v9M76.6 96v9M85 96v9"/>'),
        (0, "f", '<rect @ x="28" y="23" width="64" height="74" rx="3"/>'),
        (1, "s3", '<rect @ x="35.5" y="30.5" width="49" height="59" rx="1.5"/>'),
        (1, "f", '<path @ d="M60 40L77 60L60 80L43 60Z"/>'),
        (2, "f", '<path @ d="M60 50L68.5 60L60 70L51.5 60Z"/>'),
        (1, "f", '<path @ d="M41 36h6l-6 6zM79 36h-6l6 6zM41 84h6l-6-6zM79 84h-6l6-6z"/>'),
    ],
    back='<radialGradient id="g" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#93233a"/><stop offset="1" stop-color="#4a0d18"/></radialGradient><rect width="120" height="120" fill="url(#g)"/><ellipse cx="62" cy="108" rx="36" ry="5" fill="#000" opacity=".28"/>',
    fit=(60, 60, .84),
)

chev = lambda i: f'<path @ d="M30 {16 + 20 * i}L60 {38 + 20 * i}L90 {16 + 20 * i}V{32 + 20 * i}L60 {54 + 20 * i}L30 {32 + 20 * i}Z"/>'
P["kalyx"] = dict(
    pal=["#e3b43f", "#6c1d3c", "#c06a86"], tilt=0,
    parts=[(0, "r2", chev(0)), (1, "r2", chev(1)), (2, "r2", chev(2))],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#f1dfbf"/></linearGradient><rect width="120" height="120" fill="url(#g)"/>',
    fit=(60, 62, .86),
)

P["al-moussawi-signs"] = dict(
    pal=["#ff6a2b", "#fff1d6", "#8782b4"], tilt=0,
    parts=[
        (2, "s4", '<path @ d="M26 24H94"/>'),
        (2, "s3", '<path @ d="M42 24V41M78 24V41"/>'),
        (0, "f", '<rect @ x="19" y="40" width="82" height="48" rx="12"/>'),
        (1, "f", f'<path @ d="{sparkle(60, 64, 17)}"/>'),
        (1, "f", '<circle @ cx="35" cy="64" r="3"/>'),
        (1, "f", '<circle @ cx="85" cy="64" r="3"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#211a4a"/><stop offset="1" stop-color="#0f0b24"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".55" r=".5"><stop offset="0" stop-color="#ff7a33" stop-opacity=".75"/><stop offset="1" stop-color="#ff7a33" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 62, .86),
)

P["month-plan"] = dict(
    pal=["#efe6cf", "#f0c35a", "#efe6cf"], tilt=0,
    parts=[
        (0, "f", f'<path @ d="{crescent((52, 62), 36, (67, 53), 30)}"/>'),
        (1, "s7.5", '<path @ d="M58 60L69 72L93 45"/>'),
        (2, "f", f'<path @ d="{sparkle(95, 22, 8)}"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101842"/><stop offset="1" stop-color="#31418a"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><g fill="#efe6cf"><circle cx="20" cy="22" r="1.5" opacity=".8"/><circle cx="74" cy="12" r="1.2" opacity=".7"/><circle cx="104" cy="58" r="1.4" opacity=".6"/><circle cx="96" cy="100" r="1.2" opacity=".5"/><circle cx="16" cy="96" r="1.3" opacity=".5"/></g>',
    fit=(60, 60, .86),
)

P["soussa-fresh-market"] = dict(
    pal=["#dc2a2e", "#2f8f3a", "#236b2c", "#ffaaa2"], tilt=0,
    parts=[
        (0, "f", '<path @ d="M60 37C80 31 97 46 97 66C97 87 81 101 60 101C39 101 23 87 23 66C23 46 40 31 60 37Z"/>'),
        (3, "s4.5", '<path @ d="M34 66C34 56 39 49 47 46"/>'),
        (1, "r2.5", f'<path @ d="{star(60, 41, 19, 6.5, 5)}"/>'),
        (2, "f", '<rect @ x="56.5" y="18" width="7" height="17" rx="3.5"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f8ec"/><stop offset="1" stop-color="#cfe5c2"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><ellipse cx="60" cy="103" rx="34" ry="5" fill="#2c5a2a" opacity=".22"/>',
    fit=(60, 59, .86),
)

P["fnex-explains"] = dict(
    pal=["#fffdf8", "#d9480f", "#14110f"], tilt=0,
    parts=[
        (0, "f", '<path @ d="M36 22H84A17 17 0 0 1 101 39V65A17 17 0 0 1 84 82H56L35 100L38 82H36A17 17 0 0 1 19 65V39A17 17 0 0 1 36 22Z"/>'),
        (1, "r5", '<path @ d="M52 40L74 52L52 64Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f76a26"/><stop offset="1" stop-color="#c43c08"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><path d="M36 26H84A17 17 0 0 1 101 43V69A17 17 0 0 1 84 86H56L35 104L38 86H36A17 17 0 0 1 19 69V43A17 17 0 0 1 36 26Z" fill="#14110f" opacity=".22" transform="translate(4 4)"/>',
    fit=(60, 60, .88),
)

P["nolan-life"] = dict(
    pal=["#f6b91a", "#0c0c0c", "#8a6708"], tilt=13,
    parts=[
        (0, "f", '<rect @ x="55.5" y="14" width="9" height="30" rx="4.5"/>'),
        (0, "f", '<path @ d="M24 50C24 40 96 40 96 50C96 62 72 92 60 102C48 92 24 62 24 50Z"/>'),
        (1, "s4", '<path @ d="M29 59C44 68 76 68 91 59"/>'),
    ],
    back='<radialGradient id="g" cx=".5" cy=".2" r=".9"><stop offset="0" stop-color="#3a3212"/><stop offset=".6" stop-color="#0f0f0e"/><stop offset="1" stop-color="#050505"/></radialGradient><rect width="120" height="120" fill="url(#g)"/><rect y="96" width="120" height="24" fill="#1b1a16"/><rect y="96" width="120" height="1.5" fill="#4a4126"/><ellipse cx="66" cy="101" rx="24" ry="3.6" fill="#000" opacity=".55"/>',
    fit=(60, 56, .76),
)

P["villeneuve-life"] = dict(
    pal=["#aeb4ba", "#0b0c0f", "#eef1f3"], tilt=0,
    parts=[
        (2, "s3", '<path @ d="M20 60H40M84 60H102M26 74H42M82 74H96"/>'),
        (1, "f", '<path @ d="M58 12C54 30 52 44 52 54C52 66 54 80 58 90C70 82 77 66 77 52C77 36 70 22 58 12Z"/>'),
        (1, "s4.5", '<path @ d="M18 101H102"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d2026"/><stop offset=".55" stop-color="#7d848c"/><stop offset=".86" stop-color="#cdd3d8"/><stop offset=".87" stop-color="#16181c"/><stop offset="1" stop-color="#0b0c0f"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><ellipse cx="64" cy="104" rx="20" ry="2.6" fill="#000" opacity=".5"/>',
    fit=(60, 58, .92),
)

P["tarkovsky-life"] = dict(
    pal=["#c9c08f", "#f6e7b8", "#15130d"], tilt=0,
    parts=[
        (1, "f", '<circle @ cx="46" cy="40" r="12"/>'),
        (2, "s4", '<path @ d="M14 92H106"/>'),
        (2, "r2", '<path @ d="M22 92V74L35 63L48 74V92Z"/>'),
        (2, "s4.5", '<path @ d="M80 92V50M80 68L66 52M80 60L95 43M80 78L96 68M70 57L66 43M89 50L87 35"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f8c66"/><stop offset=".62" stop-color="#d2c99a"/><stop offset=".63" stop-color="#4a5230"/><stop offset="1" stop-color="#262b17"/></linearGradient><rect width="120" height="120" fill="url(#g)"/>',
    fit=(60, 44, .7),
)

P["fincher-life"] = dict(
    pal=["#c79d62", "#9a7444", "#735331", "#e9dcb4"], tilt=0,
    parts=[
        (0, "r2", '<path @ d="M60 24L96 41L60 58L24 41Z"/>'),
        (1, "r2", '<path @ d="M24 45L58 61V101L24 84Z"/>'),
        (2, "r2", '<path @ d="M96 45L62 61V101L96 84Z"/>'),
        (3, "f", '<path @ d="M49 29.5L85 46.5L78 49.8L42 32.8Z"/>'),
    ],
    back='<rect width="120" height="120" fill="#070908"/><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d7e06a" stop-opacity=".55"/><stop offset="1" stop-color="#d7e06a" stop-opacity=".05"/></linearGradient><path d="M52 0H68L112 120H8Z" fill="url(#g)"/><ellipse cx="60" cy="106" rx="42" ry="6" fill="#000" opacity=".45"/>',
    fit=(60, 62, .8),
)

P["kubrick-life"] = dict(
    pal=["#f2f2f2", "#e2231a", "#0a0a0a"], tilt=0,
    parts=[
        (0, "s3.4", '<path @ d="M15 15L48 42M105 15L72 42M15 105L48 82M105 105L72 82"/>'),
        (0, "s2.6", '<rect @ x="31" y="28" width="58" height="66"/>'),
        (1, "f", '<rect @ x="48" y="42" width="24" height="40"/>'),
    ],
    back='<rect width="120" height="120" fill="#060606"/><g fill="#fff"><path d="M40 6H80L76 12H44Z" opacity=".95"/><path d="M45.5 17H74.5L71.5 22H48.5Z" opacity=".8"/><path d="M50 27H70L68 31H52Z" opacity=".65"/></g><g fill="#fff" opacity=".16"><path d="M15 105L26 97H50L45 105Z"/><path d="M75 105L70 97H94L105 105Z"/><path d="M33 92L41 86.5H57L55 92Z"/><path d="M65 92L63 86.5H79L87 92Z"/></g>',
    fit=(60, 60, 1),
)

P["life-of-the-prophet"] = dict(
    pal=["#22335f", "#ffd27a", "#fff6d8", "#e3c56e"], tilt=0,
    parts=[
        (0, "r2", '<path @ d="M10 102L41 47Q48 35 56 45L64 58L70 51Q75 45 80 53L110 102Z"/>'),
        (1, "f", '<path @ d="M45 86V78A8 8 0 0 1 61 78V86Z"/>'),
        (2, "f", '<circle @ cx="53" cy="80.5" r="2.8"/>'),
        (3, "f", f'<path @ d="{sparkle(90, 27, 8.5)}"/>'),
        (3, "f", '<circle @ cx="24" cy="30" r="2.2"/>'),
        (3, "f", '<circle @ cx="68" cy="18" r="1.8"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070c1c"/><stop offset="1" stop-color="#1b2a5a"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".44" cy=".68" r=".3"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 64, .94),
)

P["life-of-imam-husayn"] = dict(
    pal=["#5b1a1c", "#ffc46b", "#fff3c4", "#d1261e", "#f3e6c8"], tilt=0,
    parts=[
        (0, "s3.4", '<path @ d="M60 40V21"/>'),
        (3, "r1.5", '<path @ d="M61 21L78 26.5L61 32Z"/>'),
        (0, "r3", '<path @ d="M20 98L60 38L100 98Z"/>'),
        (1, "f", '<path @ d="M49 98L60 68L71 98Z"/>'),
        (2, "f", '<circle @ cx="60" cy="90" r="3.2"/>'),
        (4, "f", '<circle @ cx="94" cy="28" r="7.5"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16060a"/><stop offset=".7" stop-color="#6a2216"/><stop offset="1" stop-color="#b8652c"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><path d="M0 100Q30 90 62 99T120 96V120H0Z" fill="#2a0c0c"/><radialGradient id="h" cx=".5" cy=".78" r=".28"><stop offset="0" stop-color="#ffc46b" stop-opacity=".6"/><stop offset="1" stop-color="#ffc46b" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, .86),
)

# Dhul-Fiqar's shapes come from the Life of Imam Ali site. Here the sword lies across the tile, its blade made stouter so the fork reads when small
ZF = 'transform="translate(58 64) rotate(42) scale(.105 .17) translate(-600 -198)"'
P["life-of-imam-ali"] = dict(
    pal=["#f3e2a8", "#d9b45a", "#b08a3a"], tilt=0,
    parts=[     # Dhul-Fiqar as the Life of Imam Ali site draws it: a curved blade that forks into two points
        (0, "r8", f'<path @ {ZF} d="M912 166C770 222 520 252 340 220C270 206 205 160 170 100C200 150 250 210 300 245C220 220 110 170 40 124C120 196 300 292 520 298C700 302 852 254 936 212Z"/>'),
        (2, "r6", f'<path @ {ZF} d="M948 162C1010 142 1068 118 1108 104C1134 95 1160 108 1158 132C1156 152 1138 162 1122 153C1078 166 1020 186 962 202Z"/>'),
        (1, "r6", f'<path @ {ZF} d="M902 150C890 146 874 138 870 124C866 108 884 100 894 110C902 118 902 132 916 146L944 160C950 186 946 214 952 240C956 256 968 262 966 276C964 292 940 294 936 278C932 262 944 252 938 236C930 214 926 196 918 186Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1230"/><stop offset="1" stop-color="#20346e"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".45" r=".42"><stop offset="0" stop-color="#e3c56e" stop-opacity=".42"/><stop offset="1" stop-color="#e3c56e" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, .9),
)

P["life-of-imam-hasan"] = dict(
    pal=["#e8eef2", "#c3ccd3", "#081220"], tilt=0,
    parts=[
        (0, "f", '<circle @ cx="80" cy="34" r="16"/>'),
        (1, "f", '<circle @ cx="75" cy="30" r="3.4"/>'),
        (1, "f", '<circle @ cx="86" cy="39" r="2.6"/>'),
        (1, "f", '<circle @ cx="78" cy="42" r="1.6"/>'),
        (2, "s4.5", '<path @ d="M38 100C37 84 39 70 43 56"/>'),
        (2, "s3.6", '<path @ d="M43 56C35 47 25 46 16 52M43 56C38 43 30 37 21 36M43 56C44 43 47 35 54 29M43 56C52 48 62 48 69 55M43 56C52 53 59 57 63 65"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1426"/><stop offset="1" stop-color="#27466a"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".67" cy=".28" r=".34"><stop offset="0" stop-color="#dfe9f0" stop-opacity=".5"/><stop offset="1" stop-color="#dfe9f0" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/><path d="M0 120V92H22V84H46V95H70V87H94V96H120V120Z" fill="#081220"/><rect x="56" y="100" width="5" height="6" fill="#ffd27a"/><rect x="100" y="103" width="4" height="5" fill="#ffd27a" opacity=".8"/>',
    fit=(60, 58, .92),
)

P["life-of-imam-sajjad"] = dict(
    pal=["#c2905f", "#8f6238", "#ffd27a", "#fff6d8"], tilt=0,
    parts=[
        (1, "f", '<ellipse @ cx="58" cy="94" rx="20" ry="3.6"/>'),
        (1, "s4", '<circle @ cx="30" cy="79" r="7"/>'),
        (0, "f", '<path @ d="M33 82C33 72 47 68 61 68C73 68 82 71 94 66C93 77 86 90 62 92C45 93 33 91 33 82Z"/>'),
        (2, "f", '<path @ d="M94 65C86 56 90 45 96 37C101 46 103 57 94 65Z"/>'),
        (3, "f", '<path @ d="M94.5 62C91 57 93 52 95.5 48C98 53 98.5 58 94.5 62Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#120c22"/><stop offset="1" stop-color="#43306f"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".74" cy=".42" r=".38"><stop offset="0" stop-color="#ffd27a" stop-opacity=".6"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/><g fill="#e6dcff"><circle cx="22" cy="24" r="1.5" opacity=".8"/><circle cx="48" cy="14" r="1.2" opacity=".7"/><circle cx="34" cy="44" r="1.1" opacity=".6"/><circle cx="66" cy="30" r="1.2" opacity=".5"/></g><rect y="98" width="120" height="22" fill="#170f2a"/>',
    fit=(58, 64, .9),
)

P["life-of-imam-baqir"] = dict(
    pal=["#f6e7bd", "#e6cf93", "#b9975a", "#f0c46a"], tilt=0,
    parts=[
        (3, "f", f'<path @ d="{sparkle(60, 26, 13)}"/>'),
        (3, "f", '<circle @ cx="34" cy="26" r="2"/>'),
        (3, "f", '<circle @ cx="88" cy="20" r="1.7"/>'),
        (0, "r2", '<path @ d="M60 54C50 47 36 45 21 49V90C36 86 50 88 60 95Z"/>'),
        (1, "r2", '<path @ d="M60 54C70 47 84 45 99 49V90C84 86 70 88 60 95Z"/>'),
        (2, "s2.4", '<path @ d="M29 59C37 57 46 58 53 62M29 68C37 66 46 67 53 71M29 77C37 75 46 76 53 80M91 59C83 57 74 58 67 62M91 68C83 66 74 67 67 71M91 77C83 75 74 76 67 80"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1130"/><stop offset="1" stop-color="#22326c"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".3" r=".4"><stop offset="0" stop-color="#f0c46a" stop-opacity=".5"/><stop offset="1" stop-color="#f0c46a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 62, .9),
)

arch = lambda x: f'<path @ d="M{x} 98V66A10 10 0 0 1 {x + 20} 66V98Z"/>'
P["life-of-imam-sadiq"] = dict(
    pal=["#1b4047", "#ffcf7a", "#8fd6c6", "#fff3cf"], tilt=0,
    parts=[
        (0, "f", '<rect @ x="12" y="40" width="96" height="62"/>'),
        (2, "s3", '<path @ d="M12 40H108"/>'),
        (1, "f", arch(22)), (1, "f", arch(50)), (1, "f", arch(78)),
        (3, "f", '<circle @ cx="32" cy="70" r="2.6"/>'), (3, "f", '<circle @ cx="60" cy="70" r="2.6"/>'), (3, "f", '<circle @ cx="88" cy="70" r="2.6"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#081518"/><stop offset="1" stop-color="#16373d"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><g fill="#bfeee2"><circle cx="24" cy="18" r="1.4" opacity=".8"/><circle cx="58" cy="12" r="1.2" opacity=".6"/><circle cx="92" cy="22" r="1.4" opacity=".7"/></g><rect y="102" width="120" height="18" fill="#0a1a1d"/><radialGradient id="h" cx=".5" cy=".86" r=".5"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".35"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 62, 1),
)

P["life-of-imam-kazim"] = dict(
    pal=["#f3e09a", "#14160b", "#6a704a"], tilt=0,
    parts=[
        (0, "f", '<path @ d="M38 96V52A22 22 0 0 1 82 52V96Z"/>'),
        (1, "s4.2", '<path @ d="M49 96V35M60 96V30M71 96V35M38 64H82M38 82H82"/>'),
        (2, "s3.4", '<path @ d="M38 96V52A22 22 0 0 1 82 52V96Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1e10"/><stop offset="1" stop-color="#33381f"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><g stroke="#0f1108" stroke-width="1.2" opacity=".55"><path d="M0 24H120M0 48H120M0 72H120M0 96H120M20 0V24M70 0V24M44 24V48M98 24V48M14 48V72M104 48V72M26 72V96M94 72V96M50 96V120M84 96V120"/></g><radialGradient id="h" cx=".5" cy=".6" r=".42"><stop offset="0" stop-color="#f3e09a" stop-opacity=".45"/><stop offset="1" stop-color="#f3e09a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/><path d="M38 96H82L104 120H16Z" fill="#f3e09a" opacity=".16"/>',
    fit=(60, 58, .92),
)

P["life-of-imam-rida"] = dict(
    pal=["#efe8d8", "#e0872f", "#f6d58a", "#b9571c"], tilt=0,
    parts=[
        (3, "r1.5", '<path @ d="M45 44Q62 22 79 44Z"/>'),
        (1, "f", '<rect @ x="48" y="43" width="28" height="20" rx="2"/>'),
        (2, "s3.4", '<path @ d="M55 46V60M62 46V60M69 46V60"/>'),
        (2, "f", '<circle @ cx="62" cy="29.5" r="2.4"/>'),
        (0, "s4.6", '<path @ d="M46 78V103M55 80V103M70 80V103M79 78V103"/>'),
        (0, "f", '<ellipse @ cx="62" cy="72" rx="25" ry="11.5"/>'),
        (0, "s7.5", '<path @ d="M42 68C33 62 31 52 31 44"/>'),
        (0, "s7", '<path @ d="M32 43L22 46"/>'),
        (0, "s2.6", '<path @ d="M87 70C91 74 91 81 89 85"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#251008"/><stop offset=".6" stop-color="#9a4a1c"/><stop offset=".86" stop-color="#e59a4a"/><stop offset=".87" stop-color="#2b140b"/><stop offset="1" stop-color="#1c0c06"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><circle cx="99" cy="102" r="12" fill="#ffd28a" opacity=".6"/><rect y="103" width="120" height="17" fill="#241008"/>',
    fit=(60, 60, .94),
)

P["life-of-imam-jawad"] = dict(
    pal=["#1a0b1f", "#f0a6c8", "#ffdca6", "#fff4d6"], tilt=0,
    parts=[
        (0, "f", '<path @ d="M0 0H120V120H97V58A37 37 0 0 0 23 58V120H0Z"/>'),
        (1, "s1.8", '<path @ d="M60 18V46"/>'),
        (2, "r1.5", '<path @ d="M55 46H65L68 56L60 66L52 56Z"/>'),
        (3, "f", '<circle @ cx="60" cy="55.5" r="3"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1236"/><stop offset=".55" stop-color="#8a3f68"/><stop offset=".88" stop-color="#e79ab4"/><stop offset=".89" stop-color="#3a1a40"/><stop offset="1" stop-color="#241028"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".46" r=".3"><stop offset="0" stop-color="#ffdca6" stop-opacity=".65"/><stop offset="1" stop-color="#ffdca6" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, 1),
)

P["life-of-imam-hadi"] = dict(
    pal=["#efe8d8", "#ffcf6a", "#fff6dc", "#9fd4f3"], tilt=0,
    parts=[
        (3, "f", f'<path @ d="{sparkle(27, 33, 6)}"/>'),
        (3, "f", f'<path @ d="{sparkle(94, 46, 4.5)}"/>'),
        (3, "s3.4", '<path @ d="M40 95H80"/>'),
        (0, "f", '<rect @ x="53" y="59" width="14" height="34" rx="2.5"/>'),
        (1, "r1.5", '<path @ d="M60 28C69 41 68 52 60 57C52 52 51 41 60 28Z"/>'),
        (2, "f", '<ellipse @ cx="60" cy="49.5" rx="2.7" ry="4.8"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060a10"/><stop offset="1" stop-color="#143352"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".4" r=".46"><stop offset="0" stop-color="#ffd27a" stop-opacity=".5"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, 1),
)

P["life-of-imam-askari"] = dict(
    pal=["#efe8d8", "#ffcf6a", "#5a2a7a", "#7d3350", "#cfa8ee"], tilt=0,
    parts=[
        (4, "f", f'<path @ d="{sparkle(27, 31, 5.5)}"/>'),
        (1, "f", f'<path @ d="{crescent((90, 27), 11, (95, 23), 10)}"/>'),
        (0, "f", '<rect @ x="34" y="43" width="52" height="60" rx="4" transform="rotate(-7 60 73)"/>'),
        (2, "s2.8", '<path @ d="M43 56H77M43 66H77M43 76H65" transform="rotate(-7 60 73)"/>'),
        (3, "f", '<circle @ cx="71" cy="90" r="7.5" transform="rotate(-7 60 73)"/>'),
        (4, "s1.5", '<circle @ cx="71" cy="90" r="3.4" transform="rotate(-7 60 73)"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08060d"/><stop offset="1" stop-color="#2f1a4d"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".5" cy=".6" r=".46"><stop offset="0" stop-color="#cfa8ee" stop-opacity=".38"/><stop offset="1" stop-color="#cfa8ee" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, 1),
)

P["life-of-imam-mahdi"] = dict(
    pal=["#e6efe0", "#ffcf6a", "#a9e08f", "#1f4a1c"], tilt=0,
    parts=[
        (2, "f", f'<path @ d="{sparkle(25, 30, 5.5)}"/>'),
        (2, "f", '<circle @ cx="97" cy="24" r="1.9"/>'),
        (1, "s1.6", '<circle @ cx="62" cy="50" r="25" opacity=".4"/>'),
        (1, "f", '<circle @ cx="62" cy="50" r="18"/>'),
        (0, "r1.5", '<path @ d="M30 78A11 11 0 0 1 38 58A15 15 0 0 1 66 54A12 12 0 0 1 86 62A9 9 0 0 1 90 78Z"/>'),
        (3, "f", '<path @ d="M-6 106Q60 90 126 106V126H-6Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060b08"/><stop offset="1" stop-color="#17381a"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><radialGradient id="h" cx=".52" cy=".42" r=".44"><stop offset="0" stop-color="#ffcf6a" stop-opacity=".42"/><stop offset="1" stop-color="#ffcf6a" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 60, 1),
)

P["month-ledger"] = dict(
    pal=["#ffffff", "#0c6e31", "#d6efdf", "#f6c453", "#d7961a", "#e9f7ee"], tilt=-6,
    parts=[
        (0, "f", '<rect @ x="20" y="26" width="66" height="66" rx="11"/>'),
        (1, "f", '<path @ d="M31 26H75A11 11 0 0 1 86 37V45H20V37A11 11 0 0 1 31 26Z"/>'),
        (5, "s4.5", '<path @ d="M37 19V32M69 19V32"/>'),
        (2, "f", '<path @ d="M29 52h11v11h-11zM47.5 52h11v11h-11zM29 69h11v11h-11zM47.5 69h11v11h-11z"/>'),
        (3, "f", '<rect @ x="66" y="52" width="11" height="11"/>'),
        (3, "f", '<circle @ cx="84" cy="86" r="18"/>'),
        (4, "s3", '<circle @ cx="84" cy="86" r="11.5"/>'),
        (4, "s3.4", '<path @ d="M84 80V92"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#27b85c"/><stop offset="1" stop-color="#0d8539"/></linearGradient><rect width="120" height="120" fill="url(#g)"/>',
    fit=(58, 60, .9),
)

P["ampline"] = dict(
    pal=["#16181d", "#0d2618", "#1bc86c"], tilt=8,
    parts=[
        (0, "f", '<rect @ x="37" y="14" width="46" height="92" rx="11"/>'),
        (1, "f", '<rect @ x="41" y="19" width="38" height="82" rx="7.5"/>'),
        (2, "r2", '<path @ d="M64.5 36L50 62H59.5L55.5 86L71 57.5H61.5Z"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dfe5ec"/></linearGradient><rect width="120" height="120" fill="url(#g)"/><ellipse cx="64" cy="108" rx="30" ry="4.5" fill="#16181d" opacity=".16"/><radialGradient id="h" cx=".5" cy=".5" r=".4"><stop offset="0" stop-color="#1bc86c" stop-opacity=".3"/><stop offset="1" stop-color="#1bc86c" stop-opacity="0"/></radialGradient><rect width="120" height="120" fill="url(#h)"/>',
    fit=(60, 58, .86),
)

P["notch-panel"] = dict(
    pal=["#3a3d48", "#8db4ee", "#050506", "#f5f5f7", "#7b7f8a"], tilt=0,
    parts=[
        (0, "f", '<path @ d="M47 90H73L77 101H43Z"/>'),
        (0, "s4", '<path @ d="M36 102H84"/>'),
        (0, "f", '<rect @ x="10" y="20" width="100" height="70" rx="10"/>'),
        (1, "f", '<rect @ x="14" y="24" width="92" height="62" rx="6.5"/>'),
        (2, "f", '<path @ d="M34 24H86V50A9 9 0 0 1 77 59H43A9 9 0 0 1 34 50Z"/>'),
        (3, "f", '<path @ d="M41 32h10v10h-10zM55 32h10v10h-10zM69 32h10v10h-10z"/>'),
        (4, "s3", '<path @ d="M42 50H66"/>'),
    ],
    back='<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#23242c"/><stop offset="1" stop-color="#08080a"/></linearGradient><rect width="120" height="120" fill="url(#g)"/>',
    fit=(60, 60, .9),
)


# ---------- painting ----------
TILE = '<rect width="120" height="120" rx="26.4"'
SHINE = ('<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".13"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>' + TILE + ' fill="url(#s)"/>'
         '<rect x=".75" y=".75" width="118.5" height="118.5" rx="25.7" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="1.5"/>')


def paint(part, pal):
    key, kind, markup = part
    colour, width = pal[key], kind[1:]
    if kind[0] == "s":
        attrs = f'fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"'
    elif kind[0] == "r":
        attrs = f'fill="{colour}" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round"'
    else:
        attrs = f'fill="{colour}"'
    return markup.replace("@", attrs, 1)


def icon(p):
    cx, cy, scale = p["fit"]
    shapes = "".join(paint(part, p["pal"]) for part in p["parts"])
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
            f'<clipPath id="c">{TILE}/></clipPath><g clip-path="url(#c)">{p["back"]}'
            f'<g transform="translate({cx} {cy}) rotate({p["tilt"]}) scale({scale}) translate(-60 -60)">{shapes}</g></g>{SHINE}</svg>\n')


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, p in P.items():
        svg = icon(p)
        assert "@" not in svg and svg.count("<svg") == 1, slug          # every shape got its paint
        (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")
    print(f"drew {len(P)} icons into {OUT}")
