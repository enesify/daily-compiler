#!/usr/bin/env python3
"""Tanıtım filminin sesleri: hepsi burada üretilir, telifli kayıt yoktur.

Kullanım: python3 ses.py <çalışma klasörü> [klavye.wav]
Çizim anları anlar.json'dan gelir (cek.py an). Klavye kaydı yayıncınındır ve repoda DURMAZ; verilmezse tuş sesi sentezlenir.
Dersler: gürültü temelli sesler (kalem, ip, oda sesi) üst üste binince cızırtı olur, çok az kullanılır. Zil yalnızca kapıda çalar.
Keskin vuruşlar yansıma efektinden geçmez, yankı gibi duyulur.
"""
import json, os, sys, wave
import numpy as np
from scipy.signal import butter,find_peaks,sosfilt
os.chdir(sys.argv[1]); KAYIT=sys.argv[2] if len(sys.argv)>2 else None
J=json.load(open('anlar.json')); A=J['S']; Z=J['Z']
SR=48000; SON=Z['SON']; N=int(SR*SON); M=np.zeros((N+SR*2,2)); R=np.random.default_rng(7)
AY=Z['AYRIL']; CIZ=Z['CIZ']; F0=Z['FILM']; H=Z['HIZ']
bas=lambda k:AY[k-1]+.32
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=SR,output='sos'),x)
def zar(n,a=.004,b=.03):
    e=np.ones(n); i=max(1,int(a*SR)); j=max(1,int(b*SR)); i=min(i,n//2); j=min(j,n//2); e[:i]=np.linspace(0,1,i)**.7; e[-j:]*=np.linspace(1,0,j)**1.5; return e
def koy(x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=len(M): return
    x=x[:len(M)-i]; a=(pan+1)*np.pi/4; M[i:i+len(x),0]+=x*g*np.cos(a)*1.2; M[i:i+len(x),1]+=x*g*np.sin(a)*1.2
gur=lambda d:R.standard_normal(int(d*SR))
px=lambda x:float(np.clip((x-540)/540,-1,1))*.55
def nrm(x): return x/(np.abs(x).max()+1e-9)
def kalem(d,sert=1): # kurşun kalem: dokulu, hızla değişen hışırtı
    n=int(d*SR); x=bp(gur(d),900,2800); m=lp(np.abs(gur(d)),38); m=m/(m.max()+1e-9); return nrm(x*(.35+.65*m)*zar(n,.008,.05))*sert
def kececi(d): n=int(d*SR); x=bp(gur(d),500,2100); e=np.sin(np.linspace(0,np.pi,n))**.6; return nrm(x*e)
def tok(f,d=.09,g=.5): # yumuşak vuruş
    n=int(d*2.2*SR); t=np.arange(n)/SR; fr=f*(1+.9*np.exp(-t/.018)); return nrm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/d*2.4)+g*lp(R.standard_normal(n),1400)*np.exp(-t/.018))
def adim(f): # pati: kısa, tiz ve tok; gürültüsüz tahta tıkı
    n=int(.09*SR); t=np.arange(n)/SR; fr=f*(1+.35*np.exp(-t/.006)); w=2*np.pi*np.cumsum(fr)/SR
    return nrm((np.sin(w)*np.exp(-t/.017)+.35*np.sin(2.7*w)*np.exp(-t/.006)+.5*np.sin(.5*w)*np.exp(-t/.022))*zar(n,.0012,.02))
def cin(f,d,ps=((1,1),(2.76,.45),(5.4,.18))):
    n=int(d*SR); t=np.arange(n)/SR; return nrm(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/d*4*k**.5) for k,a in ps)*zar(n,.002,.05))
def tus():
    n=int(.07*SR); t=np.arange(n)/SR; x=bp(R.standard_normal(n),1800,6500)*np.exp(-t/.006)+.55*np.sin(2*np.pi*R.uniform(280,360)*t)*np.exp(-t/.016); y=np.zeros(n); k=int(.026*SR); y[k:]=(bp(R.standard_normal(n),2500,7000)*np.exp(-t/.004))[:n-k]*.35; return nrm(x+y)
