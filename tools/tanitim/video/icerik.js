// Yalnızca filmde kullanılan üç sahne: Bir sayıda neler var, Atölye, Benchmark.
// _blok: [ilk hat, başlangıç, bitiş] (sn, sahnenin çizimi başladığından beri); film kareleri de aynı saatle çalışır. ses.py anları buradan okur.
import {G,L,PL,E,F,el,box,arrow,T,TT,rows,rr,tuval,kedi} from '../../akis/motor.js';
import {mk,yumus,oran,kar,figur,karis,OTUR} from '../../akis/film.js';
import {cards} from '../../akis/kartlar.js';
export const NOTLAR=[.95,1.2,1.6,2.05,2.6];                    // neler var: sayfa açıldıkça yazılan notlar
export const ALET=[.75,.92,1.09,1.26,1.43],YAZ=[1.75,.075],OLDU=2.55,ADIMI=[1.6,2.25,2.62],UYAN=2.8; // atölye: aletler, yazılan komut, sonucu, işaretlenen adımlar, uyanan kedi
export const CUBUK=[1.45,1.2,1.07,.94,.81,.68,.55];             // benchmark: 1. sıradan 7. sıraya; kısalar önce büyür
const not=(x,y,a,o={})=>TT(x,y,a,(o.s??38)*1.2,{s:38,c:'teal',...o});
const golge=(x,y,rx,ry)=>{const p=[];for(let i=0;i<16;i++){const t=i/16*6.283;p.push([x+Math.cos(t)*rx,y+Math.sin(t)*ry])}F(p,{curve:true,w:0,hatch:{a:-14,gap:7,w:2.4,op:.6}})};
const sayfa=(x,y,w,h,r,fn,o={})=>G(x,y,r,1,()=>{box(0,0,w,h,{fill:'white',w:5,...o});fn()});
const lg=document.querySelector('header.mast h1 svg'),VB=lg.getAttribute('viewBox').split(' ').map(Number),DS=[...lg.querySelectorAll('path')].map(p=>p.getAttribute('d'));
const logo=(x,y,w)=>G(x,y,0,w/VB[2],()=>{for(const d of DS)el('path',{d,fill:'var(--k-ink)',transform:`translate(${-VB[0]} ${-VB[1]})`})});
const bir=t=>Math.max(0,Math.min(1,t)),cik=t=>1-Math.pow(1-bir(t),3),geri=t=>{t=bir(t)-1;return 1+2.4*t*t*t+1.4*t*t};
const filmde=(svg,fn)=>{const n=svg._ops.length;let g;G(0,0,0,1,()=>{g=tuval();fn()});svg._ops.length=n;return g}; // çizimle değil filmle görünür
const kapa=(g,a)=>{g.style.display=a?'':'none'};
// Kart setindeki 3. kartın sayfası: rulo gibi yukarıdan aşağı açılır, açılan yerin notu yazılır; kedi ruloyu başıyla izler.
const SX=270,SY=228,SW=540,SH=968,AC=[.2,2.75];
cards.icerik=()=>{const svg=tuval(),b=svg._blok=[],bl=(a,z)=>b.push([svg._ops.length,a,z]);let cb=[],tk=[],kirp,rulo,cizgi=[];
  const kirpan=el('clipPath',{id:'acilan'});kirp=mk('rect',{x:-20,y:-20,width:SW+40,height:60},kirpan);
  const sf=filmde(svg,()=>G(SX,SY,-.6,1,()=>{
    G(0,0,0,1,()=>{box(0,0,SW,SH,{fill:'white',w:6});logo(135,20,270);L(20,76,520,76,{w:3.4});['MANŞET','YAPAY ZEKÂ','GÜVENLİK','ATÖLYE'].forEach((q,i)=>T([24,122,252,372][i],103,q,{f:'Plex',b:600,s:20}));L(20,116,520,116,{w:2.6});
      T(20,172,'Günün en önemli',{f:'News',b:640,s:39});T(20,212,'gelişmesi burada',{f:'News',b:640,s:39});rows(20,240,150,7,21);rows(196,240,150,7,21);L(183,232,183,372,{w:1.8,c:'rule'});
      rows(380,160,140,2,20);L(380,196,520,196,{w:1.8,c:'rule'});rows(380,216,140,2,20);L(380,252,520,252,{w:1.8,c:'rule'});for(let i=0;i<3;i++){T(380,300+i*34,['26','31','3'][i],{f:'News',b:640,s:26});rows(424,292+i*34,96,1,20)}
      box(20,402,500,104,{fill:'p2',w:0});L(20,402,20,506,{w:8,c:'teal',over:0});for(let i=0;i<3;i++){box(38,416+i*29,21,21,{fill:'white',w:2.6});G(0,0,0,1,()=>{tk.push(tuval());PL([[41,425+i*29],[47,433+i*29],[62,411+i*29]],{w:4.6,c:'teal',taper:.3})});rows(72,427+i*29,rr(330,430),1,20)}
      for(let q=0;q<2;q++){const Y=540+q*158;L(20,Y,520,Y,{w:3.4});for(let k=0;k<3;k++){const X=20+k*172;L(X,Y+24,X+130,Y+24,{w:8,wob:.8,taper:.2});L(X,Y+42,X+90,Y+42,{w:8,wob:.8,taper:.2});rows(X,Y+66,150,4,20)}}
      L(20,856,520,856,{w:3.4});for(let i=0;i<4;i++)G(20,871+i*22,0,1,()=>{cb.push(tuval());box(0,0,[440,365,285,200][i],14,{fill:i?'rule':'teal',w:1.8})})},{'clip-path':'url(#acilan)'});
    G(0,0,0,1,()=>{rulo=tuval();box(-9,-21,SW+18,42,{fill:'p2',w:5.5});for(let i=0;i<3;i++)G(0,0,0,1,()=>{cizgi.push(tuval());L(2,0,SW-4,0,{w:2.2,c:'soft',over:0})});for(const x of[-9,SW+9])E(x,0,8,21,{fill:'white',w:4})})}));
  const n=(i,x,y,a,o,ok)=>{bl(NOTLAR[i],NOTLAR[i]+.36);not(x,y,a,{s:o});arrow(ok)};
  n(0,48,362,['manşet:','günün en','önemlisi'],40,[[158,468],[196,488],[266,440]]);
  n(1,836,356,['yaklaşan','tarihler'],40,[[892,418],[888,474],[818,512]]);
  n(2,40,690,['editörün','önerileri'],40,[[192,722],[226,718],[266,694]]);
  n(3,834,800,['bölümler:','AI, yazılım,','Java, güvenlik'],34,[[890,902],[880,944],[818,952]]);
  n(4,40,1040,['AI modellerinin','sıralaması'],32,[[196,1090],[232,1112],[266,1126]]);
  bl(.1,.4);L(822,1206,1040,1206,{w:4.5});
  const yer=mk('g',{transform:'translate(918 0) scale(-1 1)'},svg),ck=figur(yer,1204,.92);
  svg._film={sure:4,dis:yer,kare:t=>{const u=oran(t,AC[0],AC[1]),a=.88*u+.12*yumus(u),h=96+(SH-96)*a,s=t>AC[1]?1-oran(t,AC[1],AC[1]+.18):1,k=(1-.45*a)*s;
    kirp.setAttribute('height',(h+20+(a>=1?20:0)).toFixed(1));rulo.style.display=k>.02?'':'none';rulo.setAttribute('transform',`translate(0 ${h.toFixed(1)}) scale(1 ${k.toFixed(3)})`);
    cizgi.forEach((g,i)=>{const f=((a*5.5+i/3)%1);g.setAttribute('transform',`translate(0 ${(Math.sin((f-.5)*Math.PI)*18).toFixed(1)})`)});
    tk.forEach((g,i)=>kapa(g,t>NOTLAR[2]+.1+i*.12));cb.forEach((g,i)=>{const u=cik((t-NOTLAR[4]-.02-(3-i)*.07)/.4);kapa(g,u>0);g.setAttribute('transform',`translate(20 ${871+i*22}) scale(${Math.max(.001,u).toFixed(3)} 1)`)});
    // kedi: başının ve gözbebeklerinin açısı rulonun o anki yerine göre hesaplanır, sayfa bitince okura döner
    const bak=yumus(oran(t,3.05,3.4)),aci=Math.atan2(SY+h-1064,190),yuk=Math.max(-34,aci*180/Math.PI*.5);ck({...OTUR,yon:kar(1,.15,bak),a:kar(yuk,0,bak),kx:kar(OTUR.kx+yuk*.12,OTUR.kx,bak),ky:kar(OTUR.ky+Math.max(0,yuk)*.3,OTUR.ky,bak),bx:kar(1.6*Math.cos(aci),0,bak),by:kar(3.2*Math.sin(aci),0,bak),goz:t>3.7&&t<3.84?0:1,q3x:OTUR.q3x+Math.sin(t*2.6)*9,q3y:OTUR.q3y+Math.cos(t*2.6)*4},0,Math.floor(t*7)%3*1.3)}}};

