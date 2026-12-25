# Reaktionslabor: Werkhalle mit Ziegelwaenden, Fliesen, Kappendecke und drei hohen Eisenfenstern zum Markt. Eigene Koordinaten (x vom Fenster in den Raum, y hoch, z nach links im Blick, Boden y=0, Tischplatte y=0,90)
# Rechnet das Licht je Punkt fest ein: A = Himmel durch die Fenster, Z = zurueckgeworfenes Sonnenlicht, E = Lampen (jeweils mit fuenf Reflexionen)
import os,sys,json,math,time,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import netz;from netz import *;import packen as pk
from haeuser import bogenring;from bauten import kreis
from ausbau import haut,schrift
netz.ID.update(tisch=24,boden=25,paneel=26)
XT,ZW,H=7.0,3.1,3.9;FEN=[(2.02,1.30),(0.,1.70),(-2.02,1.30)];BR,FH,ST,WD=.94,2.52,.60,.46;TX,TB,TL,TH=1.60,.96,2.7,.90   # Tisch: Mitte x, Breite, Laenge, Hoehe
# Art: 0/64-127 Textur (64 + Metallanteil), 1-4 nur Farbe, 6 Wandfliesen, 7 Bodenfliesen, 8 Tischfliesen, 128-191 nur Farbe mit Metallanteil
GLANZ,MATT,LICHT,TAFEL,LACK,WANDFL,BODENFL,TISCHFL,METALL=1,2,3,4,5,6,7,8,128
rs=np.random.default_rng(5);R=Netz();R.rng=np.random.default_rng(8)
ZIEGEL=(1.05,.98,.96);KALK=(1.5,1.46,1.38);GRUEN=(.045,.150,.135);STAHL=(.045,.052,.058);KUPF=(.72,.33,.17);MESSING=(.78,.55,.24);PETROL=(.030,.125,.140);WEISS=(.72,.70,.64);LAMPEN=[]
u=lambda z:ZW-z
fw=F((0,0,ZW),(0,0,-1),(0,1,0));fs=F((XT,0,ZW),(-1,0,0),(0,1,0));fn=F((0,0,-ZW),(1,0,0),(0,1,0));fo=F((XT,0,-ZW),(0,0,1),(0,1,0));fb=F((0,0,ZW),(1,0,0),(0,0,-1));fd=F((0,H,-ZW),(1,0,0),(0,0,1))
eisen=lambda f,*a,c=STAHL,me=30,**k:R.kasten(f,*a,'putz',c,extra=METALL+me,**k)
rohr=lambda p,r,c=KUPF,n=10,me=63:R.rohr(p,r,'putz',c,n=n,extra=METALL+me)
def weg(p,r=.05,n=4):                                                  # Rohrweg mit runden Ecken
    p=[np.asarray(q,float) for q in p];o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        s=b+ein(a-b)*r;e=b+ein(c-b)*r;o+=[s*(1-t)**2+b*2*t*(1-t)+e*t*t for t in np.linspace(0,1,n+1)]
    return o+[p[-1]]
# ---------- Huelle ----------
fenster=[bogen(u(z),BR,b,FH,ST,18) for z,b in FEN];wand=Box(0,0,2*ZW,H)
for p in fenster:wand=wand.difference(p)
unten=Box(0,0,2*ZW,BR-.06);R.flaeche(fw,unten,'putz',GRUEN,raster=.15,extra=WANDFL);R.flaeche(fw,wand.difference(unten),'ziegel',ZIEGEL,raster=.13)
R.kasten(fw,0,2*ZW,BR-.075,BR-.03,0,.022,'putz',np.array(GRUEN)*.55,extra=GLANZ,fase=.008,teil=.2,ohne='wuU')
for (z,b),p in zip(FEN,fenster):
    m=u(z);r_=((b*b/4+ST*ST)/(2*ST));top=lambda q:BR+FH-r_+max(0,r_*r_-(q-m)**2)**.5-.03
    R.leibung(fw,p,0,-WD,'ziegel',KALK,teil=.12);bogenring(R,fw,m,BR,b,FH,ST,'ziegel',(.80,.62,.58),breite=.25,vor=.03)
    ra=p.difference(p.buffer(-.05));R.flaeche(fw,ra,'putz',STAHL,raster=.2,w=-.22,extra=METALL+30);R.flaeche(fw,ra,'putz',STAHL,raster=.2,w=-.28,rueck=True,extra=METALL+30);ri_=list(p.buffer(-.05).exterior.coords);um_=1 if p.buffer(-.05).exterior.is_ccw else -1;[R.quad(*[fw.p(*q) for q in ((*a,-.22),(*c,-.22),(*c,-.28),(*a,-.28))][::um_],'putz',STAHL,extra=METALL+30) for a,c in zip(ri_,ri_[1:])]
    n=5 if b>1.5 else 4
    for i in range(1,n):q=m-b/2+b*i/n;eisen(fw,q-.012,q+.012,BR+.04,top(q),-.275,-.235)
    for h in (.50,1.0,1.5):eisen(fw,m-b/2+.04,m+b/2-.04,BR+h-.012,BR+h+.012,-.27,-.24)
    eisen(fw,m-b/2+.04,m+b/2-.04,BR+FH-ST-.02,BR+FH-ST+.02,-.285,-.225)
    R.kasten(fw,m-b/2-.12,m+b/2+.12,BR-.05,BR+.002,-.22,.20,'platten',(.62,.66,.68),fase=.012,teil=.1,ohne='w')      # Fensterbank aus Schiefer