def dusus(d): n=int(d*SR); t=np.arange(n)/SR; u=t/d; f=1150-650*u**1.4; return nrm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*np.clip(u*1.02,0,1))**.8)
def kagit(d): n=int(d*SR); t=np.arange(n)/SR; x=bp(gur(d),900,7000); m=lp(np.abs(gur(d)),60); return nrm(x*(m/m.max())**1.5*np.exp(-t/d*3))
def mirilti(d): n=int(d*SR); t=np.arange(n)/SR; x=bp(gur(d),110,620); am=np.clip(np.sin(2*np.pi*24*t),0,1)**1.5; return nrm(x*am*(.75+.25*np.sin(2*np.pi*.9*t))*zar(n,.12,.22))

# 0 · açılış
koy(mirilti(.95),0,.30,-.1)
koy(tok(330,.05,.3),.72,.10,-.1)                       # gözler
koy(tok(240,.07),.3+.95,.30,-.2)                        # pati
for i,z in enumerate((0,.16,.3,.42,.51)): koy(tok(200+14*i,.04,.15),1.27+z,.07,-.25-.05*i)
koy(dusus(.55),1.8,.17,-.45);
koy(tok(170,.09),2.68,.16,-.45)
# kamera ve ip
for a in AY:
    for i,z in enumerate((-.1,.1,.27,.41,.52)): koy(tok(205-9*i,.045,.12),a+z,.085-.008*i,.2-.4*z)   # yumağın yumuşak yuvarlanışı
# çizimler: her hat kendi anında
VUR=[]
for k in range(1,7):
    for q in A[k]:
        t=bas(k)+q['t']*CIZ[k]; d=max(.045,q['d']*CIZ[k])
        if q.get('vur'):
            VUR.append(t); continue
        if q['yz'] or q['y']<-500: continue
        if 'alert' in q['c']: koy(kececi(.17),t,.25,px(q['x'])); continue
        if k==4 and 'teal' in q['c'] and q['s'] and q['y']<760 and q['w']>200: koy(kececi(.2),t,.42,px(q['x'])); continue
        if k==2 and q['s'] and 15<q['w']<30 and 770<q['y']<860 and q['x']<520: 
            continue
        if q['tar'] or not q['s'] or q['len']<330: continue
        koy(kalem(min(d*1.1,.3)),t,.028,px(q['x']))
# 1 · gece böcekleri
def bocek(f):
    x=np.zeros(int(.2*SR))
    for i in range(4):
        n=int(.02*SR); s=int(i*.036*SR); x[s:s+n]+=np.sin(2*np.pi*f*np.arange(n)/SR)*np.hanning(n)
    return x
for t in np.arange(4.35,6.95,.52): koy(bocek(4250),t,.030*min(1,(t-4.0)*1.2),.45); koy(bocek(3900),t+.27,.018,-.5)
# 2 · klavye: yayıncının kaydı doğal ritmiyle, tek parça; ekrandaki tuşlar bu ritme göre çizilir
def klavye(yol):
  w=wave.open(yol); kl=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); a,z=2.105,4.80
  kl=sosfilt(butter(2,170,'high',fs=SR,output='sos'),kl)[int(a*SR):int(z*SR)]
  kl=.3*kl+.7*lp(kl,2600); kl=lp(kl,5200)                                       # tizi yumuşat
  # her vuruş (basış ve bırakış) ayrı ayrı: 2 ms'de açılır, ~20 ms sabit kalır, sonra hızla söner; odanın yankısı kesilir
  ev=np.sqrt(np.convolve(kl**2,np.ones(144)/144,'same')); pk,_=find_peaks(ev,height=ev.max()*.10,distance=int(.045*SR)); kp=np.zeros(len(kl)); nn=np.arange(len(kl))/SR
  for p in pk: u=nn-(p/SR-.007); kp=np.maximum(kp,np.where(u<0,np.exp(-(u/.002)**2),np.where(u<.02,1,np.exp(-(u-.02)/.011))))
  kl=kl*kp*zar(len(kl),.012,.05); return nrm(kl)*.5,min(VUR)+.03-(2.135-a)
