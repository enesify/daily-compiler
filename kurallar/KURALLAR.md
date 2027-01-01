# The Daily Compiler · yayın kuralları

Bu dosya gazetenin yazım ve seçim kurallarıdır. Yazar da editör de buna göre çalışır; yazar bu dosyayı değiştirmez.

Kurallar çatıştığında öncelik sırası: **doğruluk**, **okuyucu için önem**, **dil**, **biçim**. Ölçülebilir kurallar 7. bölümdedir.

## 1. Okuyucu

Okuyucu, farklı dillerde, alanlarda (backend, frontend, mobil, veri, altyapı, gömülü) ve ölçekte yazılım geliştiren deneyimli yazılımcılar ve teknik liderlerdir. Ortak noktaları, yapay zekâyı ve agent'ları işlerinde giderek daha çok kullanmaları ve teknik kararlar vermeleridir.

Öncelik sırası: (1) yapay zekâ ve yazılım geliştirme: modeller, AI destekli geliştirme araçları, agent'lar, geliştirme pratikleri; (2) okurun kullandığı dil, framework ve araçlardaki önemli değişiklikler; (3) güvenlik, kendi bölümünde; (4) sektör ve altyapı. Bir haberin önemi, kaç okuru ve ne kadar derinden etkilediğiyle ölçülür. Tek bir dile ya da framework'e özgü bir haber, o ekosistemi kullananlar için önemliyse kendi bölümünde yer alır, ama sayının geneline yön vermez; Java & Spring bölümü her sayıda yer alır ama gazetenin merceği değildir.

Gazete herkese açıktır. Metinde belirli bir kişiye, şirkete ya da ekibe hitap etme. Okuyucuya her haberde şu soruların cevabını ver: ne değişti, beni etkiliyor mu, ne yapmalıyım ve ne zamana kadar.

## 2. Kaynak ve doğruluk (en önemli kurallar)

