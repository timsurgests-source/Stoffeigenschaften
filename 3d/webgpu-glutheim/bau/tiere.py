# Tiere in Glutheim: Koerper aus weich verschmolzenen Ellipsoiden und Kegeln (Abstandsfunktion -> Netz), dazu kleine Bewegungen. Schreibt tier_roh/<name>.glb,
# danach wie bei den Figuren: figuren.mjs, figuren.py ziel=tiere, packen.mjs.   Aufruf: tiere.py [name …]      Einheit Meter, y hoch, Blick nach +z
import numpy as np,json,struct,os,sys,math
from skimage.measure import marching_cubes
from multiprocessing import Pool
lin=lambda c:np.asarray(c,float)**2.2
def dreh(rx=0,ry=0,rz=0):
    a,b,c=np.radians([rx,ry,rz]);X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Y@X@Z
def quat(rx=0,ry=0,rz=0):
    M=dreh(rx,ry,rz);w=math.sqrt(max(0,1+M[0,0]+M[1,1]+M[2,2]))/2
    if w>.05:return [(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w),w]
    v,W=np.linalg.eigh(np.array([[M[0,0]-M[1,1]-M[2,2],0,0,0],[M[1,0]+M[0,1],M[1,1]-M[0,0]-M[2,2],0,0],[M[2,0]+M[0,2],M[2,1]+M[1,2],M[2,2]-M[0,0]-M[1,1],0],[M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],M[0,0]+M[1,1]+M[2,2]]])/3);q=W[:,3];return (q*np.sign(q[3] or 1)).tolist()
class Teil:                                                  # ein starres Teil (Knochen) mit eigenem Drehpunkt
    def __init__(s,name,ort=(0,0,0),eltern=None,fein=.005,farbig=None,weich=.006):s.n,s.o,s.e,s.h,s.f,s.w=name,np.array(ort,float),eltern,fein,farbig,weich;s.t=[];s.k=[]
    def ell(s,c,r,farbe,k=.02,rx=0,ry=0,rz=0,fin=0,sp=0):    # Ellipsoid; sp=1: auch gespiegelt
        for v in ((1,-1) if sp else (1,)):s.t.append(('e',np.array([c[0]*v,c[1],c[2]],float),np.array(r,float),dreh(rx,ry*v,rz*v),lin(farbe),k,fin))
        return s
    def keg(s,a,b,ra,rb,farbe,k=.02,fin=0,sp=0):             # Kegel mit runden Enden
        for v in ((1,-1) if sp else (1,)):s.t.append(('k',np.array([a[0]*v,*a[1:]],float),np.array([b[0]*v,*b[1:]],float),(ra,rb),lin(farbe),k,fin))
        return s
    def kugel(s,c,r,farbe,fin=7,sp=1,n=8):                   # kleine genaue Kugel (Augen)
        for v in ((1,-1) if sp else (1,)):s.k.append((np.array([c[0]*v,*c[1:]],float),np.broadcast_to(np.array(r,float),3),lin(farbe),fin,n))
        return s
    def d(s,P):
        D=np.full(len(P),9.);W=np.full(len(P),1e-12);C=np.zeros((len(P),3));fb=np.full(len(P),9.);F=np.zeros(len(P))
        for q in s.t:
            if q[0]=='e':
                p=(P-q[1])@q[3];k0=np.linalg.norm(p/q[2],axis=1);k1=np.linalg.norm(p/q[2]**2,axis=1)+1e-9;d=np.where(k0<1e-4,-q[2].min(),k0*(k0-1)/k1)
            else:
                ab=q[2]-q[1];t=np.clip((P-q[1])@ab/(ab@ab),0,1);d=np.linalg.norm(P-q[1]-t[:,None]*ab,axis=1)-(q[3][0]+(q[3][1]-q[3][0])*t)
            k=max(q[5],1e-4);h=np.clip(.5+.5*(D-d)/k,0,1);D=D*(1-h)+d*h-k*h*(1-h);w=np.exp(-np.clip(d,-.02,.2)/s.w);W+=w;C+=w[:,None]*q[4];n=d<fb;fb[n]=d[n];F[n]=q[6]
        return D,C/W[:,None],F
    def netz(s):
        V=[];N=[];C=[];F=[];I=[];n=0
        if s.t:
            lo=np.min([q[1]-q[2].max() if q[0]=='e' else np.minimum(q[1],q[2])-max(q[3]) for q in s.t],0)-3*s.h;hi=np.max([q[1]+q[2].max() if q[0]=='e' else np.maximum(q[1],q[2])+max(q[3]) for q in s.t],0)+3*s.h
            ax=[np.arange(lo[i],hi[i]+s.h,s.h) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=G.shape[:3];G=G.reshape(-1,3);D=np.concatenate([s.d(G[a:a+400000])[0] for a in range(0,len(G),400000)]).reshape(sh)
            v,i,_,_=marching_cubes(D,0,spacing=(s.h,)*3);v=v+lo;e=s.h*.6;g=np.stack([s.d(v+np.eye(3)[a]*e)[0]-s.d(v-np.eye(3)[a]*e)[0] for a in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            a=v[i];fl=np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),g[i].sum(1))<0;i=i.copy();i[fl]=i[fl][:,[0,2,1]];_,c,f=s.d(v)
            if s.f:c=lin(np.clip(s.f(v,g,c**(1/2.2)),0,1))
            V.append(v);N.append(g);C.append(c);F.append(f);I.append(i);n=len(v)
        for c,r,col,fin,m in s.k:
            t,p=np.meshgrid(np.linspace(0,math.pi,m-1),np.linspace(0,2*math.pi,m+1),indexing='ij');u=np.stack([np.sin(t)*np.cos(p),np.cos(t),np.sin(t)*np.sin(p)],-1).reshape(-1,3);w=m+1
            i=np.array([x for a in range(m-2) for b in range(m) for x in ([a*w+b,a*w+b+1,(a+1)*w+b],[a*w+b+1,(a+1)*w+b+1,(a+1)*w+b])]);V.append(c+u*r);N.append(u/r/np.linalg.norm(u/r,axis=1,keepdims=True));C.append(np.broadcast_to(col,u.shape));F.append(np.full(len(u),fin));I.append(i+n);n+=len(u)
        return np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(F),np.concatenate(I)
def glb(name,teile,clips):                                   # clips: {Name: {(Teil, 'r'|'t'|'s'): [(Zeit, Werte), …]}}   r = Grad (x,y,z), t = Versatz, s = Groesse
    bin_=bytearray();ac=[];bv=[]
    def pack(a,typ,ct,norm=False):
        while len(bin_)%4:bin_.append(0)
        bv.append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes));bin_.extend(a.tobytes());ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 or typ=='SCALAR' else len(a),type=typ,**({'normalized':True} if norm else {})));return len(ac)-1
    ix={t.n:i for i,t in enumerate(teile)};nodes=[];mesh=[];ges=0
    for t in teile:
        q=dict(name=t.n,translation=[round(float(x),5) for x in t.o]);k=[ix[u.n] for u in teile if u.e==t.n]
        if k:q['children']=k
        if t.t or t.k:
            v,n,c,f,i=t.netz();c4=np.concatenate([np.clip(c,0,1)*65535,np.full((len(c),1),65535)],1).astype(np.uint16);f4=np.zeros((len(f),4),np.uint8);f4[:,0]=f
            mesh.append(dict(primitives=[dict(attributes=dict(POSITION=pack(v.astype(np.float32),'VEC3',5126),NORMAL=pack(n.astype(np.float32),'VEC3',5126),COLOR_0=pack(c4,'VEC4',5123,True),_FINISH=pack(f4,'VEC4',5121)),indices=pack(i.astype(np.uint32).reshape(-1),'SCALAR',5125))]));q['mesh']=len(mesh)-1;ges+=len(i)
        nodes.append(q)
    an=[]
    for cn,spur in clips.items():
        S=[];K=[]
        for (tn,p),kf in spur.items():
            z=np.array([a for a,_ in kf],np.float32);w=np.array([quat(*b) if p=='r' else (teile[ix[tn]].o+np.array(b) if p=='t' else np.broadcast_to(np.maximum(b,1e-3),3)) for _,b in kf],np.float32)
            if p=='r':
                for j in range(1,len(w)):
                    if w[j]@w[j-1]<0:w[j]*=-1
            S.append(dict(input=pack(z,'SCALAR',5126),output=pack(w,'VEC4' if p=='r' else 'VEC3',5126)));K.append(dict(sampler=len(S)-1,target=dict(node=ix[tn],path={'r':'rotation','t':'translation','s':'scale'}[p])))
        an.append(dict(name=cn,samplers=S,channels=K))
    J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[i for i,t in enumerate(teile) if t.e is None])],nodes=nodes,meshes=mesh,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(bin_))],animations=an)
    j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4);bin_+=b'\0'*(-len(bin_)%4);os.makedirs('tier_roh',exist_ok=True)
    open(f'tier_roh/{name}.glb','wb').write(struct.pack('<III',0x46546C67,2,20+len(j)+8+len(bin_))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bin_),0x004E4942)+bin_);print(name,'Teile',len(teile),'Dreiecke',ges)
