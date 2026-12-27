# Gelaende von Erzberg: Hoehen (513x513, 0,5 m), Bodenmischung (1024x1024, 0,25 m), Grasdichte, fernes Land mit dem Stufenberg; dazu Vorschau vor/_karte.png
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
def welle(x,z,w,k,n=14):                         # Summe weniger Sinuswellen als ruhiges Rauschen fuer beliebige Punkte (nah und fern gleich)
    q=np.random.default_rng(k);s=0
    for i in range(n):a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);s=s+np.sin((np.cos(a)*x+np.sin(a)*z)*f+q.random()*6.283)/(.6+f*w/6.283)
    return s/3.2
# --- Der Stufenberg: s = Meter hinter dem Bergfuss, alle BERG['stufe'] Meter eine neue Wand. Nah und fern dieselbe Form
B_=BERG;ST_,WA_=B_['stufe'],B_['wand']
def fuss(p):                                     # Halbmesser des Bergfusses je Richtung (0 = Sueden, plus = Osten)
    r=B_['r']+5*np.sin(p*9+1.)+3*np.sin(p*23)+13.*np.exp(-((p+.0655)/.026)**2)        # Vorsprung am Mundloch des Stollens
    return r-ss(.07,.30,p)*105-ss(.4,1.4,-p)*70                                        # im Osten weicht der Berg zurueck: dort kommt der Fluss herunter
def berg_s(x,z):
    dx,dz=x-B_['x'],z-B_['z'];r=np.hypot(dx,dz);p=np.arctan2(dx,dz);s=fuss(p)-r;return s+4.2*welle(x,z,95,77)*ss(10,70,s)
def berg_y(s,x,z,boden):                         # Hoehe zu s; unter der ersten Wand liegt der Boden der Umgebung
    k=np.clip(np.floor(s/ST_),0,B_['n']);f=s-ST_*k;t=np.clip(f/WA_,0,1);t=t+.10*np.sin(t*np.pi*2)
    un=np.where(k<1,boden,B_['y']+B_['dy']*k+.35);ob=B_['y']+B_['dy']*(k+1);y=mix(un,ob,t)+.35*ss(WA_,ST_,f)+1.5*ss(ST_-5.5,ST_,f)*np.clip(.55+.6*welle(x,z,26,78),0,1)
    return np.where(s<=0,boden,np.where(k>=B_['n'],B_['y']+B_['dy']*B_['n']+.35+1.2*welle(x,z,60,79),y))
# --- Grundform: weiche Flaeche durch Stuetzpunkte (freie Landschaft + Wege + Plaetze)
FREI=[(-128,-100,24),(-128,-74,23),(-128,-50,21.6),(-128,-25,20.4),(-128,0,19.4),(-128,30,18.4),(-128,55,16.6),(-128,70,12.4),(-128,90,12.4),(-128,110,17),(-128,128,20.5),(-113,-52,17.6),(-113,-28,16),(-113,30,14.4),(-113,50,13.4),(-100,-50,15.4),(-100,-70,17.4),
 (-108,42,13.2),(-90,42,11.8),(-72,42,10.5),(-72,54,9.8),(-90,56,10.8),(-72,30,10.6),(-92,30,12),(-84,2,11.9),(-56,-24,11.9),(-58,-40,13.4),(-70,-54,14.4),(-84,-62,15.4),(-108,-10,15.2),
 (-43,5,10.5),(-55,3,10.7),(-36,-10,10.3),(-40,-25,11.2),(-36,-34,12.2),(-52,-44,13.8),(-36,-60,14.),(-20,-66,14.1),(-10,-62,13.7),(10,-62,13.7),(30,-62,13.6),(30,-48,13.),(6,-48,12.9),(38,-50,13.1),(20,-44,12.7),(38,-66,14.2),(46,-72,15.4),(48,-88,19.6),(52,-104,22),(60,-122,24.5),(46,-66,13.6),
 (-20,31,9.75),(-14,50,9.3),(14,50,9.25),(20,40,9.5),(18,60,9.),(-22,56,9.2),(-50,56,9.4),(-60,64,9.1),(-50,32,9.9),(-56,45,9.8),(-18,64,8.9),(-40,86,8.7),(-60,92,9.8),(-22,86,8.1),(-8,86,7.9),(-20,100,8.8),(-32,112,11.5),(-60,110,14.5),(-90,100,13.5),(-92,128,21),(-50,128,18.6),(-28,128,13.5),
 (24,100,8.7),(18,114,8.4),(16,128,8.6),(40,100,12.5),(60,100,16),(60,128,23),(36,128,16),(90,100,17),(92,128,24),(128,128,27),(128,100,21),(128,80,16),(128,60,13),(128,30,13),(128,0,14),(128,-30,16.4),(128,-60,23),(128,-90,31),(128,-128,40),(100,-50,16.4),(100,-70,22.5),(104,-100,31),(104,-128,36),(90,-50,14.6),(76,-64,16.8),(80,-80,21.5),(88,-100,27),(94,-120,31),(70,-72,17.),
 (70,40,10.1),(84,40,10.),(110,39,10.3),(66,66,9.4),(82,78,10.2),(56,68,8.6),(48,76,8.4),(52,-52,13.6),(60,-46,13.2),(72,-52,14.)]
