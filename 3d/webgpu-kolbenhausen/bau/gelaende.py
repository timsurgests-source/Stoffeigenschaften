# Gelaende von Kolbenhausen: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Gras und Blumen, Randstreifen zum fernen Land (fern.py); dazu Vorschau vor/_karte.png
import numpy as np,cv2,json,os,sys,re
from scipy.ndimage import gaussian_filter as weich,distance_transform_edt as edt
from scipy.interpolate import RBFInterpolator
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *;from landform import *
Z=os.environ.get('ZIEL','welt_roh');os.makedirs(Z,exist_ok=True);os.makedirs('vor',exist_ok=True)
H=128.;N=1025                                   # rechnen auf 0,25 m
g=np.linspace(-H,H,N);X,ZZ=np.meshgrid(g,g)     # Zeile = z, Spalte = x
def rausch(s,seed):                             # glattes Rauschen, Wellenlaenge ~ s Meter, Werte ~ -1..1 (grobe Wellen auf grobem Gitter gerechnet)
    k=max(1,int(s/2.2));n=N//k+3 if k>1 else N;f=weich(np.random.default_rng(seed).standard_normal((n,n)),s*2/k,mode='wrap').astype(np.float32)
    if k>1:q=np.arange(N,dtype=np.float32)/k+.5;f=cv2.remap(f,*np.meshgrid(q,q),cv2.INTER_CUBIC)
    return f/f.std()*.5
def fbm(s,n=4,seed=1):return sum(rausch(s/2**i,seed+i)*.5**i for i in range(n))
def maske(poly):
    m=np.zeros((N,N),np.uint8);p=np.array([[(x+H)*4,(z+H)*4] for x,z in poly],np.float32);cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],1,shift=4);return m.astype(bool)
def sdf(m):return (edt(~m)-edt(m))*.25          # Abstand in m, innen negativ
R_=34.                                          # weiter als das wird kein Abstand gebraucht
def linie(p,q=None,seite=False):                # Abstand zur Mittellinie; q: Werte je Punkt -> dort gueltiger Wert entlang der Linie; seite: vorzeichenbehafteter Querabstand dazu
    d=np.full((N,N),1e3);w=np.zeros((N,N));v_=np.zeros((N,N));fz=lambda v:int(np.clip((v+H)*4,0,N))
    for i in range(len(p)-1):
        (ax,az),(bx,bz)=p[i][:2],p[i+1][:2];vx,vz=bx-ax,bz-az;f=np.s_[fz(min(az,bz)-R_):fz(max(az,bz)+R_)+1,fz(min(ax,bx)-R_):fz(max(ax,bx)+R_)+1];x,z=X[f],ZZ[f]      # nur in der Naehe rechnen
        if not x.size:continue
        t=np.clip(((x-ax)*vx+(z-az)*vz)/(vx*vx+vz*vz),0,1);e=np.hypot(x-ax-t*vx,z-az-t*vz);n=e<d[f];d[f]=np.where(n,e,d[f])
        if q is not None:w[f]=np.where(n,mix(q[i],q[i+1],t),w[f])
        if seite:v_[f]=np.where(n,((x-ax)*vz-(z-az)*vx)/np.hypot(vx,vz),v_[f])
    return (d,w,v_) if seite else d if q is None else (d,w)
def recht(a,b,c,d):
    u=np.maximum(a-X,X-b);v=np.maximum(c-ZZ,ZZ-d);return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
def ellipse(x,z,a,b):return (np.hypot((X-x)/a,(ZZ-z)/b)-1)*min(a,b)
def grundriss(a):                               # Abstand zum (gedrehten) Grundriss eines Hauses
    c,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=(-c,s);q=(s,c);u=(X-a['fx'])*q[0]+(ZZ-a['fz'])*q[1];w=-((X-a['fx'])*n[0]+(ZZ-a['fz'])*n[1])
    du=abs(u)-a['b']/2;dw=np.maximum(-w,w-a['t']);return np.hypot(np.maximum(du,0),np.maximum(dw,0))+np.minimum(np.maximum(du,dw),0)
