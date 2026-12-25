# Huettenlabor: kleine Backsteinhalle am Marktplatz. Eigene Koordinaten (x vom Fenster in den Raum, y hoch, z nach Sueden, Boden y=0, Tischplatte y=0,90)
# Rechnet das Licht je Punkt fest ein: A = Himmel durch die Fenster, Z = zurueckgeworfenes Sonnenlicht, E = Lampen und Ofen (jeweils mit fuenf Reflexionen)
import os,sys,json,math,time,cv2,numpy as np
O_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[O_,os.path.join(O_,'pruefung')];import netz;from netz import *;import packen as pk
from embreex import rtcore_scene as rs_;from embreex.mesh_construction import TriangleMesh
netz.ID.update(tisch=24,boden=25,paneel=26,kachel=35,blatt=36)
XT,ZW,H,HB=6.4,2.6,3.56,3.40;FEN=[(1.65,1.02),(0.,1.50),(-1.65,1.02)];BR,FH,ST,WD=.94,2.14,.50,.42;TX,TB,TL,TH=1.60,.92,2.6,.90   # H = Scheitel, HB = Fuss der Deckenkappen; Tisch: Mitte x, Breite, Laenge, Hoehe
GLANZ,MATT,LICHT,TAFEL,LACK,STEIN,GLUT,METALL=1,2,3,4,5,6,7,128   # Art: 0/64-127 Textur (64 + Metallanteil), 1-7 nur Farbe, 128-191 nur Farbe mit Metallanteil
rs=np.random.default_rng(5);R=Netz();R.rng=np.random.default_rng(8);LAMPEN=[]
BACK=np.array((1.45,1.28,1.18));PETROL=(.022,.090,.096);HELLP=(.046,.180,.190);CREME=(.58,.52,.40);SCHAM=np.array((.50,.385,.270));GRAPHIT=(.050,.050,.055);MESSING=(.78,.55,.24);KUPFER=(.86,.42,.26);STAHL=(.50,.51,.53);SCHWARZ=(.030,.030,.032);ROT=(.42,.022,.016);GELB=(.62,.38,.03);PAPIER=(.74,.68,.54)
u=lambda z:ZW-z
fw=F((0,0,ZW),(0,0,-1),(0,1,0));fs=F((XT,0,ZW),(-1,0,0),(0,1,0));fn=F((0,0,-ZW),(1,0,0),(0,1,0));fo=F((XT,0,-ZW),(0,0,1),(0,1,0));fb=F((0,0,ZW),(1,0,0),(0,0,-1))
def farbig(f,*k,ton=LACK,farbe=PETROL,fase=.004,teil=.25,**a):R.kasten(f,*k,'putz',farbe,fase=fase,teil=teil,extra=ton,**a)          # Kasten nur mit Farbe
me=lambda a=1.:METALL+round(63*a)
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
# ---------- Huelle: Backstein, unten Kacheln in Petrol, Decke mit Kappen zwischen Eisentraegern ----------
fenster=[bogen(u(z),BR,b,FH,ST,18) for z,b in FEN];wand=Box(0,.845,2*ZW,H)
for p in fenster:wand=wand.difference(p)
R.flaeche(fw,wand,'ziegel',BACK,raster=.15)
for (z,b),p in zip(FEN,fenster):
    m=u(z);r=(b*b/4+ST*ST)/(2*ST);k=BR+FH-r;w=math.asin(min(1,b/2/r));top=lambda q:k+max(0,r*r-(q-m)**2)**.5
    R.leibung(fw,p,0,-WD,'ziegel',BACK*1.1,teil=.12);rahmen=p.difference(p.buffer(-.045))
    for s,rk in ((-.21,False),(-.26,True)):R.flaeche(fw,rahmen,'putz',PETROL,raster=.2,w=s,rueck=rk,extra=LACK)
    R.leibung(fw,p.buffer(-.045),-.21,-.26,'putz',PETROL,teil=.2);nl=round(2*w*(r+.12)/.080)
    for i in range(nl):                                                 # Rollschicht: hochkant gestellte Steine um den Bogen
        a=-w+2*w*(i+.5)/nl;f=F(fw.p(m+math.sin(a)*r,k+math.cos(a)*r),fw.u*math.cos(a)-fw.v*math.sin(a),fw.u*math.sin(a)+fw.v*math.cos(a));hb=w/nl*r-.004;farbig(f,-hb,hb,.0,.235,-.05,.020,ton=MATT,farbe=np.array((.34,.125,.070))*rs.uniform(.72,1.18),fase=.005,ohne='w')
    n=round(b/.30);sp=BR+FH-ST;q=dict(ton=LACK,farbe=PETROL,fase=.003)
    for i in range(1,n):x=m-b/2+b*i/n;farbig(fw,x-.010,x+.010,BR+.03,top(x)-.03,-.252,-.216,**q)
    for h in np.arange(BR+.335,sp-.1,.335):farbig(fw,m-b/2+.03,m+b/2-.03,h-.010,h+.010,-.250,-.218,**q)
    farbig(fw,m-b/2+.03,m+b/2-.03,sp-.022,sp+.022,-.262,-.205,**q)
    R.kasten(fw,m-b/2-.09,m+b/2+.09,BR-.050,BR+.002,-.21,.15,'quader',(1.5,1.5,1.5),fase=.008,teil=.1)
