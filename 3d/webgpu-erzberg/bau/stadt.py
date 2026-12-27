# Ganze Stadt aus dem Lageplan (plan.py): Haeuser, Zeche, Huette, Erzbahn, Bruecken, Laternen, Kleinkram -> welt_roh/stadt|scan, fertig/stadt.json
# Aufruf im Arbeitsordner. SCHNELL=1 laesst die eingerechneten Schatten weg (nur zum Ansehen)
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kleines import *;from plan import *;from modellofen import modellofen;import haeuser as hs,anlagen as an,ausbau as au,orte as ot,packen as pk
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy');hb=np.load('welt_roh/h_bild.npy');SCHNELL=bool(os.environ.get('SCHNELL'));HB=json.load(open('welt_roh/hausboden.json'))   # h = begehbarer Boden, hb = gezeichneter Boden (ueber dem Stollen liegt der Berg)
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
T={};LAMPEN=[];INFO={'fund':{}};H_={q['n']:q for q in HAEUSER};ru=lambda p:[round(float(v),3) for v in p]
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);return T[n]
def lampe(M,*a,st=1.,**k):p=an.laterne(M,*a,**k);LAMPEN.append([*p,st]);return p
def licht(L,st):LAMPEN.extend([*ru(p),st] for p in L)                 # Lampen, die schon in ihrem Haus haengen
def front(n):q=H_[n];a=math.radians(q['g']);u=v3(math.sin(a),0,math.cos(a));return F(v3(q['fx'],HB[n],q['fz'])-u*q['b']/2,u,UP),q['b'],q['t']
def wandlampe(M,f,u,v=2.75,st=.7):return lampe(M,*f.p(u,v,.02),arm=tuple(f.w),st=st)
def mast(M,*orte,st=1.):[lampe(M,x,boden(x,z),z,st=st) for x,z in orte]
def bau(M,n,seed,lampen=(.5,),lv=2.7,kasten=(),**k):                  # gewoehnliches Haus nach Lageplan, mit Wandlaternen und Blumenkaesten
    f,b,t=front(n);M.rng=np.random.default_rng(seed);K=hs.haus(M,f,b,t,**k);[wandlampe(M,f,b*u,lv) for u in lampen];C=K['C'];[ot.blumenkasten(M,C,u*b,v,1.05) for u,v in kasten];an.SITZE.append(ru(f.p(b/2,K['first']+.3,-t/2)));return f,K
tuer_=lambda f,u,v=0.:[*ru(f.p(u,v,0)),*ru(f.w)[::2]]                 # Tuer auf dem Boden: Ort, Richtung nach aussen (x,z)
TUER=INFO['tueren']={};FUND=INFO['fund']
def imhaus(x,z,r=0.):                                                 # steht der Punkt in einem Haus (r = Abstand)?
    for q in HAEUSER:
        a=math.radians(q['g']);u=(math.sin(a),math.cos(a));w=(-u[1],u[0]);dx,dz=x-q['fx'],z-q['fz'];p,k=dx*u[0]+dz*u[1],dx*w[0]+dz*w[1]
        if abs(p)<q['b']/2+r and -q['t']-r<k<r:return True
    return False
def strecke(p,x,z):                                                   # Abstand zu einem Linienzug (x,z,..)
    d=1e9
    for a,b in zip(p,p[1:]):ax,az,bx,bz=a[0],a[1],b[0],b[1];l=(bx-ax)**2+(bz-az)**2;t=max(0,min(1,((x-ax)*(bx-ax)+(z-az)*(bz-az))/l)) if l>1e-9 else 0;d=min(d,math.hypot(x-ax-(bx-ax)*t,z-az-(bz-az)*t))
    return d
