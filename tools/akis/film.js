// Kapanış sahnesinin filmi: kedi gazeteyi ağzında getirir, paspasa bırakır, oturup patisini yalar; açılışta ittiği yumak
// yukarıdan önüne düşer, patisini üstüne koyup okura bakar.
// Kedi eklemli bir figürdür: her duruş bir sayı listesi, ara kareler duruşların karışımıdır. Yerel ölçü: zemin y=0, sağa bakar.
import {C} from './motor.js';
import {yumak,YCAP} from './yumak.js';
const NS='http://www.w3.org/2000/svg',K=1.25,YER=1150,VARIS=275,YOL=700,BAS=.62;
export const ADIM=112;
export const mk=(t,a,p)=>{const e=document.createElementNS(NS,t);for(const k in a)k==='fill'||k==='stroke'?e.style[k]=a[k]:e.setAttribute(k,a[k]);p.appendChild(e);return e};
export const kar=(a,b,t)=>a+(b-a)*t,sin=Math.sin,PI=Math.PI;
export const yumus=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
export const oran=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)));
// h kalça, s omuz, k kafa (a açı), ö1/ö2 ön, r1/r2 arka patiler, d1 ön dirsek, q1-3 kuyruk, yon 1 yandan 0 karşıdan, göz 1 açık
export const AYAKTA={hx:-58,hy:-100,hr:31,sx:46,sy:-104,sr:29,bel:3,kx:90,ky:-140,a:0,o1x:52,o1y:0,o2x:36,o2y:0,d1x:42,d1y:-50,r1x:-66,r1y:0,r2x:-48,r2y:0,q1x:-108,q1y:-112,q2x:-134,q2y:-158,q3x:-118,q3y:-198,yon:1,goz:1,but:0,dil:0,bx:0,by:0};
const EGIL={...AYAKTA,sx:52,sy:-72,kx:92,ky:-58,a:16,o1x:66,o2x:44,d1x:46,d1y:-36,hy:-102,q2y:-170,q3x:-130,q3y:-210};
export const OTUR={hx:-26,hy:-46,hr:46,sx:16,sy:-98,sr:32,bel:-8,kx:28,ky:-152,a:0,o1x:38,o1y:0,o2x:24,o2y:0,d1x:34,d1y:-48,r1x:4,r1y:0,r2x:-2,r2y:0,q1x:-92,q1y:-8,q2x:-128,q2y:-20,q3x:-134,q3y:-54,yon:.75,goz:1,but:1,dil:0,bx:0,by:0};
const YALA={...OTUR,kx:32,ky:-150,a:12,o1x:92,o1y:-116,d1x:66,d1y:-72,yon:1,goz:0};
const YUKARI={...OTUR,kx:26,ky:-153,a:-15,yon:1,bx:1.5,by:-3.5}; // düşen yumağı fark eder
const IZLE={...OTUR,kx:34,ky:-146,a:15,yon:1,bx:1.5,by:3.5};     // yerdeki yumağa bakar
const TUT={...IZLE,o1x:77,o1y:-47,d1x:56,d1y:-74};               // patisi yumağın üstünde
const BAK={...TUT,kx:28,ky:-152,a:0,yon:0,bx:0,by:0};
export const karis=(A,B,t)=>{const o={};for(const k in A)o[k]=kar(A[k],B[k],t);return o};
export function adim(p){ // yürüyüş: basan pati yerde sabit kalır, kalkan pati öne savrulur
  const o={...AYAKTA},A=ADIM*BAS/2,f=(d,x0,y)=>{const u=((p+d)%1+1)%1;if(u<BAS)return[x0+A-2*A*u/BAS,0];const v=(u-BAS)/(1-BAS);return[x0-A+2*A*yumus(v),-y*sin(PI*v)]};
  [o.r1x,o.r1y]=f(0,-56,20);[o.o1x,o.o1y]=f(.25,48,22);[o.r2x,o.r2y]=f(.5,-56,20);[o.o2x,o.o2y]=f(.75,48,22);
  const z=sin(p*4*PI);o.hy+=z*2.6;o.sy-=z*2.6;o.ky+=sin(p*4*PI+1)*2.6;o.a=z*1.6;o.d1x=kar(o.sx,o.o1x,.5)-5;o.d1y=-52+o.o1y*.6;
  o.q2x+=sin(p*2*PI)*9;o.q3x+=sin(p*2*PI-.8)*17;return o}
