#!/usr/bin/env python3
"""Write the Food Security dashboard from data/food-security-status.json.

    python scripts/build_food_status.py

Edit the JSON when a status changes, then run this. The build stops if
the picture leaves out an item. It fills the parts of
source/05-food-security.html between "food-status" comments, and copies both Food
Security sections into full-plan.html with links that stay on that page.

Then run site-builder/build.py, which makes the public pages from source/.
"""

import json
import re
from collections import Counter
from html import escape
from pathlib import Path

from status_words import word

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "source/05-food-security.html"
DETAIL = ROOT / "source/05-food-security-engineering.html"
FULL = ROOT / "full-plan.html"

# state: label, colour class, meaning
STATES = {
    "live": word("live"),
    "passed": word("passed", meaning="passes its test in some places, seasons or crops, and not in others"),
    "runs": word("runs", meaning="gives real results that have not been tested yet"),
    "held": word("failed"),
    "started": word("wait", meaning="built, and has run only on sample data"),
    "none": word("none"),
}
NOT_PLANNED = ("Not planned", "s-na")
CLOCKS = {"map": "Where it grows", "now": "How it is doing", "season": "What it will give", "climate": "As it warms"}
SCALES = {"global": "Every country", "regional": "Several countries", "local": "One country or smaller"}
COVERS = {"field": "Field, crop", "farm": "Farm care", "pests": "Pests", "harvest": "Harvest", "chain": "Mills, roads",
          "people": "People", "climate": "Warmer climate"}
METHODS = {"Pasture": "rangeland", "Roads and markets": "roads-trade-and-prices", "Irrigation": "farm-management",
           "Fertilizer": "farm-management", "Till or no till": "farm-management", "Pests and disease": "disease-and-pests",
           "Where crops will suit": "crops-in-a-warmer-climate"}
VERBS = {"live": "live", "passed": "pass in part", "runs": "run", "held": "failed", "started": "waiting for data",
         "none": "not built", "na": "not planned"}


def label(state: str) -> tuple[str, str]:
    return NOT_PLANNED if state == "na" else STATES[state][:2]


def method(name: str, link: str = "Read the full method") -> str:
    """The methods page of a crop or block, where there is one."""
    slug = METHODS.get(name, re.sub(r"\W+", "-", name.lower()))
    there = (ROOT / f"source/methods-food/{slug}.html").exists()
    return f'<p class="g4-method"><a href="methods-food/{slug}.html">{link}</a></p>' if there else ""


def count(data: dict) -> Counter:
    tally = Counter(i["state"] for link in data["links"] for i in link["items"])
    tally.update(c[clock]["state"] for c in data["crops"] for clock in CLOCKS)
    return tally


def numbers(data: dict) -> str:
    n = count(data)
    total = sum(n[s] for s in STATES)
    real = n["live"] + n["passed"] + n["runs"] + n["held"]
    cells = [(total, "parts in the plan"), (real, "already run on real data"),
             (n["passed"], "pass a test in part, and none in full"), (0, "reviewed by a local expert so far")]
    return '<dl class="g4-nums">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in cells) + "</dl>"


def status_bar(data: dict) -> str:
    n = count(data)
    total = sum(n[s] for s in STATES)
    bar = "".join(f'<span class="{STATES[s][1]}" style="flex-grow:{n[s]}">{n[s]}</span>' for s in STATES if n[s])
    key = "".join(f'<li><button type="button" data-f="{s}" aria-pressed="false"><i class="{cls}"></i><b>{n[s]}</b> {name}</button>'
                  f"<span>{meaning}</span></li>" for s, (name, cls, meaning) in STATES.items())
    return f'<div class="fs-bar" role="img" aria-label="Status of {total} parts">{bar}</div>\n<ul class="fs-key">{key}</ul>'


def checks(data: dict) -> str:
    """The four checks a part has to get through, and how many are through each."""
    n = count(data)
    total = sum(n[s] for s in STATES)
    rows = [(n["live"] + n["passed"] + n["runs"] + n["held"], "It runs on real data",
             "In at least one real place. The rest have run only on sample data, or are not built."),
            (n["live"], "It runs inside SERVIR",
             "Only the answers already on the SERVIR platform. The new models run in a development workspace for now."),
            (n["passed"], "It passes its own test",
             "All of these pass only in part, meaning in some places, seasons or crops. None passes everywhere."),
            (n["live"], "It goes live",
             "A local reviewer has to see each new result first. None has been reviewed or sent yet.")]
    return '<ol class="fs-checks">' + "".join(
        f'<li><strong>{a} <small>of {total}</small></strong><span class="fs-meter"><i style="width:{100 * a / total:.1f}%"></i></span>'
        f"<h5>{b}</h5><p>{c}</p></li>" for a, b, c in rows) + "</ol>"


