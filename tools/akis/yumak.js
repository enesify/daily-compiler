// Yumak: sahneleri bağlayan ipin ucu. Açılışta kedi uyanır, yumağı gazetenin kenarından iter; yumak ipi çözerek aşağı iner
// ve okuru sonraki sahneye götürür. Sonraki iplerde yumağı kaydırma yürütür (akis.js).
import {C} from './motor.js';
const PI=Math.PI;
import {mk,uzuv,daire,yumus,oran,kar} from './film.js';
export const IPX=88; // yumağın düştüğü x (sahne 1'in ölçüsünde); ilk ip burada başlar
export const YCAP=34;
export function yumak(p){
  const g=mk('g',{},p),d=mk('g',{},g);mk('path',{d:daire(0,0,33,33,2),fill:C.teal,stroke:C.ink,'stroke-width':4,'stroke-linejoin':'round'},d);
  mk('path',{d:'M-27 -12Q-4 -30 22 -19M-31 2Q-4 -18 29 -6M-28 14Q0 -4 31 8M-6 30Q-16 8 2 -8M8 30Q2 14 14 0M20 24Q17 14 23 6',fill:'none',stroke:C.paper,'stroke-width':2.6,'stroke-linecap':'round',opacity:.85},d);
  return(x,y,r,rot,op=1)=>{g.setAttribute('transform',`translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${(r/YCAP).toFixed(3)})`);d.setAttribute('transform',`rotate(${rot.toFixed(1)})`);g.style.opacity=op}}
// kx,ky,k kedinin yeri ve ölçeği; zler uyku harfleri; gazetenin üst kenarı (120,640)'tan sağa doğru yükselir
export function itme(svg,{kx,ky,k,zler}){
  const dis=mk('g',{},svg),ip=mk('path',{fill:'none',stroke:C.teal,'stroke-linecap':'round','stroke-width':2.6,'vector-effect':'non-scaling-stroke'},dis),top=yumak(dis);
  const kedi=mk('g',{transform:`translate(${kx} ${ky}) scale(${k})`},dis),pati=mk('path',{fill:C.ink},kedi);
  const goz=[-106,-74].map(x=>{mk('ellipse',{cx:x,cy:-33,rx:11,ry:8,fill:C.ink},kedi);
    return[mk('path',{d:`M${x-8} -34Q${x} -27 ${x+8} -34`,fill:'none',stroke:C.paper,'stroke-width':2.6,'stroke-linecap':'round'},kedi),mk('ellipse',{cx:x,cy:-35,rx:8.5,fill:C.paper},kedi),mk('ellipse',{fill:C.ink},kedi),x]});
  const ust=x=>640-(x-120)*.0699,B0=292,T0=.95,T1=1.5,T2=2.05,Z=2.5,sure=4.5;
  // yumak indikten sonra sayfa da peşinden üç kez, giderek azalarak aşağı iner ve geri yaylanır (0-1)
  const zipla=t=>{let b=Z;for(const[d,g]of[[.82,1],[.66,.6],[.5,.28]]){if(t<b)return 0;if(t<b+d)return g*Math.pow(Math.sin(PI*(t-b)/d),1.25);b+=d}return 0};
  function kare(t){t=Math.min(t,sure);
    const m=svg.getScreenCTM(),s=svg._ip?.getBoundingClientRect(),son=m&&s?(s.top-m.f)/m.d:1245;
    const ac=yumus(oran(t,.4,.55));zler.forEach((z,i)=>z.style.opacity=1-oran(t,.35+i*.08,.6+i*.08));
    // top: kenara yuvarlanır, köşeyi döner, düşer
    let x,y,rot;const u=oran(t,T0,T1),d=oran(t,T1,T2);
    if(t<T1){x=kar(B0,112,u*u*.75+u*.25);y=ust(x)-YCAP-2}else{const f=d*d*.8+d*.2,q=yumus(oran(d,0,.35));x=kar(112,IPX,q);y=kar(ust(112)-YCAP-2,son,f)}
    rot=(x-B0)/YCAP*57.3-d*420;
    const bel=yumus(oran(t,0,.25));top(x,y,YCAP*kar(.5,1,bel),rot,t>=T2?0:bel);
    // patinin ucu: çekili → topa uzanır → iter → ipin ucunda kalır
    const uz=yumus(oran(t,.7,T0)),it=Math.sin(Math.PI*oran(t,T0,T0+.4)),px=kar(-112,-150,uz)-it*20,py=-9-it*3;
    pati.setAttribute('d',uzuv([[-78,-16,13],[(px-78)/2,-15-it*4,12],[px,py,11.5]],1));pati.style.opacity=t>.7?1:0;
    const by=oran(t,1.2,2)*5;goz.forEach(([ka,ak,be,gx])=>{ka.style.opacity=ac>.2?0:1;ak.setAttribute('ry',9.5*ac);ak.style.opacity=be.style.opacity=ac>.2?1:0;
      be.setAttribute('cx',gx-3.4);be.setAttribute('cy',-36+by);be.setAttribute('rx',3.2);be.setAttribute('ry',6.6*ac)});
    // ip: patinin altından gazetenin kenarına, oradan topa
    const ax=342;if(t<T0)ip.setAttribute('d','');
    else if(t<T1||y<690)ip.setAttribute('d',`M${ax} ${ust(ax)-3}L${Math.max(x,122).toFixed(1)} ${(ust(Math.max(x,122))-3).toFixed(1)}`+(x<122?`L${x.toFixed(1)} ${y.toFixed(1)}`:''));
    else ip.setAttribute('d',`M${ax} ${ust(ax)-3}L128 ${ust(128)-3}Q${IPX} ${ust(100)} ${IPX} 690L${IPX} ${Math.min(y,son+2).toFixed(1)}`);
    // sahnenin altından sonrası sayfadaki ipin
    const w=oran(t,T2,Z+.12);svg._iner?.(1-(1-w)*(1-w),zipla(t),t>=sure)}
  return{sure,kare,dis}}
