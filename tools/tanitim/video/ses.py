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
def damga(f): # üstünü çizme ve çarpı: gürültüsüz, yuvarlak, tonlu vuruş (müzikle aynı seste)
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
koy(tok(170,.09),2.68,.16,-.45)
# kamera ve ip
for a in AY:
    for i,z in enumerate((-.1,.1,.27,.41,.52)): koy(tok(205-9*i,.045,.12),a+z,.085-.008*i,.2-.4*z)   # yumağın yumuşak yuvarlanışı
# çizimler: her hat kendi anında
VUR=[]; CARPI=[]; USTU=[]
for k in range(1,7):
    for q in A[k]:
        t=bas(k)+q['t']*CIZ[k]; d=max(.045,q['d']*CIZ[k])
        if q.get('vur'):
            VUR.append(t); continue
        if q['yz'] or q['y']<-500: continue
        if 'alert' in q['c']: CARPI.append((t,q['x']))
        elif k==4 and 'teal' in q['c'] and q['s'] and q['y']<760 and q['w']>200: USTU.append((t,q['x']))
for i,(t,x) in enumerate(CARPI): koy(damga((329.6,261.6)[i%2]),t+.05*(i%2),.13,px(x))   # mi-do: "yok"
for i,(t,x) in enumerate(USTU): koy(damga((349.2,293.7)[i%2]),t+.09*(i%2),.13,px(x))     # fa-re: o andaki akor re minör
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
# 3 · üç editör: gözler do-mi-sol ile açılır, satır başlarında çok hafif tık, sonda birlikte göz kırpma
def pit(f,d=.05): # küçük, yuvarlak ses
    n=int(d*5*SR); t=np.arange(n)/SR; w=2*np.pi*np.cumsum(f*(1+.3*np.exp(-t/.010)))/SR; return nrm((np.sin(w)+.18*np.sin(2*w)*np.exp(-t/.015))*np.exp(-t/d)*zar(n,.003,.05))
g0=bas(3)+CIZ[3]; GZ=Z['GOZ']
for t,f,p in zip(GZ['AC'],(523.3,659.3,784),(0,-.45,.45)): koy(pit(f),g0+t+.02,.11,p)
for t in GZ['SATIR'][1:]:
    for d,f,p in((-.05,620,0),(-.02,560,-.45),(.02,590,.45)): koy(tok(f,.018,.1),g0+t+d,.035,p)
koy(pit(440,.03),g0+GZ['KIRP']+.02,.10,0); koy(pit(659.3,.05),g0+GZ['KIRP']+.13,.10,0)
# 5 · kurabiye
c=min(bas(5)+q['t']*CIZ[5] for q in A[5] if q['y']>800 and q['w']>200)+.25
# Kedi kurabiyeyi çarpılardan sonra, "ben yemedim" derken yer: bir hart, ardından ağız dolusu hapur hupur.
# Kıtırlık sürekli gürültü değildir: yüzlerce minik çatlak; ağız boşluğu her çiğneyişte kapanır.
def cigne(r,d,adet,agiz,ust,govde):
    n=int((d+.06)*SR); x=np.zeros(n); t=np.arange(n)/SR
    for z in np.concatenate([r.beta(1.2,3.2,int(adet*.7))*d,d*(.55+.4*r.random(adet-int(adet*.7)))]):
        m=int(r.uniform(.0012,.006)*SR); u=np.arange(m)/SR; f=np.exp(r.uniform(np.log(700),np.log(ust))); c=(np.sin(2*np.pi*f*u+r.uniform(0,6))+.7*r.standard_normal(m))*np.exp(-u/(m/SR/4.5)); i=int(z*SR); a=.12+r.pareto(2.2)*.25; e=min(m,n-i); x[i:i+e]+=c[:e]*min(a,1.6)
    y=np.zeros(n)
    for k,(f,b,a) in enumerate(agiz): y+=a*bp(x,f*(1-b),f*(1+b))
    y=nrm(y+.30*lp(x,ust)); return nrm(y+govde*np.sin(2*np.pi*np.cumsum(150+90*np.exp(-t/.02))/SR)*np.exp(-t/.035))
