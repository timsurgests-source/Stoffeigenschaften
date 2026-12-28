# Ganze Stadt aus dem Lageplan (plan.py): Haeuser, Wahrzeichen, Mauern, Laternen, Kleinkram -> welt_roh/stadt|scan, fertig/stadt.json
# Aufruf im Arbeitsordner. SCHNELL=1 laesst die eingerechneten Schatten weg (nur zum Ansehen)
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from netz import *;from plan import *;import haeuser as hs,anlagen as an,ausbau as au,orte as ot,packen as pk
from wahrzeichen import *
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy');SCHNELL=bool(os.environ.get('SCHNELL'));HB=json.load(open('welt_roh/hausboden.json'))
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
T={};LAMPEN=[];INFO={};H_={q['n']:q for q in HAEUSER};ru=lambda p:[round(float(v),3) for v in p]
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);return T[n]
def lampe(M,*a,st=1.,**k):p=an.laterne(M,*a,**k);LAMPEN.append([*p,st]);return p
def front(n):q=H_[n];a=math.radians(q['g']);u=v3(math.sin(a),0,math.cos(a));return F(v3(q['fx'],HB[n],q['fz'])-u*q['b']/2,u,UP),q['b'],q['t']
def wandlampe(M,f,u,v=2.75,st=.7):return lampe(M,*f.p(u,v,.02),arm=tuple(f.w),st=st)
def mast(M,*orte,st=1.):[lampe(M,x,boden(x,z),z,st=st) for x,z in orte]
def bau(M,n,seed,lampen=(.5,),lv=2.7,kasten=(),**k):       # gewoehnliches Haus nach Lageplan, mit Wandlaternen und Blumenkaesten
    f,b,t=front(n);M.rng=np.random.default_rng(seed);K=hs.haus(M,f,b,t,**k);[wandlampe(M,f,b*u,lv) for u in lampen];C=K['C'];[ot.blumenkasten(M,C,u*b,v,1.05) for u,v in kasten];return f,K
D_BLAU=(.20,.34,.50);D_GRUEN=(.20,.40,.28);D_ROT=(.56,.14,.10);D_BRAUN=(.42,.27,.18);SCHINDEL=(1.02,.95,.90)
# ---------- Markt ----------
M=teil('markt_ost',1);f,b,t=front('brennlabor');brennlabor(M,f,b,t,licht=252);[wandlampe(M,f.ab(0,0,.14),b/2+s*2.05,3.05,1.) for s in (-1,1)];BL=f
f,b,t=front('atomwerk');M.rng=np.random.default_rng(5);atomwerk(M,f,b,t);[wandlampe(M,f.ab(0,0,.14),b/2+s*1.95,2.95,1.) for s in (-1,1)];AW=f
M=teil('markt_west',2);f,K=bau(M,'apotheke',11,(.36,.64),2.95,eg=3.5,og=2.75,ng=2,gi=5.2,first='w',farbe=(1.16,1.07,.88),laden=D_GRUEN,laden_eg=1,frei=(0,1,1),licht=252,tuer_ton=D_GRUEN,schlote=2);apotheke(M,f,K,H_['apotheke']['b']);erker(M,K['C'],5.,3.5+2.75+.35,3.2,2.25,.85,(1.16,1.07,.88),K['holz']);schild(M,K['C'].ab(0,0,.02),'APOTHEKE',5.,3.86,4.2,.56,(.05,.20,.12));AP=f
f,K=bau(M,'baeckerei',12,(.30,.70),2.85,((.22,3.62+.55),(.78,3.62+.55)),eg=3.2,og=2.75,gi=4.6,first='u',farbe=(1.18,.95,.62),laden=D_BRAUN,laden_eg=1,frei=(1,0,1),gauben=(2,1),kragen=.34);g=ausleger(M,K['C'],6.3,3.05,1.0);platte(M,g,kreis(0,0,.44).difference(kreis(0,0,.40)),-.02,.02,'eisen',MESS,extra=BLANK);ot.brezel(M,g,.92);schild(M,K['C'].ab(0,0,.02),'B\u00c4CKEREI',3.9,3.55,2.9,.46,(.26,.12,.06));BK=f
M=teil('sued',3);f,K=bau(M,'kerzen',13,(.33,.67),2.85,((.3,3.75),(.7,3.75)),eg=3.2,og=2.75,gi=5.3,first='w',farbe=(1.14,1.05,.90),laden=D_ROT,laden_eg=1,frei=(1,1,0),kragen=.34);g=ausleger(M,K['C'],2.1,3.1,1.0);KH=f
def kerzenschild(q):M.flaeche(q,Box(-.07,-.26,.07,.10),'putz',(1.5,1.38,1.05),raster=9,w=.016);M.flaeche(q,flamme(0,.10,.21),'putz',(1.5,.80,.12),raster=9,w=.018,extra=LEUCHT);M.flaeche(q,Box(-.17,-.31,.17,-.26),'putz',(1.3,.95,.4),raster=9,w=.016)
rundschild(M,g,.42,(.30,.05,.035),kerzenschild);schild(M,K['C'].ab(0,0,.02),'KERZENZIEHEREI',5.,3.60,4.7,.50,(.30,.05,.035))
bau(M,'sued_ost',14,(.62,),2.75,((.3,3.62),),eg=3.1,og=2.65,gi=4.5,first='u',farbe=(1.22,1.16,1.02),laden=D_BLAU,frei=(0,1,1),gauben=(2,0),tuer_u=.45);f,K=bau(M,'sued_west',15,(.32,.68),2.85,eg=3.2,og=2.75,gi=5.4,first='w',farbe=(1.12,.86,.55),laden=D_GRUEN,frei=(1,1,1),lauben=(.16,.84));schild(M,f.ab(0,0,.02),'GASTHAUS',4.7,2.92,0,0) if 0 else None;SW=f
g=ausleger(M,f,1.7,2.95,1.0);platte(M,g,Polygon([(-.40,-.30),(.40,-.30),(.40,.30),(-.40,.30)]).buffer(.05),-.03,.03,'lack',D_BRAUN);beidseits(M,g,lambda q:(schrift(M,q,'ZUR',0,.17,.12,'putz',MESS,w=.03,d=.01,extra=BLANK),schrift(M,q,'GLUT',0,-.03,.17,'putz',MESS,w=.03,d=.01,extra=BLANK),flammenzeichen(M,q,0,-.27,.12,.032)))
M=teil('tor',4);TB=stadttor(M,TOR,boden(0,46.6)-.02);[wandlampe(M,f,TOR['b']/2+s*3.35,3.1,1.) for f in (TB,seiten(TB,TOR['b'],TOR['z1']-TOR['z0'])[2]) for s in (-1,1)]
for p in ([(5.2,46.6),(13.5,46.2),(22.,44.4),(31.,41.6)],[(-5.2,46.6),(-11.,45.4),(-15.8,42.2),(-16.8,36.5)]):
    for a,b in zip(p,p[1:]):stadtmauer(M,a,b,boden(*a),boden(*b))
