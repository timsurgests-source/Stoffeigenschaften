# Laufkarte: wo kann man gehen, wie hoch steht man dort, wie hoch sind Bauten (fuer die Kamera) -> fertig/karte.gz
# Ebene 1 (1024x1024, 0,25 m): 0 = gesperrt, 1..99 = Boden + (v-1) cm, >=100 = feste Hoehe 2 + (v-100)/60 m (Treppen, Podeste)
# Ebene 2 (512x512, 0,5 m): Oberkante fester Bauten ueber dem Boden in 0,2 m
import numpy as np,cv2,json,os,sys,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import packen as pk,orte
from scipy.ndimage import label
from multiprocessing import Pool
_b=json.load(open('fertig/baum.json'));STAEMME=[(o[1],o[3],(.32 if _b['arten'][o[0]][:2] in ('li','ki') else .45 if _b['arten'][o[0]]!='bluete' else .3)*o[4]) for o in _b['orte']]
st={k:(a[:,:3].copy(),i[~np.isin(a[i[:,0],14].round(),(4,11))]) for k,a,_,i in pk.lies('stadt') if k!='schein'};sc={k:(a[:,:3].copy(),i) for k,a,_,i in pk.lies('scan')}        # Wasser und Leuchtroehren sind keine Hindernisse
h=np.load('welt_roh/h.npy');g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);H=cv2.remap(h.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)
fest=[v for k,v in {**st,**sc}.items() if not k.startswith('nach_')];s=pk.szene(fest)
def strahl(o,d):
    r=s.run(o.astype(np.float32),np.broadcast_to(np.asarray(d,np.float32),o.shape).copy(),output=True);return np.where(r['primID']<0,1e9,r['tfar'])
in_=lambda q,r=0.:(X>q[0]-r)&(X<q[1]+r)&(Z>q[2]-r)&(Z<q[3]+r)
# Standflaeche: hoechstens 55 cm ueber dem Boden (Stufen, Schwellen), vor den grossen Eingaengen hoeher (Freitreppen)
hoch=np.zeros(X.shape,bool)
for n,v in (('elementarium',5.),('kernlabor',4.),('rohstoffamt',2.5)):x0,x1,z0,z1=rechteck(HAUS[n],0);w=(-math.cos(math.radians(HAUS[n]['g'])),math.sin(math.radians(HAUS[n]['g'])));hoch|=(X>min(x0,x0+w[0]*v))&(X<max(x1,x1+w[0]*v))&(Z>min(z0,z0+w[1]*v))&(Z<max(z1,z1+w[1]*v))
oben=H+np.where(hoch,1.3,.55);t=strahl(np.stack([X,oben,Z],-1).reshape(-1,3),(0,-1,0)).reshape(X.shape);y=oben-t;Y=np.where((t<9)&(y>H+.01),y,H)
nass=in_(BECKEN,.1)|in_(POOL,.1)
# Waende: waagerechte Strahlen in vier Hoehen und acht Richtungen
nah=np.zeros((1024,1024),np.uint8);ze=lambda v:np.clip(((v+128)*4).astype(int),0,1023)
for P,I in fest:
    for c in (P[I].reshape(-1,3),P[I].mean(1)):c=c[c[:,1]<BODEN+4];nah[ze(c[:,2]),ze(c[:,0])]=1
nah=cv2.dilate(nah,np.ones((25,25),np.uint8))>0;z=np.zeros(X.shape,bool);zi,xi=np.where(nah&~nass)
def wand_(a):
    q=np.zeros(len(zi),bool)
    for hh in (.45,.8,1.25,1.65):q|=strahl(np.stack([X[zi,xi],Y[zi,xi]+hh,Z[zi,xi]],1),(np.cos(a),0,np.sin(a)))<.30
    return q
with Pool(4) as p:
    for q in p.map(wand_,np.arange(8)*np.pi/4):z[zi[q],xi[q]]=True
for x,zz,r in STAEMME:z|=(X-x)**2+(Z-zz)**2<(r+.28)**2
gx,gz=np.gradient(cv2.GaussianBlur(Y.astype(np.float32),(0,0),1.2),.25);steil=np.hypot(gx,gz)>1.15
rand=(X<-106.5)|(X>103)|(Z<-57.3)|(Z>103.2)
frei=~(nass|z|steil|rand);frei&=cv2.morphologyEx(frei.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
L,n=label(frei);c=lambda x,z:(int((z+128)*4),int((x+128)*4));ok=L==L[c(orte.START[0],orte.START[1])];nahfrei=lambda x,z,r:bool((ok&((X-x)**2+(Z-z)**2<r*r)).any());O=json.load(open('fertig/orte.json'))
print('Gebiete',n,'begehbar m2',round(ok.sum()/16),'nicht erreichbar:',[k for k,q in {**{k:(v[0],v[1],1.) for k,v in orte.LEUTE.items()},**{k:(v[0],v[2],1.7) for k,v in O['alltag'].items()},**{'tuer_'+k:(*v,1.6) for k,v in orte.TUEREN.items()},**{f'truhe{k}':(*v[:2],1.4) for k,v in orte.TRUHEN.items()},'feld':(58,51,2),'hoehle':(-96,-1,2),'laden':(-30,12,1),'tafel':(0,-19,1),'atom':(71,3,1),'bus':(5,91,1)}.items() if not nahfrei(*q)])
D=Y-H;fest_=(D>.98)|in_(rechteck(HAUS['elektroladen']),-.1);v=np.where(fest_,100+np.round((Y-2)*60),1+np.clip(np.round(D*100),0,98));v=np.where(ok,np.clip(v,1,255),0).astype(np.uint8)
# Oberkante fester Bauten; begehbare Innenraeume (Elektroladen, Salzhoehle) bleiben 0, dort zieht das Spiel die Kamera nah heran
g2=(np.arange(512)+.5)/2-128;X2,Z2=np.meshgrid(g2,g2);H2=cv2.resize(H.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
fk=pk.szene([v_ for k,v_ in st.items() if not k.startswith(('nach_','vor_'))]);o=np.stack([X2,np.full_like(X2,120),Z2],-1).reshape(-1,3).astype(np.float32);r=fk.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);t=np.where(r['primID']<0,1e9,r['tfar']).reshape(X2.shape);ho=np.where(t<300,120-t-H2,0)
kl=lambda a:cv2.resize(a.astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA)>0
gross=cv2.morphologyEx((ho>2.2).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))>0;ho=np.where(gross,ho,0);dach=np.clip(np.round(ho/.2),0,255).astype(np.uint8);dach[kl(ok)]=0
open('fertig/karte.gz','wb').write(gzip.compress(v.tobytes()+dach.tobytes(),9));print('karte.gz',os.path.getsize('fertig/karte.gz')//1024,'KB')
bild=np.zeros((1024,1024,3),np.uint8);bild[...,1]=np.where(v>0,150,0);bild[...,2]=np.where(z,200,0);bild[...,0]=np.where(nass,160,0);dd=cv2.resize(dach,(1024,1024),interpolation=cv2.INTER_NEAREST);bild=np.maximum(bild,(dd>0)[...,None]*np.array([60,60,60],np.uint8));cv2.imwrite('vor/karte.png',bild)
