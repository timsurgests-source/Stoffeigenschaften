# Gelaende von Glutheim: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte, fernes Land mit dem Glutberg; dazu Vorschau vor/_karte.png
import numpy as np,cv2,json,os,sys
from scipy.ndimage import gaussian_filter as weich,gaussian_filter1d,distance_transform_edt as edt,minimum_filter1d,maximum_filter1d
from scipy.interpolate import RBFInterpolator
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *
Z=os.environ.get('ZIEL','welt_roh');os.makedirs(Z,exist_ok=True);os.makedirs('vor',exist_ok=True)
H=128.;N=1025                                   # rechnen auf 0,25 m
g=np.linspace(-H,H,N);X,ZZ=np.meshgrid(g,g)     # Zeile = z, Spalte = x
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def rausch(s,seed):                             # glattes Rauschen, Wellenlaenge ~ s Meter, Werte ~ -1..1 (grobe Wellen auf grobem Gitter gerechnet)
    k=max(1,int(s/2.2));n=N//k+3 if k>1 else N;f=weich(np.random.default_rng(seed).standard_normal((n,n)),s*2/k,mode='wrap').astype(np.float32)
    if k>1:q=np.arange(N,dtype=np.float32)/k+.5;f=cv2.remap(f,*np.meshgrid(q,q),cv2.INTER_CUBIC)
    return f/f.std()*.5
def fbm(s,n=4,seed=1):return sum(rausch(s/2**i,seed+i)*.5**i for i in range(n))
def maske(poly):
    m=np.zeros((N,N),np.uint8);p=np.array([[(x+H)*4,(z+H)*4] for x,z in poly],np.float32);cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],1,shift=4);return m.astype(bool)
def sdf(m):return (edt(~m)-edt(m))*.25          # Abstand in m, innen negativ
R_=34.                                          # weiter als das wird kein Abstand gebraucht
def linie(p,q=None):                            # Abstand zur Mittellinie; q: Werte je Punkt -> dort gueltiger Wert entlang der Linie
    d=np.full((N,N),1e3);w=np.zeros((N,N));fz=lambda v:int(np.clip((v+H)*4,0,N))
    for i in range(len(p)-1):
        (ax,az),(bx,bz)=p[i][:2],p[i+1][:2];vx,vz=bx-ax,bz-az;f=np.s_[fz(min(az,bz)-R_):fz(max(az,bz)+R_)+1,fz(min(ax,bx)-R_):fz(max(ax,bx)+R_)+1];x,z=X[f],ZZ[f]      # nur in der Naehe rechnen
        if not x.size:continue
        t=np.clip(((x-ax)*vx+(z-az)*vz)/(vx*vx+vz*vz),0,1);e=np.hypot(x-ax-t*vx,z-az-t*vz);n=e<d[f];d[f]=np.where(n,e,d[f])
        if q is not None:w[f]=np.where(n,mix(q[i],q[i+1],t),w[f])
    return d if q is None else (d,w)
