// Tanıtım filmi: sitedeki sahneleri (tools/akis) tek kamerayla gezer. seek(t) her kareyi yalnızca t'den kurar.
import {start,outline} from '../../akis/motor.js';
import {cards} from '../../akis/kartlar.js';
import {yumak} from '../../akis/yumak.js';
import {AC,SATIR,KIRP} from '../../akis/goz.js';
import {ISIR} from '../../akis/kurabiye.js';
import {VURUS} from '../../akis/daktilo.js';
import {NOTLAR,ALET,YAZ as KOMUT,OLDU,ADIMI,UYAN,CUBUK} from './icerik.js';
import {LOGO,INIS,SURT,GOSTER,durt} from './son.js';
import {G,KAY,ACIL,HIZ,AYRIL,FILM,SON,IMZA,SAHNE,SIRA,bas,CIZ} from './zaman.js';
const NS='http://www.w3.org/2000/svg',W=document.getElementById('dunya'),yum=t=>{t=Math.max(0,Math.min(1,t));return t*t*t*(t*(6*t-15)+10)},or=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a))),ease=t=>1-(1-t)*(1-t);
const yer=t=>{let y=0;AYRIL.forEach(a=>y+=G*yum((t-a)/KAY));return y};
const S=[],SARK=1186;let YAZ=0;
function kur(){
  SAHNE.forEach(([k,h,gece,gec=0],i)=>{const d=document.createElement('div');d.className='pano'+(gece?' gece':'')+(k=='son'?' son':'');d.style.top=i*G+'px';W.appendChild(d);
    const s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 1080 1350');s.dataset.kart=k;d.appendChild(s);
    const b=document.createElement('h2');if(!i)b.className='ilk';b.innerHTML=h.map(x=>`<span>${x}</span>`).join('');d.appendChild(b);
    start(s,k);cards[k]();
    let t=0,uc=0;const q=s._ops.map(e=>{if(e._dur)t=Math.max(t,uc)+e._dur;const p=e._s,tar=e.parentNode.hasAttribute('clip-path'),D=p?Math.min(tar?200:520,60+p.len*.8):170,o={e,s:p,t0:t,d:D,g:-1};uc=Math.max(uc,t+D);t+=tar?5:p?D*(p.len>120?.42:.2):14;return o});
    // Blokları olan sahnede her blok kendi saniyesinde çizilir (icerik.js)
    if(s._blok)s._blok.forEach(([n,a,z],k,B)=>{const l=q.slice(n,B[k+1]?.[0]),lo=Math.min(...l.map(x=>x.t0)),c=(z-a)*1000/(Math.max(...l.map(x=>x.t0+x.d))-lo);l.forEach(x=>{x.t0=a*1000+(x.t0-lo)*c;x.d*=c})});
    if(k==5){const o=q[s._tus-1];YAZ=bas(i)+(o.t0+o.d)/Math.max(...q.map(o=>o.t0+o.d))*CIZ[i]} // tuşlar çizilir çizilmez yazmaya başlar; sandalye ve kedi o sırada çizilir
    S.push({s,q,son:s._blok?CIZ[i]*1000:Math.max(...q.map(o=>o.t0+o.d)),gec,sp:[...b.children],film:s._film})});
  // ipler
  const ip=document.createElementNS(NS,'svg');ip.id='ip';ip.setAttribute('viewBox',`0 0 1080 ${G*SAHNE.length}`);W.appendChild(ip);
  const yol=[[88,SARK,760,G+36],[540,1236,250,G+36],[540,1262,800,G+36],[520,1236,700,G+36],[540,1236,860,G+36],[520,1236,300,G+36],[540,1236,590,G+36]];
  yol.forEach(([x,y,X,Y],i)=>{const p=document.createElementNS(NS,'path'),o=i*G,h=Y-y;p.setAttribute('d',`M${x} ${y+o}C${x} ${y+h*.62+o} ${X} ${y+h*.38+o} ${X} ${Y+o}`);ip.appendChild(p);const L=p.getTotalLength();p.style.strokeDasharray=L;p._L=L;S[i].ip=p;S[i].top=yumak(ip)});
  S[SIRA[20]].film.perde.remove(); // karede sol kenar gerçek kenardır, perdeye gerek yok
  S[0].s._iner=p=>{S[0].in=p};
  // açılışta yumak köşedeki logonun üstünde asılı kalır, ipin ucunda hafifçe yaylanır
  S[0].s._ip={getBoundingClientRect(){const m=S[0].s.getScreenCTM();return{top:SARK*m.d+m.f}}}}