ST=list(FREI)+[(0,0,Y_MARKT),(-20,-18,Y_MARKT),(20,18,Y_MARKT),(36,12,10),(-20,14,Y_MARKT)]+[(x,z,Y_HOF) for x in (64,90,118) for z in (-26,0,26)]+[(x,z,Y_SCHROTT) for x in (98,119) for z in (56,80)]
WG=[dict(w,k=glatt(w['p'],10)) for w in WEGE]
for w in WG:
    for p in w['p']:
        if abs(p[0])<=128 and abs(p[1])<=128:ST.append((p[0],p[1],p[2]))
P=np.array(ST,float);_,i=np.unique(np.round(P[:,:2]),axis=0,return_index=True);P=P[i]
gg=np.linspace(-H,H,129);GX,GZ=np.meshgrid(gg,gg);r=RBFInterpolator(P[:,:2],P[:,2],kernel='thin_plate_spline',smoothing=2.)(np.stack([GX.ravel(),GZ.ravel()],1)).reshape(129,129)
h=cv2.remap(r.astype(np.float32),((X+H)/2).astype(np.float32),((ZZ+H)/2).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float64);h=weich(h,4)
innen=ss(127,114,np.maximum(abs(X),abs(ZZ)))    # 0 am Rand: dort gilt nur, was auch das ferne Land kennt
# --- Fluss
bo,bu=glatt(FLUSS_OBEN,10),glatt(FLUSS,10);bu_=bu[bu[:,1]<150]
do,yo=linie(bo,bo[:,2]);_,ho_=linie(bo,bo[:,3]);du,yu=linie(bu_,bu_[:,2]);_,hu_=linie(bu_,bu_[:,3])
oben=ZZ<FALLKANTE;bd=np.where(oben,do,du);by=np.where(oben,yo,yu);bh=np.where(oben,ho_,hu_);am=bd-bh          # am = Abstand vom Ufer, im Wasser negativ
fx_=np.interp(ZZ[:,0],bu[:,1],bu[:,0])[:,None];westufer=X<fx_                                              # Seite der Stadt
haus=[grundriss(a) for a in HAEUSER];hd=np.minimum.reduce(haus);wegd=np.minimum.reduce([linie(w['k'])-w['b'] for w in WG])
dorf=1-ss(0,16,np.minimum(recht(-34,56,-40,72),recht(56,122,-44,84)));wild=ss(1.5,14,np.minimum(np.minimum(wegd,hd),am*1.4))*(1-dorf*.8)
wald=np.zeros((N,N))
for poly,_ in WALD:wald=np.maximum(wald,ss(4,-5,sdf(maske(poly))))
h+=wild*innen*(fbm(30,4,40)*1.5+fbm(9,3,50)*.4)*(.5+wald*.9)+ss(0,10,am)*fbm(5,3,55)*.09*(1-dorf*.7)
# --- Plaetze eben ziehen
def platz(d,y,rand):
    global h;h=mix(h,y,1-ss(0,rand,d))
hr=np.hypot((X-HALDE['x'])/HALDE['a'],(ZZ-HALDE['z'])/HALDE['b'])+rausch(16,70)*.13+rausch(6,71)*.05;h+=HALDE['h']*ss(1.02,.36,hr)+ss(1.,.7,hr)*fbm(4,3,72)*.28                      # Erzhalde
for w in WG:
    d,y=linie(w['k'],w['k'][:,2]);h=mix(h,y,1-ss(w['b']*.95,w['b']+(3.2 if w['art']==0 else 2.4),d))
eb,ey=linie(BAHN,[p[2] for p in BAHN]);h=mix(h,ey,1-ss(1.7,4.4,eb))
for a,d in zip(HAEUSER,haus):
    if 'y' not in a:n=(-np.cos(np.radians(a['g'])),np.sin(np.radians(a['g'])));i=int(round((a['fz']+n[1]*.6+H)*4)),int(round((a['fx']+n[0]*.6+H)*4));a['y']=round(float(h[i]),2)
    platz(d,a['y'],5.)