mix=lambda a,b,t:a+(b-a)*t[...,None]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
puls=lambda x,m,b:np.clip(1-np.abs(x-m)/b,0,1)
fleck=lambda x,m,b,w=.004:np.clip((b-np.abs(x-m))/w+.5,0,1)      # weich begrenzter Streifen
def rausch(p,f):                                             # weiches Rauschen 0..1
    q=p*f;i=np.floor(q).astype(int);u=q-i;u=u*u*(3-2*u);a=0
    for k in range(8):
        o=np.array([k&1,k>>1&1,k>>2]);j=i+o;h=np.sin(j@np.array([127.1,311.7,74.7]))*43758.5453;a=a+(h-np.floor(h))*np.prod(np.where(o,u,1-u),1)
    return a
def kette(t,q,r0,r1,farbe,k=.006):                           # glatter Schlauch durch die Punkte q (Schwanz)
    q=np.array(q,float);e=np.concatenate([[2*q[0]-q[1]],q,[2*q[-1]-q[-2]]]);P=[]
    for i in range(len(q)-1):
        a,b,c,d=e[i:i+4]
        for u in np.arange(0,1,.25):P.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    P.append(q[-1]);n=len(P)-1;R=np.linspace(r0,r1,n+1)
    for i in range(n):t.keg(P[i],P[i+1],R[i],R[i+1],farbe(i/n) if callable(farbe) else farbe,k)
# ---------- Voegel: stehen mit gefalteten Fluegeln, im Flug werden die Schwingen gross und die gefalteten Fluegel klein ----------
WEISS=(.95,.95,.94)
def schwingen(pi,pa,innen,aussen,mal,fein):
    T=[]
    for n,v in (('SchwingeL',1),('SchwingeR',-1)):
        a=Teil(n,(pi[0]*v,pi[1],pi[2]),'Rumpf',fein,mal);b=Teil(n+'2',(pa[0]*v,pa[1],pa[2]),n,fein,lambda p,g,c,v=v:mal(p*np.array([v,1,1])+np.array(pa),g,c))
        for t,l in ((a,innen),(b,aussen)):
            for c,r,ry,f in l:t.ell((c[0]*v,c[1],c[2]),r,f,.012,ry=ry*v)
        T+=[a,b]
    return T