- **Kaynakta yazmayan yazılmaz.** Haber metninde (başlık, deck, paragraflar, Takvim, Acil önlemler, stat, grafik, kısa haberler, repolar) kaynağında açıkça yazmayan hiçbir ayrıntı, yöntem, sayı ya da nitelendirme olmaz. “Mantıklı” diye ekleme; emin değilsen yazma. İstisnalar: kısa jargon açıklamaları (genel bilinen tanım) ve editoryal alanlar (Editörün önerileri, why). Editoryal alanlar da yeni olgu getirmez.
- **Asıl kaynak.** Her haberde en az bir gerçek link; uydurma link yok. Asıl kaynağı ver: resmi duyuru, advisory, makale, sürüm notu, birincil haber. Toplayıcı siteler (aiweekly.co gibi) yalnızca haberi bulmak içindir; forum ve SEO sitelerini daha iyisi varken kullanma. Haber başına en fazla 4 kaynak: önce birincil, sonra en güçlü bağımsız. Asıl kaynağa ulaşamadıysan haberi atla ya da “İddia” etiketiyle Kısa Kısa'ya yaz.
- **Etiketler.** Tek kaynaklı ve doğrulanmamış iddia: kicker “İddia · Konu”; başlık kesin olgu gibi yazılmaz, kaynağa atfedilir (“Sentra: Qubole üzerinden müşteri AWS hesaplarına girildi”). Bir şirketin yalnızca kendisi hakkındaki ölçüm ve beyanı (kendi benchmark'ı, kendi tasarrufu, kendi vaka çalışması): kicker “Şirket beyanı · Konu”; başlıktaki ölçüm şirkete atfedilir.
- **Bağımsız kaynakta şartlar.** Manşet ya da büyük haber olacak bir ürün duyurusunda, hangi şirketten olursa olsun, en az bir bağımsız kaynakta şartları, sınırları ve eleştirileri ara (lisans, veri ve telemetri, fiyat); duyuruyu yalnızca aktaran yazı bağımsız sayılmaz. Bulduğun önemli şart habere girer. Büyük haber (`big: true`) en az iki dış kaynağa dayanır; iç atıflar (`#…`) kaynak sayılmaz.
- **Rakamlar.** Rakamları kaynakta yazdığı gibi ver. Türetilmiş bir rakamı (yüzde fark, oran, “kat”) kendin hesaplıyorsan girdileri kaynaktan al, hesabı iki kez yap, yuvarlarken “yaklaşık” de; kaynağın hesabını kullanıyorsan ona atfet. Aynı rakam sayı boyunca ve önceki sayılarla tutarlı olmalı. Benchmark sayfasındaki (`data/modeller.json`) bir ölçümü haberde veriyorsan değer aynı olmalı; kaynak başka bir ayarın ya da sürümün sonucunu veriyorsa bunu yaz.
- **Eşit muamele.** Bu gazeteyi Anthropic'in Claude modeli yazıyor. Anthropic ve Claude haberlerine diğer şirketlerle aynı etiketleri, çekinceleri ve ölçütleri uygula; övgü sıfatı kullanma. Modelleri ya da ürünleri karşılaştırırken her birine aynı rakamı ver; hiçbirini (Claude dahil) rakamsız “en pahalısı”, “en iyisi” gibi bir ifadeyle geçme.
- **Çekince ve yorum.** Kaynağın kendi çekincesi (tekrar üretilemedi, tartışmalı) habere yazılır. Kendi yorumunu haber cümlesi gibi yazma; yorum yalnızca editoryal alanlarda olur. 15 kelimeyi aşan alıntı ve siyasi yorum yok.

## 3. Araştırma

- **Pencere:** son 24 saat, en fazla 48 saat (Pazartesi dahil her gün aynı). Pencere birincil kaynağın tarihiyle ölçülür (sürüm notu, etiket, duyuru), toplayıcıda ya da Hacker News'te görüldüğü günle değil; kaynakta tarih yoksa etiket, commit ya da arşiv kaydından bulunur, bulunamazsa haber alınmaz. Java okuma yazıları ve Takip haberleri bu sınırın dışındadır.
- **Arama:** her bölüm için ayrı arama; toplam 15-25 WebSearch (Pazartesi 30), en az üçte biri yapay zekâ için ve farklı açılardan (model, araştırma, benchmark, agent, düzenleme); Güvenlik için 2-3 arama yeter.
- **Okuma:** asıl kaynakları WebFetch ile oku. İki denemede açılmayan kaynağı bırak, aynı bilgiyi veren başka bir birincil kaynak ara; bot korumasını aşmaya çalışma.
- **Tekrar:** arşivde işlenmiş bir haberi yeni gelişme olmadan tekrar etme; yeni gelişmeyi yaz ve önceki habere iç atıf ver.
- **Arşiv:** özet yalnızca son 3 sayıyı gösterir. Bir konunun daha önce işlenip işlenmediğini `python3 tools/ara.py "<şirket ya da konu>"` ile bütün arşivde ara; çıktıdaki adres iç atıfta aynen kullanılır.
- **Açık uçlar:** özet çıktısı son sayılarda sonucu henüz belli olmayan konuları ve ileri tarihleri listeler. Tarihi pencereye düşenler için toplam en fazla 3 arama ayır. Birincil kaynakta yeni bir olgu (sonuç, yama durumu, istismar, yeni sürüm) varsa “Takip” etiketiyle Kısa Kısa'ya ya da ilgili bölüme yaz ve iç atıf ver; yoksa yazma. Takip haberi tekrar sayılmaz.
- **Takvim için** ayrı arama yapma: okuduğun kaynaklarda geçen ileri tarihleri ve özet çıktısındaki tarihleri değerlendir (6. bölüm).

## 4. Bölümler

**Manşet.** Günün en önemli ve en çok eylem gerektiren yapay zekâ ya da yazılım geliştirme gelişmesi: model sürümleri, AI kodlama araçları ve agent harness'larında önemli değişiklikler, ekiplerin AI kullanımını etkileyen araştırma ve benchmark'lar, fiyat, limit ve politika değişiklikleri. Manşete değer bir gelişme yoksa bu alandaki en güçlü haberi manşet yap; abartma.

- Güvenlik haberleri manşete çıkmaz. İstisna: ana konusu bir AI aracı ya da AI destekli geliştirme pratiği olan güvenlik haberi; ama güvenlik temalı manşet art arda iki sayıda olmaz.
- Aynı şirket ya da ürün ailesi (Gemini, GPT, Claude gibi) art arda iki sayıda manşet olmaz; o gün en güçlü haber yine o şirketinse bölümün büyük haberi yap. Önceki manşet özet çıktısında görünür.
- Başlık doğrulanabilir bir olguyla açılır (fiyat, sürüm, erişim, bağımsız ölçüm); şirketin kendi ölçümü başlığa girmez. En önemli pratik bilgi (fiyat, uyumluluk, son tarih, kimin etkilendiği) deck'te ya da ilk paragrafta olur.
- Bir iddiaya verilen yanıt, yalanlama ya da sosyal medya tartışması okurdan eylem beklemiyorsa manşet olmaz.
- Manşetin yanında Editörün önerileri kutusu olur (6. bölüm).

**Yapay Zekâ & LLM** (`ai`). Gazetenin ana bölümü: model sürümleri, benchmark'lar, araştırmalar, agent'lar ve agent altyapısı, açık modeller, AI düzenlemeleri ve politika değişiklikleri. Kriptografi, matematik ve donanım haberleri ancak ana konusu bir AI modeli ya da sistemiyse girer; değilse Kısa Kısa'ya ya da ilgili bölüme gider. Ölçüt: modeli çıkarınca haber ayakta kalıyorsa (AI'ın yalnızca gerekçe olduğu kriptografi geçişi) ana konu AI değildir; manşette de böyle. 6 haber çıkmazsa farklı açılardan en az 3 ek arama yap. Yine de azsa daha az yaz, dolgu koyma; ama 6'nın altında kalınan günü bulgu kaydında belgele (`aday` alanı, `kurallar/GOREV.md`).

