#!/usr/bin/env python3
"""Builds the site from site.json. Standard library only.

    python3 build.py           write index.html, 404.html and work/<slug>/index.html
    python3 build.py --check   fail if the content breaks a rule or the pages on disk are stale
"""
import json
import re
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://ibrahimfneich.github.io"


def head(title, desc, path, image):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}/assets/shots/{e(image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/Manrope.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<div class="wrap">
"""


def nav(me):
    return f"""<nav class="nav" aria-label="Main">
<a class="me" href="/">{e(me['name'])}</a>
<ul>
<li><a href="/#work">Work</a></li>
<li><a href="/#about">About</a></li>
<li><a href="/#contact">Contact</a></li>
<li><a class="go" href="{e(me['github'])}">GitHub</a></li>
</ul>
</nav>
"""


def foot(site):
    ver, notes = site["version"], site["notes"]

    def note(n):
        return "<ul>" + "".join(f"<li>{e(line)}</li>" for line in n[2]) + "</ul>"

    older = "".join(f"<h3>Version {e(n[0])} · {e(n[1])}</h3>{note(n)}" for n in notes[1:])
    older = f"<details><summary>Earlier versions</summary>{older}</details>" if older else ""
    return f"""<footer class="foot">
<div>
<p>© {e(notes[0][1][:4])} {e(site['me']['name'])}</p>
<p id="privacy">Privacy notice: this site sets no cookies, keeps nothing on your device and runs no analytics. Its host, GitHub Pages, logs visitor IP addresses for security.</p>
<p>Font: Manrope, under the <a href="/assets/fonts/OFL.txt">SIL Open Font License</a>.</p>
</div>
<button type="button" id="ver" aria-haspopup="dialog">Version {e(ver)} · What is new</button>
</footer>
</div>
<dialog id="news" aria-labelledby="news-h">
<h2 id="news-h">What is new</h2>
<h3>Version {e(notes[0][0])} · {e(notes[0][1])}</h3>
{note(notes[0])}
{older}
<form method="dialog"><button class="btn solid">Close</button></form>
</dialog>
<script>
document.getElementById('ver').addEventListener('click', function () {{
  document.getElementById('news').showModal();
}});
</script>
</body>
</html>
"""


def live_links(p):
    return [l for l in p.get("links", []) if l["url"].startswith(BASE)]


def pic(p):
    """The picture a project shows on the home page and when its link is shared."""
    return p.get("card") or (p["shots"][0] if p.get("shots") else None)


def img(s):
    return (
        f'<img src="/assets/shots/{e(s["file"])}" alt="{e(s["alt"])}" loading="lazy" '
        f'width="{s["w"]}" height="{s["h"]}">'
    )


AREA = {"big": 4, "wide": 2, None: 1}


def card(p):
    size = p.get("size")
    cls = f" {size}" if size else ""
    cap = f'<div class="cap"><b>{e(p["title"])}</b><span>{e(p["kind"])}</span></div>'
    if not pic(p):
        return (
            f'<a class="card text{cls}" href="/work/{e(p["slug"])}/">'
            f'<p>{e(p["one_liner"])}</p>{cap}</a>\n'
        )
    return f'<a class="card{cls}" href="/work/{e(p["slug"])}/"><span class="pic">{img(pic(p))}</span>{cap}</a>\n'


def home(site):
    me, ps = site["me"], site["projects"]
    live = sum(len(live_links(p)) for p in ps)
    cards = "".join(card(p) for p in ps)
    about = "".join(f'<p class="lead">{e(t)}</p>' for t in me["about"])
    job = "".join(f"<li><b>{e(j['name'])}</b><span>{e(j['text'])}</span></li>" for j in me["job"]["systems"])
    stack = "".join(f"<li>{e(s)}</li>" for s in me["stack"])
    return (
        head(f"{me['name']}, {me['role'].lower()}", me["intro"], "/", pic(ps[0])["file"])
        + nav(me)
        + f"""<main id="main">
<div class="grid">
<div class="tile green s2 r2">
<div class="label">{e(me['role'])} · {e(me['place'])}</div>
<div>
<h1>{e(me['name'])}</h1>
<p style="margin-top:12px">{e(me['intro'])}</p>
</div>
<div class="btns">
<a class="btn white" href="#work">See the work</a>
<a class="btn line" href="mailto:{e(me['email'])}">Email me</a>
</div>
</div>
<div class="tile half"><div class="big-n">{e(me['years'])}</div><div class="small push">years in card payments</div></div>
<div class="tile orange half"><div class="big-n">{live}</div><div class="small push">sites and apps live</div></div>
<div class="tile s2">
<div class="label">Day job</div>
<p class="lead"><b>{e(me['job']['company'])}.</b> {e(me['job']['line'])}</p>
</div>
</div>

<div class="sec" id="work"><h2>Work</h2><span class="small">{len(ps)} projects, each with its own page</span></div>
<div class="grid work">
{cards}</div>

<div class="sec" id="about"><h2>About</h2><span class="small">{e(me['job']['company'])}, {e(me['job']['since'])} to now</span></div>
<div class="grid">
<div class="tile s2">
<div class="label">Me</div>
{about}
</div>
<div class="tile s2 r2">
<div class="label">What I own at work</div>
<ul class="rows">{job}</ul>
</div>
<div class="tile s2">
<div class="label">Tools I work with</div>
<ul class="chips">{stack}</ul>
</div>
<div class="tile dark s4" id="contact">
<div class="label">Contact</div>
<h2>Want to talk about a project?</h2>
<div class="btns push">
<a class="btn peach" href="mailto:{e(me['email'])}">{e(me['email'])}</a>
<a class="btn dimline" href="{e(me['github'])}">GitHub</a>
</div>
</div>
</div>
</main>
"""
        + foot(site)
    )


def project(site, i):
    ps = site["projects"]
    p, nxt = ps[i], ps[(i + 1) % len(ps)]
    links = "".join(
        f'<a class="btn {"white" if n == 0 else "line"}" href="{e(l["url"])}">{e(l["label"])}</a>'
        for n, l in enumerate(p.get("links", []))
    )
    links = f'<div class="btns" style="margin-top:8px">{links}</div>' if links else ""
    marks = "".join(f"<li>{e(h)}</li>" for h in p["highlights"])
    stack = "".join(f"<li>{e(s)}</li>" for s in p["stack"])
    facts = [("Kind", p["kind"]), ("Started", p["started"]), ("Languages", ", ".join(p["languages"]))]
    facts = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in facts if v)
    wide = [x for x in p.get("shots", []) if not x.get("tall")]
    tall = [x for x in p.get("shots", []) if x.get("tall")]
    shots = ""
    for n, x in enumerate(wide):
        # An odd number of wide pictures: the first one takes the whole row.
        cls = "s4" if n == 0 and len(wide) % 2 else "s2"
        shots += f'<figure class="shot {cls}">{img(x)}<figcaption>{e(x["cap"])}</figcaption></figure>\n'
    strip = "".join(f'<figure>{img(x)}<figcaption>{e(x["cap"])}</figcaption></figure>' for x in tall)
    facts_tile = f"""<div class="tile">
<div class="label">Facts</div>
<dl class="facts">{facts}</dl>
<ul class="chips push">{stack}</ul>
</div>"""
    next_card = f"""<a class="card text next" href="/work/{e(nxt['slug'])}/">
<div class="label">Next project</div>
<div class="cap"><b>{e(nxt['title'])} →</b></div>
</a>"""
    if len(tall) == 1:
        tail = f'<div class="phones s2">{strip}</div>\n<div class="stack s2">{facts_tile}{next_card}</div>\n'
    else:
        tail = (f'<div class="phones s4">{strip}</div>\n' if tall else "") + (
            f'<div class="stack s2">{facts_tile}</div>\n<div class="stack s2">{next_card}</div>\n'
        )
    note = f'<p class="note">{e(p["note"])}</p>' if p.get("note") else ""
    image = (pic(p) or pic(ps[0]))["file"]
    return (
        head(f"{p['title']} · {site['me']['name']}", p["one_liner"], f"/work/{p['slug']}/", image)
        + nav(site["me"])
        + f"""<main id="main">
<a class="crumb" href="/#work">← All work</a>
<div class="grid">
<div class="tile green s4">
<div class="label">{e(p['kind'])}</div>
<div>
<h1>{e(p['title'])}</h1>
<p style="margin-top:12px; max-width: 720px">{e(p['one_liner'])}</p>
{note}
</div>
{links}
</div>
<div class="tile s2">
<div class="label">What it is</div>
<p class="lead">{e(p['summary'])}</p>
</div>
<div class="tile s2">
<div class="label">Worth a look</div>
<ul class="ticks">{marks}</ul>
</div>
{shots}{tail}</div>
</main>
"""
        + foot(site)
    )


def not_found(site):
    me = site["me"]
    return (
        head(f"Page not found · {me['name']}", "This page does not exist.", "/404.html", pic(site["projects"][0])["file"])
        + nav(me)
        + """<main id="main"><div class="grid"><div class="tile green s4">
<div class="label">404</div><h1>This page does not exist.</h1>
<div class="btns"><a class="btn white" href="/">Go to the home page</a></div>
</div></div></main>
"""
        + foot(site)
    )


def pages(site):
    out = {"index.html": home(site), "404.html": not_found(site)}
    for i, p in enumerate(site["projects"]):
        out[f"work/{p['slug']}/index.html"] = project(site, i)
    return out


# Words that must never reach a public page: local paths, work ticket numbers.
BANNED = [r"/Users/", r"\b(?:CV|VFM|SE|TAL)-I\d+", r"localhost", r"\bTODO\b"]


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
        for l in p.get("links", []):
            if not l["url"].startswith("https://"):
                bad.append(f"{who}: link is not https: {l['url']}")
        for s in p.get("shots", []) + ([p["card"]] if p.get("card") else []):
            if not (ROOT / "assets/shots" / s["file"]).is_file():
                bad.append(f"{who}: missing picture {s['file']}")
            if not s.get("alt") or not (s.get("cap") or s is p.get("card")):
                bad.append(f"{who}: picture {s['file']} needs alt text and a caption")
    if sum(AREA[p.get("size")] for p in site["projects"]) % 4:
        bad.append("the home grid has a hole: card sizes must add up to full rows of 4")
    if not pic(site["projects"][0]):
        bad.append("the first project needs a picture: it is the share image")
    text = json.dumps(site, ensure_ascii=False)
    for pat in BANNED:
        hit = re.search(pat, text)
        if hit:
            bad.append(f"banned text in site.json: {hit.group(0)}")
    return bad


def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    bad = check(site)
    out = pages(site)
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
