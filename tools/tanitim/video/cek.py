#!/usr/bin/env python3
"""Tanıtım filmini çeker. yap.sh çağırır; tek başına: python3 cek.py <çalışma klasörü> an | bak 0,3.2,15.9 | <ad> <ilk kare> <son kare>

an: çizim anlarını anlar.json'a yazar (ses.py için) · bak: verilen saniyelerin görüntüsünü bak.jpg'de yan yana koyar
"""
import functools, http.server, json, os, re, subprocess, sys, threading
from playwright.sync_api import sync_playwright

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT, MOD = os.path.abspath(sys.argv[1]), sys.argv[2]
KPS = int(os.environ.get("KPS", "60"))  # kare/sn
ANLAR = """()=>({Z:ZAMAN,S:S.map(o=>o.q.map(x=>{const b=x.e.getBBox?x.e.getBBox():{x:0,y:0,width:0,height:0},m=x.e.getCTM(),X=b.x+b.width/2,Y=b.y+b.height/2;
  return{t:x.t0/o.son,d:x.d/o.son,s:!!x.s,len:x.s?x.s.len:0,tar:x.e.parentNode.hasAttribute('clip-path'),c:x.e.style.fill||x.e.style.stroke||'',x:m.a*X+m.c*Y+m.e,y:m.b*X+m.d*Y+m.f,w:b.width,yz:x.e.textContent||'',vur:x.vur||0}}))})"""


def sayfa():
    """Logo ve stil sitenin kendi sayfasından alınır; repo kökü yalnızca assets/ için sunulur."""
    h = open(os.path.join(KOK, "404.html"), encoding="utf-8").read()
    css = "".join(f'<link rel="stylesheet" href="/{c}">' for c in re.findall(r'href="/(assets/[^"]+\.css[^"]*)"', h))
    logo = re.search(r'<svg class="logo".*?</svg>', h, re.S).group(0)
    return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sayfa.html"), encoding="utf-8").read().replace("{CSS}", css).replace("{LOGO}", logo)


class Sunucu(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def translate_path(self, p):
        p = p.split("?")[0].lstrip("/")
        return os.path.join(KOK if p.startswith("assets/") else OUT, p)


open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(sayfa()) if MOD == "an" else None
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Sunucu)
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    g = b.new_page(viewport={"width": 1080, "height": 1350})
    g.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
    g.evaluate("hazir")
    if MOD == "an":
        json.dump(g.evaluate(ANLAR), open(os.path.join(OUT, "anlar.json"), "w"), ensure_ascii=False)
    elif MOD == "bak":
        from PIL import Image
        kareler = []
        for t in map(float, sys.argv[3].split(",")):
            g.evaluate("t=>seek(t)", t)
            g.screenshot(path=os.path.join(OUT, "_.jpg"), type="jpeg", quality=90)
            kareler.append(Image.open(os.path.join(OUT, "_.jpg")).convert("RGB").resize((432, 540)))
        o = Image.new("RGB", (6 * 440, (len(kareler) + 5) // 6 * 548), "#888")
        for k, i in enumerate(kareler):
            o.paste(i, (k % 6 * 440, k // 6 * 548))
        o.save(os.path.join(OUT, "bak.jpg"))
    else:
        yol = os.path.join(OUT, MOD)
        f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(KPS), "-i", "-", "-c:v", "libx264", "-crf", "16",
                              "-preset", "medium", "-pix_fmt", "yuv420p", "-color_range", "tv", "-vf", "scale=out_range=tv", "-threads", "1", yol + ".part.mp4"], stdin=subprocess.PIPE)
        for i in range(int(sys.argv[3]), int(sys.argv[4])):
            g.evaluate("t=>seek(t)", i / KPS)
            f.stdin.write(g.screenshot(type="jpeg", quality=94))
        f.stdin.close()
        assert f.wait() == 0, "ffmpeg hata verdi"
        os.rename(yol + ".part.mp4", yol + ".mp4")
    b.close()
