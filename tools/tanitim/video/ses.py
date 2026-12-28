#!/usr/bin/env python3
"""Tanıtım filminin sesleri: hepsi burada üretilir, telifli kayıt yoktur.

Kullanım: python3 ses.py <çalışma klasörü> [klavye.wav]
Çizim anları anlar.json'dan gelir (cek.py an). Klavye kaydı yayıncınındır ve repoda DURMAZ; verilmezse tuş sesi sentezlenir.
Dersler: gürültü temelli sesler (kalem, keçe, kâğıt, ip, oda sesi) kulak tırmalar, müziğin yanında daha da sırıtır; çizim hareketleri
ya sessizdir ya da müzikle aynı tonda kısa bir vuruştur. Zil yalnızca kapıda çalar.
Keskin vuruşlar yansıma efektinden geçmez, yankı gibi duyulur.
"""
import json, os, sys, wave
import numpy as np
from scipy.ndimage import minimum_filter1d,uniform_filter1d
from scipy.signal import butter,find_peaks,lfilter,sosfilt
os.chdir(sys.argv[1]); KAYIT=sys.argv[2] if len(sys.argv)>2 else None
J=json.load(open('anlar.json')); A=J['S']; Z=J['Z']
SR=48000; SON=Z['SON']; N=int(SR*SON); M=np.zeros((N+SR*2,2)); R=np.random.default_rng(7)
AY=Z['AYRIL']; CIZ=Z['CIZ']; F0=Z['FILM']; H=Z['HIZ']
NE=Z['SIRA']; bas=lambda k:AY[k-1]+.32   # NE: sahnenin filmdeki sırası (zaman.js SIRA)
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
def damga(f): # çarpı: gürültüsüz, yuvarlak, tonlu vuruş (müzikle aynı seste)
    n=int(.26*SR); t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f*(1+.22*np.exp(-t/.014)))/SR
    return nrm((np.sin(w)*np.exp(-t/.055)+.22*np.sin(2*w)*np.exp(-t/.022)+.35*np.sin(.5*w)*np.exp(-t/.07))*zar(n,.004,.06))
def tok(f,d=.09,g=.5): # yumuşak vuruş
    n=int(d*2.2*SR); t=np.arange(n)/SR; fr=f*(1+.9*np.exp(-t/.018)); return nrm(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/d*2.4)+g*lp(R.standard_normal(n),1400)*np.exp(-t/.018))
def adim(f): # kedi adımı: yuvarlak kabarcık, "bıp"
    n=int(.08*SR); t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f*(1+.9*np.clip(t/.035,0,1)))/SR; return nrm(np.sin(w)*np.sin(np.pi*np.clip(t/.05,0,1))**1.2)
def tus():
    n=int(.07*SR); t=np.arange(n)/SR; x=bp(R.standard_normal(n),1800,6500)*np.exp(-t/.006)+.55*np.sin(2*np.pi*R.uniform(280,360)*t)*np.exp(-t/.016); y=np.zeros(n); k=int(.026*SR); y[k:]=(bp(R.standard_normal(n),2500,7000)*np.exp(-t/.004))[:n-k]*.35; return nrm(x+y)
def dusus(d): n=int(d*SR); t=np.arange(n)/SR; u=t/d; f=640-310*u**1.3; w=2*np.pi*np.cumsum(f)/SR; return nrm((np.sin(w)+.12*np.sin(2*w))*np.sin(np.pi*np.clip(u*1.02,0,1))**.8)
def prrt(): # kedinin selam sesi: titrek başlar, sonu yukarı kıvrılır; tonlu, gürültüsüz (gürültüden yapılan mırıltı sürtünme gibi duyuldu)
    s=.52; n=int(s*SR); t=np.arange(n)/SR; u=t/s; f=285+30*np.sin(u*3)+230*np.clip((u-.45)/.55,0,1)**1.6; w=2*np.pi*np.cumsum(f)/SR
    x=np.sin(w)+.55*np.sin(2*w)+.22*np.sin(3*w)+.08*np.sin(4*w); titre=np.clip(1-(u-.5)/.25,0,1)*.88
    x=lp(x*(1-titre*(.5+.5*np.cos(2*np.pi*27*t))),2100)*np.clip(t/.05,0,1)**1.3*np.clip((s-t)/.13,0,1)**1.3; return nrm(x)