# ---------- Terrasse mit Feuerwache ----------
M=teil('nord',5);f,b,t=front('feuerwache');feuerwache(M,f,b,t);[wandlampe(M,f,u,3.4,.9) for u in (6.05,10.5,15.5,19.95)];FW=f;y=HB['feuerwache'];spitze,glocke=schlauchturm(M,TURM['x0'],TURM['x1'],TURM['z1'],y);INFO['turm']=spitze;an.SITZE.append(spitze)
M=teil('terrasse',6);bau(M,'nw1',16,(.34,.66),2.7,((.3,3.6),(.7,3.6)),eg=3.1,og=2.65,gi=4.6,first='u',walm=(.4,.4),farbe=(1.18,1.05,.80),laden=D_GRUEN,gauben=(2,0));bau(M,'no1',17,(.68,),2.7,eg=3.1,og=2.65,gi=5.4,first='w',farbe=(1.20,1.12,.95),laden=D_ROT,lauben=(.12,.88),tuer_u=.45)
M=teil('mauern',7);yT=Y_TERR+.02;treppenlauf(M,TREPPE,Y_MARKT,yT);w=-16.95
stuetzmauer(M,(-19.7,w),(-6.13,w),10.,yT);stuetzmauer(M,(6.13,w),(27.85,w),(10.,10.9),yT);stuetzmauer(M,(27.85,w),(27.85,-25.),(11.,12.5),yT);stuetzmauer(M,(-19.68,-11.6),(-19.68,-17.1),10.,(10.05,yT))
for a,b in (((-19.4,w-.22),(-6.45,w-.22)),((6.45,w-.22),(27.55,w-.22)),((27.55,w-.22),(27.55,-24.6))):balustrade(M,a,b,yT+.05)
stuetzmauer(M,(-20.95,11.3),(-20.95,24.05),8.6,10.02,dick=.95);stuetzmauer(M,(-20.95,23.98),(-5.0,23.98),8.6,10.02,dick=.95);stuetzmauer(M,(-4.95,23.4),(-4.95,33.8),8.55,(9.98,9.48),dick=.6)
balustrade(M,(-20.55,11.7),(-20.55,23.6),10.06);balustrade(M,(-20.55,23.6),(-4.75,23.6),10.06)
for a,b in zip(*(lambda P:(P,P[1:]))([(-4.68,z) for z in (23.6,26.3,28.7,31.1,33.4)])):balustrade(M,a,b,(boden(-4.3,a[1])+boden(-4.3,b[1]))/2+.03,pf=9)
INFO['feuer']=[]
for x,z,yy in ((-5.81,-11.18,Y_MARKT+1.52),(5.81,-11.18,Y_MARKT+1.52),(-6.45,w-.22,yT+1.19),(6.45,w-.22,yT+1.19)):p=feuerkorb(M,x,yy,z,.92);INFO['feuer'].append([*ru(p),.55]);LAMPEN.append([x,yy+.95,z,.85])
# ---------- Marktplatz ----------
M=teil('markt',8);SF=feuerschale(M,*SCHALE,Y_MARKT);INFO['schale']=ru(SF);BRUNNEN=(-9.,12.5);bc,aus=brunnen(M,*BRUNNEN,Y_MARKT);INFO['brunnen']=[*ru(bc),*[ru([*p,*d]) for p,d in aus]]
WF=schauwaage(M,*SCHAUWAAGE,Y_MARKT,0);INFO['schauwaage']=ru(WF.o)
an.marktstand(M,KERZEN[0]+1.3,Y_MARKT,KERZEN[1],270,(.85,.16,.10),ot.kerzenware);INFO['kerzenstand']=[KERZEN[0],Y_MARKT+.88,KERZEN[1]]
an.marktstand(M,-15.9,Y_MARKT,3.8,180,(.95,.62,.16),ot.brotware);INFO['ofen']=ru(ot.maronenofen(M,-3.9,Y_MARKT,19.6,30));LAMPEN.append([-3.8,10.9,19.2,.18]);INFO['stahlwolle']=ru(ot.stahlwolletisch(M,*[STAHLWOLLE[0],Y_MARKT,STAHLWOLLE[1]],150))
an.marktstand(M,13.2,Y_MARKT,-9.0,60,(.20,.40,.50),ot.obstware)
[ot.korb(M,x,Y_MARKT+h,z,g,1.25,v) for x,z,g,h,v in ((12.3,-10.6,20,0,'apfel'),(11.8,-9.8,70,0,'brot'),(13.45,19.85,15,.34,'apfel'),(-16.9,1.6,30,0,'brot'),(-17.5,2.4,80,0,'apfel'),(-3.2,20.6,110,0,'holz'))];litfass(M,-14.6,Y_MARKT,-9.2);litfass(M,4.95,Y_MARKT,21.2)
for x,z,g in ((-12.6,12.5,0),(-9.,16.2,90),(-19.3,14.8,0),(-19.3,19.6,0),(-13.,22.4,270),(-8.,22.4,270),(16.8,17.4,180),(-3.4,11.4,40),(4.6,10.9,130)):an.bank_(M,x,Y_MARKT,z,(g+180)%360 if 0 else g)
# ---------- Oestliche Gassen ----------
M=teil('ost',9);bau(M,'gg1',18,(.70,),2.7,((.3,3.6),(.7,3.6)),eg=3.1,og=2.65,gi=5.0,first='w',farbe=(1.18,.98,.64),laden=D_BLAU,tuer_u=.45);f,b,t=front('gasstelle');GS=f;M.rng=np.random.default_rng(6);gasstelle(M,f,b,t);[wandlampe(M,f,u,2.9,.9) for u in (5.55,7.45)]
bau(M,'gg2',19,(.34,.66),2.7,eg=3.1,og=2.65,gi=4.6,first='u',farbe=(1.20,1.10,.92),laden=D_GRUEN,gauben=(2,1));bau(M,'gg3',20,(.66,),2.7,((.32,3.6),),eg=3.1,og=2.65,gi=4.9,first='w',walm=(.35,.35),farbe=(1.12,.80,.56),laden=D_BRAUN);bau(M,'hg1',21,(.34,.66),2.7,((.3,3.6),(.7,3.6)),eg=3.1,og=2.65,gi=4.5,first='u',unten='ziegel',uton=(1.,.95,.92),farbe=(1.22,1.14,.98),laden=D_ROT,gauben=(1,0))
M=teil('gas',10);gasometer(M,*GASOMETER[:2],GASOMETER[2],boden(*GASOMETER[:2]));rohrleitung(M,[(73.4,13.35,-24.),(70.35,13.35,-24.)],.20,(.95,.60,.10));rohrleitung(M,[(76.8,13.3,-19.4),(75.4,13.3,-18.6),(71.,12.55,-18.6)],.13,(.95,.60,.10));ventilrad(M,F((72.,13.65,-24.),(0,0,-1),UP),0,0,.0,.28);[M.balken((x,boden(x,z)-.3,z),(x,yy,z),.16,.16,layer='eisen',tint=EIS) for x,z,yy in ((72.,-24.,13.3),(75.4,-18.6,13.2),(73.,-18.6,12.8))]
M=teil('uebung',11);f,b,t=front('uebung');U=ot.uebungshaus(M,f,b,t);INFO['uebung']=U;LAMPEN+=[[*U['lampe'],.55],[U['kamin'][0]-.5,U['kamin'][1]+.35,U['kamin'][2],.65],[*f.p(2.6,2.75,-2.6),.8],[*f.p(6.4,2.75,-1.4),.45]];[wandlampe(M,f.ab(0,0,.04),u,2.35,.6) for u in (.1,b-.1)]
# ---------- Am Bach ----------
M=teil('tal',12);f,b,t=front('muehle');M.rng=np.random.default_rng(7);ot.muehle(M,f,b,t);[wandlampe(M,f,u,2.75) for u in (3.3,5.5)];WM=7.56;RAD=(-47.35,WM+2.0,21.2);M.kasten(F((-48.75,0,RAD[2]),(1,0,0),UP),-.45,.35,5.9,RAD[1]-.12,-.45,.45,'basalt',(.9,.9,.93),fase=.03,ohne='v');M.kasten(F((-48.75,0,RAD[2]),(1,0,0),UP),-.5,.4,RAD[1]-.12,RAD[1]+.02,-.5,.5,'quader',TUFF,fase=.03);INFO['muehlrad']=ru(RAD)
bk=bogenbruecke(M,BRUECKE['a'],BRUECKE['b'],BRUECKE['y'],BRUECKE['br'],8.45);[lampe(M,*bk[i],st=.9) for i in (0,3)]
bau(M,'wg1',22,(.70,),2.7,((.3,3.6),(.7,3.6)),eg=3.0,og=2.6,gi=4.8,first='w',oben='planken',giebel='bretter',dachart='schindel',dachton=SCHINDEL,laden=D_ROT,tuer_u=.45)
M=teil('wald',13);bau(M,'bl1',23,(.66,),2.7,eg=3.0,og=2.6,gi=4.6,first='u',oben='planken',giebel='bretter',dachart='schindel',dachton=SCHINDEL,laden=D_GRUEN,gauben=(1,0),tuer_u=.45);S_,N_,R_=seiten(front('bl1')[0],9.,9.);hs.holzstapel(M,F(S_.p(0,0,.10),S_.u,UP),.6,3.4,1.7)
f,b,t=front('wasserwerk');M.rng=np.random.default_rng(8);wasserwerk(M,f,b,t);[wandlampe(M,f,7.3+s*1.45,3.0,.9) for s in (-1,1)];staumauer(M,STAUMAUER,-58.3,22.3);stuetzmauer(M,(-44.2,-69.25),(-28.4,-69.25),(16.6,16.4),(20.75,17.75),layer='basalt');rohrleitung(M,[(-46.6,19.4,-69.),(-46.2,18.6,-67.),(-45.4,16.9,-62.6),(-45.2,16.5,-60.)],.42);[M.kasten(F((x,boden(x,z),z),(1,0,0),UP),-.6,.6,-.5,yy-boden(x,z),-.25,.25,'basalt',fase=.03,ohne='v') for x,z,yy in ((-46.0,-65.8,17.7),(-45.5,-62.9,16.6))]
# ---------- Oberdorf, Huegel ----------
M=teil('oben',14);bau(M,'ob1',24,(.32,.68),2.7,((.3,3.5),(.7,3.5)),eg=3.0,og=2.6,gi=4.4,first='u',farbe=(1.18,1.08,.86),laden=D_BLAU,dachart='schiefer',dachton=(1.,.98,.98),gauben=(2,0));bau(M,'ob2',25,(.66,),2.7,eg=3.0,og=2.6,gi=5.0,first='w',farbe=(1.14,.92,.62),laden=D_GRUEN,lauben=(.1,.9),dachart='schindel',dachton=SCHINDEL,tuer_u=.45)
ot.zaun(M,[(5.,-59.2),(4.6,-56.6),(9.6,-56.2)],boden);ot.zaun(M,[(11.6,-56.2),(16.8,-56.6),(17.2,-59.4)],boden);ot.zaun(M,[(-20.6,-61.),(-20.8,-57.8),(-16.4,-57.4)],boden);ot.zaun(M,[(-14.2,-57.4),(-9.4,-57.8),(-9.,-61.)],boden)
M=teil('huegel',15);WE=ot.wetterstation(M,WETTER['x'],WETTER['z'],WETTER['y']);INFO['wetter']=WE;f=F((WETTER['x'],WETTER['y'],WETTER['z']+2.72),(1,0,0),UP);wandlampe(M,f,.85,2.6)
# ---------- Koehlerei, Grillplatz, Steinbruch ----------
M=teil('koehler',16);q=KOEHLERHAUS;a=math.radians(q['g']);u=v3(math.sin(a),0,math.cos(a));f=F(v3(q['x']+q['t']/2,KOEHLEREI['y'],q['z'])-u*q['b']/2,u,UP);ot.koehlerhuette(M,f,q['b'],q['t']);wandlampe(M,f,3.55,2.25);INFO['meiler']=ru(ot.meiler(M,MEILER[0],KOEHLEREI['y'],MEILER[1]))
yk=KOEHLEREI['y'];ot.kohlehaufen(M,-95.6,yk,-4.6,1.5,.95);ot.kohlehaufen(M,-93.8,yk,-3.4,1.0,.6,7);g=rahmen(-92.4,yk,-20.4,90);hs.holzstapel(M,g,-2.6,2.6,1.6,.9,.10);ot.baumstammbank(M,-86.6,yk,-6.2,130);an.karre(M,-97.4,yk,-7.2,20);[an.sack(M,x,yk,z,g_,ton=(.62,.52,.42)) for x,z,g_ in ((-96.9,-9.3,.3),(-96.3,-9.7,1.2),(-97.0,-10.1,.8))];M.dreh((-86.2,yk,-9.6),[(.34,-.1),(.36,.42),(.0,.43)],11,'rinde',(1.,.9,.8));M.balken((-86.2,yk+.43,-9.6),(-85.7,yk+1.15,-9.4),.035,.05,tint=(1.5,1.2,.9))
p=ot.meiler(M,-84.6,yk,-18.4,2.2,1.8);INFO['meiler2']=ru(p)
M=teil('grill',17);yg=GRILL['y'];x,z=GRILL['x'],GRILL['z'];INFO['grill']=ru(ot.grill(M,x-2.6,yg,z-3.6,90));LAMPEN.append([x-2.6,yg+1.25,z-3.2,.5]);[ot.picknicktisch(M,x+dx,yg,z+dz,g) for dx,dz,g in ((2.6,-2.4,20),(3.4,2.6,-35))];q=np.random.default_rng(5);[M.dreh((x-1.+math.cos(a)*.95,yg-.05,z+2.2+math.sin(a)*.95),[(0,0),(.24,.02),(.27,.14),(.19,.27),(0,.31)],7,'fels',np.array((.8,.8,.84))*q.uniform(.8,1.2),umf=1.6) for a in np.arange(11)*2*math.pi/11];scheite(M,x-1.,yg,z+2.2,.55,9,4);INFO['lager']=[x-1.,yg+.1,z+2.2];LAMPEN.append([x-1.,yg+.7,z+2.2,.7]);[ot.baumstammbank(M,x-1.+math.cos(a)*2.4,yg,z+2.2+math.sin(a)*2.4,90-math.degrees(a)) for a in (.5,2.2,4.0)];g=rahmen(x-5.6,yg,z-1.2,180);hs.holzstapel(M,g,-1.2,1.2,1.1);ot.kohlehaufen(M,x-5.2,yg,z-3.8,.6,.35,3)
M=teil('bruch',18);gb=(X_:=(np.arange(1025)/4-128))[None,:]>87.;gb=np.repeat(gb,1025,0)&(X_[:,None]>-44)&(X_[:,None]<30);n=ot.saeulenwand(M,h,None,None,14.9,17.1,gb,5);n2=ot.saeulenwand(M,h,None,None,19.4,21.5,gb,6,1.05);n3=ot.saeulenwand(M,h,None,None,23.8,25.9,gb,7,1.3);INFO['saeulen']=n+n2+n3
ot.holzkran(M,110.5,boden(110.5,-21.),-21.,150);ot.gleis(M,[(114.,-2.5),(108.,-3.6),(101.,-4.4),(94.,-4.4),(88.5,-4.0)],boden);ot.lore(M,105.6,boden(105.6,-4.0)+.02,-4.0,97);ot.lore(M,107.4,boden(107.4,-3.7)+.02,-3.7,99);q=np.random.default_rng(9)
for i in range(26):a,d=q.uniform(0,6.28),6.5*math.sqrt(q.random());x,z=109.5+math.cos(a)*d,-13.5+math.sin(a)*d*.8;s=q.uniform(.22,.55);M.kasten(F((x,boden(x,z),z),(math.cos(a*3),q.normal(0,.10),math.sin(a*3)),(q.normal(0,.1),1,q.normal(0,.1))),-s,s,-.1,s*q.uniform(.8,1.3),-s*.8,s*.8,'fels',np.array((.85,.85,.9))*q.uniform(.8,1.15),fase=.04,ohne='v')
f=rahmen(96.2,boden(96.2,-9.5),-9.5,180);M.kasten(f,-1.5,1.5,-.2,.1,-1.1,1.1,'planken_grau',ohne='v');[M.balken(f.p(a,0,b_),f.p(a,2.4+.4*(b_<0),b_),.13,.13,tint=(1.,.9,.8)) for a in (-1.4,1.4) for b_ in (-1.,1.)];g=F(f.p(-1.7,2.32,1.3),f.u,ein(UP*.4-f.w*2.6));M.kasten(g,0,3.4,0,2.75,-.03,.03,'schindel',SCHINDEL);[M.balken(f.p(a,.0,0),f.p(a,1.35,0),.05,.05,tint=(1.4,1.2,.9)) for a in (-.9,-.6,-.2)];tisch(M,F(f.p(.5,.1,-.4),f.u,UP),1.3,.6,.8)
tuer_=lambda f,u:[*ru(f.p(u,0,0)),*ru(f.w)[::2]]   # Tuer auf dem Boden: Ort, Richtung nach aussen (x,z)
INFO['tueren']=dict(feuerwache=tuer_(FW,3.6),brennlabor=tuer_(BL,6.5),apotheke=tuer_(AP,5.),wetter=[*ru((WETTER['x'],WETTER['y'],WETTER['z']+2.7)),0,1],gasstelle=tuer_(GS,6.5),atomwerk=tuer_(AW,6.2),wasserwerk=tuer_(front('wasserwerk')[0],7.3),muehle=tuer_(front('muehle')[0],4.4))
# ---------- Laternen, Mauern, Kleinkram ----------
M=teil('laternen',19);mast(M,(-15.8,-10.2),(16.2,-10.2),(-8.6,-10.4),(8.6,-10.4),(-16.6,9.6),(16.6,4.2),(17.4,19.8),(-15.2,22.2),(4.35,13.6),(-4.2,24.6),(-14.5,-18.4),(15.2,-18.4),(-17.6,-34.6),(22.6,-34.),(-6.6,-34.8),st=1.1)
mast(M,(24.4,-11.),(35.6,-11.3),(42.9,-16.9),(54.6,-16.6),(63.6,-11.6),(73.4,-13.9),(36.2,-3.8),(41.4,2.9),(35.9,13.6),(41.2,20.),(35.5,28.),(46.6,24.6),(46.6,39.4),(34.8,41.),(29.,1.4),(28.5,18.4),(-27.,11.3),(-35.,10.8),(-39.6,-7.5),(-44.6,-23.),(-45.4,-36.),(-40.4,-47.6),(-28.,-23.4),(-27.2,25.4),(-27.1,40.),(-6.6,53.2),(6.6,53.2),(22.,53.6),(-19.,51.4),(26.8,-38.),(22.8,-50.6),(8.6,-65.4),(-7.4,-62.8),(76.,-10.6),(57.,-37.),(57.,-54.4),(-80.4,-4.8))
M=teil('klein',20)
[ot.korb(M,x,boden(x,z),z,g,1.25,v) for x,z,g,v in ((-35.8,17.2,20,'brot'),(-25.4,50.3,30,'holz'),(16.4,52.8,20,'apfel'),(46.3,-9.6,40,'kohle'))]
for p in ([(40.6,-18.2),(36.6,-18.),(35.,-20.6)],[(52.,-10.4),(55.2,-10.2)],[(41.6,14.6),(41.6,18.6),(47.,18.8)],[(-33.,8.),(-32.4,4.2)],[(-41.6,4.2),(-42.2,.4)],[(16.,-61.),(18.6,-66.),(15.,-70.2)],[(75.4,-4.6),(84.,-2.4)],[(30.,24.4),(35.4,24.2),(35.8,26.6)]):
    q=[]
    for a,b in zip(p,p[1:]):n=max(1,round(math.dist(a,b)/2.4));q+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    an.mauer(M,[(x,boden(x,z)-.02,z) for x,z in q+[p[-1]]])
