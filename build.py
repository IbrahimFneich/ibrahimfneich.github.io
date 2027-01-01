#!/usr/bin/env python3
"""Builds the site from site.json. Standard library only.

    python3 build.py           write every page
    python3 build.py --check   fail if the content breaks a rule or the pages on disk are stale
"""
import json
import re
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://ibrahimfneich.github.io"

# Where the home icons sit: [x, y] of each icon's top-left corner, measured from the middle of the head.
# "d" is for wide screens (a 940 x 640 stage), "m" for phones (350 x 770). Each visit shows one set at random.
# The middle is kept free for the head, the speech bubble and the line under it.
HOME_ICONS = 8
LAYOUTS = {
    "d": [
        [[-440, -285], [-275, -150], [-430, -10], [-290, 150], [175, -290], [365, -175], [215, -5], [370, 140]],
        [[-300, -290], [-440, -140], [-270, 5], [-430, 170], [350, -285], [190, -160], [370, -20], [230, 165]],
        [[-440, -270], [-250, -215], [-400, -60], [-270, 95], [160, -300], [330, -200], [370, -40], [200, 110]],
        [[-380, -295], [-440, -120], [-265, -40], [-400, 130], [250, -290], [370, -150], [170, -120], [300, 95]],
    ],
    "m": [
        [[-160, -352], [-74, -296], [12, -350], [100, -298], [-158, 248], [-72, 206], [16, 256], [102, 210]],
        [[-150, -300], [-66, -356], [22, -300], [104, -350], [-160, 210], [-74, 258], [12, 212], [100, 254]],
        [[-162, -330], [-80, -290], [8, -345], [98, -305], [-152, 230], [-64, 205], [24, 250], [106, 215]],
        [[-158, -296], [-76, -350], [10, -292], [98, -345], [-160, 255], [-76, 212], [10, 258], [100, 208]],
    ],
}

ARROW = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5.2 10.8 11 5M6.2 5H11v4.8" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
DOWN = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v9.6M4 8.8l4 4 4-4" fill="none" '
    'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
UP = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 13V3.4M4 7.2l4-4 4 4" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
LIGHTS = '<span class="win__lights" aria-hidden="true"><i></i><i></i><i></i></span>'
PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11l9-5.5z" fill="currentColor"/></svg>'
TOUR = """<div class="tour" role="region" aria-label="Tour of this page" data-stops="{stops}" hidden>
<div class="tour__bars">{bars}</div>
<div class="tour__row">
<button class="tour__btn" type="button" data-tour-do="pause" aria-label="Pause"><svg viewBox="0 0 16 16" aria-hidden="true"><path class="tour__a" d="M4 3h3v10H4zM9 3h3v10H9z"/><path class="tour__b" d="M4 2.5v11l9-5.5z"/></svg></button>
<p aria-live="polite"></p>
<button class="tour__btn" type="button" data-tour-do="next" aria-label="Next stop"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2.5v11l7-5.5zM11 3h2v10h-2z"/></svg></button>
<button class="tour__btn" type="button" data-tour-do="end" aria-label="End the tour"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 4 8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg></button>
</div>
</div>
<div class="tour__hand" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 3v15.5l4.2-3.700 2.600 6 2.700-1.200-2.600-5.900H18z" fill="#0b0d12" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg></div>
"""
GLASS = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.6" fill="none" stroke="currentColor" '
    'stroke-width="1.6"/><path d="m10.6 10.6 3.2 3.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'
)