# 0 · açılış
koy(prrt(),.28,.142,-.1)                                 # uykudan uyanırken
koy(tok(330,.05,.3),.72,.10,-.1)                       # gözler
koy(tok(240,.07),.3+.95,.30,-.2)                        # pati
for i,z in enumerate((0,.16,.3,.42,.51)): koy(tok(200+14*i,.04,.15),1.27+z,.07,-.25-.05*i)
koy(dusus(.55),1.8,.10,-.45)
koy(tok(170,.09),2.37,.12,-.45)                         # ipin ucunda durur
# kamera ve ip
for a in AY[:-1]:
    for i,z in enumerate((-.1,.1,.27,.41,.52)): koy(tok(205-9*i,.045,.12),a+z,.085-.008*i,.2-.4*z)   # yumağın yumuşak yuvarlanışı
# çizimler: her hat kendi anında
VUR=Z['VUR']; CARPI=[]
for k in range(1,len(A)):
    for q in A[k]:
        t=bas(k)+q['t']*CIZ[k]; d=max(.045,q['d']*CIZ[k])
        if q['yz'] or q['y']<-500: continue
        if k==NE['19'] and 'alert' in q['c']: CARPI.append((t,q['x']))
for i,(t,x) in enumerate(CARPI): koy(damga((293.7,246.9)[i%2]),t+.05*(i%2),.13,px(x))   # re-si: "yok"
# 2 · klavye: yayıncının kaydı doğal ritmiyle, tek parça; ekrandaki tuşlar bu ritimle basılır (daktilo.js)
def klavye(yol):
  w=wave.open(yol); kl=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); a,z=2.105,4.80
  kl=sosfilt(butter(2,170,'high',fs=SR,output='sos'),kl)[int(a*SR):int(z*SR)]
  kl=.3*kl+.7*lp(kl,2600); kl=lp(kl,5200)                                       # tizi yumuşat
  # her vuruş (basış ve bırakış) ayrı ayrı: 2 ms'de açılır, ~20 ms sabit kalır, sonra hızla söner; odanın yankısı kesilir
  ev=np.sqrt(np.convolve(kl**2,np.ones(144)/144,'same')); pk,_=find_peaks(ev,height=ev.max()*.10,distance=int(.045*SR)); kp=np.zeros(len(kl)); nn=np.arange(len(kl))/SR
  for p in pk: u=nn-(p/SR-.007); kp=np.maximum(kp,np.where(u<0,np.exp(-(u/.002)**2),np.where(u<.02,1,np.exp(-(u-.02)/.011))))
  kl=kl*kp*zar(len(kl),.012,.05); return nrm(kl)*.5,min(VUR)+.005-(2.135-a)
if KAYIT: KL,KT=klavye(KAYIT)
else:
    KL,KT=np.zeros(int(2.8*SR)),min(VUR)
    for v in VUR: x=tus(); i=int((v-KT+.03)*SR); KL[i:i+len(x)]+=x*R.uniform(.34,.46)
# 3 · üç editör: gözler si-re-sol ile açılır, satır başlarında çok hafif tık, sonda birlikte göz kırpma
def pit(f,d=.05): # küçük, yuvarlak ses
    n=int(d*5*SR); t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f*(1+.3*np.exp(-t/.010)))/SR; return nrm((np.sin(w)+.18*np.sin(2*w)*np.exp(-t/.015))*np.exp(-t/d)*zar(n,.003,.05))
g0=bas(NE['6'])+CIZ[NE['6']]; GZ=Z['GOZ']
for t,f,p in zip(GZ['AC'],(493.9,587.3,784),(0,-.45,.45)): koy(pit(f),g0+t+.02,.11,p)
for t in GZ['SATIR'][1:]:
    for d,f,p in((-.05,620,0),(-.02,560,-.45),(.02,590,.45)): koy(tok(f,.018,.1),g0+t+d,.035,p)