const titre=(s,f)=>sin(s*.9+f)*.55+sin(s*2.3+f*1.7)*.45;
function yol(p,f,koseli){const q=p.map((a,i)=>{const w=titre(i*.55,f)*.7;return[a[0]+w,a[1]+w]}),y=a=>a[0].toFixed(1)+' '+a[1].toFixed(1);
  if(koseli)return'M'+q.map(y).join('L')+'Z';
  const o=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2],n=q.length;return'M'+y(o(q[n-1],q[0]))+q.map((a,i)=>'Q'+y(a)+' '+y(o(a,q[(i+1)%n]))).join('')+'Z'}
// orta çizgisi eğri, kalınlığı değişen uzuv: [x,y,yarıçap]
export function uzuv(P,f){const o=[],n=P.length,g=i=>P[Math.max(0,Math.min(n-1,i))];
  for(let i=0;i<n-1;i++)for(let j=0;j<8;j++){const t=j/8,a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);o.push([0,1,2].map(q=>q==2?kar(b[2],c[2],t):.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t*t*t)))}
  o.push(P[n-1]);const sol=[],sag=[];let a0,a1;
  o.forEach((q,i)=>{const b=o[Math.max(0,i-1)],c=o[Math.min(o.length-1,i+1)],w=Math.atan2(c[1]-b[1],c[0]-b[0]);if(!i)a0=w;a1=w;sol.push([q[0]+sin(w)*q[2],q[1]-Math.cos(w)*q[2]]);sag.push([q[0]-sin(w)*q[2],q[1]+Math.cos(w)*q[2]])});
  const uc=(q,w)=>{const r=[];for(let i=1;i<7;i++){const t=w-PI/2+PI*i/7;r.push([q[0]+Math.cos(t)*q[2],q[1]+sin(t)*q[2]])}return r};
  return yol([...sol,...uc(P[n-1],a1),...sag.reverse(),...uc(P[0],a0+PI)],f)}
