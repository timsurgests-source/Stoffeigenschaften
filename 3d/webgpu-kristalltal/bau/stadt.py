# Ganze Stadt aus dem Lageplan (plan.py): Markt, Salzberg, Gradierwerk, Dorf, Hof, See, Laternen, Kleinkram -> welt_roh/stadt|scan, fertig/stadt.json
# Aufruf im Arbeitsordner. SCHNELL=1 laesst die eingerechneten Schatten weg (nur zum Ansehen)
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dorf import *;from plan import *;from shapely.geometry import Point;import haeuser as hs,anlagen as an,ausbau as au,orte as ot,packen as pk,schnee
from wahrzeichen import wegweiser,gebietstafel,rundschlot
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy');hb=np.load('welt_roh/h_bild.npy');IN=np.load('welt_roh/innen.npy');SCHNELL=bool(os.environ.get('SCHNELL'));HB=json.load(open('welt_roh/hausboden.json'))   # h = begehbarer Boden, hb = gezeichneter Boden (ueber den Hallen liegt der Berg)
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
schnee.BODEN[0]=boden;T={};LAMPEN=[];INFO={'fund':{}};H_={q['n']:q for q in HAEUSER};ru=lambda p:[round(float(v),3) for v in p]
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);return T[n]
def tk(n):return T[n] if n in T else teil(n,sum(map(ord,n)))          # Teile, in die mehrere Bauwerke etwas hineinlegen (nach_k4, vor_k4 ...)
def lampe(M,*a,st=1.,**k):p=an.laterne(M,*a,**k);LAMPEN.append([*p,st]);return p
def licht(L,st):LAMPEN.extend([*ru(p),st] for p in L)                 # Lampen, die schon in ihrem Haus haengen
def front(n):q=H_[n];a=math.radians(q['g']);u=v3(math.sin(a),0,math.cos(a));return F(v3(q['fx'],HB[n],q['fz'])-u*q['b']/2,u,UP),q['b'],q['t']
def wandlampen(M,f,L,st=.8):[lampe(M,*(np.asarray(p,float)+f.w*.02),arm=tuple(f.w),st=st) for p in L]
def mast(M,*orte,st=1.):[lampe(M,x,boden(x,z),z,st=st) for x,z in orte]
tuer_=lambda f,u,v=0.:[*ru(f.p(u,v,0)),*ru(f.w)[::2]]                 # Tuer auf dem Boden: Ort, Richtung nach aussen (x,z)
TUER=INFO['tueren']={};FUND=INFO['fund'];auf=lambda x,z,y=0.:(x,boden(x,z)+y,z)
def imhaus(x,z,r=0.):                                                 # steht der Punkt in einem Haus (r = Abstand)?
    for q in HAEUSER:
        a=math.radians(q['g']);u=(math.sin(a),math.cos(a));w=(-u[1],u[0]);dx,dz=x-q['fx'],z-q['fz'];p,k=dx*u[0]+dz*u[1],dx*w[0]+dz*w[1]
        if abs(p)<q['b']/2+r and -q['t']-r<k<r:return True
    return False
def strecke(p,x,z):                                                   # Abstand zu einem Linienzug (x,z,..)
    d=1e9
    for a,b in zip(p,p[1:]):ax,az,bx,bz=a[0],a[1],b[0],b[1];l=(bx-ax)**2+(bz-az)**2;t=max(0,min(1,((x-ax)*(bx-ax)+(z-az)*(bz-az))/l)) if l>1e-9 else 0;d=min(d,math.hypot(x-ax-(bx-ax)*t,z-az-(bz-az)*t))
    return d
