# Schnee, Eis und Salz: Decken auf Daechern, Kappen, Wehen am Haus, Haufen, Eiszapfen, Wuerfelkristalle
from netz import *
UP=np.array((0.,1.,0.));FROST,SALZ,IONE=3,8,14              # Sonderwerte fuer src/stadt.js: Eis, durchscheinendes Salz, Kugeln der Ionen
KANTE=((.004,-.10),(.080,.24),(.078,.56),(.005,.86),(-.13,1.),(-.33,1.03))   # Rand einer Schneedecke: wie weit ausserhalb der Dachkante, Anteil der Dicke
ROSA,HELLROSA,KLAR,ROTB=(1.28,.66,.62),(1.34,.96,.90),(1.30,1.30,1.32),(.92,.42,.34)   # Farben von Steinsalz
ZAPFEN=[];BODEN=[None]                                       # Traufen, an denen Eiszapfen haengen (Anfang, Ende, laengster, Dichte); BODEN[0](x,z) = Hoehe des Bodens
def gitterhaut(M,G,layer='schnee',tint=(1,1,1),extra=0):     # glatte Flaeche aus einem Punktgitter, Aussenseite zeigt nach oben
    G=np.asarray(G,float);a,b=G.shape[:2];q=np.arange(a*b).reshape(a,b);A,B,C,D=q[:-1,:-1],q[1:,:-1],q[:-1,1:],q[1:,1:];P=G.reshape(-1,3);y=P[:,1];w=y[A]+y[D]>y[B]+y[C]+1e-9      # Diagonale dort, wo sie hoeher liegt: Grate bleiben glatt
    I=np.stack([np.where(w,x,z) for x,z in ((A,A),(B,B),(D,C),(A,C),(D,B),(C,D))],-1).reshape(-1,3);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    if fn[:,1].sum()<0:I=I[:,::-1];fn=-fn
    ok=np.linalg.norm(fn,axis=1)>1e-9;I,fn=I[ok],fn[ok];n=np.zeros_like(P);[np.add.at(n,I[:,k],fn) for k in range(3)];l=np.linalg.norm(n,axis=1,keepdims=True);n=np.where(l>1e-9,n/np.maximum(l,1e-9),UP);M.add(P,n,P[:,[0,2]]+P[:,1:2]*.31,I,layer,tint,extra)
def linie(v0,v1,ras,mitte=None,k0=1,k1=1,s=1.):              # Stuetzstellen quer ueber eine Decke mit runden Raendern; k0/k1 = 0: hier schliesst sie glatt an
    e=[(v0-x*s,f) for x,f in KANTE] if k0 else [(v0,1.03)];z=[(v1+x*s,f) for x,f in KANTE[::-1]] if k1 else [(v1,1.03)];a,b=e[-1][0],z[0][0];m=[]
    for p,q,ende in (((a,mitte-.26,1),(mitte,mitte,1),(mitte+.26,b,0)) if mitte is not None else ((a,b,0),)):
        n=max(1,round((q-p)/ras));m+=[(p+(q-p)*i/n,1.03) for i in range(1 if p!=mitte and (p==a) else 0,n+(1 if ende else 0))] if q>p+1e-6 else [(p,1.03)]
    return e+m+z
def wellen(r,k=4):                                           # weiche Zufallswellen als Funktion von zwei Laengen
    w=[(r.uniform(.5,1.9),r.uniform(.5,1.9),r.uniform(0,6.28)) for _ in range(k)];return lambda s,t:sum(math.sin(a*s+b*t*(-1)**i+c) for i,(a,b,c) in enumerate(w))/k
