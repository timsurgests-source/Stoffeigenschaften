# Tiere in Neonstadt: Koerper aus weich verschmolzenen Ellipsoiden und Kegeln (Abstandsfunktion -> Netz), dazu kleine Bewegungen. Schreibt tier_roh/<name>.glb,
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
def taube():
    G,D,H,R=(.44,.48,.55),(.20,.21,.25),(.53,.56,.62),(.74,.30,.27)
    hals=lambda p,g,c:mix(mix(c,np.array((.18,.38,.32)),puls(p[:,1],.054,.026)*.75*(p[:,2]>.0)),np.array((.42,.30,.42)),puls(p[:,1],.024,.022)*.6*(p[:,2]>.03))
    r=Teil('Rumpf',(0,.125,0),None,.0032,hals);r.ell((0,0,-.008),(.050,.050,.092),G,rx=-22).ell((0,.006,.040),(.044,.048,.048),G,.02).ell((0,-.024,-.082),(.030,.024,.050),H,.02,rx=-18).ell((0,-.046,-.140),(.024,.0065,.056),D,.012,rx=-20).ell((.022,-.046,.0),(.016,.024,.018),G,.012,sp=1).keg((0,.024,.050),(0,.080,.058),.034,.022,G,.02)
    k=Teil('Kopf',(0,.070,.056),'Rumpf',.0022,weich=.0015);k.keg((0,-.008,.0),(0,.022,.004),.0235,.019,(.36,.41,.46)).ell((0,.030,.008),(.020,.0195,.024),(.42,.47,.54)).keg((0,.027,.028),(0,.0215,.047),.0052,.0030,(.18,.18,.20),.003,2).ell((0,.0315,.031),(.0048,.0036,.0046),WEISS,.002,fin=2)
    a=Teil('Eye',(0,.034,.015),'Kopf');a.kugel((.0184,0,0),(.0030,.0050,.0050),(.86,.40,.12)).kugel((.0200,0,.0004),(.0020,.0030,.0030),(.03,.02,.02)).kugel((.0216,.0012,.0014),.0007,(1,1,1),6,n=5)
    q=lambda p:p[:,2]*.94+p[:,1]*.55
    f=Teil('Falt',(0,0,0),'Rumpf',.0032,lambda p,g,c:mix(c,np.array(D)*.8,np.clip(2.2*np.maximum(puls(q(p),-.050,.0085),puls(q(p),-.079,.0085))-.6,0,1)*(np.abs(p[:,0])>.028)));f.ell((.041,.008,-.028),(.0135,.034,.084),H,.012,rx=-20,sp=1).ell((.024,.034,-.012),(.026,.019,.062),H,.02,rx=-22,sp=1).keg((.035,-.012,-.082),(.013,-.034,-.146),.0145,.0045,D,.008,sp=1)
    mal=lambda p,g,c:mix(np.where((g[:,1]<0)[:,None],np.array((.78,.80,.83)),np.array(H)),np.array(D),np.maximum(ss(.215,.25,p[:,0]),np.maximum(puls(p[:,2],-.036,.007),puls(p[:,2],-.052,.006))*(p[:,0]<.17)*(g[:,1]>0)))
    s=schwingen((.034,.028,.020),(.125,.003,.008),[((.060,0,-.014),(.080,.0068,.048),-4,H),((.105,.001,-.012),(.050,.0060,.042),0,H)],[((.074,0,-.022),(.106,.0052,.034),17,H),((.018,.001,-.018),(.048,.0058,.041),5,H)],mal,.0032)
    b=[]
    for n,v in (('L',1),('R',-1)):
        t=Teil('Bein'+n,(.021*v,.088,.0),None,.0019).keg((0,0,0),(0,-.083,.002),.0052,.0040,R,.003,2)
        for x,z in ((-.012,.026),(0,.031),(.012,.026),(0,-.018)):t.keg((0,-.0835,.002),(x,-.0850,z),.0036,.0024,R,.003,2)
        b.append(t)
    nick=lambda n,w,d,k:stand(d,[(0,(-14*k,0,0))]+[x for i in range(n) for x in ((d*(i+.35)/n,(24,0,0)),(d*(i+.55)/n,(42,0,0)),(d*(i+.80)/n,(20,0,0)))],rumpf=[(0,(0,0,0)),(d*.12,(w,0,0)),(d*.88,(w,0,0))],kt=[(0,(0,0,0)),(d*.12,(0,-.012,.014)),(d*.88,(0,-.012,.014))])
    glb('taube',[r,k,a,f,*s,*b],dict(
        Idle=stand(7.0,ruck([(0,(0,0,0)),(.9,(0,38,0)),(1.9,(0,38,14)),(2.6,(0,-30,0)),(3.9,(6,-52,0)),(5.0,(0,14,-10)),(6.1,(0,0,0))],.08)),
        Walk=stand(.52,[(0,(4,0,0)),(.13,(-3,0,0)),(.26,(4,0,0)),(.39,(-3,0,0))],kt=[(0,(0,0,.013)),(.17,(0,.001,-.010)),(.26,(0,0,.013)),(.43,(0,.001,-.010))],rumpf=[(0,(3,3,2)),(.26,(3,-3,-2))],bl=[(0,(-30,0,0)),(.26,(30,0,0)),(.39,(-4,0,0))],br=[(0,(30,0,0)),(.13,(-4,0,0)),(.26,(-30,0,0))]),
        Pick=nick(3,34,1.9,1),Flug=flug(.19,52,-34,14,70)))
