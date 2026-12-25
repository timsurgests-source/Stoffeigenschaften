# Gelaende: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte, fernes Land; dazu Vorschau vor/_karte.png
import numpy as np,cv2,json,math,os,sys
from scipy.ndimage import gaussian_filter as weich,distance_transform_edt as edt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import orte
Z=os.environ.get('ZIEL','welt_roh');os.makedirs(Z,exist_ok=True)
H=128.;N=1025                                   # rechnen auf 0,25 m
g=np.linspace(-H,H,N);X,ZZ=np.meshgrid(g,g)     # Zeile = z, Spalte = x
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
rng=np.random.default_rng(11)
def rausch(s,seed=None):                        # glattes Rauschen, Wellenlaenge ~ s Meter, Werte ~ -1..1
    r=np.random.default_rng(seed) if seed is not None else rng;f=weich(r.standard_normal((N,N)),s*2,mode='wrap');return f/f.std()*.5
def fbm(s,n=4,seed=1):return sum(rausch(s/2**i,seed+i)*.5**i for i in range(n))
def maske(poly):
    m=np.zeros((N,N),np.uint8);p=np.array([[(x+H)*4,(z+H)*4] for x,z in poly],np.float32);cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],1,shift=4);return m.astype(bool)
def sdf(m):return (edt(~m)-edt(m))*.25          # Abstand in m, innen negativ
def linie(p):
    d=np.full((N,N),1e9)
    for (ax,az),(bx,bz) in zip(p,p[1:]):
        vx,vz=bx-ax,bz-az;t=np.clip(((X-ax)*vx+(ZZ-az)*vz)/(vx*vx+vz*vz),0,1);d=np.minimum(d,np.hypot(X-ax-t*vx,ZZ-az-t*vz))
    return d
def recht(a,b,c,d):
    u=np.maximum(a-X,X-b);v=np.maximum(c-ZZ,ZZ-d);return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
def kasten(d,r=0):return recht(d['x0']-r,d['x1']+r,d['z0']-r,d['z1']+r)
# --- Hoehen: die Stadt ist eben, draussen sanfte Wellen
stadt=recht(-58,108,-131,30);aus=ss(4,44,stadt)              # 0 in der Stadt, 1 draussen
welle_=fbm(34,3,40)*1.1+fbm(12,2,44)*.35
h=BODEN+aus*(welle_*.8+ss(20,70,stadt)*.6)
h+=ss(-70,-128,X)*4.5+ss(92,128,ZZ)*2.5*(1-ss(60,110,X)*.5)                      # Huegel im Westen und Sueden beginnen in der Karte
eb=lambda d,ho,a,b:mix(h,ho,1-ss(a,b,d))
h=eb(kasten(PARK),BODEN+.05+fbm(16,2,70)*.16,0,8);h=eb(kasten(SPORT),BODEN-.05,1,9);h=eb(kasten(TESTFELD),BODEN-.15,0,10);h=eb(kasten(GARTEN),BODEN+.25,1,10);h=eb(kasten(PARKPLATZ),BODEN,1,6)
h=eb(np.abs(ZZ-1)*1.+ss(60,40,X)*99,BODEN+ss(112,128,X)*.6,6,16)                  # Voltastrasse bis zum Kartenrand
# Erdwall um das Testfeld (Schutz)
T=TESTFELD;wall=ss(T['x0']+3,T['x0']+11,X)*(1-ss(1.2,3.8,np.abs(kasten(T)-1.5)))*(1-ss(-3,2,T['z0']+5-ZZ));h+=wall*1.7
# --- Kanal und Teich
K=KANAL;teich=sdf(maske(TEICH));kan=(X>=K['x0'])&(X<=K['x1'])&(ZZ<=K['z1']);dt=np.where(X<K['x0'],99,teich)
ufer=np.where(dt<0,WASSER-.02-np.clip(-dt*.42,0,1.25),WASSER-.02+(h-WASSER)*ss(-1.5,6.2,dt));west=(X>=K['x0'])&(ZZ>K['z1']-6)&(ZZ<66)
h=np.where((dt<6.2)&west&~((X>K['x1'])&(ZZ<K['z1']-.2)),np.minimum(h,ufer),h);h=np.where((X>=K['x0'])&(X<K['x0']+1.2)&(ZZ<K['zw'])&(ZZ>K['z1']-2),WASSER-1.2,h)
d2=K['x0']-X;we=np.where((X<K['x0'])&(ZZ>K['zw']),ss(K['zw'],K['zw']+8,ZZ)*(1-ss(57,68,ZZ)),0);h=mix(h,np.minimum(h,np.maximum(h-9*(1-ss(4.5,8.,d2)),WASSER+(BODEN-WASSER)*ss(-1.0,6.,d2))),we*(1-ss(5.,8.,d2)))
h=np.where(kan,WASSER-1.35,h)
# --- Wege einebnen
wm=np.zeros((N,N))
for a,p,b in WEGE:
    d=linie(p);t=1-ss(b*.7,b*2.4,d);h=np.where(dt>4,mix(h,weich(h,9),t*.85),h)
