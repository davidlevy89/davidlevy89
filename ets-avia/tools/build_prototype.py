#!/usr/bin/env python3
"""Build the clickable prototype from the site pages.

    python3 ets-avia/tools/build_prototype.py OUT_DIR

The pages keep their real URLs (/airlines, /groups). This writes a flat copy in
which those links work without a server, inside a shell that switches pages,
widths and shows what is still missing.
"""
import json, re, shutil, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
PAGES = [
    ("home", "", "עמוד הבית"), ("airlines", "airlines", "חברות תעופה"),
    ("vietjet-vietnam", "vietjet-vietnam", "עמוד חברה (Vietjet)"), ("euroairlines", "euroairlines", "Euroairlines"),
    ("thai-vietjet", "thai-vietjet", "Thai Vietjet"), ("cebupacific", "cebupacific", "Cebu Pacific"),
    ("spicejet", "spicejet", "SpiceJet (מושבתת)"),
    ("avia-net", "avia-net", "AVIA NET"),
    ("groups", "groups", "קבוצות"), ("rail", "rail", "רכבות בעולם"),
    ("private-flights", "private-flights", "טיסות פרטיות"), ("lounges", "lounges", "טרקליני VIP"),
    ("tours", "tours", "טיולים מאורגנים"), ("about", "about", "אודות"),
    ("faq", "faq", "שאלות נפוצות"), ("newsletter", "newsletter", "ניוזלטר לסוכנים"),
]
BY_PATH = {path: pid for pid, path, _ in PAGES}


def link(m):
    path, _, anchor = m.group(1).partition("#")
    path = path.split("?")[0].strip("/")
    if path not in BY_PATH:
        return f'href="#" data-missing="/{path}"'
    pid = BY_PATH[path]
    return f'href="{pid}.html{"#" + anchor if anchor else ""}" data-go="{pid}" data-at="{anchor}"'


def main(out):
    p = out / "p"
    p.mkdir(parents=True, exist_ok=True)
    for css in [*SITE.glob("*.css"), *SITE.glob("*/*.css")]:
        shutil.copy(css, p / css.name)
    shutil.copy(SITE / "tools/nav.js", p / "nav.js")
    for pid, path, _ in PAGES:
        t = (SITE / path / "index.html").read_text(encoding="utf-8")
        t = t.replace('href="../', 'href="').replace("<html ", f'<html data-page="{pid}" ', 1)
        t = re.sub(r'href="(/[^"]*)"', link, t)
        # Links drawn by a page's own script are handled in nav.js when clicked
        t = t.replace("</body>", '<script src="nav.js"></script>\n</body>')
        (p / f"{pid}.html").write_text(t, encoding="utf-8")
    shell = (SITE / "tools/shell.html").read_text(encoding="utf-8")
    pages = json.dumps([{"id": i, "name": n} for i, _, n in PAGES], ensure_ascii=False)
    (out / "index.html").write_text(shell.replace("/*PAGES*/[]", pages), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