INFO['bahn']=[ru((x,y,z)) for x,z,y in BAHN];INFO['rutsche']=[ru((x,y,z)) for x,z,y in RUTSCHBAHN];sitz=lambda *p:an.SITZE.append(ru(p))
GESCHL,OFFEN=(.45,.07,.05),(.08,.34,.16)
# ---------- Markt, Norden: Salinenturm, Salzamt ----------
M=teil('turm',1);f,b,t=front('salinenturm');q=salinenturm(M,f);TUER['salinenturm']=tuer_(f,b/2);INFO.update(uhr=ru(q['uhr']),glocke=ru(q['glocke']),turm=ru(q['kristall']));wandlampen(M,f,[f.p(b/2+s*2.5,2.9,0) for s in (-1,1)],1.);licht(q['lampen'],.9);sitz(*(q['spitze']))
M=teil('salzamt',2);f,b,t=front('salzamt');q=salzamt(M,f);wandlampen(M,f,q['lampen'],.8)
# ---------- Nordosten: Salzlabor ----------
M=teil('salzlabor',3);f,b,t=front('salzlabor');q=salzlabor(M,f);TUER['salzlabor']=tuer_(f,q['tuer']);wandlampen(M,f,q['lampen'],1.);sitz(*f.p(b/2,q['K']['first']+.3,-t/2))
# ---------- Westen: Ionenschmiede, Siedehaus mit Schornstein ----------
M=teil('ionenschmiede',4);f,b,t=front('ionenschmiede');IS=f;q=ionenschmiede(M,tk('nach_k2'),f);TUER['ionenschmiede']=tuer_(f,b/2);wandlampen(M,f,q['lampen'],.9);licht(q['innen'],1.4);INFO.update(esse=ru(q['esse']),amboss=ru(q['amboss']));sitz(*f.p(b/2,q['K']['first']+.3,-t/2))
M=teil('siedehaus',5);f,b,t=front('siedehaus');SH=f;q=siedehaus(M,tk,f);TUER['siedehaus']=tuer_(f,8.5);wandlampen(M,f,q['lampen'],.9);licht(q['innen'],1.7);INFO.update(pfanne=ru(q['pfanne']),feuer=[ru(p) for p in q['feuer']],haube=ru(q['first']))
lp=leitprobe(M,F(f.p(5.0,.02,-2.0),f.u,UP));FUND['leitet']=ru(lp[0]);INFO['leitlampe']=ru(lp[1])
q=F(f.p(12.6,.02,-1.5),f.u,UP);tisch(M,q,1.3,.7,.84,(1.0,.80,.62));INFO['eindampf']=ru(kochstelle(M,q.ab(0,.84,0)))                                   # Tisch fuer "Meerwasser eindampfen"
S,N_,R=seiten(f,b,t);hs.holzstapel(M,F(S.p(0,0,.10),S.u,UP),3.0,11.5,1.9);hs.holzstapel(M,F(R.p(0,0,.10),R.u,UP),2.,7.,1.5);rundschlot(M,auf(KAMIN[0],KAMIN[1],-.2),KAMIN[3],KAMIN[2],.86);wehe(M,N_,.6,t-.6,1.2,.6,.05)
# ---------- Osten: Waagehaus, Gitterwerk ----------
M=teil('waagehaus',6);f,b,t=front('waagehaus');q=waagehaus(M,f);TUER['waagehaus']=tuer_(f,q['tuer']);wandlampen(M,f,q['lampen'],.8);INFO['waage']=ru(q['waage']);sitz(*f.p(b/2,q['K']['first']+.3,-t/2))
M=teil('gitterwerk',61);f,b,t=front('gitterwerk');GW=f;q=gitterwerk(M,f);TUER['gitterwerk']=tuer_(f,b/2);wandlampen(M,f,q['lampen'],.9);licht(q['innen'],1.2);INFO['gittertisch']=ru(q['tisch'])
# ---------- Sueden: Salzladen, Gasthof ----------
M=teil('salzladen',7);f,b,t=front('salzladen');q=salzladen(M,f);wandlampen(M,f,q['lampen'],.8);licht(q['innen'],1.1);FUND.update({k:ru(q[k]) for k in ('etikett','kristall','schmelz')});sitz(*f.p(b/2,q['K']['first']+.3,-t/2))
M=teil('gasthof',71);f,b,t=front('s1');q=gasthof(M,f);wandlampen(M,f,q['lampen'],.8)
# ---------- Marktplatz: Sockel, Marktstand, Schlitten, Schneefelder ----------
M=teil('markt',8);y=Y_MARKT;g_=sockel(M,(GITTER[0],y,GITTER[1]));INFO['gitter']=ru((GITTER[0],y+g_,GITTER[1]));WS=wundersalz(M,STAND[0],y,STAND[1],180);INFO['stand']=ru(WS.p(1.3,1.,.3))
for p in MARKTSCHNEE:schneefeld(M,unary_union([Point(x,z).buffer(r) for x,z,r in p]).buffer(1.2).buffer(-1.2),.17)
for x,z,g in ((-5.2,6.6,225),(5.2,6.6,315),(5.2,-2.6,45),(-5.2,-2.6,135),(-19.9,-1.6,0),(19.9,3.4,180),(5.2,18.6,270)):an.bank_(M,x,y,z,g);leiste(M,rahmen(x,y,z,g).p(-.95,.47,-.22),rahmen(x,y,z,g).p(.95,.47,-.22),.34,.07)
schneemann(M,12.9,y+.13,10.4,200,1.05);schneemann(M,14.5,y+.12,9.8,215,.7,'muetze');[salzwuerfel(M,F(v3(x,y+s,z),ein(v3(math.cos(a),0,math.sin(a))),UP),s,s,s,to,.03) for x,z,s,a,to in ((-14.4,-13.0,.62,.4,ROSA),(-13.3,-13.7,.42,1.1,HELLROSA),(-15.4,-12.3,.34,.1,HELLROSA),(-14.0,-12.0,.24,.7,KLAR))]
rodel(M,*auf(17.4,16.9),110);an.karre(M,*auf(-18.4,8.4),70)
# ---------- Salzberg: Portale, Stollen, Hallen, Rutsche, Kanzel, Verladung ----------
RO,RU=wandpunkt(0,BERGWERK,x=8.35)[1]-.45,wandpunkt(1,KAVERNE,x=-46.3)[1]-.45
M=teil('stollen_o',10);L,_=stollen(M,OBEN,MUND,RO,boden,'BERGWERK',seed=5);licht(L,.50);erzgleis(M,BAHN)
M=teil('stollen_u',11);L,_=stollen(M,UNTEN,MUND,RU,boden,'SALZKAVERNE',seed=6,bohlen=True);licht(L,.55);rohrleitung(M,[(-47.75,14.30,RU-.2),(-47.52,14.32,-72.),(-47.44,14.32,-67.),(-47.44,14.32,-61.4),(-48.3,14.32,-60.6)],.085)
M=teil('bergwerk',12);BW=bergwerk(M,boden,IN);licht(BW['licht'],.95)
M=teil('kaverne',13);KV=kaverne(M,boden,IN);licht(KV['licht'],1.7)
M=teil('rutsche',14);licht(rutsche(M,wandpunkt(0,BERGWERK,z=-91.,nord=True)[0]+.45,wandpunkt(1,KAVERNE,z=-93.)[0]-.45),.42)
M=teil('verladung',15);licht([verladung(M,boden)],.8);M=teil('kanzel',16);licht([kanzel(M,boden)],.7);FUND['stollen']=ru((6.35,17.0+1.5,-60.8))
# ---------- Gradierwerk, Soleleitung, Solebecken ----------
M=teil('gradierwerk',17);q=gradierwerk(M,tk,boden);GR=q;[lampe(M,*(np.asarray(p,float)+v3(d*.02,0,0)),arm=(d,0,0),st=.9) for p,d in zip(q['lampen'],(1,1,-1,-1))];licht(q['innen'],.7);INFO['steg_gradier']=ru(q['steg']);FUND['gradier']=ru((-58.0,boden(-58.,10.)+1.3,10.))
M=teil('soleleitung',18);[solerinne(M,tk,p,boden) for p in SOLELEITUNG];M.rohr([(-49.2,14.42,-58.4),(-49.2,14.42,-57.7)],.10,'planken',(.8,.62,.5),n=9)
M=teil('kurpark',19);q=solebecken(M,tk,boden);INFO.update(pilz=ru(q['pilz']),becken=[*ru(q['mitte']),BECKEN[2],BECKEN[3]])
for x,z,g in ((-79.4,-8.4,135),(-82.4,-9.2,115),(-91.6,-7.3,60),(-94.,14.4,320),(-88.4,15.4,280),(-79.6,14.2,235)):liege(M,*auf(x,z),g)
for x,z,g in ((-97.2,-1.,180),(-97.2,6.6,180),(-84.9,-11.6,90),(-84.9,17.8,270),(-73.6,-9.2,90),(-73.6,15.6,270)):an.bank_(M,*auf(x,z),g)
# ---------- Dorf ----------
M=teil('dorf_sued',20);f,b,t=front('praxis');q=praxis(M,f);TUER['praxis']=tuer_(f,q['tuer']);wandlampen(M,f,[f.p(8.6,2.75,0),f.p(11.4,2.75,0)],.8)
def dorf(M,*L):
    for n in L:f,b,t=front(n);K=wohnhaus(M,n,f,b,t,boden,sum(map(ord,n))*7);s=1 if K['tu']<b/2 else -1;wandlampen(M,f,[f.p(K['tu']+s*1.0,2.55,0)],.6);INFO.setdefault('haustueren',[]).append(tuer_(f,K['tu']));sitz(*f.p(b/2,K['first']+.3,-t/2))
