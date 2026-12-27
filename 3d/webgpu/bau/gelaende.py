# Gelaende: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte; dazu Vorschau
import numpy as np,cv2,json,os,sys
from scipy.ndimage import gaussian_filter as weich,distance_transform_edt as edt,minimum_filter1d,maximum_filter1d
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *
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
# --- Kuestenlinie als Landmaske
strand=[(0,44),(1.5,49),(-1,58),(-7,72),(-15,88),(-26,106),(-40,131)]
land=maske([(0,-48)]+[(0,44)]+strand[1:]+[(131,131),(131,-131)]+KAP[::-1]);dl=sdf(land)   # <0 = Land
# --- Meeresboden, Strand
see=-1.1-np.clip(dl,0,200)*.055-ss(8,60,dl)*3.;see=np.maximum(see,-9.)
hafen=ss(-1,.6,dl)*ss(-58,-47,ZZ)*(1-ss(40,56,ZZ))*ss(-90,-50,X);see=mix(see,-4.2,hafen)
ein=np.clip(-dl,0,400)
uf=np.where(dl>0,-.0-np.clip(dl,0,14)*.085,ein*.085)                       # flacher Strand 1:12
strandh=np.where(dl>0,np.maximum(uf,see)if False else np.where(dl<14,uf,np.maximum(see,-9.)),np.minimum(ein*.085,1.55))
strandh=np.where(dl>0,mix(uf,see,ss(5,22,dl)),strandh)
strandh=np.where(dl>0,mix(strandh,see,ss(-52,-47.5,ZZ)*(1-ss(43.5,49,ZZ))),strandh)   # vor der Kaimauer gleich tief
# --- Land hinter dem Strand: Duenen, Ebene, Huegel im Osten
fd=fbm(9,3,20);dune=ss(11,20,ein)*(1-ss(34,52,ein))*ss(50,64,ZZ)*(1-ss(22,34,X));duh=dune*(2.1+1.5*fd+.9*rausch(4,31))
eb=1.7+ss(30,70,X)*1.5+ss(60,128,X)*3.+fbm(26,3,40)*.35*ss(18,40,X)
hue=ss(66,128,X)*(11+7*fbm(38,4,60))+ss(96,128,X)*6;hue*=1-ss(30,62,ZZ)*.72
h=np.where(ZZ>44,np.minimum(strandh,9),np.where(dl<0,eb,see))
h=np.where(dl<0,mix(np.minimum(strandh,eb),eb,ss(12,22,ein)),strandh);h=h+np.where(dl<0,hue+duh,0)
# Stadt eben, unter dem Kai abgesenkt (Kai ist ein eigenes Bauteil)
st=ss(-56,-46,ZZ)*(1-ss(42,50,ZZ))*(1-ss(40,64,X));h=np.where(dl<0,mix(h,KAI,st),h)
kai=(X>-.5)&(X<KAI_X1-.4)&(ZZ>KAI_Z[0])&(ZZ<KAI_Z[1]);h=np.where(kai,np.where(X<3.5,-4.2,1.2),h)
# --- Landzunge mit Steilkueste
pl=9.6+ss(0,-50,X)*1.6+fbm(17,3,80)*.8+fbm(4,2,90)*.12
rand=rausch(5,95)*1.1+rausch(2.2,96)*.5
ab=ss(.4,-2.3,dl+rand*.45)                                   # 1 = oben auf der Landzunge
innen=ss(-46,-92,ZZ-ss(4,60,X)*10)                            # nach Sueden sanft zur Stadt auslaufen
nord=ZZ<-46;kh=mix(see,KAI+(pl-KAI)*innen+hue*innen*.6+np.where(ZZ<-46,hue*(1-innen),0),ab)
t=ss(-45,-57,ZZ);h=np.where(nord,mix(np.where(dl<0,h,see),np.where(dl<9,kh,see),np.where(dl<-2,t,1)),h)
fuss=nord&(dl>-1)&(dl<9);h=np.where(fuss,np.maximum(h,mix(.35,-2.6,ss(0,9,dl))+fbm(2.4,3,99)*.55),h)       # Geroellfuss
# Oben bis an die Felskante der Klippen fuehren (gemessen mit kante.py) und dort auf ihre Hoehe ansteigen, sonst klafft dahinter ein Graben
KA=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/kante.json'));km,ka=entlang(X,ZZ);kw,ko,kn=(np.interp(km,KA['s'],KA[k]) for k in ('weit','hoch','nah'))
kp=KAI+(pl-KAI)*innen+hue*innen*.6+hue*(1-innen);kp=mix(kp,ko,ss(kn-4.2,kn-.2,ka))-ss(kn+.2,np.maximum(kn+.9,kw-.9),ka)*.22
h0=h;h=np.where(nord&(kw>-5)&(ka>kn-4.2)&(ka<8),np.maximum(h,mix(-3,kp,1-ss(kw-.85,kw-.3,ka))),h);zusatz=h-h0
# --- Wege einebnen
wm=np.zeros((N,N))
for p,b in WEGE:
    d=linie(p);s=weich(h,7);t=1-ss(b*.7,b*2.4,d);t=np.where((ZZ>-47)&(ZZ<43)&(X<17.2),0,t);h=mix(h,np.where(ZZ<-46,weich(h,10),s),t*.85);wm=np.maximum(wm,1-ss(b*.62,b*1.18,d+rausch(1.2,120)*.35))
