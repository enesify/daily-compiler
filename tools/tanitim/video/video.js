// Tanıtım filmi: sitedeki sahneleri (tools/akis) tek kamerayla gezer. seek(t) her kareyi yalnızca t'den kurar.
import {start,outline} from '../../akis/motor.js';
import {cards} from '../../akis/kartlar.js';
import {yumak} from '../../akis/yumak.js';
import {AC,SATIR,KIRP} from '../../akis/goz.js';
import {ISIR} from '../../akis/kurabiye.js';
import {G,KAY,ACIL,HIZ,AYRIL,FILM,SON,IMZA,SAHNE,bas,CIZ} from './zaman.js';
const NS='http://www.w3.org/2000/svg',W=document.getElementById('dunya'),yum=t=>{t=Math.max(0,Math.min(1,t));return t*t*t*(t*(6*t-15)+10)},or=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a))),ease=t=>1-(1-t)*(1-t);
const yer=t=>{let y=0;AYRIL.forEach((a,k)=>y+=G*yum((t-a)/KAY));return y};
const S=[];
function kur(){
  SAHNE.forEach(([k,h,gece],i)=>{const d=document.createElement('div');d.className='pano'+(gece?' gece':'');d.style.top=i*G+'px';W.appendChild(d);
    const s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 1080 1350');s.dataset.kart=k;d.appendChild(s);
    const b=document.createElement('h2');if(!i)b.className='ilk';b.innerHTML=h.map(x=>`<span>${x}</span>`).join('');d.appendChild(b);
    start(s,k);cards[k]();
    let t=0,uc=0;const q=s._ops.map(e=>{if(e._dur)t=Math.max(t,uc)+e._dur;const p=e._s,tar=e.parentNode.hasAttribute('clip-path'),D=p?Math.min(tar?200:520,60+p.len*.8):170,o={e,s:p,t0:t,d:D,g:-1};uc=Math.max(uc,t+D);t+=tar?5:p?D*(p.len>120?.42:.2):14;return o});
    // Sıra numarasıyla seçilen hatlar: sahne çizimi değişirse aşağıdaki numaralar yeniden bulunmalı
    if(i==2&&q.length!==148||i==4&&q.length!==182)throw Error(`sahne ${k}: ${q.length} hat; video.js içindeki sıra numaralarını güncelleyin`);
    // 19 Aralık: yanlış cümle okunacak kadar bekler, sonra çizilir
    if(i==4)q.forEach((x,n)=>{if(n>=128)x.t0+=1.4/CIZ[4]*Math.max(...q.map(o=>o.g0=o.g0||o.t0+o.d))});
    // Daktilo: 27 tuş, klavye kaydındaki 13 vuruşun ritmiyle belirir (sn); kedi ve sandalye o sırada çizilir
    if(i==2){const top=Math.max(...q.map(o=>o.t0+o.d)),br=top/CIZ[2],b0=q[55].t0,k=q.slice(55,109),ritim=[2.135,2.294,2.416,2.603,2.848,2.981,3.119,3.319,3.644,3.805,3.938,4.164,4.482].map(x=>x-2.135);q.forEach(o=>o.g0=top);
      const el=[];k.forEach(o=>{if(!o.s||!el.length)el.push([]);el[el.length-1].push(o)});el.forEach((g,n)=>{const h=Math.floor(n/2);g.forEach(o=>{o.t0=b0+ritim[Math.min(12,h)]*br+(o.s?10:0);o.d=Math.min(o.d,60)});if(n%2==0&&h<13)g[0].vur=1});
      q.slice(109).forEach(o=>o.t0+=.55*br)}
    S.push({s,q,son:Math.max(...q.map(o=>o.g0||o.t0+o.d)),sp:[...b.children],film:s._film})});
  // ipler
  const ip=document.createElementNS(NS,'svg');ip.id='ip';ip.setAttribute('viewBox',`0 0 1080 ${G*7}`);W.appendChild(ip);
  const yol=[[88,1243,300,G-6],[300,1350,760,G+36],[540,1236,250,G+36],[540,1262,800,G+36],[520,1236,300,G+36],[540,1236,590,G+36]];
  yol.forEach(([x,y,X,Y],i)=>{const p=document.createElementNS(NS,'path'),o=i*G,h=Y-y;p.setAttribute('d',`M${x} ${y+o}C${x} ${y+h*.62+o} ${X} ${y+h*.38+o} ${X} ${Y+o}`);ip.appendChild(p);const L=p.getTotalLength();p.style.strokeDasharray=L;p._L=L;S[i].ip=p;S[i].top=yumak(ip)});
  S[6].film.perde.remove(); // karede sol kenar gerçek kenardır, perdeye gerek yok
  S[0].s._iner=p=>{S[0].in=p}}