platz(recht(HUETTENHOF[0]+1,HUETTENHOF[1],HUETTENHOF[2]+1,HUETTENHOF[3]),Y_HOF,5.);platz(recht(*SCHROTTPLATZ),Y_SCHROTT,4.);platz(np.hypot(X-BUS['x'],ZZ-BUS['z'])-4.5,8.6,5.)
platz(recht(MARKT[0],MARKT[1]+1.,MARKT[2],MARKT[3]),Y_MARKT,3.5);h=np.where(X<fx_-2,mix(h,Y_MARKT,1-ss(0,3.5,recht(MARKT[1]-1,44,TERRASSE[2]-3,TERRASSE[3]+1))),h)
# --- Fluss einschneiden: Bett, Ufer; auf der Stadtseite steht zwischen den Bruecken eine Mauer
mauer=westufer*(ZZ>UFERMAUER[0]-6)*(ZZ<UFERMAUER[1]+.5)
bett=by-.12-.75*np.sqrt(np.clip(1-(bd/np.maximum(bh,1e-3))**2,0,1))-rausch(1.6,73)*.10;ufer=by-.12+np.clip(am,0,40)*(np.where(oben,.85,.46)+.18*fbm(8,2,74))+ss(0,1.2,am)*.12
nahe=ss(17,7,am)*(1-mauer);natur=np.where(am<0,bett,mix(h,np.minimum(h,ufer),nahe));natur=np.where((am>0)&(am<30),np.maximum(natur,by-.12+ss(.0,1.6,am)*.42-np.clip(am-2.5,0,60)*.21),natur)
h=np.where(mauer>0,np.where(am<.30,np.where(am<0,bett,by-.4),h),natur)
def widerlager(b,rand,halb):                     # Strasse bis an die Bruecke fuehren, die Seiten steil (dort stehen Mauern)
    global h;(ax,az),(bx,bz)=b['a'],b['b'];l=np.hypot(bx-ax,bz-az);u=((X-ax)*(bx-ax)+(ZZ-az)*(bz-az))/l;q=abs((X-ax)*(bz-az)-(ZZ-az)*(bx-ax))/l;aussen=np.maximum(-u,u-l)
    m=(aussen>.0)*(aussen<rand);h=np.where(m>0,mix(h,np.maximum(h,b['y']),(1-ss(halb,halb+.7,q))*(1-ss(rand*.6,rand,aussen))),h)
widerlager(BRUECKEN['oben'],7.,3.5);widerlager(BRUECKEN['unten'],7.,4.)
# --- Stufenberg mit Kessel und Stollen
unten_=h.copy();bs=berg_s(X,ZZ)+innen*(rausch(7,75)*.75+rausch(2.4,76)*.30);h=berg_y(bs,X,ZZ,h)+np.where(bs>0,innen*(rausch(3,77)*.16+rausch(1.2,78)*.07),0);h=np.where(bs>WA_,h+0,h)
ks=sdf(maske(KESSEL))+rausch(6,79)*.7+rausch(2.2,80)*.2;grund=Y_KESSEL+fbm(9,3,81)*.35+ss(-3.4,-.4,ks)*.8;rand_=Y_KESSEL+.8+10.4*ss(-.3,2.3,ks)+12.6*ss(5.4,7.8,ks+rausch(5,82)*.6)+14*ss(11,13.4,ks)+30*ss(15,20,ks);h=np.where(ks<0,grund,np.where(bs>0,np.minimum(h,rand_),h))
h=np.where(ks<0,mix(h,ey,1-ss(1.3,2.8,eb)),h);sk=stollenlinie();sd,sy=linie(sk,[p[2] for p in sk]);h_vor=h.copy()
gang=(sd<STOLLEN['b']+.3)&(ZZ<STOLLEN['p'][0][1])&(ZZ>STOLLEN['p'][-1][1]);h=np.where(gang,sy,h);h=np.where((sd<3.4)&(ZZ>=STOLLEN['p'][0][1])&(ZZ<-55.5),np.minimum(h,14.62),h);h=np.where((sd<4.5)&(ZZ<=-76)&(ks<2.4)&(ZZ>-84),mix(h,np.minimum(h,15.05),ss(4.5,2.9,sd)),h)
# Fuss der Kesselwand: weicher Schuttfuss statt eines scharfen Knicks, sonst stehen dort spitze Zacken aus einzelnen Rasterpunkten
saum=ss(-2.4,-.5,ks)*(1-ss(1.1,2.4,ks))*ss(3.6,5.2,sd);h=mix(h,np.maximum(h,cv2.GaussianBlur(h.astype(np.float32),(0,0),3.0)),saum);h_vor=np.where(saum>0,h,h_vor)
# Gezeichnet wird ueber dem Stollen der Berg (bild), begangen wird der Gang (h). loch = Oeffnungen an beiden Mundloechern, dort fehlt das Bodennetz
unterm=(sd<3.3)&(ZZ<MUNDLOCH[0]-.2)&(ZZ>MUNDLOCH[1]+.2);bild=np.where(unterm,h_vor,h);bild=np.where(unterm&((ZZ>MUNDLOCH[0]-3.2)|(ZZ<MUNDLOCH[1]+2.1)),np.minimum(bild,sy+4.72),bild);gb_=(sd<2.95)&(ZZ<MUNDLOCH[0]-.05)&(ZZ>MUNDLOCH[1]-.25);loch=(cv2.dilate((gb_&(bild<sy+4.6)).astype(np.uint8),np.ones((5,5),np.uint8))>0)&gb_;np.save(f'{Z}/h_bild.npy',bild.astype(np.float32));np.save(f'{Z}/loch.npy',loch)
hz,hx=np.gradient(bild,.25);stei=np.hypot(hx,hz);np.save(f'{Z}/ufer.npy',am.astype(np.float16));np.save(f'{Z}/berg.npy',bs.astype(np.float16))
# --- Bodenmischung (0 pflaster 1 wiese 2 halde 3 wald 4 fels 5 weg 6 kiesel 7 platten)
b=np.zeros((8,N,N),np.float32);n1=fbm(3,3,140);n2=fbm(11,3,150);n3=rausch(1,160);b[1]=1;drin=ss(-.6,.6,bs)
def leg(i,t):
    t=np.clip(t,0,1)
    for k in range(8):b[k]*=1-t
    b[i]+=t