def nyam(d,f0): # ağız kapalı "nyam": genizden, kısa
    n=int(d*SR); t=np.arange(n)/SR; u=t/d; w=2*np.pi*np.cumsum(f0*(1+.18*np.sin(np.pi*u)))/SR; x=sum(np.sin(h*w)/h**.8*np.exp(-((h*f0-(330+520*np.sin(np.pi*u)**2))/260)**2) for h in range(1,10)); return nrm(x*np.sin(np.pi*u)**.8)
YE=os.environ.get('YE','1'); r=np.random.default_rng(12); y0=max(t for t,_ in CARPI)+.42
AG=((700,.35,.8),(1700,.3,1),(3300,.3,.8)); KAP=((520,.35,1),(1150,.3,.8),(2300,.3,.35))
koy(cigne(r,.17,150,AG,7000,.4),y0,.26,-.15)
for i,(z,g) in enumerate(((.27,.17),(.40,.15),(.52,.17),(.65,.14),(.77,.15),(.90,.11))):
    ac=YE!='3' and i%2==0; koy(cigne(r,.085,70,AG if ac else KAP,6000 if ac else 3600,.25),y0+z,g,-.15)
    if YE=='2': koy(nyam(.12,(205,180)[i%2]),y0+z+.01,.065,-.15)
# 6 · kapanış filmi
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
# İki nota müziğin son iki vuruşudur (aralık .6 sn); dong kapanış akoruyla birlikte basar ve onunla söner.
def zil(f,d):
    n=int(d*2.6*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for k,a,s in((1,1,1),(.5,.38,.7),(2,.20,.42),(2.76,.15,.16),(4.2,.035,.07)): x+=a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d*s))
    x+=.30*np.sin(2*np.pi*185*t)*np.exp(-t/.022)                       # tokmağın vuruşu
    return nrm(lp(x,3000)*zar(n,.003,.25))
ZIL=Fz(10.25); koy(zil(659.3,.42),ZIL,.17,.05); koy(zil(523.3,.62),ZIL+.6,.18,.05)
# küçük oda: kısa, sessiz yansıma
Y=np.zeros_like(M)
for ms,g in((23,.16),(37,.12),(53,.09),(71,.06),(97,.04)): k=int(ms*SR/1000); Y[k:]+=M[:-k][:,::(-1 if ms%2 else 1)]*g
M=M+np.stack([lp(Y[:,0],3800),lp(Y[:,1],3800)],1); koy(KL,KT,.45,-.2); M=M[:N]; k=int(.35*SR); M[-k:]*=np.linspace(1,0,k)[:,None]
# sabit çarpan: tek bir ses kısılınca diğerlerinin müzikle dengesi oynamasın
M*=1.483; M=np.tanh(M*1.35)/np.tanh(1.35)*.8

# Zemin müziği (MUZIK=1): 100 vuruş/dk, sallantılı ritim; kısa, yuvarlak synth notaları. Do majör; kapı zilinin mi-do'suyla biter.
# Efekt çalınca kendini kısar, klavye sahnesinde melodi susar. Parça bu dosyada yazılmıştır, telifli değildir.
# Denenip bırakılan: keçeli piyano ve kontrbas (sahneye ağır geldi). Zil gibi çınlayan tınıdan kaçınılır.
def synth(m,d,v,parlak=1.0): # üçgen + biraz kare; süzgeç hızla kapanır, nota kısa kalır
    f=440*2**((m-69)/12); n=int((d+.12)*SR); t=np.arange(n)/SR; vib=1+.0022*np.sin(2*np.pi*5.2*t)*np.clip(t/.25-.4,0,1); w=2*np.pi*np.cumsum(f*vib)/SR
    kes=(600+2300*parlak*np.exp(-t/.055)); x=np.zeros(n)
    for h in range(1,10):
        a=(1/h**2 if h%2 else .10/h)*(1+.5*(h%2)*(h>1)); x+=a*np.sin(h*w)/(1+(f*h/kes)**4)
    return x*(1-np.exp(-t/.0035))*np.exp(-t/(.10+.55*d))*np.clip((d+.12-t)/.10,0,1)*v