# The eyes are drawn over the head picture (assets/face.webp has none), so they can follow the pointer and blink.
# Numbers are pixels of the original 1048 px avatar; tools/make_face.py removes the eyes from the same picture.
EYE_L = "M334 561C352 537 384 523 404 523C436 524 462 546 474 567C452 580 420 584 400 583C372 582 348 574 334 561Z"
EYE_R = "M587 552C600 525 632 499 662 497C690 496 712 506 722 522C706 540 672 558 640 561C618 563 598 560 587 552Z"
EYES = f"""<svg class="eyes" viewBox="114 90 820 876" aria-hidden="true">
<defs>
<radialGradient id="iris" cx="50%" cy="60%" r="52%"><stop offset="0" stop-color="#33240f"/><stop offset=".6" stop-color="#674819"/><stop offset=".86" stop-color="#8b6b47"/><stop offset="1" stop-color="#57401f"/></radialGradient>
<linearGradient id="white" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bdbdc4"/><stop offset=".4" stop-color="#ececec"/><stop offset="1" stop-color="#f5f5f5"/></linearGradient>
<filter id="soft" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="1.5"/></filter>
<clipPath id="eye-l"><path d="{EYE_L}"/></clipPath>
<clipPath id="eye-r"><path d="{EYE_R}"/></clipPath>
</defs>
<g class="eye" filter="url(#soft)">
<path fill="url(#white)" d="{EYE_L}"/>
<g clip-path="url(#eye-l)"><g class="iris"><circle cx="410" cy="547" r="40" fill="url(#iris)"/><circle cx="410" cy="548" r="27" fill="#000"/><circle cx="391" cy="535" r="9" fill="#fbfaf9"/><circle cx="428" cy="564" r="3.5" fill="#fff" opacity=".3"/></g></g>
<path fill="#1a1310" d="M327 564C343 523 381 509 405 509C443 510 471 538 481 570C479 573 476 570 474 567C462 546 436 524 404 523C384 523 352 537 334 561C331 565 328 567 327 564Z"/>
</g>
<g class="eye" filter="url(#soft)">
<path fill="url(#white)" d="{EYE_R}"/>
<g clip-path="url(#eye-r)"><g class="iris"><circle cx="650" cy="522" r="41" fill="url(#iris)"/><circle cx="650" cy="522" r="28" fill="#000"/><circle cx="632" cy="511" r="9" fill="#fafafa"/><circle cx="668" cy="539" r="3.5" fill="#fff" opacity=".3"/></g></g>
<path fill="#1a1310" d="M580 556C591 517 627 485 662 483C695 482 723 498 730 524C729 527 725 526 722 522C712 506 690 496 662 497C632 499 600 525 587 552C585 557 581 559 580 556Z"/>
</g>
</svg>"""


# ---------- small parts ----------

def flip(text):
    """A label whose letters roll upward one after another when its link is hovered."""
    letters = "".join(
        f'<span style="--i:{i}">{"&nbsp;" if c == " " else e(c)}</span>' for i, c in enumerate(text)
    )
    return (
        f'<span class="sr">{e(text)}</span><span class="flip" aria-hidden="true">'
        f'<span class="flip__a">{letters}</span><span class="flip__b">{letters}</span></span>'
    )


def first_name(me):
    return me["name"].split()[0]


def face(me, cls="", alt=True):
    words = f"{first_name(me)}'s avatar: a 3D cartoon head with long dark hair, a moustache and a full beard"
    return (
        f'<div class="head{cls}"><div class="head__bob"><div class="head__lean">'
        f'<img src="/assets/face.webp" width="656" height="701" alt="{e(words) if alt else ""}" draggable="false">'
        f"{EYES}</div></div></div>"
    )


def ico(p, cls=""):
    """A project's icon: its drawing from tools/make_icons.py, or two letters on a colour until it has one."""
    if (ROOT / "assets/icons" / f'{p["slug"]}.svg').is_file():
        return f'<img class="ico{cls}" src="/assets/icons/{e(p["slug"])}.svg" alt="" width="70" height="70">'
    i = p["icon"]
    return (
        f'<span class="ico{cls}" data-n="{len(i["text"])}" style="--bg:{e(i["bg"])};--fg:{e(i["fg"])}" '
        f'aria-hidden="true">{e(i["text"])}</span>'
    )


def live_links(p):
    return [l for l in p.get("links", []) if l["url"].startswith(BASE)]


def pic(p):
    """The picture a project shows on a card and when its link is shared."""
    return p.get("card") or next((s for s in p.get("shots", []) if not s.get("tall")), None)


def img(s, lazy=True):
    wait = ' loading="lazy"' if lazy else ""
    return f'<img src="/assets/shots/{e(s["file"])}" alt="{e(s["alt"])}"{wait} width="{s["w"]}" height="{s["h"]}">'


def films(site, sid):
    """The projects of one series, in the order they are listed."""
    return [p for p in site["projects"] if p.get("series") == sid]


def peek(p):
    """What the preview card over a home icon shows."""
    shot = pic(p)
    picture = f' data-peek-img="/assets/shots/{e(shot["file"])}" data-peek-alt="{e(shot["alt"])}"' if shot else ""
    links = p.get("links", [])          # the card's arrow opens the live project, when there is one
    live = f' data-peek-go="{e(links[0]["url"])}" data-peek-go-label="{e(links[0]["label"])}: {e(p["title"])}"' if links else ""
    return picture + live + f' data-peek-title="{e(p["title"])}" data-peek-kind="{e(p["kind"])}" data-peek-line="{e(p["one_liner"])}"'


