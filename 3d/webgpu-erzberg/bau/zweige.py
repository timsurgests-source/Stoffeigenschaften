# Zweigbilder: Blattbueschel aus gescannten Pflanzen (Poly Haven, CC0) als Bildtafel rechnen: Farbe+Deckung und Normale+Verschattung
# Aufruf: zweige.py probe <quelle>  -> Auswahlblatt    |    zweige.py tafel  -> roh_tex/zweig_a.png, zweig_n.png
import numpy as np,json,cv2,sys,os,time,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
TY={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8};NK={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def laden(n,netze=None):
    d=json.load(open(f'ph/{n}/{n}.gltf'));b=np.memmap(f'ph/{n}/'+d['buffers'][0]['uri'],np.uint8,'r');aus=[]
    def acc(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);k=NK[a['type']];t=TY[a['componentType']];w=np.dtype(t).itemsize*k;s=v.get('byteStride',w)
        if s==w:return np.frombuffer(b[o:o+a['count']*w].tobytes(),t).reshape(-1,k)
        return np.stack([np.frombuffer(b[o+j*np.dtype(t).itemsize:][:0].tobytes(),t) for j in range(k)],1)
    for mi,m in enumerate(d['meshes']):
        if netze is not None and mi not in netze:continue
        for p in m['primitives']:
            mt=d['materials'][p['material']];pb=mt['pbrMetallicRoughness'].get('baseColorTexture');tr=(pb or {}).get('extensions',{}).get('KHR_texture_transform',{});at=p['attributes'];uv=acc(at[f"TEXCOORD_{(pb or {}).get('texCoord',0)}"]).astype(np.float32)
            uv=uv*np.array(tr.get('scale',[1,1]),np.float32)+np.array(tr.get('offset',[0,0]),np.float32);im=None
            if pb:
                q=d['images'][d['textures'][pb['index']]['source']]['uri'];im=cv2.imread(f'ph/{n}/{q}')
                if im is None:im=np.full((8,8,3),(40,55,70),np.uint8)
            aus.append(dict(name=mt['name'],P=acc(at['POSITION']),N=acc(at['NORMAL']),UV=uv,I=acc(p['indices']).reshape(-1,3).astype(np.int64),im=im))
    return aus
BLATT=('leaves','twig','shrub','periwinkle','flower','sorrel')
def auswahl(teile,c,R,tief,rng,welle=.16):     # ganze Blaetter im Umkreis von c (Umriss leicht unregelmaessig)
    ph=rng.random(6)*6.283;aus=[]
    for t in teile:
        lb=any(k in t['name'] for k in BLATT);m=t['P'][t['I']].mean(1)-c['o'];x,y,z=m@c['r'],m@c['h'],m@c['w'];w=np.arctan2(y,x);g=R*(1+welle*(np.sin(w*3+ph[0])*.5+np.sin(w*5+ph[1])*.35+np.sin(w*9+ph[2])*.3));r=np.hypot(x,y)
        if not lb:k=(r<g*.72)&(np.abs(z)<tief);I=t['I'][k]
        else:
            k=(r<g*1.25)&(np.abs(z)<tief*1.2);I=t['I'][k]
            if len(I):
                u,J=np.unique(I,return_inverse=True);J=J.reshape(-1,3);n=len(u);_,lab=connected_components(coo_matrix((np.ones(len(J)*2),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),(n,n)),directed=False);cm=np.stack([np.bincount(lab,(t['P'][u]-c['o'])@c[a]) for a in 'rhw'],1)/np.bincount(lab)[:,None]
                w=np.arctan2(cm[:,1],cm[:,0]);g=R*(1+welle*(np.sin(w*3+ph[0])*.5+np.sin(w*5+ph[1])*.35+np.sin(w*9+ph[2])*.3));gut=(np.hypot(cm[:,0],cm[:,1])<g*.93)&(np.abs(cm[:,2])<tief);I=I[gut[lab[J[:,0]]]]
        if len(I):u,J=np.unique(I,return_inverse=True);aus.append(dict(P=t['P'][u].astype(np.float32),N=t['N'][u],UV=t['UV'][u],I=J.reshape(-1,3).astype(np.int32),im=t['im'],lb=lb))
    return aus
def zeichne(q,c,R,px,ss=3,strahlen=12,rng=None):   # senkrecht von aussen auf das Bueschel schauen
    s=rs.EmbreeScene();n=0;P=[];I=[];gr=[]
    for t in q:P.append(t['P']);I.append(t['I']+n);gr.append(len(t['I']));n+=len(t['P'])
    TriangleMesh(s,np.concatenate(P),np.concatenate(I).astype(np.int32));m=px*ss;g=((np.arange(m)+.5)/m*2-1)*R*1.06;X,Y=np.meshgrid(g,-g);far=R*4;o=(c['o']+X.ravel()[:,None]*c['r']+Y.ravel()[:,None]*c['h']+c['w']*far).astype(np.float32);d=np.broadcast_to(-c['w'],o.shape).astype(np.float32).copy();r=s.run(o,d,output=True)
    tr=r['primID']>=0;hit=np.where(tr)[0];C=np.zeros((m*m,3),np.float32);N=np.zeros((m*m,3),np.float32);A=np.ones(m*m,np.float32);tm=np.concatenate([np.full(k,i) for i,k in enumerate(gr)]);off=np.cumsum([0]+gr);pi=r['primID'][hit];te=tm[pi]
    for i,t in enumerate(q):
        z=te==i;h=hit[z]
        if not len(h):continue
        f=t['I'][pi[z]-off[i]];u,v=r['u'][h][:,None],r['v'][h][:,None];uv=t['UV'][f[:,0]]*(1-u-v)+t['UV'][f[:,1]]*u+t['UV'][f[:,2]]*v;H,W_=t['im'].shape[:2];uu=(uv[:,0]%1)*W_-.5;vv=(uv[:,1]%1)*H-.5
        C[h]=np.concatenate([cv2.remap(t['im'],uu[a:a+30000].astype(np.float32)[None],vv[a:a+30000].astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)[0] for a in range(0,len(uu),30000)])[:,::-1]/255.
        nn=t['N'][f[:,0]]*(1-u-v)+t['N'][f[:,1]]*u+t['N'][f[:,2]]*v;N[h]=nn
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);N*=np.where((N@c['w'])<0,-1,1)[:,None]
    if strahlen:                                       # Verschattung im Bueschel
        rng=rng or np.random.default_rng(1);pt=(o[hit]+d[hit]*r['tfar'][hit][:,None]);b=np.zeros(len(hit),np.float32)
        for k in range(strahlen):
            v=rng.normal(size=(len(hit),3));v/=np.linalg.norm(v,axis=1,keepdims=True);v+=c['w']*1.05;v/=np.linalg.norm(v,axis=1,keepdims=True);t=s.run((pt+c['w']*.004*R+v*.004*R).astype(np.float32),v.astype(np.float32),query='DISTANCE');t=np.where(t<0,1e9,t);b+=np.clip(t/(R*.8),0,1)
        A[hit]=b/strahlen
    dk=tr.astype(np.float32).reshape(m,m);k=lambda a:cv2.resize(a,(px,px),interpolation=cv2.INTER_AREA);w=k(dk);w_=np.maximum(w,1e-4)[...,None]
    C=k(lin(C).reshape(m,m,3)*dk[...,None])/w_;Nk=np.stack([N@c['r'],N@c['h'],N@c['w']],1).reshape(m,m,3);Nk=k(Nk*dk[...,None])/w_;A=k(A.reshape(m,m)*dk)/w_[...,0]
    return srgb(C),Nk,A,w