def flug(dauer,hoch,tief,neig,beine):                        # Fluegelschlag: aussen folgt der inneren Haelfte etwas spaeter
    n=9;z=[dauer*i/(n-1) for i in range(n)];w=[hoch+(tief-hoch)*(.5-.5*math.cos(2*math.pi*i/(n-1))) for i in range(n)];u=[-(hoch-tief)*.42*math.sin(2*math.pi*i/(n-1)+.5)-4 for i in range(n)];s={}
    for k,v in (('L',1),('R',-1)):s[('Schwinge'+k,'r')]=[(a,(0,0,b*v)) for a,b in zip(z,w)];s[('Schwinge'+k+'2','r')]=[(a,(0,0,-b*v)) for a,b in zip(z,u)];s[('Schwinge'+k,'s')]=[(0,1),(dauer,1)];s[('Bein'+k,'r')]=[(0,(beine,0,0)),(dauer,(beine,0,0))]
    s[('Falt','s')]=[(0,.001),(dauer,.001)];s[('Rumpf','r')]=[(0,(neig,0,0)),(dauer,(neig,0,0))];s[('Rumpf','t')]=[(a,(0,-.0009*(b-(hoch+tief)/2),0)) for a,b in zip(z,w)];s[('Kopf','r')]=[(0,(-neig*.8,0,0)),(dauer,(-neig*.8,0,0))];s[('Kopf','t')]=[(0,(0,0,0)),(dauer,(0,0,0))];return s
def stand(dauer,kopf,rumpf=((0,(0,0,0)),),kt=((0,(0,0,0)),),bl=((0,(0,0,0)),),br=((0,(0,0,0)),),rt=((0,(0,0,0)),)):
    voll=lambda k:list(k)+([(dauer,k[0][1])] if k[-1][0]<dauer else []);s={('Falt','s'):[(0,1),(dauer,1)],('Kopf','r'):voll(kopf),('Kopf','t'):voll(kt),('Rumpf','r'):voll(rumpf),('Rumpf','t'):voll(rt),('BeinL','r'):voll(bl),('BeinR','r'):voll(br)}
    for k in 'LR':s[('Schwinge'+k,'s')]=[(0,.001),(dauer,.001)];s[('Schwinge'+k,'r')]=[(0,(0,0,0)),(dauer,(0,0,0))];s[('Schwinge'+k+'2','r')]=[(0,(0,0,0)),(dauer,(0,0,0))]
    return s
def ruck(l,z=.10):                                           # ruckartige Kopfwendungen wie bei Voegeln: [(Zeit, Winkel), …]
    a=[(0,l[0][1])]
    for (t0,w0),(t1,w1) in zip(l,l[1:]):a+=[(t1,w0),(t1+z,w1)]
    return a
def dohle():                                                 # schwarz mit grauem Nacken und hellem Auge; Gestell wie bei einer Taube
    K,D,H,N,S=(.105,.105,.130),(.050,.050,.068),(.085,.085,.115),(.45,.46,.49),(.035,.035,.040)
    nacken=lambda p,g,c:mix(c,np.array(N),ss(.018,.006,p[:,2])*ss(.045,.034,p[:,1]))
    r=Teil('Rumpf',(0,.128,0),None,.0032,lambda p,g,c:mix(c,np.array(N),ss(.046,.062,p[:,1])*ss(.062,.048,p[:,2])));r.ell((0,0,-.006),(.049,.050,.092),K,rx=-20).ell((0,.004,.040),(.044,.047,.048),K,.02).ell((0,-.022,-.082),(.030,.024,.050),K,.02,rx=-16).ell((0,-.042,-.146),(.025,.0070,.062),D,.012,rx=-16).ell((.022,-.044,.0),(.017,.026,.019),K,.012,sp=1).keg((0,.024,.048),(0,.080,.056),.036,.025,K,.02)
    k=Teil('Kopf',(0,.070,.054),'Rumpf',.0022,nacken,.0015);k.keg((0,-.008,.0),(0,.022,.004),.0260,.0225,K).ell((0,.031,.008),(.0235,.0215,.0270),K).keg((0,.0275,.030),(0,.0235,.0560),.0078,.0030,S,.004,2).ell((0,.0315,.034),(.0060,.0040,.0080),S,.003)
    a=Teil('Eye',(0,.0355,.0165),'Kopf');a.kugel((.0208,0,0),(.0034,.0062,.0062),(.86,.90,.93)).kugel((.0226,0,.0004),(.0024,.0036,.0036),(.02,.02,.02)).kugel((.0246,.0015,.0016),.0009,(1,1,1),6,n=5)
    f=Teil('Falt',(0,0,0),'Rumpf',.0032);f.ell((.040,.008,-.028),(.0135,.034,.086),H,.012,rx=-18,sp=1,fin=2).ell((.024,.034,-.012),(.026,.019,.062),H,.02,rx=-20,sp=1).keg((.034,-.010,-.084),(.012,-.032,-.160),.0145,.0045,D,.008,sp=1,fin=2)
    mal=lambda p,g,c:mix(c,np.array(D),np.maximum(ss(.19,.24,p[:,0]),.7*puls(p[:,2],-.050,.010)))
    s=schwingen((.034,.028,.020),(.125,.003,.008),[((.060,0,-.014),(.080,.0068,.050),-4,H),((.105,.001,-.012),(.050,.0060,.045),0,H)],[((.074,0,-.020),(.104,.0052,.040),13,H),((.018,.001,-.018),(.048,.0058,.045),5,H)],mal,.0032);b=[]
    for n,v in (('L',1),('R',-1)):
        t=Teil('Bein'+n,(.021*v,.090,.0),None,.0019).keg((0,0,0),(0,-.085,.002),.0056,.0040,S,.003,2)
        for x,z in ((-.012,.026),(0,.031),(.012,.026),(0,-.018)):t.keg((0,-.0855,.002),(x,-.0870,z),.0036,.0024,S,.003,2)
        b.append(t)
    glb('dohle',[r,k,a,f,*s,*b],dict(
        Idle=stand(7.0,ruck([(0,(0,0,0)),(.8,(0,40,0)),(1.7,(0,40,18)),(2.4,(0,-34,0)),(3.6,(8,-60,0)),(4.4,(26,-20,0)),(5.0,(0,12,-14)),(6.1,(0,0,0))],.07)),
        Walk=stand(.50,[(0,(4,0,0)),(.13,(-2,0,0)),(.25,(4,0,0)),(.38,(-2,0,0))],kt=[(0,(0,0,.007)),(.17,(0,.001,-.005)),(.25,(0,0,.007)),(.42,(0,.001,-.005))],rumpf=[(0,(3,5,3)),(.25,(3,-5,-3))],bl=[(0,(-32,0,0)),(.25,(32,0,0)),(.38,(-4,0,0))],br=[(0,(32,0,0)),(.13,(-4,0,0)),(.25,(-32,0,0))]),
        Pick=stand(1.7,[(0,(-14,0,0)),(.25,(26,0,0)),(.40,(46,0,0)),(.60,(20,8,0)),(.80,(46,8,0)),(1.0,(22,-6,0)),(1.2,(46,-6,0)),(1.45,(10,0,0))],rumpf=[(0,(0,0,0)),(.2,(34,0,0)),(1.45,(34,0,0))],kt=[(0,(0,0,0)),(.2,(0,-.012,.014)),(1.45,(0,-.012,.014))]),
        Putz=stand(3.0,[(0,(0,0,0)),(.4,(12,136,0)),(.75,(20,142,6)),(1.05,(12,134,0)),(1.4,(22,144,6)),(1.75,(12,134,0)),(2.2,(16,140,4)),(2.6,(0,0,0))],kt=[(0,(0,0,0)),(.4,(.004,-.006,0)),(2.2,(.004,-.006,0)),(2.6,(0,0,0))]),
        Ruf=stand(1.5,[(0,(0,0,0)),(.15,(16,0,0)),(.30,(-16,0,0)),(.50,(2,0,0)),(.70,(-16,0,0)),(.90,(2,0,0)),(1.2,(0,0,0))],rumpf=[(0,(0,0,0)),(.15,(12,0,0)),(.30,(4,0,0)),(.50,(10,0,0)),(.70,(4,0,0)),(.90,(8,0,0)),(1.2,(0,0,0))],kt=[(0,(0,0,0)),(.30,(0,.004,.008)),(.50,(0,0,0)),(.70,(0,.004,.008)),(1.0,(0,0,0))]),
        Flug=flug(.23,48,-34,12,72),Gleit=flug(2.8,15,9,4,72)))
