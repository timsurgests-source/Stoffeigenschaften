# Eingescannte Modelle (Poly Haven, CC0) aufstellen: Basaltbloecke, Baumstuempfe, Totholz, Faesser, Koerbe, Pflanzkaesten, Hydranten
# S = Teile fuer scan.netz; X = Moos (0..255), Z = Naesse (0..1)
import numpy as np,json,math,cv2,os
from plan import *
from scan_tex import K as SK
_c={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
GEFAESSE=[]                                        # Faesser und Eimer: Art, x, y, z, Drehung, Groesse, Farbton
KAESTEN=[]                                         # Pflanzkaesten: baeume.py setzt Straeucher hinein
# mittlere Groesse der Steine im Scan auf etwa 1 m bringen
GR=dict(basalt1=11.,basalt2=5.,basalt3=.68,fels5=.62,fels2=.36,fels3=.36)
def kulisse(S,boden,h):
    rs=np.random.default_rng(77)
    def setz(teil,n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),mitte=None,moos=0.,nass=None):   # dreh um y (Grad), ax/az = Kippung vor dem Drehen, nass = Wasserhoehe
        F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
        if n[:4]=='fass' or n=='hydrant':P-=np.array([(P[:,0].min()+P[:,0].max())/2,0,(P[:,2].min()+P[:,2].max())/2])
        if mitte is not None:P-=np.array(mitte)
        def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
        for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
            if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
        if n in ('stumpf','totholz'):   # am Hang mitkippen, sonst haengt eine Seite in der Luft
            u=np.array([boden(x-.9,z)-boden(x+.9,z),1.8,boden(x,z-.9)-boden(x,z+.9)]);u/=np.linalg.norm(u);K_=np.array([[0,u[0],0],[-u[0],0,-u[2]],[0,u[2],0]]);R_=np.eye(3)+K_+K_@K_/(1+u[1]);P=P@R_.T;N=N@R_.T
        P=P*np.broadcast_to(np.asarray(s,float),(3,))+np.array([x,y,z]);q=S.setdefault(teil,dict(P=[],N=[],UV=[],T=[],L=[],X=[],Z=[],I=[],n=0));m=len(P)
        for a,b in (('P',P),('N',N),('UV',F_[:,6:8]),('T',np.broadcast_to(np.asarray(ton,float),(m,3))),('L',np.full(m,SK.index(n))),('X',np.full(m,round(moos*255))),('Z',np.zeros(m) if nass is None else np.clip((nass+.22-P[:,1])/.3,0,1)),('I',I+q['n'])):q[a].append(b)
        q['n']+=m
    lies=lambda f:cv2.imread(f'welt_roh/{f}.png').astype(np.float32)/255;m0,m1,m2=lies('misch0'),lies('misch1'),lies('misch2');px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)])
    wald,asche,riss=m1[...,2],m0[...,0],m2[...,0];ufer=cv2.resize(np.load('welt_roh/ufer.npy').astype(np.float32),(1024,1024));strasse=cv2.distanceTransform(((m0[...,2]+m1[...,0]+m2[...,1])<.40).astype(np.uint8),cv2.DIST_L2,5)/4
    B_=np.array(BACH_OBEN+BACH);wasser=lambda x,z:float(B_[((B_[:,0]-x)**2+(B_[:,1]-z)**2).argmin(),2]);gesetzt=[];HAUS=[(q['fx'],q['fz'],max(q['b'],q['t'])*.5+q['t']*.5) for q in HAEUSER]
    def frei(x,z,r):return all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in gesetzt) and all(math.hypot(x-a,z-b)>c+r for a,b,c in HAUS) and all(math.hypot(x-a,z-b)>c+r for a,b,c in ((*[KOEHLEREI[k] for k in 'xz'],9.),(GRILL['x'],GRILL['z'],8.),(WETTER['x'],WETTER['z'],6.4),(-48.6,5.,7.),(-47.4,21.,5.5)))
    def stein(teil,x,z,g,ton,moos,arten=('basalt1','basalt2','basalt3','fels5','fels3'),nass=None,tief=.24):
        n=arten[int(rs.integers(len(arten)))];s=GR[n]*g*np.array([1,rs.uniform(.85,1.35),1]);t=np.array(ton)*rs.uniform(.85,1.15)*((.68,.66,.70) if n[:4]=='fels' else (1.7,1.68,1.72));setz(teil,n,x,boden(x,z)-tief*g,z,rs.uniform(0,360),s,rs.normal()*7,rs.normal()*7,t,moos=moos,nass=nass);gesetzt.append((x,z,g*.7))
    def streu(k,x0,x1,z0,z1,ok,abst,wie):
        n=0
        for _ in range(k*80):
            x,z=rs.uniform(x0,x1),rs.uniform(z0,z1)
            if not ok(x,z) or an(strasse,x,z)<.9 or not frei(x,z,abst):continue
            wie(x,z);n+=1
            if n>=k:break
    # am Bach entlang, im Wasser und am Ufer
    streu(46,-70,-44,-120,70,lambda x,z:-1.5<an(ufer,x,z)<1.0 and not -73<z<-60,1.3,lambda x,z:stein('fels_bach',x,z,rs.uniform(.45,1.25),(1.15,1.12,1.10),.55,nass=wasser(x,z)))
    # Aschefeld und Lavazungen
    streu(34,-40,40,-124,-72,lambda x,z:an(asche,x,z)>.4 and an(riss,x,z)<.1 and all(math.hypot(x-a,z-b)>c*.75 for a,b,c in HOCHGRAS['asche']),1.8,lambda x,z:stein('fels_nord',x,z,rs.uniform(.4,1.5)*(1.25 if rs.random()<.25 else 1),(1.05,1.0,.98),0,('basalt1','basalt2','basalt3')))
    # Wetterhuegel und Hang
    for x,z,g in ((57.4,-79.8,1.5),(59.,-82.4,1.1),(72.2,-80.6,1.7),(74.4,-74.,1.0),(55.6,-71.4,1.2),(70.4,-66.4,.9),(47.2,-45.6,1.1),(52.2,-44.4,.9),(60.8,-51.2,1.0),(26.4,-31.6,.7)):stein('fels_ost',x,z,g,(1.2,1.15,1.1),.45)
    # Steinbruch: Bloecke am Fuss der Waende
    streu(20,88,121,-34,19,lambda x,z:.25<abs(boden(x+1.2,z)-boden(x-1.2,z))+abs(boden(x,z+1.2)-boden(x,z-1.2))<2.2 and all(math.hypot(x-a,z-b)>c*.8 for a,b,c in HOCHGRAS['bruch']),1.4,lambda x,z:stein('fels_ost',x,z,rs.uniform(.6,1.5),(1.05,1.02,1.02),.12,('basalt1','basalt2','basalt3','fels5')))
    # Wald: bemooste Steine, Stuempfe, liegende Staemme
    im=lambda x,z:an(wald,x,z)>.5 and an(ufer,x,z)>1.5
    streu(17,-122,-62,-118,50,im,2.4,lambda x,z:stein('fels_wald',x,z,rs.uniform(.6,1.7),(1.05,1.08,1.02),.95))
    streu(15,-118,-60,-100,48,im,2.2,lambda x,z:(setz('holz_wald','stumpf',x,boden(x,z)+.10,z,rs.uniform(0,360),rs.uniform(.85,1.3),ton=(1.1,1.1,1.05)),gesetzt.append((x,z,.9))))
    streu(9,-114,-62,-96,44,im,3.2,lambda x,z:(setz('holz_wald','totholz',x,boden(x,z)+.18,z,rs.uniform(0,360),rs.uniform(.9,1.25),ton=(1.05,1.05,1.)),gesetzt.append((x,z,1.8))))
    for x,z,g in ((44.,-92.,70),(97.,-52.,10),(88.,-62.,140)):setz('holz_ost','totholz',x,boden(x,z)+.18,z,g,1.1)
    for x,z in ((47.,-86.),(87.,-55.),(101.,-60.),(70.,-88.),(77.5,30.),(82.,44.)):setz('holz_ost','stumpf',x,boden(x,z)+.10,z,rs.uniform(0,360),rs.uniform(.9,1.2),ton=(1.1,1.1,1.05))
    # ---- Kleinkram in der Stadt
    def stand(n,x,z,g=None,s=1.,y=0.,teil='kram',**k):
        g=rs.uniform(0,360) if g is None else g
        if n[:4]=='fass' or n=='eimer':GEFAESSE.append((n[:4],x,boden(x,z)+y,z,g,s,k.get('ton',(1,1,1))))   # selbst gebaut (orte.py), stadt.py stellt sie auf
        else:setz(teil,n,x,boden(x,z)+y,z,g,s,**k)
    M_='kram';F_='kram_nord'
    for x,z in ((-12.4,-36.3),(-11.6,-36.25),(8.55,-36.3)):stand('fass1' if x<-12 else 'fass2',x,z,teil=F_)               # Loeschwasser an der Feuerwache
    for x,z in ((-10.95,-36.35),(-10.5,-36.05),(7.95,-36.2)):stand('eimer',x,z,teil=F_,ton=(1.5,.55,.45))                    # rote Loescheimer
    for x,z,t in ((17.2,-20.2,F_),(-18.6,-28.2,F_),(18.9,-1.9+6.1,M_),(-18.9,9.9,M_),(41.35,-11.9,'kram_ost'),(36.0,24.9,'kram_ost'),(4.4,37.2,'kram_sued'),(-7.4,52.4,'kram_sued'),(-39.2,-11.4,'kram_west')):stand('hydrant',x,z,90*rs.integers(4)+rs.normal()*8,1.12,teil=t)
    for x,z,g,t in ((-19.55,-9.95,0,M_),(-19.55,-3.05,0,M_),(-19.55,5.45,0,M_),(6.1,23.55,90,M_),(13.9,23.55,90,M_),(19.55,16.6,0,M_),(19.55,8.6,0,M_),(-4.5,42.2,0,'kram_sued'),(4.5,35.4,0,'kram_sued'),(-20.4,-28.4,0,F_),(-20.4,-34.8,0,F_),(33.5,-31.6,0,'kram_ost'),(33.5,-25.4,0,'kram_ost'),(41.5,6.3,0,'kram_ost'),(41.5,12.1,0,'kram_ost'),(43.2,-9.7,90,'kram_ost'),(56.6,-6.3,90,'kram_ost')):
        stand('kasten',x,z,g+90,(1.25,1.0,1.1),teil=t,ton=(.95,.85,.75));KAESTEN.append([x,round(boden(x,z)+.36,2),z,g])
    # Marktstaende: Kisten, Koerbe, Faesser
    for n,x,z,g,s,y in (('kiste2',15.4,-11.0,70,1.,0),('kiste1',15.35,-11.0,82,1.,.45),('fass2',16.4,-9.4,None,1.,0),('fass1',17.1,-8.7,None,.92,0),('kiste1',13.4,19.9,12,1.1,0),('kiste2',7.5,20.2,85,.9,0),('kiste1',-17.7,1.4,5,1.1,0),('kiste1',-5.1,20.3,40,1.,0),('fass2',-19.3,6.5,None,1.,0),('eimer',-6.7,14.4,None,1.,0),('kiste2',18.9,18.4,3,1.,0),('fass1',19.2,1.8,None,1.,0),('fass2',19.1,2.65,None,.9,0)):stand(n,x,z,g,s,y)
    for n,x,z,g,s,y in (('fass1',-4.55,34.5,None,1.,0),('fass2',-4.6,35.35,None,.95,0),('kiste2',12.4,53.7,88,1.,0),('kiste1',12.45,53.7,70,1.,.45),('kiste1',9.0,52.9,20,1.,0),('eimer',-30.9,50.6,None,1.,0),('eimer',-31.4,50.9,None,1.,0),('fass2',-34.2,52.4,None,1.,0)):stand(n,x,z,g,s,y,'kram_sued',ton=(1.5,.55,.45) if n=='eimer' else (1,1,1))
    for n,x,z,g,s,y in (('fass1',-36.0,15.9,None,1.,0),('fass2',-35.9,24.5,None,1.,0),('kiste2',-35.7,23.4,92,1.,0),('eimer',-42.6,3.6,None,1.,0),('kiste1',-39.2,-16.6,3,1.,0),('fass2',-45.7,-49.2,None,1.,0),('kiste2',-38.2,-49.2,88,1.,0),('eimer',-91.5,-8.6,None,1.,0),('eimer',-92.0,-9.1,None,1.,0),('fass1',-96.6,-16.9,None,1.,0),('fass2',-96.7,-16.0,None,1.,0),('ofen',-96.3,-11.4,20,1.15,0)):stand(n,x,z,g,s,y,'kram_west')
    for n,x,z,g,s,y in (('kiste2',57.6,-17.9,88,1.,0),('kiste1',57.6,-17.9,75,1.,.45),('fass1',70.9,-18.1,None,1.,0),('eimer',48.2,24.2,None,1.,0),('eimer',48.7,24.5,None,1.,0),('fass1',49.4,24.2,None,1.,0),('ofen',57.6,42.6,0,1.2,0),('kiste1',94.9,-10.6,10,1.1,0),('kiste2',95.2,-8.6,70,1.,0),('fass2',98.4,-9.,None,1.,0),('ofen',96.6,-6.6,0,1.1,0),('fass2',40.9,1.6,None,1.,0),('kiste1',41.1,14.0,86,1.,0)):stand(n,x,z,g,s,y,'kram_ost',ton=(1.5,.55,.45) if n=='eimer' else (1,1,1))
    json.dump(KAESTEN,open('welt_roh/kaesten.json','w'))
    print('Kulisse',{k:sum(len(i) for i in v['I']) for k,v in S.items()})
