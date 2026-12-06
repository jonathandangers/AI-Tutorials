#!/usr/bin/env python3
"""Assemble the site.

Edit page bodies in src/ (plain HTML fragments, no <head> or nav),
then run:  python3 build.py
Built pages are written next to this file (index.html, core/, topics/,
examples/) so GitHub Pages can serve the repo root as-is.

In a fragment:
  {{pre}}          -> relative path back to the site root
  {{icon:name}}    -> inline line icon from ICONS below
  {{num}}          -> this page's core module number, such as 03
  {{num:core/x.html}} -> the module number of another core page
Everything up to the <!-- /head --> marker becomes the page's header
band. Without a marker, the band ends after the first <h1> (and a
<p class="lede"> directly after it, if there is one).

To add a page: create src/<path>.html and add one line to PAGES below.
Each page's one-line description (search results and link previews) is read
from its card on the home page, so the two always match. When a page's content
changes, set its month in UPDATED.
To retire a page: remove it from PAGES and add its old path to REDIRECTS,
so existing links (including the Resident AI Elective site) keep working.

The Resident AI Elective repo imports this file and assets/site.css at
build time. Keep ICONS, icon(), and the shared CSS classes intact.
"""
import hashlib
import html as htmllib
import re
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"

SITE_NAME = "Practical AI Workflows"
# Public address of the site. Link previews need a full address for the page and its image.
SITE_URL = "https://jonathandangers.github.io/AI-Tutorials"
ELECTIVE_URL = "https://ai-elective.jonathan-dangers.workers.dev"
# Cloudflare Web Analytics: paste the site token from Cloudflare (Analytics & Logs > Web Analytics).
# Empty means no analytics script is added.
CF_ANALYTICS_TOKEN = ""
AUTHOR = "Jonathan Dangers, MD"
# A form address or a mailto: link. Adds "Send feedback" to every footer. Empty means no link.
FEEDBACK_URL = ""

# (path, page title, nav label, group, tag, icon)
# group None = home. tag: "" | "hidden" (built, but left out of the nav and pager)
PAGES = [
    ("index.html", SITE_NAME, "Home", None, "", "compass"),

    ("core/start-here.html", "Start here", "Start here", "core", "", "compass"),
    ("core/ways-to-use.html", "Ways to use an LLM", "Ways to use an LLM", "core", "", "grid"),
    ("core/context.html", "Giving the model context", "Giving context", "core", "", "layers"),
    ("core/iteration.html", "Iterate and verify", "Iterate and verify", "core", "", "loop"),
    ("core/quality.html", "Quality, slop, and when to skip AI", "Quality and when to skip AI", "core", "", "sieve"),
    ("core/project-workflow.html", "Running larger projects", "Larger projects", "core", "", "flow"),

    ("core/models.html", "Models, reasoning, and usage", "Models and usage", "deeper", "", "gauge"),
    ("core/connectors.html", "Connectors", "Connectors", "deeper", "", "plug"),
    ("core/going-deeper.html", "Skills, scheduled tasks, and file agents", "Skills and agents", "deeper", "", "blocks"),

    ("topics/clinical.html", "Clinical questions and patient communication", "Clinical and patient use", "topics", "", "pulse"),
    ("topics/teaching.html", "Teaching", "Teaching", "topics", "hidden", "book"),
    ("topics/learning.html", "Your own learning", "Your own learning", "topics", "hidden", "route"),
    ("topics/research.html", "Research", "Research", "topics", "hidden", "flask"),

    ("examples/meeting-summary.html", "Meeting summary", "Meeting summary", "examples", "", "chat"),
    ("examples/research-workshop.html", "Research groups project home", "Research groups", "examples", "", "folder"),
    ("examples/consensus-search.html", "Evidence search with Consensus", "Evidence search", "examples", "", "search"),
    ("examples/pubmed-scout.html", "PubMed scout", "PubMed scout", "examples", "", "calendar"),
    ("examples/journal-digest.html", "Journal email digest", "Journal digest", "examples", "", "mail"),
]

# Retired paths -> where they point now. Each gets a small redirect page.
REDIRECTS = {
    "core/project-memory.html": "core/project-workflow.html",
    "topics/when-not-to-use.html": "core/quality.html",
    "topics/operations.html": "core/project-workflow.html",
    "examples/exercise-tracker.html": "examples/consensus-search.html",
    "examples/newsletter-digest.html": "examples/journal-digest.html",
}

