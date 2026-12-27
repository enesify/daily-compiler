#!/usr/bin/env python3
"""LinkedIn kartlarını üretir: 2× JPG'ler, tek PDF ve genel bakış.

Kullanım: python3 tools/tanitim/kartlar/cek.py [1,2,3]   (numara verilmezse hepsi)
Çıktı $TMPDIR/dc-kartlar altındadır; repoya görüntü eklenmez.
"""
import functools, glob, http.server, json, os, re, subprocess, sys, tempfile, threading
from PIL import Image
from playwright.sync_api import sync_playwright

BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURA, "..", "..", ".."))
TMP = os.environ.get("TMPDIR", "/tmp")
OUT, B = os.path.join(TMP, "dc-kartlar"), os.path.join(TMP, "dc-akis")
os.makedirs(OUT, exist_ok=True)
os.makedirs(B, exist_ok=True)
if not os.path.isdir(f"{B}/node_modules/perfect-freehand"):
    subprocess.run(["npm", "i", "--silent", "--no-save", "esbuild@0.25", "perfect-freehand@1.2"], cwd=B, check=True)
subprocess.run([f"{B}/node_modules/.bin/esbuild", f"{BURA}/kartlar.js", "--bundle", "--format=iife", "--charset=utf8", f"--outfile={OUT}/k.js", "--log-level=error"],
               env={**os.environ, "NODE_PATH": f"{B}/node_modules"}, check=True)


def rakam():
    """8. kartın rakamları: editör incelemesi olan bütün sayılar."""
    ay = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
    f = sorted(glob.glob(os.path.join(KOK, "data", "inceleme", "20??-??-??.json")))
    b = [x for y in f for x in json.load(open(y, encoding="utf-8"))["bulgular"]]
    gun = lambda y: f"{int(y[-7:-5])} {ay[int(y[-10:-8]) - 1]}"
    return {"sayi": len(f), "bulgu": f"{len(b):,}".replace(",", "."), "ort": round(len(b) / len(f)), "kritik": sum(x["onem"] == "kritik" for x in b), "aralik": f"{gun(f[0])} – {gun(f[-1])}"}


h = open(os.path.join(KOK, "404.html"), encoding="utf-8").read()
css = "".join(f'<link rel="stylesheet" href="/{c}">' for c in re.findall(r'href="/(assets/[^"]+\.css[^"]*)"', h))
logo = re.search(r'<svg class="logo".*?</svg>', h, re.S).group(0)
open(f"{OUT}/index.html", "w", encoding="utf-8").write(
    f'<!DOCTYPE html><html lang="tr" data-theme="light"><head><meta charset="utf-8">{css}<style>html,body{{margin:0;padding:0;max-width:none;width:1080px;height:1350px;overflow:hidden;background:var(--paper)}}'
    f'svg[data-kart]{{position:absolute;left:0;top:0;display:block}}header.mast{{position:absolute;left:-9999px}}</style></head><body><header class="mast"><h1>{logo}</h1></header>'
    '<div class="akis" style="padding:0"></div><script>window.RAKAM=' + json.dumps(rakam(), ensure_ascii=False) + '</script><script src="k.js"></script></body></html>')


class Sunucu(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def translate_path(self, p):
        p = p.split("?")[0].lstrip("/")
        return os.path.join(KOK if p.startswith("assets/") else OUT, p)


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Sunucu)
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    g = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    g.on("pageerror", lambda e: print("HATA", e))
    g.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    hepsi = sorted(g.evaluate("hazir"), key=int)
    sec = sys.argv[1].split(",") if len(sys.argv) > 1 else hepsi
    for k in sec:
        g.evaluate("k=>kart(k)", k)
        g.screenshot(path=f"{OUT}/daily-compiler-{int(k):02d}.jpg", type="jpeg", quality=92)
    b.close()
im = [Image.open(f"{OUT}/daily-compiler-{int(k):02d}.jpg").convert("RGB") for k in sec]
if sec == hepsi:
    im[0].save(f"{OUT}/daily-compiler-kartlar.pdf", save_all=True, append_images=im[1:], resolution=144, quality=90)
n = min(5, len(im))
o = Image.new("RGB", (n * 444, (len(im) + n - 1) // n * 552), "#888")
for i, x in enumerate(im):
    o.paste(x.resize((432, 540)), (i % n * 444 + 6, i // n * 552 + 6))
o.save(f"{OUT}/genel-bakis.jpg", quality=88)
print(OUT)
