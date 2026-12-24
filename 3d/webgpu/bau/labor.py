# Trennlabor: Raum im Obergeschoss. Eigene Koordinaten (x vom Fenster in den Raum, y hoch, z nach Sueden, Dielen y=0, Tischplatte y=0,90)
# Rechnet das Licht je Punkt fest ein: A = Himmel durch die Fenster, Z = zurueckgeworfenes Sonnenlicht, E = Lampen (jeweils mit fuenf Reflexionen)
import os,sys,json,math,time,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import netz;from netz import *;import packen as pk
from embreex import rtcore_scene as rs_;from embreex.mesh_construction import TriangleMesh
netz.ID.update(tisch=24,boden=25,paneel=26)
XT,ZW,H=6.4,2.6,3.1;FEN=[(1.65,1.02),(0.,1.50),(-1.65,1.02)];BR,FH,ST,WD=.94,1.86,.42,.42;TX,TB,TL,TH=1.60,.92,2.6,.90   # Tisch: Mitte x, Breite, Laenge, Hoehe
GLANZ,MATT,LICHT,TAFEL,LACK,METALL=1,2,3,4,5,128;   # Art: 0/64-127 Textur (64 + Metallanteil), 1-4 nur Farbe, 128-191 nur Farbe mit Metallanteil
rs=np.random.default_rng(5);R=Netz();R.rng=np.random.default_rng(8)
WAND=(.60,.70,.61);WEISS=(1.75,1.70,1.55);MESSING=(.78,.55,.24);EISEN=(.10,.10,.11);LAMPEN=[]
u=lambda z:ZW-z
fw=F((0,0,ZW),(0,0,-1),(0,1,0));fs=F((XT,0,ZW),(-1,0,0),(0,1,0));fn=F((0,0,-ZW),(1,0,0),(0,1,0));fo=F((XT,0,-ZW),(0,0,1),(0,1,0));fb=F((0,0,ZW),(1,0,0),(0,0,-1));fd=F((0,H,-ZW),(1,0,0),(0,0,1))
def bal(a,b,br,ho,layer='balken',ton=(1,1,1),fase=.012,ohne='',teil=.26):
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);d/=L;h=v3(0,1,0) if abs(d[1])<.98 else v3(1,0,0);x=ein(np.cross(d,h));f=F(a,x,d,np.cross(x,d));R.kasten(f,-br/2,br/2,0,L,-ho/2,ho/2,layer,np.asarray(ton)*(1+.14*(R.rng.random()-.5)),fase=min(fase,br*.2,ho*.2),ohne=ohne,teil=teil)
# ---------- Huelle ----------
fenster=[bogen(u(z),BR,b,FH,ST,14) for z,b in FEN];wand=Box(0,0,2*ZW,H)
for p in fenster:wand=wand.difference(p)
R.flaeche(fw,wand,'putz',WAND,raster=.15)
for (z,b),p in zip(FEN,fenster):
    R.leibung(fw,p,0,-WD,'putz',WEISS,teil=.12);rahmen=p.difference(p.buffer(-.055));R.flaeche(fw,rahmen,'lack',WEISS,raster=.2,w=-.21);R.flaeche(fw,rahmen,'lack',WEISS,raster=.2,w=-.29,rueck=True);R.leibung(fw,p.buffer(-.055),-.21,-.29,'lack',WEISS,teil=.2)
    k=lambda u0,u1,v0,v1,w0=-.285,w1=-.215:R.kasten(fw,u0,u1,v0,v1,w0,w1,'lack',WEISS,fase=.006,quer=v1-v0>u1-u0,teil=.2)
    m=u(z);top=lambda q:BR+FH-ST+max(0,(((b*b/4+ST*ST)/(2*ST))**2-(q-m)**2)**.5-((b*b/4+ST*ST)/(2*ST)-ST))-.03
    k(m-.03,m+.03,BR+.05,BR+FH-.03);k(m-b/2+.05,m+b/2-.05,BR+1.19,BR+1.245);n=3 if b>1.3 else 2
    for s in (-1,1):
        for i in range(1,n-1 if n==3 else 1):k(m+s*b/4-.011,m+s*b/4+.011,BR+.05,top(m+s*b/4),-.265,-.235)
        for h in (.42,.81):k(min(m,m+s*(b/2-.05)),max(m,m+s*(b/2-.05)),BR+h-.011,BR+h+.011,-.265,-.235)
    R.kasten(fw,m-b/2-.09,m+b/2+.09,BR-.045,BR+.002,-.21,.15,'tisch',(1.5,1.4,1.3),fase=.010,teil=.1);R.kasten(fw,m-b/2-.04,m+b/2+.04,BR-.11,BR-.045,.0,.045,'paneel',(.9,.9,.9),quer=True,fase=.006,teil=.2)