dorf(M,'n1','n4');M=teil('dorf_see',21);dorf(M,'n2','n3','n5');M=teil('dorf_west',22);dorf(M,'w1','w2');M=teil('dorf_ost',23);dorf(M,'e1','e2','e3','e4');M=teil('dorf_sw',24);dorf(M,'m1','m2','m3');M=teil('dorf_so',25);dorf(M,'m4','m5')
# Fahrzeuge an der Hauptstrasse
M=teil('fahrzeuge',26);f=F(v3(5.0,boden(5.,32.4),32.4),ein(v3(0,boden(5.,26.)-boden(5.,32.4),-6.4)),UP);f=F(f.o,f.u,ein(np.cross(np.cross(f.u,UP),f.u)));FUND['streu']=ru(streuwagen(M,f)+v3(0,.4,.2))
f=F(v3(5.3,boden(5.3,36.6),36.6),ein(v3(0,boden(5.3,43.)-boden(5.3,36.6),6.4)),UP);f=F(f.o,f.u,ein(np.cross(np.cross(f.u,UP),f.u)));q,l=krankenwagen(M,f);FUND['infusion']=ru(q);licht([l],.35)
# ---------- Bernds Hof ----------
M=teil('hof',27);f,b,t=front('hof');q=scheune(M,f);TUER['hof']=tuer_(f,b/2);licht(q['innen'],.9);wandlampen(M,f,q['lampen'],.9);dorf(M,'hofhaus');silo(M,SILO[0],boden(*SILO[:2]),SILO[1],SILO[2],SILO[3]);ortsschild(M,*auf(67.4,5.6),0,'BERNDS HOF')
x,z=64.3,22.6;f=F(v3(x,boden(x,z),z),(0,0,-1),UP);q=eisprobe(M,f);INFO['eisprobe']=[ru(p) for p in q]
M=teil('weide_',28);x0,x1,z0,z1=WEIDE;holzzaun(M,[(x0,z0),(x1,z0),(x1,z1),(x0,z1),(x0,24.9)],boden);holzzaun(M,[(x0,22.6),(x0,z0)],boden);f=F(v3(x1-1.,boden(x1-3.,31.),28.6),(0,0,1),UP);raeufe_unterstand(M,f);trog(M,*auf(92.4,35.6),90)
FUND['leckstein']=ru(leckstein(M,*auf(89.3,27.0),0));FUND['duenger']=ru(duengersaecke(M,*auf(80.,45.2),270));[heuballen(M,F(v3(*auf(x,z)),ein(v3(math.cos(a),0,math.sin(a))),UP),0,j*.5,0) for x,z,a,j in ((95.6,20.2,.3,0),(96.9,20.6,.1,0),(96.2,20.4,.25,1))]
holzzaun(M,[(54.,45.),(66.,44.6),(78.,44.6)],boden);holzzaun(M,[(82.4,44.8),(97.,45.)],boden)
# ---------- See: Bootshaeuser, Steg, Eisbahn ----------
M=teil('see',29)
for i,n in enumerate(('b1','b2','b3')):f,b,t=front(n);bootshaus(M,f,b,t,boden,((.95,.42,.30),(.92,.74,.52),(.50,.62,.70))[i],40+i);wandlampen(M,seiten(f,b,t)[2],[seiten(f,b,t)[2].p(b*.3-.95,2.45,0)],.6)
sx,sz0,sz1,sb=STEG;INFO['steg']=[sx,sz0-.8,sz1,3.0,sb];bohlensteg(M,[(sx,sz0-.8),(sx,sz1)],sb,3.0,(.90,.78,.68),2.4,(0,0),2.6);[lampe(M,x,3.0,z,st=.9) for x,z in ((sx-sb+.14,sz0+1.),(sx+sb-.14,sz0+10.),(sx-sb+.14,sz1-.4))];eistafel(M,-22.2,boden(-22.2,96.),96.,100)
ex,ez,ea,eb=EISBAHN
for s,g in ((-1,180),(1,0)):hockeytor(M,ex+s*14.5,Y_EIS,ez,g)
MASTEN=[(ex+math.cos(a)*(ea+.6),ez+math.sin(a)*(eb+.5)) for a in (-2.62,-1.98,-1.17,-.52,.55,1.2,1.95,2.6)];OB=[lichtmast(M,x,max(Y_EIS,boden(x,z)),z) for x,z in MASTEN];[schneehaufen(M,x,z,1.1,.45,a) for x,z,a in ((-41.,94.6,.2),(-36.4,94.0,1.),(-15.6,97.6,.4))]
[stelle(M,ruderboot,x,boden(x,z)+.42,z,g) for x,z,g in ((29.4,91.2,70),(27.0,90.2,82))];[M.balken((x-.9,boden(x,z)+.14,z+d),(x+.9,boden(x,z)+.14,z+d),.18,.24,tint=BRAUN*1.6) for x,z in ((29.4,91.2),(27.0,90.2)) for d in (-1.1,1.1)]
# ---------- Laternen: erst die gesetzten, dann entlang aller Wege abwechselnd links und rechts ----------
M=teil('laternen',30);L1=[(-6.9,-6.6),(6.9,-6.6),(-6.9,10.2),(6.9,10.2),(-17.8,-2.4),(-18.6,6.6),(18.2,-1.4),(18.4,5.6),(-4.2,18.8),(4.4,20.6),(-9.4,-17.2),(27.6,-56.0),(-41.2,-52.4),(-74.4,-7.4),(-74.4,13.4),(-96.6,-7.2),(-96.6,13.2),(-85.,-12.4),(-85.,18.6),(64.6,11.2),(78.8,16.4),(63.2,25.),(87.8,22.6),(33.6,86.2),(47.4,86.6),(-13.4,83.8),(-20.4,95.)];mast(M,*L1,st=1.1);LP=list(L1)+[(l[0],l[2]) for l in LAMPEN]
for p in WEGE:
    P=[(a,c) for a,c,_ in kurve(p['p'],8)];s=0.;seite=1;ziel=7. if p['art']==0 else 9.
    for a,b in zip(P,P[1:]):
        l=math.dist(a,b);s+=l
        if s<ziel:continue
        d=((b[0]-a[0])/l,(b[1]-a[1])/l);o=p['b']+.42;x,z=b[0]-d[1]*o*seite,b[1]+d[0]*o*seite
        if max(abs(x),abs(z))>112 or imhaus(x,z,.75) or z<MUND+2.6 or strecke(BAHN,x,z)<1.9 or min(math.dist((x,z),q) for q in LP)<8.2 or any(strecke([(u,w) for u,w,_ in q['p']],x,z)<q['b']+.25 for q in WEGE) or abs(boden(x,z)-boden(*b))>.7 or any(math.dist((x,z),(u,w))<1.2 for u,w,_,_ in BAEUME) or 3.6<x<6.9 and 24<z<45 or MARKT[0]<x<MARKT[1] and MARKT[2]<z<MARKT[3]:continue
        mast(M,(x,z));LP.append((x,z));s=0.;seite=-seite;ziel=13. if p['art']==0 else 16.
