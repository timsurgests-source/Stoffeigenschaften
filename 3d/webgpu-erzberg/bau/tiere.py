# Tiere in Erzberg: Koerper aus weich verschmolzenen Ellipsoiden und Kegeln (Abstandsfunktion -> Netz), dazu kleine Bewegungen. Schreibt tier_roh/<name>.glb,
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
    def __init__(s,name,ort=(0,0,0),eltern=None,fein=.005,farbig=None,weich=.006,haut=None):s.n,s.o,s.e,s.h,s.f,s.w,s.haut=name,np.array(ort,float),eltern,fein,farbig,weich,haut;s.t=[];s.k=[]    # haut=(Zweig, Verschmelzung, Weichheit des Gelenks): Teil der durchgehenden Haut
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
    def grenze(s,m=0):return np.min([q[1]-q[2].max() if q[0]=='e' else np.minimum(q[1],q[2])-max(q[3]) for q in s.t],0)-m,np.max([q[1]+q[2].max() if q[0]=='e' else np.maximum(q[1],q[2])+max(q[3]) for q in s.t],0)+m
    def netz(s):
        V=[];N=[];C=[];F=[];I=[];n=0
        if s.t:
            lo,hi=s.grenze(3*s.h)
            ax=[np.arange(lo[i],hi[i]+s.h,s.h) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);sh=G.shape[:3];G=G.reshape(-1,3);D=np.concatenate([s.d(G[a:a+400000])[0] for a in range(0,len(G),400000)]).reshape(sh)
            v,i,_,_=marching_cubes(D,0,spacing=(s.h,)*3);v=v+lo;e=s.h*.6;g=np.stack([s.d(v+np.eye(3)[a]*e)[0]-s.d(v-np.eye(3)[a]*e)[0] for a in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            a=v[i];fl=np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),g[i].sum(1))<0;i=i.copy();i[fl]=i[fl][:,[0,2,1]];_,c,f=s.d(v)
            if s.f:c=lin(np.clip(s.f(v,g,c**(1/2.2)),0,1))
            V.append(v);N.append(g);C.append(c);F.append(f);I.append(i);n=len(v)
        for c,r,col,fin,m in s.k:
            t,p=np.meshgrid(np.linspace(0,math.pi,m-1),np.linspace(0,2*math.pi,m+1),indexing='ij');u=np.stack([np.sin(t)*np.cos(p),np.cos(t),np.sin(t)*np.sin(p)],-1).reshape(-1,3);w=m+1
            i=np.array([x for a in range(m-2) for b in range(m) for x in ([a*w+b,a*w+b+1,(a+1)*w+b],[a*w+b+1,(a+1)*w+b+1,(a+1)*w+b])]);V.append(c+u*r);N.append(u/r/np.linalg.norm(u/r,axis=1,keepdims=True));C.append(np.broadcast_to(col,u.shape));F.append(np.full(len(u),fin));I.append(i+n);n+=len(u)
        return np.concatenate(V),np.concatenate(N),np.concatenate(C),np.concatenate(F),np.concatenate(I)
def haut(teile,ort,h):                                       # eine Haut ueber mehrere Knochen: alles in Ruhehaltung verschmelzen, je Punkt die zwei naechsten Knochen mit Anteil. teile[0] = Rumpf; Zweig '' = Rumpf/Hals/Kopf, sonst je Bein
    gl=lambda a,b,k:(lambda q:b*(1-q)+a*q-k*q*(1-q))(np.clip(.5+.5*(b-a)/k,0,1));gr=[tuple(x+ort[t.n] for x in t.grenze()) for t in teile]
    def einzel(P):
        E=np.empty((len(teile),len(P)))
        for j,t in enumerate(teile):
            aus=np.linalg.norm(np.maximum(0,np.maximum(gr[j][0]-P,P-gr[j][1])),axis=1);E[j]=aus+.05;m=aus<.07
            if m.any():E[j,m]=t.d(P[m]-ort[t.n])[0]
        return E
    def ganz(P,E=None):
        E=einzel(P) if E is None else E;Z={}
        for j,t in enumerate(teile):z=t.haut[0];Z[z]=E[j] if z not in Z else gl(Z[z],E[j],t.haut[1])
        S=Z.pop('');D=S
        for z,d in Z.items():D=np.minimum(D,gl(S,d,next(t.haut[1] for t in teile if t.haut[0]==z)))
        return D
    B=6;lo=np.min([g[0] for g in gr],0)-3*h;n=np.ceil((np.max([g[1] for g in gr],0)+3*h-lo)/h/B).astype(int);mi=np.stack(np.meshgrid(*[(np.arange(k)+.5)*B*h for k in n],indexing='ij'),-1).reshape(-1,3)+lo;d=ganz(mi);nah=np.abs(d)<B*h*1.35
    G=np.where(np.repeat(np.repeat(np.repeat(d.reshape(n),B,0),B,1),B,2)<0,-1.,1.);M=np.repeat(np.repeat(np.repeat(nah.reshape(n),B,0),B,1),B,2);ix=np.argwhere(M);G[M]=ganz(ix*h+lo)
    v,i,_,_=marching_cubes(G,0,spacing=(h,)*3);v=v+lo;e=h*.7;g=np.stack([ganz(v+np.eye(3)[a]*e)-ganz(v-np.eye(3)[a]*e) for a in range(3)],1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
    a=v[i];fl=np.einsum('ij,ij->i',np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),g[i].sum(1))<0;i=i.copy();i[fl]=i[fl][:,[0,2,1]]
    E=einzel(v);w=np.exp(-np.clip(E,-.01,.3)/.007);w/=w.sum(0);C=np.zeros((len(v),3));F=np.zeros(len(v));best=w.argmax(0)
    for j,t in enumerate(teile):
        m=w[j]>.004;p=v[m]-ort[t.n];_,c,f=t.d(p);c=np.clip(c,0,1)**(1/2.2);C[m]+=w[j,m,None]*lin(np.clip(t.f(p,g[m],c) if t.f else c,0,1));q=best[m]==j;ii=np.flatnonzero(m);F[ii[q]]=f[q]
    J={t.n:j for j,t in enumerate(teile)};nb=[[J[u.n] for u in teile if u.e==t.n]+([J[t.e]] if t.e in J else []) for t in teile];b1=E.argmin(0);b2=np.zeros(len(v),int);w2=np.zeros(len(v))
    for j in range(len(teile)):
        m=np.flatnonzero(b1==j)
        if not len(m) or not nb[j]:continue
        X=np.stack([np.clip(E[k,m]-E[j,m],0,None)/(teile[k] if teile[k].e==teile[j].n else teile[j]).haut[2] for k in nb[j]]);z=X.argmin(0);b2[m]=np.array(nb[j])[z];w2[m]=1/(1+np.exp(np.clip(X[z,np.arange(len(m))],0,40)))
    w2[w2<.02]=0;return v,g,C,F,i,b1,b2,w2
