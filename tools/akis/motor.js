// Mürekkep çizgisi motoru: noktalardan kalınlığı değişen, elde çizilmiş gibi hat üretir. Tohum sabit: aynı sahne her seferinde aynı çizilir.
import {getStroke} from 'perfect-freehand';
const NS='http://www.w3.org/2000/svg';
export const C={paper:'var(--k-paper)',p2:'var(--k-p2)',ink:'var(--k-ink)',soft:'var(--k-soft)',rule:'var(--k-rule)',teal:'var(--k-teal)',white:'var(--k-white)',red:'var(--alert)',cay:'var(--k-cay)'};
export const outline=(inp,w,taper)=>{const st=getStroke(inp,{size:w*1.35,thinning:.55,smoothing:.6,streamline:.15,simulatePressure:false,start:{taper:taper*w*1.6,cap:true},end:{taper:taper*w*3,cap:true},last:true});if(st.length<3)return'';let d=`M${st[0][0].toFixed(1)} ${st[0][1].toFixed(1)}Q`;for(let i=0;i<st.length;i++){const a=st[i],b=st[(i+1)%st.length];d+=`${a[0].toFixed(1)} ${a[1].toFixed(1)} ${((a[0]+b[0])/2).toFixed(1)} ${((a[1]+b[1])/2).toFixed(1)} `}return d+'Z'};
let cur,seed=1,cid=0;
export const R=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const rr=(a,b)=>a+(b-a)*R();
const nz=(t,p)=>Math.sin(t*.9+p)*.5+Math.sin(t*2.3+p*1.7)*.32+Math.sin(t*5.3+p*.6)*.18;
export function el(t,a={},p=cur){const e=document.createElementNS(NS,t);for(const k in a)k==='fill'?e.style.fill=a[k]:e.setAttribute(k,a[k]);p.appendChild(e);if(t!=='g'&&t!=='clipPath'&&p.nodeName!=='clipPath')(p.ownerSVGElement||p)._ops.push(e);return e}
export const tuval=()=>cur;
export function start(svg,s){cur=svg;svg._ops=[];seed=s*7919+13}
export function G(x,y,rot,sc,fn,a={}){const old=cur;cur=el('g',{transform:`translate(${x} ${y}) rotate(${rot||0}) scale(${sc||1})`,...a});fn();cur=old}
const col=c=>C[c]||c;
function cr(p,closed){const o=[],n=p.length,g=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];
  for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),c=g(i+1),d=g(i+2);const L=Math.hypot(c[0]-b[0],c[1]-b[1]),k=Math.max(3,Math.ceil(L/7));
    for(let j=0;j<k;j++){const t=j/k,t2=t*t,t3=t2*t;o.push([0,1].map(q=>.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t2+(3*b[q]-a[q]-3*c[q]+d[q])*t3)))}}
  o.push(closed?o[0].slice():p[n-1].slice());return o}
function lin(p,closed){const o=[],q=closed?[...p,p[0]]:p;for(let i=0;i<q.length-1;i++){const[a,b]=[q[i],q[i+1]],L=Math.hypot(b[0]-a[0],b[1]-a[1]),k=Math.max(2,Math.ceil(L/9));for(let j=0;j<k;j++)o.push([a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k])}o.push(q[q.length-1].slice());return o}
function wob(pts,a){if(!a)return pts;const px=rr(0,99),py=rr(0,99);let s=0;return pts.map((p,i)=>{if(i)s+=Math.hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1]);return[p[0]+nz(s/70,px)*a,p[1]+nz(s/70,py)*a]})}
const poly=p=>'M'+p.map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L')+'Z';
function brush(pts,{w=5,c='ink',op=1,taper=1}={}){const ph=rr(0,99);let s=0;
  const inp=pts.map((p,i)=>{if(i)s+=Math.hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1]);return[p[0],p[1],.5+.3*nz(s/95,ph)]});
  const d=outline(inp,w,taper);if(!d)return;const e=el('path',{d,fill:col(c),opacity:op});e._s={inp,w,taper,len:s,d}}
