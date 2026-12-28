# Tanıtım kaynakları

Tanıtım filmi ve LinkedIn kartları. Çizimler sitenin motorunu kullanır (`tools/akis/`); kedi ya da kapı orada değişirse burada da değişir. Görsel dil ve dersler `.claude/agents/tanitim-danismani.md` ile `kurallar/TASARIM.md` “Hakkında akışı” bölümündedir.

Gerekenler: Node, Python (`playwright`, `numpy`, `scipy`, `Pillow`), Google Chrome, `ffmpeg`. Çıktılar `$TMPDIR` altında kalır; repoya video, ses ya da görüntü eklenmez.

## Film: `video/`

```sh
sh tools/tanitim/video/yap.sh                    # tuş sesi sentezlenir
sh tools/tanitim/video/yap.sh kayit.m4a          # yayıncının klavye kaydıyla
SES=1 sh tools/tanitim/video/yap.sh kayit.m4a    # yalnızca sesler yenilenir
MUZIK=1 sh tools/tanitim/video/yap.sh kayit.m4a  # zemin müziğiyle (ses.py içinde yazılmıştır; seviye MUZIK_SEVIYE, dB, varsayılan -34)
python3 tools/tanitim/video/cek.py "${TMPDIR:-/tmp}/dc-tanitim" bak 0,3.2,15.9   # seçilen anlara bakmak için
```

1080×1350, 60 kare/sn (`KPS=30` ile 30), 44,7 sn; `dc-tanitim/dailycompiler-tanitim.mp4`.

| Dosya | İçinde |
|---|---|
| `zaman.js` | Sahne sırası, başlıklar ve bütün süreler. Çoğu değişiklik burada yapılır. |
| `icerik.js` | Yalnızca filmdeki sahneler: Bir sayıda neler var, Atölye, Benchmark. |
| `son.js` | Son sayfa: kedi ortadaki logonun üstüne atlar, sürtünür, patisiyle gösterir. |
| `video.js` | Kamera, ip, çizimin zamana göre kurulması |
| `sayfa.html` | Çerçeve ve başlık stilleri |
| `ses.py` | Sesler; anlar çizimden okunur, elle yazılmaz |
| `cek.py` | Kareleri çeker |

- Klavye kaydı yayıncıya aittir ve repoda durmaz. Başka bir kayıt kullanılırsa vuruş anları `tools/akis/daktilo.js` içindeki `VURUS` dizisinde, kesit `ses.py` içindeki `klavye()` işlevinde yenilenir.
- `video.js` daktilonun son tuşunu `_tus` ile bulur; `icerik.js` ve `son.js` sahnelerinde her blok `_blok` listesindeki saniyelerde çizilir. Sahne eklenip çıkarılınca `AYRIL`, `CIZ`, `FILM`, `SON` ve müziğin ölçüleri (`ses.py`, `muzik`) birlikte değişir: bir ölçü 2,4 sn; son akor (`GOSTER`) ölçü başına, zil bir vuruşa denk gelmelidir.

## Kartlar: `kartlar/`

```sh
python3 tools/tanitim/kartlar/cek.py          # 20 kart, PDF ve genel bakış
python3 tools/tanitim/kartlar/cek.py 8,18     # yalnızca bu kartlar (genel-bakis.jpg de bunlarla yenilenir)
```

Çıktı `dc-kartlar/`. Paylaşmadan önce yenilenecekler:

- **18. kart:** takvim tarihi (14 Ocak 2027)

8. kartın sayı, bulgu, kritik ve tarih rakamlarını `cek.py` her çalıştığında `data/inceleme/` dosyalarından hesaplar.