# --- Saline
S=SALINE;x1=S['x0']+S['nx']*S['bx']+S['damm'];z1=S['z0']+S['nz']*S['bz']+S['damm']
gx,gz=S['x0'],S['z0'];pf=recht(gx,x1,gz,z1);h=mix(h,S['h'],1-ss(.5,9,pf))
u=(X-gx)%S['bx'];w=(ZZ-gz)%S['bz'];dm=S['damm'];becken=np.minimum(np.minimum(u-dm,S['bx']-u),np.minimum(w-dm,S['bz']-w));imf=(X>gx)&(X<x1)&(ZZ>gz)&(ZZ<z1)&(X<x1-dm*.0)
bt=np.where(imf,ss(-.12,.42,becken+rausch(.8,130)*.05),0);bt[(X>x1-dm)|(ZZ>z1-dm)]=0;h=h-bt*.36
G=GRADIER;gd=recht(G['x']-7,G['x']+7,G['z0']-3,G['z1']+3);gh=2.0;h=mix(h,gh,1-ss(0,10,gd))
sd=SIEDEREI;q=recht(sd['x0'],sd['x1'],sd['z0'],sd['z1']);h=mix(h,KAI,1-ss(1,8,q))
for (cx,cz,r,hh) in [(LEUCHTTURM['x'],LEUCHTTURM['z'],6.5,None)]+[(b['cx'],b['cz'],8,None) for b in HINTEN]:
    d=np.hypot(X-cx,ZZ-cz);m=d<r*.6;hh=float(h[m].mean());h=mix(h,hh,1-ss(r*.8,r*1.7,d))
    print('Platz',cx,cz,'Hoehe',round(hh,2))
