# Tiere in Kristalltal: Koerper aus weich verschmolzenen Ellipsoiden und Kegeln (Abstandsfunktion -> Netz), dazu kleine Bewegungen. Schreibt tier_roh/<name>.glb,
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
def glb(name,teile,clips,gross=1.):                                   # clips: {Name: {(Teil, 'r'|'t'|'s'): [(Zeit, Werte), …]}}   r = Grad (x,y,z), t = Versatz, s = Groesse
    bin_=bytearray();ac=[];bv=[]
    def pack(a,typ,ct,norm=False):
        while len(bin_)%4:bin_.append(0)
        bv.append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes));bin_.extend(a.tobytes());ac.append(dict(bufferView=len(bv)-1,componentType=ct,count=len(a) if a.ndim>1 or typ=='SCALAR' else len(a),type=typ,**({'normalized':True} if norm else {})));return len(ac)-1
    ix={t.n:i for i,t in enumerate(teile)};nodes=[];mesh=[];ges=0;hs=[t for t in teile if t.haut];ort={}        # gross = beim Schreiben vergroessern
    for t in teile:ort[t.n]=t.o+(ort[t.e] if t.e else 0)
    for t in teile:
        q=dict(name=t.n,translation=[round(float(x)*gross,5) for x in t.o]);k=[ix[u.n] for u in teile if u.e==t.n]
        if k:q['children']=k
        if (t.t or t.k) and (not t.haut or t is hs[0]):
            v,n,c,f,i,*bw=haut(hs,ort,t.h) if t.haut else t.netz();v=(v-ort[t.n] if bw else v)*gross;c4=np.concatenate([np.clip(c,0,1)*65535,np.full((len(c),1),65535)],1).astype(np.uint16);f4=np.zeros((len(f),4),np.uint8);f4[:,0]=f
            hb={} if not bw else dict(_HAUT=pack(np.stack([np.array([ix[u.n] for u in hs])[bw[0]],np.array([ix[u.n] for u in hs])[bw[1]],bw[2]],1).astype(np.float32),'VEC3',5126))
            mesh.append(dict(primitives=[dict(attributes=dict(POSITION=pack(v.astype(np.float32),'VEC3',5126),NORMAL=pack(n.astype(np.float32),'VEC3',5126),COLOR_0=pack(c4,'VEC4',5123,True),_FINISH=pack(f4,'VEC4',5121),**hb),indices=pack(i.astype(np.uint32).reshape(-1),'SCALAR',5125))]));q['mesh']=len(mesh)-1;ges+=len(i)
        nodes.append(q)
    an=[]
    for cn,spur in clips.items():
        S=[];K=[]
        for (tn,p),kf in spur.items():
            z=np.array([a for a,_ in kf],np.float32);w=np.array([quat(*b) if p=='r' else ((teile[ix[tn]].o+np.array(b))*gross if p=='t' else np.broadcast_to(np.maximum(b,1e-3),3)) for _,b in kf],np.float32)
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
def gaemse():                                                # im dunklen Winterfell: kraeftiger Hals, Rueckenmaehne, helles Gesicht mit dunklem Streifen durch das Auge, hakenfoermige Hoerner (Krucken)
    F,H,W,S=(.250,.185,.140),(.50,.40,.30),(.88,.80,.67),(.050,.042,.040);fe=fell(60,.34);LF=(.170,.125,.100)
    def leib(p,g,c):
        c=fe(p,g,c);c=mix(c,np.array(H),.60*ss(-.55,-.95,g[:,1]));c=mix(c,np.array(S)*1.3,.85*ss(.040,.018,np.abs(p[:,0]))*ss(.6,.9,g[:,1]));return mix(c,np.array(W),ss(-.255,-.285,p[:,2])*ss(1.1,.8,np.hypot(p[:,0]/.046,(p[:,1]-.010)/.060)+.10*(rausch(p,60)-.5)))
    r=Teil('Rumpf',(0,.605,0),None,.0046,leib,haut=('',.05,.03));r.ell((0,.002,.165),(.114,.158,.165),F).ell((0,-.010,-.030),(.112,.140,.215),F,.06).ell((0,.028,-.210),(.110,.134,.136),F,.06).ell((.054,-.030,.175),(.054,.104,.080),F,.05,sp=1).ell((.052,.000,-.222),(.060,.112,.100),F,.05,sp=1).ell((0,.128,.07),(.026,.040,.190),F,.05).ell((0,.070,-.345),(.017,.040,.015),S,.02)
    n=Teil('Hals',(0,.055,.235),'Rumpf',.005,lambda p,g,c:mix(fe(p,g,c),np.array(H),.5*ss(.35,.9,g[:,2])),haut=('',.075,.045));n.keg((0,-.035,-.030),(0,.135,.080),.108,.078,F)
    n2=Teil('Hals2',(0,.135,.080),'Hals',.005,lambda p,g,c:mix(fe(p,g,c),np.array(W),.7*ss(.45,.9,g[:,2])*puls(p[:,1],.085,.035)),haut=('',.04,.040));n2.keg((0,0,0),(0,.130,.062),.077,.058,F)
    def gesicht(p,g,c):
        x,y,z_=np.abs(p[:,0]),p[:,1],p[:,2];c=fell(110,.14)(p,g,c);c=mix(c,np.array(W),ss(-.010,.020,z_)*ss(.075,.055,y));c=mix(c,np.array((.62,.50,.38)),.55*ss(.020,.008,x)*ss(.03,.06,z_)*ss(.02,.04,y));t=np.clip((z_-.030)/.105,0,1);c=mix(c,np.array(S)*1.4,.94*ss(.0165,.0095,np.abs(y-(.047-.036*t)))*ss(.018,.024,x)*ss(-.02,.0,z_)*ss(.140,.128,z_))
        
        return mix(c,np.array(S),ss(.1565,.1610,z_)*ss(-.0040,-.0010,y)*ss(.0165,.0125,x))
    k=Teil('Kopf',(0,.130,.062),'Hals2',.004,gesicht,.003,haut=('',.030,.016));k.keg((0,-.006,-.004),(0,.026,.016),.047,.047,F,.02).ell((0,.034,.030),(.051,.049,.069),F,.02).ell((0,.050,.052),(.035,.031,.045),F,.02).keg((0,.026,.070),(0,.002,.150),.0385,.0245,F,.02).ell((0,-.001,.153),(.0235,.0200,.0170),F,.008).ell((0,.0075,.1655),(.0170,.0125,.0080),S,.003,fin=2)
    # Krucken: steigen fast gerade auf und biegen oben wie ein Haken nach hinten
    q=Teil('Krucken',(0,.070,.030),'Kopf',.0028,lambda p,g,c:np.clip(c*(.78+.40*np.sin(p[:,1]*620)*ss(.10,.04,p[:,1]))[:,None],0,1))
    for v in (1,-1):kette(q,[(.017*v,-.006,0),(.020*v,.050,.007),(.023*v,.100,.008),(.025*v,.134,-.004),(.026*v,.142,-.026),(.025*v,.122,-.041)],.0092,.0030,(.085,.070,.062),.003)
    a=Teil('Eye',(0,.046,.050),'Kopf');a.kugel((.0425,0,0),(.0118,.0158,.0165),(.050,.030,.020),7,n=12).kugel((.0518,.0060,.0062),.0032,(1,1,1),6,n=6);o=[];b=[]
    for m,v in (('L',1),('R',-1)):
        innen=lambda p,g,c,v=v:mix(mix(fell(90,.16)(p,g,c),np.array((.86,.74,.64)),ss(.35,.8,g[:,2])*ss(.0,.3,1-np.linalg.norm((p-np.array([.022*v,.050,.004]))/np.array([.020,.050,.03]),axis=1))),np.array((.14,.11,.09)),.8*ss(.090,.104,p[:,1]))
        o.append(Teil('Ohr'+m,(.034*v,.066,-.004),'Kopf',.0036,innen).ell((.024*v,.048,.000),(.0215,.0580,.0115),F,rz=-24*v).keg((0,-.012,0),(.010*v,.018,0),.014,.018,F,.01))
        huf=lambda t,y,q:t.ell((0,y+.022,q-.012),(.0150,.015,.0150),LF,.006).keg((0,y+.012,q),(0,y-.018,q+.010),.0165,.0195,S,.003,2);z_=lambda n_:(n_+m,.045,.030)
        b+=[Teil('V'+m,(.056*v,-.045,.195),'Rumpf',.005,fe,haut=z_('V')).keg((0,.02,0),(0,-.215,-.010),.050,.0245,LF),huf(Teil('V'+m+'2',(0,-.215,-.010),'V'+m,.004,fe,haut=('V'+m,.012,.013)).keg((0,0,0),(0,-.265,.004),.0225,.0150,LF),-.300,.012),
            Teil('H'+m,(.056*v,.005,-.245),'Rumpf',.005,fe,haut=z_('H')).keg((0,.0,0),(.004*v,-.205,.055),.084,.042,LF),Teil('H'+m+'2',(.004*v,-.205,.055),'H'+m,.004,fe,haut=('H'+m,.020,.020)).keg((0,0,0),(0,-.145,-.115),.0365,.0205,LF).ell((0,-.138,-.118),(.013,.020,.017),LF,.008),
            huf(Teil('H'+m+'3',(0,-.145,-.115),'H'+m+'2',.004,fe,haut=('H'+m,.012,.013)).keg((0,0,0),(0,-.205,.022),.0195,.0150,LF),-.232,.028)]
    ohr=lambda l:{'OhrL_r':[(t,(x,y,w)) for t,x,y,w in l],'OhrR_r':[(t*1.0,(x,-y,-w)) for t,x,y,w in l]}
    glb('gaemse',[r,n,n2,k,q,a,*o,*b],dict(
        Idle=z(8.4,Rumpf_s=[(0,1),(1.4,(1.010,1.008,1)),(2.8,1),(4.2,(1.010,1.008,1)),(5.6,1),(7.0,(1.010,1.008,1))],Hals_r=[(0,(-6,0,0)),(1.0,(-9,8,0)),(3.0,(-9,8,0)),(3.6,(-7,-9,0)),(5.8,(-7,-9,0)),(6.6,(-6,0,0))],Hals2_r=[(0,(-4,0,0)),(1.0,(-6,10,0)),(3.0,(-6,10,0)),(3.6,(-5,-12,0)),(5.8,(-5,-12,0)),(6.6,(-4,0,0))],Kopf_r=[(0,(10,0,0)),(.9,(14,22,4)),(3.0,(17,26,4)),(3.6,(12,-24,-4)),(5.8,(16,-30,-4)),(6.6,(10,0,0))],**ohr([(0,0,0,0),(.6,0,30,8),(1.6,0,30,8),(1.8,0,-34,-10),(2.3,0,0,0),(4.4,0,0,0),(4.6,0,-50,-14),(5.0,0,0,0)])),
        Fress=z(5.2,Rumpf_r=fest(5.2,9,0,0),Rumpf_t=fest(5.2,0,-.040,.02),Hals_r=[(0,(66,0,0)),(.7,(68,3,0)),(1.3,(64,5,0)),(2.0,(68,-2,0)),(2.7,(65,-5,0)),(3.5,(68,-3,0)),(4.3,(65,1,0))],Hals2_r=[(0,(58,0,0)),(.7,(60,3,0)),(1.3,(57,4,0)),(2.0,(60,-2,0)),(2.7,(57,-4,0)),(3.5,(60,-3,0)),(4.3,(58,1,0))],Kopf_r=[(0,(-58,0,0)),(.35,(-51,0,3)),(.7,(-60,0,0)),(1.05,(-52,0,-3)),(1.5,(-60,4,0)),(1.9,(-52,4,2)),(2.4,(-60,0,0)),(2.8,(-53,-4,-2)),(3.3,(-60,-4,0)),(3.7,(-52,0,2)),(4.3,(-60,0,0)),(4.8,(-53,0,0))],**beide('V',fest(5.2,-24,0,0)),**beine2('V',fest(5.2,24,0,0)),**beide('H',fest(5.2,-9,0,0)),**ohr([(0,-10,0,0),(1.2,-10,-40,-10),(1.5,-10,0,0),(3.6,-10,24,6),(4.1,-10,0,0)])),
        Walk=gehen(1.10,VO,V2,HI,H2,H3,Rumpf_t=[(0,(0,-.006,0)),(.275,(0,.006,0)),(.55,(0,-.006,0)),(.825,(0,.006,0))],Rumpf_r=[(0,(0,2,1)),(.55,(0,-2,-1))],Hals_r=[(0,(10,0,0)),(.275,(14,0,0)),(.55,(10,0,0)),(.825,(14,0,0))],Hals2_r=[(0,(4,0,0)),(.275,(7,0,0)),(.55,(4,0,0)),(.825,(7,0,0))],Kopf_r=[(0,(-8,0,0)),(.275,(-14,0,0)),(.55,(-8,0,0)),(.825,(-14,0,0))]),
        Sprung=z(.62,Rumpf_t=[(0,(0,-.050,0)),(.12,(0,.090,0)),(.29,(0,.300,0)),(.45,(0,.110,0)),(.55,(0,-.030,0))],Rumpf_r=[(0,(-6,0,0)),(.12,(-15,0,0)),(.29,(-1,0,0)),(.45,(12,0,0)),(.55,(5,0,0))],Hals_r=[(0,(8,0,0)),(.12,(14,0,0)),(.29,(4,0,0)),(.45,(-2,0,0)),(.55,(4,0,0))],Hals2_r=[(0,(4,0,0)),(.12,(8,0,0)),(.29,(2,0,0)),(.45,(-2,0,0)),(.55,(4,0,0))],Kopf_r=[(0,(-6,0,0)),(.29,(-4,0,0)),(.45,(-10,0,0))],
            **beide('V',[(0,(24,0,0)),(.11,(-42,0,0)),(.29,(-62,0,0)),(.43,(-42,0,0)),(.53,(4,0,0))]),**beine2('V',[(0,(12,0,0)),(.11,(84,0,0)),(.29,(62,0,0)),(.43,(4,0,0)),(.53,(0,0,0))]),**beide('H',[(0,(-32,0,0)),(.12,(42,0,0)),(.29,(50,0,0)),(.45,(-6,0,0)),(.55,(-40,0,0))]),**beine2('H',[(0,(22,0,0)),(.12,(-24,0,0)),(.29,(-14,0,0)),(.45,(38,0,0)),(.55,(32,0,0))]),**beine3('H',[(0,(-10,0,0)),(.12,(30,0,0)),(.29,(38,0,0)),(.45,(-20,0,0)),(.55,(-24,0,0))]),OhrL_r=fest(.62,-34,0,10),OhrR_r=fest(.62,-34,0,-10))))