for f,l in ((fs,XT),(fn,XT),(fo,2*ZW)):
    R.flaeche(f,Box(0,0,l,1.42),'putz',GRUEN,raster=.17,extra=WANDFL);R.flaeche(f,Box(0,1.42,l,H),'ziegel',KALK if f is not fo else ZIEGEL,raster=.17);R.kasten(f,0,l,1.42,1.475,0,.026,'putz',np.array(GRUEN)*.55,extra=GLANZ,fase=.008,teil=.25,ohne='wuU')
R.flaeche(fb,Box(0,0,XT,2*ZW),'putz',(.42,.385,.315),raster=.12,extra=BODENFL)
# Kappendecke: flache Ziegelgewoelbe zwischen Eisentraegern
TR=[-ZW,-ZW/3,ZW/3,ZW]
for a,b in zip(TR,TR[1:]):
    ri=[(a+(b-a)*t,H-.30+.26*math.sin(math.pi*t)**.8) for t in np.linspace(0,1,11)];G=np.array([[(x,y,z) for x in np.linspace(0,XT,30)] for z,y in ri]);haut(R,G,'ziegel',KALK,mitte=(XT/2,99,(a+b)/2))
for z in TR[1:3]:
    f=F((0,H-.34,z),(1,0,0),(0,1,0))
    for q in ((0,.018,-.075,.075),(.018,.16,-.009,.009),(.16,.178,-.075,.075)):eisen(f,0,XT,q[0],q[1],q[2],q[3],teil=.3,ohne='uU')
    for x in np.arange(.25,XT,.5):[R.dreh((x,H-.34,z+s*.05),[(.013,0),(.010,.007),(0,.009)],8,'putz',STAHL,achse=(0,-1,0),extra=METALL+30) for s in (-1,1)]
    R.kasten(fw,u(z)-.14,u(z)+.14,H-.50,H-.34,0,.14,'platten',(1.1,1.08,1.02),fase=.015,ohne='w')                  # Auflager
# Tuer (hinten), Schultafel (Suedwand)
R.kasten(fo,3.6,4.7,0,2.15,0,.05,'putz',PETROL,extra=LACK,fase=.01,teil=.2,ohne='w');[R.kasten(fo,a,b,c,d,.05,.062,'putz',np.array(PETROL)*1.5,extra=LACK,fase=.008,ohne='w',teil=.2) for a,b,c,d in ((3.7,4.1,.18,.95),(4.2,4.6,.18,.95))];[R.kasten(fo,a,b,1.10,2.02,.05,.056,'putz',(.50,.40,.24),extra=GLANZ,ohne='w',teil=.2) for a,b in ((3.7,4.1),(4.2,4.6))]
[eisen(fo,a,b,c,d,0,.10,fase=.008,teil=.2) for a,b,c,d in ((3.5,3.6,0,2.25),(4.7,4.8,0,2.25),(3.5,4.8,2.15,2.25))];[R.dreh(fo.p(x,1.04,.05),[(0,0),(.026,0),(.026,.012),(.010,.02),(.010,.045),(.030,.055),(.030,.075),(0,.085)],14,'putz',MESSING,achse=(-1,0,0),extra=METALL+63) for x in (4.06,4.24)]
a,b=2.45,4.45;R.kasten(fs,XT-b-.07,XT-a+.07,1.02,2.32,0,.04,'paneel',(.8,.7,.6),fase=.008,teil=.2,quer=True,ohne='w');q=[fs.p(XT-b,1.09,.042),fs.p(XT-a,1.09,.042),fs.p(XT-a,2.25,.042),fs.p(XT-b,2.25,.042)];R.quad(*q,'putz',(.035,.085,.085),uv=[(0,1),(1,1),(1,0),(0,0)],extra=TAFEL,teil=.2);R.kasten(fs,XT-b-.05,XT-a+.05,.99,1.02,0,.10,'paneel',(.8,.7,.6),fase=.006,quer=True,teil=.2)
# ---------- Kupferrohre, Ventile, Druckmesser ----------
def ventil(p,w,r=.045,farbe=(.55,.06,.035)):                            # Handrad auf Spindel; w = Richtung zum Betrachter
    p=np.asarray(p,float);w=ein(np.asarray(w,float));f=F(p,np.cross((0,1,0),w),(0,1,0),w);R.dreh(p,[(.024,-.02),(.024,.012),(.012,.02),(.008,.06),(0,.062)],10,'putz',MESSING,achse=w,extra=METALL+63)
    R.rohr([f.p(math.cos(t)*r,math.sin(t)*r,.055) for t in np.linspace(0,2*math.pi,17)],.0065,'putz',farbe,n=6,extra=LACK)
    for t in (0,1,2):c,q=math.cos(t*2.094),math.sin(t*2.094);R.rohr([f.p(0,0,.055),f.p(c*r,q*r,.055)],.004,'putz',farbe,n=5,extra=LACK)