def facts(part: dict) -> str:
    """Where a part has run, what works and its limit."""
    rows = "".join(f"<div><dt>{t}</dt><dd>{escape(part[k])}</dd></div>"
                   for k, t in (("where", "Where"), ("works", "Works"), ("limit", "Limit")) if part.get(k))
    return f'<dl class="fs-facts">{rows}</dl>' if rows else ""


def scales(parts: list[dict]) -> list[str]:
    """Where real results exist. Parts that have run only on sample data do not count."""
    return [s for s in SCALES if any(s in p.get("scale", []) and p["state"] not in ("started", "none") for p in parts)]


def scale_bar(parts: list[dict]) -> str:
    on = scales(parts)
    if not on:
        return ""
    cells = "".join(f'<li class="on">{t}</li>' if s in on else f"<li>{t}<span>not at this scale</span></li>" for s, t in SCALES.items())
    return f'<h5>Scale it works at</h5><ul class="fs-scales">{cells}</ul>'


def pieces(data: dict) -> str:
    """Every piece being built, in the project's own groups, with one square for each part."""
    items = {i["name"]: i for link in data["links"] for i in link["items"]}
    crops = {c["name"]: c for c in data["crops"]}
    used, out = Counter(), []
    for g in data["pieces"]:
        rows = ""
        for piece in g["items"]:
            if piece.get("crop"):
                parts = [{"name": t, **crops[piece["name"]][k]} for k, t in CLOCKS.items() if crops[piece["name"]][k]["state"] != "na"]
            else:
                parts = [items[n] for n in piece["parts"]]
                used.update(piece["parts"])
            words = ", ".join(f'{p["name"]}: {label(p["state"])[0]}' for p in parts)
            squares = "".join(f'<i class="{label(p["state"])[1]}" title="{escape(p["name"])}: {label(p["state"])[0]}"></i>' for p in parts)
            rows += (f'<li><b>{escape(piece["name"])}</b><span class="fs-squares" role="img" aria-label="{escape(words)}">{squares}</span>'
                     f'<span>{escape(piece["does"])}</span></li>')
        out.append(f'<div><h5>{g["group"]}</h5><ul>{rows}</ul></div>')
    if wrong := [n for n in items if used[n] != 1]:
        raise SystemExit(f"The list of pieces misses or repeats {', '.join(wrong)}")
    n = sum(len(g["items"]) for g in data["pieces"])
    return (f'<details class="fs-pieces"><summary>Every piece being built: {n} pieces in {len(data["pieces"])} groups</summary>\n'
            f'<p>The groups and names are the ones the project uses. Each square is one part, in the colors of the dashboard.</p>\n'
            f'<div class="fs-groups">{"".join(out)}</div></details>')


def block_groups(data: dict, block: dict) -> list[tuple[str, list[dict]]]:
    """What a block holds. Each group has a name and its parts: one part, or one per crop.

    Parts are named items, or crops as "question:which".
    """
    items = {i["name"]: i for link in data["links"] for i in link["items"]}
    groups = []
    for ref in block["parts"]:
        if ":" not in ref:
            groups.append((ref, [items[ref]]))
            continue
        clock, which = ref.split(":")
        parts = [{**c[clock], "name": c["name"], "note": c[clock].get("short", "")}
                 for c in data["crops"] if which in ("all", c["name"])]
        if len(parts) == 1:
            parts[0]["name"] = f"{which}, {CLOCKS[clock].lower()}"
            groups.append((parts[0]["name"], parts))
        else:
            groups.append((CLOCKS[clock] + ", by crop", parts))
    return groups


def group_tile(name: str, parts: list[dict]) -> str:
    """One colored tile for a part, or a row of squares for a set of crops."""
    if len(parts) == 1:
        text, cls = label(parts[0]["state"])
        return (f'<span class="fs-part {cls}" data-s="{parts[0]["state"]}"><b>{escape(name)}</b><em>{text}</em>'
                f'<span>{escape(parts[0]["note"])}</span></span>')
    squares = "".join(f'<i class="{label(p["state"])[1]}" data-s="{p["state"]}" title="{escape(p["name"])}: {label(p["state"])[0]}"></i>'
                      for p in parts)
    tally = Counter(p["state"] for p in parts)
    words = ", ".join(f"{tally[s]} {word}" for s, word in VERBS.items() if tally[s])
    return f'<span class="fs-part fs-set"><b>{escape(name)}</b><span class="fs-squares">{squares}</span><span>{words}</span></span>'