function seek(t){
  W.style.transform=`translateY(${-yer(t).toFixed(2)}px)`;
  S.forEach((o,i)=>{const T=(t-bas(i))/CIZ[i||1]*o.son;
    if(i&&T<=0){if(o.dur!==0){o.dur=0;o.q.forEach(x=>{x.e.style.visibility='hidden';x.g=-1})}}
    else for(const x of o.q){const p=i?Math.max(0,Math.min(1,(T-x.t0)/x.d)):1;if(p===x.g)continue;x.g=p;o.dur=1;x.e.style.visibility=p>0?'visible':'hidden';if(p<=0)continue;
      if(x.s)x.e.setAttribute('d',p<1?outline(x.s.inp.slice(0,Math.max(3,Math.ceil(x.s.inp.length*ease(p)))),x.s.w,x.s.taper):x.s.d);else x.e.style.fillOpacity=p<1?p:''}
    o.sp.forEach((e,j)=>{const u=i?yum(or(t,bas(i)+o.gec+.1+j*.2,bas(i)+o.gec+.65+j*.2)):1;e.style.clipPath=u<1?`inset(-20% ${100-u*104}% -20% -5%)`:'none'});
    if(o.film){const f=i==SIRA[20]?(t-FILM)*HIZ:i==SIRA[5]?t-YAZ:i==SIRA.son?t-IMZA:o.s._blok?t-bas(i):i?t-bas(i)-CIZ[i]:t-ACIL;o.film.kare(Math.max(0,f));o.film.dis.style.visibility=i&&f<0?'hidden':'visible'}
    if(o.ip){const a=AYRIL[i],git=yum(or(t,i?a-.3:a,a+.82)),bek=i?.1*yum(or(t,bas(i)+CIZ[i]*.75,bas(i)+CIZ[i]+.35)):(s=>s>0?.055*Math.exp(-s*4)*Math.abs(Math.sin(s*8)):0)(t-ACIL-2.05),p=Math.max(bek,git*1);
      const g=i||o.in>0;o.ip.style.strokeDashoffset=o.ip._L*(1-p);o.ip.style.opacity=p>0?1:0;const n=o.ip.getPointAtLength(o.ip._L*p),r=(i?30:34)*(1-.35*p);
      o.top(n.x,n.y,r,-n.y*1.3+n.x*.6,g&&p>0?Math.min(1,(1-p)/.06,i?p/.03:1):0)}});
  // Bant: logo solda, adres sağda, bütün film boyunca sabit. İmzada ikisi köşelerinden yerlerine büyür, slogan yazılır; kedi logoyu iter (son.js).
  const u=yum(or(t,IMZA+.05,IMZA+1.05)),w=yum(or(t,IMZA+.13,IMZA+1.13)),ara=(a,b,p)=>a+(b-a)*p,y=yer(t),dt=durt(t-IMZA);
  document.querySelectorAll('.bant').forEach((b,n)=>{const[l,a]=b.children,L0=250/860,A0=36/56,en=a.offsetWidth;
    l.style.transform=`translate(${(ara(70,LOGO.x,u)+dt.x).toFixed(2)}px,${(ara(1262,LOGO.y,u)+dt.y).toFixed(2)}px) rotate(${dt.r.toFixed(3)}deg) scale(${ara(L0,LOGO.w/860,u).toFixed(4)})`;
    a.style.transform=`translate(${ara(1010-en*A0,540-en/2,w).toFixed(2)}px,${ara(1262,870,w).toFixed(2)}px) scale(${ara(A0,1,w).toFixed(4)})`;
    if(n){const g=SAHNE.findIndex(s=>s[2]),k=(g<0?1e6:g*G)-y;b.style.clipPath=`inset(${Math.max(0,Math.min(1350,k)).toFixed(1)}px 0 ${Math.max(0,Math.min(1350,-k)).toFixed(1)}px 0)`}
    else{const g=SAHNE.findIndex(s=>s[2]),k=(g<0?1e6:g*G)-y;b.style.clipPath=k>=1350||k<=-1350?'none':k>=0?`inset(0 0 ${(1350-k).toFixed(1)}px 0)`:`inset(${(1350+k).toFixed(1)}px 0 0 0)`}});
  const sl=document.getElementById('slogan'),v=yum(or(t,IMZA+.95,IMZA+1.5));sl.style.top='776px';sl.firstElementChild.style.clipPath=`inset(-20% ${100-v*106}% -20% -5%)`}
window.hazir=Promise.all(['600 20px Newsreader','italic 400 20px Newsreader','600 20px "IBM Plex Sans Condensed"','500 20px "IBM Plex Mono"','400 20px Mansalva'].map(f=>document.fonts.load(f,'ağıİşŞ{}a'))).then(()=>{kur();window.ZAMAN.VUR=VURUS.map(v=>YAZ+v);seek(0);return SON});window.seek=seek;window.S=S;window.ZAMAN={SIRA,AYRIL,CIZ,FILM,HIZ,SON,GOZ:{AC,SATIR,KIRP},ISIR,ICERIK:{NOTLAR,ALET,KOMUT,OLDU,ADIMI,UYAN,CUBUK},KAPAN:{IMZA,INIS,SURT,GOSTER}};