def messer(p,w,r=.07,z=.9):                                             # rundes Messgeraet mit Zeiger
    p=np.asarray(p,float);w=ein(np.asarray(w,float));f=F(p,np.cross((0,1,0),w),(0,1,0),w);R.dreh(p,[(r,0),(r*1.08,.008),(r*1.08,.034),(r*.96,.040),(r*.94,.030)],24,'putz',MESSING,achse=w,extra=METALL+63);R.flaeche(f,kreis(0,0,r*.95,24),'putz',(.78,.74,.64),raster=9,w=.030,extra=GLANZ)
    for i in range(9):t=math.radians(225-i*33.75);d=F(f.p(math.cos(t)*r*.78,math.sin(t)*r*.78,.031),f.u*math.cos(t)+f.v*math.sin(t),f.v*math.cos(t)-f.u*math.sin(t));R.kasten(d,-r*.10,r*.08,-r*.018,r*.018,0,.0012,'putz',(.03,.03,.035),extra=MATT,ohne='w')
    d=F(f.p(0,0,.033),f.u*math.cos(z)+f.v*math.sin(z),f.v*math.cos(z)-f.u*math.sin(z));R.kasten(d,-r*.18,r*.74,-r*.022,r*.022,0,.002,'putz',(.50,.035,.02),extra=MATT,ohne='w');R.dreh(f.p(0,0,.033),[(r*.10,0),(r*.07,.006),(0,.007)],10,'putz',MESSING,achse=w,extra=METALL+63)
for y,x in ((.22,.075),(.36,.075)):rohr(weg([(x,y,-ZW+.02),(x,y,ZW-.02)]),.021)
for z in np.arange(-2.7,2.8,.9):eisen(F((0,.17,z),(0,0,-1),(0,1,0)),-.018,.018,0,.25,0,.10,fase=.004);
for s in (-1,1):
    z=s*1.12;rohr(weg([(.075,.36,z+.05),(.075,.62,z+.05),(.055,.62,z+.05),(.055,1.62,z+.05)],.05),.016);ventil((.095,.62,z+.05),(1,0,0));messer((.035,1.66,z+.05),(1,0,0),.062,.9+s*.5)
rohr(weg([(.30,3.42,-ZW+.09),(XT-.3,3.42,-ZW+.09)]),.034);rohr(weg([(.30,3.30,ZW-.08),(XT-.3,3.30,ZW-.08)]),.026)
# ---------- Tisch: Stahlgestell, Eichenplatte, in der Mitte glasierte Fliesen mit Kupferrand ----------
T0=F((TX-TB/2,0,TL/2),(0,0,-1),(0,1,0));fl0,fl1=TL/2-.72,TL/2+.72;ri=.115
def bohle(a,b,w0,w1,n):
    for i in range(n):t=np.array((1.5,1.40,1.30))*(1+.13*(R.rng.random()-.5));R.kasten(T0,a,b,TH-.05,TH,w0+(w1-w0)*i/n+.0008,w0+(w1-w0)*(i+1)/n-.0008,'tisch',t,fase=.0035,teil=.055)
bohle(0,fl0,0,TB,6);bohle(fl1,TL,0,TB,6);bohle(fl0,fl1,0,ri,1);bohle(fl0,fl1,TB-ri,TB,1)
R.quad(T0.p(fl0,TH,TB-ri),T0.p(fl1,TH,TB-ri),T0.p(fl1,TH,ri),T0.p(fl0,TH,ri),'putz',PETROL,uv=[(0,0),(fl1-fl0,0),(fl1-fl0,TB-2*ri),(0,TB-2*ri)],extra=TISCHFL,teil=.045);R.kasten(T0,fl0,fl1,TH-.05,TH-.004,ri,TB-ri,'putz',STAHL,extra=MATT,ohne='V')
for a,b,c,d in ((fl0-.006,fl1+.006,ri-.006,ri+.004),(fl0-.006,fl1+.006,TB-ri-.004,TB-ri+.006),(fl0-.006,fl0+.004,ri+.004,TB-ri-.004),(fl1-.004,fl1+.006,ri+.004,TB-ri-.004)):R.kasten(T0,a,b,TH-.01,TH+.0012,c,d,'putz',KUPF,extra=METALL+63,ohne='v',teil=.1)
for w in (.03,TB-.07):eisen(T0,.03,TL-.03,TH-.13,TH-.05,w,w+.04,fase=.004,teil=.14)
for a in (.03,TL-.07):eisen(T0,a,a+.04,TH-.13,TH-.05,.07,TB-.07,fase=.004,teil=.14)
for a in (.05,TL/2-.03,TL-.11):
    for w in (.04,TB-.10):
        eisen(T0,a,a+.06,.0,TH-.13,w,w+.06,fase=.005,teil=.15);eisen(T0,a-.02,a+.08,0,.012,w-.02,w+.08)
for w in (.06,TB-.09):eisen(T0,.08,TL-.08,.20,.23,w,w+.03,teil=.2)
for i in range(5):R.kasten(T0,.06,TL-.06,.23,.25,.06+i*.17,.06+(i+1)*.17-.008,'tisch',np.array((1.0,.92,.85))*(1+.1*R.rng.random()),fase=.003,teil=.14)
for i in range(3):                                                      # Schubladen
    a=.17+i*.80;R.kasten(T0,a,a+.76,TH-.235,TH-.135,TB-.10,TB-.052,'putz',PETROL,extra=LACK,fase=.006,teil=.12);R.rohr([T0.p(a+.30,TH-.185,TB-.052),T0.p(a+.30,TH-.185,TB-.028),T0.p(a+.46,TH-.185,TB-.028),T0.p(a+.46,TH-.185,TB-.052)],.006,'putz',MESSING,n=6,extra=METALL+63)
