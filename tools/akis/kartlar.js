// Hakkında sahnelerinin çizimleri. Anahtar = sahne numarası (build.py AKIS). Koordinatlar 1080×1350'lik LinkedIn kartından gelir; sayfada viewBox ile kırpılır.
import * as m from './motor.js';
import {film} from './film.js';
import {itme} from './yumak.js';
import {gozler} from './goz.js';
// Logo, sayfanın üst logosundan okunur; ayrı kopyası yoktur.
const lg=document.querySelector('header.mast h1 svg'),VB=lg.getAttribute('viewBox'),DS=[...lg.querySelectorAll('path')].map(p=>p.getAttribute('d'));
const {C,L,S,F,E,PL,box,T,TT,G,rows,kedi,cay,arrow,hatch,arc,el,rr,R,dumbuhar}=m;
const [vx,vy,vw,vh]=VB.split(' ').map(Number);
const logo=(x,y,w,c='ink')=>G(x,y,0,w/vw,()=>{for(const d of DS)el('path',{d,fill:C[c]||c,transform:`translate(${-vx} ${-vy})`})});
const lg0=()=>m.tuval();
const H=()=>{};
const not=(x,y,a,o={})=>TT(x,y,a,(o.s??38)*1.2,{s:38,c:'teal',...o});
const alt=()=>{};
const zemin=(y,x1=70,x2=1010,o={})=>L(x1,y,x2,y,{w:5,...o});
const golge=(x,y,rx,ry=12)=>{const p=[];for(let i=0;i<16;i++){const t=i/16*6.283;p.push([x+Math.cos(t)*rx,y+Math.sin(t)*ry])}F(p,{curve:true,w:0,hatch:{a:-14,gap:7,w:2.4,op:.6}})};
const sayfa=(x,y,w,h,r,fn,o={})=>G(x,y,r,1,()=>{box(0,0,w,h,{fill:'white',w:5,...o});fn&&fn(w,h)});
function gazete(x,y,w,h,r,o={}){sayfa(x,y,w,h,r,()=>{logo(w*.2,h*.045,w*.6);const k=w/600;L(w*.05,w*.13,w*.95,w*.13,{w:3*k+1});
  T(w*.05,w*.225,o.b1??'Gece olanlar,',{f:'News',s:w*.082,b:640});T(w*.05,w*.31,o.b2??'sabah tek sayfada',{f:'News',s:w*.082,b:640});
  const y0=w*.375,n=Math.floor((h-y0-14)/(24*k));rows(w*.05,y0,w*.27,n,24*k,{k:k,w:2.2*k+.6});rows(w*.365,y0,w*.27,n,24*k,{k:k,w:2.2*k+.6});
  box(w*.68,y0-10*k,w*.27,w*.2,{w:3,hatch:{a:-40,gap:9*k+2,w:2,op:.55}});if(h-y0>w*.3)rows(w*.68,y0+w*.25,w*.27,Math.max(1,Math.floor((h-y0-w*.25-14)/(24*k))),24*k,{k:k,w:2.2*k+.6})})}
const gozluk=(x,y,r,s)=>G(x,y,r,s,()=>{for(const q of[-1,1])E(q*70,0,54,48,{fill:'white',w:8});arc(0,-4,20,14,200,340,{w:7});L(-122,-10,-172,-32,{w:7});L(122,-10,172,-32,{w:7})});
const kalem=(x,y,r,s=1)=>G(x,y,r,s,()=>{F([[0,0],[34,-13],[34,13]],{fill:'white',w:4});F([[0,0],[11,-4],[11,4]],{fill:'ink',w:1,wob:0});box(34,-13,230,26,{fill:'teal',fop:.9,w:4});L(36,-3,262,-3,{w:2,c:'paper',op:.7});box(264,-13,34,26,{fill:'p2',w:4})});
const yildiz=(x,y,r,o={})=>{const p=[],a=rr(-.2,.2);for(let i=0;i<10;i++){const t=a-Math.PI/2+i*Math.PI/5,q=i%2?r*.45:r;p.push([x+Math.cos(t)*q,y+Math.sin(t)*q])}F(p,{w:4,wob:.8,...o})};
const kutucuk=(x,y,on)=>{box(x,y,38,38,{fill:'white',w:4});if(on)PL([[x+7,y+20],[x+17,y+31],[x+42,y-6]],{w:6,c:'teal',taper:.3})};
const capraz=(x,y,r)=>{const o=m.tuval().ownerSVGElement||m.tuval(),n=o._ops.length;L(x-r,y-r*.8,x+r,y+r*.8,{w:12,c:'red',taper:.4});L(x+r,y-r*.8,x-r,y+r*.8,{w:12,c:'red',taper:.4});o._ops[n]._dur=260}; // _dur: önceki çizimler biter, bu kadar beklenir

