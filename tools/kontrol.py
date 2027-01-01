#!/usr/bin/env python3
"""Bir sayı dosyasını (taslak ya da son hali) kurallar/KURALLAR.md'deki ölçülebilir kurallara göre denetler.

Kullanım:
    python3 tools/kontrol.py /tmp/dc/draft.json
    python3 tools/kontrol.py issues/2026-11-12.json

HATA satırları düzeltilmeden yayımlanmaz (çıkış kodu 1). UYARI satırları gözden geçirilir; gerekçesi varsa bırakılabilir.
Bu betik yalnızca biçim ve ölçüleri denetler; doğruluğu ve dili editör denetler.
"""
import datetime
import glob
import json
import os
import re
import sys
import urllib.parse
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def uyari_urunleri():
    """KURALLAR.md'deki kapalı ürün listesi."""
    with open(os.path.join(ROOT, "kurallar", "KURALLAR.md"), encoding="utf-8") as f:
        blok = f.read().split("Uyarı satırı ürünleri", 1)[1].split("\n\n", 1)[0]
    return [u.strip() for satir in re.findall(r"^  - [^:]+: (.+)$", blok, re.M) for u in satir.split(",")]


def uyari_haberi(d, ref):
    """ref'in gösterdiği bölüm haberi ya da manşet; yoksa None."""
    if ref == "manset":
        return d.get("lead")
    for s in d.get("sections") or []:
        for i, a in enumerate(s.get("articles") or []):
            if ref == str(a.get("id") or f"{s.get('id')}-{i + 1}"):
                return a
    return None


def atolye_bank():
    """kurallar/ATOLYE.md konu bankası: {kimlik: (kategori, başlık)}."""
    bank, cat = {}, None
    try:
        lines = open(os.path.join(ROOT, "kurallar", "ATOLYE.md"), encoding="utf-8").read().split("\n")
    except OSError:
        return bank
    for ln in lines:
        m = re.match(r"^### (\w+) · ", ln)
        if m:
            cat = m.group(1)
        m = re.match(r"^- `([a-z0-9-]+)`: (.+)$", ln)
        if m and cat:
            bank[m.group(1)] = (cat, m.group(2))
    return bank


def terim_kaliplari():
    """kurallar/TERIMLER.md “Yasak çeviriler” tablosu: [(derlenmiş kalıp, yerine)]."""
    out = []
    try:
        lines = open(os.path.join(ROOT, "kurallar", "TERIMLER.md"), encoding="utf-8").read().split("\n")
    except OSError:
        return out
    for ln in lines:
        m = re.match(r"^\| `(.+)` \| (.+?) \|$", ln)
        if m:
            out.append((re.compile(m.group(1)), m.group(2)))
    return out


MONTHS = "Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
errors, warns = [], []
E = errors.append
W = warns.append


