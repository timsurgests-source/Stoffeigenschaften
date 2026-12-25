# Gelaende: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte, fernes Land; dazu Vorschau vor/_karte.png
# Alles Gepflasterte liegt genau auf BODEN: der nasse Boden spiegelt mit einer einzigen Ebene (src/spiegel.js)
import numpy as np,cv2,json,math,os,sys
from scipy.ndimage import gaussian_filter as weich,distance_transform_edt as edt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;import orte
Z=os.environ.get('ZIEL','welt_roh');os.makedirs(Z,exist_ok=True);os.makedirs('vor',exist_ok=True)
H=128.;N=1025                                   # rechnen auf 0,25 m
g=np.linspace(-H,H,N);X,ZZ=np.meshgrid(g,g)     # Zeile = z, Spalte = x
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
rng=np.random.default_rng(11)
def rausch(s,seed=None):                        # glattes Rauschen, Wellenlaenge ~ s Meter, Werte ~ -1..1
    r=np.random.default_rng(seed) if seed is not None else rng;f=weich(r.standard_normal((N,N)),s*2,mode='wrap');return f/f.std()*.5
def fbm(s,n=4,seed=1):return sum(rausch(s/2**i,seed+i)*.5**i for i in range(n))
def linie(p):
    d=np.full((N,N),1e9)
    for (ax,az),(bx,bz) in zip(p,p[1:]):
        vx,vz=bx-ax,bz-az;t=np.clip(((X-ax)*vx+(ZZ-az)*vz)/(vx*vx+vz*vz),0,1);d=np.minimum(d,np.hypot(X-ax-t*vx,ZZ-az-t*vz))
    return d
def recht(a,b,c,d):
    u=np.maximum(a-X,X-b);v=np.maximum(c-ZZ,ZZ-d);return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
n1=fbm(3,3,140);n2=fbm(11,3,150)
# --- Gruen und Fest: gruen < 0 im Park, fest = Abstand zum gepflasterten Boden
gruen=np.minimum.reduce([recht(*p) for p in PARKS]);weg_=np.full((N,N),1e9)
for a,p,b in WEGE+STRASSEN:weg_=np.minimum(weg_,linie(p)-b)
haus=np.minimum.reduce([recht(*rechteck(q)) for q in HAEUSER+NEBEN]);bad=recht(*SCHWIMMBAD);sb=np.hypot(X-SALZBERG['x'],ZZ-SALZBERG['z'])-SALZBERG['r']
vorplatz=np.minimum.reduce([recht(50,74,-38,-33),recht(-28.5,-22,46,56)])                        # vor dem Kernlabor, vor dem Schwimmbad
fest=np.minimum.reduce([-gruen,weg_,haus-1.0,bad,vorplatz])                                        # innen negativ
# --- Hoehen: nur die Wiesen schwingen ein wenig
h=BODEN+ss(1.2,7,fest)*np.clip(fbm(15,3,40)*.30+.10,-.12,.55)
f=GRAS['u'];nf=np.hypot((X-f[0])/(f[2]+3),(ZZ-f[1])/(f[3]+3));h+=(1-ss(.35,1.05,nf))*.35*ss(1.2,5,np.minimum(weg_,haus))        # das Neonfeld woelbt sich leicht
b0=recht(*BECKEN);h=np.where(b0<-.25,BODEN-.55,h);p0=recht(*POOL);h=np.where(p0<-.25,BODEN-2.4,h)                                    # Spiegelbecken und Schwimmbecken
hz,hx=np.gradient(h,.25);stei=np.hypot(hx,hz)
# --- Bodenmischung: 0 granit 1 wiese 2 platten 3 asphalt 4 sechseck 5 kies 6 salz 7 erde
b=np.zeros((8,N,N),np.float32);b[2]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
scharf=lambda d,w=.22:1-ss(-w,w,d)              # scharfe Kante (Randstein liegt darauf)
leg(1,scharf(gruen,.15));leg(7,(gruen<.5)*ss(.35,.9,n1)*.55);leg(7,(gruen<0)*(1-ss(.0,.9,haus-.2))*.9)
leg(6,1-ss(1.5,10.,sb+n1*2.2+n2*1.4));
for a,p,w in STRASSEN:leg(3,scharf(linie(p)-w))
wm=np.zeros((N,N))
for a,p,w in WEGE:
    d=linie(p);kn=scharf(d-w,.15) if a=='sechseck' else 1-ss(w*.8,w*1.1,d+rausch(1.2,120)*.12);leg({'sechseck':4,'kies':5}[a],np.where(a=='sechseck',np.where(gruen<.6,kn,0),kn));wm=np.maximum(wm,1-ss(w*.9,w*1.35,d))
leg(0,scharf(recht(PLATZ[0],PLATZ[1],PLATZ[2],PLATZ[3])));leg(3,scharf(np.maximum(linie([(0,20),(0,92)])-4.1,24.-ZZ)))
leg(4,scharf(vorplatz));leg(4,scharf(bad));leg(4,scharf(recht(68.5,74,-8,14)));leg(6,(sb<1.5)*1.)
for q in BEETE:leg(7,scharf(recht(*q)));leg(2,(b0<0)*1.);leg(2,(p0<0)*1.)
b/=b.sum(0)
# --- Gras: r Wiese, g hohes Gras (Stoffmon), b Halmhoehe
fr=ss(0,1.0,np.maximum(fest,-99));gras=b[1]*(1-wm*.95)*fr;hoch=ss(-.2,.6,fbm(7,3,180))*.8;hohes=np.zeros((N,N))
for cx,cz,rx,rz in HOHES_GRAS:hohes=np.maximum(hohes,1-ss(.72,1.0,np.hypot((X-cx)/rx,(ZZ-cz)/rz)+fbm(9,2,190)*.22))
hohes*=(1-ss(.1,.6,wm))*fr;gras*=1-hohes*.55
for tx_,tz_,g_ in orte.TRUHEN.values():                                  # vor den Truhen kein Gras, sonst verdeckt es die Nahaufnahme
    a_=math.radians(g_);p_=-(X-tx_)*math.cos(a_)+(ZZ-tz_)*math.sin(a_);s_=(X-tx_)*math.sin(a_)+(ZZ-tz_)*math.cos(a_);q_=ss(.8,1.15,np.hypot((p_-1.1)/2.4,s_/1.3));gras*=q_;hohes*=q_