# Month each page's content last changed, shown in its footer. Set it when you revise a page.
UPDATED = {
    "core/start-here.html": "2026-11",
    "core/ways-to-use.html": "2026-11",
    "core/context.html": "2026-11",
    "core/iteration.html": "2026-11",
    "core/quality.html": "2026-12",
    "core/project-workflow.html": "2026-11",
    "core/models.html": "2026-11",
    "core/connectors.html": "2026-11",
    "core/going-deeper.html": "2026-11",
    "topics/clinical.html": "2026-11",
    "topics/teaching.html": "2026-12",
    "topics/learning.html": "2026-11",
    "topics/research.html": "2026-11",
    "examples/meeting-summary.html": "2026-11",
    "examples/research-workshop.html": "2026-11",
    "examples/consensus-search.html": "2026-11",
    "examples/pubmed-scout.html": "2026-11",
    "examples/journal-digest.html": "2026-11",
}
MONTHS = ("January February March April May June July August September "
          "October November December").split()

GROUPS = [
    ("core", "Core modules", True),
    ("deeper", "Going deeper", False),
    ("topics", "Topic modules", False),
    ("examples", "Worked examples", False),
]


# 24x24 line icons, drawn in currentColor.
ICONS = {
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "grid": '<rect x="3" y="5" width="5" height="5" rx="1"/><rect x="9.5" y="5" width="5" height="5" rx="1"/><rect x="16" y="5" width="5" height="5" rx="1"/><rect x="3" y="14" width="5" height="5" rx="1"/><rect x="9.5" y="14" width="5" height="5" rx="1"/><rect x="16" y="14" width="5" height="5" rx="1"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "loop": '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M18.5 2.5v4h-4"/>',
    "stack": '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
    "flow": '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M9 6h4a2 2 0 0 1 2 2v7"/>',
    "plug": '<path d="M9 3v5M15 3v5"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>',
    "gauge": '<path d="M4 18a8 8 0 1 1 16 0"/><path d="M12 18l4-6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "sieve": '<path d="M4 5h16l-6 7v6l-4 2v-8z"/>',
    "pause": '<circle cx="12" cy="12" r="9"/><path d="M10 9v6M14 9v6"/>',
    "book": '<path d="M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1z"/><path d="M12 6v14"/>',
    "flask": '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 14h9"/>',
    "chat": '<path d="M4 5h16v10H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
    "table": '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 9h18M3 14h18M9 4v16"/>',
    "pulse": '<path d="M3 12h4l2-5 4 10 2-5h6"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 7l9 6 9-6"/>',
    "flag": '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="1"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "folder": '<path d="M3 6h6l2 2h10v11H3z"/>',
    "blocks": '<rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/><rect x="8" y="3" width="8" height="8" rx="1"/>',
    "route": '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h7a3.5 3.5 0 0 0 0-7H9a3.5 3.5 0 0 1 0-7h7"/>',
    # roles in Ways to use an LLM
    "partner": '<path d="M3 5h11v7H8l-3 3v-3H3z"/><path d="M17 9h4v7h-2v3l-3-3h-5v-2"/>',
    "tutor": '<path d="M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1z"/><path d="M12 6v14"/>',
    "organizer": '<path d="M3 6h6M4 10h4M3 14h5M5 18h3"/><path d="M11 12h3"/><path d="M13 10l2 2-2 2"/><path d="M17 7h4M17 12h4M17 17h4"/>',
    "writer": '<path d="M4 20l1-5L16 4l4 4L9 19z"/><path d="M14 6l4 4"/>',
    "research": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/><path d="M8 10.5h5"/>',
    "builder": '<rect x="3" y="13" width="8" height="8" rx="1"/><rect x="13" y="13" width="8" height="8" rx="1"/><rect x="8" y="3" width="8" height="8" rx="1"/>',
    "mic": '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/>',
    "file": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path d="M9 12h6M9 16h6"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "slides": '<rect x="3" y="4" width="18" height="12" rx="1"/><path d="M12 16v4M8 20h8"/>',
    "quiz": '<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M7.5 9l1.5 1.5L11.5 8M7.5 15l1.5 1.5L11.5 14M14 9.5h3M14 15.5h3"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="1"/><circle cx="9" cy="10" r="2"/><path d="M3 18l6-5 4 3 3-2 5 4"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def prefix_for(path: str) -> str:
    return "../" * path.count("/")


def nav_html(current: str) -> str:
    pre = prefix_for(current)
    parts = [
        f'<a class="nav-cta" href="{ELECTIVE_URL}"><span class="k">Resident?</span>'
        '<span class="t">Explore the AI elective</span><span class="arr" aria-hidden="true">&#8599;</span></a>'
    ]
    for gkey, glabel, numbered in GROUPS:
        items = [p for p in PAGES if p[3] == gkey and p[4] != "hidden"]
        lis = []
        for i, (path, _title, label, _g, _tag, _ic) in enumerate(items, start=1):
            cur = ' aria-current="page"' if path == current else ""
            num = f'<span class="num">{i:02d}</span>' if numbered else ""
            lis.append(f'<li><a href="{pre}{path}"{cur}>{num}<span>{label}</span></a></li>')
        tagname = "ol" if numbered else "ul"
        parts.append(f'<div class="navgroup"><h2>{glabel}</h2><{tagname}>{"".join(lis)}</{tagname}></div>')
    return "\n".join(parts)


def pager_html(current: str) -> str:
    page = next(p for p in PAGES if p[0] == current)
    if page[3] is None or page[4] == "hidden":
        return ""
    items = [p for p in PAGES if p[3] == page[3] and p[4] != "hidden"]
    i = items.index(page)
    pre = prefix_for(current)
    prev_html = next_html = ""
    if i > 0:
        p = items[i - 1]
        prev_html = f'<a class="prev" href="{pre}{p[0]}"><span class="dir">Previous</span><span>{p[2]}</span></a>'
    if i < len(items) - 1:
        n = items[i + 1]
        next_html = f'<a class="next" href="{pre}{n[0]}"><span class="dir">Next</span><span>{n[2]}</span></a>'
    if not (prev_html or next_html):
        return ""
    return f'<nav class="pager" aria-label="Page">{prev_html}{next_html}</nav>'


def module_num(path: str) -> str:
    """Two-digit position of a core page in PAGES; empty for any other page."""
    core = [p[0] for p in PAGES if p[3] == "core"]
    return f"{core.index(path) + 1:02d}" if path in core else ""


def head_mark(path: str) -> str:
    page = next(p for p in PAGES if p[0] == path)
    if page[3] == "core":
        return f'<div class="head-mark" aria-hidden="true"><span class="bignum">{module_num(path)}</span></div>'
    return f'<div class="head-mark" aria-hidden="true">{icon(page[5], "bigicon")}</div>'


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
{meta}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=IBM+Plex+Mono:wght@400;500&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400&display=swap">
<link rel="stylesheet" href="{pre}assets/site.css">
</head>
<body class="guide">
<div class="shell">
<aside class="sidenav">
  <div class="navbar">
    <a class="brand" href="{pre}index.html"><span class="name">{site}</span></a>
    <button class="menu-toggle" type="button" id="menu-toggle" aria-expanded="false" aria-controls="navlinks">Menu</button>
  </div>
  <nav class="navlinks" id="navlinks" data-open="true" aria-label="Site">
{nav}
  </nav>
</aside>
<main>
{header}
<article class="page">
{body}
{pager}
<footer class="site">{site} &middot; Created by {author} &middot; Draft v1.8, work in progress{footer_extra}<span class="disclaimer">A personal educational resource. It is not official policy of KU Medical Center or The University of Kansas Health System. Where this guide and official guidance differ, follow the official guidance.</span></footer>
</article>
</main>
</div>
<script src="{pre}assets/site.js"></script>
{analytics}</body>
</html>
"""


PAGE_HEADER = """<header class="page-head"><div class="head-inner"><div class="head-text">
{head}
</div>{mark}</div></header>"""

# Home: a darkened photograph fills the first screen, with the title and one sentence over it.
HOME_HEADER = """<header class="home-hero">
<img class="home-photo" src="assets/home.jpg" alt="">
<div class="home-words">
{head}
<a class="home-cue" href="#start">Scroll <span aria-hidden="true">&darr;</span></a>
</div>
</header>"""

REDIRECT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved · {site}</title>
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{target}">
</head>
<body><p>This page has moved to <a href="{target}">{target}</a>.</p></body>
</html>
"""


def versioned(html: str) -> str:
    """Add ?v=<content hash> to local asset links, so browsers fetch a changed
    stylesheet, script, or photo instead of reusing a cached copy."""
    def add(m):
        f = ROOT / "assets" / m.group(2)
        if not f.exists():
            return m.group(0)
        return f"{m.group(1)}assets/{m.group(2)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}\""
    return re.sub(r'((?:href|src)="(?:\.\./)*)assets/([\w.-]+)"', add, html)


def analytics_tag() -> str:
    if not CF_ANALYTICS_TOKEN:
        return ""
    return ("<script defer src=\"https://static.cloudflareinsights.com/beacon.min.js\" "
            f"data-cf-beacon='{{\"token\": \"{CF_ANALYTICS_TOKEN}\"}}'></script>\n")


def plain(fragment: str) -> str:
    """Text of an HTML fragment, safe to place inside an attribute."""
    text = htmllib.unescape(re.sub(r"<[^>]+>", "", fragment))
    return htmllib.escape(" ".join(text.split()), quote=True)


def descriptions() -> dict:
    """One line per page, read from the home page: its own tagline, and each
    page's card. A page without a card falls back to its lede, then the tagline."""
    home = (SRC / "index.html").read_text(encoding="utf-8")
    tagline = re.search(r'<p class="home-line">(.*?)</p>', home, flags=re.S)
    out = {"index.html": plain(tagline.group(1)) if tagline else SITE_NAME}
    for m in re.finditer(r'<a href="([\w./-]+)">.*?<span class="desc">(.*?)</span>', home):
        out.setdefault(m.group(1), plain(m.group(2)))
    # A "Coming soon" card has no link, so it is matched to its page by title.
    by_title = {plain(t): plain(d) for t, d in
                re.findall(r'<span class="title">(.*?)</span><span class="desc">(.*?)</span>', home)}
    for path, title, *_ in PAGES:
        if path not in out:
            lede = re.search(r'<p class="lede">(.*?)</p>', (SRC / path).read_text(encoding="utf-8"), flags=re.S)
            out[path] = by_title.get(plain(title)) or (plain(lede.group(1)) if lede else out["index.html"])
    return out


def meta_tags(path: str, title: str, desc: str) -> str:
    """Description for search results, and Open Graph tags for the preview
    that Teams, Outlook, and messaging apps show when a link is pasted."""
    url = SITE_URL + "/" + ("" if path == "index.html" else path)
    return "\n".join([
        f'<meta name="description" content="{desc}">',
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{htmllib.escape(title, quote=True)}">',
        f'<meta property="og:description" content="{desc}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{SITE_URL}/assets/home.jpg">',
        '<meta name="twitter:card" content="summary_large_image">',
    ])


def footer_extra(path: str) -> str:
    out = ""
    if path in UPDATED:
        year, month = UPDATED[path].split("-")
        out += f" &middot; Page updated {MONTHS[int(month) - 1]} {year}"
    if FEEDBACK_URL:
        out += f' &middot; <a href="{htmllib.escape(FEEDBACK_URL, quote=True)}">Send feedback</a>'
    return out


def render_fragment(text: str, pre: str, path: str = "") -> str:
    text = text.replace("{{pre}}", pre).replace("{{elective}}", ELECTIVE_URL)
    text = text.replace("{{num}}", module_num(path))
    text = re.sub(r"\{\{num:([\w./-]+)\}\}", lambda m: module_num(m.group(1)), text)
    return re.sub(r"\{\{icon:([a-z]+)\}\}", lambda m: icon(m.group(1)), text)


def build():
    descs = descriptions()
    for path, title, _label, _group, _tag, _ic in PAGES:
        pre = prefix_for(path)
        body = render_fragment((SRC / path).read_text(encoding="utf-8"), pre, path)
        m = (re.search(r'<!-- /head -->', body)
             or re.search(r'</h1>(\s*<p class="lede">.*?</p>)?', body, flags=re.S))
        if m:
            head, body = body[: m.end()], body[m.end():]
        else:
            head = ""
        if path == "index.html":
            header = HOME_HEADER.format(head=head.strip())
        else:
            header = PAGE_HEADER.format(head=head.strip(), mark=head_mark(path))
        full_title = title if path == "index.html" else f"{title} · {SITE_NAME}"
        html = TEMPLATE.format(
            title=full_title, pre=pre, site=SITE_NAME, author=AUTHOR,
            meta=meta_tags(path, title, descs[path]), footer_extra=footer_extra(path),
            nav=nav_html(path), header=header,
            body=body.strip(), pager=pager_html(path), analytics=analytics_tag(),
        )
        out = ROOT / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(versioned(html), encoding="utf-8")
        print("built", path)
    for old, new in REDIRECTS.items():
        target = "../" * old.count("/") + new
        out = ROOT / old
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(REDIRECT.format(target=target, site=SITE_NAME), encoding="utf-8")
        print("redirect", old, "->", new)


if __name__ == "__main__":
    build()
