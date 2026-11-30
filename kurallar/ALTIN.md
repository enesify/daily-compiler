# Altın sayılar

Kurallar neyin yanlış olduğunu söyler; altın sayılar iyinin neye benzediğini gösterir. İki örnek var, ikisi farklı bir iyi günü temsil eder:

- `kurallar/altin/2026-11-18.json`: büyük bir model haberinin dengeli yazıldığı sayı (GPT-6.2 Astra ve Sol).
- `kurallar/altin/2026-11-26.json`: okura eylem veren sayı (Copilot code review faturası).

Bunlar yayımlanmış sayıların yayıncı onaylı, düzeltilmiş kopyalarıdır; `issues/` altındaki asılları değişmez. Kopyalarda yapılan düzeltmeler bu dosyanın sonundadır. Altın sayılar yalnızca yayıncının onayıyla değişir ya da eklenir.

## Nasıl kullanılır

- Yazar taslağa başlamadan önce bu dosyayı ve bir altın sayının manşetini okur. Taslağı bitirince kendine sorar: bu sayı altın sayıların yanında nerede zayıf kalıyor?
- Editörler puanı altın sayılara göre verir: altın sayı düzeyi 9'dur. 7, kurallara uyan ama altın sayının yanında sıradan kalan sayıdır. Her editör bulgu kaydının `not` alanına taslağın altın sayıdan en büyük farkını bir cümleyle yazar.
- Altın sayı bir şablon değildir: konu, uzunluk ve bölüm dağılımı haberin gününe göre değişir. Örnek alınan şey aşağıdaki nitelikler.

## Manşet

- **İlk cümle sonucu söyler, rakamla ya da tarihle.** 18 Kasım: “Astra %20 ucuz, Sol aynı fiyatta.” 26 Kasım: “Faturası 30 Aralık'ta üyeden organizasyona geçiyor.” Okur ilk cümleden sonra bıraksa bile en önemli bilgiyi almış olur.
- **Şirketin söylediği ile ölçülen yan yana durur.** 18 Kasım alt başlığı fiyatı verir, hemen ardından bağımsız ölçümlerin kodlamada ilerleme göstermediğini söyler. Şirket ölçümü (“OpenAI'ın kendi ölçümleri daha iyimser”) bağımsız ölçümden açıkça ayrılır.
- **Karşılaştırmalı rakamlar tablodadır, metinde yargı kalır.** 18 Kasım: fiyatlar ve dört ölçüm tabloya taşındı; paragraf “asıl kazanç maliyette” der, rakamları saymaz.
- **Okurun durumuna göre ayrım yapar.** 26 Kasım: ayarı seçmiş olan, seçmemiş olan, enterprise tarafından yönetilen, lisansı olmayan; her biri için ne değiştiği tek tek yazılı. Okur kendini bulur.
- **Editörün önerileri somut ve sınırlıdır.** Her madde bir eylem, bir koşul ve bir gerekçe taşır (“‘Default (Member)’ görünüyorsa 30 Aralık'tan önce açıkça seçin; seçmezseniz…”). Genel tavsiye (“dikkatli olun”, “takip edin”) yoktur. Son madde başka bir habere bağlanabilir (26 Kasım: Devin denemesi).

## Bölümler

- **Yapay Zekâ:** 18 Kasım'da altı haberin her biri farklı bir tür: model sürümü, ürün politikası, araştırma, şirket beyanı, düzenleme, agent ürünü. MAI Code 2 haberi model kartının kötü haberini (insan denetimini atlatma eğilimi) saklamaz, üçüncü paragrafa koyar.
- **Geliştirme & Araçlar:** 26 Kasım'da iki haber de geliştiricinin bir kararını değiştirir: Cloudflare'in agent arama ayarı, Claude Code'un shell komutlarını durduran hook'u.
- **Java & Spring:** 18 Kasım'daki Java4Shell, açığı okurun sistemine indirir: hangi JDK, hangi işlemci, hangi ürün; framework yükseltmenin neden yetmediği; container içinde nasıl kontrol edileceği (`java -version`, `/proc/cpuinfo` flag'leri). “Etkileniyor muyum” sorusunun cevabı metindedir.
- **Güvenlik:** 26 Kasım'da üç haber üç ayrı kaynaktan ve üç ayrı türden: tedarik zinciri olayı (1Password), CI/CD olayı (Defang), KEV'e giren açık (Mitel). Acil önlemler'deki her madde sürüm aralığı ve yapılacak işi verir.
- **Kısa Kısa:** Takip kısaları önceki habere iç atıfla bağlanır (26 Kasım: NoisyTCP, Nvidia). İddia en fazla bir tanedir ve kaynağı cümlenin başında söylenir (“The Decoder'ın The Information'a dayandırdığı habere göre”).

## Örnek alınmayacaklar

Altın sayılarda da zayıf yerler var; bunlar örnek değildir:

- 26 Kasım `ai-2` (go/codegolf rekoru) ve `ai-6` (Modaic'in model kökeni tahmini): okurun bir kararını etkilemiyor. Başka haber yoksa Kısa Kısa'ya giderlerdi.
- 18 Kasım `java-2` (Lazy Constants): yanındaki büyük habere göre kısa (UYARI bilinçli bırakıldı; haberde yazılacak başka olgu yok, olgu uydurulmaz).
- 18 Kasım `is-2`: rakam yoğun; altın kopyada bir cümle çıkarıldı, yine de sınırda.

## Kopyalarda yapılan düzeltmeler

- 18 Kasım: manşetin rakamları tabloya taşındı ve iki paragraf yeniden yazıldı (yeni olgu eklenmedi); Vals haberinin oranları tabloya taşındı; `is-2` ve `ai-4`'ten birer cümle çıktı; terimler (reasoning, flag); Java4Shell kicker'ı “Kimlik doğrulamasız · OpenJDK”; Acil önlemler'e Java4Shell ve Roller eklendi; ilişkisiz “Takip” etiketi “Yatırım” oldu; Editörün önerileri kutusu bugünkü biçimde.
- 26 Kasım: terimler (Bot Management, rotate, compute, issue); iki Takip kısasına iç atıf; Editörün önerileri kutusu bugünkü biçimde.

İki kopya da `tools/kontrol.py`'den hatasız geçer.
