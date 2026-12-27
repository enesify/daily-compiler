# Terim sözlüğü

Okuyucu Türk yazılımcı. Ölçüt, terimin sözlük karşılığı değil, bir yazılım ekibinin toplantıda, PR yorumunda ya da Slack'te kullandığı kelimedir. Bir kavram sayı boyunca tek terimle yazılır. Sözlükte olmayan bir terimde de aynı ölçüt geçerlidir: Türkçesi yerleşik değilse İngilizce kalır, karşılık uydurulmaz.

Türkçe ek İngilizce terime kesme işaretiyle gelir: secret'lar, branch'te, endpoint'i, event adları.

Şirket, ürün, özellik, plan, rol ve ayar adları kaynaktaki gibi yazılır, çevrilmez: 1Password'de Vault, GitHub'da Organization ve Member, Cloudflare'de Search for Agents ve Bot Management; GitHub'da custom repository roles, private vulnerability reporting, larger runners, Dependabot alerts. Gerekirse ilk geçtiği yerde parantez içinde kısaca açıklanır.

## İngilizce kalır

secret, token, runtime, event, branch, merge, pull request, commit, workflow, pipeline, shell, reverse proxy, thinking (süre ve seviye), endpoint, backend, frontend, control plane, data plane, framework, adapter, plugin, extension (ürün adı olarak: Copilot Extensions, VS Code extension), hook, skill, harness, sandbox, breaking change, deprecated, release candidate, heap dump, thread dump, allocation, garbage collector (GC), transcript (agent ya da sohbet dökümü), log, loglama, trace, rollout, checkpoint, alignment, speech-to-speech, read-your-writes, fine-tuning, inference, context window, prompt, benchmark, trust store, keystore, container, cluster (altyapıda), load balancer, rate limit, feature flag, stealth (şirket için), redaksiyon (redaction), handshake, header (HTTP ve protokol başlığı), script, stateless, stateful, full precision, judge (LLM judge, judge model), CTF (capture the flag), distillation, chunking (chunk'lara ayırmak), embedding, vault (parola yöneticisinde), sampling, warm-up, recursive self-improvement, medyan, reasoning (reasoning seviyesi, reasoning metni), pretraining, registry, code golf, computer use, zero-day, frontier model, base model, flag (komut satırı, JVM), polling, backtracking, slow path, foreign key, window function, seat, recipe (eğitim), compute, prefill, baseline, bounding box, parser, parse, instance (bulut), string, tag manager, cookie banner, issue (GitHub), allowlist, blocklist, mirror, seed (yatırım turu), CMEK, rotate (secret), non-deterministic, managed settings (ürün ayarı adı), admin (yalnızca ürünlerdeki rol adı: “GitHub'ın admin rolü”), preview (public preview), credential, command injection, production (prod; “production ortamı”), time horizon (METR'in ölçüsü; ilk geçtiği yerde kısaca açıklanır), lockfile, substring, binding (dil binding'i), agent, race condition, gateway, serialization, deserialization, human-in-the-loop, best-effort, snapshot, post-quantum (PQC), KV cache, attention, Zero Data Retention (ZDR), repo, build, fragment, honeypot, postmortem, safety case (ilk geçtiği yerde “güvenlik gerekçesi” diye açıklanır), coverage ölçütlerinin adı (branch coverage, statement coverage, action coverage), subagent, deep research (ürün özelliği), research preview, DoS.

## Türkçesi yerleşik, Türkçe yazılır