leg(3,wald*ss(-.55,.1,n2+.35)*.96);leg(5,ss(.5,.9,n1+n2*.3)*.35*(1-wald))
nord=ss(-28,-40,ZZ+n2*4)*ss(-126,-116,X)*ss(66,54,X);leg(5,nord*ss(-.35,.25,n1+n2*.6)*.62);leg(2,nord*ss(.1,.6,n2-n1*.3)*.5)      # Erzstaub zwischen Bahn und Berg
leg(5,drin*.96);leg(2,drin*ss(-.35,.25,n2+n1*.4)*.9);leg(1,drin*ss(.05,.5,n1*.5-n2)*.62);leg(3,drin*ss(.35,.75,n2*.8-n1*.5)*.55)       # Stufen: rote Erde, Geroell, etwas Gruen
leg(2,ss(1.05,.86,hr)*.97);leg(5,ss(1.,.8,hr)*ss(.05,.5,n1-n2*.3)*.7);leg(1,ss(1.1,.8,hr)*ss(.25,.7,n2+n1*.3)*.55)
fels=ss(.78,1.15,stei+n1*.12)*ss(-1.,1.5,am);leg(4,fels*np.maximum(drin,ss(.95,1.35,stei+n1*.12)))
leg(5,ss(.4,-1.2,ks)*.9);leg(2,ss(.4,-1.,ks)*ss(-.2,.4,n2+n3*.2)*.8);leg(1,ss(-1.,-4,ks)*ss(-.35,.3,n1+n2*.4)*.72);leg(2,(gang&~unterm)*.9)
wm=np.zeros((N,N));sm=np.zeros((N,N));pm=np.zeros((N,N));land_=ss(-.1,.4,am)
for w in WG:
    d=linie(w['k']);t=(~unterm)*(1-ss(w['b']*.80,w['b']*1.12+.15,d+rausch(1.2,120)*(.30 if w['art']==5 else .12)))*land_
    if w['art']==5:leg(5,t*.97);wm=np.maximum(wm,t)
    elif w['art']==7:pm=np.maximum(pm,t)
    else:sm=np.maximum(sm,t)
hof=1-ss(0,3.0,hd+n1*.8+n3*.3);leg(5,hof*.72)
hh=1-ss(-1.,1.6,recht(*HUETTENHOF)+n1*1.2);leg(5,hh*.95);leg(2,hh*ss(-.1,.45,n2+n1*.5)*.75);sp=1-ss(-1.2,1.4,recht(*SCHROTTPLATZ)+n1*1.2);leg(5,sp*.95);leg(2,sp*ss(0,.5,n1+n2*.5)*.8)
leg(5,(1-ss(-.6,1.,recht(4,36,-41,-20)+n1*.8))*.9);leg(2,(1-ss(-.6,1.,recht(4,36,-41,-22)+n1*.8))*ss(0,.5,n2+n1*.4)*.7)                                    # Hof am Schacht
gl=(1-ss(1.05,1.6,eb+n3*.2))*(~unterm);leg(6,gl*land_*.55);leg(2,gl*land_*.62)                                                                                         # Schotter der Erzbahn
leg(0,1-ss(-.1,.5,recht(*MARKT)+n3*.25));leg(0,sm*(X<fx_));leg(0,sm);leg(0,1-ss(-.2,.7,np.minimum(recht(3,16,72,81.4),recht(57,63.4,19,43))+n3*.3))                              # Markt, Strassen, Haltestelle, Hof der Feuerwehr
leg(7,(1-ss(-.1,.35,recht(TERRASSE[0]+.2,42.,TERRASSE[2],TERRASSE[3])))*land_);leg(7,(1-ss(-.1,.4,recht(-35.6,-24.,31.,49.)+n3*.2))*.98);leg(7,pm);leg(0,(1-ss(-.1,.6,recht(57.4,63.,-14.4,6.4)+n3*.3))*.97)
r_=np.hypot(X,ZZ-1.);leg(7,ss(4.4,4.25,r_)*ss(3.1,3.25,r_));leg(7,(abs(abs(X)-15.)<.32)*(1-ss(-.6,-.3,recht(*MARKT)))*1.);leg(7,(abs(abs(ZZ-1)-14.)<.32)*(1-ss(-.6,-.3,recht(*MARKT)))*1.)
leg(6,ss(.55,.05,am+n1*.35)*1.);leg(4,ss(.15,-.1,am)*ss(.25,.6,rausch(1.8,161)+.1)*.8);leg(4,(mauer>0)*ss(.6,.2,am)*(am>0)*.9)
leg(4,cv2.GaussianBlur(cv2.dilate((stei>2.2).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32),(3,3),.6)*(ZZ<-63)*(am>-.6)*(1-drin*.6))                       # Steilwaende (Wasserfall, Portale) sind bis zur Kante aus Fels
kopf_=np.minimum.reduce([recht(31,39.6,55,67),recht(47,51.6,48.5,58),recht(51,57,-42,-31),recht(33,39.6,-42,-31)])<0
leg(4,cv2.GaussianBlur(cv2.dilate((stei>1.15).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32),(3,3),.6)*kopf_)                                                   # Boeschungen neben den Bruecken: Fels, sonst zieht sich das Pflaster in die Laenge
b/=b.sum(0)
# --- Laub: unter den Birken und am Waldrand liegen gelbe Blaetter, auch auf dem Pflaster
laub=np.zeros((N,N))
for x,z,g_ in BIRKEN:laub=np.maximum(laub,ss(6.4*g_,1.2,np.hypot(X-x-1.1,ZZ-z)+n1*1.6)*.95)
laub=np.maximum(laub,ss(0,1.,wald)*.75);laub=np.maximum(laub,sum(ss(.9,.1,d)*.55 for d in haus)*ss(-.2,.5,n2));laub*=ss(-.2,.8,am)*(1-drin*.4)
# --- Gras: Wiese dicht; trockenes hohes Gras in den beiden Stoffmon-Gebieten
hoch=np.zeros((N,N))
for k in HOCHGRAS:
    for x,z,rr in HOCHGRAS[k]:hoch=np.maximum(hoch,ss(rr,rr-1.6,np.hypot(X-x,ZZ-z)+n1*1.4))