def muzik():
    g=np.random.default_rng(5); V=.6; T0=ZIL-58*V; B=np.zeros((N+SR*2,2)); sal=lambda k:np.floor(k)+(.64 if k%1 else 0)   # 58. ve 59. vuruş kapı zilidir
    def cal(m,olcu,k,d,v,kz,pan,p=1.0):
        i=int((T0+(olcu*4+sal(k))*V+g.normal(0,.004))*SR); x=synth(m,d,v*g.uniform(.9,1.06),p); a=(pan+1)*np.pi/4; i=max(0,i); x=x[:len(B)-i]; B[i:i+len(x),0]+=x*kz*np.cos(a); B[i:i+len(x),1]+=x*kz*np.sin(a)
    C_,Am,F_,G_,Dm=(48,(64,67)),(45,(64,69)),(53,(65,69)),(55,(62,67)),(50,(65,69))
    AK=[C_,C_,Am,F_,G_,C_,Am,Dm,G_,C_,F_,C_,Am,Dm]
    EZ={1:[(0,76),(.5,74),(1,72),(2,67),(2.5,69),(3,72)],2:[(0,69),(1.5,72),(3,71)],5:[(0,76),(.5,74),(1,72),(2,79),(3,76)],6:[(0,72),(.5,74),(1,76),(2,72),(3,69)],
        7:[(1,74),(1.5,72),(2,74)],8:[(0,71),(1,74),(2,79),(2.5,77)],10:[(0,69),(.5,72),(1,77),(2,76),(3,74)],
        11:[(0,60),(1,64),(2,67),(3,64)],12:[(0,69),(1,72),(2,76),(3,72)],13:[(0,74),(1,77),(1.5,76),(2,74),(3,77)]}
    for b,(kok,ak) in enumerate(AK):
        cal(kok,b,0,.16,.9,.42,0,.35); cal(kok+(7 if kok<53 else -5),b,2,.13,.75,.36,0,.35)
        for k in(.5,1.5,2.5,3.5) if b not in(2,3,4,7) else(1.5,3.5):
            for m,p in zip(ak,(-.35,.35)): cal(m,b,k,.06,.5,.20,p,.6)
        for k,m in EZ.get(b,[]): cal(m,b,k,.11 if b!=2 else .22,.8,.34,.12)
    cal(55,14,0,.16,.9,.42,0,.35); [cal(m,14,k,.06,.5,.20,p,.6) for k in(.5,1.5) for m,p in((62,-.35),(65,.35))]; cal(71,14,0,.11,.8,.34,.12); cal(74,14,1,.11,.8,.34,.12)
    cal(55,14,2,.16,.8,.38,0,.35); [cal(m,14,2,.09,.5,.20,p,.5) for m,p in((64,-.35),(67,.35))]      # ding: kısa, askıda
    cal(48,14,3,1.5,.9,.42,0,.35); [cal(m,14,3,1.4,.55,.22,p,.45) for m,p in((60,-.3),(64,.3),(67,0))]   # dong: kapanış akoru
    Y=np.zeros_like(B)
    for ms,k in((31,.14),(59,.11),(97,.08),(139,.05)): i=int(ms*SR/1000); Y[i:]+=B[:-i][:,::(-1 if ms%4==3 else 1)]*k
    B=B+np.stack([lp(Y[:,0],2200),lp(Y[:,1],2200)],1); B=B[:N]; return B/np.sqrt((B**2).mean())
if os.environ.get('MUZIK'):
    zf=lp(np.abs(M).max(1),7).clip(0); kis=1/(1+7*zf); m=muzik()*10**(float(os.environ.get('MUZIK_SEVIYE','-34'))/20)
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