fluss=lambda x,z:min(math.hypot(x-a[0],z-a[1])-a[3] for a in kurve(FLUSS_OBEN,4)+kurve(FLUSS,4))   # Abstand zum Ufer
# Gleis: Meter entlang der Linie BAHN
LAENGE=[0.]
for a,b in zip(BAHN,BAHN[1:]):LAENGE.append(LAENGE[-1]+math.dist(a,b))
meter=lambda x:float(np.interp(x,[p[0] for p in BAHN[-60:]],LAENGE[-60:]))
g0,g1=meter(LUECKE[0]),meter(LUECKE[1]);INFO['bahn']=[ru((x,y,z)) for x,z,y in BAHN];INFO['luecke']=[round(g0,2),round(g1,2)];INFO['stollen']=[ru((x,y,z)) for x,z,y in stollenlinie()]
# ---------- Norden: Zechenhaus, Foerderturm mit Schachthalle, Maschinenhaus ----------
M=teil('markt_nord',1);f,b,t=front('zechenhaus');ZH=zechenhaus(M,f,b,t);[wandlampe(M,f,u,3.15,1.) for u in (4.85,15.15)];[wandlampe(M,ZH['C'],u,2.95,1.) for u in (.62,5.18)];INFO['uhr']=ru(ZH['uhr'].o);INFO['glocke']=ru(ZH['glocke']);an.SITZE.append(ru(ZH['first']));TUER['zechenhaus']=tuer_(ZH['C'],2.9)
M=teil('foerder',2);f,b,t=front('foerderhaus');w=maschinenhaus(M,f,b,t);INFO['trommel']=[round(float(w[0]),2),round(float(w[1]),2),TURM[1]];q=foerderturm(M,TURM,Y_MARKT,INFO['trommel']);INFO['scheiben']=q['scheiben'];INFO['turm']=q['spitze'];INFO['fahne']=q['fahne'];an.SITZE+=[q['spitze'],[TURM[0]+1.2,Y_MARKT+32.9,TURM[1]-1.8],[TURM[0]-2.3,Y_MARKT+24.2,TURM[1]+3.]]
f,b,t=front('schacht');SH=f;licht(schachthalle(M,f,b,t),.7);wandlampe(M,front('foerderhaus')[0],1.0,3.1,.8)
# ---------- Osten: Huettenlabor ----------
M=teil('markt_ost',3);f,b,t=front('huettenlabor');HL=f;huettenlabor(M,f,b,t);[wandlampe(M,f.ab(0,0,.13),u,3.1,1.) for u in (6.58,11.42)];TUER['huettenlabor']=tuer_(f,9.);an.SITZE.append(ru(f.p(9.,11.6,-1.)))
# ---------- Westen: Probierstube, Goldschmiede, Schmuckladen ----------
M=teil('markt_west',4);f,b,t=front('probierstube');M.rng=np.random.default_rng(11);PS=f;K,PA,PD=probierstube(M,f,b,t);[wandlampe(M,f,u,2.75,.8) for u in (.66,11.34)];[ot.blumenkasten(M,K['C'],u,4.42,1.05) for u in (1.2,10.8)];TUER['probierstube']=tuer_(f,6.);licht([PA.p(0,1.7,.2),PD.p(0,1.7,.2)],.28)
f,b,t=front('goldschmiede');M.rng=np.random.default_rng(12);GS=f;K,sp=goldschmiede(M,f,b,t);[wandlampe(M,f,u,2.75,.8) for u in (.72,10.88)];INFO['hahn']=ru(sp);TUER['goldschmiede']=tuer_(f,5.8)
f,b,t=front('schmuckladen');M.rng=np.random.default_rng(13);q=schmuckladen(M,f,b,t);[wandlampe(M,f,u,2.75,.7) for u in (.36,9.64)];FUND.update({k:ru(q[k]) for k in ('gold','silber','kupfer')});licht(q['lampen'],.62)
# ---------- Sueden: Modell-Werkstatt, Gasthaus mit Tischen ----------
M=teil('sued',5);f,b,t=front('modellwerk');M.rng=np.random.default_rng(14);K=modellwerk(M,f,b,t);[wandlampe(M,f,u,2.9,.8) for u in (4.4,10.06)];TUER['modellwerk']=tuer_(f,.155*b)
f,b,t=front('s1');M.rng=np.random.default_rng(15);K=gasthaus(M,f,b,t);[wandlampe(M,f,u,2.7,.7) for u in (2.4,9.6)];[ot.blumenkasten(M,K['C'],u,4.12,1.05) for u in (2.4,9.6)] if 0 else None
for x,z,g in ((-14.2,18.6,6),(-9.0,18.9,-5)):ot.picknicktisch(M,x,Y_MARKT,z,g+90)
# ---------- Museum ----------
M=teil('museum',6);f,b,t=front('museum');P,sp=museum(M,f,b,t);an.SITZE.append(ru(sp));TUER['museum']=tuer_(f,12.,1.09);[wandlampe(M,f.ab(0,1.05,0),u,2.75,.9) for u in (10.55,13.45)]
seilrad_denkmal(M,-27.6,boden(-27.6,35.2),35.2,115);[(erzgleis(M,[(x-1.6,z,boden(x,z)-.06),(x+1.6,z,boden(x,z)-.06)]),ot.lore(M,x,boden(x,z)+.09,z,97)) for x,z in ((-27.4,45.4),)]
# ---------- Huette: Hochofen, Winderhitzer, Giesshalle, Schraegaufzug, Erzbunker ----------
y=Y_HOF;M=teil('ofen',7);O=hochofen(M,*OFEN,y);O['mitte']=(OFEN[0],y,OFEN[1]);INFO.update(abstich=ru(O['abstich']),gicht=ru(O['gicht']),gas=ru(O['gas']));an.SITZE.append(ru(O['oben']))
M=teil('winderhitzer',8);W=[winderhitzer(M,x,z,y,bu=.03*(i%3)) for i,(a,x,z,_,_) in enumerate(HUETTE) if a=='winderhitzer'];k=HUETTE[-1];leitungen(M,O,staubsack(M,98.,-12.5,y),W,(k[1]-.6,y,k[2]),y);rundschlot(M,(k[1],y,k[2]),k[4],k[3]-.1,1.35)
M=teil('giesshalle',9);f,b,t=front('hochofen');GH=f;q=giesshalle(M,f,b,t,abst=O['abstich']);INFO['rinne']=q['rinne'];INFO['formen']=q['formen'];licht(q['lampen'],1.);TUER['hochofen']=tuer_(f,10.);[wandlampe(M,f.ab(0,0,.1),u,3.4,1.) for u in (3.6,16.4)];absperrung(M,[(65.1,-13.2),(65.1,-10.2),(65.1,-7.2),(65.1,-.8),(65.1,2.2),(65.1,5.2)],lambda x,z:Y_HOF+.03);tafel_frei(M,64.8,Y_HOF,-8.4,0,('HEISS!','ABSTAND HALTEN'),1.2)
M=teil('aufzug',10);a,b=(87.5,11.2,-31.4),(87.5,41.,-7.4);schraegaufzug(M,a,b,y);INFO['kuebel']=[ru(a),ru(b)]
M=teil('bunker',11);f,b,t=front('bunker');licht(erzbunker(M,f,b,t),.9);[wandlampe(M,f,u,3.0,.8) for u in (.9,13.1)];stossluecke(M,88.35,12.6,-38.,1)
M=teil('hof',12)                                                       # Huettenhof: Erz, Koks und Kalk auf Vorrat
for i,(x,z,r,hh,ton,ex,text) in enumerate(((73.6,15.6,3.3,1.9,(.86,.58,.52),ERZ,'EISENERZ'),(82.,16.4,3.2,2.1,(.30,.29,.31),0,'KOKS'),(90.6,17.4,2.9,1.6,(1.55,1.65,1.62),0,'KALKSTEIN'))):
    haufen(M,x,boden(x,z),z,r,hh,'halde' if i!=1 else 'halde',ton,i+3,extra=ex);tafel_frei(M,x,boden(x,z-r-.7),z-r-.7,270,(text,),1.5,(.80,.80,.78),1.15);q=np.random.default_rng(i)
    for k in range(18):a,d=q.uniform(0,6.28),r*q.uniform(.85,1.25);s=q.uniform(.07,.17);u_,v_=x+math.cos(a)*d,z+math.sin(a)*d;imhaus(u_,v_,.3) or M.kasten(F((u_,boden(u_,v_),v_),(math.cos(k),.2,math.sin(k)),(.1,1,.2)),-s,s,-s*.4,s*.9,-s*.8,s*.8,'fels',np.array(ton)*q.uniform(.9,1.4),fase=.02)