if KAYIT: KL,KT=klavye(KAYIT)
else:
    KL,KT=np.zeros(int(2.8*SR)),min(VUR)
    for v in VUR: x=tus(); i=int((v-KT+.03)*SR); KL[i:i+len(x)]+=x*R.uniform(.34,.46)
# 5 · kurabiye
c=bas(5)+.60*CIZ[5]
for i in range(4):
    n=int(.075*SR); x=np.zeros(n); 
    for _ in range(9): s=R.integers(0,n-400); x[s:s+400]+=R.standard_normal(400)*np.exp(-np.arange(400)/70)
    koy(nrm(bp(x,700,5200)),c+i*.085,.17-.02*i,-.2)
# 6 · kapanış filmi
Fz=lambda x:F0+x/H
P=np.arange(0,3.1,.004); u=P/3.1; gi=np.where(u<.8,u/.9,(.8+(u-.8)-(u-.8)**2/.4)/.9); p=700*(gi-1)/1.25/112+.12
for d in(0,.25,.5,.75):
    f=np.floor(p+d); 
    for i in np.nonzero(np.diff(f)>0)[0]:
        z=P[i]/3.1
        if z<.12: continue
        koy(adim((610,540,660,575)[int(d*4)]*R.uniform(.97,1.03)),Fz(P[i]),(.10+.13*z)*(1 if d in(.25,.75) else .8),-.75+.5*z)
koy(kagit(.32),Fz(3.72),.36,-.05); koy(tok(120,.1,.9),Fz(3.79),.42,-.05)
koy(tok(150,.09,.6),Fz(4.72),.10,-.3)
for i in range(4):
    z=5.3+2.05*(i+.42)/4; n=int(.11*SR); t=np.arange(n)/SR; x=bp(R.standard_normal(n),900,3200)*np.sin(np.pi*t/.11)**1.5; koy(nrm(x),Fz(z),.075,-.3)
D=7.95; koy(dusus(.5/H+.02),Fz(D),.16,-.15)
for t,g,f in((D+.5,.42,165),(D+1,.24,185),(D+1.32,.14,205),(D+1.5,.07,220)): koy(tok(f,.085,.55),Fz(t),g,-.12)
koy(tok(235,.06,.4),Fz(9.74),.20,-.15)
koy(mirilti(1.5),Fz(9.95),.26,-.2)
# kapı zili
def zil(f,d): return cin(f,d,((1,1),(2,.32),(3,.16),(4.2,.07)))
koy(zil(659.3,1.5),Fz(10.25),.17,.05); koy(zil(523.3,2.0),Fz(10.25)+.42,.17,.05)
# küçük oda: kısa, sessiz yansıma
Y=np.zeros_like(M)
for ms,g in((23,.16),(37,.12),(53,.09),(71,.06),(97,.04)): k=int(ms*SR/1000); Y[k:]+=M[:-k][:,::(-1 if ms%2 else 1)]*g
M=M+np.stack([lp(Y[:,0],3800),lp(Y[:,1],3800)],1); koy(KL,KT,1,-.2); M=M[:N]; k=int(.35*SR); M[-k:]*=np.linspace(1,0,k)[:,None]
M/=np.abs(M).max(); M*=.72; M=np.tanh(M*1.35)/np.tanh(1.35)*.8

# Zemin müziği (MUZIK=1): 75 vuruş/dk, 12 ölçü = 38,4 sn. Keçeli piyano ve kontrbas; do majör, kapı zilinin mi-do'suna çözülür.
# Efekt çalınca kendini kısar. Parça bu dosyada yazılmıştır, telifli değildir.
def piyano(m,d,v):
    f=440*2**((m-69)/12); n=int((d+1.6)*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for h in range(1,9):
        fh=f*h*np.sqrt(1+.00035*h*h)
        if fh>5000: break
        a=(1/h**1.7)*(.75+.25*np.cos(h*1.3)); T=max(.25,2.6*(220/f)**.45/h**.75)
        for dt in(-.35,.4): x+=.5*a*np.sin(2*np.pi*(fh+dt*h**.3)*t+h)*(.65*np.exp(-t/(T*.35))+.35*np.exp(-t/T))
    son=np.clip((d+.25-t)/.25,0,1)**1.5; son=np.where(t<d,1,np.maximum(son,0)); at=1-np.exp(-t/(.007+.006*(1-v)))
    return lp(x*at*np.where(t<d,1,np.exp(-(t-d)/.28)),900+1500*v)*v
def bas_teli(m,d,v):
    f=440*2**((m-69)/12); n=int((d+.5)*SR); t=np.arange(n)/SR
    x=sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t/(1.1/h**.8)) for h,a in((1,1),(2,.42),(3,.2),(4,.08)))
    return x*(1-np.exp(-t/.009))*np.where(t<d,1,np.exp(-(t-d)/.12))*v