def getaefel(f,a,b,h=.84,ton=(.95,.95,.95)):
    R.flaeche(f,Box(a,.1,b,h),'paneel',ton,raster=.14,w=.022);R.kasten(f,a,b,h,h+.045,0,.05,'paneel',np.asarray(ton)*.9,quer=True,fase=.008,teil=.2,ohne='uUw');R.kasten(f,a,b,0,.12,0,.036,'paneel',np.asarray(ton)*.8,quer=True,fase=.006,teil=.2,ohne='uUwv')
getaefel(fw,0,2*ZW,.80);getaefel(fs,0,XT);getaefel(fn,0,XT);getaefel(fo,0,3.02);getaefel(fo,4.1,2*ZW)
for f,l in ((fs,XT),(fn,XT),(fo,2*ZW)):R.flaeche(f,Box(0,0,l,H),'putz',WAND,raster=.17)
R.flaeche(fb,Box(0,0,XT,2*ZW),'boden',(1.25,1.18,1.1),raster=.12);R.flaeche(fd,Box(0,0,XT,2*ZW),'boden',(.80,.74,.66),raster=.18,quer=True)
for x in (.62,1.86,3.1,4.34,5.58):bal((x,H-.10,-ZW),(x,H-.10,ZW),.15,.20,ton=(1.15,.95,.75),ohne='vV')
bal((0,H-.30,-.95*2),(XT,H-.30,-.95*2),.18,.20,ton=(1.1,.9,.72),ohne='vV');bal((0,H-.30,.95*2),(XT,H-.30,.95*2),.18,.20,ton=(1.1,.9,.72),ohne='vV')
# Tuer (Ostwand), Tafel (Suedwand)
R.kasten(fo,3.09,4.03,0,2.06,0,.05,'paneel',(.62,.66,.70),fase=.01,teil=.2,ohne='w');[R.kasten(fo,a,b,c,d,0,.09,'paneel',(.5,.5,.5),fase=.01,teil=.2,quer=d-c<.2) for a,b,c,d in ((2.98,3.09,0,2.17),(4.03,4.14,0,2.17),(2.98,4.14,2.06,2.17))]
R.dreh(fo.p(3.96,1.02,.05),[(.0,.0),(.026,.0),(.026,.012),(.010,.02),(.010,.045),(.030,.055),(.030,.075),(.0,.085)],14,'putz',MESSING,achse=(-1,0,0),extra=METALL+63)
R.kasten(fs,1.60,3.42,1.02,2.12,0,.035,'paneel',(.8,.7,.6),fase=.008,teil=.2,quer=True,ohne='w');R.quad(fs.p(1.66,1.08,.037),fs.p(3.36,1.08,.037),fs.p(3.36,2.06,.037),fs.p(1.66,2.06,.037),'putz',(.1,.14,.125),uv=[(0,1),(1,1),(1,0),(0,0)],extra=TAFEL,teil=.2);R.kasten(fs,1.62,3.40,1.0,1.03,0,.085,'paneel',(.8,.7,.6),fase=.006,quer=True,teil=.2)
# ---------- Tisch ----------
T0=F((TX-TB/2,0,TL/2),(0,0,-1),(0,1,0));B5=TB/5
for i in range(5):
    t=np.array((1.55,1.45,1.35))*(1+.13*(R.rng.random()-.5));R.kasten(T0,0,TL,TH-.045,TH,i*B5+.0008,(i+1)*B5-.0008,'tisch',t,fase=.0035,teil=.055)
R.kasten(T0,-.012,0,TH-.05,TH+.0,-.004,TB+.004,'tisch',(1.1,1.0,.95),fase=.004,quer=True,teil=.1);R.kasten(T0,TL,TL+.012,TH-.05,TH+.0,-.004,TB+.004,'tisch',(1.1,1.0,.95),fase=.004,quer=True,teil=.1)
for a,b,c,d in ((.07,TL-.07,.06,.085),(.07,TL-.07,TB-.085,TB-.06),(.07,.095,.085,TB-.085),(TL-.095,TL-.07,.085,TB-.085)):R.kasten(T0,a,b,TH-.175,TH-.045,c,d,'tisch',(1.0,.93,.86),fase=.004,teil=.14)
for i in range(4):
    a=.17+i*.575;R.kasten(T0,a,a+.535,TH-.165,TH-.058,TB-.062,TB-.048,'tisch',(1.35,1.25,1.15),fase=.006,teil=.14);R.dreh(T0.p(a+.267,TH-.112,TB-.05),[(0,0),(.009,0),(.007,.012),(.016,.020),(.016,.028),(0,.034)],12,'putz',MESSING,achse=(1,0,0),extra=METALL+63)
