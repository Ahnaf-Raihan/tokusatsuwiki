import glob
import hashlib
import html
import os
import re

from showa import SHOWA
from heisei import HEISEI
from reiwa import REIWA
from sentai import SENTAI
from sentai_robots import ROBOTS
from ultraman import ULTRAMAN_SERIES
from hubs import TOKUSATSU, KAMEN_RIDER, SUPER_SENTAI, ULTRAMAN


def asset_version():
    # Short fingerprint of the CSS, JS and data files. Added to links as ?v=... so
    # browsers fetch fresh copies after a change instead of using an old cached one.
    folder = os.path.dirname(os.path.abspath(__file__))
    files = [os.path.join(folder, "..", "css", "style.css"), os.path.join(folder, "..", "js", "script.js")]
    files += sorted(glob.glob(os.path.join(folder, "*.py")))
    digest = hashlib.md5()
    for name in files:
        with open(name, "rb") as f:
            # Windows and Mac/Linux checkouts store line endings differently;
            # count them the same so every computer gets the same tag
            digest.update(f.read().replace(b"\r\n", b"\n"))
    return digest.hexdigest()[:8]


VERSION = asset_version()

# The site is built into the folder above this one (the repo root)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ERAS = [
    ("Showa", "1971–1989", SHOWA),
    ("Heisei", "2000–2019", HEISEI),
    ("Reiwa", "2019–present", REIWA),
]


def sentai_era(name):
    return [s for s in SENTAI if s["era"] == name]


def ultra_era(name):
    return [s for s in ULTRAMAN_SERIES if s["era"] == name]


ULTRA_ERAS = [
    ("Showa", "1966–1981", ultra_era("Showa")),
    ("Heisei", "1996–2007", ultra_era("Heisei")),
    ("New Generation", "2013–present", ultra_era("New Generation")),
]

SENTAI_ERAS = [
    ("Showa", "1975–1989", sentai_era("Showa")),
    ("Heisei", "1989–2019", sentai_era("Heisei")),
    ("Reiwa", "2019–2026", sentai_era("Reiwa")),
]

# Franchises shown in the sidebar. Each era is (name, years, list of series).
# A franchise with no eras shows as a plain link.
# "team" is the heading of the hero cards on its series pages.
KAMEN_RIDER_INFO = {"name": "Kamen Rider", "page": "kamen-rider.html", "eras": ERAS,
                    "series": SHOWA + HEISEI + REIWA, "team": "Riders"}
SUPER_SENTAI_INFO = {"name": "Super Sentai", "page": "super-sentai.html", "eras": SENTAI_ERAS,
                     "series": SENTAI, "team": "Team"}
ULTRAMAN_INFO = {"name": "Ultraman", "page": "ultraman.html", "eras": ULTRA_ERAS,
                 "series": ULTRAMAN_SERIES, "team": "Heroes"}
FRANCHISES = [
    KAMEN_RIDER_INFO,
    SUPER_SENTAI_INFO,
    ULTRAMAN_INFO,
]
ALL_SERIES = KAMEN_RIDER_INFO["series"] + SUPER_SENTAI_INFO["series"] + ULTRAMAN_INFO["series"]
for s in SENTAI:
    s["franchise"] = "sentai"
for s in ULTRAMAN_SERIES:
    s["franchise"] = "ultraman"

# Every series page lives in series/, so two series can never share a slug
slugs = [s["slug"] for s in ALL_SERIES]
assert len(slugs) == len(set(slugs)), "Two series share a slug"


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
            if not series_list:
                continue  # era not written yet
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
<meta name="claude:search" content="A Fandom-style fan wiki about Japanese tokusatsu. It has overview pages on tokusatsu, Kamen Rider, Super Sentai and Ultraman, plus a page for every Kamen Rider, Super Sentai and Ultraman series with an infobox, synopsis, production notes, legacy, hero cards and, for Super Sentai, the team's giant robot. Dark black, red and green design with a sidebar and search box.">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/chakra-petch@5/600.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/chakra-petch@5/700.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5/400.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5/600.css">
<link rel="stylesheet" href="{root}css/style.css?v={VERSION}">
</head>
<body data-root="{root}">
<header class="topbar">
  <button class="menu-button" id="menu-button" aria-label="Open menu">☰</button>
  <a class="logo" href="{root}index.html" aria-label="Henshin Wiki home"><span class="eye"></span><span class="eye"></span><span class="logo-text">HENSHIN<b>WIKI</b></span></a>
  <div class="search">
    <input type="search" id="search" placeholder="Search series, heroes, franchises" autocomplete="off">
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
<script src="{root}js/pages.js?v={VERSION}"></script>
<script src="{root}js/script.js?v={VERSION}"></script>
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
    if s.get("franchise") == "sentai":
        return "© Toei"
    if s.get("franchise") == "ultraman":
        return "© Tsuburaya Productions"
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


