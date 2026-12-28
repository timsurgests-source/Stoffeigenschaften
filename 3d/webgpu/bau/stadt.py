# Ganze Stadt aus dem Lageplan: Haeuser, Kai, Kran, Pier, Leuchtturm, Siederei, Gradierwerk, Saline, Laternen, Kleinkram
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from netz import *;from plan import *;import haeuser as hs,anlagen as an,ausbau as au,packen as pk
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy')
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
def y(x,z):return KAI if -.1<x<17.1 and KAI_Z[0]<z<KAI_Z[1] else boden(x,z)
T={};LAMPEN=[];INFO={}
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);return T[n]
def lampe(M,*a,st=1.,**k):p=an.laterne(M,*a,**k);LAMPEN.append([*p,st]);return p
bau=dict(speicher=hs.speicher,fachwerk=hs.fachwerk,kate=hs.kate)
frei=dict(hafenamt=(1,0),speicher3=(0,1),fach1=(1,0),fach2=(0,1))
A=teil('reihe_a',1);B_=teil('reihe_b',2);Kt=teil('kate',3)
for i,q in enumerate(HAEUSER):
    q=dict(q);n,ty=q.pop('n'),q.pop('typ');M=A if i<4 else B_ if n!='kate1' else Kt;M.rng=np.random.default_rng(40+i*7);x,z0,z1=q.pop('x'),q.pop('z0'),q.pop('z1');f=F((x,KAI,z0),(0,0,1),(0,1,0));b=z1-z0;q.setdefault('frei',frei.get(n,(0,0)));bau[ty](M,f,b,**q)
    if ty=='speicher':
        for s in ((-1,1) if b>7.5 else (-1,)):lampe(M,*f.p(b/2+s*1.62,2.75,.02),arm=(-1,0,0),st=.75)
    elif ty=='fachwerk':lampe(M,*f.p(b*.5+.95,2.35,.02),arm=(-1,0,0),st=.6)
    else:lampe(M,*f.p(b*.5+.8,2.15,.02),arm=(-1,0,0),st=.6)
for k,qs in (('hinten_a',HINTEN[:2]),('hinten_b',HINTEN[2:])):
    M=teil(k,5)
    for i,q in enumerate(qs):
        q=dict(q);n,ty=q.pop('n'),q.pop('typ');cx,cz,d,b,t=q.pop('cx'),q.pop('cz'),math.radians(q.pop('dreh')),q.pop('b'),q.pop('t');w=v3(-math.cos(d),0,math.sin(d));u=v3(math.sin(d),0,math.cos(d));o=v3(cx,boden(cx,cz)+.05,cz)+w*t/2-u*b/2;M.rng=np.random.default_rng(90+int(cz)+60);f=F(o,u,(0,1,0));bau[ty](M,f,b,t,frei=(1,1),**q);lampe(M,*f.p(b*.5+1.5 if ty=='speicher' else b*.5+.85,2.3,.02),arm=tuple(w),st=.6)
M=teil('kirche',6);f=F((KIRCHE['front'],boden(KIRCHE['front']+4,KIRCHE['z'])+.02,KIRCHE['z']),(0,0,1),(0,1,0));hs.kirche(M,f)
for s in (-1,1):lampe(M,*f.p(s*1.75,3.1,.02),arm=(-1,0,0),st=.8)
M=teil('siederei',7);hs.siederei(M,SIEDEREI['x0'],SIEDEREI['x1'],SIEDEREI['z0'],SIEDEREI['z1'],KAI+.02);lampe(M,SIEDEREI['x0']-.02,KAI+4.05,55,arm=(-1,0,0),st=1.)
M=teil('gradier',8);an.gradierwerk(M,GRADIER['x'],GRADIER['z0'],GRADIER['z1'],2.0)
M=teil('saline',9);an.saline(M,SALINE,SALINE['h'],None);INFO['pumpen']=[]
for x,z in ((34.6,88.),(86.2,80.)):INFO['pumpen'].append(an.windpumpe(M,x,boden(x,z),z))
for i in range(SALINE['nx']):                 # Sole in den Becken: von klar nach rosa (Salzalgen, je staerker eingedampft)
    for j in range(SALINE['nz']):
        x,z=SALINE['x0']+i*SALINE['bx']+SALINE['damm'],SALINE['z0']+j*SALINE['bz']+SALINE['damm'];k=(i*.9+j*.55+M.rng.random()*.5)/5.2;c=(np.array([.10,.34,.34])*(1-k)+np.array([1.25,.36,.40])*k) if k<.7 else np.array([1.35,.42,.38]);e=.05;hh=SALINE['h']-.15
        M.quad((x+e,hh,z+SALINE['bz']-SALINE['damm']-e),(x+SALINE['bx']-SALINE['damm']-e,hh,z+SALINE['bz']-SALINE['damm']-e),(x+SALINE['bx']-SALINE['damm']-e,hh,z+e),(x+e,hh,z+e),'salz',c,extra=WASSER,teil=1.6)