def hund():                                                  # Dalmatiner der Feuerwache mit rotem Halsband; der Kiefer oeffnet sich zum Bellen und Hecheln
    W,S,Z=(.93,.92,.89),(.060,.055,.060),(.86,.42,.42);zr=np.random.default_rng(5)
    def tupfen(lo,hi,n,r0=.012,r1=.024,dazu=()):             # schwarze Tupfen: Kugeln an zufaelligen Stellen faerben das weisse Fell
        o=np.r_[np.array(lo)+zr.random((n,3))*(np.array(hi)-np.array(lo)),np.array([q[:3] for q in dazu]).reshape(-1,3)];r=np.r_[r0+zr.random(n)*(r1-r0),[q[3] for q in dazu]]
        return lambda p,g,c:mix(c,np.array(S),np.clip((r[None]-np.linalg.norm(p[:,None]-o[None],axis=2)).max(1)/.004+.5,0,1)*(c.min(1)>.6))
    r=Teil('Rumpf',(0,.44,0),None,.0060,tupfen((-.10,-.12,-.30),(.10,.14,.27),150,.010,.021));r.ell((0,0,.135),(.086,.118,.150),W).ell((0,.014,-.04),(.070,.086,.170),W,.04).ell((0,.020,-.195),(.074,.086,.100),W,.04).ell((.050,-.005,.150),(.042,.085,.065),W,.03,sp=1).ell((.048,0,-.205),(.044,.078,.075),W,.03,sp=1).keg((0,.055,.185),(0,.115,.235),.072,.060,W,.04)
    k=Teil('Kopf',(0,.085,.215),'Rumpf',.0046,tupfen((-.06,.08,.02),(.06,.20,.12),14,.007,.013,[(.046,.180,.108,.034)]),.003);k.keg((0,-.01,-.005),(0,.110,.060),.062,.052,W).ell((0,.155,.085),(.057,.052,.066),W,.03).ell((0,.150,.125),(.046,.038,.045),W).keg((0,.142,.145),(0,.131,.218),.034,.026,W).ell((.015,.126,.205),(.017,.018,.026),W,.012,sp=1).ell((0,.150,.244),(.0175,.0125,.0130),S,.003,fin=2).ell((0,.1165,.195),(.016,.006,.036),(.34,.08,.09),.003).keg((0,.038,.021),(0,.043,.024),.0640,.0632,(.70,.07,.05),.0015,3)
    k.kugel((0,.001,.092),(.013,.015,.005),(.95,.72,.25),4,0);a=Teil('Eye',(0,.170,.147),'Kopf');a.kugel((.0275,0,0),(.0125,.0140,.0110),(.36,.19,.08),7,n=10).kugel((.0290,0,.0052),(.0082,.0098,.0070),(.02,.02,.02),7).kugel((.0322,.0052,.0112),.0028,(1,1,1),6,n=5)
    m=Teil('Kiefer',(0,.120,.140),'Kopf',.0036,None,.002);m.ell((0,-.010,.036),(.021,.010,.046),W).ell((0,-.0015,.044),(.0135,.0035,.040),Z,.002,fin=2);o=[];b=[]
    for n,v in (('L',1),('R',-1)):
        o.append(Teil('Ohr'+n,(.045*v,.190,.070),'Kopf',.0042).ell((.013*v,-.042,.006),(.0115,.054,.035),S,rz=13*v).ell((.003*v,-.006,.002),(.015,.018,.026),S))
        b+=[Teil('V'+n,(.060*v,-.045,.160),'Rumpf',.0046,tupfen((-.05,-.17,-.05),(.05,.03,.05),9,.009,.018)).keg((0,.02,0),(0,-.165,-.014),.038,.023,W),Teil('V'+n+'2',(0,-.165,-.014),'V'+n,.0042,tupfen((-.03,-.17,-.02),(.03,0,.04),7,.007,.012)).keg((0,0,0),(0,-.175,.010),.0215,.0165,W).ell((0,-.208,.026),(.026,.0185,.036),W,.012).ell((0,-.216,.060),(.017,.007,.008),S,.004),
            Teil('H'+n,(.056*v,-.010,-.205),'Rumpf',.0050,tupfen((-.06,-.18,-.05),(.06,.03,.08),11,.010,.021)).keg((0,0,0),(.004*v,-.165,.050),.060,.034,W),Teil('H'+n+'2',(.004*v,-.165,.050),'H'+n,.0042,tupfen((-.03,-.10,-.10),(.03,0,.03),6,.008,.014)).keg((0,0,0),(0,-.100,-.085),.031,.0195,W),
            Teil('H'+n+'3',(0,-.100,-.085),'H'+n+'2',.0042,tupfen((-.03,-.14,-.02),(.03,0,.04),5,.007,.012)).keg((0,0,0),(0,-.118,.012),.0185,.0160,W).ell((0,-.1465,.034),(.025,.0180,.036),W,.012).ell((0,-.154,.067),(.016,.007,.008),S,.004)]
    q=[Teil('Rute',(0,.060,-.280),'Rumpf',.0040,tupfen((-.02,0,-.12),(.02,.05,0),4,.008,.012)).keg((0,-.004,.02),(0,.045,-.115),.021,.015,W),Teil('Rute2',(0,.045,-.115),'Rute',.0036,tupfen((-.02,0,-.09),(.02,.09,0),4,.007,.010)).keg((0,0,0),(0,.085,-.095),.0145,.0075,W)]
    def z(d,**s):                                            # Namen wie Kopf_r; letzte Stelle = erste, damit die Bewegung rund laeuft
        return {tuple(n.rsplit('_',1)):list(l)+([(d,l[0][1])] if l[-1][0]<d else []) for n,l in s.items()}
    wedel=lambda d,n,w,h=0,ph=0:[(d*i/(2*n),(h,w*(1 if (i+ph)%2 else -1),0)) for i in range(2*n+1)];auf=lambda d,n,a,c:[(d*i/(2*n),((c if i%2 else a),0,0)) for i in range(2*n+1)]
    fest=lambda d,*w:[(0,w),(d,w)];T=.56
    lauf=lambda ph,l:sorted([((t+ph)%1*T,w) for t,w in l]+[(T if ph==0 else 0,next(w for t,w in l if abs((t+ph)%1)<1e-6))]) if any(abs((t+ph)%1)<1e-6 for t,w in l) else None
    vo=[(0,(-24,0,0)),(.25,(0,0,0)),(.5,(25,0,0)),(.75,(-8,0,0))];v2=[(0,(0,0,0)),(.25,(0,0,0)),(.5,(10,0,0)),(.75,(62,0,0))];hi=[(0,(-22,0,0)),(.25,(2,0,0)),(.5,(24,0,0)),(.75,(-12,0,0))];h2=[(0,(6,0,0)),(.25,(-4,0,0)),(.5,(-14,0,0)),(.75,(44,0,0))];h3=[(0,(-6,0,0)),(.25,(2,0,0)),(.5,(20,0,0)),(.75,(-34,0,0))]
    gang={};[gang.update({(n,'r'):lauf(p,l)}) for n,p,l in (('VL',0,vo),('VL2',0,v2),('HR',0,hi),('HR2',0,h2),('HR3',0,h3),('VR',.5,vo),('VR2',.5,v2),('HL',.5,hi),('HL2',.5,h2),('HL3',.5,h3))]
    glb('hund',[r,k,a,m,*o,*b,*q],dict(
        Idle=z(4.4,Rumpf_s=[(0,1),(1.1,(1.014,1.010,1)),(2.2,1),(3.3,(1.014,1.010,1))],Rute_r=wedel(4.4,8,17),Rute2_r=wedel(4.4,8,13,0,1),Kopf_r=[(0,(0,0,0)),(1.0,(-3,16,5)),(2.2,(-3,16,5)),(2.8,(0,-12,-3)),(3.8,(0,-12,-3))],Kiefer_r=auf(4.4,11,7,13),OhrL_r=[(0,(0,0,0)),(1.0,(0,0,7)),(2.8,(0,0,0))],OhrR_r=[(0,(0,0,0)),(2.8,(0,0,-7)),(3.8,(0,0,0))]),
        Sitz=z(3.2,Rumpf_r=fest(3.2,-52,0,0),Rumpf_t=fest(3.2,0,-.184,0),VL_r=fest(3.2,37,0,0),VR_r=fest(3.2,37,0,0),VL2_r=fest(3.2,3,0,0),VR2_r=fest(3.2,3,0,0),HL_r=fest(3.2,-24,9,0),HR_r=fest(3.2,-24,-9,0),HL2_r=fest(3.2,106,0,0),HR2_r=fest(3.2,106,0,0),HL3_r=fest(3.2,-112,0,0),HR3_r=fest(3.2,-112,0,0),
            Kopf_r=[(0,(44,0,0)),(.9,(40,0,9)),(1.7,(40,0,9)),(2.3,(43,0,-6))],Rute_r=wedel(3.2,8,10,60),Rute2_r=wedel(3.2,8,30,-20,1),Kiefer_r=auf(3.2,8,8,15),OhrL_r=[(0,(0,0,0)),(.9,(0,0,8)),(2.3,(0,0,0))],OhrR_r=[(0,(0,0,0)),(2.3,(0,0,-8)),(3.0,(0,0,0))]),
        Walk={**gang,**z(T,Rumpf_t=[(0,(0,-.012,0)),(T/4,(0,.010,0)),(T/2,(0,-.012,0)),(T*3/4,(0,.010,0))],Rumpf_r=[(0,(1.5,2,0)),(T/2,(1.5,-2,0))],Kopf_r=[(0,(-2,0,0)),(T/4,(2,0,0)),(T/2,(-2,0,0)),(T*3/4,(2,0,0))],Kiefer_r=fest(T,14,0,0),Rute_r=wedel(T,1,14,12),Rute2_r=wedel(T,1,12,0,1),OhrL_r=[(0,(0,0,2)),(T/4,(0,0,14)),(T/2,(0,0,2)),(T*3/4,(0,0,14))],OhrR_r=[(0,(0,0,-2)),(T/4,(0,0,-14)),(T/2,(0,0,-2)),(T*3/4,(0,0,-14))])},
        Bell=z(1.3,Rumpf_r=[(0,(0,0,0)),(.12,(3,0,0)),(.22,(-6,0,0)),(.36,(0,0,0)),(.62,(3,0,0)),(.72,(-6,0,0)),(.86,(0,0,0))],Rumpf_t=[(0,(0,0,0)),(.12,(0,-.012,0)),(.22,(0,.016,0)),(.36,(0,0,0)),(.62,(0,-.012,0)),(.72,(0,.016,0)),(.86,(0,0,0))],Kopf_r=[(0,(-4,0,0)),(.12,(8,0,0)),(.22,(-24,0,0)),(.36,(-6,0,0)),(.62,(8,0,0)),(.72,(-24,0,0)),(.88,(-4,0,0))],Kiefer_r=[(0,(4,0,0)),(.15,(0,0,0)),(.22,(30,0,0)),(.33,(2,0,0)),(.65,(0,0,0)),(.72,(30,0,0)),(.83,(2,0,0)),(1.0,(4,0,0))],Rute_r=wedel(1.3,4,16,20),Rute2_r=wedel(1.3,4,12,10,1)),
        Freu=z(.72,Rumpf_r=[(0,(0,5,0)),(.18,(0,-5,0)),(.36,(0,5,0)),(.54,(0,-5,0))],Kopf_r=[(0,(-20,-7,5)),(.36,(-20,7,-5))],Kiefer_r=auf(.72,2,14,20),Rute_r=wedel(.72,2,38,14),Rute2_r=wedel(.72,2,26,0,1),OhrL_r=fest(.72,0,0,10),OhrR_r=fest(.72,0,0,-10))))