export const daire=(x,y,rx,ry,f)=>{const p=[];for(let i=0;i<26;i++){const t=i/26*2*PI;p.push([x+Math.cos(t)*rx,y+sin(t)*ry])}return yol(p,f)};
// Eklemli kedi: figur(grup) çizimini kurar, dönen işlev (duruş, x, titreme) ile kareyi çizer ve ön patinin çizgisini verir
export function figur(dis,yer=YER,olcek=K){
  const kedi=mk('g',{},dis),m={};
  for(const k of['kuyruk','r2','o2','govde','r1','boyun','o1'])m[k]=mk('path',{fill:C.ink},kedi);
  m.but=mk('path',{fill:'none',stroke:C.paper,'stroke-width':2.2,'stroke-linecap':'round'},kedi);
  const kafa=mk('g',{},kedi);m.dil=mk('path',{fill:C.cay},kafa);
  for(const k of['kulak1','kulak2','yuz','burunluk'])m[k]=mk('path',{fill:C.ink},kafa);
  const goz=[0,1].map(()=>[mk('ellipse',{fill:C.paper},kafa),mk('ellipse',{fill:C.ink},kafa),mk('path',{fill:'none',stroke:C.paper,'stroke-width':2.6,'stroke-linecap':'round'},kafa)]);
  m.burun=mk('path',{fill:C.paper},kafa);m.biyik=mk('path',{fill:'none',stroke:C.paper,'stroke-width':1.6,'stroke-linecap':'round',opacity:.9},kafa);
  return(o,X,f)=>{const s=(k,d)=>m[k].setAttribute('d',d);
    kedi.setAttribute('transform',`translate(${X} ${yer}) scale(${olcek})`);
    s('kuyruk',uzuv([[o.hx-o.hr*.5,o.hy+o.but*18,13],[o.q1x,o.q1y,9.5],[o.q2x,o.q2y,8],[o.q3x,o.q3y,5]],f));
    s('govde',uzuv([[o.hx,o.hy,o.hr],[(o.hx+o.sx)/2,(o.hy+o.sy)/2+o.bel,(o.hr+o.sr)/2-2],[o.sx,o.sy,o.sr]],f+1));
    const arka=(x,y)=>uzuv([[o.hx,o.hy+4,27],[kar(o.hx+16,x+10,.4),kar(o.hy,y,.45),15],[x-12,y-31,7.5],[x-5,y-9,7],[x+9,y-7,7]],f+2);
    s('r1',arka(o.r1x,o.r1y));s('r2',arka(o.r2x,o.r2y));
    s('o2',uzuv([[o.sx-4,o.sy+8,22],[kar(o.sx,o.o2x,.5)-5,kar(o.sy,o.o2y,.5),11.5],[o.o2x-2,o.o2y-10,8.5],[o.o2x+9,o.o2y-7,7]],f+3));
    const kalk=oran(-o.o1y,30,110);
    const on=uzuv([[o.sx,o.sy+8,22],[o.d1x,o.d1y,12],[o.o1x-2+kalk*2,o.o1y-10+kalk*14,9],[o.o1x+9-kalk*10,o.o1y-7+kalk*4,8+kalk*2]],f+4);s('o1',on);
    s('boyun',uzuv([[o.sx,o.sy,o.sr-3],[kar(o.sx,o.kx,.55),kar(o.sy,o.ky,.55)+4,28],[o.kx-4,o.ky+4,28]],f+5));
    m.but.style.opacity=o.but*.55;s('but',`M${o.hx+4} ${o.hy-20}Q${o.hx+42} ${o.hy-12} ${o.hx+36} ${o.hy+30}`);
    kafa.setAttribute('transform',`translate(${o.kx} ${o.ky}) rotate(${o.a})`);
    const y=o.yon,dx=13*y,e=1-.12*y;
    s('yuz',daire(0,0,43,33,f+6));s('burunluk',daire(24*y,12,23,17,f+7));
    s('kulak1',yol([[-41,-8],[-45+6*y,-56],[-12,-28]],f,1));s('kulak2',yol([[41,-8],[45-2*y,-56],[13,-28]],f+1,1));
    goz.forEach((g,i)=>{const q=i?1:-1,x=dx+q*18*e,ac=Math.max(0,o.goz);
      for(const[k,rx,ry,kx]of[[0,8.5,9.5,0],[1,3,7.5,-q+2*y]]){g[k].setAttribute('cx',x+kx+k*o.bx);g[k].setAttribute('cy',-1+k*o.by);g[k].setAttribute('rx',rx*(i?e:1));g[k].setAttribute('ry',ry*ac);g[k].style.opacity=ac>.15?1:0}
      g[2].setAttribute('d',`M${x-8} -1Q${x} 6 ${x+8} -1`);g[2].style.opacity=ac>.15?0:1});
    const b=dx*1.75;s('burun',`M${b-5} 11L${b+5} 11L${b} 17Z`);
    s('biyik',[0,1].map(k=>`M${b-13} ${19+k*5}L${b-50+y*12} ${13+k*12}M${b+13} ${19+k*5}L${b+48-y*16} ${13+k*12}`).join(''));
    m.dil.style.opacity=o.dil>.05?1:0;s('dil',uzuv([[36*y,17,6],[42*y+o.dil*8,21,6.5],[44*y+o.dil*17,20-o.dil*5,5]],f));return on}}
