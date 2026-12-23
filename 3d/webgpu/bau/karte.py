# Laufkarte: wo kann man gehen, wie hoch steht man dort, wie hoch sind Bauten (fuer die Kamera) -> fertig/karte.gz
# Ebene 1 (1024x1024, 0,25 m): 0 = gesperrt, 1..99 = Boden + (v-1) cm, >=100 = feste Hoehe (v-100)/60 m
# Ebene 2 (512x512, 0,5 m): Oberkante fester Bauten ueber dem Boden in 0,2 m
import numpy as np,cv2,json,os,sys,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import packen as pk
from scipy.ndimage import label
def roh(f):
    K=json.load(open(f'welt_roh/{f}.json'));b=open(f'welt_roh/{f}.roh','rb').read();o=0;aus={}
    for k in K:
        w=(len(b)-0);V=None;n=k['nv'];s=SPALTEN;V=np.frombuffer(b,np.float32,n*s,o).reshape(n,s);o+=n*s*4;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;aus[k['name']]=(V[:,:3].copy(),I.copy())
    return aus
SPALTEN=16
_b=json.load(open('fertig/baum.json'));STAEMME=[(o[1],o[3],(.32 if _b['arten'][o[0]][:2] in ('li','ki') else .45 if _b['arten'][o[0]]!='bluete' else .3)*o[4]) for o in _b['orte']]
st=roh('stadt');sc=roh('scan');print(list(st),list(sc))
h=np.load('welt_roh/h.npy');g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);H=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_LINEAR)
H=cv2.remap(h.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)
kai=(X>.25)&(X<17.1)&(Z>KAI_Z[0])&(Z<KAI_Z[1]);H=np.where(kai,KAI,H)
fest=[v for k,v in st.items() if k not in ('rotor','boot','boot2')]+[v for k,v in sc.items() if k in ('klippen','felsen_n','felsen_s','kram') or k[:4] in ('vor_','nach')]
P0=np.array([[.3,KAI,-48],[17.2,KAI,-48],[17.2,KAI,44],[.3,KAI,44]],np.float32);s=pk.szene(fest+[(P0,np.array([[0,2,1],[0,3,2]]))])
pier=(X>-54)&(X<.6)&(Z>2.5)&(Z<13.5)
def strahl(o,d):
    r=s.run(o.astype(np.float32),d.astype(np.float32),output=True);return np.where(r['primID']<0,1e9,r['tfar']),r['Ng']
# Standflaeche: hoechstens 55 cm ueber dem Boden (Stufen, Schwellen), am Pier von oben
oben=np.where(pier&(H<.5),2.35,H+.55);o=np.stack([X,oben,Z],-1).reshape(-1,3);d=np.broadcast_to(np.array([0,-1,0]),o.shape);t,_=strahl(o,d);y=oben.ravel()-t;y=y.reshape(X.shape);Y=np.where((t.reshape(X.shape)<9)&(y>H+.01),y,H)
deck=((X>PIER['x1']-1.1)&(X<.6)&(abs(Z-PIER['z'])<PIER['b']/2-.05))|((X>PIER['x1']-1.1)&(X<PIER['x1']+7.1)&(Z>PIER['z']-PIER['b']/2-3.3)&(Z<PIER['z']+PIER['b']/2-.05))
Y=np.where(deck,PIER['h']+.01,np.where(pier&(H<.5),-9,Y))
nass=Y<-.30
# Waende: waagerechte Strahlen in drei Hoehen und acht Richtungen
nah=np.zeros((1024,1024),np.uint8)
for P,I in fest:
    c=P[I].reshape(-1,3);nah[np.clip(((c[:,2]+128)*4).astype(int),0,1023),np.clip(((c[:,0]+128)*4).astype(int),0,1023)]=1
    m=P[I].mean(1);nah[np.clip(((m[:,2]+128)*4).astype(int),0,1023),np.clip(((m[:,0]+128)*4).astype(int),0,1023)]=1