açık (vulnerability), yama, istismar, aktif istismar, uzaktan kod çalıştırma, kimlik doğrulama, yetki, arka kapı, tedarik zinciri, bellek sızıntısı, bellek (agent belleği dahil), önbellek, bağımlılık, sürüm, güncelleme, yükseltme, ortam değişkeni, alt sorgu, sorgu, sunucu, istemci, dosya, dizin, depolama, veri merkezi, yapılandırma, kök neden analizi, sınıflandırıcı, yönetici (genel anlamda; admin), hızlandırıcı (accelerator), oltalama (phishing), çerez (cookie; “cookie banner” hariç), genel kullanıma açılmak (GA; metinde kısaltma yazılmaz), parametre, ağırlıklar (model), eğitim (model), bağlam, araç, oturum, izin, kural, araç çağrısı (tool call), girdi ve çıktı token'ı (input/output; fiyatta da “girdi / çıktı”), AI kredisi (GitHub AI Credits), olay (incident: durum sayfasındaki olay ve güvenlik olayı), olay müdahalesi (incident response), ön baskı (preprint), tıklamasız (zero-click), imaj (container image'ı; ürün, API ve paket adları hariç), test kapsamı (coverage; ölçüt adları hariç), organizasyon ve üye (genel anlamda; ürünün rol ve ayar adı kaynaktaki gibi kalır: “Organization owner”), bakımcı (maintainer; ürün rol adı olarak GitHub'ın Maintainer rolü kaynaktaki gibi), karar modeli (decision model), zekâ endeksi (Artificial Analysis Intelligence Index; Benchmark sayfasıyla aynı ad, kaynak etiketinde özgün ad kalır), değerlendirme (eval; metinde “eval” yazılmaz, kod ve komut hariç), gözlemlenebilirlik (observability).

## Yasak çeviriler

Sol sütundaki kalıp `tools/kontrol.py` tarafından uyarı olarak yakalanır. Bağlam gerçekten başka bir anlam taşıyorsa (“o anı” gibi) uyarı yok sayılabilir.

| Kalıp | Yerine |
|---|---|
| `\bsır(lar|rı|ları|ların|rını|ra|lara)?\b` | secret |
| `\bçalışma zamanı(nı|nın|na|nda)?\b` | runtime |
| `\bolay ad(ı|ları)\b` | event adı |
| `\bdal(da|dan|ı|ın|lar|larda|lara|ları|ında|larında)\b` | branch |
| `\bbirleştirme(si|leri|ler)\b` | merge (pull request için) |
| `\biş akış\w*` | workflow |
| `\buç nokta(sı|lar|ları|sının)?\b` | endpoint |
| `\barka uç(u|lar)?\b` | backend |
| `\bkontrol düzlem(i|ini)\b` | control plane |
| `\bçatı(sı|lar)?\b` | framework |
| `\buyarlayıcı(sı|lar)?\b` | adapter |
| `\bkırıcı değişiklik(ler)?\b` | breaking change |
| `\bkullanımdan düşürül\w*` | deprecated (deprecate edilen) |
| `\b(heap|thread) döküm\w*` | heap dump, thread dump |
| `\bayırma(sı|lar)?\b` | allocation |
| `\bkayıt (tutma|kodu|düzeni)\b` | loglama, log kodu |
| `\bhizal(a|ıyor|an)\w*` | alignment |
| `\bkarart\w*` | redaksiyon (redaction) |
| `\banı(lar|ları|ların|ya|yı|sı|nın)?\b` | bellek kaydı (agent belleğinde) |
| `\bemekli\w*` | arşive kaldırılan (Apache Attic), desteği sona eren |
| `\bgizlilikten çık\w*` | stealth moddan çıkan |
| `\bistem(ler|i|leri)?\b` | prompt |
| `\bince ayar\w*` | fine-tuning |
| `\bçıkarım (maliyet|hız|sunucu)\w*` | inference maliyeti, hızı, sunucusu |
| `\bel sıkışma\w*` | handshake |
| `\bbetik\w*|\bbetiğ\w*` | script |
| `\bdurumsuz\b` | stateless |
| `\btam hassasiyet\w*` | full precision |
| `\bhakem(i|den|lendi|le)?\b|\bhakem model\w*` | judge, judge model |
| `\bbayrak yakala\w*` | CTF (capture the flag) |
| `\bdamıt\w*` | distillation |
| `\bparçalama hatt\w*|\bparçalayıp\b` | chunking, chunk'lara ayırıp |
| `\bortanca\w*` | medyan |
| `\bısınma koşu\w*` | warm-up koşusu |
| `\bözyinelemeli kendini geliştir\w*` | recursive self-improvement |
| `\bakıl yürüt\w*` | reasoning |
| `\bön eğitim\w*` | pretraining |
| `\bbeceri(ler|leri|si)?\b` | skill |
| `\bkayıt defter\w*` | registry |
| `\beklenti\w*` | plugin ya da extension |
| `\bkod golf\w*` | code golf |
| `\bön kimlik\w*` | kimlik doğrulamasız (pre-auth) |
| `\börnekl(iyor|eyip|eyen|enen|enir)\w*` | nesnesini oluşturmak (instantiate) |
| `\bbilgisayar kullan(ım|ma)\w*` | computer use |
| `\bizleme hatt\w*` | pipeline (izleme pipeline'ı) |
| `\bters proxy\w*` | reverse proxy |
| `\bdüşünme süre\w*` | thinking süresi |
| `\bkabu(k|ğu|ğunu|ğa|kta)\b` | shell |
| `\bsıfırıncı gün\w*` | zero-day |
| `\böncü model\w*` | frontier model |
| `\b(temel|taban) model\w*` | base model |
| `\bbayra(k|ğı|ğın|ğını|kları|ğıyla)\b` | flag |
| `\byoklama(dan|sı|yı)?\b` | polling |
| `\bgeri izleme\w*` | backtracking |
| `\byavaş yol(a|u|da|dan)\b` | slow path |
| `\byabancı anahtar\w*` | foreign key |
| `\bpencere fonksiyon\w*` | window function |
| `\bkendi yazdığını okuma\w*` | read-your-writes |
| `\bbellek görüntü\w*` | heap dump, memory snapshot |
| `\bgörüntü kule\w*` | vision tower |
| `\bkoltu(k|ğu|ğunu|kları)\b` | seat |
| `\bwarmup\b` | warm-up |
| `\bcache zehirle\w*` | önbellek zehirlemesi |
| `\bdosya(sı|sının)? başlığ\w*` | header |
| `\b(açık|eğitim) [Tt]arif\w*|\b[Tt]arif(i|in|ini)\b` | recipe |
| `\b(eğitim|deney) hesa[pb]\w*|\bfazladan hesaplama\w*|\bbilgi işlem müşteri\w*` | compute |
| `\bprompt işleme\w*` | prefill |
| `\b(secret|anahtar)\w*'?\w*\s+döndür\w*` | rotate etmek, yenilemek |
| `\btohum (yatırım|tur)\w*` | seed turu |
| `\b[Bb]ot yönetim\w*` | Bot Management |
| `\bmüşteri yönetimli şifreleme\w*` | CMEK |
| `\bkonu durumu\w*|\bkonunun abonel\w*` | issue |
| `\bayrıştır(ıcı|ma)\w*|\bçözümlerken\b` | parser, parse etmek |
| `\btool[- ]call\w*` | araç çağrısı |
| `\bizin listesi\w*|\bengelleme listesi\w*` | allowlist, blocklist |
| `\bayna(sı|ları|sını)\b` | mirror |
| `\bbelirsiz (adım|çıktı|davranış)\w*` | deterministik olmayan |
| `\bkonum kutu\w*` | bounding box |
| `\b\w+\.\w+ örneğ\w*` | instance |
| `\bdizge\w*` | string |
| `\betiket yönetici\w*` | tag manager |
| `\bçerez banner\w*` | cookie banner |
| `\bönceden eğitil\w*` | pretraining, pretrained |
| `\bayrılan alanın dışı\w*` | out-of-bounds write (sınır dışı yazma) |
| `\b[Üü]retim(de|den|e)\b|\b[Üü]retim (verisi|trafiği|girdi\w*|ortam\w*|için)` | production (production'da, production verisi) |
| `\b[Gg]enel erişim\w*` | genel kullanıma açıldı |
| `\bGA\b` | genel kullanıma açıldı |
| `\b[Cc]ookie(?! banner)\w*` | çerez |
| `\b[Gg]iriş (ve çıkış )?token\w*|\b[Gg]iriş / çıkış\b` | girdi token'ı, girdi / çıktı |
| `\bizin atlama\w*` | bypass permissions modu (ayar adı çevrilmez) |
| `\bgenel sürüm\w*` | genel kullanıma açılma |
| `\b[Kk]ilit dosya\w*` | lockfile |
| `\balt string\w*` | substring |
| `\bAI credit\w*` | AI kredisi |
| `\bmonitör(ler|lere|leri)\b` | monitor'ler (izleme sistemleri) |
| `\byarış durum\w*` | race condition |
| `\bserileştir\w*` | serialization |
| `\bağ geçid\w*` | gateway |
| `\bsıfır veri saklama\w*` | Zero Data Retention (ZDR) |
| `\bdüşünme seviye\w*` | reasoning seviyesi (ürünün ayar adıysa kaynaktaki gibi: thinking level) |
| `\binsan(ın)? döngü\w*` | human-in-the-loop |
| `\ben iyi çaba\w*` | best-effort |
| `\banlık görüntü\w*` | snapshot |
| `\bkuantuma dayanıklı\w*` | post-quantum |
| `\b[Aa]jan(lar\w*)?\b` | agent |
| `\b[Öö]nizleme\w*` | preview |
| `\b[Kk]imlik bilgi\w*` | credential |
| `\b[Kk]omut enjeksiyon\w*` | command injection |
| `\b[Pp]hishing\w*` | oltalama |
| `\bfragman\w*` | fragment |
| `\btuzak sistem\w*` | honeypot |
| `\befor\w*` | effort |
| `\bdepo(su|suna|sunu|sundaki|daki|yu)\b` | repo |
| `\buzantı(lar|ları|ların|larını|larının)\b` | extension (ör. Quarkus extension'ları) |
| `\b(android|ios|windows|linux|macos|nightly) yapı(sı|ları|larını)\b` | build |
| `\bolay kayd\w*` | log (olay kaydı değil) |
| `\brepo yönetici\w*` | admin rolü (GitHub'daki adıyla) |
| `\b[Yy]önetilen ayar\w*` | managed settings |
| `\b[Aa]ccelerator\w*` | hızlandırıcı |
| `\b[Dd]erin araştırma\w*` | deep research (ChatGPT ve Gemini özelliği) |
| `\b[Aa]lt agent\w*` | subagent |
| `\b[Hh]izmet dışı bırak\w*` | DoS |
| `\b[Aa]raştırma preview\w*` | research preview |
| `\b[Ii]ncident response\w*` | olay müdahalesi |
| `\b[Pp]reprint\w*` | ön baskı |
| `\b[Zz]ero-click\w*|\b[Ss]ıfır tıkla\w*` | tıklamasız |
| `(?<![\w:.\-])image['’]\w+` | imaj (container image'ı) |
| `(?<!branch )(?<!statement )(?<!action )\b[Cc]overage\b` | test kapsamı |