def schneesattel(M,o,a,c,L,Q,gi,ue=.55,og=(.45,.45),walm=(0,0),dick=.12,d=.34,ras=1.2,weich=4.5,maske=None,eis=1.):   # Decke ueber einem Satteldach (wie satteldach in haeuser.py)
    o,a,c=(np.asarray(q,float) for q in (o,a,c));sl=math.hypot(Q/2,gi);co,ta=Q/2/sl,gi/(Q/2);ov=ue*co+dick*gi/sl;h0=dick/co;og=tuple(ov if w>=1 else g for w,g in zip(walm,og));w1,w2=wellen(M.rng),wellen(M.rng)
    def H(s,t):
        x=[t*ta,(Q-t)*ta]+([gi*(1-walm[0])+s*ta] if walm[0] else [])+([gi*(1-walm[1])+(L-s)*ta] if walm[1] else []);m=min(x);return m-math.log(sum(math.exp(-weich*(q-m)) for q in x))/weich
    S,T=linie(-og[0],L+og[1],ras),linie(-ov,Q+ov,ras,Q/2);G=[]
    for i,(s,fs) in enumerate(S):
        R=[]
        for j,(t,ft) in enumerate(T):
            f=min(fs,ft);k=max(0,min(1,f*4));r1=.034*k*w2(s*2,3.) if ft<.9 else 0;r2=.034*k*w2(7.,t*2) if fs<.9 else 0;R.append(o+a*(s+(r2 if s>L/2 else -r2))+c*(t+(r1 if t>Q/2 else -r1))+UP*(H(min(max(s,-og[0]),L+og[1]),t)+h0+d*(f*(1+.13*w1(s,t)) if f>0 else f)*(1 if maske is None else maske(s,t))))
        G.append(R)
    gitterhaut(M,G)
    for k,e in ((0,o-c*ov),(1,o+c*(Q+ov))):
        y=-ov*ta+h0-.05;eis and ZAPFEN.append((e-a*og[0]+UP*y,e+a*(L+og[1])+UP*y,.62*eis,1.))
    for w,s in zip(walm,(-og[0],L+og[1])):
        if w>=1 and eis:ZAPFEN.append((o+a*s-c*ov+UP*(-ov*ta+h0-.05),o+a*s+c*(Q+ov)+UP*(-ov*ta+h0-.05),.62*eis,1.))
def schneeplatte(M,o,a,b,L,T,d=.22,kanten=(1,1,1,1),ras=1.2,s=1.):   # Decke auf einer schraegen oder ebenen Platte: o = Ecke der Oberseite, a, b = Richtungen; kanten = (o..., L-Ende, a-Seite, T-Ende): 0 = schliesst an eine Wand an
    o,a,b=np.asarray(o,float),ein(np.asarray(a,float)),ein(np.asarray(b,float));w=wellen(M.rng);gitterhaut(M,[[o+a*u+b*v+UP*(d*min(fu,fv)*(1+.12*w(u,v))) for v,fv in linie(0,T,ras,None,kanten[2],kanten[3],s)] for u,fu in linie(0,L,ras,None,kanten[0],kanten[1],s)])
def kissen(M,f,u0,u1,w0,w1,v,h):                              # kleine Schneekappe auf einer Kante oder Kiste
    x=lambda a,b:[(a-.008,0.),(a-min(.05,(b-a)*.12),.45),(a+(b-a)*.16,.92),((a+b)/2,1.),(b-(b-a)*.16,.92),(b+min(.05,(b-a)*.12),.45),(b+.008,0.)];r=1+.25*(M.rng.random()-.5);gitterhaut(M,[[f.p(u,v-.01+h*r*min(a,b),w) for w,b in x(w0,w1)] for u,a in x(u0,u1)])
