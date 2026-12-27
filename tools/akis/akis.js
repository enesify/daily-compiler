// Hakkında akışı: çizimler sahne görünür olunca sırayla çizilir. Dokununca yeniden çizer.
import {start,outline} from './motor.js';
import {cards} from './kartlar.js';
import {yumak,IPX,YCAP} from './yumak.js';
const sakin=matchMedia('(prefers-reduced-motion:reduce)').matches;
const ease=t=>1-(1-t)*(1-t);
function kur(svg){start(svg,+svg.dataset.kart);cards[svg.dataset.kart]();svg._film?.kare(1e9);svg.style.opacity=1}
function gizle(svg){for(const e of svg._ops)e.style.visibility='hidden';if(svg._film){svg._film.kare(0);svg._film.dis.style.visibility='hidden'}}
// film: çizim bitince oynar, sonunda durur
function oynat(svg){const f=svg._film;let bas=0;const k=now=>{bas=bas||now;const t=(now-bas)/1000;f.kare(t);f.dis.style.visibility='visible';if(t<f.sure)svg._raf=requestAnimationFrame(k)};svg._raf=requestAnimationFrame(k)}
function ciz(svg){
  cancelAnimationFrame(svg._raf);gizle(svg);
  let t=0;const q=svg._ops.map(e=>{const s=e._s,tar=e.parentNode.hasAttribute('clip-path'),d=s?Math.min(tar?200:520,60+s.len*.8):170,o={e,s,t0:t,d};t+=tar?5:s?d*(s.len>120?.42:.2):14;return o});
  const son=Math.max(...q.map(o=>o.t0+o.d)),hiz=Math.max(1,son/(svg._film?1500:2600));let bas=0,i0=0;
  const kare=now=>{bas=bas||now;const T=(now-bas)*hiz;let bitti=true;
    for(let i=i0;i<q.length;i++){const o=q[i];if(o.t0>T){bitti=false;break}
      if(o.ok)continue;const p=Math.min(1,(T-o.t0)/o.d);
      o.e.style.visibility='visible';
      if(o.s){o.e.setAttribute('d',p<1?outline(o.s.inp.slice(0,Math.max(3,Math.ceil(o.s.inp.length*ease(p)))),o.s.w,o.s.taper):o.s.d)}else o.e.style.fillOpacity=p;
      if(p>=1){o.ok=1;if(!o.s)o.e.style.fillOpacity='';while(i0<q.length&&q[i0].ok)i0++}else bitti=false}
    if(!bitti)svg._raf=requestAnimationFrame(kare);else if(svg._film)oynat(svg)};
  svg._raf=requestAnimationFrame(kare)}
const fontlar=['600 20px Newsreader','italic 400 20px Newsreader','600 20px "IBM Plex Sans Condensed"','500 20px "IBM Plex Mono"','400 20px Mansalva'];
Promise.race([Promise.all(fontlar.map(f=>document.fonts.load(f,'ağıİşŞ{}a'))),new Promise(r=>setTimeout(r,2500))]).then(()=>{
  const svgs=[...document.querySelectorAll('svg[data-kart]')];
  svgs.forEach(s=>{kur(s);if(!sakin)gizle(s)});
  if(sakin)return;
  const io=new IntersectionObserver(l=>l.forEach(x=>{if(x.isIntersecting){io.unobserve(x.target);ciz(x.target)}}),{threshold:.3});
  svgs.forEach(s=>{io.observe(s);s.addEventListener('click',()=>ciz(s))});
});
// Sahneleri bağlayan ip: kaydırma ilerledikçe uzar, geri kaydırınca toplanır; ucundaki yumak çözüldükçe küçülür.
// İlk ip, açılış sahnesinde kedinin ittiği yumakla başlar (yumak.js) ve yarıda bekler.
const ipler=[...document.querySelectorAll('svg.ip')],ilk=document.querySelector('.sahne.ilk svg[data-kart]');
let inen=0,indi=sakin;
if(ilk&&ipler[0]){ilk._ip=ipler[0];ilk._iner=(p,son)=>{inen=p;indi=son||sakin;ipCek()}}
function ipKur(){const m=ilk?.getScreenCTM();ipler.forEach((s,i)=>{const w=s.clientWidth,h=s.clientHeight,genis=innerWidth>=820,bas=!i&&m;let a=genis?(i%2?.27:.73):.5;const b=genis?1-a:.5,k=genis?0:46*(i%2?-1:1);
  if(bas)a=(m.a*IPX+m.e-s.getBoundingClientRect().left)/w;const x=a*w,y=bas?x-(genis?w*.08:0):b*w;
  s.setAttribute('viewBox',`0 0 ${w} ${h}`);const p=s.firstElementChild;s._top=s._top||yumak(s);s._r=m?YCAP*m.a:16;
  p.setAttribute('d',bas?`M${x} 0C${x} ${h*.62} ${y-(genis?0:12)} ${h*.5} ${y} ${h}`:genis?`M${x} 0C${x} ${h*.75} ${x+(y-x)*.3} ${h*.45} ${x+(y-x)*.45} ${h*.5}S${y+(x-y)*.12} ${h*.2} ${y} ${h}`:`M${x} 0C${x+k} ${h*.3} ${x+k} ${h*.45} ${x} ${h*.5}S${x-k} ${h*.72} ${x} ${h}`);
  const L=p.getTotalLength();p.style.strokeDasharray=L;s._L=L});ipCek()}
function ipCek(){ipler.forEach((s,i)=>{if(!s._L)return;const r=s.getBoundingClientRect();let p=sakin?1:Math.max(0,Math.min(1,(innerHeight*.86-r.top)/(innerHeight*.34+r.height*.4)));
  const bekliyor=!i&&ilk&&!sakin;if(bekliyor){const g=indi||r.top<innerHeight*.45?p:0;p=Math.max(g,inen*(indi?.6:Math.max(.6,p)))}
  s.firstElementChild.style.strokeDashoffset=s._L*(1-p);const q=s.firstElementChild.getPointAtLength(s._L*p),c=s._r*(1-.45*p);
  s._top(q.x,q.y,c,(q.x-q.y)/s._r*57.3,sakin||bekliyor&&p<=0?0:Math.min(1,(1-p)/.08))})}
let bekle=0;addEventListener('scroll',()=>{if(!bekle){bekle=1;requestAnimationFrame(()=>{bekle=0;ipCek()})}},{passive:true});
let gw=0;new ResizeObserver(()=>{if(innerWidth!==gw){gw=innerWidth;ipKur()}}).observe(document.documentElement);ipKur();