M=teil('turm',10);INFO['leuchtfeuer']=an.leuchtturm(M,LEUCHTTURM['x'],LEUCHTTURM['z'],boden(LEUCHTTURM['x'],LEUCHTTURM['z']))
M=teil('pier',11);an.pier(M,PIER)
for x in (-7.5,-21.5,-35.):lampe(M,x,PIER['h'],PIER['z']+1.45)
lampe(M,PIER['x1']+.2,PIER['h'],PIER['z']-4.6,st=1.2)
M=teil('kai',12);an.kai(M,KAI,*KAI_Z);an.treppe(M,8,KAI+.02,44);INFO['haken']=an.kran(M,KRAN['x'],KRAN['z'],KAI)
for z in (-44,-36,-28,-20.5,-6.5,2.5,17.5,25,33,41):an.poller(M,.72,KAI+.03,z);an.SITZE.append([.72,KAI+.75,z])
for z in (-41,-27.5,-4.6,5.2,20.6,34.5):lampe(M,2.7,KAI,z,st=1.15)
for x,z in ((14.9,-10.9),(26,-8.9),(15.2,28.7),(33.6,24.4),(34.9,-8.3),(31.8,70.2),(58,62.7),(85.9,66.6),(8.2,52.6),(-2.1,-71.5),(-23.5,-94.3)):lampe(M,x,y(x,z),z,st=1.)
M=teil('klein',13)
for x,z,g in ((3.3,-33.5,180),(3.3,13.6,180),(3.3,28.2,180),(14.6,33.4,0)):an.bank_(M,x,KAI,z+1,g) if 0 else an.bank_(M,x,KAI,z,g)
an.marktstand(M,11.2,KAI,17.2,200,(.95,.28,.20));an.marktstand(M,10.6,KAI,22.2,170,(.30,.52,.72));an.karre(M,8.4,KAI,-22.6,72);an.karre(M,18.6,KAI+.0,57.6,20)
for i,(x,z,g) in enumerate(((5.0,-8.3,.3),(5.55,-8.0,1.7),(5.25,-8.9,.9),(15.9,-24.3,.2),(16.0,-23.4,.1),(15.3,-23.8,1.5),(19.2,52.2,1.2),(19.6,53.0,.4),(20.0,52.2,2.2))):an.sack(M,x,y(x,z),z,g)
for x,z,g in ((5.3,-8.35,.6),(15.75,-23.85,.8),(19.6,52.5,.2)):an.sack(M,x,y(x,z)+.24,z,g)
for x,z in ((1.5,-35.1),(1.6,3.6),(1.5,18.6),(-13.,9.0),(-39.5,8.2)):an.tauwerk(M,x,(KAI if x>0 else PIER['h']),z)
an.netzgestell(M,5.6,KAI,34.6,8);an.netzgestell(M,-2.,boden(-2.,57.5),57.5,-24,l=4.4)
for x,z,g,f_,s in ((-5.2,63.4,20,(.36,.52,.66),9),(-1.6,67.6,-28,(1.2,.42,.28),-8),(3.5,58.6,70,(.95,.92,.82),7)):an.ruderboot(M,(x,boden(x,z)-.02,z),g,f_,schief=s)
MZ=lambda p:[(x,boden(x,z)-.02,z) for x,z in p]
def fein(p,l=2.4):
    o=[p[0]]
    for a,b in zip(p,p[1:]):n=max(1,round(math.hypot(b[0]-a[0],b[1]-a[1])/l));o+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    return o
for p in ([(40.4,-9.2),(40.2,8.),(39.8,22.5)],[(39.6,30.),(33.4,45.2),(27.,47.4)],[(41.,-14.2),(49.,-15.),(53.5,-20.5)],[(56.,-17.4),(88.,-17.2),(90.,-34.6),(56.,-34.8),(55.8,-30.)],[(14.6,-54.),(8.,-62.),(1.,-70.),(-6.,-78.)]):an.mauer(M,MZ(fein(p)))
# --- Gescannte Modelle (Schiffe, Klippen, Felsen, Kleinkram); S = Teile fuer scan.netz
from scan_tex import K as SK,G as SG
_c={}
def scan(n):
    if n not in _c:k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();_c[n]=(np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8),np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