def leiste(M,a,b,br,h,quer=None,seg=.55):                      # schmaler Schneestreifen auf Gelaender, Fensterbank, Balken (a, b = Mitte der Oberkante)
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/max(L,1e-9);q=ein(np.cross(d,UP)) if quer is None else ein(np.asarray(quer,float));n=max(2,round(L/seg));r=M.rng;G=[]
    for i in range(n+1):
        k=(.55 if i in (0,n) else 1)*r.uniform(.72,1.25);p=a+d*(L*i/n+(.012 if i==n else -.012 if i==0 else 0));G.append([p+q*br*x*(.5 if abs(x)>.9 else .5)+UP*h*(y*k-.08) for x,y in ((-1.0,0.),(-1.06,.42),(-.55,.95),(.0,1.08),(.55,.95),(1.06,.42),(1.0,0.))])
    e0,e1=[p*.5+(a+UP*h*.1)*.5-d*.012 for p in G[0]],[p*.5+(b+UP*h*.1)*.5+d*.012 for p in G[-1]];gitterhaut(M,[e0,*G,e1])
def schneefeld(M,p,h=.16,rand=.55,ras=1.1):                     # liegen gebliebener Schnee mit rundem Rand auf geraeumtem Pflaster; p = Umriss (x,z)
    import shapely;from scipy.spatial import Delaunay
    p=p.buffer(0).simplify(.03);w=wellen(M.rng);Q=[]
    for d in (0.,.03,.09,.19,.33,.55,.9):
        q=p.buffer(-d)
        for g in (q.geoms if hasattr(q,'geoms') else [q]):
            if g.is_empty:continue
            for r in (g.exterior,*g.interiors):n=max(6,round(r.length/(.24+d*.5)));Q+=[r.interpolate(i/n,True).coords[0] for i in range(n)]
    x0,z0,x1,z1=p.bounds;Q+=[(x+.5*ras*(j%2),z) for j,z in enumerate(np.arange(z0,z1,ras*.87)) for x in np.arange(x0,x1,ras)];Q=np.array(Q);d=np.where(shapely.contains_xy(p.buffer(1e-4),Q[:,0],Q[:,1]),shapely.distance(shapely.points(Q),p.boundary),-1);k=(d>=-.5)&((d<1e-3)|(d>.02));Q,d=Q[k],np.maximum(d[k],0);I=Delaunay(Q).simplices;c=Q[I].mean(1);I=I[shapely.contains_xy(p,c[:,0],c[:,1])]
    k=np.minimum(1,d/rand);H=h*np.sqrt(np.maximum(0,1-(1-k)**2))*np.array([1+.22*w(x*.8,z*.8) for x,z in Q])-.02*(d<1e-3);P=np.array([v3(x,BODEN[0](x,z)+a,z) for (x,z),a in zip(Q,H)]);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);u=fn[:,1]<0;I[u]=I[u][:,::-1];fn[u]*=-1;ok=np.linalg.norm(fn,axis=1)>1e-7;I,fn=I[ok],fn[ok];n=np.zeros_like(P);[np.add.at(n,I[:,j],fn) for j in range(3)];n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);M.add(P,n,P[:,[0,2]],I.reshape(-1),'schnee')
def dom(M,c,r,h,n=10):M.dreh(c,[(r*.99,-.015),(r*1.07,h*.25),(r*1.0,h*.60),(r*.66,h*.93),(0,h)],n,'schnee')      # runde Kappe
def wehe(M,f,u0,u1,br=1.,h=.5,tief=0.):                       # angewehter Schnee an einer Wand (Rahmen f, Wand bei w=tief)
    L=u1-u0;n=max(3,round(L/1.1));w1,w2=wellen(M.rng),wellen(M.rng);G=[]
    for i in range(n+1):
        t=i/n;k=min(1,4*t,4*(1-t))**.6;b_,h_=br*(1+.35*w1(t*L,1.))*(.35+.65*k),h*(1+.35*w2(t*L,2.))*k;R=[]
        for q,e in ((0,1.),(.20,.88),(.45,.52),(.72,.18),(1.,-.05)):p=f.p(u0+L*t,0,tief+b_*q);R.append(v3(p[0],BODEN[0](p[0],p[2])+(h_*e if e>0 else -.05),p[2]))
        G.append(R)
    gitterhaut(M,G)