def salamander():                                            # Feuersalamander: glaenzend schwarz mit gelben Flecken; schlaengelt sich beim Kriechen
    S,Y=(.032,.032,.038),(.98,.70,.04)
    def gelb(l,sp=0):                                        # gelbe Flecken: Ellipsoide (Mitte, Groesse); sp=1: auf beiden Seiten
        o=[(np.array([c[0]*v,*c[1:]]),np.array(r)) for c,r in l for v in ((1,-1) if sp else (1,))]
        return lambda p,g,c:mix(c,np.array(Y),np.clip(np.max([(1-np.linalg.norm((p-m)/r,axis=1))*r.min() for m,r in o],0)/.0012+.5,0,1)*(g[:,1]>-.35))
    r=Teil('Rumpf',(0,.0215,0),None,.0016,gelb([((.0095,.011,.030),(.0045,.006,.0085)),((-.0090,.011,.016),(.0050,.006,.0110)),((.0080,.012,-.006),(.0050,.006,.0100)),((-.0100,.010,-.020),(.0042,.006,.0075)),((.016,.000,.014),(.004,.004,.006)),((-.016,.001,-.004),(.004,.004,.006))]),.002).ell((0,0,.004),(.0170,.0135,.036),S,fin=2).ell((0,.001,.034),(.0145,.0115,.020),S,.01,fin=2)
    k=Teil('Kopf',(0,.002,.046),'Rumpf',.0013,gelb([((.0125,.0085,.0050),(.0060,.006,.0115)),((.0085,.0075,.0300),(.0035,.004,.0045))],1),.0015).ell((0,0,.016),(.0185,.0098,.0215),S,.006,fin=2).ell((0,.0010,.031),(.0130,.0078,.012),S,.006,fin=2).ell((.0125,.0045,.006),(.0062,.0052,.0115),S,.004,ry=12,sp=1,fin=2)
    a=Teil('Eye',(0,.0082,.0215),'Kopf').kugel((.0122,0,0),.0050,(.03,.02,.02)).kugel((.0148,.0020,.0024),.0014,(1,1,1),6,n=5)
    b=Teil('Becken',(0,-.0005,-.030),'Rumpf',.0016,gelb([((.0085,.011,-.004),(.0045,.006,.0095)),((-.0085,.010,-.017),(.0045,.006,.0090)),((.0075,.010,-.030),(.0040,.006,.0070))]),.002).ell((0,0,-.012),(.0155,.0125,.032),S,fin=2).ell((0,0,.010),(.0160,.0128,.020),S,.01,fin=2)
    q=[Teil('Schweif',(0,0,-.040),'Becken',.0015,gelb([((-.0040,.009,-.010),(.0038,.005,.0080)),((.0040,.008,-.028),(.0036,.005,.0080))])).keg((0,0,.004),(0,-.003,-.046),.0100,.0072,S,.004,2),Teil('Schweif2',(0,-.003,-.046),'Schweif',.0013,gelb([((-.0020,.006,-.008),(.0032,.004,.0070)),((.0010,.004,-.030),(.0026,.003,.0060))])).keg((0,0,0),(0,-.0055,-.058),.0070,.0018,S,.004,2)]
    for n,v in (('L',1),('R',-1)):
        for w,e,y,z,h in (('V','Rumpf',-.004,.026,1),('H','Becken',-.0035,-.024,-.6)):
            t=Teil(w+n,(.0135*v,y,z),e,.0011,gelb([((.017*v,.005,.003*h),(.0050,.0035,.0040))])).keg((0,0,0),(.0200*v,.0010,.004*h),.0050,.0041,S,.003,2).keg((.0200*v,.0010,.004*h),(.0280*v,-.0140,.008*h),.0040,.0034,S,.003,2).ell((.0305*v,-.0158,.008*h+.004),(.0062,.0020,.0062),S,.003,fin=2)
            for d in (-1.1,-.4,.3,1.0):t.keg((.0305*v,-.0160,.008*h+.004),((.0305+.0095*math.cos(d))*v,-.0168,.008*h+.004+.0105*math.sin(d+.5)),.0018,.0012,S,.0015,2)
            q.append(t)
    T=1.2;n=13;we=lambda w,ph:[(T*i/(n-1),(0,w*math.cos(2*math.pi*(i/(n-1)-ph)),0)) for i in range(n)]
    def bein(v,ph):return sorted([((t+ph)%1*T,(0,a*v,h*v)) for t,a,h in ((0,28,0),(.25,0,20),(.5,-28,0),(.75,0,0))]+([(T,(0,28*v,0))] if ph==0 else [(T,(0,-28*v,0))]),key=lambda q:q[0])
    ruhig=lambda d,w:[(0,w),(d,w)]
    glb('salamander',[r,k,a,b,*q],dict(
        Idle={('Kopf','r'):[(0,(0,0,0)),(1.8,(-9,17,0)),(3.4,(-9,17,0)),(4.4,(-3,-8,0)),(6,(0,0,0))],('Kopf','s'):[(i*.25,(1,1+.06*(i%2),1)) for i in range(25)],('Rumpf','s'):[(0,1),(1.5,(1.02,1.03,1)),(3,1),(4.5,(1.02,1.03,1)),(6,1)],('Rumpf','r'):ruhig(6,(0,6,0)),('Becken','r'):ruhig(6,(0,-16,0)),('Schweif','r'):[(0,(0,-20,0)),(3,(0,-14,0)),(6,(0,-20,0))],('Schweif2','r'):[(0,(0,-26,0)),(3,(0,-16,0)),(6,(0,-26,0))]},
        Kriech={('Rumpf','r'):we(12,0),('Kopf','r'):we(-10,0),('Becken','r'):we(-24,0),('Schweif','r'):we(18,.12),('Schweif2','r'):we(26,.28),('VL','r'):bein(1,0),('HR','r'):bein(-1,0),('VR','r'):bein(-1,.5),('HL','r'):bein(1,.5)}))