for f,l in ((fs,XT),(fn,XT),(fo,2*ZW)):R.flaeche(f,Box(0,.845,l,H),'ziegel',BACK,raster=.18)
def sockel(f,a,b):
    R.flaeche(f,Box(a,0,b,.80),'kachel',(1,1,1),raster=.14,w=.012);farbig(f,a,b,.80,.850,0,.024,ton=GLANZ,farbe=CREME,fase=.008,ohne='uUw');farbig(f,a,b,0,.10,0,.020,ton=GLANZ,farbe=(.020,.022,.022),ohne='uUwv')
sockel(fw,0,2*ZW);sockel(fs,0,XT);sockel(fn,0,XT);sockel(fo,0,3.02);sockel(fo,4.1,2*ZW)
R.flaeche(fb,Box(.012,.012,XT-.012,2*ZW-.012),'platten',(1.75,1.62,1.5),raster=.12)
TR=[.64,1.92,3.20,4.48,5.76]
for x0,x1,xm in [(0,.64,0)]+[(a,a+1.28,a+.64) for a in TR[:-1]]+[(5.76,6.4,6.4)]:
    nx=max(5,round((x1-x0)/.128));nz=26;P=[];N=[];U=[];I=[];hoch=H-HB
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx;t=(x-xm)/.64;d=ein(v3(-2*t*hoch/.64,-1,0))
        for j in range(nz+1):z=-ZW+2*ZW*j/nz;P.append((x,HB+hoch*(1-t*t),z));N.append(d);U.append((z,x))
    for i in range(nx):
        for j in range(nz):q=i*(nz+1)+j;I+=[q,q+nz+1,q+1,q+1,q+nz+1,q+nz+2]
    R.add(P,N,U,I,'putz',(.95,.90,.80))
fd=lambda x:F((x,0,-ZW),(1,0,0),(0,1,0))
for x in TR:farbig(fd(x),-.075,.075,HB-.135,HB-.118,0,2*ZW,fase=.003,ohne='wW');farbig(fd(x),-.008,.008,HB-.118,HB+.01,0,2*ZW,fase=0,ohne='wWvV')
# Tuer (Ostwand), Tafel (Suedwand)
farbig(fo,3.09,4.03,0,2.06,0,.05,farbe=HELLP,fase=.01,ohne='w');[farbig(fo,a,b,c,d,0,.09,farbe=PETROL,fase=.01) for a,b,c,d in ((2.98,3.09,0,2.17),(4.03,4.14,0,2.17),(2.98,4.14,2.06,2.17))]
R.dreh(fo.p(3.96,1.02,.05),[(.0,.0),(.026,.0),(.026,.012),(.010,.02),(.010,.045),(.030,.055),(.030,.075),(.0,.085)],14,'putz',MESSING,achse=(-1,0,0),extra=me())
R.kasten(fs,3.06,4.88,1.02,2.12,0,.035,'paneel',(.7,.6,.5),fase=.008,teil=.2,quer=True,ohne='w');R.quad(fs.p(3.12,1.08,.037),fs.p(4.82,1.08,.037),fs.p(4.82,2.06,.037),fs.p(3.12,2.06,.037),'putz',(.075,.085,.085),uv=[(0,1),(1,1),(1,0),(0,0)],extra=TAFEL,teil=.2);R.kasten(fs,3.08,4.86,1.0,1.03,0,.085,'paneel',(.7,.6,.5),fase=.006,quer=True,teil=.2)
# ---------- Abzugshaube ueber dem Tisch: petrol lackiert, Kanten, Nieten und Rohr aus Kupfer ----------
HAUBE=(.105,.350,.360)
def haube():
    y0,y1,y2=2.04,2.15,2.76;a,b,c=.52,1.04,.16;K=dict(ton=LACK,farbe=HAUBE)
    for s in (-1,1):
        farbig(F((TX+s*a,0,0),(0,0,-s),(0,1,0)),-b,b,y0,y1,-.012,.0,**K,fase=.003,teil=.12);farbig(F((TX,0,s*b),(s,0,0),(0,1,0)),-a,a,y0,y1,-.012,.0,**K,fase=.003,teil=.12)
        for i in range(17):R.dreh((TX+s*a,y0+.028,-b+.06+i*(2*b-.12)/16),[(.009,0),(.007,.004),(0,.006)],8,'putz',KUPFER,achse=(s,0,0),extra=me())
        for i in range(9):R.dreh((TX-a+.06+i*(2*a-.12)/8,y0+.028,s*b),[(.009,0),(.007,.004),(0,.006)],8,'putz',KUPFER,achse=(0,0,s),extra=me())
    U_=[v3(TX+sx*a,y1,sz*b) for sx,sz in ((1,1),(1,-1),(-1,-1),(-1,1))];O=[v3(TX+sx*c,y2,sz*c) for sx,sz in ((1,1),(1,-1),(-1,-1),(-1,1))]
    for i in range(4):
        j=(i+1)%4;R.quad(U_[i],U_[j],O[j],O[i],'putz',HAUBE,teil=.13,extra=LACK);R.quad(U_[j]-v3(0,.012,0),U_[i]-v3(0,.012,0),O[i]-v3(0,.012,0),O[j]-v3(0,.012,0),'putz',(.10,.075,.060),teil=.2,extra=MATT);R.rohr([U_[i],O[i]],.012,'putz',KUPFER,n=8,extra=me());R.rohr([v3(TX+sx*a,y0,sz*b) for sx,sz in (((1,1),(1,-1),(-1,-1),(-1,1))[k] for k in (i,j))],.009,'putz',KUPFER,n=8,extra=me())
    R.dreh((TX,y2-.01,0),[(c*1.30,0),(c*1.30,.018),(.135,.030),(.130,.05),(.130,.80)],24,'putz',KUPFER,extra=me())
    for y in (.24,.52):R.dreh((TX,y2+y,0),[(.131,0),(.140,.004),(.140,.030),(.131,.034)],24,'putz',MESSING,extra=me())
    for sx in (-1,1):
        for sz in (-1,1):R.rohr([v3(TX+sx*(a-.05),y1+.02,sz*(b-.10)),v3(TX+sx*(a-.05),HB+.10,sz*(b-.10))],.007,'putz',SCHWARZ,n=6,extra=LACK)
    R.rohr([v3(TX,2.44,0),v3(TX,2.12,0)],.008,'putz',MESSING,n=8,extra=me());R.dreh((TX,1.985,0),[(.150,0),(.146,.004),(.110,.052),(.050,.090),(.024,.105),(.024,.14),(0,.145)],28,'putz',PETROL,extra=LACK);R.dreh((TX,2.0,0),[(.138,0),(.10,.038),(0,.040)],24,'putz',(.80,.78,.70),extra=GLANZ);R.dreh((TX,1.998,0),[(.060,0),(.0,.002)],20,'putz',(1,.86,.62),achse=(0,-1,0),extra=LICHT)