def tiger(dunkel,staerke):                                   # Tigerzeichnung: Streifen quer zum Koerper, unten hell
    return lambda p,g,c:mix(c,np.array(dunkel),staerke*ss(.25,.8,np.sin(p[:,1]*92+np.sin(p[:,0]*38)*1.3+p[:,2]*34))*(c[:,2]<.62)*ss(-.6,.1,g[:,1]+.4*np.abs(g[:,0])))
def stirn(dunkel):                                           # Kopf: drei Striche auf der Stirn, zwei an den Wangen
    return lambda p,g,c:mix(c,np.array(dunkel),.8*(c[:,2]<.62)*np.maximum(ss(.35,.8,np.cos(p[:,0]*300))*(np.abs(p[:,0])<.028)*ss(.070,.082,p[:,1])*(p[:,2]>-.03)*(p[:,1]<.112),ss(.3,.8,np.sin(p[:,1]*190+1.5))*ss(.040,.050,np.abs(p[:,0]))*(p[:,1]<.062)*(p[:,2]<.045)))
def katzenkopf(pivot,F,W,P,eltern='Rumpf',schlaf=False,mal=None):
    k=Teil('Kopf',pivot,eltern,.0036,mal,.0035);k.keg((0,-.02,-.004),(0,.03,.006),.050,.048,F,.02).ell((0,.050,.010),(.057,.049,.054),F,.02).ell((.024,.031,.040),(.030,.025,.027),F,.015,sp=1).ell((.0115,.022,.064),(.0165,.0135,.0155),W,.008,sp=1).ell((0,.010,.056),(.015,.011,.014),W,.008).ell((0,.0335,.0770),(.0068,.0046,.0055),P,.002,fin=2).ell((.038,.098,.0),(.0215,.036,.0095),F,.014,rz=-13,rx=4,sp=1).ell((.0385,.095,.0078),(.0125,.025,.0050),(.86,.58,.52),.003,rz=-13,rx=4,sp=1)
    if schlaf:k.keg((.015,.0460,.0640),(.025,.0415,.0672),.0027,.0027,(.08,.05,.05),.001,sp=1).keg((.025,.0415,.0672),(.036,.0465,.0605),.0027,.0024,(.08,.05,.05),.001,sp=1);return [k]
    a=Teil('Eye',(0,.052,.0570),'Kopf');a.kugel((.0262,0,0),(.0135,.0140,.0080),(.72,.74,.24),7,n=10).kugel((.0272,0,.0062),(.0040,.0100,.0030),(.02,.02,.02),7).kugel((.0308,.0048,.0080),.0021,(1,1,1),6,n=5);return [k,a]