ot.zaun(M,[(-47.4,-10.),(-46.6,-1.),(-45.4,3.6)],boden);ot.zaun(M,[(66.4,18.),(66.6,30.),(66.2,44.)],boden,1.1)
for x,z,g in ((-36.8,-20.6,.3),(-37.2,-22.,1.1),(18.7,-7.4,.4),(18.8,-6.5,1.5),(6.4,31.4,.2),(-18.8,8.1,1.)):an.sack(M,x,boden(x,z),z,g)
an.karre(M,17.6,Y_MARKT,2.7,95);an.karre(M,-32.4,boden(-32.4,13.2),13.2,200);an.karre(M,52.4,boden(52.4,-12.6),-12.6,10);ot.kohlehaufen(M,18.2,Y_MARKT,-10.2,1.0,.55,11);ot.kohlehaufen(M,51.6,11.2,-19.8,.9,.5,12)
for n,u0,u1,s in (('kerzen',.8,3.,'S'),('sued_ost',1.2,4.,'R'),('gg2',1.4,4.4,'S'),('wg1',.8,3.6,'N'),('ob1',.8,3.4,'S'),('nw1',5.2,8.6,'N'),('hg1',1.,3.4,'N')):
    f,b,t=front(n);f=dict(zip('SNR',seiten(f,b,t)))[s];M.rng=np.random.default_rng(len(n)+int(u0*10));hs.holzstapel(M,F(f.p(0,0,.10),f.u,UP),u0,u1,1.45)
