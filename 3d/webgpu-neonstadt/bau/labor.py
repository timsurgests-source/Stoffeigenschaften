# Elementlabor im ersten Stock: helle Glasfliesen, dunkelblaue Waende, Edelstahl, Leuchtroehren und ein breites Fenster zur grossen Tafel. Eigene Koordinaten (x vom Fenster in den Raum, y hoch, z nach links im Blick, Boden y=0, Tischplatte y=0,90)
# Rechnet das Licht je Punkt fest ein: A = Licht der Stadt durch das Fenster, Z = zurueckgeworfenes direktes Licht, E = Roehren und Lampen (jeweils mit fuenf Reflexionen)
import os,sys,json,math,time,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import netz;from netz import *;import packen as pk
from bauten import kreis
from ausbau import haut,schrift
XT,ZW,H=7.0,3.1,3.5;TX,TB,TL,TH,LY=1.60,.96,2.7,.90,2.27                       # Raum: Tiefe, halbe Breite, Hoehe · Tisch: Mitte x, Breite, Laenge, Hoehe, Lampe darueber
FZ,FU,FO,FR,WD=2.6,.96,3.06,.24,.32;SPROSSEN=(-1.56,-.52,.52,1.56);KAEMPFER=2.52   # Fenster: halbe Breite, Unter- und Oberkante, Eckenradius, Wandtiefe
# Art: 0/64-127 Textur (64 + Metallanteil), 1 glatt, 2 matt, 3 Lampe, 4 Schreibtafel, 5 Lack, 6 Wandfliesen, 7 Boden, 8 Tischplatte, 9 Leuchtroehre, 10 leuchtende Loesung, 128-191 nur Farbe mit Metallanteil
GLANZ,MATT,LICHT,TAFEL,LACK,WANDFL,BODENFL,PLATTE,ROEHRE,SAFT,METALL=1,2,3,4,5,6,7,8,9,10,128
rs=np.random.default_rng(5);R=Netz();R.rng=np.random.default_rng(8);LAMPEN=[]
FLIESE=(.46,.60,.62);BLAU=(.15,.23,.38);STAHL=(.045,.052,.058);EDEL=(.56,.57,.59);WEISS=(.62,.65,.66);GRAU=(.20,.23,.25);MESSING=(.78,.55,.24);SCHWARZ=(.02,.021,.024)
XENON=(.42,.80,1.65);KALT=(1.25,1.45,1.62);ROSA=(1.7,.30,.95);ORANGE=(1.8,.50,.12)
fw=F((0,0,ZW),(0,0,-1),(0,1,0));fs=F((XT,0,ZW),(-1,0,0),(0,1,0));fn=F((0,0,-ZW),(1,0,0),(0,1,0));fo=F((XT,0,-ZW),(0,0,1),(0,1,0));fb=F((0,0,ZW),(1,0,0),(0,0,-1));fd=F((0,H,-ZW),(1,0,0),(0,0,1))
eisen=lambda f,*a,c=STAHL,me=30,**k:R.kasten(f,*a,'putz',c,extra=METALL+me,**k)
lack=lambda f,*a,c=WEISS,**k:R.kasten(f,*a,'putz',c,extra=LACK,**k)
rohr=lambda p,r,c=EDEL,n=10,me=60:R.rohr(p,r,'putz',c,n=n,extra=METALL+me)
roehre=lambda p,r,c=XENON,n=8:R.rohr(p,r,'putz',c,n=n,extra=ROEHRE)
def weg(p,r=.05,n=4):                                                  # Rohrweg mit runden Ecken
    p=[np.asarray(q,float) for q in p];o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        s=b+ein(a-b)*r;e=b+ein(c-b)*r;o+=[s*(1-t)**2+b*2*t*(1-t)+e*t*t for t in np.linspace(0,1,n+1)]
    return o+[p[-1]]