# --- Grundform im Dorf: weiche Flaeche durch Stuetzpunkte (freie Landschaft + Wege + Plaetze), gespeichert als Abweichung von der grossen Form; am Kartenrand ist sie null
FREI=[(-62,-92,25),(-80,-96,25.3),(-45,-92,25.1),(-62,-106,25.8),(-62,-80,24.95),(-90,-94,26.2),(-34,-96,25.6),(-50,-104,25.6),(-100,-72,22.6),(-112,-92,26.4),(-96,-50,15.4),(-112,-46,14.6),(-120,-62,18.6),(-66,-44,14.6),(-90,-44,13.2),(-88,-58,17.8),(-65,-56,18.6),(-88,-72,22.),(-63,-71,23.2),
 (-30,-62,18.3),(-33,-76,21.4),(-26,-92,23.4),(-20,-77,20.2),(-8,-82,20.4),(-10,-97,23.6),(5,-74,18.2),(-34,-46,15.2),(-44,-42,15.),(-40,-64,20.4),(-30,-54,17.6),(13.5,-54,15.2),(10,-68,16.8),(10.5,-41,13.),(-28,-42,14.4),
 (18,-84,17),(10,-90,17),(30,-90,17),(20,-99,17),(20,-114,29),(4,-110,26.6),(37,-110,26.4),(-6,-106,25.2),(48,-103,22.4),(48,-92,20.2),(48,-80,17.6),(40,-70,15.2),(36,-56,13.3),(44,-58,13.4),(30,-70,16.2),
 (78,-72,15.3),(60,-71,14.8),(70,-84,16.4),(90,-70,15.7),(86,-94,17.4),(108,-78,16.8),(114,-94,18.6),(100,-60,15.2),(84,-56,13.9),(64,-92,18.4),(76,-102,19.8),(92,-106,19.6),(118,-70,17.2),(118,-46,15.4),(100,-42,13.8),(80,-38,12.6),(60,-40,12.),(44,-30,11.2),(34,-24,10.7),(118,-112,20.8),
 (104,2,18.3),(112,2,18.9),(112,16,18.6),(111,-14,18.3),(80,-31,12.2),(98,-30,14.4),(118,-27,16.8),(66,-28,11.2),(80,34,11.4),(96,33,12.6),(60,36,9.8),(112,30,15.2),(54,-16,10.4),(54,18,10.2),
 (0,0,10),(-20,-18,10),(20,18,10),(20,-16,10),(-20,18,10),(-35,-12,9.9),(-36,18,9.3),(-35,30,9.3),(-47,31,8.6),(-45,52,8.7),(-47,-14,9.),(-52,-28,10.4),(-41,-24,11.3),(-29,-27,11.9),(-19,-27,12.),(0,-34,12.4),(24,-34,11.5),
 (-11,30,9.8),(12,29,9.85),(21,36,9.7),(32,36,9.6),(-15,41,9.6),(17,55,9.3),(-20,67,9.),(25,62,9.25),(40,50,9.45),(52,44,9.7),(80,46,10.3),(34,20,9.95),(46,24,9.95),
 (-60,61,8.5),(-90,66,8.5),(-112,66,9.),(-122,76,9.1),(0,88,8.7),(-38,102,8.25),(-60,105,7.9),(-20,111,7.5),(12,105,8.2),(31,109,7.8),(56,98,8.7),(80,104,8.3),(104,96,8.5),(102,111,7.5),(-90,101,7.8),(-112,111,7.3),
 (-50,16,8.3),(-52,-10,8.6),(-53,38,8.4),(-64,57,8.4),(-100,57,8.5),(-122,35,10.4),(-122,-13,10.8),(-112,-35,10.4),(-121,-30,12.2),(-124,8,12.7)]