# ---------- Kleinkram ----------
M=teil('klein',31)
for x,z,g in ((-3.75,46.,180),(3.9,51.6,0),(-3.9,58.6,180),(-33.6,4.9,270),(-53.,4.9,270),(34.6,-1.4,90),(49.,5.,270),(62.,4.9,270),(-28.,82.6,270),(-48.,83.6,270),(24.,76.4,90),(52.,84.6,270),(14.6,75.6,270),(-2.,-46.4,90),(-53.4,-14.,0),(-54.4,20.,0),(-36.,52.,45),(57.6,90.6,270)):an.bank_(M,*auf(x,z),g);k=rahmen(*auf(x,z),g);leiste(M,k.p(-.95,.47,-.22),k.p(.95,.47,-.22),.34,.07)
au.haltestelle(M,*auf(8.2,76.6),0);wegweiser(M,*auf(-4.3,32.9),'KRISTALLTAL','SALINENTURM \u00b7 SALZLABOR \u00b7 BERGWERK',(('IONENSCHMIEDE',-23,-10),('SIEDEHAUS',-23,15),('GRADIERWERK',-58,2),('SALZKAVERNE',-46,-20),('WAAGEHAUS',23,-9),('GITTERWERK',23,13),('BERNDS HOF',72,20)))
for x,z,g,t_ in ((-42.6,-53.4,75,'SALZKAVERNE'),(12.6,-50.2,70,'BERGWERK')):gebietstafel(M,rahmen(*auf(x,z),g),t_,('Vorsicht! Hier leben','wilde Stoffmon.'))
for x,z,g in ((-14.8,43.6,60),(21.6,43.4,200),(-59.8,4.9+3.,120),(36.4,8.4,30),(-30.4,72.6,90),(47.6,72.4,90)):vogelhaus(M,*auf(x,z),g)
schneemann(M,*auf(-16.6,73.4),100,.95);schneemann(M,*auf(33.2,72.6),70,1.);schneemann(M,*auf(-37.6,-4.4),40,.85,'muetze');[rodel(M,*auf(x,z),g) for x,z,g in ((-15.2,73.9,40),(-11.2,86.4,120),(-36.2,-4.9,10))]
for P in ([(-15.4,36.),(-20.4,36.4),(-20.6,44.4),(-14.4,45.)],[(14.6,53.4),(19.4,53.6),(19.6,63.),(14.4,63.4)],[(-37.,-12.6),(-51.6,-12.8),(-52.,-3.6)],[(36.2,-12.6),(74.,-12.8)],[(-55.6,17.),(-44.6,17.2)],[(38.4,16.2),(50.,16.)],[(-17.4,64.4),(-30.4,64.8)],[(20.4,64.6),(47.,64.2)]):holzzaun(M,P,boden,.92,2.0)
for x,z,r,h_ in ((-3.7,22.6,1.3,.65),(4.0,48.4,1.1,.5),(-3.8,60.9,1.2,.6),(3.9,66.,1.,.5),(-27.,5.2,1.2,.6),(-41.,-1.,1.1,.5),(30.,-1.8,1.2,.6),(38.,4.9,1.1,.5),(-24.,84.2,1.3,.6),(20.,76.4,1.1,.55),(-68.,-4.2,1.,.45),(70.,8.,.1,.1),(66.2,8.4,1.2,.6),(75.6,9.6,1.3,.65),(27.6,-47.,1.4,.7)):schneehaufen(M,x,z,r,h_,x)
for n,s,u0,u1,ho_ in (('salzamt','N',2.,7.,1.2),('waagehaus','S',2.,7.,1.1),('s1','R',2.,8.,1.3),('praxis','R',2.,6.,1.1)):f,b,t=front(n);f=dict(zip('SNR',seiten(f,b,t)))[s];hs.holzstapel(M,F(f.p(0,0,.10),f.u,UP),u0,u1,ho_)
for n,l in (('salzamt','SNR'),('salzlabor','SNR'),('ionenschmiede','SNR'),('waagehaus','NR'),('gitterwerk','SNR'),('salzladen','SNR'),('s1','SN')):
    f,b,t=front(n)
    for c,g in zip('SNR',seiten(f,b,t)):
        if c in l:wehe(M,g,.5,(b if c=='R' else t)-.5,1.1,.55,.05)