def schneehaufen(M,x,z,r,h,g=0.,lang=1.,n=18):                # weicher Haufen, folgt dem Boden
    w=wellen(M.rng);c,s=math.cos(g),math.sin(g);G=[]
    for t in (0.,.22,.45,.68,.86,1.):
        R=[]
        for i in range(n+1):a=2*math.pi*(i%n)/n;q=r*t*(1+.14*w(math.cos(a)*2,math.sin(a)*2));X,Z=q*math.cos(a)*lang,q*math.sin(a);u,v=x+X*c-Z*s,z+X*s+Z*c;R.append(v3(u,BODEN[0](u,v)+h*(1-t*t)**1.6*(1+.10*w(X*3,Z*3))-(.06 if t==1 else 0),v))
        G.append(R)
    gitterhaut(M,G)
def zapfen(M,P):                                              # viele Eiszapfen auf einmal: P = [(Ort, Laenge, Halbmesser)]
    if not P:return
    r=M.rng;t=np.arange(4)*math.pi/2+.4;ri=[(0,1.),(.42,.55)];V=[];N=[];I=[];T_=[];o=0
    for p,l,q in P:
        x,z=r.normal(0,.02,2);k=r.uniform(.92,1.06)
        for y,e in ri:[(V.append((p[0]+math.cos(a)*q*e+x*y*l,p[1]-y*l,p[2]+math.sin(a)*q*e+z*y*l)),N.append((math.cos(a),-.12,math.sin(a))),T_.append((.86*k,.98*k,1.10*k))) for a in t]
        V.append((p[0]+x*l,p[1]-l,p[2]+z*l));N.append((0,-1,0));T_.append((1.1,1.16,1.2))
        for i in range(4):a,b=o+i,o+(i+1)%4;I+=[(a,b,a+4),(b,b+4,a+4),(a+4,b+4,o+8)]
        o+=9
    N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True);V=np.array(V);M.add(V,N,np.c_[V[:,0]+V[:,2],V[:,1]],np.array(I),'eis',np.array(T_),FROST)
def traufzapfen(M,a,b,lang=.6,dicht=1.):                      # Reihe von Eiszapfen von a nach b, in Gruppen
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);r=M.rng;n=int(L*4.6*dicht);ph=r.uniform(0,6.28,3);P=[]
    for i in range(n):
        t=(i+r.uniform(.1,.9))/n;s=t*L;g=max(0,.45+.40*math.sin(s*1.3+ph[0])+.28*math.sin(s*3.1+ph[1]))
        if r.random()>.35+g*.7:continue
        l=lang*(.14+1.05*g*r.random()**1.3);P.append((a+(b-a)*t+UP*.03,l,.014+.044*l**.75))
    zapfen(M,P)