# ---------- Bruecken und Gleis ----------
M=teil('bruecken',13);q=BRUECKEN['oben'];[lampe(M,*p,h=.5,st=.9) for p in fachwerkbruecke(M,q['a'],q['b'],q['y'],q['br'],8.5)];q=BRUECKEN['unten'];[lampe(M,*p,h=.5,st=.9) for p in rostbruecke(M,q['a'],q['b'],q['y'],q['br'],6.8)];a,b=q['a'],q['b'];l=math.dist(a,b);FUND['bruecke']=ru((sum((a[0],b[0]))/2-(a[1]-b[1])/l*2.9,q['y']+.9,sum((a[1],b[1]))/2-(b[0]-a[0])/l*2.9))
M=teil('gleis',14);erzgleis(M,BAHN,bis=g0);erzgleis(M,BAHN,von=g1);uebergang(M,-20.,-38.,12.6);uebergang(M,54.4,-38.,12.6);an.SITZE+=[ru(p) for p in telegraf(M,[(-34.,-46.2),(-13.,-41.2),(8.,-41.2),(31.,-41.4),(53.,-42.4),(67.,-39.4)] if 0 else [(-31.6,-37.4),(-12.,-41.),(9.,-41.),(33.,-41.),(56.8,-41.4)],boden)]
FUND['thermit']=schweissplatz(M,31.4,boden(31.4,-36.35),-36.35);absperrung(M,[(28.6,-35.6),(31.4,-35.4),(34.2,-35.6)],boden);tafel_frei(M,28.2,boden(28.2,-36.2),-36.2,90,('ABSTAND HALTEN','\u00dcBER 2000 \u00b0C'),1.35)
# ---------- Hammerwerk, Werkfeuerwehr, Wertstoffhof, Schrottplatz ----------
M=teil('hammerwerk',15);f,b,t=front('hammerwerk');HW=hammerwerk(M,f,b,t);INFO['hammer']={k:ru(v) for k,v in HW.items() if k!='lampen'};licht(HW['lampen'],.9);[wandlampe(M,f,u,3.0,.8) for u in (.6,11.4)];INFO['muehlrad']=[RAD[0],9.3,RAD[1]]
M=teil('feuerwehr',16);f,b,t=front('feuerwehr');M.rng=np.random.default_rng(16);licht([werkfeuerwehr(M,f,b,t)],.8);ot.feuerwehrauto(M,F(f.p(2.75,.02,-7.6),f.w,UP));[wandlampe(M,f,u,3.3,.9) for u in (5.,9.7)];sandkasten(M,58.6,boden(58.6,30.2),30.2,0)
M=teil('wertstoffhof',17);f,b,t=front('wertstoffhof');licht(wertstoffhof(M,f,b,t),.9);TUER['wertstoffhof']=tuer_(f,11.5);yw=HB['wertstoffhof']
mulde(M,68.7,boden(68.7,59.6),59.6,270,4.2,2.2,1.5,(.10,.28,.42),'ALUMINIUM','dosen');mulde(M,68.7,boden(68.7,64.2),64.2,0,4.2,2.2,1.5,(.42,.16,.07),'KUPFER','kupfer',2);mulde(M,68.7,boden(68.7,69.4),69.4,0,4.2,2.2,1.5,(.12,.13,.14),'EISEN & STAHL','schrott',3);mulde(M,91.6,boden(91.6,60.4),60.4,180,3.4,2.1,1.4,(.07,.30,.16),'GLAS','glas',4);mulde(M,91.6,boden(91.6,65.2),65.2,180,3.4,2.1,1.4,(.50,.40,.08),'PAPIER','papier',5);FUND['alu']=ru((68.7,boden(68.7,59.6)+1.5,58.9))
M=teil('kran',18);k=kranbahn(M,KRAN[0],KRAN[1],Y_SCHROTT);INFO['kran']=ru(k);blechzaun(M,[(100.4,53.8),(96.,54.2),(95.8,68.),(96.4,82.),(106.,82.8),(112.2,82.6)],boden);blechzaun(M,[(106.6,53.8),(116.4,54.2),(117.,66.),(116.8,78.)],boden);schrotthaufen(M,100.4,Y_SCHROTT,76.2,2.5,1.4,60,9);mulde(M,113.5,Y_SCHROTT,58.6,90,4.2,2.3,1.5,(.34,.10,.05),'STAHL','schrott',7);FUND['magnet']=ru((104.6,Y_SCHROTT+1.2,65.8));tafel_frei(M,105.4,boden(105.4,57.2),57.2,270,('SCHROTTPLATZ','Vorsicht, Kran!'),1.5)
# ---------- Knappenhaeuser im Westen, an der Bahn, an der Dorfstrasse, am Suedweg ----------
S_=SCHIEF;ho=dict(giebel='bretter',holz=BRAUN*1.15,unten='bruch',uton=(1.02,1.,.98));Q_=lambda n:PUTZE[n];BL=(.10,.20,.34);RO=(.38,.05,.04)
M=teil('dorf_west',19);bau(M,'k1',21,(.32,.68),2.6,((.3,3.55),(.7,3.55)),eg=3.0,og=2.6,gi=4.6,first='u',oben='putz',farbe=Q_('ocker'),laden=GRUENL,dachton=S_,gauben=(2,0),**ho);bau(M,'k2',22,(.68,),2.6,eg=3.0,og=2.6,gi=5.0,first='w',oben='putz',farbe=Q_('rot'),laden=BRAUN*1.6,dachton=S_,lauben=(.12,.88),tuer_u=.45,**ho)
bau(M,'k3',23,(.66,),2.6,((.3,3.5),(.7,3.5)),eg=2.9,og=2.6,gi=4.6,first='u',oben='planken',laden=RO,dachart='schindel',dachton=(1.02,.98,.94),gauben=(1,0),tuer_u=.45,**ho);bau(M,'k4',24,(.32,),2.6,eg=3.0,og=2.6,gi=5.0,first='w',oben='putz',farbe=Q_('weiss'),laden=BL,dachton=S_,walm=(.35,.35),tuer_u=.55,**ho)
M=teil('dorf_nord',20);bau(M,'k5',25,(.34,.66),2.6,((.3,3.55),(.7,3.55)),eg=3.0,og=2.6,gi=4.5,first='u',oben='putz',farbe=Q_('creme'),laden=GRUENL,dachton=S_,gauben=(2,0),**ho);bau(M,'k6',26,(.66,),2.6,eg=2.9,og=2.6,gi=5.0,first='w',oben='planken',laden=BL,dachart='schindel',dachton=(.98,.95,.92),lauben=(.1,.9),tuer_u=.45,**ho)
M=teil('dorf_sued',21);bau(M,'n1',27,(.32,.68),2.65,((.3,3.6),(.7,3.6)),eg=3.05,og=2.65,gi=4.8,first='w',oben='putz',farbe=Q_('blau'),laden=BRAUN*1.7,dachton=S_,**ho);bau(M,'n2',28,(.5,) if 0 else (.72,),2.65,((.3,3.6),(.7,3.6)),eg=3.05,og=2.65,gi=4.4,first='u',oben='putz',farbe=Q_('ocker'),laden=GRUENL,dachton=S_,gauben=(1,0),tuer_u=.42,**ho)
bau(M,'n3',29,(.32,.68),2.65,((.25,3.6),(.5,3.6),(.75,3.6)),eg=3.05,og=2.65,gi=4.6,first='u',oben='putz',farbe=Q_('salbei'),laden=RO,dachton=S_,gauben=(2,0),**ho);bau(M,'n4',30,(.3,.7),2.65,eg=3.05,og=2.65,gi=5.2,first='w',oben='putz',farbe=Q_('rosa'),laden=GRUENL,dachton=S_,lauben=(.14,.86),**ho)
M=teil('dorf_sw',22);bau(M,'n5',31,(.34,.66),2.6,((.3,3.55),(.7,3.55)),eg=3.0,og=2.6,gi=4.6,first='u',oben='putz',farbe=Q_('grau'),laden=RO,dachton=S_,gauben=(2,0),**ho);bau(M,'n6',32,(.66,),2.6,eg=2.9,og=2.6,gi=5.0,first='w',oben='planken',laden=GRUENL,dachart='schindel',dachton=(1.05,1.,.95),lauben=(.1,.9),tuer_u=.45,**ho);bau(M,'n7',33,(.34,.66),2.6,eg=3.0,og=2.6,gi=4.8,first='u',oben='putz',farbe=Q_('ocker'),laden=BL,dachart='schindel',dachton=(.98,.94,.90),gauben=(1,1),**ho)
# ---------- Berg: Stollen, Kessel mit Goldader, Halde ----------
M=teil('stollen',23);q=stollen(M);licht(q['lampen'],.75);licht(q['aussen'],.8)
M=teil('kessel',24);INFO['ader']=ru(goldader(M,boden));ladebuehne(M,-57.23,boden(-57.23,-84.58),-84.58,200);y_=boden(-88.,-29.4);haldenkipper(M,-88.,y_+.12,-29.4,12)
for x,z,g in ((-66.4,-83.6,30),(-50.2,-92.6,-50)):y_=boden(x,z);ot.lore(M,x,y_,z,g)
# ---------- Fluss: Ufermauer mit Gelaender ----------
M=teil('ufer',25);K,ob=ufermauer(M,boden);FL=F((34.2,0,27.42),(1,0,0),UP);M.off=(0.,0.);M.flaeche(FL,Box(0,7.6,6.35,9.6),'bruch',(.90,.86,.84),raster=1.1);M.kasten(FL,-.05,6.95,9.40,9.64,-.55,.14,'quader',STEIN*.88,fase=.02);eisengelaender(M,[v3(34.9,9.64,27.2),v3(40.7,9.64,27.2)]);P=[(x-.55,o,z) for (x,z),o in zip(K,ob)];eisengelaender(M,[p for p in P if p[2]<-1.]);k=[p for p in P if -1.<=p[2]<=26.]
for a,b in zip(k[::2],k[2::2]):balustrade(M,(a[0],a[2]),(b[0],b[2]),(a[1]+b[1])/2)
# ---------- Ziegenweide ----------
M=teil('weide',26);W_=[(-67.,29.),(-67.,44.),(-68.,57.),(-88.,57.6),(-108.,56.),(-109.,40.),(-107.,29.4),(-88.,28.6),(-74.,28.4),(-67.,29.)];stahlzaun(M,W_,boden);y_=boden(-96,48);ziegenstall(M,rahmen(-96,y_-.1,52.,270));raufe(M,-84,boden(-84,46),46,20);trog(M,-78,boden(-78,34),34,90);FUND['zaun']=ru((-72.4,boden(-72.4,28.4)+.8,28.4))
# ---------- Marktplatz ----------
M=teil('markt',27);bc,aus=bergmannsbrunnen(M,0,1,Y_MARKT);INFO['brunnen']=[*ru(bc),*[ru([*p,*d]) for p,d in aus]];an.SITZE.append([0,Y_MARKT+3.9,1])
an.marktstand(M,14.6,Y_MARKT,-6.4,0,(.85,.34,.10),ot.obstware);an.marktstand(M,-13.6,Y_MARKT,8.2,180,(.20,.40,.28),ot.brotware)
for x,z,g in ((-4.1,5.1,225),(4.1,5.1,315),(4.1,-3.1,45),(-4.1,-3.1,135),(-20.9,-4.9,180),(-20.9,6.0,180),(18.4,20.9,270),(16.8,8.8,0)):an.bank_(M,x,Y_MARKT,z,g)
[blumenlore(M,x,Y_MARKT,-18.3,g) for x,g in ((-12.4,0),(2.4,0))];litfass(M,-15.6,Y_MARKT,-14.2);[ot.korb(M,x,Y_MARKT+hh,z,g,1.25,v) for x,z,g,hh,v in ((14.1,-3.2,20,0,'apfel'),(13.9,-6.9,70,0,'brot'),(-13.2,5.0,30,0,'brot'),(-13.0,8.8,80,0,'apfel'))];[kuerbis(M,x,Y_MARKT,z,r_,i) for i,(x,z,r_) in enumerate(((13.9,-5.6,.24),(13.6,-5.1,.17),(13.95,-4.7,.20)))]
# Flussterrasse: Tische und Baenke mit Blick auf Fluss und Huette
for x,z,g in ((29.,7.4,10),(32.6,12.4,-14),(28.4,16.2,24)):ot.picknicktisch(M,x,boden(x,z),z,g+90)
for z in (4.6,9.4,14.4,19.4):an.bank_(M,37.6,boden(37.6,z),z,180)
[blumenlore(M,x,boden(x,z),z,g) for x,z,g in ((24.4,2.6,90),)]
# ---------- Laternen: erst die gesetzten, dann entlang aller Wege abwechselnd links und rechts ----------
M=teil('laternen',28);L1=[(-6.6,-9.8),(6.6,-9.8),(-16.8,-6.2),(16.9,-12.6),(-8.8,1.),(8.8,1.),(-16.8,4.9),(-15.8,14.6),(15.6,15.2),(19.6,3.8),(-5.6,20.6),(5.2,20.4),(24.2,21.6),(35.2,2.2),(35.2,7.),(35.2,17.),(26.,11.6),(66.,46.),(93.6,56.2),(104.6,60.4),(61.,-16.4),(60.8,8.6),(76.,22.6),(92.,24.)];mast(M,*L1,st=1.1);LP=list(L1)+[(l[0],l[2]) for l in LAMPEN]
for p in WEGE:
    P=[(a,c) for a,c,_ in kurve(p['p'],8)];s=0.;seite=1;ziel=7. if p['art']==0 else 9.
    for a,b in zip(P,P[1:]):
        l=math.dist(a,b);s+=l
        if s<ziel:continue
        d=((b[0]-a[0])/l,(b[1]-a[1])/l);o=p['b']+.42;x,z=b[0]-d[1]*o*seite,b[1]+d[0]*o*seite
        if max(abs(x),abs(z))>112 or imhaus(x,z,.75) or fluss(x,z)<1.1 or strecke(BAHN,x,z)<1.7 or min(math.dist((x,z),q) for q in LP)<8.2 or any(strecke([(u,w) for u,w,_ in q['p']],x,z)<q['b']+.25 for q in WEGE) or abs(boden(x,z)-boden(*b))>.7 or any(math.dist((x,z),(u,w))<1.2 for u,w,_ in BIRKEN) or MARKT[0]<x<MARKT[1] and MARKT[2]<z<MARKT[3]:continue
        mast(M,(x,z));LP.append((x,z));s=0.;seite=-seite;ziel=13. if p['art']==0 else 16.