hz,hx=np.gradient(h,.25);stei=np.hypot(hx,hz)
# --- Bodenmischung: 0 pflaster 1 wiese 2 platten 3 asphalt 4 strasse 5 weg 6 kies 7 erde
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160);b[1]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
scharf=lambda d,w=.22:1-ss(-w,w,d)                          # scharfe Kante (Randstein liegt darauf)
leg(5,ss(.5,.85,fbm(6,3,170))*.5*aus);leg(5,ss(.3,.7,n1+.3)*.55*(1-ss(0,9,recht(-66,-58,-52,30))))
# festes Pflaster der Stadt: Platten bis an die Haeuser, darauf Strassen und der Markt
fest=np.minimum.reduce([recht(-66,25.5,-52,-46),recht(-47.6,-40,-56,46.5),recht(-66,-46,-5,7),recht(-32,-25,-56,28),recht(-32,46,-56,-34.5),recht(-8,0,-40,-19),recht(-32,25.5,-20.2,24),recht(24,83,-6.2,7.8),recht(36,44,-56,40),recht(-8.2,8.2,20,34),recht(18.5,28,18,34),recht(42.5,47,28.5,49.5),linie([(24,24),(31,34),(44,39)])-4.6,recht(56,73,6,13.),recht(80,131,-6.4,-2),recht(98,131,4,8.4),recht(-66.4,-46,-49,-46),recht(-67,-62,-49,-33),recht(25,37,-36,-34)])
leg(2,scharf(fest));leg(2,scharf(recht(-62,-46.5,-51,-45.4)))
hof=np.minimum.reduce([recht(-66,-46,-52,-16),recht(41,82,-56,-5),recht(82,98,-24,-16)]);leg(6,scharf(np.maximum(hof,-fest),.5)*(.55+.45*ss(-.3,.3,n1)));leg(5,np.where((hof<0)&(fest>0),ss(.05,.5,n1+n2*.4)*.8,0))
for a,p,w in STRASSEN:leg({'strasse':4,'asphalt':3}[a],scharf(linie(p)-w))
leg(3,scharf(recht(80,131,-3,5)));leg(3,scharf(kasten(PARKPLATZ,-.5)));leg(3,scharf(recht(76,82,4,12)))
markt=np.minimum(recht(-24.4,22.4,-16.4,18.4),recht(-31.9,-24,-3,5));leg(0,scharf(markt));leg(4,scharf(np.maximum(np.abs(np.hypot(X-TURM[0],ZZ-TURM[1])-9.2)-.55,-9)));leg(2,scharf(np.hypot(X-TURM[0],ZZ-TURM[1])-6.6))
for a,p,w in WEGE:d=linie(p)+rausch(1.2,120)*(.10 if a=='kies' else .3);leg({'kies':6,'weg':5}[a],np.where(fest>.4,(1-ss(w*.78,w*1.12,d))*.97,0));wm=np.maximum(wm,1-ss(w*.8,w*1.3,d))
gx,gz=GRILL;leg(6,1-ss(4.6,5.6,np.hypot(X-gx,ZZ-gz)+n1*.5));wm=np.maximum(wm,1-ss(4.8,6,np.hypot(X-gx,ZZ-gz)))
px,pz=PAVILLON;leg(6,1-ss(5.8,6.4,np.hypot(X-px,ZZ-pz)));wm=np.maximum(wm,1-ss(6,7,np.hypot(X-px,ZZ-pz)))
# Sportplatz: Rasen mit roter Laufbahn (Kies), Testfeld: verbrannte Erde und Kies
S=SPORT;sd=kasten(S,-5);mx,mz=(S['x0']+S['x1'])/2,(S['z0']+S['z1'])/2;bahn=np.abs(sd-2.4)-1.9;leg(6,scharf(bahn));wm=np.maximum(wm,scharf(bahn,.3));rasen=(sd<.5)
td=kasten(T);leg(7,(1-ss(-3,.5,td+n1*1.5))*(.35+.65*ss(-.5,.3,n2+n1*.5)));leg(6,(1-ss(-9,-4,td+n1*2))*ss(-.1,.5,n2-.1)*.8);wm=np.maximum(wm,(1-ss(-6,0,td)))
G=GARTEN;gd=kasten(G);leg(6,(1-ss(-1,.6,gd))*.8);beete=[]
for i in range(4):
    for j in range(2):bx,bz=G['x0']+3.2+i*6.2,G['z0']+3.4+j*8.2;q=recht(bx,bx+4.4,bz,bz+5.4);leg(7,scharf(q,.2));beete.append((bx,bx+4.4,bz,bz+5.4));h=np.where(q<0,h+.12*ss(0,-.5,q),h)