kq=recht(KIRCHE['front']-2,KIRCHE['front']+31,KIRCHE['z']-8,KIRCHE['z']+8);hh=float(h[(kq<0)&(X<KIRCHE['front']+8)].mean());h=mix(h,hh,1-ss(1,11,kq));print('Kirche',round(hh,2))
# --- Bodenmischung (0 pflaster 1 wiese 2 sand 3 rippel 4 fels 5 weg 6 kiesel 7 salz)
hz,hx=np.gradient(h,.25);stei=np.hypot(hx,hz)
oben=np.where(ZZ<-50,ss(-.7,-1.5,dl),0);stei2=stei*(1-oben*.75)   # Kante der Landzunge: Gras bis an die Klippe
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160)
b[1]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
su=ZZ>40;leg(3,np.where(su&(dl<0),(1-ss(1.6,2.9,h+n1*.45))*(1-ss(17,30,ein+n2*4)),0)*(1-ss(18,34,X)))
leg(3,dune*ss(-.1,.5,n2+.15)*.75);leg(2,np.where(ZZ>43,1-ss(.55,1.05,h+n1*.12),0));leg(6,np.where(ZZ>43,(1-ss(.15,.45,h+n1*.2))*ss(.0,.45,n2+n3*.3),0)*(h>-1.2))
leg(6,np.where((ZZ<-46)&(dl>-4),ss(1.6,.6,h),0));leg(4,ss(.62,.95,stei2+n1*.12)*(ZZ<-46));leg(4,ss(.55,.85,n1+n2*.4)*ss(-9,-3,dl)*(ZZ<-58)*(dl<2)*.8)
leg(2,(h<-1.0)*1.);leg(5,ss(.42,.8,fbm(6,3,170))*.55*(ein>30));leg(5,wm*.97)
leg(5,(1-ss(.0,2.2,pf+n1*.5))*np.where(imf,1,1)*.95);leg(2,np.where(pf<7,(1-ss(1.5,7,pf+n1*1.6))*(.45+.35*ss(-.2,.5,n2)),0));leg(7,np.where(imf,ss(.05,.5,bt),0));leg(7,np.where(pf<3,ss(.28,.6,n1+n3*.35)*(1-ss(0,3,pf))*.6,0))
leg(5,(1-ss(-1.5,2.5,kq+n1*1.5))*.9);leg(5,(1-ss(0,3,gd+n1))*.9);leg(5,(1-ss(.3,2.6,q+n1*.8))*.9);tor=recht(13.5,22.5,53.2,56.8);leg(5,(1-ss(0,2.2,tor+n1*.6))*.9)
stadt=(X>14)&(X<39.5)&(ZZ>-46)&(ZZ<43);leg(5,stadt*ss(.0,.5,n1+.4)*.7);leg(0,((ZZ>-13.2)&(ZZ<-8.6)&(X>14)&(X<36))|((ZZ>22.4)&(ZZ<29.6)&(X>14)&(X<34)))
leg(0,(X>-1)&(X<17.6)&(ZZ>KAI_Z[0]-.5)&(ZZ<KAI_Z[1]+.5))
b/=b.sum(0)
# --- Grasdichte: wo Wiese ist, ueber Wasser, nicht auf Wegen; Strandhafer auf den Duenen
gras=b[1]*(1-ss(.75,1.1,stei2))*(h>.9);hafer=dune*ss(-.35,.4,n1+.1)*(1-wm)*(h>2.0)
for c in [(b_['cx'],b_['cz'],max(b_['b'],b_['t'])*.62) for b_ in HINTEN]+[(LEUCHTTURM['x'],LEUCHTTURM['z'],5.)]:
    d=np.hypot(X-c[0],ZZ-c[1]);gras*=ss(c[2]-.6,c[2]+.8,d)
