# Ganz Funkenstadt aus dem Lageplan: Haeuser, Funkenturm, Kanal, Viadukt, Fabriken, Kraftwerk, Markt, Park, Garten, Sportplatz, Testfeld, Lampen.
# Teile "vor_k3"/"nach_k3" erscheinen, bevor/nachdem Kapitel 3 geschafft ist. Lampen in zwei Gruppen: 0 = Gas- und Notlicht (immer), 1 = elektrisch (ab Kapitel 3)
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from netz import *;from plan import *;import haeuser as hs,anlagen as an,ausbau as au,packen as pk,orte
from bauten import *;from werke import *;from dinge import *
from scan_tex import ebene,G as SG_,K as SK_
from plan import WASSER                             # nicht die gleichnamige Materialart aus netz.py
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy');SCHNELL=os.environ.get('SCHNELL')
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
T={};LAMPEN=[];INFO=dict(rauch={},flammen=[],scans=dict(g=SG_,k=SK_));R3=lambda p:[round(float(q),3) for q in p]
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);T[n].off=(0,0);return T[n]
def licht(p,st=1.,g=0,k=None):LAMPEN.append([*R3(p),st,g]+([k] if k else []))           # k: Lampe verschwindet nach diesem Kapitel
def feuer(p,b,hh,k='immer'):INFO['flammen'].append([*R3(p),b,hh,k])                     # Flammen zeichnet src/effekte.js: Fuss, Breite, Hoehe, ab wann (-k3 = bis Kapitel 3)
def gas(M,x,z,st=1.):licht(an.laterne(M,x,boden(x,z),z),st)
def arm(M,p,w,st=.7):licht(an.laterne(M,*[float(q) for q in p],arm=tuple(float(q) for q in w)),st)
# ---------- Haeuser ----------
FN=dict(labor=labor,rathaus=rathaus,baeckerei=baeckerei,kueche=kueche,schmiede=schmiede,eisdiele=eisdiele,batterie=batterie,feuerwerk=feuerwerk,kino=kino,stadthaus=stadthaus);BR={}
def haus(M,n,seed=None,**k):
    q=HAUS[n];M.rng=np.random.default_rng(seed or (sum(map(ord,n))*7));B=rahmen(q['cx'],max(BODEN,boden(q['cx'],q['cz'])),q['cz'],q['g']).ab(-q['b']/2,0,0);a=len(hs.SCHLOTE);e=FN[q['typ']](M,B,q['b'],q['t'],**k);INFO['rauch'][n]=hs.SCHLOTE[a:];BR[n]=B;return B,e
