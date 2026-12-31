#!/usr/bin/env python3
"""Write the Natural Resource Management dashboard from data/nrm-status.json.

    python scripts/build_nrm_status.py

Edit the JSON when a status changes, then run this. The build stops if the
picture leaves out a theme or a layer. It fills the parts of source/06-nrm.html
between "nrm-status" comments, and copies all three NRM sections into
full-plan.html with links that stay on that page.

Then run site-builder/build.py, which makes the public pages from source/.
"""

import json
import re
from collections import Counter
from html import escape
from pathlib import Path

from status_words import word

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "source/06-nrm.html"
THEMES = ROOT / "source/06-nrm-themes.html"
DETAIL = ROOT / "source/06-nrm-engineering.html"
# The full method page of each theme, in source/methods-nrm/.
METHOD = {"land": "land-cover", "forest": "deforestation", "mining": "gold-mining", "charcoal": "charcoal", "carbon": "forest-carbon", "redd": "redd",
          "mangrove": "blue-carbon", "water": "wetlands", "species": "biodiversity", "services": "ecosystem-services", "wildlife": "wildlife-trafficking",
          "restore": "restoration"}
FULL = ROOT / "full-plan.html"

# state: label, colour class, meaning. The words and colours are shared by all three platforms.
STATES = {
    "live": word("live"),
    "tool": word("tool", "SERVIR tool exists", "works in some countries, and has to be joined to the platform"),
    "partner": word("tool", "Partner has it", "a tool or data set from others, ready to connect"),
    "test": word("test", meaning="our own first version has run on real data, and is not ready to use"),
    "check": word("runs", meaning="SERVIR built something, and we have to confirm that it works"),
    "gap": word("wait", meaning="the data or the science is not there yet"),
    "none": word("none"),
}
NOT_PLANNED = ("Not planned", "s-na")
CLOCKS = {"alert": "Alerts", "annual": "Each year", "ahead": "Looking ahead"}
GROUPS = {"base": "Under every theme", "protect": "Protect", "manage": "Manage", "restore": "Restore",
          "gain": "What gets better: wildlife, carbon, water and daily life"}
COVERS = {"land": "Land cover", "threats": "Threats", "rights": "Rights", "carbon": "Carbon", "nature": "Nature, water",
          "recovery": "Recovery", "ahead": "Looking ahead"}


def label(state: str) -> tuple[str, str]:
    return NOT_PLANNED if state == "na" else STATES[state][:2]


def count(data: dict) -> Counter:
    tally = Counter(layer["state"] for layer in data["layers"].values())
    tally.update(t[clock]["state"] for t in data["themes"] for clock in CLOCKS)
    return tally


def total(data: dict) -> int:
    n = count(data)
    return sum(n[s] for s in STATES)


def numbers(data: dict) -> str:
    n = count(data)
    cells = [(len(data["themes"]), "themes, all being built side by side"),
             (total(data), "parts in the plan"),
             (n["live"] + n["tool"] + n["partner"], "can start from a tool or data that exists"),
             (0, "confirmed by an outside reviewer so far")]
    return '<dl class="g4-nums">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in cells) + "</dl>"


def status_bar(data: dict) -> str:
    n = count(data)
    bar = "".join(f'<span class="{STATES[s][1]}" style="flex-grow:{n[s]}">{n[s]}</span>' for s in STATES if n[s])
    key = "".join(f'<li><button type="button" data-f="{s}" aria-pressed="false"><i class="{cls}"></i><b>{n[s]}</b> {name}</button>'
                  f"<span>{meaning}</span></li>" for s, (name, cls, meaning) in STATES.items())
    return f'<div class="fs-bar" role="img" aria-label="Status of {total(data)} parts">{bar}</div>\n<ul class="fs-key">{key}</ul>'


def checks(data: dict) -> str:
    """The four checks a part has to get through, and how many are through each."""
    live, every = count(data)["live"], total(data)
    ran = sum(bool(t[c].get("ran")) for t in data["themes"] for c in CLOCKS)
    rows = [(ran, "It has run on real data", "In at least one place, for all 12 themes. A run is not proof that a result is right."),
            (live, "It runs inside SERVIR", "Only the land cover answers. Hub and partner tools run on their own sites for now."),
            (0, "It passes its own test", "Pass marks are set before scoring, and some data is held back. Some first tests passed in some places and many failed. A part counts here once an outside reviewer confirms it."),
            (live, "It goes live", "A local reviewer has to see each new result first. None has been sent yet.")]
    return '<ol class="fs-checks">' + "".join(
        f'<li><strong>{a} <small>of {every}</small></strong><span class="fs-meter"><i style="width:{100 * a / every:.1f}%"></i></span>'
        f"<h5>{b}</h5><p>{c}</p></li>" for a, b, c in rows) + "</ol>"