for x,z,g in ((-14.,-26.,90),(14.,-26.,90),(-9.5,-18.6,270),(9.5,-18.6,270),(-41.4,10.,40),(66.5,-11.4,270),(58.6,-59.,220),(10.8,-54.6,90)):an.bank_(M,x,boden(x,z),z,g)
INFO['loescher']=ru(ot.feuerloescher(M,-8.05,yT-.02,-36.15,90))
au.haltestelle(M,10.6,boden(10.6,53.3),53.3,0);an.bank_(M,13.,boden(13.,53.1),53.1,270);yl=lambda x,z:boden(x,z)
wegweiser(M,-3.6,boden(-3.6,26.),26.,'GLUTHEIM','FEUERWACHE \u00b7 ASCHEFELD',(('BRENNLABOR',20,-5),('ATOM-WERKSTATT',20,12.6),('GASPR\u00dcFSTELLE',64,-19),('WETTERSTATION',64,-72),('STEINBRUCH',100,-5),('APOTHEKE',-20,-6.5),('WASSERWERK',-41.7,-50),('M\u00dcHLE',-36.6,20.6)))
for x,z,g,t in ((3.,-76.,90,'ASCHEFELD'),(83.6,-10.4,14,'STEINBRUCH')):gebietstafel(M,rahmen(x,boden(x,z),z,g),t,('Vorsicht! Hier leben','wilde Stoffmon.'))
# ---------- Fahrzeuge ----------
M=teil('bus',21);bz=BUS['z']+.2;p0,p1=v3(BUS['x']+3.4,boden(BUS['x']+3.4,bz),bz),v3(BUS['x']-3.4,boden(BUS['x']-3.4,bz),bz);f=F(p0,p1-p0,UP);f=F(p0,f.u,np.cross(np.cross(f.u,UP),f.u));au.bus(M,f);[LAMPEN.append([*f.p(6.62,1.0,s*.74).tolist(),.3]) for s in (-1,1)]
M=teil('auto',22);f=F((-5.2,yT-.01,-34.9),(0,0,1),UP);ot.feuerwehrauto(M,f);[LAMPEN.append([*f.p(6.62,1.0,s*.74).tolist(),.3]) for s in (-1,1)]
# ---------- Was sich mit den Kapiteln aendert: vor_k<n> bis zum Abschluss, nach_k<n> danach ----------
def tafel(M,f,u,v,text,ton):q=f.ab(u,v,.03);M.rohr([q.p(-.22,.12,0),q.p(0,.30,0),q.p(.22,.12,0)],.006,'putz',(.74,.60,.40),n=4);M.kasten(q,-.36,.36,-.13,.13,-.01,.015,'lack',ton,fase=.01);schrift(M,q,text,0,0,.085,'putz',(1.6,1.5,1.3),w=.015,d=.004,font='LiberationSans-Bold')
for n,text,ton in (('vor_k2','GESCHLOSSEN',(.45,.07,.05)),('nach_k2','GE\u00d6FFNET',(.08,.34,.16))):M=teil(n,30);tafel(M,AP.ab(0,0,-.24),5.,1.72,text,ton);tafel(M,BL.ab(0,0,-.26),7.25,1.9,text,ton)
for n,an_ in (('vor_k3',False),('nach_k3',True)):glasroehren(teil(n,31),GS,(3.95+.35,4.95,7.95,8.6,9.25-.03),an=an_)
M=teil('vor_k4',32)
def wollen(c):[ot.wolle(M,c+v3(math.cos(a)*r,.13,math.sin(a)*r),.17,k) for k,(a,r) in enumerate(((0,.0),(1.2,.29),(3.2,.30),(5.1,.28)))]
def gluehwolle(c):
    q=np.random.default_rng(4);[ot.kugel(M,c+v3(math.cos(a)*r,.10,math.sin(a)*r),.14,'asche',(.42,.40,.46),n=7,flach=.75) for a,r in ((0,.0),(1.2,.29),(3.2,.30),(5.1,.28))]
    for i in range(16):a,r=q.uniform(0,6.28),.42*math.sqrt(q.random());M.kasten(F(c+v3(math.cos(a)*r,.18,math.sin(a)*r),(math.cos(i),.2,math.sin(i)),UP),-.035,.035,-.02,.02,-.03,.03,'putz',(1.5,.32,.04),extra=LEUCHT,fase=.008)