M=teil('labor',1);B,kol=haus(M,'labor');INFO['kolben']=[*R3(kol[0]),float(kol[1])]
for u in (6.55,11.45):arm(M,B.p(u,2.9,.05),B.w,.8)
M=teil('rathaus',2);B,_=haus(M,'rathaus')
for u in (9.3,14.7):arm(M,B.p(u,3.3,.05),B.w,.5)
M=teil('west_n',3);B,_=haus(M,'baeckerei');[arm(M,B.p(u,3.05,.09),B.w,.7) for u in (.22,12.78)];Bk,(kf,kr,KW,KT)=haus(M,'kueche');arm(M,Bk.p(1.88,2.75,.07),Bk.w,.6)
M=teil('west_s',4);haus(M,'w1',og=2,ton=(1.6,1.32,.98),farbe=(.35,.62,.55),putzig=True,frei=(1,1),laden='TEE & KAFFEE',ladenfarbe=(.12,.30,.24),markise_=((.20,.55,.38),(1.7,1.62,1.5)));HAM=(teil('hammer',46),teil('hammerrad',47));Bs,(esse,amb,dachamb,(hamf,hp,hc,hx),hl)=haus(M,'schmiede',ham=HAM);[licht(q,1.0) for q in hl];haus(M,'w2',og=2,ton=(.92,.88,.90),frei=(1,1),laden='EISENWAREN',ladenfarbe=(.30,.10,.08));Be,tuete=haus(M,'eisdiele')
arm(M,Bs.p(6.75,3.3,.10),Bs.w,.9);arm(M,Bs.p(1.2,3.3,.10),Bs.w,.8);arm(M,Be.p(2.05,2.75,.02),Be.w,.6);INFO.update(hammer=dict(p=R3(hp),rad=R3(hc),achse=R3(hx),hub=HUB),esse=R3(esse),amboss=R3(amb),dachamboss=R3(dachamb),tuete=R3(tuete))
B=BR['w1'];arm(M,B.p(.18,3.0,.06),B.w,.5)
M=teil('ost',5);haus(M,'ne1',og=2,ton=(1.05,.92,.86),frei=(1,0),laden='BÜCHER',ladenfarbe=(.10,.20,.38),erker=True,rohr=.14);haus(M,'ne2',og=3,ton=(1.42,1.46,1.50),farbe=(.30,.42,.60),putzig=True,frei=(0,1),laden='UHREN',ladenfarbe=(.10,.12,.14));haus(M,'kino');haus(M,'n1',og=2,ton=(.95,.86,.86),frei=(1,1),laden='WÄSCHE',ladenfarbe=(.42,.30,.10))
arm(M,BR['ne2'].p(6.85,3.0,.06),BR['ne2'].w,.6);arm(M,BR['kino'].p(.35,2.9,.10),BR['kino'].w,.6)
M=teil('sued',6);haus(M,'s1',og=3,ton=(1.0,.90,.86),frei=(0,1),laden='RADIO',ladenfarbe=(.36,.12,.10));haus(M,'s2',og=2,ton=(1.65,1.18,.92),farbe=(1.6,1.5,1.3),putzig=True,frei=(1,0),laden='CAFÉ VOLT',ladenfarbe=(.10,.28,.30),markise_=((.12,.50,.52),(1.7,1.62,1.5)),erker=True);haus(M,'s3',bild=(None,'birne'),og=2,ton=(.90,.84,.86),frei=(1,1),laden='LAMPEN & LICHT',ladenfarbe=(.10,.12,.14),erker=True)
arm(M,BR['s2'].p(.18,3.0,.06),BR['s2'].w,.6);arm(M,BR['s3'].p(10.82,3.0,.06),BR['s3'].w,.6)
M=teil('volta',7);Bb,birne=haus(M,'batterie');[arm(M,Bb.p(u,3.3,.05),Bb.w,.8) for u in (8.2,13.8)];INFO['birne']=R3(birne);haus(M,'e1',og=2,ton=(1.02,.94,.90),frei=(1,1),laden='WASCHSALON',ladenfarbe=(.08,.34,.42));arm(M,BR['e1'].p(.18,3.0,.06),BR['e1'].w,.7)
M=teil('feuerwerk',8);Bf,stern=haus(M,'feuerwerk');[arm(M,Bf.p(u,3.4,.05),Bf.w,.8) for u in (6.2,11.8)];INFO['stern']=R3(stern)
M=teil('neben',9);haus(M,'o1',og=3,ton=(.96,.88,.86),frei=(1,0),laden='APOTHEKE',ladenfarbe=(.10,.30,.16));haus(M,'o2',og=2,ton=(1.5,1.38,1.15),farbe=(.5,.35,.25),putzig=True,frei=(0,0),laden='FOTO BLITZ',ladenfarbe=(.12,.10,.12));haus(M,'o3',og=3,ton=(1.0,.86,.80),frei=(0,1),laden='MÖBEL',ladenfarbe=(.30,.16,.06))
haus(M,'o4',bild=('brause','brause'),og=2,ton=(1.05,1.32,1.22),farbe=(1.5,1.5,1.4),putzig=True,frei=(0,1),laden='BLUMEN',ladenfarbe=(.14,.32,.18));haus(M,'o5',og=3,ton=(.98,.90,.88),frei=(1,0),laden='HOTEL FUNKE',ladenfarbe=(.34,.08,.10));haus(M,'nw1',og=2,ton=(.98,.86,.82),frei=(1,1),laden='SCHUHE',ladenfarbe=(.20,.14,.08))
arm(M,BR['nw1'].p(.18,3.0,.06),BR['nw1'].w,.7);arm(M,BR['o2'].p(.2,3.0,.06),BR['o2'].w,.7);arm(M,BR['o4'].p(.2,3.0,.06),BR['o4'].w,.7)
# ---------- Funkenturm ----------
tx,tz=TURM;M=teil('turm',10);yt=turm(M,tx,BODEN,tz);kug,kr_=turmkrone(M,tx,BODEN,tz,yt);INFO['kugel']=[*R3(kug),float(kr_)];INFO['elektroden']=[R3(elektrode(M,tx+7.5*math.cos(a),boden(tx+7.5*math.cos(a),tz+7.5*math.sin(a)),tz+7.5*math.sin(a))) for a in np.arange(4)*math.pi/2+math.pi/4]
# ---------- Kanal, Bruecken, Kahn ----------
M=teil('kanal',11);K=KANAL;ufermauer(M,K['x0'],K['z0'],K['zw'],BODEN,-.4,1,[(-3.4,5.4),(24.2,27.6),(-63.,-56.)],rost=[(-14,-9)]);ufermauer(M,K['x1'],K['z0'],K['z1'],BODEN,-.4,-1,[(-3.4,5.4),(-63.,-56.)])
for p in bruecke(M,K['x0'],K['x1'],BRUECKE['z0'],BRUECKE['z1'],BODEN,WASSER):M.dreh(p,[(.10,-.14),(.13,-.08),(.05,.0)],8,'lack',KUPFER,extra=BLANK);M.dreh(p,[(max(.17*math.sin(a),0),.16-.17*math.cos(a)) for a in np.linspace(.2,math.pi,9)],12,'putz',(1.7,1.4,1.0),extra=LAMPE);licht(np.array(p)+v3(0,.16,0),.45)
steg_eisen(M,K['x0'],-31.,(STEG['z0']+STEG['z1'])/2,BODEN+.02,2.0);kahn(M,-34.1,WASSER-.12,-27.);an.ruderboot(M,(-37.6,WASSER-.12,37.),80,(.9,.30,.20));an.ruderboot(M,(-28.8,WASSER-.12,44.6),20,(.30,.55,.62))
for z in (-24.,-30.):M.rohr([(-32.6,BODEN+.25,z),(-33.,2.5,z+.2),(-32.9,WASSER+.5,z+(.6 if z>-27 else -.6))],.022,'balken',(1.3,1.1,.8),n=5)
f=F((-42.5,0,-127.5),(1,0,0),(0,1,0));og_=bogen(6.5,-1,7.4,4.6,1.3,14);M.flaeche(f,Box(0,-1,13,8.5).difference(og_),'ziegel2',(.86,.8,.8),raster=1.5);M.leibung(f,og_,0,-6,'ziegel2',(.6,.55,.55));bogenring(M,f,6.5,-1,7.4,4.6,1.3,'quader',STEIN,breite=.5,vor=.06);M.kasten(f,-.2,13.2,8.5,8.9,-8,.25,'quader',STEIN,fase=.03);[M.flaeche(q,Box(0,-1,8,8.5),'ziegel2',(.86,.8,.8),raster=2) for q in (F(f.p(13,0,0),-f.w,f.v),F(f.p(0,0,-8),f.w,f.v))]
for u in (2.2,6.5,10.8):fen(M,f,u,5.2,1.2,2.1,spr=(3,4),farbe=(.10,.10,.11),licht=4)
# ---------- Bahn, Fabriken, Kraftwerk, Leitungen ----------
V=VIADUKT;M=teil('viadukt',12);n0=round(88/V['teil']);x0v=-40+(-n0-0)*V['teil']-1.2+.0;viadukt(M,V['z0'],V['z1'],BODEN,V['h'],-36-9.5*V['teil'],-36+15.5*V['teil'],V['teil']);INFO['gleis']=[BODEN+V['h']+.36,(V['z0']+V['z1'])/2]
M=teil('industrie',13);RA=[]
shedhalle(M,-27,9,-76,20,BODEN,6.8,6);shedhalle(M,19,49,-83,18,BODEN,6.2,5,ton=(.95,.78,.74));shedhalle(M,-74,-46,-78,17,BODEN,5.6,5,ton=(.86,.80,.78));shedhalle(M,56,92,-96,20,BODEN,7.0,6,ton=(.82,.76,.78))
for x,z,hh,r in ((-20,-101,31,1.5),(-3,-103,37,1.7),(33,-106,30,1.4),(47,-91,26,1.2),(-60,-101,28,1.4),(74,-121,34,1.6)):RA.append(fabrikschlot(M,x,BODEN,z,hh,r))
INFO['rauch']['fabrik']=RA;gasometer(M,68.,BODEN,-78.);gasometer(M,87.,BODEN,-74.,7.5,12.);wasserturm(M,-86.,boden(-86,-84),-84.)
M=teil('kraftwerk',14);kx,kz=KRAFTWERK;INFO['rauch']['kraftwerk']=[kuehlturm(M,kx+a,3.,kz+b) for a,b in ((0,-44),(36,-6),(-6,34))];shedhalle(M,kx-62,kx-26,kz+22,34,3.,17,4,ton=(.80,.78,.80));[fabrikschlot(M,kx-36+i*9,3.,kz-26,58-6*i,2.2,rot=True) for i in range(2)]
M=teil('strom',15);U=UMSPANN;MA=[gittermast(M,x,3.,z,27.,0,fein=x<230) for x,z in ((405,-30),(350,-30),(295,-30),(240,-30),(186,-30),(134,-30))];po=portal(M,U['x0']+2.4,U['x1']-2.4,U['z0']+2.6,BODEN,7.2)
for a,b in zip(MA,MA[1:]):[leitung(M,p,q,1.9,r=.035 if q[0]>200 else .028) for p,q in zip(a,b)]
for i,p in enumerate(MA[-1]):leitung(M,p,po[(i//2)%3]+v3(.12*(i%2),1.2,-.1),2.4)
def strommast(M,x,z,g,hh=8.4):
    f=rahmen(x,boden(x,z),z,g);M.dreh(f.o,[(.17,-.3),(.13,hh)],9,'balken',(.9,.78,.66));M.kasten(f,-1.05,1.05,hh-.75,hh-.60,-.09,.05,'balken',(.8,.7,.6),fase=.01);P=[]
    for s in (-1,1):M.rohr([f.p(s*.85,hh-.7,.0),f.p(s*.08,hh-1.5,.0)],.025,'eisen',(.4,.4,.45),n=4)
    for u in (-.92,0,.92):
        o=f.p(u,hh-.60 if u else hh,0);M.dreh(o,[(.02,0),(.02,.08),(.07,.09),(.075,.16),(.045,.20),(.06,.23),(.045,.29),(0,.30)],8,'putz',(.30,.95,.72),extra=LACK);P.append(o+v3(0,.24,0))
    return P
PM=[strommast(M,x,z,g) for x,z,g in ((63.4,-5.4,90),(43.0,-5.4,90),(24.2,-4.0,60))];tr1=[v3(76.0-3.0*i,BODEN+3.7,-13.1) for i in range(3)]
TA=[v3(tx+2.0*math.cos(a),BODEN+13.6,tz+2.0*math.sin(a)) for a in (-.75,-.35,.05)]
for i in range(3):leitung(M,tr1[i],PM[0][2-i] if 0 else PM[0][i],.7,.016);leitung(M,PM[0][i],PM[1][i],.7,.016);leitung(M,PM[1][i],PM[2][i],.6,.016);leitung(M,PM[2][i],TA[2-i],1.0,.018,16);M.dreh(TA[2-i],[(.02,-.10),(.10,-.06),(.10,.04),(.03,.12)],8,'putz',(.30,.95,.72),extra=LACK)
INFO['leitung']=[R3(q[1]) for q in PM]+[R3(TA[1])]
M=teil('umspann',16);[trafo(M,x,BODEN,-12.4,90) for x in (70.6,77.4)];drahtzaun(M,[(U['x0'],U['z0']),(U['x1'],U['z0']),(U['x1'],U['z1']),(U['x0'],U['z1']),(U['x0'],U['z0'])],2.1,boden);warnschild(M,74.,BODEN,U['z1']+.12,90,('HOCH-','SPANNUNG'),h=1.75,b=1.5);bk=po
for i in range(3):M.rohr([tuple(po[i]),(74+(i-1)*.9,BODEN+4.6,-15.5),tuple(tr1[i])],.016,'eisen',(.4,.4,.45),n=4)
# ---------- Laternen ----------
def bogen_(M,x,z,g,doppelt=False,st=2.7,hh=5.):[licht(p,st,1) for p in bogenlampe(M,x,boden(x,z),z,g,hh,doppelt)]
M=teil('lampen_m',17)
for x,z,g in ((-12.6,-3.6,180),(-5.6,-13.2,270),(6.6,-13.6,270),(14.6,-3.0,0),(12.2,6.9,0),(8.6,16.8,90),(-4.6,14.6,90),(-15.8,4.6,180)):bogen_(M,x,z,g,True,st=1.5 if (x,z)==(6.6,-13.6) else 2.7)   # vor dem hellen Rathaus schwaecher
for x,z,g in ((21.6,-15.4,0),(21.8,17.2,0),(-23.6,-16.2,180),(-26.2,19.6,180)):bogen_(M,x,z,g)
M=teil('lampen_w',18)
for z in (-50.5,-37.,-21.6,-7.4,8.4,21.,35.4):bogen_(M,-41.1,z,0)
for z in (-44.,-29.,-12.5,15.6):bogen_(M,-30.7,z,180)
for x,z,g in ((-56.,4.9,270),(-63.,-3.2,90),(-58.,-49.,90)):bogen_(M,x,z,g)
M=teil('lampen_o',19)
for x in (31.,56.,72.5,87.,101.,115.):bogen_(M,x,-3.6,90)
for x in (44.,66.8,83.5,97.4,110.,124.):bogen_(M,x,5.7,270)
for x,z,g in ((42.7,-14.,0),(42.7,-28.,0),(28.,-41.6,270),(8.,-41.6,270),(-12.,-41.6,270),(42.4,20.4,0),(42.3,31.,0),(27.4,24.8,0),(56.8,-46.,0),(88.,27.6,270)):bogen_(M,x,z,g)
M=teil('lampen_p',20)
for x,z,g in ((-2.7,38.,180),(2.7,45.4,0),(9.4,57.,0),(-9.8,51.,180),(-2.6,64.4,180),(2.4,72.8,0),(21.,50.8,90),(33.6,49.2,180),(-15.4,55.2,180),(-26.,67.3,270),(-41.8,57.6,0),(-46.4,46.9,180)):bogen_(M,x,z,g,hh=4.4,st=2.2)
for x,z in ((64.3,9.4),(48.5,6.6),(33.8,-4.4),(23.6,5.0),(-30.9,7.4),(-45.9,-4.2),(-3.1,34.2),(7.4,62.6),(41.6,56.6),(-13.,75.2),(-66.6,-6.4),(63.6,49.8),(-46.2,31.4),(-6.6,-19.4),(62.6,-9.4),(9.4,47.1)):gas(M,x,z)
# ---------- Markt ----------
r=np.random.default_rng(5);M=teil('markt',21);MW=((-14.2,8.8,270,'KERZEN',(.62,.10,.09),kerzenwaren),(16.8,8.9,270,'WUNDERKERZEN',(.16,.12,.42),wunderwaren),(16.8,-7.4,90,'LEUCHTSTÄBE',(.06,.36,.36),stabwaren))
for x,z,g,tx_,fa,wa in MW:f,tr,li=bude(M,x,boden(x,z),z,g,tx_,fa);wa(M,f,tr,1.,M.rng);licht(li,.40)
f,T_=stand(M,-9.,boden(-9,16.4),16.4,270,((1.5,.16,.10),(1.7,1.62,1.5)),text='WÄRMEKISSEN');kissenwaren(M,f,T_,.67,M.rng);licht(f.p(0,2.0,.2),.3);schirm(M,f.p(0,2.05,.2),.13,ROT_)
li,pf=imbiss(M,-24.6,boden(-24.6,14.),14.,235);licht(li,.45);INFO['pfanne']=R3(pf);tafel(M,-21.6,boden(-21.6,11.4),11.4,230,['HEUTE','SPIEGELEI','2 TALER'])
f,T_=stand(M,-14.4,boden(-14.4,-7.4),-7.4,90,((.25,.62,.25),(1.7,1.65,1.5)),text='OBST');obst=f;licht(f.p(0,2.0,.2),.3);schirm(M,f.p(0,2.05,.2),.13,(.10,.34,.16))
for i in range(4):
    q=f.ab(-.90+i*.60,T_,.12);M.kasten(q,-.27,.27,0,.14,-.36,.02,'planken',HOLZ,ohne='V',fase=.006);c=((1.4,.16,.06),(.45,.85,.15),(1.6,.90,.10),(1.5,.62,.10))[i]
    for j in range(20):kugel(M,q.p(-.20+(j%5)*.10,.13+.05*(j//10),-.30+(j%10//5)*.13+.05*(j//10)),.052,A_(*c)*r.uniform(.85,1.12),n=6,extra=LACK)
automat(M,24.42,boden(24,-12.2),-12.2,0);licht((22.9,BODEN+2.0,-12.2),.07);litfass(M,-22.6,boden(-22.6,-9.6)-.0,-1.0-8.6 if 0 else -13.4);strassenuhr(M,20.6,boden(20.6,2.2),6.6,0)
wx,wz=orte.SCHILDER['wegweiser'];wegweiser(M,wx,boden(wx,wz),wz,90,'FUNKENSTADT',(('↑','Reaktionslabor und Rathaus'),('←','Bäckerei und Schmiede'),('→','Batteriewerkstatt und Feuerwerksfabrik'),('↓','Stadtpark und Funkenfeld')))
briefkasten(M,21.9,boden(21.9,-2.2),-10.,0);[gullideckel(M,x,boden(x,z)+.004,z) for x,z in ((-6,6.6),(17.5,.6),(-26.5,.5),(30.,2.4),(49.5,-.6),(-43.7,-9.),(-43.4,19.),(70.,.2),(-2.6,-25.))]
# ---------- Lehrkueche ----------
M=T['west_n'];OA={k:list(v) for k,v in orte.ALLTAG.items()};fuss=lambda p:v3(p[0],p[1],p[2])
for u in (3.2,7.2):licht(haengelampe(M,kf.p(u,3.45,-KT*.45),.75,(.10,.30,.32)),.75)
def flamme(M,c,blau=True):
    for i in range(10):a=i*.628;p=c+v3(math.cos(a)*.052,0,math.sin(a)*.052);M.dreh(p,[(.006,0),(.013,.012),(.005,.035),(0,.045)],5,'putz',(.12,.55,2.0),extra=LEUCHT)
for s in (-1,1):
    for w_ in (.22,.47):
        for d in (-.125,.125):
            c=kr.p(KW/2+s*.30+d,1.0,w_);M.dreh(c,[(.055,0),(.055,.018),(.03,.03),(0,.03)],12,'eisen',(.35,.35,.38))
            for k in range(4):a=k*math.pi/2+.4;M.rohr([c+v3(math.cos(a)*.10,.0,math.sin(a)*.10),c+v3(math.cos(a)*.10,.058,math.sin(a)*.10),c+v3(math.cos(a)*.02,.058,math.sin(a)*.02)],.006,'eisen',(.3,.3,.32),n=4)
hc=kr.p(KW/2-.30-.125,1.02,.47);flamme(M,hc);flamme(M,kr.p(KW/2+.30+.125,1.02,.22));o=hc+v3(0,.045,0);M.dreh(o,[(0,.0),(.12,.0),(.13,.02),(.13,.16),(.138,.165),(.138,.172),(.122,.17),(.12,.13),(0,.13)],18,'lack',KUPFER,extra=BLANK);M.dreh(o,[(.119,.135),(0,.137)][::1],14,'putz',(1.2,.55,.25),extra=LACK);[M.rohr([o+v3(0,.14,s*.13),o+v3(0,.15,s*.18),o+v3(.04,.14,s*.18)],.008,'lack',GOLD,n=5,extra=BLANK) for s in (-1,1)]
FO={k:list(v) for k,v in orte.FOTO.items()};FO['h_herd'][:3]=[hc[0],hc[1]-BODEN,hc[2]];INFO['topf']=R3(o+v3(0,.16,0))
hf=kr.ab(KW/2,2.05,0);P0=[hf.p(s*1.0*q,0,w_) for s,q,w_ in ((-1,1,.75),(1,1,.75),(1,1,0),(-1,1,0))];P1=[hf.p(s*.28,.95,w_) for s,w_ in ((-1,.42),(1,.42),(1,0),(-1,0))]
for a,c in ((0,1),(1,2),(3,0)):M.quad(P0[a],P0[c],P1[c],P1[a],'lack',KUPFER,extra=BLANK,teil=.7)
M.kasten(hf,-1.04,1.04,-.09,.0,.0,.80,'lack',GOLD,extra=BLANK,fase=.01);M.kasten(hf,-.28,.28,.95,1.42,0,.42,'lack',KUPFER,extra=BLANK,ohne='wvV');M.quad(P0[3],P0[2],P0[1],P0[0],'eisen',(.3,.3,.3))
tf=kf.ab(KW/2,.10,-3.7);au.tisch(M,tf,2.6,1.15,.80,HOLZ)
for u,w_ in ((-.9,.95),(0,.95),(.9,.95),(-.9,-.95),(.9,-.95)):q=tf.p(u,0,w_);M.dreh(q+v3(0,.44,0),[(.17,-.03),(.18,0),(.0,.012)],14,'planken',HOLZ);[M.rohr([q+v3(math.cos(a)*.10,.42,math.sin(a)*.10),q+v3(math.cos(a)*.17,0,math.sin(a)*.17)],.014,'balken',HOLZ,n=5) for a in (.6,2.2,3.7,5.3)]
p=tf.p(-.75,.80,.15);glas_(M,p,.042,.14,(1.7,.62,.22),fuell=.78);[kugel(M,p+v3(r.uniform(-.03,.03),.112+r.uniform(0,.012),r.uniform(-.03,.03)),r.uniform(.004,.009),WEISS_,n=4,extra=LACK) for _ in range(26)];M.dreh(p+tf.u*.13,[(.018,0),(.018,.007),(0,.007)],10,'putz',(1.75,1.1,.35));M.kasten(rahmen(*(p+tf.u*.24),180),-.03,.03,0,.0,-.045,.045,'lack',(1.5,.5,.1)) if 0 else None;q=rahmen(*(p+tf.u*.24-tf.w*.05),200);M.kasten(q,-.035,.035,0,.012,-.05,.05,'lack',(1.55,.55,.10),fase=.003);OA['brause']=p.tolist()
p=tf.p(.55,.80,.12);q=F(p,tf.u,tf.v);M.kasten(q,-.17,.17,0,.018,-.12,.12,'planken',(1.6,1.3,.95),fase=.005)
for i,(u,w_,fa) in enumerate(((-.07,.0,(.85,.50,.20)),(.05,.03,(1.25,.88,.45)))):c=q.p(u,.022,w_);M.dreh(c,[(.0,.0),(.030,.004),(.045,.026),(.047,.038)],14,'putz',(1.35,.20,.08),extra=LACK);M.dreh(c,[(.047,.038),(.0,.040)],14,'putz',fa);M.dreh(c+v3(0,.041,0),[(.010,0),(0,.002)],6,'putz',(.25,.12,.05))
M.kasten(q,.10,.155,.018,.021,-.09,.02,'lack',STAHL,extra=BLANK);M.kasten(q,.115,.14,.018,.036,.02,.11,'balken',(.9,.6,.4));OA['apfel']=p.tolist()
p=kr.p(KW-1.35,.95,.36);q=F(p,kr.u,kr.v);M.kasten(q,-.17,.17,.01,.19,-.09,.09,'lack',STAHL,fase=.03,extra=BLANK);[M.kasten(q,-.12,.12,.185,.192,s*.04-.016,s*.04+.016,'putz',(.03,.03,.03)) for s in (-1,1)];[M.kasten(q,-.095,.095,.14,.27 if s>0 else .25,s*.04-.010,s*.04+.010,'putz',(.95,.50,.18) if s>0 else (.50,.22,.07),fase=.006) for s in (-1,1)];M.kasten(q,.17,.20,.10,.13,-.02,.02,'putz',(.06,.06,.07));OA['toast']=p.tolist()
p=kr.p(1.25,.95,.38);M.dreh(p,[(0,.0),(.11,.0),(.12,.02),(.12,.09),(.128,.095)],18,'lack',STAHL,extra=BLANK);M.dreh(p+v3(0,.07,0),[(.0,.0),(.07,.01),(.125,.06),(.135,.085),(.128,.085),(.115,.055)],18,'putz',WEISS_,extra=LACK);M.dreh(p+v3(0,.07,0),[(.118,.058),(.05,.064),(0,.066)],16,'lack',(.32,.12,.045),extra=LACK);q=F(p+v3(0,.148,0),kr.u,kr.v);[M.kasten(q,-.05+i*.045,-.012+i*.045,0,.018,-.03+.02*(i%2),.02+.02*(i%2),'putz',(.32,.12,.045),fase=.004) for i in range(3)];q=F(p+kr.u*.28,kr.u,kr.v);[M.kasten(q,i*.052,i*.052+.048,0,.014,-.08+j*.052,-.08+j*.052+.048,'putz',(.36,.14,.05),fase=.005) for i in range(3) for j in range(3)];OA['schoko']=p.tolist()
for i in range(5):kugel(M,kr.p(KW-.45-i*.09,.99,.40+.05*(i%2)),.042,((1.4,.20,.08),(.45,.9,.15))[i%2],n=7,extra=LACK)
an.sack(M,*kr.p(2.95,.10+.13,.45).tolist(),.3)
# ---------- Baeckerei draussen: Holzbackofen, Brotregal, Kuchenstand ----------
ofen=backofen(M,-49.6,BODEN,-18.,180);INFO['ofen']=R3(ofen);brotregal(M,-46.55,boden(-46.5,-30.4),-30.4,180);f,T_=stand(M,-45.5,boden(-45.5,-34.),-34.,180,((1.5,.75,.2),(1.7,1.62,1.5)),text='KUCHEN');kst=f
p=f.p(.55,T_,.34);backpulver(M,p,180,1.35);backpulver(M,f.p(.75,T_,.22),195,1.2);OA['backpulver']=p.tolist();licht(f.p(0,2.0,.2),.3);schirm(M,f.p(0,2.05,.2),.13,(.9,.35,.1))
M2=teil('nach_k1',40);ofenfeuer(M2,ofen,rahmen(0,0,0,180));[feuer(ofen+v3(*q),b,hh,'k1') for q,b,hh in (((-.50,-.25,-.18),.20,.42),((-.56,-.25,.08),.24,.52),((-.46,-.25,.28),.17,.36))]
# ---------- Schmiede: Feuer, gluehendes Eisen (ab Kapitel 2) ----------
M=teil('nach_k2',41);r2=M.rng
for i in range(26):a,q=r2.uniform(0,6.28),r2.uniform(0,.48);kugel(M,esse+v3(math.cos(a)*q,.02+.06*(1-q/.5),math.sin(a)*q),r2.uniform(.04,.07),(1.9,.5,.1),extra=FEUER,n=5)
for a,q,b,hh in ((0,0,.30,.86),(.6,.24,.22,.60),(2.7,.24,.22,.66),(4.4,.24,.20,.52)):feuer(esse+v3(math.cos(a)*q,.04,math.sin(a)*q),b,hh,'k2')
f=rahmen(*(amb+v3(0,.012,0)),180);M.kasten(f,-.02,.42,0,.03,-.022,.022,'eisen',(.5,.5,.55),fase=.004);M.kasten(f,-.24,-.02,0,.03,-.022,.022,'putz',(2.,.62,.10),fase=.004,extra=LEUCHT)
f=hamf.ab(0,.918,.50);M.kasten(f,-.028,.028,0,.045,.30,1.35,'eisen',(.5,.5,.55),fase=.004);M.kasten(f,-.028,.028,0,.045,-.10,.30,'putz',(2.,.62,.10),fase=.004,extra=LEUCHT)
M=teil('vor_k2',42);[kugel(M,esse+v3(r2.uniform(-.4,.4),.03,r2.uniform(-.4,.4)),r2.uniform(.05,.08),(.06,.055,.055),layer='erde',n=5) for _ in range(20)]
# ---------- Eisdiele: Eisstaender, Milchkanne ----------
M=T['west_s'];tx_,tz_=-45.2,33.7;f=rahmen(tx_,boden(tx_,tz_),tz_,180);au.tisch(M,f,.72,.55,.92,(1.6,1.1,1.2));eisstaender(M,f.p(0,.92,.02),180);FO['h_eis'][:3]=[tx_,1.08,tz_];milchkanne(M,-46.0,boden(-46,30.7),30.7,1.05);milchkanne(M,-46.45,boden(-46,30.2),31.35,.9);FO['h_milch'][:3]=[-46.,.5,30.8]
# ---------- Ostseite: Haltestelle, Bus, Kiosk, Waschbecken, Fahrraeder, Parkplatz ----------
M=teil('halt',22);au.haltestelle(M,*[orte.SCHILDER['bus'][0],boden(61.5,8.9),orte.SCHILDER['bus'][1]],270);li=kiosk(M,68.5,boden(68.5,8.6),8.8,270);licht(li,.5)
waschbecken(M,56.56,boden(57,10.6),10.6,180);licht(wandlampe(M,(56.55,BODEN+2.55,10.6),(1,0,0),extra=LAMPE),.10);FO['h_kalk'][:3]=[56.9,1.,10.6]
f,L_=fahrradstaender(M,72.7,boden(72.7,12.6),12.8,0)
for i,(c,ro) in enumerate((((.10,.35,.50),False),((1,1,1),True),((.72,.10,.08),False),((.10,.32,.14),False))):fahrrad(M,F(f.p(-L_/2+.31+i*.62*(1.6 if i else 1.),0,-.08),f.w*(1 if i!=2 else -1),(0,1,0)),c,ro)
OA['rost']=f.p(-L_/2+.31+.62*1.6,.6,0).tolist()
g_=.10;INFO['kat']=R3(auto(M,80.4,boden(80.4,15.6),15.6,90,heben=g_));OA['katalysator']=INFO['kat']
for s in (-1,1):f=rahmen(80.4+s*.68,boden(80.4,14.2),14.0,90);M.add([f.p(-.16,.02,.75),f.p(.16,.02,.75),f.p(.16,.12,-.28),f.p(-.16,.12,-.28)],(0,1,0),[(0,0),(.3,0),(.3,1),(0,1)],[0,1,2,0,2,3],'riffel',(.9,.7,.2));M.kasten(f,-.16,.16,0,.12,-.75,-.28,'riffel',(.9,.7,.2))
auto(M,86.8,boden(86.8,23.6),23.6,270,(.10,.30,.42),(1.4,1.35,1.2));auto(M,93.4,boden(93.4,14.2),14.2,90,(1.35,1.25,1.0),(.42,.10,.08));auto(M,100.,boden(100,-1.0),-1.1,0,(.12,.30,.16),(1.3,1.25,1.1))
for i in range(9):x=75.8+i*2.62;[M.quad((x-.05,BODEN+.018,b_),(x+.05,BODEN+.018,b_),(x+.05,BODEN+.018,a_),(x-.05,BODEN+.018,a_),'putz',(1.2,1.2,1.15)) for a_,b_ in ((21.2,26.2),) if 1];(i!=2 and i!=1) and M.quad((x-.05,BODEN+.018,16.6),(x+.05,BODEN+.018,16.6),(x+.05,BODEN+.018,11.6),(x-.05,BODEN+.018,11.6),'putz',(1.2,1.2,1.15))
M=teil('bus',23);au.bus(M,F((BUS['x'],boden(BUS['x'],BUS['z'])+.02,BUS['z']-1.15),(1,0,0),(0,1,0)))
for s_ in (-1,1):licht((BUS['x']+7.2,BODEN+.9,BUS['z']+s_*.74),.32)
# Fahrbahn: Mittellinie, Zebrastreifen, Randsteine
M=teil('strasse',24)
for x in np.arange(29,129,4.4):
    if not(36.5<x<43 or 55.6<x<60):yy=boden(x+1,1)+.016;M.quad((x,yy,1.07),(x+2.2,yy,1.07),(x+2.2,yy,.93),(x,yy,.93),'putz',(1.1,1.08,1.0))
for i in range(8):M.quad((55.8,BODEN+.016,-2.5+i*.98),(58.0,BODEN+.016,-2.5+i*.98),(58.0,BODEN+.016,-3.0+i*.98),(55.8,BODEN+.016,-3.0+i*.98),'putz',(1.2,1.18,1.1))
for z_,s_ in ((-3.,1),(5.,1)):
    for a_,b_ in ((27.,36.6),(42.6,75.4 if z_>0 else 130.),(82.6,130.)) if z_>0 else ((27.,36.6),(42.6,130.)):bordstein(M,[(a_,z_),(b_,z_)],boden,h=.07,b=.20)
# ---------- Park ----------
M=teil('park',25);px,pz=PAVILLON;py=boden(px,pz);li=pavillon(M,px,py,pz);licht(li,1.6,1)
for a0,a1 in ((.42,1.12),(2.0,2.72),(3.55,4.28),(5.12,5.9)):blumenbeet(M,px,py,pz,9.7,11.1,a0,a1,saat=int(a0*10),dichte=15,boden=boden)
gx,gz=GRILL;glut=grill(M,39.9,boden(39.9,52.3),52.3,0);INFO['glut']=R3(glut);[feuer(glut+v3(a,-.08,w_),b,hh) for a,w_,b,hh in ((-.36,.04,.15,.34),(-.05,-.05,.17,.40),(.24,.05,.13,.30))];FO['h_grill'][:3]=[39.7,1.,52.3];holzstapel(M,40.4,boden(40.4,54.8),54.9,0,7,4,.62);zaun(M,[(-46.3,56.),(-41.6,63.6),(-30.,68.6),(-19.4,67.2)],h=.8,boden=boden,art='pfosten',tint=(1.0,.9,.8))
p=v3(37.5,boden(37.5,57.)+.46,57.);FO['h_grill'][3]=4.8;streich=p;streichholz(M,p+v3(-.35,0,0),90);OA['streichholz']=(p+v3(-.35,.02,0)).tolist()
# ---------- Sportplatz ----------
M=teil('sport',26);S_=SPORT
for x,g in ((S_['x0']+6.6,180),(S_['x1']-6.6,0)):tor_(M,x,boden(x,92),92.,g)
anzeigetafel(M,7.,boden(7,108.4),108.6,270);[licht(flutlicht(M,x,boden(x,z),z,g),13.,1) for x,z,g in ((-16.2,76.2,135),(30.4,76.2,45),(-16.2,108.4,225),(30.4,108.4,315))]
wl=lambda x0,x1,z0,z1:M.quad(*[(x,boden(x,z)+.022,z) for x,z in ((x0,z1),(x1,z1),(x1,z0),(x0,z0))],'putz',(1.5,1.48,1.4),teil=1.)
wl(-1.05,-.93,78.9,82.6);[wl(-8.4,22.4,z-.04,z+.04) for z in (79.8,80.7,81.6)];[wl(-7.4,21.4,z-.05,z+.05) for z in (84.4,99.6)];wl(6.95,7.05,84.4,99.6);[wl(x-.05,x+.05,84.4,99.6) for x in (-7.4,21.4)]
for i in range(20):a,b_=i*math.pi/10,(i+1)*math.pi/10;P=[(7+math.cos(w)*q,92+math.sin(w)*q) for w,q in ((a,3.0),(b_,3.0),(b_,2.9),(a,2.9))];M.quad(*[(x,boden(x,z)+.022,z) for x,z in P[::-1]],'putz',(1.5,1.48,1.4))
erstehilfe(M,-7.,boden(-7,77.2),77.1,270);kp=v3(-7.,boden(-7,77.2)+1.36,77.0);OA['kuehlpack']=kp.tolist();[huerde(M,x,boden(x,81.),81.1,0) for x in (6.,10.5,15.)]
hx,hz_=1.7,77.5;sb=v3(hx,boden(hx,hz_)+.455,hz_);traubenzucker(M,sb,90);FO['h_sport'][:3]=[hx,.55,hz_]
# ---------- Testfeld ----------
M=teil('testfeld',27)
for x,z,g,n_ in ((77.,45.,0,7),(78.5,57.5,20,7),(84.,51.,0,9)):abschuss(M,x,boden(x,z),z,g,n_)
for x,z,g in ((90.,46.,0),(91.,56.,0),(95.,51.,0)):moerser(M,x,boden(x,z),z,g)
sx,sz=70.2,51.4;steuerpult(M,sx,boden(sx,sz),sz,0);sandwall(M,sx+1.15,boden(sx+1,sz),sz,0,3.4,5);sandwall(M,sx+.2,boden(sx,sz+2.4),sz+2.5,270,2.4,5);warnschild(M,65.6,boden(65.6,47.),46.6,0,('TESTFELD','ABSTAND HALTEN'));warnschild(M,65.8,boden(65.6,56.),55.8,0,('ZÜNDEN NUR','MIT MEISTERIN'),b=1.5);FO['h_rakete'][:3]=[sx,1.0,sz]
M.rohr([(sx+.3,boden(sx,sz)+.05,sz),(sx+2,boden(sx+2,sz)+.02,sz-1.2),(75.,boden(75,47)+.02,47.),(77.,boden(77,45)+.05,45.)],.018,'putz',(1.2,.10,.08),n=4)
fx,fz=61.,47.4;tp=v3(fx,boden(fx,fz)+.755,fz);flasche_geplatzt(M,tp+v3(.0,0,.25),rahmen(0,0,0,0));glas_(M,tp+v3(.15,0,-.35),.035,.12,(1.5,1.6,1.6));FO['h_flasche'][:3]=[fx,.85,fz+.2]
for x,z in ((67.4,43.6),(67.6,57.4)):gas(M,x,z)
for x,z,g in ((80.,39.8,90),(84.6,61.6,270)):bogen_(M,x,z,g)
# ---------- Gemeinschaftsgarten ----------
M=teil('garten',28);G_=GARTEN;be=json.load(open('welt_roh/beete.json'))
for i,(x0,x1,z0,z1) in enumerate(be):
    for j in range(2):zc=z0+1.35+j*2.7;xc=(x0+x1)/2;hochbeet(M,xc,boden(xc,zc)-.02,zc,90,b=3.9,t=1.6,art=(i+j*2)%4)
zaun(M,[(G_['x0']-.6,G_['z0']-.6),(G_['x1']+.4,G_['z0']-.6),(G_['x1']+.4,G_['z1']+.4),(G_['x0']-.6,G_['z1']+.4),(G_['x0']-.6,G_['z0']-.6)],boden=boden,luecken=[(-71.8,G_['z1']+.4,2.6)])
licht(gewaechshaus(M,-91.6,boden(-91.6,-10.6),-10.9,270),.8);schuppen(M,-85.4,boden(-85.4,-10.6),-10.4,270);kp=kompost(M,-79.9,boden(-79.9,-11.2),-11.2,180);OA['kompost']=kp.tolist();vogelscheuche(M,-81.4,boden(-81.4,-21.9),-21.9,200)
for x,z in ((-87.5,-21.8),(-75.1,-21.8),(-77.4,-12.4)):gas(M,x,z,.8)
# Morgenwiese: Halme mit Tropfen
tx_,_,tz_=FO['h_tau'][:3];r=M.rng
for i in range(70):
    a,q=r.uniform(0,6.28),r.uniform(0,.75)**.8;x,z=tx_+math.cos(a)*q,tz_+math.sin(a)*q;b0=v3(x,boden(x,z),z);d=v3(math.cos(a),0,math.sin(a))*r.uniform(.1,.35);hh=r.uniform(.28,.52);P=[b0,b0+d*.3+v3(0,hh*.6,0),b0+d*.8+v3(0,hh*.95,0),b0+d*1.25+v3(0,hh*.88,0)];M.rohr(P,[.007,.006,.004,.0015],'wiese',(.75,1.25,.45),n=3)
    if i%2==0:
        for t in (.45,.8,1.):p=P[1]*(1-t)*(1-t)+P[2]*2*t*(1-t)+P[3]*t*t;kugel(M,p+v3(0,.010,0),r.uniform(.009,.017),(1.6,1.8,1.9),n=5,extra=BLANK)
# ---------- Gueterhof ----------
M=teil('hof',29);shedhalle(M,49,75,-44,12,BODEN,4.6,4,ton=(.92,.86,.84),licht=(4,30));M.kasten(rahmen(62,BODEN,-41.6,90),-12,12,-.2,.95,-2.4,1.2,'quader',STEIN,fase=.03,teil=2.)
for x,z,g,r_ in ((47.6,-24.6,20,1.05),(49.9,-26.,75,.95),(52.2,-23.9,110,.7),(76.,-33.,30,1.1)):kabeltrommel(M,x,boden(x,z),z,g,r_,.85 if r_>.8 else .6)
for x,z,g,m_ in ((57.,-33.,8,3),(59.2,-33.4,86,5),(66.4,-30.8,15,2)):[palette(M,x,boden(x,z),z,g+2*i,.145*i) for i in range(m_)]
licht(wandlampe(M,(56.,BODEN+3.6,-43.95),(0,0,1),extra=LAMPE,s=1.4),.9);licht(wandlampe(M,(68.,BODEN+3.6,-43.95),(0,0,1),extra=LAMPE,s=1.4),.9)
# ---------- Baustellenlicht und Feuertonnen (solange der Turm schweigt) ----------
def bake(M,x,z,g):
    f=rahmen(x,boden(x,z),z,g)
    for s in (-.9,.9):M.kasten(f,s-.05,s+.05,0,1.05,-.03,.03,'lack',(.6,.6,.62));M.kasten(f,s-.07,s+.07,0,.07,-.34,.34,'lack',(.12,.12,.13),fase=.01)
    M.kasten(f,-1.1,1.1,.72,.98,.0,.03,'lack',WEISS_,fase=.004)
    for i in range(5):u=-1.0+i*.44;M.flaeche(f,Polygon([(u,.72),(u+.20,.72),(u+.34,.98),(u+.14,.98)]),'lack',(1.35,.10,.08),raster=9,w=.032);M.flaeche(F(f.o,-f.u,f.v),Polygon([(u,.72),(u+.20,.72),(u+.34,.98),(u+.14,.98)]),'lack',(1.35,.10,.08),raster=9,w=.002)
    M.dreh(f.p(.9,1.05,0),[(.05,0),(.05,.04),(.075,.05),(.08,.14),(.05,.19),(0,.20)],10,'putz',(2.,.75,.08),extra=LAMPE)
M=teil('vor_k5',43)
for a in (20,65,110,155,205,250,290,335):x,z=tx+5.9*math.cos(math.radians(a)),tz+5.9*math.sin(math.radians(a));bake(M,x,z,180-a)
SL=[(8.6,-5.4),(-7.9,7.2)];GE=(10.6,-6.6)
for x,z in SL:M.rohr([(x,BODEN+.03,z),((x+GE[0])/2+.8,BODEN+.02,(z+GE[1])/2-.6),(GE[0],BODEN+.08,GE[1])],.014,'putz',(.05,.05,.055),n=4)
for x,z in SL:d=ein(v3(tx-x,0,tz-z));licht(v3(x,BODEN+1.62,z)+d*.25,3.6,0,'k5')
FT=[(-19.2,-2.6),(3.4,-10.2)];M=teil('vor_k3',44);r=M.rng
for x,z in FT:
    o_=v3(x,boden(x,z)+.62,z);feuer(o_,.24,.92,'-k3');feuer(o_+v3(.09,0,.07),.17,.62,'-k3')
    for i in range(10):a,q=r.uniform(0,6.28),r.uniform(0,.2);kugel(M,o_+v3(math.cos(a)*q,0,math.sin(a)*q),r.uniform(.04,.06),(1.9,.5,.1),extra=FEUER,n=5)
# ---------- Lichterketten vom Turm zu den Haeusern (ab Kapitel 4) ----------
M=teil('nach_k4',45);BUNT=((2.,1.35,.45),(2.,.45,.25),(.35,1.6,.55),(.35,.9,2.),(1.9,.6,1.6))
for i,e in enumerate(((-16.,BODEN+7.4,-19.7),(1.4,BODEN+7.8,-19.7),(20.,BODEN+7.8,-19.7),(24.8,BODEN+7.0,-8.),(24.8,BODEN+7.0,9.4),(12.,BODEN+7.0,21.8),(-10.,BODEN+7.0,21.8),(-21.,BODEN+7.0,21.8),(-30.8,BODEN+4.9,6.8),(-24.4,BODEN+7.0,-19.6))):
    d=ein(v3(e[0]-tx,0,e[2]-tz));lichterkette(M,v3(tx,BODEN+11.2,tz)+d*2.6,e,1.0,.85,BUNT[:1] if i%2 else BUNT,r=.062)
for a,b_ in (((-46.9,BODEN+5.2,-6.),(-32.2,BODEN+4.4,-4.)),((-46.9,BODEN+5.0,8.),(-32.2,BODEN+4.4,6.)),((0.,py+4.0,49.9),(0.,BODEN+4.6,34.2)),((3.,py+4.0,51.),(15.,py+4.2,45.)),((-3.,py+4.0,51.),(-13.,py+4.0,45.))):lichterkette(M,a,b_,.55,.7,BUNT,r=.055)
# ---------- Gescannte Gegenstaende ----------
_c={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
S={}
def setz(teil_,n,x,y_,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),mitte=None,hell=None): # dreh um y (Grad), ax/az = Kippung um x/z vor dem Drehen; hell: leuchtet selbst (Lampenlicht fest)
    F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
    if n[:4]=='fass' or n in('tonne','fussball','strahler','strahler_glas'):P-=np.array([MITTE.setdefault(n if n!='strahler_glas' else 'strahler',((P[:,0].min()+P[:,0].max())/2,0,(P[:,2].min()+P[:,2].max())/2))])
    if mitte is not None:P-=np.array(mitte)
    def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
    for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
        if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
    P=P*np.asarray(s,float)+np.array([x,y_,z]);q=S.setdefault(teil_,dict(P=[],N=[],UV=[],T=[],L=[],I=[],X=[],n=0));q['P'].append(P);q['N'].append(N);q['UV'].append(F_[:,6:8]);q['T'].append(np.broadcast_to(np.asarray(ton,float),(len(P),3)));q['L'].append(np.full(len(P),ebene(n)));q['X'].append(np.full(len(P),0 if hell is None else 2));q['I'].append(I+q['n']);q['n']+=len(P)
MITTE={};rs=np.random.default_rng(77)
def stell(n,x,z,g=90.,s=1.,hh=0.,teil_='m',**k):setz(teil_,n,x,boden(x,z)+hh,z,g-90.,s,**k)          # Vorderseite schaut nach g
def bank(x,z,g,teil_='m',hh=0.):[stell(n,x,z,g,1.,hh,teil_,mitte=(-1.16,0,0)) for n in ('bank_holz','bank_fuss','bank_lehne')];w=-math.cos(math.radians(g)),math.sin(math.radians(g));an.SITZE.append(R3((x-w[0]*.3,boden(x,z)+.86,z-w[1]*.3)))
def sitz(x,z,g,teil_='m'):[stell(n,x,z,g,1.,0,teil_) for n in ('tisch','stuhl')]
def kuebel(x,z,g,teil_='m',s=1.):
    stell('pflanzkasten',x,z,g,s,0,teil_);f=rahmen(x,boden(x,z)+.33*s,z,g);M=T['markt'];r=M.rng;fa=((1.6,.22,.20),(1.7,1.15,.20),(.95,.35,1.3),(1.7,1.6,1.5))[int(r.integers(4))]
    for i in range(13):
        p=f.p(r.uniform(-.38,.38)*s,0,r.uniform(-.12,.12)*s);hh=r.uniform(.10,.24);salat(M,p,.12,(.30,.62,.18),n=5,h=.9)
        if i%4!=3:e=p+v3(r.uniform(-.04,.04),hh,r.uniform(-.04,.04));M.rohr([p,e],.004,'wiese',(.7,1.0,.45),n=3);M.dreh(e,[(.0,-.015),(.032,-.004),(.040,.018),(0,.020)],6,'putz',A_(*fa)*r.uniform(.85,1.1),glatt=False)
for a in (35,120,215,245,290):bank(tx+11*math.cos(math.radians(a)),tz+11*math.sin(math.radians(a)),-a)
for x,z,g in ((-30.6,-20.,180),(-30.6,-36.5,180),(-30.7,11.5,180),(10.6,46.2,300),(-10.,60.4,40),(6.6,63.8,320),(-7.4,45.8,230),(-19.6,62.6,20),(-43.2,51.8,0),(1.7,77.4,90),(37.3,57.,90),(66.4,10.5,270)):bank(x,z,g,'p' if z>30 else 'm')
bank(-30.6,61.2,270,'p') if 0 else None
for x,z,g in ((-18.6,14.6,20),(-20.4,17.6,250),(-17.2,18.2,120),(-14.2,17.2,40),(-45.2,42.6,10),(-45.4,29.0,190) ):sitz(x,z,g)
for x,z,g in ((-24.6,-18.6,90),(-7.8,-18.4,90),(4.4,-17.0,90),(17.6,-17.0,90),(22.6,16.0,0),(-23.4,20.6,270),(-8.6,20.8,270),(20.,20.9,270),(-45.9,-6.2,180),(-46.2,-19.3 +2.6,180),(43.8,6.9,270),(56.,6.9,270),(44.8,-5.1,90),(61.6,-5.1,90),(-46.3,44.6,180)):kuebel(x,z,g)
for n,x,z,g in (('hydrant',21.8,-5.2,0),('hydrant',-39.4 -1.7,-25.2,0),('hydrant',58.8,-5.0,90),('kasten1',24.4,-19.4,0),('kasten2',-46.3,7.0 -.6,180),('kasten2',42.5,-9.4,0),('kasten1',65.3,-6.4,90),('kasten2',44.6,-27.5,0),('tonne',-21.9,18.8,200),('tonne',14.2,-16.2,90),('tonne',-46.2,-33.0 +1.3,180),('tonne',70.6,10.4,200),('tonne',35.,49.4,30),('tonne',-31.,20.4,90),('tonne',3.6,76.6,90)):stell(n,x,z,g,teil_='p' if z>30 else 'm')
stell('katzenstatue',-46.35,-21.6 +.9,150,1.3,0);stell('auto',90.4,21.4,268,teil_='o',ton=(1.1,1.12,1.2));stell('werkzeugwagen',82.7,16.2,20,teil_='o');stell('gasflasche',83.3,14.9,0,teil_='o');stell('fass_blau',78.0,18.6,0,teil_='o')
# Kueche, Baeckerei, Schmiede, Eisdiele
kp=lambda u,v,w_:kr.p(u,v,w_)
for s_ in (-1,1):p=kp(KW/2+s_*.30,.10,.36);setz('w','herd',p[0],p[1],p[2],90.,1.06)
p=kst.p(-.62,.90,.20);setz('w','erdbeertorte',*p,100.);p=kst.p(-.18,.90,.14);setz('w','kuchen',*p,40.);[setz('w','croissant',*kst.p(.12+.13*(i%3),.90+.045*(i//3),.40-.14*(i%3%2)),rs.uniform(0,360)) for i in range(5)]
p=kst.p(.98,.90,.05);setz('w','kiste_gelb',p[0],p[1]-.9,p[2]-.9,20.)
p=tf.p(.0,.80,-.25);[setz('w','apfel',*(p+v3(rs.uniform(-.12,.12),0,rs.uniform(-.12,.12))),rs.uniform(0,360)) for i in range(4)];p=kp(.75,.95,.35);setz('w','kuchen',*p,10.)
f=rahmen(HAUS['schmiede']['cx']-1.2,BODEN+.03,HAUS['schmiede']['cz'],180);stell('fass1',-46.2,8.6,20,1.,teil_='w',ton=(1.1,.95,.85));stell('kiste1',-46.3,22.6 -1.9,85,1.,teil_='w');p=esse+v3(4.0,0,-3.2);setz('w','schraubstock',Bs.p(12.9,.0,-4.6)[0],BODEN+1.02,Bs.p(12.9,0,-4.6)[2],0.)
stell('milch','','') if 0 else None;stell('kiste_gelb',-46.5,31.9 -1.4,180,1.,teil_='w')
# Hof hinter der Baeckerei, Gueterhof, Garten, Park, Testfeld
for n,x,z,g,hh in (('kiste1',-55.,-34.2,10,0),('kiste1',-54.9,-34.1,14,.33),('kiste2',-56.6,-35.0,80,0),('fass1',-60.6,-28.,0,0),('fass1',-61.5,-28.4,40,0),('sackkarre',-59.8,-31.6,220,0),('karton',-52.6,-34.3,30,0),('karton',-52.2,-34.0,80,0),('karton',-52.5,-34.2,55,.33)):stell(n,x,z,g,1.,hh,'w')
for n,x,z,g,hh in (('kiste1',57.2,-33.1,10,.44),('kiste1',56.8,-32.8,14,.77),('kiste2',59.2,-33.4,80,.73),('fass_rot',70.6,-27.6,0,0),('fass_rot',71.3,-27.2,80,0),('fass_rot',70.9,-26.9,130,0),('fass_blau',72.4,-28.4,0,0),('sackkarre',64.8,-31.,200,0),('kiste2',66.4,-30.8,10,.29),('karton',55.,-41.0,20,.95),('karton',55.6,-41.2,60,.95),('kiste1',60.,-41.2,0,.95),('kiste2',69.,-41.1,90,.95),('generator',63.,-27.,120,0)):stell(n,x,z,g,1.,hh,'o')
for n,x,z,g,s_ in (('erdsack',-84.,-12.9,200,.8),('giesskanne',-86.9,-13.4,60,1.),('giesskanne',-78.2,-22.,140,1.),('zwerg',-75.2,-8.9,110,1.),('zwerg',-94.6,-13.6,220,.9),('fass_blau',-88.4,-9.2,0,1.),('kiste_gelb',-82.3,-13.2,30,1.),('kiste_gelb',-75.6,-14.4,100,1.),('sackkarre',-83.0,-9.4,210,1.)):stell(n,x,z,g,s_,0,'w')
for x,z,g in ((36.2,50.2,60),(35.0,55.0,100),(61.,47.4,0)):[stell(n,x,z,g,.86,0,'p' if x<50 else 'o') for n in ('picknick_u','picknick_o')]
f=rahmen(*[10.6,boden(10.6,46.2),46.2],300);p=f.p(-.45,.46,.05);setz('p','kiste_gelb',*p,20.,.62);r=rs
for i in range(9):q=p+v3(r.uniform(-.09,.09),.05+.05*(i//5),r.uniform(-.06,.06));setz('p','apfel',*q,r.uniform(0,360),1.,r.uniform(-60,60),ton=(.42,.30,.16) if i%3 else (.62,.42,.2))
for u,w_ in ((.05,.12),(.18,-.05)):setz('p','apfel',*f.p(u,.46,w_),60*u,ton=(.40,.27,.14))
FO['h_obst'][:3]=[float(p[0]),.6,float(p[2])]
stell('fussball',3.2,88.4,0,teil_='p',mitte=None);stell('erstehilfe',-7.4 +1.4,77.3,270,teil_='p',hh=.0);stell('fass_rot',87.6,62.6,0,teil_='o');stell('fass_rot',88.3,62.9,0,teil_='o');stell('kiste1',70.6,54.6 -.5,0,teil_='o');stell('kiste1',72.6,48.4,80,teil_='o');stell('kiste2',74.4,63.2,20,teil_='o')
for x,z in SL:g=math.degrees(math.atan2(tz-z,-(tx-x)));stell('strahler',x,z,g,teil_='vor_k5s');stell('strahler_glas',x,z,g,teil_='vor_k5s',hell=1)
stell('generator',GE[0],GE[1],140,teil_='vor_k5s');[stell('feuertonne',x,z,0,teil_='vor_k3s') for x,z in FT];stell('werkzeugwagen',11.9,-5.0,200,teil_='vor_k5s')
for i,(x,z,g) in orte.TRUHEN.items():truhe(teil(f'vor_t{i}',90+i),x,boden(x,z),z,g);truhe(teil(f'nach_t{i}',90+i),x,boden(x,z),z,g,True)
M=teil('zug',50);zug(M,(0,0,0))
# ---------- Alles zusammen ----------
FREI=('zug',);wechsel=lambda k:k.replace('s:','').rstrip('s') if 'vor_' in k or 'nach_' in k else '';D={k:m.daten() for k,m in T.items()}
for k,q in S.items():D['s:'+k]={a:(np.concatenate(q[a]).astype(np.float32) if a in 'P N UV T'.split() else np.concatenate(q[a])) for a in ('P','N','UV','T','L','X','I')}
n3={k:len(np.asarray(d['I']).reshape(-1,3)) for k,d in D.items()};print('gebaut',round(time.time()-t0,1),'s; Dreiecke',sum(n3.values()),n3,'Lampen',len(LAMPEN))
def bodennetz():
    s=h[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel();I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I
FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k)]+[bodennetz()]
def rechne(a):
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];return k,*pk.himmelsicht(s,P,N,K=10 if SCHNELL else 40),*[pk.lampenlicht(s,P,N,[l for l in LAMPEN if l[4]==g_],reich=r_) for g_,r_ in ((0,15.),(1,22.))]
rechne.s={}
if __name__=='__main__':
    auf=[]
    for k,d in D.items():
        if k in FREI or k=='kraftwerk':continue
        P=pk.innen(d['P'],d['I']);n=len(P)
        for a in range(0,n,9000):auf.append(((k,a),P[a:a+9000],d['N'][a:a+9000]))
    g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);Hh=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_LINEAR);nah=np.zeros((1024,1024),np.uint8)     # Boden: 0,25-m-Raster in der Naehe von Bauten
    for k,d in D.items():
        if k not in FREI and not wechsel(k) and k!='kraftwerk':p=d['P'];nah[np.clip(((p[:,2]+128)*4).astype(int),0,1023),np.clip(((p[:,0]+128)*4).astype(int),0,1023)]=1
    nah=cv2.dilate(nah,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45)))>0
    for l in LAMPEN:nah|=(X-l[0])**2+(Z-l[2])**2<(196 if l[4]==0 else 420)
    nah&=Hh>WASSER-.6;zi,xi=np.where(nah);gx,gz=np.gradient(Hh,.25)[::-1];bn=np.stack([-gx[zi,xi],np.ones(len(zi)),-gz[zi,xi]],1);bn/=np.linalg.norm(bn,axis=1,keepdims=True);bp=np.stack([X[zi,xi],Hh[zi,xi]+.03,Z[zi,xi]],1)
    for a in range(0,len(bp),20000):auf.append((('boden',a),bp[a:a+20000],bn[a:a+20000]))
    with Pool(4) as p:erg={q[0]:q[1:] for q in p.imap_unordered(rechne,auf,chunksize=1)}
    ao=np.ones(len(bp),np.float32);la=np.zeros((2,len(bp)),np.float32)
    for (k,a),(x,g_,e,e1) in erg.items():
        if k=='boden':ao[a:a+len(x)]=x;la[0,a:a+len(x)]=e;la[1,a:a+len(x)]=e1
        else:
            d=D[k];m=len(d['P'])
            for q,v,s_ in (('A',x,1),('E',e,0),('Z',e1,0),('G',g_,1)):d.setdefault(q,np.full(m,s_,np.float32))[a:a+len(x)]=v
    for k,d in D.items():
        if 'G' in d:d['A']=pk.fuellen(d['I'],d['A'],d.pop('G'));d['Z']=np.sqrt(np.clip(d['Z'],0,1))
        if k[:2]=='s:':m=np.asarray(d['X'])==2;d.setdefault('E',np.zeros(len(m),np.float32))[m]=1.;d['X']=np.zeros(len(m))
    sA=np.ones((1024,1024),np.float32);sL=np.zeros((2,1024,1024),np.float32);sA[zi,xi]=ao;sL[:,zi,xi]=la;sA=cv2.GaussianBlur(sA,(3,3),.7)
    np.savez_compressed('welt_roh/bodenlicht.npz',sA=sA,sL=sL);pk.bodenbild()
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[R3(q) for q in an.SITZE],lampen=[R3(l[:5])+l[5:] for l in LAMPEN],**INFO),open('fertig/stadt.json','w'))
    json.dump(dict(leute=orte.LEUTE,foto={k:R3(v) for k,v in FO.items()},alltag={k:R3(v) for k,v in OA.items()},truhen=orte.TRUHEN,schilder=orte.SCHILDER,tueren=orte.TUEREN,start=orte.START,gras=[[*q,a] for q,a in zip(HOHES_GRAS,'v,')]),open('fertig/orte.json','w'))
    print('fertig',round(time.time()-t0,1),'s; Boden',len(bp),'AO',round(float(ao.min()),2),round(float(ao.mean()),2),'Licht max',la.max(1).round(2))