def punkt(x,z):return land(Feld(np.array([x],float),np.array([z],float)))[0][0]
WG=[dict(w,k=np.array(linienzug(w,10),float)) for w in WEGE];nr={w['n']:i for i,w in enumerate(WG)}
ST=[(x,z,y) for x,z,y in FREI]+[p for w in WG for p in w['p'] if w['n'] not in ('hain','hainrund') and max(abs(p[0]),abs(p[1]))<116]
P=np.array(ST,float);_,i=np.unique(np.round(P[:,:2]),axis=0,return_index=True);P=P[i];C_=P[:,2]-land(Feld(P[:,0],P[:,1]))[0]
ra=np.arange(-128,129,16.);ra=np.array([(a,b) for a in ra for b in (-128,128)]+[(b,a) for a in ra[1:-1] for b in (-128,128)],float)
gg=np.linspace(-H,H,129);GX,GZ=np.meshgrid(gg,gg);r=RBFInterpolator(np.vstack([P[:,:2],ra]),np.r_[C_,np.zeros(len(ra))],kernel='thin_plate_spline',smoothing=2.)(np.stack([GX.ravel(),GZ.ravel()],1)).reshape(129,129)
innen=ss(127.5,110,np.maximum(abs(X),abs(ZZ)))    # 0 am Rand: dort gilt nur, was auch das ferne Land kennt
fn=Feld(g,g,True);gross,mass=land(fn);h=gross+weich(cv2.remap(r.astype(np.float32),((X+H)/2).astype(np.float32),((ZZ+H)/2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float64),4)*innen
# --- Abstaende zu allem Gebauten
haus=[grundriss(a) for a in HAEUSER];hd=np.minimum.reduce(haus);WD=[linie(w['k'],w['k'][:,2],True) for w in WG];wegd=np.minimum.reduce([d[0]-w['b'] for w,d in zip(WG,WD)])
platzd=recht(*DORFPLATZ);ar=np.hypot(X-ARENA['x'],ZZ-ARENA['z']);aw=np.degrees(np.arctan2(-(ZZ-ARENA['z']),X-ARENA['x']));dn=np.abs((aw-90+180)%360-180);mined=sdf(maske(MINE_BODEN));gart=recht(*GARTEN);haltd=recht(8.,30.,70.,78.4)
teich=ellipse(*LAVA['teich'][:4]);sl=np.array(kurve(LAVA['strom'],8));sd,sy=linie(sl,sl[:,2]);_,sb=linie(sl,sl[:,3]);sd-=sb                                    # Lavastrom
bo,bu=np.array(kurve(BACH_OBEN,10)),np.array(kurve(BACH,10));do,yo=linie(bo,bo[:,2]);_,ho_=linie(bo,bo[:,3]);du,yu=linie(bu,bu[:,2]);_,hu_=linie(bu,bu[:,3]);ob_=ZZ<FALLKANTE+.4;bd=np.where(ob_,do-ho_,du-hu_);by=np.where(ob_,yo,yu);bb=np.where(ob_,ho_,hu_)      # Bach: Abstand vom Ufer, Wasserspiegel, halbe Breite
ruh=ss(1.,5.,np.minimum(recht(-64,-55,1.5,8.5),recht(-130,-106,-8,24)));am=ellipse(*SEE)+ruh*(rausch(13,60)*1.5+rausch(5,61)*.55+rausch(2.,62)*.16)           # Abstand vom Seeufer, im Wasser negativ
frei=np.minimum.reduce([wegd,hd,platzd,ar-21.5,mined,gart,haltd,teich-3,sd-2])
wald=np.zeros((N,N))
for poly,_,_ in WALD:wald=np.maximum(wald,ss(3.,-4.,sdf(maske(poly))+rausch(9,63)*1.6))
dorf=1-ss(0,18,np.minimum(recht(-40,54,-20,72),platzd));wild=ss(1.5,14,np.minimum(np.minimum(frei,am*1.4),bd*1.6))*(1-dorf*.75);snw=ss(-22,-40,X+rausch(22,64)*7)*ss(-44,-62,ZZ+rausch(16,65)*5)        # snw: Gegend des Schneefelds
h+=wild*innen*(fbm(30,4,40)*1.25+fbm(9,3,50)*.34)*(.65+wald*.7)
# --- Bach: Tal, Bett und die Felskante des Wasserfalls
wal_=1+.25*rausch(5,66)
def tal(d,y,steil,bis):                         # Boeschung ab dem Ufer, nach aussen weich in den Hang
    global h;u=y+.10+np.clip(d,0,60)*steil*wal_;h=np.where(d<bis,np.minimum(h,mix(u,h,ss(bis*.45,bis,d))),h)
tal(do-ho_+np.clip(ZZ-FALLKANTE,0,99)*3,yo,.52,16);tal(du-hu_,yu+np.clip(FALLKANTE+rausch(3,75)*.5+rausch(1.2,76)*.2-ZZ,0,99)*9.,np.interp(ZZ[:,0],[-70,-60,-46,-30],[1.9,1.25,.62,.34])[:,None],26)
h=np.where((bd<13)&(bd>=0),np.maximum(h,mix(by+.12+np.clip(bd,0,2)*.10,np.minimum(h,by+.3),ss(2.5,13,bd))),h);h=np.where(bd<0,by-.10-.55*np.sqrt(np.clip(1-((bd+bb)/np.maximum(bb,.1))**2,0,1))-rausch(1.5,67)*.09,h)
# --- See
tief=Y_SEE-.10-np.clip(-am*.25,0,3.3)+rausch(5,68)*.18*ss(0,-3,am);h=np.where((am>0)&(am<16)&(bd>0),np.minimum(h,Y_SEE+.10+am*.13+ss(3,16,am)*3.5),h);h=np.where((am>0)&(am<7),np.maximum(h,Y_SEE+.06+np.clip(am,0,3)*.09),h);h=np.where(am<=0,np.where(bd<0,np.minimum(tief,h),tief),h)
# --- Plaetze eben ziehen, Wege hineinlegen
def platz(d,y,rand):
    global h;h=mix(h,y,1-ss(0,rand,d))
def weg_rein(i,rand):
    global h;d,y,_=WD[i];b_=WG[i]['b'];h=mix(h,y,1-ss(b_*.95,b_+rand,d))
for i,w in enumerate(WG):
    if w['art']<5 and not w.get('st'):weg_rein(i,4.)
for a,d in zip(HAEUSER,haus):platz(d,a['y'],4.5)
platz(platzd,Y_PLATZ,3.5);platz(haltd,9.,4.);platz(gart,9.45,4.);platz(recht(1.5,20.5,-33.4,-17),Y_PLATZ,3.)
# Arena: ebene Buehne, darunter liegt der Hang unter den Raengen, im Sueden offen
sek=ss(114,109,dn);unter=ARENA['y']+np.clip(ar-10.9,0,99)*.50-.55;h=mix(h,np.maximum(h,17.1),ss(25.5,21.5,ar)*sek);h=np.where(ar<21.5,mix(mix(ARENA['y'],h,ss(13,23,ar)),np.where(ar<11.2,ARENA['y'],unter),sek),h);platz(np.maximum(ar-11.2,-1),ARENA['y'],.3);platz(recht(-15.,-1.,-46.,-34.6),ARENA['y'],3.)
# Mine: ebener Platz, im Norden eine Felswand
mn_=mined+ss(-101,-104,ZZ)*ss(2.6,5.,np.abs(X-21.))*(rausch(6,69)*.8+rausch(2.2,70)*.28);breit=np.interp(ZZ[:,0],[-103.,-96.,-84.],[1.5,3.2,8.])[:,None];h=mix(h,STOLLEN['y']+rausch(7,71)*.05,1-ss(0,breit,mn_))
# Vulkanfeld: Teich und Strom liegen in Waellen aus erstarrter Lava
wall=.42+.22*rausch(3.,72);ty=LAVA['teich'][4];n_=teich+rausch(6,73)*.35;h=np.where(n_<7,mix(ty+.62+wall*.6,h,ss(1.5,7,n_)),h);h=np.where(n_<1.1,mix(ty-.9,ty+.62+wall*.6,ss(-.25,1.1,n_)),h)
k_=ss(9,1.2,sd)*(sd<9);h=np.where((sd<9)&(n_>-.5),mix(h,np.clip(h,sy+.30+wall*.7-np.clip(sd-1.2,0,99)*.5,sy+.55+wall*.8+np.clip(sd-.9,0,99)*.62),k_),h);h=np.where((sd<.9)&(n_>-.3),mix(sy-.8,np.minimum(h,sy+.55+wall*.8),ss(-.2,.9,sd)),h)
# Zitronenhain: fuenf Mauern, dahinter je eine ebene Terrasse
mx_=[np.array([mauer_x(i,z) for z in g])[:,None] for i in range(5)];wz=ss(-27,-21,ZZ)*ss(33,27,ZZ);tr=STUFEN[0]+sum((STUFEN[i+1]-STUFEN[i])*ss(mx_[i]-.15,mx_[i]+.45,X) for i in range(5))+rausch(6,74)*.05;tw=wz*ss(mx_[0]-5,mx_[0]-.5,X)*ss(117,106,X);h=mix(h,tr,tw)
# Kalkterrassen: Treppe aus Becken, dazwischen der Weg
u=KALK['x0']-X;ky=np.interp(u,[-3,0,.5,2.,3.3,4.4,4.7,7.,7.3,9.4,11.6,14.4,18.],[6.2,6.9,7.1,7.6,8.3,9.0,9.58,9.58,9.7,10.5,11.3,12.1,13.])-.30*ss(.2,.8,u)*(1-ss(3.9,4.5,u)*ss(7.4,6.9,u));kalk=ss(KALK['b']+4,KALK['b']-1,np.abs(ZZ-KALK['z']))*ss(-2.5,-.5,u)*ss(20,14,u);h=np.where(am>-3,mix(h,ky,kalk),h)
for i,w in enumerate(WG):
    if w['art']<5 and not w.get('st'):weg_rein(i,1.2)
    elif not w.get('st'):weg_rein(i,1.0)
# Treppen: unter den Stufen liegt der Boden etwas tiefer, neben ihnen laeuft er weich aus
for i,w in enumerate(WG):
    if w.get('st'):
        d,y,_=WD[i];q=w['k'];st_=linie(q,np.r_[np.abs(np.diff(q[:,2])/np.maximum(np.hypot(*np.diff(q[:,:2],axis=0).T),1e-6)),0])[1]>.2;h=mix(h,np.where(st_,y-.20,y),1-ss(w['b']*.97,w['b']+(1.6 if w['art']==0 else .5),d))
platz(platzd+.3,Y_PLATZ,.8);h=np.where(am<=-.2,np.minimum(h,tief),h)
# --- Stollen: gezeichnet wird aussen der Berg (bild), begangen wird der Gang mit der Kammer (h). loch = Oeffnung am Mundloch, dort fehlt das Bodennetz
bild=h.copy();S=STOLLEN;MUND=S['mund'];l=stollenlinie();gd=linie(l);kx,kz,ka,kb,kh=S['kammer'];kr=np.hypot((X-kx)/ka,(ZZ-kz)/kb)*(1+.07*np.sin(3*np.arctan2(ZZ-kz,X-kx)+.6));gang=(gd<S['b']+.3)&(ZZ<MUND+.1)&(ZZ>S['p'][-1][1]-2.)
innen_=gang|(kr<1.02);h=np.where(innen_,S['y']+np.where(gang,0,rausch(2,75)*.03),h);vor_=(gd<3.2)&(ZZ>=MUND-.2)&(ZZ<MUND+3.);h=np.where(vor_,S['y'],h);bild=np.where(vor_,S['y'],bild)
um=(gd<S['b']+.9)&(ZZ<MUND-.2)&(ZZ>MUND-4.4);bild=np.where(um,np.maximum(np.minimum(bild,S['y']+S['hoch']+.5),S['y']),bild);gb=(gd<S['b']+.45)&(ZZ<MUND-.05)&(ZZ>MUND-4.4);loch=(cv2.dilate((gb&(bild<S['y']+S['hoch']+.4)).astype(np.uint8),np.ones((5,5),np.uint8))>0)&gb
# --- Bachbruecke: begangen wird die Bruecke, gezeichnet wird darunter das Bachbett
K_=BACHBRUECKE;j0,j1=int((K_['z']-3.1+128)*4),int((K_['z']+2.9+128)*4);t_=((np.arange(j0,j1+1)-j0)/(j1-j0))[:,None];g_=1-ss(2.1,2.8,np.abs(X[j0:j1+1]-K_['x']));bild[j0:j1+1]=np.minimum(bild[j0:j1+1],(bild[j0][None]*(1-t_)+bild[j1][None]*t_)*g_+bild[j0:j1+1]*(1-g_))
np.save(f'{Z}/innen.npy',innen_);np.save(f'{Z}/h_bild.npy',bild.astype(np.float32));np.save(f'{Z}/loch.npy',loch);np.save(f'{Z}/ufer.npy',am.astype(np.float16));np.save(f'{Z}/bach.npy',bd.astype(np.float16));np.save(f'{Z}/lava.npy',np.minimum(teich,sd).astype(np.float16))
hz,hx=np.gradient(bild,.25);stei=np.hypot(hx,hz)
# --- Bodenmischung (0 pflaster 1 wiese 2 asche 3 wald 4 fels 5 weg 6 kies 7 schnee und Kalk)
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160);b[1]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
leg(3,wald*ss(-.5,.15,n2+.25)*.92)
for x,z,g_,a_ in BAEUME:leg(3,ss(2.8*g_,.6,np.hypot(X-x,ZZ-z)+n1*.6)*.75*(a_!=1))
leg(5,ss(.55,.95,n1+n2*.35)*.35*(1-wald)*(1-snw))
ve=np.minimum(ellipse(80.,-74.,33.,25.),ellipse(112.,-112.,40.,42.))+n2*5+n1*2;vk=ss(5,-3,ve);leg(2,vk*.97);leg(1,vk*ss(-9,1,ve)*ss(.1,.6,n2-n1*.4)*.8)                                       # Asche und Lava, am Rand waechst schon wieder Gras
leg(4,ss(.62,1.0,stei+n1*.10)*ss(.3,1.6,am)*(1-tw*.9))
leg(2,ss(3.6,1.6,np.minimum(teich,sd)+n1*.8))
sch=snw*ss(18.6,22.6,h+n2*2.2+n1*.8)*(1-ss(.95,1.35,stei+n1*.1));leg(7,sch)
leg(5,tw*ss(mx_[0]+.4,mx_[0]+1.2,X)*ss(-.15,.5,n1+n2*.4)*.6);leg(7,kalk*ss(-.5,.3,u)*ss(17.,14.6,u+n1)*(1-ss(4.2,4.7,u)*ss(7.3,6.8,u)*.0))
hof=1-ss(0,2.2,hd+n1*.7+n3*.25);leg(5,hof*.62*(1-sch));mb=1-ss(-1.,1.2,mined+n1*.9);leg(5,mb*.92);leg(2,mb*ss(.15,.6,n2+n3*.2)*.55);leg(5,(1-ss(-.6,.6,gart+n1*.5))*ss(-.3,.4,n2)*.5)
wm=np.zeros((N,N));sm=np.zeros((N,N));trocken=ss(-.1,.4,np.minimum(am,bd))
for w,(d,_,v) in zip(WG,WD):
    t=(1-ss(w['b']*.82,w['b']*1.08+.18,d+rausch(1.2,120)*(.30 if w['art']==5 else .12)))*trocken
    if w['art']==5:leg(5,t*.97*(1-.35*sch*ss(-.2,.4,n1)));wm=np.maximum(wm,t)
    else:sm=np.maximum(sm,t)