def lampen(a,b,n,st):LAMPEN.extend((*(np.asarray(a,float)*(1-t)+np.asarray(b,float)*t),st) for t in ((i+.5)/n for i in range(n)))
# ---------- Huelle ----------
fenster=Box(ZW-FZ,FU,ZW+FZ,FO).buffer(-FR).buffer(FR,quad_segs=7);unten=Box(0,0,2*ZW,FU-.06)
R.flaeche(fw,unten,'putz',FLIESE,raster=.10,extra=WANDFL);R.flaeche(fw,Box(0,FU-.06,2*ZW,H).difference(fenster),'putz',BLAU,raster=.11);R.leibung(fw,fenster,0,-WD,'putz',(.8,.9,1.0),teil=.12)
ra=fenster.difference(fenster.buffer(-.055));[R.flaeche(fw,ra,'putz',STAHL,raster=.2,w=w,rueck=k,extra=METALL+30) for w,k in ((-.12,False),(-.19,True))];ri=list(fenster.buffer(-.055).exterior.coords);um=1 if fenster.buffer(-.055).exterior.is_ccw else -1
for a,c in zip(ri,ri[1:]):R.quad(*[fw.p(*q) for q in ((*a,-.12),(*c,-.12),(*c,-.19),(*a,-.19))][::um],'putz',STAHL,extra=METALL+30)
for z in SPROSSEN:eisen(fw,ZW-z-.021,ZW-z+.021,FU+.04,FO-.04,-.185,-.125)
eisen(fw,ZW-FZ+.04,ZW+FZ-.04,KAEMPFER-.018,KAEMPFER+.018,-.18,-.13)
R.kasten(fw,ZW-FZ-.18,ZW+FZ+.18,FU-.062,FU-.004,-.12,.26,'granit',(1.7,1.9,2.2),fase=.012,teil=.1,ohne='w')      # Fensterbank
roehre([fw.p(x,y,.042) for x,y in fenster.buffer(.12,quad_segs=7).exterior.coords],.0115)                        # Leuchtroehre rund um das Fenster
for u in np.arange(.8,5.6,.6):[eisen(fw,u-.008,u+.008,y-.006,y+.006,0,.05) for y in (FU-.12,FO+.12)]
lampen(fw.p(.5,FO+.12,.10),fw.p(5.7,FO+.12,.10),14,.030);lampen(fw.p(.45,FU-.12,.10),fw.p(5.75,FU-.12,.10),16,.040);[lampen(fw.p(u,FU,.10),fw.p(u,FO,.10),6,.028) for u in (.36,5.84)]
for f,l in ((fs,XT),(fn,XT),(fo,2*ZW)):R.flaeche(f,Box(0,0,l,1.30),'putz',FLIESE,raster=.16,extra=WANDFL);R.flaeche(f,Box(0,1.30,l,H),'putz',BLAU,raster=.16);eisen(f,0,l,1.30,1.33,0,.018,c=EDEL,me=60,teil=.25,ohne='wuU')
R.flaeche(fb,Box(0,0,XT,2*ZW),'putz',(.30,.36,.42),raster=.12,extra=BODENFL);R.flaeche(fd,Box(0,0,XT,2*ZW),'beton',(.55,.62,.74),raster=.2)
# Decke: Leuchten mit je zwei Roehren, Abluftrohr, farbig markierte Leitungen
def deckenleuchte(x,l=4.7,y=3.14,st=.40):
    f=F((x,y,0),(0,0,-1),(0,1,0));lack(f,-l/2,l/2,.035,.075,-.11,.11,fase=.008,teil=.3)
    for s in (-1,1):roehre([f.p(-l/2+.04,0,s*.05),f.p(l/2-.04,0,s*.05)],.014,KALT);[lack(f,min(a,a+.05),max(a,a+.05),-.02,.04,s*.05-.02,s*.05+.02) for a in (-l/2,l/2-.05)]
    for u in (-l/2+.5,l/2-.5):R.rohr([f.p(u,.07),f.p(u,H-y)],.005,'putz',EDEL,n=5,extra=METALL+50)
    lampen(f.p(-l/2+.2,-.07),f.p(l/2-.2,-.07),8,st)
deckenleuchte(.82,st=.30);deckenleuchte(3.2);deckenleuchte(5.4)
for i,(c,r) in enumerate(((ORANGE,.017),((.05,.42,.20),.017),((.08,.24,.75),.017))):
    y=3.42-i*.052;R.rohr([(.05,y,-ZW+.02),(.05,y,ZW-.02)],r,'putz',np.array(c)*.5,n=8,extra=LACK)
for z in np.arange(-2.7,2.8,.9):eisen(F((0,3.29,z),(0,0,-1),(0,1,0)),-.012,.012,0,.17,0,.075)
R.rohr(weg([(1.27,2.44,-ZW+.36),(1.27,3.20,-ZW+.36),(XT,3.20,-ZW+.36)],.20,7),.13,'lack',(1.2,1.25,1.3),n=16,extra=64+45)
for x in np.arange(1.9,XT,1.2):R.dreh((x,3.20,-ZW+.36),[(.131,-.02),(.142,-.018),(.142,.018),(.131,.02)],16,'putz',EDEL,achse=(1,0,0),extra=METALL+55)
# ---------- Tuer und Wandschraenke ----------
lack(fo,3.6,4.7,0,2.15,0,.05,c=(.16,.30,.36),fase=.01,teil=.2,ohne='w');R.kasten(fo,3.86,4.44,1.05,1.95,.05,.056,'putz',(.30,.42,.50),extra=GLANZ,ohne='w',teil=.2);[eisen(fo,a,b,c,d,0,.10,c=EDEL,me=55,fase=.008,teil=.2) for a,b,c,d in ((3.5,3.6,0,2.15),(4.7,4.8,0,2.15),(3.5,4.8,2.15,2.25))];rohr([fo.p(3.72,.85,.10),fo.p(3.72,1.35,.10)],.014)
def schrank(f,x0,x1,h=.86,t=.52,n=2,platte=True):                      # Unterschrank mit Tueren, Sockel und Griffleisten
    R.kasten(f,x0+.02,x1-.02,0,.10,0,t-.06,'putz',SCHWARZ,extra=MATT,ohne='wvV');lack(f,x0,x1,.10,h-.03,0,t-.02,fase=.006,teil=.16,ohne='wv')
    for i in range(n):a=x0+.012+i*(x1-x0-.012)/n;b=a+(x1-x0-.012)/n-.012;lack(f,a,b,.115,h-.05,t-.02,t,c=np.array(WEISS)*1.06,fase=.005,teil=.16,ohne='w');rohr([f.p(a+.06,h-.12,t+.018),f.p(b-.06,h-.12,t+.018)],.006,n=6);[rohr([f.p(q,h-.12,t),f.p(q,h-.12,t+.018)],.004,n=5) for q in (a+.08,b-.08)]
    if platte:R.kasten(f,x0-.01,x1+.01,h-.03,h,0,t+.02,'putz',GRAU,extra=PLATTE,fase=.005,teil=.10,ohne='w')