def glb(name,teile,clips):                                   # clips: {Name: {(Teil, 'r'|'t'|'s'): [(Zeit, Werte), …]}}   r = Grad (x,y,z), t = Versatz, s = Groesse
    bin_=bytearray();ac=[];bv=[]
    def pack(a,typ,ct,norm=False):
        while len(bin_)%4:bin_.append(0)
        bv.append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes));bin_.extend(a.tobytes());ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 or typ=='SCALAR' else len(a),type=typ,**({'normalized':True} if norm else {})));return len(ac)-1
    ix={t.n:i for i,t in enumerate(teile)};nodes=[];mesh=[];ges=0;hs=[t for t in teile if t.haut];ort={}
    for t in teile:ort[t.n]=t.o+(ort[t.e] if t.e else 0)
    for t in teile:
        q=dict(name=t.n,translation=[round(float(x),5) for x in t.o]);k=[ix[u.n] for u in teile if u.e==t.n]
        if k:q['children']=k
        if (t.t or t.k) and (not t.haut or t is hs[0]):
            v,n,c,f,i,*bw=haut(hs,ort,t.h) if t.haut else t.netz();v=v-ort[t.n] if bw else v;c4=np.concatenate([np.clip(c,0,1)*65535,np.full((len(c),1),65535)],1).astype(np.uint16);f4=np.zeros((len(f),4),np.uint8);f4[:,0]=f
            hb={} if not bw else dict(_HAUT=pack(np.stack([np.array([ix[u.n] for u in hs])[bw[0]],np.array([ix[u.n] for u in hs])[bw[1]],bw[2]],1).astype(np.float32),'VEC3',5126))
            mesh.append(dict(primitives=[dict(attributes=dict(POSITION=pack(v.astype(np.float32),'VEC3',5126),NORMAL=pack(n.astype(np.float32),'VEC3',5126),COLOR_0=pack(c4,'VEC4',5123,True),_FINISH=pack(f4,'VEC4',5121),**hb),indices=pack(i.astype(np.uint32).reshape(-1),'SCALAR',5125))]));q['mesh']=len(mesh)-1;ges+=len(i)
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
def z(d,**s):                                                # Bewegung aus Namen wie Kopf_r; letzte Stelle = erste, damit sie rund laeuft
    return {tuple(n.rsplit('_',1)):list(l)+([(d,l[0][1])] if l[-1][0]<d else []) for n,l in s.items()}
fest=lambda d,*w:[(0,w),(d,w)]
def gang(T,ph,l):                                            # dieselbe Beinbewegung, um den Anteil ph versetzt
    q=sorted([((t+ph)%1*T,w) for t,w in l]);return q+[(T,q[0][1])]
def gehen(T,vo,v2,hi,h2,h3,**rest):                          # Schritt: hinten links, vorn links, hinten rechts, vorn rechts
    s={}
    for k,v,h in (('L',.25,0),('R',.75,.5)):s.update({('V'+k,'r'):gang(T,v,vo),('V'+k+'2','r'):gang(T,v,v2),('H'+k,'r'):gang(T,h,hi),('H'+k+'2','r'):gang(T,h,h2),('H'+k+'3','r'):gang(T,h,h3)})
    return {**s,**z(T,**rest)}