// düz çizgi (hafif yay, uçta taşma)
export function L(x1,y1,x2,y2,o={}){const l=Math.hypot(x2-x1,y2-y1)||1,ov=o.over??Math.min(5,l*.02),ux=(x2-x1)/l,uy=(y2-y1)/l,b=rr(-1,1)*Math.min(5,l*.008);
  const p=cr([[x1-ux*ov*R(),y1-uy*ov*R()],[(x1+x2)/2-uy*b,(y1+y2)/2+ux*b],[x2+ux*ov*R(),y2+uy*ov*R()]]);brush(wob(p,o.wob??1.3),o)}
export function S(p,o={}){brush(wob(cr(p,o.closed),o.wob??1.4),o)}      // yumuşak eğri
export function PL(p,o={}){const q=o.closed?[...p,p[0]]:p;for(let i=0;i<q.length-1;i++)L(...q[i],...q[i+1],o)}
// dolgulu şekil: fill + kontur (curve:true yumuşak)
export function F(p,o={}){const base=wob(o.curve?cr(p,true):lin(p,true),o.wob??1.4);
  if(o.fill)el('path',{d:poly(base),fill:col(o.fill),opacity:o.fop??1});
  if(o.hatch)hatch(poly(base),bb(base),o.hatch);
  if(o.w!==0){if(o.curve)brush(base,{taper:.6,...o});else PL(p,{...o,closed:true})}return base}
const bb=p=>[Math.min(...p.map(q=>q[0])),Math.min(...p.map(q=>q[1])),Math.max(...p.map(q=>q[0])),Math.max(...p.map(q=>q[1]))];
export function hatch(d,b,{a=-45,gap=11,w=2.2,c='ink',op=.75,cross}={}){const id='kk'+(++cid);el('path',{d},el('clipPath',{id}));const old=cur;cur=el('g',{'clip-path':`url(#${id})`});
  const go=a=>{const t=a*Math.PI/180,cx=(b[0]+b[2])/2,cy=(b[1]+b[3])/2,r=Math.hypot(b[2]-b[0],b[3]-b[1])/2+6;for(let k=-r;k<r;k+=gap*rr(.8,1.2)){const ox=cx-Math.sin(t)*k,oy=cy+Math.cos(t)*k;L(ox-Math.cos(t)*r,oy-Math.sin(t)*r,ox+Math.cos(t)*r,oy+Math.sin(t)*r,{w,c,op,wob:1.6,over:0})}};go(a);if(cross)go(a+80);cur=old}
export const box=(x,y,w,h,o={})=>F([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],o);
export function E(cx,cy,rx,ry,o={}){const n=14,s=rr(0,6.28),p=[];for(let i=0;i<n;i++){const t=s+i/n*6.283;p.push([cx+Math.cos(t)*rx*rr(.985,1.015),cy+Math.sin(t)*ry*rr(.985,1.015)])}
  if(o.fill||o.hatch)F(p,{...o,curve:true,w:0});if(o.w!==0){const q=[...p,p[0],[p[1][0]+rx*.02,p[1][1]-ry*.02]];S(q,o)}}
