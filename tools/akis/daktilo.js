// Daktilo: kâğıt antetlidir (gazetenin logosu baştan üstündedir); tuş sayısı sabittir; her vuruşta bir tuş basılır, yazı merdanenin üstünde belirir, satır bitince kâğıt yükselir. Film arayüzü film.js ile aynı: kare(sn).
import {G,E,F,L,box,el,rows,tuval} from './motor.js';
export const VURUS=[2.135,2.294,2.416,2.603,2.848,2.981,3.119,3.319,3.644,3.805,3.938,4.164,4.482].map(x=>x-2.135+.1); // sn: yayıncının klavye kaydındaki ritim
const TUS=[13,4,20,8,16,2,22,11,6,25,14,1,19]; // her vuruşta basılan tuş (0-26)
// satırlar: kaç vuruşta yazılır ve o satır yazılırken kâğıdın ne kadar aşağıda durduğu
const ADET=[4,2,2,2,1,1,1],ALTTA=[136,111,89,67,45,23,1],BAS=[[-104,-58],[-47,-12],[-1,42],[53,94]]; // ilk satır haberin başlığı: dört vuruş, dört kalın sözcük
const y3=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
const yerTus=i=>{const r=Math.floor(i/9),k=i%9;return[-128+k*32-r*3,-92+r*30]};
export function daktilo(svg,logo){
  let kagit,baslik=[],satir=[];const id='dkt'+svg.dataset.kart,tus=[];
  // kâğıt merdanenin arkasından çıkar: alt kısmı kırpılır
  el('rect',{x:-220,y:-480,width:440,height:309},el('clipPath',{id}));
  G(0,0,0,1,()=>G(0,0,0,1,()=>{kagit=tuval();F([[-120,-120],[-128,-430],[118,-440],[120,-120]],{fill:'white',w:5});
    logo(-108,-416,206);L(-108,-369,98,-370,{w:3.4});
    const n=svg._ops.length;for(const[a,b]of BAS){const k=kagit.childNodes.length;box(a,-349,b-a,11,{fill:'ink',w:1.6,wob:.5});baslik.push([...kagit.childNodes].slice(k))}
    for(let i=0;i<6;i++){const a=kagit.childNodes.length;rows(-104,-316+i*22,i==5?120:rr(i),1,22);satir.push([...kagit.childNodes].slice(a))}svg._ops.length=n}),{'clip-path':`url(#${id})`});
  return{tuslar(){for(let i=0;i<27;i++){const[x,y]=yerTus(i);G(x,y,0,1,()=>{tus.push(tuval());E(0,0,10,8,{w:3,fill:'paper'})})}},
    film(){let dis,basili=[];const n=svg._ops.length;G(350,880,0,1,()=>{dis=tuval();TUS.forEach(i=>{const[x,y]=yerTus(i);G(x,y+4,0,1,()=>{basili.push(tuval());E(0,0,11,8,{w:3,fill:'ink'})})})});svg._ops.length=n;
      const ilk=ADET.map((_,i)=>ADET.slice(0,i).reduce((a,b)=>a+b,0)); // satırın ilk vuruşu
      const kare=t=>{const v=VURUS.filter(z=>t>=z).length;
        let y=ALTTA[0];for(let i=1;i<=ADET.length;i++){const son=VURUS[(ilk[i]??VURUS.length)-1];y+=((ALTTA[i]??0)-ALTTA[i-1])*y3((t-son-.05)/.08)}
        kagit.setAttribute('transform',`translate(0 ${y.toFixed(1)})`);
        baslik.forEach((s,i)=>s.forEach(e=>e.style.display=i<v?'':'none'));
        satir.forEach((s,i)=>{const p=Math.max(0,v-ilk[i+1])/ADET[i+1],k=Math.round(s.length*Math.min(1,p));s.forEach((e,j)=>e.style.display=j<k?'':'none')});
        TUS.forEach((k,i)=>{const b=t>=VURUS[i]&&t<VURUS[i]+.11;basili[i].style.display=b?'':'none'});
        tus.forEach((g,k)=>g.style.display=TUS.some((q,i)=>q==k&&t>=VURUS[i]&&t<VURUS[i]+.11)?'none':'')};
      return{sure:VURUS.at(-1)+.3,kare,dis}}}}
const rr=i=>[196,186,200,190,198][i];