def kuh(grau=False):                                         # Fleckvieh (rotbraune Flecken, weisser Kopf) oder silbergraues Tiroler Grauvieh; in halber Groesse gebaut und beim Schreiben 2,1-mal vergroessert
    W,B,S,R=(.90,.87,.80),(.44,.215,.115),(.075,.065,.060),(.84,.62,.55);F=(.50,.47,.44) if grau else W;fe=fell(44,.16);r2=lambda p:rausch(p+3.1,9)*.7+rausch(p,21)*.3
    if grau:leib=lambda p,g,c:mix(mix(fe(p,g,c),np.array((.74,.71,.66)),.8*ss(-.2,-.85,g[:,1])),np.array((.27,.245,.23)),.65*ss(.05,.26,p[:,2])*ss(.10,-.05,p[:,1])+.35*ss(-.12,-.30,p[:,2]))
    else:leib=lambda p,g,c:mix(fe(p,g,c),np.array(B)*(1+.25*(rausch(p,60)-.5))[:,None],ss(.475,.505,r2(p*np.array([.9,1.15,1]))+.10*ss(-.02,.10,p[:,1])-.25*ss(-.06,-.13,p[:,1])))
    r=Teil('Rumpf',(0,.465,0),None,.0056,leib,haut=('',.055,.035));r.ell((0,0,.195),(.110,.172,.170),F).ell((0,-.014,-.020),(.143,.172,.240),F,.07).ell((0,.020,-.220),(.120,.146,.148),F,.07).ell((0,.132,-.010),(.050,.042,.330),F,.05).ell((.070,.118,-.200),(.032,.030,.046),F,.03,sp=1).ell((.060,-.030,.190),(.056,.120,.090),F,.05,sp=1).ell((0,-.140,.255),(.040,.050,.080),F,.05).ell((0,-.158,-.190),(.060,.050,.068),R,.02)
    for x,q in ((.026,-.168),(.026,-.214)):r.keg((x,-.196,q),(x,-.226,q),.0085,.0060,R,.006,sp=1)
    n=Teil('Hals',(0,.060,.290),'Rumpf',.0056,leib if grau else (lambda p,g,c:mix(fe(p,g,c),np.array(B),ss(.075,.035,p[:,2]+.4*p[:,1])*ss(-.09,-.05,p[:,1]))),haut=('',.080,.045));n.keg((0,-.040,-.030),(0,.055,.095),.104,.078,F).ell((0,-.098,.030),(.024,.072,.095),F,.04)
    n2=Teil('Hals2',(0,.055,.095),'Hals',.0056,fe,haut=('',.045,.040));n2.keg((0,0,0),(0,.040,.070),.077,.066,F)
    bd=Teil('Band',(0,.022,.060),'Hals',.0040,None,.002);bd.ell((0,0,0),(.0960,.0300,.0990),(.34,.18,.09),.001,rx=52,fin=3);bd.kugel((0,-.086,.050),(.036,.040,.030),(.80,.58,.22),4,0,14).kugel((0,-.124,.050),(.041,.008,.035),(.86,.64,.26),4,0,14)
    ring=lambda p,g,c:mix(fell(80,.12)(p,g,c),np.array((.30,.27,.25)),.7*ss(.05,.00,p[:,2])+.5*ss(.10,.13,p[:,2])) if grau else mix(fell(80,.10)(p,g,c),np.array(B),ss(.030,.020,np.linalg.norm((np.abs(p)-np.array([.052,.040,.050]))*np.array([.6,1,.8]),axis=1))*.9)
    def maul(p,g,c):
        c=ring(p,g,c);c=mix(c,np.array((.92,.89,.84)),ss(.150,.165,p[:,2])*(1. if grau else .6));c=mix(c,np.array(S)*1.6 if grau else np.array((.80,.55,.48)),ss(.192,.202,p[:,2])*ss(-.062,-.048,p[:,1]))
        return mix(c,np.array(S)*.7,ss(.0125,.0080,np.linalg.norm((np.abs(p)-np.array([.021,.026,.216]))*np.array([1,1.5,.8]),axis=1)))
    k=Teil('Kopf',(0,.040,.070),'Hals2',.0046,maul,.003,haut=('',.032,.018));k.keg((0,-.006,-.004),(0,.020,.020),.062,.062,F,.02).ell((0,.028,.034),(.064,.057,.068),F,.02).ell((0,.068,.014),(.042,.024,.030),F,.02).keg((0,.014,.070),(0,-.028,.172),.050,.0385,F,.02).ell((0,-.032,.188),(.0440,.0330,.0290),F,.012)
    q=Teil('Horn',(0,.060,.010),'Kopf',.0036,lambda p,g,c:mix(c,np.array((.13,.11,.10)),ss(.090,.116,np.abs(p[:,0]))*ss(.030,.056,p[:,1])))
    for v in (1,-1):kette(q,[(.034*v,0,0),(.074*v,.008,.002),(.104*v,.026,.016),(.112*v,.058,.030)],.0165,.0050,(.80,.74,.62),.004)
    m=Teil('Kiefer',(0,-.016,.060),'Kopf',.0044,None,.003);m.ell((0,-.028,.062),(.0330,.0170,.066),(.80,.76,.70) if grau else W)
    a=Teil('Eye',(0,.034,.050),'Kopf');a.kugel((.0560,0,0),(.0110,.0145,.0155),(.045,.030,.025),7,n=12).kugel((.0640,.0055,.0062),.0030,(1,1,1),6,n=6);o=[];b=[]
    t=Teil('Schwanz',(0,.118,-.352),'Rumpf',.0044,lambda p,g,c:mix(fe(p,g,c),np.array(S)*2 if grau else np.array((.95,.93,.88)),ss(-.27,-.30,p[:,1])));kette(t,[(0,.004,.010),(0,-.012,-.022),(0,-.100,-.028),(0,-.260,-.020)],.0170,.0080,F,.004);t.ell((0,-.318,-.018),(.0170,.0540,.0170),F,.012)
    for h,v in (('L',1),('R',-1)):
        o.append(Teil('Ohr'+h,(.058*v,.042,-.004),'Kopf',.0040,lambda p,g,c:mix(fe(p,g,c),np.array((.88,.70,.62)),.7*ss(.35,.8,g[:,2])*ss(.012,.028,np.abs(p[:,0])))).ell((.048*v,-.006,.0),(.052,.0300,.0115),F if grau else B,rz=-14*v).keg((-.004*v,0,0),(.020*v,0,0),.014,.020,F,.01))
        huf=lambda t_,y,w:t_.keg((.0085,y+.018,w),(.0095,y-.006,w+.010),.0140,.0165,S,.003,2).keg((-.0085,y+.018,w),(-.0095,y-.006,w+.010),.0140,.0165,S,.003,2);we_=lambda p,g,c:mix(fe(p,g,c),np.array((.34,.31,.29)) if grau else np.array(W),np.full(len(p),.6))
        b+=[Teil('V'+h,(.070*v,-.075,.190),'Rumpf',.0056,leib if grau else fe,haut=('V'+h,.050,.032)).keg((0,.03,0),(0,-.190,-.004),.058,.0310,F),huf(Teil('V'+h+'2',(0,-.190,-.004),'V'+h,.0046,we_,haut=('V'+h,.014,.016)).keg((0,0,0),(0,-.168,.004),.0275,.0205,F),-.183,.006),
            Teil('H'+h,(.070*v,-.005,-.225),'Rumpf',.0056,leib if grau else fe,haut=('H'+h,.050,.032)).keg((0,0,0),(.004*v,-.188,.045),.086,.043,F),Teil('H'+h+'2',(.004*v,-.188,.045),'H'+h,.0046,fe,haut=('H'+h,.022,.022)).keg((0,0,0),(0,-.110,-.082),.0390,.0250,F),huf(Teil('H'+h+'3',(0,-.110,-.082),'H'+h+'2',.0046,we_,haut=('H'+h,.014,.016)).keg((0,0,0),(0,-.138,.012),.0240,.0195,F),-.145,.016)]
    kau=lambda d,m_:[(d*i/(2*m_),((2 if i%2 else 9),0,(5 if i%4==1 else -5 if i%4==3 else 0))) for i in range(2*m_+1)];we=lambda d,m_,w:[(d*i/(2*m_),(0,0,w*(1 if i%2 else -1))) for i in range(2*m_+1)]
    ohr=lambda l:{'OhrL_r':[(t_,(x,y,w)) for t_,x,y,w in l],'OhrR_r':[(t_,(x,-y,-w)) for t_,x,y,w in l]};schlag=[(0,(0,0,0)),(1.6,(0,0,0)),(2.0,(-8,0,26)),(2.5,(-4,0,-22)),(3.0,(-6,0,16)),(3.5,(0,0,-6)),(4.0,(0,0,0))]
    glb('kuh_grau' if grau else 'kuh',[r,n,n2,bd,k,q,m,a,*o,t,*b],dict(
        Idle=z(8.0,Rumpf_s=[(0,1),(1.3,(1.010,1.008,1)),(2.6,1),(4.0,(1.010,1.008,1)),(5.3,1),(6.6,(1.010,1.008,1))],Hals_r=[(0,(6,0,0)),(1.6,(4,5,0)),(3.6,(4,5,0)),(4.6,(7,-6,0)),(6.8,(7,-6,0))],Hals2_r=[(0,(4,0,0)),(1.6,(3,8,0)),(3.6,(3,8,0)),(4.6,(5,-9,0)),(6.8,(5,-9,0))],Kopf_r=[(0,(6,0,0)),(1.6,(4,14,4)),(3.6,(6,14,4)),(4.6,(8,-15,-3)),(6.8,(6,-15,-3))],Kiefer_r=kau(8.0,9),Schwanz_r=schlag,**ohr([(0,0,0,0),(1.1,0,0,0),(1.3,0,0,18),(1.5,0,0,-8),(1.8,0,0,0),(5.4,0,0,0),(5.6,0,0,20),(5.9,0,0,0)])),
        Fress=z(6.0,Hals_r=[(0,(22,0,0)),(1.0,(25,5,0)),(2.0,(21,7,0)),(3.2,(25,-3,0)),(4.4,(21,-7,0))],Hals2_r=[(0,(16,0,0)),(1.0,(18,4,0)),(2.0,(15,6,0)),(3.2,(18,-2,0)),(4.4,(15,-6,0))],Kopf_r=[(0,(-6,0,0)),(.5,(2,0,5)),(1.0,(-9,0,0)),(1.7,(1,0,-5)),(2.4,(-9,4,0)),(3.2,(0,4,4)),(4.0,(-9,0,0)),(4.8,(1,-4,-4))],Kiefer_r=kau(6.0,8),Schwanz_r=[(a*1.4,b_) for a,b_ in schlag],**ohr([(0,0,0,0),(2.4,0,0,0),(2.6,0,0,20),(2.9,0,0,0)])),
        Leck=z(2.6,Hals_r=[(0,(20,0,0)),(1.3,(17,2,0))],Hals2_r=[(0,(14,0,0)),(1.3,(12,2,0))],Kopf_r=[(0,(4,0,3)),(.42,(-13,2,-3)),(.66,(4,0,3)),(1.08,(-13,-2,-2)),(1.32,(4,0,2)),(1.74,(-13,1,-3)),(2.0,(4,0,3)),(2.3,(3,0,3))],Kiefer_r=[(0,(5,0,0)),(.42,(11,0,0)),(.66,(5,0,0)),(1.08,(11,0,0)),(1.32,(5,0,0)),(1.74,(11,0,0)),(2.0,(4,0,0))],Schwanz_r=[(0,(0,0,-8)),(1.3,(0,0,8))]),
        Walk=gehen(1.42,VO,V2,HI,H2,H3,Rumpf_t=[(0,(0,-.005,0)),(.355,(0,.005,0)),(.71,(0,-.005,0)),(1.065,(0,.005,0))],Rumpf_r=[(0,(0,2,2)),(.71,(0,-2,-2))],Hals_r=[(0,(10,0,0)),(.355,(14,0,0)),(.71,(10,0,0)),(1.065,(14,0,0))],Hals2_r=[(0,(5,0,0)),(.355,(8,0,0)),(.71,(5,0,0)),(1.065,(8,0,0))],Kopf_r=[(0,(-4,0,0)),(.355,(-9,0,0)),(.71,(-4,0,0)),(1.065,(-9,0,0))],Kiefer_r=fest(1.42,3,0,0),Schwanz_r=we(1.42,1,7)),
        Muh=z(2.6,Hals_r=[(0,(6,0,0)),(.45,(-6,0,0)),(1.9,(-4,0,0))],Hals2_r=[(0,(4,0,0)),(.45,(-6,0,0)),(1.9,(-5,0,0))],Kopf_r=[(0,(6,0,0)),(.45,(-26,0,0)),(1.7,(-23,0,0)),(1.95,(-12,0,0))],Kiefer_r=[(0,(2,0,0)),(.40,(5,0,0)),(.65,(20,0,0)),(1.6,(18,0,0)),(1.95,(3,0,0))],Schwanz_r=we(2.6,2,10),**ohr([(0,0,0,0),(.45,0,0,-14),(1.8,0,0,0)]))),2.1)
