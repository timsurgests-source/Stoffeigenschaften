# Eingescannte Modelle (Poly Haven, CC0) aufstellen: Felsbloecke, Baumstuempfe, Totholz, Faesser, Kisten, Koerbe, Vasen, Eimer
# S = Teile fuer scan.netz ("fels..." bekommt den Fels-Stoff); X = Bewuchs (0 bis .8 Moos, 1 = Schneehaube), Z = Naesse (0..1)
import numpy as np,json,math,cv2,os,re
from plan import *
from scan_tex import LAGE,ATLAS
import sizilien as sz
_c={}
def scan(n):
    if n not in _c:
        k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();F=np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8).copy()
        if n in ATLAS:F[:,6:8]=(np.clip(F[:,6:8],0,1)+ATLAS[n])*.5
        _c[n]=(F,np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3),k)
    return _c[n]
# mittlere Groesse der Steine im Scan auf etwa 1 m bringen; Farbton der beiden Steine aus dem Salzhafen an die uebrigen angleichen
GR=dict(block1=11.,block2=5.,block3=.68,fels5=.62,fels3=.36,rundling=.80);TON=dict(fels5=(1.80,2.15,3.1),fels3=(2.15,2.55,3.3))
BERG,LAVA_T,KALK_T,WALD_T,SCHNEE_T=(1.10,1.00,.90),(.26,.245,.265),(3.5,3.55,3.4),(.92,.95,.86),(1.0,1.02,1.08)      # Gestein je Gegend: graubrauner Fels, schwarze Lava, heller Kalk, Waldstein, Stein im Schnee
def belegt(T,boden):                               # wo stehen schon Bauten und Kleinkram? 0,25-m-Raster, aus den Netzen der Stadt
    B=np.zeros((1024,1024),np.uint8)
    for k,m in T.items():
        d=m.daten();P,I=d['P'],d['I']
        if not len(P):continue
        for c in (P,P[I].mean(1)):
            i=np.clip(((c[:,0]+128)*4).astype(int),0,1023);j=np.clip(((c[:,2]+128)*4).astype(int),0,1023);y=c[:,1]-H_RASTER[j,i];g=(y>.12)&(y<2.6);B[j[g],i[g]]=1
    return B
def waende():                                      # alle Hauswaende: Name, Seite, linke Ecke (von aussen gesehen), Richtung nach rechts, Richtung nach aussen, Laenge
    for h in HAEUSER:
        g=math.radians(h['g']);n=np.array((-math.cos(g),math.sin(g)));u=np.array((n[1],-n[0]));o=np.array((h['fx'],h['fz']))-u*h['b']/2;b,t=h['b'],h['t']
        yield h['n'],'vorn',o,u,n,b
        yield h['n'],'rechts',o+u*b,-n,u,t
        yield h['n'],'links',o-n*t,n,-u,t
        yield h['n'],'hinten',o+u*b-n*t,-u,-n,b
