// Hakkında akışı: çizimler sahne görünür olunca sırayla çizilir. Dokununca yeniden çizer.
import {start,outline} from './motor.js';
import {cards} from './kartlar.js';
const sakin=matchMedia('(prefers-reduced-motion:reduce)').matches;
const ease=t=>1-(1-t)*(1-t);
function kur(svg){start(svg,+svg.dataset.kart);cards[svg.dataset.kart]();svg._film?.kare(1e9);svg.style.opacity=1}
function gizle(svg){for(const e of svg._ops)e.style.visibility='hidden';if(svg._film)svg._film.dis.style.visibility='hidden'}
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
// Sahneleri bağlayan ip: kaydırma ilerledikçe uzar, geri kaydırınca toplanır.
const ipler=[...document.querySelectorAll('svg.ip')];
function ipKur(){ipler.forEach((s,i)=>{const w=s.clientWidth,h=s.clientHeight,genis=innerWidth>=820,a=genis?(i%2?.27:.73):.5,b=genis?1-a:.5,x=a*w,y=b*w,k=genis?0:46*(i%2?-1:1);
  s.setAttribute('viewBox',`0 0 ${w} ${h}`);const p=s.firstElementChild;
  p.setAttribute('d',genis?`M${x} 0C${x} ${h*.75} ${x+(y-x)*.3} ${h*.45} ${x+(y-x)*.45} ${h*.5}S${y+(x-y)*.12} ${h*.2} ${y} ${h}`:`M${x} 0C${x+k} ${h*.3} ${x+k} ${h*.45} ${x} ${h*.5}S${x-k} ${h*.72} ${x} ${h}`);
  const L=p.getTotalLength();p.style.strokeDasharray=L;s._L=L});ipCek()}
function ipCek(){ipler.forEach(s=>{const r=s.getBoundingClientRect(),p=sakin?1:Math.max(0,Math.min(1,(innerHeight*.86-r.top)/(innerHeight*.34+r.height*.4)));s.firstElementChild.style.strokeDashoffset=s._L*(1-p)})}
let bekle=0;addEventListener('scroll',()=>{if(!bekle){bekle=1;requestAnimationFrame(()=>{bekle=0;ipCek()})}},{passive:true});
let gw=0;new ResizeObserver(()=>{if(innerWidth!==gw){gw=innerWidth;ipKur()}}).observe(document.documentElement);ipKur();