def katze_sitzt(name='katze_sitzt',F=(.085,.080,.090),W=(.93,.92,.89),P=(.62,.38,.38),t=None,m=None):     # schwarz mit weisser Brust und weissen Pfoten
    r=Teil('Rumpf',(0,0,0),None,.0050,t)
    r.ell((0,.105,-.065),(.102,.102,.115),F).ell((.074,.078,-.025),(.044,.076,.092),F,.02,rx=-12,sp=1).keg((.070,.022,-.01),(.068,.019,.080),.022,.020,W,.015,sp=1).keg((0,.13,-.05),(0,.262,.022),.094,.066,F,.03).ell((0,.225,.045),(.052,.078,.052),W,.02).keg((.036,.20,.050),(.033,.035,.084),.030,.0185,F,.02,sp=1).ell((.033,.019,.100),(.0215,.0170,.030),W,.012,sp=1).keg((0,.265,.026),(0,.315,.044),.058,.050,F,.03)
    s=Teil('Schweif',(0,.040,-.150),'Rumpf',.0044,t);kette(s,[(0,0,0),(.075,-.012,-.022),(.135,-.016,.030),(.150,-.018,.100),(.118,-.019,.160),(.066,-.019,.184)],.0255,.0185,lambda u:F if u<.8 else W)
    glb(name,[r,*katzenkopf((0,.308,.040),F,W,P,mal=m),s],dict(Idle={('Rumpf','s'):[(0,1),(1.9,(1.012,1.004,1.02)),(3.8,1)],('Schweif','r'):[(0,(0,0,0)),(1.0,(0,5,0)),(1.35,(0,-7,0)),(1.7,(0,4,0)),(2.4,(0,0,0)),(3.8,(0,0,0))],('Kopf','r'):[(0,(0,0,0)),(1.9,(2,0,0)),(3.8,(0,0,0))]},
        Putz={('Rumpf','s'):[(0,1),(3.0,1)],('Schweif','r'):[(0,(0,0,0)),(3.0,(0,0,0))],('Kopf','r'):[(0,(0,0,0)),(.4,(40,30,10)),(.75,(50,34,12)),(1.1,(38,30,10)),(1.45,(50,34,12)),(1.8,(38,30,10)),(2.15,(50,34,12)),(2.6,(0,0,0)),(3.0,(0,0,0))]}))
def katze_rot():katze_sitzt('katze_rot',(.74,.42,.19),(.92,.88,.80),(.80,.50,.46),tiger((.46,.21,.07),.85),stirn((.60,.27,.08)))      # rot getigert
def katze_schlaeft():                                        # grau getigert
    F,W,P=(.36,.36,.38),(.93,.92,.90),(.80,.50,.48);t=tiger((.17,.17,.19),.8);r=Teil('Rumpf',(0,0,0),None,.0050,t)
    r.ell((0,.072,-.010),(.150,.074,.125),F).ell((.080,.074,-.030),(.082,.074,.085),F,.03).ell((-.075,.068,-.005),(.070,.066,.080),F,.03).keg((-.03,.030,.095),(-.115,.026,.100),.026,.022,W,.015).keg((.105,.030,.045),(.045,.024,.125),.026,.022,W,.015)
    s=Teil('Schweif',(.135,.035,-.030),'Rumpf',.0044,t);kette(s,[(0,0,0),(.036,-.008,.070),(.012,-.010,.140),(-.050,-.010,.180),(-.110,-.008,.186)],.0265,.0200,F)
    glb('katze_schlaeft',[r,*katzenkopf((-.045,.052,.062),F,W,P,schlaf=True,mal=stirn((.17,.17,.19))),s],dict(Idle={('Rumpf','s'):[(0,1),(1.7,(1.012,1.045,1.012)),(2.1,(1.012,1.045,1.012)),(4.6,1)],('Kopf','r'):[(0,(4,-12,14)),(1.9,(2,-12,14)),(4.6,(4,-12,14))],('Schweif','r'):[(0,(0,0,0)),(2.6,(0,0,0)),(2.9,(0,5,0)),(3.3,(0,-1,0)),(4.6,(0,0,0))]}))