haube()
# ---------- Tisch: Unterbau aus Holz, dicke Stahlplatte mit genieteter Kante, in der Mitte feuerfeste Schamotteplatten ----------
T0=F((TX-TB/2,0,TL/2),(0,0,-1),(0,1,0));ft=F((TX-TB/2,TH,TL/2),(1,0,0),(0,0,-1));BAS=(.088,.093,.101);IN=Box(TB/2-.30,TL/2-.50,TB/2+.30,TL/2+.50)
farbig(T0,-.02,TL+.02,TH-.045,TH,-.02,TB+.02,ton=STEIN,farbe=BAS,fase=.004,teil=.06,ohne='V');R.flaeche(ft,Box(-.016,-.016,TB+.016,TL+.016).difference(IN),'putz',BAS,raster=.055,extra=STEIN)
for a,b,c,d in ((-.024,TL+.024,TB+.020,TB+.024),(-.024,TL+.024,-.024,-.020),(-.024,-.020,-.020,TB+.020),(TL+.020,TL+.024,-.020,TB+.020)):farbig(T0,a,b,TH-.034,TH-.012,c,d,ton=me(.9),farbe=(.30,.31,.33),fase=.001,teil=.1)
for a in np.arange(.06,TL,.165):R.dreh(T0.p(a,TH-.023,TB+.023),[(.0070,0),(.0055,.0032),(0,.0046)],9,'putz',(.34,.35,.37),achse=(1,0,0),extra=me(.9))
R.quad(ft.p(TB/2-.30,TL/2-.5,-.003),ft.p(TB/2+.30,TL/2-.5,-.003),ft.p(TB/2+.30,TL/2+.5,-.003),ft.p(TB/2-.30,TL/2+.5,-.003),'putz',(.05,.045,.04),teil=.06,extra=MATT)
for i in range(4):
    for j in range(2):R.kasten(ft,TB/2-.30+j*.30+.0010,TB/2-.30+(j+1)*.30-.0010,TL/2-.5+i*.25+.0010,TL/2-.5+(i+1)*.25-.0010,-.02,0,'putz',np.array((.52,.420,.325))*rs.uniform(.86,1.10),fase=.0016,teil=.05,ohne='w')
for a,b,c,d in ((.07,TL-.07,.06,.085),(.07,TL-.07,TB-.085,TB-.06),(.07,.095,.085,TB-.085),(TL-.095,TL-.07,.085,TB-.085)):R.kasten(T0,a,b,TH-.175,TH-.045,c,d,'tisch',(.80,.72,.62),fase=.004,teil=.14)
for i in range(4):
    a=.17+i*.575;R.kasten(T0,a,a+.535,TH-.165,TH-.058,TB-.062,TB-.048,'tisch',(1.1,1.0,.88),fase=.006,teil=.14);R.dreh(T0.p(a+.267,TH-.112,TB-.05),[(0,0),(.009,0),(.007,.012),(.016,.020),(.016,.028),(0,.034)],12,'putz',MESSING,achse=(1,0,0),extra=me())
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
_c={};_m={};_a={}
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
def brocken(x,y,z,r,farbe,saat,sub=2,flach=.82,blank=0.,art=None,lage='fels',mass=17.,ecken=15,rau=.05,dreh=None): # Bruchstein: Kugel, von vielen Ebenen abgeschlagen; farbe = Farbe oder Funktion der Punkte (Mass 1)
    P,I=ico(sub);g=np.random.default_rng(saat);d=np.full(len(P),1.12)
    for k in range(ecken):a=ein(g.normal(size=3));d=np.minimum(d,g.uniform(.66,.98)/np.maximum(P@a,.05))
    for k in range(9):a=ein(g.normal(size=3))*(2.2*1.45**k);d+=rau*1.5/(1+.75*k)*np.sin(P@a+g.uniform(0,6.28))
    w=g.uniform(0,6.28) if dreh is None else dreh;Q=P*d[:,None]*np.array([1.12,flach,g.uniform(.80,1.)]);c,s_=math.cos(w),math.sin(w);Q=np.c_[Q[:,0]*c+Q[:,2]*s_,Q[:,1],Q[:,2]*c-Q[:,0]*s_];T=Q[I];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    k=np.argmax(abs(n),1);h=T*r*mass;U=np.where((k==0)[:,None,None],h[...,[2,1]],np.where((k==1)[:,None,None],h[...,[0,2]],h[...,[0,1]]))+g.random(2)*3
    M=np.zeros_like(Q);[np.add.at(M,I[:,q],n) for q in range(3)];M=M[I]/(np.linalg.norm(M[I],axis=2,keepdims=True)+1e-9);N=n[:,None]*.45+M*.55;N/=np.linalg.norm(N,axis=2,keepdims=True)
    o=np.array([x,y-Q[:,1].min()*r-.004*r/.05,z]);f=farbe(P[I].reshape(-1,3),g) if callable(farbe) else np.asarray(farbe,float);R.add(T.reshape(-1,3)*r+o,N.reshape(-1,3),U.reshape(-1,2),np.arange(len(I)*3),lage if art is None else 'putz',f,(64+round(blank*63) if blank else 0) if art is None else art)