PO=[]
for x,z in ((-14.6,-9.2),(4.95,21.2)):PO+=[(F(v3(x+math.sin(a)*.615,Y_MARKT+1.35,z+math.cos(a)*.615),v3(math.cos(a),0,-math.sin(a)),UP),0,0) for a in np.arange(4)*math.pi/2+.4]
S_,N_,R_=seiten(TB,TOR['b'],TOR['z1']-TOR['z0']);PO+=[(TB,1.3,1.75),(TB,TOR['b']-1.3,1.75),(R_,1.3,1.75)];PO+=[(seiten(KH,10.,10.)[0],2.5,1.62),(seiten(KH,10.,10.)[0],7.5,1.62),(SW,2.55,1.6),(F((-9.4,10.,w+.12),(1,0,0),UP),0,1.5),(F((9.8,10.,w+.12),(1,0,0),UP),0,1.5),(front('gg1')[0],7.6,1.6)]
for i,(f,u,v) in enumerate(PO):plakat(M,f,u,v,1.0,i)
M=teil('vor_k5',34);f=rahmen(2.8,Y_MARKT,19.,64);M.kasten(f,-.44,.44,.03,.34,-.34,.34,'planken',(.95,.78,.62),fase=.01,ohne='v',teil=.5);[M.kasten(f,s*.40-.05,s*.40+.05,0,.36,-.36,.36,'planken',(.70,.52,.40),fase=.008,ohne='v') for s in (-1,1)];schrift(M,f,'SEIFE',0,.18,.12,'putz',(1.3,1.12,.80),w=.34,d=.003,font='LiberationSans-Bold')   # Dr. Phlogos Seifenkiste
scheite(M,SCHALE[0],Y_MARKT+1.48,SCHALE[1],1.12,17,3)
M=teil('nach_k5',35);scheite(M,SCHALE[0],Y_MARKT+1.48,SCHALE[1],1.12,17,3,kohle=True);q=np.random.default_rng(8)
for i in range(70):a,r=q.uniform(0,6.28),1.45*math.sqrt(q.random());s=q.uniform(.04,.085);M.kasten(F((math.cos(a)*r+SCHALE[0],Y_MARKT+1.44+.17*r,math.sin(a)*r+SCHALE[1]),(math.cos(i),.1,math.sin(i)),UP),-s,s,0,s*1.2,-s,s,'putz',(1.6,.34,.04) if i%3 else (.05,.045,.045),extra=LEUCHT if i%3 else 0,fase=s*.3,ohne='v')
for a,b,d in (((-19.6,15.4,-10.8),(-6.3,15.2,w),1.2),((19.8,16.2,-11.),(6.3,15.2,w),1.2),((4.9,14.8,25.),(-4.2,13.4,24.6),.8),((14.8,14.6,23.7),(17.4,13.3,19.8),.5),((-8.6,13.5,-10.4),(8.6,13.5,-10.4),.7),((-16.6,13.4,9.6),(-15.2,13.4,22.2),.9),((5.,14.,36.),(-4.9,14.,35.),.9)):au.wimpel(M,a,b,d)
# ---------- bewegte Einzelteile (im Ursprung gebaut) ----------
an.rotor(teil('windrad',40));ot.schalenkreuz(teil('becher',41));ot.wetterfahne(teil('wetterfahne',42));muehlrad(teil('muehlrad',43));ot.ballons(teil('ballons',44));ot.truhe(teil('truhe_unten',45));ot.truhe(teil('truhe_deckel',46),'oben');waagbalken(teil('waagbalken',47));waagschale(teil('waagschale',48));M=teil('wolle',49);wollen(v3(0,-1.57,0));M=teil('gluehwolle',50);gluehwolle(v3(0,-1.57,0))
M=teil('brunnenwasser',51);kr=[(math.cos(a)*1.71,math.sin(a)*1.71) for a in np.linspace(0,2*math.pi,28,endpoint=False)];M.add([(0,0,0)]+[(x,0,z) for x,z in kr],(0,1,0),[(0,0)]+kr,sum([[0,(i+1)%28+1,i+1] for i in range(28)],[]),'kiesel',(.40,.47,.47),extra=WASSER)   # Wasserspiegel des Marktbrunnens (Kapitel 5)
FREI=('windrad','becher','wetterfahne','muehlrad','ballons','truhe_unten','truhe_deckel','waagbalken','waagschale','wolle','gluehwolle','brunnenwasser');INFO['ballons']=[ru(GS.p(2.7,1.15,.75)),ru(v3(16.9,Y_MARKT+.9,3.4))]
# ---------- gescannte Modelle (scan_roh/, Texturen in scan_tex.py): S = Teile fuer scan.netz ----------
S={}
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kulisse.py')):
    from kulisse import kulisse,GEFAESSE;kulisse(S,boden,h)
    for a,x,y,z,g,s,t in GEFAESSE:ot.fass(T['klein'],x,y,z,g,s) if a=='fass' else ot.eimer(T['klein'],x,y,z,g,s,(1.5,.16,.09) if t[0]>1.2 else (1.0,.70,.42))