def tiger(dunkel,staerke):                                   # Tigerzeichnung: Streifen quer zum Koerper, unten hell
    return lambda p,g,c:mix(c,np.array(dunkel),staerke*ss(.25,.8,np.sin(p[:,1]*92+np.sin(p[:,0]*38)*1.3+p[:,2]*34))*(c[:,2]<.62)*ss(-.6,.1,g[:,1]+.4*np.abs(g[:,0])))
def stirn(dunkel):                                           # Kopf: drei Striche auf der Stirn, zwei an den Wangen
    return lambda p,g,c:mix(c,np.array(dunkel),.8*(c[:,2]<.62)*np.maximum(ss(.35,.8,np.cos(p[:,0]*300))*(np.abs(p[:,0])<.028)*ss(.070,.082,p[:,1])*(p[:,2]>-.03)*(p[:,1]<.112),ss(.3,.8,np.sin(p[:,1]*190+1.5))*ss(.040,.050,np.abs(p[:,0]))*(p[:,1]<.062)*(p[:,2]<.045)))
def katzenkopf(pivot,F,W,P,eltern='Rumpf',schlaf=False,mal=None):
    k=Teil('Kopf',pivot,eltern,.0036,mal,.0035);k.keg((0,-.02,-.004),(0,.03,.006),.050,.048,F,.02).ell((0,.050,.010),(.057,.049,.054),F,.02).ell((.024,.031,.040),(.030,.025,.027),F,.015,sp=1).ell((.0115,.022,.064),(.0165,.0135,.0155),W,.008,sp=1).ell((0,.010,.056),(.015,.011,.014),W,.008).ell((0,.0335,.0770),(.0068,.0046,.0055),P,.002,fin=2).ell((.038,.098,.0),(.0215,.036,.0095),F,.014,rz=-13,rx=4,sp=1).ell((.0385,.095,.0078),(.0125,.025,.0050),(.86,.58,.52),.003,rz=-13,rx=4,sp=1)
    if schlaf:k.keg((.015,.0460,.0640),(.025,.0415,.0672),.0027,.0027,(.08,.05,.05),.001,sp=1).keg((.025,.0415,.0672),(.036,.0465,.0605),.0027,.0024,(.08,.05,.05),.001,sp=1);return [k]
    a=Teil('Eye',(0,.052,.0570),'Kopf');a.kugel((.0262,0,0),(.0135,.0140,.0080),(.72,.74,.24),7,n=10).kugel((.0272,0,.0062),(.0040,.0100,.0030),(.02,.02,.02),7).kugel((.0308,.0048,.0080),.0021,(1,1,1),6,n=5);return [k,a]
