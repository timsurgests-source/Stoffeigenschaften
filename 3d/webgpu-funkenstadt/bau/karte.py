# Laufkarte: wo kann man gehen, wie hoch steht man dort, wie hoch sind Bauten (fuer die Kamera) -> fertig/karte.gz
# Ebene 1 (1024x1024, 0,25 m): 0 = gesperrt, 1..99 = Boden + (v-1) cm, >=100 = feste Hoehe 2 + (v-100)/60 m (Bruecken ueber dem Kanal)
# Ebene 2 (512x512, 0,5 m): Oberkante fester Bauten ueber dem Boden in 0,2 m
import numpy as np,cv2,json,os,sys,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import packen as pk,orte
from scipy.ndimage import label
from multiprocessing import Pool
S_=16
def roh(f):
    K=json.load(open(f'welt_roh/{f}.json'));b=open(f'welt_roh/{f}.roh','rb').read();o=0;aus={}
    for k in K:n=k['nv'];V=np.frombuffer(b,np.float32,n*S_,o).reshape(n,S_);o+=n*S_*4;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;aus[k['name']]=(V[:,:3].copy(),I.copy())
    return aus
_b=json.load(open('fertig/baum.json'));STAEMME=[(o[1],o[3],(.32 if _b['arten'][o[0]][:2] in ('li','ki') else .45 if _b['arten'][o[0]]!='bluete' else .3)*o[4]) for o in _b['orte']]
st=roh('stadt');sc=roh('scan')
h=np.load('welt_roh/h.npy');g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);H=cv2.remap(h.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)
OHNE=('zug','nach_k1','nach_k2','nach_k4','nach_t6','nach_t7','nach_t8','kraftwerk','strom');fest=[v for k,v in st.items() if k not in OHNE]+list(sc.values());s=pk.szene(fest)
def strahl(o,d):
    r=s.run(o.astype(np.float32),np.broadcast_to(np.asarray(d,np.float32),o.shape).copy(),output=True);return np.where(r['primID']<0,1e9,r['tfar'])
# Standflaeche: hoechstens 55 cm ueber dem Boden (Stufen, Schwellen); an Treppen, Pavillon und Turm hoeher, auf den Bruecken von oben
B=BRUECKE;kanal=(X>KANAL['x0']-.9)&(X<KANAL['x1']+.9);deck=kanal&(((Z>B['z0']+.15)&(Z<B['z1']-.15))|((Z>STEG['z0']+.35)&(Z<STEG['z1']-.35)))
hoch=(np.hypot(X-PAVILLON[0],Z-PAVILLON[1])<6.3)|(np.hypot(X-TURM[0],Z-TURM[1])<6.6)
for n,v in (('rathaus',5.5),('labor',3.),('batterie',2.5),('feuerwerk',2.5)):x0,x1,z0,z1=rechteck(HAUS[n],0);w=(-math.cos(math.radians(HAUS[n]['g'])),math.sin(math.radians(HAUS[n]['g'])));a,b=(x0,x1),(z0,z1);hoch|=(X>min(x0,x0+w[0]*v))&(X<max(x1,x1+w[0]*v))&(Z>min(z0,z0+w[1]*v))&(Z<max(z1,z1+w[1]*v))
oben=np.where(deck,BODEN+1.,H+np.where(hoch,1.3,.55));t=strahl(np.stack([X,oben,Z],-1).reshape(-1,3),(0,-1,0)).reshape(X.shape);y=oben-t;Y=np.where((t<9)&(y>H+.01),y,H)
nass=(Y<WASSER+.12)&~deck
# Waende: waagerechte Strahlen in vier Hoehen und acht Richtungen
nah=np.zeros((1024,1024),np.uint8);ze=lambda v:np.clip(((v+128)*4).astype(int),0,1023)
for P,I in fest:
    for c in (P[I].reshape(-1,3),P[I].mean(1)):nah[ze(c[:,2]),ze(c[:,0])]=1
nah=cv2.dilate(nah,np.ones((25,25),np.uint8))>0;z=np.zeros(X.shape,bool);zi,xi=np.where(nah&~nass)
def wand_(a):
    q=np.zeros(len(zi),bool)
    for hh in (.45,.8,1.25,1.65):q|=strahl(np.stack([X[zi,xi],Y[zi,xi]+hh,Z[zi,xi]],1),(np.cos(a),0,np.sin(a)))<.30
    return q