S={}
def setz(teil_,n,x,y_,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),spiegel=False,mitte=None,folgt=False): # dreh um y (Grad), ax/az = Kippung um x/z vor dem Drehen
    F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
    if n=='klippe':P[:,1]=np.where(P[:,1]>7.6,7.6+(P[:,1]-7.6)*.3,P[:,1])                    # Buckel am Rand abflachen
    if n[:4]=='fass':P-=np.array([(P[:,0].min()+P[:,0].max())/2,0,(P[:,2].min()+P[:,2].max())/2])          # die beiden Faesser stehen im Scan neben dem Nullpunkt
    if mitte is not None:P-=np.array(mitte)
    if spiegel:P[:,0]*=-1;N[:,0]*=-1;I=I[:,::-1]
    def rot(a,i,j,V):c,q=math.cos(math.radians(a)),math.sin(math.radians(a));V=V.copy();a_,b_=V[:,i].copy(),V[:,j].copy();V[:,i]=c*a_-q*b_;V[:,j]=q*a_+c*b_;return V
    for a,i,j in ((ax,1,2),(az,0,1),(dreh,2,0)):
        if a:P=rot(a,i,j,P);N=rot(a,i,j,N)
    st=np.asarray(s,float);P=P*st+np.array([x,y_,z])
    if folgt:P[:,1]+=np.array([boden(a,b) for a,b in P[:,[0,2]]])-boden(x,z)      # Felsplatten schmiegen sich dem Boden an
    l=SK.index(n) if n in SK else SG.index(n)
    q=S.setdefault(teil_,dict(P=[],N=[],UV=[],T=[],L=[],I=[],n=0));q['P'].append(P);q['N'].append(N);q['UV'].append(F_[:,6:8]);q['T'].append(np.broadcast_to(np.asarray(ton,float),(len(P),3)));q['L'].append(np.full(len(P),l));q['I'].append(I+q['n']);q['n']+=len(P)
rs=np.random.default_rng(77)
sx,sz=SCHIFF['x'],SCHIFF['z']
for t_,n in (('gross_rumpf','gross_rumpf'),('gross_oben','gross_takel'),('gross_segel','gross_segel')):setz(t_,n,sx,.05,sz,180)
for t_,n in (('mittel','mittel_rumpf'),('mittel','mittel_takel'),('mittel','mittel_segel')):setz(t_,n,-66.,.0,-31.,-28)
def taue(n,x,y_,z,dreh):                                           # Mittellinien der Taue in Weltlage: [Radius, x,y,z, ...]
    c,q=math.cos(math.radians(dreh)),math.sin(math.radians(dreh));aus=[]
    for t in json.load(open(f'scan_roh/{n}_taue.json')):
        P=np.array(t[1:]).reshape(-1,3);a,b=P[:,2].copy(),P[:,0].copy();P[:,2]=c*a-q*b;P[:,0]=q*a+c*b;aus.append([t[0],*np.round(P+np.array([x,y_,z]),3).ravel().tolist()])
    return aus
json.dump(dict(schiff=taue('gross_takel',sx,.05,sz,180),fern=taue('mittel_takel',-66.,0.,-31.,-28)),open('fertig/taue.json','w'),separators=(',',':'))
# Klippen entlang der Landzunge
kp=[np.array(p,float) for p in KAP];kl=np.cumsum([0]+[np.linalg.norm(b-a) for a,b in zip(kp,kp[1:])])
def kap(s_):i=int(np.clip(np.searchsorted(kl,s_)-1,0,len(kp)-2));t=(s_-kl[i])/(kl[i+1]-kl[i]);return kp[i]*(1-t)+kp[i+1]*t
KH=np.load('welt_roh/h_ohne.npy')                                  # Gelaende ohne den Anstieg zur Felskante (gelaende.py)
for (a,b,aus,sp) in ((9,43,.9,True),(40,77,2.2,False),(74,118.5,2.6,True)):
    A_,B2=kap(a),kap(b);sehne=np.linalg.norm(B2-A_);u=(A_-B2)/sehne;o=np.array([-u[1],u[0]]);sc=sehne/38.5;M_=(A_+B2)/2;w=max((kap(q)-M_)@o for q in np.linspace(a,b,9));c=M_+o*(w*.55+aus-1.4*sc)
    ha,hb=(boden(*(kap(q)-o*4.5),KH) for q in (a+4,b-4));neig=math.degrees(math.atan2(ha-hb,sehne-8));sy=max(sc*.8,(max(ha,hb)+1.1)/7.8);y0=(ha+hb)/2-7.8*sy-.15;setz('klippen','klippe',c[0],y0,c[1],math.degrees(math.atan2(-u[1],u[0])),(sc,sy,sc),az=neig,ton=(1.42,1.28,1.08),spiegel=sp)
    print('Klippe',np.round(c,1),'Mass',round(sc,2),'Hoehe',round(ha,1),round(hb,1),'y0',round(y0,1))