# ---------- Bus ----------
M=teil('bus',32);bz=BUS['z'];p0,p1=v3(BUS['x']+3.4,boden(BUS['x']+3.4,bz),bz),v3(BUS['x']-3.4,boden(BUS['x']-3.4,bz),bz);f=F(p0,p1-p0,UP);f=F(p0,f.u,np.cross(np.cross(f.u,UP),f.u));au.bus(M,f);[LAMPEN.append([*f.p(6.62,1.0,s*.74).tolist(),.3]) for s in (-1,1)]
# ---------- Was sich mit den Kapiteln aendert: vor_k<n> bis zum Abschluss, nach_k<n> danach ----------
M=tk('vor_k1');tafel_frei(M,*auf(19.4,-46.6),250,('F\u00d6RDERUNG','RUHT'),1.5,GESCHL,1.5);schlitten(M,8.6,y+.02,-13.6,20,voll=False)
M=tk('nach_k1');tafel_frei(M,*auf(19.4,-46.6),250,('GL\u00dcCK AUF',),1.5,OFFEN,1.5);schlitten(M,8.6,y+.02,-13.6,20);[kiste(M,*auf(x,z),g,.8,.6,.45,('salzfels',ROSA,SALZ)) for x,z,g in ((24.2,-18.6,80),(24.3,-17.5,95),(10.6,-19.2,5))]
M=tk('vor_k2');tafel(M,IS.ab(0,0,-.42),7.5,2.2,'GESCHLOSSEN',GESCHL)
M=tk('nach_k4');M=tk('vor_k4')
M=tk('vor_k5');standschild(M,WS,'WUNDERSALZ!');[schneehaufen(M,x,z,r,h_,z) for x,z,r,h_ in ((-2.7,24.6,.9,.4),(2.5,41.,.8,.35),(-2.6,53.6,.9,.42),(2.7,61.6,.9,.4),(-2.5,71.,.8,.36))]
M=tk('nach_k5');standschild(M,WS,'IODSALZ',(.07,.22,.36));kakaostand(M,-17.4,boden(-17.4,86.4),86.4,150)
for i in range(8):j=(i+1)%8;i!=2 and au.wimpel(M,OB[i],OB[j],.55,.62)
for a,b,d in (((-6.4,14.8,-13.2+.2),(-15.6,13.4,-19.9),.6),((6.4,14.8,-13.),(12.6,13.6,-19.9),.6),((-6.,13.0,30.6),(7.2,13.0,30.),.9),((-4.5,12.6,49.),(4.5,12.4,56.),.7),((-22.9,14.6,3.),(-22.9,14.6,-2.6),.6)):au.wimpel(M,a,b,d)
# ---------- bewegte Einzelteile (im Ursprung gebaut) ----------
zeiger(teil('uhr_gross',42),1.30,.10);zeiger(teil('uhr_klein',43),.90,.13);glocke_(teil('glocke',44));waagebalken(teil('waagebalken',45));erzwagen(teil('wagen',47));erzwagen(teil('wagen_leer',47),voll=False);ot.truhe(teil('truhe_unten',54));ot.truhe(teil('truhe_deckel',55),'oben');ruderboot(teil('boot',56))
for n in ('schale_l','schale_r'):waagschale(teil(n,46))
block(T['schale_l'],(0,-2.72,0),.21,(.62,.63,.66),'Mg','eisen',BLANK);block(T['schale_r'],(0,-2.72,0),.27,(1.42,1.42,1.40),'MgO','putz',0);M=teil('schale_o',48);M.dreh((.30,-2.72,.18),[(0,0),(.13,0),(.14,.03),(.14,.44),(.10,.54),(.05,.58),(.05,.66),(0,.66)],14,'putz',(.10,.30,.95),extra=LACK);M.dreh((.30,-2.06,.18),[(.055,0),(.055,.05),(0,.05)],10,'kupfer',MESS,extra=BLANK);schrift(M,F(v3(.30,-2.46,.18),v3(1,0,0),UP),'O\u2082',0,0,.13,'putz',(1.5,1.5,1.45),w=.142,d=.004,font='DejaVuSans-Bold')      # Sauerstoff aus der Luft: kommt nach Kapitel 4 auf die linke Schale
ionenpaar(teil('ionenpaar',50));[marktgitter(teil(f'gitter{j}',51+j),j) for j in range(3)]
M=teil('eis_block',57);M.trocken=1.;salzwuerfel(M,F(v3(0,.13,0),v3(1,0,0),UP),.17,.13,.14,(1.05,1.22,1.36),.035,FROST);M=teil('eis_pfuetze',58);M.trocken=1.;kr=[(math.cos(a)*(.21+.02*math.sin(3*a)),math.sin(a)*(.17+.02*math.cos(4*a))) for a in np.linspace(0,2*math.pi,24,endpoint=False)];M.add([(0,0,0)]+[(x,0,z) for x,z in kr],(0,1,0),[(0,0)]+kr,sum([[0,(i+1)%24+1,i+1] for i in range(24)],[]),'schnee',(.55,.60,.62),extra=WASSER)
M=teil('koch_wasser',59);M.trocken=1.;M.add([(0,0,0)]+[(math.cos(a)*.125,0,math.sin(a)*.125) for a in np.linspace(0,2*math.pi,24,endpoint=False)],(0,1,0),[(0,0)]*25,sum([[0,(i+1)%24+1,i+1] for i in range(24)],[]),'schnee',(.55,.62,.64),extra=WASSER)
M=teil('koch_salz',60);M.trocken=1.;M.dreh((0,0,0),[(.115,.022),(.10,.012),(.07,.012),(.03,.016),(0,.017)],16,'schnee',(1.35,1.34,1.32));r_=np.random.default_rng(3);[salzwuerfel(M,zufallsrahmen(r_,(math.cos(a)*q,.018+q*.05,math.sin(a)*q),UP,.5),s,s,s,KLAR,0) for a,q,s in zip(r_.uniform(0,6.28,26),r_.uniform(.0,.10,26),r_.uniform(.004,.010,26))]
URSPRUNG=('uhr_gross','uhr_klein','glocke','waagebalken','schale_l','schale_r','schale_o','wagen','wagen_leer','truhe_unten','truhe_deckel','boot','ionenpaar','gitter0','gitter1','gitter2','eis_block','eis_pfuetze','koch_wasser','koch_salz','becken_wasser')
INFO['lose']=list(URSPRUNG);FREI=(*URSPRUNG,'sole_pfanne')                                        # werfen keine eingerechneten Schatten; sole_pfanne steht aber schon an ihrem Platz
# ---------- Eiszapfen an allen Traufen ----------
M=teil('zapfen',33);[traufzapfen(M,*q) for q in schnee.ZAPFEN]
# ---------- gescannte Modelle (scan_roh/, Texturen in scan_tex.py): S = Teile fuer scan.netz ----------
S={};json.dump(hs.KAESTEN,open('welt_roh/kaesten.json','w'))
if not os.environ.get('OHNESCAN'):
    from kulisse import kulisse,GEFAESSE;kulisse(S,boden,h,T,FREI)
    for a,x,y,z,g,s,t in GEFAESSE:ot.fass(T['klein'],x,y,z,g,s) if a=='fass' else ot.eimer(T['klein'],x,y,z,g,s,t)
