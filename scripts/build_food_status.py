#!/usr/bin/env python3
"""Write the Food Security dashboard from data/food-security-status.json.

    python scripts/build_food_status.py

Edit the JSON when a status changes, then run this. The build stops if
the picture leaves out an item. It fills the parts of
05-food-security.html between "food-status" comments, and copies both Food
Security sections into full-plan.html with links that stay on that page.
"""

import json
import re
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "05-food-security.html"
DETAIL = ROOT / "05-food-security-engineering.html"
FULL = ROOT / "full-plan.html"

# state: label, colour class, meaning
STATES = {
    "live": ("Live", "fs-live", "in use on the public platform"),
    "passed": ("Passed its test", "s-live", "works on real data, and beat a simple guess on past years in at least one place"),
    "runs": ("Runs on real data", "s-partner", "gives real results that are not proven yet"),
    "held": ("Held back", "s-gap", "tested and failed, so its results are not used"),
    "started": ("Started", "s-build", "code exists, with no real result yet"),
    "none": ("Not built", "fs-none", "planned, no code yet"),
}
NOT_PLANNED = ("Not planned", "s-na")
CLOCKS = {"now": "This season", "season": "Harvest forecast", "climate": "Warmer climate"}
COVERS = {"field": "Field, crop", "farm": "Farm care", "pests": "Pests", "harvest": "Harvest", "chain": "Mills, roads",
          "people": "People", "climate": "Warmer climate"}
SHORT = {"passed": "Passed", "runs": "Runs", "held": "Held back"}
VERBS = {"live": "live", "passed": "passed", "runs": "run on real data", "held": "held back", "started": "started",
         "none": "not built", "na": "not planned"}


def label(state: str) -> tuple[str, str]:
    return NOT_PLANNED if state == "na" else STATES[state][:2]


def count(data: dict) -> Counter:
    tally = Counter(i["state"] for link in data["links"] for i in link["items"])
    tally.update(c[clock]["state"] for c in data["crops"] for clock in CLOCKS)
    return tally


def numbers(data: dict) -> str:
    n = count(data)
    total = sum(n[s] for s in STATES)
    real = n["live"] + n["passed"] + n["runs"] + n["held"]
    cells = [(total, "parts in the plan"), (real, "already run on real data"),
             (n["passed"], "passed a test on past years"), (0, "reviewed by a local expert so far")]
    return '<dl class="g4-nums">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in cells) + "</dl>"


def status_bar(data: dict) -> str:
    n = count(data)
    total = sum(n[s] for s in STATES)
    bar = "".join(f'<span class="{STATES[s][1]}" style="flex-grow:{n[s]}">{n[s]}</span>' for s in STATES if n[s])
    key = "".join(f'<li><button type="button" data-f="{s}" aria-pressed="false"><i class="{cls}"></i><b>{n[s]}</b> {name}</button>'
                  f"<span>{meaning}</span></li>" for s, (name, cls, meaning) in STATES.items())
    return f'<div class="fs-bar" role="img" aria-label="Status of {total} parts">{bar}</div>\n<ul class="fs-key">{key}</ul>'


