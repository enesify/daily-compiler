// Bütün film tek saatten çalışır (sn). Sesler de buradaki anlara yerleşir (ses.py, anlar.json üzerinden okur).
// G sahneler arası yükseklik, KAY kameranın kayma süresi, ACIL açılış filminin gecikmesi, HIZ kapanış filminin hızı.
// AYRIL kameranın sahneden ayrıldığı an, FILM kapanış filminin başı, IMZA kameranın son, boş sayfaya indiği an (logo ve adres köşeden ortaya büyür), SON toplam süre, CIZ sahnelerin çizim süresi.
// SAHNE: [tools/akis/kartlar.js sahne numarası, başlık satırları, gece mi]
export const G=1500,KAY=.9,ACIL=.3,HIZ=1.25;
export const AYRIL=[3.4,6.7,11.7,15.8,21.7,25.5];
export const FILM=26.75,SON=38.9,IMZA=35.4;
export const SAHNE=[[1,['Her sabah yapay zekânın','hazırladığı Türkçe','teknoloji gazetesi.']],[4,['Gece kaynaklar','taranır.'],1],[5,['Haberleri','yapay zekâ yazar.']],
 [6,['Her haber','üç yapay zekânın','kontrolünden geçer.']],[7,['Yanlışlar yayından','önce düzeltilir.']],[19,['Reklam, üyelik,','çerez yok.']],[20,['Yarın sabah','yenisi kapıda.']]];
export const bas=k=>k?AYRIL[k-1]+.32:-9; // çizimin başladığı an
export const CIZ=[0,1.25,1.35,1.5,1.6,2,.95];