def fleckig(a,b,k=4.,schaerfe=2.):                                      # zwei Farben, fleckig gemischt
    def f(P,g):
        q=sum(np.sin(P@(g.normal(size=3)*k)+g.uniform(0,6.28)) for _ in range(4))/2.2;t=np.clip(.5+q*schaerfe*.5,0,1)[:,None];return np.array(a)*(1-t)+np.array(b)*t
    return f
def malachit(P,g):                                                      # gebaenderter gruener Stein
    q=P@np.array((.5,.75,.4))*7+.9*np.sin(P@np.array((2.3,1.1,-1.7)))+.7*np.sin(P@np.array((-1.2,2.6,2.1))+1);t=(.5+.5*np.sin(q*1.7))[:,None]**1.4;return np.array((.02,.30,.17))*(1-t)+np.array((.26,1.5,.90))*t
# ---------- Tiegelofen in der Suedwestecke: gemauert aus Schamottesteinen, oben steht der Tiegel mit fluessigem Kupfer, darueber ein kleiner Abzug ----------
def tiegelofen(x,z,r=.285,a0=-.46):
    o=v3(x,0,z);EIS=(.060,.062,.068);g=dict(extra=METALL+25);rg=np.random.default_rng(3);HB_,NR,NB,Y0=.078,9,15,.090;Y1=Y0+NR*HB_
    farbig(F((x+.12,0,z-.08),(1,0,0),(0,1,0)),-.44,.52,0,.006,-.44,.38,ton=me(.8),farbe=(.30,.29,.27),fase=.002)
    R.dreh(o,[(0,.045),(r+.022,.045),(r+.022,Y0-.004),(r-.02,Y0)],36,'putz',EIS,**g);[R.dreh(o+v3(math.cos(a),0,math.sin(a))*(r-.03),[(.030,0),(.022,.010),(.022,.05)],10,'putz',EIS,**g) for a in np.arange(4)*1.5708+.3]
    tuer=lambda a,j:abs((a-a0+math.pi)%(2*math.pi)-math.pi)<.43 and 1<=j<=3
    for j in range(NR):
        for i in range(NB):
            a=(i+.5*(j%2))/NB*2*math.pi+a0;h=r*math.sin(math.pi/NB)-.0022;u0,u1=-h,h
            if tuer(a,j):continue
            R.kasten(F(o,(math.sin(a),0,-math.cos(a)),(0,1,0)),u0,u1,Y0+j*HB_+.0025,Y0+(j+1)*HB_-.0025,r-.06,r-.006+rg.uniform(-.002,.003),'putz',SCHAM*rg.uniform(.74,1.16)*(1-.25*(j>6)),fase=.0088,ohne='w')
    for y0,y1,q in ((Y0,Y0+HB_,0),(Y0+HB_,Y0+4*HB_,.40),(Y0+4*HB_,Y1,0)):R.dreh(o,[(r-.010,y0),(r-.010,y1)],45,'putz',(.27,.215,.165),von=a0+q,bis=a0+2*math.pi-q,extra=MATT)
    ya,yb=Y0+HB_,Y0+4*HB_;R.dreh(o,[(r-.075,ya),(r-.075,yb)],12,'putz',(1,.30,.05),von=a0-.48,bis=a0+.48,extra=GLUT)
    st=lambda y0,y1,b0,b1:R.dreh(o,[(r-.012,y0),(r+.010,y0+.003),(r+.010,y1-.003),(r-.012,y1)],10,'putz',EIS,von=a0+b0,bis=a0+b1,**g)
    st(ya-.032,ya+.006,-.52,.52);st(yb-.006,yb+.032,-.52,.52);st(ya,yb,-.52,-.40);st(ya,yb,.40,.52);[R.rohr([o+v3(math.cos(a0+q),0,math.sin(a0+q))*(r+.002)+v3(0,h,0) for h in (ya,yb)],.0062,'putz',EIS,n=7,**g) for q in np.linspace(-.29,.29,5)]
    for y in (Y0+.6*HB_,Y0+4.75*HB_,Y0+7.5*HB_):R.dreh(o,[(r-.012,y),(r+.008,y+.003),(r+.008,y+.027),(r-.012,y+.030)],36,'putz',EIS,**g);[R.dreh(o+v3(math.cos(a),0,math.sin(a))*(r+.007)+v3(0,y+.015,0),[(.007,0),(.005,.004),(0,.005)],7,'putz',KUPFER,achse=(math.cos(a),0,math.sin(a)),extra=me()) for a in np.arange(9)*.698+.2]
    R.dreh(o,[(r-.01,Y1),(r+.016,Y1+.002),(r+.016,Y1+.022),(.158,Y1+.026)],36,'putz',EIS,**g);R.dreh(o,[(.158,Y1+.018),(.150,Y1-.10)],30,'putz',(.075,.03,.01),extra=GLUT);R.dreh(o,[(.152,Y1-.030),(0,Y1-.026)],24,'putz',(.12,.04,.01),extra=GLUT)
    t=o+v3(0,Y1-.075,0);R.dreh(t,[(.060,0),(.078,.02),(.100,.13),(.108,.185),(.103,.190),(.094,.183),(.088,.145)],30,'putz',GRAPHIT,extra=MATT);R.dreh(t,[(.097,.171),(0,.173)],24,'putz',(.17,.06,.01),extra=GLUT)
    H0=1.45;R.dreh(o,[(.325,H0),(.325,H0+.035),(.095,H0+.30),(.072,H0+.33)],36,'putz',HELLP,extra=LACK);R.dreh(o,[(.090,H0+.29),(.318,H0+.004)],30,'putz',(.05,.045,.04),extra=MATT);R.dreh(o,[(.318,H0),(.333,H0+.001),(.333,H0+.020),(.324,H0+.024)],36,'putz',KUPFER,extra=me())
    R.rohr([o+v3(0,H0+.31,0),o+v3(0,2.70,0),o+v3(0,2.85,.02),o+v3(0,2.93,.09),o+v3(0,2.95,.20),o+v3(0,2.95,ZW-z+.02)],.072,'putz',KUPFER,n=18,extra=me());[R.dreh(o+v3(0,y,0),[(.072,0),(.081,.005),(.081,.026),(.072,.031)],20,'putz',MESSING,extra=me()) for y in (H0+.33,2.36)]
    R.dreh((x,2.95,ZW-.02),[(.072,0),(.110,.0),(.110,.012),(.072,.016)],20,'putz',MESSING,achse=(0,0,-1),extra=me());LAMPEN.append((x+math.cos(a0)*.60,.33,z+math.sin(a0)*.60,.22));LAMPEN.append((x+.05,1.16,z-.05,.17))