const rk=(x,y,w,h,r)=>{const p=[];for(const[cx,cy,a]of[[x+w-r,y+r,-90],[x+w-r,y+h-r,0],[x+r,y+h-r,90],[x+r,y+r,180]])for(let i=0;i<=4;i++){const t=(a+i*22.5)*Math.PI/180;p.push([cx+Math.cos(t)*r,cy+Math.sin(t)*r])}const q=[];p.forEach((a,i)=>{q.push(a);const b=p[(i+1)%p.length],d=Math.hypot(b[0]-a[0],b[1]-a[1]),k=Math.floor(d/22);for(let j=1;j<k;j++)q.push([a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k])});return q};
export const cards={
1(){H(['Her sabah yapay zekânın','hazırladığı Türkçe','teknoloji gazetesi.']);
  // pencere ışığı
  zemin(1120,136,1080,{w:6});for(let i=0;i<5;i++)L(rr(150,380),1150+i*16,rr(500,1080),1150+i*16,{w:2,c:'rule'});
  golge(496,1132,340,16);gazete(120,640,690,470,-4,{});
  kedi(545,609,1.35,'uyku');const svg=lg0(),z0=svg._ops.length;T(735,452,'z',{s:44,c:'soft',r:-8});T(700,487,'z',{s:32,c:'soft',r:6});T(778,412,'z',{s:58,c:'soft',r:8});const zler=svg._ops.slice(z0);
  golge(925,1128,95,10);cay(920,1122,1.35);svg._film=itme(svg,{kx:545,ky:609,k:1.35,zler})},
3(){H(['Bir sayıda neler var?']);
  sayfa(270,225,540,975,-.6,(w,h)=>{logo(135,20,270);L(20,76,520,76,{w:3.4});['MANŞET','YAPAY ZEKÂ','GÜVENLİK'].forEach((s,i)=>T([24,158,340][i],106,s,{f:'Plex',b:600,s:26}));L(20,116,520,116,{w:2.6});
    box(20,134,330,60,{w:0});T(20,172,'Günün en önemli',{f:'News',b:640,s:39});T(20,212,'gelişmesi burada',{f:'News',b:640,s:39});rows(20,240,150,7,21,{});rows(196,240,150,7,21,{});L(183,232,183,372,{w:1.8,c:'rule'});
    rows(380,160,140,2,20);L(380,196,520,196,{w:1.8,c:'rule'});rows(380,216,140,2,20);L(380,252,520,252,{w:1.8,c:'rule'});for(let i=0;i<3;i++){T(380,300+i*34,['26','31','3'][i],{f:'News',b:640,s:26});rows(424,292+i*34,96,1,20)}
    box(20,402,500,104,{fill:'p2',w:0});L(20,402,20,506,{w:8,c:'teal',over:0});for(let i=0;i<3;i++){box(38,416+i*29,20,20,{fill:'teal',w:1});rows(70,427+i*29,rr(330,430),1,20)}
    for(let s=0;s<2;s++){const Y=540+s*158;L(20,Y,520,Y,{w:3.4});for(let k=0;k<3;k++){const X=20+k*172;L(X,Y+24,X+130,Y+24,{w:8,wob:.8,taper:.2});L(X,Y+42,X+90,Y+42,{w:8,wob:.8,taper:.2});rows(X,Y+66,150,4,20)}}
    L(20,860,520,860,{w:3.4});for(let i=0;i<4;i++){const q=[420,350,270,190][i];box(20,876+i*21,q,13,{fill:i?'rule':'teal',w:1.6})}});
  not(34,350,['manşet:','günün en','önemlisi'],{s:43});arrow([[150,462],[190,488],[276,436]]);
  not(832,770,['bölümler:','AI, yazılım,','Java,','güvenlik'],{s:43});arrow([[880,945],[862,992],[806,978]]);
  not(34,1000,['AI','modellerinin','sıralaması'],{s:43});arrow([[196,1112],[232,1128],[276,1132]]);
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
  // üç gözlük aynı sayfaya bakar; gözleri filmle açılır, okur, birlikte kırpar (goz.js)
  golge(540,1138,215,11);sayfa(352,572,376,560,-1,(w,h)=>{logo(90,24,196);L(24,64,352,64,{w:4});L(24,94,316,94,{w:11,wob:.8,taper:.2});L(24,124,226,124,{w:11,wob:.8,taper:.2});
    rows(24,169,158,12,28,{w:2.6});box(203,157,150,101,{w:3.4,hatch:{a:-40,gap:12,w:2,op:.5}});rows(203,293,150,8,28,{w:2.6})});
  const yer=[[540,492,0,1.06],[238,742,-10,.9],[842,742,10,.9]],svg=lg0();yer.forEach(q=>gozluk(...q));
  T(748,440,'Doğruluk',{s:60});not(748,492,['kaynakla','aynı mı?'],{s:42});
  T(205,868,'Okur',{s:60,a:'middle'});not(205,922,['Türkçesi','doğru mu?'],{s:42,a:'middle'});
  T(876,868,'Tasarım',{s:60,a:'middle'});not(876,922,['telefonda','düzgün mü?'],{s:42,a:'middle'});
  svg._film=gozler(svg,yer);alt(6)},
7(){H(['Bu cümle yayına','böyle çıkmadı.']);
  golge(520,1130,400,14);sayfa(110,390,850,720,-1.5,(w,h)=>{T(60,75,'TASLAK · 19 ARALIK',{f:'Plex',b:600,s:27,c:'soft'});L(60,96,790,96,{w:3});
    TT(60,185,['Küçük bir rack cluster’ın','tedarik süresi 8 aydan','12 aya çıktı.'],84,{f:'News',s:64,b:560});
    const o={f:'News',s:64,b:560},q=T(0,-9999,'tedarik süresi ',o).getComputedTextLength(),q2=T(0,-9999,'tedarik süresi 8 aydan',o).getComputedTextLength(),q3=T(0,-9999,'12 aya çıktı',o).getComputedTextLength();
    L(60+q+8,250,60+q2+14,246,{w:6,c:'teal',taper:.4});L(52,334,66+q3,330,{w:6,c:'teal',taper:.4});
    not(60,470,['kaynak öyle demiyor:','8 ile 12 ay arasında sürüyor'],{s:54,r:0});S([[60,548],[300,556],[560,544],[706,552]],{w:5,c:'teal'});rows(60,610,720,3,30)});
  kalem(775,1010,-30,.85);
  not(110,1190,['yayından önce doğruluk editörü yakaladı'],{s:38,c:'soft'});alt(7)},
10(){H(['Her haberin altında','kaynağı durur.']);
  sayfa(90,360,560,560,-2,(w,h)=>{T(40,76,'Bir haber başlığı',{f:'News',b:640,s:50});rows(40,120,230,11,29);rows(296,120,226,11,29);L(40,456,520,456,{w:2.4,c:'rule'});T(40,506,'Kaynak:',{f:'Plex',b:600,s:32,c:'soft'});T(158,506,'asıl metin',{f:'Plex',b:600,s:32,c:'teal'})});
  // ip
  S([[262,862],[330,872],[390,868],[470,900],[600,1000],[520,1080],[380,1040],[420,960],[600,1030],[700,1130],[790,1130]],{w:6,c:'teal',taper:.3,wob:2});
  zemin(1190);golge(815,1192,110,8);
  // iplerin ucundaki yumakla aynı çizim (yumak.js), daha iri
  E(815,1120,70,69,{fill:'teal',w:6});G(815,1120,20,2.05,()=>{for(const q of[[[-27,-12],[-4,-24],[22,-19]],[[-31,2],[-4,-12],[29,-6]],[[-28,14],[0,1],[31,8]],[[-6,29],[-13,8],[2,-8]],[[8,29],[4,14],[14,0]]])S(q,{w:2.8,c:'paper',op:.85,wob:.3,taper:.2})});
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
  alt(12)},
19(){H(['Reklam yok.','Üyelik yok.','Çerez yok.']);
  G(250,585,-10,1,()=>{F([[-60,-34],[90,-110],[90,110],[-60,34]],{fill:'white',w:7});box(-112,-34,52,68,{fill:'ink',w:5});F([[-40,42],[-6,52],[8,120],[-26,124]],{fill:'p2',w:5});for(const[a,b]of[[-60,-34],[0,0],[60,34]])L(116,a*.7,160,a*1.3,{w:7,c:'soft'})});
  sayfa(600,450,330,270,3,()=>{T(28,60,'E-posta',{s:38});box(28,78,270,50,{w:4});T(28,172,'Şifre',{s:38});box(28,190,270,50,{w:4});for(let i=0;i<5;i++)E(52+i*24,215,5,5,{fill:'ink',w:1})});
  // ısırılmış kurabiye
  F([[420,900],[510,910],[560,960],[530,985],[545,1020],[515,1040],[530,1075],[570,1090],[540,1150],[450,1190],[350,1170],[290,1100],[292,1000],[340,925]],{fill:'white',curve:true,w:7});for(const[a,b,r]of[[380,980,17],[460,960,13],[350,1070,14],[440,1050,18],[420,1130,13],[490,1110,11]])E(a,b,r,r*.85,{fill:'ink',w:2});for(const[a,b]of[[600,1000],[625,1040],[598,1070],[650,1010]])E(a,b,5,4,{fill:'ink',w:1});
  kedi(810,1190,1.2,'on',true);zemin(1192,660,1010,{w:4});not(690,865,['kurabiyeyi','ben yemedim'],{s:42});
  // çarpılar en son: önce ne olduğu görülür, sonra üstü çizilir
  capraz(270,585,150);capraz(765,585,150);alt(19)},
20(){H(['Yarın sabah','yenisi kapıda.']);
  // kapı
  box(330,330,430,760,{fill:'white',w:8});box(372,372,346,676,{fill:'teal',fop:.92,w:6});box(412,412,116,230,{w:4,c:'paper'});box(562,412,116,230,{w:4,c:'paper'});box(412,700,116,290,{w:4,c:'paper'});box(562,700,116,290,{w:4,c:'paper'});E(695,690,15,15,{fill:'paper',w:4});box(490,655,110,24,{fill:'paper',w:3});
  L(0,1090,330,1090,{w:6});L(760,1090,1080,1090,{w:6});
  F([[300,1100],[800,1100],[850,1165],[250,1165]],{fill:'p2',w:5,hatch:{a:0,gap:10,w:2,op:.4}});
  G(905,1088,0,1,()=>{F([[-55,0],[-68,-96],[68,-96],[55,0]],{fill:'p2',w:6});box(-76,-118,152,26,{fill:'white',w:5});for(const[a,b,c,d]of[[-20,-118,-70,-250],[0,-118,0,-300],[20,-118,66,-262],[-8,-118,-34,-330]]){S([[a,b],[(a+c)/2+8,(b+d)/2],[c,d]],{w:5});for(const t of[.5,.75,1])for(const q of[-1,1]){const x=a+(c-a)*t,y=b+(d-b)*t;F([[x,y],[x+q*26,y-20],[x+q*38,y-2],[x+q*18,y+8]],{fill:'ink',curve:true,w:2})}}});
  // gazete ve kedi çizimle değil filmle gelir (film.js)
  const svg=lg0(),n=svg._ops.length;G(420,1062,-7,1,()=>{box(0,0,270,80,{fill:'white',w:5});logo(28,18,170);L(16,50,250,50,{w:3});rows(18,64,230,1,18);S([[270,0],[288,20],[288,58],[270,80]],{w:5})});
  const gaz=svg.lastChild;svg._ops.length=n;svg._film=film(svg,gaz)},
404(){ // sayfa bulunamadı: kedi sayfayı aramış, 404'ün sıfırından bakıyor
  zemin(1130,30,1050);golge(545,1142,440,12);
  T(48,1126,'4',{f:'News',b:680,s:530});T(722,1126,'4',{f:'News',b:680,s:530});
  E(545,928,166,204,{fill:'teal',w:6});E(545,930,116,156,{fill:'paper',w:5});
  kedi(536,1088,1.16,'on');
  // aranıp bırakılmış sayfalar
  const kagit=(x,y,r,q=1)=>G(x,y,r,q,()=>{box(-62,-80,124,160,{fill:'white',w:4.5});L(-46,-58,34,-58,{w:7,wob:.8,taper:.2});rows(-46,-36,92,6,17,{k:.8,w:2.2})});
  kagit(125,1158,-72,.8);kagit(310,1172,81,.75);kagit(965,1156,66,.8);kagit(790,1174,-84,.72);kagit(945,615,14,.88);kagit(135,600,-16,.88);
  not(545,520,['her yere baktım,','burada da yok'],{s:60,a:'middle'});arrow([[640,610],[660,655],[618,708]])}
};