def starts(data: dict) -> str:
    """How many themes have something to start from, for each question."""
    n = len(data["themes"])
    has = {c: sum(t[c]["state"] in ("live", "tool", "partner") for t in data["themes"]) for c in CLOCKS}
    rows = [("An alert", "what is changing now", has["alert"]), ("A yearly figure", "for official reports", has["annual"]),
            ("A look ahead", "what comes next", has["ahead"]), ("Confirmed by an outside reviewer", "so far", 0)]
    return '<ul class="fs-bars">' + "".join(
        f'<li><div><span><b>{a}</b> {b}</span><strong>{k} of {n}</strong></div>'
        f'<span class="fs-meter"><i style="width:{100 * k / n:.0f}%"></i></span></li>' for a, b, k in rows) + "</ul>"


def facts(part: dict) -> str:
    """Where a part works, what it does and its limit."""
    rows = "".join(f"<div><dt>{t}</dt><dd>{escape(part[k])}</dd></div>"
                   for k, t in (("where", "Where"), ("works", "Works"), ("limit", "Limit")) if part.get(k))
    return f'<dl class="fs-facts">{rows}</dl>' if rows else ""


def tile(name: str, part: dict, note: str) -> str:
    text, cls = label(part["state"])
    return (f'<span class="fs-part {cls}" data-s="{part["state"]}"><b>{escape(name)}</b><em>{text}</em>'
            f"<span>{escape(note)}</span></span>")


def picture(data: dict) -> str:
    themes = {t["id"]: t for t in data["themes"]}
    rows, panels, shown = [], [], Counter()

    def block(title: str, parts: list[tuple[str, dict]], does: str = "", start: str = "", more: str = "", solid: bool = False) -> str:
        """One block on the board, and the panel that opens from it. Unplanned parts show in the panel
        only, and so does a theme's look ahead, which has its own column."""
        slug = "nrm-b-" + re.sub(r"\W+", "-", title.lower())
        listed = "".join(f'<li><b>{escape(n)}</b><em class="{label(p["state"])[1]}">{label(p["state"])[0]}</em>{facts(p)}</li>' for n, p in parts)
        intro = f"<p>{escape(does)}</p>" if does else ""
        panels.append(f'<div class="fs-panel" id="{slug}" popover><button type="button" popovertarget="{slug}" '
                      f'popovertargetaction="hide">Close</button><h4>{escape(title)}</h4>{intro}<h5>Status</h5><ul>{listed}</ul>{more}</div>')
        if solid:
            part = parts[0][1]
            text, cls = label(part["state"])
            return (f'<button type="button" class="fs-block fs-part {cls}" data-s="{part["state"]}" popovertarget="{slug}">'
                    f'<b>{escape(title)}</b><em>{text}</em><span>{escape(part["note"])}</span></button>')
        tiles = "".join(tile(n, p, p.get("short") or p.get("where", "")) for n, p in parts
                        if p["state"] != "na" and n != CLOCKS["ahead"])
        line = f'<span class="fs-ex">{escape(start)}</span>' if start else ""
        return f'<button type="button" class="fs-block" popovertarget="{slug}"><b>{escape(title)}</b>{line}<span class="fs-parts">{tiles}</span></button>'

    def theme_block(theme: dict) -> str:
        shown.update([theme["id"]])
        cases = "".join(f'<li><a href="{escape(c["url"])}">{escape(c["name"])}</a>: {escape(c["decision"])}</li>'
                        for c in data["cases"] if theme["id"] in c["themes"])
        more = ("<h5>SERVIR examples</h5>" + (f'<ul class="fs-ex-list">{cases}</ul>' if cases else "<p>No documented use case yet.</p>")
                + f'<h5>Where it starts</h5><p>{escape(theme["first"])}</p><h5>Next step</h5><p>{escape(theme["next"])}</p>')
        return block(theme["name"], [(CLOCKS[c], theme[c]) for c in CLOCKS], theme["result"] + ".", theme["from"], more)

    def layer_block(name: str) -> str:
        shown.update([name])
        return block(name, [(name, data["layers"][name])], solid=True)

    for step, r in enumerate(data["picture"], 1):
        blocks = "".join(theme_block(themes[b["theme"]]) if "theme" in b else layer_block(b["layer"]) for b in r["blocks"])
        ahead = ""
        if a := r.get("ahead"):
            ahead = f'<div class="fs-clim">{block(a["title"], [(themes[t]["name"], themes[t]["ahead"]) for t in a["themes"]], a["question"])}</div>'
        rows.append(f'<div class="fs-stage"><i>{step}</i><h4>{escape(r["name"])}</h4><p>{escape(r["note"])}</p></div>'
                    f'<div class="fs-blocks">{blocks}</div>{ahead}' + (f'<p class="fs-then">{escape(r["then"])}</p>' if "then" in r else ""))
    under = []
    for row in data["under"]:
        shown.update(row["layers"])
        tiles = "".join(tile(n, data["layers"][n], data["layers"][n]["note"]) for n in row["layers"])
        under.append(f'<div class="fs-row"><div class="fs-link"><h4>{escape(row["name"])}</h4><p>{escape(row["question"])}</p></div>'
                     f'<div class="fs-tiles">{tiles}</div></div>')
    if wrong := [n for n in [*themes, *data["layers"]] if shown[n] != 1]:
        raise SystemExit(f"The picture misses or repeats {', '.join(wrong)}")
    # style.css labels this column for Food Security, where it is about climate only
    style = '<style>@media (max-width:1000px){#nrm-board .fs-clim .fs-block::before{content:"Looking ahead";}} #nrm .g4-chip.fs-live :is(i, span){color:inherit;} @media (min-width:1001px){#nrm-board .fs-blocks:has(> :nth-child(5)){display:grid; grid-template-columns:minmax(0,1.6fr) repeat(4,minmax(0,1fr));}}</style>\n'
    return (style + '<div class="fs-board" id="nrm-board">\n<div class="fs-flow">\n<h4 class="fs-climhead">Looking ahead</h4>\n' + "\n".join(rows)
            + '\n</div>\n<div class="fs-under">\n' + "\n".join(under) + "\n</div>\n</div>\n" + "\n".join(panels))