def glatt(p,k=8):                               # Linienzug als weiche Kurve (Catmull-Rom), alle Werte je Punkt mit
    P=np.array(p,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);aus=[]
    for i in range(1,len(P)-2):
        for t in np.arange(k)/k:aus.append(.5*((2*P[i])+(P[i+1]-P[i-1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(3*P[i]-P[i-1]-3*P[i+1]+P[i+2])*t**3))
    return np.array(aus+[P[-2]])
def recht(a,b,c,d):
    u=np.maximum(a-X,X-b);v=np.maximum(c-ZZ,ZZ-d);return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
def grundriss(a):                               # Abstand zum (gedrehten) Grundriss eines Hauses
    c,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=(-c,s);q=(s,c);u=(X-a['fx'])*q[0]+(ZZ-a['fz'])*q[1];w=-((X-a['fx'])*n[0]+(ZZ-a['fz'])*n[1])
    du=abs(u)-a['b']/2;dw=np.maximum(-w,w-a['t']);return np.hypot(np.maximum(du,0),np.maximum(dw,0))+np.minimum(np.maximum(du,dw),0)
# --- Grundform: weiche Flaeche durch Stuetzpunkte (freie Landschaft + Wege + Plaetze)
FREI=[(-128,128,4),(-100,112,4.6),(-62,126,6.8),(-20,128,7),(24,128,7.4),(72,128,9),(128,128,14),(-128,88,6),(-128,58,15),(-128,20,25),(-128,-30,31),(-128,-80,38),(-128,-128,47),(-96,48,9),(-104,28,15),(-76,14,11.5),(-62,14,9.6),(-104,-34,20),(-80,-40,17),(-66,-22,13),(-66,-50,17.5),(-72,-72,23.6),(-78,-94,26),(-92,-116,33),
 (-46,-78,19.5),(-48,-98,25),(-50,-126,31),(-30,-128,30),(0,-128,29),(30,-128,31),(64,-128,37),(100,-128,43),(128,-128,50),(-36,-72,18.6),(40,-60,17.8),(44,-100,25.5),(66,-100,28.5),(92,-84,30),(84,-60,24),(128,-84,42),(128,-44,38),(128,0,34),(128,36,28),(128,58,14),(112,46,17),(96,36,14),(84,30,11.4),(74,20,10.6),(80,-26,12.7),(82,-40,16.5),(96,-46,24),(112,-48,31),
 (-14,-54,13.6),(16,-54,14.4),(-30,-50,13.8),(-32,-42,13),(40,-42,14.6),(62,-36,14.6),(-24,30,8.6),(-22,18,9.0),(-40,34,7.7),(-38,50,6.9),(-44,66,6.4),(-24,70,7.0),(0,72,7.6),(0,100,7.0),(-36,96,5.8),(-70,100,5.0),(36,76,8.4),(60,86,9.3),(92,92,11),(40,108,8.0),(56,48,9.5),(70,50,9.6),(20,44,9.1),(-20,46,8.4),(66,6,11),(52,4,10.4)]
ST=list(FREI)+[(MARKT[0],0,Y_MARKT),(MARKT[1],0,Y_MARKT),(0,0,Y_MARKT),(-10,18,Y_MARKT),(WETTER['x'],WETTER['z'],WETTER['y']),(KOEHLEREI['x'],KOEHLEREI['z'],KOEHLEREI['y']),(GRILL['x'],GRILL['z'],GRILL['y'])]
WG=[dict(w,k=glatt(w['p'],10)) for w in WEGE]
for w in WG:
    for p in w['p']:
        if abs(p[0])<=128 and abs(p[1])<=128:ST.append((p[0],p[1],p[2]))
P=np.array(ST,float);_,i=np.unique(np.round(P[:,:2]),axis=0,return_index=True);P=P[i]
gg=np.linspace(-H,H,129);GX,GZ=np.meshgrid(gg,gg);r=RBFInterpolator(P[:,:2],P[:,2],kernel='thin_plate_spline',smoothing=2.)(np.stack([GX.ravel(),GZ.ravel()],1)).reshape(129,129)
h=cv2.remap(r.astype(np.float32),((X+H)/2).astype(np.float32),((ZZ+H)/2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float64);h=weich(h,4)
# --- Bachlauf
bo,bu=glatt(BACH_OBEN,10),glatt(BACH,10)
do,yo=linie(bo,bo[:,2]);_,ho_=linie(bo,bo[:,3]);du,yu=linie(bu,bu[:,2]);_,hu_=linie(bu,bu[:,3])
oben=ZZ<-69.6;bd=np.where(oben,do,du);by=np.where(oben,yo,yu);bh=np.where(oben,ho_,hu_);am=bd-bh          # am = Abstand vom Ufer, im Wasser negativ
haus=[grundriss(a) for a in HAEUSER];hd=np.minimum.reduce(haus);wegd=np.minimum.reduce([linie(w['k'])-w['b'] for w in WG])
dorf=1-ss(0,16,recht(-48,66,-50,56));wild=ss(1.5,14,np.minimum(np.minimum(wegd,hd),am*1.4))*(1-dorf*.8)
wald=np.zeros((N,N))
for poly,_ in WALD:wald=np.maximum(wald,ss(4,-5,sdf(maske(poly))))
h+=wild*(fbm(30,4,40)*1.6+fbm(9,3,50)*.45)*(.55+wald*.9)+ss(0,10,am)*fbm(5,3,55)*.10*(1-dorf*.7)
h+=ss(70,128,np.maximum(X,-ZZ))*wild*fbm(30,3,60)*1.6                                                      # im Norden und Osten bewegter
# --- Plaetze eben ziehen
def platz(d,y,rand):
    global h;h=mix(h,y,1-ss(0,rand,d))
for w in WG:
    d,y=linie(w['k'],w['k'][:,2]);h=mix(h,y,1-ss(w['b']*.95,w['b']+(3.2 if w['art']==0 else 2.2),d))
for a,d in zip(HAEUSER,haus):
    if 'y' not in a:n=(-np.cos(np.radians(a['g'])),np.sin(np.radians(a['g'])));i=int(round((a['fz']+n[1]*.6+H)*4)),int(round((a['fx']+n[0]*.6+H)*4));a['y']=round(float(h[i]),2)
    platz(d,a['y'],5.)
platz(recht(UEBUNGSPLATZ[0],UEBUNGSPLATZ[1],UEBUNGSPLATZ[2],UEBUNGSPLATZ[3]),Y_UEB,8)
platz(np.hypot(X-GASOMETER[0],ZZ-GASOMETER[1])-GASOMETER[2]-1.2,12.6,5)
platz(np.hypot(X-WETTER['x'],ZZ-WETTER['z'])-WETTER['r'],WETTER['y'],9);platz(np.hypot(X-KOEHLEREI['x'],ZZ-KOEHLEREI['z'])+rausch(6,71)*1.2-KOEHLEREI['r'],KOEHLEREI['y'],15);platz(np.hypot(X-GRILL['x'],ZZ-GRILL['z'])-GRILL['r'],GRILL['y'],6)
platz(recht(*TERRASSE),Y_TERR,6);nord=recht(TERRASSE[0],TERRASSE[1],-52,-36);platz(nord,Y_TERR,5)
# Markt mit Stuetzmauern: im Norden die Terrasse, im Suedwesten faellt das Gelaende zum Bachtal ab
md=recht(*MARKT);h=np.where((ZZ>TERRASSE[3]+.35)|(X<TERRASSE[0]-.2)|(X>TERRASSE[1]+.2),mix(h,Y_MARKT,1-ss(0,3.5,md)),h)
sw=ss(.35,.9,np.maximum(MARKT[0]-X,ZZ-MARKT[3]))*ss(-19.5,-21.5,X)*(ZZ>11.3)*(ZZ<31);sued=ss(23.35,23.9,ZZ)*(X>-21)*(X<-4.6)*(ZZ<34)
tief=8.55+.35*ss(30,24,ZZ)*0-ss(-22,-34,X)*.5-ss(26,40,ZZ)*.3;h=mix(h,np.minimum(h,tief),np.maximum(sw*ss(-34,-26,X),sued*ss(33.6,31,ZZ)))
kante=(X>TERRASSE[0]-.6)&(X<TERRASSE[1]+.2)&(ZZ>TERRASSE[3]+.35)&(ZZ<-10);h=np.where(kante&(X>MARKT[0])&(X<27.4),mix(Y_MARKT+.3*ss(20,30,X),h,ss(25.2,27.4,X)),h)
for w in WG[1:3]:                               # Ostgasse und Auffahrt schneiden in den Rand der Terrasse ein (dort steht eine Stuetzmauer)
    d,y=linie(w['k'],w['k'][:,2]);h=np.where((X>24.9)&((ZZ>-17.2)|(X>27.7)),mix(h,y,1-ss(w['b']*.95,w['b']+2.4,d)),h)
h=np.where((X>24.4)&(X<=27.7)&(ZZ<=-17.2)&(ZZ>-26),Y_TERR,h)
T_=TREPPE;tr=(X>T_['x0']-.2)&(X<T_['x1']+.2)&(ZZ>T_['z0']-.4)&(ZZ<T_['z1']);h=np.where(tr,np.minimum(h,mix(Y_MARKT,Y_TERR,ss(0,1,(T_['z1']-ZZ)/(T_['z1']-T_['z0'])))-.55),h)
# --- Bach einschneiden: Bett, Ufer; auf der Dorfseite steht spaeter eine Mauer
bett=by-.12-.62*np.sqrt(np.clip(1-(bd/np.maximum(bh,1e-3))**2,0,1))-rausch(1.6,72)*.10;ufer=by-.12+np.clip(am,0,40)*(.46+.18*fbm(8,2,73))+ss(0,1.2,am)*.12
nahe=ss(16,7,am);h=np.where(am<0,bett,mix(h,np.minimum(h,ufer),nahe));h=np.where((am>0)&(am<30),np.maximum(h,by-.12+ss(.0,1.6,am)*.42-np.clip(am-2.5,0,60)*.21),h)
stau=recht(-70,-46,-71.2,-68.6);h=np.where((am<14)&(ZZ>-70.2)&(ZZ<-67.6)&(X>-68)&(X<-49),np.minimum(h,mix(22.4,13.2,ss(-70.0,-69.2,ZZ))),h)
# --- Steinbruch: ebener Grund, dahinter senkrechte Stufen
sb=sdf(maske(STEINBRUCH))+rausch(7,74)*.6;ein=ss(-1.,3.5,X-88+0*ZZ);offen=ss(6,-3,abs(ZZ+5)-6)*ss(97,88,X)           # Einfahrt im Westen offen lassen
sh=12.5+fbm(12,2,75)*.10+ss(-3.2,-.6,sb)*.5;stu=12.5+4.6*ss(-.2,.5,sb)+4.4*ss(3.4,4.2,sb+rausch(5,76)*.8)+4.4*ss(7.6,8.6,sb+rausch(6,77))+4.2*ss(12.5,13.6,sb)
h=np.where(sb<0,sh,np.where(sb<18,mix(mix(np.minimum(h,stu),stu,ss(100,108,X)*ss(16,10,sb)*(h>stu-2)),h,offen),h))
# --- Aschefeld: Wellen aus Asche, dazu erstarrte Lavazungen
af=sdf(maske(ASCHEFELD))+rausch(8,78)*1.6;ai=ss(2,-6,af);h+=ai*(rausch(9,79)*.55+np.abs(rausch(4.5,80))*-.35+.2)*ss(0,2.5,wegd)
zunge=np.zeros((N,N))
for q,br in (([(-34,-131),(-30,-118),(-33,-104),(-25,-95),(-27,-86)],3.4),([(34,-131),(30,-119),(33,-108),(27,-98),(30,-88),(25,-81)],3.0),([(6,-131),(3,-122),(7,-114)],3.2)):
    d=linie(glatt(q,8))+rausch(2.4,81)*.8;zunge=np.maximum(zunge,ss(br,br-1.1,d))
zunge*=ss(.6,2.,wegd);h+=zunge*(1.15+np.abs(rausch(1.9,82))*.9)
hz,hx=np.gradient(h,.25);stei=np.hypot(hx,hz);np.save(f'{Z}/ufer.npy',am.astype(np.float16))
# --- Bodenmischung (0 pflaster 1 wiese 2 asche 3 wald 4 fels 5 weg 6 kiesel 7 platten)
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160);b[1]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
leg(3,wald*ss(-.55,.1,n2+.35)*.96);leg(5,ss(.55,.9,n1+n2*.3)*.35*(1-wald)*(1-ai))
fels=ss(.72,1.05,stei+n1*.10)*ss(-1.,1.5,am);leg(4,fels);leg(4,zunge*.98)
leg(2,ai*(1-zunge)*(1-ss(.9,1.3,stei)*.7));leg(1,ai*(1-zunge)*ss(.15,.7,n2+n1*.35-.05)*.55)
leg(2,ss(1,-3,np.hypot(X-KOEHLEREI['x'],ZZ-KOEHLEREI['z'])-11+n1*2.5)*.55);leg(2,ss(2.2,.2,np.hypot(X-MEILER[0],ZZ-MEILER[1])-3.6+n3*.5)*.95)
leg(4,ss(.5,-.5,sb)*.55*ss(-.2,.5,n2+n3*.3));leg(5,ss(.5,-.8,sb)*ss(.1,-.45,n2+n3*.2)*.85);leg(1,ss(-1.5,-4,sb)*ss(.05,.6,n1+n2*.3)*.8)
wm=np.zeros((N,N));sm=np.zeros((N,N))
for w in WG:
    d=linie(w['k']);t=1-ss(w['b']*.80,w['b']*1.12+.15,d+rausch(1.2,120)*(.30 if w['art']==5 else .12))
    if w['art']==5:leg(5,t*.97);wm=np.maximum(wm,t)
    else:sm=np.maximum(sm,t)
hof=1-ss(0,3.0,hd+n1*.8+n3*.3);leg(5,hof*.72*(1-ss(0,3,recht(-60,90,-66,60))));leg(5,(1-ss(-.4,1.4,recht(*UEBUNGSPLATZ)+n1*.6))*.95);leg(5,(1-ss(-1.5,1.5,np.hypot(X-WETTER['x'],ZZ-WETTER['z'])-5+n1*1.6))*.9);leg(5,(1-ss(-1,2.5,np.hypot(X-GRILL['x'],ZZ-GRILL['z'])-4.6+n1*1.5))*.9)
leg(5,(1-ss(-.5,1.8,np.hypot(X-GASOMETER[0],ZZ-GASOMETER[1])-GASOMETER[2]-1.+n1*.8))*.9);leg(5,(1-ss(0,1.6,recht(56,85,-18.6,-12.6)+n1*.7))*.85)
leg(0,(1-ss(-.1,.5,md+n3*.25))*((ZZ>-17.4)));leg(0,sm);leg(0,(1-ss(-.2,.7,recht(7,24,51.4,57.5)+n3*.3)))                         # Markt, Strassen, Haltestelle
leg(7,(1-ss(-.1,.35,recht(*TERRASSE)))*(ZZ<TERRASSE[3]+.2));r_=np.hypot(X-SCHALE[0],ZZ-SCHALE[1]);leg(7,ss(3.1,2.95,r_)+ss(6.05,6.2,r_)*ss(7.5,7.35,r_));w_=np.arctan2(ZZ-SCHALE[1],X-SCHALE[0])
strahl_=(abs(((w_/(np.pi/4)+.5)%1)-.5)*np.pi/4*r_<.42)&(r_>7.4)&(md<-.3);leg(7,strahl_*1.)
leg(6,ss(.55,.05,am+n1*.35)*1.);leg(4,ss(.15,-.1,am)*ss(.25,.6,rausch(1.8,161)+.1)*.8)
b/=b.sum(0)
# --- warme Risse im Aschefeld (Dampf und Restwaerme): Zellgrenzen
q=np.random.default_rng(9);Pk=q.uniform([-46,-128],[42,-68],(120,2));D=np.full((2,N,N),1e9);WX,WZ=X+rausch(3,83)*1.3,ZZ+rausch(3,84)*1.3
for px,pz in Pk:
    d=np.hypot(WX-px,WZ-pz);D[1]=np.where(d<D[0],D[0],np.minimum(D[1],d));D[0]=np.minimum(D[0],d)
riss=ss(.34,.05,D[1]-D[0])*ss(-2,-7,af)*ss(-.15,.45,n2)*ss(.4,1.6,wegd)*(1-zunge)
# --- Gras: Wiese dicht; trockenes hohes Gras in den beiden Stoffmon-Gebieten
hoch=np.zeros((N,N))
for k in HOCHGRAS:
    for x,z,rr in HOCHGRAS[k]:hoch=np.maximum(hoch,ss(rr,rr-1.6,np.hypot(X-x,ZZ-z)+n1*1.4))
frei_=ss(.0,.7,hd)*ss(.1,1.1,am)*(1-sm)*(1-wm)*ss(-.1,.5,md)*ss(0,.8,recht(*UEBUNGSPLATZ))*ss(0,.8,np.hypot(X-KOEHLERHAUS['x'],ZZ-KOEHLERHAUS['z'])-4)*ss(-.2,1.,np.hypot(X-MEILER[0],ZZ-MEILER[1])-4.4)
gras=b[1]*(1-ss(.85,1.2,stei))*frei_;gras*=1-.75*wald;hafer=hoch*frei_*(1-zunge)*(1-ss(.9,1.3,stei));gras=np.maximum(gras*(1-hoch*.9),0)
lang=ss(-.2,.6,fbm(7,3,180))*(1-dorf*.75);lang=np.maximum(lang,hoch)
np.save(f'{Z}/h.npy',h.astype(np.float32));json.dump({a['n']:a['y'] for a in HAEUSER},open(f'{Z}/hausboden.json','w'))
h5=h[::2,::2];mn,mx=float(h5.min()),float(h5.max());np.round((h5-mn)/(mx-mn)*65535).astype(np.uint16).tofile(f'{Z}/hoehe.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([(k(riss)*255).clip(0,255).astype(np.uint8),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(lang)*255,k(hafer)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx,n=513,h=H),open(f'{Z}/hoehe.json','w'))
print('Hoehe',round(mn,2),round(mx,2),'steil max',round(float(stei.max()),1),'Hausboden',{a['n']:a['y'] for a in HAEUSER})
# --- Fernes Land: grobes Netz bis 1700 m, dazwischen ein feiner Randstreifen (8 m) genau an der Kartengrenze; der Glutberg als eigenes, feineres Netz darin. Nichts davon liegt ueber der Karte, sonst ragt es dort durch den Boden
def welle(x,z,w,k,n=14):                         # Summe weniger Sinuswellen als ruhiges Rauschen fuer beliebige Punkte
    q=np.random.default_rng(k);s=0
    for i in range(n):a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);s=s+np.sin((np.cos(a)*x+np.sin(a)*z)*f+q.random()*6.283)/(.6+f*w/6.283)
    return s/3.2
def kamm(x,z,w,k,n=3):                           # Gratrauschen: scharfe Bergruecken
    s=0;a=1.;g_=0
    for i in range(n):v=1.12-np.sqrt(welle(x,z,w/2**i,k+i,9)**2*2.+.015);s=s+np.clip(v,0,1)**1.5*a;g_+=a;a*=.42
    return s/g_
V_=GLUTBERG;RB,HB,KR=V_['r'],V_['h'],V_['krater']
def talrichtung(x,z):w=np.arctan2(z,x);return np.maximum(0,np.cos(w-np.radians(138)))**2.2        # 1 = Richtung Abendsonne (Suedwest): dort bleibt das Tal offen
def land(x,z):
    r=np.hypot(x,z);t=talrichtung(x,z);berg=ss(150,900,r)*(135*kamm(x,z,760,21)+22*welle(x,z,300,31))*(1-.93*t)*(1+.5*ss(0,-900,z))
    hang=ss(120,420,r)*(26+14*welle(x,z,240,8))*(1-.9*t);sued=ss(40,400,z)*(1-ss(300,900,r))*14
    bachtal=linie_fern(x,z);y=9+20*ss(0,-150,z)*ss(460,180,r)+berg+hang-sued*(1-t)+welle(x,z,110,9)*4*ss(130,260,r)*(1-.6*t);y=y-t*ss(128,500,r)*7
    return mix(y,y-8,bachtal)
def linie_fern(x,z):d=np.abs((x+134)*.72+(z-120)*.69);return ss(60,14,d)*(x<-120)*(z>100)
def vulkan(x,z):                                 # Hoehe des Glutbergs ueber dem Land, dazu Masken: Lavagestein, Glut
    dx,dz=x-V_['x'],z-V_['z'];r=np.hypot(dx,dz);w=np.arctan2(dz,dx);t=np.clip(1-r/RB,0,1);spalt=np.exp(-((np.angle(np.exp(1j*(w-1.27))))/.42)**2)          # Scharte im Kraterrand, dem Dorf zugewandt
    rippe=lambda f,p:np.abs(np.sin(w*f+p+.6*np.sin(r*.012+p)+.35*np.sin(w*3+p)))
    k=HB*t**1.72;gr=(rippe(9,.4)*.55+rippe(17,1.7)*.3+rippe(31,.9)*.15);k=k-(1-gr)*26*ss(RB*.98,RB*.45,r)*ss(KR*1.05,KR*2.2,r)-(1-rippe(47,2.2))*5*ss(RB*.9,RB*.3,r)*ss(KR,KR*1.5,r)
    rand=HB*(1-KR/RB)**1.72*(1+.022*np.sin(w*2+1)+.012*np.sin(w*5+2)+.007*np.sin(w*11));rand=rand-spalt*40
    innen=rand-62*(1-(np.clip(r/KR,0,1))**2.2);k=np.where(r<KR,innen,np.minimum(k,rand-(r-KR)*.10))
    s1=np.zeros_like(r)
    for w0,am_,br in ((1.27,.05,26),(1.02,.10,17),(1.62,.09,15),(.55,.12,14),(2.25,.1,16)):       # erstarrte Lavastroeme vom Kraterrand hinab
        d=np.abs(np.angle(np.exp(1j*(w-w0-am_*np.sin(r*.013+w0*5)-.03*np.sin(r*.04)))))*r;s1=np.maximum(s1,ss(br*(1+.5*ss(300,560,r)),br*.45,d)*ss(KR*.9,KR*1.5,r)*ss(RB*(.72+.2*np.sin(w0*9)),RB*(.62+.2*np.sin(w0*9)),r))
    k=k+s1*7;fels_=np.clip(ss(RB*.70,RB*.44,r+40*np.sin(w*5+1)+22*np.sin(w*11))+s1,0,1);glut=ss(KR*2.1,KR*.9,r+s1*-26)*ss(KR*.25,KR*.8,r)*(.35+.65*spalt)+s1*spalt*ss(KR*2.9,KR*1.1,r)
    return k*(r<RB),fels_,np.clip(glut,0,1)
RA=H+8.;R=np.concatenate([-np.geomspace(1700,RA,46),np.linspace(-RA,RA,55)[1:-1],np.geomspace(RA,1700,46)]);FX,FZ=np.meshgrid(R,R)
# Hoehe am naechsten Punkt der Karte, nach aussen zunehmend geglaettet: sonst ziehen sich Steinbruchstufen und Bachbett als Rippen weit ins Land
hg=h.copy();hg[0,:-1],hg[:-1,-1],hg[-1,:0:-1],hg[:0:-1,0]=np.split(gaussian_filter1d(np.r_[h[0,:-1],h[:-1,-1],h[-1,:0:-1],h[:0:-1,0]],40,mode='wrap'),4)
def grenze(x,z):i=np.clip(((z+H)*4).round().astype(int),0,N-1),np.clip(((x+H)*4).round().astype(int),0,N-1);return mix(h[i],hg[i],ss(2,34,np.maximum(np.abs(x),np.abs(z))-H))
def rinne(x,z,y):                                # Bachbett hinter der Karte: Sohle 0,7 m unter dem Wasser, flache Ufer; am fernen Ende schliesst sich das Ufer. Liefert Hoehe und Maske Bett
    m=np.zeros(np.shape(x));a=np.maximum(np.abs(x),np.abs(z))-H
    for p,fern_ in ((glatt(BACH_FERN['oben']+BACH_OBEN[:2]),0),(glatt(BACH[-2:]+BACH_FERN['unten']),-1)):
        d=np.full(np.shape(x),1e4);q,b,e=(np.zeros(np.shape(x)) for _ in range(3))
        for A,B_ in zip(p,p[1:]):
            vx,vz=B_[0]-A[0],B_[1]-A[1];t=np.clip(((x-A[0])*vx+(z-A[1])*vz)/(vx*vx+vz*vz),0,1);kx,kz=A[0]+t*vx,A[1]+t*vz;k_=np.hypot(x-kx,z-kz);n=k_<d
            d,q,b,e=(np.where(n,u,v) for u,v in ((k_,d),(mix(A[2],B_[2],t),q),(mix(A[3],B_[3],t),b),(np.hypot(kx-p[fern_][0],kz-p[fern_][1]),e)))
        w=ss(0,5,a);y=mix(y,q-.7+np.minimum(np.maximum(d-.6*b,0)*.34,2.9)+ss(16,2,e)*2.4,ss(b+30,b+7,d)*w);m=np.maximum(m,ss(b+2.6,b+.6,d)*w)
    return y,m
def ganz(x,z,r0,a):l=land(x,z);v,f_,gl=vulkan(x,z);y=l*(1-ss(0,.5,v/HB)*.8)+v;return np.where(a<=0,r0,mix(r0,y,ss(0,170,a))),f_,gl
def grund_fern(x,z):y,f_,gl=ganz(x,z,grenze(x,z),np.maximum(np.abs(x),np.abs(z))-H);y,m=rinne(x,z,y);return y,np.maximum(f_,m*.6),np.where(m>0,-m,gl)       # Hoehe, Fels, Glut (negativ: Kiesbett des Baches; dort wachsen wegen des Felses auch keine Baeume)
fh,ff,fg=grund_fern(FX,FZ);dv=np.hypot(FX-V_['x'],FZ-V_['z']);fh=np.where(dv<RB*.80,fh-30,fh)           # unter dem feinen Bergnetz etwas tiefer
nr_=lambda v:int(np.abs(R-v).argmin());FEIN=[(nr_(-262),nr_(-RA),nr_(-155),nr_(-45)),(nr_(90),nr_(290),nr_(-290),nr_(-RA))]                       # Zeilen und Spalten rund um den Bach: dort dreimal so fein
Fi=[];n_=len(R)
for i in range(n_-1):
    for j in range(n_-1):
        if max(abs(R[j]),abs(R[j+1]),abs(R[i]),abs(R[i+1]))<=RA+.01:continue
        if dv[i:i+2,j:j+2].max()<RB*.72:continue
        if any(a[0]<=i<a[1] and a[2]<=j<a[3] for a in FEIN):continue
        a,b_,c_,d_=i*n_+j,i*n_+j+1,(i+1)*n_+j,(i+1)*n_+j+1;Fi+=[a,c_,b_,b_,c_,d_]
u=np.unique(Fi);um=np.full(n_*n_,-1);um[u]=np.arange(len(u));V=np.stack([FX.ravel(),fh.ravel(),FZ.ravel(),ff.ravel(),fg.ravel()],1)[u];Fi=um[np.array(Fi)]
nw,nr=220,64;rr=np.concatenate([[0,KR*.35,KR*.62,KR*.82,KR*.94],np.geomspace(KR,RB*.985,nr-5)]);wi=np.linspace(0,2*np.pi,nw,endpoint=False);RR,WW=np.meshgrid(rr,wi,indexing='ij');BX,BZ=V_['x']+RR*np.cos(WW),V_['z']+RR*np.sin(WW)
by_,bf,bg=ganz(BX,BZ,np.zeros_like(BX),np.full_like(BX,1e3));aus2=np.maximum(np.abs(BX),np.abs(BZ))-H;by_=np.where(aus2<170,ganz(BX,BZ,h[np.clip(((BZ+H)*4).round().astype(int),0,N-1),np.clip(((BX+H)*4).round().astype(int),0,N-1)],aus2)[0],by_)
for i0,i1,j0,j1 in FEIN:
    a=np.arange((i1-i0)*3+1)/3;b_=np.arange((j1-j0)*3+1)/3;zf,xf=np.interp(a,np.arange(i1-i0+1),R[i0:i1+1]),np.interp(b_,np.arange(j1-j0+1),R[j0:j1+1]);QX,QZ=np.meshgrid(xf,zf);QY,qf,qg=grund_fern(QX,QZ)
    for S_,g_ in ((QY,fh),(qf,ff),(qg,fg)):S_[0],S_[-1],S_[:,0],S_[:,-1]=np.interp(xf,R,g_[i0]),np.interp(xf,R,g_[i1]),np.interp(zf,R,g_[:,j0]),np.interp(zf,R,g_[:,j1])     # aussen genau auf den Kanten des groben Netzes
    o,nb=len(V),len(xf);V=np.vstack([V,np.stack([QX.ravel(),QY.ravel(),QZ.ravel(),qf.ravel(),qg.ravel()],1)]);a=(o+np.arange(len(zf)-1)[:,None]*nb+np.arange(nb-1)).ravel();Fi=np.r_[Fi,np.stack([a,a+nb,a+1,a+1,a+nb,a+nb+1],1).ravel()]
o=len(V);V=np.vstack([V,np.stack([BX.ravel(),by_.ravel()+ .5,BZ.ravel(),bf.ravel(),bg.ravel()],1)]);I2=[]
for i in range(nr-1):
    for j in range(nw):a,b_,c_,d_=o+i*nw+j,o+i*nw+(j+1)%nw,o+(i+1)*nw+j,o+(i+1)*nw+(j+1)%nw;I2+=[a,b_,c_,b_,d_,c_]
F=np.concatenate([Fi,I2]);assert len(V)<65536;V.astype(np.float32).tofile(f'{Z}/fern_v.bin');F.astype(np.uint16).tofile(f'{Z}/fern_i.bin');np.save(f'{Z}/fern_v.npy',V);np.save(f'{Z}/fern_i.npy',F);print('fern',len(V),len(F)//3,'Glutberg',round(float(V[o:,1].max())))
assert np.maximum(np.abs(V[o:,0]),np.abs(V[o:,2])).min()>RA,'Glutberg ueber der Karte'
# Randstreifen: setzt den feinen Boden 8 m weit fort (je Meter ein Querschnitt), aussen genau auf den Kanten des groben Netzes. An der Grenze haengt eine Schuerze herunter, damit kein Spalt offen bleibt
q=np.arange(-H,H);rx=np.r_[q,q*0+H,-q,q*0-H];rz=np.r_[q*0-H,q,q*0+H,-q];n_=len(rx);w=np.array([H,H+1.5,H+4,RA])[:,None]/H;QX,QZ=w*rx,w*rz;QY=grund_fern(QX,QZ)[0];i0,i1=np.abs(R+RA).argmin(),np.abs(R-RA).argmin()
ax=np.where(np.abs(rz)>=np.abs(rx),np.where(rz<0,np.interp(QX[3],R,fh[i0]),np.interp(QX[3],R,fh[i1])),np.where(rx<0,np.interp(QZ[3],R,fh[:,i0]),np.interp(QZ[3],R,fh[:,i1])));nah_=QY[0].copy();P_=np.vstack([QY,ax]);lo,hi=minimum_filter1d(P_.min(0),7,mode='wrap')-.2,maximum_filter1d(P_.max(0),7,mode='wrap')+.2;QY+=(ax-QY[3])*((w*H-H)/8)**2;print('Spitzen im Streifen gekappt:',((QY<lo)|(QY>hi)).sum(),'groesste %.2f m'%max((lo-QY).max(),(QY-hi).max(),0));QY=np.clip(QY,lo,hi)       # nie hoeher oder tiefer als die Nachbarschaft, sonst stehen an Klippen Spitzen
QX=np.vstack([rx,rx,QX]);QZ=np.vstack([rz,rz,QZ]);QY=np.vstack([nah_-.01,nah_-1.5,QY]);K=[]
for i in range(n_):
    j=(i+1)%n_
    for r_ in (0,2,3,4):
        a,b_,c_,d_=r_*n_+i,r_*n_+j,(r_+1)*n_+i,(r_+1)*n_+j
        K+=[a,c_,b_,b_,c_,d_] if r_==0 else [a,b_,c_,b_,d_,c_]
np.stack([QX.ravel(),QY.ravel(),QZ.ravel()],1).astype(np.float32).tofile(f'{Z}/rand_v.bin');np.array(K).astype(np.uint16).tofile(f'{Z}/rand_i.bin');print('Randstreifen',QX.size,len(K)//3)
# --- Vorschau: Relief mit Farben
F_=np.array([[.45,.43,.42],[.24,.36,.12],[.24,.22,.21],[.16,.22,.09],[.20,.20,.22],[.46,.38,.28],[.5,.47,.43],[.62,.56,.52]]);c=np.einsum('khw,kc->hwc',b,F_);c=c*(1-hafer[...,None]*.5)+hafer[...,None]*np.array([.7,.6,.25])*.5;c=np.where(riss[...,None]>.4,np.array([1.,.35,.1]),c)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([-.55,.70,.46]),0,1)*1.0+.25;c=c*l[...,None]*1.35
c=np.where((am<0)[...,None],np.array([.16,.34,.42]),c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for lv in np.arange(4,50,2):
    m=((h[:-1,:-1]<lv)!=(h[1:,:-1]<lv))|((h[:-1,:-1]<lv)!=(h[:-1,1:]<lv));im[:-1,:-1][m]=(im[:-1,:-1][m]*.72).astype(np.uint8)
for a in HAEUSER:
    cc,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=np.array([-cc,s]);q=np.array([s,cc]);f=np.array([a['fx'],a['fz']]);e=[f+q*a['b']/2,f-q*a['b']/2,f-q*a['b']/2-n*a['t'],f+q*a['b']/2-n*a['t']];cv2.fillPoly(im,[np.array([px(*v) for v in e])],(50,50,170));cv2.line(im,px(*e[0]),px(*e[1]),(120,220,255),2);cv2.putText(im,a['n'][:9],px(f[0]-n[0]*a['t']/2-5,f[1]-n[1]*a['t']/2),0,.36,(255,255,255),1)
cv2.rectangle(im,px(TURM['x0'],TURM['z0']),px(TURM['x1'],TURM['z1']),(30,30,220),-1);cv2.rectangle(im,px(-TOR['b']/2,TOR['z0']),px(TOR['b']/2,TOR['z1']),(90,60,130),-1);cv2.circle(im,px(*SCHALE),8,(0,140,255),-1)
for x,z,t in ((WETTER['x'],WETTER['z'],'Wetter'),(KOEHLEREI['x'],KOEHLEREI['z'],'Koehlerei'),(GRILL['x'],GRILL['z'],'Grill'),(BUS['x'],BUS['z'],'Bus'),(104,-5,'Steinbruch'),(-4,-100,'Aschefeld')):cv2.putText(im,t,px(x-6,z),0,.45,(80,255,255),1)
cv2.imwrite('vor/_karte.png',im)