gras*=ss(0,1.5,kq);gras*=ss(.0,.6,q);hafer=hafer*ss(.0,.6,q)*ss(.2,1.8,tor);gras*=ss(.2,1.8,tor);hoch=ss(-.2,.6,fbm(7,3,180))                                  # Halmhoehe
np.save(f'{Z}/h.npy',h.astype(np.float32))
np.save(f'{Z}/h_ohne.npy',(h-zusatz).astype(np.float32))                    # ohne diesen Anstieg: danach richtet stadt.py die Klippen aus
h5=h[::2,::2];mn,mx=float(h5.min()),float(h5.max());hu=np.round((h5-mn)/(mx-mn)*65535).astype(np.uint16);hu.tofile(f'{Z}/hoehe.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([np.zeros_like(U[0]),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(hoch)*255,k(hafer)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx,n=513,h=H),open(f'{Z}/hoehe.json','w'))
print('Hoehe',round(mn,2),round(mx,2),'steil max',round(float(stei.max()),1))
# --- Fernes Land: grobes Netz bis 1500 m, dazwischen ein feiner Randstreifen (8 m) genau an der Kartengrenze. Nichts davon liegt ueber der Karte, sonst ragt es dort durch den Boden
RA=H+8.;R=np.concatenate([-np.geomspace(1500,RA,40),np.linspace(-RA,RA,55)[1:-1],np.geomspace(RA,1500,40)]);FX,FZ=np.meshgrid(R,R)
def fr(x,z,w,k):q=np.random.default_rng(k);s=0
def welle(x,z,w,k):                              # Summe weniger Sinuswellen als ruhiges Rauschen fuer beliebige Punkte
    q=np.random.default_rng(k);s=0
    for i in range(14):
        a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);s=s+np.sin((np.cos(a)*x+np.sin(a)*z)*f+q.random()*6.283)/(.6+f*w/6.283)
    return s/3.2
def grund_fern(FX,FZ):                           # Hoehe ausserhalb der Karte: am Rand wie der naechste Punkt der Karte, nach 150 m das ferne Land
  ix=np.clip(((FX+H)*4).round().astype(int),0,N-1);iz=np.clip(((FZ+H)*4).round().astype(int),0,N-1);rand0=h[iz,ix];aus=np.maximum(np.abs(FX),np.abs(FZ))-H
  kx=np.where(FZ<0,-44+np.clip(-FZ-131,0,900)*.30+welle(FZ,FX*0,260,5)*40*ss(140,300,-FZ),-40-np.clip(FZ-131,0,260)*1.05-np.clip(FZ-391,0,900)*.1+welle(FZ,FX*0,300,6)*45*ss(140,300,FZ))
  ld=FX-kx                                       # >0 Land
  berg=ss(60,520,ld)*(34+46*ss(200,900,FX))*(1+.55*welle(FX,FZ,420,7))+welle(FX,FZ,130,8)*9*ss(20,160,ld)+3+ss(0,60,ld)*np.where(FZ<0,11,4)
  fern=np.where(ld>0,berg*ss(-2,45,ld),-9);return np.where(aus<=0,rand0,mix(rand0,fern,ss(0,150,aus)))
fh=grund_fern(FX,FZ)
Fi=[];n_=len(R)
for i in range(n_-1):
    for j in range(n_-1):
        if max(abs(R[j]),abs(R[j+1]),abs(R[i]),abs(R[i+1]))<=RA+.01:continue
        if fh[i:i+2,j:j+2].max()<-5:continue
        a,b_,c_,d_=i*n_+j,i*n_+j+1,(i+1)*n_+j,(i+1)*n_+j+1;Fi+=[a,c_,b_,b_,c_,d_]
