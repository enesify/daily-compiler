#!/usr/bin/env python3
"""The Daily Compiler · statik site üretici.

issues/*.json  →  index.html (son sayı), sayi/YYYY-MM-DD.html, arsiv.html, hakkinda.html, feed.xml
data/modeller.json  →  benchmark.html ve her sayıdaki “Benchmark” bandı
Kullanım:  python3 build.py
Bağımlılık yok (yalnızca Python 3 standart kütüphanesi).
"""
import datetime as dt
import glob
import hashlib
import html
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_NAME = "The Daily Compiler"
TAGLINE_B = "Yazılım · Yapay Zekâ · LLM"
TAGLINE = "Her sabah derlenir"

MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
MONTHS_LONG = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
DAYS = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
DAYS_SHORT = ["Pt", "Sa", "Ça", "Pe", "Cu", "Ct", "Pz"]
DAYS_3 = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

# ---------------------------------------------------------------- yardımcılar
esc = lambda s: html.escape(str(s if s is not None else ""), quote=True)


def d_of(iso):
    return dt.date.fromisoformat(iso)


def short_date(iso):
    d = d_of(iso)
    return f"{d.day} {MONTHS[d.month - 1]}"


def long_date(iso):
    d = d_of(iso)
    return f"{DAYS[d.weekday()]}, {d.day} {MONTHS_LONG[d.month - 1]} {d.year}"


def asset(ctx, rel):
    """assets/ dosyası için içerik özetli adres: dosya değişince tarayıcı önbelleği kendiliğinden yenilenir."""
    try:
        v = hashlib.sha1(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()[:8]
    except OSError:
        return ctx.href(rel)
    return f"{ctx.href(rel)}?v={v}"


WJ = "\u2060"  # word joiner: sayı aralığı satır sonunda bölünmesin


ZEKA = re.compile(r"(?<![\w])([Zz])([Ee])([Kk])([Aa])(?!i\b)")


def zeka(s):
    """“zeka” her yerde şapkalı yazılır: zeka → zekâ, Zekası → Zekâsı, ZEKA → ZEKÂ (Zekai gibi adlar hariç)."""
    return ZEKA.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + ("Â" if m.group(4) == "A" else "â"), s)


def typo(text):
    """Tipografik düzeltmeler: kesme işareti (Code'da → Code’da), sayı/saat aralıklarında kısa çizgi (16:00–18:00),
    şapkalı “zekâ”. CVE numaraları ve ISO tarihler (2026-11-07) gibi çok tireli diziler aralık sayılmaz."""
    s = zeka(str(text or ""))
    s = re.sub(r"(?<=[\w)”])'(?=\w)", "’", s)
    s = re.sub(r"(?<=\ws)'(?=\s)", "’", s)   # İngilizce çoğul iyelik: Agents' Last Exam
    s = re.sub(r"(?<=[+\-])'(?=[a-zçğıöşü])", "’", s)   # C++’ta, AA-’ya
    s = re.sub(r"\b(\d{1,2}) (?=(?:Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\b)", "\\1\u00a0", s)   # 8 Aralık: gün ile ay ayrılmasın
    s = re.sub(r"\b(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)-(?=(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık)\b)",
               lambda m: f"{m.group(1)}{WJ}–{WJ}", s)   # ay aralığı: Kasım–Aralık
    # Sayı aralığı; paket sürümleri (3.6-4+deb12u3, 1.2-3~bpo) aralık sayılmaz
    s = re.sub(r"(?<![\w\-/.,:+~])(%?\d+(?:[.,:]\d+)*)-(%?\d+(?:[.,:]\d+)*)(?![\w\-/+~])",
               lambda m: f"{m.group(1)}{WJ}–{WJ}{m.group(2)}", s)
    s = re.sub(r"(?<=\d)–(?=\d)", f"{WJ}–{WJ}", s)   # JSON'a hazır yazılmış kısa çizgi de bölünmesin (1.5–2.4.1)
    return s


def _text(p, i):
    """rich() içindeki düz metin parçası; koddan hemen sonra gelen ek kesmesi de düzeltilir (`x`'e → ’e)."""
    p = typo(p)
    return "’" + p[1:] if i and re.match(r"'\w", p) else p


def plain(text):
    """Düz metin alanları (title, og, feed) için backtick işaretlerini at."""
    return typo(text).replace("`", "")


def num3(n):
    return str(n or "").zfill(3)


def code_html(p):
    """Satır içi kod. Boşluksuz ve kısa kod (bayrak, sürüm, dosya adı) satır sonunda kendi tiresinden bölünmesin diye
    tek parça kalır (okur `-XX:-UseBASE64Intrinsics` bayrağını eksik kopyalamasın); uzun kod dar ekranda taşmasın diye bölünebilir."""
    if len(p) <= 32 and (not re.search(r"\s", p) or len(p) <= 28):
        return f'<code class="nb">{esc(p)}</code>'
    # Uzun kod (class="lg") satırın kalanına sığmıyorsa bütün olarak alt satıra geçer; yalnızca bir satırdan da uzunsa
    # bölünür. Boşluklu komut boşluktan (“claude” | “--permission-mode”), tek parça ad . _ / : = sonrasından bölünür.
    def part(w):
        return (re.sub(r"([._/:=])(?=\w)", r"\1<wbr>", esc(w)) if len(w) > 32 else f'<span class="nw">{esc(w)}</span>')
    return '<code class="lg">' + "".join(x if x.isspace() else part(x) for x in re.split(r"(\s+)", p) if x) + "</code>"


def repo_name(n):
    """owner/repo: yalnızca / sonrasında bölünür, adın tirelerinden değil."""
    return "/<wbr>".join(f'<span class="nw">{esc(x)}</span>' for x in str(n or "").split("/"))


def ref_label(label):
    """İç atıf: ↩ simgesi ilk sözcükle birlikte kalsın, satır sonunda tek başına kalmasın."""
    t = esc(plain(label)).split(" ", 1)
    if len(plain(label)) <= 16:   # “↩ önceki sayı”: kısa etiket satır sonunda ikiye ayrılmasın
        return f'<span class="nw"><i class="xi xr" aria-hidden="true"></i>{esc(plain(label))}</span>'
    return f'<span class="nw"><i class="xi xr" aria-hidden="true"></i>{t[0]}</span>' + (" " + keep_ids(t[1]) if len(t) > 1 else "")


def keep_ids(h):
    """Kimlikler ve sürümlü adlar satır sonunda tireden bölünmesin: CVE/GHSA kimlikleri (“(CVE-” | “2026-76466”),
    tireden sonra rakam gelen model ve ürün adları (“GPT-” | “6.2”, “Ling-3.2-” | “air”). Türkçe eki de birlikte tutulur."""
    ek = r"(?:’[a-zçğıöşü]+)?"
    h = re.sub(r"\b((?:CVE-\d{4}-\d{4,}|GHSA(?:-[0-9a-z]{4}){3})" + ek + ")", r'<span class="nw">\1</span>', h)
    # Büyük harfli kısa adlar (ML-KEM, ML-KEM-768, SLH-DSA): “ML-” | “KEM” diye bölünmesin
    h = re.sub(r"(?<![\w&#\-])([A-Z]{2,5}(?:-[A-Z]{2,5})+(?:-\d+)?" + ek + r")(?![\w\-])", r'<span class="nw">\1</span>', h)
    # Boşlukla ayrılan sürüm: ad ile numara bir arada (“Opus 5.5”, “Kimi K3”, “JDK 28”)
    h = re.sub(r"(?<![\w&#])([A-Z][\w\-]*) ([A-Z]?\d+(?:[.,]\d+)*" + ek + r")(?![\w\-])",
               lambda m: (f'<span class="nw">{m.group(1)} {m.group(2)}</span>' if "-" in m.group(1)
                          else f"{m.group(1)}\u00a0{m.group(2)}"), h)   # “Terminal-Bench 4.1” tireden de bölünmesin
    h = re.sub(r"(?<![\w>/.\-])((?=[\w.]*[A-Za-z])[\w.]+-\d[\w.\-]*" + ek + r")(?![\w\-])",
                  lambda m: m.group(1) if len(m.group(1)) > 26 else f'<span class="nw">{m.group(1)}</span>', h)
    # Büyük harfli önekli tireli adlar (“HIPAA-ready”, “AI-native”): “HIPAA-” | “ready” diye bölünmesin
    h = re.sub(r"(?<![\w&#\-])([A-Z]{2,6}-[a-z]{2,12}" + ek + r")(?![\w\-])", r'<span class="nw">\1</span>', h)
    # İki sözcüklü adlar: kısa büyük harfli sözcük ile yanındaki ad (“VS Code”, “Jakarta EE 11”, “Spring AI”)
    h = re.sub(r"(?<![\w&#])([A-Z]{2,3}) (?=[A-Z][a-z]{2,10}\b)", "\\1\u00a0", h)
    h = re.sub(r"(?<![\w&#])([A-Z][a-z]{2,10}) (?=[A-Z]{2,3}(?:\u00a0\d|’|\b))", "\\1\u00a0", h)
    # Rakam ile birimi (“32 KiB”, “230 ms”)
    h = re.sub(r"(?<![\w.,])(\d+(?:[.,]\d+)?) (?=(?:KiB|MiB|GiB|TiB|KB|MB|GB|TB|ms|µs|ns)(?:’|\b))", "\\1\u00a0", h)
    # Üç parçalı adlar: sürümden sonra gelen kısa ad da bağlanır (“Gemini 4 Neon”, “GPT-6.2 Astra”)
    return re.sub(r"(\u00a0[A-Z]?\d+(?:[.,]\d+)*|<span class=\"nw\">[^<]*-\d[^<]*</span>) (?=[A-Z][a-z]{2,9}\b)", "\\1\u00a0", h)



def rich(text):
    """`backtick` → <code>, gerisi kaçışlı metin."""
    parts = re.split(r"`([^`]+)`", str(text or ""))
    return "".join(code_html(p) if i % 2 else keep_ids(esc(_text(p, i))) for i, p in enumerate(parts) if p)


# Büyük harf: Türkçe kelimelerde i→İ, İngilizce terim/özel isimlerde i→I (SPRING, GITHUB)
EN = set(("spring java maven linux firefox openai github gitlab copilot kimi gemini intel hibernate kotlin quarkus "
          "kubernetes pypi alpine debian chromium windows android ios xcode intellij jetbrains rails wordpress siemens "
          "crowdstrike mistral tencent deepseek notion perplexity nothing zipline siltronic pipeline build preview weights "
          "weight tooling cli ide exploit exploitgym spec kit policy pricing fintech vibe coding commit git diff review "
          "findings vision terminal-bench swe-bench langchain4j micronaut graalvm openjdk jdk jakarta tomcat jenkins redis "
          "milvus qdrant ollama vllm sglang daybreak astra sol cyber firebase lockdown mode kill switch fiddler dreadnode "
          "nebius iren nscale pierre conductor cognition devin cursor windsurf antigravity bedrock agentcore azure aws "
          "vertex lambda tpu tpus inference coding agentic big tech high speed highspeed claude-code ai-native ci cd devops "
          "sonar sonarqube jacoco surefire figma eclipse skill skills anthropic combinator microsoft local first cisco "
          "enterprise validator zig vim plugin runtime ansible inside candidate assistant multi link retrieval nvidia signal "
          "driven change insight insights pi vite vitest prisma sqlite ollama mini lite fine tuning edition engine engines it "
          "artificial analysis intelligence index cursorbench benchmark benchmarks leaderboard hydrogen gpt fable boot agents claude cursor codex windsurf junie aider").split())


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def word_up(w):
    m = re.match(r"^([^'’]*)(['’].*)?$", w, re.S)
    base, suf = m.group(1), m.group(2) or ""
    if "i" not in base:
        return tr_upper(base) + tr_upper(suf)
    key = re.sub(r"[^a-z0-9.\-]", "", base.lower())
    en = (not re.search(r"[çğıöşüİÇĞÖŞÜ]", base)) and (
        key in EN or re.search(r"[a-z][A-Z]", base) or re.search(r"[wxq]", base, re.I)
        or re.search(r"ing$", base, re.I) or re.search(r"\d", base)
        # Türkçede bulunmayan harf dizileri: MACHINES, DISPATCH, SHIRO, GRAPHICS, ACTIONS, SIGNAL, NVIDIA, POINT, GRIFFIN
        or re.search(r"th|ch|sh|ph|gh|ck|ie|oi|ou|oo|ff|gn|ion|ia$|ive$|ly$", base, re.I))
    return (base.upper() if en else tr_upper(base)) + tr_upper(suf)


# Büyük harfle başlayan Türkçe özel adlar (Türkçeye özgü harf taşımadıkları için ayrıca tanınır)
TR_PROPER = set("hindistan brezilya filistin arjantin nijerya vietnam singapur finlandiya irlanda italya kolombiya "
                "malezya tayvan endonezya almanya avrupa amerika asya afrika kanada".split())


_LOWER = None


def lower_words():
    """Arşivin düz metninde küçük harfle geçen sözcükler: Türkçe ya da cins ad oldukları kabul edilir."""
    global _LOWER
    if _LOWER is None:
        _LOWER = set()
        for f in glob.glob(os.path.join(ROOT, "issues", "*.json")):
            try:
                txt = open(f, encoding="utf-8").read()
            except OSError:
                continue
            # Repo adları (alibaba/open-code-review) Türkçe ya da cins ad sayılmaz: Alibaba yine ALIBABA yazılır
            txt = re.sub(r"`[^`]*`|https?://\S+|\"name\":\s*\"[^\"]*\"|\"[a-z_]+\":", " ", txt)
            _LOWER.update(re.findall(r"(?<![\w`./@-])([a-zçğıöşü][\wçğıöşüâîû]*)", txt))
        _LOWER = sorted(_LOWER)
    return _LOWER


def seen_lower(w):
    """w ya da aynı gövdeyle başlayan bir sözcük (piyasa → piyasalar) arşivde küçük harfle geçiyor mu?"""
    import bisect
    words = lower_words()
    stem = w[:max(4, len(w) - 3)]
    i = bisect.bisect_left(words, stem)
    return i < len(words) and words[i].startswith(stem)


def caps(s):
    """Büyük harfe çevirir. Büyük harfle başlayan, Türkçeye özgü harf taşımayan ve arşivde hiç küçük harfle geçmeyen
    sözcük özel ad sayılır (Mitel, Ladybird) ve noktasız I ile yazılır; Türkçe özel adlar TR_PROPER'dadır."""
    # Yunan harfleri (π0.5) büyütülmez: başka harf ve başka ad olur; dönüşüm boyunca özel alandaki karakterlere saklanır
    greek = {}
    s = re.sub(r"[\u0370-\u03ff]", lambda m: greek.setdefault(m.group(0), chr(0xE000 + len(greek))), zeka(str(s or "")))
    toks = re.split(r"(\s+|[&·/()–—,:;+\-])", s)
    out = []
    for t in toks:
        if not t or t.isspace() or not re.search(r"\w", t):
            out.append(t)
            continue
        base = re.split(r"['’]", t, maxsplit=1)[0]
        low = base.lower()
        if (base[:1].isupper() and "i" in base and not re.search(r"[çğıöşüİÇĞÖŞÜ]", base)
                and low not in TR_PROPER and not seen_lower(low) and not low.endswith("ji")):
            out.append(base.upper() + tr_upper(t[len(base):]))
        else:
            out.append(word_up(t))
    out = "".join(out)
    for g, k in greek.items():
        out = out.replace(k, g)
    return out


def caps_rich(text):
    """Büyük harfe çevrilecek alanlar: kod parçaları korunur."""
    parts = re.split(r"`([^`]+)`", str(text or ""))
    # CSS text-transform da Yunan harfini büyütmesin (π0.5 → Π0.5): span.nc içinde kalır
    return "".join(code_html(p) if i % 2 else re.sub(r"[\u0370-\u03ff]+", r'<span class="nc">\g<0></span>', keep_ids(esc(caps(_text(p, i)))))
                   for i, p in enumerate(parts) if p)


# ---------------------------------------------------------------- veri
def load_issues():
    out = []
    for f in glob.glob(os.path.join(ROOT, "issues", "*.json")):
        try:
            d = json.load(open(f, encoding="utf-8"))
        except Exception as e:  # bozuk dosya tüm siteyi düşürmesin
            print(f"UYARI: {f} okunamadı: {e}", file=sys.stderr)
            continue
        if isinstance(d, dict) and re.match(r"^\d{4}-\d{2}-\d{2}$", str(d.get("date", ""))):
            out.append(d)
    out.sort(key=lambda d: d["date"], reverse=True)
    return out


def issue_path(date):
    return f"sayi/{date}.html"


class Ctx:
    def __init__(self, issues, depth, models=None):
        self.issues = issues
        self.models = models
        self.by_date = {i["date"]: i for i in issues}
        self.pre = "../" * depth if depth else ""

    def href(self, path):
        return self.pre + path



# ---------------------------------------------------------------- modeller (data/modeller.json)
def load_models():
    """Model karşılaştırma verisi. Dosya yoksa ya da bozuksa sayfa ve bant hiç basılmaz."""
    try:
        D = json.load(open(os.path.join(ROOT, "data", "modeller.json"), encoding="utf-8"))
        assert D["models"] and D["sekmeler"] and all(k in D["metrics"] for k in D["sekmeler"])
        return D
    except Exception as e:
        print(f"UYARI: data/modeller.json kullanılamadı, Benchmark sayfası üretilmedi: {e}", file=sys.stderr)
        return None


def tr_num(v, d):
    return f"{v:.{d}f}".replace(".", ",")


M_FMT = {   # assets/modeller.js ile aynı yazım
    "puan": lambda v: str(round(v)),
    "yuzde": lambda v: "%" + tr_num(v, 1),
    "usd": lambda v: "$" + tr_num(v, 2),
    "dk": lambda v: tr_num(v, 1) + " dk",
}


def m_ranked(D, k):
    """[(sıra, model)]: ölçümü olan modeller, ölçütün yönüne göre; eşit değerler aynı sırayı alır."""
    up = D["metrics"][k]["iyi"] == "yuksek"
    n, z, met = D.get("ilk") or len(D["models"]), D["sekmeler"][0], D["metrics"]
    ms = [m for m in D["models"] if m.get(k) is not None and (not m.get("yalniz") or k in ([m["yalniz"]] if isinstance(m["yalniz"], str) else m["yalniz"]))]
    if k != z and met[k].get("kaynak") == met[z].get("kaynak"):   # Maliyet, Süre: zekâ sırasındaki ilk N model
        ms = sorted(ms, key=lambda m: -(m.get(z) if m.get(z) is not None else -1e9))[:n]
    ms = sorted(ms, key=lambda m: -m[k] if up else m[k])[:n]   # assets/modeller.js ile aynı
    out, pos = [], 0
    for i, m in enumerate(ms):
        if i == 0 or m[k] != ms[i - 1][k]:
            pos = i + 1
        out.append((pos, m))
    return out


def m_pct(D, k, v):
    """Çubuk boyu: sıfırdan başlar, ölçütün en yüksek değeri tam boy."""
    mx = max(m[k] for m in D["models"] if m.get(k) is not None)
    return f"{v / mx * 100:.2f}%"


def models_sources(D, keys=None):
    """Kullanılan kaynakların linkleri: “Artificial Analysis, CursorBench”. keys verilirse yalnızca o ölçütlerin kaynakları."""
    used = list(dict.fromkeys(D["metrics"][k]["kaynak"] for k in (keys or D["metrics"])))
    return ", ".join(f'<a href="{esc(D["sources"][k]["url"])}" target="_blank" rel="noopener">{esc(D["sources"][k]["name"])}</a>' for k in used)


def models_updated(D):
    d = d_of(D["updated"])
    return f"{d.day}\u00a0{MONTHS_LONG[d.month - 1]}\u00a0{d.year}"


def models_caption(D, k):
    met = D["metrics"][k]
    order = "yüksekten düşüğe" if met["iyi"] == "yuksek" else "düşükten yükseğe"
    return f'{esc(met["ad"])}, {order} · Kaynak: {models_sources(D, [k])} · {esc(models_updated(D))}'


def models_rows(D, k, limit=None, short=False):
    """Sabit liste satırları: bantta ve JavaScript kapalıyken Benchmark sayfasında."""
    fmt = M_FMT[D["metrics"][k]["bicim"]]
    out = []
    for pos, m in m_ranked(D, k)[:limit]:
        name = esc(m["ad"]) if short else esc(m["ad"]) + f'<small>{esc(m["saglayici"])}' + (f' · {esc(m["ayar"])}' if m.get("ayar") else "") + (f' · kodlamada {esc(m["kod_ayar"])}' if m.get("kod_ayar") else "") + (" · açık ağırlıklı" if m.get("acik") else "") + "</small>"
        out.append(f'<div class="mrow"><span class="rk">{pos}</span><span class="nm">{name}</span>'
                   f'<span class="mbar"><i style="width:{m_pct(D, k, m[k])}"></i></span><span class="val">{fmt(m[k])}</span></div>')
    return "".join(out)