koy(pit(392,.03),g0+GZ['KIRP']+.02,.10,0); koy(pit(659.3,.05),g0+GZ['KIRP']+.13,.10,0)
# 4 · bir sayıda neler var: rulo açılırken çok hafif, gitgide pesleşen tıklar; her not için bir ses
def pitx(f,z,g,p=0,d=.06): koy(pit(f,d),z,g,p)
i0=bas(NE['icerik']); IC=Z['ICERIK']
for i in range(15): koy(tok(300-9*i,.03,.1),i0+.25+i*.17,.045,.1*(-1)**i)
for z,f,p in zip(IC['NOTLAR'],(261.6,329.6,392,440,523.3),(-.45,.45,-.45,.45,-.45)): pitx(f,i0+z+.05,.10,p)
# 5 · atölye: alet asılır, komut yazılır, sonuç gelir, adımlar işaretlenir, kedi uyanır
i0=bas(NE['atolye'])
for z,f,p in zip(IC['ALET'],(220,293.7,349.2,440,587.3),(-.4,-.2,0,.2,.4)): koy(tok(f,.05,.14),i0+z+.11,.15,p)
for i in range(6): koy(tok((640,590,680,610,660,600)[i],.016,.12),i0+IC['KOMUT'][0]+i*IC['KOMUT'][1],.085,-.05)
for z,f in zip(IC['ADIMI'],(392,493.9,587.3)): pitx(f,i0+z+.03,.075,-.45,.045)
pitx(587.3,i0+IC['OLDU'],.09); pitx(784,i0+IC['OLDU']+.1,.08); koy(adim(330),i0+IC['UYAN']+.03,.07,.4)
def kabar(f): # çubuk büyürken yukarı kayan kısa ses
    n=int(.2*SR); t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f*(.72+.28*np.clip(t/.09,0,1)))/SR; return nrm((np.sin(w)+.15*np.sin(2*w))*np.clip(t/.012,0,1)*np.exp(-np.clip(t-.08,0,1)/.035))
# 6 · benchmark: çubuklar kısadan uzuna büyür ; birincisi kediyi taşır
i0=bas(NE['benchmark'])
for z,f in zip(IC['CUBUK'][:0:-1],(220,261.6,329.6,392,440,523.3)): koy(kabar(f),i0+z,.075,-.1)
koy(kabar(659.3),i0+IC['CUBUK'][0],.085,.1); pitx(880,i0+IC['CUBUK'][0]+.42,.06,.35)
# 7 · kurabiye
# Kedi kurabiyeyi çarpılardan sonra, "ben yemedim" derken yer: bir hart, ardından ağız dolusu hapur hupur.
# Kıtırlık sürekli gürültü değildir: yüzlerce minik çatlak; ağız boşluğu her çiğneyişte kapanır.
def cigne(r,d,adet,agiz,ust,govde):
    n=int((d+.06)*SR); x=np.zeros(n); t=np.arange(n)/SR
    for z in np.concatenate([r.beta(1.2,3.2,int(adet*.7))*d,d*(.55+.4*r.random(adet-int(adet*.7)))]):
        m=int(r.uniform(.0012,.006)*SR); u=np.arange(m)/SR; f=np.exp(r.uniform(np.log(700),np.log(ust))); c=(np.sin(2*np.pi*f*u+r.uniform(0,6))+.7*r.standard_normal(m))*np.exp(-u/(m/SR/4.5)); i=int(z*SR); a=.12+r.pareto(2.2)*.25; e=min(m,n-i); x[i:i+e]+=c[:e]*min(a,1.6)
    y=np.zeros(n)
    for k,(f,b,a) in enumerate(agiz): y+=a*bp(x,f*(1-b),f*(1+b))
    y=nrm(y+.30*lp(x,ust)); return nrm(y+govde*np.sin(2*np.pi*np.cumsum(150+90*np.exp(-t/.02))/SR)*np.exp(-t/.035))
