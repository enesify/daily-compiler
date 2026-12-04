#!/usr/bin/env python3
"""Paylaşım kartları (og:image, 1200x630) üretir.

    python3 tools/og.py 2026-12-04    # o sayının kartı: assets/og/2026-12-04.png
    python3 tools/og.py --genel       # sayı dışı sayfaların kartı: assets/og.png
    python3 tools/og.py --hepsi       # bütün sayılar ve genel kart

Kart sitenin kendi logosu, yazı tipleri ve açık tema renkleriyle çizilir; slogan ve
renkler build.py ve assets/style.css'ten okunduğu için onlar değişince kartlar da
yeniden üretilir (build.py kartı bulamazsa genel kartı kullanır).
"""
import glob
import json
import os
import re
import sys
import tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from build import logo, date_parts, TAGLINE, TAGLINE_B, esc  # noqa: E402

CSS = open(os.path.join(KOK, "assets", "style.css"), encoding="utf-8").read()


def renk(ad):
    """Açık temadaki :root değişkeni."""
    return re.search(r"--" + ad + r":(#[0-9A-Fa-f]{6})", CSS).group(1)


FONTLAR = "\n".join(l.replace("url(fonts/", "url(file://" + os.path.join(KOK, "assets", "fonts") + "/")
                    for l in CSS.split("\n") if l.startswith("@font-face"))


def sayfa(ic):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{FONTLAR}
html,body{{margin:0;width:1200px;height:630px;background:{renk('paper')};color:{renk('ink')}}}
.c{{width:1200px;height:630px;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.logo{{width:800px;height:auto;fill:{renk('ink')}}}
.r{{width:860px;border-top:3px solid {renk('ink')};margin:44px 0 26px}}
.t{{font:600 30px 'IBM Plex Sans Condensed'}}
.s{{font:400 25px 'IBM Plex Sans Condensed';color:{renk('ink-soft')};margin-top:10px}}
.row{{display:flex;gap:22px;align-items:center}}
.n{{font:500 24px 'IBM Plex Mono';color:{renk('accent')};border:2px solid {renk('accent')};border-radius:5px;padding:6px 12px}}
.d{{font:600 34px 'IBM Plex Sans Condensed'}}
.d span{{font-weight:400;color:{renk('ink-soft')}}}
</style></head><body><div class="c">{ic}</div></body></html>"""


def genel():
    return sayfa(f"{logo('full')}<div class='r'></div><div class='t'>{esc(TAGLINE_B)}</div>"
                 f"<div class='s'>{esc(TAGLINE)} · dailycompiler.com</div>")


def sayi(cur):
    tarih, gun = date_parts(cur)
    no = f"Sayı {int(cur.get('number') or 0):03d}"
    return sayfa(f"{logo('full')}<div class='r'></div><div class='row'><span class='n'>{esc(no)}</span>"
                 f"<span class='d'>{esc(tarih)}{' <span>· ' + esc(gun) + '</span>' if gun else ''}</span></div>"
                 f"<div class='s' style='margin-top:18px'>{esc(TAGLINE_B)} · {esc(TAGLINE)}</div>")


def ciz(isler):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        for html, hedef in isler:
            f = os.path.join(tmp, "kart.html")
            open(f, "w", encoding="utf-8").write(html)
            pg.goto("file://" + f)
            pg.evaluate("document.fonts.ready")
            os.makedirs(os.path.dirname(hedef), exist_ok=True)
            pg.screenshot(path=hedef)
            print(os.path.relpath(hedef, KOK))
        b.close()


def main(args):
    isler = []
    tarihler = []
    if "--hepsi" in args:
        tarihler = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(KOK, "issues", "2*.json")))
    tarihler += [a for a in args if re.fullmatch(r"\d{4}-\d{2}-\d{2}", a)]
    for t in tarihler:
        with open(os.path.join(KOK, "issues", f"{t}.json"), encoding="utf-8") as f:
            isler.append((sayi(json.load(f)), os.path.join(KOK, "assets", "og", f"{t}.png")))
    if "--genel" in args or "--hepsi" in args:
        isler.append((genel(), os.path.join(KOK, "assets", "og.png")))
    if not isler:
        print(__doc__)
        return 2
    ciz(isler)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