// Atölye: takım panosu, tezgâhta bilgisayar ve adım kartı. Aletler yerlerine asılır, komut yazılır ve çalışır, adımlar işaretlenir, kedi uyanır.
const alet=[
  o=>{box(-13,30,26,226,{fill:'p2',w:5,...o});L(-1,150,-1,236,{w:2,c:'rule'});F([[-82,34],[-60,-4],[-26,-24],[52,-24],[66,-14],[66,28],[52,38],[-22,34],[-52,18]],{fill:'ink',w:4,...o})},
  o=>{box(-6,100,12,124,{fill:'p2',w:4.5,...o});F([[-7,222],[7,222],[13,252],[-13,252]],{fill:'ink',w:3,...o});F([[-20,-6],[20,-6],[26,22],[21,80],[13,102],[-13,102],[-21,80],[-26,22]],{fill:'teal',curve:true,w:5,...o});if(!o)for(const x of[-9,0,9])L(x,14,x*.8,74,{w:2.6,c:'paper',op:.8})},
  o=>G(0,34,0,.66,()=>{F([[-20,60],[-52,20],[-46,-30],[-18,-52],[-18,-6],[18,-6],[18,-52],[46,-30],[52,20],[20,60],[20,270],[44,310],[0,350],[-44,310],[-20,270]],{fill:'p2',w:7,...o});if(!o)E(0,308,14,14,{fill:'white',w:6})}),
  o=>{F([[-46,-36],[-46,214],[100,214]],{fill:'white',w:5.5,...o});if(!o){F([[-20,58],[-20,188],[58,188]],{fill:'paper',w:4});for(let i=0;i<10;i++)L(-46,-10+i*21,-46+(i%2?9:15),-10+i*21,{w:2.6,over:0})}},
  o=>{box(-10,112,20,136,{fill:'teal',w:5,...o});E(0,50,56,56,{fill:'paper',w:10,...o});if(!o)PL([[-30,34],[-18,16],[2,8]],{w:4,c:'soft'})}];
