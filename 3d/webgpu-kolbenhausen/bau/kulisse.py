# Eingescannte Modelle (Poly Haven, CC0) aufstellen: Felsbloecke, Baumstuempfe, Totholz, Faesser, Kisten, Pflanzkaesten, Hydranten, altes Werkzeug
# S = Teile fuer scan.netz ("fels..." bekommt den Fels-Stoff); X = Moos (0..255), Z = Naesse (0..1)
import numpy as np,json,math,cv2,os
from plan import *
from scan_tex import LAGE,ATLAS
_c={}
def scan(n):
    if n not in _c:
        k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();F=np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8).copy()
        if n in ATLAS:F[:,6:8]=(np.clip(F[:,6:8],0,1)+ATLAS[n])*.5
        _c[n]=(F,np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
GEFAESSE=[]                                        # Faesser und Eimer: Art, x, y, z, Drehung, Groesse, Farbton
KAESTEN=[]                                         # Pflanzkaesten: baeume.py setzt Straeucher hinein
# mittlere Groesse der Steine im Scan auf etwa 1 m bringen; Farbton der Steine aus dem Salzhafen an den roten Berg angleichen
GR=dict(block1=11.,block2=5.,block3=.68,fels5=.62,fels3=.36,rundling=.80);TON=dict(fels5=(1.36,1.06,1.30),fels3=(1.60,1.24,1.46))
def belegt(T,boden):                               # wo stehen schon Bauten und Kleinkram? 0,25-m-Raster, aus den Netzen der Stadt
    B=np.zeros((1024,1024),np.uint8)
    for k,m in T.items():
        d=m.daten();P,I=d['P'],d['I']
        if not len(P):continue
        for c in (P,P[I].mean(1)):
            i=np.clip(((c[:,0]+128)*4).astype(int),0,1023);j=np.clip(((c[:,2]+128)*4).astype(int),0,1023);y=c[:,1]-H_RASTER[j,i];g=(y>.12)&(y<2.6);B[j[g],i[g]]=1
    return cv2.morphologyEx(B,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
def kulisse(S,boden,h,T,frei_von=()):
    global H_RASTER
    g_=(np.arange(1024)+.5)/4-128;X_,Z_=np.meshgrid(g_,g_);H_RASTER=cv2.remap(h.astype(np.float32),((X_+128)*4).astype(np.float32),((Z_+128)*4).astype(np.float32),cv2.INTER_LINEAR)
    px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)]);lies=lambda f:cv2.imread(f'welt_roh/{f}.png').astype(np.float32)/255;m0,m1,m2=lies('misch0'),lies('misch1'),lies('misch2')
    ufer=cv2.resize(np.load('welt_roh/ufer.npy').astype(np.float32),(1024,1024));bau=cv2.distanceTransform(1-belegt({k:m for k,m in T.items() if k not in frei_von},boden),cv2.DIST_L2,5)/4            # Abstand zum naechsten Bauteil
    gx,gz=np.gradient(H_RASTER,.25);hang=np.hypot(gx,gz)                                         # Steigung; fuss = steht am Fuss einer Wand (oben: Kante einer Stufe)
    weit=cv2.dilate(H_RASTER,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)));fuss=((weit-H_RASTER)>2.6)&(cv2.blur(hang,(5,5))<.75)
    linien=[(p['p'],p['b']) for p in WEGE]+[(BAHN,1.9),([(x,z) for x,z,_ in stollenlinie()],2.4)];weg=np.zeros((1024,1024),np.uint8)
    for p,b in linien:cv2.polylines(weg,[np.array([[(q[0]+128)*4,(q[1]+128)*4] for q in kurve([tuple(q) if len(q)>2 else (*q,0) for q in p],4)],np.int32)],False,1,int(max(1,round(b*8))))
    weg[px(MARKT[2]):px(MARKT[3]),px(MARKT[0]):px(TERRASSE[1])]=1;weg=cv2.distanceTransform(1-weg,cv2.DIST_L2,5)/4;wald=m1[...,2]
    B_=np.array([q[:3] for q in kurve(FLUSS_OBEN,6)+kurve(FLUSS,6)]);wasser=lambda x,z:float(B_[((B_[:,0]-x)**2+(B_[:,1]-z)**2).argmin(),2]);gesetzt=[];rs=np.random.default_rng(77)
    def setz(teil,n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),mitte=None,moos=0.,nass=None):   # dreh um y (Grad), ax/az = Kippung vor dem Drehen, nass = Wasserhoehe
        F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
        if n in ('hydrant','fass3','felswand'):P-=np.array([(P[:,0].min()+P[:,0].max())/2,0,(P[:,2].min()+P[:,2].max())/2])
        if mitte is not None:P-=np.array(mitte)
        def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
        for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
            if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
        if n in ('stumpf','totholz'):                                                            # am Hang mitkippen, sonst haengt eine Seite in der Luft
            u=np.array([boden(x-.9,z)-boden(x+.9,z),1.8,boden(x,z-.9)-boden(x,z+.9)]);u/=np.linalg.norm(u);K_=np.array([[0,u[0],0],[-u[0],0,-u[2]],[0,u[2],0]]);R_=np.eye(3)+K_+K_@K_/(1+u[1]);P=P@R_.T;N=N@R_.T
        P=P*np.broadcast_to(np.asarray(s,float),(3,))+np.array([x,y,z]);q=S.setdefault(teil,dict(P=[],N=[],UV=[],T=[],L=[],X=[],Z=[],I=[],n=0));m=len(P)
        for a,b in (('P',P),('N',N),('UV',F_[:,6:8]),('T',np.broadcast_to(np.asarray(ton,float),(m,3))),('L',np.full(m,LAGE[n])),('X',np.full(m,round(moos*255))),('Z',np.zeros(m) if nass is None else np.clip((nass+.22-P[:,1])/.3,0,1)),('I',I+q['n'])):q[a].append(b)
        q['n']+=m
    ok=lambda x,z,r:an(bau,x,z)>r and an(weg,x,z)>r*.9 and all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in gesetzt)
    def stein(teil,x,z,g,moos=0.,arten=('block1','block2','block3','fels5','fels3','rundling'),nass=None,tief=.24,ton=1.):
        n=arten[int(rs.integers(len(arten)))];s=GR[n]*g*np.array([1,rs.uniform(.85,1.35),1]);t=np.array(TON.get(n,(1,1,1)))*rs.uniform(.82,1.12)*ton;setz(teil,n,x,boden(x,z)-tief*g,z,rs.uniform(0,360),s,rs.normal()*7,rs.normal()*7,t,moos=moos,nass=nass);gesetzt.append((x,z,g*.62))
    def streu(k,x0,x1,z0,z1,passt,abst,wie):
        n=0
        for _ in range(k*90):
            x,z=rs.uniform(x0,x1),rs.uniform(z0,z1)
            if not passt(x,z) or not ok(x,z,abst):continue
            wie(x,z);n+=1
            if n>=k:break
        return n
    gras=lambda x,z:any(math.hypot(x-a,z-b)<c*.55 for l in HOCHGRAS.values() for a,b,c in l);an_f=lambda x,z:bool(fuss[px(z),px(x)]) and not gras(x,z);BL=('block1','block2','block3','fels5')
    # Fuss der Bergstufen: grosse Bloecke dicht an der Wand, davor kleinere
    streu(46,-122,74,-122,-46,lambda x,z:an_f(x,z) and an(ufer,x,z)>1.2,1.0,lambda x,z:stein('fels_berg',x,z,rs.uniform(.7,1.9),.10,BL))
    streu(40,-122,74,-122,-46,lambda x,z:an_f(x,z) and an(ufer,x,z)>1.2,.35,lambda x,z:stein('fels_berg',x,z,rs.uniform(.25,.6),.05,BL,tief=.12))
    # Kessel: Bloecke und Erzbrocken rundum, auch zwischen dem Gras
    streu(16,-75,-42,-103,-77,lambda x,z:an_f(x,z),.7,lambda x,z:stein('fels_kessel',x,z,rs.uniform(.6,1.4),0,BL))
    streu(22,-73,-43,-101,-78,lambda x,z:True,.35,lambda x,z:stein('fels_kessel',x,z,rs.uniform(.16,.42),0,('block1','block2'),tief=.10))
    # Wasserfall: Felswaende links und rechts der Fallkante, Bloecke im Becken
    for x,z,d,s,t in ((50.6,-77.5,4,(.52,.86,.44),1.3),(69.6,-77.5,-5,(.50,.90,.44),1.6),(42.4,-78.,10,(.42,.62,.40),1.2)):setz('fels_fall','felswand',x,boden(x,z+1.4)-t,z,d,s,ton=(1.05,1.05,1.05),moos=.35,nass=wasser(x,-74)+.4)
    for x,y,z,n,g,d in ((56.3,16.75,-79.0,'fels5',1.9,20),(58.4,16.55,-79.5,'rundling',1.25,140),(62.0,16.6,-79.35,'block3',1.35,250),(63.9,16.7,-78.9,'fels3',2.0,80),(57.6,10.0,-75.5,'rundling',1.5,30),(61.4,9.95,-75.2,'fels5',1.7,200),(59.4,9.8,-74.0,'block3',1.1,310)):   # Krone und Becken des Wasserfalls
        setz('fels_fall',n,x,y,z,d,GR[n]*g*np.array([1,1.05,1]),rs.normal()*5,rs.normal()*5,np.array(TON.get(n,(1,1,1)))*.95,moos=.45,nass=y+.5);gesetzt.append((x,z,g*.6))
    streu(18,49,69,-77,-64,lambda x,z:-2.6<an(ufer,x,z)<1.4,.7,lambda x,z:stein('fels_fall',x,z,rs.uniform(.5,1.35),.45,('fels5','fels3','rundling','block3'),nass=wasser(x,z)))
    # Fluss entlang, im Wasser und am Ufer
    streu(26,36,66,-64,-41,lambda x,z:-1.5<an(ufer,x,z)<1.1,.8,lambda x,z:stein('fels_fluss',x,z,rs.uniform(.4,1.1),.45,('fels5','fels3','rundling'),nass=wasser(x,z)))
    streu(40,-6,56,30,124,lambda x,z:-1.6<an(ufer,x,z)<1.1,.9,lambda x,z:stein('fels_fluss',x,z,rs.uniform(.4,1.15),.50,('fels5','fels3','rundling'),nass=wasser(x,z)))
    # Erzhalde: rostrote Erzbrocken
    hr_=lambda x,z:math.hypot((x-HALDE['x'])/HALDE['a'],(z-HALDE['z'])/HALDE['b'])
    streu(26,-114,-60,-50,4,lambda x,z:.62<hr_(x,z)<1.10 and not gras(x,z),1.3,lambda x,z:stein('fels_halde',x,z,rs.uniform(.95,2.1),0,('block1','block2','block3'),ton=.95))     # grosse Brocken rollen bis an den Fuss
    streu(56,-112,-62,-48,2,lambda x,z:hr_(x,z)<1.08 and not gras(x,z),.5,lambda x,z:stein('fels_halde',x,z,rs.uniform(.28,.85),0,('block1','block2','block3'),ton=.92))
    # Waelder und Wiesen: bemooste Steine, Stuempfe, liegende Staemme
    im=lambda x,z:an(wald,x,z)>.45 and an(ufer,x,z)>1.6 and an(hang,x,z)<.6
    streu(26,-120,120,-66,120,im,1.6,lambda x,z:stein('fels_wald',x,z,rs.uniform(.5,1.5),.90))
    streu(16,-118,118,-60,118,im,1.6,lambda x,z:(setz('holz_wald','stumpf',x,boden(x,z)+.10,z,rs.uniform(0,360),rs.uniform(.8,1.2),ton=(1.1,1.1,1.05)),gesetzt.append((x,z,.9))))
    streu(9,-114,114,-60,114,im,2.4,lambda x,z:(setz('holz_wald','totholz',x,boden(x,z)+.18,z,rs.uniform(0,360),rs.uniform(.9,1.25),ton=(1.05,1.05,1.)),gesetzt.append((x,z,1.8))))
    streu(14,-108,-68,30,56,lambda x,z:an(hang,x,z)<.4,1.8,lambda x,z:stein('fels_wald',x,z,rs.uniform(.35,.9),.60,('fels5','rundling')))      # Ziegenweide
    # ---- Kleinkram in der Stadt
    def stand(n,x,z,g=None,s=1.,y=0.,teil='kram',**k):
        g=rs.uniform(0,360) if g is None else g
        if n in ('fass','eimer'):GEFAESSE.append((n,x,boden(x,z)+y,z,g,s,k.get('ton',(1,1,1))))   # selbst gebaut (orte.py), stadt.py stellt sie auf
        else:setz(teil,n,x,boden(x,z)+y,z,g,s,**k)
    ROT,GELB,GRUEN,GRAU=(4.2,.42,.10),(4.6,2.0,.16),(.9,1.6,.32),(1.9,1.35,.85);R_=(1.5,.55,.45)
    for x,z,t in ((20.4,-18.9,'kram'),(-20.9,22.1,'kram'),(5.2,24.,'kram_sued'),(-5.2,44.6,'kram_sued'),(-39.4,15.8,'kram_west'),(57.8,14.4,'kram_ost'),(58.7,33.2,'kram_ost'),(67.3,45.8,'kram_ost')):stand('hydrant',x,z,90*rs.integers(4)+rs.normal()*8,1.12,teil=t)
    for x,z,g,t in ((-15.9,-19.2,90,'kram'),(5.9,-19.2,90,'kram'),(23.1,-19.6,0,'kram'),(23.1,-5.7,0,'kram'),(-21.2,-3.3,0,'kram'),(-21.2,3.3,0,'kram'),(4.4,21.2,90,'kram'),(16.6,21.2,90,'kram'),(-17.2,21.2,90,'kram'),(-35.1,30.6,0,'kram_west'),(-35.1,49.4,0,'kram_west'),(-49.4,15.1,90,'kram_west'),(-79.4,14.1,90,'kram_west'),(-3.4,57.2,0,'kram_sued'),(3.75,50.75,0,'kram_sued'),(-35.4,71.1,90,'kram_sued'),(58.9,31.8,0,'kram_ost'),(38.8,15.8,0,'kram'),(38.8,9.,0,'kram')):
        stand('kasten',x,z,g+90,(1.25,1.0,1.1),teil=t,ton=(.95,.85,.75));KAESTEN.append([x,round(boden(x,z)+.36,2),z,g])
    # Markt und Dorf: Kisten, Holzfaesser, Eimer
    for n,x,z,g,s,y in (('kiste2',-14.62,-18.6,82,1.,0),('kiste1',-14.62,-18.6,98,1.,.46),('fass',-20.9,-18.4,None,1.,0),('fass',-20.9,-17.5,None,.92,0),('kiste2',19.4,-18.8,75,1.,0),('eimer',-21.4,16.6,None,1.,0),('kiste1',13.9,11.2,40,1.,0),('kiste2',13.1,12.4,95,1.,0),('kiste1',13.12,12.4,70,1.,.46)):stand(n,x,z,g,s,y)
    for n,x,z,g,s,y in (('fass',-4.0,46.9,None,1.,0),('kiste2',3.9,60.8,88,1.,0),('kiste1',3.95,60.8,70,1.,.46),('eimer',-3.9,68.6,None,1.,0),('fass',26.6,46.9,None,1.,0),('kiste1',29.4,46.2,20,1.,0),('fass',28.7,41.0,None,1.,0),('eimer',28.8,41.8,None,1.,0),('kiste2',28.6,27.2,3,1.,0),('fass3',28.9,42.8,None,1.,0)):stand(n,x,z,g,s,y,'kram_sued')
    for n,x,z,g,s,y in (('fass',-38.4,14.7,None,1.,0),('eimer',-60.4,15.,None,1.,0),('fass',-69.6,13.7,None,1.,0),('kiste1',-81.4,13.4,3,1.,0),('fass',-24.2,-50.8,None,1.,0),('kiste2',-1.7,-46.3,88,1.,0),('eimer',-12.4,-46.3,None,1.,0)):stand(n,x,z,g,s,y,'kram_west')
    # Zeche und Stollen: Oelfaesser, Kisten mit Bohrkronen
    for n,x,z,g,s,y,t in (('fass3',19.95,-22.7,None,1.,0,(1,1,1)),('fass3',19.9,-23.45,None,1.,0,ROT),('fass3',5.6,-24.,None,1.,0,GRAU),('kiste1',5.4,-26.2,86,1.1,0,(1,1,1)),('kiste1',-57.6,-57.2,12,1.1,0,(1,1,1)),('kiste1',-57.5,-57.25,26,1.,.36,(1,1,1)),('fass3',-58.7,-57.6,None,1.,0,GRUEN),('kiste2',-49.2,-80.6,40,1.,0,(1,1,1)),('fass3',-67.95,-84.35,None,1.,0,ROT),('fass3',-68.15,-85.1,None,1.,0,(1,1,1))):stand(n,x,z,g,s,y,'kram_nord',ton=t)
    # Huette, Feuerwehr, Wertstoffhof, Schrottplatz
    for n,x,z,g,s,y,t in (('fass3',61.2,7.4,None,1.,0,(1,1,1)),('fass3',60.9,-14.9,None,1.,0,GELB),('fass3',61.6,-15.4,None,1.,0,GELB),('kiste1',61.1,6.4,86,1.1,0,(1,1,1)),('fass3',93.,-13.9,None,1.,0,GRUEN),('fass3',93.9,-14.4,None,1.,0,ROT),('fass3',94.6,-13.7,None,1.,0,(1,1,1)),('fass3',96.2,7.4,None,1.,0,GRAU),('fass3',96.,8.3,None,1.,0,(1,1,1)),('schweisswagen',60.7,-12.3,250,1.,0,(1,1,1)),('kiste2',87.6,-40.7,80,1.,0,(1,1,1)),('fass3',70.6,-40.4,None,1.,0,ROT),
        ('fass3',90.6,54.4,None,1.,0,GRUEN),('fass3',91.3,55.1,None,1.,0,GRUEN),('fass3',66.0,57.6,None,1.,0,(1,1,1)),('fass3',98.6,57.4,None,1.,0,ROT),('fass3',99.4,57.1,None,1.,0,(1,1,1)),('fass3',99.0,56.4,None,1.,0,GELB),('bohrer',97.6,68.4,100,1.35,0,(1,1,1)),('kiste1',97.5,70.2,86,1.1,0,(1,1,1)),('schraubstock',97.5,70.2,100,1.3,.43,(1,1,1)),('felge',98.3,72.2,30,1.5,.06,(1,1,1)),('felge',98.0,73.0,120,1.5,.06,(1,1,1))):
        stand(n,x,z,g,s,y,'kram_ost',ton=t,**(dict(ax=90) if n=='felge' else {}))
    for x,z in ((61.3,16.65),(61.75,16.7),(61.4,26.4)):stand('eimer',x,z,ton=R_)                   # rote Loescheimer
    json.dump(KAESTEN,open('welt_roh/kaesten.json','w'));print('Kulisse',{k:sum(len(i) for i in v['I']) for k,v in S.items()},'Steine',len(gesetzt))