def block_groups(data: dict, block: dict) -> list[tuple[str, list[dict]]]:
    """What a block holds. Each group has a name and its parts: one part, or one per crop.

    Parts are named items, crops as "clock:which", or written in the block.
    """
    items = {i["name"]: i for link in data["links"] for i in link["items"]}
    groups, own = [], [p for p in block["parts"] if isinstance(p, dict)]
    if own:
        groups.append((block.get("crops", own[0]["name"]), own))
    for ref in (p for p in block["parts"] if isinstance(p, str)):
        if ":" not in ref:
            groups.append((ref, [items[ref]]))
            continue
        clock, which = ref.split(":")
        parts = [{"name": c["name"], "state": c[clock]["state"], "note": c[clock].get("short", c[clock]["text"])}
                 for c in data["crops"] if which in ("all", c["name"])]
        if len(parts) == 1:
            parts[0]["name"] = f"{which}, {CLOCKS[clock].lower()}"
            groups.append((parts[0]["name"], parts))
        else:
            groups.append((f"Eleven crops, {CLOCKS[clock].lower()}", parts))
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
    rows = [f'<li><a href="{escape(cases[i]["url"])}">{escape(cases[i]["name"])}</a>: {escape(cases[i]["decision"])}</li>'
            for i in block.get("cases", [])] + [f"<li>{escape(o)}</li>" for o in block.get("others", [])]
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
        lines = "".join(f'<span class="{c}">{escape(block[k])}</span>' for k, c in (("example", "fs-ex"), ("scale", "fs-sc")) if block.get(k))
        rowset = "".join(f'<li><b>{escape(p["name"])}</b><em class="{label(p["state"])[1]}">{label(p["state"])[0]}</em>'
                         f'<span>{escape(p["note"].rstrip("."))}.</span></li>' for p in parts)
        extra = f'<h5>The question for 2050</h5><p>{escape(block["question"])}</p>' if "question" in block else ""
        if climate:
            extra = (f'<h5>Examples</h5>{examples(data, block)}'
                     f'<h5>As the climate changes</h5><p>{escape(climate["question"])}</p>')
        panels.append(f'<div class="fs-panel" id="{slug}" popover><button type="button" popovertarget="{slug}" '
                      f'popovertargetaction="hide">Close</button><h4>{escape(block["title"])}</h4><p>{escape(block["does"])}</p>'
                      f'<h5>Status</h5><ul>{rowset}</ul>{extra}</div>')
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
    maps = next(b for r in data["picture"] for b in r["blocks"] if b["title"] == "Crop type")["parts"]
    grows = {m["name"]: f'{STATES[m["state"]][0]}. {m["note"]}.' for m in maps}
    out = ['<div class="g4-matrix fs-matrix">', '<div class="g4-cols" aria-hidden="true"><span>Crop</span>'
           + "".join(f"<span>{t}</span>" for t in CLOCKS.values()) + "<span>Main result so far</span></div>"]
    for kind, title in (("staple", "Food crops, soy and pasture"), ("tree", "Tree crops")):
        out.append(f'<h4 class="g4-group">{title}</h4>')
        for c in (c for c in data["crops"] if c["kind"] == kind):
            chips = "".join(f'<span class="g4-chip {label(c[k]["state"])[1]}"><i>{t}</i>'
                            f'{SHORT.get(c[k]["state"], label(c[k]["state"])[0])}</span>' for k, t in CLOCKS.items())
            more = [("Where it grows", grows[c["name"]])] if c["name"] in grows else []
            more += [(t, c[k]["text"]) for k, t in CLOCKS.items()]
            more += [("Main result", c["result"] + "."), ("Known weak spot", c["weak"]), ("Next step", c["next"])]
            out.append(f'<details class="g4-haz"><summary><span class="g4-name">{escape(c["name"])}</span>{chips}'
                       f'<span class="g4-res">{escape(c["result"])}</span></summary>\n<div class="g4-more">'
                       + "".join(f"<div><b>{t}</b><p>{escape(x)}</p></div>" for t, x in more) + "</div></details>")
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
    for name, body in (("numbers", numbers(data)), ("picture", picture(data)), ("bar", status_bar(data)), ("coverage", coverage(data)), ("matrix", matrix(data)),
                       ("date", f'Status on {data["as_of"]}.')):
        html = fill(html, name, body)
    PAGE.write_text(html)

    full = FULL.read_text()
    start = re.search(r'<section class="plan-section[^"]*" id="food-security">', full).start()
    end = full.index('<section class="plan-section" id="nrm">')
    FULL.write_text(full[:start] + section(PAGE) + "\n" + section(DETAIL) + "\n\n" + full[end:])
    print(dict(count(data)))


if __name__ == "__main__":
    main()