export function arc(cx,cy,rx,ry,a0,a1,o={}){const p=[],n=Math.max(4,Math.ceil(Math.abs(a1-a0)/25));for(let i=0;i<=n;i++){const t=(a0+(a1-a0)*i/n)*Math.PI/180;p.push([cx+Math.cos(t)*rx,cy+Math.sin(t)*ry])}S(p,o)}
export function arrow(p,o={}){S(p,{w:4,c:'teal',taper:.4,...o});const n=p.length,a=p[n-2],b=p[n-1],t=Math.atan2(b[1]-a[1],b[0]-a[0]),h=o.h??22;for(const k of[2.6,-2.6])L(b[0],b[1],b[0]+Math.cos(t+k)*h,b[1]+Math.sin(t+k)*h,{w:4,c:'teal',taper:.4,...o})}
// yazı gibi karalama satırları
export function rows(x,y,w,n,lh,o={}){for(let i=0;i<n;i++){const l=(i==n-1&&n>1?rr(.45,.7):rr(.93,1))*w;let q=x;while(q<x+l-8){const ln=Math.min(rr(26,74)*(o.k??1),x+l-q);const m=Math.max(3,Math.round(ln/(9*(o.k??1)))),p=[];for(let j=0;j<=m;j++)p.push([q+ln*j/m,y+i*lh+(j%2?-1:1)*rr(1.2,3.6)*(o.k??1)]);S(p,{w:o.w??2.6,c:o.c??'soft',wob:.5,op:o.op??.8});q+=ln+11*(o.k??1)}}}
export function T(x,y,s,o={}){const t=el('text',{x,y,'font-family':({News:'Newsreader',Plex:'IBM Plex Sans Condensed',Mono:'IBM Plex Mono'})[o.f]??'Mansalva','font-size':o.s??44,fill:col(o.c??'ink'),'text-anchor':o.a??'start','font-weight':o.b??400,transform:`rotate(${o.r??0} ${x} ${y})`,...(o.i?{'font-style':'italic'}:{}),...(o.ls?{'letter-spacing':o.ls}:{})});t.textContent=s;return t}
export const TT=(x,y,a,lh,o)=>a.forEach((s,i)=>T(x,y+i*lh,s,o));
// siyah kedi: mürekkep lekesi
export function kedi(x,y,sc,poz='sirt',flip){G(x,y,0,1,()=>{const g=cur;g.setAttribute('transform',`translate(${x} ${y}) scale(${flip?-sc:sc} ${sc})`);
  if(poz=='sirt'){ // arkadan oturan, taban (0,0)
    S([[44,-10],[86,-4],[122,-20],[128,-52],[112,-66]],{w:15,taper:.35});
    F([[-50,0],[-58,-34],[-46,-80],[-31,-108],[-42,-132],[-42,-162],[-20,-181],[0,-183],[20,-181],[42,-162],[42,-132],[31,-108],[46,-80],[58,-34],[50,0],[0,4]],{fill:'ink',curve:true,w:3,wob:1.2});
    F([[-42,-156],[-45,-206],[-14,-180]],{fill:'ink',w:3,wob:.6});F([[42,-156],[45,-206],[14,-180]],{fill:'ink',w:3,wob:.6})}
  if(poz=='on'){ // önden oturan
    S([[46,-8],[88,-2],[116,-20],[108,-44]],{w:15,taper:.35});
    F([[-50,0],[-58,-34],[-46,-80],[-30,-108],[-42,-132],[-42,-164],[-20,-182],[0,-184],[20,-182],[42,-164],[42,-132],[30,-108],[46,-80],[58,-34],[50,0],[0,4]],{fill:'ink',curve:true,w:3,wob:1});
    F([[-42,-158],[-45,-206],[-14,-181]],{fill:'ink',w:3,wob:.6});F([[42,-158],[45,-206],[14,-181]],{fill:'ink',w:3,wob:.6});
    for(const s of[-1,1]){E(s*18,-150,8.5,9.5,{fill:'paper',w:0});E(s*17,-150,3,7.5,{fill:'ink',w:0});for(const k of[0,1])L(s*14,-130+k*5,s*56,-136+k*13,{w:1.5,c:'paper',op:.9})}
    F([[-5,-138],[5,-138],[0,-132]],{fill:'paper',w:0,wob:0});L(0,-60,0,-4,{w:2,c:'paper',op:.55})}
  if(poz=='uyku'){ // kıvrılmış uyuyan, taban 0
    F([[-112,-4],[-122,-40],[-98,-80],[-40,-102],[30,-98],[86,-74],[116,-34],[108,-4],[0,4]],{fill:'ink',curve:true,w:3,wob:1.4});
    F([[-128,-10],[-134,-40],[-116,-66],[-88,-72],[-60,-60],[-50,-34],[-62,-8],[-96,0]],{fill:'ink',curve:true,w:3,wob:1});
    F([[-126,-46],[-134,-86],[-106,-68]],{fill:'ink',w:3,wob:.6});F([[-66,-60],[-64,-96],[-92,-72]],{fill:'ink',w:3,wob:.6});
    S([[-114,-34],[-106,-29],[-98,-34]],{w:2.6,c:'paper',wob:.2});S([[-82,-34],[-74,-29],[-66,-34]],{w:2.6,c:'paper',wob:.2});
    S([[-46,-10],[0,-22],[60,-16],[104,-8]],{w:2,c:'paper',op:.5});
    S([[106,-14],[60,2],[0,2],[-40,-4]],{w:15,taper:.3});S([[96,-22],[60,-9],[10,-8],[-30,-12]],{w:1.8,c:'paper',op:.6,wob:.4})}
  if(poz=='pati'){ // yandan, bir patisi ileride
    S([[86,-40],[124,-70],[128,-118],[108,-136]],{w:14,taper:.35});
    F([[-40,0],[-34,-60],[-46,-96],[-30,-118],[20,-104],[70,-84],[96,-48],[92,0],[60,2],[52,-22],[-8,-22],[-14,2]],{fill:'ink',curve:true,w:3,wob:1});
    F([[-92,-112],[-88,-142],[-62,-160],[-32,-156],[-14,-134],[-20,-104],[-46,-90],[-76,-94]],{fill:'ink',curve:true,w:3,wob:1});
    F([[-82,-140],[-84,-184],[-56,-158]],{fill:'ink',w:3,wob:.6});F([[-40,-156],[-26,-190],[-16,-146]],{fill:'ink',w:3,wob:.6});
    F([[-20,-92],[-60,-70],[-104,-72],[-118,-62],[-106,-48],[-62,-46],[-20,-44]],{fill:'ink',curve:true,w:3,wob:.8});
    E(-66,-126,7,8,{fill:'paper',w:0});E(-68,-126,3,6,{fill:'ink',w:0});E(-40,-126,6,7,{fill:'paper',w:0});E(-42,-126,2.6,5.5,{fill:'ink',w:0})}
 })}