cards.atolye=()=>{const svg=tuval(),b=svg._blok=[],bl=(a,z)=>b.push([svg._ops.length,a,z]),AX=[196,366,536,712,884],AY=362,tk=[];let kmt,snc,im,goz;
  bl(0,.4);box(80,312,920,350,{fill:'white',w:6});for(let i=0;i<17;i++)for(let j=0;j<6;j++)E(116+i*53,342+j*58,2,2,{w:2.4,c:'rule'});
  bl(.3,.7);AX.forEach((x,i)=>G(x,AY,0,1,()=>alet[i]({fill:'none',c:'rule',w:3}))); // boş yerlerin izi
  bl(.1,.65);box(44,1040,992,34,{fill:'p2',w:6});L(112,1076,102,1204,{w:9});L(968,1076,978,1204,{w:9});
  bl(.25,.7);F([[318,752],[330,742],[738,742],[750,752],[750,1000],[318,1000]],{fill:'ink',w:5});F([[284,1002],[784,1002],[812,1036],[256,1036]],{fill:'p2',w:5.5});box(478,1003,112,10,{fill:'white',w:3});
  bl(.45,.85);sayfa(84,786,186,246,-2,()=>{for(let i=0;i<3;i++){T(20,62+i*72,String(i+1),{s:48,c:'teal'});rows(58,40+i*72,64,2,20,{w:2.8});box(136,34+i*72,30,30,{fill:'white',w:3.6})}});
  bl(.5,.75);kedi(910,1038,.8,'uyku');
  bl(1.0,1.45);not(176,1130,['adımlarıyla, örneğiyle, birkaç dakikada okunur'],{s:40});
  const g=filmde(svg,()=>{
    AX.forEach((x,i)=>G(x,AY,0,1,()=>{tk.push(tuval());alet[i]()}));AX.forEach((x,i)=>E(i==3?x-37:x,AY-8,5,5,{fill:'ink',w:2}));
    G(84,786,-2,1,()=>ADIMI.forEach((z,i)=>G(0,0,0,1,()=>{tk.push(tuval());PL([[140,48+i*72],[150,60+i*72],[176,24+i*72]],{w:8,c:'teal',taper:.3})})));
    kmt=T(350,828,'',{f:'Mono',b:500,s:52,c:'paper'});snc=T(350,914,'çalıştı',{f:'Mono',b:500,s:52,c:'paper'});G(0,0,0,1,()=>{im=tuval();PL([[592,898],[608,916],[642,874]],{w:7,c:'paper',taper:.08})});
    G(910,1038,0,.8,()=>{goz=tuval();for(const x of[-106,-74]){E(x,-33,12,9,{fill:'ink',w:0});E(x,-35,8.5,9.5,{fill:'paper',w:0});E(x-3,-35,3.4,7,{fill:'ink',w:0})}})});
  const yz='> dene';
  svg._film={sure:3.4,dis:g,kare:t=>{AX.forEach((x,i)=>{const u=t-ALET[i],e=tk[i];kapa(e,u>0);if(u<=0)return;const v=Math.max(0,u-.12),a=t>50?0:10*Math.exp(-v*3.4)*Math.sin(v*12.5)*(i%2?-1:1);e.setAttribute('transform',`translate(${x} ${(AY-34*(1-yumus(u/.12))).toFixed(1)}) rotate(${a.toFixed(2)})`)});
    ADIMI.forEach((z,i)=>kapa(tk[5+i],t>z));const k=Math.max(0,Math.min(yz.length,Math.floor((t-YAZ[0])/YAZ[1])+1)),im2=t<OLDU&&(t<YAZ[0]||Math.floor(t*3.4)%2==0||k<yz.length);kmt.textContent=(t<YAZ[0]?(t>.9?'>':''):yz.slice(0,Math.max(1,k)))+(im2&&t>.9?'_':'');
    snc.style.display=t>OLDU?'':'none';kapa(im,t>OLDU+.1);const a=yumus(oran(t,UYAN,UYAN+.14));kapa(goz,a>.05);goz.setAttribute('transform',`translate(910 ${(1038-28*(1-a)).toFixed(1)}) scale(.8 ${(.8*Math.max(.05,a)).toFixed(3)})`)}}};