D={k:m.daten() for k,m in T.items()};wechsel=lambda k:next((w for w in k.replace('s:','').split(':') if w[:4] in('vor_','nach')),'')
for k,q in S.items():D['s:'+k]=dict(P=np.concatenate(q['P']).astype(np.float32),N=np.concatenate(q['N']).astype(np.float32),UV=np.concatenate(q['UV']).astype(np.float32),T=np.concatenate(q['T']).astype(np.float32),L=np.concatenate(q['L']),X=np.concatenate(q['X']),Z=np.concatenate(q['Z']),I=np.concatenate(q['I']))
print('gebaut',round(time.time()-t0,1),'s; Dreiecke',{k:len(d['I']) for k,d in D.items()},'gesamt',sum(len(d['I']) for d in D.values()),'Laternen',len(LAMPEN))
def bodennetz():
    s=h[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel();I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I
FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k)]+[bodennetz()]
def rechne(a):                                    # Himmelslicht und Laternenlicht fuer ein Stueck
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];return k,*pk.himmelsicht(s,P,N,K=40),pk.lampenlicht(s,P,N,LAMPEN)
rechne.s={}
if __name__=='__main__':
    schatten=(np.dstack([np.zeros((1024,1024)),np.zeros((1024,1024)),np.ones((1024,1024))])*255).astype(np.uint8)
    if not SCHNELL:
        auf=[]
        for k,d in D.items():
            if k in FREI:continue
            P=pk.innen(d['P'],d['I'],N=d['N']);n=len(P)
            for a in range(0,n,9000):auf.append(((k,a),P[a:a+9000],d['N'][a:a+9000]))
        g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);Hh=cv2.remap(h.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)   # Boden: 0,25-m-Raster in der Naehe von Bauten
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
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[ru(q) for q in an.SITZE],schlote=hs.SCHLOTE,lampen=[ru(l) for l in LAMPEN],**INFO),open('fertig/stadt.json','w'));print('fertig',round(time.time()-t0,1),'s','(ohne Schatten)' if SCHNELL else '')
