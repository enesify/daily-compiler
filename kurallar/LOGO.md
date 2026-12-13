# Logo

Logo Fraunces italik harf yollarından çizilmiştir; yazı tipi yüklenmez. Yollar `build.py` içindeki `LOGO` sözlüğündedir ve elle düzenlenmez. Yalnızca yayıncı onayıyla değişir.

## Sürümler

| Anahtar | Ne | Nerede |
|---|---|---|
| `a2` | Yarım boy “The” (0,52 ölçek, büyük harf yüksekliği D'ye hizalı, D'nin omzunda), sıkı dizim | Masthead (telefonda 290 px, masaüstünde 240–433 px), altbilgi (220 px), paylaşım kartları (800 px) |
| `full` | Aynı sıkı dizim, tam boy “The” | 200 px altı: masaüstünde yapışan menü (23 px yükseklik) |
| `mono` ve `MONO_DC` | DC monogramı | Telefonda yapışan menü, favicon, uygulama simgesi |

## Dizimin kuralı: ısırık

- Harf aralığı −40, sözcük aralığı −60 birimdir; harfler birbirine biner.
- Her harf bir öncekinin önündedir. Öndeki harf, arkadakinden kendi çevresinde bir kâğıt boşluğu kadar ısırık alır. `a2`'de bu boşluk 22 birimdir; DC monogramında C'nin D'den aldığı boşlukla aynıdır. `full`'da küçük boy için 40 birimdir.
- Bu ısırıklar kimliğin özüdür. Monogramdaki hareket bütün logoya yayılır. İnce giriş çizgilerinin uçlarında oluşan küçük yuvarlak çentikler de bu hareketin parçasıdır, pürüz değildir.
- Isırık, harfleri ayıran sabit bir açıklıkla değiştirilmez. Bu, logoyu genişletir ve sıradan bir dizime çevirir. Aralık açılmaz ya da daraltılmaz.

## Yapılmayacaklar

- Logo tek renktir: açık zeminde mürekkep, koyu zeminde kâğıt rengi. Harf renklendirilmez (petrol C dahil); kırmızı hiçbir zaman logo rengi olmaz.
- İç kontur, gölge, gradyan ya da kabartma eklenmez.
- “The”nin boyu ve yeri değiştirilmez. Logo sıkıştırılmaz, genişletilmez, yazı tipiyle yeniden dizilmez.
- `a2` 200 px'in altında, `full` masthead'de kullanılmaz.
- Logonun çevresinde en az bir x-yüksekliği kadar boşluk kalır.

## Yeniden üretim

Yollar Fraunces italik glifleri, yukarıdaki aralık değerleri ve ısırık kuralıyla üretilir: Her harf için sonraki harflerin birleşimi, boşluk değeri kadar genişletilir ve harften çıkarılır. Logo değişirse bütün paylaşım kartları `python3 tools/og.py --hepsi` ile yeniden üretilir.
