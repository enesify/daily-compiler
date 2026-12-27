// LinkedIn kartları (1080×1350, 20 kart). Çizim motoru sitenin motorudur (tools/akis/motor.js); Hakkında sahneleri bu kartlardan doğdu.
// Paylaşmadan önce yenilenecek olgu: 18. karttaki takvim tarihi (README).
import * as m from '../../akis/motor.js';
const lg=document.querySelector('header.mast h1 svg'),VB=lg.getAttribute('viewBox'),DS=[...lg.querySelectorAll('path')].map(p=>p.getAttribute('d'));
const {C,L,S,F,E,PL,box,T,TT,G,rows,kedi,cay,arrow,hatch,arc,el,rr,R,dumbuhar}=m;
const [vx,vy,vw,vh]=VB.split(' ').map(Number);
const logo=(x,y,w,c='ink')=>G(x,y,0,w/vw,()=>{for(const d of DS)el('path',{d,fill:C[c]||c,transform:`translate(${-vx} ${-vy})`})});
const N=20;
const H=(a,o={})=>TT(70,150,a,88,{s:76,...o});
const not=(x,y,a,o={})=>TT(x,y,a,(o.s??38)*1.2,{s:38,c:'teal',...o});
const alt=(k,c='ink',c2='soft')=>{logo(70,1262,250,c);T(1010,1296,`${k}/${N}`,{s:34,a:'end',c:c2})};
const zemin=(y,x1=70,x2=1010,o={})=>L(x1,y,x2,y,{w:5,...o});
const golge=(x,y,rx,ry=12)=>{const p=[];for(let i=0;i<16;i++){const t=i/16*6.283;p.push([x+Math.cos(t)*rx,y+Math.sin(t)*ry])}F(p,{curve:true,w:0,hatch:{a:-14,gap:7,w:2.4,op:.6}})};
const sayfa=(x,y,w,h,r,fn,o={})=>G(x,y,r,1,()=>{box(0,0,w,h,{fill:'white',w:5,...o});fn&&fn(w,h)});
function gazete(x,y,w,h,r,o={}){sayfa(x,y,w,h,r,()=>{logo(w*.2,h*.045,w*.6);const k=w/600;L(w*.05,w*.13,w*.95,w*.13,{w:3*k+1});
  T(w*.05,w*.225,o.b1??'Gece olanlar,',{f:'News',s:w*.082,b:640});T(w*.05,w*.31,o.b2??'sabah tek sayfada',{f:'News',s:w*.082,b:640});
  const y0=w*.375,n=Math.floor((h-y0-14)/(24*k));rows(w*.05,y0,w*.27,n,24*k,{k:k,w:2.2*k+.6});rows(w*.365,y0,w*.27,n,24*k,{k:k,w:2.2*k+.6});
  box(w*.68,y0-10*k,w*.27,w*.2,{w:3,hatch:{a:-40,gap:9*k+2,w:2,op:.55}});if(h-y0>w*.3)rows(w*.68,y0+w*.25,w*.27,Math.max(1,Math.floor((h-y0-w*.25-14)/(24*k))),24*k,{k:k,w:2.2*k+.6})})}
const kalem=(x,y,r,s=1)=>G(x,y,r,s,()=>{F([[0,0],[34,-13],[34,13]],{fill:'white',w:4});F([[0,0],[11,-4],[11,4]],{fill:'ink',w:1,wob:0});box(34,-13,230,26,{fill:'teal',fop:.9,w:4});L(36,-3,262,-3,{w:2,c:'paper',op:.7});box(264,-13,34,26,{fill:'p2',w:4})});
const yildiz=(x,y,r,o={})=>{const p=[],a=rr(-.2,.2);for(let i=0;i<10;i++){const t=a-Math.PI/2+i*Math.PI/5,q=i%2?r*.45:r;p.push([x+Math.cos(t)*q,y+Math.sin(t)*q])}F(p,{w:4,wob:.8,...o})};
const kutucuk=(x,y,on)=>{box(x,y,38,38,{fill:'white',w:4});if(on)PL([[x+7,y+20],[x+17,y+31],[x+42,y-6]],{w:6,c:'teal',taper:.3})};
const capraz=(x,y,r)=>{L(x-r,y-r*.8,x+r,y+r*.8,{w:12,c:'red',taper:.4});L(x+r,y-r*.8,x-r,y+r*.8,{w:12,c:'red',taper:.4})};