def piece(p, short=False):
    """One project as a card. Its name is the link to the project's page and covers the whole card;
    the arrow on the picture opens the live project itself, when there is one. Inside a series window
    the card carries the film's short name."""
    shot = pic(p)
    inside = img(shot) if shot else ico(p, " ico--card")
    links = p.get("links", [])
    go = (
        f'<a class="piece__go" href="{e(links[0]["url"])}" target="_blank" rel="noopener" '
        f'aria-label="{e(links[0]["label"])}: {e(p["title"])}">{ARROW}</a>'
        if links
        else ""
    )
    return (
        f'<div class="piece"><a class="piece__name" href="/work/{e(p["slug"])}/">'
        f'<span>{e(p.get("series_name", p["title"]) if short else p["title"])}</span>'
        f'<span>{e(p["kind"])}</span></a><span class="piece__pic">{inside}{go}</span></div>\n'
    )


def mail_chip(me):
    return f'<a class="chip chip--ink" href="mailto:{e(me["email"])}">{flip("Contact me")}{ARROW}</a>'


def status_chip(me):
    return f'<span class="chip"><i class="pulse" aria-hidden="true"></i>{e(me["status"])}</span>'


# ---------- the frame every page shares ----------

def top(site, title, desc, path, image):
    v = site["version"]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}/assets/shots/{e(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png?v={v}">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png?v={v}">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v={v}">
<link rel="preload" href="/assets/fonts/InterTight.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/sky.webp" as="image">
<link rel="stylesheet" href="/assets/site.css?v={v}">
<script>document.documentElement.className = "js"</script>
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<div class="frame">
<canvas class="sky-glow" aria-hidden="true"></canvas>
<canvas class="sky-dust" aria-hidden="true"></canvas>
"""


def bar(site, key):
    me = site["me"]
    here = "work" if key == "case" else key
    links = ""
    for n, (name, label, href) in enumerate(
        [("home", "Home", "/"), ("about", "About", "/about/"), ("work", "Work", "/work/"), ("contact", "Contact", "/contact/")], 1
    ):
        cur = ' aria-current="page"' if name == here else ""
        links += f'<a class="menu__link" href="{href}"{cur}><small>{n}</small>{flip(label)}</a>'
    return f"""<header class="bar">
<nav class="menu" aria-label="Main">
<a class="menu__brand" href="/" aria-label="{e(me['name'])}, home">{e(first_name(me).lower())}<i aria-hidden="true"></i></a>
<button class="menu__find" type="button" data-find aria-label="Search" aria-haspopup="dialog">{GLASS}</button>
<button class="menu__toggle" type="button" aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
<div class="menu__links">{links}</div>
</nav>
<div class="chips">
<button class="chip chip--find" type="button" data-find aria-haspopup="dialog">{GLASS}Search<kbd data-mod>⌘K</kbd></button>
<span class="chip chip--clock" data-clock="{e(me['zone'])}" aria-label="Local time in {e(me['place'])}"></span>
{status_chip(me)}
{mail_chip(me)}
</div>
</header>
"""


PRIVACY = (
    "This site sets no cookies, keeps nothing on your device and runs no analytics. Its host, GitHub Pages, "
    "logs visitor IP addresses for security. The contact page writes your message into your own mail app: "
    "the page itself sends nothing. A project's Live tab loads that project inside this site: some projects "
    "then keep their own data on your device, as they do when opened on their own."
)


def foot(site):
    me, notes = site["me"], site["notes"]
    return f"""<footer class="foot">
<div class="foot__chips">{status_chip(me)}{mail_chip(me)}</div>
<p class="foot__copy">© {e(notes[0][1][:4])} {e(me['name'])}</p>
<ul class="foot__links">
<li><a href="{e(me['github'])}" target="_blank" rel="noopener">GitHub</a></li>
<li><a href="mailto:{e(me['email'])}">Email</a></li>
<li><button type="button" data-notes aria-haspopup="dialog">Site notes</button></li>
</ul>
<noscript><p class="foot__copy">Privacy notice: {e(PRIVACY)}</p></noscript>
</footer>
"""


def notes_dialog(site):
    notes = site["notes"]

    def lines(n):
        return "<ul>" + "".join(f"<li>{e(line)}</li>" for line in n[2]) + "</ul>"

    older = "".join(f"<h3>Version {e(n[0])} · {e(n[1])}</h3>{lines(n)}" for n in notes[1:])
    older = f"<details><summary>Earlier versions</summary>{older}</details>" if older else ""
    return f"""<dialog id="notes" aria-labelledby="notes-h">
<h2 id="notes-h">Site notes</h2>
<h3>What is new · version {e(notes[0][0])} · {e(notes[0][1])}</h3>
{lines(notes[0])}
{older}
<h3 id="privacy">Privacy notice</h3>
<p>{e(PRIVACY)}</p>
<h3>Credits</h3>
<p>Font: Inter Tight, under the <a href="/assets/fonts/OFL.txt">SIL Open Font License</a>.</p>
<form method="dialog"><button class="chip chip--ink">Close</button></form>
</dialog>
"""


def find_dialog(site):
    """The search window. It stays shut without the script, which fills it from site.json on its first use."""
    return f"""<dialog id="find" class="find" aria-label="Search this site" data-src="/site.json?v={site['version']}">
<div class="find__top">{GLASS}<span class="find__tool" hidden></span><input type="text" role="combobox" aria-expanded="true" aria-controls="find-list" aria-autocomplete="list" aria-label="Search projects, tools and pages" placeholder="Search projects, tools and pages" autocomplete="off" spellcheck="false" autofocus><kbd>esc</kbd></div>
<div class="find__mid"><ul class="find__list" id="find-list" role="listbox" aria-label="Results"></ul><div class="find__side" aria-hidden="true"></div></div>
<p class="find__foot"><span><kbd>↑</kbd><kbd>↓</kbd>move</span><span><kbd>↵</kbd>open</span><span><kbd data-mod>⌘</kbd><kbd>↵</kbd>open it live</span><span class="find__said" role="status"></span></p>
</dialog>
"""


def shell(site, key, title, desc, path, image, body):
    return (
        top(site, title, desc, path, image)
        + f'<div class="page page--{key}" data-title="{e(title)}">\n'
        + bar(site, key)
        + body
        + foot(site)
        + "</div>\n</div>\n"
        + notes_dialog(site)
        + find_dialog(site)
        + f'<template id="folder-art">{FOLDER}</template>\n'          # what a closed window turns into
        + f'<script src="/assets/site.js?v={site["version"]}" defer></script>\n</body>\n</html>\n'
    )


# ---------- pages ----------

def desk_items(site):
    """What sits on the home page, in order: the projects marked "home", and one folder per series,
    standing where the first film of that series is listed."""
    out, seen = [], set()
    for p in site["projects"]:
        sid = p.get("series")
        if sid and sid not in seen:
            seen.add(sid)
            out.append(next(s for s in site["series"] if s["id"] == sid))
        elif p.get("home"):
            out.append(p)
    return out


def home(site):
    me, ps = site["me"], site["projects"]
    files = windows = ""
    for n, thing in enumerate(desk_items(site)):
        (x, y), (mx, my) = LAYOUTS["d"][0][n], LAYOUTS["m"][0][n]
        spot = f'style="--x:{x}px;--y:{y}px;--mx:{mx}px;--my:{my}px;--r:{12 if n % 2 else -12}deg"'
        if "slug" in thing:
            files += (
                f'<a class="item" href="/work/{e(thing["slug"])}/"{peek(thing)} {spot}>'
                f'<span class="item__tile">{ico(thing)}</span>'
                f'<span class="item__name">{e(thing.get("short", thing["title"]))}</span>'
                f'<span class="sr">: open the page of this project</span></a>\n'
            )
            continue
        inside, size = films(site, thing["id"]), f'{len(films(site, thing["id"]))} {thing["unit"]}'
        files += (
            f'<a class="item item--folder" href="/work/#series-{e(thing["id"])}" data-folder="{e(thing["id"])}" {spot}>'
            f'<span class="item__tile">{FOLDER}</span><span class="item__name">{e(thing["title"])}</span>'
            f'<span class="item__count">{e(size)}</span><span class="sr">: open this folder</span></a>\n'
        )
        tiles = "".join(
            f'<a class="item" href="/work/{e(p["slug"])}/"{peek(p)}><span class="item__tile">{ico(p)}</span>'
            f'<span class="item__name">{e(p.get("series_name", p["title"]))}</span></a>'
            for p in inside
        )
        windows += f"""<section class="fwin" data-folder="{e(thing['id'])}" aria-labelledby="fwin-{e(thing['id'])}" hidden>
<h2 class="fwin__bar" id="fwin-{e(thing['id'])}">{e(thing['title'])}<button class="fwin__close" type="button" aria-label="Close the folder"><i></i></button></h2>
<div class="fwin__in">{tiles}</div>
<p class="fwin__foot">{e(size)}<span></span></p>
</section>
"""
    role = me["role"][0].lower() + me["role"][1:]
    body = f"""<main id="main" tabindex="-1">
<h1 class="sr">{e(me['name'])}, {e(role)} based in {e(me['place'])}</h1>
<div class="desk" data-layouts="{e(json.dumps(LAYOUTS, separators=(',', ':')))}"><div class="desk__mid">
<nav class="files" aria-label="Selected projects">
{files}</nav>
<div class="me">
<div class="say" aria-live="polite"><p class="say__box"><span class="say__text" data-done="{e(me['greeting'])}">{e(me['greeting'])}</span></p><svg class="say__tail" viewBox="0 0 20 12" aria-hidden="true"><path d="M1 0h18l-7.8 10.6a1.5 1.5 0 0 1-2.4 0Z"/></svg></div>
{face(me)}
<div class="me__line-wrap"><p class="me__line">Hello, my name is {e(first_name(me))}.<span class="brk-m"></span> I am a<br> {e(role)}<span class="brk-m"></span> based in {e(me['place'])}.</p></div>
<button class="chip chip--ink tour-go" type="button" data-tour>{PLAY}One-minute tour</button>
</div>
</div>
{windows}</div>
{TOUR.format(stops=e(json.dumps(site["tour"], ensure_ascii=False, separators=(",", ":"))), bars="<i><b></b></i>" * len(site["tour"]))}</main>
"""
    return shell(site, "home", f"{me['name']}, {role}", me["intro"], "/", pic(ps[0])["file"], body)


FOLDER = (
    '<svg class="folder" viewBox="0 0 70 58" aria-hidden="true"><path fill="#6ea4ee" d="M4 9a6 6 0 0 1 6-6h14.5a6 6 0 0 1 '
    '4.6 2.2l2.3 2.7H60a6 6 0 0 1 6 6V20H4Z"/><rect x="4" y="13" width="62" height="42" rx="6" fill="#8fbcf6"/>'
    '<rect x="4" y="13" width="62" height="42" rx="6" fill="url(#folder-shade)"/><defs><linearGradient id="folder-shade" '
    'x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#2a6fd6" '
    'stop-opacity=".22"/></linearGradient></defs></svg>'
)


def about(site):
    me, ps = site["me"], site["projects"]
    left = right = ""
    for n, w in enumerate(me["work"]):
        row = f'<li class="role"><span>{e(w["what"])}</span><span>{e(w["where"])}</span></li>'
        if n % 2:
            right += row
        else:
            left += row
    half = (len(me["stack"]) + 1) // 2
    tool = lambda names: "".join(f"<li>{e(t)}</li>" for t in names)
    body = f"""<main id="main" tabindex="-1">
<div class="story">
<div class="story__flow">
{face(me, " story__head")}
<h1 class="story__lead">{e(me['hello'])}</h1>
<button class="chip chip--ink story__more" type="button">Scroll{DOWN}</button>
<section class="roles" aria-labelledby="roles-h">
<h2 class="label" id="roles-h">What I work on</h2>
<div class="roles__cols">
<ul class="roles__col roles__col--l">{left}</ul>
<ul class="roles__col roles__col--r">{right}</ul>
</div>
</section>
<section class="tools" aria-labelledby="tools-h">
<h2 class="label" id="tools-h">My tools</h2>
<div class="tools__box"><ul>{tool(me['stack'][:half])}</ul><ul>{tool(me['stack'][half:])}</ul></div>
</section>
</div>
<div class="rest"><a class="item" href="/work/"><span class="item__tile">{FOLDER}</span><span class="item__name">See my work</span></a></div>
</div>
</main>
"""
    return shell(site, "about", f"About · {me['name']}", me["hello"], "/about/", pic(ps[0])["file"], body)


def lede(text):
    """A two-tone line: the first sentence dark, the rest grey."""
    lead, _, rest = text.partition(". ")
    return f'<b>{e(lead)}.</b> <span>{e(rest)}</span>' if rest else f"<b>{e(text)}</b>"


def works(site):
    me, ps, rest = site["me"], site["projects"], site["others"]
    panes = "".join(
        f"""<section class="pane" id="series-{e(s['id'])}" aria-labelledby="pane-{e(s['id'])}">
<h2 class="pane__bar" id="pane-{e(s['id'])}">{LIGHTS}{e(s['title'])} <span>· {len(films(site, s['id']))} {e(s['unit'])}</span></h2>
<div class="pane__in">
{"".join(piece(p, short=True) for p in films(site, s['id']))}</div>
</section>
"""
        for s in site["series"]
    )
    loose = [p for p in ps if not p.get("series")]
    body = f"""<main id="main" tabindex="-1">
<h1 class="lede">{lede(me['intro'])}</h1>
{panes}<div class="sec"><h2>{e(rest['title'])}</h2><span class="sec__n">{len(loose)} projects</span><span>{e(rest['note'])}</span></div>
<div class="shelf">
{"".join(piece(p) for p in loose)}</div>
</main>
"""
    return shell(site, "work", f"Work · {me['name']}", me["intro"], "/work/", pic(ps[0])["file"], body)


def figure(s, lazy=True):
    return f'<figure>{img(s, lazy)}<figcaption>{e(s["cap"])}</figcaption></figure>'


def project(site, i):
    me, ps = site["me"], site["projects"]
    p = ps[i]
    wide = [s for s in p.get("shots", []) if not s.get("tall")]
    tall = [s for s in p.get("shots", []) if s.get("tall")]

    facts = [("Kind", p["kind"]), ("Started", p["started"]), ("Languages", ", ".join(p["languages"])), ("Built with", ", ".join(p["stack"]))]
    facts = "".join(f"<li><span>{e(k)}:</span>{e(v)}</li>" for k, v in facts if v)
    note = f'<p class="sheet__note">{e(p["note"])}</p>' if p.get("note") else ""
    first = f'<div class="shots">{figure(wide[0], lazy=False)}</div>' if wide else ""
    parts = [("overview", "Overview", f"""<div class="sheet__intro">
<div class="sheet__title"><span class="tag"><small>1</small>Overview</span><h2>{e(p['one_liner'])}</h2></div>
<p>{e(p['summary'])}</p>
{note}
<ul class="facts">{facts}</ul>
</div>
{first}""")]

    marks = "".join(f"<li>{e(h)}</li>" for h in p["highlights"])
    pair = "".join(figure(s) for s in wide[1:3])
    pair = f'<div class="shots"><div class="shots__row">{pair}</div></div>' if pair else ""
    parts.append(("highlights", "Highlights", f"""<div class="sheet__row">
<div class="sheet__title"><span class="tag"><small>2</small>Highlights</span><h3>What is worth a look.</h3></div>
<ul class="sheet__copy">{marks}</ul>
</div>
{pair}"""))

    rest = "".join(f'<div class="shots">{figure(s)}</div>' for s in wide[3:])
    phones = f'<div class="shots phones">{"".join(figure(s) for s in tall)}</div>' if tall else ""
    by = p.get("photos")
    by = (f'<p class="shots__by">Photographs in these pictures: {e(", ".join(by["by"]))}. Each one\'s source is linked in '
          f'<a href="{e(by["list"])}" target="_blank" rel="noopener">the film\'s own credits</a>.</p>') if by else ""
    if rest or phones:
        parts.append(("screens", "Screens", f"""<div class="sheet__row">
<div class="sheet__title"><span class="tag"><small>3</small>Screens</span><h3>A closer look.</h3></div>
</div>
{phones}{rest}{by}"""))

    tabs = "".join(
        f'<a class="win__tab{on}" href="#s-{key}" data-go="s-{key}">{ico(p)}<span>{label}</span></a>'
        for on, (key, label, _) in zip([' is-on" aria-current="true'] + [""] * 2, parts)
    )
    sections = "".join(f'<section id="s-{key}" data-key="{key}">\n{html}\n</section>\n' for key, _, html in parts)
    address = f"{BASE.removeprefix('https://')}/work/{p['slug']}"

    # A project that runs on this site gets a fourth tab, Live. As written here it is a plain link to the project.
    # The script turns it into the project itself, running inside the window. Another site may refuse to be framed,
    # so a project that runs elsewhere keeps its three tabs.
    live = live_links(p)[:1]
    try_it = tools = stage = ""
    if live:
        there = e(live[0]["url"])
        tabs += f'<a class="win__tab win__tab--live" href="{there}" target="_blank" rel="noopener" data-live><i class="win__dot" aria-hidden="true"></i><span>Live</span></a>'
        try_it = '<button class="chip chip--pick" type="button" data-live>Try it here</button>'
        tools = (
            '<span class="win__tools" hidden>'
            '<button type="button" data-size="desk" aria-pressed="true" aria-label="Desktop size"><svg viewBox="0 0 18 18" aria-hidden="true"><rect x="2" y="3" width="14" height="9.5" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M6.5 15.5h5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg></button>'
            '<button type="button" data-size="phone" aria-pressed="false" aria-label="Phone size"><svg viewBox="0 0 18 18" aria-hidden="true"><rect x="5.5" y="2" width="7" height="14" rx="1.8" fill="none" stroke="currentColor" stroke-width="1.4"/></svg></button>'
            f'<a href="{there}" target="_blank" rel="noopener" aria-label="Open it in a new tab: {e(p["title"])}">{ARROW}</a></span>'
        )
        stage = '<div class="win__live" hidden><div class="win__screen"></div></div>\n'

    links = "".join(
        f'<a class="chip chip--ink" href="{e(l["url"])}" target="_blank" rel="noopener">{flip(l["label"])}{ARROW}</a>'
        for l in p.get("links", [])
    )
    place, more_title, pool = "", "More work", [x for x in ps if not x.get("series")]
    if p.get("series"):
        series, pool = next(s for s in site["series"] if s["id"] == p["series"]), films(site, p["series"])
        place = f'<a class="chip chip--quiet" href="/work/#series-{e(series["id"])}">{e(series["title"])} · {pool.index(p) + 1} of {len(pool)}</a>'
        more_title = f"More in {series['title']}"
    at = pool.index(p)
    more = "".join(piece(pool[(at + k) % len(pool)]) for k in (1, 2, 3))
    body = f"""<main id="main" tabindex="-1">
<div class="case-head">
<h1>{e(p['title'])}</h1>
<div class="case-head__row">{place}<span class="chip chip--quiet">{e(p['kind'])}</span>{try_it}{links}</div>
</div>
<div class="win-track"><div class="win">
<div class="win__top">
<nav class="win__tabs" aria-label="Parts of this page">{LIGHTS}{tabs}</nav>
<div class="win__addr"><span class="win__arrows" aria-hidden="true"><svg viewBox="0 0 14 14"><path d="M8.5 2.5 4 7l4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg><svg viewBox="0 0 14 14"><path d="M5.5 2.5 10 7l-4.5 4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" opacity=".45"/></svg></span><span class="win__url" data-base="{e(address)}"><svg viewBox="0 0 10 12" aria-hidden="true"><rect x="1" y="5" width="8" height="6.4" rx="1.6" fill="currentColor"/><path d="M2.8 5V3.6a2.2 2.2 0 0 1 4.4 0V5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg><span>{e(address)}</span></span>{tools}</div>
</div>
<div class="win__body"><div class="sheet">
{sections}</div></div>
{stage}</div></div>
<section class="more" aria-label="{e(more_title)}">
<div class="more__bar">{LIGHTS}{e(more_title)}</div>
<div class="more__in">
{more}</div>
</section>
</main>
"""
    image = (pic(p) or pic(ps[0]))["file"]
    return shell(site, "case", f"{p['title']} · {me['name']}", p["one_liner"], f"/work/{p['slug']}/", image, body)


def contact(site):
    me, ps = site["me"], site["projects"]
    name = first_name(me)
    body = f"""<main id="main" tabindex="-1">
<div class="reach">
<h1 class="lede"><b>Get in touch.</b> <span>A project, a question, or just hello.</span></h1>
<section class="chat" aria-label="Write to {e(name)}" data-mail="{e(me['email'])}" data-name="{e(name)}">
<div class="chat__top">{face(me, "", alt=False)}<p class="chat__who">{e(name)}</p></div>
<div class="chat__log" tabindex="0">
<p class="chat__time"><b>Today</b> <span data-now></span></p>
<div class="chat__group"><p class="msg">Hey there!</p><p class="msg">Write your message below and press send.</p><p class="msg">It opens in your own mail app, addressed to me.</p></div>
</div>
<form class="chat__form" action="mailto:{e(me['email'])}" method="post" enctype="text/plain">
<label class="sr" for="chat-text">Your message</label>
<div class="chat__field"><textarea id="chat-text" name="message" rows="1" placeholder="Message"></textarea><button class="chat__send" type="submit" aria-label="Send">{UP}</button></div>
</form>
</section>
</div>
</main>
"""
    return shell(site, "contact", f"Contact · {me['name']}", f"Write to {me['name']}.", "/contact/", pic(ps[0])["file"], body)


def not_found(site):
    me = site["me"]
    body = f"""<main id="main" tabindex="-1">
<div class="lost">
<p class="lost__code">404</p>
<h1>This page does not exist.</h1>
<a class="chip chip--ink" href="/">{flip("Go to the home page")}{ARROW}</a>
</div>
</main>
"""
    return shell(site, "lost", f"Page not found · {me['name']}", "This page does not exist.", "/404.html", pic(site["projects"][0])["file"], body)


def pages(site):
    out = {
        "index.html": home(site),
        "about/index.html": about(site),
        "work/index.html": works(site),
        "contact/index.html": contact(site),
        "404.html": not_found(site),
    }
    for i, p in enumerate(site["projects"]):
        out[f"work/{p['slug']}/index.html"] = project(site, i)
    return out


# ---------- rules ----------

# Words that must never reach a public page: local paths, work ticket numbers.
BANNED = [r"/Users/", r"\b(?:CV|VFM|SE|TAL)-I\d+", r"localhost", r"\bTODO\b"]


def clash(boxes, w, h):
    """True if two icon boxes of one layout overlap."""
    return any(
        abs(ax - bx) < w and abs(ay - by) < h for n, (ax, ay) in enumerate(boxes) for bx, by in boxes[n + 1:]
    )


def check(site):
    """The rules the content has to keep. Returns a list of problems."""
    bad = []
    notes = site["notes"]
    if notes[0][0] != site["version"]:
        bad.append(f"newest note is {notes[0][0]}, version is {site['version']}")
    vers = [tuple(map(int, n[0].split("."))) for n in notes]
    if vers != sorted(set(vers), reverse=True):
        bad.append("notes are not newest first, or a version repeats")
    slugs = [p["slug"] for p in site["projects"]]
    if len(slugs) != len(set(slugs)):
        bad.append("a project slug repeats")
    for p in site["projects"]:
        who = p["slug"]
        if not re.fullmatch(r"[a-z0-9-]+", who):
            bad.append(f"{who}: slug must be lower case letters, digits and dashes")
        if not 3 <= len(p["highlights"]) <= 5:
            bad.append(f"{who}: needs 3 to 5 highlights")
        if not 1 <= len(p["icon"]["text"]) <= 2:
            bad.append(f"{who}: the icon takes one or two letters")
        for l in p.get("links", []):
            if not l["url"].startswith("https://"):
                bad.append(f"{who}: link is not https: {l['url']}")
        if "photos" in p and not (p["photos"].get("by") and str(p["photos"].get("list", "")).startswith("https://")):
            bad.append(f"{who}: photos needs the photographers and an https link to the list of sources")
        for s in p.get("shots", []) + ([p["card"]] if p.get("card") else []):
            if not (ROOT / "assets/shots" / s["file"]).is_file():
                bad.append(f"{who}: missing picture {s['file']}")
            if not s.get("alt") or not (s.get("cap") or s is p.get("card")):
                bad.append(f"{who}: picture {s['file']} needs alt text and a caption")
    known = [s["id"] for s in site["series"]]
    for p in site["projects"]:
        if p.get("series") and p["series"] not in known:
            bad.append(f"{p['slug']}: no series is called {p['series']}")
        if p.get("series") and p.get("home"):
            bad.append(f"{p['slug']}: a film of a series is not marked \"home\": its folder stands on the home page")
    for sid in known:
        if len(films(site, sid)) < 3:
            bad.append(f"series {sid}: needs at least 3 films, for the row under each film's page")
    if len([p for p in site["projects"] if not p.get("series")]) < 4:
        bad.append("fewer than 4 projects outside the series: the row under a project's page needs 3 others")
    on_home = len(desk_items(site))
    if on_home != HOME_ICONS:
        bad.append(f"{on_home} icons and folders on the home page: it is laid out for exactly {HOME_ICONS}")
    for key, (w, h) in {"d": (150, 110), "m": (58, 88)}.items():
        for n, boxes in enumerate(LAYOUTS[key]):
            if len(boxes) != HOME_ICONS or clash(boxes, w, h):
                bad.append(f"home layout {key}{n}: needs {HOME_ICONS} icons that do not overlap")
    if not pic(site["projects"][0]):
        bad.append("the first project needs a picture: it is the share image")
    # the tour: every stop is the head ("me"), the contact button ("contact"), or something that stands on the home page
    desk = [t.get("slug", t.get("id")) for t in desk_items(site)]
    for stop in site["tour"]:
        if not stop.get("say"):
            bad.append(f"tour: the stop at {stop['at']} has nothing to say")
        if stop["at"] in ("me", "contact"):
            continue
        if stop["at"] not in desk:
            bad.append(f"tour: nothing on the home page is called {stop['at']}")
        elif any(boxes[desk.index(stop["at"])][1] > 60 for boxes in LAYOUTS["d"] if len(boxes) == HOME_ICONS):
            bad.append(f"tour: {stop['at']} stands in the bottom row of a home layout, where the tour's caption would cover it")
    text = json.dumps(site, ensure_ascii=False)
    for pat in BANNED:
        hit = re.search(pat, text)
        if hit:
            bad.append(f"banned text in site.json: {hit.group(0)}")
    return bad


def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    bad = check(site)
    out = {} if bad else pages(site)
    if "--check" in sys.argv:
        for path, html in out.items():
            f = ROOT / path
            if not f.is_file() or f.read_text(encoding="utf-8") != html:
                bad.append(f"{path} is stale: run python3 build.py")
    if bad:
        sys.exit("\n".join(["Not built:"] + bad))
    if "--check" in sys.argv:
        print(f"ok: {len(out)} pages match site.json")
        return
    for path, html in out.items():
        f = ROOT / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
    print(f"built {len(out)} pages")


if __name__ == "__main__":
    main()