def kuh_grau():kuh(True)
fleck=lambda x,m,b,w=.004:np.clip((b-np.abs(x-m))/w+.5,0,1)      # weich begrenzter Streifen
def ente(name,kopf,ring,brust,koerper,fluegel,heck,schnabel,flecken):
    fl=(lambda p,g,c:np.clip(c*(1+flecken*(np.sin(p[:,2]*210+np.sin(p[:,1]*160)*1.4)*np.cos(p[:,0]*150+p[:,1]*190)))[:,None],0,1))
    def rf(p,g,c):
        c=mix(c,np.array(fluegel)*.82,ss(.35,.8,g[:,1])*(p[:,2]<.09)*(p[:,2]>-.20));c=mix(c,np.array(brust),ss(.055,.085,p[:,2]+(p[:,1]-.03)*.25)*(p[:,1]<.105));c=fl(p,g,c)
        return mix(c,np.array(WEISS),(np.abs(p[:,1]-.112)<.007).astype(float)) if ring else c
    r=Teil('Rumpf',(0,0,0),None,.0050,rf);r.ell((0,.03,-.02),(.095,.085,.185),koerper).ell((0,.035,.11),(.075,.075,.085),koerper,.03).ell((0,.060,-.17),(.055,.044,.095),heck,.03,rx=16).ell((0,.086,-.240),(.036,.010,.055),WEISS if ring else heck,.015,rx=20).keg((0,.07,.135),(0,.150,.152),.046,.033,kopf,.025)
    if ring:r.keg((0,.092,-.205),(0,.122,-.228),.008,.006,(.05,.06,.06),.004).keg((0,.122,-.228),(0,.128,-.206),.006,.004,(.05,.06,.06),.004)
    k=Teil('Kopf',(0,.128,.150),'Rumpf',.0036,(lambda p,g,c:mix(fl(p,g,c),np.array((.20,.13,.08)),(np.abs(p[:,1]-.076)<.005)*(p[:,2]>.0)*(p[:,2]<.056)*.8)) if not ring else None,.0025);n=2 if ring else 0
    k.keg((0,-.008,.0),(0,.050,.008),.035,.036,kopf,fin=n).ell((0,.068,.016),(.036,.035,.046),kopf,fin=n).ell((0,.060,.040),(.026,.026,.030),kopf,fin=n).ell((0,.050,.084),(.0185,.0085,.034),schnabel,.008,rx=6,fin=2).ell((0,.056,.062),(.014,.012,.020),schnabel,.008,fin=2)
    a=Teil('Eye',(0,.079,.034),'Kopf');a.kugel((.0315,0,0),(.0050,.0068,.0068),(.05,.03,.02)).kugel((.0358,.0024,.0022),.0014,(1,1,1),6,n=5)
    def ff(p,g,c):
        y=p[:,1]+(p[:,2]+.105)*.2;return mix(mix(fl(p,g,c),np.array(WEISS),fleck(p[:,2],-.105,.038)*fleck(y,.042,.021)),np.array((.13,.22,.62)),fleck(p[:,2],-.105,.028)*fleck(y,.042,.0145))
    f=Teil('Falt',(0,0,0),'Rumpf',.0045,ff);f.ell((.076,.060,-.045),(.024,.044,.140),fluegel,.02,rx=6,sp=1).ell((.045,.092,-.03),(.045,.026,.125),fluegel,.03,rx=4,sp=1).keg((.062,.078,-.15),(.018,.100,-.245),.020,.006,np.array(fluegel)*.6,.012,sp=1)
    z=lambda d,kr,rr=((0,(0,0,0)),),rt=((0,(0,0,0)),):{('Kopf','r'):list(kr)+[(d,kr[0][1])],('Rumpf','r'):list(rr)+[(d,rr[0][1])],('Rumpf','t'):list(rt)+[(d,rt[0][1])]}
    glb(name,[r,k,a,f],dict(Idle=z(8.0,ruck([(0,(0,0,0)),(1.7,(0,34,0)),(3.6,(5,-26,0)),(5.6,(0,0,0))],.35)),Swim=z(1.1,[(0,(3,0,0)),(.55,(-3,0,0))],[(0,(0,2.5,1.5)),(.55,(0,-2.5,-1.5))]),
        Tauch=z(4.6,[(0,(0,0,0)),(.5,(30,0,0)),(1.0,(10,0,0)),(3.4,(10,0,0)),(3.9,(-6,0,0))],[(0,(0,0,0)),(.35,(20,0,0)),(.95,(86,0,0)),(1.5,(80,0,5)),(2.1,(88,0,-5)),(2.7,(80,0,4)),(3.3,(86,0,0)),(3.9,(8,0,0))],[(0,(0,0,0)),(.35,(0,.01,0)),(.95,(0,.015,0)),(3.3,(0,.015,0)),(3.9,(0,-.01,0))])))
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
def schneehase():                                            # im Winterfell: weiss, nur die Ohrenspitzen bleiben schwarz
    F,W,D=(.90,.905,.92),(.96,.96,.97),(.05,.045,.045);fe=lambda p,g,c:np.clip(c*(.93+.14*rausch(p*np.array([1,1,.45]),105))[:,None],0,1)
    r=Teil('Rumpf',(0,.120,-.02),None,.0044,lambda p,g,c:mix(fe(p,g,c),np.array(W),ss(-.25,-.85,g[:,1])*.8));r.ell((0,0,-.02),(.070,.080,.122),F,rx=-14).ell((.044,-.032,-.052),(.040,.060,.068),F,.02,sp=1).ell((0,.002,.072),(.050,.056,.054),F,.03).ell((0,.012,-.146),(.024,.028,.022),W,.006)
    k=Teil('Kopf',(0,.052,.082),'Rumpf',.0034,lambda p,g,c:mix(fe(p,g,c),np.array(D),ss(.134,.146,p[:,1])),.003);k.keg((0,-.012,-.012),(0,.028,.016),.040,.036,F).ell((0,.040,.030),(.038,.038,.050),F).ell((.010,.024,.068),(.017,.016,.018),(.94,.93,.93),.008,sp=1).ell((0,.034,.0855),(.006,.0045,.005),(.62,.36,.32),.002,fin=2).ell((.019,.106,-.006),(.0145,.050,.0085),F,.010,rx=-10,rz=-9,sp=1).ell((.0195,.100,.0020),(.0085,.036,.0045),(.86,.64,.56),.002,rx=-10,rz=-9,sp=1)
    a=Teil('Eye',(0,.050,.044),'Kopf');a.kugel((.0325,0,0),(.0058,.0092,.0092),(.10,.05,.03)).kugel((.0376,.0034,.0030),.0018,(1,1,1),6,n=5)
    v=Teil('Vorn',(0,.078,.055),None,.0034,fe).keg((.021,.0,0),(.021,-.060,.016),.0165,.0105,F,.006,sp=1).ell((.021,-.069,.026),(.0110,.0090,.018),W,.006,sp=1);h=Teil('Hinten',(0,.066,-.055),None,.0036,fe).keg((.046,-.040,-.035),(.046,-.052,.050),.0150,.0125,F,.008,sp=1).ell((.046,-.055,.058),(.0135,.0105,.018),W,.006,sp=1)
    n=((0,(0,0,0)),);z=lambda d,kr=n,rr=n,rt=n,vr=n,hr=n,vt=n,ht=n:{(t,p):list(q)+([(d,q[0][1])] if q[-1][0]<d else []) for t,p,q in (('Kopf','r',kr),('Rumpf','r',rr),('Rumpf','t',rt),('Vorn','r',vr),('Hinten','r',hr),('Vorn','t',vt),('Hinten','t',ht))}
    glb('schneehase',[r,k,a,v,h],dict(Idle=z(6.4,ruck([(0,(0,0,0)),(1.4,(-4,24,0)),(2.8,(-6,-20,5)),(4.6,(0,0,0))],.22)),Fress=z(2.4,[(0,(44,0,0)),(.2,(48,0,0)),(.4,(44,0,0)),(.6,(48,0,0)),(.8,(44,2,0)),(1.2,(38,0,0)),(1.5,(47,-3,0)),(1.8,(43,0,0)),(2.1,(48,0,0))],[(0,(13,0,0))],[(0,(0,-.012,.006))]),
        Hop=z(.46,[(0,(6,0,0)),(.14,(-8,0,0)),(.30,(10,0,0))],[(0,(10,0,0)),(.13,(-16,0,0)),(.30,(14,0,0))],[(0,(0,-.012,0)),(.18,(0,.100,0)),(.36,(0,.010,0))],[(0,(-10,0,0)),(.10,(-55,0,0)),(.26,(-30,0,0)),(.36,(18,0,0))],[(0,(0,0,0)),(.08,(48,0,0)),(.20,(62,0,0)),(.34,(-38,0,0))],[(0,(0,0,0)),(.18,(0,.105,.012)),(.36,(0,.0,.0))],[(0,(0,0,0)),(.18,(0,.090,-.012)),(.36,(0,.012,.02))])))
ALLE=dict(dohle=dohle,gaemse=gaemse,kuh=kuh,kuh_grau=kuh_grau,schneehase=schneehase,erpel=lambda:ente('erpel',(.05,.30,.17),1,(.36,.20,.13),(.70,.70,.69),(.56,.53,.50),(.10,.11,.11),(.86,.78,.22),.05),ente=lambda:ente('ente',(.60,.47,.33),0,(.56,.40,.26),(.60,.45,.31),(.50,.37,.26),(.52,.39,.27),(.84,.50,.18),.26),katze_schlaeft=katze_schlaeft)
def eins(n):ALLE[n]()
if __name__=='__main__':
    L=sys.argv[1:] or list(ALLE)
    with Pool(4) as p:p.map(eins,L,1)