function seek(t){
  W.style.transform=`translateY(${-yer(t).toFixed(2)}px)`;
  S.forEach((o,i)=>{const T=(t-bas(i))/CIZ[i||1]*o.son;
    if(i&&T<=0){if(o.dur!==0){o.dur=0;o.q.forEach(x=>{x.e.style.visibility='hidden';x.g=-1})}}
    else for(const x of o.q){const p=i?Math.max(0,Math.min(1,(T-x.t0)/x.d)):1;if(p===x.g)continue;x.g=p;o.dur=1;x.e.style.visibility=p>0?'visible':'hidden';if(p<=0)continue;
      if(x.s)x.e.setAttribute('d',p<1?outline(x.s.inp.slice(0,Math.max(3,Math.ceil(x.s.inp.length*ease(p)))),x.s.w,x.s.taper):x.s.d);else x.e.style.fillOpacity=p<1?p:''}
    o.sp.forEach((e,j)=>{const u=i?yum(or(t,bas(i)+.1+j*.2,bas(i)+.65+j*.2)):1;e.style.clipPath=u<1?`inset(-20% ${100-u*104}% -20% -5%)`:'none'});
    if(o.film){const f=i==6?(t-FILM)*HIZ:i?t-bas(i)-CIZ[i]:t-ACIL;o.film.kare(Math.max(0,f));o.film.dis.style.visibility=i&&f<0?'hidden':'visible'}
    if(o.ip){const a=AYRIL[i],git=yum(or(t,a-.3,a+.82)),bek=i?.1*yum(or(t,bas(i)+CIZ[i]*.75,bas(i)+CIZ[i]+.35)):.3*(o.in||0),p=Math.max(bek,git*1);
      const g=i||o.in>0;o.ip.style.strokeDashoffset=o.ip._L*(1-p);o.ip.style.opacity=p>0?1:0;const n=o.ip.getPointAtLength(o.ip._L*p),r=(i?30:34)*(1-.35*p);
      o.top(n.x,n.y,r,-n.y*1.3+n.x*.6,g&&p>0?Math.min(1,(1-p)/.06,i?p/.03:1):0)}});
  // İmza: kedi okura bakıp zil çalarken başlık silinir, yerine logo ve slogan gelir (öğe sayısı artmaz)
  if(t>=IMZA)S[6].sp.forEach((e,j)=>{const v=yum(or(t,IMZA+j*.08,IMZA+.35+j*.08));e.style.clipPath=`inset(-20% -5% -20% ${v*110-5}%)`});
  const im=document.getElementById('imza').children;[0,1].forEach(j=>{const v=yum(or(t,IMZA+.3+j*.35,IMZA+.95+j*.35));im[j].style.clipPath=`inset(-20% ${100-v*106}% -20% -5%)`});
  const u=document.getElementById('url'),z=yum(or(t,FILM+3.8/HIZ,FILM+3.8/HIZ+.6));u.style.clipPath=`inset(-20% ${100-z*104}% -20% -5%)`}
window.hazir=Promise.all(['600 20px Newsreader','italic 400 20px Newsreader','600 20px "IBM Plex Sans Condensed"','500 20px "IBM Plex Mono"','400 20px Mansalva'].map(f=>document.fonts.load(f,'ağıİşŞ{}a'))).then(()=>{kur();seek(0);return SON});window.seek=seek;window.S=S;window.ZAMAN={AYRIL,CIZ,FILM,HIZ,SON,GOZ:{AC,SATIR,KIRP},ISIR};