# ---------- Kleinkram ----------
M=teil('klein',29)
for p in ([(-13.9,47.),(-19.6,47.4),(-20.,56.8),(-13.9,57.)],[(13.9,37.),(19.4,37.2),(19.6,46.8),(13.9,47.)],[(13.9,50.2),(19.,50.4),(19.2,60.),(13.9,60.2)],[(-37.6,4.6),(-37.4,-1.6),(-48.,-2.),(-48.6,4.6)],[(-70.,3.6),(-71.8,-1.),(-80.,-1.6),(-80.6,3.6)],[(-33.,60.),(-33.4,53.4),(-23.,53.),(-22.6,60.)],[(-1.6,-56.4),(-1.2,-61.6),(-12.4,-62.),(-12.6,-56.4)]):ot.zaun(M,p,boden)
beet(M,-18.8,-14.6,49.2,55.2,boden,1);beet(M,14.6,18.8,39.4,45.6,boden,2);beet(M,14.4,18.4,52.,58.4,boden,3,3);beet(M,-46.8,-41.8,-.6,3.6,boden,4);beet(M,-78.6,-73.6,-.2,2.6,boden,5,3);beet(M,-31.8,-26.8,54.6,58.8,boden,6);beet(M,-10.8,-5.6,-60.6,-57.2,boden,7,4)
for i,(a,b) in enumerate((((-40.6,-.4),(-38.4,3.9)),((-57.6,1.4),(-51.4,1.2)),((-90.6,.6),(-84.4,.4)),((-47.6,58.4),(-40.4,58.6)),((-31.6,-62.6),(-25.6,-62.4)))):waescheleine(M,a,b,boden,i+1)
for n,u0,u1,s,ho_ in (('k1',.8,4.4,'S',.62),('k3',.8,5.4,'N',.56),('k6',.8,4.4,'S',.62),('n2',1.2,5.2,'S',.60),('n4',1.,4.6,'N',.56),('n5',.8,5.2,'N',.62),('n7',.8,4.6,'S',.60),('hammerwerk',1.0,5.2,'S',1.05)):   # vor Fenstern nur bis unter die Fensterbank
    f,b,t=front(n);f=dict(zip('SNR',seiten(f,b,t)))[s];M.rng=np.random.default_rng(len(n)+int(u0*10));hs.holzstapel(M,F(f.p(0,0,.10),f.u,UP),u0,u1,ho_)