tiegelofen(.47,2.24)
# ---------- Kokskasten, Barren, Amboss, Zangen an der Suedwand ----------
def kokskasten(x,z,b=.185,t=.120,h=.23):
    B_=[(-b,-t),(b,-t),(b,t),(-b,t)];q=.80;U=[v3(x+a*q,.012,z+c*q) for a,c in B_];O=[v3(x+a,h,z+c) for a,c in B_]
    for i in range(4):j=(i+1)%4;R.quad(U[j],U[i],O[i],O[j],'putz',(.115,.120,.130),teil=.1,extra=me(.8));R.quad(U[i]*.96+v3(x,.012,z)*.04,U[j]*.96+v3(x,.012,z)*.04,O[j]*.975+v3(x,h,z)*.025,O[i]*.975+v3(x,h,z)*.025,'putz',(.05,.05,.052),extra=MATT);R.rohr([O[i],O[j]],.006,'putz',(.16,.165,.175),n=7,extra=me(.8))
    g=np.random.default_rng(12)
    for i in range(46):e=i/46;brocken(x+g.uniform(-1,1)*b*.80,h-.075+.075*e+.030*(1-abs(g.uniform(-1,1))),z+g.uniform(-1,1)*t*.74,g.uniform(.024,.040),np.array((.15,.155,.17))*g.uniform(.7,1.6),200+i,1,.9)
    for i,(a,c) in enumerate(((-.05,-.21),(.09,-.19),(.21,-.15),(-.20,-.17))):brocken(x+a,0,z+c,.022+.006*(i%3),(.17,.175,.19),300+i,1,.9)
kokskasten(1.02,2.405)
def barren(x,y,z,ton,met=.66,l=.205,b=.082,h=.046,dreh=0.):               # gegossener Barren mit schraegen Seiten
    q=math.radians(dreh);u,w=v3(math.cos(q),0,-math.sin(q)),v3(math.sin(q),0,math.cos(q));o=v3(x,y,z);k=lambda a,c,v,e:o+u*(a*(l/2-e))+w*(c*(b/2-e))+v3(0,v,0);r_=[k(a,c,.001,0) for a,c in ((-1,1),(1,1),(1,-1),(-1,-1))];m_=[k(a,c,h-.003,.013) for a,c in ((-1,1),(1,1),(1,-1),(-1,-1))];d=[k(a,c,h,.018) for a,c in ((-1,1),(1,1),(1,-1),(-1,-1))];t=np.array(ton)*rs.uniform(.86,1.08)
    for i in range(4):j=(i+1)%4;R.quad(r_[i],r_[j],m_[j],m_[i],'putz',t,extra=me(met),teil=.06);R.quad(m_[i],m_[j],d[j],d[i],'putz',t*1.06,extra=me(met))
    R.quad(d[0],d[1],d[2],d[3],'putz',t,extra=me(met),teil=.06)