const rk=(x,y,w,h,r)=>{const p=[];for(const[cx,cy,a]of[[x+w-r,y+r,-90],[x+w-r,y+h-r,0],[x+r,y+h-r,90],[x+r,y+r,180]])for(let i=0;i<=4;i++){const t=(a+i*22.5)*Math.PI/180;p.push([cx+Math.cos(t)*r,cy+Math.sin(t)*r])}const q=[];p.forEach((a,i)=>{q.push(a);const b=p[(i+1)%p.length],d=Math.hypot(b[0]-a[0],b[1]-a[1]),k=Math.floor(d/22);for(let j=1;j<k;j++)q.push([a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k])});return q};
window.cards={
1(){H(['Her sabah yapay zekânın','hazırladığı Türkçe','teknoloji gazetesi.']);
  // pencere ışığı
  zemin(1120,0,1080,{w:6});for(let i=0;i<5;i++)L(rr(0,300),1150+i*16,rr(500,1080),1150+i*16,{w:2,c:'rule'});
  golge(480,1132,400,16);gazete(120,640,690,470,-4,{});
  kedi(545,609,1.35,'uyku');T(735,452,'z',{s:44,c:'soft',r:-8});T(700,487,'z',{s:32,c:'soft',r:6});T(778,412,'z',{s:58,c:'soft',r:8});
  golge(925,1128,95,10);cay(920,1122,1.35);alt(1)},
2(){H(['Onlarca siteyi gezmeden','günün önemli haberleri.']);
  zemin(1180);golge(430,1190,270);
  const ys=[];let y=1172;for(let i=0;i<10;i++){const w=rr(330,470),h=rr(56,84),x=430-w/2+Math.sin(i*1.25)*(14+i*7);y-=h+3;G(x,y,rr(-2.4,2.4),1,()=>{box(0,0,w,h,{fill:'white',w:4.5});L(4,19,w-4,19,{w:2.6});for(let k=0;k<3;k++)E(14+k*14,10,3.6,3.6,{w:2.2});if(i%3==1)box(14,28,62,h-38,{w:2.4,hatch:{gap:7,w:1.8,op:.5}});rows(i%3==1?92:18,36,w-(i%3==1?120:50),h>70?2:1,20,{w:2.4})});ys.push([x+w/2,y])}
  const t=ys[ys.length-1];kedi(t[0],t[1]+4,.82,'on');
  // çalar saat
  G(845,1050,0,1,()=>{L(-62,92,-88,126,{w:9});L(62,92,88,126,{w:9});for(const s of[-1,1]){G(s*70,-104,s*32,1,()=>arc(0,0,42,34,180,360,{w:6}));G(s*70,-104,s*32,1,()=>L(-42,0,42,0,{w:6}))}E(0,0,112,112,{fill:'white',w:8});for(let i=0;i<12;i++){const a=i*Math.PI/6;L(Math.cos(a)*88,Math.sin(a)*88,Math.cos(a)*100,Math.sin(a)*100,{w:4,wob:.3})}L(0,0,-34,46,{w:8,taper:.3});L(0,0,-8,-78,{w:5,taper:.3});E(0,0,7,7,{fill:'ink',w:2})});
  for(const s of[-1,1])for(const k of[0,1])arc(845+s*(120+k*22),930,26,40,s>0?-50:130,s>0?50:230,{w:4,c:'soft'});
  not(690,560,['bu kadar sekme','açmanıza gerek yok']);arrow([[720,625],[690,665],[610,680]]);alt(2)},
3(){H(['Bir sayıda neler var?']);
  sayfa(270,225,540,975,-.6,(w,h)=>{logo(135,20,270);L(20,76,520,76,{w:3.4});['MANŞET','YAPAY ZEKÂ','GÜVENLİK','ATÖLYE'].forEach((s,i)=>T([24,122,252,372][i],103,s,{f:'Plex',b:600,s:19}));L(20,116,520,116,{w:2.6});
    box(20,134,330,60,{w:0});T(20,172,'Günün en önemli',{f:'News',b:640,s:39});T(20,212,'gelişmesi burada',{f:'News',b:640,s:39});rows(20,240,150,7,21,{});rows(196,240,150,7,21,{});L(183,232,183,372,{w:1.8,c:'rule'});
    rows(380,160,140,2,20);L(380,196,520,196,{w:1.8,c:'rule'});rows(380,216,140,2,20);L(380,252,520,252,{w:1.8,c:'rule'});for(let i=0;i<3;i++){T(380,300+i*34,['26','31','3'][i],{f:'News',b:640,s:26});rows(424,292+i*34,96,1,20)}
    box(20,402,500,104,{fill:'p2',w:0});L(20,402,20,506,{w:8,c:'teal',over:0});for(let i=0;i<3;i++){box(38,416+i*29,20,20,{fill:'teal',w:1});rows(70,427+i*29,rr(330,430),1,20)}
    for(let s=0;s<2;s++){const Y=540+s*158;L(20,Y,520,Y,{w:3.4});for(let k=0;k<3;k++){const X=20+k*172;L(X,Y+24,X+130,Y+24,{w:8,wob:.8,taper:.2});L(X,Y+42,X+90,Y+42,{w:8,wob:.8,taper:.2});rows(X,Y+66,150,4,20)}}
    L(20,860,520,860,{w:3.4});for(let i=0;i<4;i++){const q=[420,350,270,190][i];box(20,876+i*21,q,13,{fill:i?'rule':'teal',w:1.6})}});
  not(50,365,['manşet:','günün en','önemlisi'],{s:36});arrow([[150,455],[190,480],[276,432]]);
  not(835,360,['yaklaşan','tarihler'],{s:36});arrow([[880,415],[880,470],[806,512]]);
  not(40,700,['editörün','önerileri'],{s:36});arrow([[188,728],[228,718],[276,688]]);
  not(832,830,['bölümler:','AI, yazılım,','Java, güvenlik'],{s:34});arrow([[880,935],[860,985],[806,975]]);
  not(40,1050,['AI modellerinin','sıralaması'],{s:32});arrow([[205,1092],[240,1106],[276,1130]]);
  kedi(925,1210,.72,'sirt');zemin(1212,820,1010,{w:4});alt(3)},
4(){el('rect',{width:1080,height:1350,fill:C.ink});H(['Gece herkes uyurken','kaynaklar taranır.'],{c:'paper'});
  E(640,610,192,192,{fill:'paper',w:0});for(const[a,b,r]of[[520,560,24],[755,640,34],[700,490,20],[560,480,13]])E(a,b,r,r*.85,{w:3,c:'rule'});
  for(let i=0;i<26;i++){const x=rr(60,1020),y=rr(300,760);if(Math.hypot(x-640,y-610)>235&&!(x<560&&y<450)){const r=rr(4,9);L(x-r,y,x+r,y,{w:2.4,c:'paper',wob:0});L(x,y-r,x,y+r,{w:2.4,c:'paper',wob:0})}}
  const o={fill:'ink',c:'paper',w:4.5};
  box(40,900,190,330,o);F([[30,900],[135,815],[240,900]],o);box(250,850,170,380,o);box(275,800,34,50,o);
  box(700,905,170,325,o);box(885,850,160,380,o);F([[875,850],[965,770],[1055,850]],o);box(440,800,250,430,o);box(430,782,270,20,o);
  
  const pen=(x,y,on)=>box(x,y,46,58,on?{fill:'paper',c:'paper',w:4}:{c:'paper',w:3,op:.55});
  for(const[a,b]of[[70,940],[150,940],[70,1040],[150,1040],[280,900],[350,900],[280,1000],[350,1000],[280,1100],[725,950],[800,950],[725,1050],[800,1050],[915,900],[985,900],[915,1000],[985,1000],[470,1080],[600,1080]])pen(a,b);
  box(490,850,150,140,{fill:'paper',c:'paper',w:5});L(565,850,565,990,{w:4});L(490,915,640,915,{w:4});
  F([[600,960],[626,960],[634,982],[592,982]],{fill:'teal',w:0});
  // ay önünde kedi: çatıda
  kedi(600,784,1.08,'sirt');
  not(70,372,['son 24-48 saatin haberleri,','asıl kaynağından'],{c:'rule'});
  el('rect',{x:0,y:1226,width:1080,height:124,fill:C.ink});L(0,1228,1080,1228,{w:4,c:'paper'});alt(4,'paper','rule')},
5(){H(['Yazan bir insan değil,','bir yapay zekâ modeli.']);
  zemin(1190);
  // masa
  box(90,880,560,28,{fill:'p2',w:5});L(130,910,118,1188,{w:7});L(610,910,622,1188,{w:7});box(410,912,170,86,{w:4,fill:'white'});E(495,955,9,9,{w:4});
  // daktilo
  G(350,880,0,1,()=>{F([[-190,0],[-160,-120],[160,-120],[190,0]],{fill:'white',w:6});box(-175,-172,350,48,{fill:'p2',w:6});E(-190,-148,16,24,{fill:'ink',w:4});E(190,-148,16,24,{fill:'ink',w:4});
    F([[-120,-170],[-128,-430],[118,-440],[120,-170]],{fill:'white',w:5});T(-96,-372,'Bu sabah',{f:'News',b:640,s:42});rows(-96,-336,190,6,25,{});L(-150,-170,150,-170,{w:6});
    for(let r=0;r<3;r++)for(let k=0;k<9;k++)E(-128+k*32-r*3,-92+r*30,10,8,{w:3,fill:'paper'})});
  
  // sandalye ve kedi
  L(760,1010,745,1188,{w:7});L(930,1010,945,1188,{w:7});box(735,985,220,28,{fill:'p2',w:5});L(945,985,960,700,{w:8});F([[925,690],[975,690],[978,800],[930,800]],{fill:'p2',w:5});
  kedi(835,988,1.15,'on',true);
  not(655,430,['sandalye boş sayılır,','kedi de yazmıyor'],{s:38});arrow([[830,490],[850,560],[838,690]]);alt(5)},
6(){H(['Üç yapay zekâ editörü','yayından önce denetler.']);
  // sitedeki sahnenin duran hali (tools/akis/kartlar.js 6, gözler goz.js)
  golge(540,1138,215,11);sayfa(352,572,376,560,-1,()=>{logo(90,24,196);L(24,64,352,64,{w:4});L(24,94,316,94,{w:11,wob:.8,taper:.2});L(24,124,226,124,{w:11,wob:.8,taper:.2});
    rows(24,169,158,12,28,{w:2.6});box(203,157,150,101,{w:3.4,hatch:{a:-40,gap:12,w:2,op:.5}});rows(203,293,150,8,28,{w:2.6})});
  for(const[x,y,r,s,X,Y]of[[540,492,0,1.06,0,22],[238,742,-10,.9,20,9],[842,742,10,.9,-20,9]])G(x,y,r,s,()=>{for(const q of[-1,1]){E(q*70,0,54,48,{fill:'white',w:8});E(q*70+X,Y,17,19,{fill:'ink',w:0});E(q*70+X-6,Y-7,5,5,{fill:'white',w:0})}
    arc(0,-4,20,14,200,340,{w:7});L(-122,-10,-172,-32,{w:7});L(122,-10,172,-32,{w:7})});
  T(748,440,'Doğruluk',{s:60});not(748,492,['kaynakla','aynı mı?'],{s:42});
  T(205,868,'Okur',{s:60,a:'middle'});not(205,922,['Türkçesi','doğru mu?'],{s:42,a:'middle'});
  T(876,868,'Tasarım',{s:60,a:'middle'});not(876,922,['telefonda','düzgün mü?'],{s:42,a:'middle'});alt(6)},
7(){H(['Bu cümle yayına','böyle çıkmadı.']);
  golge(520,1130,400,14);sayfa(110,390,850,720,-1.5,(w,h)=>{T(60,75,'TASLAK · 19 ARALIK',{f:'Plex',b:600,s:27,c:'soft'});L(60,96,790,96,{w:3});
    TT(60,185,['Küçük bir rack cluster’ın','tedarik süresi 8 aydan','12 aya çıktı.'],84,{f:'News',s:64,b:560});
    const o={f:'News',s:64,b:560},q=T(0,-9999,'tedarik süresi ',o).getComputedTextLength(),q2=T(0,-9999,'tedarik süresi 8 aydan',o).getComputedTextLength(),q3=T(0,-9999,'12 aya çıktı',o).getComputedTextLength();
    L(60+q+8,250,60+q2+14,246,{w:6,c:'teal',taper:.4});L(52,334,66+q3,330,{w:6,c:'teal',taper:.4});
    not(60,470,['kaynak öyle demiyor:','8 ile 12 ay arasında sürüyor'],{s:54,r:0});S([[60,548],[300,556],[560,544],[706,552]],{w:5,c:'teal'});rows(60,610,720,3,30)});
  kalem(775,1010,-30,.85);
  not(110,1190,['yayından önce doğruluk editörü yakaladı'],{s:38,c:'soft'});alt(7)},
8(){const r=window.RAKAM;H([`${r.sayi} sayıda`,`${r.bulgu} editör bulgusu.`]); // rakamlar data/inceleme'den, cek.py hesaplar
  not(70,322,[`her sayıda ortalama ${r.ort} tane:`],{s:42});
  for(let r=0;r<2;r++)for(let k=0;k<4;k++){const x=110+k*232,y=420+r*300;for(let i=0;i<4;i++)L(x+i*38+rr(-3,3),y+rr(-8,8),x+i*38+rr(-6,6),y+210+rr(-8,8),{w:10,taper:.5,wob:2});L(x-26,y+165+rr(-10,10),x+142,y+42+rr(-10,10),{w:10,c:'teal',taper:.5,wob:2})}
  kalem(720,1085,18,.95);
  not(70,1075,['yanlış tarih, eksik sürüm,','kötü çeviri, taşan tablo.',`çoğu küçük, ${r.kritik} tanesi kritik.`],{s:42,c:'ink'});
  T(1010,1240,`${r.aralik} arası`,{s:28,a:'end',c:'soft'});alt(8)},
9(){H(['Herkesin bildiği terimler','zorla çevrilmez.']);
  const y=1090;F([[0,1230],[0,y+30],[200,y-10],[520,y],[820,y-24],[1080,y+6],[1080,1230]],{fill:'p2',curve:false,w:0});S([[0,y+30],[200,y-10],[520,y],[820,y-24],[1080,y+6]],{w:6});
  for(let i=0;i<22;i++){const x=rr(20,1060),z=rr(y+40,1215);S([[x,z],[x-4,z-14]],{w:3,c:'soft'});S([[x+6,z],[x+10,z-16]],{w:3,c:'soft'})}
  E(800,1100,70,16,{fill:'ink',w:3});L(800,1098,800,560,{w:7});F([[803,562],[985,610],[803,672]],{fill:'teal',w:5});T(828,632,'{ }',{f:'Mono',s:46,c:'paper'});
  E(490,1072,24,24,{fill:'white',w:5});for(const[a,b]of[[-8,-6],[6,-8],[0,4],[-10,8]])E(490+a,1072+b,1.6,1.6,{w:2});
  kedi(300,1096,1.35,'pati',true);
  const l=[['kod golfü','code golf'],['el sıkışma','handshake'],['durumsuz','stateless']];
  l.forEach((q,i)=>{const Y=400+i*82;const t=T(70,Y,q[0],{s:50,c:'ink'});const w=t.getComputedTextLength();L(62,Y-12,78+w,Y-19,{w:4,c:'teal',taper:.4});T(70+w+34,Y,q[1],{s:50})});
  not(70,665,['yapay zekâ böyle çevirmişti,','artık yasaklı listede'],{s:40});alt(9)},
10(){H(['Her haberin altında','kaynağı durur.']);
  sayfa(90,360,560,560,-2,(w,h)=>{T(40,76,'Bir haber başlığı',{f:'News',b:640,s:50});rows(40,120,230,11,29);rows(296,120,226,11,29);L(40,456,520,456,{w:2.4,c:'rule'});T(40,506,'Kaynak:',{f:'Plex',b:600,s:32,c:'soft'});T(158,506,'asıl metin',{f:'Plex',b:600,s:32,c:'teal'})});
  // ip
  S([[262,862],[330,872],[390,868],[470,900],[600,1000],[520,1080],[380,1040],[420,960],[600,1030],[700,1130],[790,1130]],{w:6,c:'teal',taper:.3,wob:2});
  zemin(1190);golge(815,1192,110,8);
  E(815,1120,72,70,{fill:'paper',w:6,c:'teal'});for(let i=0;i<6;i++)arc(815+rr(-8,8),1120+rr(-8,8),66,20+i*8,-20+i*31,150+i*31,{w:3.6,c:'teal'});
  kedi(560,1186,1.2,'on');
  not(705,470,['ipin ucu','okurda:','inanmazsanız','çekin, bakın'],{s:46});arrow([[790,685],[780,790],[700,880],[530,915]]);alt(10)},
11(){H(['Doğrulanmadıysa','üstünde yazar.']);
  sayfa(110,560,830,560,1.2,(w,h)=>{rows(60,400,700,4,32);T(60,345,'Şirketin yeni modeli rekor kırdı',{f:'News',b:640,s:46});
    G(70,60,-4,1,()=>{box(0,0,600,84,{w:7,c:'teal'});T(24,59,'DOĞRULANMAMIŞ İDDİA',{f:'Plex',b:600,s:49,c:'teal',ls:2})});
    G(250,170,3,1,()=>{box(0,0,540,74,{w:6,c:'ink'});T(22,52,'ŞİRKETİN KENDİ BEYANI',{f:'Plex',b:600,s:43,ls:2})})});
  // damga
  G(780,560,14,1,()=>{F([[-26,-190],[26,-190],[34,-140],[18,-70],[60,-40],[-60,-40],[-18,-70],[-34,-140]],{fill:'ink',curve:true,w:3});box(-112,-44,224,40,{fill:'p2',w:6});box(-104,-4,208,16,{fill:'teal',w:4})});
  for(const[a,b,c,d]of[[640,470,600,440],[634,520,588,516],[925,520,972,500]])L(a,b,c,d,{w:5,c:'soft'});
  not(110,390,['rekoru onlar söyler,','etiketi biz basarız'],{s:42});alt(11)},
12(){H(['Yayından önce','bir insan okumuyor.']);
  sayfa(120,520,620,640,-3,(w,h)=>{T(40,80,'Hata olabilir',{f:'News',b:640,s:62});rows(40,130,540,15,32)});
  // büyüteç ve kedi gözü
  L(770,960,960,1165,{w:34,taper:.1});L(772,962,955,1160,{w:6,c:'soft',taper:.2});
  E(640,820,205,205,{fill:'ink',w:16});E(640,820,184,184,{w:3,c:'rule'});
  E(640,825,122,88,{fill:'paper',w:3,c:'paper'});E(640,825,30,80,{fill:'ink',w:3});E(655,790,11,14,{fill:'paper',w:0});arc(560,760,150,140,190,230,{w:8,c:'paper',op:.8});
  not(70,340,['Hakkında sayfasında da böyle yazıyor.','Haber sizin için önemliyse kaynağa bakın.'],{s:40});alt(12)},
13(){H(['Gündüz açık,','gece koyu.']);
  const x=330,y=380,w=420,h=800,r=[[x+30,y],[x+w-30,y],[x+w,y+30],[x+w,y+h-30],[x+w-30,y+h],[x+30,y+h],[x,y+h-30],[x,y+30]];
  golge(540,1192,260,10);F(rk(x,y,w,h,44),{fill:'white',curve:true,w:0});
  el('path',{d:`M${x+w-2} ${y+106}V${y+h-44}Q${x+w-2} ${y+h-2} ${x+w-44} ${y+h-2}H${x+44}Q${x+2} ${y+h-2} ${x+2} ${y+h-44}V${y+h-66}Z`,fill:C.ink});
  S(rk(x,y,w,h,44),{closed:true,w:10,taper:.05,wob:.8});box(x+150,y+18,120,24,{fill:'ink',w:2});
  logo(x+40,y+70,250);L(x+30,y+124,x+300,y+124,{w:3});T(x+30,y+176,'Günün manşeti',{f:'News',b:640,s:44});rows(x+30,y+215,300,3,28);rows(x+30,y+299,240,3,28);rows(x+30,y+383,180,3,28);rows(x+30,y+467,110,3,28);
  rows(x+300,y+383,90,3,28,{c:'paper'});rows(x+232,y+467,158,3,28,{c:'paper'});rows(x+165,y+551,225,3,28,{c:'paper'});rows(x+100,y+635,290,4,28,{c:'paper'});
  E(165,520,62,62,{fill:'white',w:7});for(let i=0;i<10;i++){const a=i*.628;L(165+Math.cos(a)*84,520+Math.sin(a)*84,165+Math.cos(a)*(112+i%2*14),520+Math.sin(a)*(112+i%2*14),{w:6})}
  F([[935,900],[880,930],[862,990],[888,1048],[948,1068],[1000,1044],[950,1030],[920,985],[922,935]],{fill:'ink',curve:true,w:4});for(const[a,b,s]of[[840,900,16],[1000,950,12],[985,860,18]])yildiz(a,b,s,{fill:'teal',w:2});
  not(70,720,['Pazar dahil,','her gün'],{s:42});not(800,640,['aynı sayfa,','iki tema'],{s:42});kedi(175,1190,.95,'on');zemin(1192,70,300,{w:4});alt(13)},
14(){H(['Acil yamalar','ayrı kutuda.']);
  sayfa(80,400,600,740,-1.2,(w,h)=>{L(6,4,6,h-4,{w:12,c:'teal',over:0});T(44,74,'ACİL ÖNLEMLER',{f:'Plex',b:600,s:44,c:'teal',ls:2});
    const a=['Hangi ürün?','Hangi sürüm?','Ne yapmalı?'];a.forEach((s,i)=>{const Y=140+i*195;kutucuk(46,Y,i<2);T(112,Y+34,s,{s:52});rows(112,Y+76,430,3,28)})});
  // kilit
  G(865,820,5,1,()=>{S([[-70,-70],[-72,-170],[-40,-232],[20,-240],[66,-200],[72,-150]],{w:30,taper:.1});S([[-70,-70],[-72,-170],[-40,-232],[20,-240],[66,-200],[72,-150]],{w:12,c:'paper',taper:.1,wob:.6});
    box(-115,-75,230,200,{fill:'teal',w:8});E(0,5,24,24,{fill:'ink',w:3});F([[-11,14],[11,14],[18,70],[-18,70]],{fill:'ink',w:3});
    G(52,-28,-28,1,()=>{box(-58,-17,116,34,{fill:'paper',w:4});box(-18,-17,36,34,{w:3});for(const q of[-8,0,8])E(q,0,1.6,1.6,{w:2})})});
  not(722,1040,['okurdan iş bekleyen','açıklar burada'],{s:34});alt(14)},
15(){H(['Atölye: her gün','denenecek bir yöntem.']);
  box(90,340,900,560,{fill:'white',w:6});for(let i=0;i<16;i++)for(let j=0;j<9;j++)E(130+i*55,385+j*60,2,2,{w:2.4,c:'rule'});
  // çekiç
  G(215,430,-8,1,()=>{box(-14,20,28,300,{fill:'p2',w:5});F([[-78,-36],[50,-36],[86,-10],[50,22],[-78,22]],{fill:'ink',w:4})});
  // anahtar
  G(395,430,6,1,()=>{F([[-20,60],[-52,20],[-46,-30],[-18,-52],[-18,-6],[18,-6],[18,-52],[46,-30],[52,20],[20,60],[20,270],[44,310],[0,350],[-44,310],[-20,270]],{fill:'p2',w:5});E(0,308,13,13,{fill:'white',w:4})});
  // testere
  G(600,775,-6,1,()=>{const p=[[0,0],[250,-28],[250,30]];const d=[];for(let i=10;i>=0;i--){d.push([i*25,60-(10-i)*0]);d.push([i*25-12,80])}F([[0,0],[262,-10],[262,34],...d.slice(1)],{fill:'white',w:4,wob:.6});F([[-96,-26],[0,-10],[4,76],[-84,96],[-112,40]],{fill:'teal',curve:true,w:5});E(-54,36,24,26,{fill:'white',w:4})});
  // etiketler
  L(870,390,870,430,{w:3});G(800,430,3,1,()=>{box(0,0,150,96,{fill:'ink',w:4});T(24,64,'>_',{f:'Mono',s:52,c:'paper'})});
  L(850,560,850,592,{w:3});G(765,592,-4,1,()=>{box(0,0,170,110,{fill:'paper',w:4});T(26,72,'{ }',{f:'Mono',s:54,c:'teal'})});
  box(50,1010,980,36,{fill:'p2',w:6});L(120,1048,110,1200,{w:9});L(960,1048,970,1200,{w:9});
  sayfa(170,930,230,76,0,()=>{for(let i=0;i<3;i++){T(18+0,28+i*21,(i+1)+'.',{s:22,c:'teal'});rows(46,20+i*21,150,1,20)}});
  kedi(620,1010,.62,'uyku');cay(860,1008,.6);
  not(170,1110,['adımlarıyla, örneğiyle,','birkaç dakikada okunur'],{s:44});alt(15)},
16(){H(['Modeller sıraya dizilir,','yorum okura kalır.']);
  const s=['Zekâ','Kodlama','Maliyet','Süre'];s.forEach((q,i)=>{const x=70+i*240;G(x,350,0,1,()=>{box(0,0,215,72,{fill:i?'white':'teal',w:5});T(107,50,q,{s:42,a:'middle',c:i?'ink':'paper'})})});
  const W=[800,742,690,655,560,505,420];W.forEach((w,i)=>{const y=620+i*82;T(112,y+42,String(i+1),{s:44,a:'end',c:'soft'});box(135,y,w,52,{fill:i?'white':'teal',w:5,hatch:i?{a:-45,gap:13,w:2.2,op:.45}:undefined})});
  L(135,600,135,1200,{w:6});kedi(800,622,.86,'on');
  not(620,1130,['bağımsız tablolardan,','her sekmede ilk 20'],{s:42});alt(16)},
17(){H(['GitHub’dan da','her gün birkaç repo.']);
  zemin(1180);golge(480,1190,360,12);
  // kutu ve içinden bakan kedi
  kedi(480,1010,1.7,'on');
  F([[200,820],[760,820],[738,1176],[222,1176]],{fill:'white',w:7});F([[200,820],[90,740],[330,752],[400,820]],{fill:'p2',w:6});F([[760,820],[880,745],[640,752],[560,820]],{fill:'p2',w:6});
  L(215,836,745,836,{w:3,c:'rule'});T(480,1000,'repo',{f:'Mono',s:86,a:'middle'});rows(330,1050,300,2,30);
  for(const[a,b,r,f]of[[150,520,40,1],[300,440,26,0],[720,430,34,1],[860,560,48,0],[930,400,24,1],[200,650,22,1],[800,680,24,1],[600,370,22,0]])yildiz(a,b,r,{fill:f?'teal':'white'});
  not(822,950,['ne işe','yaradığıyla','birlikte'],{s:40});arrow([[812,985],[785,1000],[756,1000]]);alt(17)},
18(){H(['Yaklaşan tarihler','takvimde bekler.']);
  zemin(1180);golge(420,1190,300,12);
  box(150,430,540,740,{fill:'p2',w:6});sayfa(140,410,540,740,-1,(w,h)=>{box(0,0,w,120,{fill:'teal',w:6});T(w/2,84,'OCAK',{f:'Plex',b:600,s:70,a:'middle',c:'paper',ls:10});for(const x of[110,430]){E(x,8,17,17,{fill:'ink',w:3});arc(x,-14,15,34,180,360,{w:8})}
    T(w/2,450,'14',{f:'News',b:600,s:330,a:'middle'});T(w/2,565,'Perşembe',{f:'News',i:true,s:50,a:'middle',c:'soft'});rows(70,615,400,3,32)});
  E(408,755,232,172,{w:9,c:'teal'});F([[618,1150],[680,1150],[678,1088]],{fill:'white',w:5});
  not(728,560,['ücretsiz deneme','ne zaman bitiyor,','yama ne zamana','yetişmeli?'],{s:37});arrow([[770,735],[740,780],[660,770]]);kedi(860,1182,1.15,'sirt');alt(18)},
19(){H(['Reklam yok.','Üyelik yok.','Çerez yok.']);
  G(250,585,-10,1,()=>{F([[-60,-34],[90,-110],[90,110],[-60,34]],{fill:'white',w:7});box(-112,-34,52,68,{fill:'ink',w:5});F([[-40,42],[-6,52],[8,120],[-26,124]],{fill:'p2',w:5});for(const[a,b]of[[-60,-34],[0,0],[60,34]])L(116,a*.7,160,a*1.3,{w:7,c:'soft'})});capraz(270,585,150);
  sayfa(600,450,330,270,3,()=>{T(28,60,'E-posta',{s:38});box(28,78,270,50,{w:4});T(28,172,'Şifre',{s:38});box(28,190,270,50,{w:4});for(let i=0;i<5;i++)E(52+i*24,215,5,5,{fill:'ink',w:1})});capraz(765,585,150);
  // ısırılmış kurabiye
  F([[420,900],[510,910],[560,960],[530,985],[545,1020],[515,1040],[530,1075],[570,1090],[540,1150],[450,1190],[350,1170],[290,1100],[292,1000],[340,925]],{fill:'white',curve:true,w:7});for(const[a,b,r]of[[380,980,17],[460,960,13],[350,1070,14],[440,1050,18],[420,1130,13],[490,1110,11]])E(a,b,r,r*.85,{fill:'ink',w:2});for(const[a,b]of[[600,1000],[625,1040],[598,1070],[650,1010]])E(a,b,5,4,{fill:'ink',w:1});
  kedi(810,1190,1.2,'on',true);zemin(1192,660,1010,{w:4});not(690,865,['kurabiyeyi','ben yemedim'],{s:42});alt(19)},
20(){H(['Yarın sabah','yenisi kapıda.']);
  // kapı
  box(330,330,430,760,{fill:'white',w:8});box(372,372,346,676,{fill:'teal',fop:.92,w:6});box(412,412,116,230,{w:4,c:'paper'});box(562,412,116,230,{w:4,c:'paper'});box(412,700,116,290,{w:4,c:'paper'});box(562,700,116,290,{w:4,c:'paper'});E(695,690,15,15,{fill:'paper',w:4});box(490,655,110,24,{fill:'paper',w:3});
  L(0,1090,330,1090,{w:6});L(760,1090,1080,1090,{w:6});
  F([[300,1100],[800,1100],[850,1165],[250,1165]],{fill:'p2',w:5,hatch:{a:0,gap:10,w:2,op:.4}});
  G(420,1062,-7,1,()=>{box(0,0,270,80,{fill:'white',w:5});logo(28,18,170);L(16,50,250,50,{w:3});rows(18,64,230,1,18);S([[270,0],[288,20],[288,58],[270,80]],{w:5})});
  kedi(200,1150,1.25,'sirt');
  G(905,1088,0,1,()=>{F([[-55,0],[-68,-96],[68,-96],[55,0]],{fill:'p2',w:6});box(-76,-118,152,26,{fill:'white',w:5});for(const[a,b,c,d]of[[-20,-118,-70,-250],[0,-118,0,-300],[20,-118,66,-262],[-8,-118,-34,-330]]){S([[a,b],[(a+c)/2+8,(b+d)/2],[c,d]],{w:5});for(const t of[.5,.75,1])for(const q of[-1,1]){const x=a+(c-a)*t,y=b+(d-b)*t;F([[x,y],[x+q*26,y-20],[x+q*38,y-2],[x+q*18,y+8]],{fill:'ink',curve:true,w:2})}}});
  T(540,1228,'dailycompiler.com',{s:62,a:'middle',c:'teal'});logo(70,1276,190);T(1010,1302,`20/${N}`,{s:34,a:'end',c:'soft'})}
};
window.kart=k=>{document.querySelectorAll('svg[data-kart]').forEach(e=>e.remove());const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.dataset.kart=k;s.setAttribute('width',1080);s.setAttribute('height',1350);document.querySelector('.akis').appendChild(s);m.start(s,+k);cards[k]()};
window.hazir=Promise.all(['600 20px Newsreader','italic 400 20px Newsreader','600 20px "IBM Plex Sans Condensed"','500 20px "IBM Plex Mono"','400 20px Mansalva'].map(f=>document.fonts.load(f,'ağıİşŞ{}a'))).then(()=>Object.keys(cards));
