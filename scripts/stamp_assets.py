#!/usr/bin/env python3
"""Add a version to every style and script link, so browsers never pair a new page with an old file.

    python scripts/stamp_assets.py

Run it after any change to a .css or .js file in assets/. The version is a hash of the file's content.
"""

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r'((?:href|src)="(?:\.\./)?)(assets/(?:site/)?[\w.-]+\.(?:css|js))(?:\?v=\w+)?(")')


def stamp(match: re.Match) -> str:
    version = hashlib.sha256((ROOT / match[2]).read_bytes()).hexdigest()[:8]
    return f"{match[1]}{match[2]}?v={version}{match[3]}"


def main() -> None:
    for page in sorted([*ROOT.glob("*.html"), *ROOT.glob("methods/*.html")]):
        old = page.read_text(encoding="utf-8")
        new = LINK.sub(stamp, old)
        if new != old:
            page.write_text(new, encoding="utf-8")
            print("updated", page.relative_to(ROOT))


if __name__ == "__main__":
    main()
