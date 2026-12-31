"""Check the built pages: every link, anchor and file exists, no id is used twice, and the wording rules hold.

    python scripts/check_site.py

Run it after site-builder/build.py. It exits with an error if anything is wrong.
"""
from __future__ import annotations

import html
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
BUILT = re.compile(r"<!-- Made by site-builder")
# Words and marks the SERVIR Design System leaves out of page text, and names that never go on the public site.
BANNED = ["—", "–", "·", "→", "§", "Global Collaborative", "First Street", "RiskLayer"]


def text_of(page: str) -> str:
    page = re.sub(r"<!--.*?-->|<(code|pre|script|style|svg)\b.*?</\1>", " ", page, flags=re.S)
    page = re.sub(r'<(\w+) class="[^"]*\bcontract\b[^"]*".*?</\1>', " ", page, flags=re.S)  # example code
    return html.unescape(re.sub(r"<[^>]+>", " ", page))


def main() -> int:
    everything = {p: p.read_text(encoding="utf-8") for p in [*ROOT.glob("*.html"), *ROOT.glob("methods*/*.html")]}
    ids = {p: set(re.findall(r'\s(?:id|name)="([^"]+)"', t)) for p, t in everything.items()}
    built = {p: t for p, t in everything.items() if BUILT.search(t[:300])}
    wrong = []
    for page, text in built.items():
        name = page.relative_to(ROOT)
        wrong += [f"{name}: id used twice: {i}" for i, n in Counter(re.findall(r'\sid="([^"]+)"', text)).items() if n > 1]
        for link in {html.unescape(x) for x in re.findall(r'(?:href|src)="([^"]*)"', text) + re.findall(r"url\(([^)]+)\)", text)}:
            if re.match(r"[a-z]+:", link):
                continue
            file, _, anchor = link.partition("#")
            target = (page.parent / file.split("?")[0]).resolve() if file else page
            if not target.is_file():
                wrong.append(f"{name}: no such file: {link}")
            elif anchor and target in ids and unquote(anchor) not in ids[target]:
                wrong.append(f"{name}: no such part: {link}")
        words = text_of(text).lower()
        wrong += [f"{name}: remove {b!r}" for b in BANNED if b.lower() in words]
    print("\n".join(wrong) or f"{len(built)} pages checked, nothing wrong.")
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main())