beide=lambda n,l:{n+'L_r':l,n+'R_r':l};beine2=lambda n,l:{n+'L2_r':l,n+'R2_r':l};beine3=lambda n,l:{n+'L3_r':l,n+'R3_r':l}
VO=[(0,(-20,0,0)),(.25,(-2,0,0)),(.5,(20,0,0)),(.75,(-4,0,0))];V2=[(0,(0,0,0)),(.25,(0,0,0)),(.5,(6,0,0)),(.75,(54,0,0))];HI=[(0,(-18,0,0)),(.25,(2,0,0)),(.5,(21,0,0)),(.75,(-10,0,0))];H2=[(0,(6,0,0)),(.25,(-3,0,0)),(.5,(-12,0,0)),(.75,(36,0,0))];H3=[(0,(-6,0,0)),(.25,(1,0,0)),(.5,(16,0,0)),(.75,(-28,0,0))]
fell=lambda f,st=.24:lambda p,g,c:np.clip(c*(1-st/2+st*rausch(p*np.array([1,1,.4]),f))[:,None],0,1)
def reh(bock=False):                                         # Rehe im graubraunen Herbstkleid: weisser Spiegel, grosse Ohren, schwarze Nase, weisses Kinn; der Bock mit kleinem Gehoern
    F,H,W,S=(.415,.325,.245),(.63,.54,.44),(.95,.93,.88),(.050,.042,.040);fe=fell(70);LF=(.47,.35,.24)
    def leib(p,g,c):
        c=fe(p,g,c);c=mix(c,np.array(H),.75*ss(-.35,-.9,g[:,1]));c=mix(c,np.array(F)*.72,.55*ss(.75,.98,g[:,1]));return mix(c,np.array(W),ss(-.235,-.262,p[:,2])*ss(1.12,.86,np.hypot(p[:,0]/(.060-.18*np.clip(p[:,1]-.02,-.06,.06)),(p[:,1]-.020)/.072)+.10*(rausch(p,60)-.5)))
    r=Teil('Rumpf',(0,.605,0),None,.0046,leib,haut=('',.05,.03));r.ell((0,.004,.165),(.100,.146,.165),F).ell((0,-.002,-.030),(.097,.124,.215),F,.06).ell((0,.034,-.215),(.100,.130,.140),F,.06).ell((.050,-.030,.180),(.050,.100,.076),F,.05,sp=1).ell((.050,.000,-.228),(.055,.110,.100),F,.05,sp=1).ell((0,.052,-.352),(.018,.028,.012),W,.02)
    n=Teil('Hals',(0,.055,.235),'Rumpf',.005,lambda p,g,c:mix(fe(p,g,c),np.array(H),.5*ss(.35,.9,g[:,2])),haut=('',.075,.045));n.keg((0,-.035,-.030),(0,.135,.080),.092,.062,F)
    n2=Teil('Hals2',(0,.135,.080),'Hals',.005,lambda p,g,c:mix(fe(p,g,c),np.array(W),.7*ss(.45,.9,g[:,2])*puls(p[:,1],.085,.035)),haut=('',.04,.040));n2.keg((0,0,0),(0,.130,.062),.062,.049,F)
    def gesicht(p,g,c):
        x,y,z_=np.abs(p[:,0]),p[:,1],p[:,2];c=fell(110,.14)(p,g,c);c=mix(c,np.array((.27,.20,.155)),.65*ss(.026,.010,x)*ss(.095,.120,z_)*ss(.010,.020,y));c=mix(c,np.array(H),.55*ss(.022,.010,y)*ss(.09,.05,z_))
        c=mix(c,np.array((.10,.08,.07)),.85*ss(.112,.124,z_)*ss(.150,.138,z_)*ss(-.004,.002,y)*ss(.016,.009,y));c=mix(c,np.array(W),ss(.000,-.007,y)*ss(.098,.112,z_));c=mix(c,np.array(W),ss(.0115,.0155,x)*ss(.144,.152,z_)*ss(.012,.007,y));c=mix(c,np.array((.12,.09,.075)),.75*ss(.026,.017,np.linalg.norm(p-np.array([.040,.046,.050])*np.sign(p[:,:1]+1e-9)**np.array([1,0,0]),axis=1)))
        return mix(c,np.array(S),ss(.1565,.1610,z_)*ss(-.0040,-.0010,y)*ss(.0165,.0125,x))
    k=Teil('Kopf',(0,.130,.062),'Hals2',.004,gesicht,.003,haut=('',.030,.016));k.keg((0,-.006,-.004),(0,.026,.016),.047,.047,F,.02).ell((0,.034,.030),(.051,.049,.069),F,.02).ell((0,.050,.052),(.035,.031,.045),F,.02).keg((0,.026,.070),(0,.002,.150),.0385,.0245,F,.02).ell((0,-.001,.153),(.0235,.0200,.0170),F,.008).ell((0,.0075,.1655),(.0170,.0125,.0080),S,.003,fin=2)
    if bock:                                                 # Gehoern: zwei Stangen mit je drei Enden, unten rau und dunkel, Spitzen hell
        st=lambda p,g,c:mix(np.broadcast_to(np.array((.24,.17,.12))*1.,c.shape)*(.75+.5*rausch(p,420))[:,None],np.array((.80,.72,.60)),ss(.165,.225,p[:,1]));q=Teil('Gehoern',(0,.075,.024),'Kopf',.0030,st)
        for v in (1,-1):
            q.ell((.021*v,.004,0),(.0150,.0090,.0150),S,.004)
            for A in ([(.021,.004,0),(.030,.060,-.006),(.038,.120,-.010),(.034,.175,-.006),(.030,.215,.004)],[(.036,.098,-.008),(.045,.122,.018),(.048,.150,.030)],[(.037,.140,-.009),(.043,.166,-.028),(.046,.190,-.040)]):kette(q,[(x*v,y,w) for x,y,w in A],.0088 if len(A)>3 else .0062,.0024,S,.004)
    a=Teil('Eye',(0,.046,.050),'Kopf');a.kugel((.0425,0,0),(.0118,.0158,.0165),(.050,.030,.020),7,n=12).kugel((.0518,.0060,.0062),.0032,(1,1,1),6,n=6);o=[];b=[]
    for m,v in (('L',1),('R',-1)):
        innen=lambda p,g,c,v=v:mix(mix(fell(90,.16)(p,g,c),np.array((.86,.74,.64)),ss(.35,.8,g[:,2])*ss(.0,.3,1-np.linalg.norm((p-np.array([.030*v,.062,.004]))/np.array([.027,.062,.03]),axis=1))),np.array((.14,.11,.09)),.8*ss(.112,.128,p[:,1]))
        o.append(Teil('Ohr'+m,(.034*v,.066,-.004),'Kopf',.0036,innen).ell((.030*v,.060,.000),(.0290,.0720,.0125),F,rz=-27*v).keg((0,-.012,0),(.010*v,.018,0),.014,.018,F,.01))
        huf=lambda t,y,q:t.ell((0,y+.022,q-.012),(.0125,.015,.0125),F,.006).keg((0,y+.012,q),(0,y-.018,q+.010),.0135,.0165,S,.003,2);z_=lambda n_:(n_+m,.045,.030)
        b+=[Teil('V'+m,(.056*v,-.045,.195),'Rumpf',.005,fe,haut=z_('V')).keg((0,.02,0),(0,-.215,-.010),.044,.0200,LF),huf(Teil('V'+m+'2',(0,-.215,-.010),'V'+m,.004,fe,haut=('V'+m,.012,.013)).keg((0,0,0),(0,-.265,.004),.0185,.0115,LF),-.300,.012),
            Teil('H'+m,(.056*v,.005,-.245),'Rumpf',.005,fe,haut=z_('H')).keg((0,.0,0),(.004*v,-.205,.055),.078,.036,LF),Teil('H'+m+'2',(.004*v,-.205,.055),'H'+m,.004,fe,haut=('H'+m,.020,.020)).keg((0,0,0),(0,-.145,-.115),.0325,.0170,LF).ell((0,-.138,-.118),(.013,.020,.017),LF,.008),
            huf(Teil('H'+m+'3',(0,-.145,-.115),'H'+m+'2',.004,fe,haut=('H'+m,.012,.013)).keg((0,0,0),(0,-.205,.022),.0160,.0115,LF),-.232,.028)]
    ohr=lambda l:{'OhrL_r':[(t,(x,y,w)) for t,x,y,w in l],'OhrR_r':[(t*1.0,(x,-y,-w)) for t,x,y,w in l]}
    glb('rehbock' if bock else 'reh',[r,n,n2,k,*([q] if bock else []),a,*o,*b],dict(
        Idle=z(8.4,Rumpf_s=[(0,1),(1.4,(1.010,1.008,1)),(2.8,1),(4.2,(1.010,1.008,1)),(5.6,1),(7.0,(1.010,1.008,1))],Hals_r=[(0,(-6,0,0)),(1.0,(-9,8,0)),(3.0,(-9,8,0)),(3.6,(-7,-9,0)),(5.8,(-7,-9,0)),(6.6,(-6,0,0))],Hals2_r=[(0,(-4,0,0)),(1.0,(-6,10,0)),(3.0,(-6,10,0)),(3.6,(-5,-12,0)),(5.8,(-5,-12,0)),(6.6,(-4,0,0))],Kopf_r=[(0,(10,0,0)),(.9,(14,22,4)),(3.0,(17,26,4)),(3.6,(12,-24,-4)),(5.8,(16,-30,-4)),(6.6,(10,0,0))],**ohr([(0,0,0,0),(.6,0,30,8),(1.6,0,30,8),(1.8,0,-34,-10),(2.3,0,0,0),(4.4,0,0,0),(4.6,0,-50,-14),(5.0,0,0,0)])),
        Fress=z(5.2,Rumpf_r=fest(5.2,9,0,0),Rumpf_t=fest(5.2,0,-.040,.02),Hals_r=[(0,(66,0,0)),(.7,(68,3,0)),(1.3,(64,5,0)),(2.0,(68,-2,0)),(2.7,(65,-5,0)),(3.5,(68,-3,0)),(4.3,(65,1,0))],Hals2_r=[(0,(58,0,0)),(.7,(60,3,0)),(1.3,(57,4,0)),(2.0,(60,-2,0)),(2.7,(57,-4,0)),(3.5,(60,-3,0)),(4.3,(58,1,0))],Kopf_r=[(0,(-58,0,0)),(.35,(-51,0,3)),(.7,(-60,0,0)),(1.05,(-52,0,-3)),(1.5,(-60,4,0)),(1.9,(-52,4,2)),(2.4,(-60,0,0)),(2.8,(-53,-4,-2)),(3.3,(-60,-4,0)),(3.7,(-52,0,2)),(4.3,(-60,0,0)),(4.8,(-53,0,0))],**beide('V',fest(5.2,-24,0,0)),**beine2('V',fest(5.2,24,0,0)),**beide('H',fest(5.2,-9,0,0)),**ohr([(0,-10,0,0),(1.2,-10,-40,-10),(1.5,-10,0,0),(3.6,-10,24,6),(4.1,-10,0,0)])),
        Walk=gehen(1.10,VO,V2,HI,H2,H3,Rumpf_t=[(0,(0,-.006,0)),(.275,(0,.006,0)),(.55,(0,-.006,0)),(.825,(0,.006,0))],Rumpf_r=[(0,(0,2,1)),(.55,(0,-2,-1))],Hals_r=[(0,(10,0,0)),(.275,(14,0,0)),(.55,(10,0,0)),(.825,(14,0,0))],Hals2_r=[(0,(4,0,0)),(.275,(7,0,0)),(.55,(4,0,0)),(.825,(7,0,0))],Kopf_r=[(0,(-8,0,0)),(.275,(-14,0,0)),(.55,(-8,0,0)),(.825,(-14,0,0))]),
        Sprung=z(.62,Rumpf_t=[(0,(0,-.050,0)),(.12,(0,.090,0)),(.29,(0,.300,0)),(.45,(0,.110,0)),(.55,(0,-.030,0))],Rumpf_r=[(0,(-6,0,0)),(.12,(-15,0,0)),(.29,(-1,0,0)),(.45,(12,0,0)),(.55,(5,0,0))],Hals_r=[(0,(8,0,0)),(.12,(14,0,0)),(.29,(4,0,0)),(.45,(-2,0,0)),(.55,(4,0,0))],Hals2_r=[(0,(4,0,0)),(.12,(8,0,0)),(.29,(2,0,0)),(.45,(-2,0,0)),(.55,(4,0,0))],Kopf_r=[(0,(-6,0,0)),(.29,(-4,0,0)),(.45,(-10,0,0))],
            **beide('V',[(0,(24,0,0)),(.11,(-42,0,0)),(.29,(-62,0,0)),(.43,(-42,0,0)),(.53,(4,0,0))]),**beine2('V',[(0,(12,0,0)),(.11,(84,0,0)),(.29,(62,0,0)),(.43,(4,0,0)),(.53,(0,0,0))]),**beide('H',[(0,(-32,0,0)),(.12,(42,0,0)),(.29,(50,0,0)),(.45,(-6,0,0)),(.55,(-40,0,0))]),**beine2('H',[(0,(22,0,0)),(.12,(-24,0,0)),(.29,(-14,0,0)),(.45,(38,0,0)),(.55,(32,0,0))]),**beine3('H',[(0,(-10,0,0)),(.12,(30,0,0)),(.29,(38,0,0)),(.45,(-20,0,0)),(.55,(-24,0,0))]),OhrL_r=fest(.62,-34,0,10),OhrR_r=fest(.62,-34,0,-10))))
