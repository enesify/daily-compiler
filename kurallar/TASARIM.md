# Tasarım ilkeleri

The Daily Compiler bir gazete: sakin, editoryal, tipografiyle konuşan bir sayfa. Bu dosya tasarım editörünün (`kurallar/EDITOR.md`) ve haftalık tasarım incelemesinin ölçütüdür. Bir ekran görüntüsü teknik olarak kusursuz olsa da bu ilkelere aykırıysa bulgudur.

## Dil

- Görsel yok; iki istisna var, ikisi de yayıncı onaylı: 404 sayfasındaki çizim ve Hakkında akışı (ikisi de aynı el çizimi dilinde; aşağıda). Sayılara, arşive ve Benchmark'a çizim girmez. Kimlik tipografi, ince çizgiler, kâğıt zemin ve tek vurgu rengiyle (petrol) kurulur. Emoji, stok görsel, gölge, gradyan ve süs öğesi kullanılmaz; ikonlar sitenin çizgi ikonlarıdır.
- Yazı tipleri: başlık ve metin Newsreader, etiketler IBM Plex Sans Condensed, kod IBM Plex Mono. Etiket büyük harf ve harf aralıklı, metin serif.
- Hareket yalnızca okurun bir eylemine yanıt olarak (açma, kopyalama onayı, Hakkında'da kaydırma) kullanılır. Tek istisna 404: çizim sayfa açılınca bir kez çizilir.

## Seyreklik ve tutarlılık

- Vurgu (çerçeve, zemin, renk, kalın) yalnızca seyrek öğede kullanılır; her haberde tekrarlanan bileşen sade kalır. Her habere uygulanan bir vurgu uyarının etkisini yok eder.
- Aynı türde bilgi her yerde aynı bileşenle gösterilir. Aynı satırda iki farklı bileşen (ör. kutulu ve kutusuz etiket) yan yana durmaz. İstisna (yayıncı onaylı): kaynak notu (“doğrulanmamış iddia”, “şirketin kendi beyanı”) kicker'ın yanında hafif petrol zeminli italik serif olarak durur; büyük harfli kicker'dan türü de ayrıldığı için aynı bileşenin kutulu hali sayılmaz. Sıklığı içerikten gelir, bulgu yazılmaz.
- Numaralı listeler (Editörün önerileri, Atölye adımları, Acil önlemler) aynı numara bileşenini kullanır: kod yazısıyla, dolu zeminli “01”; zemin petrol (Acil önlemler'de kırmızı), rakam kâğıt renginde. Paylaşım kartındaki sayı numarası da aynı bileşendir. Yeni bir numaralı liste de bunu kullanır. Numara sıra ima eder; sırası anlam taşımayan listeye numara verilmez.
- Kutu (gri zemin, solda kalın çizgi) okura doğrudan bir şey söyleyen alanlar içindir: Editörün önerileri (petrol) ve Acil önlemler (kırmızı). İki kutu aynı bileşendir, yalnızca renk farklıdır. Telefon ve tablette tek sütun; masaüstünde bulunduğu alanın tam genişliğinde, maddeler iki sütun (tek madde varsa tek sütun). Kutunun yanında ya da üstündeki sütunda boşluk bırakılmaz. Başka içerik kutuya alınmaz. Kutudaki bağlantı okları her yerdeki gibi petroldür. Sayfa içi oklar (↓ ↑) silik petrol zeminli küçük bir karede durur; dış bağlantı oku (↗) zeminsiz kalır. Bu ayrım bağlantının nereye gittiğini söyler; dış oklara renk ya da zemin verilmez.
- Yeni bir öğe gerekmeden önce sitede aynı işi yapan bir kalıp aranır (“Devamı”, sayfa sonu gezinmesi, kaynak satırı).

## Ayrım ve erişilebilirlik

- Bir ayrım yalnızca renge ya da ince bir işarete dayanmaz; biçim (italik, büyük harf), konum ya da sözcük de ayırır. Gri tonlamada da okunur olmalı.
- Kırmızı yalnızca acil güvenlik haberindedir. Tek istisna Hakkında çizimleri: çayın rengi, “yok” çarpıları, taslakta üstü çizilen yanlış ve kapanışta kedinin dili (yayıncı onaylı, 28 Aralık 2026).
- Telefonda dokunma hedefi en az 44 px; metin ile zemin arasında yeterli kontrast.

## Okuma

- Satır uzunluğu metin sütununu ve yaklaşık 80 karakteri geçmez; yatay telefon ve tablette de. Liste, kutu ve tablo metin sütunundan geniş olmaz.
- Kod, kimlik (CVE, GHSA), sürümlü ad (GPT-6.2), repo adı ve tarih (8 Aralık) satır sonunda bölünmez; bağlantı oku son sözcükten ayrılmaz.
- Büyük harfe çevrilen İngilizce özel adlar noktasız I ile yazılır (MITEL, GITHUB).
- Grafik ve tablolarda yorum, süs ve eksik değer açıklaması yok; bileşenler birbirine benzer.

## Yönlendirme

- Önemli bir bağlantı görünür olur ve ne açacağını söyler; kaynak satırı ya da kapanış çizgisi gibi “bölüm bitti” işaretinin altında kalmaz.
- Bağlantı ve etiket metni yanıltmaz: “tamamı” denmez, gerçekte olmayan bir sayı yazılmaz.
- Okur bir öğeye dokununca ne olacağını tahmin edebilmeli (sayfa değişiyor mu, içerik yerinde mi açılıyor?).

## Dolgu

- Anlam taşımayan başlık, etiket ve açıklama yazılmaz (“Bugün yapılacaklar”, “Bu kutu editoryal öneridir”). Etiketin adı ne olduğunu söyler, buyurmaz.
- Aynı bilgi iki yerde verilmez (altbilgi ve Hakkında gibi). İstisna: 404 sayfasındaki bağlantılar, yolunu kaybeden okura ikinci bir yol olarak kalır.

## Paylaş: bitiş işareti

- Haberin akan metninin son sözcüğünün hemen ardında tonsuz, üstü açık bir kutu; ok kutunun ağzından çıkar, sapı iç tabandan kâğıt boşluğuyla ayrılır (logodaki ve mühürdeki ısırık hareketi). Dergilerdeki bitiş işaretinin paylaş düğmesine dönüşmüş hali: okuma bitince paylaşılır.
- Yalnızca manşette, bölüm haberlerinde ve Atölye'de; Kısa Kısa'da yok. Telefonda katlı haberde görünmez, "Devamı" ile açılınca görünür.
- Renk mürekkep (koyu temada kâğıt); ton dolgusu kullanılmaz. Petrol yalnızca fareyle üstüne gelince ve "kopyalandı" anında; kopyalanınca kutu söner, yerinde ✓ çizilir. Yeni renk, ikinci simge ya da etiket eklenmez. Kaynak okuna (↗) benzeyen çapraz ok kullanılmaz.
- 0,706em kare yuva, alt kenar taban çizgisinde; satır yüksekliği değişmez. Çizgi 4/3 px (3× ekranda tam piksel), 1× ekranda 1 px'lik ayrı çizim. Son sözcükle birlikte satır sonunda bölünmez.

## Hakkında akışı

- Hakkında, okur kaydırdıkça çizilen sahnelerden oluşur (26 Aralık 2026, yayıncı onaylı). Her sahne bir başlık, kısa bir metin ve bir çizimdir; bilgi her zaman gerçek metinde durur, çizim onu tekrar eder ya da şakasını yapar, tek başına bilgi taşımaz.
- Çizim dili: kalınlığı değişen mürekkep hatlar, kâğıt dolgular, vurgu petrol. Kırmızı (`--alert`) yalnızca çayda, “yok” çarpılarında, üstü çizilen yanlışta (düzeltmesi petrol) ve kedinin dilinde (koyu temada çay, demli görünsün diye daha koyu bir kırmızı: `--k-cay`); gölge ve gradyan yok. Kedi mürekkebin rengini alır: açık temada siyah, koyu temada beyaz; gece sahnesi iki temada da koyudur.
- El yazısı (Mansalva) yalnızca Hakkında ve 404 çizimlerinin içindeki notlarda kullanılır; başlık ve metin Newsreader'dır. Sitenin başka hiçbir yerinde el yazısı kullanılmaz.
- Metin çizimsiz de tamdır: çizimdeki örnek, rakam ya da alıntı metinde de yazar (çizimler ekran okuyucuya kapalıdır). El yazısı notlar telefonda (390 px) en az 14 px görünür. Aynı anda iki farklı yumak görünmez; bütün yumaklar aynı çizimdir.
- Hareketli figürün kendisi saydamlaştırılmaz; parçaları üst üste binen yerlerde birbirinin içinden görünür. Kenardan girişte figür tam dolu kalır, üstünü sayfa renginde yumuşak bir perde örter.
- Siyah kedi sitenin maskotudur; yalnızca bu çizimlerde görünür. 404'te büyük 404'ün sıfırında oturur, çevresinde aranıp bırakılmış sayfalar vardır. Çizim sayfanın neden bulunamadığını anlatmaz; nedenler metinde kalır.
- Çizim sahne görününce bir kez, en çok 1,6 saniyede çizilir (404'te 2,6; “Reklam, üyelik, çerez yok”ta 2,3, çünkü çarpılar her şey çizildikten sonra, kısa bir beklemeyle gelir); dokununca yeniden çizilir. Açılışta kedi uyanır, yumağı gazeteden aşağı iter; sahneleri bağlayan ipin ucundaki yumak okuru aşağı götürür ve kaydırdıkça çözülür. Yumak inince sayfa bir kez, üç azalan yaylanmayla aşağı kayıp döner ve sonraki sahnenin başı görünür; okur dokunduğu ya da kaydırdığı anda durur, hareketi azalt açıksa olmaz. Kaydırma için ayrıca ok ya da yazı konmaz. Kapanış sahnesi tek filmdir: kapı çizilir, kedi gazeteyi getirip bırakır, patisini yalar; açılışta ittiği yumak yukarıdan önüne düşer, kedi patisini üstüne koyar ve durur (yaklaşık 10 saniye, bir kez). Üç editör sahnesinde gözlüklerin gözleri çizimden sonra açılır, sayfayı üç satır okur, birlikte kırpar ve durur (yaklaşık 2,4 saniye, bir kez). Daktilodaki kâğıtta gazetenin logosu baştan vardır; tuş sayısı sabittir: 13 vuruşta basılan tuş çöker, yazı merdanenin üstünde belirir, satır bitince kâğıt yükselir (yaklaşık 2,8 saniye, bir kez). “Reklam, üyelik, çerez yok” sahnesinde kurabiye bütün çizilir; çarpılardan sonra dört ısırıkta eksilir, kırıntıları dökülür (yaklaşık 1,5 saniye, bir kez). Kendi kendine dönen hareket yoktur. Hareketi azalt tercihinde her şey hazır görünür, JavaScript yoksa yalnızca metin kalır.

## Ekranlar

Her inceleme şu ekranlarda yapılır: telefon dikey (390 px), telefon yatay (844 px), tablet (820 px), masaüstü (1440 px). Site açık ve karanlık temada aynı ilkelere uyar.
