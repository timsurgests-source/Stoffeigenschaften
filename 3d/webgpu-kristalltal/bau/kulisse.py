# Eingescannte Modelle (Poly Haven, CC0) aufstellen: Felsbloecke, Baumstuempfe, Totholz, Faesser, Kisten, Pflanzkaesten, Hydranten, Werkzeug
# S = Teile fuer scan.netz ("fels..." bekommt den Fels-Stoff); X = Schneemenge (0..255), Z = Naesse (0..1)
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
# mittlere Groesse der Steine im Scan auf etwa 1 m bringen; Farbton an den kuehlen, leicht rosigen Salzberg angleichen
GR=dict(block1=11.,block2=5.,block3=.68,fels5=.62,fels3=.36,rundling=.80);TON=dict(block1=(1.10,1.02,1.04),block2=(1.10,1.02,1.04),block3=(1.06,1.02,1.04),fels5=(1.05,1.0,1.04),fels3=(1.12,1.04,1.10),rundling=(1.0,.98,1.02))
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
    linien=[(p['p'],p['b']) for p in WEGE]+[(BAHN,1.9),([(x,z) for x,z,_ in stollenlinie(OBEN)],2.4),([(x,z) for x,z,_ in stollenlinie(UNTEN)],2.4)];weg=np.zeros((1024,1024),np.uint8)
    for p,b in linien:cv2.polylines(weg,[np.array([[(q[0]+128)*4,(q[1]+128)*4] for q in kurve([tuple(q) if len(q)>2 else (*q,0) for q in p],4)],np.int32)],False,1,int(max(1,round(b*8))))
    weg[px(MARKT[2]):px(MARKT[3]),px(MARKT[0]):px(MARKT[1])]=1;weg=cv2.distanceTransform(1-weg,cv2.DIST_L2,5)/4;wald=m1[...,2];gesetzt=[];rs=np.random.default_rng(77)
    def setz(teil,n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),mitte=None,moos=1.,nass=None):   # dreh um y (Grad), ax/az = Kippung vor dem Drehen, moos = Schneemenge, nass = Wasserhoehe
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
    def stein(teil,x,z,g,moos=1.,arten=('block1','block2','block3','fels5','fels3','rundling'),nass=None,tief=.24,ton=1.):
        n=arten[int(rs.integers(len(arten)))];s=GR[n]*g*np.array([1,rs.uniform(.85,1.35),1]);t=np.array(TON.get(n,(1,1,1)))*rs.uniform(.82,1.12)*ton;setz(teil,n,x,boden(x,z)-tief*g,z,rs.uniform(0,360),s,rs.normal()*7,rs.normal()*7,t,moos=moos,nass=nass);gesetzt.append((x,z,g*.62))
    def streu(k,x0,x1,z0,z1,passt,abst,wie):
        n=0
        for _ in range(k*90):
            x,z=rs.uniform(x0,x1),rs.uniform(z0,z1)
            if not passt(x,z) or not ok(x,z,abst):continue
            wie(x,z);n+=1
            if n>=k:break
        return n
    an_f=lambda x,z:bool(fuss[px(z),px(x)]) and z>-57;BL=('block1','block2','block3','fels5');draussen=lambda x,z:z>-57.5 or x<-72 or x>34
    # Fuss des Salzbergs: grosse Bloecke dicht an der Wand, davor kleinere
    streu(40,-122,122,-57,-20,lambda x,z:an_f(x,z) and an(ufer,x,z)>1.2,1.0,lambda x,z:stein('fels_berg',x,z,rs.uniform(.7,1.9),1.,BL))
    streu(44,-122,122,-57,-16,lambda x,z:an_f(x,z) and an(ufer,x,z)>1.2,.35,lambda x,z:stein('fels_berg',x,z,rs.uniform(.25,.6),1.,BL,tief=.12))
    for x,z,g in ((13.4,-56.6,1.5),(2.4,-56.4,1.7),(1.2,-55.0,.8),(-40.2,-56.2,1.6),(-52.2,-56.4,1.5),(-53.6,-54.6,.7),(-38.9,-54.6,.6),(27.8,-58.2,1.8),(30.4,-55.9,1.1),(41.2,-52.2,1.2),(51.6,-57.4,1.5)):stein('fels_berg',x,z,g,1.,BL)      # neben den Portalen und der Kanzel
    # Seeufer: runde Steine im Kies, halb im Wasser oder Eis
    streu(64,-122,122,88,104,lambda x,z:-1.6<an(ufer,x,z)<1.3 and not (24<x<58) and abs(x-STEG[0])>3 and math.hypot(x+25,z-97.4)>4,.8,lambda x,z:stein('fels_see',x,z,rs.uniform(.35,1.15),1.,('fels5','fels3','rundling'),nass=Y_SEE if x>-6 else None))
    # Waelder: verschneite Steine, Stuempfe, liegende Staemme
    im=lambda x,z:an(wald,x,z)>.35 and an(ufer,x,z)>1.6 and an(hang,x,z)<.6 and draussen(x,z)
    streu(34,-120,120,-66,120,im,1.6,lambda x,z:stein('fels_wald',x,z,rs.uniform(.5,1.5),1.))
    streu(16,-118,118,-60,118,im,1.6,lambda x,z:(setz('holz_wald','stumpf',x,boden(x,z)+.10,z,rs.uniform(0,360),rs.uniform(.8,1.2),ton=(1.05,1.0,1.0)),gesetzt.append((x,z,.9))))
    streu(10,-114,114,-60,114,im,2.4,lambda x,z:(setz('holz_wald','totholz',x,boden(x,z)+.18,z,rs.uniform(0,360),rs.uniform(.9,1.25),ton=(1.05,1.02,1.)),gesetzt.append((x,z,1.8))))
    # Kurpark und Dorfraender: einzelne Findlinge
    streu(12,-104,-66,-20,28,lambda x,z:an(hang,x,z)<.4,1.6,lambda x,z:stein('fels_wald',x,z,rs.uniform(.5,1.2),1.,('fels5','rundling','block3')))
    streu(14,-60,110,-44,70,lambda x,z:an(hang,x,z)<.5,1.8,lambda x,z:stein('fels_wald',x,z,rs.uniform(.4,1.0),1.,('fels5','rundling','fels3')))
    # ---- Kleinkram in der Stadt
    def stand(n,x,z,g=None,s=1.,y=0.,teil='kram',**k):
        g=rs.uniform(0,360) if g is None else g
        if n in ('fass','eimer'):GEFAESSE.append((n,x,boden(x,z)+y,z,g,s,k.get('ton',(1,1,1))))   # selbst gebaut (orte.py), stadt.py stellt sie auf
        else:setz(teil,n,x,boden(x,z)+y,z,g,s,**k)
    ROT=(4.2,.42,.10);BLECH=(1.0,.98,.95)
    for x,z,t in ((-8.0,-19.3,'kram'),(5.5,24.,'kram_sued'),(-5.2,44.9,'kram_sued'),(-36.4,-1.4,'kram_west'),(48.6,-1.6,'kram_ost'),(-20.,83.6,'kram_sued')):stand('hydrant',x,z,90*rs.integers(4)+rs.normal()*8,1.12,teil=t)
    # Pflanzkaesten mit kleinen Tannen vor den Tueren
    for x,z,g,t in ((-4.6,-19.0,90,'kram'),(4.6,-19.0,90,'kram'),(15.0,-19.3,90,'kram'),(20.0,-19.3,90,'kram'),(-9.7,-19.3,90,'kram'),(22.3,-13.9,0,'kram'),(22.3,-4.2,0,'kram'),(22.3,7.2,0,'kram'),(22.3,18.8,0,'kram'),(8.2,19.3,90,'kram'),(16.8,19.3,90,'kram'),(-17.4,19.3,90,'kram'),(-7.6,19.3,90,'kram'),(-22.3,-3.6,0,'kram'),(-22.3,-16.5,0,'kram'),(7.3,41.6,0,'kram_sued'),(7.3,49.2,0,'kram_sued')):
        stand('kasten',x,z,g+90,(1.25,1.0,1.1),teil=t,ton=(.95,.85,.75));KAESTEN.append([x,round(boden(x,z)+.36,2),z,g])
    # Markt und Dorf: Kisten, Holzfaesser, Eimer
    for n,x,z,g,s,y in (('kiste2',-21.9,7.9,82,1.,0),('kiste1',-21.9,7.9,98,1.,.46),('fass',-21.9,22.1,None,1.,0),('fass',-21.0,22.6,None,.92,0),('kiste2',-21.6,-15.6,75,1.,0),('eimer',-21.5,-4.9,None,1.,0),('fass',-18.2,18.6,None,1.,0),('fass',-18.0,17.7,None,.9,0),('kiste1',21.9,8.6,40,1.,0),('kiste2',21.7,17.4,95,1.,0),('kiste1',21.72,17.4,70,1.,.46),('kiste2',19.0,19.2,8,1.,0)):stand(n,x,z,g,s,y)
    for n,x,z,g,s,y in (('fass',-4.0,44.6,None,1.,0),('kiste2',3.9,62.8,88,1.,0),('kiste1',3.95,62.8,70,1.,.46),('eimer',-3.9,68.6,None,1.,0),('fass',21.6,40.9,None,1.,0),('kiste1',7.2,35.4,20,1.,0),('kiste2',31.0,89.25,12,1.,0),('kiste1',31.0,89.25,30,1.,.46),('fass',38.4,88.9,None,1.,0),('fass',47.8,88.8,None,1.,0)):stand(n,x,z,g,s,y,'kram_sued')
    for n,x,z,g,s,y in (('fass',-44.35,8.4,None,1.,0),('fass',-44.3,9.3,None,.94,0),('eimer',-39.4,-1.6,None,1.,0),('kiste1',-55.0,9.6,3,1.,0),('fass',-54.2,-4.6,None,1.,0),('kiste2',-41.8,-50.6,88,1.,0),('kiste1',-41.8,-50.6,70,1.,.46)):stand(n,x,z,g,s,y,'kram_west')
    for n,x,z,g,s,y,t in (('eimer',63.0,24.9,None,1.,0,(1.0,.70,.42)),('eimer',77.4,24.8,None,1.,0,(1.0,.70,.42)),('kiste2',62.4,11.2,80,1.,0,(1,1,1)),('fass',79.0,24.4,None,1.,0,(1,1,1)),('fass',84.6,18.0,None,1.,0,(1,1,1)),('kiste1',26.8,-49.4,20,1.1,0,(1,1,1)),('fass3',27.6,-51.2,None,1.,0,BLECH),('kiste2',12.2,-55.6,84,1.,0,(1,1,1))):stand(n,x,z,g,s,y,'kram_ost',ton=t)
    K_=json.load(open('welt_roh/kaesten.json'));json.dump(K_+KAESTEN,open('welt_roh/kaesten.json','w'));print('Kulisse',{k:sum(len(i) for i in v['I']) for k,v in S.items()},'Steine',len(gesetzt))