gleis_=ss(1.3,2.,eb);frei_=ss(.0,.7,hd)*ss(.1,1.1,am)*(1-sm)*(1-wm)*(1-pm)*ss(-.1,.5,recht(*MARKT))*ss(-.1,.5,recht(*TERRASSE))*gleis_*(1-gang)*ss(0,.7,recht(-35.6,-24.,31.,49.))*ss(0,.7,recht(3,16,72,81.4))*ss(-2,1.5,recht(*HUETTENHOF))*ss(-2,1.5,recht(*SCHROTTPLATZ))
gras=b[1]*(1-ss(.85,1.2,stei))*frei_;gras*=1-.75*wald;hafer=hoch*frei_*(1-ss(.9,1.3,stei));gras=np.maximum(gras*(1-hoch*.9),0)
lang=ss(-.2,.6,fbm(7,3,180))*(1-dorf*.75);lang=np.maximum(lang,hoch)
for x,z,rr in LICHTUNG:q=ss(rr*1.25,rr*.85,np.hypot(X-x,ZZ-z)+n1*.7);hafer=hafer*(1-q);gras=mix(gras,.42*frei_,q*hoch);lang=lang*(1-q)   # kurz gefressen, damit man die Tiere sieht
np.save(f'{Z}/h.npy',h.astype(np.float32));json.dump({a['n']:a['y'] for a in HAEUSER},open(f'{Z}/hausboden.json','w'))
h5=h[::2,::2];mn,mx=float(h5.min()),float(h5.max());np.round((h5-mn)/(mx-mn)*65535).astype(np.uint16).tofile(f'{Z}/hoehe.bin');np.round((bild[::2,::2]-mn)/(mx-mn)*65535).clip(0,65535).astype(np.uint16).tofile(f'{Z}/bild.bin');loch.astype(np.uint8).tofile(f'{Z}/loch.bin')
k=lambda a:cv2.resize(a.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA)
B=np.stack([k(x) for x in b]);B/=B.sum(0);U=np.round(B*255).astype(np.uint8)
cv2.imwrite(f'{Z}/misch0.png',np.dstack([U[2],U[1],U[0]]));cv2.imwrite(f'{Z}/misch1.png',np.dstack([U[5],U[4],U[3]]));cv2.imwrite(f'{Z}/misch2.png',np.dstack([(k(laub)*255).clip(0,255).astype(np.uint8),U[7],U[6]]))
cv2.imwrite(f'{Z}/gras.png',np.dstack([k(lang)*255,k(hafer)*255,k(gras)*255]).clip(0,255).astype(np.uint8))
json.dump(dict(min=mn,max=mx,n=513,h=H),open(f'{Z}/hoehe.json','w'))
print('Hoehe',round(mn,2),round(mx,2),'steil max',round(float(stei.max()),1),'Hausboden',{a['n']:a['y'] for a in HAEUSER})
# --- Fernes Land: grobes Netz bis 1700 m, dazwischen ein feiner Randstreifen (8 m) genau an der Kartengrenze; der Stufenberg als eigenes, feineres Netz darin. Nichts davon liegt ueber der Karte
def kamm(x,z,w,k,n=3):                           # Gratrauschen: scharfe Bergruecken
    s=0;a=1.;g_=0
    for i in range(n):v=1.12-np.sqrt(welle(x,z,w/2**i,k+i,9)**2*2.+.015);s=s+np.clip(v,0,1)**1.5*a;g_+=a;a*=.42
    return s/g_
