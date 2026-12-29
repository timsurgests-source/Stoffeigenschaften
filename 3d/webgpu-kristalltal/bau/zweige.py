# Zweigbilder als Bildtafel (2 Reihen zu 4 Kacheln): Farbe+Deckung und Normale+Verschattung.   Aufruf: zweige.py kristalltal -> roh_tex/zweig_a.png, zweig_n.png
# Ganz gerechnet: kahle Birkenzweige mit Raureif (0, 1), trockene Halme mit Reif (2), kahler Strauch mit Reif (3). Aus den Bildern von Glutheim (alt/zweig_*.png, holt neu.sh laub):
# Latschenkiefer mit etwas Schnee (4), Fichtenaeste mit dickem Schnee von oben gesehen (5, 6), Tannengruen mit roten Beeren fuer die Blumenkaesten (7)
import numpy as np,cv2,sys,time,math
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def zeichne(q,c,R,px,ss=3,strahlen=12,rng=None):   # senkrecht auf den Zweig schauen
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
def ausbluten(bild,w,mal=7):                       # Farbe ueber den Blattrand hinaus fortsetzen (keine dunklen Raender)
    B=bild*w[...,None];G=w.copy();P=[(B,G)]
    for _ in range(mal):B=cv2.resize(B,(B.shape[1]//2,B.shape[0]//2),interpolation=cv2.INTER_AREA);G=cv2.resize(G,(G.shape[1]//2,G.shape[0]//2),interpolation=cv2.INTER_AREA);P.append((B,G))
    e=P[-1][0]/np.maximum(P[-1][1],1e-5)[...,None]
    for B,G in P[-2::-1]:e=cv2.resize(e,(B.shape[1],B.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(G*4,0,1)[...,None];e=e*(1-k)+B/np.maximum(G,1e-4)[...,None]*k
    return e
def ablegen(B,pfad,sp=4):
    H=max(1,-(-len(B)//sp));px=B[0][1].shape[0];a=np.zeros((H*px,sp*px,4),np.float32);n=np.zeros((H*px,sp*px,4),np.float32);n[...,2]=1
    for i,C,N,A,w in B:
        y,x=i//sp*px,i%sp*px;ra=np.minimum(np.minimum(np.arange(px),np.arange(px)[::-1])/6.,1);w=w*np.minimum.outer(ra,ra);a[y:y+px,x:x+px]=np.dstack([ausbluten(C,w),w]);nb=ausbluten(N,w);nb/=np.maximum(np.linalg.norm(nb,axis=2,keepdims=True),1e-4);n[y:y+px,x:x+px]=np.dstack([nb[...,0]*.5+.5,nb[...,1]*.5+.5,ausbluten(np.repeat(A[...,None],3,2),w)[...,0],np.ones((px,px))])
    cv2.imwrite(pfad+'_a.png',(a[...,[2,1,0,3]].clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(pfad+'_n.png',(n[...,[2,1,0]].clip(0,1)*255+.5).astype(np.uint8))
class Zweig:                                       # Ruten als flache Baender, Reifnadeln als spitze Dreiecke; Rahmen -0,5..0,5
    def __init__(s,rng):s.g=rng;s.t={k:[[],[],[],0] for k in ('holz','reif','halm')}
    def dazu(s,k,P,N,I):t=s.t[k];t[0].append(P);t[1].append(N);t[2].append(np.array(I)+t[3]);t[3]+=len(P)
    def reif(s,p,d,l,n):
        for _ in range(n):
            v=s.g.normal(size=3)*np.array([1,1,.5])+np.array([0,.55,.3]);v-=d*(v@d)*.6;v/=np.linalg.norm(v)+1e-9;q=np.cross(v,[0,0,1.]);q/=np.linalg.norm(q)+1e-9;l_=l*s.g.uniform(.5,1.25);b=l_*.17
            s.dazu('reif',np.array([p-q*b,p+q*b,p+v*l_]),np.array([v*.3+[0,0,.8]]*3),[(0,1,2)])
    def rute(s,p,d,l,r,zug,art='holz',reif=.02,ast=(0,0,0,1),ebene=0,wirr=.07):   # zug: nach unten (-) oder nach oben (+); ast: Wahrscheinlichkeit je Schritt, Laenge, Zug und Tiefe der Seitenruten
        m=max(4,int(l/.03));Q=[np.array(p,float)];d=np.array(d,float);d/=np.linalg.norm(d)
        for i in range(m):d=d+np.array([0,zug,0])*.03/.035+s.g.normal(size=3)*np.array([1,.7,1])*wirr;d/=np.linalg.norm(d);Q.append(Q[-1]+d*l/m)
        Q=np.array(Q);aus=np.nonzero((abs(Q[:,0])>.475)|(abs(Q[:,1])>.492))[0];m=min(m,int(aus[0])-1) if len(aus) else m      # am Rand der Kachel ist Schluss
        if m<2:return
        for i in range(m):
            a,b=Q[i],Q[i+1];ra,rb=r*(1-i/m*.72),r*(1-(i+1)/m*.72);t=b-a;L=np.linalg.norm(t)
            if L<1e-6:continue
            t=t/L;e=np.cross(t,[0,0,1.]);e/=np.linalg.norm(e)+1e-9;f=np.array([0,0,1.]);s.dazu(art,np.array([a-e*ra,a+f*ra,a+e*ra,b-e*rb,b+f*rb,b+e*rb]),np.array([-e,f,e,-e,f,e]),[(0,3,1),(1,3,4),(1,4,2),(2,4,5)])
            if reif:                               # oben auf jeder Rute ein weisser Saum, dazu Nadeln
                o=e if e[1]>0 else -e;s.dazu('reif',np.array([a+o*ra*.1+f*ra,a+o*(ra+reif*.22)+f*ra,b+o*rb*.1+f*rb,b+o*(rb+reif*.22)+f*rb]),np.array([o*.6+f]*4),[(0,2,1),(1,2,3)]);s.reif((a+b)/2+f*ra,t,reif,1+int(s.g.random()<.7))
            if ebene<ast[3] and i>1 and s.g.random()<ast[0]:
                w=d*0+t*s.g.uniform(.3,.9)+e*s.g.choice((-1,1))*s.g.uniform(.5,1.1)+f*s.g.normal()*.5;s.rute(a,w,ast[1]*s.g.uniform(.4,1.2)*(1-.5*i/m),max(ra*.6,.0016),ast[2],art,reif*.9,ast,ebene+1,wirr)
    def fertig(s):
        F=dict(holz=(46,54,70),reif=(247,240,232),halm=(96,148,176));return [dict(P=np.concatenate(t[0]).astype(np.float32),N=np.concatenate(t[1]),UV=np.zeros((t[3],2)),I=np.concatenate(t[2]).astype(np.int32),im=np.full((8,8,3),F[k],np.uint8)) for k,t in s.t.items() if t[3]]
def rechne(i):
    t0=time.time();rng=np.random.default_rng(40+i);z=Zweig(rng)
    if i<2:                                          # haengende Birkenruten
        for k in range(9):a=(k+.5)/9*2-1;z.rute((a*.09+rng.normal()*.015,.475-abs(a)*.05,rng.normal()*.03),(a*1.6+rng.normal()*.12,rng.uniform(-.1,.5),rng.normal()*.5),rng.uniform(.50,.98)*(1-.14*abs(a)),.0050,-.30,'holz',.021,(.42,.26,-.30,2))
    elif i==2:                                       # trockene Halme
        for k in range(74):a=rng.normal()*.40;z.rute((rng.normal()*.05,-.49,rng.normal()*.03),(a,1.,rng.normal()*.3),rng.uniform(.35,.95),.0042,-.035,'halm',.012*(rng.random()<.8),(0,0,0,0),0,.03)
    else:                                            # kahler Strauch
        for k in range(17):a=(k+.5)/17*2-1;z.rute((a*.12+rng.normal()*.02,-.49,rng.normal()*.04),(a*.82+rng.normal()*.10,1.,rng.normal()*.4),rng.uniform(.62,.96)*(1-.30*abs(a)),.0062,.012,'holz',.021,(.46,.30,.03,2),0,.10)
    c=dict(o=np.zeros(3),r=np.array([1.,0,0]),h=np.array([0,1.,0]),w=np.array([0,0,1.]));C,N,A,w=zeichne(z.fertig(),c,.5/1.06*1.012,512,3,8,rng);print(i,'Deckung',round(float(w.mean()),2),round(time.time()-t0,1),'s',flush=True);return i,C,N,A,w
def welle(s,saat):r=np.random.default_rng(saat).random((int(512/s)+3,)*2).astype(np.float32);return cv2.resize(r,(512,512),interpolation=cv2.INTER_CUBIC)
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def schnee(k,ab,bis,saat,polster=9.):       # Schnee legt sich auf die Kachel: dicht, wo viele Zweige liegen, am Rand schauen die Nadelspitzen heraus
    i,C,N,A,w=k;D=cv2.GaussianBlur(w,(0,0),5.5)*.80+cv2.GaussianBlur(w,(0,0),22)*.38;n=(welle(46,saat)-.5)*.34+(welle(15,saat+1)-.5)*.30+(welle(6,saat+2)-.5)*.14;m=ss(ab,bis,D+n);m*=ss(0,.10,cv2.GaussianBlur(w,(0,0),5))
    h=cv2.GaussianBlur(m,(0,0),5)*.8+cv2.GaussianBlur(m,(0,0),13)*.9+(welle(9,saat+3)-.5)*.10*m;gy,gx=np.gradient(h*polster);Nn=np.dstack([-gx,gy,np.ones_like(h)]);Nn/=np.linalg.norm(Nn,axis=2,keepdims=True);kn=m[...,None]
    weiss=np.array([.80,.835,.885])*(.90+.12*cv2.GaussianBlur(m,(0,0),8))[...,None];L=lin(C)*(1-.25*ss(.02,.5,cv2.GaussianBlur(m,(0,0),7))[...,None]);return i,srgb((L*(1-kn)+weiss*kn).clip(0,1)),N*(1-kn)+Nn*kn,A*(1-m)+m*(.86+.14*h.clip(0,1)),np.maximum(w,m)
def nadel(k,dunkel,hell):                            # Fichtennadeln im Winter: dunkles Blaugruen, zur Spitze heller
    i,C,N,A,w=k;l=lin(C);g=l@np.array([.25,.65,.10]);m=float((g*w).sum()/w.sum());r=np.linspace(1,0,512)[:,None,None];gr=ss(-.01,.02,l[...,1]-l[...,0])[...,None];z=(np.array(dunkel)*(1-r)+np.array(hell)*r)*(g/m)[...,None]**.85;return i,srgb((l*.75*(1-gr)+z*gr).clip(0,1)),N,A,w
def beeren(k,n,saat):                                # rote Beeren mit Glanzpunkt und Schneehaube
    i,C,N,A,w=k;C,N,A,w=C.copy(),N.copy(),A.copy(),w.copy();q=np.random.default_rng(saat);D=cv2.GaussianBlur(w,(0,0),16);y,x=np.nonzero(D>.55);Y,X=np.mgrid[0:512,0:512]
    for _ in range(n):
        j=q.integers(len(x));cx,cy=x[j],y[j]
        for _ in range(int(q.integers(2,5))):
            a,b,r=cx+q.normal()*11,cy+q.normal()*11,q.uniform(6.2,8.6);u,v=(X-a)/r,(Y-b)/r;d=u*u+v*v;m=ss(1.,.72,d)[...,None];nn=np.dstack([u,-v,np.sqrt(np.clip(1-d,0,1))]);weiss=ss(.25,.6,-v+u*.2)[...,None]*(q.random()<.6);f=np.array([.52,.018,.014])*(1-weiss)+np.array([.8,.83,.88])*weiss
            C[:]=C*(1-m)+srgb(f)*m;N[:]=N*(1-m)+nn*m;A[:]=A*(1-m[...,0])+m[...,0];w[:]=np.maximum(w,m[...,0])
    return i,C,N,A,w
if __name__=='__main__' and sys.argv[1]=='kristalltal':
    from multiprocessing import Pool
    a=cv2.imread('alt/zweig_a.png',-1).astype(np.float32)/255;n=cv2.resize(cv2.imread('alt/zweig_n.png')[...,:3],(2048,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;B=[]
    for i in range(8):f=np.s_[i//4*512:i//4*512+512,i%4*512:i%4*512+512];B.append((i,a[f][...,2::-1],n[f][...,::-1][...,:3]*np.array([2,2,1])-np.array([1,1,0]),n[f][...,0],a[f][...,3]))
    B=[(i,C,np.dstack([N[...,0],N[...,1],np.sqrt(np.clip(1-N[...,0]**2-N[...,1]**2,.04,1))]),A,w) for i,C,N,A,w in B]
    with Pool(4) as p:
        for k in p.imap_unordered(rechne,(0,1,2,3)):B[k[0]]=k
    gr=((.012,.030,.022),(.034,.066,.046));B[7]=(7,)+B[4][1:];B[4]=schnee(nadel(B[4],*gr),.84,1.02,20);B[7]=schnee(beeren(nadel(B[7],(.014,.036,.018),(.040,.080,.040)),46,3),1.02,1.18,30)
    for i in (5,6):B[i]=schnee(nadel(B[i],*gr),.70,.90,50+i*7)
    ablegen(B,'roh_tex/zweig');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,512),interpolation=cv2.INTER_AREA))
    g=[(C*(.4+.6*A[...,None])*w[...,None]+(1-w[...,None])*np.array([.30,.38,.52])) for _,C,N,A,w in B];cv2.imwrite('zweig_probe.png',(np.vstack([np.hstack(g[i:i+4]) for i in (0,4)])[::2,::2,::-1].clip(0,1)*255).astype(np.uint8))