KU,FE=(.90,.40,.23),(.30,.31,.33)
for z in (2.28,2.44):R.kasten(F((1.50,0,z),(1,0,0),(0,1,0)),-.17,.17,0,.028,-.022,.022,'tisch',(1.,.9,.8),fase=.003,teil=.2)
for y,l in ((.028,((1.405,0),(1.495,0),(1.585,0))),(.075,((1.450,0),(1.540,0))),(.122,((1.495,4),))):[barren(x,y,2.36,KU,dreh=90+g) for x,g in l]
[barren(1.56+i*.004,.228,.02+i*.094,KU if i<2 else FE,dreh=2-i*3) for i in range(3)]
def amboss(x,z,g=24):
    q=math.radians(g);u,w=v3(math.cos(q),0,-math.sin(q)),v3(math.sin(q),0,math.cos(q));o=v3(x,0,z);A_=(.155,.158,.168);R.dreh(o,[(.176,0),(.170,.02),(.166,.44),(.160,.455)],22,'rinde',(.50,.42,.33));R.dreh(o,[(.162,.452),(0,.458)],22,'tisch',(1.6,1.4,1.15));[R.dreh(o,[(.170,y),(.176,y+.003),(.174,y+.030),(.167,y+.033)],24,'putz',(.10,.10,.105),extra=me(.8)) for y in (.10,.34)]
    f=F(o+v3(0,.458,0),u,(0,1,0));K=dict(ton=me(.85),farbe=A_)
    farbig(f,-.125,.125,0,.045,-.082,.082,**K,fase=.010);farbig(f,-.090,.090,.045,.075,-.060,.060,**K,fase=.010);farbig(f,-.060,.060,.075,.150,-.040,.040,**K,fase=.009);farbig(f,-.095,.095,.150,.176,-.050,.050,**K,fase=.009);farbig(f,-.150,.135,.176,.238,-.052,.052,ton=me(.95),farbe=(.36,.37,.39),fase=.004,teil=.08)
    R.dreh(f.p(.133,.207,0),[(.047,0),(.045,.03),(.038,.09),(.026,.15),(.011,.196),(0,.204)],18,'putz',A_,achse=u,extra=me(.9))
    c=f.p(-.045,.2385,.012);v=ein(u*.80+w*.60);k=ein(u*-.60+w*.80);R.rohr([c+v*-.012+v3(0,.024,0),c+v*.12+v3(0,.0195,0),c+v*.33+v3(0,.012,0)],[.0095,.0105,.0125],'putz',(.40,.25,.13),n=9,extra=LACK);farbig(F(c-v*.012,k,(0,1,0)),-.058,.058,.001,.046,-.022,.022,ton=me(.9),farbe=(.22,.225,.24),fase=.005)