wm=np.maximum(wm,1-ss(-1,.6,gd))
leg(7,np.where((dt<3.2)&west,1-ss(.2,1.4,dt+n1*.6),0)*.9);leg(7,(h<WASSER-.1)*1.);leg(2,(kan)*1.)
b/=b.sum(0)
# --- Gras: r Wiese, g hohes Gras (Stoffmon), b Halmhoehe
gras=b[1]*(1-ss(.8,1.2,stei))*(h>WASSER+.10)*(1-wm*.9);gras*=ss(0,1.2,np.maximum(fest,-99))
hoch=ss(-.2,.6,fbm(7,3,180));hoch=np.where(kasten(PARK,3)<0,hoch*.35,hoch);hoch=np.where(rasen,0,hoch);gras=np.where(rasen,gras*.8,gras)
hohes=np.zeros((N,N))
for cx,cz,rx,rz in HOHES_GRAS:hohes=np.maximum(hohes,1-ss(.72,1.0,np.hypot((X-cx)/rx,(ZZ-cz)/rz)+fbm(9,2,190)*.22))
hohes*=(1-ss(.1,.6,wm))*(kasten(T)>4)*(sd>6);schilf=np.where(west,ss(-.9,-.2,dt)*(1-ss(.6,1.6,dt)),0)*ss(.0,.45,n2+.25)*(ZZ>30)
hohes=np.maximum(hohes,schilf);gras*=1-hohes*.55
for q in HAEUSER+NEBEN:q_=ss(-.15,.25,recht(*rechteck(q)));gras*=q_;hohes*=q_          # in Haeusern waechst kein Gras (Schmiede und Lehrkueche sind offen)
for tx_,tz_,g_ in orte.TRUHEN.values():                                  # vor den Truhen kein Gras, sonst verdeckt es die Nahaufnahme
    a_=math.radians(g_);p_=-(X-tx_)*math.cos(a_)+(ZZ-tz_)*math.sin(a_);s_=(X-tx_)*math.sin(a_)+(ZZ-tz_)*math.cos(a_);q_=ss(.8,1.15,np.hypot((p_-1.1)/2.4,s_/1.3));gras*=q_;hohes*=q_
np.save(f'{Z}/h.npy',h.astype(np.float32));np.save(f'{Z}/h_ohne.npy',h.astype(np.float32))
h5=h[::2,::2];mn,mx_=float(h5.min()),float(h5.max());hu=np.round((h5-mn)/(mx_-mn)*65535).astype(np.uint16);hu.tofile(f'{Z}/hoehe.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([np.zeros_like(U[0]),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(hoch)*255,k(hohes)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx_,n=513,h=H),open(f'{Z}/hoehe.json','w'));json.dump(beete,open(f'{Z}/beete.json','w'))
print('Hoehe',round(mn,2),round(mx_,2),'steil max',round(float(stei.max()),1),'hohes Gras m2',round(float((hohes>.5).sum()/16)))
# --- Fernes Land: Ring bis 1500 m, am Innenrand an die feinen Hoehen angeschlossen; im Osten eine Ebene fuer das Kraftwerk
R=np.concatenate([-np.geomspace(1500,122,40),np.linspace(-114,114,20),np.geomspace(122,1500,40)]);FX,FZ=np.meshgrid(R,R)
def welle(x,z,w,k):                              # Summe weniger Sinuswellen als ruhiges Rauschen fuer beliebige Punkte
    q=np.random.default_rng(k);s=0
    for i in range(14):
        a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);s=s+np.sin((np.cos(a)*x+np.sin(a)*z)*f+q.random()*6.283)/(.6+f*w/6.283)
    return s/3.2