def igel():
    G,H,D=(.80,.66,.50),(.46,.33,.22),(.17,.12,.09);r=Teil('Rumpf',(0,.072,0),None,.0032,lambda p,g,c:mix(c,np.array(G)*.92,ss(-.30,-.80,g[:,1])),.0022)
    r.ell((0,.008,-.012),(.068,.066,.098),H,fin=0).ell((0,-.020,.006),(.056,.042,.088),G,.012)
    n=190;q=np.random.default_rng(6)                         # Stacheln: gleichmaessig verteilt, nach hinten geneigt, Spitze hell
    for i in range(n):
        y=1-(i+.5)/n*1.18;a=i*2.399963;s_=math.sqrt(max(1-y*y,0));d=np.array([math.cos(a)*s_,y,math.sin(a)*s_]);o=d*np.array([.066,.064,.095])+np.array([0,.008,-.012])
        if o[2]>.070 and o[1]<.030:continue
        e=d*np.array([1,1,.8])+np.array([0,.10,-.62])+q.normal(size=3)*.12;e/=np.linalg.norm(e);l=.031+.006*q.random();r.keg(o-e*.006,o+e*l*.62,.0062,.0042,D,.003).keg(o+e*l*.55,o+e*l,.0040,.0010,(.84,.76,.62),.001)
    k=Teil('Kopf',(0,-.018,.074),'Rumpf',.0028,None,.003);k.ell((0,.004,.004),(.041,.038,.036),G,.02).keg((0,-.002,.018),(0,-.007,.056),.028,.0115,G,.012).ell((0,-.0045,.0665),(.0085,.0075,.0075),(.05,.04,.04),.002,fin=2).ell((.034,.030,-.004),(.0120,.0135,.0055),(.58,.44,.33),.004,rz=-24,sp=1).ell((0,.034,-.006),(.034,.012,.020),H,.010)
    a_=Teil('Eye',(0,.011,.027),'Kopf');a_.kugel((.0225,0,0),(.0060,.0066,.0066),(.05,.03,.03)).kugel((.0262,.0026,.0030),.0016,(1,1,1),6,n=5)
    B=[Teil(n_,(x,-.040,z),'Rumpf',.0028).keg((0,0,0),(0,-.020,.002),.0135,.0095,G,.006).ell((0,-.027,.006),(.0100,.0058,.0140),(.42,.30,.22),.004) for n_,x,z in (('VL',.034,.046),('VR',-.034,.046),('HL',.036,-.052),('HR',-.036,-.052))]
    N=((0,(0,0,0)),);z=lambda d,kr=N,rr=N,rt=N,b=None,kt=N:{(t,p):list(q_)+([(d,q_[0][1])] if q_[-1][0]<d else []) for t,p,q_ in [('Kopf','r',kr),('Kopf','t',kt),('Rumpf','r',rr),('Rumpf','t',rt)]+[(n_,'r',(b or {}).get(n_,N)) for n_ in ('VL','VR','HL','HR')]+[(n_,'s',((0,1),)) for n_ in ('VL','VR','HL','HR','Kopf')]+[('Rumpf','s',((0,1),))]}
    s1=[(0,(28,0,0)),(.18,(-28,0,0)),(.36,(28,0,0))];s2=[(0,(-28,0,0)),(.18,(28,0,0)),(.36,(-28,0,0))];rol={k_:v for k_,v in z(2.0,rt=[(0,(0,-.012,0))]).items() if k_[1]!='s'}
    rol|={(n_,'s'):[(0,.001),(2.0,.001)] for n_ in ('VL','VR','HL','HR','Kopf')};rol[('Rumpf','s')]=[(0,(1.10,1.02,.86)),(1.0,(1.12,1.05,.88)),(2.0,(1.10,1.02,.86))];rol[('Rumpf','r')]=[(0,(16,0,0)),(2.0,(16,0,0))]
    glb('igel',[r,k,a_,*B],dict(Idle=z(4.2,[(0,(0,0,0)),(.5,(9,14,0)),(.7,(5,14,0)),(.9,(9,14,0)),(1.6,(-8,-6,0)),(2.4,(9,-18,0)),(2.6,(5,-18,0)),(2.8,(9,-18,0)),(3.6,(0,0,0))]),Walk=z(.36,[(0,(4,3,0)),(.18,(4,-3,0)),(.36,(4,3,0))],[(0,(0,0,3)),(.18,(0,0,-3)),(.36,(0,0,3))],[(0,(0,.001,0)),(.09,(0,.005,0)),(.18,(0,.001,0)),(.27,(0,.005,0)),(.36,(0,.001,0))],dict(VL=s1,HR=s1,VR=s2,HL=s2)),Roll=rol))
