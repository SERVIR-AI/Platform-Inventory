#!/usr/bin/env python3
"""Write the service inventory of the three platforms from data/platform-services.json.

    python scripts/build_platform_services.py

It fills the "Services and the MCP" section of each platform tab, the status bar
of the Global Risk tab, and the page platform-services.html. Then run
build_food_status.py and build_nrm_status.py, which copy their tabs into
full-plan.html. This script copies the Global Risk tab there itself.

Then run site-builder/build.py, which makes the public pages from source/.
"""

import json
import re
from collections import Counter
from html import escape
from pathlib import Path

from status_words import STEPS, WORDS

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "source/platform-services.html"
RISK = ROOT / "source/04-global-risk.html"
FULL = ROOT / "full-plan.html"


def services(platform: dict) -> list[dict]:
    return [s for g in platform["groups"] for s in g["services"]]


def fill(html: str, name: str, body: str) -> str:
    new, n = re.subn(rf"(<!-- platform-services:{name} -->\n).*?(<!-- /platform-services:{name} -->)",
                     lambda m: m[1] + body + "\n" + m[2], html, flags=re.S)
    if n != 1:
        raise SystemExit(f"{name}: found {n} places to fill, expected 1")
    return new


def bar(n: Counter, what: str) -> str:
    states = [s for s in WORDS if n[s]]
    total = sum(n.values())
    parts = "".join(f'<span class="{WORDS[s][1]}" style="flex-grow:{n[s]}">{n[s]}</span>' for s in states)
    key = "".join(f'<li><i class="{WORDS[s][1]}"></i><b>{n[s]}</b> {WORDS[s][0]}<span>{WORDS[s][2]}</span></li>' for s in states)
    return (f'<div class="fs-bar" role="img" aria-label="Status of {total} {what}">{parts}</div>\n<ul class="fs-key ps-key">{key}</ul>')


def steps(rows: list[dict]) -> str:
    n = Counter(s["step"] for s in rows)
    return '<ol class="ps-steps">' + "".join(
        f'<li{" class=on" if n[i] else ""}><strong>{n[i]}</strong><b>{i}. {name}</b><span>{text}</span></li>'
        for i, (name, text) in enumerate(STEPS, 1)) + "</ol>"


def row(s: dict) -> str:
    name, cls, _ = WORDS[s["test"]]
    dots = "".join(f'<i{" class=on" if i <= s["step"] else ""}></i>' for i in range(1, len(STEPS) + 1))
    return (f'<li><b>{escape(s["name"])}</b><span class="g4-chip {cls}">{name}</span>'
            f'<span class="ps-at">{dots}<em>{STEPS[s["step"] - 1][0]}</em></span><p>{escape(s["note"])}</p></li>')


def groups(platform: dict) -> str:
    out = []
    for g in platform["groups"]:
        n = Counter(s["test"] for s in g["services"])
        said = ", ".join(f"{n[k]} {WORDS[k][0].lower()}" for k in WORDS if n[k]).replace("passes", "pass" if n["passed"] > 1 else "passes")
        out.append(f'<details><summary><b>{escape(g["name"])}</b><span>{said}</span></summary>'
                   f'<ul class="ps-rows">{"".join(map(row, g["services"]))}</ul></details>')
    return '<div class="ps-list">' + "\n".join(out) + "</div>"


def section(p: dict, data: dict) -> str:
    rows = services(p)
    on = sum(s["step"] >= 4 for s in rows)
    where = "none is on the SERVIR MCP yet" if not on else f"{on} on the SERVIR MCP"
    todo = "".join(f"<li>{escape(t)}</li>" for t in p["next"])
    return f"""<div class="g4-band ps-band" id="{p["id"]}-services"><div class="wrap">
<header class="g4-head"><h3>{len(rows)} services are built, and {where}</h3><div><p>A service is one question that other software can ask our code. The MCP is the connector that lets an AI assistant use SERVIR's maps, tables and tools. A service moves toward it in five steps, and the numbers show how many sit at each one.</p></div></header>
{steps(rows)}
<div class="ps-two"><div><h4>On the MCP today, from other sources</h4><p>{escape(p["mcp_today"])}</p></div><div><h4>Next for this platform</h4><ol>{todo}</ol></div></div>
{bar(Counter(s["test"] for s in rows), "services, by test")}
{groups(p)}
<p class="ps-after">Checked on {data["mcp_checked"]}. <a href="platform-services.html">See all three platforms side by side</a></p>
</div></div>"""


def risk_bar(html: str) -> str:
    """Count the cells of the hazard table, so the bar always agrees with it."""
    by_class = {cls: key for key, (_, cls, _) in WORDS.items() if key != "each"}
    cells = re.findall(r'g4-chip ([\w-]+)"><i>(?:Now|Average year|Future climate)</i>([^<]+)', html)
    n = Counter(by_class[c] for c, _ in cells if c != "s-na")
    if wrong := [t for c, t in cells if c != "s-na" and t != WORDS[by_class[c]][0]]:
        raise SystemExit(f"Global Risk uses words that are not in status_words.py: {wrong}")
    return f'<div class="g4-barbox">{bar(n, "parts")}</div>'


def table(head: list[str], rows: list[list[str]], cls: str = "") -> str:
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "\n".join("<tr>" + "".join(f'<td data-l="{h}">{c}</td>' for h, c in zip(head, r)) + "</tr>" for r in rows)
    return f'<div class="table-scroll g4-table {cls}"><table>\n<thead><tr>{th}</tr></thead>\n<tbody>\n{tr}\n</tbody></table></div>'