cards.benchmark=()=>{const svg=tuval(),b=svg._blok=[],bl=(a,z)=>b.push([svg._ops.length,a,z]),W=[800,742,690,655,560,505,420];
  bl(0,.45);['Zekâ','Kodlama','Maliyet','Süre'].forEach((q,i)=>G(70+i*240,350,0,1,()=>{box(0,0,215,72,{fill:i?'white':'teal',w:5});T(107,50,q,{s:42,a:'middle',c:i?'ink':'paper'})}));
  bl(.2,.6);for(let i=0;i<7;i++)T(112,662+i*82,String(i+1),{s:44,a:'end',c:'soft'});L(135,600,135,1200,{w:6});
  const cb=W.map((w,i)=>filmde(svg,()=>box(135,620+i*82,w,52,{fill:i?'white':'teal',w:5,hatch:i?{a:-45,gap:13,w:2.2,op:.45}:undefined})));
  const k=filmde(svg,()=>kedi(0,0,.86,'on'));
  bl(1.7,2.05);not(620,1130,['bağımsız tablolardan,','her sekmede ilk 20'],{s:42});
  // birinci çubuk uzarken üstünde oturan kediyi de taşır
  svg._film={sure:3,dis:k,kare:t=>{const p=cb.map((g,i)=>{const u=i?cik((t-CUBUK[i])/.42):geri((t-CUBUK[0])/.75);kapa(g,t>CUBUK[i]);g.setAttribute('transform',`translate(${(135*(1-u)).toFixed(2)} 0) scale(${Math.max(.001,u).toFixed(4)} 1)`);return u});
    kapa(k,t>CUBUK[0]);const v=t>50?0:(geri((t-CUBUK[0]+.02)/.75)-geri((t-CUBUK[0]-.02)/.75))/.04;k.setAttribute('transform',`translate(${(210+590*p[0]).toFixed(1)} 622) rotate(${(-v*5).toFixed(2)})`)}}};
