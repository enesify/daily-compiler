# Logo

Logo Fraunces italik harf yollarından çizilmiştir; yazı tipi yüklenmez. Yollar `build.py` içindeki `LOGO` sözlüğündedir ve elle düzenlenmez. Yalnızca yayıncı onayıyla değişir.

## Sürümler

| Anahtar | Ne | Nerede |
|---|---|---|
| `a2` | Yarım boy “The” (0,52 ölçek, büyük harf yüksekliği D'ye hizalı, D'nin omzunda), sıkı dizim | Masthead (telefonda 290 px, masaüstünde 240–433 px), altbilgi (220 px), geniş ekranda yapışan menü (30 px yükseklik, yaklaşık 194 px), paylaşım kartları (800 px) |
| `MONO_DC` | Isırıklı mühür (aşağıda) | Dar ekranda (560 px ve altı) yapışan menü; aynı çizim favicon ve bütün uygulama simgelerinde |

## Dizimin kuralı: ısırık

- Harf aralığı −40, sözcük aralığı −60 birimdir; harfler birbirine biner.
- Her harf bir öncekinin önündedir. Öndeki harf, arkadakinden kendi çevresinde bir kâğıt boşluğu kadar ısırık alır. `a2`'de bu boşluk 22 birimdir; DC monogramında C'nin D'den aldığı boşlukla aynıdır. 
- Bu ısırıklar kimliğin özüdür. Monogramdaki hareket bütün logoya yayılır. İnce giriş çizgilerinin uçlarında oluşan küçük yuvarlak çentikler de bu hareketin parçasıdır, pürüz değildir.
- Isırık, harfleri ayıran sabit bir açıklıkla değiştirilmez. Bu, logoyu genişletir ve sıradan bir dizime çevirir. Aralık açılmaz ya da daraltılmaz.

## Monogram: ısırıklı mühür

- Dikey bir kare D'yi taşır; D kareden oyulmuştur (kâğıt rengi). Kare D'nin oranındadır, payları sıkıdır.
- C öndedir, dolu mürekkeptir ve karenin sağ kenarını kâğıt boşluğuyla ısırır: logodaki “öndeki harf arkadakini ısırır” hareketi, harfle mühür arasında.
- Tek renktir. Harfleri renk değil kutupluluk ayırır: D koyu zeminde açık, C açık zeminde koyu. Koyu temada iki zemin yer değiştirir.
- Boşluk menüde ve 180 px üstü simgelerde 40 birim; 16–32 px'te kalın optik boy glifleriyle 85 birim.
- Kaynak çizim `assets/icon-src/icon.svg`. Ondan üretilenler: `icon-1024.png`, iOS koyu ve renklendirilmiş (tinted) simgeler (saydam zemin), `assets/icon-192.png`, `icon-512.png`, `icon-maskable-512.png` (güvenli alan için %82 ölçek), `apple-touch-icon.png`, `favicon.ico` (16/32/48). `assets/favicon.svg` `build.py`'deki `FAVICON`'dan yazılır.
- Kareyi C'den başka harf kırmaz (D'nin tırnakları taşarsa küçük boyda kırıntı kalır). C karenin içine alınmaz. Köşeler yuvarlatılmaz. Menüde fareyle üstüne gelince renk değişmez.

## Yapılmayacaklar

- Logo ve monogram tek renktir: açık zeminde mürekkep, koyu zeminde kâğıt rengi. Harf renklendirilmez (petrol C dahil); kırmızı hiçbir zaman logo rengi olmaz.
- İç kontur, gölge, gradyan ya da kabartma eklenmez.
- “The”nin boyu ve yeri değiştirilmez. Logo sıkıştırılmaz, genişletilmez, yazı tipiyle yeniden dizilmez.
- Sitede yalnızca iki işaret vardır: `a2` ve mühür. Tam boy “The”li ya da başka bir ara sürüm kullanılmaz (Aralık 2026'da kaldırıldı: okur onu “üçüncü bir logo” gibi gördü). `a2` 190 px'in altına küçültülmez; o boyda mühür kullanılır.
- Logonun çevresinde en az bir x-yüksekliği kadar boşluk kalır.

## Yeniden üretim

Yollar Fraunces italik glifleri, yukarıdaki aralık değerleri ve ısırık kuralıyla üretilir: Her harf için sonraki harflerin birleşimi, boşluk değeri kadar genişletilir ve harften çıkarılır. Logo değişirse bütün paylaşım kartları `python3 tools/og.py --hepsi` ile yeniden üretilir.