def kulisse(S,boden,h,T,frei_von=()):
    global H_RASTER
    g_=(np.arange(1024)+.5)/4-128;X_,Z_=np.meshgrid(g_,g_);H_RASTER=cv2.remap(h.astype(np.float32),((X_+128)*4).astype(np.float32),((Z_+128)*4).astype(np.float32),cv2.INTER_LINEAR)
    px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)]);klein=lambda A:cv2.resize(A.astype(np.float32),(1024,1024),interpolation=cv2.INTER_AREA);lies=lambda f:cv2.imread(f'welt_roh/{f}.png').astype(np.float32)/255;m0,m1,m2=lies('misch0'),lies('misch1'),lies('misch2')
    asche,wald,schnee=(cv2.resize(a,(1024,1024)) for a in (m0[...,2],m1[...,0],m2[...,1]));ufer,bach,lava=(klein(np.load(f'welt_roh/{f}.npy')) for f in ('ufer','bach','lava'))
    B=belegt({k:m for k,m in T.items() if k not in frei_von and k!='kalkwasser'},boden);nah=lambda A:cv2.distanceTransform(1-A,cv2.DIST_L2,5)/4;bau=nah(cv2.morphologyEx(B,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)));ohne=B.copy()
    for w in HAEUSER:                              # Kleinkram vor den Waenden zaehlt, die Waende selbst nicht
        Q=[(o+n*.24-u*.24 if i%2==0 else o+n*.24+u*(l+.24)) for nn,s_,o,u,n,l in waende() if nn==w['n'] for i in (0,1) if s_ in('vorn','hinten')];cv2.fillConvexPoly(ohne,np.array([[(q[0]+128)*4,(q[1]+128)*4] for q in Q],np.int32),0)
    ohne=nah(ohne);gz,gx=np.gradient(H_RASTER,.25);hang=np.hypot(gx,gz)                                                             # Steigung; fuss = steht am Fuss einer Wand (oben: Kante einer Stufe)
    weit=cv2.dilate(H_RASTER,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)));fuss=((weit-H_RASTER)>2.6)&(cv2.blur(hang,(5,5))<.75);weg=np.zeros((1024,1024),np.uint8)
    for w in WEGE:cv2.polylines(weg,[np.array([[(q[0]+128)*4,(q[1]+128)*4] for q in linienzug(w)],np.int32)],False,1,int(max(1,round(w['b']*8))))
    x0,x1,z0,z1=DORFPLATZ;weg[px(z0):px(z1),px(x0):px(x1)]=1;weg=nah(weg);S_=np.array(BACH+BACH_OBEN);rs=np.random.default_rng(77)
    wasser=lambda x,z:Y_SEE if ((x-SEE[0])/SEE[2])**2+((z-SEE[1])/SEE[3])**2<1.2 else float(S_[((S_[:,0]-x)**2+(S_[:,1]-z)**2).argmin(),2])
    ort=open(os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','src','orte.js'),encoding='utf-8').read();gesetzt=[(float(x),float(z),2.6 if t[:2]=='sp' else 1.3) for t,x,z in re.findall(r"\{((?:sp|id|n):'[^']+')[^{}]*?x:(-?[\d.]+),z:(-?[\d.]+)",ort)]      # Plaetze der Leute, Stoffmon, Truhen bleiben frei
    gesetzt.append((ARENA['x'],ARENA['z'],21.))                                                                                    # Buehne und Raenge der Arena
    if os.path.exists('welt_roh/staemme.json'):gesetzt+=[(x,z,r+.15) for x,z,r in json.load(open('welt_roh/staemme.json'))]
    def setz(teil,n,x,y,z,dreh=0.,s=1.,ax=0.,az=0.,ton=(1,1,1),mitte=None,moos=0.,nass=None):   # dreh um y (Grad), ax/az = Kippung vor dem Drehen, nass = Wasserhoehe
        F_,I,k=scan(n);P,N=F_[:,:3].astype(float).copy(),F_[:,3:6].astype(float).copy()
        if n in ('fass3','besen','korb','giesskanne','holzeimer','vase','katzenstein','weinfass','krug'):P-=np.array([(P[:,0].min()+P[:,0].max())/2,P[:,1].min(),(P[:,2].min()+P[:,2].max())/2])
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
    def stein(teil,x,z,g,ton=BERG,moos=0.,arten=('block1','block2','block3','fels5','fels3','rundling'),nass=None,tief=.24):
        n=arten[int(rs.integers(len(arten)))];s=GR[n]*g*np.array([1,rs.uniform(.85,1.35),1]);t=np.array(TON.get(n,(1,1,1)))*rs.uniform(.84,1.14)*np.array(ton);setz(teil,n,x,boden(x,z)-tief*g,z,rs.uniform(0,360),s,rs.normal()*7,rs.normal()*7,t,moos=moos,nass=nass);gesetzt.append((x,z,g*.62))
    def streu(k,x0,x1,z0,z1,passt,abst,wie):
        n=0
        for _ in range(k*90):
            x,z=rs.uniform(x0,x1),rs.uniform(z0,z1)
            if not passt(x,z) or not ok(x,z,abst):continue
            wie(x,z);n+=1
            if n>=k:break
        return n
    BL=('block1','block2','block3','fels5');RU=('fels5','fels3','rundling');an_f=lambda x,z:bool(fuss[px(z),px(x)]) and an(ufer,x,z)>1. and an(lava,x,z)>2. and an(schnee,x,z)<.3
    # Felswand der Mine und steile Haenge: grosse Bloecke dicht an der Wand, davor kleinere
    streu(34,-6,48,-112,-76,an_f,.9,lambda x,z:stein('fels_berg',x,z,rs.uniform(.7,1.8),arten=BL));streu(40,-6,48,-112,-74,an_f,.3,lambda x,z:stein('fels_berg',x,z,rs.uniform(.2,.55),arten=BL,tief=.12))
    streu(26,-122,122,-122,-34,an_f,1.1,lambda x,z:stein('fels_berg',x,z,rs.uniform(.5,1.5),moos=.25,arten=BL))
    # Vulkanfeld: schwarze Lavabrocken in der Asche, dicht um den Lavateich
    im_a=lambda x,z:an(asche,x,z)>.6 and an(lava,x,z)>.7
    streu(26,46,122,-122,-40,im_a,1.2,lambda x,z:stein('fels_vulkan',x,z,rs.uniform(.6,1.9),LAVA_T,arten=BL));streu(70,46,122,-122,-40,im_a,.4,lambda x,z:stein('fels_vulkan',x,z,rs.uniform(.16,.5),LAVA_T,arten=('block1','block2','fels5'),tief=.12))
    streu(30,82,116,-120,-72,lambda x,z:.5<an(lava,x,z)<3.2,.5,lambda x,z:stein('fels_vulkan',x,z,rs.uniform(.35,1.0),np.array(LAVA_T)*.85,arten=BL))
    # Bach: bemooste Steine im Wasser und am Ufer, Bloecke am Fuss des Wasserfalls
    im_b=lambda x,z:-1.5<an(bach,x,z)<1.1 and ((x-SEE[0])/SEE[2])**2+((z-SEE[1])/SEE[3])**2>1.15
    streu(44,-90,-66,-104,-22,im_b,.5,lambda x,z:stein('fels_bach',x,z,rs.uniform(.35,1.1),WALD_T,moos=.45 if z>-74 else 1.,arten=RU,nass=wasser(x,z)))
    # Seeufer: Steine im flachen Wasser, am Westufer heller Kalk
    im_s=lambda x,z:-1.4<an(ufer,x,z)<.9 and abs(z-STEG[0])>3.4 and not(x<-104 and abs(z-KALK['z'])<KALK['b']+1)
    streu(34,-116,-54,-26,46,im_s,.6,lambda x,z:stein('fels_ufer',x,z,rs.uniform(.3,.95),WALD_T,moos=.35,arten=RU,nass=Y_SEE));streu(22,-126,-106,-14,34,lambda x,z:an(ufer,x,z)>-1.2 and abs(z-KALK['z'])>KALK['b']-3,.7,lambda x,z:stein('fels_ufer',x,z,rs.uniform(.3,1.1),KALK_T,arten=('block1','block2','rundling'),nass=Y_SEE))
    # Waelder: bemooste Steine, Stuempfe, liegende Staemme; im Schnee tragen sie Hauben
    im=lambda x,z:an(wald,x,z)>.45 and an(ufer,x,z)>1.6 and an(hang,x,z)<.6 and an(schnee,x,z)<.2;im_w=lambda x,z:an(schnee,x,z)>.6 and an(ufer,x,z)>1.2 and an(hang,x,z)<.7
    streu(30,-120,120,-110,120,im,1.5,lambda x,z:stein('fels_wald',x,z,rs.uniform(.5,1.4),WALD_T,moos=.80));streu(26,-118,-20,-120,-60,im_w,1.2,lambda x,z:stein('fels_schnee',x,z,rs.uniform(.5,1.7),SCHNEE_T,moos=1.,arten=BL))
    streu(14,-118,118,-100,118,im,1.5,lambda x,z:(setz('holz_wald','stumpf',x,boden(x,z)+.10,z,rs.uniform(0,360),rs.uniform(.8,1.2),ton=(1.1,1.1,1.05)),gesetzt.append((x,z,.9))))
    streu(8,-114,114,-100,114,im,2.2,lambda x,z:(setz('holz_wald','totholz',x,boden(x,z)+.18,z,rs.uniform(0,360),rs.uniform(.9,1.25),ton=(1.05,1.05,1.)),gesetzt.append((x,z,1.8))))
    # Wiesen: einzelne helle Steine
    streu(20,-110,118,60,118,lambda x,z:an(asche,x,z)<.2 and an(hang,x,z)<.35 and an(wald,x,z)<.4,1.6,lambda x,z:stein('fels_wald',x,z,rs.uniform(.25,.8),np.array(BERG)*1.3,moos=.35,arten=('fels5','rundling','block3')))
    # ---- Kleinkram an den Hauswaenden. Jede Gruppe: Modell, Abstand nach rechts, Abstand von der Wand, Drehung, Groesse, Hoehe, Kippung
    GRUPPE=dict(faesser=(1.5,[('weinfass',-.42,.52,20,1.,0,0),('weinfass',.42,.50,200,.92,0,0)]),fass=(1.5,[('weinfass',-.30,.52,70,1.,0,0),('krug',-.30,.50,40,1.1,.93,0),('korb',.42,.42,8,1.25,0,0)]),kisten=(1.5,[('kiste2',-.10,.50,86,1.,0,0),('kiste1',-.12,.48,12,.9,.50,0),('krug',.66,.40,-30,1.,0,0)]),
        besen=(.8,[('besen',-.14,.34,4,1.,.02,-9),('holzeimer',.34,.46,30,.82,0,0)]),wasser=(1.3,[('holzeimer',-.26,.48,10,.95,0,0),('giesskanne',.34,.44,70,1.15,0,0)]),vase=(.8,[('vase',0,.46,0,1.75,0,0)]),korb=(1.1,[('korb',-.20,.42,-6,1.35,0,0),('korb',.34,.50,24,1.1,0,0)]))
    def wand(haus,seite,was,lieb=.5,teil='kram'):                                                                          # Gruppe an die freie Stelle der Wand stellen, die dem Wunschplatz lieb (0 links bis 1 rechts) am naechsten ist
        o,u,n,l=next(w[2:] for w in waende() if w[0]==haus and w[1]==seite);b,L=GRUPPE[was];g0=math.degrees(math.atan2(n[0],n[1]))
        for a in sorted(np.arange(b/2+.25,l-b/2-.2,.1),key=lambda a:abs(a-lieb*l)):
            q=[o+u*(a+d)+n*.55 for d in np.linspace(-b/2,b/2,5)]
            if all(an(ohne,*p)>.34 for p in q) and all(math.hypot(o[0]+u[0]*a-x,o[1]+u[1]*a-z)>b/2+.75 for x,z in sz.TUEREN) and all(math.hypot(q[2][0]-x,q[2][1]-z)>r+b/2 for x,z,r in gesetzt):break
        else:print('kein Platz fuer',was,'an',haus,seite);return
        for m,du,ab,dr,s,y,k in L:p=o+u*(a+du)+n*ab;setz(teil,m,p[0],boden(*p)+y,p[1],g0+dr,s,ax=k)
        gesetzt.append((*(o+u*a+n*.5),b/2))
    for z in (('kueche','vorn','fass',.06),('kueche','rechts','faesser',.5),('kueche','links','kisten',.6),('s1','vorn','besen',.05),('s1','rechts','kisten',.6),('zuhause','vorn','wasser',.95),('zuhause','links','besen',.5),('s2','vorn','vase',.38),('s2','vorn','vase',.62),('s2','links','kisten',.5),('s2','rechts','faesser',.7),('s3','vorn','korb',.7),('s3','links','wasser',.4),('s3','rechts','besen',.4),
        ('e1','vorn','fass',.08),('e1','rechts','kisten',.5),('e2','vorn','vase',.42),('e2','vorn','vase',.58),('e2','links','faesser',.5),('e3','vorn','wasser',.25),('e3','links','kisten',.4),('e4','vorn','korb',.7),('e4','rechts','besen',.4)):wand(*z)
    for z in (('w2','vorn','besen',.6),('w2','rechts','faesser',.5),('w3','vorn','fass',.4),('w3','links','wasser',.5)):wand(*z,teil='kram_west')
    for z in (('n1','vorn','korb',.3),('n1','links','faesser',.5),('n2','vorn','wasser',.3),('n2','rechts','kisten',.5),('oma','vorn','vase',.42),('oma','vorn','vase',.58),('oma','links','besen',.3),('oma','hinten','wasser',.3),('oma','rechts','kisten',.4)):wand(*z,teil='kram_sued')
    for z in (('presse','links','fass',.5),('presse','rechts','korb',.5)):wand(*z,teil='kram_ost')
    for z in (('huette','rechts','kisten',.5),('huette','links','wasser',.5)):wand(*z,teil='kram_schnee')
    def stand(n,x,z,g=None,s=1.,y=0.,teil='kram',**k):setz(teil,n,x,boden(x,z)+y,z,rs.uniform(0,360) if g is None else g,s,**k)
    stand('katzenstein',-20.4,53.4,60,2.6,teil='kram_sued');stand('giesskanne',-24.2,48.2,200,1.2,teil='kram_sued')                # Omas Garten
    # Mine: Oelfaesser und Kisten in der Naehe der Geraete
    ROT,GELB,GRUEN=(4.2,.42,.10),(4.6,2.0,.16),(.9,1.6,.32);M_=GEBIETE['mine'];an_g=lambda x,z:an(bau,x,z)<1.5 and an(hang,x,z)<.25
    streu(9,M_[0]-22,M_[0]+22,-103,-80,an_g,.62,lambda x,z:(stand('fass3',x,z,teil='kram_nord',ton=(ROT,GELB,GRUEN,(1,1,1))[int(rs.integers(4))]),gesetzt.append((x,z,.1))))
    streu(6,M_[0]-22,M_[0]+22,-103,-80,an_g,.75,lambda x,z:(stand('kiste2',x,z,g:=rs.uniform(0,360),teil='kram_nord'),stand('kiste1',x,z,g+80,.9,.50,teil='kram_nord'),gesetzt.append((x,z,.5))))
    streu(3,60,70,-62,-50,lambda x,z:an(bau,x,z)<1.6,.7,lambda x,z:(stand('kiste2',x,z,teil='kram_ost'),gesetzt.append((x,z,.5))))      # Lager am Vulkan
    print('Kulisse',{k:sum(len(i) for i in v['I']) for k,v in S.items()},'Steine',sum(1 for g in gesetzt if len(g)==3))