u=np.unique(Fi);um=np.full(n_*n_,-1);um[u]=np.arange(len(u));V=np.stack([FX.ravel(),fh.ravel(),FZ.ravel()],1)[u].astype(np.float32);V.tofile(f'{Z}/fern_v.bin');um[np.array(Fi)].astype(np.uint16).tofile(f'{Z}/fern_i.bin');print('fern',len(V),len(Fi)//3,'max',round(float(fh.max())))
# Randstreifen: setzt den feinen Boden 8 m weit fort (je Meter ein Querschnitt), aussen genau auf den Kanten des groben Netzes. An der Grenze haengt eine Schuerze herunter, damit kein Spalt offen bleibt
q=np.arange(-H,H);rx=np.r_[q,q*0+H,-q,q*0-H];rz=np.r_[q*0-H,q,q*0+H,-q];n_=len(rx);w=np.array([H,H+1.5,H+4,RA])[:,None]/H;QX,QZ=w*rx,w*rz;QY=grund_fern(QX,QZ);i0,i1=np.abs(R+RA).argmin(),np.abs(R-RA).argmin()
ax=np.where(np.abs(rz)>=np.abs(rx),np.where(rz<0,np.interp(QX[3],R,fh[i0]),np.interp(QX[3],R,fh[i1])),np.where(rx<0,np.interp(QZ[3],R,fh[:,i0]),np.interp(QZ[3],R,fh[:,i1])));nah_=QY[0].copy();P_=np.vstack([QY,ax]);lo,hi=minimum_filter1d(P_.min(0),7,mode='wrap')-.2,maximum_filter1d(P_.max(0),7,mode='wrap')+.2;QY+=(ax-QY[3])*((w*H-H)/8)**2;print('Spitzen im Streifen gekappt:',((QY<lo)|(QY>hi)).sum(),'groesste %.2f m'%max((lo-QY).max(),(QY-hi).max(),0));QY=np.clip(QY,lo,hi)       # nie hoeher oder tiefer als die Nachbarschaft, sonst stehen an Klippen Spitzen
QX=np.vstack([rx,rx,QX]);QZ=np.vstack([rz,rz,QZ]);QY=np.vstack([nah_-.01,nah_-1.5,QY]);K=[]
for i in range(n_):
    j=(i+1)%n_
    for r_ in (0,2,3,4):
        a,b_,c_,d_=r_*n_+i,r_*n_+j,(r_+1)*n_+i,(r_+1)*n_+j
        if QY.ravel()[[a,b_,c_,d_]].max()>-5:K+=[a,c_,b_,b_,c_,d_] if r_==0 else [a,b_,c_,b_,d_,c_]           # tief im Meer ist nichts zu sehen
u=np.unique(K);um=np.full(QX.size,-1);um[u]=np.arange(len(u));np.stack([QX.ravel(),QY.ravel(),QZ.ravel()],1)[u].astype(np.float32).tofile(f'{Z}/rand_v.bin');um[np.array(K)].astype(np.uint16).tofile(f'{Z}/rand_i.bin');print('Randstreifen',len(u),len(K)//3)
# --- Vorschau: Relief mit Farben
F=np.array([[.45,.43,.42],[.20,.33,.10],[.62,.53,.38],[.78,.68,.50],[.38,.36,.33],[.42,.35,.24],[.5,.47,.43],[.95,.95,.93]]);c=np.einsum('khw,kc->hwc',b,F)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([-.62,.62,.48]),0,1)*.9+.25;c=c*l[...,None]
wa=h<0;c=np.where(wa[...,None],np.array([.10,.28,.34])*np.clip(1.35+h[...,None]*.12,.3,1.4)*.8+c*.25,c)
im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy()
px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for a in HAEUSER:cv2.rectangle(im,px(a['x'],a['z0']),px(a['x']+a['t'],a['z1']),(60,60,170),-1)
for a in HINTEN:cv2.polylines(im,[cv2.boxPoints((px(a['cx'],a['cz']),(a['t']*4,a['b']*4),-a['dreh'])).astype(np.int32)],True,(40,40,200),2)
cv2.rectangle(im,px(sd['x0'],sd['z0']),px(sd['x1'],sd['z1']),(60,120,170),-1);cv2.rectangle(im,px(G['x']-3,G['z0']),px(G['x']+3,G['z1']),(40,90,120),-1);cv2.rectangle(im,px(PIER['x1'],PIER['z']-1.8),px(0,PIER['z']+1.8),(60,90,130),-1)
cv2.ellipse(im,px(SCHIFF['x'],SCHIFF['z']),(68,17),0,0,360,(40,60,90),-1);cv2.circle(im,px(KRAN['x'],KRAN['z']),14,(60,140,90),-1);cv2.circle(im,px(LEUCHTTURM['x'],LEUCHTTURM['z']),12,(240,240,250),-1);cv2.circle(im,px(KIRCHE['x'],KIRCHE['z']),20,(60,60,220),3)
cv2.imwrite('vor/_karte.png',im)
