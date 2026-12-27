// "Kurabiyeyi ben yemedim": kurabiye bütün çizilir, sonra her kırtta bir ısırık eksilir. Film arayüzü film.js ile aynı: kare(sn).
import {G,E,S,el,C} from './motor.js';
export const ISIR=[.3,.62,.88,1.14]; // sn: ısırıklar; tanıtım filminin sesi de buradan okur
const X=425,Y=1045,OX=352,OY=1036; // kurabiyenin ortası; sonuna kadar kalan parçanın içindeki nokta
const YER=[[580,1000,64],[566,1092,50],[526,922,60],[516,1036,50]]; // sağdan, kediye bakan yandan
const CIP=[[380,980,17],[460,955,13],[350,1070,14],[440,1050,18],[405,1135,13],[490,1112,12],[525,990,14],[318,1010,11]];
const KIRINTI=[[0,602,1180,6],[0,640,1184,4],[1,575,1185,5],[1,622,1186,4],[2,590,1172,4],[3,556,1184,5],[3,611,1173,3.5]]; // ısırık, düştüğü yer, boy
// her ısırık: bir büyük daire ve kenarında üç diş izi
const DIS=YER.map(([x,y,r])=>[[x,y,r],...[128,180,232].map(a=>[x+Math.cos(a*Math.PI/180)*r*.78,y+Math.sin(a*Math.PI/180)*r*.78,r*.4])]);
const yendi=(x,y,k,pay=0)=>DIS.slice(0,k).some(d=>d.some(([a,b,r])=>Math.hypot(x-a,y-b)<r+pay));
function kenar(k){const p=[];for(let i=0;i<170;i++){const a=i/170*2*Math.PI,c=Math.cos(a),s=Math.sin(a);let r=0;
  for(;r<330;r+=1.5){const x=OX+c*r,y=OY+s*r,b=Math.atan2(y-Y,x-X),R=139*(1+.014*Math.sin(3*b+1)+.010*Math.sin(5*b));if(Math.hypot(x-X,y-Y)>R||yendi(x,y,k))break}
  p.push([OX+c*r,OY+s*r])}return p}
const ciz=k=>G(0,0,0,1,()=>{const p=kenar(k);el('path',{d:'M'+p.map(q=>q[0].toFixed(1)+' '+q[1].toFixed(1)).join('L')+'Z',fill:C.white});
  S([...p,p[0],p[1]],{w:7,wob:0,taper:.5});for(const[x,y,r]of CIP)if(!yendi(x,y,k,r))E(x,y,r,r*.85,{fill:'ink',w:2})});
export function kurabiye(svg){ciz(0);const butun=svg.lastChild;
  // geri kalanı zemin ve kediden sonra kurulur, çizimle değil filmle gelir
  return()=>{const n=svg._ops.length,hal=[],kir=[];
    G(0,0,0,1,()=>{for(let k=1;k<=YER.length;k++){ciz(k);hal.push(k)}for(const[,x,y,r]of KIRINTI)G(x,y,0,1,()=>E(0,0,r,r*.8,{fill:'ink',w:0}))});
    const dis=svg.lastChild,c=[...dis.children];svg._ops.length=n;hal.forEach((_,i)=>hal[i]=c[i]);kir.push(...c.slice(hal.length));
    const kare=t=>{const k=ISIR.filter(z=>t>=z).length,s=k?t-ISIR[k-1]:9,it=(-5*Math.exp(-s/.045)).toFixed(2); // her ısırıkta küçük bir irkilme
      butun.style.display=k?'none':'';hal.forEach((g,i)=>{g.style.display=i+1==k?'':'none';g.setAttribute('transform',`translate(${it} 0)`)});
      kir.forEach((g,i)=>{const[b,x,y]=KIRINTI[i],u=Math.min(1,Math.max(0,(t-ISIR[b])/.28)),[bx,by]=YER[b];g.style.display=t>=ISIR[b]?'':'none';
        g.setAttribute('transform',`translate(${(bx-20+(x-bx+20)*u).toFixed(1)} ${(by+(y-by)*u*u).toFixed(1)})`)})};
    return{sure:ISIR.at(-1)+.4,kare,dis}}}