export function dumbuhar(x,y,s=1){for(const[d,h]of[[0,90],[26,70]])S([[x+d*s,y],[x+d*s-14*s,y-h*.3*s],[x+d*s+10*s,y-h*.62*s],[x+d*s-4*s,y-h*s]],{w:3.4*s,c:'soft',op:.65})}
export function cay(x,y,s=1){G(x,y,0,s,()=>{ // ince belli, taban y
  E(0,-6,86,16,{fill:'paper',w:4});E(0,-10,52,8,{w:2.4,c:'soft'});
  const L1=[[-40,-150],[-36,-116],[-24,-84],[-27,-62],[-38,-36],[-30,-14]],R1=L1.map(p=>[-p[0],p[1]]).reverse();
  F([...L1,...R1],{fill:'white',curve:false,w:0,wob:0});
  F([[-34,-122],[-33,-108],[-24,-84],[-27,-62],[-37,-36],[-29,-15],[29,-15],[37,-36],[27,-62],[24,-84],[33,-108],[34,-122]],{fill:'cay',fop:.86,curve:true,w:0});
  S(L1,{w:4});S(R1,{w:4});E(0,-150,40,8,{w:3.4});E(0,-124,36,6,{w:2,c:'paper'});L(-30,-14,30,-14,{w:4});
  S([[-22,-50],[-25,-36],[-21,-24]],{w:4,c:'paper',op:.8});L(16,-140,48,-196,{w:3.6})});dumbuhar(x-14*s,y-172*s,s*.9)}