def page(data: dict) -> str:
    every = [s for p in data["platforms"] for s in services(p)]
    on = sum(s["step"] >= 4 for s in every)
    by_step = table(["Platform", *(f"{i}. {n}" for i, (n, _) in enumerate(STEPS, 1)), "Pass a test in part"],
                    [[f'<b><a href="#{p["id"]}-list">{p["name"]}</a></b>',
                      *(str(sum(s["step"] == i for s in services(p))) for i in range(1, len(STEPS) + 1)),
                      f'{sum(s["test"] == "passed" for s in services(p))} of {len(services(p))}'] for p in data["platforms"]], "ps-grid")
    today = table(["Platform", "On the MCP today, from other sources", "What comes next"],
                  [[f'<b>{p["name"]}</b>', escape(p["mcp_today"]), " ".join(map(escape, p["next"]))] for p in data["platforms"]], "ps-text")
    kinds = table(["Kind", "Examples from the three platforms", "Can it go on the MCP now?"],
                  [[f"<b>{a}</b>", b, c] for a, b, c in data["belongs"]], "ps-text")
    lists = "\n".join(f'<h4 class="fs-sub" id="{p["id"]}-list">{p["name"]}</h4>\n'
                      f'{bar(Counter(s["test"] for s in services(p)), "services, by test")}\n{groups(p)}\n'
                      f'<p class="ps-after"><a href="{p["page"]}">Open the {p["name"]} tab</a></p>' for p in data["platforms"])
    words = "".join(f'<li><i class="{cls}"></i><b>{name}</b><span>{text}</span></li>' for name, cls, text in WORDS.values())
    return f"""<div class="g4-hero ps-hero"><div class="wrap"><div class="g4-intro">
<h2>Services and the SERVIR MCP</h2>
<p class="g4-dek">What Global Risk, Food Security and Natural Resource Management can already answer, and how far each service is from the shared connector.</p>
<dl class="g4-nums"><div><dt>{len(every)}</dt><dd>services that other software can call</dd></div><div><dt>{sum(s["test"] == "passed" for s in every)}</dt><dd>pass a test in part</dd></div><div><dt>{on}</dt><dd>on the SERVIR MCP so far</dd></div><div><dt>0</dt><dd>reviewed by outside experts so far</dd></div></dl>
</div></div></div>
<p class="g4-status"><span class="wrap"><b>Work in progress, not ready for decisions.</b> Tests were run by the teams that built the services. Status on {data["as_of"]}.</span></p>
<div class="g4-band"><div class="wrap">
<header class="g4-head"><h3>Every service still runs on one computer</h3><div><p>The MCP is the connector that lets an AI assistant use SERVIR's maps, tables and tools. It answers from what it already holds, and it cannot start a model yet. So a finished map can reach it sooner than the service that made it.</p></div></header>
{steps(every)}
<h4 class="fs-sub">Where each platform sits</h4>
{by_step}
<p class="ps-after">The counts are not like for like. Global Risk has a service for each hazard, while one Food Security service covers several crops.</p>
</div></div>
<div class="g4-band alt"><div class="wrap">
<header class="g4-head"><h3>What the MCP holds, and what belongs there</h3><div><p>The MCP already answers some questions in all three areas, with maps and tables from hubs, partners and public sources. Our own results would widen the places and topics it covers.</p></div></header>
{today}
<h4 class="fs-sub">What could go on it</h4>
{kinds}
</div></div>
<div class="g4-band" id="all-services"><div class="wrap">
<header class="g4-head"><h3>All {len(every)} services</h3><div><p>Open a group to see each service, its test, its step toward the MCP and where it works. "Passes in part" means that it passed somewhere, and never that it works everywhere.</p></div></header>
{lists}
</div></div>
<div class="g4-band alt" id="status-words"><div class="wrap">
<header class="g4-head"><h3>What the status words mean</h3><div><p>The three platform tabs use the same words and colours, so a colour always means the same thing.</p></div></header>
<ul class="fs-key ps-key">{words}</ul>
</div></div>"""


def main() -> None:
    data = json.loads((ROOT / "data/platform-services.json").read_text())
    for p in data["platforms"]:
        path = ROOT / "source" / p["page"]
        html = fill(path.read_text(), p["id"], section(p, data))
        if path == RISK:
            html = fill(html, "risk-bar", risk_bar(html))
        path.write_text(html)

    # the page borrows the header and menu of the Global Risk tab
    risk = RISK.read_text()
    head, tail = risk[:risk.index("<main>")], risk[risk.index("</main>"):]
    head = head.replace(' class="active"', "").replace('href="platform-services.html"', 'href="platform-services.html" class="active"')
    head = re.sub(r"<title>.*?</title>", "<title>Services and the SERVIR MCP — SERVIR Platform Inventory</title>", head)
    PAGE.write_text(head + '<main><section class="plan-section g4" id="platform-services">\n' + page(data) + "\n</section>" + tail)

    full = FULL.read_text()
    start = full.index('<section class="plan-section g4" id="global-risk">')
    end = full.index("</section>", start) + len("</section>")
    text = risk[risk.index('<section class="plan-section'):risk.index("</section>") + len("</section>")]
    text = re.sub(r'href="04-global-risk(?:-engineering)?\.html(#[\w-]+)"', r'href="\1"', text)
    text = text.replace('href="04-global-risk-engineering.html"', 'href="#global-risk-engineering"')
    FULL.write_text(full[:start] + text + full[end:])
    for p in data["platforms"]:
        print(p["name"], len(services(p)), dict(Counter(s["test"] for s in services(p))))


if __name__ == "__main__":
    main()
