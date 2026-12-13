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
    return f'<a class="ref" href="{esc(h)}" title="{esc(short_date(date))} sayısındaki habere git">{ref_label(label)}</a>'


def ref_date_label(url):
    """Kısa Kısa'daki iç atıf etiketi hedef sayının tarihini söyler (“1 Ara sayısı”); her zaman bir önceki sayıya gitmez."""
    m = re.match(r"^#?(\d{4})-(\d{2})-(\d{2})", url or "")
    return f"{int(m.group(3))} {MONTHS[int(m.group(2)) - 1]} sayısı" if m else "önceki sayı"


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
# full = tam isimlik, mono = telefondaki yapışan menü için “DC”.
LOGO = {"full": {"d": "M253.9 -709.9Q280.7 -709.9 320.7 -704Q360.7 -698 405.1 -689.2Q449.5 -680.3 490.4 -671.4Q531.3 -662.5 561.4 -656.5Q591.6 -650.6 601.8 -650.6Q614.9 -650.6 622.2 -656.2Q629.6 -661.7 630 -673Q630.7 -686.4 626.2 -705.8Q621.7 -725.1 622.4 -750.4Q623.1 -781 640.6 -800.2Q658.2 -819.5 684.9 -819.5Q711.1 -819.5 728.6 -799.4Q746.1 -779.3 745.6 -746.7Q744.7 -697.8 711.8 -668Q678.9 -638.2 630.6 -638.2Q606.3 -638.2 569.4 -644.7Q532.4 -651.1 489.1 -660.7Q445.7 -670.3 402 -679.7Q358.2 -689 319.4 -695.5Q280.6 -701.9 253.4 -701.9Q221.9 -701.9 206 -689.8Q190.2 -677.7 189.2 -650.8Q188.7 -628.2 194.5 -610.7Q200.4 -593.2 206.4 -575.8Q212.5 -558.3 211.9 -536.3Q211.4 -508.5 193.7 -491.4Q176.1 -474.2 146.8 -474.2Q116.5 -474.4 99.2 -497.7Q81.8 -520.9 83.2 -560.7Q84.8 -600.5 105.3 -634.5Q125.8 -668.5 163.7 -689.2Q201.5 -709.9 253.9 -709.9Z M358.3 -37.2Q355.2 -27.3 358.5 -21.5Q361.8 -15.7 372.6 -14.3L411.7 -9.2Q420.2 -8.3 420.2 -4.4Q420.2 -2.4 418.3 -1.2Q416.5 0 412.6 0H102.2Q99.3 0 97.8 -1Q96.3 -2 96.3 -3.9Q96.3 -6 97.9 -6.9Q99.4 -7.9 102.8 -8.4L144 -13.9Q152.2 -14.9 157.7 -20.6Q163.2 -26.4 166.7 -37.8Q169.7 -46.7 180.5 -84.8Q191.3 -122.9 207.1 -179.6Q222.9 -236.3 241.5 -302.4Q260 -368.5 278.4 -434.7Q296.7 -500.8 312.3 -557Q327.9 -613.2 338.2 -650.5Q348.5 -687.9 350.6 -695.9L527.3 -656.6Q525 -649.1 515.2 -613.7Q505.4 -578.3 490.9 -525Q476.4 -471.7 459.6 -409.6Q442.8 -347.5 425.9 -285.3Q408.9 -223 394.5 -169.6Q380.2 -116.2 370.4 -80.8Q360.7 -45.3 358.3 -37.2Z M758.5 -188.1Q775.3 -236.5 794.4 -271.6Q813.4 -306.7 832.2 -329.3Q851 -351.9 867.6 -362.7Q884.2 -373.4 896.1 -373.4Q914.5 -373.4 918.2 -358.5Q921.9 -343.6 908.8 -300.6L848 -99.5Q836.9 -62.7 837.6 -38.3Q838.4 -14 855.3 -2.1Q872.2 9.8 908.3 9.8Q974.9 9.8 1016.6 -16.7Q1058.3 -43.2 1076.9 -81.9Q1080.1 -88.8 1080.2 -92.3Q1080.2 -95.8 1077.9 -95.9Q1076 -96 1074.7 -94.5Q1073.5 -93.1 1069.3 -87.6Q1053 -65.9 1042 -57.3Q1030.9 -48.7 1020.8 -48.7Q1009.9 -48.7 1006.5 -62.6Q1003 -76.5 1015.5 -118L1080.8 -336.4Q1092.3 -374 1088.9 -400.6Q1085.5 -427.1 1067.4 -441.3Q1049.4 -455.5 1016.3 -455.5Q981.6 -455.5 938.2 -436.7Q894.9 -418 851.2 -373.5Q807.6 -329 770.9 -250.7L774.5 -249.7L885.2 -645.4Q891.8 -669.4 900.7 -683.6Q909.6 -697.8 920 -703.9Q930.5 -710.1 941.3 -710.1Q960.3 -710.1 977.9 -695.7Q995.6 -681.3 1013.8 -662.2Q1032 -643 1051.9 -628.7Q1071.8 -614.3 1095.2 -614.3Q1119.4 -614.3 1133.5 -628.4Q1147.7 -642.5 1147.7 -662.5Q1147.7 -692.9 1113.9 -713.1Q1080.1 -733.4 1015.7 -733.4Q923.7 -733.4 854.8 -700.1Q786 -666.7 740.1 -603.5Q694.2 -540.3 670.2 -450.8L563.7 -54.8Q557.4 -30.5 558.1 -16.3Q558.9 -2.1 570.8 3.8Q582.8 9.8 610.5 9.8Q677.8 9.8 713.6 -2.9Q749.3 -15.5 749.3 -36.7Q749.3 -46.6 744.6 -53.6Q739.8 -60.5 739.8 -71.9Q739.8 -81.8 741.1 -100.3Q742.3 -118.8 746.4 -141.8Q750.4 -164.9 758.5 -188.1Z M1203.2 -209.3Q1203.2 -209.3 1219.3 -214.1Q1235.5 -218.8 1261.4 -226.6Q1287.3 -234.3 1316.8 -243.2Q1346.2 -252.1 1373.5 -260.3Q1400.8 -268.4 1419.3 -273.7L1403.6 -261.8Q1411.9 -281.9 1417.6 -311.6Q1423.3 -341.4 1423.7 -379.9Q1424.2 -410.4 1416.8 -427.8Q1409.4 -445.1 1394.8 -445.1Q1379.3 -445.1 1363.8 -431.5Q1348.4 -417.9 1334.6 -391.6Q1320.8 -365.3 1309.9 -327.7Q1299 -290.2 1292.7 -242.2Q1282.5 -164.8 1306.8 -122.3Q1331.2 -79.8 1392.8 -79.8Q1418.9 -79.8 1442.5 -90.2Q1466 -100.6 1486.6 -121.9Q1507.2 -143.2 1524.6 -175.6Q1526.9 -179 1528.8 -180.2Q1530.7 -181.5 1532.6 -180.6Q1535 -180.1 1535.5 -177.3Q1536 -174.4 1534.1 -170.5Q1508.4 -112.3 1471.5 -72Q1434.6 -31.8 1386.7 -11Q1338.8 9.8 1280.2 9.8Q1224.4 9.8 1185.5 -13.6Q1146.5 -36.9 1129.1 -82.4Q1111.6 -127.9 1119.6 -193.9Q1126.6 -249.2 1150 -297.7Q1173.3 -346.1 1210.2 -382.5Q1247 -418.8 1294.9 -439.4Q1342.7 -460 1398.4 -460Q1450.7 -460 1483.8 -441.3Q1517 -422.7 1532.2 -392.6Q1547.5 -362.5 1545.7 -328Q1545.3 -321.6 1548.1 -317.4Q1550.9 -313.2 1560.1 -311.7Q1563.9 -311.3 1565 -310.2Q1566 -309 1566.1 -307.5Q1566.2 -306.4 1565.1 -304.9Q1564.1 -303.5 1560.4 -302.5Q1551.1 -300.1 1521.9 -291.8Q1492.7 -283.4 1452.8 -271.5Q1412.9 -259.6 1370.1 -247.1Q1327.4 -234.6 1290.4 -223.6Q1253.5 -212.6 1230.6 -205.7Q1207.7 -198.8 1207.7 -198.8Z M1676.5 -3.5Q1676.5 -5.5 1678 -6.7Q1679.5 -7.9 1683 -8.4L1723.2 -13.8Q1730.2 -14.8 1734.7 -17.8Q1739.2 -20.8 1742.1 -26.1Q1744.9 -31.4 1746.6 -38.2Q1751.4 -55.6 1762.1 -95.1Q1772.8 -134.6 1787.3 -188.1Q1801.8 -241.6 1818.1 -301.6Q1834.4 -361.7 1850.3 -420.8Q1866.1 -479.9 1879.8 -530.5Q1893.4 -581.1 1902.5 -615.7Q1911.6 -650.4 1914.2 -660.7Q1916.8 -673.1 1913.3 -678.8Q1909.8 -684.5 1898.1 -686L1859.7 -691.1Q1855.4 -691.7 1854.1 -692.9Q1852.8 -694.1 1852.8 -696.1Q1852.8 -698 1854.5 -699Q1856.1 -700 1859.5 -700H2173.6Q2240.2 -700 2293.3 -678Q2346.5 -655.9 2381.1 -611.9Q2415.6 -567.8 2426.6 -501.8Q2437.6 -435.8 2419.7 -347.3Q2404.1 -268.5 2368.2 -204.7Q2332.3 -140.8 2277.7 -95.1Q2223.2 -49.4 2150.9 -24.7Q2078.6 0 1990.2 0H1682.4Q1679.4 0 1678 -0.8Q1676.5 -1.5 1676.5 -3.5Z M1998.3 -11.3Q2026.8 -11.3 2056.8 -28.9Q2086.8 -46.6 2116.3 -86.3Q2145.7 -126.1 2172.5 -192.9Q2199.3 -259.6 2220.9 -357.4Q2240.6 -445.9 2245 -508.9Q2249.3 -571.9 2241 -611.8Q2232.7 -651.6 2213.8 -670.1Q2194.9 -688.7 2167.8 -688.7H2154.3Q2134.3 -688.7 2118.3 -673.9Q2102.3 -659.2 2093.5 -627.5Q2089.5 -613 2080.5 -579.8Q2071.6 -546.7 2059.5 -501.1Q2047.4 -455.6 2034 -404.5Q2020.6 -353.3 2007.1 -302.2Q1993.7 -251.1 1982.1 -206.8Q1970.5 -162.4 1962.3 -130.7Q1954.1 -99 1951 -86.9Q1941.5 -48.7 1949.1 -30Q1956.7 -11.3 1982.7 -11.3Z M2850.3 -119.6Q2838.8 -76.6 2841.4 -62.6Q2844 -48.7 2855.2 -48.7Q2865.4 -48.7 2876.3 -57.3Q2887.3 -65.9 2903.6 -87.6Q2907.8 -93.1 2909 -94.5Q2910.3 -96 2912.2 -95.9Q2914.5 -95.8 2914.5 -92.3Q2914.4 -88.8 2911.2 -81.9Q2892.6 -43.2 2851.5 -16.7Q2810.5 9.8 2751.1 9.8Q2712.5 9.8 2697.4 -5.7Q2682.3 -21.2 2682.3 -48.7Q2682.3 -56.9 2684.2 -69.3Q2686.1 -81.7 2689.2 -96.3Q2692.4 -110.8 2696 -125.4Q2699.7 -139.9 2702.7 -152.4L2708.4 -150.4Q2687.8 -97.4 2664.4 -61.8Q2641 -26.3 2610.1 -8.3Q2579.3 9.8 2536.3 9.8Q2480.1 9.8 2449.7 -25.3Q2419.2 -60.4 2421.1 -123.9Q2422 -174.7 2439.7 -223.3Q2457.4 -271.9 2489.2 -313.8Q2521.1 -355.8 2564.4 -387.6Q2607.6 -419.4 2659.7 -437.4Q2711.9 -455.5 2770.3 -455.5Q2817.5 -455.5 2859 -448.7Q2900.5 -441.9 2926.3 -433.4Q2952.1 -425 2952.1 -419.7Q2952.1 -414 2946 -412.1Q2940 -410.3 2933.5 -408.1Q2927 -405.8 2925.1 -398.3Z M2588.6 -107.9Q2587 -69 2594.8 -54.5Q2602.6 -40.1 2614.2 -40.1Q2627.2 -40.1 2640.4 -53.4Q2653.6 -66.8 2667.1 -93.5Q2680.7 -120.1 2694.8 -159Q2708.9 -197.9 2723.9 -248.7Q2738.8 -299.5 2755.1 -361.8Q2765 -399.6 2764.4 -421.3Q2763.9 -443.1 2743.5 -443.1Q2722.5 -443.1 2700.8 -421.7Q2679.1 -400.4 2659.5 -364.6Q2639.8 -328.8 2624.3 -284.9Q2608.9 -240.9 2599.3 -195.1Q2589.7 -149.2 2588.6 -107.9Z M3136.9 -118Q3124.5 -76.8 3127.8 -62.7Q3131.2 -48.7 3142.2 -48.7Q3152.4 -48.7 3163.4 -57.3Q3174.5 -65.9 3190.8 -87.6Q3194.9 -93.1 3196.2 -94.5Q3197.4 -96 3199.3 -95.9Q3201.7 -95.8 3201.6 -92.3Q3201.6 -88.8 3198.3 -81.9Q3179.7 -43.2 3137.6 -16.7Q3095.4 9.8 3029.3 9.8Q2992.8 9.8 2975.9 -2.1Q2959 -13.9 2958.2 -38.3Q2957.3 -62.7 2968.6 -99.5L3037.6 -323.4Q3047.8 -355.8 3046.1 -369.2Q3044.4 -382.6 3033.6 -382.6Q3024 -382.6 3011.4 -374Q2998.8 -365.4 2976.7 -340.1Q2973.9 -337.3 2972.2 -335.9Q2970.5 -334.5 2968.1 -334.5Q2966.3 -334.6 2966.8 -336.8Q2967.2 -338.9 2969.1 -342.2Q2999 -392.2 3044.5 -423.9Q3090.1 -455.5 3141.8 -455.5Q3172.1 -455.5 3190.1 -442.5Q3208.1 -429.6 3212.5 -403.9Q3216.8 -378.2 3204.9 -340Z M3147.2 -499.5Q3114.1 -499.5 3095.5 -516.3Q3076.8 -533.1 3076.8 -559.4Q3076.8 -583.8 3091.1 -607.6Q3105.5 -631.4 3130.9 -647.2Q3156.3 -663 3190 -663Q3230.6 -663 3248.6 -646.2Q3266.6 -629.3 3266.6 -603.5Q3266.6 -575.7 3252.7 -551.9Q3238.8 -528.1 3212.3 -513.8Q3185.8 -499.5 3147.2 -499.5Z M3546.8 -619.7 3411.3 -118Q3400 -76.2 3402.8 -62.4Q3405.6 -48.7 3416.6 -48.7Q3426.8 -48.7 3437.8 -57.3Q3448.9 -65.9 3465.2 -87.6Q3469.3 -93.1 3470.6 -94.5Q3471.8 -96 3473.7 -95.9Q3476.1 -95.8 3476 -92.3Q3476 -88.8 3472.7 -81.9Q3460.3 -55.9 3437.5 -35.2Q3414.6 -14.5 3381.1 -2.4Q3347.6 9.8 3303.7 9.8Q3267.2 9.8 3250.8 -1.8Q3234.4 -13.4 3233.6 -37.8Q3232.8 -62.2 3243 -99.5L3381.5 -604.4Q3390.3 -635.1 3388.7 -647.9Q3387 -660.6 3376.7 -660.6Q3367 -660.6 3354.6 -652.3Q3342.2 -644 3320.7 -619.6Q3317.9 -616.8 3316.2 -615.4Q3314.5 -614 3312.1 -614Q3310.3 -614.1 3310.8 -616.5Q3311.2 -618.8 3313.1 -621.7Q3332.4 -654.4 3360.1 -679.7Q3387.7 -705 3419.6 -719.2Q3451.5 -733.4 3484 -733.4Q3513.8 -733.4 3531.3 -721.4Q3548.7 -709.4 3553.1 -684.3Q3557.4 -659.3 3546.8 -619.7Z M3857.5 -354.5Q3873.7 -402.1 3894.6 -428.7Q3915.5 -455.4 3945.6 -455.4Q3969.1 -455.4 3982 -439.8Q3994.8 -424.1 3994.8 -399.3Q3994.8 -364 3969.7 -335Q3944.7 -306 3904.5 -283.7Q3886.8 -274 3872.8 -264.6Q3858.7 -255.2 3847.5 -242.9Q3836.2 -230.7 3826.6 -212.8Q3817 -194.9 3808.2 -168.3L3727 70.6Q3705.5 135.4 3676.2 174.7Q3647 214 3604.9 231.8Q3562.9 249.5 3503.3 249.5Q3432.2 249.5 3395.2 230.1Q3358.2 210.6 3358.2 178.9Q3358.2 155.8 3373.3 140.1Q3388.4 124.3 3412 124.3Q3429.7 124.3 3445.6 135Q3461.6 145.7 3476.6 161.8Q3491.7 177.8 3506.3 193.8Q3520.9 209.8 3535.4 220.5Q3550 231.2 3565.4 231.2Q3577.4 231.2 3587.1 226.5Q3596.8 221.7 3603.8 212.5Q3610.9 203.3 3614.5 190.6Q3618.1 177.9 3618.1 161.6Q3618.1 152.3 3615.3 116.4Q3612.4 80.5 3607.9 28.9Q3603.4 -22.7 3598.2 -80.1Q3593 -137.4 3587.8 -191.5Q3582.6 -245.5 3578.8 -286Q3575 -326.5 3573.1 -342.8Q3571.1 -364.6 3566.8 -372.8Q3562.4 -381 3555.4 -381Q3547.2 -381 3539.1 -371.8Q3531.1 -362.5 3520.7 -341.3Q3518.7 -337.9 3517.5 -336.5Q3516.2 -335 3513.9 -335.5Q3512 -336 3511.3 -338Q3510.6 -339.9 3512.1 -342.8Q3526.6 -376.7 3549.8 -401.8Q3573.1 -427 3602.2 -441.1Q3631.4 -455.3 3662.9 -455.3Q3691.5 -455.3 3707.1 -438.7Q3722.8 -422.2 3725.5 -388.9Q3726.9 -372.9 3729.3 -339.4Q3731.8 -305.8 3735.2 -262.4Q3738.6 -219 3741.9 -174Q3745.1 -128.9 3748.2 -89.6Q3751.2 -50.3 3752.9 -25.2L3746.1 -23.1Z M4697.7 -232.7Q4699.2 -232.1 4699.6 -229.6Q4700 -227.2 4697.6 -221Q4662 -137.7 4614.5 -86.8Q4567 -35.8 4510.5 -13Q4454 9.8 4390.6 9.8Q4307.6 9.8 4248.2 -29.6Q4188.7 -69 4164.3 -144.8Q4139.9 -220.5 4160.6 -329.1Q4176.8 -414.4 4214.9 -484.7Q4253 -555 4307.1 -605.7Q4361.2 -656.5 4426.1 -684.1Q4490.9 -711.7 4560.1 -711.7Q4597.2 -711.7 4622.8 -701.7Q4648.5 -691.8 4665.3 -679Q4682 -666.2 4691.3 -656.2Q4700.5 -646.3 4703.9 -646.3Q4708.3 -646.3 4720.2 -655.8Q4732.2 -665.3 4746.5 -677.6Q4760.8 -689.9 4771.8 -699.4Q4782.8 -708.9 4785.2 -708.9Q4788.1 -708.9 4789.1 -706.5Q4790.1 -704.1 4789.6 -699.6L4770.8 -466.6Q4770.4 -461.7 4769.4 -459.6Q4768.4 -457.4 4766 -457.4Q4761.2 -457.3 4759.1 -465.7L4751.1 -493.7Q4720.7 -599.6 4682.4 -642.4Q4644.2 -685.2 4597.6 -685.2Q4562.5 -685.2 4529.3 -663.4Q4496.1 -641.7 4467.1 -599.9Q4438.1 -558.2 4415.2 -498Q4392.3 -437.9 4377.4 -360.8Q4355.3 -244.2 4364.4 -176.8Q4373.6 -109.5 4406.3 -80.8Q4439.1 -52.2 4486.1 -52.2Q4518.3 -52.2 4553.8 -68.4Q4589.3 -84.5 4624.2 -122.2Q4659.2 -160 4689.3 -225.4Q4691.8 -230.2 4693.8 -232Q4695.9 -233.7 4697.7 -232.7Z M5015.8 -459.8Q5079.6 -459.5 5125.6 -433.5Q5171.7 -407.5 5194.6 -360.3Q5217.6 -313.1 5210.6 -249.8Q5204.8 -196.1 5183.4 -149Q5162 -102 5125.5 -66.3Q5089.1 -30.6 5038.2 -10.4Q4987.3 9.8 4922.7 9.8Q4863.1 9.8 4817.6 -15.9Q4772.1 -41.5 4748.9 -88.6Q4725.7 -135.7 4732.2 -198.9Q4738.6 -255.2 4760.7 -302.8Q4782.8 -350.4 4819.5 -385.7Q4856.2 -421 4905.7 -440.5Q4955.2 -460.1 5015.8 -459.8Z M4922.8 -7.3Q4939.1 -7.3 4956.9 -32.5Q4974.8 -57.7 4991.8 -98.9Q5008.8 -140.2 5022.7 -189.1Q5036.7 -238 5045.6 -286.6Q5054.6 -335.1 5055.7 -374.4Q5057.4 -400.7 5053.1 -415.5Q5048.9 -430.4 5040.8 -436.4Q5032.7 -442.5 5021.6 -442.7Q5004.8 -442.9 4986.7 -417.8Q4968.7 -392.7 4951.5 -351.5Q4934.3 -310.3 4920.1 -261.3Q4906 -212.2 4897.3 -163.4Q4888.6 -114.5 4887 -74.7Q4885.7 -48 4889.8 -33.3Q4893.9 -18.6 4902.7 -13Q4911.4 -7.3 4922.8 -7.3Z M5503 -54.3 5574.5 -300.6Q5586.7 -343.6 5583.2 -358.5Q5579.6 -373.4 5562.9 -373.4Q5548.3 -373.4 5525.9 -354.7Q5503.5 -335.9 5478.5 -295.2Q5453.5 -254.6 5430.3 -188.7Q5421.9 -164.7 5416.4 -142.1Q5410.9 -119.5 5408.2 -101.1Q5405.6 -82.7 5405.6 -71.8Q5405.6 -60.5 5410.4 -53.6Q5415.1 -46.6 5415.1 -36.6Q5415.1 -15.4 5379.6 -2.8Q5344.1 9.8 5278.1 9.8Q5238.6 9.8 5231 -5Q5223.5 -19.8 5233.9 -55.4L5313.4 -324.6Q5322.8 -356 5321.2 -369.3Q5319.7 -382.6 5308.9 -382.6Q5299.3 -382.6 5286.7 -374Q5274.1 -365.4 5252 -340.1Q5249.2 -337.3 5247.5 -335.9Q5245.8 -334.5 5243.4 -334.5Q5241.6 -334.6 5242.1 -336.8Q5242.5 -338.9 5244.4 -342.2Q5274.3 -392.2 5323 -423.9Q5371.7 -455.5 5422.5 -455.5Q5454.2 -455.5 5469.9 -442.1Q5485.6 -428.7 5485.6 -402.5Q5485.6 -385.8 5480.9 -365Q5476.1 -344.3 5469.5 -323.2Q5462.9 -302.2 5456.6 -283.2Q5450.3 -264.2 5447.2 -250.5L5443.4 -251.6Q5479.8 -329.9 5522.9 -374.2Q5565.9 -418.4 5609 -436.9Q5652.2 -455.5 5688.1 -455.5Q5720.4 -455.5 5736.7 -442.2Q5753 -429 5753 -398.4Q5753 -385.7 5748.5 -366.9Q5744.1 -348.1 5737.5 -327.4Q5731 -306.6 5724 -286.7Q5717.1 -266.8 5711.7 -251.5L5707.9 -253.4Q5735.8 -306 5765.4 -344Q5795.1 -382 5826.3 -406.8Q5857.6 -431.6 5889.1 -443.5Q5920.6 -455.5 5951.8 -455.5Q5983 -455.5 6000.7 -441.9Q6018.5 -428.3 6022.1 -401.8Q6025.6 -375.3 6014.5 -336.4L5952.1 -118Q5940.2 -76.4 5943.4 -62.5Q5946.6 -48.7 5957.4 -48.7Q5967.6 -48.7 5978.6 -57.3Q5989.7 -65.9 6006 -87.6Q6010.1 -93.1 6011.4 -94.5Q6012.6 -96 6014.5 -95.9Q6016.9 -95.8 6016.8 -92.3Q6016.8 -88.8 6013.5 -81.9Q5994.9 -43.2 5953.2 -16.7Q5911.5 9.8 5845.4 9.8Q5808.8 9.8 5792.4 -2.1Q5776 -14 5775.2 -38.3Q5774.4 -62.7 5784.7 -99.5L5842.6 -300.6Q5854.7 -343.6 5851.2 -358.5Q5847.7 -373.4 5831.1 -373.4Q5816.4 -373.4 5794 -354.7Q5771.6 -335.9 5746.6 -295.3Q5721.6 -254.6 5698.4 -188.2Q5690 -164.9 5684.9 -142.1Q5679.9 -119.4 5677.4 -100.9Q5675 -82.3 5675 -71.4Q5675 -60.1 5679.8 -53.2Q5684.5 -46.3 5684.5 -36.3Q5684.5 -15.3 5648.9 -2.6Q5613.4 10 5548 10Q5521.5 10 5509.6 3.7Q5497.7 -2.6 5497 -16.8Q5496.3 -31 5503 -54.3Z M6344.5 -546.5 6153 174Q6147.3 195.2 6145.5 205.9Q6143.7 216.5 6161.6 218.9L6198.6 223.9Q6203.2 224.3 6205.1 225.5Q6207 226.7 6207 228.6Q6207 230.5 6205.1 231.7Q6203.2 232.9 6199.4 232.9L5933.5 236.4Q5930.6 236.4 5929.1 235.7Q5927.7 235 5927.7 233.1Q5927.7 231.2 5929.1 230Q5930.6 228.8 5934 228.3Q5954.1 224.9 5963.3 221Q5972.5 217 5976.4 209.3Q5980.4 201.5 5984.3 186.8L6169.4 -475Q6171.3 -481.2 6187.7 -491Q6204.1 -500.8 6227.8 -512Q6251.5 -523.1 6275.7 -533.3Q6299.8 -543.5 6317.6 -549.8Q6335.5 -556 6339.7 -556Q6343.1 -556 6344.5 -554.2Q6345.9 -552.3 6344.5 -546.5Z M6087 -344.8Q6085.1 -342.8 6082.4 -342.7Q6079.8 -342.7 6078.3 -344.1Q6076.3 -346 6077 -348.6Q6077.6 -351.3 6080 -353.7Q6111.9 -384.7 6148.9 -409Q6185.9 -433.4 6235.9 -447.1Q6285.8 -460.8 6356 -460.4Q6424.7 -459.9 6470.9 -431.3Q6517.1 -402.7 6537.7 -352.7Q6558.4 -302.7 6550.9 -237.1Q6542.8 -164.6 6504.4 -109.9Q6466 -55.1 6408 -24.7Q6350.1 5.7 6283.3 5.4Q6235.4 5.3 6206.9 -12.1Q6178.5 -29.4 6162.5 -59.2L6172.4 -62.7Q6184.7 -41.2 6200.6 -29.8Q6216.4 -18.4 6236.5 -18.2Q6264.8 -18 6292.3 -42Q6319.8 -66 6343.1 -116.4Q6366.5 -166.8 6380.9 -246.2Q6394.3 -318 6390.3 -362.3Q6386.3 -406.6 6370 -426.9Q6353.6 -447.3 6329.7 -447.6Q6260.4 -448.2 6199.5 -422.4Q6138.7 -396.7 6087 -344.8Z M6764.4 -118Q6752 -76.8 6755.3 -62.7Q6758.7 -48.7 6769.7 -48.7Q6779.9 -48.7 6790.9 -57.3Q6802 -65.9 6818.3 -87.6Q6822.4 -93.1 6823.7 -94.5Q6824.9 -96 6826.8 -95.9Q6829.2 -95.8 6829.1 -92.3Q6829.1 -88.8 6825.8 -81.9Q6807.2 -43.2 6765.1 -16.7Q6722.9 9.8 6656.8 9.8Q6620.3 9.8 6603.4 -2.1Q6586.5 -13.9 6585.7 -38.3Q6584.8 -62.7 6596.1 -99.5L6665.1 -323.4Q6675.3 -355.8 6673.6 -369.2Q6671.9 -382.6 6661.1 -382.6Q6651.5 -382.6 6638.9 -374Q6626.3 -365.4 6604.2 -340.1Q6601.4 -337.3 6599.7 -335.9Q6598 -334.5 6595.6 -334.5Q6593.8 -334.6 6594.3 -336.8Q6594.7 -338.9 6596.6 -342.2Q6626.5 -392.2 6672 -423.9Q6717.6 -455.5 6769.3 -455.5Q6799.6 -455.5 6817.6 -442.5Q6835.6 -429.6 6840 -403.9Q6844.3 -378.2 6832.4 -340Z M6774.7 -499.5Q6741.6 -499.5 6723 -516.3Q6704.3 -533.1 6704.3 -559.4Q6704.3 -583.8 6718.6 -607.6Q6733 -631.4 6758.4 -647.2Q6783.8 -663 6817.5 -663Q6858.1 -663 6876.1 -646.2Q6894.1 -629.3 6894.1 -603.5Q6894.1 -575.7 6880.2 -551.9Q6866.3 -528.1 6839.8 -513.8Q6813.3 -499.5 6774.7 -499.5Z M7174.3 -619.7 7038.8 -118Q7027.5 -76.2 7030.3 -62.4Q7033.1 -48.7 7044.1 -48.7Q7054.3 -48.7 7065.3 -57.3Q7076.4 -65.9 7092.7 -87.6Q7096.8 -93.1 7098.1 -94.5Q7099.3 -96 7101.2 -95.9Q7103.6 -95.8 7103.5 -92.3Q7103.5 -88.8 7100.2 -81.9Q7087.8 -55.9 7065 -35.2Q7042.1 -14.5 7008.6 -2.4Q6975.1 9.8 6931.2 9.8Q6894.7 9.8 6878.3 -1.8Q6861.9 -13.4 6861.1 -37.8Q6860.3 -62.2 6870.5 -99.5L7009 -604.4Q7017.8 -635.1 7016.2 -647.9Q7014.5 -660.6 7004.2 -660.6Q6994.5 -660.6 6982.1 -652.3Q6969.7 -644 6948.2 -619.6Q6945.4 -616.8 6943.7 -615.4Q6942 -614 6939.6 -614Q6937.8 -614.1 6938.3 -616.5Q6938.7 -618.8 6940.6 -621.7Q6959.9 -654.4 6987.6 -679.7Q7015.2 -705 7047.1 -719.2Q7079 -733.4 7111.5 -733.4Q7141.3 -733.4 7158.8 -721.4Q7176.2 -709.4 7180.6 -684.3Q7184.9 -659.3 7174.3 -619.7Z M7231.2 -209.3Q7231.2 -209.3 7247.3 -214.1Q7263.5 -218.8 7289.4 -226.6Q7315.3 -234.3 7344.8 -243.2Q7374.2 -252.1 7401.5 -260.3Q7428.8 -268.4 7447.3 -273.7L7431.6 -261.8Q7439.9 -281.9 7445.6 -311.6Q7451.3 -341.4 7451.7 -379.9Q7452.2 -410.4 7444.8 -427.8Q7437.4 -445.1 7422.8 -445.1Q7407.3 -445.1 7391.8 -431.5Q7376.4 -417.9 7362.6 -391.6Q7348.8 -365.3 7337.9 -327.7Q7327 -290.2 7320.7 -242.2Q7310.5 -164.8 7334.8 -122.3Q7359.2 -79.8 7420.8 -79.8Q7446.9 -79.8 7470.5 -90.2Q7494 -100.6 7514.6 -121.9Q7535.2 -143.2 7552.6 -175.6Q7554.9 -179 7556.8 -180.2Q7558.7 -181.5 7560.6 -180.6Q7563 -180.1 7563.5 -177.3Q7564 -174.4 7562.1 -170.5Q7536.4 -112.3 7499.5 -72Q7462.6 -31.8 7414.7 -11Q7366.8 9.8 7308.2 9.8Q7252.4 9.8 7213.5 -13.6Q7174.5 -36.9 7157.1 -82.4Q7139.6 -127.9 7147.6 -193.9Q7154.6 -249.2 7178 -297.7Q7201.3 -346.1 7238.2 -382.5Q7275 -418.8 7322.9 -439.4Q7370.7 -460 7426.4 -460Q7478.7 -460 7511.8 -441.3Q7545 -422.7 7560.2 -392.6Q7575.5 -362.5 7573.7 -328Q7573.3 -321.6 7576.1 -317.4Q7578.9 -313.2 7588.1 -311.7Q7591.9 -311.3 7593 -310.2Q7594 -309 7594.1 -307.5Q7594.2 -306.4 7593.1 -304.9Q7592.1 -303.5 7588.4 -302.5Q7579.1 -300.1 7549.9 -291.8Q7520.7 -283.4 7480.8 -271.5Q7440.9 -259.6 7398.1 -247.1Q7355.4 -234.6 7318.4 -223.6Q7281.5 -212.6 7258.6 -205.7Q7235.7 -198.8 7235.7 -198.8Z M7603.9 -334.5Q7602.5 -334.6 7602.6 -336.3Q7602.6 -338 7604.9 -342.2Q7625 -375.8 7653.4 -401.2Q7681.9 -426.7 7715.4 -441.1Q7749 -455.5 7783 -455.5Q7816.5 -455.5 7831.3 -441.4Q7846.1 -427.3 7846.1 -404.3Q7846.1 -381.6 7839.7 -358.3Q7833.3 -335 7823.7 -310Q7814.1 -285 7804.6 -257Q7795.1 -229 7788.5 -196.8L7782.1 -199.2Q7800.5 -260 7823.5 -307.5Q7846.6 -354.9 7873.2 -387.9Q7899.8 -420.9 7928.7 -438.2Q7957.7 -455.5 7988 -455.5Q8024.1 -455.5 8039.9 -427Q8055.7 -398.5 8049.4 -358.2Q8044.5 -327.2 8031.5 -306.3Q8018.6 -285.3 7999.8 -274.5Q7981 -263.7 7958.2 -263.7Q7933.8 -263.7 7918.8 -275.5Q7903.8 -287.3 7903.8 -312Q7903.8 -324 7906.4 -335.5Q7909.1 -346.9 7909.1 -356.6Q7909.1 -366.1 7905.9 -371Q7902.7 -375.9 7895.5 -375.9Q7883 -375.9 7865.8 -356.1Q7848.7 -336.3 7830.5 -297.7Q7812.2 -259 7796.3 -202Q7785.6 -164.1 7778.6 -136.3Q7771.5 -108.6 7771.5 -93Q7771.5 -78.5 7779.5 -70.7Q7787.5 -62.9 7795.5 -58.3Q7803.5 -53.7 7803.5 -47.9Q7803.5 -39.3 7781.3 -25.4Q7759.1 -11.6 7722.4 -0.9Q7685.8 9.8 7643.1 9.8Q7617.6 9.8 7605.6 0.5Q7593.7 -8.7 7592.5 -25.3Q7591.4 -42 7597.7 -64.7L7673.5 -323.5Q7683.1 -356 7681.6 -369.3Q7680.2 -382.6 7669.4 -382.6Q7659.8 -382.6 7647.2 -374Q7634.6 -365.4 7612.5 -340.1Q7609.7 -336.8 7607.8 -335.7Q7605.8 -334.5 7603.9 -334.5Z", "x0": 81.1, "y0": -821.5, "w": 7972.1, "h": 1073.0}, "mono": {"d": "M-18 -3.5Q-18 -5.5 -16.5 -6.7Q-15 -7.9 -11.5 -8.4L28.7 -13.8Q35.7 -14.8 40.2 -17.8Q44.7 -20.8 47.6 -26.1Q50.4 -31.4 52.1 -38.2Q56.9 -55.6 67.6 -95.1Q78.3 -134.6 92.8 -188.1Q107.3 -241.6 123.6 -301.6Q139.9 -361.7 155.8 -420.8Q171.6 -479.9 185.3 -530.5Q198.9 -581.1 208 -615.7Q217.1 -650.4 219.7 -660.7Q222.3 -673.1 218.8 -678.8Q215.3 -684.5 203.6 -686L165.2 -691.1Q160.9 -691.7 159.6 -692.9Q158.3 -694.1 158.3 -696.1Q158.3 -698 160 -699Q161.6 -700 165 -700H479.1Q545.7 -700 598.8 -678Q652 -655.9 686.6 -611.9Q721.1 -567.8 732.1 -501.8Q743.1 -435.8 725.2 -347.3Q709.6 -268.5 673.7 -204.7Q637.8 -140.8 583.2 -95.1Q528.7 -49.4 456.4 -24.7Q384.1 0 295.7 0H-12.1Q-15.1 0 -16.5 -0.8Q-18 -1.5 -18 -3.5Z M303.8 -11.3Q332.3 -11.3 362.3 -28.9Q392.3 -46.6 421.8 -86.3Q451.2 -126.1 478 -192.9Q504.8 -259.6 526.4 -357.4Q546.1 -445.9 550.5 -508.9Q554.8 -571.9 546.5 -611.8Q538.2 -651.6 519.3 -670.1Q500.4 -688.7 473.3 -688.7H459.8Q439.8 -688.7 423.8 -673.9Q407.8 -659.2 399 -627.5Q395 -613 386 -579.8Q377.1 -546.7 365 -501.1Q352.9 -455.6 339.5 -404.5Q326.1 -353.3 312.6 -302.2Q299.2 -251.1 287.6 -206.8Q276 -162.4 267.8 -130.7Q259.6 -99 256.5 -86.9Q247 -48.7 254.6 -30Q262.2 -11.3 288.2 -11.3Z M1314.7 -232.7Q1316.2 -232.1 1316.6 -229.6Q1317 -227.2 1314.6 -221Q1279 -137.7 1231.5 -86.8Q1184 -35.8 1127.5 -13Q1071 9.8 1007.6 9.8Q924.6 9.8 865.2 -29.6Q805.7 -69 781.3 -144.8Q756.9 -220.5 777.6 -329.1Q793.8 -414.4 831.9 -484.7Q870 -555 924.1 -605.7Q978.2 -656.5 1043.1 -684.1Q1107.9 -711.7 1177.1 -711.7Q1214.2 -711.7 1239.8 -701.7Q1265.5 -691.8 1282.3 -679Q1299 -666.2 1308.3 -656.2Q1317.5 -646.3 1320.9 -646.3Q1325.3 -646.3 1337.2 -655.8Q1349.2 -665.3 1363.5 -677.6Q1377.8 -689.9 1388.8 -699.4Q1399.8 -708.9 1402.2 -708.9Q1405.1 -708.9 1406.1 -706.5Q1407.1 -704.1 1406.6 -699.6L1387.8 -466.6Q1387.4 -461.7 1386.4 -459.6Q1385.4 -457.4 1383 -457.4Q1378.2 -457.3 1376.1 -465.7L1368.1 -493.7Q1337.7 -599.6 1299.4 -642.4Q1261.2 -685.2 1214.6 -685.2Q1179.5 -685.2 1146.3 -663.4Q1113.1 -641.7 1084.1 -599.9Q1055.1 -558.2 1032.2 -498Q1009.3 -437.9 994.4 -360.8Q972.3 -244.2 981.4 -176.8Q990.6 -109.5 1023.3 -80.8Q1056.1 -52.2 1103.1 -52.2Q1135.3 -52.2 1170.8 -68.4Q1206.3 -84.5 1241.2 -122.2Q1276.2 -160 1306.3 -225.4Q1308.8 -230.2 1310.8 -232Q1312.9 -233.7 1314.7 -232.7Z", "x0": -20.0, "y0": -713.7, "w": 1428.7, "h": 725.5}}


