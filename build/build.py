import html
import os
import re

from showa import SHOWA
from heisei import HEISEI
from reiwa import REIWA
from hubs import TOKUSATSU, KAMEN_RIDER, SUPER_SENTAI, ULTRAMAN

# The site is built into the folder above this one (the repo root)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ALL_SERIES = SHOWA + HEISEI + REIWA
ERAS = [
    ("Showa", "1971–1989", SHOWA),
    ("Heisei", "2000–2019", HEISEI),
    ("Reiwa", "2019–present", REIWA),
]

# Franchises shown in the sidebar. Each era is (name, years, list of series).
# A franchise with no eras shows as a plain link. To add Super Sentai or
# Ultraman series later, give them eras here just like Kamen Rider.
FRANCHISES = [
    {"name": "Kamen Rider", "page": "kamen-rider.html", "eras": ERAS},
    {"name": "Super Sentai", "page": "super-sentai.html", "eras": []},
    {"name": "Ultraman", "page": "ultraman.html", "eras": []},
]


def esc(text):
    return html.escape(text, quote=True)


def face(root, slug):
    # Hidden helmet image that pops up when the series link is hovered (see .face in the CSS).
    # If the file is missing, the image removes itself.
    return f'<img class="face" src="{root}images/faces/{slug}.jpg" alt="" loading="lazy" onerror="this.remove()">'


def sidebar(root):
    lines = ['<nav class="sidebar" id="sidebar">']
    lines.append('<p class="side-label">Overview</p>')
    lines.append(f'<a href="{root}index.html">Home</a>')
    lines.append(f'<a href="{root}tokusatsu.html">Tokusatsu</a>')
    lines.append('<p class="side-label">Franchises</p>')
    for franchise in FRANCHISES:
        link = f'<a href="{root}{franchise["page"]}">{franchise["name"]}</a>'

        # No series pages yet: just a link, no dropdown
        if not franchise["eras"]:
            lines.append(f'<div class="franchise-link">{link}</div>')
            continue

        # Franchise dropdown: the name opens the page, the arrow opens the list
        lines.append(f'<details class="franchise"><summary>{link}</summary>')
        for era, years, series_list in franchise["eras"]:
            lines.append(f'<details class="era"><summary>{era} <span class="years">{years}</span></summary>')
            for s in series_list:
                lines.append(f'<a href="{root}series/{s["slug"]}.html">{esc(s["title"])}{face(root, s["slug"])}</a>')
            lines.append('</details>')
        lines.append('</details>')
    lines.append('</nav>')
    return "\n".join(lines)