def katze_schlaeft():
    F,W,P=(.36,.36,.38),(.93,.92,.90),(.80,.50,.48);t=tiger((.17,.17,.19),.8);r=Teil('Rumpf',(0,0,0),None,.0050,t)
    r.ell((0,.072,-.010),(.150,.074,.125),F).ell((.080,.074,-.030),(.082,.074,.085),F,.03).ell((-.075,.068,-.005),(.070,.066,.080),F,.03).keg((-.03,.030,.095),(-.115,.026,.100),.026,.022,W,.015).keg((.105,.030,.045),(.045,.024,.125),.026,.022,W,.015)
    s=Teil('Schweif',(.135,.035,-.030),'Rumpf',.0044,t);kette(s,[(0,0,0),(.036,-.008,.070),(.012,-.010,.140),(-.050,-.010,.180),(-.110,-.008,.186)],.0265,.0200,F)
    glb('katze_schlaeft',[r,*katzenkopf((-.045,.052,.062),F,W,P,schlaf=True,mal=stirn((.17,.17,.19))),s],dict(Idle={('Rumpf','s'):[(0,1),(1.7,(1.012,1.045,1.012)),(2.1,(1.012,1.045,1.012)),(4.6,1)],('Kopf','r'):[(0,(4,-12,14)),(1.9,(2,-12,14)),(4.6,(4,-12,14))],('Schweif','r'):[(0,(0,0,0)),(2.6,(0,0,0)),(2.9,(0,5,0)),(3.3,(0,-1,0)),(4.6,(0,0,0))]}))