def tal(x,z):w=np.arctan2(z,x);return np.maximum(np.maximum(0,np.cos(w-np.radians(20)))**3.,np.maximum(0,np.cos(w-np.radians(158)))**3.)     # 1 = Richtung der Morgen- und der Abendsonne: dort bleibt das Tal offen
def linie_fern(x,z,p):
    d=np.full(np.shape(x),1e4);y=np.zeros(np.shape(x))
    for (ax,az,ay),(bx,bz,b_) in zip(p,p[1:]):vx,vz=bx-ax,bz-az;t=np.clip(((x-ax)*vx+(z-az)*vz)/(vx*vx+vz*vz),0,1);e=np.hypot(x-ax-t*vx,z-az-t*vz);n=e<d;d=np.where(n,e,d);y=np.where(n,mix(ay,b_,t),y)
    return d,y
UNTEN=[(p[0],p[1],p[2]) for p in FLUSS if p[1]>=98];OBEN=[(84,-140,21.4),(98,-190,26),(138,-262,33),(214,-330,42),(320,-400,56)]
def land(x,z):
    r=np.hypot(x,z);t=tal(x,z);be=ss(170,950,r)*(150*kamm(x,z,760,21)+22*welle(x,z,300,31))*(1-.93*t)*(1+.55*ss(0,-900,z));hang=ss(120,430,r)*(34+15*welle(x,z,240,8))*(1-.88*t)
    y=16+be+hang+welle(x,z,110,9)*4*ss(130,260,r)*(1-.6*t)-t*ss(128,520,r)*9
    d,q=linie_fern(x,z,UNTEN);y=np.minimum(y,q-1.4+np.clip(d-5,0,1e4)*.30+ss(6,40,d)*1.5);d,q=linie_fern(x,z,OBEN);return np.minimum(y,q-1+np.clip(d-5,0,1e4)*.55)
RA=H+8.;R=np.concatenate([-np.geomspace(1700,RA,50),np.linspace(-RA,RA,55)[1:-1],np.geomspace(RA,1700,50)]);FX,FZ=np.meshgrid(R,R)
def grenze(f,x,z):return f[np.clip(((z+H)*4).round().astype(int),0,N-1),np.clip(((x+H)*4).round().astype(int),0,N-1)]           # Wert am naechsten Punkt der Karte (unten_ = Boden ohne den Berg)
def ganz(x,z,r0,a):return np.where(a<=0,r0,mix(r0,land(x,z),ss(0,170,a)))
def grund_fern(x,z):return ganz(x,z,grenze(unten_,x,z),np.maximum(np.abs(x),np.abs(z))-H)-np.clip(berg_s(x,z)*2,0,40)             # unter dem feinen Bergnetz tiefer
fs=berg_s(FX,FZ);fy=grund_fern(FX,FZ)
Fi=[];n_=len(R)
for i in range(n_-1):
    for j in range(n_-1):
        if max(abs(R[j]),abs(R[j+1]),abs(R[i]),abs(R[i+1]))<=RA+.01:continue
        if fs[i:i+2,j:j+2].min()>45:continue
        a,b_,c_,d_=i*n_+j,i*n_+j+1,(i+1)*n_+j,(i+1)*n_+j+1;Fi+=[a,c_,b_,b_,c_,d_]
u=np.unique(Fi);um=np.full(n_*n_,-1);um[u]=np.arange(len(u));V=np.stack([FX.ravel(),fy.ravel(),FZ.ravel(),0*fy.ravel(),0*fy.ravel()-1],1)[u];Fi=um[np.array(Fi)]
# Netz des Stufenbergs (nie ueber die Bergmitte hinaus, sonst haengt die oberste Flaeche auf der anderen Seite in der Luft): Ringe genau an den Kanten, jede Kante doppelt (eine fuer die Wand, eine fuer die Stufe), damit sie scharf bleibt
pw=np.concatenate([np.linspace(-1.9,-.62,46,endpoint=False),np.linspace(-.62,.62,232,endpoint=False),np.linspace(.62,1.75,42)]);ri=[(-5.,0,0.)]                                    # (Lage s, Wand?, Stufe + Anteil der Wandhoehe)
for k_ in range(B_['n']):o=k_*ST_;ri+=[(o+.001,1,k_+.02)]+[(o+WA_*v,1,k_+.02+v*.94) for v in ((.22,.5,.78) if k_<4 else (.5,))]+[(o+WA_,1,k_+.96),(o+WA_+.01,0,k_+.97),(o+(WA_+ST_)/2,0,k_+.97)]+[(o+ST_-5.4,0,k_+.97)]*(k_<4)+[(o+ST_-.02,0,k_+.97)]      # vorn trifft der Berg die Karte: dort feiner
ri+=[(B_['n']*ST_+30,0,B_['n']-.03),(B_['n']*ST_+120,0,B_['n']-.03)];BXs,BYs,BZs,BM=[],[],[],[]
for p_ in pw:
    q=np.linspace(-8,480,2400);rr=fuss(p_)-q;x_=B_['x']+rr*np.sin(p_);z_=B_['z']+rr*np.cos(p_);s_=np.maximum.accumulate(berg_s(x_,z_)+np.arange(2400)*1e-6);qq=np.interp([v[0] for v in ri],s_,q);rr=np.maximum(fuss(p_)-qq,0);BXs.append(B_['x']+rr*np.sin(p_));BZs.append(B_['z']+rr*np.cos(p_))
