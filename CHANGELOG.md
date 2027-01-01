# Sürüm notları

Etiketler yalnızca sitenin kodu, tasarımı ve sabah görevinin kuralları değiştiğinde atılır; günlük sayılar etiketlenmez (onların sayı numarası vardır).

- **Büyük sürüm (v2.0):** sayı dosyasının biçimini ya da kuralları temelden değiştiren işler
- **Ara sürüm (v1.1):** yeni özellik ya da tasarım değişikliği
- **Düzeltme (v1.0.1):** hata düzeltmeleri

## v1.4.2 · 1 Ocak 2027

- **Uyarı satırı:** iOS uygulamasının manşet altındaki kırmızı satırı için beş koşullu ölçüt ve kapalı ürün listesi (`uyari` alanı); sabah görevi, doğruluk editörü ve `tools/kontrol.py` birlikte denetler. Sitede basılmaz.
- **Sayı dizini:** `issues/index.json` her sayının Atölye konusunu ve başlığını da taşır (iOS uygulaması okur).

## v1.4.1 · 27 Aralık 2026

- **Acil önlemler:** tablette tam genişlik; tek madde varsa tek satır. Telefonda Atölye örneğinin sarılan satırları gerçek devam satırlarıyla aynı hizada.
- **Güvenlik karşılaştırması:** sabah görevindeki adım dört soruya ayrıldı (kim etkileniyor, hangi koşulda, önlem neyi çözmüyor, etkilenen ne yapacak).
- **Hakkında'ya erişim:** masthead'de sloganın altında (telefonda yanında) bağlantı.
- **Hakkında akışı:** kedi uyanıp yumağı aşağı iter, sayfa üç kez yaylanıp devamını gösterir; kapanışta yumak kediye geri döner; iplerin ucundaki yumak okuru sonraki sahneye götürür.
- **Hakkında metni ve sırası:** açılış tek cümle; “Bir sayıda neler var?” ikinci sırada; 19 Aralık örneği metinde de yazıyor; notlar telefonda büyüdü; sahneler daha hızlı çiziliyor.
- **Tanıtım:** film ve LinkedIn kartlarının kaynağı `tools/tanitim/` altında; tanıtım danışmanı ajanı eklendi.
- **Terimler ve adlar:** olay müdahalesi, ön baskı, tıklamasız, imaj, test kapsamı; safety case İngilizce. Benchmark'ta Moonshot AI ve Ling-3.3-flash.

## v1.4 · 26 Aralık 2026

- **Hakkında akışı:** sayfa, kaydırdıkça kendini çizen 11 mürekkep sahnesine dönüştü; sahneleri bir ip bağlar. Çay ve “yok” çarpıları kırmızı. Kapanışta kedi gazeteyi ağzında getirip kapıya bırakır. Koyu temada kedi beyaz olur. Hareketi azalt tercihine uyar, JavaScript yoksa metin okunur kalır.
- **404:** aynı el çizimi diliyle yenilendi: 404'ün sıfırında oturan maskot kedi ve aranıp bırakılmış sayfalar; açılışta bir kez çizilir.
- **Paylaş:** haber sonundaki işaret tonsuz açık kutu ve ok oldu; haber başına paylaşım sayfaları (`h/`).
- **Masthead:** yalnızca “Her sabah derlenir”.
- **Yapışkan menü:** kademeli bulanık geçiş; telefonda ve tablette ekranın iki kenarına kadar uzanır.

## v1.3 · 13 Aralık 2026

### Logo
- Yeni logo A2: yarım boy “The” D'nin omzunda, “Daily Compiler” sıkı dizimde. Her harf bir öncekinden kâğıt boşluğuyla ısırık alır; DC monogramındaki hareket bütün logoya yayılır. Yazı tipi aynı (Fraunces italik).
- A2 masthead'de, altbilgide, geniş ekranda yapışan menüde ve paylaşım kartlarında; dar ekranda menüde mühür. Ara sürüm (tam boy “The”) kaldırıldı. Bütün paylaşım kartları yeniden üretildi.
- DC monogramı ısırıklı mühür oldu: tek renk, kare D'yi taşır, C kareyi ısırır. Telefonda yapışan menü, favicon, iPhone (açık, koyu, renklendirilmiş) ve Android simgeleri yenilendi.
- Logo kuralları `kurallar/LOGO.md`; logo, kimlik ve renk kararları için kalıcı marka danışmanı ajanı `.claude/agents/marka-danismani.md`.

## v1.2 · 30 Kasım 2026

