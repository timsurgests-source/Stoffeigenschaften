# Gelaende von Kristalltal: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte, Berge rundum bis 2 km; dazu Vorschau vor/_karte.png
import numpy as np,cv2,json,os,sys
from scipy.ndimage import gaussian_filter as weich,distance_transform_edt as edt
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
# --- Berge: s = Meter hinter dem Rand des Talbodens (TAL). Rauschen aus wenigen Sinuswellen, nah und fern dieselbe Form. Feld = Raster (schnell) oder einzelne Punkte
class Feld:
    def __init__(s,x,z,raster=False):s.r=raster;s.ax,s.az=(np.asarray(x,float),np.asarray(z,float));s.x,s.z=np.meshgrid(s.ax,s.az) if raster else (s.ax,s.az);s.d=cv2.remap(TD,((s.x+TW)/2).astype(np.float32).reshape(s.x.shape if s.x.ndim==2 else (-1,1)),((s.z+TW)/2).astype(np.float32).reshape(s.x.shape if s.x.ndim==2 else (-1,1)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(s.x.shape).astype(float)
    def w(s,w,k,n=14):                          # Wellenlaenge w, Nummer k
        q=np.random.default_rng(k);L=[]
        for i in range(n):a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);L.append((np.cos(a)*f,np.sin(a)*f,q.random()*6.283,1/(.6+f*w/6.283)/3.2))
        A,B,C,D=np.array(L).T
        if s.r:u=np.outer(s.ax,A)+C;v=np.outer(s.az,B);return (np.cos(v)*D)@np.sin(u).T+(np.sin(v)*D)@np.cos(u).T
        return sum(np.sin(s.x*a+s.z*b+c)*d for a,b,c,d in L)
TW=2100.;p_=np.array([(x,z) for x,z in kurve(TAL+TAL[:3],10)[10:-10]]);n_=int(TW)+1;m_=np.zeros((n_,n_),np.uint8);cv2.fillPoly(m_,[np.round((p_+TW)/2*16).astype(np.int32)],1,shift=4)
TD=cv2.GaussianBlur((cv2.distanceTransform(1-m_,cv2.DIST_L2,5)-cv2.distanceTransform(m_,cv2.DIST_L2,5)).astype(np.float32)*2,(0,0),1.6)
RUHE=[(8.,-58.,5.,13.),(-46.,-58.,5.,13.),(46.,-56.,4.,11.)]     # an den Portalen und der Kanzel keine Unruhe: Ort, ruhig bis, voll ab
HOCH=np.array([(-180,170),(-160,190),(-135,215),(-110,235),(-90,240),(-65,225),(-40,185),(-15,150),(10,125),(32,86),(48,66),(62,66),(76,100),(92,165),(112,200),(135,190),(150,108),(166,58),(180,165)],float)       # Hoehe der Bergkette je Himmelsrichtung (0 Osten, 90 Sueden): in Richtung der Morgen- und der Abendsonne niedrig
from scipy.ndimage import gaussian_filter1d
HOCH=np.stack([np.arange(-180,181.),np.r_[(q_:=gaussian_filter1d(np.interp(np.arange(-180,180.),HOCH[:,0],HOCH[:,1]),5.,mode='wrap')),q_[0]]],1)      # ohne Knicke
P_=13.5                                         # Hoehe einer Gesteinsbank
def berg_s(f):
    ru=np.ones_like(f.x)
    for x,z,a,b in RUHE:ru=np.minimum(ru,ss(a,b,np.hypot(f.x-x,f.z-z)))
    return f.d+ss(-14,4,f.d)*ru*(4.6*f.w(62,11)+2.0*f.w(21,12)+ss(4,40,f.d)*(5.5*f.w(84,14)+2.4*f.w(33,15)))+ss(20,220,f.d)*24*f.w(300,13)      # Rippen und Rinnen werden nach oben staerker
def kamm(f,w,k,n=3):                            # Gratrauschen: scharfe Bergruecken
    s=0;a=1.;g_=0
    for i in range(n):v=1.10-np.sqrt(f.w(w/2**i,k+i,9)**2*1.7+.045);s=s+np.clip(v,0,1)**1.2*a;g_+=a;a*=.36
    return s/g_
def baenke(e):                                  # aus einem gleichmaessigen Hang werden Felsbaenke: steile Wand (Viertel), flacher Absatz (drei Viertel)
    q=e/P_+.76;k=np.floor(q);t=q-k;w=np.clip((t-.76)/.24,0,1);return P_*(k+np.where(t<.76,.15*t/.76,.15+.85*(w+.09*np.sin(w*6.283)))-.15)
def berg_y(f,s,fuss):                           # Hoehe zu s; fuss = Hoehe am Bergfuss
    r=np.hypot(f.x,f.z);ho=np.interp(np.degrees(np.arctan2(f.z,f.x)),HOCH[:,0],HOCH[:,1])*(1+.95*ss(300,1250,r))
    k=kamm(f,640,21);e=ho*(1-np.exp(-np.clip(s,0,None)/250))*mix(1,.42+.98*k,ss(40,360,s))+ss(30,160,s)*(16*f.w(150,31)+6*f.w(55,32))*(.35+ho/330);e=np.maximum(e,np.clip(s,0,None)*.12)
    st=mix(1.,.06,ss(75,190,e))*mix(1,.62,ss(200,700,r))*mix(1,.40+.60*ss(-.32,.18,f.w(118,35)),ss(16,46,s));return fuss+mix(e,baenke(e+5.2*f.w(135,33)*ss(8,60,s)),st)      # stellenweise loesen sich die Baenke in Schneehaenge auf
def ufer_z(x):return np.interp(x,[p[0] for p in UFER_],[p[1] for p in UFER_])+np.clip(np.abs(x)-150,0,99)*.35
UFER_=kurve(UFER,8)
# --- Grundform: weiche Flaeche durch Stuetzpunkte (freie Landschaft + Wege + Plaetze)
FREI=[(-128,-60,21),(-110,-60,17.5),(-90,-60,14.6),(-70,-60,12.8),(-58,-60,12.1),(-34,-60,12.7),(-22,-60,14.2),(-8,-60,15.9),(20,-60,17.4),(30,-60,19.),(60,-62,19.5),(74,-66,18.4),(90,-66,18.2),(110,-60,19.4),(128,-46,20),(20,-52,17.),(25,-52,17.),(30,-52,16.4),(36,-50,17.4),(40,-54,19.),(56,-52,17.6),(16,-45,14.6),(24,-44,13.8),
 (-128,-40,18.6),(-106,-40,14.8),(-88,-42,12.8),(-70,-44,11.8),(-60,-46,11.7),(-22,-52,13.6),(-10,-40,12.9),(-20,-34,11.),(-6,-38,12.2),(18,-37,12.8),(30,-36,12.6),(34,-44,14.9),(60,-40,14.),(76,-44,14.2),(92,-44,15.2),(112,-40,16.8),(128,-26,17.5),
 (-128,-20,16.4),(-108,-20,12.4),(-90,-22,10.4),(-72,-24,9.7),(-44,-20,9.9),(-38,-12,9.9),(38,-14,10.1),(52,-16,10.2),(66,-17,10.3),(80,-18,10.5),(96,-18,11.2),(112,-16,12.6),(128,0,14.6),
 (-128,4,15),(-112,4,11.2),(-104,-4,9.6),(-104,14,9.6),(-128,30,14.4),(-108,30,10.6),(-90,30,9.4),(-74,34,8.9),(-46,20,9.3),(-40,32,8.8),(-26,38,8.6),(30,34,9.),(42,24,9.2),(50,36,8.8),(118,24,10.2),(128,30,12.4),(118,44,9.6),
 (-128,56,12),(-104,54,8.7),(-84,56,7.7),(-62,56,7.2),(-46,58,6.7),(-20,46,7.8),(-20,60,6.4),(22,46,7.9),(22,60,6.6),(38,46,8.2),(36,62,6.9),(46,64,6.8),(128,58,10.4),(118,64,8.2),(118,76,6.8),(128,76,7.6),
 (-128,74,8.6),(-96,72,6.3),(-76,70,5.9),(-50,68,5.8),(-16,72,5.5),(16,74,5.4),(50,70,5.9),(70,76,5.8),(84,76,5.8),
 (-128,92,4.6),(-110,90,4.1),(-88,90,4.),(-62,89,3.7),(-44,89,3.6),(-28,90,3.6),(-6,88.6,3.7),(2,88,3.8),(18,90,3.6),(46,90.6,3.2),(70,90,3.7),(90,89,3.9),(110,91,4.),(128,92,4.7)]
FREI+=[(x,ufer_z(x)-.5,2.65) for x in range(-128,129,12)]
FREI+=[(x,z,8.9-(z-46)*.105) for x in (54,68,82,96) for z in (48,58,70)]+[(x,z,9.) for x in (91,103) for z in (20,36)]+[(x,z,9.) for x in (66,80) for z in (8,24,38)]+[(x,z,9.) for x in (-67,-57) for z in (-20,-8,12,26)]+[(-85,-3,9),(-85,9,9),(-93,3,9),(-77,3,9)]
ST=list(FREI)+[(0,0,Y_MARKT),(-20,-18,Y_MARKT),(20,18,Y_MARKT),(20,-18,Y_MARKT),(-20,18,Y_MARKT),(0,-34,10.6)]
WG=[dict(w,k=np.array(kurve(w['p'],10))) for w in WEGE]
for w in WG:
    for p in w['p']:
        if abs(p[0])<=128 and abs(p[1])<=128 and w['n']!='kanzel' and p[1]>-57.5:ST.append(p)
P=np.array(ST,float);_,i=np.unique(np.round(P[:,:2]),axis=0,return_index=True);P=P[i]
gg=np.linspace(-H,H,129);GX,GZ=np.meshgrid(gg,gg);r=RBFInterpolator(P[:,:2],P[:,2],kernel='thin_plate_spline',smoothing=2.)(np.stack([GX.ravel(),GZ.ravel()],1)).reshape(129,129)
h=cv2.remap(r.astype(np.float32),((X+H)/2).astype(np.float32),((ZZ+H)/2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float64);h=weich(h,4)
innen=ss(127,114,np.maximum(abs(X),abs(ZZ)))    # 0 am Rand: dort gilt nur, was auch das ferne Land kennt
am=ufer_z(X)-ZZ+rausch(7,60)*.7+rausch(2.4,61)*.22;am=np.where(abs(X)>115,mix(am,ufer_z(X)-ZZ,ss(115,127,abs(X))),am)       # Abstand vom Ufer, auf dem See negativ
haus=[grundriss(a) for a in HAEUSER];hd=np.minimum.reduce(haus);WD=[linie(w['k'],w['k'][:,2],True) for w in WG];wegd=np.minimum.reduce([d[0]-w['b'] for w,d in zip(WG,WD)])
grad_=recht(GRADIERWERK[0]-1.6,GRADIERWERK[1]+1.6,GRADIERWERK[2]-3,GRADIERWERK[3]+2);beck=ellipse(*BECKEN[:4]);markt=recht(*MARKT);feld=recht(*FELD);weide=recht(*WEIDE);hofplatz=recht(60.5,85.,5.5,26.5)
frei=np.minimum.reduce([wegd,hd,markt,grad_,beck-2.2,feld,hofplatz,recht(*WEIDE)])         # Abstand zu allem Gebauten
wald=np.zeros((N,N))
for poly,_ in WALD:wald=np.maximum(wald,ss(3.,-4.,sdf(maske(poly))+rausch(9,62)*1.6))
dorf=1-ss(0,18,np.minimum(recht(-60,60,-22,80),recht(56,106,-6,74)));wild=ss(1.5,14,np.minimum(frei,am*1.4))*(1-dorf*.75)
h+=wild*innen*(fbm(30,4,40)*1.1+fbm(9,3,50)*.32)*(.6+wald*.8)
# --- Fels des Salzbergs
fn=Feld(g,g,True);bs=berg_s(fn)+innen*ss(-6,1,fn.d)*np.minimum.reduce([ss(3.5,8,np.hypot(X-x,ZZ-z)) for x,z,_,_ in RUHE])*(rausch(6,75)*.8+rausch(2.2,76)*.28)
unten_=h.copy()                                 # Boden ohne den Berg (braucht das ferne Land)
def fuss_hoch(x,z):return 13.+.02*x*ss(-150,-60,x)*ss(110,60,x)*0-10.6*ss(20,105,z)      # der Salzberg steht 13 m hoch, die Berge am See stehen fast im Wasser
by=berg_y(fn,bs,fuss_hoch(X,ZZ));drin=ss(-.3,1.1,bs)
relief=innen*ss(.5,2.5,bs)*(rausch(3.2,77)*.20+rausch(1.3,78)*.09)
h=np.where(bs>-.3,mix(h,np.maximum(by+relief,h-.4*0),drin),h)
# --- Schneedecke: liegt ueberall ausser auf Strassen, Hoefen und steilem Fels, mit weichen Wehen
hz,hx=np.gradient(h,.25);stei0=np.hypot(hx,hz);schnee=.20*ss(-.1,1.1,frei)*ss(-.4,2.2,am)*(1-ss(.9,1.4,stei0));schnee*=1+.55*fbm(8,3,63)+.35*wild*rausch(18,64);schnee+=ss(.3,3,frei)*ss(1,4,am)*innen*(1-ss(.7,1.2,stei0))*np.clip(fbm(5,3,65),-.6,1)*.055
h+=np.clip(schnee,0,.6)*innen+.20*(1-innen)*ss(.5,3,am)*(1-ss(.9,1.4,stei0))
# --- Plaetze eben ziehen, Wege hineinlegen
def platz(d,y,rand):
    global h;h=mix(h,y,1-ss(0,rand,d))
def weg_rein(w,D,rand):
    global h;d,y,_=D;h=mix(h,y,1-ss(w['b']*.95,w['b']+rand,d))
for w,D in zip(WG,WD):
    if w['art']==0 and w['n']!='tor':weg_rein(w,D,3.)
for a,d in zip(HAEUSER,haus):
    if 'y' not in a:n=(-np.cos(np.radians(a['g'])),np.sin(np.radians(a['g'])));i=int(round((a['fz']+n[1]*.6+H)*4)),int(round((a['fx']+n[0]*.6+H)*4));a['y']=round(float(h[i]),2)
    if a['n'][0]!='b' or len(a['n'])>2:platz(d,a['y'],4.5)
platz(recht(GRADIERWERK[0]-3,GRADIERWERK[1]+3,GRADIERWERK[2]-3,GRADIERWERK[3]+3),9.,4.);platz(beck-3.8,9.,5.);platz(hofplatz,9.,4.);platz(recht(WEIDE[0]-1,WEIDE[1]+1,WEIDE[2]-1,WEIDE[3]+1),9.,5.)
platz(markt,Y_MARKT,3.);platz(recht(5,29,-55.4,-49.4),17.,3.2);platz(recht(6,17,81,87.6),5.,2.5);platz(np.hypot(X-KANZEL[0],ZZ-KANZEL[1])-KANZEL[3],KANZEL[2],1.6)
for w,D in zip(WG,WD):weg_rein(w,D,1.2 if w['art']==0 else (.7 if w['n']=='oben' else 1.))
eb,ey=linie(BAHN,[p[2] for p in BAHN]);fr=(ZZ>MUND);h=np.where(fr,mix(h,ey,1-ss(1.1,2.,eb)),h)
kl=ss(-.4,1.2,recht(5,29,-55.4,-49.4))
# Geraeumter Schnee: niedrige Waelle neben den Strassen, nicht vor Haustueren und Abzweigungen
wall=np.zeros((N,N))
for w,(d,_,_) in zip(WG,WD):
    if w['art']!=0 or w['n'] in ('tor',):continue
    an=np.minimum.reduce([D[0]-v['b'] for v,D in zip(WG,WD) if v is not w]);wall=np.maximum(wall,np.exp(-((d-w['b']-.85)/.42)**2)*ss(.6,2.,an)*ss(.5,2.2,hd)*ss(1.,3.,markt)*ss(.5,2.,hofplatz))
wall=np.maximum(wall,np.exp(-((markt-1.0)/.5)**2)*ss(.8,2.4,hd)*ss(.8,2.4,wegd));h+=wall*(.30+.16*rausch(2.6,66)+.10*rausch(1.1,67))*innen
# Haufen aus zusammengeschobenem Schnee an Ecken
for x,z,r_,hh in ((-20.6,-16.6,2.2,.8),(21.4,-17.,2.,.7),(20.4,4.6,1.5,.6),(-20.6,5.6,1.6,.7),(-5.2,20.6,1.2,.6),(17.6,81.4,2.,.8),(-7.,84.6,1.8,.7),(64.,8.4,2.2,.9),(-60.,-1.6,1.3,.5),(4.8,36.,1.1,.55)):h+=hh*np.exp(-(np.hypot(X-x,ZZ-z)/r_)**2*1.6)*(1+.25*rausch(1.6,68))*ss(-.1,.7,hd)
fu=np.abs(((X-.101)/.75)%1-.5)*2;h+=(1-ss(-.6,.6,feld))*(ss(.25,.85,fu)*.15-.07)*(1+.4*rausch(3,69))        # Ackerfurchen unter Schnee
# --- See: Ufer, Eis, offenes Wasser
h=np.where((am>0)&(am<14)&(bs<0)&(hd>1.),np.minimum(h,Y_SEE+.16+am*.20+ss(2,14,am)*3),h)
rand_=8.6+3.4*rausch(26,80)+1.9*rausch(8,81)+.6*rausch(2.4,82);rand_=mix(rand_,3.0+1.5*rausch(7,83),ss(4,1,np.maximum(abs(X-14)-9,0)/3+0*X));rand_=np.where((X>30)&(X<56),np.minimum(rand_,9.+rausch(4,84)),rand_)
eb_=ellipse(*EISBAHN);eis=np.maximum(rand_+am,2.6+rausch(9,85)*1.1+rausch(2.6,86)*.45-eb_)*1.          # >0: Eis
eis=np.where(am<.0,eis,-1.);boden_=Y_SEE-np.clip(.22+np.clip(-am,0,99)*.30,0,7.5)+rausch(5,87)*.25
glatt_=1-ss(-1.2,.2,eb_);eisy=Y_EIS+(1-glatt_)*np.clip(.05+.10*fbm(6,3,88),0,.16)+np.exp(-((eb_-.8)/.5)**2)*(.26+.12*rausch(2.,89))*ss(1.2,3.,WD[[w['n'] for w in WG].index('eis')][0])
h=np.where(am<0,np.where(eis>0,eisy,mix(boden_,eisy,ss(-.5,0,eis)*.0)),h);h=np.where((am<0)&(np.abs(X-STEG[0])<1e-9),h,h)
# --- Solebecken: Vertiefung mit steinernem Rand (gebaut in der Stadt)
h=np.where(beck<0,mix(BECKEN[4]-1.05,9.,ss(-1.,0,beck)*0),h)
# --- Salzberg innen: gezeichnet wird aussen der Berg (bild), begangen werden Stollen, Hallen und Rutsche (h). loch = Oeffnungen an den Mundloechern, dort fehlt das Bodennetz
bild=h.copy();loch=np.zeros((N,N),bool);gang=np.zeros((N,N),bool);hr=[]
def halle_r(Q,k):a=np.arctan2((ZZ-Q['z'])/Q['b'],(X-Q['x'])/Q['a']);return np.hypot((X-Q['x'])/Q['a'],(ZZ-Q['z'])/Q['b'])/hallenrand(k,a)
for k,Q in enumerate((BERGWERK,KAVERNE)):
    q=halle_r(Q,k);hr.append(q);h=np.where(q<1.02,Q['y']+rausch(5,90+k)*.07+rausch(1.5,92+k)*.025+ss(.86,1.,q+rausch(3,94+k)*.03)*(.5+.25*rausch(2,96+k)),h)
q=np.hypot((X-SOLESEE['x'])/SOLESEE['a'],(ZZ-SOLESEE['z'])/SOLESEE['b'])*(1+.06*np.sin(3*np.arctan2(ZZ-SOLESEE['z'],X-SOLESEE['x'])+1)+.05*np.sin(5*np.arctan2(ZZ-SOLESEE['z'],X-SOLESEE['x'])));sole=(q-1)*7
h=np.where((sole<0)&(hr[1]<1.02),SOLESEE['y']+.10-np.clip(.15-sole*.42,0,1.7),h)
for S in (OBEN,UNTEN):
    l=stollenlinie(S);d,_=linie(l,[p[2] for p in l]);i=0 if S is OBEN else 1;g_=(d<S['b']+.3)&(ZZ<MUND+.1)&(ZZ>S['p'][-1][1]-2.);gang|=g_;h=np.where(g_,S['y'],h);h=np.where((d<4.2)&(hr[i]<1.02)&(ZZ>S['p'][-1][1]-3),mix(h,S['y'],ss(4.2,2.2,d)),h)
    vor_=(d<3.2)&(ZZ>=MUND-.2)&(ZZ<MUND+3.5);h=np.where(vor_,S['y'],h);bild=np.where(vor_,S['y'],bild)
    um=(d<S['b']+.8)&(ZZ<MUND-.2)&(ZZ>MUND-3.4);bild=np.where(um,np.minimum(bild,S['y']+S['hoch']+.42),bild);gb=(d<S['b']+.45)&(ZZ<MUND-.05)&(ZZ>MUND-3.4);loch|=(cv2.dilate((gb&(bild<S['y']+S['hoch']+.32)).astype(np.uint8),np.ones((5,5),np.uint8))>0)&gb
rd,ry=linie(RUTSCHBAHN,[p[2] for p in RUTSCHBAHN]);rin=(rd<RUTSCHE['b']+.3)&(X<RUTSCHE['p'][0][0]+.4)&(X>RUTSCHE['p'][-1][0]-.4);h=np.where(rin,ry,h);innen_=(hr[0]<1.)|(hr[1]<1.)|gang|rin
np.save(f'{Z}/innen.npy',innen_);np.save(f'{Z}/h_bild.npy',bild.astype(np.float32));np.save(f'{Z}/loch.npy',loch)
hz,hx=np.gradient(bild,.25);stei=np.hypot(hx,hz);np.save(f'{Z}/ufer.npy',am.astype(np.float16));np.save(f'{Z}/berg.npy',bs.astype(np.float16));np.save(f'{Z}/eis.npy',eis.astype(np.float16));np.save(f'{Z}/sole.npy',sole.astype(np.float16))
# --- Bodenmischung (0 pflaster 1 schnee 2 eis 3 wald 4 fels 5 weg 6 kiesel 7 acker), dazu decke = Schnee auf Pflaster und Wegen (0 = frei, 1 = zugedeckt)
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160);b[1]=1
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
baumfuss=np.zeros((N,N))
for x,z,g_,a_ in BAEUME:baumfuss=np.maximum(baumfuss,ss(2.6*g_ if a_==0 else 1.3*g_,.5,np.hypot(X-x,ZZ-z)+n1*.5))
leg(3,np.maximum(wald*ss(.1,.7,n2*.6+n1*.4)*.85,baumfuss*.9));leg(3,ss(.7,1.2,n1*.7+n2*.5)*ss(3,7,frei)*ss(3,7,am)*.35)
leg(4,ss(.85,1.15,stei+n1*.10)*ss(.4,2.,am));leg(3,ss(.55,.8,stei+n1*.15)*(1-ss(.8,1.05,stei))*ss(-2,1,bs)*.7*ss(.4,2.,am))
hof=1-ss(.2,1.7,hd+n1*.5+n3*.2);leg(5,hof*.55*ss(0,.5,am))
decke=np.full((N,N),.0);spur=np.zeros((N,N));sm=np.zeros((N,N));wm=np.zeros((N,N))
for w,(d,_,v) in zip(WG,WD):
    t=(1-ss(w['b']*.86,w['b']*1.04+.18,d+rausch(1.2,120)*(.26 if w['art']==5 else .14)))*(ZZ>MUND-.3)
    if w['art']==5:leg(5,t*.97);wm=np.maximum(wm,t)
    else:
        sm=np.maximum(sm,t);r1=(.78,) if w['b']<2.4 else (.80,2.30) if w['b']>2.8 else (.85,1.95)
        for q in r1:spur=np.maximum(spur,np.exp(-((np.abs(v+rausch(14,121)*.10)-q)/(.17+.05*rausch(4,122)))**2)*t)
yard=1-ss(-.4,1.,hofplatz+n1*.6);leg(5,yard*.96);leg(5,(1-ss(-.5,.8,recht(5.4,28.6,-55.,-49.8)+n1*.6))*.95);leg(5,(1-ss(-.4,.8,np.minimum(grad_+.6,beck-3.6)+n1*.6))*.9)
leg(5,(1-ss(-.6,.6,weide+n1*.5))*ss(-.35,.35,n2+n1*.4)*.8);leg(7,1-ss(-.5,.4,feld+n1*.35))
mk=1-ss(-.1,.35,markt+n3*.18);leg(0,np.maximum(sm,mk)*1.);leg(0,(1-ss(-.1,.5,recht(6,17,81,87.4)+n3*.2)));leg(5,1-ss(-.1,.5,np.hypot(X-KANZEL[0],ZZ-KANZEL[1])-KANZEL[3]))
# Markt: freigeraeumte Bahnen zwischen den Tueren, sonst flache Schneeinseln mit weichem Rand
lauf=np.minimum.reduce([linie([(a[0],a[1]),(c[0],c[1])]) for a,c in (((0,19),(0,-19)),((-22,2),(22,1.5)),((-22,-10),(-3,-1)),((-22,15),(-4,4)),((22,-9),(4,-1)),((22,13),(4,5)),((17.5,-19),(2,-4)),((12.5,19),(2,7)),((-12.5,19),(-9,8)),((8,-19),(3,-6)),((-21.4,-17.6),(-6,-3)))])
ring=np.hypot(X-GITTER[0],ZZ-GITTER[1]);insel=ss(1.5,3.4,lauf+n1*1.0+n2*.8)*ss(4.6,6.2,ring+n1*.6)*ss(1.2,2.6,np.hypot(X-STAND[0],ZZ-STAND[1])-1.6+n1*.4);rest=ss(.25,.75,n2*.6+n1*.5)*.34
decke=np.where(mk>.02,np.maximum(insel,rest*.8+.10),decke);decke=np.where((sm>.02)&(mk<.5),np.maximum(.80+.16*n1-spur*.86,0),decke);decke=np.where((recht(6,17,81,87.4)<.4)&(sm<.5),.55+.4*n1,decke);decke=np.maximum(decke,ss(1.4,.1,hd+n1*.3)*.62*np.maximum(mk,sm)*(1-ss(.8,.2,0*X)));decke=np.maximum(decke,wall*.95)
leg(2,(eis>-.3)*(am<.05)*1.);eisschnee=np.where(am<0,ss(-.15,.55,n2*.8+n1*.35+ss(1.6,-.4,am+2.4)*.0)*ss(-.4,.8,eb_)*.95,0);eisschnee=np.maximum(eisschnee,np.exp(-((eb_-.8)/.6)**2)*(am<0)*.98);decke=np.where(am<.05,eisschnee,decke)
leg(6,ss(1.1,.1,am+n1*.5)*ss(-.6,-.05,am)*.9);leg(6,(am<=0)*(eis<=-.3)*1.);decke=np.where((am>0)&(am<1.4),ss(.2,1.2,am+n1*.6)*.9,decke)
leg(4,cv2.GaussianBlur(cv2.dilate((stei>1.9).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(3,3),.6)*(bs>-1.5))
leg(6,(beck<0)*1.);b/=b.sum(0)
# --- Halme: trockene Bueschel ragen aus dem Schnee, Schilf am Ufer, Kristalle in den Hallen
kf=np.zeros((N,N))
for k in HOCHGRAS:
    for x,z,rr in HOCHGRAS[k]:kf=np.maximum(kf,ss(rr,rr-1.8,np.hypot(X-x,ZZ-z)+n1*1.4))
kf*=((hr[0]<.93)|((hr[1]<.94)&(sole>.5)))*ss(2.2,3.6,np.where(rin|gang,0,np.minimum(rd,9)))*ss(1.1,2.,np.where(ZZ<MUND,eb,9))
frei_=ss(.05,.8,np.minimum(frei,hd))*ss(.6,1.6,am)*(1-ss(.5,.8,stei))*(1-wm)*(1-sm);gras=frei_*ss(.35,.85,n1*.6+n2*.55+wild*.1)*.55*(1-wald*.5);gras=np.maximum(gras,frei_*ss(1.6,.3,hd)*ss(.1,.7,n1)*.5)
schilf=ss(-.15,.45,rausch(16,181)+.35*rausch(5,182))*ss(-1.7,-.7,am)*ss(1.5,.5,am)*ss(3,6,np.abs(X-STEG[0]))*ss(1.5,4.,WD[[w['n'] for w in WG].index('eis')][0])*ss(2,5,recht(28,58,86,104))
hafer=np.where(ZZ<MUND,kf,schilf);lang=np.maximum(ss(-.2,.6,fbm(7,3,180))*.6,hafer)
for x,z,rr in LICHTUNG:hafer=hafer*(1-ss(rr*1.25,rr*.85,np.hypot(X-x,ZZ-z)+n1*.6))
gras=np.where(innen_&(ZZ<MUND),0,gras)
np.save(f'{Z}/h.npy',h.astype(np.float32));json.dump({a['n']:a['y'] for a in HAEUSER},open(f'{Z}/hausboden.json','w'))
h5=h[::2,::2];b5=bild[::2,::2];mn,mx=float(min(h5.min(),b5.min())),float(max(h5.max(),b5.max()));np.round((h5-mn)/(mx-mn)*65535).astype(np.uint16).tofile(f'{Z}/hoehe.bin');np.round((b5-mn)/(mx-mn)*65535).clip(0,65535).astype(np.uint16).tofile(f'{Z}/bild.bin');loch.astype(np.uint8).tofile(f'{Z}/loch.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([(k(np.clip(decke,0,1))*255).clip(0,255).astype(np.uint8),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(lang)*255,k(hafer)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx,n=513,h=H),open(f'{Z}/hoehe.json','w'))
print('Hoehe',round(mn,2),round(mx,2),'steil max',round(float(stei.max()),1),'Hausboden',{a['n']:a['y'] for a in HAEUSER})
# --- Berge rundum: Raster von 2 m bis 2048 m, daraus macht gelaende_netz.mjs ein Netz, das in der Ferne grober wird
NF=2049;gf=np.linspace(-2048,2048,NF);ff=Feld(gf,gf,True);FX,FZ=ff.x,ff.z
def grenze(f,x,z):return f[np.clip(((z+H)*4).round().astype(int),0,N-1),np.clip(((x+H)*4).round().astype(int),0,N-1)]           # Wert am naechsten Punkt der Karte
def land(f):                                    # Talboden ausserhalb der Karte und Seegrund
    x,z=f.x,f.z;a=np.maximum(np.maximum(np.abs(x),np.abs(z))-H,0);r0=grenze(unten_,x,z)+.2;y=mix(r0,7.5+1.6*f.w(120,9)+ss(60,-40,z)*5,ss(0,130,a));u=ufer_z(x)-z
    y=np.where(u<22,np.minimum(y,Y_SEE+.35+np.clip(u,0,99)*.19+ss(4,22,u)*3),y);return np.where(u<0,Y_SEE-np.clip(.3+np.clip(-u,0,99)*.3,0,9),y)
def alles(f):s=berg_s(f);y=land(f);bz=berg_y(f,s,fuss_hoch(f.x,f.z));return np.where(s>-.3,mix(y,np.maximum(bz,y),ss(-.3,1.1 if not f.r else 2.6,s)),y),s
fy,fs=alles(ff);fy=fy.astype(np.float32);rm=np.maximum(np.abs(FX),np.abs(FZ));
# Regen graebt Rinnen in die hohen Berge: viele Tropfen laufen gleichzeitig bergab, nehmen Gestein mit und lassen es unten liegen. Gerechnet auf 4 m; nahe der Karte und am See bleibt alles, wie es ist
def regen(y,wo,runden=16,n=110000,schritte=46):
    q=np.random.default_rng(8);M=y.shape[0];h=(y/4).ravel().astype(np.float32);kz,kx=np.nonzero(wo[::4,::4]>.02);kz=kz*4;kx=kx*4
    def lese(p):i=p.astype(np.int32);f=(p-i).astype(np.float32);k=i[:,0]*M+i[:,1];return k,f[:,0],f[:,1],h[k],h[k+1],h[k+M],h[k+M+1]
    for _ in range(runden):
        w=q.integers(0,len(kz),n);p=np.stack([kz[w],kx[w]],1)+q.random((n,2))*4;p=p.clip(2,M-4).astype(np.float32);v=np.zeros((n,2),np.float32);s_=np.zeros(n,np.float32);t=np.ones(n,np.float32)
        for k_ in range(schritte):
            k,b,a,h0,h1,h2,h3=lese(p);g=np.stack([(h2-h0)*(1-a)+(h3-h1)*a,(h1-h0)*(1-b)+(h3-h2)*b],1);v=v*.25-g*.75;l=np.sqrt((v*v).sum(1))+1e-6;v/=l[:,None];y0=(h0*(1-a)+h1*a)*(1-b)+(h2*(1-a)+h3*a)*b;pn=(p+v).clip(2,M-4);_,b1,a1,e0,e1,e2,e3=lese(pn);dy=(e0*(1-a1)+e1*a1)*(1-b1)+(e2*(1-a1)+e3*a1)*b1-y0
            kann=np.maximum(-dy,.02)*t*2.6;d=np.where(dy>0,np.minimum(s_,dy),np.where(s_>kann,(s_-kann)*.22,-np.minimum((kann-s_)*.30,-dy*.30)));s_-=d;t*=.975
            for o,g_ in ((0,(1-a)*(1-b)),(1,a*(1-b)),(M,(1-a)*b),(M+1,a*b)):h+=np.bincount(k+o,d*g_*.16,M*M).astype(np.float32)
            p=pn
    return h.reshape(M,M)*4-y
wo_=ss(170,300,rm)*ss(2,26,fs)*ss(1750,1500,rm);dl=regen(fy[::2,::2],wo_[::2,::2]);dl=cv2.resize(cv2.GaussianBlur(dl.astype(np.float32),(0,0),.7),(NF+1,NF+1),interpolation=cv2.INTER_CUBIC)[:NF,:NF]*wo_;fy=(fy+dl).astype(np.float32);print('Rinnen',round(float(dl.min()),1),'bis',round(float(dl.max()),1),'m')
fy=np.where(rm<=H,np.minimum(fy,9),fy).astype(np.float32)
# Was sieht man ueberhaupt? Strahlen von einigen Orten der Stadt ueber das Raster; der Rest wird weggelassen
sicht=np.zeros((NF,NF),np.uint8);wi=np.linspace(0,2*np.pi,2600,endpoint=False);di=np.concatenate([np.arange(130,500,2.5),np.arange(500,2030,4)]);co,si=np.cos(wi),np.sin(wi)
for ex,ez,ey_ in ((0,10,60),(0,40,14),(0,78,9),(-33,104,6),(46,-56,28),(100,30,13),(-90,0,13),(20,60,44),(-60,60,30),(0,-10,14)):
    px=ex+np.outer(di,co);pz=ez+np.outer(di,si);yy=cv2.remap(fy,((px+2048)/2).astype(np.float32),((pz+2048)/2).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);w_=(yy-ey_)/di[:,None];mxw=np.maximum.accumulate(w_,0);ok=(w_>=mxw-.012)&(np.abs(px)<2048)&(np.abs(pz)<2048)
    sicht[((pz[ok]+2048)/2).astype(int).clip(0,NF-1),((px[ok]+2048)/2).astype(int).clip(0,NF-1)]=1
sicht=cv2.dilate(sicht,np.ones((9,9),np.uint8));sicht[(fy<Y_SEE-1.5)&(rm>H+20)]=0;sicht=cv2.dilate(sicht,np.ones((3,3),np.uint8));sicht[rm<=H+8.1]=0
fy.tofile(f'{Z}/fern_y.bin');sicht.tofile(f'{Z}/fern_s.bin');np.save(f'{Z}/fern_y.npy',fy);np.save(f'{Z}/fern_bs.npy',fs.astype(np.float16));print('Berge bis',round(float(fy.max())),'m, sichtbar',round(float(sicht.mean()*100),1),'%')
# Bild der nahen Berge (1280 m, 1024 Punkte): Richtung der Flaeche, Himmelsanteil; dazu je Himmelsrichtung der Sonne (Morgen, Mittag, Abend) der Winkel, ueber dem sie frei steht
FB=dict(x0=-640.,z0=-900.,m=1280.)
q=np.arange(1024)*1.25+.625;fq=Feld(q+FB['x0'],q+FB['z0'],True);yq,sq=alles(fq);yq=(yq+cv2.remap(dl.astype(np.float32),((fq.x+2048)/2).astype(np.float32),((fq.z+2048)/2).astype(np.float32),cv2.INTER_CUBIC)).astype(np.float32);gz,gx=np.gradient(yq,1.25);l_=np.sqrt(gx*gx+gz*gz+1);ao=np.zeros_like(yq)
def horizont(y,az,schritt,weit):                 # groesster Steigungswinkel (tan) in Richtung az
    m=np.full(y.shape,-1.,np.float32);d=schritt*1.
    while d<weit:
        dx,dz=np.cos(np.radians(az))*d/schritt,np.sin(np.radians(az))*d/schritt;m=np.maximum(m,(cv2.warpAffine(y,np.float32([[1,0,dx],[0,1,dz]]),y.shape[::-1],flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)-y)/d);d*=1.14 if d>6 else 1.5
    return m
for a_ in range(0,360,30):ao+=1/(1+np.maximum(horizont(yq,a_,1.25,90),0)**2)/12
hw=[horizont(yq,a_,1.25,900) for a_ in SONNE_AZ]
cv2.imwrite(f'{Z}/fern_n.png',np.dstack([ao*255,(-gz/l_*.5+.5)*255,(-gx/l_*.5+.5)*255]).clip(0,255).astype(np.uint8));cv2.imwrite(f'{Z}/fern_h.png',cv2.resize(np.dstack([hw[2],hw[1],hw[0]]).clip(0,1)*255,(512,512),interpolation=cv2.INTER_AREA).astype(np.uint8))
# Randstreifen: setzt den feinen Boden 8 m weit fort (je Meter ein Querschnitt), aussen genau auf den Kanten des Rasters. An der Grenze haengt eine Schuerze herunter, damit kein Spalt offen bleibt
RA=H+8.;q=np.arange(-H,H);rx=np.r_[q,q*0+H,-q,q*0-H];rz=np.r_[q*0-H,q,q*0+H,-q];n_=len(rx);w=np.array([H,H+1.5,H+4,RA])[:,None]/H;QX,QZ=w*rx,w*rz;QY=alles(Feld(QX.ravel(),QZ.ravel()))[0].reshape(QX.shape);i0,i1=int((2048-RA)/2),int((2048+RA)/2)
ax=np.where(np.abs(rz)>=np.abs(rx),np.where(rz<0,np.interp(QX[3],gf,fy[i0]),np.interp(QX[3],gf,fy[i1])),np.where(rx<0,np.interp(QZ[3],gf,fy[:,i0]),np.interp(QZ[3],gf,fy[:,i1])));nah_=grenze(bild,rx,rz)
QY+=(ax-QY[3])*((w*H-H)/8)**2+(nah_-QY[0])*(1-(w*H-H)/8)**2;QX=np.vstack([rx,rx,QX]);QZ=np.vstack([rz,rz,QZ]);QY=np.vstack([nah_-.004,nah_-1.6,QY]);QY[2]=nah_-.012;K=[]
for i in range(n_):
    j=(i+1)%n_;K+=[i,n_+i,j,j,n_+i,n_+j]
    for r_ in (2,3,4):a,b_,c_,d_=r_*n_+i,r_*n_+j,(r_+1)*n_+i,(r_+1)*n_+j;K+=[a,b_,c_,b_,d_,c_]
RV=np.stack([QX.ravel(),QY.ravel(),QZ.ravel()],1);RV.astype(np.float32).tofile(f'{Z}/rand_v.bin');np.array(K).astype(np.uint16).tofile(f'{Z}/rand_i.bin');np.save(f'{Z}/rand_v.npy',RV);np.save(f'{Z}/rand_i.npy',np.array(K));print('Randstreifen',len(K)//3,'Dreiecke')
# --- Vorschau: Relief mit Farben
F_=np.array([[.42,.40,.38],[.88,.91,.97],[.60,.78,.88],[.55,.58,.55],[.62,.44,.40],[.72,.74,.78],[.40,.38,.36],[.62,.58,.55]]);c=np.einsum('khw,kc->hwc',b,F_);c=mix(c,np.array([.90,.93,.98]),(np.clip(decke,0,1)*(b[1]<.5))[...,None]*.85);c=c*(1-hafer[...,None]*.6)+hafer[...,None]*np.array([.85,.55,.65])*.6
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([.45,.62,.64]),0,1)*.95+.22;c=c*l[...,None]*1.25
c=np.where(((am<0)&(eis<=0))[...,None],np.array([.12,.26,.36]),c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for lv in np.arange(2,90,1):
    m=((bild[:-1,:-1]<lv)!=(bild[1:,:-1]<lv))|((bild[:-1,:-1]<lv)!=(bild[:-1,1:]<lv));im[:-1,:-1][m]=(im[:-1,:-1][m]*(.74 if lv%5==0 else .90)).astype(np.uint8)
im[innen_]=(im[innen_]*.55+np.array([150,110,200])*.45).astype(np.uint8);im[(sole<0)&(hr[1]<1)]=(200,190,60)
for a in HAEUSER:
    cc,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=np.array([-cc,s]);q=np.array([s,cc]);f=np.array([a['fx'],a['fz']]);e=[f+q*a['b']/2,f-q*a['b']/2,f-q*a['b']/2-n*a['t'],f+q*a['b']/2-n*a['t']];cv2.fillPoly(im,[np.array([px(*v) for v in e])],(60,60,120));cv2.line(im,px(*e[0]),px(*e[1]),(120,220,255),2);cv2.putText(im,a['n'][:9],px(f[0]-n[0]*a['t']/2-5,f[1]-n[1]*a['t']/2),0,.36,(255,255,255),1)
cv2.rectangle(im,px(GRADIERWERK[0],GRADIERWERK[2]),px(GRADIERWERK[1],GRADIERWERK[3]),(30,60,110),-1);cv2.ellipse(im,px(BECKEN[0],BECKEN[1]),(int(BECKEN[2]*4),int(BECKEN[3]*4)),0,0,360,(210,200,70),-1);cv2.polylines(im,[np.array([px(p[0],p[1]) for p in BAHN])],False,(30,30,30),2);cv2.rectangle(im,px(STEG[0]-STEG[3],STEG[1]),px(STEG[0]+STEG[3],STEG[2]),(50,80,120),-1)
for x,z,g_,a_ in BAEUME:cv2.circle(im,px(x,z),6,(60,140,60) if a_==0 else (200,200,230),2)
import re
O=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/orte.js')).read();O=O[:O.index('TIPPS')] if 'TIPPS' in O else O
for n_,x,z in re.findall(r"id:'(\w+)',figur:'\w+',x:(-?[\d.]+),z:(-?[\d.]+)",O):cv2.circle(im,px(float(x),float(z)),4,(0,220,255),-1);cv2.putText(im,n_,px(float(x)+1.3,float(z)+1),0,.34,(0,0,160),1)
cv2.imwrite('vor/_karte.png',im)