bein=[(.030,0),(.034,.02),(.028,.05),(.040,.10),(.043,.18),(.034,.30),(.028,.42),(.034,.50),(.046,.54),(.046,.56),(.036,.58)]
for a in (.10,TL-.10):
    for w in (.10,TB-.10):R.dreh(T0.p(a,0,w),bein,14,'tisch',(1.05,.97,.9),uvs=1.);R.kasten(T0,a-.043,a+.043,.58,TH-.045,w-.043,w+.043,'tisch',(1.05,.97,.9),fase=.004,quer=True,teil=.15)
for w in (.20,.34,.48,.62):R.kasten(T0,.10,TL-.10,.205,.228,w,w+.13,'tisch',np.array((1.0,.92,.85))*(1+.1*R.rng.random()),fase=.004,teil=.14)
for a in (.10,TL-.10):R.kasten(T0,a-.022,a+.022,.165,.205,.10,TB-.10,'tisch',(1.0,.92,.85),fase=.004,quer=True,teil=.2)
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
setz('l_hutch',1.02,0,-ZW+.33);setz('l_regal',1.02,0,ZW-.30,180,ton=(.62,.50,.42));setz('l_uhr',2.12,0,ZW-.20,180);setz('l_lade',2.78,0,-ZW+.46)
for y in (1.579,1.893,2.188):reihe(.60,1.44,y,-ZW+.18,.075,0,.23,.96)
reihe(.60,1.05,1.166,-ZW+.18,.08,0,.28);setz('l_messing',1.26,1.166,-ZW+.25,30,.95);setz('l_krug',2.30,1.082,-ZW+.42,20,.72);setz('l_wal',3.12,1.082,-ZW+.40,60,.40);buecher(2.55,2.82,1.082,-ZW+.42,1)
z=ZW-.30
for y,x0,x1,k in ((.107,.45,1.0,'b'),(.392,.45,1.25,'b'),(.672,.45,1.62,'b'),(.96,.44,.95,'b'),(1.277,.78,1.62,'b'),(1.663,.44,1.10,'b')):buecher(x0,x1,y,z-.20,-1,(.17,.235))
setz('l_buch1',1.60,.96,z-.12,180,1.);R.kasten(F((1.60,.96,z-.12),(-1,0,0),(0,1,0)),-.012,.525,.008,.228,-.055,.088,'putz',(.74,.68,.54),extra=MATT)
reihe(1.12,1.60,1.663,z-.10,.10,math.pi,.3);reihe(1.08,1.60,.107,z-.10,.10,math.pi,.24);reihe(.44,.76,1.277,z-.10,.08,math.pi,.3);setz('l_muschel',1.44,.392,z-.10,200,2.1);setz('l_kompass',.70,2.063,z-.12,190,1.6);setz('l_messing',1.25,2.063,z-.02,0,.9)
setz('l_leiter',5.75,0,1.95,-100);setz('l_rahmen',XT-.012,1.72,-1.2,-90,1.5);f=F((XT-.013,1.72-.30,-1.2-.405),(0,0,1),(0,1,0));R.quad(f.p(0,0),f.p(.81,0),f.p(.81,.60),f.p(0,.60),34,(1,1,1),uv=viertel(np.array([(.03,.82),(.97,.82),(.97,.13),(.03,.13)]),3))
setz('l_hocker',2.52,0,.88,15);setz('l_hocker',.46,0,1.86,70,1.02);setz('l_topf2',.46,.449,1.86,0,.62);setz('l_erde',.46,.449,1.86,0,.62);setz('l_blatt',.46,.449,1.86,160,.62,ton=(1.15,1.15,1.1))
setz('l_messing',1.52,.228,.52,10,1.05);setz('l_krug',1.62,.228,-.40,80,.62);buecher(1.38,1.74,.228,-.93+.1,1)
# auf dem Tisch (Mitte bleibt frei fuer den Versuch)
setz('l_mikro',1.42,TH,1.02,70,1.12);setz('l_notiz',1.84,TH,1.00,97,1.);setz('l_lupe',1.99,TH+.012,.72,60,.78,ax=-90)
def buchstapel(x,y,z,l):
    for i,(a,b,h,g,c) in enumerate(l):
        q=math.radians(g);f=F((x,y,z),(math.cos(q),0,math.sin(q)),(0,1,0));R.kasten(f,-a/2,a/2,.003,h-.003,-b/2+.005,b/2-.004,'putz',(.74,.68,.54),extra=MATT);[R.kasten(f,-a/2-.004,a/2+.004,v,v+.003,-b/2-.004,b/2+.003,'paneel',np.array(c)*3) for v in (0,h-.003)];R.kasten(f,-a/2-.004,a/2+.004,0,h,-b/2-.007,-b/2-.003,'paneel',np.array(c)*3,fase=.001);y+=h