hs.holzstapel(M,rahmen(-44.2,boden(-44.2,-62.4),-62.4,60),-2.4,2.4,1.5,1.6,.12,True)   # Grubenholz vor dem Stollen
for x,z,g in ((-46.4,-51.6,-35),(-41.8,-49.4,-38)):ot.lore(M,x-2.2,boden(x-2.2,z-2.2),z-2.2,g) if 0 else None
an.karre(M,-24.6,boden(-24.6,24.8),24.8,60);an.karre(M,33.6,boden(33.6,46.6),46.6,200);an.karre(M,-61.8,boden(-61.8,21.8),21.8,185);[an.sack(M,x,boden(x,z),z,g) for x,z,g in ((-23.4,-19.2,.3),(-23.7,-20.1,1.1),(22.85,-20.8,.4),(29.45,27.5,.2),(29.4,26.7,1.4))]
for x,z,g in ((-34.6,21.8,90),(-58.6,21.6,90),(-3.6,34.6,180),(3.6,49.,0),(-3.7,60.6,180),(-24.6,37.4,270) if 0 else (-23.4,43.4,270),(24.4,52.2,120),(57.4,-25.4,0),(53.2,12.,180),(53.4,38.6,180),(-15.4,-33.2,90) if 0 else (-16.6,-30.6,0),(33.6,-32.6,90),(66.2,53.2,150),(-70.,-41.,60)):an.bank_(M,x,boden(x,z),z,g)
au.haltestelle(M,8.2,boden(8.2,76.6),76.6,0);an.bank_(M,14.6,boden(14.6,75.6),75.6,270)
wegweiser(M,-4.4,boden(-4.4,37.3),37.3,'ERZBERG','ZECHENHAUS \u00b7 F\u00d6RDERTURM',(('H\u00dcTTENLABOR',24,-11),('MODELL-WERKSTATT',11,21),('HAMMERWERK',30,32),('HOCHOFEN',62,8),('WERKFEUERWEHR',58,30),('WERTSTOFFHOF',76,60),('PROBIERSTUBE',-22,-12),('GOLDSCHMIEDE',-22,0),('SCHMUCKLADEN',-22,14),('MUSEUM',-34,38),('ERZHALDE',-72,10),('STOLLEN',-53,-4)))
for x,z,g,t_ in ((-69.1,-5.8,120,'ERZHALDE'),(-46.8,-59.4,130,'STOLLEN')):gebietstafel(M,rahmen(x,boden(x,z),z,g),t_,('Vorsicht! Hier leben','wilde Stoffmon.'))
FUND['kupferdach']=ru((-24.4,boden(-24.4,38.4)+1.,38.4));FUND['hochofen']=ru((63.6,Y_HOF+1.1,-4.))
INFO['modell']=ru(modellofen(M,60.95,3.5,Y_HOF))                 # Ottos Schnittmodell vom Hochofen (src/modellofen.js laesst es arbeiten)
# ---------- Bus ----------
M=teil('bus',30);bz=BUS['z'];p0,p1=v3(BUS['x']+3.4,boden(BUS['x']+3.4,bz),bz),v3(BUS['x']-3.4,boden(BUS['x']-3.4,bz),bz);f=F(p0,p1-p0,UP);f=F(p0,f.u,np.cross(np.cross(f.u,UP),f.u));au.bus(M,f);[LAMPEN.append([*f.p(6.62,1.0,s*.74).tolist(),.3]) for s in (-1,1)]
# ---------- Was sich mit den Kapiteln aendert: vor_k<n> bis zum Abschluss, nach_k<n> danach ----------
zu,auf=(.45,.07,.05),(.08,.34,.16)
M=teil('vor_k1',31);tafel(M,SH.ab(0,0,.12),1.2,1.85,'F\u00d6RDERUNG RUHT',zu,1.05);[tiegel(M,PD.p(.30+.42*i,0,.0),.14,.20,inhalt=((.05,.05,.055),0)) for i in range(3)]
M=teil('nach_k1',31);tafel(M,SH.ab(0,0,.12),1.2,1.85,'GL\u00dcCK AUF',auf,1.05);silberauslage(M,PD)
M=teil('vor_k2',32);tafel(M,GS.ab(0,0,-.24),5.8,1.72,'GESCHLOSSEN',zu)
for u in (2.494,9.106):[M.kasten(GS,u-.95+i*.38,u-.58+i*.38,.86,2.56,.03,.07,'planken',np.array((.62,.50,.42))*(1+.06*(i%2)),fase=.006,ohne='w',teil=1.) for i in range(5)];[M.balken(GS.p(u-.95,v,.09),GS.p(u+.95,v,.09),.13,.035,hoch=GS.w,layer='planken',tint=(.5,.4,.33),fase=0) for v in (1.2,2.2)]
M=teil('nach_k2',32);tafel(M,GS.ab(0,0,-.24),5.8,1.72,'GE\u00d6FFNET',auf)
q=F(GS.p(3.95,0,.9),GS.u,UP);tisch(M,q,1.1,.55,.82,(.62,.30,.22));M.kasten(q,-.55,.55,.82,.835,-.275,.275,'putz',(.24,.02,.03));[barren(M,q,-.30+.30*i,.835,-.08,.24,.10,.055,ton=GOLDTON,g=.05*(i-1)) for i in range(3)];[ring(M,q.p(-.30+.2*i,.87,.14),.030,.0045,ax=(1,0,.3)) for i in range(4)];tafel_frei(M,*q.p(0,0,.62)[[0]],boden(*q.p(0,0,.62)[[0,2]]),q.p(0,0,.62)[2],180,('GOLD',),.6,(.72,.52,.14),.55) if 0 else None
M=teil('nach_k3',33);kupferwagen(M,22.5,Y_MARKT,-3.9,0)
M=teil('vor_k4',34);stossluecke(M,LUECKE[0],12.6,-38.,1);stossluecke(M,LUECKE[1],12.6,-38.,-1)
M=teil('nach_k4',34);erzgleis(M,BAHN,von=g0,bis=g1);[schweissnaht(M,x,12.6,-38.) for x in LUECKE]
M=teil('vor_k5',35);schrotthaufen(M,111.6,Y_SCHROTT,76.4,4.9,3.5,230,4);pulverstand(M,9.4,Y_MARKT,8.6,60)
M=teil('nach_k5',36);wuerfel(M,111.,Y_SCHROTT,77.,0,(.62,.70,.82),n=(4,2,2),saat=1);wuerfel(M,103.6,Y_SCHROTT,79.4,0,(1.05,1.07,1.12),'kupfer',BLANK,(3,2,2),2);wuerfel(M,109.2,Y_SCHROTT,55.6,0,(1.05,.46,.24),'kupfer',BLANK,(3,1,2),3);an.marktstand(M,9.9,Y_MARKT,7.3,45,(.10,.40,.28),altneu)
for a,b,d in (((-21.9,15.6,-6.),(-15.2,17.4,-20.),.8),((-21.9,15.8,6.),(-15.6,13.4,14.6),.6),((23.9,15.4,-3.4),(16.9,13.4,-12.6),.7),((-5.2,14.6,22.),(4.2,14.8,22.),.7),((4.4,14.,44.),(-4.4,14.2,49.),.7),((-6.6,13.4,-9.8),(6.6,13.4,-9.8),.7),((-8.8,13.4,1.),(-6.6,13.4,-9.8),.6),((8.8,13.4,1.),(6.6,13.4,-9.8),.6)):au.wimpel(M,a,b,d)
# ---------- bewegte Einzelteile (im Ursprung gebaut) ----------
seilscheibe(teil('seilscheibe',40));trommel(teil('trommel',41));zeiger(teil('uhr_gross',42),.74,.07);zeiger(teil('uhr_klein',43),.50,.09);glocke_(teil('glocke',44));wetterhahn(teil('wetterhahn',45));lok(teil('lok',46));erzwagen(teil('wagen',47));erzwagen(teil('wagen_leer',47),voll=False);hammer_(teil('hammer',48));muehlrad(teil('muehlrad',49));kranarm(teil('kranarm',50));magnet(teil('magnet',51));last(teil('last',52));kuebel(teil('kuebel',53));ot.truhe(teil('truhe_unten',54));ot.truhe(teil('truhe_deckel',55),'oben')
M=teil('brunnenwasser',56);kr=[(math.cos(a)*1.71,math.sin(a)*1.71) for a in np.linspace(0,2*math.pi,28,endpoint=False)];M.add([(0,0,0)]+[(x,0,z) for x,z in kr],(0,1,0),[(0,0)]+kr,sum([[0,(i+1)%28+1,i+1] for i in range(28)],[]),'kiesel',(.40,.47,.47),extra=WASSER)   # Wasserspiegel des Marktbrunnens
FREI=('seilscheibe','trommel','uhr_gross','uhr_klein','glocke','wetterhahn','lok','wagen','wagen_leer','hammer','muehlrad','kranarm','magnet','last','kuebel','truhe_unten','truhe_deckel','brunnenwasser')
# ---------- gescannte Modelle (scan_roh/, Texturen in scan_tex.py): S = Teile fuer scan.netz ----------
S={}
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kulisse.py')):
    from kulisse import kulisse,GEFAESSE;kulisse(S,boden,h,T,FREI)
    for a,x,y,z,g,s,t in GEFAESSE:ot.fass(T['klein'],x,y,z,g,s) if a=='fass' else ot.eimer(T['klein'],x,y,z,g,s,(1.5,.16,.09) if t[0]>1.2 else (1.0,.70,.42))
