# Salzlabor: Raum im Haus am Marktplatz, weisser Putz und Holzbalken. Eigene Koordinaten (x vom Fenster in den Raum, y hoch, Boden y=0, Tischplatte y=0,90). In der Stadt schauen die Fenster nach Sueden: x zeigt dort nach Norden, z nach Osten
# Rechnet das Licht je Punkt fest ein: A = Himmel durch die Fenster, Z = zurueckgeworfenes Sonnenlicht, E = Lampen und Ofen (jeweils mit fuenf Reflexionen)
import os,sys,json,math,time,cv2,numpy as np
O_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[O_,os.path.join(O_,'pruefung')];import netz;from netz import *;import packen as pk
from embreex import rtcore_scene as rs_;from embreex.mesh_construction import TriangleMesh
netz.ID.update(tisch=24,boden=25,paneel=26,kachel=35,blatt=36)
XT,ZW,H,HB=6.4,2.6,3.50,3.27;FEN=[(1.65,1.02),(0.,1.50),(-1.65,1.02)];BR,FH,ST,WD=.94,2.14,.50,.42;TX,TB,TL,TH=1.60,.92,2.6,.90   # H = Decke, HB = Unterkante der Deckenbalken; Tisch: Mitte x, Breite, Laenge, Hoehe
GLANZ,MATT,LICHT,TAFEL,LACK,STEIN,GLUT,METALL=1,2,3,4,5,6,7,128   # Art: 0/64-127 Textur (64 + Metallanteil), 1-7 nur Farbe, 128-191 nur Farbe mit Metallanteil
rs=np.random.default_rng(5);R=Netz();R.rng=np.random.default_rng(8);LAMPEN=[]
WAND=np.array((1.20,1.18,1.13));BLAU=(.030,.085,.150);RAHMEN=(.60,.62,.61);EIS=(.250,.420,.510);CREME=(.62,.62,.58);FICHTE=np.array((1.30,1.14,.98));GRUEN=np.array((.022,.120,.085));MESSING=(.78,.55,.24);KUPFER=(.86,.42,.26);STAHL=(.50,.51,.53);SCHWARZ=(.030,.030,.032);ROT=(.42,.022,.016);GELB=(.62,.38,.03);PAPIER=(.74,.68,.54)
u=lambda z:ZW-z
fw=F((0,0,ZW),(0,0,-1),(0,1,0));fs=F((XT,0,ZW),(-1,0,0),(0,1,0));fn=F((0,0,-ZW),(1,0,0),(0,1,0));fo=F((XT,0,-ZW),(0,0,1),(0,1,0));fb=F((0,0,ZW),(1,0,0),(0,0,-1))
def farbig(f,*k,ton=LACK,farbe=BLAU,fase=.004,teil=.25,**a):R.kasten(f,*k,'putz',farbe,fase=fase,teil=teil,extra=ton,**a)          # Kasten nur mit Farbe
UP=v3(0,1,0);me=lambda a=1.:METALL+round(63*a)
def feld(q,x0,y0,x1,y1):a,b=(q%2)*512,(q//2)*512;return [((a+x)/1024,(b+y)/1024) for x,y in ((x0,y1),(x1,y1),(x1,y0),(x0,y0))]              # Ausschnitt des eigenen Blatts (Lage 36), Viertel q
zelle=lambda i:feld(3,(i%4)*128+3,(i//4)*128+3,(i%4)*128+125,(i//4)*128+125)
def bildchen(f,x0,x1,y0,y1,w,uv,ton=(1,1,1),teil=.2):R.quad(f.p(x0,y0,w),f.p(x1,y0,w),f.p(x1,y1,w),f.p(x0,y1,w),'blatt',ton,uv=uv,teil=teil)
def rund(o,r,y0,y1,a,b,uv,ton=(1,1,1),n=8):                             # gebogenes Etikett auf einem Rundkoerper: Mitte bei Winkel a (0 = +x, zu +z hin), Breite b in m
    o=np.asarray(o,float);k=b/r/2;P=[];N=[];U=[];I=[];(u0,v1),(u1,_),(_,v0),_q=uv
    for i in range(n+1):
        t=a+k-2*k*i/n;d=v3(math.cos(t),0,math.sin(t))
        for h,v in ((y0,v1),(y1,v0)):P.append(o+d*r+v3(0,h,0));N.append(d);U.append((u0+(u1-u0)*i/n,v))
    for i in range(n):I+=[2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3]
    R.add(P,N,U,I,'blatt',ton)
# ---------- Huelle: weisser Putz, unten Kacheln in Eisblau, Holzbalkendecke ----------
fw_=lambda m,k,a,r:(m+math.sin(a)*r,k+math.cos(a)*r)
fenster=[bogen(u(z),BR,b,FH,ST,18) for z,b in FEN];wand=Box(0,.845,2*ZW,H)
for p in fenster:wand=wand.difference(p)
R.flaeche(fw,wand,'putz',WAND,raster=.15)
for (z,b),p in zip(FEN,fenster):
    m=u(z);r=(b*b/4+ST*ST)/(2*ST);k=BR+FH-r;w=math.asin(min(1,b/2/r));top=lambda q:k+max(0,r*r-(q-m)**2)**.5
    R.leibung(fw,p,0,-WD,'putz',WAND*1.06,teil=.12);rahmen=p.difference(p.buffer(-.045))
    for s,rk in ((-.21,False),(-.26,True)):R.flaeche(fw,rahmen,'putz',RAHMEN,raster=.2,w=s,rueck=rk,extra=LACK)
    R.leibung(fw,p.buffer(-.045),-.21,-.26,'putz',RAHMEN,teil=.2);nl=round(2*w*(r+.12)/.150)|1
    for i in range(nl):                                                 # Bogen aus Naturstein ueber dem Fenster: Keilsteine, der mittlere ist hoeher
        a,e=-w+2*w*i/nl+.0035/r,-w+2*w*(i+1)/nl-.0035/r;h=.20+.045*(i==nl//2);K=Polygon([fw_(m,k,q,r-.004) for q in np.linspace(a,e,4)]+[fw_(m,k,q,r+h) for q in np.linspace(e,a,4)]);c=np.array((1.30,1.27,1.18))*rs.uniform(.80,1.12);R.flaeche(fw,K,'quader',c,raster=.12,w=.020,off=(i*.37,i*.21));R.leibung(fw,K,.020,-.01,'quader',c,teil=.2,aussen=True)
    n=round(b/.30);sp=BR+FH-ST;q=dict(ton=LACK,farbe=RAHMEN,fase=.003)
    for i in range(1,n):x=m-b/2+b*i/n;farbig(fw,x-.010,x+.010,BR+.03,top(x)-.03,-.252,-.216,**q)
    for h in np.arange(BR+.335,sp-.1,.335):farbig(fw,m-b/2+.03,m+b/2-.03,h-.010,h+.010,-.250,-.218,**q)
    farbig(fw,m-b/2+.03,m+b/2-.03,sp-.022,sp+.022,-.262,-.205,**q)
    R.kasten(fw,m-b/2-.09,m+b/2+.09,BR-.050,BR+.002,-.21,.15,'quader',(1.5,1.5,1.5),fase=.008,teil=.1)
for f,l in ((fs,XT),(fn,XT),(fo,2*ZW)):R.flaeche(f,Box(0,.845,l,H),'putz',WAND,raster=.18)
def sockel(f,a,b):
    R.flaeche(f,Box(a,0,b,.80),'kachel',(1,1,1),raster=.14,w=.012);farbig(f,a,b,.80,.850,0,.024,ton=GLANZ,farbe=CREME,fase=.008,ohne='uUw');farbig(f,a,b,0,.10,0,.020,ton=LACK,farbe=(.105,.062,.036),ohne='uUwv')
sockel(fw,0,2*ZW);sockel(fs,0,XT);sockel(fn,0,XT);sockel(fo,0,3.02);sockel(fo,4.1,2*ZW)
R.flaeche(fb,Box(.012,.012,XT-.012,2*ZW-.012),'boden',(1.08,1.20,1.32),raster=.12)
R.flaeche(F((0,H,-ZW),(1,0,0),(0,0,1)),Box(0,0,XT,2*ZW),'planken',FICHTE*1.42,raster=.16)
fd=lambda x:F((x,0,-ZW),(1,0,0),(0,1,0));TR=[.10,1.34,2.58,3.82,5.06,6.30]
for i,x in enumerate(TR):R.kasten(fd(x),-.075,.075,HB,H,0,2*ZW,'balken',FICHTE*(1.22+.06*(i%3)),fase=.010,teil=.16,ohne='wWV')
for f,l in ((fs,XT),(fn,XT)):R.kasten(f,0,l,HB-.20,HB,0,.110,'balken',FICHTE*.95,fase=.010,teil=.16,ohne='wuU')   # Streichbalken an den Laengswaenden
for f,a,b in ((fo,0,.16),(fo,2*ZW-.16,2*ZW),(fo,2.72,2.88),(fo,4.24,4.40)):R.kasten(f,a,b,.0,HB,0,.030,'balken',FICHTE*.95,fase=.008,teil=.16,quer=True,ohne='wv')   # Fachwerk an der Tuerwand
R.kasten(fo,0,2*ZW,2.30,2.46,0,.034,'balken',FICHTE,fase=.008,teil=.16,ohne='wuU')
# Tuer (Ostwand), Tafel (Suedwand)
[R.kasten(fo,3.09+i*.188+.002,3.09+(i+1)*.188-.002,.01,2.06,0,.044,'tisch',FICHTE*(.92+.05*(i*3%4)),fase=.005,quer=True,teil=.2,ohne='w') for i in range(5)];[R.kasten(fo,3.13,3.99,y,y+.13,.040,.064,'tisch',FICHTE*.84,fase=.006,teil=.2,ohne='w') for y in (.24,1.70)];[R.kasten(fo,a,b,c,d,0,.09,'balken',FICHTE*.80,fase=.01,quer=q,teil=.2,ohne='w') for a,b,c,d,q in ((2.98,3.09,0,2.17,True),(4.03,4.14,0,2.17,True),(2.98,4.14,2.06,2.17,False))]
R.dreh(fo.p(3.96,1.02,.05),[(.0,.0),(.026,.0),(.026,.012),(.010,.02),(.010,.045),(.030,.055),(.030,.075),(.0,.085)],14,'putz',MESSING,achse=(-1,0,0),extra=me())
R.kasten(fs,3.06,4.88,1.02,2.12,0,.035,'paneel',(.7,.6,.5),fase=.008,teil=.2,quer=True,ohne='w');R.quad(fs.p(3.12,1.08,.037),fs.p(4.82,1.08,.037),fs.p(4.82,2.06,.037),fs.p(3.12,2.06,.037),'putz',(.075,.085,.085),uv=[(0,1),(1,1),(1,0),(0,0)],extra=TAFEL,teil=.2);R.kasten(fs,3.08,4.86,1.0,1.03,0,.085,'paneel',(.7,.6,.5),fase=.006,quer=True,teil=.2)
# ---------- Abzugshaube ueber dem Tisch: eisblau lackiert, Kanten, Nieten und Rohr aus Messing ----------
HAUBE=EIS
def haube():
    y0,y1,y2=2.04,2.15,2.76;a,b,c=.52,1.04,.16;K=dict(ton=LACK,farbe=HAUBE)
    for s in (-1,1):
        farbig(F((TX+s*a,0,0),(0,0,-s),(0,1,0)),-b,b,y0,y1,-.012,.0,**K,fase=.003,teil=.12);farbig(F((TX,0,s*b),(s,0,0),(0,1,0)),-a,a,y0,y1,-.012,.0,**K,fase=.003,teil=.12)
        for i in range(17):R.dreh((TX+s*a,y0+.028,-b+.06+i*(2*b-.12)/16),[(.009,0),(.007,.004),(0,.006)],8,'putz',MESSING,achse=(s,0,0),extra=me())
        for i in range(9):R.dreh((TX-a+.06+i*(2*a-.12)/8,y0+.028,s*b),[(.009,0),(.007,.004),(0,.006)],8,'putz',MESSING,achse=(0,0,s),extra=me())
    U_=[v3(TX+sx*a,y1,sz*b) for sx,sz in ((1,1),(1,-1),(-1,-1),(-1,1))];O=[v3(TX+sx*c,y2,sz*c) for sx,sz in ((1,1),(1,-1),(-1,-1),(-1,1))]
    for i in range(4):
        j=(i+1)%4;R.quad(U_[i],U_[j],O[j],O[i],'putz',HAUBE,teil=.13,extra=LACK);R.quad(U_[j]-v3(0,.012,0),U_[i]-v3(0,.012,0),O[i]-v3(0,.012,0),O[j]-v3(0,.012,0),'putz',(.10,.075,.060),teil=.2,extra=MATT);R.rohr([U_[i],O[i]],.012,'putz',MESSING,n=8,extra=me());R.rohr([v3(TX+sx*a,y0,sz*b) for sx,sz in (((1,1),(1,-1),(-1,-1),(-1,1))[k] for k in (i,j))],.009,'putz',MESSING,n=8,extra=me())
    R.dreh((TX,y2-.01,0),[(c*1.30,0),(c*1.30,.018),(.135,.030),(.130,.05),(.130,.80)],24,'putz',MESSING,extra=me())
    for y in (.24,.52):R.dreh((TX,y2+y,0),[(.131,0),(.140,.004),(.140,.030),(.131,.034)],24,'putz',MESSING,extra=me())
    for sx in (-1,1):
        for sz in (-1,1):R.rohr([v3(TX+sx*(a-.05),y1+.02,sz*(b-.10)),v3(TX+sx*(a-.05),HB+.10,sz*(b-.10))],.007,'putz',SCHWARZ,n=6,extra=LACK)
    R.rohr([v3(TX,2.44,0),v3(TX,2.12,0)],.008,'putz',MESSING,n=8,extra=me());R.dreh((TX,1.985,0),[(.150,0),(.146,.004),(.110,.052),(.050,.090),(.024,.105),(.024,.14),(0,.145)],28,'putz',BLAU,extra=LACK);R.dreh((TX,2.0,0),[(.138,0),(.10,.038),(0,.040)],24,'putz',(.80,.78,.70),extra=GLANZ);R.dreh((TX,1.998,0),[(.060,0),(.0,.002)],20,'putz',(1,.86,.62),achse=(0,-1,0),extra=LICHT)
haube()
# ---------- Tisch: Unterbau aus Holz, dicke Stahlplatte mit genieteter Kante, in der Mitte feuerfeste Platten aus Steinzeug ----------
T0=F((TX-TB/2,0,TL/2),(0,0,-1),(0,1,0));ft=F((TX-TB/2,TH,TL/2),(1,0,0),(0,0,-1));BAS=(.088,.093,.101);IN=Box(TB/2-.30,TL/2-.50,TB/2+.30,TL/2+.50)
farbig(T0,-.02,TL+.02,TH-.045,TH,-.02,TB+.02,ton=STEIN,farbe=BAS,fase=.004,teil=.06,ohne='V');R.flaeche(ft,Box(-.016,-.016,TB+.016,TL+.016).difference(IN),'putz',BAS,raster=.055,extra=STEIN)
for a,b,c,d in ((-.024,TL+.024,TB+.020,TB+.024),(-.024,TL+.024,-.024,-.020),(-.024,-.020,-.020,TB+.020),(TL+.020,TL+.024,-.020,TB+.020)):farbig(T0,a,b,TH-.034,TH-.012,c,d,ton=me(.9),farbe=(.30,.31,.33),fase=.001,teil=.1)
for a in np.arange(.06,TL,.165):R.dreh(T0.p(a,TH-.023,TB+.023),[(.0070,0),(.0055,.0032),(0,.0046)],9,'putz',(.34,.35,.37),achse=(1,0,0),extra=me(.9))
R.quad(ft.p(TB/2-.30,TL/2-.5,-.003),ft.p(TB/2+.30,TL/2-.5,-.003),ft.p(TB/2+.30,TL/2+.5,-.003),ft.p(TB/2-.30,TL/2+.5,-.003),'putz',(.05,.045,.04),teil=.06,extra=MATT)
for i in range(4):
    for j in range(2):R.kasten(ft,TB/2-.30+j*.30+.0010,TB/2-.30+(j+1)*.30-.0010,TL/2-.5+i*.25+.0010,TL/2-.5+(i+1)*.25-.0010,-.02,0,'putz',np.array((.43,.445,.44))*rs.uniform(.90,1.08),fase=.0016,teil=.05,ohne='w')
for a,b,c,d in ((.07,TL-.07,.06,.085),(.07,TL-.07,TB-.085,TB-.06),(.07,.095,.085,TB-.085),(TL-.095,TL-.07,.085,TB-.085)):R.kasten(T0,a,b,TH-.175,TH-.045,c,d,'tisch',(.80,.72,.62),fase=.004,teil=.14)
for i in range(4):
    a=.17+i*.575;R.kasten(T0,a,a+.535,TH-.165,TH-.058,TB-.062,TB-.048,'tisch',(1.2,1.06,.90),fase=.006,teil=.14);R.dreh(T0.p(a+.267,TH-.112,TB-.05),[(0,0),(.009,0),(.007,.012),(.016,.020),(.016,.028),(0,.034)],12,'putz',MESSING,achse=(1,0,0),extra=me())
bein=[(.030,0),(.034,.02),(.028,.05),(.040,.10),(.043,.18),(.034,.30),(.028,.42),(.034,.50),(.046,.54),(.046,.56),(.036,.58)]
for a in (.10,TL-.10):
    for w in (.10,TB-.10):R.dreh(T0.p(a,0,w),bein,14,'tisch',(.85,.78,.68),uvs=1.);R.kasten(T0,a-.043,a+.043,.58,TH-.045,w-.043,w+.043,'tisch',(.85,.78,.68),fase=.004,quer=True,teil=.15)
for w in (.20,.34,.48,.62):R.kasten(T0,.10,TL-.10,.205,.228,w,w+.13,'tisch',np.array((.85,.76,.66))*(1+.1*R.rng.random()),fase=.004,teil=.14)
for a in (.10,TL-.10):R.kasten(T0,a-.022,a+.022,.165,.205,.10,TB-.10,'tisch',(.85,.76,.66),fase=.004,quer=True,teil=.2)
for z in (-.60,.60):                                                    # Gashaehne an der hinteren Tischkante
    o=v3(TX-TB/2+.045,TH,z);R.dreh(o,[(.024,0),(.024,.006),(.011,.012),(.011,.060),(.017,.066),(.017,.088),(.008,.096),(0,.098)],16,'putz',MESSING,extra=me())
    for s in (-1,1):R.rohr([o+v3(0,.076,s*.012),o+v3(.004,.076,s*.036),o+v3(.018,.070,s*.050),o+v3(.034,.062,s*.056)],[.0062,.0062,.0052,.0044],'putz',MESSING,n=8,extra=me());farbig(F(o+v3(0,.088,s*.026),(1,0,0),(0,1,0)),-.020,.020,0,.007,-.006,.006,farbe=GELB,fase=.002);R.rohr([o+v3(0,.078,s*.026),o+v3(0,.090,s*.026)],.005,'putz',MESSING,n=8,extra=me())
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
    x=x0
    while True:
        b=rs.uniform(.018,.045);h=rs.uniform(*hoch);t=rs.uniform(.12,.17)
        if x+b>x1:break
        c=np.array(LEDER[rs.integers(len(LEDER))])*rs.uniform(.8,1.25);u0,u1=sorted((x*richt,(x+b)*richt));f=F((0,y,z),(richt,0,0),(0,1,0));w1=rs.uniform(-.012,.004)
        R.kasten(f,u0+.0015,u1-.0015,.004,h-.004,-t+w1,w1-.006,'putz',PAPIER,extra=MATT,ohne='Wv')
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
def buchstapel(x,y,z,l):
    for a,b,h,g,c in l:
        q=math.radians(g);f=F((x,y,z),(math.cos(q),0,math.sin(q)),(0,1,0));R.kasten(f,-a/2,a/2,.003,h-.003,-b/2+.005,b/2-.004,'putz',PAPIER,extra=MATT);[R.kasten(f,-a/2-.004,a/2+.004,v,v+.003,-b/2-.004,b/2+.003,'paneel',np.array(c)*3) for v in (0,h-.003)];R.kasten(f,-a/2-.004,a/2+.004,0,h,-b/2-.007,-b/2-.003,'paneel',np.array(c)*3,fase=.001);y+=h
# ---------- Moebel und Fundstuecke (Scans) ----------
ORT=dict(l_hutch=(27,None),l_regal=(28,None),l_lade=(29,None),l_buch1=(30,0),l_mikro=(30,2),l_dick=(31,2),l_hocker=(31,3),l_brenner=(32,0),l_messing=(32,1),l_rohr=(33,0),l_krug=(33,2),l_notiz=(34,0),l_lupe=(34,1),l_leiter=(34,2),l_loescher=(36,0))
_c={};_m={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
def viertel(uv,q):return uv if q is None else (np.clip(uv,0,1)*.992+.004+np.array([q%2,q//2]))/2
def setz(n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),art=None):
    F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
    def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
    for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
        if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
    l,q=ORT[n];uv=viertel(F_[:,6:8].astype(float),q)
    if l-24 not in _m:_m[l-24]=cv2.imread(f'roh_labor/{l-24:02d}_m.png',0)
    m_=_m[l-24][(uv[:,1]%1*1023).astype(int),(uv[:,0]%1*1023).astype(int)]/255.;R.add(P*s+np.array([x,y,z]),N,uv,I,l,ton,(64+np.round(m_*63)).astype(int) if art is None else art)
# ---------- Brocken: Erz, Koks ----------
_ico={}
def ico(n):
    if n not in _ico:
        if n==0:
            t=(1+5**.5)/2;P=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float);I=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
        else:
            P,I=ico(n-1);k=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);e,u_=np.unique(k,axis=0,return_inverse=True);u_=u_.ravel()+len(P);m=len(I);P=np.concatenate([P,P[e].mean(1)]);a,b,c=u_[:m],u_[m:2*m],u_[2*m:];I=np.concatenate([np.stack(q,1) for q in ((I[:,0],a,c),(I[:,1],b,a),(I[:,2],c,b),(a,b,c))])
        _ico[n]=(P/np.linalg.norm(P,axis=1,keepdims=True),I)
    return _ico[n]
def brocken(x,y,z,r,farbe,saat,sub=2,flach=.82,blank=0.,art=None,lage='fels',mass=17.,ecken=15,rau=.05,dreh=None,rund=.55): # Bruchstein: Kugel, von vielen Ebenen abgeschlagen; farbe = Farbe oder Funktion der Punkte (Mass 1)
    P,I=ico(sub);g=np.random.default_rng(saat);d=np.full(len(P),1.12)
    for k in range(ecken):a=ein(g.normal(size=3));d=np.minimum(d,g.uniform(.66,.98)/np.maximum(P@a,.05))
    for k in range(9):a=ein(g.normal(size=3))*(2.2*1.45**k);d+=rau*1.5/(1+.75*k)*np.sin(P@a+g.uniform(0,6.28))
    w=g.uniform(0,6.28) if dreh is None else dreh;Q=P*d[:,None]*np.array([1.12,flach,g.uniform(.80,1.)]);c,s_=math.cos(w),math.sin(w);Q=np.c_[Q[:,0]*c+Q[:,2]*s_,Q[:,1],Q[:,2]*c-Q[:,0]*s_];T=Q[I];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    k=np.argmax(abs(n),1);h=T*r*mass;U=np.where((k==0)[:,None,None],h[...,[2,1]],np.where((k==1)[:,None,None],h[...,[0,2]],h[...,[0,1]]))+g.random(2)*3
    M=np.zeros_like(Q);[np.add.at(M,I[:,q],n) for q in range(3)];M=M[I]/(np.linalg.norm(M[I],axis=2,keepdims=True)+1e-9);N=n[:,None]*(1-rund)+M*rund;N/=np.linalg.norm(N,axis=2,keepdims=True)
    o=np.array([x,y-Q[:,1].min()*r-.004*r/.05,z]);f=farbe(P[I].reshape(-1,3),g) if callable(farbe) else np.asarray(farbe,float);R.add(T.reshape(-1,3)*r+o,N.reshape(-1,3),U.reshape(-1,2),np.arange(len(I)*3),lage if art is None else 'putz',f,(64+round(blank*63) if blank else 0) if art is None else art)
def fleckig(a,b,k=4.,schaerfe=2.):                                      # zwei Farben, fleckig gemischt
    def f(P,g):
        q=sum(np.sin(P@(g.normal(size=3)*k)+g.uniform(0,6.28)) for _ in range(4))/2.2;t=np.clip(.5+q*schaerfe*.5,0,1)[:,None];return np.array(a)*(1-t)+np.array(b)*t
    return f
# ---------- Kachelofen neben dem Fenster: gruene Napfkacheln, hinter der Gittertuer glimmt das Holz ----------
rg=np.random.default_rng(3);EISEN=(.060,.062,.068)
def kacheln(f,u0,u1,v0,v1,w,n,m,aus=()):                                # n x m Napfkacheln auf der Flaeche f
    a,b=(u1-u0)/n,(v1-v0)/m
    for i in range(n):
        for j in range(m):
            if (i,j) in aus:continue
            c=GRUEN*rg.uniform(.72,1.30)+np.array((.0,.004,.012))*rg.random();x0,x1,y0,y1=u0+i*a+.003,u0+(i+1)*a-.003,v0+j*b+.003,v0+(j+1)*b-.003;e=min(a,b)
            R.kasten(f,x0,x1,y0,y1,w-.004,w+.018,'putz',c,fase=.010,extra=GLANZ,ohne='w');R.dreh(f.p((x0+x1)/2,(y0+y1)/2,w+.018),[(e*.40,-.001),(e*.375,.0075),(e*.335,.0060),(e*.24,.0012),(e*.08,.0008),(0,.0030)],18,'putz',c*1.15,achse=f.w,extra=GLANZ)
def kachelofen(x,z,b=.40,t=.44):
    f=F((x,0,z),(-1,0,0),(0,1,0));q=lambda s_,b_,t_:F((x+s_*b_,0,z-t_/2),(0,0,-s_),(0,1,0));K=dict(extra=MATT)
    R.kasten(f,-b-.16,b+.16,.0,.022,0,t+.42,'quader',(1.35,1.32,1.28),fase=.006,teil=.12,ohne='wv');R.kasten(f,-b+.02,b-.02,.02,.20,0,t-.03,'putz',WAND*1.05,fase=.01,ohne='wv')
    for v0,v1,bb,tt in ((.20,1.04,b,t),(1.12,1.90,b-.085,t-.075)):R.kasten(f,-bb+.012,bb-.012,v0,v1,0,tt-.012,'putz',(.16,.17,.16),ohne='w',**K)
    aus=((1,0),(2,0),(1,1),(2,1));kacheln(f,-b,b,.20,1.04,t-.012,4,4,aus);[kacheln(q(s_,b-.012,t),-t/2,t/2,.20,1.04,0,2,4) for s_ in (-1,1)];kacheln(f,-b+.085,b-.085,1.12,1.90,t-.087,3,4);[kacheln(q(s_,b-.097,t-.075),-(t-.075)/2,(t-.075)/2,1.12,1.90,0,2,4) for s_ in (-1,1)]
    for v0,v1,bb,tt,k in ((.175,.205,b+.018,t+.018,.8),(1.035,1.075,b+.030,t+.030,1.),(1.07,1.12,b+.004,t+.004,1.3),(1.895,1.93,b-.060,t-.050,1.),(1.925,1.985,b-.030,t-.020,1.25),(1.98,2.00,b-.062,t-.052,.8)):R.kasten(f,-bb,bb,v0,v1,0,tt,'putz',GRUEN*k,fase=min(.012,(v1-v0)*.4),extra=GLANZ,teil=.2,ohne='w')
    v0,v1,w=.21,.62,t-.012;R.kasten(f,-.198,.198,v0,v1,w-.05,w+.012,'putz',EISEN,fase=.004,extra=METALL+25,ohne='w');R.quad(f.p(-.150,v0+.055,w+.0135),f.p(.150,v0+.055,w+.0135),f.p(.150,v1-.055,w+.0135),f.p(-.150,v1-.055,w+.0135),'putz',(1,.30,.05),teil=.08,extra=GLUT)
    for a,c,d,e in ((-.165,.165,v0+.030,v0+.058),(-.165,.165,v1-.058,v1-.030),(-.168,-.146,v0+.03,v1-.03),(.146,.168,v0+.03,v1-.03)):R.kasten(f,a,c,d,e,w+.010,w+.030,'putz',EISEN,fase=.004,extra=METALL+25,ohne='w')
    [R.rohr([f.p(a,v0+.05,w+.022),f.p(a,v1-.05,w+.022)],.0060,'putz',EISEN,n=7,extra=METALL+25) for a in np.linspace(-.105,.105,5)];R.dreh(f.p(-.155,(v0+v1)/2,w+.030),[(.012,0),(.010,.02),(.017,.03),(.017,.045),(0,.05)],12,'putz',MESSING,achse=f.w,extra=me())
    R.rohr([f.p(-.42,1.02,t+.07),f.p(.42,1.02,t+.07)],.009,'putz',MESSING,n=10,extra=me());[R.rohr([f.p(a,1.02,t+.07),f.p(a,1.045,t+.01)],.006,'putz',MESSING,n=8,extra=me()) for a in (-.36,.36)]
    a=f.p(0,1.99,.17);R.rohr([a,a+v3(0,.62,0),a+v3(0,.70,.03),a+v3(0,.74,.10),a+v3(0,.74,.19)],.058,'putz',(.045,.046,.050),n=18,extra=me(.6));[R.dreh(a+v3(0,y,0),[(.058,0),(.066,.004),(.066,.022),(.058,.026)],20,'putz',MESSING,extra=me()) for y in (.02,.52)]
    LAMPEN.append((x+.02,.42,z-t-.42,.34));LAMPEN.append((x+.35,.30,z-t-.30,.12));h=f.p(.20,2.00,t-.20);R.dreh(h,[(0,0),(.060,0),(.085,.03),(.092,.07),(.070,.12),(.040,.15),(.044,.175),(.036,.17),(0,.10)],22,'putz',(.50,.52,.52),extra=GLANZ)   # Krug obenauf
kachelofen(.55,ZW-.005)
def handtuch(x,y,z,b,l,farbe):                                          # haengt ueber der Messingstange
    P=[];N=[];U=[];I=[];n=14;pr=[(-.013,-l),(-.014,-.02),(-.009,.009),(0,.014),(.009,.009),(.015,-.02),(.017,-l*.55),(.014,-l*1.15)]
    for i in range(n+1):
        t=i/n;w=.006*math.sin(t*19+1)
        for j,(a,c) in enumerate(pr):P.append((x+(t-.5)*b,y+c,z-a-w*min(1,abs(c)/.1)));N.append(ein(v3(.35*math.cos(t*19+1)*min(1,abs(c)/.1),.2 if 1<j<6 else 0,-1 if j>3 else (1 if j<3 else 0)) if j!=3 else v3(0,1,0)));U.append((t,j))
    m=len(pr)
    for i in range(n):
        for j in range(m-1):q=i*m+j;I+=[q,q+1,q+m,q+m,q+1,q+m+1]
    T_=np.array([(.40,.045,.040) if j in (1,6) or i in (1,2,12,13) else farbe for i in range(n+1) for j in range(m)]);J_=[I[k+q] for k in range(0,len(I),3) for q in (0,2,1)];R.add(P,N,U,J_,'putz',T_,MATT);R.add(P,-np.array(N),U,I,'putz',T_,MATT)
handtuch(.80,1.02,ZW-.515,.24,.27,(.74,.72,.66))
# ---------- Feuerholz, Kisten mit Steinsalz, Salzsack an der Suedwand ----------
def holzstapel(x0,x1,z,l=.36,h=.44):
    [R.rohr([v3(a,.012,z+c),v3(a,h+.06,z+c)],.011,'putz',EISEN,n=8,extra=METALL+25) for a in (x0-.012,x1+.012) for c in (-.12,.10)];[R.rohr([v3(x0-.012,.03,z+c),v3(x1+.012,.03,z+c)],.010,'putz',EISEN,n=8,extra=METALL+25) for c in (-.12,.10)];y=.042;k=0
    while y<h:
        d=.078;n=max(2,int((x1-x0)/d));o=(k%2)*d*.5
        for i in range(n-(k%2)):
            q=rg.uniform(.034,.042);p=v3(x0+d*(i+.5)+o+rg.uniform(-.004,.004),y+.036,z-l/2+rg.uniform(-.02,.015));R.dreh(p,[(q*.97,0),(q,.01),(q*rg.uniform(.94,1.03),l)],11,'rinde',np.array((1.5,1.25,1.05))*rg.uniform(.75,1.2),achse=(0,0,1),uvs=1.);R.dreh(p,[(q*.985,0),(0,-.0015)],11,'tisch',np.array((2.6,2.2,1.65))*rg.uniform(.85,1.1),achse=(0,0,-1))
        y+=d*.87;k+=1
holzstapel(1.12,1.50,2.40)
def salzkiste(x,z,b,t,h,voll,g=0.):                                     # Lattenkiste, voll mit rosa Steinsalz
    q=math.radians(g);f=F((x,0,z),(math.cos(q),0,-math.sin(q)),(0,1,0));B_=np.array((1.55,1.34,1.05));n=3;d=h/n
    for w0,w1 in ((-t/2,-t/2+.014),(t/2-.014,t/2)):[R.kasten(f,-b/2,b/2,.012+i*d,(i+1)*d-.012,w0,w1,'tisch',B_*rg.uniform(.82,1.10),fase=.003,teil=.2) for i in range(n)]
    for a0,a1 in ((-b/2,-b/2+.014),(b/2-.014,b/2)):[R.kasten(f,a0,a1,.012+i*d,(i+1)*d-.012,-t/2+.015,t/2-.015,'tisch',B_*rg.uniform(.82,1.10),fase=.003,teil=.2) for i in range(n)]
    [R.kasten(f,s_*(b/2-.034)-.019,s_*(b/2-.034)+.019,.0,h+.012,c*(t/2-.028)-.014,c*(t/2-.028)+.014,'tisch',B_*.82,fase=.003,quer=True,teil=.2) for s_ in (-1,1) for c in (-1,1)];R.kasten(f,-b/2+.02,b/2-.02,.01,.10,-t/2+.02,t/2-.02,'putz',(.20,.12,.09),extra=MATT)
    for i in range(voll):
        e=i/voll;p=f.p(rg.uniform(-1,1)*(b/2-.075),0,rg.uniform(-1,1)*(t/2-.070));brocken(p[0],h-.10+.13*e,p[2],rg.uniform(.044,.072),fleckig((2.0,1.70,1.58),(1.90,1.22,1.06),4),500+i,2,.80,lage='salzfels',mass=6,ecken=11,rau=.012,rund=.12)
salzkiste(1.84,2.36,.46,.34,.30,22,3);salzkiste(2.42,2.38,.40,.30,.24,14,-6)
def sack(x,z,r=.165,h=.42):                                             # offener Jutesack mit weissem Salz
    J=(.36,.27,.165);o=v3(x,0,z);R.dreh(o,[(0,.004),(r*.86,.0),(r*1.02,.05),(r*1.10,.14),(r*1.05,.27),(r*.93,h-.06),(r*.98,h-.035),(r*1.07,h-.005),(r*1.03,h+.012),(r*.93,h),(r*.87,h-.05)],26,'putz',J,extra=MATT);R.dreh(o,[(r*.90,h-.045),(r*.72,h-.010),(r*.40,h+.040),(0,h+.062)],26,'putz',(.80,.80,.79),extra=MATT);g=np.random.default_rng(31)
    for i in range(26):a,q=g.uniform(0,6.28),r*.8*g.random()**.5;s_=g.uniform(.004,.009);R.kasten(F(o+v3(math.cos(a)*q,h+.060-.10*(q/r)**1.6+.002,math.sin(a)*q),ein(v3(math.cos(a*3),g.uniform(-.3,.3),math.sin(a*3))),UP),-s_,s_,-s_,s_,-s_,s_,'putz',(.84,.86,.88),extra=GLANZ)
    p=o+v3(.045,h+.035,-.03);v=ein(v3(.55,.62,-.35));R.dreh(p-v*.05,[(0,0),(.026,.008),(.036,.05),(.036,.085),(.031,.085),(.024,.02),(0,.014)],16,'tisch',(1.9,1.6,1.25),achse=v);R.rohr([p-v*.045+v3(0,0,0),p-v*.05+v*.0,p+v*.02],.004,'putz',EISEN,n=6,extra=MATT);R.rohr([p+v*.03+v3(.032,0,.01),p+v*.20+v3(.036,0,.01)],.009,'tisch',(1.9,1.6,1.25),n=9)
sack(2.92,2.37)
# ---------- Hakenleiste: Hacke, Grubenlampe, Seil ----------
fz=lambda a,y,w:fs.p(XT-a,y,w)                                          # Punkt an der Suedwand: a = x im Raum
R.kasten(fs,XT-1.50,XT-1.08,1.80,1.89,0,.024,'tisch',(1.5,1.3,1.05),fase=.005,teil=.2,ohne='w');[R.rohr([fz(a,1.845,.02),fz(a,1.850,.070),fz(a,1.872,.082)],.0085,'tisch',(1.5,1.3,1.05),n=9) for a in (1.14,1.29,1.44)]
R.rohr([fz(1.29,1.835,.052),fz(1.285,1.10,.055)],[.0145,.0165],'tisch',(1.6,1.32,1.0),n=10);R.rohr([fz(1.29-a,1.775-abs(a)**1.6*.55,.056) for a in np.linspace(-.20,.20,13)],[.005+.010*math.cos(t*1.35) for t in np.linspace(-1,1,13)],'putz',(.17,.175,.185),n=8,extra=me(.8));farbig(F(fz(1.29,1.775,.056),(1,0,0),(0,1,0)),-.026,.026,-.022,.022,-.022,.022,ton=me(.8),farbe=(.17,.175,.185),fase=.004)
def grubenlampe(p):
    R.rohr([p+v3(math.cos(t)*.048,.150+math.sin(t)*.075,0) for t in np.linspace(0,math.pi,11)],.0032,'putz',MESSING,n=6,extra=me());R.dreh(p,[(0,0),(.050,0),(.054,.006),(.054,.030),(.046,.036)],22,'putz',MESSING,extra=me());R.dreh(p,[(.036,.036),(.038,.060),(.036,.098)],18,'putz',(1,.72,.40),extra=LICHT);R.dreh(p,[(.046,.098),(.054,.104),(.054,.118),(.036,.128),(.034,.150),(.020,.160),(0,.160)],22,'putz',MESSING,extra=me());[R.rohr([p+v3(math.cos(a)*.047,.032,math.sin(a)*.047),p+v3(math.cos(a)*.047,.104,math.sin(a)*.047)],.0026,'putz',MESSING,n=5,extra=me()) for a in np.arange(5)*1.2566];LAMPEN.append((p[0],p[1]+.07,p[2]-.12,.05))
grubenlampe(fz(1.14,1.640,.088));[R.rohr([fz(1.44+math.sin(t)*(.050+.004*k),1.755+math.cos(t)*(.094+.006*k),.050+.010*k+.004*math.sin(t*3)) for t in np.linspace(0,2*math.pi,25)],.0065,'putz',(.42,.32,.19),n=7,extra=MATT) for k in range(4)]
# ---------- Modell vom Natriumchlorid-Gitter, haengt am Deckenbalken: Natrium-Ionen klein und violett, Chlorid-Ionen gross und gruen ----------
def kugel(o,q,farbe,sub=2):P,I=ico(sub);R.add(P*q+np.asarray(o),P,P[:,:2],I,'putz',farbe,GLANZ)
def gittermodell(x,y,z,a=.088,n=(4,4,3),g=24):
    w=math.radians(g);u,v=v3(math.cos(w),0,-math.sin(w)),v3(math.sin(w),0,math.cos(w));o=v3(x,y,z);k=lambda i,j,l:o+u*((i-(n[0]-1)/2)*a)+v3(0,(j-(n[1]-1)/2)*a,0)+v*((l-(n[2]-1)/2)*a)
    for i in range(n[0]):
        for j in range(n[1]):
            for l in range(n[2]):
                p=k(i,j,l);kugel(p,.0215 if (i+j+l)%2 else .0375,(.24,.085,.62) if (i+j+l)%2 else (.045,.40,.10))
                for q in ((1,0,0),(0,1,0),(0,0,1)):
                    if i+q[0]<n[0] and j+q[1]<n[1] and l+q[2]<n[2]:R.rohr([p,k(i+q[0],j+q[1],l+q[2])],.0038,'putz',(.42,.43,.44),n=6,extra=me(.6))
    t=o+v3(0,(n[1]-1)/2*a+.42,0);[R.rohr([k(i,n[1]-1,l),t],.0016,'putz',(.50,.50,.48),n=5,extra=MATT) for i in (0,n[0]-1) for l in (0,n[2]-1)];R.rohr([t,v3(x,HB+.02,z)],.0022,'putz',(.50,.50,.48),n=5,extra=MATT);R.dreh(v3(x,HB,z),[(0,-.03),(.012,-.026),(.012,0)],10,'putz',MESSING,extra=me())
gittermodell(3.82,2.42,1.72)
# ---------- Gasflaschen in der Nordwestecke (Schulterfarben wie echte: Sauerstoff weiss, Chlor gelb) ----------
def gasflasche(x,z,kf,sf,nr,regler=True,r=.108):
    o=v3(x,0,z);R.dreh(o,[(0,0),(r*.96,0),(r,.018),(r,1.12)],26,'putz',kf,extra=LACK);R.dreh(o,[(r,1.12),(r*.975,1.165),(r*.82,1.245),(r*.52,1.305),(r*.34,1.330),(r*.34,1.362),(0,1.364)],26,'putz',sf,extra=LACK)
    R.dreh(o+v3(0,1.36,0),[(.017,0),(.017,.050),(.010,.055),(.010,.078)],12,'putz',MESSING,extra=me());R.dreh(o+v3(0,1.436,0),[(0,0),(.034,0),(.038,.007),(.034,.015),(0,.015)],14,'putz',SCHWARZ,extra=LACK);rund(o,r+.0012,.74,.93,.12,.19,zelle(nr))
    if regler:
        R.rohr([o+v3(0,1.388,0),o+v3(.075,1.388,0)],.010,'putz',MESSING,n=10,extra=me());R.dreh(o+v3(.070,1.388,0),[(0,0),(.028,0),(.031,.006),(.031,.030),(.020,.038),(.014,.062),(0,.064)],18,'putz',MESSING,achse=(1,0,0),extra=me())
        for s in (-1,1):
            c=o+v3(.085,1.436,s*.036);R.rohr([o+v3(.085,1.40,s*.018),c],.006,'putz',MESSING,n=8,extra=me());R.dreh(c-v3(.010,0,0),[(0,0),(.028,0),(.031,.004),(.031,.018),(.027,.020)],20,'putz',MESSING,achse=(1,0,0),extra=me());bildchen(F(c+v3(.0095,0,0),(0,0,-1),(0,1,0)),-.021,.021,-.021,.021,0,zelle(6))
for i,(k,s,n) in enumerate((((.030,.085,.22),(.74,.73,.70),3),((.30,.31,.32),(.62,.46,.03),4))):gasflasche(.25+i*.27,-ZW+.185,k,s,n)
for y in (.36,1.02):farbig(fn,.08,.68,y,y+.045,.300,.312,farbe=BLAU,fase=.003);[farbig(fn,x-.006,x+.006,y,y+.045,0,.302,farbe=BLAU,fase=.002) for x in (.086,.674)]
# ---------- Loeschmittel an der Nordwand ----------
farbig(fn,1.15,1.43,1.66,1.94,0,.010,farbe=ROT);bildchen(fn,1.16,1.42,1.67,1.93,.011,zelle(0));farbig(fn,1.10,1.48,.86,.885,0,.44,farbe=SCHWARZ);[R.rohr([fn.p(x,.87,.40),fn.p(x,.62,.01)],.010,'putz',SCHWARZ,n=8,extra=LACK) for x in (1.15,1.43)];setz('l_loescher',1.29,.885,-ZW+.22,12)
farbig(fn,1.68,1.96,1.30,1.64,0,.075,farbe=ROT,fase=.010);bildchen(fn,1.71,1.93,1.36,1.58,.0762,zelle(1));[farbig(fn,x-.012,x+.012,1.235,1.31,.030,.036,ton=MATT,farbe=(.75,.73,.66)) for x in (1.76,1.88)]
def sandeimer(x,y,z):
    o=v3(x,y,z);R.dreh(o,[(0,0),(.092,0),(.095,.004),(.124,.235),(.131,.238),(.131,.250),(.121,.250),(.119,.215)],26,'putz',ROT,extra=LACK);R.dreh(o,[(.120,.212),(.07,.232),(0,.240)],22,'putz',(.52,.40,.25),extra=MATT);R.rohr([o+v3(math.cos(t)*.128,.235+math.sin(t)*.150,0) for t in np.linspace(0,math.pi,13)],.004,'putz',STAHL,n=6,extra=me());rund(o,.1115,.065,.185,math.pi/2,.13,zelle(2))
sandeimer(2.24,1.18,-ZW+.16);farbig(fn,2.225,2.255,1.555,1.60,0,.17,farbe=SCHWARZ)
# ---------- Uebrige Moebel (Ostteil) ----------
setz('l_lade',3.28,0,-ZW+.52,ton=(.86,.94,1.0));setz('l_hutch',4.72,0,-ZW+.36,ton=(.52,.74,.86));setz('l_regal',4.40,0,ZW-.31,180,ton=(.86,.72,.60));setz('l_leiter',5.75,0,1.70,-100);setz('l_mikro',3.02,1.082,-ZW+.46,25,1.05);setz('l_krug',3.66,1.082,-ZW+.44,20,.62)
for y in (1.579,1.893,2.188):reihe(4.30,5.14,y,-ZW+.20,.075,0,.23,.96)
reihe(4.30,5.10,1.166,-ZW+.20,.08,0,.28);z=ZW-.31;setz('l_buch1',4.98,.96,z-.12,180,1.)
for y,x0,x1 in ((.107,3.83,5.0),(.392,3.83,4.63),(.672,3.83,5.0),(.96,3.82,4.33),(1.277,4.16,5.0),(1.663,3.82,4.48)):buecher(x0,x1,y,z-.20,-1,(.17,.235))
reihe(4.50,4.98,1.663,z-.10,.10,math.pi,.3)
f=F((XT-.012,1.25,-1.55),(0,0,1),(0,1,0));f=F((XT-.012,0,-1.0),(0,0,1),(0,1,0));bildchen(f,-.35,.35,1.05,2.05,0,feld(2,0,0,356,512))
# ---------- Fensterwand: Leuchten und Wandtafeln an den Pfeilern, Leitungen unter den Fenstern, Kleines auf den Baenken ----------
for z,q in ((.945,1),(-.945,2)):
    o=v3(0,2.06,z);R.dreh(o,[(0,0),(.052,.0),(.052,.010),(.030,.018),(.0,.020)],18,'putz',MESSING,achse=(1,0,0),extra=me());R.rohr([o+v3(a,b,0) for a,b in ((.01,0),(.08,-.02),(.14,-.045),(.185,-.03),(.20,.02))],.0075,'putz',MESSING,n=8,extra=me())
    c=o+v3(.20,.02,0);R.dreh(c,[(.010,0),(.036,.006),(.040,.016),(.034,.024)],16,'putz',MESSING,extra=me());R.dreh(c+v3(0,.022,0),[(.030,0),(.052,.018),(.064,.045),(.062,.075),(.046,.105),(.034,.118)],18,'putz',(1,.80,.52),extra=LICHT);R.dreh(c+v3(0,.138,0),[(.038,0),(.040,.008),(.022,.018),(.010,.028),(.0,.034)],16,'putz',MESSING,extra=me());LAMPEN.append((*(c+v3(.03,.07,0)),.9))
    m=u(z);bildchen(fw,m-.170,m+.170,1.335,1.825,.012,feld(q,2,2,354,510));farbig(fw,m-.180,m+.180,1.822,1.842,.004,.022,farbe=(.10,.055,.030));farbig(fw,m-.180,m+.180,1.318,1.338,.004,.022,farbe=(.10,.055,.030));R.rohr([fw.p(m-.15,1.84,.013),fw.p(m,1.90,.013),fw.p(m+.15,1.84,.013)],.0018,'putz',PAPIER,n=5,extra=MATT)
R.rohr([fw.p(.42,.60,.045),fw.p(2*ZW-.05,.60,.045)],.0135,'putz',GELB,n=10,extra=LACK);R.rohr([fw.p(.75,.70,.045),fw.p(2*ZW-.05,.70,.045)],.0110,'putz',KUPFER,n=10,extra=me())
for m in (.9,1.66,2.6,3.55,4.3):farbig(fw,m-.012,m+.012,.575,.725,.010,.030,farbe=SCHWARZ,fase=.002)
for m in (2.05,3.15):
    c=fw.p(m,.60,.045);R.dreh(c,[(.0,-.022),(.022,-.022),(.022,.022),(0,.022)],12,'putz',MESSING,achse=(0,0,-1),extra=me());R.rohr([c,c+v3(.052,0,0)],.006,'putz',MESSING,n=8,extra=me());R.dreh(c+v3(.050,0,0),[(0,0),(.030,0),(.034,.006),(.030,.012),(0,.012)],16,'putz',ROT,achse=(1,0,0),extra=LACK)
setz('l_dick',.03,BR,.50,40,.95)
def kristalle(x,y,z,l,ton=GLANZ):                                      # Gruppe von Quadern: (dx,dy,dz, halbe Kanten, Drehung, Kippung, Farbe)
    for dx,dy,dz,h,g,k,c in l:
        q=math.radians(g);h=(h,h,h) if np.isscalar(h) else h;R.kasten(F(v3(x+dx,y+dy,z+dz),ein(v3(math.cos(q),k,math.sin(q))),UP),-h[0],h[0],-h[1],h[1],-h[2],h[2],'putz',c,fase=min(h)*.10,extra=ton)
KL,HL=(.62,.70,.76),(.80,.84,.86);kristalle(.045,BR,-.46,[(0,.034,0,.034,24,0,KL),(.030,.022,.052,.022,62,.06,HL),(-.022,.026,-.048,.026,8,-.05,HL),(.034,.013,-.030,.013,40,0,KL),(.006,.078,.006,.017,50,.10,HL),(.020,.012,.090,.012,10,0,KL)])   # Steinsalz: klare Wuerfel
def oktaeder(p,q,g,farbe):
    w=math.radians(g);u_,v_=v3(math.cos(w),.12,math.sin(w)),v3(-math.sin(w),0,math.cos(w));E_=[u_*q,v_*q,-u_*q,-v_*q];o=np.asarray(p,float)
    for s_ in (1,-1):
        for i in range(4):a,b=E_[i],E_[(i+1)%4];c=v3(0,s_*q,0);t=[a,c,b] if s_>0 else [b,c,a];n=ein(np.cross(t[1]-t[0],t[2]-t[0]));n=n if n@(a+b+c)>0 else -n;t=t if np.cross(t[1]-t[0],t[2]-t[0])@n>0 else t[::-1];R.add([o+k for k in t],n,[(0,0)]*3,[0,1,2],'putz',np.array(farbe)*(1+.18*s_*(i%2)),GLANZ)
for dx,dy,dz,q,g,c in ((0,.040,0,.044,20,(.20,.10,.46)),(.018,.026,.056,.029,50,(.26,.16,.52)),(-.010,.024,-.052,.027,5,(.16,.24,.42)),(.036,.016,-.020,.018,33,(.28,.18,.54))):oktaeder(v3(.045+dx,BR+dy,.235+dz),q,g,c)   # Flussspat: Oktaeder
brocken(.050,BR,-.235,.070,fleckig((2.0,1.64,1.50),(1.85,1.08,.90),4),41,3,.80,lage='salzfels',mass=6,ecken=11,rau=.012,rund=.12)   # rosa Steinsalz
kristalle(.045,BR,1.52,[(.0,.062,.0,(.010,.066,.021),20,.10,(.72,.74,.70)),(.006,.050,.034,(.009,.054,.018),55,-.22,(.80,.81,.76)),(-.006,.046,-.032,(.009,.050,.017),-18,.26,(.76,.78,.74)),(.024,.034,.012,(.008,.038,.014),80,.30,(.82,.83,.78)),(.020,.028,-.018,(.007,.032,.012),-50,-.34,(.80,.82,.78))]);brocken(.045,BR,1.52,.044,(1.5,1.4,1.25),73,2,.40)   # Gips: flache Tafeln
kristalle(.050,BR,1.36,[(0,.024,0,.024,35,0,(.62,.26,.15)),(.022,.015,.036,.015,10,.05,(.66,.34,.22)),(-.014,.017,-.034,.017,60,0,(.58,.22,.13))])   # Sylvin: rote Wuerfel
flasche(.03,BR,1.80,.040,.140,FARBEN[4]);flasche(.04,BR,1.93,.034,.120,FARBEN[0],'dose')
for x,z,s in ((3.9,-ZW+.16,-1),(4.7,ZW-.16,1)):                              # Leuchten hinten im Raum
    o=v3(x,2.30,z);R.dreh(o,[(.02,0),(.058,.02),(.066,.05),(.058,.09),(.034,.11)],16,'putz',(1,.80,.52),extra=LICHT);R.dreh(o+v3(0,.108,0),[(.036,0),(.020,.02),(0,.03)],12,'putz',MESSING,extra=me());R.rohr([o+v3(0,-.01,0),o+v3(0,-.03,s*.05),o+v3(0,0,s*.15)],.009,'putz',MESSING,extra=me());LAMPEN.append((x,2.35,z-s*.10,.9))
setz('l_hocker',2.62,0,1.10,15);setz('l_hocker',2.50,0,-1.62,70,1.02)
# ---------- Auf dem Tisch (Mitte bleibt frei fuer den Versuch) ----------
for i,c in enumerate((9,10,11,12,13)):                                       # Vorratsglaeser mit Zeichen und Namen
    x,z=1.300+(i%2)*.012,-.745-i*.088;flasche(x,TH,z,.0355,.118,(.66,.67,.66) if i<4 else (.13,.055,.016),'dose',n=22);rund((x,TH,z),.0364,.020,.078,.06*(2-i)*.6,.058,zelle(c))
setz('l_rohr',1.50,TH,-1.17,60,1.20);LAMPEN.append((1.56,1.25,-1.09,.16));setz('l_notiz',1.90,TH,-.98,82,.92);setz('l_lupe',1.96,TH+.012,-.74,120,.70,ax=-90)
buchstapel(1.36,TH,1.00,[(.24,.17,.036,82,LEDER[1]),(.22,.155,.028,96,LEDER[0]),(.20,.145,.032,74,LEDER[3])]);setz('l_messing',1.52,.228,.52,10,1.05);setz('l_krug',1.62,.228,-.40,80,.62);buecher(1.38,1.74,.228,-.83,1)
def brille(x,z,g):                                                      # Schutzbrille: zwei Glaeser, Steg, Buegel
    q=math.radians(g);f=F((x,TH,z),(math.cos(q),0,math.sin(q)),(0,1,0));B=(.035,.10,.17);pk_=lambda s,b,h,w:[f.p(s*.036+b*math.copysign(abs(math.cos(t))**.55,math.cos(t)),.026+h*math.copysign(abs(math.sin(t))**.55,math.sin(t)),w-abs(math.cos(t))*.004) for t in np.linspace(0,2*math.pi,21)]
    for s in (-1,1):
        R.rohr(pk_(s,.031,.022,0),.0030,'putz',B,n=7,extra=GLANZ);l=pk_(s,.029,.020,.0005)[:-1];R.add(l,f.w,[(0,0)]*20,sum([[0,i,i+1] for i in range(1,19)],[]),'putz',(.30,.37,.40),GLANZ);farbig(f,s*.069-.002,s*.069+.002,.010,.042,-.050,.0,farbe=B,fase=.001,teil=0);R.rohr([f.p(s*.069,.036,-.048),f.p(s*.066,.034,-.100),f.p(s*.058,.012,-.138)],.0024,'putz',B,n=6,extra=GLANZ)
    R.rohr([f.p(-.008,.032,0),f.p(0,.036,.002),f.p(.008,.032,0)],.0034,'putz',B,n=7,extra=GLANZ)
brille(1.86,.74,62)
f=F((1.94,TH,.555),(math.cos(1.2),0,math.sin(1.2)),(0,1,0));farbig(f,-.0275,.0275,0,.0155,-.0185,.0185,ton=MATT,farbe=(.36,.20,.09),fase=.0008,teil=0);q=f.p(0,.0158,0);R.quad(q-f.u*.0265+f.w*.0175,q+f.u*.0265+f.w*.0175,q+f.u*.0265-f.w*.0175,q-f.u*.0265-f.w*.0175,'blatt',uv=zelle(7))
for i,(a,b,g) in enumerate(((.052,.012,.3),(.060,-.006,-.4),(.046,-.020,.9))):   # Streichhoelzer daneben
    c=f.p(a,.0014,b);d=f.u*math.cos(g)+f.w*math.sin(g);R.rohr([c,c+d*.040],.0011,'putz',(.62,.44,.24),n=5,extra=MATT);R.rohr([c+d*.0385,c+d*.040,c+d*.043,c+d*.0445],[.0011,.0018,.0018,.0004],'putz',(.40,.05,.03),n=6,extra=MATT)
# ---------- Licht einrechnen ----------
def farben(D):                                                         # mittlere Rueckstrahlung je Punkt
    from vorschau import tex
    a=np.zeros((len(D['P']),3))
    for l in np.unique(D['L']):
        m=D['L']==l
        if l<24:a[m]=tex(int(l)).mean((0,1))
        else:b=cv2.resize(cv2.imread(f'roh_labor/{l-24:02d}_a.png',cv2.IMREAD_UNCHANGED)[...,:3],(128,128),interpolation=cv2.INTER_AREA);u_=D['UV'][m]*(1/.6 if l==35 else 1)%1;a[m]=((b[(u_[:,1]*127).astype(int),(u_[:,0]*127).astype(int)]/255.)**2.2)[:,::-1]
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
    sd=ein(v3(-math.cos(.45)*.935,math.sin(.45),math.cos(.45)*.355));c=np.clip(N@sd,0,None);m=c>0;r=s.run(o[m].astype(np.float32),np.broadcast_to(sd.astype(np.float32),(m.sum(),3)).copy(),query='INTERSECT');sonne[m]=c[m]*(r<0)
    for l in LAMPEN:
        q=np.array(l[:3]);d=q-o;r2=(d*d).sum(1);c=np.einsum('ij,ij->i',d,N)/np.sqrt(r2);m=c>0;v=frei(o[m],np.broadcast_to(q,(m.sum(),3)),.17);lampe[m]+=l[3]*v*c[m]/(r2[m]+.02)/math.pi
    q=v3(TX,1.95,0);d=q-o;r2=(d*d).sum(1);r=np.sqrt(r2);c=np.einsum('ij,ij->i',d,N)/r;w=d[:,1]/r;m=(c>0)&(w>.35);strahler[m]=(frei(o[m],np.broadcast_to(q,(m.sum(),3)),.02)*c[m]/(r2[m]+.02)*np.clip((w[m]-.40)/.35,0,1))/math.pi*3.2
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
    os.makedirs('labor_roh',exist_ok=True);np.savez('labor_schau.npz',**D) if os.environ.get('SCHAU') else 0;pk.schreib('labor_roh/labor',[dict(name='raum',**D)])
    json.dump(dict(skala=[sk['A'],sk['Z'],sk['E']],raum=[XT,H,ZW],fenster=FEN,br=BR,fh=FH,st=ST,wd=WD,tisch=[TX,TB,TL,TH],lampen=[[round(float(q),3) for q in l] for l in LAMPEN]),open('fertig/labor.json','w'));print('fertig',round(time.time()-t0,1),'s')