def page(title, root, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Henshin Wiki</title>
<meta name="claude:search" content="A Fandom-style fan wiki about Japanese tokusatsu. It has overview pages on tokusatsu, Kamen Rider, Super Sentai and Ultraman, plus a page for every Kamen Rider series with an infobox, synopsis, production notes and Rider cards. Dark black, red and green design with a sidebar and search box.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/chakra-petch@5/600.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/chakra-petch@5/700.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5/600.css">
<link rel="stylesheet" href="{root}css/style.css">
</head>
<body data-root="{root}">
<header class="topbar">
  <button class="menu-button" id="menu-button" aria-label="Open menu">☰</button>
  <a class="logo" href="{root}index.html"><span class="eye"></span><span class="eye"></span>HENSHIN<b>WIKI</b></a>
  <div class="search">
    <input type="search" id="search" placeholder="Search series, Riders, franchises" autocomplete="off">
    <ul id="search-results"></ul>
  </div>
</header>
<div class="layout">
{sidebar(root)}
<main class="article">
{body}
</main>
</div>
<footer class="footer">
  <p>Henshin Wiki is a non-commercial student fan project. It is not affiliated with Toei, Ishimori Productions, TV Asahi, or Tsuburaya Productions. Kamen Rider, Super Sentai, and Project R.E.D. are trademarks of Ishimori Productions and Toei. Ultraman is a trademark of Tsuburaya Productions.</p>
  <p>All images are copyright of their owners. They are shown in reduced size to identify each subject alongside original commentary, which we believe is fair use. If you own an image and want it removed, open an issue on this site's GitHub repository and it will be taken down.</p>
</footer>
<script src="{root}js/pages.js"></script>
<script src="{root}js/script.js"></script>
</body>
</html>
"""


def image_slot(root, name, alt, credit):
    # The credit only shows when the image exists (see .image-credit in the CSS)
    return f"""<figure class="image-slot">
  <span class="image-hint">Add image<br><code>images/{name}.jpg</code></span>
  <img src="{root}images/{name}.jpg" alt="{esc(alt)}" onerror="this.remove()">
  <figcaption class="image-credit">{esc(credit)}</figcaption>
</figure>"""


# Copyright lines for series images, as printed on the official Kamen Rider site
SHOWA_CREDIT = "© Ishimori Pro / Toei"
TV_ASAHI_CREDIT = "© Ishimori Pro / TV Asahi / ADK EM / Toei"


def series_credit(s):
    if s["era"] == "Showa":
        return SHOWA_CREDIT
    return TV_ASAHI_CREDIT


def infobox(root, title, image_name, rows, credit):
    row_html = ""
    for label, value in rows:
        if value:
            row_html += f"<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>\n"
    return f"""<aside class="infobox">
<h2 class="infobox-title">{esc(title)}</h2>
{image_slot(root, image_name, title, credit)}
<table>
{row_html}</table>
</aside>"""


def contents_box(headings):
    items = ""
    for number, heading in enumerate(headings, start=1):
        anchor = heading.lower().replace(" ", "-")
        items += f'<li><a href="#{anchor}"><span>{number}</span>{esc(heading)}</a></li>'
    return f'<nav class="contents"><p>Contents</p><ol>{items}</ol></nav>'


def section(heading, paragraphs, raw=False):
    anchor = heading.lower().replace(" ", "-")
    text = ""
    for p in paragraphs:
        if raw and p.startswith("<ul>"):
            text += p
        elif raw:
            text += f"<p>{p}</p>"
        else:
            text += f"<p>{esc(p)}</p>"
    return f'<section id="{anchor}"><h2>{esc(heading)}</h2>{text}</section>'


def films_list(films):
    # films is a list of (title, year, note) tuples; the section is skipped if there are none
    if not films:
        return ""
    items = ""
    for title, year, note in films:
        items += f"<li><em>{esc(title)}</em> ({esc(year)}): {esc(note)}</li>"
    return f'<section id="films-and-spin-offs"><h2>Films and spin-offs</h2><ul class="films">{items}</ul></section>'


def rider_image(series_slug, rider_name):
    # File name for a Rider's card image, e.g. agito + "Kamen Rider Gills" -> agito-kamen-rider-gills
    return series_slug + "-" + re.sub(r"[^a-z0-9]+", "-", rider_name.lower()).strip("-")


def rider_cards(series_slug, riders):
    cards = ""
    for r in riders:
        played = f' · played by {esc(r["actor"])}' if r["actor"] else ""
        role_class = r["role"].lower().replace(" ", "-")
        # Riders get a full-body image; allies who are not Riders do not
        image = ""
        if r["role"] != "Hero ally":
            image = f'<img class="rider-image" src="../images/riders/{rider_image(series_slug, r["name"])}.jpg" alt="{esc(r["name"])}" loading="lazy" onerror="this.remove()">'
        cards += f"""<article class="rider-card {role_class}">
{image}
<p class="rider-role">{esc(r["role"])}</p>
<h3>{esc(r["name"])}</h3>
<p class="rider-user">{esc(r["user"])}{played}</p>
<p>{esc(r["desc"])}</p>
</article>"""
    return f'<section id="riders"><h2>Riders</h2><div class="rider-grid">{cards}</div></section>'


def series_page(s, index):
    root = "../"
    previous_link = ""
    next_link = ""
    if index > 0:
        p = ALL_SERIES[index - 1]
        previous_link = f'<a class="prev" href="{p["slug"]}.html"><small>Previous series</small>{esc(p["title"])}</a>'
    if index < len(ALL_SERIES) - 1:
        n = ALL_SERIES[index + 1]
        next_link = f'<a class="next" href="{n["slug"]}.html"><small>Next series</small>{esc(n["title"])}</a>'

    notice = ""
    if s.get("special"):
        notice = '<p class="notice">ZX is the only numbered Showa Rider without a TV series. His story was told through magazines, stage shows, and one TV special. See Production for why.</p>'

    rows = [
        ("Japanese title", s["jp"]),
        ("Era", s["era"]),
        ("Original run", s["aired"]),
        ("Episodes", s["episodes"]),
        ("Network", s["network"]),
        ("Head writer", s.get("writer", "")),
        ("Motif", s["motif"]),
        ("Transformation", s["device"]),
    ]

    # "legacy" replaces the old "background" key; series not updated yet still use "background"
    legacy = s.get("legacy", s.get("background", []))
    headings = ["Synopsis", "Production", "Legacy"]
    if s.get("films"):
        headings.append("Films and spin-offs")
    headings.append("Riders")

    body = f"""<p class="breadcrumb"><a href="../index.html">Home</a> › <a href="../kamen-rider.html">Kamen Rider</a> › <a href="../kamen-rider.html#{s["era"].lower()}">{s["era"]} era</a></p>
<h1>{esc(s["title"])}</h1>
<p class="subtitle"><span lang="ja">{esc(s["jp"])}</span> · {esc(s["years"])}</p>
{notice}
{infobox(root, s["title"], s["slug"], rows, series_credit(s))}
{contents_box(headings)}
{section("Synopsis", s["synopsis"], raw=True)}
{section("Production", s["production"], raw=True)}
{section("Legacy", legacy, raw=True)}
{films_list(s.get("films", []))}
{rider_cards(s["slug"], s["riders"])}
<nav class="series-nav">{previous_link}{next_link}</nav>
"""
    return page(s["title"], root, body)


def series_table(series_list):
    rows = ""
    for s in series_list:
        rows += f'<tr><td><a href="series/{s["slug"]}.html">{esc(s["title"])}{face("", s["slug"])}</a></td><td>{esc(s["years"])}</td><td>{esc(s["motif"])}</td></tr>'
    return f'<table class="series-table"><thead><tr><th>Series</th><th>Years</th><th>Motif</th></tr></thead><tbody>{rows}</tbody></table>'


def hub_page(data, filename):
    root = ""
    headings = [heading for heading, paragraphs in data["sections"]]
    sections_html = ""
    for heading, paragraphs in data["sections"]:
        sections_html += section(heading, paragraphs, raw=True)

    if data.get("series_lists"):
        for era, years, series_list in ERAS:
            sections_html += f'<section id="{era.lower()}"><h3>{era} era ({years})</h3>{series_table(series_list)}</section>'

    body = f"""<p class="breadcrumb"><a href="index.html">Home</a> › {esc(data["title"])}</p>
<h1>{esc(data["title"])}</h1>
{infobox(root, data["title"], data["image"], data["infobox"], data["image_credit"])}
<p class="lead">{data["lead"]}</p>
{contents_box(headings)}
{sections_html}
"""
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as f:
        f.write(page(data["title"], root, body))


# Series shown in the home page spotlight. Change the slug to feature another series.
FEATURED = "my-th"


def featured_series():
    s = next(s for s in ALL_SERIES if s["slug"] == FEATURED)
    return f"""<section class="featured">
<h2>Featured series</h2>
<a class="featured-card" href="series/{s["slug"]}.html">
  <img src="images/{s["slug"]}.jpg" alt="{esc(s["title"])}" onerror="this.remove()">
  <div>
    <small>{esc(s["era"])} era · {esc(s["years"])}</small>
    <strong>{esc(s["title"])}</strong>
    <p>{esc(s["synopsis"][0])}</p>
    <p class="featured-gimmick"><b>Transformation:</b> {esc(s["device"])}</p>
    <span class="featured-more">Read more ›</span>
  </div>
</a>
</section>"""


def home_page():
    era_blocks = ""
    for era, years, series_list in ERAS:
        links = ""
        for s in series_list:
            links += f'<a href="series/{s["slug"]}.html">{esc(s["title"].replace("Kamen Rider ", ""))}{face("", s["slug"])}</a>'
        era_blocks += f'<div class="era-block"><h3>{era} <span>{years}</span></h3><div class="chips">{links}</div></div>'

    body = f"""<section class="hero">
  <p class="hero-kicker">変身 · The tokusatsu encyclopedia</p>
  <h1>Henshin Wiki</h1>
  <p>A fan-made guide to Japanese special-effects heroes: where they came from, how they were made, and every Kamen Rider series from 1971 to today.</p>
</section>
<div class="portal-grid">
  <a class="portal" href="tokusatsu.html"><small>Start here</small><strong>Tokusatsu</strong><span>The genre, its history, and the henshin hero.</span></a>
  <a class="portal red" href="kamen-rider.html"><small>Toei · 1971</small><strong>Kamen Rider</strong><span>Motorcycle-riding heroes who transform with belts.</span></a>
  <a class="portal" href="super-sentai.html"><small>Toei · 1975–2026</small><strong>Super Sentai</strong><span>Color-coded heroes in teams with giant robots.</span></a>
  <a class="portal green" href="ultraman.html"><small>Tsuburaya · 1966</small><strong>Ultraman</strong><span>Giants of light from the M78 Nebula.</span></a>
</div>
<section class="about">
<h2>About this wiki</h2>
<p>Henshin Wiki is a student fan project that explains Japanese special-effects heroes to people who are new to them. Every Kamen Rider series has its own page covering the story, how the show was made, its legacy, and its heroes, with a focus on each series' transformation gimmick. Start with <a href="tokusatsu.html">Tokusatsu</a> for the basics, or jump straight to any series below.</p>
</section>
{featured_series()}
<h2>Every Kamen Rider series</h2>
{era_blocks}
"""
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Home", "", body))


def pages_list():
    entries = [
        ("Home", "index.html"),
        ("Tokusatsu", "tokusatsu.html"),
        ("Kamen Rider", "kamen-rider.html"),
        ("Super Sentai", "super-sentai.html"),
        ("Ultraman", "ultraman.html"),
    ]
    for s in ALL_SERIES:
        riders = ", ".join(r["name"] + " " + r["user"] for r in s["riders"])
        entries.append((s["title"] + " (" + s["years"] + ")", "series/" + s["slug"] + ".html", riders))
    lines = ["// List of every page, used by the search box.", "const PAGES = ["]
    for entry in entries:
        title = entry[0].replace('"', '\\"')
        keywords = entry[2].replace('"', '\\"') if len(entry) > 2 else ""
        lines.append(f'  {{ title: "{title}", url: "{entry[1]}", keywords: "{keywords}" }},')
    lines.append("];")
    with open(os.path.join(OUT, "js", "pages.js"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def image_checklist():
    names = ["tokusatsu", "kamen-rider-franchise", "super-sentai", "ultraman"]
    names += [s["slug"] for s in ALL_SERIES]
    text = "Put your images in this folder using these exact names (.jpg).\n"
    text += "Any image that is missing shows a placeholder instead.\n\n"
    text += "\n".join(name + ".jpg" for name in names) + "\n"
    with open(os.path.join(OUT, "images", "IMAGE-LIST.txt"), "w", encoding="utf-8") as f:
        f.write(text)


def main():
    for folder in ["series", "js", "css", "images"]:
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)

    home_page()
    hub_page(TOKUSATSU, "tokusatsu.html")
    hub_page(KAMEN_RIDER, "kamen-rider.html")
    hub_page(SUPER_SENTAI, "super-sentai.html")
    hub_page(ULTRAMAN, "ultraman.html")
    for index, s in enumerate(ALL_SERIES):
        with open(os.path.join(OUT, "series", s["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(series_page(s, index))
    pages_list()
    image_checklist()
    print("Built", len(ALL_SERIES), "series pages")


main()