def rehbock():reh(True)
def ziege(braun=False):                                      # „Kuh des Bergmanns“: weiss mit braunen Flecken oder schokoladenbraun mit hellen Streifen im Gesicht; Hoerner, Bart, Halsband mit Glocke
    W,B,S=(.80,.765,.695),(.34,.205,.135),(.085,.07,.065);F=B if braun else W;fe=fell(48,.22)
    if braun:leib=lambda p,g,c:mix(mix(fe(p,g,c),np.array(S)*1.4,.7*ss(.030,.012,np.abs(p[:,0]))*ss(.6,.9,g[:,1])),np.array((.50,.36,.27)),.6*ss(-.4,-.9,g[:,1]))
    else:leib=lambda p,g,c:mix(fe(p,g,c),np.array(B)*1.15,ss(.02,-.012,np.linalg.norm((p-np.array([.05,.06,-.12]))*np.array([1,1.1,.85]),axis=1)-.125-.05*rausch(p,16))+ss(.02,-.012,np.linalg.norm(p-np.array([-.10,.02,.15]),axis=1)-.075-.05*rausch(p,19)))
    r=Teil('Rumpf',(0,.505,0),None,.0046,leib,haut=('',.05,.03));r.ell((0,0,.125),(.108,.138,.160),F).ell((0,-.018,-.045),(.130,.150,.200),F,.06).ell((0,.010,-.200),(.106,.130,.125),F,.06).ell((.056,-.020,.140),(.050,.096,.072),F,.05,sp=1).ell((.056,-.010,-.200),(.056,.104,.090),F,.05,sp=1).ell((0,.085,-.03),(.045,.050,.22),F,.05)
    n=Teil('Hals',(0,.070,.200),'Rumpf',.005,fe,haut=('',.070,.040));n.keg((0,-.025,-.025),(0,.100,.062),.090,.070,F);n2=Teil('Hals2',(0,.100,.062),'Hals',.005,fe,haut=('',.040,.034));n2.keg((0,0,0),(0,.088,.052),.070,.056,F)
    bd=Teil('Band',(0,.082,.050),'Hals',.0034,None,.002);bd.ell((0,0,0),(.0900,.0330,.0900),(.10,.16,.42) if braun else (.72,.06,.05),.001,rx=32,fin=3);bd.kugel((0,-.062,.084),(.021,.026,.018),(.95,.70,.22),4,0,12).kugel((0,-.088,.085),(.024,.006,.021),(.95,.70,.22),4,0,12)
    streif=lambda p,g,c:mix(fell(80,.16)(p,g,c),np.array(W),ss(.0055,.0015,np.abs(np.abs(p[:,0])-.026-.10*np.clip(.10-p[:,2],0,.1)))*ss(.030,.045,p[:,2])*(p[:,1]>.0)+ss(.108,.120,p[:,2])) if braun else mix(fell(80,.12)(p,g,c),np.array(B)*1.15,ss(.006,-.004,np.linalg.norm((p-np.array([.040,.050,.035]))*np.array([1,.8,.8]),axis=1)-.036))
    k=Teil('Kopf',(0,.088,.052),'Hals2',.004,lambda p,g,c:mix(streif(p,g,c),np.array((.42,.24,.22)),.8*ss(.1600,.1655,p[:,2])*ss(.002,.006,p[:,1])*ss(.016,.011,np.abs(p[:,0]))),.003,haut=('',.028,.016));k.keg((0,-.006,-.006),(0,.026,.016),.052,.050,F,.02).ell((0,.032,.026),(.051,.050,.062),F,.02).ell((0,.056,.022),(.034,.024,.034),F,.02).keg((0,.030,.066),(0,.004,.146),.0385,.0275,F,.02).ell((0,.004,.152),(.0265,.0215,.0170),F,.01)
    q=Teil('Horn',(0,.070,.006),'Kopf',.0032,lambda p,g,c:np.clip(c*(.80+.34*np.sin(np.linalg.norm(p,axis=1)*330))[:,None],0,1))
    for v in (1,-1):kette(q,[(.021*v,-.004,0),(.028*v,.060,-.012),(.040*v,.112,-.052),(.056*v,.130,-.112),(.070*v,.112,-.160)],.0165,.0045,(.36,.31,.26),.004)
    m=Teil('Kiefer',(0,-.006,.050),'Kopf',.0036,None,.003);m.ell((0,-.012,.050),(.0245,.0125,.050),W if not braun else (.62,.52,.44)).keg((0,-.018,.080),(0,-.108,.070),.0150,.0030,W if not braun else (.42,.29,.21),.012)
    a=Teil('Eye',(0,.044,.044),'Kopf');a.kugel((.0425,0,0),(.0105,.0135,.0145),(.86,.62,.20),7,n=12).kugel((.0482,0,.0018),(.0052,.0036,.0084),(.02,.02,.02),7,n=8).kugel((.0520,.0055,.0062),.0026,(1,1,1),6,n=6);o=[];b=[]
    t=Teil('Schwanz',(0,.095,-.300),'Rumpf',.0044,fe).keg((0,-.01,.01),(0,.055,-.030),.022,.008,F)
    for h,v in (('L',1),('R',-1)):
        o.append(Teil('Ohr'+h,(.043*v,.050,-.008),'Kopf',.0036,lambda p,g,c:mix(fe(p,g,c),np.array((.84,.60,.54)),.8*ss(.35,.8,g[:,2])*ss(.012,.028,np.abs(p[:,0])))).ell((.050*v,-.004,.0),(.056,.0245,.0110),F,rz=-10*v).keg((-.004*v,0,0),(.020*v,0,0),.013,.018,F,.01))
        huf=lambda t_,y,w:t_.keg((0,y+.014,w),(0,y-.020,w+.007),.0185,.0215,S,.003,2)
        b+=[Teil('V'+h,(.064*v,-.045,.145),'Rumpf',.005,fe,haut=('V'+h,.045,.030)).keg((0,.02,0),(0,-.185,-.006),.045,.0250,F),huf(Teil('V'+h+'2',(0,-.185,-.006),'V'+h,.004,fe,haut=('V'+h,.012,.014)).keg((0,0,0),(0,-.205,.004),.0225,.0160,F),-.236,.008),
            Teil('H'+h,(.064*v,.005,-.190),'Rumpf',.005,fe,haut=('H'+h,.045,.030)).keg((0,0,0),(.004*v,-.175,.045),.074,.038,F),Teil('H'+h+'2',(.004*v,-.175,.045),'H'+h,.004,fe,haut=('H'+h,.020,.020)).keg((0,0,0),(0,-.115,-.088),.0335,.0205,F),huf(Teil('H'+h+'3',(0,-.115,-.088),'H'+h+'2',.004,fe,haut=('H'+h,.012,.014)).keg((0,0,0),(0,-.165,.014),.0195,.0155,F),-.196,.018)]
    kau=lambda d,m_:[(d*i/(2*m_),((3 if i%2 else 13),0,(4 if i%4==1 else -4 if i%4==3 else 0))) for i in range(2*m_+1)];we=lambda d,m_,w:[(d*i/(2*m_),(0,w*(1 if i%2 else -1),0)) for i in range(2*m_+1)]
    ohr=lambda l:{'OhrL_r':[(t_,(x,y,w)) for t_,x,y,w in l],'OhrR_r':[(t_,(x,-y,-w)) for t_,x,y,w in l]}
    glb('ziege_braun' if braun else 'ziege',[r,n,n2,bd,k,q,m,a,*o,t,*b],dict(
        Idle=z(6.6,Rumpf_s=[(0,1),(1.1,(1.012,1.010,1)),(2.2,1),(3.3,(1.012,1.010,1)),(4.4,1),(5.5,(1.012,1.010,1))],Hals_r=[(0,(-3,0,0)),(1.4,(-5,5,0)),(3.0,(-5,5,0)),(3.7,(-3,-7,0)),(5.4,(-3,-7,0))],Hals2_r=[(0,(-3,0,0)),(1.4,(-5,8,0)),(3.0,(-5,8,0)),(3.7,(-3,-10,0)),(5.4,(-3,-10,0))],Kopf_r=[(0,(10,0,0)),(1.4,(10,18,6)),(3.0,(12,18,6)),(3.7,(10,-20,-5)),(5.4,(8,-22,-5))],Kiefer_r=kau(6.6,11),Schwanz_r=[(0,(0,0,0)),(2.0,(0,0,0)),(2.15,(0,24,0)),(2.3,(0,-24,0)),(2.45,(0,24,0)),(2.6,(0,-24,0)),(2.8,(0,0,0))],**ohr([(0,0,0,0),(.9,0,0,0),(1.1,0,0,20),(1.3,0,0,-6),(1.5,0,0,0),(4.4,0,0,0),(4.6,0,0,22),(4.9,0,0,0)])),
        Fress=z(4.4,Rumpf_r=fest(4.4,7,0,0),Rumpf_t=fest(4.4,0,-.022,.01),Hals_r=[(0,(56,0,0)),(.6,(58,3,0)),(1.2,(55,5,0)),(1.9,(58,-1,0)),(2.6,(55,-5,0)),(3.4,(58,-2,0))],Hals2_r=[(0,(52,0,0)),(.6,(54,3,0)),(1.2,(51,4,0)),(1.9,(54,-1,0)),(2.6,(51,-4,0)),(3.4,(54,-2,0))],Kopf_r=[(0,(-50,0,0)),(.3,(-42,0,4)),(.6,(-52,0,0)),(1.0,(-43,0,-4)),(1.4,(-52,4,0)),(1.9,(-44,4,3)),(2.4,(-52,0,0)),(2.8,(-44,-4,-3)),(3.3,(-52,-4,0)),(3.8,(-44,0,3))],Kiefer_r=kau(4.4,9),Schwanz_r=[(0,(0,0,0)),(1.0,(0,0,0)),(1.12,(0,22,0)),(1.24,(0,-22,0)),(1.36,(0,22,0)),(1.5,(0,0,0))],**beide('V',fest(4.4,-19,0,0)),**beine2('V',fest(4.4,20,0,0)),**beide('H',fest(4.4,-7,0,0)),**ohr([(0,0,0,0),(1.8,0,0,0),(2.0,0,0,24),(2.3,0,0,0)])),
        Walk=gehen(.94,VO,V2,HI,H2,H3,Rumpf_t=[(0,(0,-.006,0)),(.235,(0,.006,0)),(.47,(0,-.006,0)),(.705,(0,.006,0))],Rumpf_r=[(0,(0,2,2)),(.47,(0,-2,-2))],Hals_r=[(0,(8,0,0)),(.235,(12,0,0)),(.47,(8,0,0)),(.705,(12,0,0))],Hals2_r=[(0,(3,0,0)),(.235,(5,0,0)),(.47,(3,0,0)),(.705,(5,0,0))],Kopf_r=[(0,(-5,0,0)),(.235,(-11,0,0)),(.47,(-5,0,0)),(.705,(-11,0,0))],Kiefer_r=fest(.94,3,0,0),Schwanz_r=we(.94,1,9)),
        Meck=z(1.6,Hals_r=[(0,(-3,0,0)),(.25,(-8,0,0)),(1.15,(-7,0,0))],Hals2_r=[(0,(-3,0,0)),(.25,(-6,0,0)),(1.15,(-5,0,0))],Kopf_r=[(0,(8,0,0)),(.25,(-14,0,0)),(1.15,(-12,0,0))],Kiefer_r=[(0,(3,0,0)),(.22,(24,0,0)),(.34,(17,0,0)),(.46,(25,0,0)),(.58,(17,0,0)),(.70,(25,0,0)),(.82,(17,0,0)),(.94,(23,0,0)),(1.15,(3,0,0))],Schwanz_r=we(1.6,6,16),**ohr([(0,0,0,0),(.25,0,0,-16),(1.15,0,0,0)])),
        Huepf=z(.74,Rumpf_t=[(0,(0,-.040,0)),(.14,(0,.060,0)),(.32,(0,.190,0)),(.50,(0,.060,0)),(.62,(0,-.040,0))],Rumpf_r=[(0,(0,0,0)),(.16,(-14,6,4)),(.34,(4,10,6)),(.50,(12,4,0)),(.62,(0,0,0))],Hals_r=[(0,(4,0,0)),(.32,(-6,0,0))],Kopf_r=[(0,(0,0,0)),(.32,(-6,-10,-8))],Kiefer_r=fest(.74,4,0,0),
            **beide('V',[(0,(10,0,0)),(.14,(-30,0,0)),(.32,(-46,0,0)),(.50,(-8,0,0))]),**beine2('V',[(0,(8,0,0)),(.14,(56,0,0)),(.32,(52,0,0)),(.50,(4,0,0))]),**beide('H',[(0,(-16,0,0)),(.14,(26,0,0)),(.32,(34,0,0)),(.50,(-6,0,0))]),**beine2('H',[(0,(24,0,0)),(.14,(-10,0,0)),(.32,(4,0,0)),(.50,(20,0,0))]),**beine3('H',[(0,(-10,0,0)),(.14,(16,0,0)),(.32,(26,0,0)),(.50,(-14,0,0))]),Schwanz_r=we(.74,2,20),OhrL_r=[(0,(0,0,0)),(.32,(0,0,30))],OhrR_r=[(0,(0,0,0)),(.32,(0,0,-30))])))