with Pool(4) as p:
    for q in p.map(wand_,np.arange(8)*np.pi/4):z[zi[q],xi[q]]=True
for x,zz,r in STAEMME:z|=(X-x)**2+(Z-zz)**2<(r+.28)**2
gx,gz=np.gradient(cv2.GaussianBlur(Y.astype(np.float32),(0,0),1.2),.25);steil=(np.hypot(gx,gz)>1.15)&~deck&~cv2.dilate(deck.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
rand=(X<-119)|(X>121)|(np.abs(Z)>120)
frei=~(nass|z|steil|rand);frei&=cv2.morphologyEx(frei.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
L,n=label(frei);c=lambda x,z:(int((z+128)*4),int((x+128)*4));ok=L==L[c(56.,3.)];nahfrei=lambda x,z,r:bool((ok&((X-x)**2+(Z-z)**2<r*r)).any())
print('Gebiete',n,'begehbar m2',round(ok.sum()/16),'nicht erreichbar:',[k for k,q in {**{k:(v[0],v[2],1.0) for k,v in {k:(a[0],0,a[1]) for k,a in orte.LEUTE.items()}.items()},**{k:(v[0],v[2],v[3]*.75) for k,v in json.load(open('fertig/orte.json'))['foto'].items()},**{k:(v[0],v[2],1.7) for k,v in json.load(open('fertig/orte.json'))['alltag'].items()},**{k:(*v,1.6) for k,v in orte.TUEREN.items()},**{str(k):(*v[:2],1.4) for k,v in orte.TRUHEN.items()},'kueche':(-53.,-38.,.6),'pavillon':(*PAVILLON,.6),'bruecke':(-36,1,.6),'steg':(-36,25.9,.6),'gras1':(64,93,2),'gras2':(-88,40,2),'garten':(-76,-14,1),'sport':(7,88,1),'testfeld':(76,52,1),'gueterhof':(60,-28,1)}.items() if not nahfrei(*q)])
D=Y-H;v=np.where(deck,100+np.round((Y-2)*60),1+np.clip(np.round(D*100),0,98));v=np.where(ok,np.clip(v,1,255),0).astype(np.uint8)
# Oberkante fester Bauten
g2=(np.arange(512)+.5)/2-128;X2,Z2=np.meshgrid(g2,g2);H2=cv2.resize(H.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
fk=pk.szene([st[k] for k in st if k in ('labor','rathaus','west_n','west_s','ost','sued','volta','feuerwerk','neben','turm','industrie','bus','hof')]);o=np.stack([X2,np.full_like(X2,120),Z2],-1).reshape(-1,3).astype(np.float32);r=fk.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);t=np.where(r['primID']<0,1e9,r['tfar']).reshape(X2.shape);ho=np.where(t<300,120-t-H2,0)
kl=lambda a:cv2.resize(a.astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA)>0
ho=np.where(kl(z)&(Z2>VIADUKT['z0']-1)&(Z2<VIADUKT['z1']+1),9.,ho);ho=np.where(ho>1.2,ho,0);dach=np.clip(np.round(ho/.2),0,255).astype(np.uint8);dach[kl(ok)]=0
# Lehrkueche: innen darf die Kamera bis unter die Decke, darueber nicht -> Dach bleibt 0, das Spiel zieht die Kamera dort nah heran
open('fertig/karte.gz','wb').write(gzip.compress(v.tobytes()+dach.tobytes(),9));print('karte.gz',os.path.getsize('fertig/karte.gz')//1024,'KB')
bild=np.zeros((1024,1024,3),np.uint8);bild[...,1]=np.where(v>0,150,0);bild[...,2]=np.where(z,200,0);bild[...,0]=np.where(nass,160,0);dd=cv2.resize(dach,(1024,1024),interpolation=cv2.INTER_NEAREST);bild=np.maximum(bild,(dd>0)[...,None]*np.array([60,60,60],np.uint8));cv2.imwrite('karte.png',bild)