### İçerik kuralları (1 Aralık sayısından itibaren denetlenir)
- Yapay Zekâ & LLM: kriptografi, matematik ve donanım haberleri ancak ana konusu AI ise; 6 haberin altında en az 3 ek arama ve bulgu kaydında `aday` alanı (bulunan, ek arama, elenen adaylar ve nedenleri); Pazartesi arama sınırı 30
- Manşet: okurdan eylem beklemeyen yanıt, yalanlama ya da tartışma manşet olmaz
- Geliştirme & Araçlar her sayıda; haber geliştiricinin bir kararını etkilemeli, yoksa tek okuma yazısı (tam genişlik); okuma yazısı iç süreci anlatmaz
- Güvenlik: aynı duyuru listesinden en fazla 2 haber; kırmızıya ayrılmış sözcükler petrol haberde kullanılmaz
- Kısa Kısa: en fazla 2 İddia, konu dışı iddia yok
- Büyük haber en az iki dış kaynağa dayanır
- Denetim: bölüm eksikliği, ikinci okuma yazısı, ikiden fazla İddia `tools/kontrol.py`'de HATA; diğerleri UYARI; aday kaydı `tools/inceleme.py`'de HATA. Sayfadaki okuma süresi ile kontrol aracı aynı hesabı kullanıyor (sayfa Atölye'yi saymıyordu)

### Tasarım (17-30 Kasım)
- Editörün önerileri (eski Pratik çıkarım) ve Acil önlemler (eski Bugün yamala) aynı kutu: gri zemin, solda kalın çizgi (petrol / kırmızı), kod yazısıyla çerçeveli numaralar; Atölye adımları da aynı numarayı kullanır
- Kaynak notları (doğrulanmamış iddia, şirketin kendi beyanı) hafif zeminli italik not; Hakkında'dan etiketler ve düzeltmeler bölümü kaldırıldı
- Telefonda Devamı düğmesi zeminli; kaynaklar ve tablolar haberle birlikte açılır; manşet tablosu her ekranda metnin altında
- Benchmark bandında tek bağlantı (Sıralamanın devamı); altbilgide küçük tam logo; yeni 404 sayfası; masthead “Her sabah derlenir”
- Denetim: `tools/ekran.py` yatay telefon, satır uzunluğu, bölünen kod ve kimlikler, katlama; tasarım editörü `kurallar/TASARIM.md` ile; haftalık iyileştirme görevi (`kurallar/HAFTALIK.md`)

## v1.1 · 17 Kasım 2026

### Yeni bölüm: Atölye
- Her sayıda bir uygulama yazısı: yapay zekâyı ve agent'ları yazılım geliştirmede (SDLC, mimari, agentic geliştirme, CI/CD), araştırma ve analizde kullanmanın somut bir yolu; 2-3 dakikalık okuma
- Masaüstünde solda giriş, “Ne zaman” ve numaralı adımlar (ilk cümle kalın), sağda kopyalanabilir örnek blok, sık yapılan hata ve kaynaklar; telefonda tek sütun, “Devamı” ile açılır
- Kopyalama düğmesi tema düğmesiyle aynı çizgi ikon; kopyalanınca onay işaretine döner
- Kurallar `kurallar/ATOLYE.md`: konu seçimi (önce günün haberi, yoksa konu bankası), her önerinin kaynağa dayanması, ölçüm dürüstlüğü, esnek araç tarafsızlığı, 6 kategoride 89 konuluk banka
- Denetim: `tools/kontrol.py` alanları, uzunluğu, 45 gün içinde konu tekrarını, örnekte zararlı komut ya da gizli bilgiyi denetler; `tools/ozet.py` son 45 günün konularını ve aday konuları verir; editör Atölye'nin kaynaklarını ve örneğini ayrıca doğrular

## v1.0 · 16 Kasım 2026

Gazetenin ilk tutarlı sürümü. 3 Kasım'daki ilk sayıdan bu yana yapılan işler; değerlendirme puanları: okuyucu 7,3/10 (Sayı 12-13), tasarım 7,5/10.

### Sayı sayfası
- Fraunces italik logo, solda tarih; tema düğmesi; yapışkan bölüm menüsü (masaüstünde tam logo, telefonda bitişik DC), kaydırma oku ve iki yanda solma
- Sayılar arası gezinme: yalnızca önceki / sonraki sayı; telefonda kaydırarak geçiş
- Manşet, Pratik çıkarım, Bu sayıda listesi ve Takvim; telefonda manşet ilk ekranda, haberler cümle sonunda kesilip “Devamı” ile açılır
- 12 sütunlu haber ızgarası; “Neden önemli”, iri rakam, grafik, Günün örüntüsü; Güvenlik'te “Bugün yamala”; sayı sonunda Düzeltme
- Kaynaklar: beş ve fazlasında ilk üçü görünür, iç atıflar ↩ ile önceki sayıdaki habere gider

### Diğer sayfalar
- Benchmark: bağımsız ölçümlerle sıralı liste, ölçüt sekmeleri, kayan satır animasyonu, satır açınca bütün ölçütler; her sayının sonunda ilk beş bandı
- Arşiv: ay ay liste ve arama (veri ay ay ayrı dosyalarda, ilk aramada yüklenir)
- Hakkında: yöntem, etiketler, çıkar çatışması, düzeltmeler listesi
- RSS akışı, paylaşım kartı, favicon ve iPhone/Android simgesi (bitişik DC)

### Altyapı
- Yazı tipleri sitenin kendi sunucusundan; spot italiği 17 KB alt küme
- Erişilebilirlik: içeriğe geç linki, dokunmatikte 44 px hedefler, kontrast, hareket azaltma
- Telefonda kesme ve Benchmark yerleşiminde toplu ölçüm; açılışta düzen kayması yok

### Sabah görevi
- Adımlar `kurallar/GOREV.md`, kurallar `kurallar/KURALLAR.md`, editör görevi `kurallar/EDITOR.md`
- Araçlar: `ozet.py` (son sayıların özeti, takvim adayları, açık uçlar), `kontrol.py` (ölçülebilir kurallar), `ara.py` (bütün arşivde arama), `bulgular.py` (editör bulguları ve bildirim özeti), `modeller.py` (benchmark verisi)
- Yazar ve ayrı bir editör ajanı; paralel arama, araştırma notu, biçimli editör bulguları