def muzik():
    g=np.random.default_rng(11); V=.8; B=np.zeros((N+SR*4,2))
    def cal(x,t,k,pan):
        i=max(0,int((t+g.normal(0,.007))*SR)); a=(pan+1)*np.pi/4; B[i:i+len(x),0]+=x*k*np.cos(a); B[i:i+len(x),1]+=x*k*np.sin(a)
    AK=[(36,(55,60,64)),(45,(57,60,64)),(41,(57,60,65)),(43,(55,59,62)),(36,(55,60,64)),(40,(55,59,64)),(41,(57,60,64)),(38,(57,62,65)),(45,(57,60,64)),(41,(57,60,65)),(43,(53,59,62)),(36,(55,60,64))]
    EZ=[[(0,64),(2,67)],[(0,72),(1.5,71),(2,69)],[(0,69),(2,72)],[(0,71),(2,67)],[(0,76),(1.5,74),(2,72)],[(0,71),(2,67)],[(0,69),(1.5,72),(2,76)],[(0,74),(2,71)],[(0,72),(2,76)],[(0,69),(1.5,67),(2,65)],[(0,65),(2,67)],[]]
    for b,((kok,ak),ez) in enumerate(zip(AK,EZ)):
        t0=b*4*V; son=b==len(AK)-1
        cal(bas_teli(kok+(12 if kok<40 else 0),(3.0 if son else 1.45),.8),t0,.34,0)
        if not son: cal(bas_teli(kok+(12 if kok<40 else 0)+7,.6,.5),t0+2*V,.26,0)
        if son:
            for k,m in enumerate(ak): cal(piyano(m,2.6,.34),t0+k*.05,.30,-.15+.15*k)
        else:
            for k,m in((.5,ak[0]),(1,ak[1]),(1.5,ak[2]),(2.5,ak[1]),(3,ak[2]),(3.5,ak[1])): cal(piyano(m,.7,g.uniform(.24,.33)),t0+k*V,.24,-.28+.2*(k%2))
        for k,m in ez: cal(piyano(m,1.25,g.uniform(.42,.52)),t0+k*V,.36,.18)
    Y=np.zeros_like(B)                                                       # yumuşak oda
    for ms,k in((41,.20),(67,.17),(103,.14),(151,.11),(211,.08),(283,.055)): i=int(ms*SR/1000); Y[i:]+=B[:-i][:,::(-1 if ms%4==3 else 1)]*k
    B=B+np.stack([lp(Y[:,0],1800),lp(Y[:,1],1800)],1); B=B[:N]; B/=np.abs(B).max()
    B[:int(.5*SR)]*=np.linspace(0,1,int(.5*SR))[:,None]; return B
if os.environ.get('MUZIK'):
    zf=lp(np.abs(M).max(1),7).clip(0); kis=1/(1+7*zf); m=muzik()*float(os.environ.get('MUZIK_SEVIYE','.11'))
    k=int(1.0*SR); m[-k:]*=np.linspace(1,0,k)[:,None]; M=np.clip(M+m*kis[:,None],-.98,.98)
    print('muzik dB',round(20*np.log10(np.sqrt((m**2).mean())),1),'efekt dB',round(20*np.log10(np.sqrt(((M-m*kis[:,None])**2).mean())),1))
with wave.open('efekt.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1)*32767).astype('<i2').tobytes())