r=np.random.default_rng(12); y0=bas(NE['19'])+CIZ[NE['19']]
AG=((700,.35,.8),(1700,.3,1),(3300,.3,.8)); KAP=((520,.35,1),(1150,.3,.8),(2300,.3,.35))
for i,(z,g) in enumerate(zip(Z['ISIR'],(.26,.18,.16,.18))): # kurabiye.js'deki ısırıklarla aynı anda
    if i==0: koy(cigne(r,.17,150,AG,7000,.4),y0+z,g,-.15)
    else: ac=i%2; koy(cigne(r,.10,80,AG if ac else KAP,6000 if ac else 3600,.25),y0+z,g,-.15)
# 8 · kapanış filmi
Fz=lambda x:F0+x/H
P=np.arange(0,3.1,.004); u=P/3.1; gi=np.where(u<.8,u/.9,(.8+(u-.8)-(u-.8)**2/.4)/.9); p=700*(gi-1)/1.25/112+.12
for d in(0,.25,.5,.75):
    f=np.floor(p+d); 
    for i in np.nonzero(np.diff(f)>0)[0]:
        z=P[i]/3.1
        if z<.12: continue
        R.uniform(); koy(adim((330,290,360,310)[int(d*4)]),Fz(P[i]),(.048+.062*z)*(1 if d in(.25,.75) else .8),-.75+.5*z)
koy(tok(120,.1,.45),Fz(3.79),.42,-.05)   # gazete paspasa düşer: tek, tok ses
koy(tok(150,.09,.6),Fz(4.72),.10,-.3)
for i in range(4):
    z=5.3+2.05*(i+.42)/4; n=int(.11*SR); t=np.arange(n)/SR; x=bp(R.standard_normal(n),600,1700)*np.sin(np.pi*t/.11)**1.5; koy(nrm(x),Fz(z),.055,-.3)
D=7.95; koy(dusus(.5/H+.02),Fz(D),.10,-.15)
for t,g,f in((D+.5,.30,165),(D+1,.19,185),(D+1.32,.14,205),(D+1.5,.07,220)): koy(tok(f,.085,.55),Fz(t),g,-.12)
koy(tok(235,.06,.4),Fz(9.74),.20,-.15)
koy(prrt(),Fz(9.95)-.28,.158,-.2)                        # patisini yumağa koyarken, zilden hemen önce biter
# kapı zili: tok ding-dong. Temel ses ve bir alt oktav gövdeyi, kısa süren 2,76 kat metalik tınıyı verir; tiz hızla söner.
# Kedi gazeteyi bırakınca, müziğin ilk vuruşunda çalar. sol-mi (la minör üstünde): açık kalan bir aralık; mi-do ve kapanış akoru müziği bitmiş gösterdi.
def zil(f,d):
    n=int(d*2.6*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for k,a,s in((1,1,1),(.5,.38,.7),(2,.20,.42),(2.76,.15,.16),(4.2,.035,.07)): x+=a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d*s))
    x+=.30*np.sin(2*np.pi*185*t)*np.exp(-t/.022)                       # tokmağın vuruşu
    return nrm(lp(x,3000)*zar(n,.003,.25))
