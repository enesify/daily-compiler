// Filmin son sayfası: logo ortaya büyür; kedi soldan üstüne atlar (logo hafifçe çöker), başını iki kez logoya sürter, oturur,
// patisiyle logoya iki kez dokunup gösterir ve okura bakar. Bütün anlar IMZA'dan itibaren sn.
import {arrow,tuval} from '../../akis/motor.js';
import {cards} from '../../akis/kartlar.js';
import {mk,kar,yumus,oran,figur,karis,AYAKTA,OTUR} from '../../akis/film.js';
export const LOGO={x:110,y:604,w:860}; // logonun son yeri
const K=1.12,YER=LOGO.y+2,X0=192,X1=222,A0=1.32,PI=Math.PI; // kedi T-h-e ile D'nin üstünde durur
export const INIS=1.92,SURT=[2.42,3.2],OTURUS=3.98,GOSTER=[4.95,5.25];
const yay=(u,h,s)=>u>0?Math.exp(-u*s)*Math.sin(u*h):0;
// logonun tepkisi: inişte çöker, sürtünmede yana kayar, dokunuşta hafifçe eğilir; sonra yaylanarak yerine döner
export const durt=t=>{let x=0,y=yay(t-INIS,15,5)*26,r=-yay(t-INIS,15,5)*1.1;for(const z of SURT){const q=yay(t-z-.15,8,4);x+=q*15;r+=q*.5}for(const z of GOSTER)y+=yay(t-z,22,9)*9;return{x,y,r}};
const HAVADA={...AYAKTA,o1x:104,o1y:-62,d1x:80,d1y:-78,o2x:92,o2y:-44,r1x:-120,r1y:-46,r2x:-106,r2y:-30,ky:-132,a:-8,q2x:-150,q2y:-120,q3x:-176,q3y:-140};
const COMEL={...AYAKTA,hy:-72,sy:-74,ky:-104,d1y:-38,a:8};
const SURTUN={...AYAKTA,hy:-98,sx:50,sy:-64,kx:94,ky:-34,o1x:60,o2x:42,d1x:44,d1y:-32,goz:0,q1y:-122,q2x:-128,q2y:-172,q3x:-106,q3y:-214};
const GOS={...OTUR,o1x:60,o1y:4,d1x:50,d1y:-52,kx:36,ky:-147,a:15,yon:1,by:3},BAK={...OTUR,o1x:112,o1y:-34,d1x:68,d1y:-74,kx:28,ky:-152,a:0,yon:0}; // işaret eden pati harflere değmez, logo net kalır
cards.son=()=>{const svg=tuval();svg._blok=[[0,1.95,2.3]];arrow([[978,476],[1018,508],[990,590]],{w:6,h:26});
  const dis=mk('g',{},svg),ic=mk('g',{},dis),ciz=figur(ic,YER,K);
  svg._film={sure:6.3,dis,kare:t=>{const f=Math.floor(t*7)%3*1.3,u=oran(t,A0,INIS);let X=kar(-190,X0,u),o=karis(HAVADA,AYAKTA,yumus(oran(t,INIS-.12,INIS))),y=(1-u)*190-4*u*(1-u)*185,r=kar(-26,14,u)*(1-oran(t,INIS-.06,INIS+.04));
    if(t>INIS-.02)o=karis(o,COMEL,Math.sin(PI*oran(t,INIS-.02,INIS+.34)));
    const s=yumus(oran(t,SURT[0]-.22,SURT[0]))*(1-yumus(oran(t,3.72,3.95)));if(s>0){o=karis(o,SURTUN,s);const w=Math.cos(PI*2*oran(t,SURT[0],SURT[1]+.7)*1);o.a+=s*(4+w*19);o.kx+=s*w*-8;o.ky+=s*(1-Math.abs(w))*-5;o.q3x+=s*w*22;X+=s*w*-5;o.goz=s>.5?0:1}
    if(t>OTURUS){const v=yumus(oran(t,OTURUS,OTURUS+.5));o=karis(o,OTUR,v);X=kar(X,X1,v)}
    if(t>GOSTER[0]-.28){o=karis(o,GOS,yumus(oran(t,GOSTER[0]-.28,GOSTER[0])));const k=Math.sin(PI*oran(t,GOSTER[0]+.06,GOSTER[1]));o.o1y-=k*26;o.d1y-=k*10}
    if(t>GOSTER[1]+.15)o=karis(o,BAK,yumus(oran(t,GOSTER[1]+.12,GOSTER[1]+.42)));
    if(t>5.9&&t<6.04)o.goz=0;if(t>OTURUS+.4)o.q3x+=Math.sin((t-OTURUS)*4)*9;
    const d=t>INIS-.02?durt(t):{x:0,y:0,r:0};dis.style.display=t>A0-.05?'':'none';dis.setAttribute('transform',`translate(${d.x.toFixed(2)} ${(d.y+y).toFixed(2)}) rotate(${d.r.toFixed(3)} ${LOGO.x} ${LOGO.y}) rotate(${r.toFixed(2)} ${X.toFixed(1)} ${YER-90})`);ciz(o,X,f)}}};