# ---------- Kleinteile aus Drehkoerpern ----------
def flasche(x,y,z,r=.04,h=.15,ton=(.16,.07,.02),art='flasche',etikett=None,n=16):
    o=v3(x,y,z);G=GLANZ
    if art=='flasche':pr=[(0,.0),(r*.92,.0),(r,.006),(r,h*.62),(r*.88,h*.72),(r*.45,h*.80),(r*.36,h*.86),(r*.36,h*.95),(r*.50,h*.955),(r*.50,h*.99),(r*.30,h)]
    else:pr=[(0,0),(r*.94,0),(r,.006),(r,h*.80),(r*.93,h*.86),(r*.86,h*.87),(r*.86,h*.90),(r*.97,h*.905),(r*.97,h*.925),(r*.5,h*.94)]
    R.dreh(o,pr,n,'putz',ton,extra=G)
    if art=='flasche':R.dreh(o+v3(0,h*.975,0),[(r*.56,0),(r*.56,.022),(r*.48,.026),(0,.026)],12,'putz',(.10,.28,.62) if rs.random()<.5 else (.62,.10,.05),extra=LACK)
    else:R.dreh(o+v3(0,h*.92,0),[(r*.98,0),(r*1.0,.010),(r*.9,.016),(r*.18,.018),(r*.12,.030),(r*.24,.042),(0,.050)],14,'putz',np.array(ton)*.6+.25,extra=GLANZ)
    if etikett is not None:
        a=etikett;e=.72;hh=h*(.17 if art=='flasche' else .22);m=h*(.32 if art=='flasche' else .42);P=[];UV=[];I=[]
        for i in range(7):
            q=a+(i/6-.5)*2*e
            for s in (-1,1):P.append(o+v3(math.sin(q)*(r+.0008),m+s*hh,math.cos(q)*(r+.0008)));UV.append((0,0))
        for i in range(6):I+=[2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3]
        N=[v3(math.sin(a+(i//2/6-.5)*2*e),0,math.cos(a+(i//2/6-.5)*2*e)) for i in range(14)];R.add(P,N,UV,I,'putz',(.80,.80,.76),MATT);t=np.array([(.70,.10,.05),(.80,.45,.03),(.05,.30,.62),(.10,.42,.18)][rs.integers(4)])
        Q=[p+n*.0004 for p,n in zip(P,N)];lo,hi=np.array(Q[0::2]),np.array(Q[1::2]);b=hi-lo;R.add([p for l,d in zip(lo,b) for p in (l+d*.74,l+d*.96)],N,UV,I,'putz',t,MATT)   # farbiger Streifen
FARBEN=[(.16,.065,.018),(.16,.065,.018),(.10,.045,.015),(.62,.64,.62),(.62,.64,.62),(.05,.09,.16),(.70,.52,.08),(.12,.28,.40),(.40,.44,.46)]
def reihe(x0,x1,y,z,tief,a,hmax,dicht=1.):                              # Flaschenreihe entlang x, Etikett zeigt nach a
    x=x0
    while x<x1:
        r=rs.uniform(.026,.050);h=min(hmax,rs.uniform(2.4,4.2)*r);x+=r
        if x+r>x1:break
        if rs.random()<dicht:flasche(x,y,z+rs.uniform(-1,1)*max(0,tief-r),r,h,FARBEN[rs.integers(len(FARBEN))],'flasche' if rs.random()<.6 else 'dose',a+rs.uniform(-.25,.25))
        x+=r+rs.uniform(.006,.03)
BUCHT=[(.60,.09,.05),(.05,.22,.46),(.72,.42,.05),(.10,.34,.24),(.30,.08,.34),(.66,.66,.62),(.03,.05,.09),(.06,.40,.50),(.75,.18,.32)]
def buecher(x0,x1,y,z,richt,hoch=(.19,.27)):                           # stehende Buecher, Ruecken zeigt nach richt (+1 = +z)
    x=x0
    while True:
        b=rs.uniform(.014,.042);h=rs.uniform(*hoch);t=rs.uniform(.14,.18)
        if x+b>x1:break
        c=np.array(BUCHT[rs.integers(len(BUCHT))])*rs.uniform(.75,1.2);u0,u1=sorted((x*richt,(x+b)*richt));f=F((0,y,z),(richt,0,0),(0,1,0));w1=rs.uniform(-.012,.004)
        R.kasten(f,u0+.0015,u1-.0015,.004,h-.004,-t+w1,w1-.006,'putz',(.72,.70,.62),extra=MATT,ohne='Wv')
        for a,b_ in ((u0,u0+.003),(u1-.003,u1)):R.kasten(f,a,b_,0,h,-t+w1,w1-.004,'putz',c,extra=LACK,ohne='vW')
        R.kasten(f,u0,u1,0,h,w1-.004,w1,'putz',c,extra=LACK,ohne='wv')
        for v in ((.12,.80) if rs.random()<.6 else (.70,)):R.quad(f.p(u0+.002,v*h,w1+.0006),f.p(u1-.002,v*h,w1+.0006),f.p(u1-.002,v*h+.02,w1+.0006),f.p(u0+.002,v*h+.02,w1+.0006),'putz',(.72,.72,.66) if c.sum()<1.3 else (.05,.06,.08),extra=MATT)
        x+=b+.001+(.03 if rs.random()<.06 else 0)
def kolben(x,y,z,s,c,art=0):                                            # Glas mit leuchtender Loesung, von hinten angestrahlt
    k={0:([(0,.0),(.34,.0),(.36,.03),(.30,.20),(.20,.42)],[(.20,.42),(.10,.68),(.095,.92),(.12,.95)]),1:([(0,0),(.16,.02),(.28,.12),(.32,.28),(.29,.42)],[(.29,.42),(.18,.56),(.08,.64),(.075,.92),(.10,.95)]),2:([(0,0),(.17,0),(.18,.02),(.18,.55)],[(.18,.55),(.18,.95),(.21,.97)])}[art]
    R.dreh((x,y,z),[(r*s,h*s) for r,h in k[0]],18,'putz',c,extra=SAFT,deckel=True);R.dreh((x,y,z),[(r*s,h*s) for r,h in k[1]],18,'putz',(.30,.36,.40),extra=GLANZ)
# ---------- Gescannte Teile ----------
ORT=dict(l_mikro=(24,0),l_laptop=(24,1),l_dick=(24,2),l_brenner=(24,3),l_uhr=(25,0),l_klemm=(25,1),l_blatt=(25,2),l_gestell=(25,3),l_flaschen=(25,3))
_c={};_m={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
def lage(P,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ort=True):                   # Punkte kippen (ax, az), drehen und verschieben
    P=np.asarray(P,float)
    for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
        if a:c,q=math.cos(math.radians(a)),math.sin(math.radians(a));P=P.copy();a_,b_=P[:,i].copy(),P[:,j].copy();P[:,i]=c*a_-q*b_;P[:,j]=q*a_+c*b_
    return P*s+np.array([x,y,z]) if ort else P
def setz(n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),art=None):
    F_,I,k=scan(n);l,q=ORT[n];uv=(np.clip(F_[:,6:8].astype(float),0,1)*.992+.004+np.array([q%2,q//2]))/2
    if l-24 not in _m:_m[l-24]=cv2.imread(f'roh_labor/{l-24:02d}_m.png',0)
    me=_m[l-24][(uv[:,1]%1*1023).astype(int),(uv[:,0]%1*1023).astype(int)]/255.;R.add(lage(F_[:,:3],x,y,z,dreh,s,ax,az),lage(F_[:,3:6],0,0,0,dreh,1,ax,az,False),uv,I,l,ton,(64+np.round(me*63)).astype(int) if art is None else art)
def blumentopf(x,y,z,r,h,c):R.dreh((x,y,z),[(0,0),(r*.74,0),(r*.78,.006),(r*.98,h*.84),(r*1.06,h*.85),(r*1.06,h),(r*.96,h),(r*.92,h*.88)],20,'putz',c,extra=GLANZ);R.dreh((x,y+h*.86,z),[(r*.93,0),(0,.006)],16,'erde',(.8,.7,.6))
# ---------- Nordwand (rechts): Abzug, darueber Abluft; daneben leuchtendes Periodensystem ----------
def abzug(x0,x1):
    f=fn;t=.78;schrank(f,x0,x1,.90,t-.02,2,False);R.kasten(f,x0-.02,x1+.02,.86,.90,0,t,'putz',GRAU,extra=PLATTE,fase=.008,teil=.10,ohne='w');R.quad(f.p(x0+.05,.90,.03),f.p(x1-.05,.90,.03),f.p(x1-.05,2.15,.03),f.p(x0+.05,2.15,.03),'putz',(.62,.66,.66),extra=WANDFL,teil=.12)
    for a,s in ((x0,1),(x1,-1)):
        p=[f.p(a+s*.054,.90,t-.06),f.p(a+s*.054,.90,.03),f.p(a+s*.054,2.15,.03),f.p(a+s*.054,2.15,t-.06)];R.quad(*(p if s>0 else [p[1],p[0],p[3],p[2]]),'putz',(.62,.66,.66),extra=WANDFL,teil=.12);lack(f,min(a,a+s*.05),max(a,a+s*.05),.90,2.15,0,t-.02,fase=.006,teil=.2,ohne='w')
    lack(f,x0,x1,2.15,2.45,0,t-.02,c=(.16,.30,.36),fase=.01,teil=.15,ohne='w');schrift(R,f.ab(0,0,t-.02),'ABZUG',(x0+x1)/2,2.30,.12,'putz',np.array(XENON)*1.1,extra=ROEHRE,d=.010,font='LiberationSans-Bold')
    for v in (1.52,2.12):eisen(f,x0+.05,x1-.05,v,v+.035,t-.075,t-.05,c=EDEL,me=55,teil=.2)
    for a in (x0+.05,x1-.08):eisen(f,a,a+.03,1.555,2.12,t-.075,t-.05,c=EDEL,me=55,teil=.2)
    roehre([f.p(x0+.12,2.10,.40),f.p(x1-.12,2.10,.40)],.013,KALT);lampen(f.p(x0+.25,2.02,.40),f.p(x1-.25,2.02,.40),3,.20)
    for x,c,h in ((.25,(.10,.045,.015),.20),(.40,(.62,.64,.62),.16),(1.28,(.05,.09,.16),.17)):flasche(x0+x,.90,-ZW+.22,.045,h,c,'flasche',0.)
abzug(.42,2.12)
PSE=(2.50,4.70,1.30,2.60);eisen(fn,PSE[0]-.05,PSE[1]+.05,PSE[2]-.05,PSE[3]+.05,0,.07,fase=.012,teil=.2,ohne='w');lampen(fn.p(2.8,1.95,.42),fn.p(4.4,1.95,.42),3,.13)      # die leuchtende Scheibe setzt laborraum.js davor
schrank(fn,2.36,4.86,.86,.46,4);buecher(2.45,3.35,.86,-ZW+.24,1);buecher(4.35,4.78,.86,-ZW+.22,1);reihe(3.45,4.25,.86,-ZW+.16,.08,0,.20,.9)
# ---------- Suedwand (links): Regal mit leuchtenden Loesungen, Schreibtafel, Uhr ----------
sx=lambda x:XT-x
schrank(fs,sx(4.55),sx(.36),.86,.50,7)
R.kasten(fs,sx(1.98),sx(.40),1.42,2.62,0,.03,'putz',(.42,.52,.60),extra=GLANZ,teil=.16,ohne='w');[roehre([fs.p(sx(1.94),y,.036),fs.p(sx(.44),y,.036)],.006) for y in (1.47,1.87,2.27)];[lampen(fs.p(sx(1.8),y+.03,.10),fs.p(sx(.58),y+.03,.10),4,.035) for y in (1.47,1.87,2.27)]
SAEFTE=[(1.5,.10,.55),(1.6,.42,.04),(1.3,.95,.06),(.12,1.15,.30),(.05,.75,1.3),(.45,.16,1.5),(1.55,.06,.10),(.10,1.1,.95)]
for i,y in enumerate((1.42,1.82,2.22)):
    R.kasten(fs,sx(1.98),sx(.40),y-.018,y,0,.24,'putz',EDEL,extra=METALL+50,fase=.004,teil=.14,ohne='w')
    for j in range(7):kolben(.52+j*.222+rs.uniform(-.02,.02),y,ZW-.13+rs.uniform(-.02,.02),rs.uniform(.17,.25),SAEFTE[(j*3+i*2)%8],int(rs.integers(3)))
a,b=2.30,4.35;eisen(fs,sx(b)-.04,sx(a)+.04,1.10,2.36,0,.030,c=EDEL,me=55,fase=.008,teil=.2,ohne='w');q=[fs.p(sx(b),1.14,.034),fs.p(sx(a),1.14,.034),fs.p(sx(a),2.32,.034),fs.p(sx(b),2.32,.034)];R.quad(*q,'putz',(.010,.022,.040),uv=[(0,1),(1,1),(1,0),(0,0)],extra=TAFEL,teil=.2);eisen(fs,sx(b)-.02,sx(a)+.02,1.055,1.085,0,.08,c=EDEL,me=55,teil=.2)
setz('l_uhr',3.32,2.78,ZW-.005,180,1.05);buecher(3.6,4.45,.86,ZW-.24,-1);reihe(2.2,3.3,.86,ZW-.18,.09,math.pi,.22,.7)
# ---------- Tisch: Unterschraenke, helle Keramikplatte, Medienleiste mit Gas und Strom, Leuchtkante ----------
T0=F((TX-TB/2,0,TL/2),(0,0,-1),(0,1,0));R.kasten(T0,0,TL,TH-.036,TH,0,TB,'putz',(.235,.262,.285),extra=PLATTE,fase=.004,teil=.045);eisen(T0,.02,TL-.02,TH-.075,TH-.036,.03,TB-.03,c=EDEL,me=50,teil=.15)
for a in (.06,TL-.80):
    lack(T0,a,a+.74,.10,TH-.075,.08,TB-.07,fase=.008,teil=.12);R.kasten(T0,a+.03,a+.71,0,.10,.12,TB-.12,'putz',SCHWARZ,extra=MATT,ohne='vV')
    for v0,v1 in ((.12,.44),(.452,.63),(.642,.815)):
        for w,s in ((TB-.07,1),(.08,-1)):f=T0.ab(a,0,w) if s>0 else F(T0.p(a+.74,0,w),-T0.u,T0.v);lack(f,.012,.728,v0,v1,0,.016,c=np.array(WEISS)*1.06,fase=.005,teil=.12,ohne='w');rohr([f.p(.22,v1-.05,.034),f.p(.52,v1-.05,.034)],.006,n=6);[rohr([f.p(q,v1-.05,.014),f.p(q,v1-.05,.034)],.004,n=5) for q in (.24,.50)]
lack(T0,.80,TL-.80,.24,.265,.12,TB-.12,teil=.12);buecher(1.42,1.95,.265,.30,1,(.17,.24)) if 0 else None
roehre([T0.p(.04,TH-.088,TB-.016),T0.p(TL-.04,TH-.088,TB-.016)],.0065);lampen(T0.p(.1,TH-.10,TB+.03),T0.p(TL-.1,TH-.10,TB+.03),10,.034)
lack(T0,.08,TL-.08,TH,TH+.060,.016,.086,c=GRAU,fase=.006,teil=.08,ohne='v');roehre([T0.p(.11,TH+.028,.0885),T0.p(TL-.11,TH+.028,.0885)],.0036);lampen(T0.p(.15,TH+.05,.13),T0.p(TL-.15,TH+.05,.13),12,.0045)
GAS=[]
for u in (.49,.99,1.71,2.21):                                           # Gashaehne: Schlauchtuelle zeigt zum Tisch
    p=T0.p(u,TH+.060,.050);R.dreh(p,[(.016,0),(.016,.005),(.009,.010),(.0085,.046),(.013,.050),(.013,.066),(0,.069)],12,'putz',EDEL,extra=METALL+58);R.rohr([p+v3(0,.040,0),p+v3(.022,.040,0),p+v3(.052,.040,0)],[.0062,.0062,.0046],'putz',EDEL,n=8,extra=METALL+58);R.kasten(F(p+v3(0,.069,0),(0,0,1),(0,1,0)),-.020,.020,0,.007,-.0055,.0055,'putz',(.85,.58,.02),extra=LACK,fase=.002);GAS.append([round(u-TL/2,3),.100,round(-TB/2+.050+.052,3)])
for u in (.66,.80,1.88,2.02):f=T0.ab(u,0,.0862);R.kasten(f,-.030,.030,TH+.034,TH+.056,0,.002,'putz',(.62,.64,.64),extra=LACK,ohne='w')
# Lampe ueber dem Tisch
f=F((TX,LY,0),(0,0,-1),(0,1,0));R.kasten(f,-.66,.66,0,.038,-.06,.06,'putz',(.05,.055,.06),extra=LACK,fase=.008,teil=.15);R.quad(f.p(-.63,-.0015,-.045),f.p(.63,-.0015,-.045),f.p(.63,-.0015,.045),f.p(-.63,-.0015,.045),'putz',(1.0,.95,.88),extra=LICHT);[R.rohr([f.p(u,.03),f.p(u,H-LY)],.0022,'putz',EDEL,n=4,extra=METALL+50) for u in (-.52,.52)]
# ---------- auf dem Tisch (Mitte bleibt frei fuer den Versuch) ----------
setz('l_mikro',1.38,TH,1.12,62,.95);setz('l_klemm',1.84,TH,1.05,78);setz('l_gestell',1.92,TH,-.98,96,1.1);setz('l_flaschen',1.47,TH,.80,75,1.25)
LAPTOP=(1.42,TH,-1.08,66,.52);setz('l_laptop',*LAPTOP);SCHIRM=[[round(float(v),4) for v in p] for p in lage([(-.215,.158,-.2085),(.215,.158,-.2085),(.215,.505,-.2085),(-.215,.505,-.2085)],*LAPTOP)]
def schutzbrille(x,y,z,g):
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0))
    for s in (-1,1):
        c=lambda t,r,w:f.p(s*.036+math.cos(t)*r*.034*1.0,.028+math.sin(t)*r*.026,w);G=[[c(t,1.,0.) for t in np.linspace(0,2*math.pi,21)],[c(t,1.05,.012) for t in np.linspace(0,2*math.pi,21)],[c(t,.93,.018) for t in np.linspace(0,2*math.pi,21)]];haut(R,G,'putz',(.75,.20,.03),extra=LACK,mitte=f.p(s*.036,.028,-.02));haut(R,[[c(t,r_,.014) for t in np.linspace(0,2*math.pi,21)] for r_ in (.0,.5,.95)],'putz',(.30,.42,.46),extra=GLANZ,mitte=f.p(s*.036,.028,-.2))
        R.rohr([f.p(s*.070,.032,.004),f.p(s*.082,.030,-.03),f.p(s*.080,.018,-.10),f.p(s*.045,.012,-.145),f.p(0,.010,-.155)],[.004,.007,.007,.007,.007],'putz',(.02,.20,.50),n=6,extra=LACK)
    R.rohr([f.p(-.006,.034,.010),f.p(.006,.034,.010)],.006,'putz',(.02,.05,.055),n=6,extra=GLANZ)
schutzbrille(1.84,TH,.70,158)
def gitter(x,y,z,g,a=.026):                                            # Modell eines Kochsalzkristalls: 3 x 3 x 3 Kugeln
    f=F((x,y+.012,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));R.kasten(f,-a*1.7,a*1.7,-.012,0,-a*1.7,a*1.7,'putz',SCHWARZ,extra=LACK,fase=.003,ohne='v')
    kugel=lambda p,r,c:R.dreh(p,[(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(0,math.pi,8)],12,'putz',c,extra=GLANZ)
    for i in range(3):
        for j in range(3):
            for k in range(3):kugel(f.p((i-1)*a,.012+j*a,(k-1)*a),*((.0118,(.16,.50,.10)) if (i+j+k)%2 else (.0085,(.55,.56,.60))))
    for i in range(3):
        for j in range(3):[R.rohr(p,.0016,'putz',EDEL,n=5,extra=METALL+50) for p in ([f.p((i-1)*a,.012+j*a,-a),f.p((i-1)*a,.012+j*a,a)],[f.p(-a,.012+i*a,(j-1)*a),f.p(a,.012+i*a,(j-1)*a)],[f.p((i-1)*a,.012,(j-1)*a),f.p((i-1)*a,.012+2*a,(j-1)*a)])]
gitter(1.86,TH,-1.22,20)
for x,z,r,h,c,a in ((1.28,.93,.036,.13,(.16,.065,.018),'flasche'),(1.26,-.80,.036,.13,(.62,.64,.62),'flasche')):flasche(x,TH,z,r,h,c,a,1.57)
def hocker(x,z,h=.66):                                                 # Laborhocker: Bodenteller, Saeule, Fussring, runder Sitz
    o=v3(x,0,z);R.dreh(o,[(0,0),(.205,0),(.21,.006),(.205,.014),(.06,.030),(.030,.045),(0,.045)],28,'putz',EDEL,extra=METALL+58);R.dreh(o,[(.026,.04),(.026,h*.62),(.019,h*.63),(.019,h-.05)],14,'putz',EDEL,extra=METALL+60)
    R.rohr([o+v3(.15*math.sin(t),.24,.15*math.cos(t)) for t in np.linspace(0,2*math.pi,29)],.010,'putz',EDEL,n=8,extra=METALL+60);[R.rohr([o+v3(0,.24,0),o+v3(.15*math.sin(t),.24,.15*math.cos(t))],.007,'putz',EDEL,n=6,extra=METALL+60) for t in (0,math.pi*2/3,math.pi*4/3)]
    R.dreh(o,[(0,h-.055),(.10,h-.055),(.165,h-.045),(.172,h-.035)],28,'putz',SCHWARZ,extra=LACK);R.dreh(o,[(.172,h-.035),(.180,h-.022),(.176,h-.006),(.160,h+.002),(.08,h-.004),(0,h-.006)],28,'putz',(.05,.30,.34),extra=LACK)
for z in (1.02,-.98):hocker(2.58,z)
for x,z,r,h,c in ((1.50,.18,.06,.16,(.62,.64,.62)),(1.68,-.05,.05,.14,(.16,.065,.018)),(1.48,-.28,.07,.13,(.12,.28,.40))):flasche(x,.265,z,r,h,c,'dose',1.57)
# Pflanzen auf der Fensterbank
setz('l_dick',.10,FU,-2.28,40,1.15);blumentopf(.10,FU,2.22,.085,.15,(.62,.64,.64));setz('l_blatt',.10,FU-.10,2.22,150,.74,ton=(1.1,1.15,1.05));setz('l_dick',.09,FU,1.30,200,.8)
setz('l_brenner',1.66,.90,-ZW+.36,200,1.)
# ---------- Licht einrechnen ----------
def farben(D):                                                         # mittlere Rueckstrahlung je Punkt
    from schau import MITTEL                                           # gemessene Mittelwerte der 24 Stadtoberflaechen
    a=np.zeros((len(D['P']),3))
    for l in np.unique(D['L']):
        m=D['L']==l
        if l<24:a[m]=MITTEL[l]
        else:b=cv2.resize(cv2.imread(f'roh_labor/{l-24:02d}_a.png',cv2.IMREAD_UNCHANGED)[...,:3],(128,128),interpolation=cv2.INTER_AREA);u_=D['UV'][m]%1;a[m]=((b[(u_[:,1]*127).astype(int),(u_[:,0]*127).astype(int)]/255.)**2.2)[:,::-1]
    x=D['X'];a[((x>0)&(x<64))|(x>=128)]=1;return np.clip(a*D['T'],0,.85)
if __name__=='__main__':
    t0=time.time();D=R.daten();P0,N0,I=D['P'],D['N'],D['I'].reshape(-1,3);alb=farben(D)@np.array([.3,.55,.15]);print('Punkte',len(P0),'Dreiecke',len(I))
    # gleiche Orte mit gleicher Normale nur einmal rechnen
    _,erst,um=np.unique(np.round(np.concatenate([P0*500,N0*12],1)).astype(np.int32),axis=0,return_index=True,return_inverse=True);um=um.ravel();P,N=pk.innen(P0,D['I'],.05)[erst].astype(np.float32),N0[erst].astype(np.float32);N/=np.linalg.norm(N,axis=1,keepdims=True);nv=len(P);J=um[I];print('verschiedene',nv)
    s=pk.szene([(P0,I)]);rng=np.random.default_rng(2)
    def frei(o,q,nah=0.):                                               # Sicht von o nach q
        d=q-o;l=np.linalg.norm(d,axis=1);t=s.run(o.astype(np.float32),(d/l[:,None]).astype(np.float32),query='DISTANCE');return (t<0)|(t>l-nah-.004)
    # Himmel: Stuetzpunkte auf den Fensteroeffnungen aussen
    from shapely.geometry import Point
    Q=[];A=[]
    g=.21;x=[(a,c) for a in np.arange(ZW-FZ+g/2,ZW+FZ,g) for c in np.arange(FU+g/2,FO,g) if fenster.contains(Point(a,c))];Q+=[fw.p(a,c,-WD-.01) for a,c in x];A+=[fenster.area/len(x)]*len(x)
    Q=np.array(Q);A=np.array(A);print('Fensterpunkte',len(Q));himmel=np.zeros(nv);sonne=np.zeros(nv);lampe=np.zeros(nv);strahler=np.zeros(nv);o=P+N*.006
    for a in range(0,nv,6000):
        oo=o[a:a+6000];n=N[a:a+6000];q=Q[None]+rng.uniform(-.5,.5,(len(oo),len(Q),3))*np.array([0,.21,.21]);d=q-oo[:,None];r2=(d*d).sum(-1);r=np.sqrt(r2);cv=np.einsum('ijk,ik->ij',d,n)/r;cw=-d[...,0]/r;m=(cv>0)&(cw>0);i,j=np.where(m);v=np.zeros(m.shape);v[i,j]=frei(oo[i],q[i,j]);L=np.where(d[...,1]>0,1.,.45)
        himmel[a:a+6000]=(v*L*cv*cw/(r2+A)*A/math.pi*m).sum(1)
    sd=ein(v3(-math.cos(.24)*.945,math.sin(.24),math.cos(.24)*.326));c=np.clip(N@sd,0,None);m=c>0;r=s.run(o[m].astype(np.float32),np.broadcast_to(sd.astype(np.float32),(m.sum(),3)).copy(),query='INTERSECT');sonne[m]=c[m]*(r<0)
    for l in LAMPEN:
        q=np.array(l[:3]);d=q-o;r2=(d*d).sum(1);c=np.einsum('ij,ij->i',d,N)/np.sqrt(r2);m=c>0;v=frei(o[m],np.broadcast_to(q,(m.sum(),3)),.17);lampe[m]+=l[3]*v*c[m]/(r2[m]+.02)/math.pi
    q=v3(TX,LY-.09,0);d=q-o;r2=(d*d).sum(1);r=np.sqrt(r2);c=np.einsum('ij,ij->i',d,N)/r;w=d[:,1]/r;m=(c>0)&(w>.35);strahler[m]=(frei(o[m],np.broadcast_to(q,(m.sum(),3)),.02)*c[m]/(r2[m]+.02)*np.clip((w[m]-.40)/.35,0,1))/math.pi*4.4
    print('direkt',round(time.time()-t0,1),'s')
    # Reflexionen: Halbkugelstrahlen, Treffer merken, fuenfmal weiterreichen
    K=160;pr=np.empty((nv,K),np.int32);bu=np.empty((nv,K,2),np.float32)
    for a in range(0,nv,6000):
        d=pk.richt(N[a:a+6000],K).astype(np.float32).reshape(-1,3);r=s.run(np.repeat(o[a:a+6000].astype(np.float32),K,0),d,output=True);k=r['primID'];rk=np.einsum('ij,ij->i',r['Ng'],d)>0;pr[a:a+6000]=np.where(rk&(k>=0),-2,k).reshape(-1,K);bu[a:a+6000]=np.stack([r['u'],r['v']],1).reshape(-1,K,2)
    alb=alb[erst];hit=pr>=0;gut=1-(pr==-2).mean(1);print('Strahlen',round(time.time()-t0,1),'s, verdeckt',int((gut<.5).sum()));T=J[np.maximum(pr,0)];w0=(1-bu[...,0]-bu[...,1])*hit;w1=bu[...,0]*hit;w2=bu[...,1]*hit
    def reflex(E):
        ges=np.zeros(nv);B=E*alb
        for _ in range(5):g=(B[T[...,0]]*w0+B[T[...,1]]*w1+B[T[...,2]]*w2).mean(1);g/=np.maximum(gut,.35);ges+=g;B=g*alb
        return ges
    kan=np.concatenate([J[:,[0,1]],J[:,[1,2]],J[:,[2,0]]]);kan=np.concatenate([kan,kan[:,::-1]]);kw=np.clip((N[kan[:,0]]*N[kan[:,1]]).sum(1),0,1)**8*(gut[kan[:,1]]>.5)
    def glatt(x,n=2):
        for _ in range(n):S_=np.bincount(kan[:,0],kw*x[kan[:,1]],nv);k_=np.bincount(kan[:,0],kw,nv);x=np.where(gut>.5,(x+S_)/(1+k_),np.where(k_>0,S_/np.maximum(k_,1e-9),x))
        return x
    aus=dict(A=himmel+glatt(reflex(himmel)),Z=glatt(reflex(sonne/math.pi)),E=lampe+glatt(reflex(lampe+strahler)));sk={}
    for k,x in aus.items():
        x=glatt(x,1);m=np.quantile(x,.9985);sk[k]=round(float(m),5);x=np.clip(x/m,0,1);D[k]=(x if k=='E' else np.sqrt(x))[um].astype(np.float32);print(k,'max',round(m,4),'mittel',round(float(np.average(aus[k])),4),'Tisch',np.round(aus[k][(abs(P[:,1]-TH)<.004)&(abs(P[:,0]-TX)<.3)&(abs(P[:,2])<.5)].mean(),4))
    os.makedirs('labor_roh',exist_ok=True);pk.schreib('labor_roh/labor',[dict(name='raum',**D)])
    json.dump(dict(skala=[sk['A'],sk['Z'],sk['E']],raum=[XT,H,ZW],fenster=[FZ,FU,FO,FR,KAEMPFER,*SPROSSEN],tisch=[TX,TB,TL,TH],pse=[*PSE,-ZW+.073],schirm=SCHIRM,gas=GAS),open('fertig/labor.json','w'));print('fertig',round(time.time()-t0,1),'s')