# Card colors: Sentai roles reuse the Kamen Rider card styles
ROLE_STYLE = {"Team leader": "main-rider", "Team member": "secondary-rider", "Extra hero": "secondary-rider",
              "Main Ultra": "main-rider", "Fellow Ultra": "secondary-rider"}


def rider_cards(series_slug, riders, heading="Riders"):
    cards = ""
    for r in riders:
        # Small facts table, like a wiki character box. Skip rows that would repeat the name.
        facts = ""
        if r["user"] and r["user"] != r["name"]:
            facts += f'<tr><th>Identity</th><td>{esc(r["user"])}</td></tr>'
        if r["actor"]:
            facts += f'<tr><th>Played by</th><td>{esc(r["actor"])}</td></tr>'
        role_class = ROLE_STYLE.get(r["role"], r["role"].lower().replace(" ", "-"))
        # Heroes get a full-body image if one exists; allies who are not heroes do not
        image = ""
        if r["role"] != "Hero ally":
            image = f'<img class="rider-image" src="../images/riders/{rider_image(series_slug, r["name"])}.jpg" alt="{esc(r["name"])}" loading="lazy" onerror="this.remove()">'
        # Name and role sit in a solid color bar across the top of the card
        cards += f"""<article class="rider-card {role_class}">
<div class="rider-bar"><h3>{esc(r["name"])}</h3><span class="rider-role">{esc(r["role"])}</span></div>
<div class="rider-body">
{image}
<div class="rider-info">
<table class="rider-facts">{facts}</table>
<p>{esc(r["desc"])}</p>
</div>
</div>
</article>"""
    anchor = heading.lower()
    return f'<section id="{anchor}"><h2>{esc(heading)}</h2><div class="rider-grid">{cards}</div></section>'


def robot_section(slug):
    # Super Sentai pages get a short section on the team's main giant robot
    if slug not in ROBOTS:
        return ""
    name, text = ROBOTS[slug]
    # Same red name bar as the hero cards, with the picture and text below it
    return f"""<section id="giant-robot"><h2>Giant robot</h2><div class="robot-card">
<div class="robot-bar"><h3>{esc(name)}</h3></div>
<div class="robot">
<img class="robot-image" src="../images/robots/{slug}.jpg" alt="{esc(name)}" loading="lazy" onerror="this.remove()">
<p>{esc(text)}</p>
</div>
</div></section>"""


def series_page(s, index, franchise):
    # index is the series' position within its own franchise, so the
    # previous and next links never jump to the other franchise
    root = "../"
    series_list = franchise["series"]
    previous_link = ""
    next_link = ""
    if index > 0:
        p = series_list[index - 1]
        previous_link = f'<a class="prev" href="{p["slug"]}.html"><small>Previous series</small>{esc(p["title"])}</a>'
    if index < len(series_list) - 1:
        n = series_list[index + 1]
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
    ]
    if franchise is ULTRAMAN_INFO:
        rows[-1] = ("Developed by", s.get("writer", ""))
        rows += [("Ultra Series entry", s.get("entry", "")), ("Defense team", s["motif"]), ("Transformation", s["device"])]
    elif franchise is SUPER_SENTAI_INFO:
        rows += [("Team motif", s["motif"]), ("Transformation", s["device"]), ("Giant robot", s.get("robot", ""))]
    else:
        rows += [("Motif", s["motif"]), ("Transformation", s["device"])]

    # "legacy" replaces the old "background" key; series not updated yet still use "background"
    legacy = s.get("legacy", s.get("background", []))
    headings = ["Synopsis", "Production", "Legacy"]
    if s.get("films"):
        headings.append("Films and spin-offs")
    if s["slug"] in ROBOTS:
        headings.append("Giant robot")
    headings.append(franchise["team"])

    body = f"""<p class="breadcrumb"><a href="../index.html">Home</a> › <a href="../{franchise["page"]}">{franchise["name"]}</a> › <a href="../{franchise["page"]}#{anchor(s["era"])}">{s["era"]} era</a></p>
<h1>{esc(s["title"])}</h1>
<p class="subtitle"><span lang="ja">{esc(s["jp"])}</span> · {esc(s["years"])}</p>
{notice}
{infobox(root, s["title"], s["slug"], rows, series_credit(s))}
{contents_box(headings)}
{section("Synopsis", s["synopsis"], raw=True)}
{section("Production", s["production"], raw=True)}
{section("Legacy", legacy, raw=True)}
{films_list(s.get("films", []))}
{robot_section(s["slug"])}
{rider_cards(s["slug"], s["riders"], franchise["team"])}
<nav class="series-nav">{previous_link}{next_link}</nav>
"""
    return page(s["title"], root, body)