amboss(2.08,2.20)
fz=lambda a,y,w:fs.p(XT-a,y,w)                                          # Punkt an der Suedwand: a = x im Raum
R.rohr([fz(.92,1.76,.045),fz(1.42,1.76,.045)],.009,'putz',(.10,.10,.105),n=8,extra=me(.8));[R.rohr([fz(a,1.76,.045),fz(a,1.76,0)],.008,'putz',(.10,.10,.105),n=7,extra=me(.8)) for a in (.94,1.40)]
def haengt(a,l,farbe=(.17,.175,.185)):R.rohr([fz(a,1.768,.045),fz(a,1.752,.058),fz(a,1.735,.050)],.004,'putz',farbe,n=6,extra=me(.8));return [fz(a+x,1.745-y,.050+w) for x,y,w in l]
E=(.17,.175,.185)
for s_ in (-1,1):R.rohr(haengt(1.02,[(s_*.012,0,0),(s_*.030,.20,.004),(s_*.022,.36,.004),(0,.44,s_*.005),(-s_*.022,.50,s_*.005),(-s_*.050,.57,0),(-s_*.052,.63,0),(-s_*.030,.69,0)]),.0065,'putz',E,n=8,extra=me(.8))
R.rohr(haengt(1.17,[(0,0,0),(0,.30,.004),(0,.52,.010)]),.0075,'putz',E,n=8,extra=me(.8));R.dreh(fz(1.17,1.155,.075),[(0,0),(.034,.004),(.050,.028),(.055,.062),(.052,.064),(.046,.030),(0,.010)],18,'putz',E,extra=me(.8))
R.rohr(haengt(1.30,[(0,0,0),(0,.40,.004),(0,.66,.004),(.030,.70,.004)]),.0070,'putz',E,n=8,extra=me(.8));R.rohr([fz(1.30,1.74,.050),fz(1.30,1.60,.053)],.012,'putz',(.36,.22,.11),n=9,extra=LACK)
# ---------- Kettenzug am Deckentraeger, daran haengt eine Giesspfanne ----------
def kettenzug(x,z,yu=1.80):
    o=v3(x,0,z);GE=(.56,.33,.03);farbig(F((x,0,z),(1,0,0),(0,1,0)),-.105,.105,HB-.175,HB-.128,-.050,.050,ton=me(.7),farbe=(.12,.122,.13),fase=.004);[R.dreh(o+v3(s_*.082,HB-.112,c),[(.030,-.008),(.030,.008),(0,.010)],14,'putz',(.20,.20,.21),achse=(s_,0,0),extra=me(.8)) for s_ in (-1,1) for c in (-.028,.028)]
    R.rohr([o+v3(0,HB-.17,0),o+v3(0,HB-.235,0)],.012,'putz',(.14,.142,.15),n=8,extra=me(.8));y=HB-.315;R.dreh(o+v3(-.048,y,0),[(0,0),(.074,0),(.086,.012),(.086,.084),(.074,.096),(0,.096)],26,'putz',GE,achse=(1,0,0),extra=LACK);R.dreh(o+v3(.049,y,0),[(.030,0),(.030,.016),(0,.018)],14,'putz',(.14,.142,.15),achse=(1,0,0),extra=me(.8))
    def kette(a,y0,y1,t=.0034,g=.030):
        n=int((y0-y1)/(g*.76));dy=(y0-y1)/n
        for i in range(n):
            c=a+v3(0,-0.,0);yy=y0-(i+.5)*dy;q=v3(1,0,0) if i%2 else v3(0,0,1);R.rohr([v3(c[0],yy,c[2])+q*(math.cos(w)*g*.30)+v3(0,math.sin(w)*g*.54,0) for w in np.linspace(0,2*math.pi,9)],t,'putz',(.30,.305,.32),n=5,extra=me(.9))
    yh=yu+.335;[kette(o+v3(0,0,c),y-.075,yh+.055,g=.032) for c in (-.030,.030)];kette(o+v3(.030,0,.070),y-.060,1.62,t=.0026,g=.026)
    farbig(F((x,0,z),(1,0,0),(0,1,0)),-.020,.020,yh-.010,yh+.060,-.045,.045,ton=LACK,farbe=GE,fase=.006);R.rohr([o+v3(0,yh-.008,0),o+v3(0,yh-.030,0),o+v3(.020,yh-.048,0),o+v3(.022,yh-.072,0),o+v3(0,yh-.088,0),o+v3(-.022,yh-.074,0),o+v3(-.026,yh-.058,0)],[.009,.009,.0095,.010,.0095,.007,.003],'putz',(.24,.245,.26),n=9,extra=me(.9))
    p=o+v3(0,yu,0);R.dreh(p,[(0,0),(.060,.0),(.066,.006),(.084,.145),(.088,.148),(.088,.158),(.080,.158),(.062,.022),(0,.018)],28,'putz',(.105,.105,.112),extra=me(.7));R.dreh(p,[(.076,.066),(.082,.068),(.084,.088),(.078,.090)],28,'putz',(.20,.20,.21),extra=me(.8))
    R.rohr([p+v3(0,.110+math.sin(t)*.150,math.cos(t)*.092) for t in np.linspace(-.12,math.pi+.12,17)],.0052,'putz',(.24,.245,.26),n=8,extra=me(.9));[R.dreh(p+v3(0,.100,c*.080),[(.012,0),(.012,.016),(0,.018)],10,'putz',(.24,.245,.26),achse=(0,0,c),extra=me(.9)) for c in (-1,1)]
kettenzug(1.92,1.62)
# ---------- Gasflaschen in der Nordwestecke (Schulterfarben wie echte: Sauerstoff weiss, Kohlenstoffdioxid grau, Stickstoff schwarz) ----------
def gasflasche(x,z,kf,sf,nr,regler=True,r=.108):
    o=v3(x,0,z);R.dreh(o,[(0,0),(r*.96,0),(r,.018),(r,1.12)],26,'putz',kf,extra=LACK);R.dreh(o,[(r,1.12),(r*.975,1.165),(r*.82,1.245),(r*.52,1.305),(r*.34,1.330),(r*.34,1.362),(0,1.364)],26,'putz',sf,extra=LACK)
    R.dreh(o+v3(0,1.36,0),[(.017,0),(.017,.050),(.010,.055),(.010,.078)],12,'putz',MESSING,extra=me());R.dreh(o+v3(0,1.436,0),[(0,0),(.034,0),(.038,.007),(.034,.015),(0,.015)],14,'putz',SCHWARZ,extra=LACK);rund(o,r+.0012,.74,.93,.12,.19,zelle(nr))
    if regler:
        R.rohr([o+v3(0,1.388,0),o+v3(.075,1.388,0)],.010,'putz',MESSING,n=10,extra=me());R.dreh(o+v3(.070,1.388,0),[(0,0),(.028,0),(.031,.006),(.031,.030),(.020,.038),(.014,.062),(0,.064)],18,'putz',MESSING,achse=(1,0,0),extra=me())
        for s in (-1,1):
            c=o+v3(.085,1.436,s*.036);R.rohr([o+v3(.085,1.40,s*.018),c],.006,'putz',MESSING,n=8,extra=me());R.dreh(c-v3(.010,0,0),[(0,0),(.028,0),(.031,.004),(.031,.018),(.027,.020)],20,'putz',MESSING,achse=(1,0,0),extra=me());bildchen(F(c+v3(.0095,0,0),(0,0,-1),(0,1,0)),-.021,.021,-.021,.021,0,zelle(6))
