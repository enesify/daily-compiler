// Bütün film tek saatten çalışır (sn). Sesler de buradaki anlara yerleşir (ses.py, anlar.json üzerinden okur).
// G sahneler arası yükseklik, KAY kameranın kayma süresi, ACIL açılış filminin gecikmesi, HIZ kapanış filminin hızı.
// AYRIL kameranın sahneden ayrıldığı an, FILM kapanış filminin başı, IMZA kameranın son, boş sayfaya indiği an (logo ve adres köşeden ortaya büyür), SON toplam süre, CIZ sahnelerin çizim süresi.
// SAHNE: [tools/akis/kartlar.js sahne numarası (adı olanlar filme özel: icerik.js, son.js), başlık satırları, gece mi, başlığın gecikmesi]
export const G=1500,KAY=.9,ACIL=.3,HIZ=1.32;
export const AYRIL=[3.4,8.4,12.5,17.5,21.9,25.6,29.4,38.4];
export const FILM=30.65,SON=44.7,IMZA=AYRIL.at(-1);
export const SAHNE=[[1,['Her sabah yapay zekânın','hazırladığı Türkçe','teknoloji gazetesi.']],[5,['Haberleri','yapay zekâ yazar.']],
 [6,['Her haber','üç yapay zekânın','kontrolünden geçer.']],['icerik',['Bir sayıda neler var?']],['atolye',['Atölye: her gün','denenecek bir yöntem.']],['benchmark',['Benchmark: modellerin','güncel sıralaması.']],[19,['Reklam, üyelik,','çerez yok.']],[20,['Yarın sabah','yenisi kapıda.']],['son',['Daha fazlası için'],0,1.05]];
export const bas=k=>k?AYRIL[k-1]+.32:-9; // çizimin başladığı an
export const CIZ=[0,1.35,1.5,3,2.6,2.05,2,.95,2];
export const SIRA=Object.fromEntries(SAHNE.map((s,i)=>[s[0],i])); // sahne adı ya da numarası → filmdeki sırası