export function film(svg,gazete){
  // Sol kenardan giriş: kedi hep tam doludur, üstünü sayfa renginde yumuşak bir perde örter. Kedinin kendisi
  // saydamlaştırılmaz (mask, opacity); parçaları üst üste binen yerlerde birbirinin içinden görünür.
  const id='kf'+svg.dataset.kart,gr=mk('linearGradient',{id,gradientUnits:'userSpaceOnUse',x1:0,x2:56,y1:0,y2:0},mk('defs',{},svg));
  for(const[o,a]of[[0,1],[.15,1],[1,0]]){const d=mk('stop',{offset:o},gr);d.style.stopColor=C.paper;d.style.stopOpacity=a}
  const dis=mk('g',{},svg),perde=mk('rect',{x:-12,y:700,width:68,height:500,fill:`url(#${id})`},svg);dis.appendChild(gazete);
  const fg=figur(dis);
  // yumak kedinin önünde; ipin boşta kalan ucu arkasından gelir. Yumağa basan pati en üstte bir kez daha çizilir
  const uc=mk('path',{fill:'none',stroke:C.teal,'stroke-width':2.6,'stroke-linecap':'round','vector-effect':'non-scaling-stroke'},dis),top=yumak(dis),ust=mk('g',{},dis),pati=mk('path',{fill:C.ink},ust);
  function ciz(o,X,f){pati.setAttribute('d',fg(o,X,f));ust.setAttribute('transform',`translate(${X} ${YER}) scale(${K})`)}
  const agiz=(o,X)=>{const w=o.a*PI/180,x=34,y=21;return[X+K*(o.kx+x*Math.cos(w)-y*sin(w)),YER+K*(o.ky+x*sin(w)+y*Math.cos(w))]};
  const SON=[420,1062,-7],gz=(x,y,r)=>gazete.setAttribute('transform',`translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${r.toFixed(2)})`);
  // zaman çizelgesi (sn): yürü 0-3,1 · eğil 3,6 · bırak 3,8 · doğrul, otur 4,8 · yala 5,2-7,4 · yukarı bak 7,8
  // yumak düşer 8-9,5 · patisini koyar 9,8 · okura bakar 10,3
  const Y=3.1,sure=10.4,D=7.95,BX=388,BY=1120,SEK=[[.5,150],[.32,52],[.18,14]];
  function yumakKare(t){if(t<D){top(BX,0,YCAP,0,0);uc.style.opacity=0;return}
    let y=BY,b=D+.5;const d=oran(t,D,D+.5);
    if(d<1)y=kar(230,BY,d*d);else for(const[s,h]of SEK){if(t<b+s){const u=(t-b)/s;y=BY-h*4*u*(1-u);break}b+=s}
    const son=D+.5+1,x=kar(BX+26,BX,yumus(oran(t,D,son)));top(x,y,YCAP,(x-BX)/YCAP*57.3*3-d*150,1);
    // uç: düşerken yukarıda dalgalanır, yere inince sağda kıvrılır
    const w=yumus(oran(t,D+.45,son+.1)),A=[[0,-30],[14,-85],[-12,-140],[10,-200]],Z=[[18,30],[52,42],[74,20],[112,33]],q=A.map((a,k)=>[x+kar(a[0],Z[k][0],w),(w<1?kar(y+a[1],BY+Z[k][1],w):BY+Z[k][1])]);
    uc.style.opacity=1;uc.setAttribute('d',`M${q[0].map(v=>v.toFixed(1))}C${q.slice(1).map(p=>p.map(v=>v.toFixed(1)).join(' ')).join(' ')}`)}
  function kare(t){t=Math.min(t,sure);const f=t>=sure?0:Math.floor(t*7)%3*1.3;
    const u=t/Y,git=u>=1?1:u<.8?u/.9:(.8+ (u-.8)-(u-.8)**2/.4)/.9; // sonda yavaşlar
    const X=VARIS-YOL*(1-git);let o=adim(YOL*(git-1)/K/ADIM+.12);
    o=karis(o,AYAKTA,yumus(oran(t,Y-.25,Y+.1)));
    if(t>Y)o=karis(o,EGIL,yumus(oran(t,Y,3.6)));
    if(t>3.85)o=karis(o,AYAKTA,yumus(oran(t,3.85,4.25)));
    if(t>4.1)o=karis(o,OTUR,yumus(oran(t,4.1,4.8)));
    if(t>4.9){const y=yumus(oran(t,4.9,5.3))*(1-yumus(oran(t,7.35,7.75)));o=karis(o,YALA,y);
      const z=oran(t,5.3,7.35);if(z>0&&z<1){const v=sin(z*4*2*PI-PI/2)*.5+.5;o.ky+=5-v*9;o.a+=5-v*11;o.dil=sin(PI*Math.min(1,v*1.15));o.o1y+=v*3}}
    if(t>7.45)o=karis(o,YUKARI,yumus(oran(t,7.45,7.8)));
    if(t>D+.2){o=karis(o,IZLE,yumus(oran(t,D+.2,D+.52)));if(t>D+.5&&t<D+1.5){const z=Math.sin(PI*oran(t,D+.5,D+1));o.a-=z*13;o.by-=z*3;o.ky-=z*3}}
    if(t>9.45)o=karis(o,TUT,yumus(oran(t,9.45,9.75)));
    if(t>9.9)o=karis(o,BAK,yumus(oran(t,9.9,10.3)));
    pati.style.opacity=t>9.45?1:0;yumakKare(t);
    ciz(o,X,f);
    const[ax,ay]=agiz(o,X),r=5+sin((YOL*(git-1)/K/ADIM)*4*PI)*2.2*(1-oran(t,Y-.3,Y)),w=r*PI/180,tx=ax-(16*Math.cos(w)-40*sin(w)),ty=ay-(16*sin(w)+40*Math.cos(w));
    const i=yumus(oran(t,Y+.1,3.6)),d=oran(t,3.62,3.8);
    if(t<3.62)gz(kar(tx,SON[0],i),kar(ty,SON[1]-16,i),kar(r,SON[2]-3,i));else gz(SON[0],SON[1]-16*(1-d*d),SON[2]-3*(1-d))}
  return{sure,kare,dis,perde}}
