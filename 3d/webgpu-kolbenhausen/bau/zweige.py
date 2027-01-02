# Zweigbilder als Bildtafel (4 Reihen zu 4 Kacheln): Farbe+Deckung und Normale+Verschattung.   Aufruf: zweige.py [Kacheln] -> roh_tex/zweig_a.png, zweig_n.png
# 0 Pinie, 1 Zypresse, 2 Olive, 3 Steineiche, 4 Mandelbluete, 5 Zitrone, 6 und 7 verschneite Fichte, 8 Bougainvillea dicht, 9 Bougainvillea locker, 10 Geranie, 11 bunte Blumen,
# 12 Lavendel, 13 Wein, 14 Oleander, 15 Ginster. Alles gerechnet, nur die Fichte (6, 7) kommt aus den Bildern von Kristalltal (alt/zweig_*.png, holt neu.sh laub)
import numpy as np,cv2,sys,os,time,math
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
# ---------- Blaetter, Blueten, Stiele und Fruechte als kleine Netze ----------
FORM=dict(oval=[(0,.06),(.12,.52),(.32,.92),(.50,1),(.70,.80),(.88,.40),(1,0)],lanz=[(0,.08),(.18,.62),(.42,1),(.70,.74),(.90,.28),(1,0)],petal=[(0,.16),(.30,.55),(.62,1),(.84,.92),(.96,.55),(1,.12)],herz=[(0,.35),(.10,.90),(.30,1),(.58,.78),(.84,.34),(1,0)],rund=[(0,.30),(.16,.86),(.42,1.),(.68,.92),(.88,.62),(1,.22)],stab=[(0,.7),(.5,1),(1,.25)])
ein=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9);V=lambda *a:np.array(a,float)
def streifen(F,rng,px=96):                         # Bildstreifen, je Eintrag ein Feld: (Art, Farbe, zweite Farbe). Art b = Blatt mit Adern, p = Bluetenblatt (innen zweite Farbe), g = glatt mit Flecken, h = Holz
    B=np.zeros((px,px*len(F),3),np.float32);ss=3;n=px*ss;y,x=np.mgrid[0:n,0:n]/float(n)
    for k,(art,f,g) in enumerate(F):
        f,g=np.array(f[::-1],np.float32),np.array(g[::-1],np.float32);r=cv2.resize(rng.random((8,8)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);r2=cv2.resize(rng.random((30,30)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);b=np.zeros((n,n,3),np.float32);b[:]=f;b*=(.84+.30*r)[...,None]*(.93+.14*r2)[...,None]
        if art=='b':
            cv2.line(b,(n//2,n),(n//2,0),tuple(map(float,g)),round(n*.035))
            for j in range(7):
                v=int(n*(.94-.125*j))
                for q in (-1,1):cv2.line(b,(n//2,v),(n//2+q*int(n*.47),v-int(n*.20)),tuple(map(float,f*.45+g*.55)),round(n*.013))
            b*=(1-np.clip(abs(x-.5)*2.4-.55,0,1)*.28)[...,None]
        elif art=='p':m=np.clip((y-.62)/.34,0,1)[...,None]**1.4;b=b*(1-m)+g*m;b*=(1-.10*np.cos((x-.5)*40)*np.clip(y*1.3,0,1))[...,None]
        elif art=='h':b=b*(.75+.5*cv2.resize(rng.random((4,40)).astype(np.float32),(n,n)))[...,None]
        elif art=='g':m=np.clip((r2-.72)*5,0,1)[...,None];b=b*(1-m*.35)+g*m*.35
        B[:,k*px:k*px+px]=cv2.resize(b,(px,px),interpolation=cv2.INTER_AREA)
    return B.clip(0,255).astype(np.uint8)
class Strauss:                                     # sammelt alles fuer eine Kachel; k = Feld im Bildstreifen
    def __init__(s,rng,F):s.rng=rng;s.im=streifen(F,rng);s.m=len(F);s.L=[];s.n=0
    def dazu(s,P,N,u,v,k,I):s.L.append((P,N,np.stack([(k+np.clip(u,.03,.97))/s.m,np.clip(v,.02,.98)],1),np.asarray(I,np.int32)+s.n));s.n+=len(P)
    def blatt(s,p,d,n,l,b,k,form='oval',falz=.18,biege=.12):   # von p in Richtung d, Oberseite n, Laenge l, Breite b
        d=ein(d);n=ein(n-d*np.dot(n,d)+1e-6);q=np.cross(d,n);f=FORM[form];P,N,u,v=[],[],[],[]
        for t,w in f:
            c=p+d*l*t-n*l*biege*t*t;h=w*b/2
            for x in (-1,0,1):P.append(c+q*x*h+n*abs(x)*h*falz*2);N.append(n-q*x*falz*1.6+d*biege*2*t);u.append(.5+x*w*.46);v.append(1-t)
        I=[]
        for i in range(len(f)-1):a=i*3;I+=[(a,a+1,a+3),(a+1,a+4,a+3),(a+1,a+2,a+4),(a+2,a+5,a+4)]
        s.dazu(np.array(P),ein(np.array(N)),np.array(u),np.array(v),k,I)
    def nadel(s,p,d,l,b,k):
        d=ein(d);q=ein(np.cross(d,V(0,0,1))+1e-6);n=np.cross(q,d);e=p+d*l-V(0,l*l*.25,0);s.dazu(np.array([p-q*b/2,p+q*b/2,e+q*b*.2,e-q*b*.2]),np.array([n-q*.6,n+q*.6,n+q*.5,n-q*.5]),np.array([.2,.8,.7,.3]),np.array([.9,.9,.1,.1]),k,[(0,1,2),(0,2,3)])
    def stiel(s,Q,r0,r1,k):
        Q=np.array(Q,float);m=len(Q);P,N,u,v=[],[],[],[]
        for i in range(m):
            t=ein(Q[min(i+1,m-1)]-Q[max(i-1,0)]);a=ein(np.cross(t,V(0,0,1))+1e-6);b=np.cross(a,t);r=r0+(r1-r0)*i/(m-1)
            for j in range(5):w=j/4*math.pi;o=a*math.cos(w)+b*math.sin(w)*(1 if b[2]>=0 else -1);P.append(Q[i]+o*r);N.append(o);u.append(j/4);v.append((i*.37)%1)
        s.dazu(np.array(P),np.array(N),np.array(u),np.array(v),k,[x for i in range(m-1) for j in range(4) for a in (i*5+j,) for x in ((a,a+1,a+6),(a,a+6,a+5))])
    def ball(s,p,r,k,achse=(0,1,0),st=1.,n=10):        # Kugel oder Ei (st = Streckung laengs der Achse)
        a=ein(V(*achse));b=ein(np.cross(a,V(.31,.2,.93)));c=np.cross(a,b);P,N,u,v=[],[],[],[]
        for i in range(n//2+1):
            t=math.pi*i/(n//2)
            for j in range(n+1):w=2*math.pi*j/n;o=b*math.cos(w)*math.sin(t)+c*math.sin(w)*math.sin(t);P.append(p+o*r-a*math.cos(t)*r*st);N.append(o-a*math.cos(t)/st);u.append(j/n);v.append(i/(n//2))
        m=n+1;s.dazu(np.array(P),ein(np.array(N)),np.array(u),np.array(v),k,[x for i in range(n//2) for j in range(n) for q in (i*m+j,) for x in ((q,q+1,q+m+1),(q,q+m+1,q+m))])
    def bluete(s,p,n,r,k,anz=5,mitte=None,auf=.35,breit=.85,form='petal'):   # Bluetenblaetter rund um die Mitte, auf = wie weit sie nach vorn stehen
        n=ein(n);a=ein(np.cross(n,V(.3,.9,.2)));b=np.cross(n,a);w0=s.rng.random()*6.28
        for i in range(anz):w=w0+i*2*math.pi/anz+s.rng.normal()*.08;d=a*math.cos(w)+b*math.sin(w);s.blatt(p+d*r*.06,d+n*auf,n-d*auf,r*s.rng.uniform(.9,1.06),r*breit*2.4/anz*1.35,k,form,.10,.16)
        if mitte is not None:s.ball(p+n*r*.10,r*.20,mitte,n,.6,8)
    def fertig(s):return [dict(P=np.concatenate([a[0] for a in s.L]).astype(np.float32),N=np.concatenate([a[1] for a in s.L]),UV=np.concatenate([a[2] for a in s.L]),I=np.concatenate([a[3] for a in s.L]),im=s.im)]
def bogen_(rng,p,d,l,m=9,fall=.25,unruhe=.06):       # Zweig: Linie, die langsam nachgibt
    Q=[np.array(p,float)];d=ein(np.array(d,float))
    for i in range(m):d=ein(d+V(0,-fall/m,0)+rng.normal(size=3)*V(1,1,.7)*unruhe);Q.append(Q[-1]+d*l/m)
    return np.array(Q)
auf=lambda Q,t:(Q[min(len(Q)-2,int(t*(len(Q)-1)))]*(1-(t*(len(Q)-1)-min(len(Q)-2,int(t*(len(Q)-1)))))+Q[min(len(Q)-2,int(t*(len(Q)-1)))+1]*(t*(len(Q)-1)-min(len(Q)-2,int(t*(len(Q)-1)))),ein(Q[min(len(Q)-2,int(t*(len(Q)-1)))+1]-Q[min(len(Q)-2,int(t*(len(Q)-1)))]))
faecher=lambda rng,i,n,a:(((i*7)%n+.5)/n*2-1)*a+rng.normal()*.10      # Richtungen gleichmaessig auf einen Faecher verteilen (n nicht durch 7 teilbar)
def vorn(rng,z=.8,s=.55):return ein(rng.normal(size=3)*s+V(0,.25,z))
def belaubt(s,Q,ab,von,l,b,ks,form='oval',winkel=1.0,quirl=2,falz=.18,biege=.14,stiel=.0):   # Blaetter entlang einer Linie, in Quirlen
    rng=s.rng;L=np.linalg.norm(np.diff(Q,axis=0),axis=1).sum();t=von;j=0
    while t<1:
        p,d=auf(Q,min(t,.999));w0=j*1.9+rng.random()*.5
        for i in range(quirl):w=w0+i*2*math.pi/quirl;a=ein(np.cross(d,V(0,0,1))+1e-6);c=np.cross(a,d);o=a*math.cos(w)+c*math.sin(w);e=ein(d*math.cos(winkel)+o*math.sin(winkel)+V(0,0,.25));q=l*rng.uniform(.72,1.15);s.blatt(p+e*stiel,e,vorn(rng)+o*.1+V(0,.4,0),q,b*q/l,int(rng.choice(ks)),form,falz,biege)
        t+=ab/L;j+=1
    p,d=auf(Q,.999);s.blatt(p,d,vorn(rng),l,b,int(rng.choice(ks)),form,falz,biege)
# ---------- die Kacheln ----------
def pinie(rng):                                    # Pinie: lange Nadeln in dichten, nach oben strahlenden Bueschen
    s=Strauss(rng,[('g',(70,96,40),(96,116,52)),('g',(88,112,48),(112,128,60)),('g',(54,78,34),(74,94,44)),('g',(108,122,56),(140,140,70)),('h',(98,72,52),(60,44,34))])
    for i in range(13):
        a=faecher(rng,i,13,1.45);Q=bogen_(rng,(rng.normal()*.05,-.40,rng.normal()*.08),(math.sin(a)*1.1,1.0-abs(a)*.25,rng.normal()*.5),rng.uniform(.34,.66)*(1.18-.28*abs(a)),7,-.30);Q[:,0]=np.clip(Q[:,0],-.36,.36);s.stiel(Q,.011,.006,4)
        for j in range(4):
            p,d=auf(Q,(.45,.66,.84,.999)[j])
            for _ in range((16,24,34,62)[j]):o=ein(d*rng.uniform(.25,1.25)+rng.normal(size=3)*.62);s.nadel(p+d*rng.uniform(-.02,.02),o,rng.uniform(.10,.17),.0075,int(rng.choice(4,p=(.36,.32,.22,.10))))
    return s
def zypresse(rng):                                 # Zypresse: aufrechte, flammenfoermige Triebe aus lauter kleinen Schuppen
    s=Strauss(rng,[('g',(50,70,34),(70,92,46)),('g',(62,84,40),(84,106,54)),('g',(38,54,28),(54,70,38)),('g',(80,100,50),(100,118,60)),('h',(84,64,48),(50,38,30))])
    for i in range(64):
        x=((i*23)%64+.5)/64*.84-.42+rng.normal()*.02;y=-.50+rng.random()**.8*.62-abs(x)*.35;Q=bogen_(rng,(x*.92,y,rng.normal()*.10),(x*.35,1,rng.normal()*.15),rng.uniform(.24,.44),8,-.25,.05);Q[:,0]=np.clip(Q[:,0],-.43,.43);Q[:,1]=np.clip(Q[:,1],-.5,.46);s.stiel(Q,.008,.004,2)
        for j in range(38):
            t=j/38;p,d=auf(Q,t*.98);sd=rng.choice((-1,1));e=ein(d+V(sd*rng.uniform(.25,.60),0,rng.normal()*.45));l=rng.uniform(.045,.10)*(1-.55*t);q=bogen_(rng,p,e,l,3,-.5,.03)
            for h in range(3):
                for w in (-1,0,1):a_=ein(q[h+1]-q[h]);s.nadel(q[h],a_+V(w*.45,.15,rng.normal()*.35),.030*(1-.3*t),.0125,int(rng.choice(4,p=(.40,.30,.18,.12))))
    return s
def olive(rng):                                    # Olive: schmale graugruene Blaetter, unten silbrig, ein paar Fruechte
    s=Strauss(rng,[('b',(98,112,74),(150,156,120)),('b',(118,130,92),(166,170,134)),('b',(158,166,142),(184,188,166)),('b',(80,96,58),(128,138,98)),('h',(118,104,86),(80,70,58)),('g',(66,56,62),(110,100,96)),('g',(104,116,50),(130,140,80))])
    for i in range(15):
        a=faecher(rng,i,15,1.5);Q=bogen_(rng,(rng.normal()*.06,-.42+abs(a)*.06,rng.normal()*.10),(math.sin(a),math.cos(a)*.9+.12,rng.normal()*.5),rng.uniform(.52,.86),10,.45,.07);Q[:,0]=np.clip(Q[:,0],-.43,.43);Q[:,1]=np.clip(Q[:,1],-.45,.42);s.stiel(Q,.008,.003,4);belaubt(s,Q,.031,.16,.105,.021,(0,0,1,1,2,3),'lanz',.85,2,.10,.16)
        for _ in range(2):
            if rng.random()<.5:p,d=auf(Q,rng.uniform(.3,.8));s.ball(p+V(0,-.022,.02),.0135,int(rng.choice((5,6))),(0.1,1,0),1.35)
    return s
def steineiche(rng):                               # Steineiche: dunkle, ledrige Blaetter, dichte Bueschel, helle junge Triebe
    s=Strauss(rng,[('b',(56,74,34),(92,106,58)),('b',(70,90,42),(108,122,66)),('b',(44,60,30),(76,88,50)),('b',(112,128,58),(146,156,86)),('h',(96,80,64),(64,52,42))])
    for i in range(20):
        a=faecher(rng,i,20,1.65);r0=rng.random()*.16;Q=bogen_(rng,(math.sin(a)*r0,-.36+r0,rng.normal()*.12),(math.sin(a),math.cos(a)*.95+.18,rng.normal()*.6),rng.uniform(.38,.72),8,.20,.08);Q[:,0]=np.clip(Q[:,0],-.42,.42);Q[:,1]=np.clip(Q[:,1],-.44,.42);s.stiel(Q,.009,.003,4);belaubt(s,Q,.034,.12,.088,.042,(0,0,0,1,1,2,2,3) if i%4 else (1,3,3),'oval',.95,2,.20,.18)
    return s
def mandel(rng):                                   # Mandelbaum: dunkle Zweige voller weiss-rosa Blueten
    s=Strauss(rng,[('p',(252,234,236),(216,96,138)),('p',(250,216,224),(200,70,118)),('g',(238,206,110),(190,140,60)),('g',(196,90,120),(150,50,80)),('b',(120,140,62),(160,170,96)),('h',(82,58,48),(50,36,30))])
    for i in range(13):
        a=faecher(rng,i,13,1.35);Q=bogen_(rng,(rng.normal()*.05,-.46,rng.normal()*.08),(math.sin(a),math.cos(a)+.1,rng.normal()*.5),rng.uniform(.66,.96),11,-.05,.10);Q[:,0]=np.clip(Q[:,0],-.43,.43);Q[:,1]=np.clip(Q[:,1],-.47,.43);s.stiel(Q,.011,.004,5);t=.14
        while t<1:
            p,d=auf(Q,min(t,.998));o=ein(np.cross(d,vorn(rng))*rng.choice((-1,1))+d*.3);e=p+o*rng.uniform(.0,.035);s.stiel([p,e],.004,.003,5)
            for _ in range(int(rng.integers(1,4))):
                n=ein(o*.5+vorn(rng,.9,.5));c=e+rng.normal(size=3)*V(.022,.022,.02);r=rng.uniform(.027,.039)
                if rng.random()<.16:s.ball(c,.010,3,o,1.3,8)
                else:s.bluete(c,n,r,int(rng.random()<.35),5,2,.30,1.05)
            if rng.random()<.10:s.blatt(p,o+d,vorn(rng),.07,.02,4,'lanz')
            t+=rng.uniform(.020,.042)/.75
    return s
def zitrone(rng,frucht=5):                         # Zitrone: glaenzende Blaetter, gelbe Fruechte, weisse Blueten
    s=Strauss(rng,[('b',(74,110,30),(140,160,70)),('b',(92,128,38),(156,174,84)),('b',(56,88,26),(116,138,60)),('b',(132,156,52),(176,188,100)),('h',(98,104,58),(74,78,46)),('g',(246,206,34),(228,180,24)),('p',(250,246,236),(230,220,190)),('g',(240,200,80),(200,150,40))])
    for i in range(17):
        a=faecher(rng,i,17,1.6);r0=rng.random()*.14;Q=bogen_(rng,(math.sin(a)*r0,-.38+r0,rng.normal()*.12),(math.sin(a),math.cos(a)*.95+.2,rng.normal()*.6),rng.uniform(.40,.74),8,.35,.08);Q[:,0]=np.clip(Q[:,0],-.41,.41);Q[:,1]=np.clip(Q[:,1],-.43,.41);s.stiel(Q,.009,.004,4);belaubt(s,Q,.050,.10,.125,.060,(0,0,1,1,2,2,3),'oval',.95,2,.24,.16,.012)
        if i<frucht:p,d=auf(Q,rng.uniform(.45,.85));p=p+V(0,-.03,.10);p[:2]=np.clip(p[:2],-.36,.36);s.stiel([p+V(0,.05,-.02),p],.004,.004,4);s.ball(p+V(0,-.045,0),.042,5,(rng.normal()*.2,1,0),1.32,14);s.ball(p+V(0,-.103,0),.010,5,(0,1,0),1.3,8)
        elif i%3==0:
            p,d=auf(Q,rng.uniform(.5,.9))
            for _ in range(3):s.bluete(p+rng.normal(size=3)*.02+V(0,0,.05),vorn(rng),.028,6,5,7,.4,.8)
    return s
def bougain(rng,dicht):                            # Bougainvillea: papierduenne Hochblaetter zu dritt um eine winzige weisse Bluete
    s=Strauss(rng,[('b',(198,28,128),(226,90,168)),('b',(214,46,146),(236,110,182)),('b',(172,16,104),(206,70,150)),('b',(224,74,160),(244,140,196)),('b',(74,104,40),(130,150,80)),('b',(94,124,50),(150,166,92)),('b',(56,82,34),(104,124,64)),('h',(104,82,58),(70,56,42)),('g',(250,244,214),(236,220,160))])
    for i in range(22 if dicht else 15):
        a=faecher(rng,i,22 if dicht else 15,1.75);r0=rng.random()*.18;Q=bogen_(rng,(math.sin(a)*r0,-.36+r0,rng.normal()*.10),(math.sin(a),math.cos(a)*.9+.25,rng.normal()*.5),rng.uniform(.36,.78),8,.55,.09);Q[:,0]=np.clip(Q[:,0],-.42,.42);Q[:,1]=np.clip(Q[:,1],-.45,.42);s.stiel(Q,.007,.003,7);belaubt(s,Q,.065 if dicht else .042,.06,.075,.046,(4,4,5,6),'herz',1.0,2,.16,.14,.01);t=.34 if dicht else .62
        while t<1:
            p,d=auf(Q,min(t,.998));f=int(rng.choice(4,p=(.36,.30,.20,.14)))
            for _ in range(3 if dicht else 2):
                n=vorn(rng,.9,.6);c=p+rng.normal(size=3)*V(.045,.045,.03)+V(0,0,.04);a_=ein(np.cross(n,V(.2,.9,.1)));b_=np.cross(n,a_);w0=rng.random()*6.28
                for h in range(3):w=w0+h*2.094;o=a_*math.cos(w)+b_*math.sin(w);s.blatt(c,o+n*.55,n-o*.5,rng.uniform(.040,.056),.042,f,'herz',.14,.05)
                s.ball(c+n*.012,.0055,8,n,1,6)
            t+=.040 if dicht else .075
    return s
def geranie(rng):                                  # Geranie im Kasten: runde Blaetter unten, rote Blueten-Dolden oben; unten ist der Fuss
    s=Strauss(rng,[('b',(84,122,44),(132,156,80)),('b',(104,140,56),(150,172,96)),('b',(66,100,38),(112,134,68)),('p',(214,26,30),(150,10,20)),('p',(232,52,46),(170,20,26)),('h',(104,132,64),(80,104,50)),('g',(240,120,90),(200,60,40))])
    for i in range(64):x=rng.uniform(-.44,.44);y=-.48+.50*rng.random()**.8;n=ein(V(x*.8,.55,.9)+rng.normal(size=3)*.35);a=rng.random()*6.28;u=ein(np.cross(n,V(.1,.3,.9)));w=np.cross(n,u);s.stiel([V(x*.7,-.5,0),V(x,y,rng.normal()*.1)],.005,.004,5);s.blatt(V(x,y,rng.normal()*.13)-n*.0-(u*math.cos(a)+w*math.sin(a))*.045,u*math.cos(a)+w*math.sin(a),n,rng.uniform(.085,.125),rng.uniform(.10,.13),int(rng.choice(3,p=(.45,.33,.22))),'rund',.12,.10)
    for i in range(15):
        x=(i+.5)/15*.84-.42+rng.normal()*.02;y=rng.uniform(.0,.36)-abs(x)*.20;c=V(x,y,rng.uniform(.02,.16));s.stiel(bogen_(rng,(x*.7,-.3,0),(c-V(x*.7,-.3,0)),np.linalg.norm(c-V(x*.7,-.3,0)),4,0,.02),.005,.004,5);f=3+int(rng.random()<.4)
        for _ in range(24):o=ein(rng.normal(size=3)+V(0,.45,.55));s.bluete(c+o*V(.072,.060,.06),o,rng.uniform(.022,.030),f,5,6 if rng.random()<.3 else None,.25,1.05)
    return s
def blumen(rng):                                   # bunte Wiesenblumen: Margeriten, Mohn, Kornblumen, gelbe Wucherblumen; unten ist der Fuss
    s=Strauss(rng,[('b',(92,130,48),(140,164,84)),('b',(112,148,60),(160,180,100)),('p',(250,248,240),(230,226,200)),('g',(244,190,30),(210,140,20)),('p',(222,40,24),(60,10,14)),('p',(70,96,214),(50,50,150)),('p',(250,204,40),(232,160,20)),('h',(104,136,62),(80,110,48)),('g',(50,36,40),(90,70,60)),('p',(236,120,170),(190,50,110))])
    for _ in range(90):x=rng.uniform(-.40,.40);a=rng.normal()*.5+x*.9;s.blatt(V(x,-.50,rng.normal()*.10),V(math.sin(a),1,rng.normal()*.4),vorn(rng),rng.uniform(.18,.42),.022,int(rng.integers(2)),'stab',.1,.30)
    for i in range(40):
        x=(i+.5)/40*.86-.43+rng.normal()*.02;h=rng.uniform(.30,.92)-abs(x)*.35;z=rng.uniform(-.1,.14);Q=bogen_(rng,(x*.7,-.5,z*.5),(x*.45,1,rng.normal()*.1),h,6,.05,.05);s.stiel(Q,.0055,.0035,7);p=Q[-1];n=ein(V(x*.6,.45,.85)+rng.normal(size=3)*.28);q=i%7
        if q in (0,3,5):s.bluete(p,n,rng.uniform(.038,.048),2,13,3,.10,.95)
        elif q==1:s.bluete(p,n,.050,4,5,8,.55,1.25,'rund')
        elif q==2:s.bluete(p,n,.036,5,10,5,.45,.9)
        elif q==4:s.bluete(p,n,.036,6,11,3,.15,1.)
        else:s.bluete(p,n,.036,9,6,3,.3,1.1)
    return s
def lavendel(rng):                                 # Lavendel: graugruener Busch, darueber lange Stiele mit violetten Aehren; unten ist der Fuss
    s=Strauss(rng,[('g',(128,142,104),(160,170,136)),('g',(108,124,84),(140,152,112)),('p',(132,98,190),(92,64,150)),('p',(152,120,208),(104,76,164)),('p',(104,74,164),(74,50,124)),('h',(132,148,96),(104,118,76))])
    for _ in range(240):a=rng.normal()*.62;p=V(rng.normal()*.10,-.50+rng.random()*.12,rng.normal()*.08);s.nadel(p,V(math.sin(a),math.cos(a)*.9+.1,rng.normal()*.4),rng.uniform(.14,.34),.013,int(rng.integers(2)))
    for i in range(46):
        a=rng.normal()*.42;Q=bogen_(rng,(rng.normal()*.07,-.46,rng.normal()*.07),(math.sin(a),math.cos(a),rng.normal()*.25),rng.uniform(.62,.96)*(1-.28*abs(a)),7,.05,.03);Q[:,0]=np.clip(Q[:,0],-.45,.45);s.stiel(Q,.004,.003,5)
        for j in range(13):
            p,d=auf(Q,.72+.27*j/12) if j>1 else auf(Q,.62+.04*j)
            for h in range(6):w=h*1.047+j*.5;o=ein(np.cross(d,V(0,0,1)))*math.cos(w)+V(0,0,1)*math.sin(w);s.blatt(p,o+d*.9,o+V(0,0,.3),.024,.015,int(rng.choice((2,3,4))),'rund',.2,.1)
    return s
def wein(rng):                                     # Weinlaub mit blauen Trauben
    s=Strauss(rng,[('b',(104,134,48),(164,178,96)),('b',(126,150,58),(180,190,110)),('b',(82,112,40),(136,154,78)),('h',(112,86,58),(76,58,42)),('g',(58,40,78),(104,92,130)),('g',(84,56,100),(128,112,150))])
    for i in range(13):
        a=faecher(rng,i,13,1.9);Q=bogen_(rng,(math.sin(a)*.05,-.16+rng.normal()*.1,rng.normal()*.08),(math.sin(a),math.cos(a)*.8+.1,rng.normal()*.4),rng.uniform(.45,.80),8,.45,.12);Q[:,0]=np.clip(Q[:,0],-.42,.42);Q[:,1]=np.clip(Q[:,1],-.43,.42);s.stiel(Q,.008,.004,3);t=.02
        while t<1:
            p,d=auf(Q,min(t,.998));o=ein(rng.normal(size=3)*V(1,.8,.5)+V(0,0,.4));c=p+o*.045;n=ein(vorn(rng,1.,.5)+V(0,.3,0));u=ein(V(rng.normal()*.6,-1,.1));l=rng.uniform(.10,.15);k=int(rng.choice(3,p=(.45,.3,.25)));q=np.cross(ein(u),n)
            for w,f in ((0,1.),(.95,.82),(-.95,.82),(1.9,.55),(-1.9,.55)):s.blatt(c,u*math.cos(w)+q*math.sin(w),n,l*f*.72,l*.62*f,k,'herz',.10,.10)
            t+=.075
    for x,y in ((-.2,-.12),(.16,-.02),(.02,-.24)):
        for j in range(44):h=j/44;r=.058*(1-h)**.6;a=j*2.4;s.ball(V(x+math.cos(a)*r,y-.17*h,.14+math.sin(a)*r*.8),.0155,4+int(rng.random()<.4),(0,1,0),1.1,8)
    return s
def oleander(rng):                                 # Oleander: lange Blaetter in Quirlen, rosa Blueten an den Spitzen; unten ist der Fuss
    s=Strauss(rng,[('b',(86,114,58),(150,166,110)),('b',(104,130,70),(166,180,124)),('b',(68,94,48),(126,142,92)),('h',(122,128,84),(90,96,62)),('p',(240,140,172),(200,60,110)),('p',(248,176,196),(214,90,134)),('g',(246,200,150),(220,130,110))])
    for i in range(17):
        a=(i+.5)/17*2-1;Q=bogen_(rng,(a*.14,-.5,rng.normal()*.08),(a*.85+rng.normal()*.1,1,rng.normal()*.35),rng.uniform(.62,.94)*(1-.22*abs(a)),9,.12,.05);Q[:,0]=np.clip(Q[:,0],-.40,.40);Q[:,1]=np.clip(Q[:,1],-.5,.38);s.stiel(Q,.009,.005,3);belaubt(s,Q,.060,.14,.155,.027,(0,0,1,1,2),'lanz',.62,3,.10,.12)
        if i%4!=3:
            p=Q[-1];f=4+i%2
            for _ in range(13):o=ein(rng.normal(size=3)+V(0,.6,.5));s.bluete(p+o*V(.062,.05,.05),ein(o+V(0,0,.5)),rng.uniform(.031,.042),f,5,6,.28,.98)
    return s
def ginster(rng):                                  # Aetna-Ginster: aufrechte gruene Ruten, ueber und ueber mit gelben Blueten; unten ist der Fuss
    s=Strauss(rng,[('h',(104,128,54),(80,102,42)),('p',(250,206,20),(234,164,10)),('p',(252,222,60),(240,184,24)),('b',(112,136,58),(150,166,90))])
    for i in range(44):
        a=rng.normal()*.55;Q=bogen_(rng,(rng.normal()*.10,-.5,rng.normal()*.10),(math.sin(a),math.cos(a)+.2,rng.normal()*.4),rng.uniform(.62,1.0)*(1-.20*abs(a)),10,.06,.05);Q[:,0]=np.clip(Q[:,0],-.43,.43);Q[:,1]=np.clip(Q[:,1],-.5,.43);s.stiel(Q,.0055,.003,0);t=.36+rng.random()*.15
        for _ in range(4):p,d=auf(Q,rng.uniform(.2,.9));q=bogen_(rng,p,d+rng.normal(size=3)*.5,.14,3,0,.05);s.stiel(q,.004,.002,0)
        while t<1:
            p,d=auf(Q,min(t,.998));o=ein(rng.normal(size=3)+V(0,.2,.6));f=1+int(rng.random()<.4)
            s.blatt(p,o+V(0,.7,0),vorn(rng),.030,.030,f,'rund',.3,-.1);s.blatt(p,o-V(0,.35,0),vorn(rng),.024,.018,f,'rund',.3,.1);t+=rng.uniform(.018,.040)
    return s
KACHEL={0:pinie,1:zypresse,2:olive,3:steineiche,4:mandel,5:zitrone,8:lambda r:bougain(r,True),9:lambda r:bougain(r,False),10:geranie,11:blumen,12:lavendel,13:wein,14:oleander,15:ginster}
def kachel(i):
    t0=time.time();rng=np.random.default_rng(70+i);q=KACHEL[i](rng).fertig();c=dict(o=np.zeros(3),r=V(1,0,0),h=V(0,1,0),w=V(0,0,1));C,N,A,w=zeichne(q,c,.5/1.06*1.012,512,3,10,rng);print(i,'Dreiecke',len(q[0]['I']),'Deckung',round(float(w.mean()),2),'Farbe',((lin(C)*w[...,None]).sum((0,1))/w.sum()).round(3),round(time.time()-t0,1),'s',flush=True);return i,C,N,A,w
if __name__=='__main__':
    from multiprocessing import Pool
    os.makedirs('zweig',exist_ok=True);was=[int(a) for a in sys.argv[1:]] or [*KACHEL,6,7];a=cv2.imread('alt/zweig_a.png',-1).astype(np.float32)/255;n=cv2.resize(cv2.imread('alt/zweig_n.png')[...,:3],(2048,1024),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    for i,j in ((6,5),(7,6)):
        if i in was:f=np.s_[j//4*512:j//4*512+512,j%4*512:j%4*512+512];np.savez('zweig/%d.npz'%i,C=a[f][...,2::-1],N=n[f][...,::-1][...,:3]*V(2,2,1)-V(1,1,0),A=n[f][...,0],w=a[f][...,3])
    with Pool(4) as p:
        for i,C,N,A,w in p.imap_unordered(kachel,[i for i in was if i in KACHEL],chunksize=1):np.savez('zweig/%d.npz'%i,C=C.astype(np.float32),N=N.astype(np.float32),A=A.astype(np.float32),w=w.astype(np.float32))
    B=[(i,*(lambda z:(z['C'],z['N'],z['A'],z['w']))(np.load('zweig/%d.npz'%i))) for i in range(16)];ablegen(B,'roh_tex/zweig');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,1024),interpolation=cv2.INTER_AREA))
    g=[(C*(.4+.6*A[...,None])*w[...,None]+(1-w[...,None])*np.array([.55,.62,.75])) for _,C,N,A,w in B];cv2.imwrite('zweig_probe.jpg',(np.vstack([np.hstack(g[i:i+4]) for i in (0,4,8,12)])[...,::-1].clip(0,1)*255).astype(np.uint8),[1,88])