def rahmen(o,w,hoch=(0,1,0),dreh=0):
    w=np.array(w,float);w/=np.linalg.norm(w);r=np.cross(hoch,w);r/=np.linalg.norm(r);h=np.cross(w,r);a=np.cos(dreh)*r+np.sin(dreh)*h;return dict(o=np.array(o,float),w=w,r=a,h=np.cross(w,a))
def ausbluten(bild,w,mal=7):                       # Farbe ueber den Blattrand hinaus fortsetzen (keine dunklen Raender)
    B=bild*w[...,None];G=w.copy();P=[(B,G)]
    for _ in range(mal):B=cv2.resize(B,(B.shape[1]//2,B.shape[0]//2),interpolation=cv2.INTER_AREA);G=cv2.resize(G,(G.shape[1]//2,G.shape[0]//2),interpolation=cv2.INTER_AREA);P.append((B,G))
    e=P[-1][0]/np.maximum(P[-1][1],1e-5)[...,None]
    for B,G in P[-2::-1]:e=cv2.resize(e,(B.shape[1],B.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(G*4,0,1)[...,None];e=e*(1-k)+B/np.maximum(G,1e-4)[...,None]*k
    return e
def stellen(teile,rng,k,oben=.25):                 # Kandidaten am Kronenrand
    L=[t for t in teile if any(b in t['name'] for b in BLATT)];P=np.concatenate([t['P'][::97] for t in L]);m=P.mean(0);m[1]-=(P[:,1].max()-P[:,1].min())*.12;d=P-m;r=np.linalg.norm(d,axis=1);aus=[]
    while len(aus)<k:
        i=rng.integers(len(P))
        if r[i]>np.quantile(r,.72) and d[i,1]/r[i]>oben-.6:aus.append((P[i]-d[i]/r[i]*.10,d[i]/r[i]))
    return aus
QU={'tree_small_02':(None,.62,.34),'island_tree_02':(None,.42,.26),'pine_tree_01':([1],.85,.5),'periwinkle_plant':(None,.3,.3)}
if __name__=='__main__' and sys.argv[1]=='probe':
    n=sys.argv[2];t0=time.time();netze,R,tief=QU[n];T=laden(n,netze);print(n,'geladen',round(time.time()-t0,1));rng=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 1);B=[]
    for i,(p,w) in enumerate(stellen(T,rng,12)):
        c=rahmen(p,w,dreh=0);q=auswahl(T,c,R,tief,rng);C,N,A,k=zeichne(q,c,R,256,2,4,rng);B.append((C*(.35+.65*A[...,None])*k[...,None]+(1-k[...,None])*np.array([.55,.62,.75])))
        b=(B[-1].clip(0,1)*255).astype(np.uint8).copy();cv2.putText(b,f'{i} {k.mean():.2f}',(6,20),0,.55,(255,255,0),1);B[-1]=b
    cv2.imwrite(f'zw_{n}.png',np.vstack([np.hstack(B[i:i+6]) for i in (0,6)])[...,::-1]);print(n,'fertig',round(time.time()-t0,1))
def buendel(T,rng,anz,Rs,tief,Rk,holz=.45,oben=.25,eng=.62,vorn=.35):   # mehrere echte Zweigstuecke zu einem runden, dichten Bueschel zusammensetzen
    aus=[];ziel=rahmen((0,0,0),(0,0,1));n=0;st=stellen(T,rng,anz*3,oben)
    for p,w in st:
        c=rahmen(p,w,dreh=rng.random()*6.283);q=auswahl(T,c,Rs,tief,rng,.25);bl=sum(len(t['I']) for t in q if t['lb'])
        if bl<500 and len(T)<6:continue
        k=n/max(1,anz-1);a=n*2.39996+rng.random()*.5;r=math_sqrt(k)*(Rk-Rs*eng);vx,vy=np.cos(a)*r,np.sin(a)*r;z=(1-(r/max(Rk,1e-6))**2)*vorn*Rk+rng.normal()*.05*Rk;s=rng.uniform(.88,1.12);kipp=np.array([vx,vy,0])/Rk*.75
        w2=np.array([kipp[0],kipp[1],1.]);z2=rahmen((vx,vy,z),w2)
        for t in q:
            P=t['P']-c['o'];L=np.stack([P@c['r'],P@c['h'],P@c['w']],1)*s;N=np.stack([t['N']@c['r'],t['N']@c['h'],t['N']@c['w']],1);I=t['I']
            if not t['lb']:
                m=L[I].mean(1);I=I[np.hypot(m[:,0],m[:,1])<Rs*holz]
                if not len(I):continue
            M=np.stack([z2['r'],z2['h'],z2['w']]);aus.append(dict(P=(L@M+z2['o']).astype(np.float32),N=N@M,UV=t['UV'],I=I,im=t['im'],lb=t['lb']))
        n+=1
        if n>=anz:break
    return aus,ziel
math_sqrt=lambda v:float(np.sqrt(v))
#          Quelle            Saat Stuecke Rs   tief  Rk   Ton (linear, mal)
TAFEL=[('tree_small_02',3,17,.27,.20,.50,(1.15,1.08,.85)),('tree_small_02',8,18,.26,.20,.50,(1.15,1.08,.85)),('tree_small_02',21,16,.28,.20,.50,(1.15,1.08,.85)),('island_tree_02',5,18,.21,.18,.38,(.75,.95,1.1)),
       ('pine_tree_01',4,16,.36,.28,.68,(1.05,1.5,.95)),('pine_tree_01',9,17,.35,.28,.68,(1.05,1.5,.95)),('pine_tree_01',15,15,.37,.28,.68,(1.05,1.5,.95)),('periwinkle_plant',2,26,.17,.5,.42,(.9,.95,.95))]
def kachel(i):
    n,saat,anz,Rs,tief,Rk,ton=TAFEL[i];t0=time.time();T=laden(n,QU[n][0]);rng=np.random.default_rng(saat);q,c=buendel(T,rng,anz,Rs,tief,Rk,holz=.75 if 'peri' in n else .45,oben=.6 if 'peri' in n else .3);C,N,A,w=zeichne(q,c,Rk*1.02,512,3,10,rng);C=srgb(lin(C)*np.array(ton)).clip(0,1);print(i,n,'Deckung',round(float(w.mean()),2),'Farbe',(lin(C)*w[...,None]).sum((0,1))/w.sum(),round(time.time()-t0,1),'s',flush=True);return i,C,N,A,w
def ablegen(B,pfad,sp=4):
    H=max(1,-(-len(B)//sp));px=B[0][1].shape[0];a=np.zeros((H*px,sp*px,4),np.float32);n=np.zeros((H*px,sp*px,4),np.float32);n[...,2]=1
    for i,C,N,A,w in B:
        y,x=i//sp*px,i%sp*px;ra=np.minimum(np.minimum(np.arange(px),np.arange(px)[::-1])/6.,1);w=w*np.minimum.outer(ra,ra);a[y:y+px,x:x+px]=np.dstack([ausbluten(C,w),w]);nb=ausbluten(N,w);nb/=np.maximum(np.linalg.norm(nb,axis=2,keepdims=True),1e-4);n[y:y+px,x:x+px]=np.dstack([nb[...,0]*.5+.5,nb[...,1]*.5+.5,ausbluten(np.repeat(A[...,None],3,2),w)[...,0],np.ones((px,px))])
    cv2.imwrite(pfad+'_a.png',(a[...,[2,1,0,3]].clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(pfad+'_n.png',(n[...,[2,1,0]].clip(0,1)*255+.5).astype(np.uint8))
if __name__=='__main__' and sys.argv[1]=='tafel':
    from multiprocessing import Pool
    nur=[int(v) for v in sys.argv[2].split(',')] if len(sys.argv)>2 else range(len(TAFEL))
    with Pool(4) as p:
        for i,C,N,A,w in p.imap_unordered(kachel,nur):np.savez(f'zw_{i}.npz',C=C.astype(np.float32),N=N.astype(np.float32),A=A.astype(np.float32),w=w.astype(np.float32))
    B=[(i,*[np.load(f'zw_{i}.npz')[k] for k in 'CNAw']) for i in range(len(TAFEL))];ablegen(B,'roh_tex/zweig');g=[(C*(.4+.6*A[...,None])*w[...,None]+(1-w[...,None])*np.array([.55,.62,.75])) for _,C,N,A,w in B];cv2.imwrite('bl2.png',(np.vstack([np.hstack(g[i:i+4]) for i in (0,4)])[::2,::2,::-1].clip(0,1)*255).astype(np.uint8))
# ---------- Erzberg: haengende Birkenzweige mit goldenem Laub (ganz gerechnet, ohne Vorlage), goldene Laerche, rostbrauner Farn, Herbststrauch
# Aufruf: zweige.py erzberg -> roh_tex/zweig_a.png, zweig_n.png; Fichte, Herbstastern und Formen von Farn und Strauch kommen aus Glutheim (alt/zweig_*.png, mit pruefung/ktx_lesen.mjs zurueckgewandelt)
def blattbild(rng):                                # acht Birkenblaetter nebeneinander: Gold, Zitrone, Bernstein, Gelbgruen, mit Adern und braunen Flecken (BGR)
    F=[(224,164,30),(236,184,52),(212,132,22),(230,172,34),(188,166,44),(222,150,26),(240,192,66),(176,104,30)];px=96;B=np.zeros((px,px*8,3),np.float32)
    for k,f in enumerate(F):
        b=np.zeros((px*4,px*4,3),np.float32);b[:]=np.array(f[::-1],np.float32);y,x=np.mgrid[0:px*4,0:px*4]/(px*4.);r=cv2.resize(rng.random((9,9)).astype(np.float32),(px*4,px*4),interpolation=cv2.INTER_CUBIC);b*=(.86+.28*r)[...,None]
        rand=np.clip(abs(x-.5)*2.2-.35,0,1)[...,None];b=b*(1-rand*.35)+np.array((20,84,150),np.float32)*rand*.35;ad=(26,96,170) if k!=4 else (40,130,150)
        cv2.line(b,(px*2,px*4),(px*2,0),ad,7)
        for j in range(7):
            v=int(px*4*(.93-.12*j))
            for q in (-1,1):cv2.line(b,(px*2,v),(px*2+q*int(px*1.9),v-int(px*1.15)),ad,4)
        for _ in range(int(rng.integers(1,6))):cv2.circle(b,(int(rng.integers(px*4)),int(rng.integers(px*4))),int(rng.integers(6,22)),(24,58,104),-1)
        B[:,k*px:k*px+px]=cv2.resize(b,(px,px),interpolation=cv2.INTER_AREA)
    return B.clip(0,255).astype(np.uint8)
def birkenzweig(rng,haupt=8,gruen=.10):            # Buendel einzelner haengender Ruten im Rahmen -0,5..0,5; oben in der Mitte sitzt der Ast. Luftig lassen: ein dichtes Buendel sieht aus der Ferne aus wie ein einziges Riesenblatt
    im=blattbild(rng);braun=np.full((8,8,3),(38,48,74),np.uint8);h=[(0,0),(.10,.02),(.26,.10),(.37,.22),(.42,.33),(.36,.47),(.27,.61),(.17,.76),(.08,.89),(0,1.)];um=[]
    for a,b in zip(h,h[1:]):um+=[a,((a[0]+b[0])/2+.035,(a[1]+b[1])/2+.005)]
    um=um[1:]+[h[-1]];re=np.array(um);U=np.concatenate([[(0,0)],re,(re[:-1]*[-1,1])[::-1]]);n=len(U);BP,BU,BN,BI=[],[],[],[];HP,HI,HN=[],[],[];nb=nh=0
    SORTE=((0,0,1,6),(1,1,2,0),(3,5,3,7),(5,0,2,5))
    def blatt(p,runter,l,so=0):
        nonlocal nb
        w=rng.normal()*.55;d=np.array([math.sin(w)*.8,-math.cos(w),rng.normal()*.45]);d=d*runter+(1-runter)*rng.normal(size=3)*.5;d/=np.linalg.norm(d);q=np.cross(d,rng.normal(size=3)*np.array([.55,.4,1.])+np.array([0,0,.9]));q/=np.linalg.norm(q)+1e-9;nn=np.cross(q,d);falz=rng.uniform(.10,.34);P=p+d*.10*l+(q*U[:,:1]+d*U[:,1:]+nn*np.abs(U[:,:1])*falz-nn*(U[:,1:]**2)*.10)*l*np.array([.95,1,1])
        k=4 if rng.random()<gruen else int(rng.choice(SORTE[so]));BP.append(P);BU.append(np.stack([(k+.5+U[:,0]*.92)/8,.98-U[:,1]*.96],1));BN.append(nn+q*np.sign(U[:,:1])*falz*.8);BI.append(np.array([(0,i,i+1) for i in range(1,n-1)])+nb);nb+=n
    def rute(p,d,l,r,ebene,so=0):
        nonlocal nh
        m=max(4,int(l/.035));Q=[np.array(p,float)];d=np.array(d,float)
        for i in range(m):d=d+np.array([0,-.30 if ebene==0 else -.42,0])+rng.normal(size=3)*np.array([.07,.05,.07]);d/=np.linalg.norm(d);Q.append(Q[-1]+d*l/m)
        Q=np.array(Q);Q[:,0]=np.clip(Q[:,0],-.455,.455);Q[:,1]=np.maximum(Q[:,1],-.485)
        for i in range(m):
            a,b=Q[i],Q[i+1];ra,rb=r*(1-i/m*.7),r*(1-(i+1)/m*.7);t=b-a;L=np.linalg.norm(t)
            if L<1e-6:continue
            e=np.cross(t/L,[0,0,1.]);e/=np.linalg.norm(e)+1e-9;f=np.array([0,0,1.])
            HP.extend([a-e*ra,a+f*ra,a+e*ra,b-e*rb,b+f*rb,b+e*rb]);HN.extend([-e,f,e,-e,f,e]);HI.extend([(nh,nh+3,nh+1),(nh+1,nh+3,nh+4),(nh+1,nh+4,nh+2),(nh+2,nh+4,nh+5)]);nh+=6
        s=.0
        while s<l:
            t=min(m-1,int(s/l*m));u=s/l*m-t;q=Q[t]*(1-u)+Q[t+1]*u
            if s>(.10 if ebene==0 else .015):
                blatt(q,.92,rng.uniform(.044,.064),so)
                if rng.random()<.30:blatt(q,.70,rng.uniform(.036,.055),so)
            if ebene==0 and s>.06 and rng.random()<.17:rute(q,np.array([rng.choice((-1,1))*rng.uniform(.4,1.),rng.uniform(-.7,.1),rng.normal()*.7]),rng.uniform(.10,.26),r*.55,1,so)
            s+=rng.uniform(.024,.044)
    for i in range(haupt):
        a=(i+.5)/haupt*2-1;rute((a*.10+rng.normal()*.015,.475-abs(a)*.05,rng.normal()*.03),(a*1.7+rng.normal()*.10,rng.uniform(-.1,.45)*(1-abs(a)*.3),rng.normal()*.55),rng.uniform(.50,1.0)*(1-.14*abs(a)),.0055,0,int(rng.integers(4)))
    return [dict(P=np.concatenate(BP).astype(np.float32),N=np.concatenate(BN),UV=np.concatenate(BU),I=np.concatenate(BI).astype(np.int32),im=im,lb=True),dict(P=np.array(HP,np.float32),N=np.array(HN),UV=np.zeros((nh,2)),I=np.array(HI,np.int32),im=braun,lb=False)]
def erz_kachel(i):
    t0=time.time();rng=np.random.default_rng(40+i);q=birkenzweig(rng,8 if i==0 else 7,.05 if i==0 else .16);c=dict(o=np.zeros(3),r=np.array([1.,0,0]),h=np.array([0,1.,0]),w=np.array([0,0,1.]));C,N,A,w=zeichne(q,c,.5/1.06*1.012,512,3,10,rng);print(i,'Deckung',round(float(w.mean()),2),'Farbe',((lin(C)*w[...,None]).sum((0,1))/w.sum()).round(3),round(time.time()-t0,1),'s',flush=True);return i,C,N,A,w
if __name__=='__main__' and sys.argv[1]=='erzberg':
    from multiprocessing import Pool
    a=cv2.imread('alt/zweig_a.png',-1).astype(np.float32)/255;n=cv2.resize(cv2.imread('alt/zweig_n.png')[...,:3],(2048,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;B=[]
    for i in range(8):f=np.s_[i//4*512:i//4*512+512,i%4*512:i%4*512+512];B.append((i,a[f][...,2::-1],n[f][...,::-1][...,:3]*np.array([2,2,1])-np.array([1,1,0]),n[f][...,0],a[f][...,3]))
    with Pool(2) as p:
        for k in p.imap_unordered(erz_kachel,(0,1)):B[k[0]]=k
    def farbe(k,dunkel,hell,anteil,quelle=None,saat=1):   # umfaerben: Helligkeit bleibt, Farbton laeuft zwischen zwei Herbsttoenen (linear)
        i,C,N,A,w=B[quelle if quelle is not None else k];l=lin(C);g=l@np.array([.25,.65,.10]);m=float((g*w).sum()/w.sum());r=cv2.resize(np.random.default_rng(saat).random((14,14)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC).clip(0,1)[...,None];z=(np.array(dunkel)*(1-r)+np.array(hell)*r)*(g/m)[...,None]**.9;B[k]=(k,srgb((l*(1-anteil)+z*anteil).clip(0,1)),N,A,w)
    farbe(2,(.24,.085,.018),(.40,.20,.035),.86,saat=2);farbe(3,(.30,.075,.016),(.34,.20,.030),.74,saat=3);farbe(4,(.52,.26,.026),(.66,.38,.045),.95,quelle=5,saat=4)
    ablegen(B,'roh_tex/zweig');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,512),interpolation=cv2.INTER_AREA))
    g=[(C*(.4+.6*A[...,None])*w[...,None]+(1-w[...,None])*np.array([.55,.62,.75])) for _,C,N,A,w in B];cv2.imwrite('zweig_probe.png',(np.vstack([np.hstack(g[i:i+4]) for i in (0,4)])[::2,::2,::-1].clip(0,1)*255).astype(np.uint8))