def matrix(data: dict) -> str:
    out = ['<div class="g4-matrix fs-matrix">', '<div class="g4-cols" aria-hidden="true"><span>Theme, and where it stands</span>'
           + "".join(f"<span>{t}</span>" for t in CLOCKS.values()) + "<span>Starts in</span></div>"]
    for group, title in GROUPS.items():
        out.append(f'<h4 class="g4-group">{title}</h4>')
        for t in (t for t in data["themes"] if t["group"] == group):
            chips = "".join(f'<span class="g4-chip {label(t[k]["state"])[1]}"><i>{name}</i><b>{label(t[k]["state"])[0]}</b>'
                            f'<span>{escape(t[k].get("where", ""))}</span></span>' for k, name in CLOCKS.items())
            chips += f'<span class="g4-chip"><i>Starts in</i><b>{escape(t["first"])}</b></span>'
            more = "".join(f"<div><b>{name}</b>" + "".join(f"<p>{lead}{escape(t[k][f])}</p>" for f, lead in (("works", ""), ("limit", "<i>Limit:</i> "))
                                                           if t[k].get(f)) + "</div>" for k, name in CLOCKS.items())
            more += f'<div><b>Starts from</b><p>{escape(t["from"])}</p></div>'
            more += f'<p class="g4-method"><a href="methods-nrm/{METHOD[t["id"]]}.html">Read the full method</a></p>'
            out.append(f'<details class="g4-haz"><summary><span class="g4-name">{t["n"]} {escape(t["name"])}<small>{escape(t["result"])}</small></span>{chips}'
                       f'</summary>\n<div class="g4-more"><div><b>Known weak spot</b><p>{escape(t["weak"])}</p><b>Next step</b>'
                       f'<p>{escape(t["next"])}</p></div>{more}</div></details>')
    out.append("</div>")
    return "\n".join(out)


def results(data: dict) -> str:
    """What the first tests found for each theme, passes and failures side by side."""
    rows = "".join(f'<tr><td data-l="Theme"><b>{escape(a)}</b></td><td data-l="Passed a first test">{escape(b, quote=False)}</td>'
                   f'<td data-l="Failed or undecided">{escape(c, quote=False)}</td></tr>' for a, b, c in data["tests"])
    return ('<div class="table-scroll g4-table fs-tests fs-w3"><table>\n<thead><tr><th>Theme</th><th>Passed a first test</th>'
            f"<th>Failed or undecided</th></tr></thead>\n<tbody>{rows}</tbody></table></div>")