**Şirketler & Altyapı** (`is`). Yatırımlar, birleşmeler, çipler, veri merkezleri. Bir yatırım ya da birleşme okura bir araç, altyapı ya da pazar kararı açısından bir şey söylemiyorsa Kısa Kısa'ya gider; 6-8 kolon almaz.

**Geliştirme & Araçlar** (`gelistirme`). AI kodlama araçları, agent harness'ları, CLI'lar, dil ve framework haberleri. Her sayıda bulunur; haberleri başka yere dağıtılıp boş bırakılmaz. Haber, geliştiricinin bir kararını (araç seçimi, sürüm yükseltme, workflow, maliyet) etkilemelidir; mağaza politikası, şirket kapanışı gibi bu bağı zayıf haberler Kısa Kısa'ya gider. Böyle haber yoksa Java & Spring'deki gibi en fazla 1 “Okuma · Konu” yazısı konur.

**Java & Spring** (`java`). Yalnızca JVM ekosistemi: JDK, Spring, Maven, Hibernate, Maven Central ve JVM bağımlılıklarını etkileyen tedarik zinciri haberleri. AI kütüphaneleri ancak Java/Kotlin API'si ise girer (LangChain4j ve Spring AI evet; Python LangChain Geliştirme & Araçlar'a gider). Önce şu kaynaklara bak; başka projeyi ancak bunlarda ipucu varsa ara:

- https://spring.io/blog, https://github.com/spring-projects/spring-boot/releases, https://github.com/spring-projects/spring-framework/releases
- https://feed.infoq.com/java/news/ (InfoQ Java ve Spring özetleri), https://inside.java/, https://foojay.io/today/
- https://openjdk.org/projects/jdk/, https://openjdk.org/jeps/0 (JEP durumları), https://jdk.java.net/ (erken erişim ve GA yapıları)
- https://www.openwall.com/lists/oss-security/ (Java/Apache güvenlik duyuruları)

Pencere içinde haber yoksa dolgu koyma: son 7 günde yayımlanmış, önceki sayılarda geçmemiş en fazla 1 pratik yazıyı “Okuma · Konu” kicker'ıyla koy. Bölümde başka haber yoksa yazı tek başına `size: 12` (tam genişlik, iki sütun, 140-240 kelime) olur. Haber varken okuma yazısı koyma; tek istisna, bölümde tek haber varken ızgarayı tamamlayan 1 okuma yazısı. Yeni olgu taşımayan konuşma kaydı, pencere içinde yayımlansa da okumadır. Okuma yazısı iç süreci anlatmaz (“pencere içinde haber yok”); doğrudan konusuyla açılır.

**Güvenlik** (`guvenlik`). Küçük bir bölüm: aktif istismarlar, kritik CVE'ler, tedarik zinciri saldırıları (yaygın kullanılan diller, framework'ler, paket ekosistemleri, CI ve AI tooling) arasından okurun en çok harekete geçmesi gerekenler. Haftalar önce düzeltilmiş, aciliyeti olmayan açıkları koyma. Bölüm “o gün listede ne varsa” ile kurulmaz: aynı duyuru listesinden ya da kaynaktan (oss-security gibi) en fazla 2 haber; üçüncü açık önemliyse Kısa Kısa'ya gider. Güvenlik gazetenin ana konusu değildir: bölüm dışında bir sayıda en fazla 1 haber ve 2 kısa haber güvenlik temalı olabilir. Ana konusu açık, saldırı ya da güvenlik düzeltmesi olan haber (Java & Spring'e giren açık, güvenlik ağırlıklı sürüm notu, AI'ın bulduğu açıklar) ve kicker'ı güvenlik konusu taşıyan haber (manşet dahil) bu sayıya girer. Java & Spring'de pencerede yalnızca açık haberi varsa en önemlisi bölümde kalır; ötekiler Güvenlik'e ya da Kısa Kısa'ya gider.