def kappen(q):                                                     # Klippen nie hoeher als die Kante der Landzunge
    P=np.concatenate(q['P']);N=np.concatenate(q['N']);ss_=np.linspace(0,118,473);K=np.array([kap(a) for a in ss_]);E=[]
    for a in ss_:
        d=kap(min(a+1,118))-kap(max(a-1,0));d/=np.linalg.norm(d);o=np.array([d[1],-d[0]]);E.append(np.mean([boden(*(kap(a)-o*i),KH) for i in (3.2,4.5,6.)]))
    E=np.convolve(np.pad(E,12,mode='edge'),np.ones(25)/25,'valid');j=np.concatenate([np.argmin(((p[:,None,[0,2]]-K[None])**2).sum(2),1) for p in np.array_split(P,40)]);g=E[j]-.35;u=np.maximum(P[:,1]-g,0);P[:,1]=np.where(u>0,g+.45*(1-np.exp(-u/.45)),P[:,1]);k=np.clip(u/.9,0,1)[:,None];N=N*(1-k)+np.array([0,1,0])*k;q['N']=[N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)];q['P']=[P]
kappen(S['klippen'])
for s_ in np.arange(1.5,118,3.4):
    p=kap(s_);q=kap(min(s_+1,118));d_=(q-p)/max(1e-6,np.linalg.norm(q-p));o=np.array([d_[1],-d_[0]]);a=rs.uniform(1.6,5.2) if s_>9 else rs.uniform(.6,2.4);c=p+o*a;n=['fels5','fels5','fels2','fels3'][int(rs.integers(4))];g_=rs.uniform(.65,1.25)*(1 if n=='fels5' else .62);setz('felsen_n',n,c[0],min(max(boden(*c),-1.5),.7)-.32*g_,c[1],rs.uniform(0,360),(g_,g_*rs.uniform(.95,1.5),g_),ton=np.array((1.25,1.18,1.05))*rs.uniform(.85,1.1))