def ziege_braun():ziege(True)
def fledermaus():                                            # Mausohr im Stollen: haengt kopfueber, die Fluegel wie ein Mantel; im Flug spannt sich die Haut zwischen langen Fingern
    F,H,D=(.36,.255,.185),(.50,.405,.325),(.150,.110,.100);fe=fell(260,.30)
    r=Teil('Rumpf',(0,0,0),None,.0022,lambda p,g,c:mix(fe(p,g,c),np.array(H),.8*ss(-.1,-.7,g[:,1])*(p[:,2]<.040)));r.ell((0,0,0),(.0200,.0185,.0340),F).ell((0,.003,.034),(.0170,.0160,.0180),F,.012).ell((0,-.0005,.050),(.0085,.0070,.0090),(.30,.20,.16),.006).ell((0,.0010,.0590),(.0034,.0026,.0022),(.10,.07,.07),.001,fin=2).keg((.0065,-.010,-.030),(.0105,-.013,-.050),.0030,.0018,D,.003,sp=1).keg((0,-.002,-.032),(0,-.003,-.060),.0042,.0015,D,.004)
    o=Teil('Ohren',(0,.012,.034),'Rumpf',.0018,lambda p,g,c:mix(c,np.array((.78,.52,.46)),.8*ss(.3,.8,g[:,2])*ss(.004,.010,p[:,1]))).ell((.0115,.0130,.0),(.0080,.0170,.0034),F,.002,rz=-20,sp=1);a=Teil('Eye',(0,.0070,.0445),'Rumpf').kugel((.0098,0,0),.0030,(.03,.02,.02),n=7).kugel((.0114,.0014,.0016),.0010,(1,1,1),6,n=5)
    haut=lambda p,g,c:mix(c,np.array((.30,.19,.165)),.55*rausch(p*np.array([1,0,1]),55))
    def fl(v,n,e,ort,L):                                     # Haut als duenne Scheiben, Knochen als Staebe
        t=Teil(n,ort,e,.0024,haut)
        for c,rr,ry in L[0]:t.ell((c[0]*v,c[1],c[2]),rr,D,.006,ry=ry*v)
        for p,q,ra in L[1]:t.keg((p[0]*v,p[1],p[2]),(q[0]*v,q[1],q[2]),ra,ra*.6,(.26,.18,.15),.002)
        return t
    I=([((.052,0,-.014),(.052,.0026,.036),0),((.030,0,-.024),(.030,.0026,.030),0)],[((0,.001,.010),(.046,.002,.026),.0036),((.046,.002,.026),(.100,.001,.018),.0030)]);A=([((.050,0,-.022),(.052,.0024,.036),8),((.096,0,-.018),(.044,.0022,.024),24),((.012,0,-.022),(.024,.0025,.032),0)],[((0,.001,0),(.070,.0005,.006),.0026),((.070,.0005,.006),(.136,0,-.022),.0020),((0,.001,0),(.040,0,-.052),.0018),((0,.001,0),(.080,0,-.040),.0018)])
    T=[]
    for n,v in (('SchwingeL',1),('SchwingeR',-1)):T+=[fl(v,n,'Rumpf',(.014*v,.004,.010),I),fl(v,n+'2',n,(.100*v,.001,.018),A)]
    def schlag(d,hoch,tief,neig):
        n=9;zt=[d*i/(n-1) for i in range(n)];s={('Rumpf','r'):[(0,(neig,0,0)),(d,(neig,0,0))]}
        for k,v in (('L',1),('R',-1)):s[('Schwinge'+k,'r')]=[(q,(0,0,(tief+(hoch-tief)*(.5+.5*math.cos(2*math.pi*i/(n-1))))*v)) for i,q in enumerate(zt)];s[('Schwinge'+k+'2','r')]=[(q,(0,(16+16*math.cos(2*math.pi*i/(n-1)+1.2))*v,-(hoch-tief)*.40*math.sin(2*math.pi*i/(n-1)+.5)*v)) for i,q in enumerate(zt)]
        s[('Rumpf','t')]=[(q,(0,-.012*math.cos(2*math.pi*i/(n-1)),0)) for i,q in enumerate(zt)];return s
    zu=lambda d:{**{('Schwinge'+k,'r'):fest(d,-48,81*v,0) for k,v in (('L',1),('R',-1))},**{('Schwinge'+k+'2','r'):fest(d,0,-171*v,-9*v) for k,v in (('L',1),('R',-1))},**{('Schwinge'+k,'s'):fest(d,.86,1,.62) for k in 'LR'},**{('Schwinge'+k+'2','s'):fest(d,.80,1,.80) for k in 'LR'}}   # Oberarm am Koerper entlang, Unterarm zurueckgeklappt: die Haut liegt an wie ein Mantel
    glb('fledermaus',[r,o,a,*T],dict(Flug=schlag(.17,58,-44,-6),Haeng={**zu(5.6),**z(5.6,Rumpf_r=[(0,(90,0,0)),(1.6,(90,0,5)),(3.0,(90,0,-4)),(4.4,(90,0,3))],Rumpf_t=fest(5.6,0,-.066,0),Ohren_r=[(0,(0,0,0)),(2.0,(0,0,0)),(2.1,(18,0,0)),(2.25,(0,0,0)),(2.4,(18,0,0)),(2.6,(0,0,0))])}))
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
ALLE=dict(dohle=dohle,reh=reh,rehbock=rehbock,ziege=ziege,ziege_braun=ziege_braun,fledermaus=fledermaus,hase=hase,katze_schlaeft=katze_schlaeft)
def eins(n):ALLE[n]()
if __name__=='__main__':
    L=sys.argv[1:] or list(ALLE)
    with Pool(4) as p:p.map(eins,L,1)