for w,(d,_,v) in zip(WG,WD):
    if w['art']==1:leg(5,(1-ss(w['b']+.1,w['b']+1.0,d+n1*.5))*.8*trocken)            # Schotter am Rand der Landstrasse
leg(5,(1-ss(-.4,.7,ar-11.3+n3*.2))*.97);leg(5,(1-ss(-.3,.7,recht(-15,-1,-46,-35)+n1*.5))*.9*(ar>11));leg(0,1-ss(-.1,.45,platzd+n3*.22));leg(0,sm);leg(0,1-ss(-.1,.5,haltd+n3*.25))
leg(0,(1-ss(-.1,.5,recht(-13.,-3.,-37.4,-31.6)+n3*.2)))                                                                               # Vorplatz der Arena
leg(6,ss(1.5,.2,am+n1*.5));leg(6,ss(.9,.1,bd+n1*.3));leg(4,ss(.3,-.2,bd)*ss(.15,.6,rausch(1.8,161)+.1)*.75);leg(4,ss(3.4,1.,np.hypot((X+73.6)/1.7,(ZZ+70.4)))*.95)
leg(4,cv2.GaussianBlur(cv2.dilate((stei>1.5).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(3,3),.6)*(1-tw)*(am>-.5));leg(2,(innen_|vor_)*.0);b/=b.sum(0)
# --- Blumen und Gras: Wiesen im Fruehling; hohes Gras und viele Blumen auf Blitzwiese und Blumenwiese, Schilf am Seeufer
hoch=np.zeros((N,N))
for k in HOCHGRAS:
    for x,z,rr in HOCHGRAS[k]:hoch=np.maximum(hoch,ss(rr,rr-1.8,np.hypot(X-x,ZZ-z)+n1*1.5))
frei_=ss(.0,.7,hd)*ss(.1,1.0,am)*ss(.0,.6,bd)*(1-sm)*(1-wm)*ss(-.1,.5,platzd)*ss(.3,1.,ar-11.4)*ss(0,.7,haltd)*ss(-.6,.8,mined)*(1-innen_)*ss(1.6,3.,np.minimum(teich,sd))*(1-ss(.3,.9,kalk))
frei_=frei_*(1-ss(21.4,20.,ar)*sek);gras=b[1]*(1-ss(.85,1.2,stei))*frei_*(1-.6*wald)*(1-sch);hafer=hoch*frei_*(1-ss(.9,1.3,stei));schilf=ss(-.05,.5,rausch(14,181)+.35*rausch(5,182))*ss(-1.5,-.5,am)*ss(1.3,.4,am)*ss(3.,6.,np.abs(ZZ-5)+np.maximum(-74-X,0))*ss(3,7,recht(-130,-108,-10,26))*ss(1.,3.,wegd)*(bd>2.5)
hafer=np.maximum(hafer,schilf);gras=np.maximum(gras*(1-hoch*.85),0);lang=ss(-.2,.6,fbm(7,3,180))*(1-dorf*.7);lang=np.maximum(lang,hoch)
for x,z,rr in LICHTUNG:q=ss(rr*1.25,rr*.85,np.hypot(X-x,ZZ-z)+n1*.7);hafer=hafer*(1-q);gras=mix(gras,.42*frei_*b[1],q*hoch);lang=lang*(1-q)
blume=ss(.05,.75,fbm(9,3,190)*.9+fbm(2.5,2,193)*.5)*(.30+.70*ss(6,-3,np.minimum(ellipse(56,98,34,18),ellipse(-38,102,28,16))))*gras;blume=np.maximum(blume,ss(1.6,.3,hd)*ss(-.1,.5,n1)*gras*.9);blume=np.maximum(blume,(1-ss(-.8,.3,gart))*ss(-.2,.4,n1)*.9*frei_)
np.save(f'{Z}/h.npy',h.astype(np.float32));np.save(f'{Z}/schnee.npy',sch.astype(np.float16));json.dump({a['n']:a['y'] for a in HAEUSER},open(f'{Z}/hausboden.json','w'))
h5=h[::2,::2];b5=bild[::2,::2];mn,mx=float(min(h5.min(),b5.min())),float(max(h5.max(),b5.max()));np.round((h5-mn)/(mx-mn)*65535).astype(np.uint16).tofile(f'{Z}/hoehe.bin');np.round((b5-mn)/(mx-mn)*65535).clip(0,65535).astype(np.uint16).tofile(f'{Z}/bild.bin');loch.astype(np.uint8).tofile(f'{Z}/loch.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([(k(np.clip(blume,0,1))*255).clip(0,255).astype(np.uint8),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(lang)*255,k(hafer)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx,n=513,h=H),open(f'{Z}/hoehe.json','w'));print('Hoehe',round(mn,2),round(mx,2),'steil max',round(float(stei.max()),1))
# Randstreifen: setzt den feinen Boden 8 m weit fort (alle 0,5 m ein Querschnitt), aussen genau auf den Kanten des fernen Rasters (2 m). An der Grenze haengt eine Schuerze herunter, damit kein Spalt offen bleibt
def grenze(f,x,z):return f[np.clip(((z+H)*4).round().astype(int),0,N-1),np.clip(((x+H)*4).round().astype(int),0,N-1)]           # Wert am naechsten Punkt der Karte
RA=H+8.;q=np.arange(-H,H,.5);rx=np.r_[q,q*0+H,-q,q*0-H];rz=np.r_[q*0-H,q,q*0+H,-q];n_=len(rx);w=np.array([H,H+2.5,RA])[:,None]/H;QX,QZ=w*rx,w*rz;QY=land(Feld(QX.ravel(),QZ.ravel()))[0].reshape(QX.shape);ka=np.arange(-RA,RA+1,2.);kl=lambda x,z:land(Feld(x,z))[0]
ax=np.where(np.abs(rz)>=np.abs(rx),np.where(rz<0,np.interp(QX[2],ka,kl(ka,ka*0-RA)),np.interp(QX[2],ka,kl(ka,ka*0+RA))),np.where(rx<0,np.interp(QZ[2],ka,kl(ka*0-RA,ka)),np.interp(QZ[2],ka,kl(ka*0+RA,ka))));nah_=grenze(bild,rx,rz);i_=np.abs(nah_-QY[0]).argmax();print('Stufe am Kartenrand hoechstens',round(float(np.abs(nah_-QY[0]).max()),2),'m bei',rx[i_],rz[i_])
QY+=(ax-QY[2])*((w*H-H)/8)**2+(nah_-QY[0])*(1-(w*H-H)/8)**2;QX=np.vstack([rx,rx,QX]);QZ=np.vstack([rz,rz,QZ]);QY=np.vstack([nah_-.004,nah_-1.6,QY]);QY[2]=nah_-.012;K=[]
for i in range(n_):
    j=(i+1)%n_;K+=[i,n_+i,j,j,n_+i,n_+j]
    for r_ in (2,3):a,b_,c_,d_=r_*n_+i,r_*n_+j,(r_+1)*n_+i,(r_+1)*n_+j;K+=[a,b_,c_,b_,d_,c_]
RV=np.stack([QX.ravel(),QY.ravel(),QZ.ravel()],1);RV.astype(np.float32).tofile(f'{Z}/rand_v.bin');np.array(K).astype(np.uint16).tofile(f'{Z}/rand_i.bin');np.save(f'{Z}/rand_v.npy',RV);np.save(f'{Z}/rand_i.npy',np.array(K))
# --- Vorschau: Relief mit Farben
F_=np.array([[.30,.29,.29],[.30,.42,.14],[.20,.18,.18],[.26,.27,.12],[.48,.42,.36],[.66,.56,.40],[.60,.55,.46],[.93,.95,.98]]);c=np.einsum('khw,kc->hwc',b,F_);c=c*(1-hafer[...,None]*.5)+hafer[...,None]*np.array([.62,.66,.25])*.5;c=mix(c,np.array([.85,.40,.55]),blume[...,None]*.45)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);li=np.clip(nn@np.array([.62,.58,.52]),0,1)*.95+.25;c=c*li[...,None]*1.25
c=np.where(((am<0)|(bd<0))[...,None],np.array([.14,.40,.48]),c);c=np.where((np.minimum(teich,sd)<0)[...,None],np.array([1.,.42,.08]),c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for lv in np.arange(4,60,1):
    m=((bild[:-1,:-1]<lv)!=(bild[1:,:-1]<lv))|((bild[:-1,:-1]<lv)!=(bild[:-1,1:]<lv));im[:-1,:-1][m]=(im[:-1,:-1][m]*(.70 if lv%5==0 else .88)).astype(np.uint8)
im[innen_]=(im[innen_]*.5+np.array([150,110,200])*.5).astype(np.uint8)
for a in HAEUSER:
    cc,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=np.array([-cc,s]);q=np.array([s,cc]);f=np.array([a['fx'],a['fz']]);e=[f+q*a['b']/2,f-q*a['b']/2,f-q*a['b']/2-n*a['t'],f+q*a['b']/2-n*a['t']];cv2.fillPoly(im,[np.array([px(*v) for v in e])],(60,90,190));cv2.line(im,px(*e[0]),px(*e[1]),(120,220,255),2);cv2.putText(im,a['n'][:9],px(f[0]-n[0]*a['t']/2-5,f[1]-n[1]*a['t']/2),0,.36,(255,255,255),1)
cv2.circle(im,px(0,0),16,(200,200,60),3);cv2.circle(im,px(ARENA['x'],ARENA['z']),int(ARENA['r']*4),(150,210,230),1)
for i in range(5):cv2.polylines(im,[np.array([px(mauer_x(i,z),z) for z in np.arange(MAUERN[i][0][1],MAUERN[i][-1][1],1.)])],False,(40,50,60),2)
for x,z,g_,a_ in BAEUME:cv2.circle(im,px(x,z),6,((60,140,60),(40,90,30),(120,170,150),(200,150,240),(40,120,80),(60,100,60),(230,230,230))[a_],2)
for x,z in ZITRONEN:cv2.circle(im,px(x,z),5,(60,230,240),2)
O=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/orte.js')).read();O=O[:O.index('TIPPS')] if 'TIPPS' in O else O
if 'Kolbe' in O or 'kolbe' in O:
    for n_,x,z in re.findall(r"id:'(\w+)'[^\n]*?x:(-?[\d.]+),z:(-?[\d.]+)",O):cv2.circle(im,px(float(x),float(z)),4,(0,220,255),-1);cv2.putText(im,n_,px(float(x)+1.3,float(z)+1),0,.34,(0,0,160),1)
cv2.imwrite('vor/_karte.png',im)