def band_data(ctx, cur):
    """Sayının bandı o günün verisiyle basılır: data/bant/<tarih>.json. En son sayının kopyası her build'de
    güncel veriyle yenilenir; sonraki sayı çıkınca donar. Kopyası olmayan (benchmark'tan önceki) sayıda bant yoktur."""
    if not ctx.models or not cur:
        return None
    p = os.path.join(ROOT, "data", "bant", f"{cur['date']}.json")
    if ctx.issues and cur["date"] == ctx.issues[0]["date"]:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        yeni = json.dumps(ctx.models, ensure_ascii=False, indent=1) + "\n"
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != yeni:
            open(p, "w", encoding="utf-8").write(yeni)
        return ctx.models
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def models_band(ctx, cur=None):
    """Her sayının sonunda duran bant: ilk sekmenin ölçütüne göre ilk beş model. Yorum yok."""
    D = band_data(ctx, cur)
    if not D:
        return ""
    k = D["sekmeler"][0]
    bm = esc(ctx.href("benchmark.html"))
    n = len(D["sekmeler"])
    sayi = {2: "iki", 3: "üç", 4: "dört", 5: "beş", 6: "altı"}.get(n, str(n))
    return (f'<section class="sec mdl-band" id="sec-benchmark"><div class="sec-h"><h2>Benchmark</h2>'
            f'<p>{esc(D["metrics"][k]["ad"])} · {models_sources(D, [k])} · {esc(models_updated(D))}</p></div>'
            f'<div class="mdl-list static">{models_rows(D, k, 5, short=True)}</div>'
            f'<a class="mdl-go" href="{bm}">{esc("Sıralamanın devamı · " + sayi + " ölçüt")}<i class="xi xg" aria-hidden="true"></i></a></section>')