T={k:m for k,m in T.items() if len(m.daten()['I'])}
D={k:m.daten() for k,m in T.items()};wechsel=lambda k:next((w for w in k.replace('s:','').split(':') if w[:4] in('vor_','nach')),'')
for k,q in S.items():D['s:'+k]=dict(P=np.concatenate(q['P']).astype(np.float32),N=np.concatenate(q['N']).astype(np.float32),UV=np.concatenate(q['UV']).astype(np.float32),T=np.concatenate(q['T']).astype(np.float32),L=np.concatenate(q['L']),X=np.concatenate(q['X']),Z=np.concatenate(q['Z']),I=np.concatenate(q['I']))
# Fuer src/effekte.js: Dachtraufen, von denen Schnee rutscht, und Stellen, an denen es tropft (Eiszapfen an Markt und Hauptstrasse, Decken im Salzberg)
r_=np.random.default_rng(8);INFO['traufen']=[[*ru((a[0],a[2],b[0],b[2],a[1]))] for a,b,*_ in schnee.ZAPFEN if np.linalg.norm(a-b)>5 and abs(a[1]-b[1])<.2 and 3.4<a[1]-boden(*(a+b)[::2]/2)<12];INFO['tropf']=[]
for a,b,*_ in schnee.ZAPFEN:
    if abs(a[0])<30 and -24<a[2]<80:
        for t in r_.uniform(0,1,int(np.linalg.norm(a-b)/2.6)):p=a+(b-a)*t-UP*.34;INFO['tropf'].append([*ru(p),round(float(p[1]-boden(p[0],p[2])),2),0])