BX,BZ=np.array(BXs).T,np.array(BZs).T;S_=np.array([v[0] for v in ri])[:,None]*np.ones_like(BX);ausB=np.maximum(np.abs(BX),np.abs(BZ))-H
BY=berg_y(S_,BX,BZ,ganz(BX,BZ,grenze(unten_,BX,BZ),ausB));BY=np.where(S_<0,BY-4,BY);BM=np.array([v[1] for v in ri])[:,None]*np.ones_like(BX);BK=np.array([v[2] for v in ri])[:,None]*np.ones_like(BX)
nr,nw=BX.shape;o=len(V);weg_=ausB<0;V=np.vstack([V,np.stack([BX.ravel(),BY.ravel(),BZ.ravel(),BM.ravel(),BK.ravel()],1)]);I2=[]
for i in range(nr-1):
    if ri[i+1][0]-ri[i][0]<.011:continue
    for j in range(nw-1):
        if weg_[i:i+2,j:j+2].all():continue
        a,b_,c_,d_=o+i*nw+j,o+i*nw+j+1,o+(i+1)*nw+j,o+(i+1)*nw+j+1;I2+=[a,b_,c_,b_,d_,c_]
def halb(P,f):                                   # Vieleck an einer Ebene abschneiden, f >= 0 bleibt
    Q=[]
    for a,b_ in zip(P,P[1:]+P[:1]):
        u,v=f(a),f(b_)
        if u>=0:Q.append(a)
        if u*v<0:Q.append(a+(b_-a)*(u/(u-v)))
    return Q
def ausserhalb(V,F):                             # schneidet alles ab, was ueber der Karte liegt, genau an ihrer Grenze
    F=F.reshape(-1,3);x,z=V[F][...,0],V[F][...,2];m=(x.min(1)<H-1e-6)&(x.max(1)>-H+1e-6)&(z.min(1)<H-1e-6)&(z.max(1)>-H+1e-6);neu=[];num={};bleibt=F[~m]
    for t in F[m]:
        P=[V[i] for i in t];mitte=halb(halb(P,lambda p:H-p[0]),lambda p:H+p[0])
        for S in (halb(P,lambda p:p[0]-H),halb(P,lambda p:-p[0]-H),halb(mitte,lambda p:p[2]-H),halb(mitte,lambda p:-p[2]-H)):
            k=[num.setdefault(tuple(np.round(p,3)),len(num)) for p in S]
            for i in range(1,len(k)-1):neu+=[k[0],k[i],k[i+1]] if len({k[0],k[i],k[i+1]})==3 else []
    return np.vstack([V,np.array(list(num))]) if num else V,np.concatenate([bleibt.ravel(),np.array(neu,int)+len(V)])