T0=.15; V=.6                                               # müziğin başı ve vuruşu (100 vuruş/dk)
ZIL=T0+np.ceil((Fz(3.79)+.08-T0)/V)*V; koy(zil(784,.34),ZIL,.115,.05); koy(zil(659.3,.46),ZIL+V,.13,.05)
# 9 · son sayfa: kedi logonun üstüne atlar, sürtünür, patisiyle iki kez dokunur
KP=Z['KAPAN']; I0=KP['IMZA']
koy(adim(300),I0+KP['INIS']-.6,.08,-.6); koy(tok(150,.10,.3),I0+KP['INIS'],.17,-.35); koy(adim(330),I0+KP['INIS']+.09,.06,-.3)
koy(prrt(),I0+KP['SURT'][0]+.1,.10,-.3)
for z,f in zip(KP['GOSTER'],(659.3,784)): pitx(f,I0+z,.09,-.2,.07)
# küçük oda: kısa, sessiz yansıma
Y=np.zeros_like(M)
for ms,g in((23,.16),(37,.12),(53,.09),(71,.06),(97,.04)): k=int(ms*SR/1000); Y[k:]+=M[:-k][:,::(-1 if ms%2 else 1)]*g
M=M+np.stack([lp(Y[:,0],3800),lp(Y[:,1],3800)],1); koy(KL,KT,.45,-.2); M=M[:N]; k=int(.35*SR); M[-k:]*=np.linspace(1,0,k)[:,None]
# sabit çarpan: tek bir ses kısılınca diğerlerinin müzikle dengesi oynamasın
M*=1.483; M=np.tanh(M*1.35)/np.tanh(1.35)*.8

# Zemin müziği (MUZIK=1): 100 vuruş/dk, sallantılı ritim; kısa, yuvarlak synth notaları. Do majör; yalnızca son sayfada çözülür, zil çalarken kısılmaz.
# Efekt çalınca kendini kısar, klavye sahnesinde melodi susar. Parça bu dosyada yazılmıştır, telifli değildir.
# Denenip bırakılan: keçeli piyano ve kontrbas (sahneye ağır geldi). Zil gibi çınlayan tınıdan kaçınılır.
def synth(m,d,v,parlak=1.0): # üçgen + biraz kare; süzgeç hızla kapanır, nota kısa kalır
    f=440*2**((m-69)/12); n=int((d+.12)*SR); t=np.arange(n)/SR; vib=1+.0022*np.sin(2*np.pi*5.2*t)*np.clip(t/.25-.4,0,1); w=2*np.pi*np.cumsum(f*vib)/SR
    kes=(600+2300*parlak*np.exp(-t/.055)); x=np.zeros(n)
    for h in range(1,10):
        a=(1/h**2 if h%2 else .10/h)*(1+.5*(h%2)*(h>1)); x+=a*np.sin(h*w)/(1+(f*h/kes)**4)
    return x*(1-np.exp(-t/.0035))*np.exp(-t/(.10+.55*d))*np.clip((d+.12-t)/.10,0,1)*v
def muzik():
    g=np.random.default_rng(5); B=np.zeros((N+SR*2,2)); sal=lambda k:np.floor(k)+(.64 if k%1 else 0)
    def cal(m,olcu,k,d,v,kz,pan,p=1.0):
        i=int((T0+(olcu*4+sal(k))*V+g.normal(0,.004))*SR); x=synth(m,d,v*g.uniform(.9,1.06),p); a=(pan+1)*np.pi/4; i=max(0,i); x=x[:len(B)-i]; B[i:i+len(x),0]+=x*kz*np.cos(a); B[i:i+len(x),1]+=x*kz*np.sin(a)
    C_,Am,F_,G_,Dm=(48,(64,67)),(45,(64,69)),(53,(65,69)),(55,(62,67)),(50,(65,69))
    AK=[C_,C_,Am,F_,G_,C_,Am,Dm,G_,Am,F_,G_,C_,F_,Am,Dm,F_,G_]   # 2. ölçüde klavye, 14. ölçüde kapı zili çalar: melodi susar, ritim sürer
    EZ={1:[(0,76),(.5,74),(1,72),(2,67),(2.5,69),(3,72)],3:[(0,69),(1,72),(2,77),(3,76)],4:[(0,74),(1.5,71),(2,67)],5:[(0,76),(.5,74),(1,72),(2,79),(3,76)],6:[(0,72),(.5,74),(1,76),(2,72),(3,69)],
        7:[(1,74),(1.5,72),(2,74)],8:[(0,71),(1,74),(2,79),(2.5,77)],9:[(0,72),(.5,76),(1,81),(2,79),(3,76)],10:[(0,77),(1,76),(1.5,74),(2,72),(3,69)],11:[(0,71),(1,74),(1.5,76),(2,79),(3,74)],
        12:[(0,76),(.5,74),(1,72),(2,67),(2.5,69),(3,72)],13:[(0,69),(.5,72),(1,77),(2,76),(3,74)],14:[(2.5,72),(3,69)],15:[(0,74),(1,77),(1.5,76),(2,74),(3,69)],16:[(0,72),(.5,76),(1,77),(2,81),(3,77)],17:[(0,79),(1,77),(2,74),(3,71)]}
    for b,(kok,ak) in enumerate(AK):
        cal(kok,b,0,.16,.9,.42,0,.35); cal(kok+(7 if kok<53 else -5),b,2,.13,.75,.36,0,.35)
        for k in(.5,1.5,2.5,3.5) if b not in(2,7) else(1.5,3.5):
            for m,p in zip(ak,(-.35,.35)): cal(m,b,k,.06,.5,.20,p,.6)
        for k,m in EZ.get(b,[]): cal(m,b,k,.11,.8,.34,.12)
    # kapanış: son do, kedinin patisini logoya dokundurduğu andır
    cal(48,18,0,1.2,.9,.42,0,.35); [cal(m,18,0,1.1,.55,.22,p,.45) for m,p in((60,-.3),(64,.3),(67,0),(72,.1))]
    Y=np.zeros_like(B)
    for ms,k in((31,.14),(59,.11),(97,.08),(139,.05)): i=int(ms*SR/1000); Y[i:]+=B[:-i][:,::(-1 if ms%4==3 else 1)]*k
    B=B+np.stack([lp(Y[:,0],2200),lp(Y[:,1],2200)],1); B=B[:N]; return B/np.sqrt((B**2).mean())