nah=cv2.dilate(nah,np.ones((25,25),np.uint8))>0
z=np.zeros(X.shape,bool);zi,xi=np.where(nah&~nass)
for hh in (.45,.8,1.25,1.65):
    for a in np.arange(8)*np.pi/4:
        o=np.stack([X[zi,xi],Y[zi,xi]+hh,Z[zi,xi]],1);d=np.broadcast_to(np.array([np.cos(a),0,np.sin(a)]),o.shape);t,_=strahl(o,d);z[zi[t<.30],xi[t<.30]]=True
# Baumstaemme
for x,zz,r in STAEMME:z|=(X-x)**2+(Z-zz)**2<(r+.28)**2
gx,gz=np.gradient(cv2.GaussianBlur(Y.astype(np.float32),(0,0),1.2),.25);steil=np.hypot(gx,gz)>1.15;steil&=~kai&~pier
S=SALINE;u=(X-S['x0'])%S['bx'];w=(Z-S['z0'])%S['bz'];b=(X>S['x0'])&(X<S['x0']+S['nx']*S['bx'])&(Z>S['z0'])&(Z<S['z0']+S['nz']*S['bz'])&(u>S['damm']-.05)&(w>S['damm']-.05)&(u<S['bx']+.05)
rand=(X>114)|(np.abs(Z)>118)
frei=~(nass|z|steil|b|rand);frei&=cv2.morphologyEx(frei.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
L,n=label(frei);start=L[int((26+128)*4),int((9+128)*4)];ok=L==start;print('Gebiete',n,'begehbar m2',round(ok.sum()/16),'Pier',ok[int((10+128)*4),int((-43+128)*4)],'Leuchtturm',ok[int((-90+128)*4),int((-22+128)*4)],'Saline',ok[int((64.6+128)*4),int((60+128)*4)],'Gradier',ok[int((80+128)*4),int((88.5+128)*4)],'Kirche',ok[int((-26+128)*4),int((55.5+128)*4)],'Strand',ok[int((60+128)*4),int((-1+128)*4)])
D=Y-H;v=np.where(H<.5,np.where(pier|deck,100+np.round(Y*60),1),1+np.clip(np.round(D*100),0,98));v=np.where((H<.5)&~pier&~deck,1+np.clip(np.round(D*100),0,98),v);v=np.where(kai,100+np.round(Y*60),v);v=np.where(ok,np.clip(v,1,255),0).astype(np.uint8)
# Oberkante fester Bauten
g2=(np.arange(512)+.5)/2-128;X2,Z2=np.meshgrid(g2,g2);H2=cv2.resize(H.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)
fk=pk.szene([st[k] for k in st if k in ('reihe_a','reihe_b','kate','hinten_a','hinten_b','kirche','siederei','gradier','turm','bus')]+[sc['klippen']]);o=np.stack([X2,np.full_like(X2,80),Z2],-1).reshape(-1,3).astype(np.float32);r=fk.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);t=np.where(r['primID']<0,1e9,r['tfar']).reshape(X2.shape);ho=np.where(t<200,80-t-H2,0);ho=np.where(ho>1.2,ho,0);dach=np.clip(np.round(ho/.2),0,255).astype(np.uint8);dach[cv2.resize(ok.astype(np.uint8),(512,512),interpolation=cv2.INTER_AREA)>0]=0
open('fertig/karte.gz','wb').write(gzip.compress(v.tobytes()+dach.tobytes(),9));print('karte.gz',os.path.getsize('fertig/karte.gz')//1024,'KB')
bild=np.zeros((1024,1024,3),np.uint8);bild[...,1]=np.where(v>0,150,0);bild[...,2]=np.where(z,200,0);bild[...,0]=np.where(nass,160,0);bild[...,0]=np.maximum(bild[...,0],np.where(b,120,0));dd=cv2.resize(dach,(1024,1024),interpolation=cv2.INTER_NEAREST);bild=np.maximum(bild,(dd>0)[...,None]*np.array([60,60,60],np.uint8));cv2.imwrite('karte.png',bild)