for i,(k,s,n) in enumerate((((.030,.085,.22),(.74,.73,.70),3),((.26,.27,.28),(.20,.21,.22),4),((.045,.062,.060),(.022,.022,.024),5))):gasflasche(.25+i*.27,-ZW+.185,k,s,n,i<2)
for y in (.36,1.02):farbig(fn,.08,.95,y,y+.045,.300,.312,farbe=GELB,fase=.003);[farbig(fn,x-.006,x+.006,y,y+.045,0,.302,farbe=GELB,fase=.002) for x in (.086,.944)]
# ---------- Loeschmittel an der Nordwand ----------
farbig(fn,1.15,1.43,1.66,1.94,0,.010,farbe=ROT);bildchen(fn,1.16,1.42,1.67,1.93,.011,zelle(0));farbig(fn,1.10,1.48,.86,.885,0,.44,farbe=SCHWARZ);[R.rohr([fn.p(x,.87,.40),fn.p(x,.62,.01)],.010,'putz',SCHWARZ,n=8,extra=LACK) for x in (1.15,1.43)];setz('l_loescher',1.29,.885,-ZW+.22,12)
farbig(fn,1.68,1.96,1.30,1.64,0,.075,farbe=ROT,fase=.010);bildchen(fn,1.71,1.93,1.36,1.58,.0762,zelle(1));[farbig(fn,x-.012,x+.012,1.235,1.31,.030,.036,ton=MATT,farbe=(.75,.73,.66)) for x in (1.76,1.88)]
def sandeimer(x,y,z):
    o=v3(x,y,z);R.dreh(o,[(0,0),(.092,0),(.095,.004),(.124,.235),(.131,.238),(.131,.250),(.121,.250),(.119,.215)],26,'putz',ROT,extra=LACK);R.dreh(o,[(.120,.212),(.07,.232),(0,.240)],22,'putz',(.52,.40,.25),extra=MATT);R.rohr([o+v3(math.cos(t)*.128,.235+math.sin(t)*.150,0) for t in np.linspace(0,math.pi,13)],.004,'putz',STAHL,n=6,extra=me());rund(o,.1115,.065,.185,math.pi/2,.13,zelle(2))
sandeimer(2.24,1.18,-ZW+.16);farbig(fn,2.225,2.255,1.555,1.60,0,.17,farbe=SCHWARZ)
# ---------- Uebrige Moebel (Ostteil) ----------
setz('l_lade',3.28,0,-ZW+.52);setz('l_hutch',4.72,0,-ZW+.36,ton=(.36,.62,.64));setz('l_regal',4.40,0,ZW-.31,180,ton=(.62,.50,.42));setz('l_leiter',5.75,0,1.70,-100);setz('l_mikro',3.02,1.082,-ZW+.46,25,1.05);setz('l_krug',3.66,1.082,-ZW+.44,20,.62)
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
brocken(.045,BR,-.50,.078,malachit,41,4,.92,rau=.075,mass=11);brocken(.030,BR,-.325,.052,(.34,.20,.13),52,3,.80,.35);brocken(.060,BR,-.195,.060,fleckig((1.0,.21,.12),(.42,.17,.14),5),47,3,.74)   # Malachit, Zinkblende, Roteisenstein
brocken(.045,BR,.235,.066,fleckig((2.6,2.5,2.35),(1.9,1.8,1.6),3),61,3,.88);g_=np.random.default_rng(9)
for k in range(15):q=ein(np.array([abs(g_.normal())+.25,g_.uniform(.1,1),g_.normal()]));R.dreh(v3(.045,BR+.050,.235)+q*np.array([.056,.046,.050]),[(.0068*g_.uniform(.6,1.4),0),(.0045,.005),(0,.0066)],6,'putz',(1.,.66,.18),achse=q,extra=me(.8))   # Quarz mit Goldkoernern
brocken(.040,BR,1.44,.074,fleckig((1.9,.80,.34),(2.6,1.6,.85),6,3),73,3,.78,rau=.08);brocken(.045,BR,1.60,.050,fleckig((1.9,1.3,.42),(1.1,.85,.40),4),77,3,.86,.75)   # Bauxit, Kupferkies
flasche(.03,BR,1.80,.040,.140,FARBEN[4]);flasche(.04,BR,1.93,.034,.120,FARBEN[0],'dose')
for x,z,s in ((3.9,-ZW+.16,-1),(4.7,ZW-.16,1)):                              # Leuchten hinten im Raum
    o=v3(x,2.30,z);R.dreh(o,[(.02,0),(.058,.02),(.066,.05),(.058,.09),(.034,.11)],16,'putz',(1,.80,.52),extra=LICHT);R.dreh(o+v3(0,.108,0),[(.036,0),(.020,.02),(0,.03)],12,'putz',MESSING,extra=me());R.rohr([o+v3(0,-.01,0),o+v3(0,-.03,s*.05),o+v3(0,0,s*.15)],.009,'putz',MESSING,extra=me());LAMPEN.append((x,2.35,z-s*.10,.9))
setz('l_hocker',2.62,0,1.10,15);setz('l_hocker',2.50,0,-1.62,70,1.02)
# ---------- Auf dem Tisch (Mitte bleibt frei fuer den Versuch) ----------
for i,c in enumerate((9,10,11,12,13)):                                       # Vorratsglaeser mit Zeichen und Namen
    x,z=1.300+(i%2)*.012,-.745-i*.088;flasche(x,TH,z,.0355,.118,(.13,.055,.016),'dose',n=22);rund((x,TH,z),.0364,.020,.078,.06*(2-i)*.6,.058,zelle(c))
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
    sd=ein(v3(-math.cos(.24)*.945,math.sin(.24),math.cos(.24)*.326));c=np.clip(N@sd,0,None);m=c>0;r=s.run(o[m].astype(np.float32),np.broadcast_to(sd.astype(np.float32),(m.sum(),3)).copy(),query='INTERSECT');sonne[m]=c[m]*(r<0)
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
