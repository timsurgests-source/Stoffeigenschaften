# Laufkarte: wo kann man gehen, wie hoch steht man dort, wie hoch sind Bauten (fuer die Kamera) -> fertig/karte.gz
# Ebene 1 (1024x1024 zu 0,25 m, 16 Bit): 0 = gesperrt, 1..199 = Boden + (v-1) cm, >=1000 = feste Hoehe (v-1000) cm (Treppe, Bruecke, Podeste)
# Ebene 2 (512x512 zu 0,5 m, 8 Bit): Oberkante fester Bauten ueber dem Boden in 0,2 m
import numpy as np,cv2,json,os,re,sys,gzip,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import packen as pk
from scipy.ndimage import label
def roh(f):
    K=json.load(open(f'welt_roh/{f}.json'));b=open(f'welt_roh/{f}.roh','rb').read();o=0;aus={}
    for k in K:n=k['nv'];V=np.frombuffer(b,np.float32,n*16,o).reshape(n,16);o+=n*64;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;aus[k['name']]=(V[:,:3].copy(),I.copy())
    return aus
st=roh('stadt');sc=roh('scan') if os.path.exists('welt_roh/scan.json') and not os.environ.get('OHNE_SCAN') else {};INFO=json.load(open('fertig/stadt.json'))
LOSE=('kuppel','kranarm','magnet','last','windrad','windfahne','boot','truhe_unten','truhe_deckel','drachen','ballon','busschmuck','kalkwasser')   # bewegt sich, haengt hoch oder ist Wasser
WECHSEL=('nach_','vor_')                                       # Dinge, die erst spaeter dazukommen oder verschwinden, zaehlen hier nicht (das Arenator und den Felsblock vor dem Stollen sperrt betrieb.js)
h=np.load('welt_roh/h.npy');g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);an=((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32);H=cv2.remap(h.astype(np.float32),*an,cv2.INTER_LINEAR);ufer=cv2.remap(np.load('welt_roh/ufer.npy').astype(np.float32),*an,cv2.INTER_LINEAR)
fest=[v for k,v in st.items() if k not in LOSE and not k.startswith(WECHSEL)]+[v for k,v in sc.items()];s=pk.szene(fest)
boden_=pk.szene([v for k,v in st.items() if k not in LOSE and not k.startswith(('nach_','vor_')) and k!='laternen']+[v for k,v in sc.items()])
def strahl(o,d):
    r=s.run(o.astype(np.float32),d.astype(np.float32),output=True);return np.where(r['primID']<0,1e9,r['tfar'])
# Standflaeche: hoechstens 55 cm ueber dem Boden (Stufen, Schwellen); auf Treppen, im Steg, auf der Bruecke, in Haeusern mit Fussboden und auf den Raengen von weiter oben
rA=np.hypot(X-ARENA['x'],Z-ARENA['z']);wA=np.degrees(np.arctan2(X-ARENA['x'],-(Z-ARENA['z'])))
raenge=(rA>ARENA['buehne']+.1)&(rA<ARENA['r']+.9)&(np.abs(wA)<116)
trep=(np.abs(X-ARENA['x'])<4.15)&(Z>-36.8)&(Z<-17.2)
steg=(X>STEG[2]-.1)&(X<STEG[1]+.9)&(np.abs(Z-STEG[0])<STEG[3]+.05)
b_=BACHBRUECKE;brue=(np.abs(X-b_['x'])<b_['lang']/2+.20)&(np.abs(Z-b_['z'])<b_['b']+.02)
mal=lambda a,p:(X>a[0])&(X<a[1])&(Z>a[2])&(Z<a[3])
huette=mal((-73.4,-62.6,-105.4,-94.4),0);daheim=mal((-32.4,-21.6,-12.2,.2),0)
oben=H+.55
for m,o in ((raenge,1.5),(trep,1.0),(huette,1.1),(daheim,.9)):oben=np.where(m,np.maximum(oben,H+o),oben)
oben=np.where(steg,STEG[4]+.5,np.where(brue,b_['y']+1.1,oben))
o=np.stack([X,oben,Z],-1).reshape(-1,3);d=np.broadcast_to(np.array([0,-1,0]),o.shape)
r=boden_.run(o.astype(np.float32),d.astype(np.float32),output=True);t=np.where(r['primID']<0,1e9,r['tfar']);y=(oben.ravel()-t).reshape(X.shape);Y=np.where((t.reshape(X.shape)<9)&(y>H+.01)&~((steg|brue)&(t.reshape(X.shape)>1.5)),y,H)
luft=(steg|brue)&(t.reshape(X.shape)>1.5)                       # neben den Bohlen geht es ins Wasser
bau=trep|steg|brue|raenge|(Y-H>.95)
nass=((ufer<-.25)|(cv2.remap(np.load('welt_roh/lava.npy').astype(np.float32),*an,cv2.INTER_LINEAR)<.35))&~brue&~steg
# Waende: waagerechte Strahlen in vier Hoehen und acht Richtungen
nah=np.zeros((1024,1024),np.uint8)
for P,I in fest:
    for c in (P[I].reshape(-1,3),P[I].mean(1)):nah[np.clip(((c[:,2]+128)*4).astype(int),0,1023),np.clip(((c[:,0]+128)*4).astype(int),0,1023)]=1
nah=cv2.dilate(nah,np.ones((25,25),np.uint8))>0
z=np.zeros(X.shape,bool);zi,xi=np.where(nah&~nass)
niedrig=raenge|trep                                            # auf Stufen zaehlt die naechste Stufe nicht als Wand
for hh in (.45,.8,1.25,1.65):
    hoch_=np.where(niedrig[zi,xi],np.maximum(hh,.62),hh)
    for w in np.arange(8)*np.pi/4:o=np.stack([X[zi,xi],Y[zi,xi]+hoch_,Z[zi,xi]],1);t=strahl(o,np.broadcast_to(np.array([np.cos(w),0,np.sin(w)]),o.shape));z[zi[t<.30],xi[t<.30]]=True
np.save('welt_roh/platz.npy',~(nass|z)&~bau)          # freier Boden ohne Baeume (fuer baeume.py)
if os.path.exists('welt_roh/staemme.json'):
    for x,zz,r in json.load(open('welt_roh/staemme.json')):i,j=int((x+128)*4),int((zz+128)*4);f=np.s_[max(0,j-9):j+10,max(0,i-9):i+10];z[f]|=(X[f]-x)**2+(Z[f]-zz)**2<(r+.28)**2
gx,gz=np.gradient(cv2.GaussianBlur(Y.astype(np.float32),(0,0),1.2),.25);steil=(np.hypot(gx,gz)>1.15)&~brue&~trep&~raenge&~steg
z|=luft
rand=(np.abs(X)>120)|(np.abs(Z)>120)
frei=~(nass|z|steil|rand);frei&=cv2.morphologyEx(frei.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
Lb,n=label(frei);assert frei[int((15+128)*4),512],'Startplatz ist gesperrt'
zelle=lambda x,zz:(int((zz+128)*4),int((x+128)*4));ok=Lb==Lb[zelle(0,15)]
ZIELE=dict(Platz=(0,15),Dorfstrasse=(0,60),Arena=(-8,-54),Rang=(-22.6,-60),Vulkan=(84,-74),Mine=(20,-93),Stollen=(20.6,-113),Schnee=(-62,-88),Kalk=(-117,10),Steg=(-69,5),Hain=(99,11),Blitz=(-45,100),Blumen=(56,95),Wetter=(12,94),Garten=(-26,50),Zuhause=(-26,-6),**{k:(v[0]+v[3]*1.1,v[2]+v[4]*1.1) for k,v in INFO['tueren'].items()})
ORT=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src','orte.js'),encoding='utf-8').read()      # alle Leute, Schilder, Truhen und Stoffmon muessen auf freiem Boden stehen
ZIELE.update({n+f' {x} {z_}':(float(x),float(z_)) for n,x,z_ in re.findall(r"\{(?:id|sp):'([^']+)'(?:,figur:'\w+')?,x:(-?[\d.]+),z:(-?[\d.]+)",ORT)}|{n+f' {x} {z_}':(float(x)+1.5*float(a),float(z_)+1.5*float(b)) for n,x,z_,a,b in re.findall(r"n:'([^']+)',x:(-?[\d.]+),z:(-?[\d.]+),d:\[(-?[\d.]+),(-?[\d.]+)\]",ORT)})   # vor Schildern und Truhen steht man 1,5 m davor
def nahe(p,r):i=np.hypot(X-p[0],Z-p[1])<r;return bool((ok&i).any())
zu=[k for k,p in ZIELE.items() if not ok[zelle(*p)]]+['Fund '+k for k,p in INFO.get('fund',{}).items() if not nahe((p[0],p[2]),2.)];print('Gebiete',n,'begehbar m2',round(ok.sum()/16),'NICHT erreichbar:',zu or 'keins')
D=Y-H;v=np.where(bau,1000+np.round(Y*100),1+np.clip(np.round(D*100),0,98));v=np.where(ok,v,0).astype('<u2')
# Oberkante fester Bauten
g2=(np.arange(512)+.5)/2-128;X2,Z2=np.meshgrid(g2,g2);H2=cv2.resize(H.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
fk=pk.szene([st[k] for k in st if k in ('labor','kolben','haus_west','haus_nord','haus_sued','haus_ost','gasse_west','gasse_ost','dorfstrasse','arena','mine','hain','huette','presse','vulkan','halt')]+[v for k,v in sc.items() if k.startswith('fels')]);o=np.stack([X2,np.full_like(X2,90),Z2],-1).reshape(-1,3).astype(np.float32);r=fk.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True)
t=np.where(r['primID']<0,1e9,r['tfar']).reshape(X2.shape);ho=np.where(t<200,90-t-H2,0);ho=np.where(ho>1.2,ho,0);dach=np.clip(np.round(ho/.2),0,255).astype(np.uint8);dach[cv2.resize(ok.astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA)>0]=0
open('fertig/karte.gz','wb').write(gzip.compress(v.tobytes()+dach.tobytes(),9));print('karte.gz',os.path.getsize('fertig/karte.gz')//1024,'KB','nicht erreichbar',len(zu),zu)
bild=np.zeros((1024,1024,3),np.uint8);bild[...,1]=np.where(v>0,150,0);bild[...,2]=np.where(z,200,0);bild[...,0]=np.where(nass,160,0);bild[...,2]=np.maximum(bild[...,2],np.where(steil,90,0));bild[bau&(v>0)]=(0,220,220);dd=cv2.resize(dach,(1024,1024),interpolation=cv2.INTER_NEAREST);bild=np.maximum(bild,(dd>0)[...,None]*np.array([60,60,60],np.uint8));cv2.imwrite('karte.png',bild)