def render_models(ctx):
    """Benchmark sayfası (benchmark.html): ölçüt sekmeleri ve sıralı liste. Liste assets/modeller.js ile canlanır; JavaScript yoksa sabit liste görünür."""
    D = ctx.models
    k = D["sekmeler"][0]
    data = json.dumps({"updated": D["updated"], "sources": D["sources"], "metrics": D["metrics"], "sekmeler": D["sekmeler"],
                       "models": D["models"]}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<main id="issue" class="mdl-page">
<h2>Benchmark</h2>
<div class="nav-sentinel" aria-hidden="true"></div><nav class="index" aria-label="Ölçüt"><a class="nav-brand" href="{esc(ctx.href("index.html"))}" tabindex="-1" aria-hidden="true">{logo("full", "full")}{MONO_DC}</a><div class="nav-links" id="mdl-tabs" role="tablist" aria-label="Ölçüt"></div></nav>
<p class="mdl-cap" id="mdl-cap">{models_caption(D, k)}</p>
<div class="mdl-list static" id="mdl-static">{models_rows(D, k)}</div>
<div class="mdl-list" id="mdl-list" role="tabpanel" aria-label="Sıralama" hidden></div>
<script type="application/json" id="mdl-veri">{data}</script>
</main>"""


# ---------------------------------------------------------------- bileşenler
def ref_link(ctx, label, url):
    m = re.match(r"^#?(\d{4}-\d{2}-\d{2})(?:-([a-z0-9-]+))?$", url or "", re.I)
    if not m or m.group(1) not in ctx.by_date:
        return f'<span class="ref-gone" title="Bu sayı bulunamadı">{esc(label)}</span>'
    date, anchor = m.group(1), m.group(2)
    h = ctx.href(issue_path(date)) + (f"#a-{anchor}" if anchor else "")
    return f'<a class="ref" href="{esc(h)}" title="{d_of(date).day} {MONTHS_LONG[d_of(date).month - 1]} sayısındaki habere git">{ref_label(label)}</a>'


def ref_date_label(url):
    """Kısa Kısa'daki iç atıf etiketi hedef sayının tarihini söyler (“1 Aralık sayısı”); her zaman bir önceki sayıya gitmez."""
    m = re.match(r"^#?(\d{4})-(\d{2})-(\d{2})", url or "")
    return f"{int(m.group(3))} {MONTHS_LONG[int(m.group(2)) - 1]} sayısı" if m else "önceki sayı"


def ext_link(label, url):
    if re.match(r"^https?://", url or "", re.I):
        return f'<a href="{esc(url)}" target="_blank" rel="noopener">{keep_ids(esc(typo(label)))}</a>'
    return keep_ids(esc(typo(label)))


def sources(ctx, lst):
    if not lst:
        return ""
    # Etiketin içindeki “·” linkleri ayıran “·” ile karışmasın: “A · B” → “A: B”
    lab = lambda t: str(t or "").replace(" · ", ": ", 1).replace(" · ", ", ")
    refs = [ref_link(ctx, lab(s.get("label")), s.get("url")) for s in lst if str(s.get("url", "")).startswith("#")]
    exts = [ext_link(lab(s.get("label")), s.get("url")) for s in lst if not str(s.get("url", "")).startswith("#")]
    pre = "Kaynaklar: " if len(lst) > 1 else "Kaynak: "
    # Üçten fazla dış kaynak varsa ilk üçü görünür, gerisi “+N kaynak” altında katlanır; önceki sayılara atıflar hep görünür
    SHOW = 3
    if len(exts) > SHOW + 1:
        vis, rest = exts[:SHOW] + refs, exts[SHOW:]
        return (f'<div class="src">{pre}{" · ".join(vis)}<details class="src-more"><summary>+{len(rest)} kaynak</summary>'
                f'<span class="src-rest"> · {" · ".join(rest)}</span></details></div>')
    return f'<p class="src">{pre}{" · ".join(exts + refs)}</p>'


NUMERIC = re.compile(r"^[\s−\-–+~≈<>%$€£×x*]*\d[\d\s.,%×x/:$€£kKMBmb+−\-–]*(?:-(?:rc|alpha|beta|ea|M)\d+)?"
                     r"(?:\s?(?:ms|µs|ns|sn|dk|sa|saat|gün|GB|MB|TB|KB|GiB|MiB|bin|milyon|milyar|puan))?$")   # “230 ms”, “7.4-rc1” de sayıdır


def table(t):
    """Karşılaştırma tablosu {title, cols[], rows[[...] | {cells, highlight}], note?}: grafiğin tek boyutunun yetmediği
    durumlar (birkaç öğe × birkaç ölçüt, dağıtım × yama durumu). Sayısal hücreler sağa yaslanır; yorum ve renk yok."""
    if not isinstance(t, dict) or not isinstance(t.get("cols"), list) or not isinstance(t.get("rows"), list):
        return ""
    cols = [str(c) for c in t["cols"]][:5]
    rows = []
    for r in t["rows"][:6]:
        hl = isinstance(r, dict) and r.get("highlight")
        cells = r.get("cells") if isinstance(r, dict) else r
        if isinstance(cells, list) and len(cells) == len(cols):
            rows.append((["–" if c in (None, "") else str(c) for c in cells], hl))
    if len(cols) < 2 or len(rows) < 2:
        return ""
    num = [all(NUMERIC.match(r[j]) or r[j] == "–" for r, _ in rows) for j in range(len(cols))]
    NCLS, HLCLS = ' class="n"', ' class="hl"'
    th = "".join(f'<th scope="col"{NCLS if num[j] and j else ""}>{rich(c)}</th>' for j, c in enumerate(cols))
    tb = "".join(f'<tr{HLCLS if hl else ""}>' + "".join(
        (f'<th scope="row">{rich(c)}</th>' if j == 0 else f'<td{NCLS if num[j] else ""}>{rich(c)}</td>')
        for j, c in enumerate(cells)) + "</tr>" for cells, hl in rows)
    cap = f'<figcaption>{caps_rich(t.get("title"))}</figcaption>' if t.get("title") else ""
    note = f'<p class="cnote">{esc(typo(t["note"]))}</p>' if t.get("note") else ""
    return f'<figure class="tbl" style="--c:{len(cols)}">{cap}<div class="tbl-w"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>{note}</figure>'


def chart(c):
    if not isinstance(c, dict) or not isinstance(c.get("items"), list):
        return ""
    items = []
    for x in c["items"][:8]:
        try:
            v = float(x.get("value"))
        except Exception:
            continue
        if isinstance(x.get("label"), str) and v >= 0:
            items.append((x, v))
    if len(items) < 2:
        return ""
    mx = max(v for _, v in items) or 1
    rows = []
    for x, v in items:
        shown = str(x["display"]) if x.get("display") is not None else str(x.get("value"))
        hl = " hl" if x.get("highlight") else ""
        rows.append(
            f'<div class="brow{hl}" role="img" aria-label="{esc(x["label"])}: {esc(shown)}" title="{esc(x["label"])}: {esc(shown)}">'
            f'<span class="bl">{esc(x["label"])}</span><div class="btrack"><div class="bar" style="width:{v / mx * 100:.2f}%"></div></div>'
            f'<span class="bv">{esc(shown)}</span></div>')
    cap = f"<figcaption>{caps_rich(c.get('title'))}</figcaption>" if c.get("title") else ""
    note = f'<p class="cnote">{rich(c.get("note"))}</p>' if c.get("note") else ""
    return f'<figure class="chart">{cap}{"".join(rows)}{note}</figure>'


PROVENANCE = {"iddia": "claim", "şirket beyanı": "company"}
# Kaynak notu: konu etiketinden farklı türde bilgi olduğu için farklı biçimde (italik serif, küçük harf) ve açık sözcükle basılır.
PROV_LABEL = {"claim": "doğrulanmamış iddia", "company": "şirketin kendi beyanı"}


def prov_split(text):
    """“İddia · Meta” → (not, "Meta"). Baştaki kaynak etiketi konudan ayrılır ve konudan SONRA basılacak bir nota dönüşür; yoksa not boştur."""
    parts = [p.strip() for p in str(text or "").split(" · ")]
    key = parts[0].replace("İ", "i").replace("I", "ı").lower()
    if key in PROVENANCE and len(parts) > 1:
        c = PROVENANCE[key]
        return f'<em class="prov prov-{c}">{PROV_LABEL[c]}</em>', " · ".join(parts[1:])
    return "", " · ".join(parts)


def kicker(text, alert=False, default=None):
    """Üst başlık: konu etiketi; varsa arkasından kaynak notu (“doğrulanmamış iddia”, “şirketin kendi beyanı”)."""
    text = str(text or default or "")
    if not text:
        return ""
    prov, rest = prov_split(text)
    return f'<span class="kicker{" alert" if alert else ""}">{caps_rich(rest) if rest else ""}{prov}</span>'


def article(ctx, a, aid):
    cls = f"s{a.get('size') or 4}" + (" big" if a.get("big") else "")
    k = kicker(a.get("kicker"), a.get("alert"))
    pill = f'<span class="pill">{caps_rich(a.get("pill"))}</span>' if a.get("pill") else ""
    body = "".join(f"<p>{rich(p)}</p>" for p in a.get("paragraphs") or [])
    # stat: büyük haberlerde isteğe bağlı tek iri rakam {n, l}; grafik varsa basılmaz
    st = a.get("stat")
    stat = ""
    if a.get("big") and isinstance(st, dict) and st.get("n") and not chart(a.get("chart")) and not table(a.get("table")):
        stat = f'<p class="stat"><span class="n">{esc(typo(st.get("n")))}</span><span class="l">{rich(st.get("l"))}</span></p>'
    # Telefonda küçük haberlerin metni üç satırda kesilir; site.js gerekirse bu düğmeyi gösterir
    more = '<button class="more" type="button" aria-expanded="false" hidden>Devamı</button>'
    # why: tek cümlelik editoryal “Neden önemli” notu; metinden ayrı ve etiketli basılır
    why = f'<p class="why"><b>{esc(caps("Neden önemli"))}</b>{rich(a.get("why"))}</p>' if a.get("why") else ""
    return (f'<article class="{cls}" id="a-{esc(aid)}">{k}<h3>{pill}{rich(a.get("headline"))}</h3>{stat}'
            f'<div class="body">{body}</div>{why}{chart(a.get("chart")) or table(a.get("table"))}{more}{sources(ctx, a.get("sources"))}</article>')


# Kopyala düğmesi: tema düğmesiyle aynı çizgi ikon dili; kopyalanınca onay işaretine döner
COPY_ICO = ('<svg class="cp" viewBox="0 0 16 16" aria-hidden="true"><rect x="5.5" y="5.5" width="8" height="8" rx="1.5"/>'
            '<path d="M10.5 3.5v-.5A1.5 1.5 0 0 0 9 1.5H4A1.5 1.5 0 0 0 2.5 3v5A1.5 1.5 0 0 0 4 9.5h.5"/></svg>'
            '<svg class="ok" viewBox="0 0 16 16" aria-hidden="true"><path d="m3 8.5 3.2 3L13 4.5"/></svg>')


def code_lines(src):
    """Örnek bloğun her satırı ayrı bir span: telefonda alt satıra sarılan kısım satırın kendi girintisinden
    (ve varsa liste işaretinden) sonra başlar. Kopyalama satırları yeniden \\n ile birleştirir."""
    out = []
    for line in src.rstrip().split("\n"):
        m = re.match(r"[ \t]*(?:[-*+] |\d+\. |#+ )?", line)
        n = len(m.group(0).replace("\t", "  "))
        st = f' style="--h:{n}ch"' if n else ""
        out.append(f'<span class="l"{st}>{esc(line)}</span>')
    return "".join(out)


def at_step(x):
    """Adımın ilk cümlesi kısa bir buyruksa (“Dosyayı seçin.”) kalın basılır; okur adımları göz atarak tarayabilsin."""
    x = str(x or "")
    m = re.match(r"([^.`:]{3,72}[.:])\s+(\S.*)$", x, re.S)
    if not m:
        return rich(x)
    return f"<b class=\"at-lead\">{rich(m.group(1))}</b> {rich(m.group(2))}"


def atolye(ctx, A):
    """Atölye: haber değil uygulama. {konu, kicker, title, intro, when, steps[], example{label, lang, code}, pitfall, sources[]}
    Masaüstünde solda metin ve adımlar, sağda örnek blok ve sık yapılan hata; telefonda tek sütun, metin “Devamı” ile açılır."""
    if not isinstance(A, dict) or not A.get("title"):
        return ""
    # Madde içeriği tek span içinde: li ızgarasında satır içi kod ayrı hücreye düşmesin
    steps = "".join(f"<li><span>{at_step(x)}</span></li>" for x in A.get("steps") or [])
    when = f'<p class="at-when"><b>{esc(caps("Ne zaman"))}</b>{rich(A.get("when"))}</p>' if A.get("when") else ""
    body = (f'<p class="at-intro">{rich(A.get("intro"))}</p>{when}'
            + (f'<ol class="at-steps">{steps}</ol>' if steps else ""))
    ex = A.get("example") if isinstance(A.get("example"), dict) else {}
    code = ""
    if ex.get("code"):
        lab = (f'<figcaption><span>{esc(typo(ex.get("label") or "Örnek"))}</span>'
               f'<button class="at-copy" type="button" aria-label="Örneği kopyala" title="Kopyala" hidden>{COPY_ICO}</button></figcaption>')
        code = f'<figure class="at-ex">{lab}<pre><code>{code_lines(ex["code"])}</code></pre></figure>'
    pit = f'<p class="at-pit"><b>{esc(caps("Sık yapılan hata"))}</b>{rich(A.get("pitfall"))}</p>' if A.get("pitfall") else ""
    more = '<button class="more" type="button" aria-expanded="false" hidden>Devamı</button>'
    k = kicker(A.get("kicker"), default="Atölye")
    return (f'<section class="sec" id="sec-atolye"><div class="sec-h"><h2>Atölye</h2></div>'
            f'<article class="atolye big" id="a-atolye"><div class="at-main">{k}<h3>{rich(A["title"])}</h3>'
            f'<div class="body">{body}</div></div>'
            f'<div class="at-side">{code}{pit}{sources(ctx, A.get("sources"))}</div>{more}</article></section>')


def art_id(s, i, a):
    return str(a.get("id") or f"{s.get('id') or 'bolum'}-{i + 1}")


def calendar_items(cur):
    """[(öğe, tarih)]: sayı tarihi ve sonrası, tarih sırasıyla, en çok 5. Biçimi bozuk öğe atlanır."""
    out = []
    for it in cur.get("calendar") or []:
        try:
            d = d_of(str(it.get("date")))
        except Exception:
            continue
        if d >= d_of(cur["date"]) and it.get("text"):
            out.append((it, d))
    return sorted(out, key=lambda x: x[1])[:5]


def section_articles(ctx, s):
    return "".join(article(ctx, a, art_id(s, i, a)) for i, a in enumerate(s.get("articles") or []))


# Kadran okları: yazı tipi glifi yerine çizim (rakamlarla tam hizalanabilsin diye)
CHEV_L = '<svg viewBox="0 0 6 10" aria-hidden="true"><path d="M5 1 1 5l4 4"/></svg>'
CHEV_R = '<svg viewBox="0 0 6 10" aria-hidden="true"><path d="m1 1 4 4-4 4"/></svg>'




def dial(ctx, cur):
    """Sayılar arası gezinme: yalnızca önceki / sonraki sayı. Takvim yok; tarihe göre arama Arşiv sayfasında."""
    issues = ctx.issues
    idx = next(i for i, x in enumerate(issues) if x["date"] == cur["date"])
    older = issues[idx + 1] if idx + 1 < len(issues) else None
    newer = issues[idx - 1] if idx > 0 else None

    def step(it, rel):
        word, sym = ("Önceki", CHEV_L) if rel == "prev" else ("Sonraki", CHEV_R)
        txt = f'<span class="st">{esc(caps(word))}<span class="st-w"> {esc(caps("sayı"))}</span></span>'
        inner = sym + txt if rel == "prev" else txt + sym
        if it:
            return (f'<a class="dial-step" rel="{rel}" href="{esc(ctx.href(issue_path(it["date"])))}" '
                    f'aria-label="{esc(word + " sayı: " + long_date(it["date"]))}">{inner}</a>')
        none = "Daha eski sayı yok" if rel == "prev" else "Bu en son sayı"
        return f'<span class="dial-step off" aria-disabled="true" title="{esc(none)}">{inner}</span>'

    left = f'Sayı {num3(cur.get("number"))} · '
    left += '<span class="latest">Son sayı</span>' if idx == 0 else f'{idx} sayı önce'
    right = (f'<span class="opt">≈ {reading_minutes(cur)} dk okuma ·</span>'
             f'<a href="{esc(ctx.href("arsiv.html"))}">Arşiv</a>')
    date, day = date_parts(cur)
    return (f'<nav class="dial" id="archive" aria-label="Sayılar arasında gezinme">'
            f'<span class="dial-meta dial-l">{caps_meta(left)}</span>'
            f'<div class="dial-head">{step(older, "prev")}'
            f'<span class="dial-date"><b>{esc(date)}</b> {esc(day)}</span>'
            f'{step(newer, "next")}</div>'
            f'<span class="dial-meta dial-r">{caps_meta(right)}<span class="sep">·</span>{THEME_BTN}</span></nav>')


def caps_meta(s):
    """dial-meta: etiketlerin dışındaki metni büyük harfe çevir."""
    return re.sub(r"(>|^)([^<]+)", lambda m: m.group(1) + caps(m.group(2)), s)


# Logo: Fraunces italikten çizim olarak üretildi (yazı tipi yüklenmez, her cihazda aynı görünür); “l” harfleri düz biçimiyle değiştirildi.
# a2 = masthead ve paylaşım kartı (yarım boy “The”, sıkı dizim; öndeki harf arkadakinden 22 birimlik kâğıt boşluğuyla ısırık alır, DC monogramındaki gibi);
# full = 200 px altı (yapışan menü, altbilgi): aynı dizim, tam boy “The”, 40 birimlik boşluk. Monogram MONO_DC'de. Kurallar: kurallar/LOGO.md
LOGO = {"a2": {"d": "M1576.5 -3.5Q1576.5 -5.5 1578 -6.7Q1579.5 -7.9 1583 -8.4L1623.2 -13.8Q1630.2 -14.8 1634.7 -17.8Q1639.2 -20.8 1642.1 -26.1Q1644.9 -31.4 1646.6 -38.2Q1651.4 -55.6 1662.1 -95.1Q1672.8 -134.6 1687.3 -188.1Q1701.8 -241.6 1718.1 -301.6Q1734.4 -361.7 1750.3 -420.8Q1766.1 -479.9 1779.8 -530.5Q1793.4 -581.1 1802.5 -615.7Q1811.6 -650.4 1814.2 -660.7Q1816.8 -673.1 1813.3 -678.8Q1809.8 -684.5 1798.1 -686L1759.7 -691.1Q1755.4 -691.7 1754.1 -692.9Q1752.8 -694.1 1752.8 -696.1Q1752.8 -698 1754.5 -699Q1756.1 -700 1759.5 -700H2073.6Q2140.2 -700 2193.3 -678Q2246.5 -655.9 2281.1 -611.9Q2315.6 -567.8 2326.6 -501.8Q2337.6 -435.8 2319.7 -347.3Q2313 -313.6 2302.6 -282.6Q2288.8 -257.7 2279 -230.8Q2276.1 -222.7 2273.5 -214.5Q2270.9 -209.5 2268.2 -204.7Q2232.3 -140.8 2177.7 -95.1Q2123.2 -49.4 2050.9 -24.7Q1978.6 0 1890.2 0H1582.4Q1579.4 0 1578 -0.8Q1576.5 -1.5 1576.5 -3.5ZM5904.5 -546.5 5881.4 -459.7Q5898 -460.5 5916 -460.4Q5984.7 -459.9 6030.9 -431.3Q6076.9 -402.8 6097.5 -353.1Q6093.9 -346.9 6092.8 -341.3Q6090.1 -329 6098.3 -320.1Q6102.9 -315 6109.2 -313.3Q6115.6 -278.3 6110.9 -237.1Q6102.8 -164.6 6064.4 -109.9Q6026 -55.1 5968 -24.7Q5910.1 5.7 5843.3 5.4Q5795.4 5.3 5766.9 -12.1Q5765 -13.3 5763.1 -14.5L5713 174Q5707.3 195.2 5705.5 205.9Q5705 208.7 5706 211Q5708.5 217.1 5721.6 218.9L5758.6 223.9Q5763.2 224.3 5765.1 225.5Q5767 226.7 5767 228.6Q5767 230.5 5765.1 231.7Q5763.2 232.9 5759.4 232.9L5493.5 236.4Q5490.6 236.4 5489.1 235.7Q5487.7 235 5487.7 233.1Q5487.7 231.2 5489.1 230Q5490.6 228.8 5494 228.3Q5514.1 224.9 5523.3 221Q5532.5 217 5536.4 209.3Q5540.4 201.5 5544.3 186.8L5706.8 -394.1Q5675.5 -373.4 5647 -344.8Q5645.1 -342.8 5642.4 -342.7Q5639.8 -342.7 5638.3 -344.1Q5636.3 -346 5637 -348.6Q5637.6 -351.3 5640 -353.7Q5671.9 -384.7 5708.9 -409Q5710.1 -409.8 5711.4 -410.6L5729.4 -475Q5731.3 -481.2 5747.7 -491Q5764.1 -500.8 5787.8 -512Q5811.5 -523.1 5835.7 -533.3Q5859.8 -543.5 5877.6 -549.8Q5895.5 -556 5899.7 -556Q5903.1 -556 5904.5 -554.2Q5905.9 -552.3 5904.5 -546.5ZM5103 -54.3 5174.5 -300.6Q5186.7 -343.6 5183.2 -358.5Q5179.6 -373.4 5162.9 -373.4Q5148.3 -373.4 5125.9 -354.7Q5103.5 -335.9 5078.5 -295.2Q5053.5 -254.6 5030.3 -188.7Q5021.9 -164.7 5016.4 -142.1Q5010.9 -119.5 5008.2 -101.1Q5005.6 -82.7 5005.6 -71.8Q5005.6 -60.5 5010.4 -53.6Q5015.1 -46.6 5015.1 -36.6Q5015.1 -15.4 4979.6 -2.8Q4944.1 9.8 4878.1 9.8Q4838.6 9.8 4831 -5Q4823.5 -19.8 4833.9 -55.4L4913.4 -324.6Q4922.8 -356 4921.2 -369.3Q4919.7 -382.6 4908.9 -382.6Q4899.3 -382.6 4886.7 -374Q4874.1 -365.4 4852 -340.1Q4849.2 -337.3 4847.5 -335.9Q4845.8 -334.5 4843.4 -334.5Q4842.7 -334.5 4842.3 -334.9Q4841.8 -335.5 4842.1 -336.8Q4842.5 -338.9 4844.4 -342.2Q4874.3 -392.2 4923 -423.9Q4971.7 -455.5 5022.5 -455.5Q5054.2 -455.5 5069.9 -442.1Q5085.6 -428.7 5085.6 -402.5Q5085.6 -385.8 5080.9 -365Q5076.1 -344.3 5069.5 -323.2Q5062.9 -302.2 5056.6 -283.2Q5054.4 -276.6 5052.6 -270.7Q5085.2 -335.4 5122.9 -374.2Q5165.9 -418.4 5209 -436.9Q5252.2 -455.5 5288.1 -455.5Q5320.4 -455.5 5336.7 -442.2Q5353 -429 5353 -398.4Q5353 -385.7 5348.5 -366.9Q5344.1 -348.1 5337.5 -327.4Q5331 -306.6 5324 -286.7Q5322 -281 5320.2 -275.7Q5342.3 -314.3 5365.4 -344Q5395.1 -382 5426.3 -406.8Q5457.6 -431.6 5489.1 -443.5Q5520.6 -455.5 5551.8 -455.5Q5583 -455.5 5600.7 -441.9Q5618.5 -428.3 5622.1 -401.8Q5624.2 -385.8 5621 -365.3Q5617.1 -360 5615.6 -353.8Q5614 -347.1 5615.7 -340.6Q5615.1 -338.5 5614.5 -336.4L5552.1 -118Q5540.2 -76.4 5543.4 -62.5Q5546.6 -48.7 5557.4 -48.7Q5567.6 -48.7 5578.6 -57.3Q5585.3 -62.5 5594 -72.6L5585.6 -42.6Q5571.7 -28.4 5553.2 -16.7Q5511.5 9.8 5445.4 9.8Q5408.8 9.8 5392.4 -2.1Q5376 -14 5375.2 -38.3Q5374.4 -62.7 5384.7 -99.5L5442.6 -300.6Q5454.7 -343.6 5451.2 -358.5Q5447.7 -373.4 5431.1 -373.4Q5416.4 -373.4 5394 -354.7Q5371.6 -335.9 5346.6 -295.3Q5321.6 -254.6 5298.4 -188.2Q5290 -164.9 5284.9 -142.1Q5279.9 -119.4 5277.4 -100.9Q5275 -82.3 5275 -71.4Q5275 -60.1 5279.8 -53.2Q5284.5 -46.3 5284.5 -36.3Q5284.5 -15.3 5248.9 -2.6Q5213.4 10 5148 10Q5121.5 10 5109.6 3.7Q5097.7 -2.6 5097 -16.8Q5096.3 -31 5103 -54.3ZM2710.3 -119.6Q2698.8 -76.6 2701.4 -62.6Q2704 -48.7 2715.2 -48.7Q2725.4 -48.7 2736.3 -57.3Q2746.7 -65.5 2761.9 -85.4Q2758.5 -71.1 2757.1 -58.5Q2739.5 -34.8 2711.5 -16.7Q2670.5 9.8 2611.1 9.8Q2572.5 9.8 2557.4 -5.7Q2542.3 -21.2 2542.3 -48.7Q2542.3 -56.9 2544.2 -69.3Q2546.1 -81.7 2549.2 -96.3Q2551.3 -105.7 2553.5 -115.2Q2539.6 -84.9 2524.4 -61.8Q2501 -26.3 2470.1 -8.3Q2439.3 9.8 2396.3 9.8Q2340.1 9.8 2309.7 -25.3Q2279.2 -60.4 2281.1 -123.9Q2282 -174.7 2299.7 -223.3Q2317.4 -271.9 2349.2 -313.8Q2381.1 -355.8 2424.4 -387.6Q2467.6 -419.4 2519.7 -437.4Q2571.9 -455.5 2630.3 -455.5Q2677.5 -455.5 2719 -448.7Q2760.5 -441.9 2786.3 -433.4Q2812.1 -425 2812.1 -419.7Q2812.1 -414 2806 -412.1Q2800 -410.3 2793.5 -408.1Q2787 -405.8 2785.1 -398.3L2775.3 -361.6Q2772.6 -357.5 2770 -353.2Q2766.4 -346.9 2765.3 -341.3Q2763.6 -333.8 2766.1 -327.5ZM4655.8 -459.8Q4719.6 -459.5 4765.6 -433.5Q4809.6 -408.7 4832.5 -364.5Q4828.8 -359 4825.3 -353.2Q4821.7 -346.9 4820.6 -341.3Q4817.9 -329 4826.1 -320.1Q4832.5 -313.1 4842.2 -312.5Q4842.8 -312.5 4843.4 -312.5Q4846.6 -312.5 4849.5 -313.1Q4854.4 -283.8 4850.6 -249.8Q4844.8 -196.1 4823.4 -149Q4802 -102 4765.5 -66.3Q4729.1 -30.6 4678.2 -10.4Q4627.3 9.8 4562.7 9.8Q4503.1 9.8 4457.6 -15.9Q4412.1 -41.5 4388.9 -88.6Q4365.7 -135.7 4372.2 -198.9Q4378.6 -255.2 4400.7 -302.8Q4422.8 -350.4 4459.5 -385.7Q4496.2 -421 4545.7 -440.5Q4595.2 -460.1 4655.8 -459.8ZM4349.1 -185.6Q4348.5 -173.9 4348.9 -162.6Q4324 -118.4 4294.5 -86.8Q4247 -35.8 4190.5 -13Q4134 9.8 4070.6 9.8Q3987.6 9.8 3928.2 -29.6Q3868.7 -69 3844.3 -144.8Q3819.9 -220.5 3840.6 -329.1Q3856.8 -414.4 3894.9 -484.7Q3933 -555 3987.1 -605.7Q4041.2 -656.5 4106.1 -684.1Q4170.9 -711.7 4240.1 -711.7Q4277.2 -711.7 4302.8 -701.7Q4328.5 -691.8 4345.3 -679Q4362 -666.2 4371.3 -656.2Q4380.5 -646.3 4383.9 -646.3Q4388.3 -646.3 4400.2 -655.8Q4412.2 -665.3 4426.5 -677.6Q4440.8 -689.9 4451.8 -699.4Q4462.8 -708.9 4465.2 -708.9Q4468.1 -708.9 4469.1 -706.5Q4470.1 -704.1 4469.6 -699.6L4450.8 -466.6Q4450.4 -461.7 4449.4 -459.6Q4448.4 -457.4 4446 -457.4Q4441.2 -457.3 4439.1 -465.7L4431.1 -493.7Q4400.7 -599.6 4362.4 -642.4Q4324.2 -685.2 4277.6 -685.2Q4242.5 -685.2 4209.3 -663.4Q4176.1 -641.7 4147.1 -599.9Q4118.1 -558.2 4095.2 -498Q4072.3 -437.9 4057.4 -360.8Q4035.3 -244.2 4044.4 -176.8Q4053.6 -109.5 4086.3 -80.8Q4119.1 -52.2 4166.1 -52.2Q4198.3 -52.2 4233.8 -68.4Q4269.3 -84.5 4304.2 -122.2Q4327.8 -147.7 4349.1 -185.6ZM3597.5 -354.5Q3613.7 -402.1 3634.6 -428.7Q3655.5 -455.4 3685.6 -455.4Q3709.1 -455.4 3722 -439.8Q3734.8 -424.1 3734.8 -399.3Q3734.8 -364 3709.7 -335Q3684.7 -306 3644.5 -283.7Q3626.8 -274 3612.8 -264.6Q3598.7 -255.2 3587.5 -242.9Q3576.2 -230.7 3566.6 -212.8Q3557 -194.9 3548.2 -168.3L3467 70.6Q3445.5 135.4 3416.2 174.7Q3387 214 3344.9 231.8Q3302.9 249.5 3243.3 249.5Q3172.2 249.5 3135.2 230.1Q3098.2 210.6 3098.2 178.9Q3098.2 155.8 3113.3 140.1Q3128.4 124.3 3152 124.3Q3169.7 124.3 3185.6 135Q3201.6 145.7 3216.6 161.8Q3231.7 177.8 3246.3 193.8Q3260.9 209.8 3275.4 220.5Q3290 231.2 3305.4 231.2Q3317.4 231.2 3327.1 226.5Q3336.8 221.7 3343.8 212.5Q3350.9 203.3 3354.5 190.6Q3358.1 177.9 3358.1 161.6Q3358.1 152.3 3355.3 116.4Q3352.4 80.5 3347.9 28.9Q3343.4 -22.7 3338.2 -80.1Q3333 -137.4 3327.8 -191.5Q3322.6 -245.5 3318.8 -286Q3315 -326.5 3313.1 -342.8Q3311.1 -364.6 3306.8 -372.8Q3302.4 -381 3295.4 -381Q3287.2 -381 3279.1 -371.8Q3271.1 -362.5 3260.7 -341.3Q3258.7 -337.9 3257.5 -336.5Q3256.2 -335 3253.9 -335.5Q3252 -336 3251.3 -338Q3250.6 -339.9 3252.1 -342.8Q3266.6 -376.7 3289.8 -401.8Q3313.1 -427 3342.2 -441.1Q3371.4 -455.3 3402.9 -455.3Q3431.5 -455.3 3447.1 -438.7Q3462.8 -422.2 3465.5 -388.9Q3466.9 -372.9 3469.3 -339.4Q3471.8 -305.8 3475.2 -262.4Q3478.6 -219 3481.9 -174Q3485.1 -128.9 3488.2 -89.6Q3490.4 -61.2 3491.9 -40.2ZM6654.3 -619.7 6518.8 -118Q6507.5 -76.2 6510.3 -62.4Q6513.1 -48.7 6524.1 -48.7Q6534.3 -48.7 6545.3 -57.3Q6556.3 -65.8 6572.3 -87Q6574.2 -80.7 6576.5 -74.7Q6564.6 -53 6545 -35.2Q6522.1 -14.5 6488.6 -2.4Q6455.1 9.8 6411.2 9.8Q6374.7 9.8 6358.3 -1.8Q6341.9 -13.4 6341.1 -37.8Q6340.3 -62.2 6350.5 -99.5L6489 -604.4Q6497.8 -635.1 6496.2 -647.9Q6494.5 -660.6 6484.2 -660.6Q6474.5 -660.6 6462.1 -652.3Q6449.7 -644 6428.2 -619.6Q6425.4 -616.8 6423.7 -615.4Q6422 -614 6419.6 -614Q6418.9 -614 6418.6 -614.4Q6418 -615 6418.3 -616.5Q6418.7 -618.8 6420.6 -621.7Q6439.9 -654.4 6467.6 -679.7Q6495.2 -705 6527.1 -719.2Q6559 -733.4 6591.5 -733.4Q6621.3 -733.4 6638.8 -721.4Q6656.2 -709.4 6660.6 -684.3Q6664.9 -659.3 6654.3 -619.7ZM3326.8 -619.7 3271.3 -414.1Q3247.3 -387.3 3232.1 -352.1Q3226.7 -341 3230.5 -330.7Q3234.4 -319.6 3244.6 -315.4L3191.3 -118Q3180 -76.2 3182.8 -62.4Q3185.6 -48.7 3196.6 -48.7Q3206.8 -48.7 3217.8 -57.3Q3228.9 -65.9 3245.2 -87.6Q3249.3 -93.1 3250.6 -94.5Q3251.8 -96 3253.7 -95.9Q3256.1 -95.8 3256 -92.3Q3256 -88.8 3252.7 -81.9Q3240.3 -55.9 3217.5 -35.2Q3194.6 -14.5 3161.1 -2.4Q3127.6 9.8 3083.7 9.8Q3047.2 9.8 3030.8 -1.8Q3014.4 -13.4 3013.6 -37.8Q3012.8 -62.2 3023 -99.5L3161.5 -604.4Q3170.3 -635.1 3168.7 -647.9Q3167 -660.6 3156.7 -660.6Q3147 -660.6 3134.6 -652.3Q3122.2 -644 3100.7 -619.6Q3097.9 -616.8 3096.2 -615.4Q3094.5 -614 3092.1 -614Q3091.4 -614 3091.1 -614.4Q3090.5 -615 3090.8 -616.5Q3091.2 -618.8 3093.1 -621.7Q3112.4 -654.4 3140.1 -679.7Q3167.7 -705 3199.6 -719.2Q3231.5 -733.4 3264 -733.4Q3293.8 -733.4 3311.3 -721.4Q3328.7 -709.4 3333.1 -684.3Q3337.4 -659.3 3326.8 -619.7ZM6758.7 -223.7Q6753.5 -159.6 6774.8 -122.3Q6799.2 -79.8 6860.8 -79.8Q6886.9 -79.8 6910.5 -90.2Q6934 -100.6 6954.6 -121.9Q6975.2 -143.2 6992.6 -175.6Q6994.9 -179 6996.8 -180.2Q6998.7 -181.5 7000.6 -180.6Q7003 -180.1 7003.5 -177.3Q7004 -174.4 7002.1 -170.5Q6976.4 -112.3 6939.5 -72Q6902.6 -31.8 6854.7 -11Q6806.8 9.8 6748.2 9.8Q6692.4 9.8 6653.5 -13.6Q6614.5 -36.9 6597.1 -82.4Q6579.6 -127.9 6587.6 -193.9Q6594.6 -249.2 6618 -297.7Q6641.3 -346.1 6678.2 -382.5Q6715 -418.8 6762.9 -439.4Q6810.7 -460 6866.4 -460Q6918.7 -460 6951.8 -441.3Q6985 -422.7 7000.2 -392.6Q7003 -387.2 7005.2 -381.6Q6994.9 -368.3 6986 -353.5Q6985.8 -353.1 6985.6 -352.8Q6981 -344.4 6980.6 -337.6Q6980.1 -328.9 6985 -322.1Q6991.4 -313.3 7002.3 -312.6Q7003.1 -312.5 7003.9 -312.5Q7011.1 -312.5 7017.4 -315.9Q7020.7 -312.9 7028.1 -311.7Q7031.9 -311.3 7033 -310.2Q7034 -309 7034.1 -307.5Q7034.2 -306.4 7033.1 -304.9Q7032.1 -303.5 7028.4 -302.5Q7019.1 -300.1 6989.9 -291.8Q6960.7 -283.4 6920.8 -271.5Q6880.9 -259.6 6838.1 -247.1Q6795.6 -234.7 6758.7 -223.7ZM1898.3 -11.3Q1926.8 -11.3 1956.8 -28.9Q1986.8 -46.6 2016.3 -86.3Q2045.7 -126.1 2072.5 -192.9Q2099.3 -259.6 2120.9 -357.4Q2140.6 -445.9 2145 -508.9Q2149.3 -571.9 2141 -611.8Q2132.7 -651.6 2113.8 -670.1Q2094.9 -688.7 2067.8 -688.7H2054.3Q2034.3 -688.7 2018.3 -673.9Q2002.3 -659.2 1993.5 -627.5Q1989.5 -613 1980.5 -579.8Q1971.6 -546.7 1959.5 -501.1Q1947.4 -455.6 1934 -404.5Q1920.6 -353.3 1907.1 -302.2Q1893.7 -251.1 1882.1 -206.8Q1870.5 -162.4 1862.3 -130.7Q1854.1 -99 1851 -86.9Q1841.5 -48.7 1849.1 -30Q1856.7 -11.3 1882.7 -11.3ZM7003.9 -334.5Q7002.5 -334.6 7002.6 -336.3Q7002.6 -338 7004.9 -342.2Q7025 -375.8 7053.4 -401.2Q7081.9 -426.7 7115.4 -441.1Q7149 -455.5 7183 -455.5Q7216.5 -455.5 7231.3 -441.4Q7246.1 -427.3 7246.1 -404.3Q7246.1 -381.6 7239.7 -358.3Q7233.3 -335 7223.7 -310Q7221.7 -304.9 7219.8 -299.7Q7221.6 -303.6 7223.5 -307.5Q7246.6 -354.9 7273.2 -387.9Q7299.8 -420.9 7328.7 -438.2Q7357.7 -455.5 7388 -455.5Q7424.1 -455.5 7439.9 -427Q7455.7 -398.5 7449.4 -358.2Q7444.5 -327.2 7431.5 -306.3Q7418.6 -285.3 7399.8 -274.5Q7381 -263.7 7358.2 -263.7Q7333.8 -263.7 7318.8 -275.5Q7303.8 -287.3 7303.8 -312Q7303.8 -324 7306.4 -335.5Q7309.1 -346.9 7309.1 -356.6Q7309.1 -366.1 7305.9 -371Q7302.7 -375.9 7295.5 -375.9Q7283 -375.9 7265.8 -356.1Q7248.7 -336.3 7230.5 -297.7Q7212.2 -259 7196.3 -202Q7185.6 -164.1 7178.6 -136.3Q7171.5 -108.6 7171.5 -93Q7171.5 -78.5 7179.5 -70.7Q7187.5 -62.9 7195.5 -58.3Q7203.5 -53.7 7203.5 -47.9Q7203.5 -39.3 7181.3 -25.4Q7159.1 -11.6 7122.4 -0.9Q7085.8 9.8 7043.1 9.8Q7017.6 9.8 7005.6 0.5Q6993.7 -8.7 6992.5 -25.3Q6991.4 -42 6997.7 -64.7L7073.5 -323.5Q7083.1 -356 7081.6 -369.3Q7080.2 -382.6 7069.4 -382.6Q7059.8 -382.6 7047.2 -374Q7034.6 -365.4 7012.5 -340.1Q7009.7 -336.8 7007.8 -335.7Q7005.8 -334.5 7003.9 -334.5ZM6284.4 -118Q6272 -76.8 6275.3 -62.7Q6278.7 -48.7 6289.7 -48.7Q6299.9 -48.7 6310.9 -57.3Q6315.5 -60.9 6321 -66.7Q6319.3 -54.4 6319.1 -43.9Q6304.6 -29 6285.1 -16.7Q6242.9 9.8 6176.8 9.8Q6140.3 9.8 6123.4 -2.1Q6106.5 -13.9 6105.7 -38.3Q6104.8 -62.7 6116.1 -99.5L6185.1 -323.4Q6195.3 -355.8 6193.6 -369.2Q6191.9 -382.6 6181.1 -382.6Q6171.5 -382.6 6158.9 -374Q6146.3 -365.4 6124.2 -340.1Q6121.4 -337.3 6119.7 -335.9Q6118 -334.5 6115.6 -334.5Q6114.9 -334.5 6114.5 -334.9Q6114 -335.5 6114.3 -336.8Q6114.7 -338.9 6116.6 -342.2Q6146.5 -392.2 6192 -423.9Q6237.6 -455.5 6289.3 -455.5Q6319.6 -455.5 6337.6 -442.5Q6355.6 -429.6 6360 -403.9Q6364.3 -378.2 6352.4 -340ZM2956.9 -118Q2944.5 -76.8 2947.8 -62.7Q2951.2 -48.7 2962.2 -48.7Q2972.4 -48.7 2983.4 -57.3Q2988 -60.9 2993.5 -66.7Q2991.8 -54.4 2991.6 -43.9Q2977.1 -29 2957.6 -16.7Q2915.4 9.8 2849.3 9.8Q2812.8 9.8 2795.9 -2.1Q2779 -13.9 2778.2 -38.3Q2777.3 -62.7 2788.6 -99.5L2857.6 -323.4Q2867.8 -355.8 2866.1 -369.2Q2864.4 -382.6 2853.6 -382.6Q2844 -382.6 2831.4 -374Q2818.8 -365.4 2796.7 -340.1Q2793.9 -337.3 2792.2 -335.9Q2790.5 -334.5 2788.1 -334.5Q2787.4 -334.5 2787 -334.9Q2786.5 -335.5 2786.8 -336.8Q2787.2 -338.9 2789.1 -342.2Q2819 -392.2 2864.5 -423.9Q2910.1 -455.5 2961.8 -455.5Q2992.1 -455.5 3010.1 -442.5Q3028.1 -429.6 3032.5 -403.9Q3036.8 -378.2 3024.9 -340ZM1267.3 -433.8Q1263.1 -421.7 1261.1 -409.7Q1258.9 -397.8 1258.3 -388.2Q1257.6 -378.5 1257.6 -373.4Q1257.6 -367.5 1260.1 -363.9Q1262.6 -360.2 1262.6 -355.1Q1262.6 -344.1 1244 -337.5Q1225.4 -330.9 1190.4 -330.9Q1176 -330.9 1169.7 -334Q1163.6 -337.1 1163.1 -344.5Q1162.8 -351.9 1166 -364.5L1221.4 -570.4Q1233.9 -617 1257.8 -649.8Q1281.6 -682.7 1317.4 -700.1Q1353.2 -717.4 1401.1 -717.4Q1434.6 -717.4 1452.2 -706.8Q1469.7 -696.3 1469.7 -680.5Q1469.7 -670.1 1462.3 -662.8Q1455 -655.4 1442.4 -655.4Q1430.3 -655.4 1419.9 -662.9Q1409.6 -670.4 1400.1 -680.3Q1390.6 -690.3 1381.4 -697.8Q1372.3 -705.3 1362.4 -705.3Q1356.8 -705.3 1351.3 -702Q1345.9 -698.9 1341.3 -691.5Q1336.7 -684.1 1333.2 -671.6L1278.5 -476.1Q1295.7 -509.9 1315.5 -530.2Q1338.3 -553.4 1360.8 -563.1Q1383.4 -572.9 1401.4 -572.9Q1418.6 -572.9 1428 -565.5Q1437.4 -558.1 1439.2 -544.3Q1440.9 -530.5 1434.9 -510.9L1401 -397.4Q1394.5 -375.8 1396.3 -368.6Q1398.1 -361.3 1403.7 -361.3Q1409 -361.3 1414.8 -365.8Q1420.5 -370.3 1429 -381.6Q1431.1 -384.4 1431.8 -385.1Q1432.4 -385.9 1433.4 -385.9Q1434.6 -385.8 1434.6 -384Q1434.6 -382.2 1432.9 -378.6Q1423.2 -358.5 1401.6 -344.7Q1379.9 -330.9 1345.2 -330.9Q1326.5 -330.9 1317.7 -337.1Q1308.9 -343.3 1308.5 -355.9Q1308.1 -368.6 1313.9 -387.7L1345.5 -492.3Q1352.3 -514.7 1350.4 -522.4Q1348.5 -530.2 1338.9 -530.2Q1332.7 -530.2 1324.1 -524.6Q1315.4 -519 1305.7 -507.2Q1295.9 -495.5 1286 -477.2Q1276.1 -459 1267.3 -433.8ZM1005 -705.1Q1018.9 -705.1 1039.7 -702.1Q1060.5 -699 1083.6 -694.4Q1106.7 -689.8 1127.9 -685.1Q1149.2 -680.5 1164.9 -677.4Q1180.6 -674.3 1185.9 -674.3Q1192.7 -674.3 1196.5 -677.2Q1200.3 -680.1 1200.5 -686Q1200.9 -692.9 1198.5 -703Q1196.2 -713.1 1196.6 -726.2Q1196.9 -742.1 1206 -752.1Q1215.2 -762.1 1229.1 -762.1Q1242.7 -762.1 1251.8 -751.7Q1260.9 -741.2 1260.6 -724.3Q1260.2 -698.9 1243.1 -683.4Q1226 -667.9 1200.8 -667.9Q1188.2 -667.9 1169 -671.2Q1158.3 -673.1 1146.5 -675.5Q1145 -670.1 1140.8 -655.1Q1135.7 -636.7 1128.2 -609Q1120.7 -581.3 1111.9 -549Q1103.2 -516.7 1094.4 -484.4Q1085.6 -452 1078.1 -424.2Q1070.6 -396.4 1065.5 -378Q1060.5 -359.6 1059.2 -355.3Q1057.6 -350.2 1059.3 -347.2Q1061.1 -344.2 1066.7 -343.4L1087 -340.8Q1091.4 -340.3 1091.4 -338.3Q1091.4 -337.2 1090.4 -336.6Q1089.5 -336 1087.5 -336H926.1Q924.6 -336 923.8 -336.5Q923 -337 923 -338Q923 -339.1 923.8 -339.6Q924.6 -340.1 926.4 -340.4L947.8 -343.2Q952.1 -343.7 954.9 -346.7Q957.8 -349.7 959.6 -355.7Q961.2 -360.3 966.8 -380.1Q972.4 -399.9 980.6 -429.4Q988.8 -458.9 998.5 -493.2Q1008.1 -527.6 1017.7 -562Q1027.2 -596.4 1035.3 -625.6Q1043.4 -654.9 1048.8 -674.3Q1052.8 -689 1054.4 -694.9Q1046.5 -696.4 1039 -697.7Q1018.8 -701 1004.7 -701Q988.3 -701 980 -694.7Q971.8 -688.4 971.3 -674.4Q971 -662.7 974.1 -653.6Q977.1 -644.5 980.3 -635.4Q983.4 -626.3 983.1 -614.9Q982.9 -600.4 973.6 -591.5Q964.5 -582.6 949.3 -582.6Q933.5 -582.7 924.5 -594.8Q915.5 -606.9 916.2 -627.6Q917 -648.3 927.7 -665.9Q938.3 -683.6 958 -694.4Q977.7 -705.1 1005 -705.1ZM4562.8 -7.3Q4579.1 -7.3 4596.9 -32.5Q4614.8 -57.7 4631.8 -98.9Q4648.8 -140.2 4662.7 -189.1Q4676.7 -238 4685.6 -286.6Q4694.6 -335.1 4695.7 -374.4Q4697.4 -400.7 4693.1 -415.5Q4688.9 -430.4 4680.8 -436.4Q4672.7 -442.5 4661.6 -442.7Q4644.8 -442.9 4626.7 -417.8Q4608.7 -392.7 4591.5 -351.5Q4574.3 -310.3 4560.1 -261.3Q4546 -212.2 4537.3 -163.4Q4528.6 -114.5 4527 -74.7Q4525.7 -48 4529.8 -33.3Q4533.9 -18.6 4542.7 -13Q4551.4 -7.3 4562.8 -7.3ZM5878.2 -447.5 5766.2 -26.2Q5779.9 -18.4 5796.5 -18.2Q5824.8 -18 5852.3 -42Q5879.8 -66 5903.1 -116.4Q5926.5 -166.8 5940.9 -246.2Q5954.3 -318 5950.3 -362.3Q5946.3 -406.6 5930 -426.9Q5913.6 -447.3 5889.7 -447.6Q5883.9 -447.7 5878.2 -447.5ZM2448.6 -107.9Q2447 -69 2454.8 -54.5Q2462.6 -40.1 2474.2 -40.1Q2487.2 -40.1 2500.4 -53.4Q2513.6 -66.8 2527.1 -93.5Q2540.7 -120.1 2554.8 -159Q2568.9 -197.9 2583.9 -248.7Q2598.8 -299.5 2615.1 -361.8Q2625 -399.6 2624.4 -421.3Q2623.9 -443.1 2603.5 -443.1Q2582.5 -443.1 2560.8 -421.7Q2539.1 -400.4 2519.5 -364.6Q2499.8 -328.8 2484.3 -284.9Q2468.9 -240.9 2459.3 -195.1Q2449.7 -149.2 2448.6 -107.9ZM1523.3 -452.3Q1520.6 -419 1531.7 -399.6Q1544.3 -377.5 1576.4 -377.5Q1590 -377.5 1602.2 -382.9Q1614.4 -388.3 1625.2 -399.4Q1635.9 -410.5 1644.9 -427.3Q1646.1 -429.1 1647.1 -429.7Q1648.1 -430.4 1649.1 -429.9Q1650.3 -429.7 1650.6 -428.2Q1650.8 -426.7 1649.9 -424.7Q1636.5 -394.4 1617.3 -373.4Q1598.1 -352.5 1573.2 -341.7Q1548.3 -330.9 1517.8 -330.9Q1488.8 -330.9 1468.6 -343.1Q1448.3 -355.2 1439.3 -378.8Q1430.2 -402.5 1434.3 -436.8Q1438 -465.6 1450.1 -490.8Q1462.2 -516 1481.4 -534.9Q1500.6 -553.8 1525.5 -564.5Q1550.3 -575.2 1579.3 -575.2Q1606.5 -575.2 1623.7 -565.5Q1641 -555.8 1648.9 -540.2Q1656.8 -524.5 1655.9 -506.6Q1655.7 -503.2 1657.1 -501Q1658.6 -498.9 1663.4 -498.1Q1665.4 -497.9 1665.9 -497.3Q1666.4 -496.7 1666.5 -495.9Q1666.5 -495.3 1666 -494.5Q1665.5 -493.8 1663.5 -493.3Q1658.7 -492.1 1643.5 -487.7Q1628.3 -483.4 1607.6 -477.2Q1586.8 -471 1564.6 -464.5Q1542.5 -458 1523.3 -452.3ZM2967.2 -499.5Q2934.1 -499.5 2915.5 -516.3Q2896.8 -533.1 2896.8 -559.4Q2896.8 -583.8 2911.1 -607.6Q2925.5 -631.4 2950.9 -647.2Q2976.3 -663 3010 -663Q3050.6 -663 3068.6 -646.2Q3073.2 -641.9 3076.6 -637Q3075.5 -635.1 3074.4 -633.3Q3070.4 -627 3069.2 -620.6Q3066.6 -607.7 3075.5 -598.8Q3080.1 -594.3 3086.1 -592.8Q3083.9 -571 3072.7 -551.9Q3058.8 -528.1 3032.3 -513.8Q3005.8 -499.5 2967.2 -499.5ZM6294.7 -499.5Q6261.6 -499.5 6243 -516.3Q6224.3 -533.1 6224.3 -559.4Q6224.3 -583.8 6238.6 -607.6Q6253 -631.4 6278.4 -647.2Q6303.8 -663 6337.5 -663Q6378.1 -663 6396.1 -646.2Q6400.7 -641.9 6404.1 -637Q6403 -635.1 6401.9 -633.3Q6397.9 -627 6396.7 -620.7Q6394.1 -607.7 6403 -598.8Q6407.6 -594.3 6413.6 -592.8Q6411.4 -571 6400.2 -551.9Q6386.3 -528.1 6359.8 -513.8Q6333.3 -499.5 6294.7 -499.5ZM6759.9 -235.7Q6772 -239.3 6784.8 -243.2Q6814.2 -252.1 6841.5 -260.3Q6860.2 -265.8 6874.8 -270.1Q6881 -287.7 6885.6 -311.6Q6891.3 -341.4 6891.7 -379.9Q6892.2 -410.4 6884.8 -427.8Q6877.4 -445.1 6862.8 -445.1Q6847.3 -445.1 6831.8 -431.5Q6816.4 -417.9 6802.6 -391.6Q6788.8 -365.3 6777.9 -327.7Q6767 -290.2 6760.7 -242.2Q6760.3 -238.9 6759.9 -235.7ZM1523.9 -458.6Q1530.2 -460.5 1536.9 -462.5Q1552.1 -467.1 1566.3 -471.4Q1576.1 -474.2 1583.6 -476.4Q1586.9 -485.6 1589.3 -498Q1592.2 -513.5 1592.4 -533.5Q1592.7 -549.4 1588.9 -558.5Q1585 -567.5 1577.4 -567.5Q1569.4 -567.5 1561.3 -560.4Q1553.3 -553.3 1546.1 -539.6Q1538.9 -526 1533.3 -506.4Q1527.6 -486.9 1524.3 -461.9Q1524.1 -460.2 1523.9 -458.6Z", "x0": 914.1, "y0": -764.1, "w": 6539.1, "h": 1015.6}, "full": {"d": "M1576.5 -3.5Q1576.5 -5.5 1578 -6.7Q1579.5 -7.9 1583 -8.4L1623.2 -13.8Q1630.2 -14.8 1634.7 -17.8Q1639.2 -20.8 1642.1 -26.1Q1644.9 -31.4 1646.6 -38.2Q1651.4 -55.6 1662.1 -95.1Q1672.8 -134.6 1687.3 -188.1Q1701.8 -241.6 1718.1 -301.6Q1734.4 -361.7 1750.3 -420.8Q1766.1 -479.9 1779.8 -530.5Q1793.4 -581.1 1802.5 -615.7Q1811.6 -650.4 1814.2 -660.7Q1816.8 -673.1 1813.3 -678.8Q1809.8 -684.5 1798.1 -686L1759.7 -691.1Q1755.4 -691.7 1754.1 -692.9Q1752.8 -694.1 1752.8 -696.1Q1752.8 -698 1754.5 -699Q1756.1 -700 1759.5 -700H2073.6Q2140.2 -700 2193.3 -678Q2246.5 -655.9 2281.1 -611.9Q2315.6 -567.8 2326.6 -501.8Q2337.6 -435.8 2319.7 -347.3Q2318.9 -343 2317.9 -338.8Q2317.7 -338.4 2317.3 -338Q2281.9 -291.3 2262.1 -237Q2249.6 -202.6 2244.5 -167.3Q2215.6 -126.8 2177.7 -95.1Q2123.2 -49.4 2050.9 -24.7Q1978.6 0 1890.2 0H1582.4Q1579.4 0 1578 -0.8Q1576.5 -1.5 1576.5 -3.5ZM5904.5 -546.5 5881.4 -459.7Q5898 -460.5 5916 -460.4Q5984.7 -459.9 6030.9 -431.3Q6067.7 -408.5 6088.2 -372.2Q6085 -367.3 6081.9 -362.2Q6076.9 -353.4 6075.2 -345Q6073.7 -338 6074.5 -331Q6076 -317.8 6085 -308Q6095.8 -296.1 6111.8 -294.7Q6114.4 -267.6 6110.9 -237.1Q6102.8 -164.6 6064.4 -109.9Q6026 -55.1 5968 -24.7Q5910.1 5.7 5843.3 5.4Q5795.4 5.3 5766.9 -12.1Q5765 -13.3 5763.1 -14.5L5713 174Q5707.3 195.2 5705.5 205.9Q5705 208.7 5706 211Q5708.5 217.1 5721.6 218.9L5758.6 223.9Q5763.2 224.3 5765.1 225.5Q5767 226.7 5767 228.6Q5767 230.5 5765.1 231.7Q5763.2 232.9 5759.4 232.9L5493.5 236.4Q5490.6 236.4 5489.1 235.7Q5487.7 235 5487.7 233.1Q5487.7 231.2 5489.1 230Q5490.6 228.8 5494 228.3Q5514.1 224.9 5523.3 221Q5532.5 217 5536.4 209.3Q5540.4 201.5 5544.3 186.8L5706.8 -394.1Q5675.5 -373.4 5647 -344.8Q5645.1 -342.8 5642.4 -342.7Q5639.8 -342.7 5638.3 -344.1Q5636.3 -346 5637 -348.6Q5637.6 -351.3 5640 -353.7Q5671.9 -384.7 5708.9 -409Q5710.1 -409.8 5711.4 -410.6L5729.4 -475Q5731.3 -481.2 5747.7 -491Q5764.1 -500.8 5787.8 -512Q5811.5 -523.1 5835.7 -533.3Q5859.8 -543.5 5877.6 -549.8Q5895.5 -556 5899.7 -556Q5903.1 -556 5904.5 -554.2Q5905.9 -552.3 5904.5 -546.5ZM5103 -54.3 5174.5 -300.6Q5186.7 -343.6 5183.2 -358.5Q5179.6 -373.4 5162.9 -373.4Q5148.3 -373.4 5125.9 -354.7Q5103.5 -335.9 5078.5 -295.2Q5053.5 -254.6 5030.3 -188.7Q5021.9 -164.7 5016.4 -142.1Q5010.9 -119.5 5008.2 -101.1Q5005.6 -82.7 5005.6 -71.8Q5005.6 -60.5 5010.4 -53.6Q5015.1 -46.6 5015.1 -36.6Q5015.1 -15.4 4979.6 -2.8Q4944.1 9.8 4878.1 9.8Q4838.6 9.8 4831 -5Q4823.5 -19.8 4833.9 -55.4L4913.4 -324.6Q4922.8 -356 4921.2 -369.3Q4919.7 -382.6 4908.9 -382.6Q4899.3 -382.6 4886.7 -374Q4874.1 -365.4 4852 -340.1Q4849.2 -337.3 4847.5 -335.9Q4845.8 -334.5 4843.4 -334.5Q4842.7 -334.5 4842.3 -334.9Q4841.8 -335.5 4842.1 -336.8Q4842.5 -338.9 4844.4 -342.2Q4874.3 -392.2 4923 -423.9Q4971.7 -455.5 5022.5 -455.5Q5054.2 -455.5 5069.9 -442.1Q5085.6 -428.7 5085.6 -402.5Q5085.6 -385.8 5080.9 -365Q5076.1 -344.3 5069.5 -323.2Q5062.9 -302.2 5056.6 -283.2Q5054.4 -276.6 5052.6 -270.7Q5085.2 -335.4 5122.9 -374.2Q5165.9 -418.4 5209 -436.9Q5252.2 -455.5 5288.1 -455.5Q5320.4 -455.5 5336.7 -442.2Q5353 -429 5353 -398.4Q5353 -385.7 5348.5 -366.9Q5344.1 -348.1 5337.5 -327.4Q5331 -306.6 5324 -286.7Q5322 -281 5320.2 -275.7Q5342.3 -314.3 5365.4 -344Q5395.1 -382 5426.3 -406.8Q5457.6 -431.6 5489.1 -443.5Q5520.6 -455.5 5551.8 -455.5Q5583 -455.5 5600.7 -441.9Q5618.5 -428.3 5622.1 -401.8Q5622.7 -397.3 5622.9 -392.5Q5617.2 -387.3 5611.7 -382Q5601.4 -371.7 5598.1 -358.1Q5595.3 -346.5 5598.5 -335.1Q5601.5 -324.9 5608.9 -316.9L5552.1 -118Q5540.2 -76.4 5543.4 -62.5Q5546.6 -48.7 5557.4 -48.7Q5563.3 -48.7 5569.4 -51.6L5561.2 -22Q5557.3 -19.3 5553.2 -16.7Q5511.5 9.8 5445.4 9.8Q5408.8 9.8 5392.4 -2.1Q5376 -14 5375.2 -38.3Q5374.4 -62.7 5384.7 -99.5L5442.6 -300.6Q5454.7 -343.6 5451.2 -358.5Q5447.7 -373.4 5431.1 -373.4Q5416.4 -373.4 5394 -354.7Q5371.6 -335.9 5346.6 -295.3Q5321.6 -254.6 5298.4 -188.2Q5290 -164.9 5284.9 -142.1Q5279.9 -119.4 5277.4 -100.9Q5275 -82.3 5275 -71.4Q5275 -60.1 5279.8 -53.2Q5284.5 -46.3 5284.5 -36.3Q5284.5 -15.3 5248.9 -2.6Q5213.4 10 5148 10Q5121.5 10 5109.6 3.7Q5097.7 -2.6 5097 -16.8Q5096.3 -31 5103 -54.3ZM758.5 -188.1Q750.4 -164.9 746.4 -141.8Q742.3 -118.8 741.1 -100.3Q739.8 -81.8 739.8 -71.9Q739.8 -60.5 744.6 -53.6Q749.3 -46.6 749.3 -36.7Q749.3 -15.5 713.6 -2.9Q677.8 9.8 610.5 9.8Q582.8 9.8 570.8 3.8Q558.9 -2.1 558.1 -16.3Q557.4 -30.5 563.7 -54.8L670.2 -450.8Q694.2 -540.3 740.1 -603.5Q786 -666.7 854.8 -700.1Q923.7 -733.4 1015.7 -733.4Q1080.1 -733.4 1113.9 -713.1Q1147.7 -692.9 1147.7 -662.5Q1147.7 -642.5 1133.5 -628.4Q1119.4 -614.3 1095.2 -614.3Q1071.8 -614.3 1051.9 -628.7Q1032 -643 1013.8 -662.2Q995.6 -681.3 977.9 -695.7Q960.3 -710.1 941.3 -710.1Q930.5 -710.1 920 -703.9Q909.6 -697.8 900.7 -683.6Q891.8 -669.4 885.2 -645.4L780 -269.4Q813 -334.5 851.2 -373.5Q894.9 -418 938.2 -436.7Q981.6 -455.5 1016.3 -455.5Q1049.4 -455.5 1067.4 -441.3Q1085.5 -427.1 1088.9 -400.6Q1092.3 -374 1080.8 -336.4L1075.1 -317.5Q1074.6 -316.3 1074 -315.1Q1048.1 -261.4 1040.1 -200.2L1015.5 -118Q1003 -76.5 1006.5 -62.6Q1009.9 -48.7 1020.8 -48.7Q1030.9 -48.7 1042 -57.3Q1046.6 -60.9 1052.2 -66.9Q1055 -59.6 1058.3 -52.8Q1041.6 -32.6 1016.6 -16.7Q974.9 9.8 908.3 9.8Q872.2 9.8 855.3 -2.1Q838.4 -14 837.6 -38.3Q836.9 -62.7 848 -99.5L908.8 -300.6Q921.9 -343.6 918.2 -358.5Q914.5 -373.4 896.1 -373.4Q884.2 -373.4 867.6 -362.7Q851 -351.9 832.2 -329.3Q813.4 -306.7 794.4 -271.6Q775.3 -236.5 758.5 -188.1ZM2710.3 -119.6Q2698.8 -76.6 2701.4 -62.6Q2704 -48.7 2715.2 -48.7Q2725.4 -48.7 2736.3 -57.3Q2737.7 -58.4 2739.1 -59.7Q2737.9 -47.8 2738.2 -37.4Q2726.3 -26.3 2711.5 -16.7Q2670.5 9.8 2611.1 9.8Q2572.5 9.8 2557.4 -5.7Q2542.3 -21.2 2542.3 -48.7Q2542.3 -56.9 2544.2 -69.3Q2546.1 -81.7 2549.2 -96.3Q2551.3 -105.7 2553.5 -115.2Q2539.6 -84.9 2524.4 -61.8Q2501 -26.3 2470.1 -8.3Q2439.3 9.8 2396.3 9.8Q2340.1 9.8 2309.7 -25.3Q2279.2 -60.4 2281.1 -123.9Q2282 -174.7 2299.7 -223.3Q2317.4 -271.9 2349.2 -313.8Q2381.1 -355.8 2424.4 -387.6Q2467.6 -419.4 2519.7 -437.4Q2571.9 -455.5 2630.3 -455.5Q2677.5 -455.5 2719 -448.7Q2760.5 -441.9 2786.3 -433.4Q2798.3 -429.5 2804.7 -426.3Q2776.1 -398.4 2754.4 -362.2Q2749.4 -353.4 2747.6 -345Q2746.2 -338 2747 -331Q2748.5 -317.8 2757.5 -308Q2758.8 -306.5 2760.1 -305.3ZM4655.8 -459.8Q4719.6 -459.5 4765.6 -433.5Q4800.7 -413.7 4822.4 -381.6Q4815.7 -372.2 4809.7 -362.2Q4804.7 -353.4 4802.9 -345Q4801.5 -338 4802.3 -331Q4803.8 -317.8 4812.8 -308Q4824.1 -295.5 4841.2 -294.6Q4842.3 -294.5 4843.4 -294.5Q4847.6 -294.5 4851.6 -295.2Q4853.1 -276 4851.1 -254.9L4814.6 -131.4Q4795 -95.1 4765.5 -66.3Q4729.1 -30.6 4678.2 -10.4Q4627.3 9.8 4562.7 9.8Q4503.1 9.8 4457.6 -15.9Q4412.1 -41.5 4388.9 -88.6Q4365.7 -135.7 4372.2 -198.9Q4378.6 -255.2 4400.7 -302.8Q4422.8 -350.4 4459.5 -385.7Q4496.2 -421 4545.7 -440.5Q4595.2 -460.1 4655.8 -459.8ZM253.9 -709.9Q280.7 -709.9 320.7 -704Q360.7 -698 405.1 -689.2Q449.5 -680.3 490.4 -671.4Q531.3 -662.5 561.4 -656.5Q591.6 -650.6 601.8 -650.6Q614.9 -650.6 622.2 -656.2Q629.6 -661.7 630 -673Q630.7 -686.4 626.2 -705.8Q621.7 -725.1 622.4 -750.4Q623.1 -781 640.6 -800.2Q658.2 -819.5 684.9 -819.5Q711.1 -819.5 728.6 -799.4Q746.1 -779.3 745.6 -746.7Q744.7 -697.8 711.8 -668Q678.9 -638.2 630.6 -638.2Q606.3 -638.2 569.4 -644.7Q548.8 -648.3 526.2 -652.8Q523.2 -642.5 515.2 -613.7Q505.4 -578.3 490.9 -525Q476.4 -471.7 459.6 -409.6Q442.8 -347.5 425.9 -285.3Q408.9 -223 394.5 -169.6Q380.2 -116.2 370.4 -80.8Q360.7 -45.3 358.3 -37.2Q355.2 -27.3 358.5 -21.5Q361.8 -15.7 372.6 -14.3L411.7 -9.2Q420.2 -8.3 420.2 -4.4Q420.2 -2.4 418.3 -1.2Q416.5 0 412.6 0H102.2Q99.3 0 97.8 -1Q96.3 -2 96.3 -3.9Q96.3 -6 97.9 -6.9Q99.4 -7.9 102.8 -8.4L144 -13.9Q152.2 -14.9 157.7 -20.6Q163.2 -26.4 166.7 -37.8Q169.7 -46.7 180.5 -84.8Q191.3 -122.9 207.1 -179.6Q222.9 -236.3 241.5 -302.4Q260 -368.5 278.4 -434.7Q296.7 -500.8 312.3 -557Q327.9 -613.2 338.2 -650.5Q346 -678.8 349.1 -690.3Q333.9 -693.1 319.4 -695.5Q280.6 -701.9 253.4 -701.9Q221.9 -701.9 206 -689.8Q190.2 -677.7 189.2 -650.8Q188.7 -628.2 194.5 -610.7Q200.4 -593.2 206.4 -575.8Q212.5 -558.3 211.9 -536.3Q211.4 -508.5 193.7 -491.4Q176.1 -474.2 146.8 -474.2Q116.5 -474.4 99.2 -497.7Q81.8 -520.9 83.2 -560.7Q84.8 -600.5 105.3 -634.5Q125.8 -668.5 163.7 -689.2Q201.5 -709.9 253.9 -709.9ZM4331.2 -156.5Q4331.8 -146.4 4333.1 -136.6Q4314.9 -108.7 4294.5 -86.8Q4247 -35.8 4190.5 -13Q4134 9.8 4070.6 9.8Q3987.6 9.8 3928.2 -29.6Q3868.7 -69 3844.3 -144.8Q3819.9 -220.5 3840.6 -329.1Q3856.8 -414.4 3894.9 -484.7Q3933 -555 3987.1 -605.7Q4041.2 -656.5 4106.1 -684.1Q4170.9 -711.7 4240.1 -711.7Q4277.2 -711.7 4302.8 -701.7Q4328.5 -691.8 4345.3 -679Q4362 -666.2 4371.3 -656.2Q4380.5 -646.3 4383.9 -646.3Q4388.3 -646.3 4400.2 -655.8Q4412.2 -665.3 4426.5 -677.6Q4440.8 -689.9 4451.8 -699.4Q4462.8 -708.9 4465.2 -708.9Q4468.1 -708.9 4469.1 -706.5Q4470.1 -704.1 4469.6 -699.6L4450.8 -466.6Q4450.4 -461.7 4449.4 -459.6Q4448.4 -457.4 4446 -457.4Q4441.2 -457.3 4439.1 -465.7L4431.1 -493.7Q4400.7 -599.6 4362.4 -642.4Q4324.2 -685.2 4277.6 -685.2Q4242.5 -685.2 4209.3 -663.4Q4176.1 -641.7 4147.1 -599.9Q4118.1 -558.2 4095.2 -498Q4072.3 -437.9 4057.4 -360.8Q4035.3 -244.2 4044.4 -176.8Q4053.6 -109.5 4086.3 -80.8Q4119.1 -52.2 4166.1 -52.2Q4198.3 -52.2 4233.8 -68.4Q4269.3 -84.5 4304.2 -122.2Q4318.1 -137.2 4331.2 -156.5ZM3597.5 -354.5Q3613.7 -402.1 3634.6 -428.7Q3655.5 -455.4 3685.6 -455.4Q3709.1 -455.4 3722 -439.8Q3734.8 -424.1 3734.8 -399.3Q3734.8 -364 3709.7 -335Q3684.7 -306 3644.5 -283.7Q3626.8 -274 3612.8 -264.6Q3598.7 -255.2 3587.5 -242.9Q3576.2 -230.7 3566.6 -212.8Q3557 -194.9 3548.2 -168.3L3467 70.6Q3445.5 135.4 3416.2 174.7Q3387 214 3344.9 231.8Q3302.9 249.5 3243.3 249.5Q3172.2 249.5 3135.2 230.1Q3098.2 210.6 3098.2 178.9Q3098.2 155.8 3113.3 140.1Q3128.4 124.3 3152 124.3Q3169.7 124.3 3185.6 135Q3201.6 145.7 3216.6 161.8Q3231.7 177.8 3246.3 193.8Q3260.9 209.8 3275.4 220.5Q3290 231.2 3305.4 231.2Q3317.4 231.2 3327.1 226.5Q3336.8 221.7 3343.8 212.5Q3350.9 203.3 3354.5 190.6Q3358.1 177.9 3358.1 161.6Q3358.1 152.3 3355.3 116.4Q3352.4 80.5 3347.9 28.9Q3343.4 -22.7 3338.2 -80.1Q3333 -137.4 3327.8 -191.5Q3322.6 -245.5 3318.8 -286Q3315 -326.5 3313.1 -342.8Q3311.1 -364.6 3306.8 -372.8Q3302.4 -381 3295.4 -381Q3287.2 -381 3279.1 -371.8Q3271.1 -362.5 3260.7 -341.3Q3258.7 -337.9 3257.5 -336.5Q3256.2 -335 3253.9 -335.5Q3252 -336 3251.3 -338Q3250.6 -339.9 3252.1 -342.8Q3266.6 -376.7 3289.8 -401.8Q3313.1 -427 3342.2 -441.1Q3371.4 -455.3 3402.9 -455.3Q3431.5 -455.3 3447.1 -438.7Q3462.8 -422.2 3465.5 -388.9Q3466.9 -372.9 3469.3 -339.4Q3471.8 -305.8 3475.2 -262.4Q3478.6 -219 3481.9 -174Q3485.1 -128.9 3488.2 -89.6Q3490.4 -61.2 3491.9 -40.2ZM1250.7 -223.7Q1245.5 -159.6 1266.8 -122.3Q1291.2 -79.8 1352.8 -79.8Q1378.9 -79.8 1402.5 -90.2Q1426 -100.6 1446.6 -121.9Q1467.2 -143.2 1484.6 -175.6Q1486.9 -179 1488.8 -180.2Q1490.7 -181.5 1492.6 -180.6Q1495 -180.1 1495.5 -177.3Q1496 -174.4 1494.1 -170.5Q1468.4 -112.3 1431.5 -72Q1394.6 -31.8 1346.7 -11Q1298.8 9.8 1240.2 9.8Q1184.4 9.8 1145.5 -13.6Q1106.5 -36.9 1089.1 -82.4Q1071.6 -127.9 1079.6 -193.9Q1086.6 -249.2 1110 -297.7Q1133.3 -346.1 1170.2 -382.5Q1207 -418.8 1254.9 -439.4Q1302.7 -460 1358.4 -460Q1410.7 -460 1443.8 -441.3Q1477 -422.7 1492.2 -392.6Q1507.5 -362.5 1505.7 -328Q1505.3 -321.6 1508.1 -317.4Q1510.9 -313.2 1520.1 -311.7Q1523.9 -311.3 1525 -310.2Q1526 -309 1526.1 -307.5Q1526.2 -306.4 1525.1 -304.9Q1524.1 -303.5 1520.4 -302.5Q1511.1 -300.1 1481.9 -291.8Q1452.7 -283.4 1412.8 -271.5Q1372.9 -259.6 1330.1 -247.1Q1287.6 -234.7 1250.7 -223.7ZM6654.3 -619.7 6518.8 -118Q6507.5 -76.2 6510.3 -62.4Q6513.1 -48.7 6524.1 -48.7Q6534.3 -48.7 6545.3 -57.3Q6551.3 -62 6558.9 -70.5Q6559.3 -69.3 6559.7 -68.1Q6562 -62.1 6564.6 -56.4Q6556 -45.2 6545 -35.2Q6522.1 -14.5 6488.6 -2.4Q6455.1 9.8 6411.2 9.8Q6374.7 9.8 6358.3 -1.8Q6341.9 -13.4 6341.1 -37.8Q6340.3 -62.2 6350.5 -99.5L6489 -604.4Q6497.8 -635.1 6496.2 -647.9Q6494.5 -660.6 6484.2 -660.6Q6474.5 -660.6 6462.1 -652.3Q6449.7 -644 6428.2 -619.6Q6425.4 -616.8 6423.7 -615.4Q6422 -614 6419.6 -614Q6418.9 -614 6418.6 -614.4Q6418 -615 6418.3 -616.5Q6418.7 -618.8 6420.6 -621.7Q6439.9 -654.4 6467.6 -679.7Q6495.2 -705 6527.1 -719.2Q6559 -733.4 6591.5 -733.4Q6621.3 -733.4 6638.8 -721.4Q6656.2 -709.4 6660.6 -684.3Q6664.9 -659.3 6654.3 -619.7ZM3326.8 -619.7 3280.5 -448.2Q3270 -439.3 3260.4 -429Q3232.9 -399.2 3215.8 -359.6Q3207.3 -341.8 3213.5 -324.8Q3217 -314.8 3224.6 -307.5Q3231.3 -301.1 3239.9 -298L3191.3 -118Q3180 -76.2 3182.8 -62.4Q3185.6 -48.7 3196.6 -48.7Q3206.8 -48.7 3217.8 -57.3Q3228.9 -65.9 3245.2 -87.6Q3249.3 -93.1 3250.6 -94.5Q3251.8 -96 3253.7 -95.9Q3256.1 -95.8 3256 -92.3Q3256 -88.8 3252.7 -81.9Q3240.3 -55.9 3217.5 -35.2Q3194.6 -14.5 3161.1 -2.4Q3127.6 9.8 3083.7 9.8Q3047.2 9.8 3030.8 -1.8Q3014.4 -13.4 3013.6 -37.8Q3012.8 -62.2 3023 -99.5L3161.5 -604.4Q3170.3 -635.1 3168.7 -647.9Q3167 -660.6 3156.7 -660.6Q3147 -660.6 3134.6 -652.3Q3122.2 -644 3100.7 -619.6Q3097.9 -616.8 3096.2 -615.4Q3094.5 -614 3092.1 -614Q3091.4 -614 3091.1 -614.4Q3090.5 -615 3090.8 -616.5Q3091.2 -618.8 3093.1 -621.7Q3112.4 -654.4 3140.1 -679.7Q3167.7 -705 3199.6 -719.2Q3231.5 -733.4 3264 -733.4Q3293.8 -733.4 3311.3 -721.4Q3328.7 -709.4 3333.1 -684.3Q3337.4 -659.3 3326.8 -619.7ZM1898.3 -11.3Q1926.8 -11.3 1956.8 -28.9Q1986.8 -46.6 2016.3 -86.3Q2045.7 -126.1 2072.5 -192.9Q2099.3 -259.6 2120.9 -357.4Q2140.6 -445.9 2145 -508.9Q2149.3 -571.9 2141 -611.8Q2132.7 -651.6 2113.8 -670.1Q2094.9 -688.7 2067.8 -688.7H2054.3Q2034.3 -688.7 2018.3 -673.9Q2002.3 -659.2 1993.5 -627.5Q1989.5 -613 1980.5 -579.8Q1971.6 -546.7 1959.5 -501.1Q1947.4 -455.6 1934 -404.5Q1920.6 -353.3 1907.1 -302.2Q1893.7 -251.1 1882.1 -206.8Q1870.5 -162.4 1862.3 -130.7Q1854.1 -99 1851 -86.9Q1841.5 -48.7 1849.1 -30Q1856.7 -11.3 1882.7 -11.3ZM6758.7 -223.7Q6753.5 -159.6 6774.8 -122.3Q6799.2 -79.8 6860.8 -79.8Q6886.9 -79.8 6910.5 -90.2Q6934 -100.6 6954.6 -121.9Q6970.3 -138.2 6984.2 -160.9L6969.4 -110.3Q6955.5 -89.5 6939.5 -72Q6902.6 -31.8 6854.7 -11Q6806.8 9.8 6748.2 9.8Q6692.4 9.8 6653.5 -13.6Q6614.5 -36.9 6597.1 -82.4Q6579.6 -127.9 6587.6 -193.9Q6594.6 -249.2 6618 -297.7Q6641.3 -346.1 6678.2 -382.5Q6715 -418.8 6762.9 -439.4Q6810.7 -460 6866.4 -460Q6918.7 -460 6951.8 -441.3Q6981.1 -424.9 6996.4 -399.5Q6982.3 -382.3 6970.6 -362.7Q6970.2 -362.1 6969.8 -361.4Q6963.3 -349.5 6962.7 -338.6Q6961.8 -323.5 6970.4 -311.6Q6981.4 -296.4 7000.1 -294.7Q6995.4 -293.4 6989.9 -291.8Q6960.7 -283.4 6920.8 -271.5Q6880.9 -259.6 6838.1 -247.1Q6795.6 -234.7 6758.7 -223.7ZM7003.9 -334.5Q7002.5 -334.6 7002.6 -336.3Q7002.6 -338 7004.9 -342.2Q7025 -375.8 7053.4 -401.2Q7081.9 -426.7 7115.4 -441.1Q7149 -455.5 7183 -455.5Q7216.5 -455.5 7231.3 -441.4Q7246.1 -427.3 7246.1 -404.3Q7246.1 -381.6 7239.7 -358.3Q7233.3 -335 7223.7 -310Q7221.7 -304.9 7219.8 -299.7Q7221.6 -303.6 7223.5 -307.5Q7246.6 -354.9 7273.2 -387.9Q7299.8 -420.9 7328.7 -438.2Q7357.7 -455.5 7388 -455.5Q7424.1 -455.5 7439.9 -427Q7455.7 -398.5 7449.4 -358.2Q7444.5 -327.2 7431.5 -306.3Q7418.6 -285.3 7399.8 -274.5Q7381 -263.7 7358.2 -263.7Q7333.8 -263.7 7318.8 -275.5Q7303.8 -287.3 7303.8 -312Q7303.8 -324 7306.4 -335.5Q7309.1 -346.9 7309.1 -356.6Q7309.1 -366.1 7305.9 -371Q7302.7 -375.9 7295.5 -375.9Q7283 -375.9 7265.8 -356.1Q7248.7 -336.3 7230.5 -297.7Q7212.2 -259 7196.3 -202Q7185.6 -164.1 7178.6 -136.3Q7171.5 -108.6 7171.5 -93Q7171.5 -78.5 7179.5 -70.7Q7187.5 -62.9 7195.5 -58.3Q7203.5 -53.7 7203.5 -47.9Q7203.5 -39.3 7181.3 -25.4Q7159.1 -11.6 7122.4 -0.9Q7085.8 9.8 7043.1 9.8Q7017.6 9.8 7005.6 0.5Q6993.7 -8.7 6992.5 -25.3Q6991.4 -42 6997.7 -64.7L7073.5 -323.5Q7083.1 -356 7081.6 -369.3Q7080.2 -382.6 7069.4 -382.6Q7059.8 -382.6 7047.2 -374Q7034.6 -365.4 7012.5 -340.1Q7009.7 -336.8 7007.8 -335.7Q7005.8 -334.5 7003.9 -334.5ZM2956.9 -118Q2944.5 -76.8 2947.8 -62.7Q2951.2 -48.7 2962.2 -48.7Q2967.9 -48.7 2973.9 -51.4Q2973.4 -43.6 2973.6 -36.5Q2973.8 -32.3 2974.2 -28.3Q2966.4 -22.2 2957.6 -16.7Q2915.4 9.8 2849.3 9.8Q2812.8 9.8 2795.9 -2.1Q2779 -13.9 2778.2 -38.3Q2777.3 -62.7 2788.6 -99.5L2857.6 -323.4Q2867.8 -355.8 2866.1 -369.2Q2864.4 -382.6 2853.6 -382.6Q2844 -382.6 2831.4 -374Q2818.8 -365.4 2796.7 -340.1Q2793.9 -337.3 2792.2 -335.9Q2790.5 -334.5 2788.1 -334.5Q2787.4 -334.5 2787 -334.9Q2786.5 -335.5 2786.8 -336.8Q2787.2 -338.9 2789.1 -342.2Q2819 -392.2 2864.5 -423.9Q2910.1 -455.5 2961.8 -455.5Q2992.1 -455.5 3010.1 -442.5Q3028.1 -429.6 3032.5 -403.9Q3036.8 -378.2 3024.9 -340ZM6284.4 -118Q6272 -76.8 6275.3 -62.7Q6278.7 -48.7 6289.7 -48.7Q6295.4 -48.7 6301.4 -51.4Q6300.9 -43.6 6301.1 -36.5Q6301.3 -32.3 6301.7 -28.3Q6293.9 -22.2 6285.1 -16.7Q6242.9 9.8 6176.8 9.8Q6140.3 9.8 6123.4 -2.1Q6106.5 -13.9 6105.7 -38.3Q6104.8 -62.7 6116.1 -99.5L6185.1 -323.4Q6195.3 -355.8 6193.6 -369.2Q6191.9 -382.6 6181.1 -382.6Q6171.5 -382.6 6158.9 -374Q6146.3 -365.4 6124.2 -340.1Q6121.4 -337.3 6119.7 -335.9Q6118 -334.5 6115.6 -334.5Q6114.9 -334.5 6114.5 -334.9Q6114 -335.5 6114.3 -336.8Q6114.7 -338.9 6116.6 -342.2Q6146.5 -392.2 6192 -423.9Q6237.6 -455.5 6289.3 -455.5Q6319.6 -455.5 6337.6 -442.5Q6355.6 -429.6 6360 -403.9Q6364.3 -378.2 6352.4 -340ZM4562.8 -7.3Q4579.1 -7.3 4596.9 -32.5Q4614.8 -57.7 4631.8 -98.9Q4648.8 -140.2 4662.7 -189.1Q4676.7 -238 4685.6 -286.6Q4694.6 -335.1 4695.7 -374.4Q4697.4 -400.7 4693.1 -415.5Q4688.9 -430.4 4680.8 -436.4Q4672.7 -442.5 4661.6 -442.7Q4644.8 -442.9 4626.7 -417.8Q4608.7 -392.7 4591.5 -351.5Q4574.3 -310.3 4560.1 -261.3Q4546 -212.2 4537.3 -163.4Q4528.6 -114.5 4527 -74.7Q4525.7 -48 4529.8 -33.3Q4533.9 -18.6 4542.7 -13Q4551.4 -7.3 4562.8 -7.3ZM5878.2 -447.5 5766.2 -26.2Q5779.9 -18.4 5796.5 -18.2Q5824.8 -18 5852.3 -42Q5879.8 -66 5903.1 -116.4Q5926.5 -166.8 5940.9 -246.2Q5954.3 -318 5950.3 -362.3Q5946.3 -406.6 5930 -426.9Q5913.6 -447.3 5889.7 -447.6Q5883.9 -447.7 5878.2 -447.5ZM2448.6 -107.9Q2447 -69 2454.8 -54.5Q2462.6 -40.1 2474.2 -40.1Q2487.2 -40.1 2500.4 -53.4Q2513.6 -66.8 2527.1 -93.5Q2540.7 -120.1 2554.8 -159Q2568.9 -197.9 2583.9 -248.7Q2598.8 -299.5 2615.1 -361.8Q2625 -399.6 2624.4 -421.3Q2623.9 -443.1 2603.5 -443.1Q2582.5 -443.1 2560.8 -421.7Q2539.1 -400.4 2519.5 -364.6Q2499.8 -328.8 2484.3 -284.9Q2468.9 -240.9 2459.3 -195.1Q2449.7 -149.2 2448.6 -107.9ZM2967.2 -499.5Q2934.1 -499.5 2915.5 -516.3Q2896.8 -533.1 2896.8 -559.4Q2896.8 -583.8 2911.1 -607.6Q2925.5 -631.4 2950.9 -647.2Q2976.3 -663 3010 -663Q3045.4 -663 3063.7 -650.2Q3061.3 -646.5 3059 -642.7Q3053.3 -633.6 3051.5 -624Q3050.1 -616.9 3051.1 -609.9Q3052.9 -596 3062.8 -586.1Q3071.3 -577.6 3082.7 -575Q3079.2 -563 3072.7 -551.9Q3058.8 -528.1 3032.3 -513.8Q3005.8 -499.5 2967.2 -499.5ZM6294.7 -499.5Q6261.6 -499.5 6243 -516.3Q6224.3 -533.1 6224.3 -559.4Q6224.3 -583.8 6238.6 -607.6Q6253 -631.4 6278.4 -647.2Q6303.8 -663 6337.5 -663Q6372.9 -663 6391.2 -650.2Q6388.8 -646.5 6386.5 -642.7Q6380.8 -633.6 6379 -624Q6377.6 -616.9 6378.6 -609.9Q6380.4 -596 6390.3 -586.1Q6398.8 -577.6 6410.2 -575Q6406.7 -563 6400.2 -551.9Q6386.3 -528.1 6359.8 -513.8Q6333.3 -499.5 6294.7 -499.5ZM6759.9 -235.7Q6772 -239.3 6784.8 -243.2Q6814.2 -252.1 6841.5 -260.3Q6860.2 -265.8 6874.8 -270.1Q6881 -287.7 6885.6 -311.6Q6891.3 -341.4 6891.7 -379.9Q6892.2 -410.4 6884.8 -427.8Q6877.4 -445.1 6862.8 -445.1Q6847.3 -445.1 6831.8 -431.5Q6816.4 -417.9 6802.6 -391.6Q6788.8 -365.3 6777.9 -327.7Q6767 -290.2 6760.7 -242.2Q6760.3 -238.9 6759.9 -235.7ZM1251.9 -235.7Q1264 -239.3 1276.8 -243.2Q1306.2 -252.1 1333.5 -260.3Q1352.2 -265.8 1366.8 -270.1Q1373 -287.7 1377.6 -311.6Q1383.3 -341.4 1383.7 -379.9Q1384.2 -410.4 1376.8 -427.8Q1369.4 -445.1 1354.8 -445.1Q1339.3 -445.1 1323.8 -431.5Q1308.4 -417.9 1294.6 -391.6Q1280.8 -365.3 1269.9 -327.7Q1259 -290.2 1252.7 -242.2Q1252.3 -238.9 1251.9 -235.7Z", "x0": 81.1, "y0": -821.5, "w": 7372.1, "h": 1073.0}}


# Telefonda yapışık menüdeki işaret: ısırıklı mühür (R2). Kare D'yi taşır, D kareden oyulmuştur;
# C öndedir ve kareyi kâğıt boşluğuyla ısırır. Tek renk (currentColor); favicon ve uygulama simgesiyle aynı çizim.
MONO_DC = '<svg class="logo mono" viewBox="73.0 -775.0 1304.8 835.0" role="img" aria-label="The Daily Compiler"><path fill="currentColor" d="M73.0403060913086 -775.0H939.1573486328125V-690.0111694335938Q901.5100708007812 -666.5347290039062 867.8059692382812 -634.8865356445312Q842.7387084960938 -611.3946533203125 820.8744506835938 -584.1140747070312Q812.7705078125 -598.9509887695312 802.6403198242188 -611.9000244140625Q768.040283203125 -655.9000244140625 714.84033203125 -678.0Q661.7402954101562 -700.0 595.1403198242188 -700.0H281.0403137207031Q277.64031982421875 -700.0 276.0403137207031 -699.0Q274.3403015136719 -698.0 274.3403015136719 -696.0999755859375Q274.3403015136719 -694.0999755859375 275.6403045654297 -692.8999938964844Q276.9403076171875 -691.7000122070312 281.24029541015625 -691.0999755859375L319.64031982421875 -686.0Q331.3403015136719 -684.5 334.8403015136719 -678.7999877929688Q338.3403015136719 -673.0999755859375 335.74029541015625 -660.7000122070312Q333.14031982421875 -650.4000244140625 324.0403137207031 -615.7000122070312Q314.9403076171875 -581.0999755859375 301.3403015136719 -530.5Q287.64031982421875 -479.8999938964844 271.8403015136719 -420.79998779296875Q255.9403076171875 -361.70001220703125 239.6403045654297 -301.6000061035156Q223.34030151367188 -241.60000610351562 208.84030151367188 -188.10000610351562Q194.34030151367188 -134.60000610351562 183.6403045654297 -95.10000228881836Q172.9403076171875 -55.599998474121094 168.1403045654297 -38.20000076293945Q166.4403076171875 -31.399999618530273 163.6403045654297 -26.100000381469727Q160.7403106689453 -20.799999237060547 156.2403106689453 -17.799999713897705Q151.7403106689453 -14.800000190734863 144.7403106689453 -13.800000190734863L104.5403060913086 -8.399999618530273Q101.0403060913086 -7.900000095367432 99.5403060913086 -6.700000047683716Q98.0403060913086 -5.5 98.0403060913086 -3.5Q98.0403060913086 -1.5 99.5403060913086 -0.800000011920929Q100.9403076171875 0.0 103.9403076171875 0.0H411.74029541015625Q500.14031982421875 0.0 572.4403076171875 -24.700000762939453Q644.7402954101562 -49.400001525878906 699.2402954101562 -95.0999984741211Q710.3604736328125 -104.40753173828125 720.704833984375 -114.4698715209961Q750.3749389648438 -38.495811462402344 814.1480102539062 3.733722686767578Q868.7405395507812 39.94490432739258 939.1573486328125 47.69166946411133V60.0H73.0403060913086ZM1285.75830078125 -232.6999969482422Q1287.25830078125 -232.10000610351562 1287.6583251953125 -229.60000610351562Q1288.0582275390625 -227.1999969482422 1285.6583251953125 -221.0Q1250.0582275390625 -137.6999969482422 1202.5582275390625 -86.80000305175781Q1155.0582275390625 -35.79999923706055 1098.5582275390625 -12.999999523162842Q1042.0582275390625 9.800000190734863 978.6582641601562 9.800000190734863Q895.6582641601562 9.800000190734863 836.2582397460938 -29.600000381469727Q776.7582397460938 -69.0 752.3582763671875 -144.8000030517578Q727.958251953125 -220.5 748.6582641601562 -329.1000061035156Q764.8582763671875 -414.3999938964844 802.9582824707031 -484.6999969482422Q841.0582885742188 -555.0 895.1582641601562 -605.7000122070312Q949.2582397460938 -656.5 1014.1582641601562 -684.0999755859375Q1078.958251953125 -711.7000122070312 1148.1583251953125 -711.7000122070312Q1185.25830078125 -711.7000122070312 1210.8582763671875 -701.7000122070312Q1236.5582275390625 -691.7999877929688 1253.3582763671875 -679.0Q1270.0582275390625 -666.2000122070312 1279.3582763671875 -656.2000122070312Q1288.5582275390625 -646.2999877929688 1291.958251953125 -646.2999877929688Q1296.3582763671875 -646.2999877929688 1308.25830078125 -655.7999877929688Q1320.25830078125 -665.2999877929688 1334.5582885742188 -677.6000061035156Q1348.8582763671875 -689.9000244140625 1359.8582763671875 -699.4000244140625Q1370.8582763671875 -708.9000244140625 1373.25830078125 -708.9000244140625Q1376.1583251953125 -708.9000244140625 1377.1583251953125 -706.5Q1378.1583251953125 -704.0999755859375 1377.6583251953125 -699.5999755859375L1358.8582763671875 -466.6000061035156Q1358.458251953125 -461.70001220703125 1357.458251953125 -459.6000061035156Q1356.458251953125 -457.3999938964844 1354.0582275390625 -457.3999938964844Q1349.25830078125 -457.29998779296875 1347.1583251953125 -465.70001220703125L1339.1583251953125 -493.70001220703125Q1308.75830078125 -599.5999755859375 1270.458251953125 -642.4000244140625Q1232.25830078125 -685.2000122070312 1185.6583251953125 -685.2000122070312Q1150.5582275390625 -685.2000122070312 1117.3582763671875 -663.4000244140625Q1084.1583251953125 -641.7000122070312 1055.1583251953125 -599.9000244140625Q1026.1583251953125 -558.2000122070312 1003.2582397460938 -498.0Q980.3582763671875 -437.8999938964844 965.458251953125 -360.79998779296875Q943.3582763671875 -244.1999969482422 952.458251953125 -176.8000030517578Q961.6582641601562 -109.5 994.3582763671875 -80.80000305175781Q1027.1583251953125 -52.20000076293945 1074.1583251953125 -52.20000076293945Q1106.3582763671875 -52.20000076293945 1141.8582763671875 -68.4000015258789Q1177.3582763671875 -84.5 1212.25830078125 -122.19999694824219Q1247.25830078125 -160.0 1277.3582763671875 -225.39999389648438Q1279.8582763671875 -230.1999969482422 1281.8582763671875 -232.0Q1283.958251953125 -233.6999969482422 1285.75830078125 -232.6999969482422ZM419.8403015136719 -11.300000190734863H404.24029541015625Q378.24029541015625 -11.300000190734863 370.6403045654297 -30.000000476837158Q363.0403137207031 -48.70000076293945 372.5403137207031 -86.9000015258789Q375.64031982421875 -99.0 383.84031677246094 -130.6999969482422Q392.0403137207031 -162.39999389648438 403.64031982421875 -206.8000030517578Q415.24029541015625 -251.10000610351562 428.64031982421875 -302.20001220703125Q442.14031982421875 -353.29998779296875 455.5403137207031 -404.5Q468.9403076171875 -455.6000061035156 481.0403137207031 -501.1000061035156Q493.14031982421875 -546.7000122070312 502.0403137207031 -579.7999877929688Q511.0403137207031 -613.0 515.040283203125 -627.5Q523.84033203125 -659.2000122070312 539.84033203125 -673.9000244140625Q555.84033203125 -688.7000122070312 575.84033203125 -688.7000122070312H589.34033203125Q616.4403076171875 -688.7000122070312 635.34033203125 -670.0999755859375Q654.2402954101562 -651.5999755859375 662.540283203125 -611.7999877929688Q670.84033203125 -571.9000244140625 666.540283203125 -508.8999938964844Q662.1403198242188 -445.8999938964844 642.4403076171875 -357.3999938964844Q620.84033203125 -259.6000061035156 594.040283203125 -192.89999389648438Q567.2402954101562 -126.0999984741211 537.84033203125 -86.30000305175781Q508.3403015136719 -46.599998474121094 478.3403015136719 -28.899999618530273Q448.3403015136719 -11.300000190734863 419.8403015136719 -11.300000190734863Z"/></svg>'


def logo(kind, cls=""):
    g = LOGO[kind]
    c = ("logo " + cls).strip()
    return (f'<svg class="{c}" viewBox="{g["x0"]} {g["y0"]} {g["w"]} {g["h"]}" role="img" aria-label="{SITE_NAME}">'
            f'<path d="{g["d"]}"/></svg>')


# Tema düğmesi: açık temada ay, koyu temada güneş (tıklayınca geçilecek temayı gösterir)
THEME_BTN = ('<button class="theme" type="button" id="theme-toggle" aria-label="Açık/koyu temayı değiştir" title="Açık/koyu tema" hidden>'
             '<svg class="moon" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.2 9.8A5.6 5.6 0 0 1 6.2 2.8 5.7 5.7 0 1 0 13.2 9.8Z"/></svg>'
             '<svg class="sun" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="2.9"/>'
             '<path d="M8 1.2v1.6M8 13.2v1.6M1.2 8h1.6M13.2 8h1.6M3.2 3.2l1.1 1.1M11.7 11.7l1.1 1.1M3.2 12.8l1.1-1.1M11.7 4.3l1.1-1.1"/></svg></button>')


def date_parts(cur):
    """("11 Kasım 2026", "Çarşamba")"""
    label = cur.get("dateLabel") or long_date(cur["date"])
    day, _, rest = label.partition(", ")
    return (rest, day) if rest else (label, "")


def reading_words(cur):
    """Sayfada okunan metnin kelime sayısı; bağlantı adresleri ve kimlikler sayılmaz."""
    n = 0
    def walk(o, k=""):
        nonlocal n
        if isinstance(o, dict):
            for kk, v in o.items():
                if kk not in ("url", "date", "ref", "refs", "id", "lang", "name"):
                    walk(v, kk)
        elif isinstance(o, list):
            for v in o:
                walk(v, k)
        elif isinstance(o, str):
            n += len(o.split())
    walk({k: v for k, v in cur.items() if k in ("lead", "sections", "atolye", "briefs", "repos", "calendar", "corrections")})
    return n


def reading_minutes(cur):
    """Okuma süresi (dakikada 200 kelime); tools/kontrol.py de bu hesabı kullanır."""
    return max(1, round(reading_words(cur) / 200))


def masthead(ctx, cur=None, title=""):
    """Solda tarih (sayı sayfalarında sayının tarihi, diğerlerinde bugün), ortada logo, sağda slogan. Sayı sayfalarında tema düğmesi kadran satırındadır."""
    if cur:
        date, day = date_parts(cur)
        left = f'<div class="mast-date"><b>{esc(date)}</b>{esc(day)}</div>'
        btn = ""
    else:
        # Sayı dışı sayfalarda bugünün tarihi tarayıcıda yazılır (site.js); sayfa her gün yeniden üretilmez
        left = '<div class="mast-date" data-today></div>'
        btn = ""
    head = (f'<header class="mast">{left}<h1><a href="{esc(ctx.href("index.html"))}">{logo("a2")}</a></h1>'
            f'<div class="tag"><span class="tag-t"><b>{esc(TAGLINE_B)}</b>{esc(TAGLINE)}</span>{btn}</div></header>')
    if cur:
        return head
    # Sayı dışı sayfalar (Arşiv, Hakkında, Benchmark): sayı sayfasındaki kadran satırıyla aynı bileşen;
    # solda son sayıya dönüş, sağda Arşiv ve tema
    arsiv = "" if title.startswith("Arşiv") else f'<a href="{esc(ctx.href("arsiv.html"))}">{esc(caps("Arşiv"))}</a><span class="sep">·</span>'
    return (head + f'<nav class="dial dial-page" aria-label="Sayfalar arasında gezinme">'
            f'<span class="dial-meta dial-l"><a class="dial-back" href="{esc(ctx.href("index.html"))}">{CHEV_L}{esc(caps("Son sayı"))}</a></span>'
            f'<span class="dial-meta dial-r">{arsiv}{THEME_BTN}</span></nav>')


def footer(ctx):
    """Altbilgi: solda küçük yazı logosu (ana sayfaya gider), sağda sabit bağlantılar (yayın ritmi başlıkta yazıyor)."""
    links = [("arsiv.html", "Arşiv")] + ([("benchmark.html", "Benchmark")] if ctx.models else []) + [("feed.xml", "RSS"), ("hakkinda.html", "Hakkında")]
    nav = " · ".join(f'<a href="{esc(ctx.href(h))}">{t}</a>' for h, t in links)
    return (f'<footer><a class="ft-logo" href="{esc(ctx.href("index.html"))}">{logo("a2")}</a>'
            f'<p class="ft-nav">{nav}</p></footer>')


def art_404():
    """404 görseli: üç sütunlu bir gazete sayfası; ortadaki haber kesilip alınmış, kesik petrol renginde, kesilen parça sayfanın dışında."""
    def col(x, y0, y1, w=58, gap=7, skip=None):
        d = []
        y = y0
        i = 0
        while y <= y1:
            if not (skip and skip[0] <= y <= skip[1]):
                ww = w * (0.55 if i % 6 == 5 else 1)
                d.append(f"M{x} {y}h{ww:.0f}")
            y += gap
            i += 1
        return "".join(d)
    text = col(34, 50, 198) + col(101, 50, 198, skip=(70, 156)) + col(168, 50, 198)
    clip = "".join(f"M6 {y}h{46 if i % 4 != 3 else 26}" for i, y in enumerate(range(22, 72, 7)))
    return ('<svg class="nf-art" viewBox="0 0 320 222" role="img" aria-label="Bir haberi kesilip alınmış gazete sayfası">'
            '<rect class="pg" x="20.5" y="8.5" width="220" height="204" rx="1.5"/>'
            '<path class="ttl" d="M100 22h60"/><path class="ink" d="M34 32.5h192"/><path class="ln" d="M34 36.5h192"/>'
            f'<path class="ln" d="{text}"/>'
            '<rect class="hole" x="98.5" y="66.5" width="63" height="93"/>'
            '<text class="n" x="130" y="120" text-anchor="middle">404</text>'
            '<g transform="translate(246 112) rotate(9)"><rect class="clip" x="0.5" y="0.5" width="58" height="80"/>'
            f'<path class="ttl2" d="M6 10h40"/><path class="ln" d="{clip}"/></g></svg>')


def render_404(ctx):
    """Bulunamayan adres: sade bir özür, iki yol ve gazete diliyle çizilmiş görsel."""
    return ('<main class="nf"><div class="nf-t">'
            f'<p class="kicker">{esc(caps("Sayfa bulunamadı"))}</p>'
            '<h2>Üzgünüz, aradığınız sayfayı bulamadık.</h2>'
            '<p class="nf-p">Adres yanlış yazılmış ya da sayfa kaldırılmış olabilir.</p>'
            f'<p class="nf-go"><a href="{esc(ctx.href("index.html"))}">{esc(caps("Son sayı"))}</a>'
            f'<a href="{esc(ctx.href("arsiv.html"))}">{esc(caps("Arşiv"))}</a></p></div>'
            f'{art_404()}</main>')


# Sayfa boyanmadan önce kayıtlı tema seçimini uygula (yanıp sönmeyi önler)
THEME_BOOT = ("<script>try{var t=localStorage.getItem('dc-theme');"
              "if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")


def inner_arrows(html):
    """Sayfa içi oklar (↓ ↑) silik zeminli küçük bir karede durur; dış bağlantı oku (↗) sade kalır."""
    return re.sub(r'<i class="xi (xd|xu)" aria-hidden="true"></i>',
                  r'<span class="xc"><i class="xi \1" aria-hidden="true"></i></span>', html)


def page(ctx, title, desc, body, canonical=None, og_title=None, og_url=None, base="", published=None, cur=None, scripts=""):
    can = f'<link rel="canonical" href="{esc(canonical)}">' if canonical else ""
    # Spot italiği yalnızca sayı sayfalarında kullanılır; orada önden yüklenir ki spot yazı tipi gelince yeniden kırılıp manşeti kaydırmasın
    deck_pre = (f'\n<link rel="preload" href="{esc(ctx.href("assets/fonts/newsreader-latin-italic-deck.woff2"))}" as="font" type="font/woff2" crossorigin>'
                if cur else "")
    og = ""
    if og_url or canonical:
        og += f'<meta property="og:url" content="{esc(og_url or canonical)}">\n'
    if base:
        # Sayının kendi kartı varsa o (tools/og.py), yoksa genel kart
        img = f"assets/og/{cur['date']}.png" if cur and os.path.exists(os.path.join(ROOT, "assets", "og", f"{cur['date']}.png")) else "assets/og.png"
        og += (f'<meta property="og:image" content="{esc(base)}{img}">\n'
               '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
               '<meta name="twitter:card" content="summary_large_image">\n')
    if published:
        og += f'<meta property="article:published_time" content="{esc(published)}">\n'
    return inner_arrows(f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
<meta property="og:locale" content="tr_TR">
{og}<meta name="color-scheme" content="light dark">
{THEME_BOOT}
{can}
<link rel="alternate" type="application/atom+xml" title="{esc(SITE_NAME)}" href="{esc(ctx.href('feed.xml'))}">
<link rel="icon" href="{esc(asset(ctx, 'favicon.ico'))}" sizes="32x32">
<link rel="icon" href="{esc(asset(ctx, 'assets/favicon.svg'))}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{esc(asset(ctx, 'assets/apple-touch-icon.png'))}">
<link rel="manifest" href="{esc(ctx.href('site.webmanifest'))}">
<meta name="theme-color" content="#EEF0EC" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#151B20" media="(prefers-color-scheme: dark)">
<link rel="preload" href="{esc(ctx.href('assets/fonts/newsreader-latin-opsz-normal.woff2'))}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{esc(ctx.href('assets/fonts/ibm-plex-sans-condensed-latin-400-normal.woff2'))}" as="font" type="font/woff2" crossorigin>{deck_pre}
<link rel="stylesheet" href="{esc(asset(ctx, 'assets/style.css'))}">
</head>
<body>
<a class="skip" href="#issue">İçeriğe geç</a>
<div class="wrap" lang="tr">
{masthead(ctx, cur, title)}
{body}
{footer(ctx)}
</div>
<script src="{esc(asset(ctx, 'assets/site.js'))}" defer></script>{scripts}
</body>
</html>
""")


def render_issue(ctx, cur):
    secs = cur.get("sections") or []
    nav_items = [("manset", "Manşet")] + [(s.get("id"), s.get("title")) for s in secs]
    if (cur.get("atolye") or {}).get("title"):
        nav_items.append(("atolye", "Atölye"))
    if cur.get("repos"):
        nav_items.append(("repolar", "GitHub Repoları"))
    if cur.get("briefs"):
        nav_items.append(("kisa", "Kısa Kısa"))
    if band_data(ctx, cur):
        nav_items.append(("benchmark", "Benchmark"))
    out = [dial(ctx, cur)]
    out.append('<main id="issue">')
    # Menü üste yapışınca solunda küçük logo belirir (site.js, .nav-sentinel görünümden çıkınca "stuck" sınıfını ekler)
    out.append('<div class="nav-sentinel" aria-hidden="true"></div><nav class="index" aria-label="Bölümler">'
               f'<a class="nav-brand" href="{esc(ctx.href("index.html"))}" tabindex="-1" aria-hidden="true">'
               f'{logo("full", "full")}{MONO_DC}</a><div class="nav-links">' + "".join(
        f'<a href="#sec-{esc(i)}">{nav_label(t)}</a>' for i, t in nav_items) + "</div>"
        f'<button type="button" class="nav-more" aria-label="Menüde sağa kaydır" tabindex="-1">{CHEV_R}</button></nav>')

    # ref: "manset", "<bölüm id>-<sıra>" (haberin kendi id'si varsa o) ya da "kisa-<sıra>"; hedef bu sayıda yoksa kutu link olmaz
    targets = {"manset"} if cur.get("lead") else set()
    for s in secs:
        for i, a in enumerate(s.get("articles") or []):
            targets.add(str(a.get("id") or f"{s.get('id') or 'bolum'}-{i + 1}"))
    targets.update(f"kisa-{i + 1}" for i in range(len(cur.get("briefs") or [])))   # Kısa Kısa: #a-kisa-<sıra>
    cal = calendar_items(cur)
    figs = [] if cal else (cur.get("figures") or [])   # eski sayılar: Günün rakamları
    if cal:
        rows = []
        for it, d in cal:
            delta = (d - d_of(cur["date"])).days
            when = "Bugün" if delta == 0 else "Yarın" if delta == 1 else DAYS[d.weekday()]
            ref = str(it.get("ref") or "").lstrip("#")
            ref = ref[2:] if ref.startswith("a-") else ref
            ico = ("xi xd" if ref in targets else "xi" if str(it.get("url") or "").startswith("https://") else "")
            inner = (f'<span class="cd"><b>{d.day} {esc(MONTHS_LONG[d.month - 1])}</b><span class="w">{esc(when)}</span></span>'
                     f'<span class="l">{tail_icon(it.get("text"), ico)}</span>')
            if ref in targets:
                rows.append(f'<li><a class="int" href="#a-{esc(ref)}">{inner}</a></li>')
            elif str(it.get("url") or "").startswith("https://"):
                rows.append(f'<li><a class="ext" href="{esc(it["url"])}" target="_blank" rel="noopener">{inner}</a></li>')
            else:
                rows.append(f'<li><div>{inner}</div></li>')
        # Takvim tek kopya: yan kolonda “Bu sayıda”nın altında sade liste; tablette ve telefonda aynı sırada tam genişlik
        cal_list = ('<section class="cal-list" aria-label="Takvim"><span class="kicker">' + esc(caps("Takvim"))
                    + '</span><ol>' + "".join(rows) + "</ol></section>")
    if figs:
        cells = []
        for f in figs:
            inner = f'<span class="n">{esc(f.get("n"))}</span><span class="l">{rich(f.get("l"))}</span>'
            ref = str(f.get("ref") or "").lstrip("#")
            ref = ref[2:] if ref.startswith("a-") else ref
            if ref in targets:
                cells.append(f'<a class="fig" href="#a-{esc(ref)}">{inner}</a>')
            else:
                cells.append(f'<div class="fig">{inner}</div>')
        out.append('<section class="figs-wrap" aria-label="Günün rakamları"><span class="kicker">'
                   + esc(caps("Günün rakamları")) + '</span><div class="figs">' + "".join(cells) + "</div></section>")

    L = cur.get("lead")
    cal_in = cal_list if cal else ""
    if L:
        box = ""
        if L.get("box"):
            B = L["box"]
            box = (f'<aside class="box"><span class="kicker">{caps_rich("Editörün önerileri")}</span>'
                   '<ol>' + "".join(f"<li><span>{with_int(t['text'], t['ref']) if isinstance(t, dict) and t.get('ref') else rich(t.get('text') if isinstance(t, dict) else t)}</span></li>" for t in B.get("items") or []) + "</ol>"
                   + "</aside>")
        # Manşet grafiği dar ekranda metnin altında, geniş ekranda sağ sütunda durur: iki kopya basılır, biri CSS ile gizlenir
        # Tablo ise metinden gönderme yapıldığı için her ekranda metnin altında tek kopya durur
        lead_chart = chart(L.get("chart"))
        lead_tbl = "" if lead_chart else table(L.get("table"))
        lc = lambda cls: (f'<div class="{cls}">{lead_chart}</div>' if lead_chart
                          else f'<div class="lc-tbl">{lead_tbl}</div>' if lead_tbl and cls == "lc-main" else "")
        out.append(
            f'<section class="lead" id="sec-manset"><div id="a-manset">'
            f'{kicker(L.get("kicker"), L.get("alert"), "Manşet")}'
            f'<h2>{rich(L.get("headline"))}</h2>'
            + (f'<p class="deck">{rich(L.get("deck"))}</p>' if L.get("deck") else "")
            + '<div class="cols">' + "".join(f"<p>{rich(p)}</p>" for p in L.get("paragraphs") or []) + "</div>"
            + lc("lc-main") + '<button class="more" type="button" aria-expanded="false" hidden>Devamı</button>'
            + sources(ctx, L.get("sources")) + '</div>'
            # Editörün önerileri manşetin altında, ana sütunda: yan kolon “Bu sayıda” + Takvim ile kısa kalır, iki sütun dengeli biter
            + box + f'<div class="lead-side">{toc(secs)}{cal_in}{lc("lc-side")}</div></section>')


    above = {"manset"}   # sayfada bu bölümden önce gelen haberler: Acil önlemler oku yukarıyı gösterir
    for s in secs:
        sid = s.get("id") or "bolum"
        arts = section_articles(ctx, s)
        # Bölüm spotu basılmaz: bölümün haber başlıklarını tekrar ediyordu
        out.append(f'<section class="sec" id="sec-{esc(sid)}"><div class="sec-h"><h2>{esc(typo(s.get("title")))}</h2></div>'
                   f'{patch_list(s, above)}<div class="grid">{arts}</div></section>')
        above.update(art_id(s, i, a) for i, a in enumerate(s.get("articles") or []))


    out.append(atolye(ctx, cur.get("atolye")))

    R = cur.get("repos")
    if R and R.get("items"):
        cards = []
        for r in R["items"]:
            name = (f'<a class="name" href="{esc(r.get("url"))}" target="_blank" rel="noopener">{repo_name(r.get("name"))}</a>'
                    if re.match(r"^https?://", r.get("url") or "") else f'<span class="name">{repo_name(r.get("name"))}</span>')
            meta = r.get("meta") or " · ".join(x for x in [r.get("lang"), r.get("cat")] if x)
            cards.append(f'<div class="repo">{name}<span class="stars">{"★ " + esc(stars_label(r)) if r.get("stars") else ""}</span>'
                         f'<p class="desc">{rich(r.get("why"))}</p>' + (f'<span class="meta">{caps_rich(meta)}</span>' if meta else "") + "</div>")
        sub = R.get("subtitle") or "Trending listelerinden seçme · yıldız sayıları kaynak tarihindeki değerlerdir"
        out.append(f'<section class="sec" id="sec-repolar"><div class="sec-h"><h2>Öne Çıkan GitHub Repoları</h2><p>{rich(sub)}</p></div>'
                   f'<div class="repos">{"".join(cards)}</div>{sources(ctx, R.get("sources"))}</section>')

    briefs = cur.get("briefs") or []
    if briefs:
        ps = []
        for i, b in enumerate(briefs):
            u = b.get("url") or ""
            head = f'<p id="a-kisa-{i + 1}"><b>{caps_rich(prov_split(b.get("tag"))[1])}{prov_split(b.get("tag"))[0]}</b>'
            if u.startswith("#"):
                ps.append(f'{head}{rich(b.get("text"))} {ref_link(ctx, ref_date_label(u), u)}</p>')
            else:
                # Takip kısası: dış kaynak metinde, önceki habere iç atıf ref ile
                ref = f' {ref_link(ctx, ref_date_label(b["ref"]), b["ref"])}' if b.get("ref") else ""
                ps.append(f'{head}{with_ext(b.get("text"), u)}{ref}</p>')
        out.append(f'<section class="sec" id="sec-kisa"><div class="sec-h"><h2>Kısa Kısa</h2></div><div class="briefs">{"".join(ps)}</div></section>')
    out.append(models_band(ctx, cur))
    out.append(corrections_block(ctx, cur))
    out.append(end_nav(ctx, cur))
    out.append("</main>")
    return "\n".join(out)


def nav_label(t):
    """Menü etiketi. Menü üste yapışıp soluna logo girince bölümler sığsın diye etiketin ikinci kısmı
    (“Yapay Zekâ & LLM” → “Yapay Zekâ”) gizlenir, “GitHub Repoları” “Repolar” olur (CSS: .nx, .sx)."""
    t = caps(t)
    if " & " in t:
        h, x = t.split(" & ", 1)
        return f'{esc(h)}<span class="nx"> &amp; {esc(x)}</span>'
    if t.upper().startswith("GITHUB REPO"):
        return f'<span class="nx">{esc(t)}</span><span class="sx">{esc(caps("Repolar"))}</span>'
    return esc(t)


def with_ext(text, url):
    """Metin + dış kaynak oku. Ok son kelimeden ayrılıp tek başına alt satıra düşmesin diye son kelime ile ok bir arada tutulur."""
    text = str(text or "")
    if not re.match(r"^https?://", url or ""):
        return rich(text)
    ok = f'<a href="{esc(url)}" target="_blank" rel="noopener" aria-label="Kaynak"><i class="xi" aria-hidden="true"></i></a>'
    i = text.rstrip().rfind(" ")
    head, last = (text[:i + 1], text[i + 1:].rstrip()) if i >= 0 and text[i + 1:].count("`") % 2 == 0 and text[:i].count("`") % 2 == 0 else ("", text)
    return f'{rich(head)}<span class="nw">{rich(last)}\u00a0{ok}</span>'


def stars_label(r):
    """Yıldız sayısı listede tek biçimde: 1.000 ve üstü “205,4 bin” (tek ondalık), altı tam sayı. Kaynaktaki kesin değer starsValue'da kalır."""
    v = r.get("starsValue")
    if not isinstance(v, (int, float)):
        return str(r.get("stars"))
    if v < 1000:
        return str(int(v))
    return f"{v / 1000:.1f}".replace(".", ",") + " bin"   # 2.042 → “2,0 bin”: sütundaki bütün değerler aynı hassasiyette


def tail_icon(text, ico):
    """Satırın tamamı bağlantıyken (Takvim) sondaki ok: son sözcükle birlikte tutulur, tek başına alt satıra düşmez."""
    text = str(text or "")
    if not ico:
        return rich(text)
    i = text.rstrip().rfind(" ")
    head, last = (text[:i + 1], text[i + 1:].rstrip()) if i >= 0 and text[:i].count("`") % 2 == 0 else ("", text)
    return f'{rich(head)}<span class="nw">{rich(last)}<i class="{ico}" aria-hidden="true"></i></span>'


def with_int(text, ref, up=False):
    """Metin + bu sayıdaki habere iç bağlantı oku (hedef aşağıdaysa ↓, yukarıdaysa ↑); son kelime ile ok bir arada."""
    text, ref = str(text or ""), str(ref).lstrip("#").removeprefix("a-")
    ok = f'<a href="#a-{esc(ref)}" aria-label="Haber"><i class="xi {"xu" if up else "xd"}" aria-hidden="true"></i></a>'
    i = text.rstrip().rfind(" ")
    head, last = (text[:i + 1], text[i + 1:].rstrip()) if i >= 0 and text[i + 1:].count("`") % 2 == 0 else ("", text)
    return f'{rich(head)}<span class="nw">{rich(last)}\u00a0{ok}</span>'


def patch_list(s, above=()):
    """Güvenlik bölümünün başında “Acil önlemler”: 1-3 madde [{text, ref? | url?}]; ref bu sayıdaki habere bağlar."""
    items = [m for m in s.get("patch") or [] if m.get("text")][:3]
    if not items:
        return ""
    lis = "".join(f'<li><span>{with_int(m["text"], m["ref"], str(m["ref"]).lstrip("#").removeprefix("a-") in above) if m.get("ref") else with_ext(m["text"], m.get("url"))}</span></li>' for m in items)
    return f'<aside class="patch" aria-label="Acil önlemler"><span class="kicker alert">{esc(caps("Acil önlemler"))}</span><ol>{lis}</ol></aside>'


def correction_items(ctx, c):
    """Düzeltmenin hedef sayısı ve haberi: (tarih, başlık, adres)."""
    d, r = str(c.get("date") or ""), str(c.get("ref") or "")
    it = next((x for x in ctx.issues if x["date"] == d), None)
    if not it:
        return None
    head = (it.get("lead") or {}).get("headline") if r == "manset" else None
    for s in it.get("sections") or []:
        for i, a in enumerate(s.get("articles") or []):
            if art_id(s, i, a) == r:
                head = a.get("headline")
    return d, head, ctx.href(issue_path(d)) + (f"#a-{r}" if head else "")


def corrections_block(ctx, cur):
    rows = []
    for c in cur.get("corrections") or []:
        t = correction_items(ctx, c)
        if not t or not c.get("text"):
            continue
        d, head, href = t
        rows.append(f'<div class="corr-i"><a class="corr-h" href="{esc(href)}">{esc(short_date(d))}: {rich(head or "Sayı")}</a>'
                    f'<p>{rich(c["text"])}</p></div>')
    if not rows:
        return ""
    return f'<section class="sec corr" id="sec-duzeltme"><div class="sec-h"><h2>Düzeltme</h2></div>{"".join(rows)}</section>'


def toc(secs):
    """Manşetin yanında, kutunun altında: her bölümün ilk haberi (dar ekranda manşet bloğunun sonunda)."""
    items = []
    for s in secs:
        A = s.get("articles") or []
        if A and A[0].get("headline"):
            items.append(f'<li><a href="#a-{esc(art_id(s, 0, A[0]))}"><span class="ts">{esc(caps(s.get("title")))}</span>'
                         f'<span class="th">{rich(A[0].get("headline"))}</span></a></li>')
    if not items:
        return ""
    return f'<nav class="toc" aria-label="Bu sayıda"><span class="kicker">{esc(caps("Bu sayıda"))}</span><ol>{"".join(items)}</ol></nav>'


def end_nav(ctx, cur):
    """Sayı sonu: önceki/sonraki sayının manşeti ve başa dönüş."""
    issues = ctx.issues
    idx = next(i for i, x in enumerate(issues) if x["date"] == cur["date"])
    older = issues[idx + 1] if idx + 1 < len(issues) else None
    newer = issues[idx - 1] if idx > 0 else None

    def cell(it, cls, label):
        if not it:
            return f'<span class="{cls}"></span>'
        head = (it.get("lead") or {}).get("headline") or long_date(it["date"])
        return (f'<a class="{cls}" href="{esc(ctx.href(issue_path(it["date"])))}"><span class="kicker">{esc(caps(label + " · " + short_date(it["date"])))}</span>'
                f'<span class="en-h">{rich(head)}</span></a>')

    right = cell(newer, "en-next", "Sonraki sayı") if newer else (
        f'<a class="en-next" href="{esc(ctx.href("arsiv.html"))}"><span class="kicker">{esc(caps("Arşiv"))}</span>'
        '<span class="en-h">Tüm sayılar</span></a>')
    return (f'<nav class="endnav" aria-label="Sayı sonu">{cell(older, "en-prev", "Önceki sayı")}'
            f'<a class="en-top" href="#" aria-label="Sayfanın başına dön">↑ {esc(caps("Başa dön"))}</a>{right}</nav>')


def render_archive(ctx):
    months = {}
    for it in ctx.issues:
        d = d_of(it["date"])
        months.setdefault((d.year, d.month), []).append(it)
    blocks = []
    for (y, m), items in months.items():
        lis = "".join(
            f'<li><span class="ad">{esc(DAYS_3[d_of(i["date"]).weekday()] + ", " + short_date(i["date"]))}</span>'
            f'<a href="{esc(ctx.href(issue_path(i["date"])))}">{rich((i.get("lead") or {}).get("headline") or long_date(i["date"]))}</a>'
            f'<span class="an">{esc(caps("Sayı " + num3(i.get("number"))))}</span></li>' for i in items)
        blocks.append(f'<section class="arc-month" data-ay="{y}-{m:02d}"><h2>{MONTHS_LONG[m - 1]} {y}</h2><ul class="arc-list">{lis}</ul></section>')
    search = ('<div class="arc-search" hidden><label for="arc-q">Arşivde ara</label>'
              '<input id="arc-q" type="search" autocomplete="off" spellcheck="false" placeholder="Başlık, şirket, proje">'
              '<p class="arc-count" aria-live="polite"></p></div>')
    return f'<main id="issue" class="arc">{search}{"".join(blocks)}</main>'


def archive_search_data(ctx):
    """Arşiv aramasının verisi ay ay ayrı dosyalarda (arama/YYYY-MM.json): sayfa hafif kalır, site.js veriyi
    yalnızca okur arama kutusuna yazınca yükler. Her dosyadaki sıra, arşiv sayfasında o ayın listesindeki sırayla aynıdır."""
    months = {}
    for it in ctx.issues:
        L = it.get("lead") or {}
        hs = [["manset", plain(L.get("headline"))]] if L.get("headline") else []
        for s in it.get("sections") or []:
            for i, a in enumerate(s.get("articles") or []):
                if a.get("headline"):
                    hs.append([art_id(s, i, a), plain(a.get("headline"))])
        for i, b in enumerate(it.get("briefs") or []):
            if b.get("text"):
                hs.append([f"kisa-{i + 1}", plain(b.get("text"))])
        for r in (it.get("repos") or {}).get("items") or []:
            hs.append(["sec-repolar", r.get("name") or ""])
        months.setdefault(it["date"][:7], []).append({"h": issue_path(it["date"]), "a": hs})
    return {f"arama/{k}.json": json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in months.items()}


def render_about(ctx):
    return f"""<main id="issue" class="about">
<h2>Hakkında</h2>
<p>The Daily Compiler; yazılım, yapay zekâ ve güvenlik haberlerini her sabah tek sayfada toplayan günlük bir gazetedir. Kişisel, ticari olmayan bir projedir; reklam ya da sponsorlu içerik yoktur.</p>
<h3>Nasıl hazırlanıyor?</h3>
<p>Her sayı otomatik olarak, bir yapay zekâ modeli tarafından hazırlanır. Model son 24–48 saatin haberlerini tarar, asıl kaynakları okur ve haberleri kendi cümleleriyle özetler. Yayından önce üç ayrı yapay zekâ editörü taslağı inceler. Doğruluk editörü kaynak linklerini yeniden açar; doğrulanamayan bilgi çıkarılır ya da etiketlenir. Okur editörü seçimi, dili ve terimleri, tasarım editörü sayfanın telefon, tablet ve masaüstündeki görünümünü denetler. Sayı, bu düzeltmelerden sonra yayımlanır.</p>
<p>Sayılar yayımlanmadan önce bir insan tarafından tek tek okunmaz. Bu yüzden hata olabilir: bir haber sizin için önemliyse, altındaki kaynak linkinden asıl metne bakın.</p>
<p>Gazeteyi yazan modeli geliştiren şirket de gazetede haberleri çıkan yapay zekâ şirketlerinden biri olduğu için o şirketin haberlerinde bir çıkar çatışması vardır. Bu haberlere de diğer şirketlerle aynı etiketler, çekinceler ve ölçütler uygulanır; övgü sıfatı kullanılmaz. Manşete ya da büyük habere çıkan ürün duyurularında, hangi şirketten olursa olsun, şartlar ve sınırlar şirket dışındaki bir kaynakta da aranır.</p>
</main>"""


def render_feed(issues, base):
    """Atom akışı: son 30 sayı. Zaman damgaları sayı tarihinden türetilir (yeniden üretim dosyayı değiştirmesin)."""
    x = lambda t: html.escape(plain(t), quote=False)
    stamp = lambda iso: f"{iso}T07:11:00+03:00"
    out = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="tr">',
           f"<title>{x(SITE_NAME)}</title>", f"<subtitle>{x(TAGLINE_B)} · {x(TAGLINE)}</subtitle>",
           f'<link href="{esc(base)}"/>', f'<link rel="self" type="application/atom+xml" href="{esc(base)}feed.xml"/>',
           f"<id>{esc(base)}</id>", f"<updated>{stamp(issues[0]['date'])}</updated>",
           f"<author><name>{x(SITE_NAME)}</name></author>"]
    for it in issues[:30]:
        L = it.get("lead") or {}
        url = base + issue_path(it["date"])
        label = it.get("dateLabel") or long_date(it["date"])
        heads = [(L.get("headline"), "manset")] if L.get("headline") else []
        for s in it.get("sections") or []:
            for i, a in enumerate(s.get("articles") or []):
                heads.append((a.get("headline"), str(a.get("id") or f"{s.get('id') or 'bolum'}-{i + 1}")))
        body = (f"<p>{x(L.get('deck'))}</p>" if L.get("deck") else "") + "<ul>" + "".join(
            f'<li><a href="{esc(url)}#a-{esc(aid)}">{x(h)}</a></li>' for h, aid in heads if h) + "</ul>"
        out += ["<entry>", f"<title>{x(L.get('headline') or label)}</title>", f'<link href="{esc(url)}"/>',
                f"<id>{esc(url)}</id>", f"<updated>{stamp(it['date'])}</updated>",
                f"<summary>{x('Sayı ' + num3(it.get('number')) + ' · ' + label + (' · ' + L['deck'] if L.get('deck') else ''))}</summary>",
                f'<content type="html">{html.escape(body, quote=False)}</content>', "</entry>"]
    out.append("</feed>")
    return "\n".join(out) + "\n"


# Sekme ikonu: ısırıklı mühür (küçük boy glifleri, 85 birim boşluk). Koyu temada renkler tersine döner.
# favicon.ico ve assets/apple-touch-icon.png, assets/icon-src/ altındaki çizimin sabit kopyalarıdır.
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-122.2 -1107.6 1505.2 1505.2"><style>.bg{fill:#EEF0EC}.fg{fill:#18222B}@media (prefers-color-scheme:dark){.bg{fill:#151B20}.fg{fill:#E6E9E4}}</style><rect class="bg" x="-122.2" y="-1107.6" width="1505.2" height="1505.2" rx="282.2"/><path class="fg" d="M-77.03823852539062 -770.0H874.681640625V-749.5858154296875Q816.5494384765625 -720.1834716796875 766.3055419921875 -674.9915161132812Q725.3285522460938 -638.1272583007812 692.1865234375 -592.74755859375Q687.9884643554688 -598.2467651367188 683.4617309570312 -603.5Q642.9617309570312 -650.5 580.1617431640625 -675.2000122070312Q517.4617309570312 -700.0 436.9617614746094 -700.0H141.46176147460938Q118.96175384521484 -700.0 106.96175384521484 -689.5Q94.96175384521484 -679.0 94.96175384521484 -661.5Q94.96175384521484 -650.5 100.96175384521484 -643.5Q106.96175384521484 -636.5 117.46175384521484 -631.5L138.46176147460938 -624.0Q148.46176147460938 -620.5 151.46176147460938 -613.0Q154.46176147460938 -605.5 150.96176147460938 -591.5Q148.96176147460938 -583.0 143.16175842285156 -559.5Q137.46176147460938 -536.0 129.16175842285156 -502.79998779296875Q120.96175384521484 -469.5 110.76175689697266 -430.0Q100.46175384521484 -390.5 89.96175384521484 -349.20001220703125Q79.46175384521484 -308.0 69.16175842285156 -269.0Q58.96175765991211 -230.0 49.96175765991211 -197.5Q40.96175765991211 -165.0 34.96175765991211 -143.5Q27.46175765991211 -119.0 22.46175765991211 -105.80000305175781Q17.46175765991211 -92.5 12.161757469177246 -86.5Q6.961757659912109 -80.5 -1.0382424592971802 -77.5L-23.53824234008789 -70.5Q-36.03824234008789 -65.5 -44.03824234008789 -55.20000076293945Q-52.03824234008789 -45.0 -52.03824234008789 -32.5Q-52.03824234008789 -18.5 -44.03824234008789 -9.199999809265137Q-36.03824234008789 0.0 -12.53824234008789 0.0H304.4617614746094Q381.9617614746094 0.0 451.9617614746094 -21.799999237060547Q521.9617309570312 -43.5 579.7617797851562 -86.0Q593.15673828125 -95.86631774902344 605.6136474609375 -106.86406707763672Q645.5420532226562 -8.022164344787598 733.3851318359375 44.94387435913086Q746.87646484375 53.09861755371094 761.0272827148438 60.0H-77.03823852539062ZM1237.854736328125 -239.5Q1249.854736328125 -235.0 1254.5548095703125 -219.1999969482422Q1259.354736328125 -203.5 1241.354736328125 -172.5Q1214.854736328125 -114.0 1169.354736328125 -72.5Q1123.854736328125 -31.0 1064.5548095703125 -9.0Q1005.354736328125 13.0 936.854736328125 13.0Q844.854736328125 13.0 777.354736328125 -27.799999237060547Q709.854736328125 -68.5 680.854736328125 -148.0Q651.854736328125 -227.5 674.854736328125 -343.5Q691.354736328125 -426.5 729.854736328125 -494.5Q768.354736328125 -562.5 823.15478515625 -611.7999877929688Q877.854736328125 -661.0 943.354736328125 -687.5Q1008.854736328125 -714.0 1078.854736328125 -714.0Q1111.854736328125 -714.0 1134.854736328125 -707.5Q1157.854736328125 -701.0 1173.354736328125 -692.2000122070312Q1188.854736328125 -683.5 1199.854736328125 -677.0Q1210.854736328125 -670.5 1220.354736328125 -670.5Q1229.854736328125 -670.5 1240.15478515625 -677.0Q1250.354736328125 -683.5 1260.5548095703125 -691.7999877929688Q1270.854736328125 -700.0 1281.354736328125 -706.5Q1291.854736328125 -713.0 1302.354736328125 -713.0Q1318.354736328125 -713.0 1328.354736328125 -703.7999877929688Q1338.354736328125 -694.5 1337.854736328125 -678.0L1328.354736328125 -480.5Q1327.854736328125 -462.0 1316.5548095703125 -453.5Q1305.354736328125 -445.0 1289.354736328125 -445.0Q1257.854736328125 -445.0 1246.354736328125 -479.5L1237.854736328125 -508.5Q1219.354736328125 -577.5 1189.854736328125 -606.2000122070312Q1160.354736328125 -635.0 1117.354736328125 -635.0Q1086.854736328125 -635.0 1057.854736328125 -617.7999877929688Q1028.854736328125 -600.5 1003.854736328125 -567.0Q978.854736328125 -533.5 958.854736328125 -484.5Q938.854736328125 -435.5 925.854736328125 -372.5Q904.854736328125 -271.0 913.354736328125 -211.8000030517578Q921.854736328125 -152.5 951.15478515625 -127.19999694824219Q980.354736328125 -102.0 1021.354736328125 -102.0Q1047.354736328125 -102.0 1073.5548095703125 -113.19999694824219Q1099.854736328125 -124.5 1125.854736328125 -148.8000030517578Q1151.854736328125 -173.0 1175.854736328125 -211.0Q1195.354736328125 -230.5 1209.5548095703125 -237.8000030517578Q1223.854736328125 -245.0 1237.854736328125 -239.5ZM314.4617614746094 -73.0H301.4617614746094Q272.9617614746094 -73.0 261.9617614746094 -92.19999694824219Q250.96176147460938 -111.5 258.4617614746094 -152.5Q261.4617614746094 -169.0 267.7617492675781 -196.1999969482422Q273.9617614746094 -223.5 282.4617614746094 -257.5Q290.9617614746094 -291.5 300.4617614746094 -328.5Q309.9617614746094 -365.5 319.7617492675781 -401.5Q329.4617614746094 -437.5 337.9617614746094 -469.0Q346.4617614746094 -500.5 352.9617614746094 -523.7999877929688Q359.4617614746094 -547.0 362.9617614746094 -557.5Q375.4617614746094 -596.0 391.7617492675781 -612.0Q407.9617614746094 -628.0 430.9617614746094 -628.0H438.4617614746094Q461.4617614746094 -628.0 479.7617492675781 -611.5Q497.9617614746094 -595.0 508.1617431640625 -560.5Q518.4617309570312 -526.0 516.7617797851562 -471.79998779296875Q514.9617309570312 -417.5 497.4617614746094 -341.5Q480.9617614746094 -266.5 459.7617492675781 -215.1999969482422Q438.4617614746094 -164.0 414.4617614746094 -132.5Q390.4617614746094 -101.0 364.9617614746094 -87.0Q339.4617614746094 -73.0 314.4617614746094 -73.0Z"/></svg>"""


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    issues = load_issues()
    if not issues:
        sys.exit("issues/ klasöründe sayı yok")
    models = load_models()
    base = ""
    if os.path.exists(os.path.join(ROOT, "CNAME")):
        base = "https://" + open(os.path.join(ROOT, "CNAME")).read().strip() + "/"
    # eski sayfaları temizle (silinmiş bir JSON'un sayfası kalmasın)
    for f in glob.glob(os.path.join(ROOT, "sayi", "*.html")):
        os.remove(f)
    for it in issues:
        ctx = Ctx(issues, 1, models)
        L = it.get("lead") or {}
        label = it.get("dateLabel") or long_date(it["date"])
        head = plain(L.get("headline"))
        # Sekme ve paylaşım başlığı: önce manşet, sonra gazete adı ve tarih
        title = f"{head} · {SITE_NAME}, {short_date(it['date'])}" if head else f"{SITE_NAME} · {label}"
        desc = plain(L.get("deck")) or head or TAGLINE
        write(issue_path(it["date"]), page(ctx, title, desc, render_issue(ctx, it),
                                           base + issue_path(it["date"]) if base else None,
                                           og_title=head or title, base=base, published=f"{it['date']}T07:11:00+03:00", cur=it))
    latest = issues[0]
    ctx = Ctx(issues, 0, models)
    L = latest.get("lead") or {}
    head = plain(L.get("headline"))
    write("index.html", page(ctx, f"{SITE_NAME} · {TAGLINE_B}", plain(L.get("deck")) or head or TAGLINE,
                             render_issue(ctx, latest), base + issue_path(latest["date"]) if base else None,
                             og_title=f"{SITE_NAME} · {head}" if head else SITE_NAME, og_url=base or None, base=base, cur=latest))
    for rel, content in archive_search_data(ctx).items():
        write(rel, content)
    # 404: sunucu bulunamayan her adreste bu dosyayı verir; yollar köke göre yazılır.
    c404 = Ctx(issues, 0, models)
    c404.pre = "/"
    write("404.html", page(c404, f"Sayfa bulunamadı · {SITE_NAME}", "Bu adreste bir sayfa yok", render_404(c404)))
    write("arsiv.html", page(ctx, f"Arşiv · {SITE_NAME}", "Tüm sayılar", render_archive(ctx),
                             base + "arsiv.html" if base else None, base=base))
    write("hakkinda.html", page(ctx, f"Hakkında · {SITE_NAME}", "The Daily Compiler nasıl hazırlanıyor: kaynaklar, seçim ve üç editörlü inceleme",
                                render_about(ctx), base + "hakkinda.html" if base else None, base=base))
    if models:
        write("benchmark.html", page(ctx, f"Benchmark · {SITE_NAME}", "Yapay zekâ modelleri: bağımsız ölçümlerle zekâ, kodlama, maliyet ve süre sıralaması",
                                    render_models(ctx), base + "benchmark.html" if base else None, base=base,
                                    scripts=f'\n<script src="{esc(asset(ctx, "assets/modeller.js"))}" defer></script>'))
        # eski adres: gelen okur yeni sayfaya, aynı ölçüt sekmesiyle (#maliyet) yönlendirilir
        write("modeller.html", '<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Benchmark</title>'
              '<link rel="canonical" href="benchmark.html"><meta name="robots" content="noindex">'
              '<meta http-equiv="refresh" content="0; url=benchmark.html">'
              '<script>location.replace("benchmark.html" + location.hash)</script></head>'
              '<body><p><a href="benchmark.html">Benchmark sayfası</a></p></body></html>')
    else:
        for f in ("benchmark.html", "modeller.html"):
            if os.path.exists(os.path.join(ROOT, f)):
                os.remove(os.path.join(ROOT, f))
    if base:
        write("feed.xml", render_feed(issues, base))
    write("assets/favicon.svg", FAVICON)
    # sayı listesi (otomasyon ve iç atıf kontrolü için)
    write("issues/index.json", json.dumps(
        [{"date": i["date"], "number": i.get("number"), "headline": (i.get("lead") or {}).get("headline")} for i in issues],
        ensure_ascii=False, indent=1))
    print(f"{len(issues)} sayı üretildi · son sayı {latest['date']}")


if __name__ == "__main__":
    main()