for x,z,n,g_ in ((-6,49.5,'fels5',.9),(-9.5,55.,'fels5',1.2),(-12,57.,'fels3',.7),(-19,83,'fels5',1.1),(-22,87,'fels2',.7),(3.2,47.2,'fels5',.7),(-34.5,-90.5,'fels5',.8),(-25.,-103.,'fels3',.6),(-38.,-101.,'fels5',1.),(12.,-60.,'fels5',.8),(20.,-70.,'fels3',.7),(-4,-76,'fels5',.9),(33.,-61.,'fels2',.6),(78,34,'fels3',.7),(61,42,'fels5',.9)):setz('felsen_n' if z<0 else 'felsen_s',n,x,boden(x,z)-(.17 if n=='fels5' else .13)*g_,z,rs.uniform(0,360),g_,ton=(1.2,1.14,1.02),folgt=True)
# Fracht und Kleinkram
def stand(n,x,z,g=None,s=1.,h_=0.,**k):setz('kram',n,x,(PIER['h'] if x<-.4 and 6<z<13 else y(x,z))+h_,z,rs.uniform(0,360) if g is None else g,s,**k)
for x,z in ((4.1,-10.7),(4.9,-10.35),(4.45,-9.75),(15.7,-21.7),(16.2,-22.4),(15.5,-22.6),(20.7,50.5),(21.2,51.2),(19.9,60.9),(20.6,61.0),(-44.,6.4),(-44.8,6.9),(-13.,11.2),(12.9,16.6),(13.7,16.3),(33.2,42.0),(16.3,-34.3),(28.2,-9.4),(28.9,-9.6)):stand(('fass1','fass2')[int(rs.integers(2))],x,z,ton=np.array((1.25,1.18,1.1))*rs.uniform(.8,1.15))
for x,z,g in ((3.4,-9.0,20),(3.1,-10.2,75),(16.0,-23.4 +4.6,10)):setz('kram','fass2',x,KAI+.36,z,g,1.,ax=90,ton=(1.2,1.12,1.05),mitte=(0,.45,0))
for x,z,g in ((-44.2,7.8,10),(2.1,-24.5,80),(2.2,-23.2,95),(15.9,-26.0,2),(16.1,6.0,88),(12.6,23.4,14),(16.1,20.8,3)):stand('kiste1',x,z,g,1.25)
for x,z,g in ((2.9,-23.9,12),(-45.4,8.3,95),(9.3,23.6,100),(15.8,-27.4,178)):stand('kiste2',x,z,g,1.)
stand('kiste1',2.15,-23.85,84,1.2,.36);stand('kiste1',-44.1,7.75,22,1.1,.38);stand('eimer',-13.6,11.3);stand('eimer',19.4,34.0);stand('eimer',7.6,20.1);stand('truhe',15.8,-42.2,-90,1.15);stand('kanone',2.6,-46.3,-84,1.1);setz('kram','kanone',-39.5,boden(-39.5,-94.)-.02,-94.,-70,1.1)
setz('kram','ring',16.9,KAI+1.75,-37.0,-90);setz('kram','ring',-25.1+.0,2.2,11.98,0)
setz('boje','boje',0,0,0,0,1.25)
# Laufplanke und Leinen
f=F((sx+.6,PIER['h']+.02,7.98),ein(v3(-5.2,1.86,-.10)),ein(v3(1.86,5.2,0)));M=T['pier'];M.kasten(f,0,5.5,-.05,0,0,.86,'planken_grau',(1.05,1.,.92),fase=.008,ohne='',teil=1.6)
for i in range(11):M.kasten(f,.3+i*.46,.36+i*.46,0,.03,.04,.82,'balken',(.9,.85,.78))
for s_ in (.04,.82):
    for i in (0,2.7,5.4):M.balken(f.p(i,0,s_),f.p(i,.95,s_),.05,.05,tint=(.9,.85,.78))
    M.rohr([f.p(q,.9-.10*math.sin(math.pi*((q%2.7)/2.7)),s_) for q in np.linspace(0,5.4,13)],.016,'reet',(1.6,1.4,1.05),n=5)