def words(text):
    return len(str(text or "").split())


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ“`0-9])", str(text or "")) if s.strip()]


def strings(x, path=""):
    """JSON içindeki bütün metinleri (yol, değer) olarak dolaş."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(x, str):
        yield path, x


def check_sources(where, srcs, dates):
    if not srcs:
        E(f"{where}: kaynak yok")
    for s in srcs or []:
        u = (s or {}).get("url") or ""
        if u.startswith("#"):
            check_ref_link(where, u, dates)
        elif not re.match(r"^https?://", u):
            E(f"{where}: geçersiz kaynak adresi: {u!r}")


def check_ref_link(where, u, dates):
    m = re.match(r"^#(\d{4}-\d{2}-\d{2})-(.+)$", u)
    if not m:
        E(f"{where}: iç atıf biçimi yanlış: {u}")
        return
    d, anchor = m.groups()
    if d not in dates:
        E(f"{where}: iç atıf hedefi yok: issues/{d}.json")
    elif anchor not in dates[d]:
        E(f"{where}: iç atıf {u} o sayıda yok (geçerli çapalar: {', '.join(sorted(dates[d]))})")


def check_chart(where, c):
    items = c.get("items") or []
    if not c.get("title"):
        E(f"{where}: grafikte title yok")
    if not 2 <= len(items) <= 5:
        E(f"{where}: grafikte {len(items)} çubuk var (2-5 olmalı)")
    for it in items:
        if not isinstance(it.get("value"), (int, float)) or it.get("value") < 0:
            E(f"{where}: grafik değeri sayı ve >= 0 olmalı: {it.get('label')}")
        if not it.get("display"):
            E(f"{where}: grafik öğesinde display yok: {it.get('label')}")
    if sum(1 for it in items if it.get("highlight")) > 1:
        W(f"{where}: grafikte birden fazla highlight var")


def check_table(where, t):
    cols, rows = t.get("cols") or [], t.get("rows") or []
    if not t.get("title"):
        E(f"{where}: tabloda title yok")
    if not 2 <= len(cols) <= 5:
        E(f"{where}: tabloda {len(cols)} sütun var (2-5 olmalı)")
    if not 2 <= len(rows) <= 6:
        E(f"{where}: tabloda {len(rows)} satır var (2-6 olmalı)")
    for i, r in enumerate(rows):
        cells = r.get("cells") if isinstance(r, dict) else r
        if not isinstance(cells, list) or len(cells) != len(cols):
            E(f"{where}: tablo satırı {i + 1} sütun sayısıyla uyuşmuyor")


RAKAM = re.compile(r"(?<![\w.])[−-]?%?\d+(?:[.,]\d+)*%?(?![\w.])")


def check_sentences(where, text):
    """KURALLAR §5 Kısa cümle: 25 kelimeyi aşan cümle ve birden fazla noktalı virgül (haber, kısa, kutu ve Atölye adımları)."""
    for s in sentences(text or ""):
        n = words(s)
        if n > 25:
            W(f"{where}: {n} kelimelik cümle: “{s[:70]}…”")
        if s.count(";") > 1:
            W(f"{where}: cümlede birden fazla noktalı virgül: “{s[:70]}…”")


def check_prose(where, paras, big):
    for i, p in enumerate(paras or []):
        t = re.sub(r"CVE-\S+|\b(19|20)\d\d\b", "", re.sub(r"`[^`]*`", "", p))
        t = re.sub(r"\b([A-Z][\w\-]*) \d+(?:[.,]\d+)*(?![\w.,]?\d)", r"\1", t)   # ürün ve model adındaki sürüm (Gemma 4, RTX 5080) rakam sayılmaz
        n = len(RAKAM.findall(t))
        if n >= 10:
            W(f"{where}: {i + 1}. paragrafta {n} rakam; karşılaştırmalı rakamları grafiğe ya da tabloya taşı, metinde tek bir yargı bırak")
    text = " ".join(paras or [])
    first = (sentences(text) or [""])[0]
    if re.search(rf"\b\d{{1,2}} ({MONTHS})", " ".join(first.split()[:6])):
        W(f"{where}: ilk cümle tarihli duyuru kalıbıyla açılıyor: “{first[:70]}…”")
    check_sentences(where, text)
    if big:
        for i, p in enumerate(paras or []):
            if words(p) > 80:
                W(f"{where}: {i + 1}. paragraf {words(p)} kelime (en fazla 80)")
    elif len(paras or []) > 1:
        W(f"{where}: küçük haber {len(paras)} paragraf (tek paragraf olmalı)")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit(f"HATA: dosya okunamadı ya da geçerli JSON değil: {e}")

    # Önceki sayılar: numara ve iç atıf hedefleri
    dates, numbers, prev = {}, [], {}
    for p in glob.glob(os.path.join(ROOT, "issues", "*.json")):
        if os.path.basename(p) == "index.json" or os.path.abspath(p) == os.path.abspath(path):
            continue
        with open(p, encoding="utf-8") as f:
            o = json.load(f)
        if o.get("date") == d.get("date"):
            continue
        if str(o.get("date")) < str(d.get("date")):
            numbers.append(o.get("number") or 0)
        a = {"manset"}
        for s in o.get("sections") or []:
            for i, art in enumerate(s.get("articles") or []):
                a.add(str(art.get("id") or f"{s.get('id') or 'bolum'}-{i + 1}"))
        a.update(f"kisa-{i + 1}" for i in range(len(o.get("briefs") or [])))
        dates[o["date"]] = a
        prev[o["date"]] = o

    # Üst alanlar
    for k in ("date", "number", "dateLabel", "readingMinutes", "lead", "sections", "repos", "briefs"):
        if k not in d:
            E(f"üst alan eksik: {k}")
    if "_not" in d:
        E("_not alanı örnek dosyaya aittir, sayıda yer almaz")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(d.get("date") or "")):
        E(f"date biçimi YYYY-MM-DD olmalı: {d.get('date')!r}")
    if numbers and d.get("number") != max(numbers) + 1:
        E(f"number {d.get('number')} yanlış; {max(numbers) + 1} olmalı")

    # Metin geneli
    kaliplar = terim_kaliplari()
    for where, s in strings(d):
        if not where.endswith((".url", ".code")):
            duz = re.sub(r"`[^`]*`", "", s).replace("I", "ı").replace("İ", "i").lower()
            for rx, yerine in kaliplar:
                m = rx.search(duz)
                if m:
                    W(f"{where}: “{m.group(0)}” yerine {yerine} (kurallar/TERIMLER.md)")
        if where.endswith(".url"):
            continue
        if "«" in s or "»" in s:
            E(f"{where}: « » kullanılmış, Türkçe tırnak “ ” olmalı")
        if '"' in re.sub(r"`[^`]*`", "", s) and not where.endswith(".code"):   # örnek kod ve satır içi kod serbest
            E(f"{where}: düz çift tırnak kullanılmış, Türkçe tırnak “ ” olmalı")
        if "’" in s:
            W(f"{where}: kıvrık kesme işareti yazılmış; düz ' yaz, sayfa kendisi çevirir")
        if re.search(r"\d\^-?\d", re.sub(r"`[^`]*`", "", s)) and not where.endswith(".code"):
            W(f"{where}: üs düz ^ ile yazılmış (10^25); “10²⁵” ya da sözle yaz")
        if re.search(r"\d–\d", re.sub(r"`[^`]*`", "", s)) and not where.endswith(".code"):
            W(f"{where}: rakamlar arasında kısa çizgi (–) yazılmış; düz - yaz, sayfa kendisi çevirir ve bölünmez bağlar")

    # Çapalar
    secs = d.get("sections") or []
    L = d.get("lead") or {}
    anchors = {"manset": L}
    for s in secs:
        for i, a in enumerate(s.get("articles") or []):
            anchors[str(a.get("id") or f"{s.get('id') or 'bolum'}-{i + 1}")] = a

    YENI = (d.get("date") or "") >= "2026-12-01"   # içerik incelemesinden gelen kesin kurallar

    def dis_kaynak(a):
        return [x for x in (a.get("sources") or []) if not str(x.get("url") or "").startswith("#")]

    def alan(u):
        h = urllib.parse.urlparse(str(u or "")).netloc.lower()
        return h[4:] if h.startswith("www.") else h

    if YENI:
        # Manşet: okurdan eylem beklemeyen yanıt ya da tartışma olmaz
        lt = " ".join([L.get("kicker") or "", L.get("headline") or ""])
        if re.search(r"reddetti|yalanladı|tartışma|iddiasına yanıt|X'te|X paylaşım", lt):
            W("manşet bir yanıt, yalanlama ya da tartışma gibi görünüyor; okurdan eylem beklemiyorsa manşet olmaz")
        for s in secs:
            sid = s.get("id") or ""
            arts = s.get("articles") or []
            ok = [a for a in arts if (a.get("kicker") or "").startswith("Okuma")]
            if len(ok) > 1:
                E(f"{sid}: {len(ok)} okuma yazısı var (en fazla 1)")
            for i, a in enumerate(arts):
                aid = f"{sid}-{i + 1}"
                metin = " ".join(a.get("paragraphs") or [])
                if re.search(r"[Pp]encere(si)? (içinde|dışında)", metin):
                    W(f"{aid}: metin iç süreci anlatıyor (“pencere içinde/dışında”); okur bu kavramı bilmez")
                if not a.get("alert") and re.search(r"aktif istismar|zehirlenmiş|kimlik doğrulamasız", (a.get("kicker") or "").replace("İ", "i"), re.I):
                    W(f"{aid}: kırmızı olmayan haberin kicker'ında kırmızıya ayrılmış sözcük var: {a.get('kicker')} (“Kimlik doğrulama · Ürün” yaz)")
                if a.get("big") and len(dis_kaynak(a)) < 2:
                    W(f"{aid}: büyük haber {len(dis_kaynak(a))} dış kaynağa dayanıyor (en az 2; iç atıflar sayılmaz)")
                if sid == "ai" and re.match(r"\s*(Kriptografi|Matematik|Donanım)\b", a.get("kicker") or ""):
                    W(f"{aid}: Yapay Zekâ bölümünde {a.get('kicker')}; ana konusu AI değilse Kısa Kısa'ya ya da ilgili bölüme gider")
            if sid == "guvenlik":
                say = Counter(alan(dis_kaynak(a)[0].get("url")) for a in arts if dis_kaynak(a))
                for h, n in say.items():
                    if n > 2:
                        W(f"guvenlik: {n} haberin ilk kaynağı {h} (aynı listeden en fazla 2)")
        # Güvenlik haberi etkilenen sürümü söylemeli (en sık eksik kalan bilgi; GOREV.md 3. adım)
        for s in secs:
            if s.get("id") != "guvenlik":
                continue
            for i, a in enumerate(s.get("articles") or []):
                metin = " ".join([a.get("headline") or ""] + list(a.get("paragraphs") or []))
                if (a.get("kicker") or "").startswith(("Olay", "Okuma", "Rapor", "Düzenleme", "Takip")):
                    continue
                if not re.search(r"\d+\.\d+(?:\.\d+)*|\b\d{4}\.\d+|\bv\d+\b|\b(KB|K)\d{5,}\b", metin):
                    W(f"guvenlik-{i + 1}: metinde rakamlı sürüm yok; kaynağın etkilenen ve düzeltilmiş sürümlerini yaz (ya da kicker Olay/Rapor ise geç)")
        idd = [b for b in (d.get("briefs") or []) if re.match(r"\s*İddia\b", b.get("tag") or "")]
        if len(idd) > 2:
            E(f"Kısa Kısa'da {len(idd)} İddia kısası (en fazla 2)")

    # Her sayıda bulunan bölümler (haber yoksa “Okuma · Konu” yazısı)
    if (d.get("date") or "") >= "2026-11-29":
        ids = {s.get("id") for s in secs if s.get("articles")}
        for sid, ad in (("gelistirme", "Geliştirme & Araçlar"), ("java", "Java & Spring")):
            if sid not in ids:
                (E if YENI else W)(f"{ad} ({sid}) bölümü yok; her sayıda bulunur, pencere içinde haber yoksa “Okuma · Konu” yazısı konur")

    # Manşet
    if len(L.get("headline") or "") > 80:
        E(f"manşet başlığı {len(L['headline'])} karakter (en fazla 80)")
    for k in ("kicker", "headline", "deck", "paragraphs", "sources", "box"):
        if not L.get(k):
            E(f"lead.{k} eksik")
    if len(L.get("paragraphs") or []) != 4:
        W(f"manşet {len(L.get('paragraphs') or [])} paragraf (4 beklenir)")
    if L.get("why"):
        W("manşette why yazılmaz; Editörün önerileri kutusu var")
    box = L.get("box") or {}
    for i, t in enumerate(box.get("items") or []):
        check_sentences(f"box[{i}]", t if isinstance(t, str) else (t or {}).get("text"))
    # Atölye örneğinde koddaki adlar İngilizce (yorum satırları ve prompt metni hariç)
    ex = (d.get("atolye") or {}).get("example") or {}
    if (d.get("date") or "") >= "2026-12-14" and (ex.get("lang") or "").lower() not in ("", "md", "markdown", "text", "txt", "prompt"):
        TR_AD = r"\b(ozet\w*|ornek\w*|deger\w*|sonuc\w*|kullanici\w*|dosya\w*|ayar\w*|liste\w*|gorev\w*|kontrol_\w*|calistir\w*|hata_\w*)\b"
        for n, satir in enumerate((ex.get("code") or "").split("\n"), 1):
            kod = re.split(r"\s(#|//|--)\s|^\s*(#|//|--|<!--)", satir)[0]
            kod = re.sub(r'"[^"]*\s[^"]*"', '""', kod)   # boşluklu dize: prompt ya da mesaj metni
            if len(kod.split()) >= 6:   # düzyazı satırı (prompt metni) Türkçe olabilir
                continue
            if re.search(r"[çğıöşüÇĞİÖŞÜ]", kod) or re.search(TR_AD, kod):
                W(f"atolye.example satır {n}: koddaki ad Türkçe görünüyor; job, değişken, dosya ve anahtar adları İngilizce yazılır: {satir.strip()[:60]}")
    # Kutudaki ad, rakam ve kod metinde geçmeli (Editörün önerileri metinde olmayan olgu getirmez)
    if YENI_KUTU := (d.get("date") or "") >= "2026-12-07":
        def duz(x):
            return " ".join(v for _, v in strings(x))
        ana = duz({k: L.get(k) for k in ("kicker", "headline", "deck", "paragraphs", "table", "chart")})
        arts = {f"{s.get('id')}-{j + 1}": a for s in (d.get("sections") or []) for j, a in enumerate(s.get("articles") or [])}
        for i, t in enumerate(box.get("items") or []):
            metin = t.get("text") if isinstance(t, dict) else t
            hedef = ana + " " + duz(arts.get(str((t.get("ref") if isinstance(t, dict) else "") or "").lstrip("#"), {}))
            ham = re.sub(r"[’']\w+", "", hedef)
            bul = set(re.findall(r"`([^`]+)`", metin or ""))
            temiz = re.sub(r"`[^`]+`", " ", metin or "")
            bul |= {x for x in re.findall(r"\d+(?:[.,]\d+)*", temiz) if len(x) > 1 or x != "1"}
            bul |= {x for x in re.findall(r"(?<=[\w,;:] )([A-ZÇĞİÖŞÜ][\w\-.]*\w)", re.sub(r"[’']\w+", "", temiz))}
            # Yaygın kısaltmalar (CI, API, SDK) ve bölüm adları olgu değildir; kodda ilk sözcük yeter
            bul = {x for x in bul if not re.fullmatch(r"[A-Z]{2,4}", x)
                   and x not in ("Atölye", "Yapay", "Zekâ", "Güvenlik", "Java", "Spring", "Geliştirme", "Kısa", "Takvim")}
            eksik = sorted(x for x in bul if x not in hedef and x not in ham and x.split()[0] not in hedef)
            if eksik:
                W(f"box[{i}]: metinde geçmeyen ad/rakam/kod: {', '.join(eksik)} (olgu manşette ya da ref verilen haberde olmalı)")
    if not 3 <= len(box.get("items") or []) <= 4:
        W(f"Editörün önerileri kutusunda {len(box.get('items') or [])} madde var (3-4 beklenir)")
    check_prose("manşet", L.get("paragraphs"), True)
    check_sources("manşet", L.get("sources"), dates)
    charts = 1 if L.get("chart") else 0
    if L.get("chart"):
        check_chart("manşet", L["chart"])
    if L.get("table"):
        charts += 1
        check_table("manşet", L["table"])
        if L.get("chart"):
            E("manşet: tablo ile grafik birlikte olmaz")

    # Bölümler
    stats = 0
    for s in secs:
        sid = s.get("id") or "bolum"
        if not s.get("id") or not s.get("title"):
            E(f"bölümde id ya da title eksik: {s.get('title') or s.get('id')}")
        if re.search(r"kısa bölüm", s.get("subtitle") or "", re.I):
            E(f"{sid}: subtitle'da “Kısa bölüm” notu var")
        arts = s.get("articles") or []
        patch = s.get("patch")
        if patch is not None:
            if sid != "guvenlik":
                E(f"{sid}: patch (Acil önlemler) yalnızca Güvenlik bölümünde olur")
            if not 1 <= len(patch) <= 3:
                E(f"{sid}.patch {len(patch)} madde (1-3 olmalı; yoksa alanı yazma)")
            for i, m in enumerate(patch):
                if not m.get("text"):
                    E(f"{sid}.patch[{i}]: text eksik")
                elif len(m["text"]) > 110:
                    E(f"{sid}.patch[{i}]: {len(m['text'])} karakter (en fazla 110)")
                if m.get("ref"):
                    kisa = {f"kisa-{j + 1}" for j in range(len(d.get("briefs") or []))}
                    if str(m["ref"]) not in anchors and str(m["ref"]) not in kisa:
                        E(f"{sid}.patch[{i}]: ref {m['ref']!r} bu sayıda yok")
                elif not re.match(r"^https://", m.get("url") or ""):
                    E(f"{sid}.patch[{i}]: url https ile başlamalı (ya da bu sayıdaki habere ref)")
        lo, hi = {"ai": (6, 8), "guvenlik": (3, 4)}.get(sid, (2, 3))
        tek_okuma = (sid in ("java", "gelistirme") and len(arts) == 1
                     and (arts[0].get("kicker") or "").startswith("Okuma") and arts[0].get("size") == 12)
        if not lo <= len(arts) <= hi and not tek_okuma:
            ek = "; en az 3 ek arama yap ve bulgu kaydının `aday` alanını doldur" if YENI and sid == "ai" and len(arts) < lo else ""
            (E if sid == "guvenlik" and len(arts) > hi else W)(f"{sid}: {len(arts)} haber var ({lo}-{hi} beklenir){ek}")
        row = []
        for i, a in enumerate(arts):
            where = f"{sid}-{i + 1}"
            size, big = a.get("size"), bool(a.get("big"))
            okuma_tek = (sid in ("java", "gelistirme") and len(arts) == 1
                         and (a.get("kicker") or "").startswith("Okuma"))
            if size == 12 and okuma_tek:
                # Haber olmayan günde bölüm tek okuma yazısıyla, tam genişlikte kurulur
                n = words(" ".join(a.get("paragraphs") or []))
                if not 140 <= n <= 240:
                    W(f"{where}: tek okuma yazısı {n} kelime (140-240 beklenir)")
            elif size not in (4, 6, 8):
                E(f"{where}: size 4, 6 ya da 8 olmalı (tek okuma yazısında 12): {size!r}")
                size = 4
            for k in ("kicker", "headline", "paragraphs"):
                if not a.get(k):
                    E(f"{where}: {k} eksik")
            if sid == "guvenlik":
                if big or size == 8:
                    E(f"{where}: Güvenlik bölümünde büyük ya da 8 kolonluk haber olmaz (3 haber 4+4+4, 4 haber 6+6)")
                n = words(" ".join(a.get("paragraphs") or []))
                if n > 100:
                    W(f"{where}: güvenlik haberi {n} kelime (60-90 beklenir)")
            limit = 60 if size == 4 else 70
            if len(a.get("headline") or "") > limit:
                E(f"{where}: başlık {len(a['headline'])} karakter (en fazla {limit}): {a['headline']}")
            kick = (a.get("kicker") or "").split(" · ")[0].replace("İ", "i").lower()
            if kick == "iddia" and not re.search(r":|iddia", a.get("headline") or "", re.I):
                W(f"{where}: İddia haberinin başlığında kaynak ya da “iddia” yok: {a.get('headline')}")
            if big and not a.get("why"):
                E(f"{where}: büyük haberde why yok")
            if a.get("why"):
                if words(a["why"]) > 25:
                    E(f"{where}: why {words(a['why'])} kelime (en fazla 25)")
                if re.match(r"\s*neden önemli", a["why"], re.I):
                    E(f"{where}: why “Neden önemli” ile başlıyor; etiketi sayfa ekler")
            st = a.get("stat")
            if st:
                stats += 1
                if not big:
                    E(f"{where}: stat yalnızca büyük haberde olur")
                if a.get("chart"):
                    E(f"{where}: aynı haberde hem stat hem chart var")
                if len(str(st.get("n") or "")) > 10:
                    E(f"{where}: stat.n {len(str(st.get('n')))} karakter (en fazla 10)")
                if len(str(st.get("l") or "")) > 80:
                    E(f"{where}: stat.l {len(str(st.get('l')))} karakter (en fazla 80)")
            if a.get("chart"):
                charts += 1
                check_chart(where, a["chart"])
            if a.get("table"):
                charts += 1
                check_table(where, a["table"])
                if a.get("chart") or a.get("stat"):
                    E(f"{where}: aynı haberde tablo ile grafik ya da stat birlikte olmaz")
            check_prose(where, a.get("paragraphs"), big)
            check_sources(where, a.get("sources"), dates)
            row.append((where, size, words(" ".join(a.get("paragraphs") or [])), big))
            total = sum(r[1] for r in row)
            if total == 12:
                sizes = [r[1] for r in row]
                ws = [r[2] for r in row]
                if sizes == [12]:
                    pass
                elif sizes == [8, 4]:
                    ratio = ws[1] / ws[0] if ws[0] else 0
                    msg = f"{row[0][0]} + {row[1][0]}: 4 kolonluk haber büyük haberin %{ratio * 100:.0f}'i ({ws[1]}/{ws[0]} kelime; hedef %40-60)"
                    if not 0.30 <= ratio <= 0.75:
                        E(msg)
                    elif not 0.40 <= ratio <= 0.60:
                        W(msg)
                    if not 160 <= ws[0] <= 220:
                        W(f"{row[0][0]}: büyük haber {ws[0]} kelime (160-220 beklenir)")
                elif len(set(sizes)) == 1:
                    if max(ws) - min(ws) > 20:
                        W(f"{'+'.join(r[0] for r in row)}: kelime farkı {max(ws) - min(ws)} ({ws}; en fazla 20)")
                else:
                    E(f"{sid}: satır {sizes} biçiminde; 8+4, 6+6 ya da 4+4+4 olmalı")
                row = []
            elif total > 12:
                E(f"{sid}: size değerleri satırı taşırıyor ({[r[1] for r in row]}); 8+4, 6+6 ya da 4+4+4 olmalı")
                row = []
        if row:
            E(f"{sid}: son satır dolmuyor ({[r[1] for r in row]}); toplam 12 olmalı")
    if stats > 3:
        E(f"{stats} stat var (bir sayıda en fazla 3)")
    if charts > 3:
        E(f"{charts} grafik var (bir sayıda en fazla 3)")

    # Atölye (kurallar/ATOLYE.md)
    A = d.get("atolye")
    if A is None and str(d.get("date") or "") >= "2026-11-17":
        E("atolye eksik (17 Kasım 2026'dan itibaren her sayıda; kurallar/ATOLYE.md)")
    if A is not None:
        bank = atolye_bank()
        w = "atolye"
        for k in ("konu", "title", "intro", "steps", "sources"):
            if not A.get(k):
                E(f"{w}: {k} eksik")
        konu = A.get("konu")
        if konu and konu != "haber" and konu not in bank:
            E(f"{w}: konu {konu!r} konu bankasında yok (kurallar/ATOLYE.md; haberden çıkan konu için \"haber\")")
        if len(A.get("title") or "") > 80:
            E(f"{w}: başlık {len(A['title'])} karakter (en fazla 80)")
        st = A.get("steps") or []
        if st and not 3 <= len(st) <= 6:
            E(f"{w}: {len(st)} adım (3-6 olmalı)")
        n = sum(words(x) for x in [A.get("intro"), A.get("when"), A.get("pitfall")] + list(st))
        for k, t in [("intro", A.get("intro")), ("when", A.get("when")), ("pitfall", A.get("pitfall"))] + [(f"steps[{i}]", x) for i, x in enumerate(st)]:
            check_sentences(f"{w}.{k}", t if isinstance(t, str) else "")
        if not 250 <= n <= 550:
            (E if n > 550 else W)(f"{w}: {n} kelime (250-550; örnek blok sayılmaz)")
        ex = A.get("example")
        if ex:
            code = (ex or {}).get("code") or ""
            if code.count("\n") + 1 > 25:
                E(f"{w}: örnek {code.count(chr(10)) + 1} satır (en fazla 25)")
            # Masaüstünde örnek kutusu yaklaşık 55 karakter; düzyazı (Markdown, prompt) kendiliğinden kırılır
            if (ex.get("lang") or "").lower() not in ("markdown", "md", "text", "txt", "prompt", ""):
                long = [i + 1 for i, l in enumerate(code.split("\n")) if len(l) > 55]
                if long:
                    W(f"{w}: örnekte 55 karakteri aşan {len(long)} satır (satır {', '.join(map(str, long[:5]))}); masaüstünde kırılır")
            if re.search(r"(rm -rf /|--force\b|push -f\b|DROP (TABLE|DATABASE)|(api[_-]?key|password|secret)\s*[:=]\s*['\"]?\w{6,})", code, re.I):
                E(f"{w}: örnekte zararlı komut ya da gizli bilgiye benzeyen ifade var")
        else:
            W(f"{w}: örnek blok yok (beklenir)")
        srcs = A.get("sources") or []
        if not 1 <= len(srcs) <= 4:
            E(f"{w}: {len(srcs)} kaynak (1-4)")
        # Son 45 günde aynı konu
        try:
            t0 = datetime.date.fromisoformat(d.get("date"))
        except (TypeError, ValueError):
            t0 = None
        if t0 and konu and konu != "haber":
            for pd, o in prev.items():
                if (o.get("atolye") or {}).get("konu") == konu and 0 < (t0 - datetime.date.fromisoformat(pd)).days <= 45:
                    E(f"{w}: {konu!r} {pd} sayısında işlendi (45 gün içinde tekrar olmaz)")

    # Takvim
    if d.get("figures"):
        W("figures artık kullanılmıyor; sayının başında Takvim (calendar) basılır")
    cal = d.get("calendar")
    if cal is not None:
        if not 2 <= len(cal) <= 5:
            E(f"calendar {len(cal)} öğe (2-5 olmalı; en az 2 uygun tarih yoksa alanı yazma)")
        try:
            today = datetime.date.fromisoformat(d.get("date"))
        except (TypeError, ValueError):
            today = None
        last = None
        for i, c in enumerate(cal):
            w = f"calendar[{i}]"
            try:
                cd = datetime.date.fromisoformat(str(c.get("date")))
            except ValueError:
                E(f"{w}: date biçimi YYYY-MM-DD olmalı: {c.get('date')!r}")
                continue
            if today and not 0 <= (cd - today).days <= 30:
                E(f"{w}: {cd} sayı tarihinden itibaren 0-30 gün içinde olmalı")
            if last and cd < last:
                W(f"{w}: öğeler tarih sırasında değil (sayfa yine de sıralar)")
            last = cd
            t = c.get("text") or ""
            if not t:
                E(f"{w}: text eksik")
            elif len(t) > 60:
                E(f"{w}: text {len(t)} karakter (en fazla 60): {t}")
            if re.search(r"\b(yakında|bekleniyor|muhtemelen|önemli)\b", t, re.I):
                W(f"{w}: kesin olmayan ya da yorum içeren ifade: {t}")
            r, u = c.get("ref"), c.get("url")
            if not r and not u:
                E(f"{w}: ref ya da url gerekli")
            kisa = {f"kisa-{j + 1}" for j in range(len(d.get("briefs") or []))}
            if r and r not in anchors and r not in kisa:
                E(f"{w}: ref {r!r} bu sayıda yok (geçerli: {', '.join(anchors)}, kisa-<sıra>)")
            elif r:   # ref'li tarih hedef haberin metninde geçmeli; okur linke tıklayınca dayanağını bulmalı
                hedef = d["briefs"][int(r.split("-")[1]) - 1] if r in kisa and r not in anchors else anchors[r]
                metin = " ".join(v for _, v in strings(hedef))
                ay = MONTHS.split("|")[cd.month - 1]
                if not re.search(rf"(?<!\d){cd.day}[\s\u00a0]+{ay}", metin):
                    W(f"{w}: “{cd.day} {ay}” ref verilen haberde ({r}) geçmiyor; tarihi habere yaz ya da url ver")
            if u and not re.match(r"^https://", u):
                E(f"{w}: url https ile başlamalı")

    # Düzeltmeler
    for i, c in enumerate(d.get("corrections") or []):
        w = f"corrections[{i}]"
        cd, r = c.get("date"), c.get("ref")
        if cd == d.get("date"):   # aynı gün düzeltme (inceleme işi): çapa bu sayıda olmalı
            if r not in anchors:
                E(f"{w}: bu sayıda {r!r} çapası yok")
        elif cd not in dates:
            E(f"{w}: {cd!r} tarihli önceki sayı yok")
        elif r not in dates[cd]:
            E(f"{w}: {cd} sayısında {r!r} çapası yok")
        if not c.get("text"):
            E(f"{w}: text eksik")
        elif words(c["text"]) > 50:
            W(f"{w}: {words(c['text'])} kelime (tek iki cümle beklenir)")

    # Kaynak sayısı
    for where, a in [("manşet", L)] + [(k, v) for k, v in anchors.items() if k != "manset"]:
        n = len(a.get("sources") or [])
        if n > 4:
            W(f"{where}: {n} kaynak linki (en fazla 4; birincil ve en güçlü bağımsız kaynakları seç)")

    # Uyarı satırı (iOS uygulaması): biçim, ürün listesi ve aynı açığın ikinci kez çıkmaması
    u = d.get("uyari")
    if u is not None:
        metin, ref = str((u or {}).get("text") or ""), str((u or {}).get("ref") or "")
        if not metin or not ref or set(u) - {"text", "ref"}:
            E("uyari: {text, ref} olmalı")
        if len(metin) > 40:
            E(f"uyari.text {len(metin)} karakter (en fazla 40)")
        haber = uyari_haberi(d, ref)
        if haber is None:
            E(f"uyari.ref {ref!r} bu sayıda haber değil")
        else:
            if not re.search(r"(?<!\w)(" + "|".join(map(re.escape, uyari_urunleri())) + r")(?!\w)", metin) and "paket" not in metin:
                E("uyari: ürün kurallar/KURALLAR.md “Uyarı satırı ürünleri” listesinde yok")
            if not haber.get("alert"):
                E(f"uyari: {ref} kırmızı (alert) haber değil")
            cves = set(re.findall(r"CVE-\d{4}-\d+", json.dumps(haber, ensure_ascii=False)))
            for gun, o in prev.items():
                eski = uyari_haberi(o, str((o.get("uyari") or {}).get("ref") or "")) if str(gun) < str(d.get("date")) else None
                if eski and cves & set(re.findall(r"CVE-\d{4}-\d+", json.dumps(eski, ensure_ascii=False))):
                    E(f"uyari: aynı açık için {gun} sayısında satır çıkmış")

    # Acil önlemler: zehirlenmiş paket ya da aktif istismar haberi varken liste boş mu
    for s in secs:
        if s.get("id") == "guvenlik" and not s.get("patch"):
            txt = " ".join(" ".join(a.get("paragraphs") or []) + " " + (a.get("headline") or "") for a in s.get("articles") or [])
            if re.search(r"(zehirlen|kötü amaçlı (sürüm|paket)|aktif (olarak )?istismar|KEV)", txt, re.I):
                W("guvenlik: zehirlenmiş paket ya da aktif istismar haberi var ama Acil önlemler (patch) boş")
    # Acil önlemler: sayının herhangi bir bölümündeki kimlik doğrulamasız RCE ya da aktif istismar haberi listede mi
    patch = next((s.get("patch") or [] for s in secs if s.get("id") == "guvenlik"), [])
    ptxt = " ".join(str(m.get("text")) + " " + str(m.get("ref") or "") for m in patch)
    for s in secs:
        for i, a in enumerate(s.get("articles") or []):
            if not a.get("alert"):
                continue
            t = (a.get("kicker") or "") + " " + (a.get("headline") or "") + " " + " ".join(a.get("paragraphs") or [])
            ciddi = re.search(r"aktif (olarak )?istismar|istismar ediliyor|KEV|zehirlen", t, re.I) or (
                re.search(r"uzaktan kod çalıştırma|\bRCE\b|(kod|komut) çalıştır|root shell|root yetkisi", t) and re.search(r"kimlik doğrula\w* (gerektirmeyen|olmadan|istemeyen)|kimlik doğrulamasız", t, re.I))
            aid = str(a.get("id") or f"{s.get('id')}-{i + 1}")
            cves = re.findall(r"CVE-\d{4}-\d+", t)
            # Kırmızı renk gri tonlamada petrolden ayrılmıyor: tehlikeyi kicker'daki sözcük de söylemeli
            if not re.search(r"aktif istismar|zehirlenmiş|kimlik doğrulamasız", (a.get("kicker") or "").replace("İ", "i"), re.I):
                W(f"{aid}: kırmızı haberin kicker'ı tehlikeyi sözcükle söylemiyor (Aktif istismar, Zehirlenmiş …, Kimlik doğrulamasız …): {a.get('kicker')}")
            if not ciddi:
                W(f"{aid}: alert (kırmızı) yalnızca aktif istismar, zehirlenmiş paket ya da kimlik doğrulamasız RCE haberinde")
            if ciddi and aid not in ptxt and not any(c in ptxt for c in cves):
                W(f"{aid}: aktif istismar ya da kimlik doğrulamasız RCE, ama Acil önlemler listesinde yok")

    # Manşet: aynı şirket art arda
    older = [k for k in prev if k < str(d.get("date"))]
    if older:
        p = prev[max(older)]
        pk = ((p.get("lead") or {}).get("headline") or "").split()[:1]
        if pk and pk == (L.get("headline") or "").split()[:1]:
            W(f"manşet önceki sayınınkiyle aynı kelimeyle açılıyor ({pk[0]}); aynı şirket art arda manşet olmaz")

    # Repolar
    items = (d.get("repos") or {}).get("items") or []
    if not 6 <= len(items) <= 8:
        E(f"repolar {len(items)} adet (6-8 olmalı)")
    owners = {}
    for r in items:
        name = r.get("name") or "?"
        for k in ("name", "url", "stars", "cat", "why", "meta"):
            if not r.get(k):
                E(f"repo {name}: {k} eksik")
        if not isinstance(r.get("starsValue"), (int, float)):
            E(f"repo {name}: starsValue sayı olmalı")
        if len(sentences(r.get("why"))) < 2:
            W(f"repo {name}: why tek cümle; ikinci cümle neden şimdi gündemde olduğunu söylemeli")
        want = f"{r['lang']} · {r.get('cat')}" if r.get("lang") else r.get("cat")
        if r.get("meta") != want:
            E(f"repo {name}: meta {r.get('meta')!r} olmalıydı {want!r}")
        owners.setdefault(name.split("/")[0].lower(), []).append(name)
    for o, names in owners.items():
        if len(names) > 1:
            E(f"aynı kuruluştan birden fazla repo: {', '.join(names)}")
    try:
        today = datetime.date.fromisoformat(d.get("date"))
    except (TypeError, ValueError):
        today = None
    seen = {}
    for pd, o in prev.items():
        if today and 0 < (today - datetime.date.fromisoformat(pd)).days <= 7:
            for r in (o.get("repos") or {}).get("items") or []:
                seen.setdefault((r.get("name") or "").lower(), pd)
    for r in items:
        n = (r.get("name") or "").lower()
        if n in seen:
            E(f"repo {r.get('name')}: {seen[n]} sayısında yer aldı (7 gün içinde tekrar olmaz)")
    if items and not any((r.get("lang") or "") in ("Java", "Kotlin", "Scala", "Groovy") for r in items):
        W("repolarda JVM reposu yok; trending listelerinde varsa en az biri girer")

    # Kısa Kısa
    briefs = d.get("briefs") or []
    if not 6 <= len(briefs) <= 10:
        E(f"Kısa Kısa {len(briefs)} haber (6-10 olmalı)")
    for i, b in enumerate(briefs):
        check_sentences(f"briefs[{i}]", b.get("text"))
        if not b.get("tag") or not b.get("text"):
            E(f"briefs[{i}]: tag ya da text eksik")
        u = b.get("url") or ""
        if u.startswith("#"):
            check_ref_link(f"briefs[{i}]", u, dates)
        elif not re.match(r"^https?://", u):
            E(f"briefs[{i}]: geçersiz adres: {u!r}")
        if b.get("ref"):
            check_ref_link(f"briefs[{i}].ref", b["ref"], dates)
        elif re.match(r"\s*Takip\b", b.get("tag") or "") and not u.startswith("#"):
            W(f"briefs[{i}]: Takip kısasında önceki habere iç atıf yok (ref: \"#YYYY-MM-DD-<çapa>\")")
        if re.match(r"\s*(İddia|Şirket beyanı)\b", b.get("text") or ""):
            E(f"briefs[{i}]: kaynak notu etikette basılıyor; metin “İddia” ile başlamaz, kaynağa atfederek başlar (“X'e göre”)")
        if len(sentences(b.get("text"))) > 3:
            W(f"briefs[{i}]: {len(sentences(b.get('text')))} cümle (tek-iki cümle beklenir)")

    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from build import reading_words   # sayfadaki okuma süresiyle aynı hesap
    total_words = reading_words(d)
    rm = d.get("readingMinutes")
    if isinstance(rm, (int, float)) and abs(rm - round(total_words / 200)) > 2:
        W(f"readingMinutes {rm}; ölçülen ~{round(total_words / 200)} dk (sayfa ölçülen değeri basar)")
    for m in errors:
        print("HATA  ", m)
    for m in warns:
        print("UYARI ", m)
    print(f"\n{len(errors)} hata, {len(warns)} uyarı · yaklaşık {total_words} kelime (~{total_words / 200:.0f} dk okuma)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