def fuchs():                                                 # Stadtfuchs: rostrot, Kehle, Wangen und Schwanzspitze weiss, Beine und Ohrenruecken schwarz
    F,W,S,D=(.80,.36,.11),(.94,.91,.86),(.075,.060,.060),(.52,.24,.10);fell=lambda p,c:np.clip(c*(.90+.20*rausch(p*np.array([1,1,.4]),95))[:,None],0,1)
    rm=lambda p,g,c:mix(mix(fell(p,c),np.array(D),.45*ss(.55,.95,g[:,1])),np.array(W),ss(.10,-.55,g[:,1])*ss(.02,.10,p[:,2])+ss(-.55,-.90,g[:,1])*.7*(p[:,2]<=.10))
    r=Teil('Rumpf',(0,.320,0),None,.0052,rm);r.ell((0,0,.112),(.070,.097,.122),F).ell((0,.008,-.035),(.062,.075,.145),F,.04).ell((0,.012,-.162),(.065,.077,.087),F,.04).ell((.038,-.004,.124),(.033,.066,.052),F,.03,sp=1).ell((.037,0,-.170),(.036,.063,.060),F,.03,sp=1).keg((0,.036,.148),(0,.085,.200),.068,.056,F,.04)
    km=lambda p,g,c:mix(fell(p,c),np.array(W),np.where(p[:,2]>.045,ss(.108,.094,p[:,1]+.16*np.maximum(0,.110-p[:,2])),ss(.2,.7,g[:,2])*ss(.085,.06,p[:,1]))*(c.min(1)>.09))
    k=Teil('Kopf',(0,.064,.186),'Rumpf',.0036,km,.0025);k.keg((0,-.012,-.006),(0,.076,.042),.052,.042,F).ell((0,.112,.066),(.049,.042,.052),F,.03).ell((.032,.096,.078),(.030,.026,.030),F,.018,sp=1).ell((0,.112,.096),(.034,.028,.034),F,.02).keg((0,.103,.112),(0,.090,.176),.0235,.0125,F,.016).ell((0,.0955,.1865),(.0095,.0080,.0085),S,.003,fin=2).ell((0,.081,.146),(.0135,.0080,.034),W,.008)
    a=Teil('Eye',(0,.1185,.1080),'Kopf');a.kugel((.0238,0,0),(.0088,.0088,.0085),(.84,.52,.12),7,n=10).kugel((.0258,0,.0040),(.0038,.0072,.0050),(.02,.02,.02),7).kugel((.0290,.0036,.0078),.0018,(1,1,1),6,n=5)
    q=[];b=[]
    for n,v in (('L',1),('R',-1)):
        q.append(Teil('Ohr'+n,(.027*v,.142,.050),'Kopf',.0030,lambda p,g,c:mix(c,np.array(S),ss(.10,-.25,g[:,2])*ss(.010,.024,p[:,1])),.002).keg((0,-.006,0),(.0075*v,.030,0),.0205,.0125,F,.006).keg((.0075*v,.030,0),(.0115*v,.064,-.002),.0125,.0030,F,.006).ell((.0062*v,.024,.0125),(.0095,.024,.0060),W,.003,rz=-10*v))
        so=lambda y:(lambda p,g,c:mix(fell(p,c),np.array(S),ss(y+.03,y-.02,p[:,1])))
        b+=[Teil('V'+n,(.045*v,-.040,.134),'Rumpf',.0042,so(-.082)).keg((0,.02,0),(0,-.118,-.011),.032,.0182,F),Teil('V'+n+'2',(0,-.118,-.011),'V'+n,.0036).keg((0,0,0),(0,-.130,.007),.0175,.0128,S).ell((0,-.150,.019),(.0172,.0122,.027),S,.010),
            Teil('H'+n,(.042*v,-.008,-.170),'Rumpf',.0044,so(-.150)).keg((0,0,0),(.003*v,-.118,.037),.050,.028,F),Teil('H'+n+'2',(.003*v,-.118,.037),'H'+n,.0036,so(-.035)).keg((0,0,0),(0,-.072,-.062),.0250,.0152,F),
            Teil('H'+n+'3',(0,-.072,-.062),'H'+n+'2',.0036).keg((0,0,0),(0,-.090,.009),.0150,.0126,S).ell((0,-.1100,.026),(.0168,.0118,.027),S,.010)]
    sm=lambda y:(lambda p,g,c:mix(fell(p,c),np.array(S),.55*ss(.2,.9,g[:,1])*(c.min(1)<.5)*y))
    q+=[Teil('Rute',(0,.038,-.228),'Rumpf',.0048,sm(.5)).keg((0,-.002,.02),(0,-.040,-.115),.020,.043,F),Teil('Rute2',(0,-.040,-.115),'Rute',.0048,sm(1)).keg((0,0,0),(0,-.034,-.125),.043,.040,F).keg((0,-.036,-.135),(0,-.042,-.215),.037,.008,W,.012)]
    def z(d,**s):                                            # Namen wie Kopf_r; letzte Stelle = erste, damit die Bewegung rund laeuft
        return {tuple(n.rsplit('_',1)):list(l)+([(d,l[0][1])] if l[-1][0]<d else []) for n,l in s.items()}
    fest=lambda d,*w:[(0,w),(d,w)];T=.50;lauf=lambda ph,l:sorted([((t+ph)%1*T,w) for t,w in l]+[(T if ph==0 else 0,next(w for t,w in l if abs((t+ph)%1)<1e-6))])
    # Trab wie an einer Schnur: schraeg gegenueberliegende Beine bewegen sich gemeinsam
    vo=[(0,(-26,0,0)),(.25,(0,0,0)),(.5,(27,0,0)),(.75,(-8,0,0))];v2=[(0,(0,0,0)),(.25,(0,0,0)),(.5,(10,0,0)),(.75,(64,0,0))];hi=[(0,(-24,0,0)),(.25,(2,0,0)),(.5,(26,0,0)),(.75,(-12,0,0))];h2=[(0,(6,0,0)),(.25,(-4,0,0)),(.5,(-14,0,0)),(.75,(46,0,0))];h3=[(0,(-6,0,0)),(.25,(2,0,0)),(.5,(20,0,0)),(.75,(-34,0,0))]
    gang={(n,'r'):lauf(p,l) for n,p,l in (('VL',0,vo),('VL2',0,v2),('HR',0,hi),('HR2',0,h2),('HR3',0,h3),('VR',.5,vo),('VR2',.5,v2),('HL',.5,hi),('HL2',.5,h2),('HL3',.5,h3))}
    glb('fuchs',[r,k,a,*q,*b],dict(
        Idle=z(6.0,Rumpf_s=[(0,1),(1.5,(1.012,1.010,1)),(3,1),(4.5,(1.012,1.010,1))],Kopf_r=ruck([(0,(0,0,0)),(1.1,(-4,34,6)),(2.7,(-4,-28,-3)),(4.3,(6,8,0)),(5.4,(0,0,0))],.28),Rute_r=[(0,(0,0,0)),(1.6,(0,9,0)),(3.4,(0,-7,0)),(5,(0,3,0))],Rute2_r=[(0,(0,0,0)),(1.9,(0,12,0)),(3.7,(0,-10,0))],OhrL_r=ruck([(0,(0,0,0)),(1.6,(0,-34,0)),(2.0,(0,0,0)),(4.8,(0,-26,0)),(5.1,(0,0,0))],.08),OhrR_r=ruck([(0,(0,0,0)),(3.1,(0,34,0)),(3.5,(0,0,0))],.08)),
        Schnupper=z(2.4,Rumpf_r=fest(2.4,7,0,0),Rumpf_t=fest(2.4,0,-.012,0),VL_r=fest(2.4,-20,0,0),VR_r=fest(2.4,6,0,0),VL2_r=fest(2.4,8,0,0),HL_r=fest(2.4,-9,0,0),HR_r=fest(2.4,-9,0,0),Kopf_r=[(0,(72,-12,0)),(.3,(68,-9,0)),(.6,(73,-4,0)),(.9,(68,4,0)),(1.2,(73,12,0)),(1.5,(68,9,0)),(1.8,(73,3,0)),(2.1,(68,-6,0))],Rute_r=fest(2.4,-8,0,0),Rute2_r=[(0,(0,-6,0)),(1.2,(0,6,0))]),
        Sitz=z(5.0,Rumpf_r=fest(5,-52,0,0),Rumpf_t=fest(5,0,-.131,0),VL_r=fest(5,37,0,0),VR_r=fest(5,37,0,0),VL2_r=fest(5,3,0,0),VR2_r=fest(5,3,0,0),HL_r=fest(5,-24,9,0),HR_r=fest(5,-24,-9,0),HL2_r=fest(5,106,0,0),HR2_r=fest(5,106,0,0),HL3_r=fest(5,-112,0,0),HR3_r=fest(5,-112,0,0),
            Kopf_r=ruck([(0,(57,0,0)),(1.3,(54,26,8)),(2.8,(57,-22,-5)),(4.1,(57,0,0))],.30),Rute_r=[(0,(60,16,0)),(2.5,(60,20,0))],Rute2_r=[(0,(-14,44,0)),(1.2,(-14,50,0)),(2.4,(-14,42,0)),(3.8,(-14,49,0))],OhrL_r=ruck([(0,(0,0,0)),(2.1,(0,-32,0)),(2.4,(0,0,0))],.08),OhrR_r=ruck([(0,(0,0,0)),(3.6,(0,32,0)),(3.9,(0,0,0))],.08)),
        Walk={**gang,**z(T,Rumpf_t=[(0,(0,-.009,0)),(T/4,(0,.008,0)),(T/2,(0,-.009,0)),(T*3/4,(0,.008,0))],Rumpf_r=[(0,(1,1.5,0)),(T/2,(1,-1.5,0))],Kopf_r=[(0,(6,0,0)),(T/4,(9,0,0)),(T/2,(6,0,0)),(T*3/4,(9,0,0))],Rute_r=[(0,(16,4,0)),(T/2,(16,-4,0))],Rute2_r=[(0,(4,6,0)),(T/2,(4,-6,0))])}))
ALLE=dict(taube=taube,katze_sitzt=katze_sitzt,katze_rot=katze_rot,katze_schlaeft=katze_schlaeft,igel=igel,fuchs=fuchs)
def eins(n):ALLE[n]()
if __name__=='__main__':
    L=sys.argv[1:] or list(ALLE)
    with Pool(4) as p:p.map(eins,L,1)