- Her açık haberinde, hangi bölümde olursa olsun, “etkileniyor muyum, ne yapmalıyım” sorusunun cevabı olur: etkilenen ve yaması olmayan sürümler, giriş yolu ya da önkoşul, nasıl kontrol edileceği (sürüm komutu, IOC, lockfile'da aranacak paket), düzeltilmiş sürüm ya da geçici çözüm. Kaynakta olmayan bilgiyi yalnızca okurun kararını değiştiriyorsa, sonucuyla söyle (“IOC yayımlanmadı; ele geçirilip geçirilmediğinizi bu duyurudan anlayamazsınız”); haberi “açıklanmadı” cümlesiyle bitirme. Kısa Kısa'da kimin etkilendiği ve ne yapılacağı tek cümleyle.
- Geliştirici araçlarını hedef alan bulgularda (AI kodlama araçlarının ayar, hook, MCP ya da talimat dosyaları; IDE plugin'leri; CI; paket yöneticisi betikleri) okurun bugün yapabileceği en az bir kontrol adımı yazılır (“repolardaki `.claude/settings.json` ve hook değişikliklerini kod incelemesine dahil edin”); adım kaynaktan ya da aracın resmi belgesinden gelir.
- Düşük önemdeki açığı yalnızca yaygın kullanılan runtime, build ve CI araçlarını ya da AI tooling'i etkiliyorsa ve okuyucunun yapacağı bir şey varsa yaz.
- **Kırmızı** (`alert: true`): yalnızca aktif istismar edildiği bildirilen açık, zehirlenmiş paket ya da kimlik doğrulamasız RCE haberinde; bu ölçüt bölüm ne olursa olsun geçerli. Okurdan eylem beklemeyen olay, takip ve kimlik doğrulama gerektiren açık petrol kalır. Kırmızı haberin kicker'ı tehlikeyi sözcükle de söyler (“Aktif istismar · Ürün”, “Zehirlenmiş paket · Ekosistem”, “Kimlik doğrulamasız · Ürün”); renk tek başına ayırmaz. Bu sözcükler (aktif istismar, zehirlenmiş, kimlik doğrulamasız) kırmızı olmayan haberin kicker'ında kullanılmaz; kırmızı olmayan açığın kicker'ı açığın türünü söyler (“Yetki yükseltme · Ürün”, “Firewall atlatma · Ürün”, “Bilgi sızıntısı · Ürün”); kimlik doğrulama gerekip gerekmediği metinde yazılır. “Kimlik doğrulama” sözcüğü kicker'da yalnızca kimlik doğrulamayı atlatan açıkta kullanılır (“Kimlik doğrulama atlatma · Ürün”).
- **Acil önlemler** (`patch`, isteğe bağlı): bölümün başında 1-3 madde; sayının (her bölümün) uyarı taşıyan bütün açıklarından seçilir: pencere içinde aktif istismar edildiği bildirilen açıklar (CISA KEV ya da üretici), zehirlenmiş paketler ve yaygın kullanılan yazılımda kimlik doğrulama gerektirmeyen uzaktan kod çalıştırma (yaması ya da geçici çözümü çıkmış). Sıra ciddiyet ve etkilenen kitlenin genişliğine göredir (en acili 01); CISA son tarihi sıralama ölçütü değil, ek bilgidir. Her madde tek satır: ürün ve etkilenen sürüm, ne yapılacağı. Açık bu sayıda haber olarak da yazıldıysa madde `ref` ile o habere bağlanır; değilse `url` birincil duyuruya (CISA KEV, üretici, paket kayıt defteri). Ölçüt tutmuyorsa alanı yazma.
- **Uyarı satırı** (kökte `uyari`, çoğu gün yoktur): iOS uygulamasında manşetin altında duran tek kırmızı satır; sitede basılmaz. Ayda birkaç kez çıkması beklenir, her gün çıkarsa anlamını yitirir. Bu sayıda haberi olan bir açık beş koşulun **hepsini** karşılıyorsa yazılır; emin olamadığın koşul “hayır” sayılır:
  1. Saldırı gerçek: üretici, CISA KEV ya da adı verilen bir güvenlik şirketi istismarı bildirmiş. PoC ve yüksek CVSS yetmez.
  2. Saldırgan uzaktan ve hesapsız giriyor; kod çalıştırıyor, yönetici oluyor ya da secret alıyor. Belirli kişileri hedefleyen saldırı girmez.
  3. Ürün aşağıdaki listede.
  4. Aynı CVE ya da paket için daha önce satır çıkmamış. KEV'e giriş ya da takip haberi satırı geri getirmez.
  5. Bugün yapılacak iş var: yama, geçici çözüm ya da kaldırılacak sürüm son 30 günde açıklanmış.

  Pakette 1-3 yerine: bilinen bir projenin resmi paketinden çıkan, kurulunca ya da import edilince secret çalan ya da kod çalıştıran sürüm; paket haftada en az 1 milyon indiriliyor (sayı bulunamazsa satır yok). Taklit adlı paketler girmez.

  Birden çok aday varsa Acil önlemler'de üstte olan seçilir; günde tek satır. `text` en fazla 40 karakter, durumu söyler, emir vermez: “TeamCity açığı istismar ediliyor”, “axios paketinde zararlı sürüm”. `ref` o habere gider. Ağ cihazları, sanallaştırma (vCenter, Cisco, F5) ve üreticinin kendi tarafında düzelttiği bulut hizmetleri listede yoktur; haberleri Güvenlik'te ve Acil önlemler'de kalır.

  Uyarı satırı ürünleri (yalnızca yayıncı onayıyla değişir; `tools/kontrol.py` bu satırları okur):
  - Sistem: Windows, Windows Server, macOS, Linux, Debian, Ubuntu, RHEL, Alpine, OpenSSH, OpenSSL
  - Dil ve framework: Java, OpenJDK, .NET, Node.js, Python, PHP, Go, Ruby, Spring, ASP.NET, React, Next.js, Angular, Vue, Vite, Django, FastAPI, Laravel, WordPress
  - Sunucu ve veri: Nginx, Apache HTTP Server, IIS, Tomcat, PostgreSQL, MySQL, MariaDB, SQL Server, MongoDB, Redis, Elasticsearch, Kafka, RabbitMQ
  - Build ve kod: Git, GitHub, GitLab, Jenkins, TeamCity, Azure DevOps, Docker, Kubernetes, Argo CD, Nexus, Artifactory, SonarQube
  - Araç: VS Code, JetBrains, Claude Code, Codex, Cursor, Copilot, npm, pip, Maven, Gradle

**Öne Çıkan GitHub Repoları.** GitHub trending, trendshift.io gibi trending listelerinin sıralamasından; “Featured” ya da sponsorlu alanlardan değil.

- Her repo için iki cümle: ne olduğu ve neden şimdi gündemde olduğu. “Neden şimdi” son 7 gündeki, okura yeni bir şey söyleyen olaydır: özellik getiren sürüm, duyuru, bir haberde anılma (aynı sayıdaki haberin tekrarı değil). Trending sırası, yıldız sayısı, Hacker News gönderisi, birleşen PR, henüz çıkmamış sürüm ya da yeni branch, yalnızca hata düzelten yama ve rutin ya da nightly build olay değildir. Olayı bulunamayan repoyu seçme; 6 iyi repo 8 vasat repodan iyidir.
- Aynı kuruluştan en fazla 1 repo. Son 7 günde yer almış repo (aynı kuruluşun benzer adlı reposu dahil) tekrar girmez; liste özet çıktısında. Trending listelerinde olayı bulunan bir JVM reposu (Java, Kotlin, Scala, Groovy) varsa en az biri girer; olayı olmayan JVM reposu bu kural için seçilmez. Telif açısından şüpheli projeleri (ticari oyun emülatörleri, recomp) seçme.
- `stars` mümkünse repo sayfasındaki güncel değer, kaynaktaki hassasiyette: tam sayı “1.932”, yuvarlanmış “13,4 bin”; `starsValue` aynı değerin sayısı (13400). `lang` yalnızca kaynakta açıkça görüldüyse; `meta` = “Dil · Kategori” (dil yoksa yalnızca kategori).

**Atölye.** Her sayıda bir uygulama yazısı: yapay zekâyı ve agent'ları yazılım geliştirmede, araştırma ve analizde verimli kullanmanın somut bir yolu. Konu seçimi, kaynak, yapı ve konu bankası `kurallar/ATOLYE.md` dosyasındadır; bu dosyadaki kaynak ve dil kuralları Atölye için de geçerlidir.

**Kısa Kısa.** Tek-iki cümlelik haberler. Tek ve ikincil kaynağa dayanan bir gelişme ancak burada, “İddia · Konu” etiketiyle yer alabilir; metin “İddia” diye değil, kaynağa atfederek başlar. Yaygın bir hizmetin (bulut, GitHub, büyük model API'leri) saatler süren kesintisi en azından burada yer alır; link status sayfasındaki olay kaydına verilir. Sayıda en fazla 2 İddia kısası olur; konusu yapay zekâ, yazılım geliştirme ya da güvenlik olmayan iddia alınmaz. Tüketici ürünü, magazin ve dolgu haberi koyma.

**Yer dağılımı.** 8 kolonluk büyük haberler okuyucunun işine en çok dokunan haberlere gider; genel piyasa ve finans haberleri ve küçük sürüm notları 4 kolonla yetinir. Bir şirketin aynı gündeki duyurularını tek haberde birleştir; şirket başına haber sınırı yoktur.

## 5. Haber dili

Türkçe yaz; yerleşik karşılığı olmayan teknik terimler İngilizce kalır (context window, release candidate, sandbox). Hangi terimin İngilizce kalacağı, hangisinin Türkçe yazılacağı ve yasak çeviriler `kurallar/TERIMLER.md` dosyasındadır; ölçüt, Türk yazılımcının işte kullandığı kelimedir (secret, runtime, branch, endpoint; ama yama, açık, bellek sızıntısı). Her haberi kendi cümlelerinle özetle.

- **Giriş cümlesi** sonucu söyler: ne değişti, ne bulundu, ne bozuldu. Tarihle ya da “X şirketi … duyurdu” kalıbıyla açma; tarih ve duyuran cümle sonuna ya da ikinci cümleye gider. İddia ve Şirket beyanı haberlerinde kaynak yine ilk cümlede anılır (“X'e göre”). Aynı sayıda iki haber aynı kalıpla açılmaz.
- **Kısa cümle.** 25 kelimeyi aşan cümleyi böl; bir cümlede en fazla bir noktalı virgül ve en fazla iki karşılaştırma ya da rakam çifti.
- **Rakam seç.** Karar vermeye yarayan iki üç rakamı ver. Aynı ölçütte birkaç model, sürüm ya da koşulun rakamları birikiyorsa onları grafiğe (`chart`) ya da tabloya (`table`) taşı, metinde tek cümlelik bir yargı bırak (“kodlamada fark yok, maliyet yarıya indi”); grafikteki rakamları metinde tek tek sıralama. Stat rakamı metinde bir kez geçer.
- **Terim.** Bir kavrama sayı boyunca tek terim (aynı sayıda hem “istem” hem “prompt” olmaz). Karşılık uydurma; İngilizce kalıbı kelime kelime çevirme (“in the wild” → “aktif istismar”, “instantiate” → “nesnesini oluşturmak”). Alanın kendi terimini kullan (DNA için “baz çifti”).
- **Dolgu ve tekrar yok.** Aynı olguyu bir haberde iki kez söyleme; önceki sayılarda verilmiş bir uyarıyı yeni bilgi olmadan tekrarlama. “Bir dizi iyileştirme”, “rutin sürüm işleri” gibi bilgi taşımayan cümle yazma; söyleyecek şey kalmadıysa haberi bitir.
- **Jargon.** Yaygın olmayan bir ürün, protokol, benchmark ya da kısaltmayı ilk geçtiği yerde üç-sekiz kelimeyle açıkla (“Kerberos'un bilet dağıtım sunucusu KDC”); açıklama kaynakta yazan ya da genel bilinen bir tanım olmalı. Java, Docker, CVE, RAG, MCP gibi terimleri açıklama.
- **Yazım.** Satır içi kod, komut ve dosya adları `backtick` içinde. Tırnak “ ”; « » ve düz " kullanma. Düz kesme işareti ' ve tire - yaz; tipografik biçimlerini sayfa üretir. “Zekâ” her yerde şapkalı: yapay zekâ, zekâ endeksi.
- **Başlık** haberin tek ana olgusunu söyler; sığmayan rakam, tarih ve ikinci olgu manşette deck'e, haberlerde ilk cümleye gider.

## 6. Editoryal alanlar ve özel kutular

- **Editörün önerileri** (manşet kutusu, 3-4 madde; başlık ya da `kicker` yazılmaz). Herhangi bir yazılım ekibinin uygulayabileceği somut eylemler: sürüm, ayar, komut, son tarih ya da karşılaştırma (“`thinking: high` ile `xhigh`'ı aynı görev setinde 20 koşuda karşılaştırın; 1 Aralık'taki fiyat artışından önce bitirin”). Maddedeki her ad, rakam ve kod manşette geçer; başka bir habere dayanıyorsa madde o habere `ref` ile bağlanır. Metinde olmayan olgu, her habere uyan genel madde (“takip edin”, “değerlendirin”) ve önceki üç sayının maddelerini (özet çıktısında) tekrar eden madde yazılmaz.
- **Neden önemli** (`why`). Bölümlerin büyük haberlerinde beklenir, diğerlerinde isteğe bağlı; manşette yazılmaz. Tek cümle: bu okuyucu için sonuç (kim etkilenir, neyi değiştirir, ne zaman harekete geçmeli). Yalnızca haberdeki olgulardan çıkar; yeni olgu, tahmin, “önemli bir adım” gibi boş ifade ve şirket açıklamasının tekrarı olmaz; somut sonuç yoksa yazma. “Neden önemli” sözüyle başlama; etiketi sayfa ekler.
- **Takvim** (`calendar`, isteğe bağlı). Önümüzdeki 30 günün tarihleri: GA ve sürüm, fiyat ve limit değişikliği, servis kapanışı, son tarih, bilanço, önemli konferans. Tarih kaynakta açıkça yazmalı; “yakında” ya da tahmini tarih girmez. Bu sayıdaki bir haberde geçiyorsa `ref` o haberin çapası, değilse `url` kaynağın linki. `text` olayın kendisi, yorumsuz (“Gemini 4 Carbon ve Argon fiyatı iki katına çıkıyor”). En az 2 tarih yoksa alanı yazma.
- **Düzeltme** (`corrections`, isteğe bağlı). Önceki bir sayıdaki olgu hatası: hatalı sayının tarihi, çapa ve bir iki cümleyle neyin yanlış yazıldığı ve doğrusu. Üslup değişikliği düzeltme değildir; düzeltmeyi yumuşatma. Eski sayının dosyasını değiştirme.
- **İri rakam** (`stat`, isteğe bağlı). Yalnızca büyük haberde, grafik yoksa; haberin ana olgusu olan ve kaynakta yazan tek rakam ya da aralık. Uygun rakam yoksa koyma.
- **Tablo** (`table`, isteğe bağlı). Grafiğin tek boyutu yetmediğinde: birkaç öğenin birkaç ölçütte karşılaştırması ya da yama durumu. 2-6 satır, 2-5 sütun; ilk sütun öğenin adı. Değerler kaynakta yazdığı gibi; boş hücre “–”. Yorum, renk ve sıralama iddiası yok; bir haberde grafik ya da tablodan yalnızca biri.
- **Grafik** (`chart`, isteğe bağlı). Yalnızca haberin ana iddiasını tek bakışta gösteren bir karşılaştırma: aynı şeyin önce ve sonrası, aynı ölçütte rakipler ya da sürümler, aynı görevin iki koşulu. Çubukların boyu arasındaki fark haberin söylediği şeyin kendisi değilse koyma; farklı türden şeyleri ve yan rakamları çizme. Değerler kaynakta yazmalı ve aynı birimde olmalı; tahmin ya da türetme yok. Şirketin kendi ölçümüyse `note`'ta belirt. Haberin ana öznesi olan tek çubuğa `highlight`. Negatif değişimde `value` mutlak değer, `display` “−%5,5”.
- **İç atıf.** Önceki bir sayıdaki habere atıfta kaynak listesine `{"label": "Dünkü sayı: <kısa başlık>", "url": "#YYYY-MM-DD-<çapa>"}` ekle (dünkü değilse “7 Kasım sayısı: …”). Metin önceki bir sayıda işlenmiş olguyu anıyorsa (“dünkü sayıda” demese de) iç link zorunlu. Kısa haberin çapası `kisa-<sıra>`; Takip kısasında `url` yeni olgunun kaynağı, önceki habere atıf `ref`.

## 7. Ölçüler

`tools/kontrol.py` bunları denetler; HATA yayını durdurur, UYARI gözden geçirilir.

| Öğe | Ölçü |
|---|---|
| Toplam | yaklaşık 12-15 dakikalık okuma (Atölye dahil) |
| Manşet | 4 paragraf; başlık en fazla 80 karakter; Editörün önerileri 3-4 madde |
| Yapay Zekâ & LLM | 6-8 haber; ilk satır 8+4, sonra 6+6 ya da 4+4+4 |
| Diğer haber bölümleri | 2-3 haber |
| Güvenlik | 3-4 haber, her biri 60-90 kelime tek paragraf; büyük haber yok (4+4+4 ya da 6+6) |
| Izgara | 12 kolon; satırlar 8+4, 6+6 ya da 4+4+4; ilk haber genelde `big: true` |
| Büyük haber (8 kolon) | 160-220 kelime, 2-3 paragraf; aynı satırdaki 4 kolonluk haber 80-110 kelime |
| 6+6 ve 4+4+4 satırları | 80-110 kelime, satırdaki haberler arasında en fazla 20 kelime fark; tek paragraf |
| Paragraf | manşette ve büyük haberde en fazla 80 kelime |
| Başlık | haberlerde en fazla 70, 4 kolonluk haberde en fazla 60 karakter |
| why | tek cümle, en fazla 25 kelime; uzunluk dengesine sayılmaz |
| stat | sayıda en fazla 3; `n` en fazla 10, `l` en fazla 80 karakter |
| Grafik | sayıda en fazla 3; 2-5 çubuk |
| Takvim | 2-5 öğe; 0-30 gün ileride; `text` en fazla 60 karakter |
| Acil önlemler | 1-3 madde, her biri en fazla 110 karakter |
| Uyarı satırı | en fazla 40 karakter; çoğu gün yok |
| Atölye | 250-550 kelime (örnek blok hariç); 3-6 adım; örnek en fazla 25 satır; 1-4 kaynak |
| Repolar | 6-8 |
| Kısa Kısa | 6-10 |
| Kaynak | haber başına 1-4 link |

Ölçüye sığmayan haberde metni zorlamak yerine `size` değerini ya da satırdaki eşini değiştir.

## 8. JSON alanları

Alan adları ve biçim `kurallar/ornek.json` dosyasındadır; oradaki metinler ve uzunluklar örnek değildir.

- `date` (YYYY-MM-DD), `number` (önceki en büyük + 1), `dateLabel` (“Çarşamba, 4 Kasım 2026”), `readingMinutes` (sayfa okuma süresini kendisi hesaplar; alan biçim için yazılır).
- `lead`: `{kicker, alert, headline, deck, paragraphs[], chart?, table?, sources[{label, url}], box{items[]}}`. Editörün önerileri maddesi düz metin ya da başka bir habere bağlanacaksa `{"text": "…", "ref": "ai-2"}` olur. Kaynak `label`'ında “·” kullanma (“Hugging Face blog: llama.cpp v1.0.0”); sayfa kaynakları “·” ile ayırır.
- `sections[]`: `{id, title, subtitle?, patch?, articles[]}`; haber: `{size: 4|6|8 (tek okuma yazısında 12), big?, kicker, alert?, pill?, headline, stat?, paragraphs[], why?, chart?, table?, sources[]}`; `patch[{text, ref?, url?}]`. `patch` yalnızca Güvenlik'te.
- `repos`: `{subtitle, items[{name, url, stars, starsValue, lang?, cat, why, meta}], sources[]}`.
- `atolye`: `{konu, kicker, title, intro, when, steps[], example{label, lang, code}, pitfall, sources[]}`; `konu` konu bankasındaki kimlik ya da `"haber"`.
- `briefs[]`: `{tag, text, url, ref?}`.
- İsteğe bağlı: `calendar[{date, text, ref?, url?}]`, `corrections[{date, ref, text}]`, `uyari{text, ref}` (ölçütü “Uyarı satırı”). `figures` artık yazılmaz.
- `stat`: `{"n": "%65-80", "l": "rakamın neyi ölçtüğü"}`. `chart`: `{"title": "Ölçü ve birim", "note"?: "...", "items": [{"label", "value": sayı >= 0, "display": "%48,5", "highlight"?: true}]}`. `table`: `{"title": "Ne karşılaştırılıyor", "cols": ["Model", "SWE-bench", "Fiyat ($/M)"], "rows": [["GPT-6.2", "%71,2", "2,50"], {"cells": ["…"], "highlight": true}], "note"?: "..."}`.

**Çapalar.** Manşet `manset`; bölüm haberleri `<bölüm id>-<sıra>` (sıra `articles` dizisinde 1'den başlar: `java` bölümünün ilk haberi `java-1`). Haberin kendi `id` alanı varsa o kullanılır.