V,F=ausserhalb(V,np.concatenate([Fi,I2]));u=np.unique(F);um=np.full(len(V),-1);um[u]=np.arange(len(u));V=V[u];F=um[F];assert len(V)<65536,len(V);V.astype(np.float32).tofile(f'{Z}/fern_v.bin');F.astype(np.uint16).tofile(f'{Z}/fern_i.bin');np.save(f'{Z}/fern_v.npy',V);np.save(f'{Z}/fern_i.npy',F);print('fern',len(V),len(F)//3,'Stufenberg bis',round(float(BY.max())),'m')
# Randstreifen: setzt den feinen Boden 8 m weit fort (je Meter ein Querschnitt), aussen genau auf den Kanten des groben Netzes. An der Grenze haengt eine Schuerze herunter, damit kein Spalt offen bleibt
import packen as pk
q=np.arange(-H,H);rx=np.r_[q,q*0+H,-q,q*0-H];rz=np.r_[q*0-H,q,q*0+H,-q];n_=len(rx);w=np.array([H,H+1.5,H+4,RA])[:,None]/H;QX,QZ=w*rx,w*rz;QY=grund_fern(QX,QZ);i0,i1=np.abs(R+RA).argmin(),np.abs(R-RA).argmin()
ax=np.where(np.abs(rz)>=np.abs(rx),np.where(rz<0,np.interp(QX[3],R,fy[i0]),np.interp(QX[3],R,fy[i1])),np.where(rx<0,np.interp(QZ[3],R,fy[:,i0]),np.interp(QZ[3],R,fy[:,i1])));QY+=(ax-QY[3])*((w*H-H)/8)**2
nah_=grenze(bild,rx,rz);l_=1+2e-4;st_=np.stack([rx*l_,rx*0+300,rz*l_],1).astype(np.float32);tr=pk.szene([(V[:,:3].astype(np.float32),F.reshape(-1,3))]).run(st_,np.broadcast_to(np.array([0,-1,0],np.float32),st_.shape).copy(),output=True);da=np.where(tr['primID']<0,-1e3,300-tr['tfar'])      # da = Stufenberg an der Grenze
ob_=np.where(da>nah_,np.minimum(da,nah_+3),nah_)-.01;QX=np.vstack([rx,rx,QX]);QZ=np.vstack([rz,rz,QZ]);QY=np.vstack([ob_,np.minimum(ob_,nah_)-1.5,QY]);tief=berg_s(QX,QZ)>6;K=[]
for i in range(n_):
    j=(i+1)%n_;K+=[i,n_+i,j,j,n_+i,n_+j]
    for r_ in (2,3,4):
        a,b_,c_,d_=r_*n_+i,r_*n_+j,(r_+1)*n_+i,(r_+1)*n_+j
        if not tief.ravel()[[a,b_,c_,d_]].all():K+=[a,b_,c_,b_,d_,c_]
RV=np.stack([QX.ravel(),QY.ravel(),QZ.ravel()],1);RV.astype(np.float32).tofile(f'{Z}/rand_v.bin');np.array(K).astype(np.uint16).tofile(f'{Z}/rand_i.bin');np.save(f'{Z}/rand_v.npy',RV);np.save(f'{Z}/rand_i.npy',np.array(K));print('Randstreifen',len(K)//3,'Dreiecke, Stufe zum Berg hoechstens',round(float(np.abs(np.where(da>-900,da-nah_,0)).max()),2))
# --- Vorschau: Relief mit Farben
F_=np.array([[.45,.43,.42],[.34,.36,.12],[.42,.24,.16],[.50,.34,.10],[.52,.30,.18],[.55,.30,.20],[.5,.47,.43],[.36,.38,.42]]);c=np.einsum('khw,kc->hwc',b,F_);c=c*(1-hafer[...,None]*.5)+hafer[...,None]*np.array([.7,.6,.25])*.5;c=mix(c,np.array([.85,.62,.12]),laub[...,None]*.35)
nn=np.dstack([-hx,np.ones_like(h),-hz]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);l=np.clip(nn@np.array([-.55,.70,.46]),0,1)*1.0+.25;c=c*l[...,None]*1.35
c=np.where((am<0)[...,None],np.array([.16,.34,.42]),c);im=(np.clip(c,0,1)**.8*255).astype(np.uint8)[...,::-1].copy();px=lambda x,z:(int((x+H)*4),int((z+H)*4))
for lv in np.arange(4,60,1):
    m=((h[:-1,:-1]<lv)!=(h[1:,:-1]<lv))|((h[:-1,:-1]<lv)!=(h[:-1,1:]<lv));im[:-1,:-1][m]=(im[:-1,:-1][m]*(.70 if lv%2==0 else .86)).astype(np.uint8)
for a in HAEUSER:
    cc,s=np.cos(np.radians(a['g'])),np.sin(np.radians(a['g']));n=np.array([-cc,s]);q=np.array([s,cc]);f=np.array([a['fx'],a['fz']]);e=[f+q*a['b']/2,f-q*a['b']/2,f-q*a['b']/2-n*a['t'],f+q*a['b']/2-n*a['t']];cv2.fillPoly(im,[np.array([px(*v) for v in e])],(50,50,170));cv2.line(im,px(*e[0]),px(*e[1]),(120,220,255),2);cv2.putText(im,a['n'][:9],px(f[0]-n[0]*a['t']/2-5,f[1]-n[1]*a['t']/2),0,.36,(255,255,255),1)
for art,x,z,r_,_ in HUETTE:cv2.circle(im,px(x,z),int(r_*4),(60,60,60),-1)
cv2.circle(im,px(TURM[0],TURM[1]),12,(30,30,220),3);cv2.polylines(im,[np.array([px(p[0],p[1]) for p in ERZBAHN])],False,(30,30,30),2)
for b_ in BRUECKEN.values():cv2.line(im,px(*b_['a']),px(*b_['b']),(60,60,200),int(b_['br']*4))
for x,z,g_ in BIRKEN:cv2.circle(im,px(x,z),6,(40,210,240),1)
import re
O=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/orte.js')).read();O=O[:O.index('TIPPS')] if 'TIPPS' in O else O
for n_,x,z in re.findall(r"id:'(\w+)'[^\n]*?x:(-?[\d.]+),z:(-?[\d.]+)",O):cv2.circle(im,px(float(x),float(z)),4,(255,255,0),-1);cv2.putText(im,n_,px(float(x)+1.3,float(z)+1),0,.34,(255,255,0),1)
for x,z,t in ((BUS['x'],BUS['z'],'Bus'),(-84,-24,'Erzhalde'),(-60,-90,'Kessel'),(90,20,'Huettenhof'),(108,66,'Schrottplatz'),(-90,44,'Weide'),(60,-90,'Wasserfall')):cv2.putText(im,t,px(x-6,z),0,.45,(80,255,255),1)
cv2.imwrite('vor/_karte.png',im)