def leine(a,b,d,r=.03):a,b=np.array(a,float),np.array(b,float);T['pier'].rohr([a*(1-t)+b*t-v3(0,d*4*t*(1-t),0) for t in np.linspace(0,1,12)],r,'reet',(1.45,1.25,.95),n=6)
leine((sx-14.5,3.9,sz+1.0),(PIER['x1']+4.6,PIER['h']+.35,8.05),.5);leine((sx+11.6,4.6,sz+2.4),(-3.9,PIER['h']+.35,8.05),.55);leine((sx+11.2,4.2,sz-1.8),(.75,KAI+.6,-6.5),1.1)
# --- Ausbau zum vollstaendigen Spiel. vor_<Auftrag> / nach_<Auftrag>: sichtbar, solange der Auftrag offen bzw. sobald er geloest ist
M=teil('ausbau',30);au.laborschild(M,F((17,KAI,HAEUSER[5]['z0']),(0,0,1),(0,1,0)),HAEUSER[5]['z1']-HAEUSER[5]['z0'])
hx,hz=HERD;kessel=au.herd(M,hx,KAI,hz,0);LAMPEN.append([hx-.95,KAI+.42,hz,.55]);au.aufsteller(M,9.2,KAI,10.6,14,['HEUTE','SUPPE']);tf=au.rahmen(11.3,KAI,10.55,0);au.tisch(M,tf,1.25,.70,.80)
for i in range(9):M.dreh((12.55+(i%3)*.17+(i//3%2)*.08,KAI+.09+i//3*.155,hz-.42),[(.0,0),(.085,0),(.085,.62),(.0,.62)],9,'balken',np.array((1.1,1.,.9))*M.rng.uniform(.8,1.1),achse=(0,0,1),glatt=False)
bx,bz=BRUNNEN;by=boden(bx,bz);au.brunnen(M,bx,by+.02,bz,35);bq=au.rahmen(bx,by+.02,bz,35);lampe(M,*bq.p(.96,2.02,0),arm=tuple(bq.u*.45),st=.36);au.anker_gross(M,ANKER[0],boden(*ANKER)-.02,ANKER[1],200,s=1.12);au.haltestelle(M,18.5,y(18.5,24.7),24.7,0)
for x,z,g,t_,a_ in TAFELN:au.schautafel(M,x,boden(x,z),z,g,t_,a_)
B7=teil('bus',31);p0,p1=v3(BUS['x'],boden(BUS['x'],BUS['z']),BUS['z']),v3(BUS['x']-6.8,boden(BUS['x']-6.8,BUS['z']),BUS['z']);bf=F(p0,p1-p0,(0,1,0));bf=F(p0,bf.u,np.cross(np.cross(bf.u,v3(0,1,0)),bf.u));au.bus(B7,bf)
for s_ in (-1,1):LAMPEN.append([*bf.p(6.62,1.0,s_*.74).tolist(),.32])
def neben(x,z,dx=0.,dz=0.):return x+dx,y(x+dx,z+dz),z+dz
M=teil('vor_m1',40);au.haufen(M,*neben(12.4,-12.7),.85,.40,'sand',(1.85,1.45,.16),3,extra=au.SPAN);an.sack(M,*neben(13.5,-12.3),.5);au.haufen(M,*neben(13.15,-12.75),.34,.10,'kiesel',(.42,.44,.50),5)
M=teil('nach_m1',41);au.kiste(M,*neben(12.2,-12.6),8,.86,.62,.46,('sand',(1.9,1.5,.16)));au.kiste(M,*neben(13.35,-12.7),-6,.86,.62,.46,('kiesel',(.34,.36,.42)))
kx,kz=3.9,53.5
M=teil('vor_m2',42);au.sandburg(M,kx,boden(kx,kz),kz,-30,1.15,voll=False);au.haufen(M,3.3,boden(3.3,56.0)-.02,56.0,.85,.42,'sand',(.95,.86,.68),8);au.steinchen(M,3.3,0,56.0,.80,46,9,boden=lambda a,b:boden(a,b)+.40*max(0,1-math.hypot(a-3.3,b-56.)/.85)**.8-.02)
M=teil('nach_m2',43);au.sandburg(M,kx,boden(kx,kz),kz,-30,1.35);au.haufen(M,2.9,boden(2.9,56.1)-.02,56.1,.60,.32,'sand',(1.05,.95,.75),8);au.haufen(M,4.2,boden(4.2,56.3)-.02,56.3,.50,.20,'kiesel',(1.05,1.,.95),9);au.steinchen(M,4.2,0,56.3,.55,22,9,boden=lambda a,b:boden(a,b)+.17*max(0,1-math.hypot(a-4.2,b-56.3)/.5)**.8-.02)
M=teil('vor_m3',44);au.kiste(M,*tf.p(.30,.80,0),0,.40,.30,.16)
for u_ in (-.42,-.14):au.schale(M,tf.p(u_,.80,-.12+.05*u_))
M=teil('nach_m3',45);au.kiste(M,*tf.p(.36,.80,-.05),0,.40,.30,.16,('salz',(1.25,1.25,1.28)));au.suppe(M,kessel);au.kelle(M,kessel)
for u_,w_ in ((-.46,-.16),(-.18,-.02),(-.44,.16),(.10,.18)):au.schale(M,tf.p(u_,.80,w_),inhalt=(.36,.16,.045))
M=teil('vor_m5',46);px,ph,pz=-46.4,PIER['h'],8.6;M.add([v3(px,ph+.27,pz)]+[v3(px+math.cos(a)*.145,ph+.27,pz+math.sin(a)*.145) for a in np.linspace(0,2*math.pi,14,endpoint=False)],(0,1,0),[(0,0)]*15,sum([[0,(i+1)%14+1,i+1] for i in range(14)],[]),'putz',(.05,.045,.03),extra=au.LACK)
M=teil('nach_m5',47)
for dx,dz,s_ in ((0,0,1.),(.30,.12,.8)):M.dreh((px+dx,ph,pz+dz),[(.0,.0),(.12*s_,.0),(.135*s_,.05),(.135*s_,.26*s_),(.06*s_,.35*s_),(.045*s_,.42*s_),(.055*s_,.44*s_),(0,.44*s_)],16,'putz',(.85,.50,.05),extra=au.LACK);M.dreh((px+dx,ph+.43*s_,pz+dz),[(.04*s_,0),(.045*s_,.05),(0,.06)],8,'balken',(1.3,1.,.8))
ox,oz=33.75,-7.35
M=teil('vor_m6',48);au.brunnenwasser(M,bx,by,bz,(.50,.32,.13),0);au.haufen(M,31.2,boden(31.2,-5.2)-.02,-5.2,.62,.24,'sand',(.80,.70,.52),12);au.haufen(M,ox,boden(ox,oz)-.02,oz,.40,.14,'sand',(.74,.64,.48),13)
M=teil('nach_m6',49);au.brunnenwasser(M,bx,by,bz,(.16,.62,.78))
M=teil('vor_m7',50);au.haufen(M,*neben(18.1,53.4),1.15,.72,'salz',(1.16,1.14,1.10),15,extra=au.KORN)
M=teil('nach_m7',51);au.haufen(M,*neben(18.1,53.4),1.10,.80,'salz',(1.22,1.22,1.24),15);au.haufen(M,*neben(17.1,54.5),.42,.18,'sand',(1.,.9,.7),16)
sf=au.rahmen(12.6,KAI,-41.7,30);M=teil('vor_fin',52);M.dreh(sf.p(0,0,0),[(.36,0),(.40,.02),(.47,.42),(.44,.42),(.42,.30)],18,'planken',(.9,.78,.68));[M.dreh(sf.p(0,0,0),[(r_,h_),(r_+.012,h_+.04)],18,'eisen',(.5,.5,.55)) for r_,h_ in ((.412,.07),(.456,.32))];M.add([sf.p(0,.34,0)]+[sf.p(math.cos(a)*.435,.335,math.sin(a)*.435) for a in np.linspace(0,2*math.pi,18,endpoint=False)],(0,1,0),[(0,0)]*19,sum([[0,(i+1)%18+1,i+1] for i in range(18)],[]),'putz',(.085,.058,.034),extra=au.LACK)
M=teil('nach_fin',53);au.tisch(M,sf,1.1,.55,.72)
for u_,la,c_ in ((-.36,'kiesel',(.34,.36,.42)),(0,'sand',(1.05,.95,.75)),(.36,'salz',(1.25,1.25,1.28))):au.schale(M,sf.p(u_,.72,.06),.13);au.haufen(M,*sf.p(u_,.76,.06),.105,.075,la,c_,17)
M.dreh(sf.p(0,.72,-.17),[(.0,0),(.075,.0),(.08,.03),(.03,.05),(.018,.10),(.03,.14),(.085,.18),(.105,.26),(.11,.34),(.10,.34),(.075,.20),(0,.17)],20,'eisen',(1.0,.70,.24),extra=au.BLANK)
for (z0_,z1_) in ((-41,-39.8),(-27.5,-32.),(-27.5,-24.4),(-4.6,-6.4),(5.2,1.4),(5.2,10.9),(20.6,16.6),(20.6,21.8)):au.wimpel(M,(2.75,KAI+3.35,z0_),(16.95,8.1,z1_),.95)
# --- bewegte Einzelteile
Rm=teil('rotor',20);an.rotor(Rm);Bo=teil('boot',21);an.ruderboot(Bo,(0,-.16,0),0,(.30,.50,.62));Bp=teil('boot2',22);an.ruderboot(Bp,(0,-.16,0),0,(1.25,.40,.26))
for n_,x_,z_,g_ in (('vor_m4s',-12.2,9.2,70),('vor_m4s',-14.5,10.9,10)):setz(n_,'eimer',x_,PIER['h']+.15,z_,g_,1.,ax=88)
setz('nach_m4s','eimer',-12.2,PIER['h'],9.3,20)
for x_ in (-12.1,-11.35):setz('nach_m4s','fass1',x_,PIER['h'],11.15,40*x_,ton=(1.1,1.2,1.35))
setz('vor_m5s','eimer',px,PIER['h'],pz,30);setz('vor_m6s','eimer',34.55,boden(34.55,-6.35),-6.35,30);setz('nach_m6s','eimer',34.55,boden(34.55,-6.35),-6.35,30)
for n_,c_,a_ in (('vor_m6',(.50,.32,.13),0),('nach_m6',(.16,.62,.78),au.WASSER)):M=T[n_];c0=v3(34.55,boden(34.55,-6.35)+.25,-6.35);M.add([c0]+[c0+v3(math.cos(a)*.145,0,math.sin(a)*.145) for a in np.linspace(0,2*math.pi,14,endpoint=False)],(0,1,0),[(0,0)]*15,sum([[0,(i+1)%14+1,i+1] for i in range(14)],[]),'putz',c_,extra=a_)
FREI=('rotor','boot','boot2','s:boje');wechsel=lambda k:'vor' if 'vor_' in k else 'nach' if 'nach_' in k else '';D={k:m.daten() for k,m in T.items()}
for k,q in S.items():D['s:'+k]=dict(P=np.concatenate(q['P']).astype(np.float32),N=np.concatenate(q['N']).astype(np.float32),UV=np.concatenate(q['UV']).astype(np.float32),T=np.concatenate(q['T']).astype(np.float32),L=np.concatenate(q['L']),X=np.zeros(q['n']),I=np.concatenate(q['I']))
print('gebaut',round(time.time()-t0,1),'s; Dreiecke',{k:len(d['I']) for k,d in D.items()},'Laternen',len(LAMPEN))
# --- Verschattung: Szene aus Stadt + Boden + Kaiflaeche
def bodennetz():
    s=h[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel();I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I
KP=np.array([[.3,KAI,-48],[17.2,KAI,-48],[17.2,KAI,44],[.3,KAI,44]]);KI=np.array([[0,2,1],[0,3,2]])
FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k)]+[bodennetz(),(KP,KI)]
def rechne(a):
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];return k,*pk.himmelsicht(s,P,N),pk.lampenlicht(s,P,N,LAMPEN)
rechne.s={}
if __name__=='__main__':
    auf=[]
    for k,d in D.items():
        if k in FREI:continue
        P=pk.innen(d['P'],d['I'],N=d['N']);n=len(P)
        for a in range(0,n,9000):auf.append(((k,a),P[a:a+9000],d['N'][a:a+9000]))
    # Boden: 0,25-m-Raster in der Naehe von Bauten
    g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);Hh=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_LINEAR);kai=(X>.2)&(X<17.2)&(Z>-48)&(Z<44);Hh=np.where(kai,KAI,Hh)
    nah=np.zeros((1024,1024),np.uint8)
    for k,d in D.items():
        if k not in FREI and not wechsel(k):p=d['P'];nah[np.clip(((p[:,2]+128)*4).astype(int),0,1023),np.clip(((p[:,0]+128)*4).astype(int),0,1023)]=1
    nah=cv2.dilate(nah,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45)))>0
    for l in LAMPEN:nah|=(X-l[0])**2+(Z-l[2])**2<196
    nah&=Hh>-1.2;zi,xi=np.where(nah);gx,gz=np.gradient(Hh,.25)[::-1];gx=np.where(kai,0,gx);gz=np.where(kai,0,gz);bn=np.stack([-gx[zi,xi],np.ones(len(zi)),-gz[zi,xi]],1);bn/=np.linalg.norm(bn,axis=1,keepdims=True);bp=np.stack([X[zi,xi],Hh[zi,xi]+.03,Z[zi,xi]],1)
    for a in range(0,len(bp),20000):auf.append((('boden',a),bp[a:a+20000],bn[a:a+20000]))
    with Pool(4) as p:erg=dict((k,(a,g_,e)) for k,a,g_,e in p.imap_unordered(rechne,auf,chunksize=1))
    ao=np.ones(len(bp),np.float32);la=np.zeros(len(bp),np.float32)
    for (k,a),(x,g_,e) in erg.items():
        if k=='boden':ao[a:a+len(x)]=x;la[a:a+len(x)]=e
        else:d=D[k];d.setdefault('A',np.ones(len(d['P']),np.float32))[a:a+len(x)]=x;d.setdefault('E',np.zeros(len(d['P']),np.float32))[a:a+len(x)]=e;d.setdefault('G',np.ones(len(d['P']),np.float32))[a:a+len(x)]=g_
    for k,d in D.items():
        if 'G' in d:n_=(d['G']<.5).sum();d['A']=pk.fuellen(d['I'],d['A'],d.pop('G'));print(k,'gefuellt',n_,end='; ')
    sA=np.ones((1024,1024),np.float32);sL=np.zeros((1024,1024),np.float32);sA[zi,xi]=ao;sL[zi,xi]=la;sA=cv2.GaussianBlur(sA,(3,3),.7)
    if os.path.exists('welt_roh/baumschatten.npy'):sA*=np.load('welt_roh/baumschatten.npy')
    os.makedirs('fertig/gelaende',exist_ok=True);cv2.imwrite('fertig/gelaende/schatten.webp',(np.dstack([np.zeros_like(sA),np.sqrt(np.clip(sL,0,1)),np.clip(sA,0,1)])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[[round(float(v),3) for v in q] for q in an.SITZE],schlote=hs.SCHLOTE,lampen=[[round(float(v),3) for v in l] for l in LAMPEN],**INFO),open('fertig/stadt.json','w'));print('fertig',round(time.time()-t0,1),'s; Boden',len(bp),'AO',round(float(ao.min()),2),round(float(ao.mean()),2),'Lampe max',round(float(la.max()),2))