ix=np.clip(((FX+H)*4).round().astype(int),0,N-1);iz=np.clip(((FZ+H)*4).round().astype(int),0,N-1);rand0=h[iz,ix]
aus_=np.maximum(np.abs(FX),np.abs(FZ))-H;r_=np.hypot(FX,FZ);ost=ss(-.15,.45,FX/np.maximum(r_,1)-np.abs(FZ)/np.maximum(r_,1)*.55)
berg=ss(150,760,r_)*(48+44*ss(500,1300,r_))*(1+.6*welle(FX,FZ,420,7))+welle(FX,FZ,130,8)*7*ss(140,320,r_)
eben=ss(760,1400,r_)*(60+30*welle(FX,FZ,380,9))+welle(FX,FZ,160,12)*1.2;nord=ss(-.2,.35,-FZ/np.maximum(r_,1))*(1-ss(330,560,r_))
fern=3+mix(berg,eben,np.maximum(ost,nord*.92));t=ss(0,120,aus_);fh=np.where(aus_<=0,rand0,mix(rand0,fern,t))
kx,kz=KRAFTWERK;fh=mix(fh,3.,(1-ss(170,330,np.hypot(FX-kx,FZ-kz)))*(aus_>0));fh=np.where((FX>120)&(np.abs(FZ-1)<26)&(FX<700),mix(fh,3.1,.96),fh)
kn=(np.abs(FX+36)<7)&(FZ<-128);Fi=[];n_=len(R)
for i in range(n_-1):
    for j in range(n_-1):
        if max(abs(R[j]),abs(R[j+1]))<=123 and max(abs(R[i]),abs(R[i+1]))<=123:continue
        a,b_,c_,d_=i*n_+j,i*n_+j+1,(i+1)*n_+j,(i+1)*n_+j+1;Fi+=[a,c_,b_,b_,c_,d_]
u=np.unique(Fi);um=np.full(n_*n_,-1);um[u]=np.arange(len(u));V=np.stack([FX.ravel(),fh.ravel(),FZ.ravel()],1)[u].astype(np.float32);V.tofile(f'{Z}/fern_v.bin');um[np.array(Fi)].astype(np.uint16).tofile(f'{Z}/fern_i.bin');print('fern',len(V),len(Fi)//3,'max',round(float(fh.max())))
# --- Vorschau: Relief mit Farben
F=np.array([[.50,.47,.45],[.20,.33,.10],[.62,.60,.56],[.26,.26,.28],[.42,.36,.34],[.42,.35,.24],[.70,.66,.58],[.28,.20,.13]]);c=np.einsum('khw,kc->hwc',b,F)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([-.62,.62,.48]),0,1)*.9+.25;c=c*l[...,None];c=c*(1-hohes[...,None]*.6)+np.array([.10,.42,.16])*hohes[...,None]*.6
wa=h<WASSER;c=np.where(wa[...,None],np.array([.10,.28,.34])+c*.15,c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for q in HAEUSER+NEBEN:
    x0,x1,z0,z1=rechteck(q);cv2.rectangle(im,px(x0,z0),px(x1,z1),(70,70,190) if q['typ']=='stadthaus' else (40,140,240),-1);cv2.putText(im,q['n'],px(x0+.5,(z0+z1)/2+1),0,.42,(255,255,255),1,cv2.LINE_AA);w=(-math.cos(math.radians(q['g'])),math.sin(math.radians(q['g'])));cv2.line(im,px(q['cx'],q['cz']),px(q['cx']+w[0]*2,q['cz']+w[1]*2),(0,255,255),3)
cv2.rectangle(im,px(-128,VIADUKT['z0']),px(128,VIADUKT['z1']),(80,60,110),-1);cv2.rectangle(im,px(-41,BRUECKE['z0']),px(-31,BRUECKE['z1']),(120,120,120),-1);cv2.rectangle(im,px(-41,STEG['z0']),px(-30,STEG['z1']),(90,140,170),-1);cv2.circle(im,px(*TURM),24,(200,120,30),-1);cv2.circle(im,px(*PAVILLON),16,(120,190,120),3);cv2.rectangle(im,px(BUS['x'],BUS['z']-1.1),px(BUS['x']+7,BUS['z']+1.1),(200,200,60),-1)
for d in (UMSPANN,GARTEN,TESTFELD,SPORT,PARKPLATZ):cv2.rectangle(im,px(d['x0'],d['z0']),px(d['x1'],d['z1']),(255,255,255),1)
cv2.imwrite('vor/_karte.png',im)