def anchor(text):
    return text.lower().replace(" ", "-")


def series_table(series_list, motif_label="Motif"):
    rows = ""
    for s in series_list:
        rows += f'<tr><td><a href="series/{s["slug"]}.html">{esc(s["title"])}{face("", s["slug"])}</a></td><td>{esc(s["years"])}</td><td>{esc(s["motif"])}</td></tr>'
    return f'<table class="series-table"><thead><tr><th>Series</th><th>Years</th><th>{motif_label}</th></tr></thead><tbody>{rows}</tbody></table>'


def hub_page(data, filename, eras=(), motif_label="Motif"):
    root = ""
    headings = [heading for heading, paragraphs in data["sections"]]
    sections_html = ""
    for heading, paragraphs in data["sections"]:
        sections_html += section(heading, paragraphs, raw=True)

    for era, years, series_list in eras:
        if series_list:
            sections_html += f'<section id="{anchor(era)}"><h3>{era} era ({years})</h3>{series_table(series_list, motif_label)}</section>'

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


def era_blocks(eras, prefix):
    # One block of series chips per era; the franchise name is dropped from each title
    blocks = ""
    for era, years, series_list in eras:
        if not series_list:
            continue
        links = ""
        for s in series_list:
            label = s["title"].replace(prefix, "")
            # Super Sentai chips drop the "X Sentai" part, like the Kamen Rider chips drop
            # "Kamen Rider": "Himitsu Sentai Gorenger" becomes "Gorenger"
            label = re.sub(r"\S+ Sentai ", "", label)
            label = re.sub(r"^(Choudenshi|Choushinsei) ", "", label)
            # "Kamen Rider (Skyrider)" becomes "(Skyrider)" after the prefix is dropped; show it without parentheses
            if label.startswith("(") and label.endswith(")"):
                label = label[1:-1]
            links += f'<a href="series/{s["slug"]}.html">{esc(label)}{face("", s["slug"])}</a>'
        blocks += f'<div class="era-block"><h3>{era} <span>{years}</span></h3><div class="chips">{links}</div></div>'
    return blocks


def home_page():
    sentai_blocks = era_blocks(SENTAI_ERAS, "")
    sentai_section = ""
    if sentai_blocks:
        sentai_section = f"<h2>Every Super Sentai series</h2>\n{sentai_blocks}"

    body = f"""<section class="hero">
  <h1>Henshin Wiki</h1>
</section>
<div class="portal-grid">
  <a class="portal" href="tokusatsu.html"><img src="images/tokusatsu.jpg" alt=""><span><strong>Tokusatsu</strong><small>Start here</small></span></a>
  <a class="portal red" href="kamen-rider.html"><img src="images/banners/kamen-rider.jpg" alt=""><span><strong>Kamen Rider</strong><small>Toei · 1971 to now</small></span></a>
  <a class="portal white" href="super-sentai.html"><img src="images/banners/super-sentai.jpg" alt=""><span><strong>Super Sentai</strong><small>Toei · 1975 to 2026</small></span></a>
  <a class="portal green" href="ultraman.html"><img src="images/banners/ultraman.jpg" alt=""><span><strong>Ultraman</strong><small>Tsuburaya · 1966 to now</small></span></a>
</div>
<section class="about">
<h2>About this wiki</h2>
<p>Tokusatsu means "special filming" in Japanese. It's live-action TV and film made with practical effects: actors in rubber suits, miniature cities built to be smashed, and real explosions. Its best-known heroes transform, or henshin, to fight, and this wiki has a page for every Kamen Rider, Super Sentai and Ultraman series. New here? <a href="tokusatsu.html">Go here to get started</a>.</p>
</section>
{featured_series()}
<h2>Every Kamen Rider series</h2>
{era_blocks(ERAS, "Kamen Rider ")}
{sentai_section}
<h2>Every Ultraman series</h2>
{era_blocks(ULTRA_ERAS, "")}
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
        if s["slug"] in ROBOTS:
            riders += ", " + ROBOTS[s["slug"]][0]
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
    hub_page(KAMEN_RIDER, "kamen-rider.html", ERAS)
    hub_page(SUPER_SENTAI, "super-sentai.html", SENTAI_ERAS)
    hub_page(ULTRAMAN, "ultraman.html", ULTRA_ERAS, "Defense team")
    for franchise in [KAMEN_RIDER_INFO, SUPER_SENTAI_INFO, ULTRAMAN_INFO]:
        for index, s in enumerate(franchise["series"]):
            with open(os.path.join(OUT, "series", s["slug"] + ".html"), "w", encoding="utf-8") as f:
                f.write(series_page(s, index, franchise))
    pages_list()
    image_checklist()
    print("Built", len(ALL_SERIES), "series pages")


main()