# ---------- Steinsalz ----------
def salzwuerfel(M,f,x,y,z,ton=ROSA,fase=.05,extra=SALZ,layer='salzfels'):   # Kristall mit gebrochenen Kanten; f = Rahmen in der Mitte, x y z = halbe Kanten; zur Flaechenmitte hin dunkler, das wirkt durchscheinend
    t=np.array(ton,float);c=min(x,y,z)*fase;r=M.rng
    if fase<=0:                                                # kleine Kristalle: sechs glatte Flaechen genuegen
        for n,(e,g),(p,q,d) in ((f.w,(f.u,f.v),(x,y,z)),(-f.w,(-f.u,f.v),(x,y,z)),(f.u,(-f.w,f.v),(z,y,x)),(-f.u,(f.w,f.v),(z,y,x)),(f.v,(f.u,-f.w),(x,z,y)),(-f.v,(f.u,f.w),(x,z,y))):
            o=f.o+n*d;k=r.uniform(.84,1.10);M.add([o-e*p-g*q,o+e*p-g*q,o+e*p+g*q,o-e*p+g*q],n,[(0,0),(2*p,0),(2*p,-2*q),(0,-2*q)],[(0,1,2),(0,2,3)],layer,np.array([t*k*.86,t*k,t*k*1.16,t*k]),extra)
        return
    for n,(e,g,h),(a,b,d) in ((f.w,(f.u,f.v,f.w),(x,y,z)),(-f.w,(-f.u,f.v,-f.w),(x,y,z)),(f.u,(-f.w,f.v,f.u),(z,y,x)),(-f.u,(f.w,f.v,-f.u),(z,y,x)),(f.v,(f.u,-f.w,f.v),(x,z,y)),(-f.v,(f.u,f.w,-f.v),(x,z,y))):
        o=f.o+h*d;A,B_=a-c,b-c;P=[o]+[o+e*A*i+g*B_*j for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))];k=r.uniform(.86,1.04);u=r.random(2)*3;M.add(P,n,[u]+[u+np.array((A*i,-B_*j)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2),(0,2,3),(0,3,4),(0,4,1)],layer,np.array([t*k*.80]+[t*k*r.uniform(.98,1.16) for _ in range(4)]),extra)
    for (e,a),(g,b),(h,d) in (((f.u,x),(f.v,y),(f.w,z)),((f.u,x),(f.w,z),(f.v,y)),((f.v,y),(f.w,z),(f.u,x))):      # zwoelf gebrochene Kanten, heller: dort sammelt sich das Licht
        for i in (-1,1):
            for j in (-1,1):
                m=ein(e*i+g*j);p,q=f.o+e*i*a+g*j*(b-c),f.o+e*i*(a-c)+g*j*b;P=[p-h*(d-c),p+h*(d-c),q+h*(d-c),q-h*(d-c)];M.add(P if np.cross(P[1]-P[0],P[3]-P[0])@m>0 else P[::-1],m,[(0,0),(2*d,0),(2*d,c),(0,c)],[(0,1,2),(0,2,3)],layer,t*1.55,extra)
    for i in (-1,1):
        for j in (-1,1):
            for k in (-1,1):
                p=f.o+f.u*i*(x-c)+f.v*j*(y-c)+f.w*k*(z-c);q=[p+f.u*i*c,p+f.v*j*c,p+f.w*k*c];m=ein(f.u*i+f.v*j+f.w*k);q=q if np.cross(q[1]-q[0],q[2]-q[0])@m>0 else q[::-1];M.add(q,m,[(0,0),(c,0),(0,c)],[0,1,2],layer,t*1.6,extra)
def zufallsrahmen(r,p,n=UP,kipp=.35):                          # Rahmen am Ort p, v ungefaehr entlang n
    n=ein(np.asarray(n,float)+r.normal(0,kipp,3));h=v3(1,0,0) if abs(n[0])<.8 else v3(0,0,1);x=ein(np.cross(n,h));y=np.cross(x,n);a=r.uniform(0,6.28);u=x*math.cos(a)+y*math.sin(a);return F(np.asarray(p,float),u,n)
def kristallgruppe(M,p,n=UP,s=.5,k=5,ton=ROSA,kipp=.35,fase=.05,flach=1.,extra=SALZ):   # verwachsene Wuerfel, der groesste in der Mitte
    r=M.rng;p=np.asarray(p,float);n=ein(np.asarray(n,float));h=v3(1,0,0) if abs(n[0])<.8 else v3(0,0,1);x=ein(np.cross(n,h));y=np.cross(x,n)
    for i in range(k):
        g=s*(1 if i==0 else r.uniform(.28,.72));a=r.uniform(0,6.28);d=0 if i==0 else s*r.uniform(.7,1.35);t=np.array(ton)*r.uniform(.86,1.12)*(1+r.normal(0,.05,3));f=zufallsrahmen(r,p+(x*math.cos(a)+y*math.sin(a))*d+n*g*.42*flach,n,kipp);salzwuerfel(M,f,g*r.uniform(.42,.58),g*r.uniform(.42,.62),g*r.uniform(.42,.58),t,fase,extra)