if os.environ.get('MUZIK'):
    zf=lp(np.abs(M).max(1),7).clip(0); kis=1/(1+7*zf); kis[int(ZIL*SR):int((ZIL+1.6)*SR)]=np.maximum(kis[int(ZIL*SR):int((ZIL+1.6)*SR)],.85); m=muzik()*10**(float(os.environ.get('MUZIK_SEVIYE','-34'))/20)
    k=int(1.0*SR); m[-k:]*=np.linspace(1,0,k)[:,None]; M=np.clip(M+m*kis[:,None],-.98,.98)
    print('muzik dB',round(20*np.log10(np.sqrt((m**2).mean())),1),'efekt dB',round(20*np.log10(np.sqrt(((M-m*kis[:,None])**2).mean())),1))
# Son düzey -18 LUFS: telefonda rahat duyulur. -16 denendi, klavye ve gazete diğer seslerin gerisine düştü. Yalnızca kısa tepeler tutulur.
def lufs(x):
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0); y=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0)
    b,h=int(.4*SR),int(.1*SR); c=np.vstack([[0,0],np.cumsum(y**2,0)]); e=((c[b::h]-c[:-b:h][:len(c[b::h])])/b).sum(1); L=-.691+10*np.log10(e+1e-12)
    e=e[L>-70]; k=-.691+10*np.log10(e.mean())-10; return -.691+10*np.log10(e[-.691+10*np.log10(e)>k].mean())
def tut(x,T=.82): # ileri bakan sınırlayıcı
    g=np.minimum(1,T/np.maximum(np.abs(x).max(1),1e-9)); n=int(.0035*SR)|1; g=uniform_filter1d(minimum_filter1d(g,2*n-1),n); return x*g[:,None],g
HEDEF=float(os.environ.get('LUFS','-18')); kaz=1.
for _ in range(8): X,g=tut(M*kaz); kaz*=10**((HEDEF-lufs(X))/20)
M,g=tut(M*kaz); print('lufs',round(lufs(M),1),'kazanc dB',round(20*np.log10(kaz),1),'en cok tutma dB',round(20*np.log10(g.min()),1),'tutulan sure %',round(100*(g<.98).mean(),1))
np.save('tutma.npy',g[::480])
with wave.open('efekt.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(M,-1,1)*32767).astype('<i2').tobytes())