def examples(data: dict, block: dict) -> str:
    """SERVIR services that already do what a block does, then other tools."""
    cases = {c["id"]: c for c in data["cases"]}
    # a service whose own page has gone is named without a link
    named = {i: f'<a href="{escape(c["url"])}">{escape(c["name"])}</a>' if c.get("url") else escape(c["name"]) for i, c in cases.items()}
    rows = [f'<li>{named[i]}: {escape(cases[i]["decision"])}</li>'
            for i in block.get("cases", [])] + [
        f'<li><a href="{escape(o["url"])}">{escape(o["name"])}</a>: {escape(o["note"])}</li>' if isinstance(o, dict) else f"<li>{escape(o)}</li>"
        for o in block.get("others", [])]
    return f'<ul class="fs-ex-list">{"".join(rows)}</ul>' if rows else f'<p>{escape(block["example"])}.</p>'


def coverage(data: dict) -> str:
    """Which steps of the chain each SERVIR service covers."""
    head = "".join(f'<th scope="col">{t}</th>' for t in COVERS.values())
    rows = "".join(f'<tr><th scope="row">{escape(c["name"])}<span>{escape(c["decision"])}</span></th>' + "".join(
        f'<td class="on"><i></i><span>{t}</span></td>' if k in c["covers"] else "<td></td>" for k, t in COVERS.items())
        + "</tr>" for c in data["cases"])
    tally = Counter(k for c in data["cases"] for k in c["covers"])
    foot = "".join(f'<td{"" if tally[k] else " class=zero"}><b>{tally[k]}</b><span>{t}</span></td>' for k, t in COVERS.items())
    return (f'<table class="fs-cover"><thead><tr><th scope="col">Service, and what it helps decide</th>{head}</tr></thead>'
            f'<tbody>{rows}</tbody><tfoot><tr><th scope="row">Services that cover it</th>{foot}</tr></tfoot></table>')


def picture(data: dict) -> str:
    rows, panels, shown = [], [], set()

    def tile(block: dict, climate: dict | None = None) -> str:
        groups = block_groups(data, block)
        parts = [p for _, group in groups for p in group]
        shown.update(p["name"] for p in parts)
        slug = "fs-b-" + re.sub(r"\W+", "-", block["title"].lower())
        lines = f'<span class="fs-ex">{escape(block["example"])}</span>' if "example" in block else ""
        if on := scales(parts):
            lines += f'<span class="fs-sc">{SCALES[on[0]] if len(on) == 1 else "Every country, down to one" if len(on) == 3 or on == ["global", "local"] else " and ".join(SCALES[s].lower() for s in on).capitalize()}</span>'
        rowset = "".join(f'<li><b>{escape(p["name"])}</b><em class="{label(p["state"])[1]}">{label(p["state"])[0]}</em>{facts(p)}</li>'
                         for p in parts)
        extra = f'<h5>The question for 2050</h5><p>{escape(block["question"])}</p>' if "question" in block else ""
        if climate:
            extra = (f'<h5>Examples</h5>{examples(data, block)}'
                     f'<h5>As the climate changes</h5><p>{escape(climate["question"])}</p>')
        panels.append(f'<div class="fs-panel" id="{slug}" popover><button type="button" popovertarget="{slug}" '
                      f'popovertargetaction="hide">Close</button><h4>{escape(block["title"])}</h4><p>{escape(block["does"])}</p>'
                      f'{scale_bar(parts)}<h5>Status</h5><ul>{rowset}</ul>{extra}{method(block["title"])}</div>')
        if groups[0][0] == block["title"]:  # the block is its only part, so the block itself takes the color
            text, cls = label(parts[0]["state"])
            return (f'<button type="button" class="fs-block fs-part {cls}" data-s="{parts[0]["state"]}" popovertarget="{slug}">'
                    f'<b>{escape(block["title"])}</b>{lines}<em>{text}</em><span>{escape(parts[0]["note"])}</span></button>')
        return (f'<button type="button" class="fs-block" popovertarget="{slug}"><b>{escape(block["title"])}</b>{lines}'
                f'<span class="fs-parts">{"".join(group_tile(*g) for g in groups)}</span></button>')

    for step, r in enumerate(data["picture"], 1):
        rows.append(f'<div class="fs-stage"><i>{step}</i><h4>{escape(r["name"])}</h4><p>{escape(r["note"])}</p></div>'
                    f'<div class="fs-blocks">{"".join(tile(b, r["climate"]) for b in r["blocks"])}</div>'
                    f'<div class="fs-clim">{tile(r["climate"])}</div>'
                    + (f'<p class="fs-then">{escape(r["then"])}</p>' if "then" in r else ""))
    # Items that no block names support every step, so their groups go below the picture.
    under = []
    for link in data["links"]:
        left = [i for i in link["items"] if i["name"] not in shown]
        if left and len(left) < len(link["items"]):
            raise SystemExit(f'The picture leaves out {", ".join(i["name"] for i in left)}')
        if left:
            under.append(f'<div class="fs-row"><div class="fs-link"><h4>{escape(link["name"])}</h4><p>{escape(link["question"])}</p></div>'
                         f'<div class="fs-tiles">{"".join(group_tile(i["name"], [i]) for i in left)}</div></div>')
    return ('<div class="fs-board" id="fs-board">\n<div class="fs-flow">\n<h4 class="fs-climhead">Climate change</h4>\n' + "\n".join(rows)
            + '\n</div>\n<div class="fs-under">\n' + "\n".join(under) + "\n</div>\n</div>\n" + "\n".join(panels))