# Telefonda yapışık menüdeki işaret: favicon ve uygulama simgesiyle aynı bitişik DC (D mürekkep, C vurgu rengi)
MONO_DC = '<svg class="logo mono" viewBox="75.2 267.0 877.6 494.7" role="img" aria-label="The Daily Compiler"><defs><mask id="dc-k" maskUnits="userSpaceOnUse" x="-2048" y="-2048" width="4096" height="4096"><rect x="-2048" y="-2048" width="4096" height="4096" fill="#fff"/><path fill="#000" stroke="#000" stroke-width="44" stroke-linejoin="round"  transform="translate(472.837 747.000) scale(0.68571)" d="M596.2 -232.7Q597.7 -232.1 598.1 -229.6Q598.5 -227.2 596.1 -221Q560.5 -137.7 513 -86.8Q465.5 -35.8 409 -13Q352.5 9.8 289.1 9.8Q206.1 9.8 146.7 -29.6Q87.2 -69 62.8 -144.8Q38.4 -220.5 59.1 -329.1Q75.3 -414.4 113.4 -484.7Q151.5 -555 205.6 -605.7Q259.7 -656.5 324.6 -684.1Q389.4 -711.7 458.6 -711.7Q495.7 -711.7 521.3 -701.7Q547 -691.8 563.8 -679Q580.5 -666.2 589.8 -656.2Q599 -646.3 602.4 -646.3Q606.8 -646.3 618.7 -655.8Q630.7 -665.3 645 -677.6Q659.3 -689.9 670.3 -699.4Q681.3 -708.9 683.7 -708.9Q686.6 -708.9 687.6 -706.5Q688.6 -704.1 688.1 -699.6L669.3 -466.6Q668.9 -461.7 667.9 -459.6Q666.9 -457.4 664.5 -457.4Q659.7 -457.3 657.6 -465.7L649.6 -493.7Q619.2 -599.6 580.9 -642.4Q542.7 -685.2 496.1 -685.2Q461 -685.2 427.8 -663.4Q394.6 -641.7 365.6 -599.9Q336.6 -558.2 313.7 -498Q290.8 -437.9 275.9 -360.8Q253.8 -244.2 262.9 -176.8Q272.1 -109.5 304.8 -80.8Q337.6 -52.2 384.6 -52.2Q416.8 -52.2 452.3 -68.4Q487.8 -84.5 522.7 -122.2Q557.7 -160 587.8 -225.4Q590.3 -230.2 592.3 -232Q594.4 -233.7 596.2 -232.7Z"/></mask></defs><g mask="url(#dc-k)"><path class="dc-d"  transform="translate(79.570 747.000) scale(0.68571)" d="M-18 -3.5Q-18 -5.5 -16.5 -6.7Q-15 -7.9 -11.5 -8.4L28.7 -13.8Q35.7 -14.8 40.2 -17.8Q44.7 -20.8 47.6 -26.1Q50.4 -31.4 52.1 -38.2Q56.9 -55.6 67.6 -95.1Q78.3 -134.6 92.8 -188.1Q107.3 -241.6 123.6 -301.6Q139.9 -361.7 155.8 -420.8Q171.6 -479.9 185.3 -530.5Q198.9 -581.1 208 -615.7Q217.1 -650.4 219.7 -660.7Q222.3 -673.1 218.8 -678.8Q215.3 -684.5 203.6 -686L165.2 -691.1Q160.9 -691.7 159.6 -692.9Q158.3 -694.1 158.3 -696.1Q158.3 -698 160 -699Q161.6 -700 165 -700H479.1Q545.7 -700 598.8 -678Q652 -655.9 686.6 -611.9Q721.1 -567.8 732.1 -501.8Q743.1 -435.8 725.2 -347.3Q709.6 -268.5 673.7 -204.7Q637.8 -140.8 583.2 -95.1Q528.7 -49.4 456.4 -24.7Q384.1 0 295.7 0H-12.1Q-15.1 0 -16.5 -0.8Q-18 -1.5 -18 -3.5ZM303.8 -11.3Q332.3 -11.3 362.3 -28.9Q392.3 -46.6 421.8 -86.3Q451.2 -126.1 478 -192.9Q504.8 -259.6 526.4 -357.4Q546.1 -445.9 550.5 -508.9Q554.8 -571.9 546.5 -611.8Q538.2 -651.6 519.3 -670.1Q500.4 -688.7 473.3 -688.7H459.8Q439.8 -688.7 423.8 -673.9Q407.8 -659.2 399 -627.5Q395 -613 386 -579.8Q377.1 -546.7 365 -501.1Q352.9 -455.6 339.5 -404.5Q326.1 -353.3 312.6 -302.2Q299.2 -251.1 287.6 -206.8Q276 -162.4 267.8 -130.7Q259.6 -99 256.5 -86.9Q247 -48.7 254.6 -30Q262.2 -11.3 288.2 -11.3Z"/></g><path class="dc-c"  transform="translate(472.837 747.000) scale(0.68571)" d="M596.2 -232.7Q597.7 -232.1 598.1 -229.6Q598.5 -227.2 596.1 -221Q560.5 -137.7 513 -86.8Q465.5 -35.8 409 -13Q352.5 9.8 289.1 9.8Q206.1 9.8 146.7 -29.6Q87.2 -69 62.8 -144.8Q38.4 -220.5 59.1 -329.1Q75.3 -414.4 113.4 -484.7Q151.5 -555 205.6 -605.7Q259.7 -656.5 324.6 -684.1Q389.4 -711.7 458.6 -711.7Q495.7 -711.7 521.3 -701.7Q547 -691.8 563.8 -679Q580.5 -666.2 589.8 -656.2Q599 -646.3 602.4 -646.3Q606.8 -646.3 618.7 -655.8Q630.7 -665.3 645 -677.6Q659.3 -689.9 670.3 -699.4Q681.3 -708.9 683.7 -708.9Q686.6 -708.9 687.6 -706.5Q688.6 -704.1 688.1 -699.6L669.3 -466.6Q668.9 -461.7 667.9 -459.6Q666.9 -457.4 664.5 -457.4Q659.7 -457.3 657.6 -465.7L649.6 -493.7Q619.2 -599.6 580.9 -642.4Q542.7 -685.2 496.1 -685.2Q461 -685.2 427.8 -663.4Q394.6 -641.7 365.6 -599.9Q336.6 -558.2 313.7 -498Q290.8 -437.9 275.9 -360.8Q253.8 -244.2 262.9 -176.8Q272.1 -109.5 304.8 -80.8Q337.6 -52.2 384.6 -52.2Q416.8 -52.2 452.3 -68.4Q487.8 -84.5 522.7 -122.2Q557.7 -160 587.8 -225.4Q590.3 -230.2 592.3 -232Q594.4 -233.7 596.2 -232.7Z"/></svg>'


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
    head = (f'<header class="mast">{left}<h1><a href="{esc(ctx.href("index.html"))}">{logo("full")}</a></h1>'
            f'<div class="tag"><span class="tag-t"><b>{esc(TAGLINE_B)}</b>{esc(TAGLINE)}</span>{btn}</div></header>')
    if cur:
        return head
    # Sayı dışı sayfalar (Arşiv, Hakkında, Benchmark): sayı sayfasındaki kadran satırıyla aynı bileşen;
    # solda bugünkü sayıya dönüş, sağda Arşiv ve tema
    arsiv = "" if title.startswith("Arşiv") else f'<a href="{esc(ctx.href("arsiv.html"))}">{esc(caps("Arşiv"))}</a><span class="sep">·</span>'
    return (head + f'<nav class="dial dial-page" aria-label="Sayfalar arasında gezinme">'
            f'<span class="dial-meta dial-l"><a class="dial-back" href="{esc(ctx.href("index.html"))}">{CHEV_L}{esc(caps("Bugünkü sayı"))}</a></span>'
            f'<span class="dial-meta dial-r">{arsiv}{THEME_BTN}</span></nav>')