def hase():
    F,W,D=(.60,.47,.33),(.90,.86,.80),(.36,.27,.19);fe=lambda p,g,c:np.clip(c*(.86+.28*rausch(p*np.array([1,1,.45]),105))[:,None],0,1)
    r=Teil('Rumpf',(0,.120,-.02),None,.0044,lambda p,g,c:mix(fe(p,g,c),np.array(W),ss(-.25,-.85,g[:,1])*.8));r.ell((0,0,-.02),(.070,.080,.122),F,rx=-14).ell((.044,-.032,-.052),(.040,.060,.068),F,.02,sp=1).ell((0,.002,.072),(.050,.056,.054),F,.03).ell((0,.012,-.146),(.024,.028,.022),W,.006)
    k=Teil('Kopf',(0,.052,.082),'Rumpf',.0034,lambda p,g,c:mix(fe(p,g,c),np.array(D),ss(.150,.185,p[:,1])),.003);k.keg((0,-.012,-.012),(0,.028,.016),.040,.036,F).ell((0,.040,.030),(.038,.038,.050),F).ell((.010,.024,.068),(.017,.016,.018),(.80,.72,.60),.008,sp=1).ell((0,.034,.0855),(.006,.0045,.005),(.62,.36,.32),.002,fin=2).ell((.019,.120,-.006),(.0145,.062,.0085),F,.010,rx=-10,rz=-9,sp=1).ell((.0195,.118,.0020),(.0085,.048,.0045),(.86,.64,.56),.002,rx=-10,rz=-9,sp=1)
    a=Teil('Eye',(0,.050,.044),'Kopf');a.kugel((.0325,0,0),(.0058,.0092,.0092),(.10,.05,.03)).kugel((.0376,.0034,.0030),.0018,(1,1,1),6,n=5)
    v=Teil('Vorn',(0,.078,.055),None,.0034,fe).keg((.021,.0,0),(.021,-.060,.016),.0165,.0105,F,.006,sp=1).ell((.021,-.069,.026),(.0110,.0090,.018),W,.006,sp=1);h=Teil('Hinten',(0,.066,-.055),None,.0036,fe).keg((.046,-.040,-.035),(.046,-.052,.050),.0150,.0125,F,.008,sp=1).ell((.046,-.055,.058),(.0135,.0105,.018),W,.006,sp=1)
    n=((0,(0,0,0)),);z=lambda d,kr=n,rr=n,rt=n,vr=n,hr=n,vt=n,ht=n:{(t,p):list(q)+([(d,q[0][1])] if q[-1][0]<d else []) for t,p,q in (('Kopf','r',kr),('Rumpf','r',rr),('Rumpf','t',rt),('Vorn','r',vr),('Hinten','r',hr),('Vorn','t',vt),('Hinten','t',ht))}
    glb('hase',[r,k,a,v,h],dict(Idle=z(6.4,ruck([(0,(0,0,0)),(1.4,(-4,24,0)),(2.8,(-6,-20,5)),(4.6,(0,0,0))],.22)),Fress=z(2.4,[(0,(44,0,0)),(.2,(48,0,0)),(.4,(44,0,0)),(.6,(48,0,0)),(.8,(44,2,0)),(1.2,(38,0,0)),(1.5,(47,-3,0)),(1.8,(43,0,0)),(2.1,(48,0,0))],[(0,(13,0,0))],[(0,(0,-.012,.006))]),
        Hop=z(.46,[(0,(6,0,0)),(.14,(-8,0,0)),(.30,(10,0,0))],[(0,(10,0,0)),(.13,(-16,0,0)),(.30,(14,0,0))],[(0,(0,-.012,0)),(.18,(0,.100,0)),(.36,(0,.010,0))],[(0,(-10,0,0)),(.10,(-55,0,0)),(.26,(-30,0,0)),(.36,(18,0,0))],[(0,(0,0,0)),(.08,(48,0,0)),(.20,(62,0,0)),(.34,(-38,0,0))],[(0,(0,0,0)),(.18,(0,.105,.012)),(.36,(0,.0,.0))],[(0,(0,0,0)),(.18,(0,.090,-.012)),(.36,(0,.012,.02))])))
ALLE=dict(dohle=dohle,hund=hund,salamander=salamander,katze_schlaeft=katze_schlaeft,hase=hase)
def eins(n):ALLE[n]()
if __name__=='__main__':
    L=sys.argv[1:] or list(ALLE)
    with Pool(4) as p:p.map(eins,L,1)