D={k:m.daten() for k,m in T.items()};wechsel=lambda k:next((w for w in k.replace('s:','').split(':') if w[:4] in('vor_','nach')),'')
for k,q in S.items():D['s:'+k]=dict(P=np.concatenate(q['P']).astype(np.float32),N=np.concatenate(q['N']).astype(np.float32),UV=np.concatenate(q['UV']).astype(np.float32),T=np.concatenate(q['T']).astype(np.float32),L=np.concatenate(q['L']),X=np.concatenate(q['X']),Z=np.concatenate(q['Z']),I=np.concatenate(q['I']))
print('gebaut',round(time.time()-t0,1),'s; Dreiecke',{k:len(d['I']) for k,d in D.items()},'gesamt',sum(len(d['I']) for d in D.values()),'Laternen',len(LAMPEN))
def bodennetz():
    s=hb[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1))[~np.load('welt_roh/loch.npy')[1:-1:2,1:-1:2]];I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I   # ohne die Oeffnungen an den Mundloechern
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
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[ru(q) for q in an.SITZE],schlote=hs.SCHLOTE,lampen=[ru(l) for l in LAMPEN],**INFO),open('fertig/stadt.json','w'));print('fertig',round(time.time()-t0,1),'s','(ohne Schatten)' if SCHNELL else '')