def footer(ctx):
    """Altbilgi: solda küçük yazı logosu (ana sayfaya gider), sağda sabit bağlantılar (yayın ritmi başlıkta yazıyor)."""
    links = [("arsiv.html", "Arşiv")] + ([("benchmark.html", "Benchmark")] if ctx.models else []) + [("feed.xml", "RSS"), ("hakkinda.html", "Hakkında")]
    nav = " · ".join(f'<a href="{esc(ctx.href(h))}">{t}</a>' for h, t in links)
    return (f'<footer><a class="ft-logo" href="{esc(ctx.href("index.html"))}">{logo("full")}</a>'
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
            f'<p class="nf-go"><a href="{esc(ctx.href("index.html"))}">{esc(caps("Bugünkü sayı"))}</a>'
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
<link rel="icon" href="{esc(ctx.href('favicon.ico'))}" sizes="32x32">
<link rel="icon" href="{esc(ctx.href('assets/favicon.svg'))}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{esc(ctx.href('assets/apple-touch-icon.png'))}">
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
<p>Her sayı otomatik olarak, bir yapay zekâ modeli tarafından hazırlanır. Model son 24–48 saatin haberlerini tarar (Pazartesi sayılarında hafta sonunu da kapsar), asıl kaynakları okur ve haberleri kendi cümleleriyle özetler. Yayından önce üç ayrı yapay zekâ editörü taslağı inceler. Doğruluk editörü kaynak linklerini yeniden açar; doğrulanamayan bilgi çıkarılır ya da etiketlenir. Okur editörü seçimi, dili ve terimleri, tasarım editörü sayfanın telefon, tablet ve masaüstündeki görünümünü denetler. Sayı, bu düzeltmelerden sonra yayımlanır.</p>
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


# Sekme ikonu: logodaki eğik "D". Koyu temada renkler tersine döner.
# favicon.ico ve assets/apple-touch-icon.png aynı çizimin sabit kopyalarıdır.
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><style>.bg{fill:#EEF0EC}.ko{stroke:#EEF0EC}.fg{fill:#18222B}.ac{fill:#0F5E63}@media (prefers-color-scheme:dark){.bg{fill:#151B20}.ko{stroke:#151B20}.fg{fill:#E6E9E4}.ac{fill:#5FB3B3}}</style><rect class="bg" width="16" height="16" rx="3"/><defs><mask id="ksmall" maskUnits="userSpaceOnUse" x="-2048" y="-2048" width="4096" height="4096"><rect x="-2048" y="-2048" width="4096" height="4096" fill="#fff"/><path fill="#000" stroke="#000" stroke-width="0.0" stroke-linejoin="round"  transform="translate(7.575 12.000) scale(0.01229)" d="M621.5 -239.5Q633.5 -235 638.2 -219.2Q643 -203.5 625 -172.5Q598.5 -114 553 -72.5Q507.5 -31 448.2 -9Q389 13 320.5 13Q228.5 13 161 -27.8Q93.5 -68.5 64.5 -148Q35.5 -227.5 58.5 -343.5Q75 -426.5 113.5 -494.5Q152 -562.5 206.8 -611.8Q261.5 -661 327 -687.5Q392.5 -714 462.5 -714Q495.5 -714 518.5 -707.5Q541.5 -701 557 -692.2Q572.5 -683.5 583.5 -677Q594.5 -670.5 604 -670.5Q613.5 -670.5 623.8 -677Q634 -683.5 644.2 -691.8Q654.5 -700 665 -706.5Q675.5 -713 686 -713Q702 -713 712 -703.8Q722 -694.5 721.5 -678L712 -480.5Q711.5 -462 700.2 -453.5Q689 -445 673 -445Q641.5 -445 630 -479.5L621.5 -508.5Q603 -577.5 573.5 -606.2Q544 -635 501 -635Q470.5 -635 441.5 -617.8Q412.5 -600.5 387.5 -567Q362.5 -533.5 342.5 -484.5Q322.5 -435.5 309.5 -372.5Q288.5 -271 297 -211.8Q305.5 -152.5 334.8 -127.2Q364 -102 405 -102Q431 -102 457.2 -113.2Q483.5 -124.5 509.5 -148.8Q535.5 -173 559.5 -211Q579 -230.5 593.2 -237.8Q607.5 -245 621.5 -239.5Z"/></mask></defs><g mask="url(#ksmall)"><path class="fg"  transform="translate(-0.701 12.000) scale(0.01229)" d="M5 -32.5Q5 -45 13 -55.2Q21 -65.5 33.5 -70.5L56 -77.5Q64 -80.5 69.2 -86.5Q74.5 -92.5 79.5 -105.8Q84.5 -119 92 -143.5Q98 -165 107 -197.5Q116 -230 126.2 -269Q136.5 -308 147 -349.2Q157.5 -390.5 167.8 -430Q178 -469.5 186.2 -502.8Q194.5 -536 200.2 -559.5Q206 -583 208 -591.5Q211.5 -605.5 208.5 -613Q205.5 -620.5 195.5 -624L174.5 -631.5Q164 -636.5 158 -643.5Q152 -650.5 152 -661.5Q152 -679 164 -689.5Q176 -700 198.5 -700H494Q574.5 -700 637.2 -675.2Q700 -650.5 740.5 -603.5Q781 -556.5 795.2 -489.8Q809.5 -423 792 -338.5Q775 -255.5 734.8 -192Q694.5 -128.5 636.8 -86Q579 -43.5 509 -21.8Q439 0 361.5 0H44.5Q21 0 13 -9.2Q5 -18.5 5 -32.5ZM371.5 -73Q396.5 -73 422 -87Q447.5 -101 471.5 -132.5Q495.5 -164 516.8 -215.2Q538 -266.5 554.5 -341.5Q572 -417.5 573.8 -471.8Q575.5 -526 565.2 -560.5Q555 -595 536.8 -611.5Q518.5 -628 495.5 -628H488Q465 -628 448.8 -612Q432.5 -596 420 -557.5Q416.5 -547 410 -523.8Q403.5 -500.5 395 -469Q386.5 -437.5 376.8 -401.5Q367 -365.5 357.5 -328.5Q348 -291.5 339.5 -257.5Q331 -223.5 324.8 -196.2Q318.5 -169 315.5 -152.5Q308 -111.5 319 -92.2Q330 -73 358.5 -73Z"/></g><path class="ac"  transform="translate(7.575 12.000) scale(0.01229)" d="M621.5 -239.5Q633.5 -235 638.2 -219.2Q643 -203.5 625 -172.5Q598.5 -114 553 -72.5Q507.5 -31 448.2 -9Q389 13 320.5 13Q228.5 13 161 -27.8Q93.5 -68.5 64.5 -148Q35.5 -227.5 58.5 -343.5Q75 -426.5 113.5 -494.5Q152 -562.5 206.8 -611.8Q261.5 -661 327 -687.5Q392.5 -714 462.5 -714Q495.5 -714 518.5 -707.5Q541.5 -701 557 -692.2Q572.5 -683.5 583.5 -677Q594.5 -670.5 604 -670.5Q613.5 -670.5 623.8 -677Q634 -683.5 644.2 -691.8Q654.5 -700 665 -706.5Q675.5 -713 686 -713Q702 -713 712 -703.8Q722 -694.5 721.5 -678L712 -480.5Q711.5 -462 700.2 -453.5Q689 -445 673 -445Q641.5 -445 630 -479.5L621.5 -508.5Q603 -577.5 573.5 -606.2Q544 -635 501 -635Q470.5 -635 441.5 -617.8Q412.5 -600.5 387.5 -567Q362.5 -533.5 342.5 -484.5Q322.5 -435.5 309.5 -372.5Q288.5 -271 297 -211.8Q305.5 -152.5 334.8 -127.2Q364 -102 405 -102Q431 -102 457.2 -113.2Q483.5 -124.5 509.5 -148.8Q535.5 -173 559.5 -211Q579 -230.5 593.2 -237.8Q607.5 -245 621.5 -239.5Z"/></svg>"""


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
