// Üç editörün gözleri: sırayla açılır, aynı sayfayı satır satır okur, sonunda birlikte kırpılır ve durur. Film arayüzü film.js ile aynı: kare(sn).
import {C,G,E,el,tuval} from './motor.js';
const y3=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
export const AC=[0,.14,.28],SATIR=[.5,1.02,1.54],KIRP=2.12; // sn: gözlerin açılışı, satır başları, birlikte kırpma (sesler de buradan okur)
const SURE=.44,SON=SATIR[2]+SURE;
// her gözlük için bakış: satır başı ve sonu (x), ilk satırın yüksekliği, satır aralığı
const BAK=[[-17,17,13,6],[13,27,-3,8],[-27,-13,-3,8]];
export function gozler(svg,yer){
  const n=svg._ops.length,g=[];
  G(0,0,0,1,()=>yer.forEach(([x,y,r,s])=>G(x,y,r,s,()=>g.push([-1,1].map(q=>{let e;G(q*70,0,0,1,()=>{e=tuval();E(0,0,17,19,{fill:'ink',w:0});E(-6,-7,5,5,{fill:'white',w:0})});return[e,q*70]})))));
  const dis=svg.lastChild;svg._ops.length=n; // gözler çizimle değil filmle gelir
  const kare=t=>g.forEach((cift,i)=>{const[a,b,h,d]=BAK[i];let k=0;while(k<2&&t>=SATIR[k+1])k++;
    const u=y3((t-SATIR[k])/SURE),once=k?y3((t-SATIR[k]+.08)/.08):1;let X=a+(b-a)*u,Y=h+d*k*once;
    if(t>SON){const w=y3((t-SON)/.16);X=b+((a+b)/2-b)*w;Y=h+d*2+(d*-.5)*w}
    const acik=y3((t-AC[i])/.13)*(t>KIRP&&t<KIRP+.2?Math.max(.06,Math.abs(t-KIRP-.1)/.1):1);
    for(const[e,x]of cift)e.setAttribute('transform',`translate(${(x+X).toFixed(2)} ${Y.toFixed(2)}) scale(1 ${acik.toFixed(3)})`)});
  return{sure:KIRP+.25,kare,dis}}