np.save(f'{Z}/h.npy',h.astype(np.float32))
h5=h[::2,::2];mn,mx_=float(h5.min()),float(h5.max());np.round((h5-mn)/(mx_-mn)*65535).astype(np.uint16).tofile(f'{Z}/hoehe.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([np.zeros_like(U[0]),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(hoch)*255,k(hohes)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx_,n=513,h=H),open(f'{Z}/hoehe.json','w'))
print('Hoehe',round(mn,2),round(mx_,2),'hohes Gras m2',round(float((hohes>.5).sum()/16)))
# --- Fernes Land: Ring bis 1500 m, fast eben (dort steht die ferne Stadt), erst weit draussen Huegel
R=np.concatenate([-np.geomspace(1500,122,26),np.linspace(-114,114,20),np.geomspace(122,1500,26)]);FX,FZ=np.meshgrid(R,R)
ix=np.clip(((FX+H)*4).round().astype(int),0,N-1);iz=np.clip(((FZ+H)*4).round().astype(int),0,N-1);rand0=h[iz,ix];aus_=np.maximum(np.abs(FX),np.abs(FZ))-H;r_=np.hypot(FX,FZ)
q=np.random.default_rng(7);well=sum(np.sin((np.cos(a)*FX+np.sin(a)*FZ)*w+p) for a,w,p in zip(q.random(9)*6.283,q.uniform(.004,.013,9),q.random(9)*6.283))/3.
fh=np.where(aus_<=0,rand0,mix(rand0,BODEN+ss(420,1400,r_)*(70+42*well),ss(0,60,aus_)));Fi=[];n_=len(R)
for i in range(n_-1):
    for j in range(n_-1):
        if max(abs(R[j]),abs(R[j+1]))<=123 and max(abs(R[i]),abs(R[i+1]))<=123:continue
        a,b_,c_,d_=i*n_+j,i*n_+j+1,(i+1)*n_+j,(i+1)*n_+j+1;Fi+=[a,c_,b_,b_,c_,d_]
u=np.unique(Fi);um=np.full(n_*n_,-1);um[u]=np.arange(len(u));V=np.stack([FX.ravel(),fh.ravel(),FZ.ravel()],1)[u].astype(np.float32);V.tofile(f'{Z}/fern_v.bin');um[np.array(Fi)].astype(np.uint16).tofile(f'{Z}/fern_i.bin');print('fern',len(V),len(Fi)//3,'max',round(float(fh.max())))
# --- Vorschau: Relief mit Farben
F=np.array([[.46,.45,.50],[.16,.30,.13],[.40,.41,.46],[.17,.18,.22],[.47,.42,.38],[.60,.54,.44],[.92,.86,.88],[.26,.19,.13]]);c=np.einsum('khw,kc->hwc',b,F)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);c=c*(np.clip(nn@np.array([-.62,.62,.48]),0,1)*.9+.35)[...,None];c=c*(1-hohes[...,None]*.6)+np.array([.10,.42,.30])*hohes[...,None]*.6
c=np.where(((b0<0)|(p0<0))[...,None],np.array([.05,.55,.60]),c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for a,x,z,s in BAEUME:cv2.circle(im,px(x,z),int(9*s),(40,95,45) if a[0]!='k' else (50,80,20),-1);cv2.circle(im,px(x,z),int(9*s),(20,50,20),1)
for a,x,z,s in BUESCHE:cv2.circle(im,px(x,z),int(3.5*s),(60,130,60),-1)
cv2.circle(im,px(SALZBERG['x'],SALZBERG['z']),int(SALZBERG['r']*4),(225,205,235),-1);cv2.ellipse(im,px(HOEHLE['x'],HOEHLE['z']),(int(HOEHLE['rx']*4),int(HOEHLE['rz']*4)),0,0,360,(140,110,200),2)
for q in HAEUSER+NEBEN:
    x0,x1,z0,z1=rechteck(q);cv2.rectangle(im,px(x0,z0),px(x1,z1),{'block':(74,50,46),'hochhaus':(110,70,70)}.get(q['typ'],(40,110,230)),-1);cv2.putText(im,q['n'][:9],px(x0+.5,(z0+z1)/2+1),0,.36,(255,255,255),1,cv2.LINE_AA);w=(-math.cos(math.radians(q['g'])),math.sin(math.radians(q['g'])));cv2.line(im,px(q['cx'],q['cz']),px(q['cx']+w[0]*2,q['cz']+w[1]*2),(0,255,255),2)
for x,z,_ in LATERNEN:cv2.circle(im,px(x,z),4,(40,170,255),-1)
for x,z,_ in orte.LEUTE.values():cv2.circle(im,px(x,z),4,(60,230,255),-1)
for x,_,z in orte.ALLTAG.values():cv2.circle(im,px(x,z),4,(255,190,60),-1)
for x,z,_ in orte.TRUHEN.values():cv2.rectangle(im,px(x-1,z-1),px(x+1,z+1),(60,120,255),-1)
cv2.imwrite('vor/_karte.png',im)