for n_,k_ in (('kaverne',30),('bergwerk',12)):
    q=D[n_];i=np.where((q['N'][:,1]<-.55)&(q['P'][:,1]>q['P'][:,1].min()+4.5))[0]
    for p in q['P'][r_.choice(i,k_,False)]:y=max(boden(p[0],p[2]),SOLESEE['y'] if n_=='kaverne' else 0);INFO['tropf'].append([*ru(p),round(float(p[1]-y),2),1])
INFO['tropf']=[t for t in INFO['tropf'] if 2<t[3]<12];print('Traufen',len(INFO['traufen']),'Tropfen',len(INFO['tropf']))
print('gebaut',round(time.time()-t0,1),'s; Dreiecke',{k:len(d['I']) for k,d in D.items()},'gesamt',sum(len(d['I']) for d in D.values()),'Laternen',len(LAMPEN))
def bodennetz():
    s=hb[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1))[~np.load('welt_roh/loch.npy')[1:-1:2,1:-1:2]];I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I   # ohne die Oeffnungen an den Mundloechern
FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k)]+[bodennetz()]
BERGTEILE=('stollen_o','stollen_u','bergwerk','kaverne','rutsche')
def rechne(a):                                    # Himmelslicht und Laternenlicht fuer ein Stueck
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];A,g_=pk.himmelsicht(s,P,N,K=40);i=P[:,2]<-59.3
    if k[0] in BERGTEILE and i.any():A[i],g_[i]=pk.himmelsicht(s,P[i],N[i],K=40,weit=4.5,rueck=1.)      # im Berg gibt es keinen Himmel: dort steht in A nur, wie verwinkelt die Stelle ist
    return k,A,g_,pk.lampenlicht(s,P,N,LAMPEN)