def matrix(data: dict) -> str:
    out = ['<div class="g4-matrix fs-matrix">', '<div class="g4-cols" aria-hidden="true"><span>Crop, and main result so far</span>'
           + "".join(f"<span>{t}</span>" for t in CLOCKS.values()) + "</div>"]
    for kind, title in (("staple", "Food crops, soy and pasture"), ("tree", "Tree crops")):
        out.append(f'<h4 class="g4-group">{title}</h4>')
        for c in (c for c in data["crops"] if c["kind"] == kind):
            chips = "".join(f'<span class="g4-chip {label(c[k]["state"])[1]}"><i>{t}</i><b>{label(c[k]["state"])[0]}</b>'
                            f'<span>{escape(c[k].get("where", ""))}</span></span>' for k, t in CLOCKS.items())
            more = "".join(f"<div><b>{t}</b>" + "".join(f"<p>{lead}{escape(c[k][f])}</p>" for f, lead in (("works", ""), ("limit", "<i>Limit:</i> "))
                                                        if c[k].get(f)) + "</div>" for k, t in CLOCKS.items())
            out.append(f'<details class="g4-haz"><summary><span class="g4-name">{escape(c["name"])}<small>{escape(c["result"])}</small></span>{chips}'
                       f'</summary>\n<div class="g4-more"><div><b>Known weak spot</b><p>{escape(c["weak"])}</p><b>Next step</b>'
                       f'<p>{escape(c["next"])}</p></div>{more}{method(c["name"])}</div></details>')
    out.append("</div>")
    return "\n".join(out)


def fill(html: str, name: str, body: str) -> str:
    pattern = rf"(<!-- food-status:{name} -->).*?(<!-- /food-status:{name} -->)"
    html, n = re.subn(pattern, lambda m: f"{m[1]}\n{body}\n{m[2]}", html, flags=re.S)
    if n != 1:
        raise SystemExit(f"{PAGE.name} needs one food-status:{name} block, found {n}")
    return html


def section(path: Path) -> str:
    html = path.read_text()
    text = html[html.index('<section class="plan-section'):html.index("</section>") + len("</section>")]
    text = re.sub(r'href="05-food-security(?:-engineering)?\.html(#[\w-]+)"', r'href="\1"', text)
    return (text.replace('href="05-food-security.html"', 'href="#food-security"')
            .replace('href="05-food-security-engineering.html"', 'href="#food-security-engineering"'))


def main() -> None:
    data = json.loads((ROOT / "data/food-security-status.json").read_text())
    html = PAGE.read_text()
    for name, body in (("numbers", numbers(data)), ("picture", picture(data)), ("bar", status_bar(data)), ("checks", checks(data)),
                       ("pieces", pieces(data)), ("coverage", coverage(data)), ("matrix", matrix(data)),
                       ("date", f'Status on {data["as_of"]}.')):
        html = fill(html, name, body)
    PAGE.write_text(html)

    full = FULL.read_text()
    start = re.search(r'<section class="plan-section[^"]*" id="food-security">', full).start()
    end = re.search(r'<section class="plan-section[^"]*" id="nrm">', full).start()
    FULL.write_text(full[:start] + section(PAGE) + "\n" + section(DETAIL) + "\n\n" + full[end:])
    print(dict(count(data)))


if __name__ == "__main__":
    main()