def coverage(data: dict) -> str:
    """Which steps each SERVIR service covers."""
    head = "".join(f'<th scope="col">{t}</th>' for t in COVERS.values())
    rows = "".join(f'<tr><th scope="row">{escape(c["name"])}<span>{escape(c["decision"])}</span></th>' + "".join(
        f'<td class="on"><i></i><span>{t}</span></td>' if k in c["covers"] else "<td></td>" for k, t in COVERS.items())
        + "</tr>" for c in data["cases"])
    tally = Counter(k for c in data["cases"] for k in c["covers"])
    foot = "".join(f'<td{"" if tally[k] else " class=zero"}><b>{tally[k]}</b><span>{t}</span></td>' for k, t in COVERS.items())
    return (f'<table class="fs-cover"><thead><tr><th scope="col">Service, and what it helps decide</th>{head}</tr></thead>'
            f'<tbody>{rows}</tbody><tfoot><tr><th scope="row">Services that cover it</th>{foot}</tr></tfoot></table>')


def cards(data: dict) -> str:
    out = []
    for c in data["cases"]:
        # "who" carries its own bold tags
        rows = [("Who decides", c["who"].replace(" & ", " &amp; ")), ("Decision", escape(c["choice"], quote=False)), ("Tool today", escape(c["tool"])),
                ("Needs", escape(c["needs"])), ("What we can start from", escape(c["have"]))]
        body = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
        host = re.sub(r"^https?://(www\.)?", "", c["url"]).split("/")[0]
        # "see" says what the link is, for services whose own SERVIR page has gone
        link = (f'The SERVIR page for this is offline. <a href="{escape(c["url"])}">See {escape(c["see"])}</a>' if "see" in c
                else f'<a href="{escape(c["url"])}">Source: {host}</a>')
        out.append(f'<article class="g4-uc"><p class="g4-hub">{escape(c["hub"])}</p><h4>{escape(c["title"])}</h4><dl>{body}'
                   f'<div class="g4-miss"><dt>Still missing</dt><dd>{escape(c["missing"])}</dd></div></dl>'
                   f'<p class="g4-src">{link}</p></article>')
    return f'<div class="g4-ucs">{"".join(out)}</div>'


def fill(html: str, name: str, body: str) -> str:
    pattern = rf"(<!-- nrm-status:{name} -->).*?(<!-- /nrm-status:{name} -->)"
    html, n = re.subn(pattern, lambda m: f"{m[1]}\n{body}\n{m[2]}", html, flags=re.S)
    if n != 1:
        raise SystemExit(f"{PAGE.name} needs one nrm-status:{name} block, found {n}")
    return html


def section(path: Path) -> str:
    html = path.read_text()
    text = html[html.index('<section class="plan-section'):html.index("</section>") + len("</section>")]
    text = re.sub(r'href="06-nrm(?:-engineering|-themes)?\.html(#[\w-]+)"', r'href="\1"', text)
    # the one-page plan is for searching and printing, so nothing stays folded there
    text = text.replace('<details class="nf-fold"', '<details open class="nf-fold"')
    return (text.replace('href="06-nrm.html"', 'href="#nrm"')
            .replace('href="06-nrm-themes.html"', 'href="#nrm-detail"')
            .replace('href="06-nrm-engineering.html"', 'href="#nrm-engineering"'))


def main() -> None:
    data = json.loads((ROOT / "data/nrm-status.json").read_text())
    html = PAGE.read_text()
    for name, body in (("numbers", numbers(data)), ("picture", picture(data)), ("bar", status_bar(data)), ("checks", checks(data)),
                       ("starts", starts(data)), ("results", results(data)), ("coverage", coverage(data)), ("cards", cards(data)), ("matrix", matrix(data)),
                       ("date", f'Status on {data["as_of"]}.')):
        html = fill(html, name, body)
    PAGE.write_text(html)

    full = FULL.read_text()
    start = re.search(r'<section class="plan-section[^"]*" id="nrm">', full).start()
    end = re.compile(r'<section class="plan-section[^"]*" id="(?!nrm)').search(full, start).start()
    FULL.write_text(full[:start] + section(PAGE) + "\n" + section(THEMES) + "\n" + section(DETAIL) + "\n\n" + full[end:])
    print(dict(count(data)))


if __name__ == "__main__":
    main()