rechne.s={}
if __name__=='__main__':
    schatten=(np.dstack([np.zeros((1024,1024)),np.zeros((1024,1024)),np.ones((1024,1024))])*255).astype(np.uint8)
    if not SCHNELL:
        auf=[]
        for k,d in D.items():
            if k in URSPRUNG:continue
            P=pk.innen(d['P'],d['I'],N=d['N']);n=len(P)
            for a in range(0,n,9000):auf.append(((k,a),P[a:a+9000],d['N'][a:a+9000]))
        g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);Hh=cv2.remap(hb.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)   # Boden: 0,25-m-Raster in der Naehe von Bauten
        nah=np.zeros((1024,1024),np.uint8)
        for k,d in D.items():
            if k not in FREI and not wechsel(k):p=d['P'];nah[np.clip(((p[:,2]+128)*4).astype(int),0,1023),np.clip(((p[:,0]+128)*4).astype(int),0,1023)]=1
        nah=cv2.dilate(nah,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
        for l in LAMPEN:nah|=(X-l[0])**2+(Z-l[2])**2<196
        zi,xi=np.where(nah);gz,gx=np.gradient(Hh,.25);bn=np.stack([-gx[zi,xi],np.ones(len(zi)),-gz[zi,xi]],1);bn/=np.linalg.norm(bn,axis=1,keepdims=True);bp=np.stack([X[zi,xi],Hh[zi,xi]+.03,Z[zi,xi]],1)
        for a in range(0,len(bp),20000):auf.append((('boden',a),bp[a:a+20000],bn[a:a+20000]))
        with Pool(4) as p:erg=dict((k,(a,g_,e)) for k,a,g_,e in p.imap_unordered(rechne,auf,chunksize=1))
        ao=np.ones(len(bp),np.float32);la=np.zeros(len(bp),np.float32)
        for (k,a),(x,g_,e) in erg.items():
            if k=='boden':ao[a:a+len(x)]=x;la[a:a+len(x)]=e
            else:d=D[k];d.setdefault('A',np.ones(len(d['P']),np.float32))[a:a+len(x)]=x;d.setdefault('E',np.zeros(len(d['P']),np.float32))[a:a+len(x)]=e;d.setdefault('G',np.ones(len(d['P']),np.float32))[a:a+len(x)]=g_
        for k,d in D.items():
            if 'G' in d:d['A']=pk.fuellen(d['I'],d['A'],d.pop('G'))
        sA=np.ones((1024,1024),np.float32);sL=np.zeros((1024,1024),np.float32);sA[zi,xi]=ao;sL[zi,xi]=la;sA=cv2.GaussianBlur(sA,(3,3),.7)
        if os.path.exists('welt_roh/baumschatten.npy'):sA*=np.load('welt_roh/baumschatten.npy')
        schatten=(np.dstack([np.zeros_like(sA),np.sqrt(np.clip(sL,0,1)),np.clip(sA,0,1)])*255).astype(np.uint8)
    os.makedirs('fertig/gelaende',exist_ok=True);cv2.imwrite('fertig/gelaende/schatten.webp',schatten,[cv2.IMWRITE_WEBP_QUALITY,88])
    # Was in den offenen Haeusern steht, sieht man nur durch Tor und Fenster: eigene Teile <haus>_i ohne Schattenwurf, die schon in der Naehe grober werden (src/netze.js)
    for n in ('salzlabor','ionenschmiede','siedehaus','waagehaus','gitterwerk','salzladen'):
        d=D[n];f,b,t=front(n);q=d['P']-f.o;u,v,w=q@f.u,q@f.v,q@f.w;drin=((u>.24)&(u<b-.24)&(w<-.24)&(w>-t+.24)&(v<6.4))[d['I']].all(1)
        for m,maske in ((n+'_i',drin),(n,~drin)):I=d['I'][maske];i,neu=np.unique(I,return_inverse=True);D[m]={**{k:v_[i] for k,v_ in d.items() if k!='I'},'I':neu.reshape(-1,3).astype(np.uint32)}
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[ru(q) for q in an.SITZE],schlote=hs.SCHLOTE,lampen=[ru(l) for l in LAMPEN],**INFO),open('fertig/stadt.json','w'));print('fertig',round(time.time()-t0,1),'s','(ohne Schatten)' if SCHNELL else '')