buchstapel(1.36,TH,-.86,[(.24,.17,.036,82,LEDER[1]),(.22,.155,.028,96,LEDER[0]),(.20,.145,.032,74,LEDER[3])]);setz('l_rohr',1.46,TH,-1.12,40,1.28);LAMPEN.append((1.52,1.27,-1.05,.16))
# Reagenzglasgestell
f=F((1.93,TH,-.86),(0,0,-1),(0,1,0))
for v in (.012,.075):R.kasten(f,0,.25,v,v+.010,-.03,.03,'tisch',(2.0,1.7,1.3),fase=.002)
for a in (0,.244):R.kasten(f,a,a+.006,0,.10,-.03,.03,'tisch',(2.0,1.7,1.3),fase=.001,quer=True)
for i,c in enumerate([(.55,.16,.07),(.72,.55,.08),(.10,.30,.16),(.08,.18,.42),(.60,.62,.60)]):
    o=f.p(.035+i*.045,.022,0);R.dreh(o,[(0,0),(.0055,.0015),(.0082,.007),(.0085,.012),(.0085,.055+.01*(i%3))],12,'putz',c,extra=GLANZ,deckel=True)
# Haengelampe ueber dem Tisch und Wandleuchten
setz('l_lampe',TX,H,0,0,.9,ton=(.75,.95,.85));R.dreh((TX,1.965,0),[(.205,0),(.0,.002)],24,'putz',(1,.86,.62),achse=(0,-1,0),extra=LICHT)
for z in (.945,-.945):
    o=v3(0,1.93,z);R.dreh(o,[(0,0),(.052,.0),(.052,.010),(.030,.018),(.0,.020)],18,'putz',MESSING,achse=(1,0,0),extra=METALL+63);R.rohr([o+v3(a,b,0) for a,b in ((.01,0),(.08,-.02),(.14,-.045),(.185,-.03),(.20,.02))],.0075,'putz',MESSING,n=8,extra=METALL+63)
    c=o+v3(.20,.02,0);R.dreh(c,[(.010,0),(.036,.006),(.040,.016),(.034,.024)],16,'putz',MESSING,extra=METALL+63);R.dreh(c+v3(0,.022,0),[(.030,0),(.052,.018),(.064,.045),(.062,.075),(.046,.105),(.034,.118)],18,'putz',(1,.80,.52),extra=LICHT);R.dreh(c+v3(0,.138,0),[(.038,0),(.040,.008),(.022,.018),(.010,.028),(.0,.034)],16,'putz',MESSING,extra=METALL+63)
    LAMPEN.append((*(c+v3(.03,.07,0)),.9))
for x,z,s in ((3.9,-ZW+.16,-1),(4.7,ZW-.16,1)):                              # Leuchten hinten im Raum
    o=v3(x,1.98,z);R.dreh(o,[(.02,0),(.058,.02),(.066,.05),(.058,.09),(.034,.11)],16,'putz',(1,.80,.52),extra=LICHT);R.dreh(o+v3(0,.108,0),[(.036,0),(.020,.02),(0,.03)],12,'putz',MESSING,extra=METALL+63);R.rohr([o+v3(0,-.01,0),o+v3(0,-.03,s*.05),o+v3(0,0,s*.15)],.009,'putz',MESSING,extra=METALL+63);LAMPEN.append((x,2.03,z-s*.10,.9))
# Kleines auf den Fensterbaenken
setz('l_dick',.02,BR,-1.90,40,1.05);setz('l_muschel',.05,BR,.52,150,1.25)
# ---------- Licht einrechnen ----------
def farben(D):                                                         # mittlere Rueckstrahlung je Punkt
    if not _a:
        for i in range(24):b=cv2.imread(f'roh_tex/{i:02d}_a.png',cv2.IMREAD_UNCHANGED)[...,:3];_a[i]=((b/255.)**2.2).mean((0,1))[::-1]
    a=np.zeros((len(D['P']),3))
    for l in np.unique(D['L']):
        m=D['L']==l
        if l<24:a[m]=_a[l]
        else:b=cv2.resize(cv2.imread(f'roh_labor/{l-24:02d}_a.png',cv2.IMREAD_UNCHANGED)[...,:3],(128,128),interpolation=cv2.INTER_AREA);u_=D['UV'][m]%1;a[m]=((b[(u_[:,1]*127).astype(int),(u_[:,0]*127).astype(int)]/255.)**2.2)[:,::-1]
    x=D['X'];a[((x>0)&(x<64))|(x>=128)]=1;return np.clip(a*D['T'],0,.85)
if __name__=='__main__':
    t0=time.time();D=R.daten();m=D['L']==netz.ID['lack'];D['X'][m]=LACK;D['T'][m]=D['T'][m]*.46;P0,N0,I=D['P'],D['N'],D['I'].reshape(-1,3);alb=farben(D)@np.array([.3,.55,.15]);print('Punkte',len(P0),'Dreiecke',len(I))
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
