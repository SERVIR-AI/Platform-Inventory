#!/usr/bin/env python3
"""Write the Food Security dashboard from data/food-security-status.json.

    python scripts/build_food_status.py

Edit the JSON when a status changes, then run this. It fills the parts of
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


def crop_tile(data: dict, clock: str) -> str:
    squares = "".join(f'<i class="{label(c[clock]["state"])[1]}" data-s="{c[clock]["state"]}" '
                      f'title="{escape(c["name"])}: {label(c[clock]["state"])[0]}"></i>' for c in data["crops"])
    tally = Counter(c[clock]["state"] for c in data["crops"])
    words = ", ".join(f"{tally[s]} {word}" for s, word in VERBS.items() if tally[s])
    return (f'<a class="fs-tile fs-crops" href="#fs-crops"><b>Eleven crops, {CLOCKS[clock].lower()}</b>'
            f'<span class="fs-squares">{squares}</span><span>{words}</span></a>')


def board(data: dict) -> str:
    n = count(data)
    total = sum(n[s] for s in STATES)
    bar = "".join(f'<span class="{STATES[s][1]}" style="flex-grow:{n[s]}">{n[s]}</span>' for s in STATES if n[s])
    key = "".join(f'<li><button type="button" data-f="{s}" aria-pressed="false"><i class="{cls}"></i><b>{n[s]}</b> {name}</button>'
                  f"<span>{meaning}</span></li>" for s, (name, cls, meaning) in STATES.items())
    rows = []
    for link in data["links"]:
        tiles = [crop_tile(data, link["crops"])] if link["crops"] else []
        for i in link["items"]:
            name, cls = label(i["state"])
            tiles.append(f'<div class="fs-tile {cls}" data-s="{i["state"]}"><b>{escape(i["name"])}</b>'
                         f'<em>{name}</em><span>{escape(i["note"])}</span></div>')
        rows.append(f'<div class="fs-row"><div class="fs-link"><h4>{escape(link["name"])}</h4><p>{escape(link["question"])}</p></div>'
                    f'<div class="fs-tiles">{"".join(tiles)}</div></div>')
    return (f'<div class="fs-bar" role="img" aria-label="Status of {total} parts">{bar}</div>\n<ul class="fs-key">{key}</ul>\n'
            f'<div class="fs-board" id="fs-board">\n' + "\n".join(rows) + "\n</div>")


def matrix(data: dict) -> str:
    out = ['<div class="g4-matrix fs-matrix">', '<div class="g4-cols" aria-hidden="true"><span>Crop</span>'
           + "".join(f"<span>{t}</span>" for t in CLOCKS.values()) + "<span>Main result so far</span></div>"]
    for kind, title in (("staple", "Food crops, soy and pasture"), ("tree", "Tree crops")):
        out.append(f'<h4 class="g4-group">{title}</h4>')
        for c in (c for c in data["crops"] if c["kind"] == kind):
            chips = "".join(f'<span class="g4-chip {label(c[k]["state"])[1]}"><i>{t}</i>'
                            f'{SHORT.get(c[k]["state"], label(c[k]["state"])[0])}</span>' for k, t in CLOCKS.items())
            more = [(t, c[k]["text"]) for k, t in CLOCKS.items()]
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
    for name, body in (("numbers", numbers(data)), ("board", board(data)), ("matrix", matrix(data)),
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