for z,s in ((.98,1),(-.98,-1)):                                          # Gashaehne
    p=v3(TX-.36,TH,z);R.dreh(p,[(.026,0),(.026,.006),(.011,.012),(.010,.10),(.016,.105),(.016,.125),(0,.130)],12,'putz',MESSING,extra=METALL+63);R.rohr([p+v3(0,.115,0),p+v3(.02,.115,-s*.035),p+v3(.03,.112,-s*.06)],.0065,'putz',MESSING,n=8,extra=METALL+63);R.kasten(F(p+v3(0,.13,0),(1,0,0),(0,1,0)),-.022,.022,0,.007,-.006,.006,'putz',(.75,.52,.03),extra=LACK,fase=.002)
# ---------- Kleinteile aus Drehkoerpern ----------
def flasche(x,y,z,r=.04,h=.15,ton=(.16,.07,.02),art='flasche',etikett=None,n=16):
    o=v3(x,y,z);G=GLANZ
    if art=='flasche':pr=[(0,.0),(r*.92,.0),(r,.006),(r,h*.62),(r*.88,h*.72),(r*.45,h*.80),(r*.36,h*.86),(r*.36,h*.95),(r*.50,h*.955),(r*.50,h*.99),(r*.30,h)]
    else:pr=[(0,0),(r*.94,0),(r,.006),(r,h*.80),(r*.93,h*.86),(r*.86,h*.87),(r*.86,h*.90),(r*.97,h*.905),(r*.97,h*.925),(r*.5,h*.94)]
    R.dreh(o,pr,n,'putz',ton,extra=G)
    if art=='flasche':R.dreh(o+v3(0,h*.985,0),[(r*.30,0),(r*.36,.012),(r*.36,.022),(0,.024)],10,'putz',(.52,.34,.18) if rs.random()<.6 else np.array(ton)*.9,extra=MATT)
    else:R.dreh(o+v3(0,h*.92,0),[(r*.98,0),(r*1.0,.010),(r*.9,.016),(r*.18,.018),(r*.12,.030),(r*.24,.042),(0,.050)],14,'putz',np.array(ton)*.6+.25,extra=GLANZ)
    if etikett is not None:
        a=etikett;e=.62;hh=h*(.16 if art=='flasche' else .22);m=h*(.32 if art=='flasche' else .42);P=[];UV=[];I=[]
        for i in range(7):
            q=a+(i/6-.5)*2*e
            for s in (-1,1):P.append(o+v3(math.sin(q)*(r+.0008),m+s*hh,math.cos(q)*(r+.0008)));UV.append((0,0))
        for i in range(6):I+=[2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3]
        N=[v3(math.sin(a+(i//2/6-.5)*2*e),0,math.cos(a+(i//2/6-.5)*2*e)) for i in range(14)];R.add(P,N,UV,I,'putz',(.80,.72,.55),MATT)
FARBEN=[(.16,.065,.018),(.16,.065,.018),(.10,.045,.015),(.03,.10,.06),(.05,.09,.16),(.62,.60,.55),(.70,.52,.08),(.55,.16,.07),(.12,.28,.40),(.22,.35,.14),(.74,.72,.68)]
def reihe(x0,x1,y,z,tief,a,hmax,dicht=1.):                              # Flaschenreihe entlang x, Etikett zeigt nach a
    x=x0
    while x<x1:
        r=rs.uniform(.026,.052);h=min(hmax,rs.uniform(2.4,4.2)*r);x+=r
        if x+r>x1:break
        if rs.random()<dicht:flasche(x,y,z+rs.uniform(-1,1)*max(0,tief-r),r,h,FARBEN[rs.integers(len(FARBEN))],'flasche' if rs.random()<.6 else 'dose',a+rs.uniform(-.25,.25))
        x+=r+rs.uniform(.006,.03)
LEDER=[(.30,.10,.06),(.12,.16,.10),(.10,.12,.18),(.34,.22,.10),(.20,.08,.09),(.42,.34,.22),(.16,.10,.07)]
def buecher(x0,x1,y,z,richt,hoch=(.17,.25)):                           # stehende Buecher mit Rundruecken, Ruecken zeigt nach richt (+1 = +z)
    x=x0;f0=F((0,0,z),(richt,0,0),(0,1,0))
    while True:
        b=rs.uniform(.018,.045);h=rs.uniform(*hoch);t=rs.uniform(.12,.17)
        if x+b>x1:break
        c=np.array(LEDER[rs.integers(len(LEDER))])*rs.uniform(.8,1.25);u0,u1=sorted((x*richt,(x+b)*richt));f=F((0,y,z),(richt,0,0),(0,1,0));w1=rs.uniform(-.012,.004)
        R.kasten(f,u0+.0015,u1-.0015,.004,h-.004,-t+w1,w1-.006,'putz',(.74,.68,.54),extra=MATT,ohne='Wv')
        for a,b_ in ((u0,u0+.003),(u1-.003,u1)):R.kasten(f,a,b_,0,h,-t+w1,w1,'paneel',c*3.0,extra=0,ohne='v')
        mu=(u0+u1)/2;rad=(u1-u0)/2;P=[];N=[];UV=[];I=[]
        for i in range(6):
            q=(i/5-.5)*math.pi;n=f.u*math.sin(q)+f.w*math.cos(q)
            for v in (0,h):P.append(f.p(mu+math.sin(q)*rad,v,w1+math.cos(q)*rad*.45));N.append(n);UV.append((i*.01,-v))
        for i in range(5):I+=[2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3]
        R.add(P,N,UV,I,'paneel',c*3.0)
        for v in (.16,.22,.80):
            for i in range(5):
                q0,q1=(i/5-.5)*math.pi,((i+1)/5-.5)*math.pi;g=lambda q,v_:f.p(mu+math.sin(q)*(rad+.0006),v_*h,w1+math.cos(q)*(rad*.45+.0006));R.quad(g(q0,v),g(q1,v),g(q1,v+.012),g(q0,v+.012),'putz',(.72,.52,.22),extra=METALL+50)
        x+=b+.001+(.03 if rs.random()<.06 else 0)
# ---------- Moebel und Fundstuecke (Scans) ----------
ORT=dict(l_hutch=(27,None),l_regal=(28,None),l_lade=(29,None),l_buch1=(30,0),l_uhr=(30,1),l_mikro=(30,2),l_lampe=(30,3),l_blatt=(31,0),l_topf2=(31,1),l_erde=(31,1),l_dick=(31,2),l_hocker=(31,3),l_brenner=(32,0),l_messing=(32,1),l_muschel=(32,2),l_rahmen=(32,3),l_rohr=(33,0),l_birne=(33,0),l_wal=(33,1),l_krug=(33,2),l_kompass=(33,3),l_notiz=(34,0),l_lupe=(34,1),l_leiter=(34,2))
_c={};_m={};_a={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
def viertel(uv,q):return uv if q is None else (np.clip(uv,0,1)*.992+.004+np.array([q%2,q//2]))/2
def setz(n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),art=None,teil=None):
    F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
    def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
    for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
        if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
    l,q=ORT[n];uv=viertel(F_[:,6:8].astype(float),q)
    if l-24 not in _m:_m[l-24]=cv2.imread(f'roh_labor/{l-24:02d}_m.png',0)
    me=_m[l-24][(uv[:,1]%1*1023).astype(int),(uv[:,0]%1*1023).astype(int)]/255.;(teil or R).add(P*s+np.array([x,y,z]),N,uv,I,l,ton,(64+np.round(me*63)).astype(int) if art is None else art)
# hinten und an den Seiten
setz('l_regal',5.75,0,ZW-.24,180,ton=(.62,.50,.42));setz('l_lade',5.3,0,-ZW+.46);setz('l_leiter',6.6,0,2.3,-100)
z=ZW-.24
for y,x0,x1 in ((.107,5.18,5.75),(.392,5.18,5.95),(.672,5.18,6.30),(.96,5.2,5.7),(1.277,5.5,6.30),(1.663,5.18,5.80)):buecher(x0,x1,y,z-.20,-1,(.17,.235))
# Abzug (Nordwand): gefliester Kasten mit Glasscheibe, Lampe und Abluftrohr
def abzug(x0,x1):
    f=fn;t=.78;R.kasten(f,x0,x1,0,.86,0,t-.04,'putz',PETROL,extra=LACK,fase=.008,teil=.18,ohne='wv')
    for i in range(2):a=x0+.04+i*(x1-x0-.04)/2;b=a+(x1-x0-.12)/2;R.kasten(f,a,b,.10,.80,t-.04,t-.02,'putz',np.array(PETROL)*1.35,extra=LACK,fase=.008,teil=.15,ohne='w');R.rohr([f.p((b-.05) if i==0 else a+.05,.50,t-.02),f.p((b-.05) if i==0 else a+.05,.50,t+.012),f.p((b-.05) if i==0 else a+.05,.64,t+.012),f.p((b-.05) if i==0 else a+.05,.64,t-.02)],.006,'putz',MESSING,n=6,extra=METALL+63)
    R.kasten(f,x0-.02,x1+.02,.86,.90,0,t,'platten',(.45,.48,.50),fase=.008,teil=.12,ohne='w');R.quad(f.p(x0+.05,.90,.03),f.p(x1-.05,.90,.03),f.p(x1-.05,2.15,.03),f.p(x0+.05,2.15,.03),'putz',(.50,.52,.46),extra=WANDFL,teil=.12)
    for a,s in ((x0,1),(x1,-1)):
        p=[f.p(a+s*.054,.90,t-.06),f.p(a+s*.054,.90,.03),f.p(a+s*.054,2.15,.03),f.p(a+s*.054,2.15,t-.06)];R.quad(*(p if s>0 else [p[1],p[0],p[3],p[2]]),'putz',(.50,.52,.46),extra=WANDFL,teil=.12);eisen(f,min(a,a+s*.05),max(a,a+s*.05),.90,2.45,0,t-.02,fase=.006,teil=.2,ohne='w')
    eisen(f,x0,x1,2.15,2.45,0,t-.02,c=PETROL,me=0,fase=.01,teil=.15,ohne='w');schrift(R,f.ab(0,0,t-.02),'ABZUG',(x0+x1)/2,2.30,.13,'putz',MESSING,extra=METALL+63,d=.012)
    for v in (1.52,2.12):eisen(f,x0+.05,x1-.05,v,v+.035,t-.075,t-.05,teil=.2)
    for a in (x0+.05,(x0+x1)/2-.015,x1-.08):eisen(f,a,a+.03,1.52,2.15,t-.075,t-.05,teil=.2)
    R.dreh(f.p((x0+x1)/2,2.10,.36),[(.10,0),(.10,.02),(.05,.045),(0,.05)][::1],16,'putz',(1,.80,.52),achse=(0,1,0),extra=LICHT);LAMPEN.append((*f.p((x0+x1)/2,1.98,.36),.55))
    q=f.p((x0+x1)/2,2.45,.36);R.dreh(q,[(.17,0),(.17,.02),(.13,.05),(.13,1.4)],18,'putz',(.42,.44,.46),extra=METALL+50)
    for i,(x,c,h) in enumerate(((.25,(.10,.045,.015),.20),(.42,(.05,.09,.16),.16),(1.25,(.62,.60,.55),.17))):flasche(x0+x,.90,-ZW+.22,.045,h,c,'flasche',0.)
abzug(.42,2.12)
# Regal mit Vorraeten (Nordwand hinter dem Abzug)
for y in (1.62,1.98,2.34):
    R.kasten(fn,2.6,4.3,y-.03,y,0,.24,'tisch',(1.1,1.0,.92),fase=.004,teil=.14,ohne='w');[eisen(fn,x,x+.02,y-.20,y-.03,0,.20) for x in (2.75,3.45,4.13)]
    reihe(2.64,4.26,y,-ZW+.13,.075,0,.26,.96)
# Schalttafel und Tesla-Spule (Suedwand)
def schalttafel(x0,x1,y0,y1):
    f=fs;a,b=XT-x1,XT-x0;eisen(f,a-.04,b+.04,y0-.04,y1+.04,0,.05,fase=.008,teil=.2,ohne='w');R.kasten(f,a,b,y0,y1,.05,.066,'putz',(.52,.52,.49),extra=GLANZ,fase=.004,teil=.15,ohne='w')
    for i,s in enumerate((-.30,0,.30)):messer(f.p((a+b)/2+s,y1-.20,.066),(0,0,-1),.105,.5+i*.6)
    for i in range(4):
        x=(a+b)/2-.39+i*.26;y=y0+.30;[R.kasten(f,x-.055,x-.035 if s<0 else x-.035,y+q-.012,y+q+.012,.066,.085,'putz',KUPF,extra=METALL+63) for s in (1,) for q in (-.09,.09)];hoch=i!=2
        for s in (-1,1):[R.kasten(f,x+s*.035-.009,x+s*.035+.009,y+q-.016,y+q+.016,.066,.096,'putz',KUPF,extra=METALL+63,fase=.002) for q in (-.09,.09)];p=f.p(x+s*.035,y-.09,.090);e=f.p(x+s*.035,y+.13,.092) if hoch else f.p(x+s*.035,y+.02,.27);R.rohr([p,e],.0075,'putz',KUPF,n=6,extra=METALL+63)
        p=(f.p(x-.045,y+.13,.092),f.p(x+.045,y+.13,.092)) if hoch else (f.p(x-.045,y+.02,.27),f.p(x+.045,y+.02,.27));R.rohr(p,.010,'putz',(.02,.02,.022),n=8,extra=GLANZ);R.rohr([(p[0]+p[1])/2,(p[0]+p[1])/2+((0,.055,0) if hoch else np.array((0,.02,-.05)))],.011,'putz',(.02,.02,.022),n=8,extra=GLANZ);R.dreh(f.p(x,y+.25,.066),[(.020,0),(.020,.012),(.015,.026),(0,.032)],12,'putz',(1,.42,.10) if hoch else (.10,.02,.01),achse=f.w,extra=LICHT if hoch else GLANZ)
schalttafel(1.05,2.25,1.55,2.55)
def tesla(x,z,s=1.):
    o=v3(x,0,z);R.kasten(F(o,(1,0,0),(0,1,0)),-.34,.34,.0,.52,-.30,.30,'putz',PETROL,extra=LACK,fase=.012,teil=.15);R.kasten(F(o,(1,0,0),(0,1,0)),-.36,.36,.52,.56,-.32,.32,'tisch',(1.1,1.0,.9),fase=.006,teil=.12);p=[o+v3(math.cos(t)*(.17+t*.0055),.585+t*.0028,math.sin(t)*(.17+t*.0055)) for t in np.linspace(0,2*math.pi*4,110)];R.rohr(p,.0075,'putz',KUPF,n=7,extra=METALL+63)
    for i in range(4):t=i*math.pi/2+.4;R.kasten(F(o+v3(math.cos(t)*.24,.56,math.sin(t)*.24),(math.cos(t),0,math.sin(t)),(0,1,0)),-.09,.09,0,.02,-.012,.012,'putz',(.03,.03,.035),extra=GLANZ)
    n=74;pr=[(.075,0)]
    for i in range(n):y=.02+i*.0125;pr+=[(.0795,y+.003),(.0815,y+.00625),(.0795,y+.0095)]
    R.dreh(o+v3(0,.56,0),pr+[(.075,.97)],20,'putz',(.70,.30,.13),extra=METALL+58);R.dreh(o+v3(0,1.53,0),[(.085,0),(.085,.03),(.03,.045),(.03,.10)],16,'putz',(.03,.03,.035),extra=GLANZ);R.dreh(o+v3(0,1.70,0),[(.0,-.07),(.12,-.07)]+[(.17+.072*math.sin(t),-.072*math.cos(t)) for t in np.linspace(0,math.pi,12)]+[(.12,.07),(0,.07)],30,'putz',(.62,.63,.65),extra=METALL+60)
    rohr([o+v3(.30,.57,.0),o+v3(.34,.40,.05),o+v3(.40,.05,.10),o+v3(.55,.03,.35)],.009,(.02,.02,.022),me=0)
tesla(.62,ZW-.55)
# Fensterbaenke: Pflanzen, Waage; die Kolben mit Loesungen kommen als echtes Glas aus laborraum.js
setz('l_dick',.06,BR,-2.30,40,1.05);setz('l_topf2',.05,BR,1.62,0,.62);setz('l_erde',.05,BR,1.62,0,.62);setz('l_blatt',.05,BR,1.62,160,.62,ton=(1.15,1.15,1.1))
def waage(x,y,z,g):                                                     # Balkenwaage aus Messing
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));m=dict(layer='putz',tint=MESSING,extra=METALL+63);R.kasten(f,-.16,.16,0,.028,-.06,.06,'tisch',(1.0,.85,.75),fase=.005);R.dreh(f.p(0,.028),[(.030,0),(.022,.01),(.008,.02),(.007,.20),(.012,.215),(0,.225)],12,**m);ne=.055
    a,b=f.p(-.13,.225-ne*.5),f.p(.13,.225+ne*.5);R.rohr([a,f.p(0,.235),b],[.0035,.006,.0035],'putz',MESSING,n=6,extra=METALL+63)
    for p in (a,b):
        q=p-v3(0,.13,0);[R.rohr([p,q+v3(math.cos(t)*.042,0,math.sin(t)*.042)],.0009,'putz',MESSING,n=3,extra=METALL+63) for t in (0,2.1,4.2)];R.dreh(q,[(0,-.006),(.03,-.004),(.044,.002),(.045,.004),(.03,-.002),(0,-.004)],18,**m)
waage(.09,BR,-.62,0)
# ---------- auf dem Tisch (Mitte bleibt frei fuer den Versuch) ----------
setz('l_notiz',1.90,TH,1.02,97,1.);setz('l_mikro',1.34,TH,1.14,60,1.05)
def buchstapel(x,y,z,l):
    for i,(a,b,h,g,c) in enumerate(l):
        q=math.radians(g);f=F((x,y,z),(math.cos(q),0,math.sin(q)),(0,1,0));R.kasten(f,-a/2,a/2,.003,h-.003,-b/2+.005,b/2-.004,'putz',(.74,.68,.54),extra=MATT);[R.kasten(f,-a/2-.004,a/2+.004,v,v+.003,-b/2-.004,b/2+.003,'paneel',np.array(c)*3) for v in (0,h-.003)];R.kasten(f,-a/2-.004,a/2+.004,0,h,-b/2-.007,-b/2-.003,'paneel',np.array(c)*3,fase=.001);y+=h
buchstapel(1.36,TH,-1.10,[(.24,.17,.036,82,LEDER[1]),(.22,.155,.028,96,LEDER[0]),(.20,.145,.032,74,LEDER[3])])
def schutzbrille(x,y,z,g):
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0))
    for s in (-1,1):
        c=lambda t,r,w:f.p(s*.036+math.cos(t)*r*.034*1.0,.028+math.sin(t)*r*.026,w);G=[[c(t,1.,0.) for t in np.linspace(0,2*math.pi,21)],[c(t,1.05,.012) for t in np.linspace(0,2*math.pi,21)],[c(t,.93,.018) for t in np.linspace(0,2*math.pi,21)]];haut(R,G,'putz',(.02,.05,.055),extra=GLANZ,mitte=f.p(s*.036,.028,-.02));haut(R,[[c(t,r_,.014) for t in np.linspace(0,2*math.pi,21)] for r_ in (.0,.5,.95)],'putz',(.20,.30,.32),extra=GLANZ,mitte=f.p(s*.036,.028,-.2))
        R.rohr([f.p(s*.070,.032,.004),f.p(s*.082,.030,-.03),f.p(s*.080,.018,-.10),f.p(s*.045,.012,-.145),f.p(0,.010,-.155)],[.004,.007,.007,.007,.007],'putz',(.50,.16,.03),n=6,extra=LACK)
    R.rohr([f.p(-.006,.034,.010),f.p(.006,.034,.010)],.006,'putz',(.02,.05,.055),n=6,extra=GLANZ)
schutzbrille(1.80,TH,.72,-60)
# Reagenzglasgestell und Vorratsflaschen
f=F((1.93,TH,-1.02),(0,0,-1),(0,1,0))
for v in (.012,.075):R.kasten(f,0,.25,v,v+.010,-.03,.03,'tisch',(2.0,1.7,1.3),fase=.002)
for a in (0,.244):R.kasten(f,a,a+.006,0,.10,-.03,.03,'tisch',(2.0,1.7,1.3),fase=.001,quer=True)
for i,c in enumerate([(.55,.16,.07),(.72,.55,.08),(.10,.30,.16),(.08,.18,.42),(.60,.62,.60)]):
    o=f.p(.035+i*.045,.022,0);R.dreh(o,[(0,0),(.0055,.0015),(.0082,.007),(.0085,.012),(.0085,.055+.01*(i%3))],12,'putz',c,extra=GLANZ,deckel=True)
for x,z,r,h,c,a in ((1.30,-.84,.036,.115,(.66,.50,.07),'dose'),(1.31,-.75,.034,.105,(.10,.10,.11),'dose'),(1.26,.82,.036,.13,(.16,.065,.018),'flasche'),(1.27,.92,.032,.11,(.62,.62,.60),'dose')):flasche(x,TH,z,r,h,c,a,1.57)
setz('l_hocker',2.62,0,1.05,15);setz('l_hocker',2.70,0,-1.15,70,1.02);setz('l_messing',1.50,.25,.62,10,1.05);setz('l_krug',1.62,.25,-.52,80,.62);buecher(1.40,1.80,.25,-.95+.1,1)
# Haengelampe ueber dem Tisch und Wandleuchten
R.rohr([(TX,H-.05,0),(TX,3.09,0)],.008,'putz',(.03,.03,.035),n=6,extra=GLANZ);setz('l_lampe',TX,3.1,0,0,.9,ton=(.55,.90,.92));R.dreh((TX,1.965,0),[(.205,0),(.0,.002)],24,'putz',(1,.86,.62),achse=(0,-1,0),extra=LICHT)
def wandlicht(o,w,st=.9):                                                # Messingarm mit Opalglaskugel
    o=np.asarray(o,float);w=np.asarray(w,float);R.dreh(o,[(0,0),(.055,0),(.055,.010),(.030,.018),(0,.020)],18,'putz',MESSING,achse=w,extra=METALL+63);R.rohr([o+w*a+v3(0,b,0) for a,b in ((.01,0),(.08,-.03),(.15,-.05),(.20,-.03),(.21,.02))],.0075,'putz',MESSING,n=8,extra=METALL+63)
    c=o+w*.21+v3(0,.02,0);R.dreh(c,[(.010,0),(.040,.006),(.044,.018),(.036,.026)],16,'putz',MESSING,extra=METALL+63);R.dreh(c+v3(0,.022,0),[(.034,0)]+[(.075*math.sin(t),.066-.075*math.cos(t)) for t in np.linspace(.50,math.pi,12)],20,'putz',(1,.80,.52),extra=LICHT);LAMPEN.append((*(c+w*.02+v3(0,.09,0)),st))
for z in (1.12,-1.12):wandlicht((0,2.18,z),(1,0,0))
for x,z,s in ((4.75,-ZW,1),(4.75,ZW,-1)):wandlicht((x,2.35,z),(0,0,s))
# ---------- Licht einrechnen ----------
def farben(D):                                                         # mittlere Rueckstrahlung je Punkt
    if not _a:
        import schau                                                   # gemessene Mittelwerte der 24 Stadtoberflaechen
        for k,i in netz.ID.items():
            if k in schau.C:_a[i]=np.array(schau.C[k])
    a=np.zeros((len(D['P']),3))
    for l in np.unique(D['L']):
        m=D['L']==l
        if l<24:a[m]=_a[l]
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
    for (z,b),p in zip(FEN,fenster):
        g=.17;x=[(a,c) for a in np.arange(u(z)-b/2+g/2,u(z)+b/2,g) for c in np.arange(BR+g/2,BR+FH,g) if p.contains(Point(a,c))];Q+=[fw.p(a,c,-WD-.01) for a,c in x];A+=[p.area/len(x)]*len(x)
    Q=np.array(Q);A=np.array(A);print('Fensterpunkte',len(Q));himmel=np.zeros(nv);sonne=np.zeros(nv);lampe=np.zeros(nv);strahler=np.zeros(nv);o=P+N*.006
    for a in range(0,nv,6000):
        oo=o[a:a+6000];n=N[a:a+6000];q=Q[None]+rng.uniform(-.5,.5,(len(oo),len(Q),3))*np.array([0,.17,.17]);d=q-oo[:,None];r2=(d*d).sum(-1);r=np.sqrt(r2);cv=np.einsum('ijk,ik->ij',d,n)/r;cw=-d[...,0]/r;m=(cv>0)&(cw>0);i,j=np.where(m);v=np.zeros(m.shape);v[i,j]=frei(oo[i],q[i,j]);L=np.where(d[...,1]>0,1.,.45)
        himmel[a:a+6000]=(v*L*cv*cw/(r2+A)*A/math.pi*m).sum(1)
    sd=ein(v3(-math.cos(.24)*.945,math.sin(.24),math.cos(.24)*.326));c=np.clip(N@sd,0,None);m=c>0;r=s.run(o[m].astype(np.float32),np.broadcast_to(sd.astype(np.float32),(m.sum(),3)).copy(),query='INTERSECT');sonne[m]=c[m]*(r<0)
    for l in LAMPEN:
        q=np.array(l[:3]);d=q-o;r2=(d*d).sum(1);c=np.einsum('ij,ij->i',d,N)/np.sqrt(r2);m=c>0;v=frei(o[m],np.broadcast_to(q,(m.sum(),3)),.17);lampe[m]+=l[3]*v*c[m]/(r2[m]+.02)/math.pi
    q=v3(TX,1.90,0);d=q-o;r2=(d*d).sum(1);r=np.sqrt(r2);c=np.einsum('ij,ij->i',d,N)/r;w=d[:,1]/r;m=(c>0)&(w>.35);strahler[m]=(frei(o[m],np.broadcast_to(q,(m.sum(),3)),.02)*c[m]/(r2[m]+.02)*np.clip((w[m]-.40)/.35,0,1))/math.pi*3.2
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
    json.dump(dict(skala=[sk['A'],sk['Z'],sk['E']],raum=[XT,H,ZW],fenster=FEN,br=BR,fh=FH,st=ST,wd=WD,tisch=[TX,TB,TL,TH],lampen=[[round(float(q),3) for q in l] for l in LAMPEN]),open('fertig/labor.json','w'));print('fertig',round(time.time()-t0,1),'s')
