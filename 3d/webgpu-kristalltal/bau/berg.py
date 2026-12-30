# Im Salzberg: Portale, zwei Stollen, Bergwerk, Salzkaverne, Bergmannsrutsche, Grubenbahn, Verladung, Aussichtskanzel
from saline import *
from plan import *
PINK=np.array((1.22,.80,.74));WEISSS=np.array((1.18,1.12,1.12));FE=np.array((.92,.78,.74))
def fuehre(L,z):                                               # Punkt und Richtung auf einer Stollenlinie (x,z,y) bei der Hoehe z (Nord-Sued)
    for a,b in zip(L,L[1:]):
        if b[1]<=z<=a[1]:t=(a[1]-z)/max(1e-9,a[1]-b[1]);return v3(a[0]+(b[0]-a[0])*t,a[2]+(b[2]-a[2])*t,z),ein(v3(b[0]-a[0],0,b[1]-a[1]))
    a,b=(L[0],L[1]) if z>L[0][1] else (L[-2],L[-1]);d=ein(v3(b[0]-a[0],0,b[1]-a[1]));e=L[0] if z>L[0][1] else L[-1];return v3(e[0]+d[0]*(z-e[1])/d[2],e[2],z),d
def mundloch(M,c,d,b0,b1,ho,tief,text,r=2.,hw=1.7,layer='bruch',lang=4.2):   # gemauertes Portal mit Bogensteinen, Schild, Laternen und Schnee auf dem Gesims
    f=F(c,np.cross(UP,ein(d)),UP);n=16;ln=[(-r,-.05),(-r,hw)]+[(-r*math.cos(t),hw+r*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]+[(r,hw),(r,-.05)];loch=Polygon(ln);W=Polygon([(-b0,-.8),(b1,-.8),(b1,ho-.6),(2.4,ho-.6),(2.4,ho+.25),(-2.4,ho+.25),(-2.4,ho-.6),(-b0,ho-.6)]);M.flaeche(f,W.difference(loch),layer,(1.02,.98,.96),raster=1.1);M.leibung(f,W,0,-tief,layer,(.92,.88,.86),aussen=True,teil=1.4)
    for a,b,y in ((-b0-.12,-2.44,ho-.6),(2.44,b1+.12,ho-.6),(-2.58,2.58,ho+.25)):M.kasten(f,a,b,y,y+.24,-tief,.14,'quader',STEIN*.95,fase=.03,ohne='w',teil=1.6);schneeplatte(M,f.p(a-.02,y+.24,.17),f.u,-f.w,b-a+.04,min(tief,1.5),.30,(1,1,1,0),.7,.9);ZAPFEN.append((f.p(a,y+.01,.15),f.p(b,y+.01,.15),.75,1.1))
    [M.kasten(f,s*(b_-.34)-.36,s*(b_-.34)+.36,-.8,ho-.61,-.3,.10,'quader',STEIN*.88,fase=.05,ohne='wv',teil=.75) for s,b_ in ((-1,b0),(1,b1))]
    for i in range(13):
        a,b=math.pi*i/13+.014,math.pi*(i+1)/13-.014;R0,R1=r-.01,r+(.60 if i==6 else .44);v=.13 if i==6 else .08;P=lambda R,t,w:f.p(-R*math.cos(t),hw+R*math.sin(t),w);M.quad(P(R0,a,v),P(R0,b,v),P(R1,b,v),P(R1,a,v),'quader',STEIN*M.rng.uniform(.84,1.06));M.quad(P(R1,a,v),P(R1,b,v),P(R1,b,0),P(R1,a,0),'quader',STEIN*.8);M.quad(P(R0,b,v),P(R0,a,v),P(R0,a,-.35),P(R0,b,-.35),'quader',STEIN*.8);[M.quad(*(q if s>0 else q[::-1]),'quader',STEIN*.7) for t,s in ((a,1),(b,-1)) for q in [[P(R0,t,0),P(R0,t,v),P(R1,t,v),P(R1,t,0)]]]
    [M.kasten(f,s*(r+.23)-.24,s*(r+.23)+.24,hw*i/3+.01,hw*(i+1)/3-.01,-.32,.08,'quader',STEIN*M.rng.uniform(.84,1.06),fase=.025) for s in (-1,1) for i in range(3)]
    holzschild(M,f.ab(0,0,.03),text,0,ho-.23,lang,.62,.54);schlaegel(M,f.ab(0,0,.04),0,ho+.92);return f
def schlaegel(M,f,u,v,s=.62):                                  # Schlaegel und Eisen, das Zeichen der Bergleute, auf runder Tafel
    M.dreh(f.p(u,v,-.06),[(s*.78,0),(s*.78,.07),(s*.70,.10),(0,.10)],26,'kupfer',(1.0,.66,.44),achse=f.w,extra=BLANK);M.balken(f.p(u,v-s*.8,-.04),f.p(u,v-s*1.7,-.04),.16,.12,tint=HO)
    for e in (-1,1):
        a,b=f.p(u-e*s*.42,v-s*.44,.05+.025*(e>0)),f.p(u+e*s*.34,v+s*.34,.05+.025*(e>0));M.balken(a,b,.065,.05,hoch=f.w,layer='planken',tint=(.55,.38,.26));d=ein(b-a);q=np.cross(f.w,d);M.balken(b-q*s*.26,b+q*s*.26,.13,.08,hoch=f.w,layer='eisen',tint=(.18,.18,.19))
def tuerstock(M,c,d,b=1.86,h=2.95,ton=(.80,.68,.58)):          # zwei schraege Stempel, Kappe, Keile
    s=ein(np.cross(d,UP));q=M.rng;ho=lambda:np.array(ton)*q.uniform(.85,1.12);[M.rohr([c+s*e*(b+.05)-UP*.05,c+s*e*(b-.22)+UP*h],.115,'balken',ho(),n=8) for e in (-1,1)];M.rohr([c-s*b+UP*(h+.11),c+s*b+UP*(h+.11)],.125,'balken',ho(),n=8);[M.kasten(F(c+s*e*(b-.20)+UP*(h-.07),s*e,UP),-.13,.13,-.14,.03,-.12,.12,'balken',(.6,.5,.44)) for e in (-1,1)]
def stollen(M,S,z0,z1,boden,text,r=2.,hw=1.7,seed=5,bohlen=False,schild_lang=4.6):   # Gang vom Portal in die Halle; liefert Lampenpunkte
    L=stollenlinie(S);M.trocken=1.;aus=[];st=lambda a,b,s:[fuehre(L,z) for z in np.linspace(a,b,max(2,int(round(abs(b-a)/s))+1))];zm=z0-4.6
    gewoelbe(M,st(z0+.02,zm-.55,.7),r,hw,'bruch',(.95,.88,.85),n=12);gewoelbe(M,st(zm,z1-.05,.62),r+.12,hw,'salzfels',FE*1.08,.17,seed,n=12)
    c,d=fuehre(L,zm);f=F(c,np.cross(UP,d),UP);P=lambda q,t:(-q*math.cos(t),hw+q*math.sin(t));M.flaeche(f,Polygon([(-r-.5,-.05)]+[P(r+.5,t) for t in np.linspace(0,math.pi,16)]+[(r+.5,-.05),(r+.01,-.05)]+[P(r+.01,t) for t in np.linspace(math.pi,0,16)]+[(-r-.01,-.05)]).buffer(0),'quader',STEIN*.7,raster=1.2,w=.03)
    B=st(z0+.25,z1-.3,.8);haut(M,[[c+ein(np.cross(d,UP))*x+UP*y for x,y in ((-r-.1,.042),(-1.2,.016),(0,.012),(1.2,.016),(r+.1,.042))] for c,d in B],'salzfels',FE*.80,mitte=B[0][0]-UP*50);q=np.random.default_rng(seed)
    for c,d in B[1:-1]:
        s=ein(np.cross(d,UP))
        for k in range(5):x=q.choice([-1,1])*q.uniform(1.45,1.95);w=q.uniform(.04,.13);salzwuerfel(M,zufallsrahmen(q,c+s*x+d*q.uniform(-.4,.4)+UP*w*.4,UP,.8),w,w*.8,w,np.array((ROSA,HELLROSA,KLAR)[k%3])*q.uniform(.8,1.05),.0 if w<.08 else .008)
    zs=np.arange(zm-1.3,z1+1.2,-2.05)
    for i,z in enumerate(zs):
        c,d=fuehre(L,z);tuerstock(M,c,d);s=ein(np.cross(d,UP))
        if i<len(zs)-1:
            c2,_=fuehre(L,zs[i+1])
            for k in range(6):
                x=-1.45+k*.58
                if (i+k)%4!=3:M.balken(c+s*x+UP*(3.22+.02*(k%2)),c2+s*x+UP*(3.22+.02*(k%2)),.32,.035,layer='planken',tint=np.array((.74,.62,.52))*q.uniform(.78,1.15),fase=0)
        if i%2==0:aus.append(grubenlampe(M,c+s*.0+UP*(2.95),True))
    aus.append(grubenlampe(M,fuehre(L,(z0+zm)/2)[0]+UP*3.62))
    if bohlen:                                                  # Bohlenweg
        C=st(z0-.3,z1-.6,.27)
        for c,d in C:s=ein(np.cross(d,UP));M.balken(c-s*.78+UP*.045,c+s*.78+UP*.045,.24,.05,layer='planken_grau',tint=np.array((1.0,.86,.74))*q.uniform(.82,1.12),fase=0,ohne='v')
    for k in range(9 if not bohlen else 12):                    # Kristallnester in den Waenden
        z=q.uniform(z1+1,zm-1);c,d=fuehre(L,z);s=ein(np.cross(d,UP))*q.choice([-1,1]);v=q.uniform(.2,2.0);kristallgruppe(M,c+s*(r+.10)+UP*v,ein(-s+UP*.25),q.uniform(.16,.34),5,(ROSA,HELLROSA,KLAR)[k%3],.6,.012)
    M.trocken=0.;f=mundloch(M,fuehre(L,z0)[0],v3(0,0,1),3.55,3.55,5.15,4.4,text,r,hw,lang=schild_lang);return aus,f
KANTEN={}                                                      # Rand der Oeffnungen in den Hallenwaenden: (Halle, Oeffnung) -> [(Punkt, Punkt)], schliesst rahmen_oeffnung
def halle(M,k,S,boden,innen,loecher,seed,n=84,m=10,tief=1.7):  # Waende und Kuppel aus Steinsalz mit grossen Facetten; loecher = [(Mitte, Halbmesser)] bleiben offen
    q=np.random.default_rng(seed);W=np.linspace(0,2*math.pi,n,endpoint=False);R=hallenrand(k,W);X,Z,A,B_,y0,h=S['x'],S['z'],S['a'],S['b'],S['y'],S['h'];g=q.random((m//2+2,n//4));g=np.concatenate([g,g[:,:1]],1);D=cv2.resize(g.astype(np.float32),(n+1,m+1),interpolation=cv2.INTER_LINEAR)[:,:n];g2=q.random((m+1,n)).astype(np.float32);P=np.zeros((m+1,n,3))
    for j in range(m+1):
        t=j/m;rr,y=(1.,h*.42*(t/.36)) if t<.36 else (max(.0,math.cos((t-.36)/.64*math.pi/2))**.80,h*(.42+.58*math.sin((t-.36)/.64*math.pi/2)))
        for i in range(n):
            a=W[i];p=v3(X+A*R[i]*math.cos(a)*rr,y0-.25*(j==0)+y,Z+B_*R[i]*math.sin(a)*rr);no=ein(v3(math.cos(a)/A,0,math.sin(a)/B_)*(1.02-t)+UP*t*.12);fr=min([1.]+[min(1.,max(0.,(math.dist((p[0],p[1]*.7,p[2]),(c[0],c[1]*.7,c[2]))-r_-.4)/2.2)) for c,r_ in loecher]);P[j,i]=p+no*fr*(tief*D[j,i]+.38*g2[j,i])*(1. if j<m else 0)
    c0=v3(X,y0+h*.35,Z);offen={};fest=[]
    for j in range(m):
        for i in range(n):
            i1=(i+1)%n;q_=[P[j,i],P[j,i1],P[j+1,i1],P[j+1,i]]
            for tri in ((0,1,2),(0,2,3)) if (i+j)%2 else ((0,1,3),(1,2,3)):
                T=[q_[e] for e in tri];ce=sum(T)/3;zu=next((e for e,(c,r_) in enumerate(loecher) if math.dist(ce,c)<r_),None)
                if zu is not None:
                    for a_,b_ in ((0,1),(1,2),(2,0)):offen[frozenset((tuple(T[a_]),tuple(T[b_])))]=zu
                    continue
                nn=np.cross(T[1]-T[0],T[2]-T[0]);l=np.linalg.norm(nn)
                if l<1e-6:continue
                nn/=l;o=[0,1,2]
                if nn@(c0-ce)<0:nn=-nn;o=[0,2,1]
                fest.extend((T[o[e]],T[o[(e+1)%3]]) for e in range(3));ax=int(np.argmax(np.abs(nn)*(1,.8,1)));vv=[(p_[2],-p_[1]) if ax==0 else (p_[0],p_[2]) if ax==1 else (p_[0],-p_[1]) for p_ in T];M.add([T[e] for e in o],nn,[vv[e] for e in o],[0,1,2],'salzfels',np.array((1.06,.98,.96))*q.uniform(.84,1.12))
    for e in range(len(loecher)):KANTEN[k,e]=[]
    for a_,b_ in fest:
        e=offen.get(frozenset((tuple(a_),tuple(b_))))
        if e is not None:KANTEN[k,e].append((a_,b_))
    # Boden aus der Gelaendehoehe
    def fl(x,z):
        for s in (1.,.97,.94,.9,.85):
            u,v=X+(x-X)*s,Z+(z-Z)*s;a,b=int((v+128)*4),int((u+128)*4)
            if innen[min(a,1024),min(b,1024)]:return boden(u,v)
        return y0
    st=.62;xs=np.arange(X-A*1.2,X+A*1.2,st);zs=np.arange(Z-B_*1.2,Z+B_*1.2,st);ok=lambda x,z:math.hypot((x-X)/A,(z-Z)/B_)<1.20*hallenrand(k,math.atan2((z-Z)/B_,(x-X)/A));id_={};V=[];I=[]
    def v_(i,j):
        if (i,j) not in id_:x,z=xs[i],zs[j];id_[i,j]=len(V);V.append((x,fl(x,z),z))
        return id_[i,j]
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            if ok(xs[i]+st/2,zs[j]+st/2):a,b,c,d=v_(i,j),v_(i,j+1),v_(i+1,j+1),v_(i+1,j);I+=[a,b,c,a,c,d]
    V=np.array(V);t=np.array(I).reshape(-1,3);fn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);nn=np.zeros_like(V);[np.add.at(nn,t[:,e],fn) for e in range(3)];nn/=np.linalg.norm(nn,axis=1,keepdims=True);M.add(V,nn,V[:,[0,2]],I,'salzfels',FE*np.random.default_rng(seed).uniform(.80,.94,(len(V),1)));return fl,P
def an_wand(P,q,j0,j1):                                         # zufaelliger Punkt auf der fertigen Wand (Reihen j0..j1) und die Richtung in die Halle
    j,i=int(q.integers(j0,min(j1,len(P)-1))),int(q.integers(P.shape[1]));k=(i+1)%P.shape[1];s,t=q.random(2);p=(P[j,i]*(1-s)+P[j,k]*s)*(1-t)+(P[j+1,i]*(1-s)+P[j+1,k]*s)*t;return p
def rahmen_oeffnung(M,c,d,b,h,br=.75,hw=None,rand=()):                 # Bretterwand mit Tuerstock um eine Oeffnung, damit der Uebergang Stollen -> Halle sauber ist
    f=F(c,np.cross(UP,ein(d)),UP);hw=hw if hw is not None else h-b;loch=Polygon([(-b,-.05),(-b,hw)]+[(-b*math.cos(t),hw+(h-hw)*math.sin(t)) for t in np.linspace(0,math.pi,12)[1:-1]]+[(b,hw),(b,-.05)]);W=Box(-b-br,-.1,b+br,h+br*.75);[M.flaeche(f,W.difference(loch),'planken',(.72,.58,.47),raster=1.2,w=w,rueck=ru) for w,ru in ((.06,False),(-.06,True))];M.leibung(f,loch,.06,-.10,'planken',(.62,.50,.41));M.leibung(f,W,.06,-.30,'planken',(.62,.50,.41),aussen=True)
    [M.balken(f.p(s*(b+.13),-.05,.12),f.p(s*(b+.13),h+.1,.12),.24,.22,tint=(.80,.66,.55)) for s in (-1,1)];M.balken(f.p(-b-.5,h+.18,.14),f.p(b+.5,h+.18,.14),.26,.26,tint=(.80,.66,.55));[M.balken(f.p(s*(b+.10),h-.75,.12),f.p(s*(b-.55),h+.06,.12),.13,.13,hoch=f.w,tint=(.72,.6,.5)) for s in (-1,1)]
    U,V=b+br-.14,h+br*.75-.14;lok=lambda p:(float((p-c)@f.u),float((p-c)@UP))                # rand: Bruchkante der Hallenwand. Von dort reicht Fels bis hinter die Bretterwand
    def hin(p):
        u,v=lok(p);u=u or 1e-3
        if v<.4:return f.p(math.copysign(U,u),v,-.14)
        t=min(U/abs(u),(V-h*.5)/(v-h*.5) if v>h*.5 else 9);return f.p(u*t,h*.5+(v-h*.5)*t,-.14)
    for a_,b_ in rand:
        for i in range(6):
            p,q=a_+(b_-a_)*i/6,a_+(b_-a_)*(i+1)/6;Q=[q,p,hin(p),hin(q)]                 # Drehsinn passend zum Nachbardreieck der Wand
            for T in ((Q[0],Q[1],Q[2]),(Q[0],Q[2],Q[3])):
                m=np.cross(T[1]-T[0],T[2]-T[0]);l=np.linalg.norm(m)
                if l<1e-6:continue
                M.add(T,m/l,[(p_[0]+p_[2],-p_[1]) for p_ in T],[0,1,2],'salzfels',(.98,.90,.88))
    return f
def wandpunkt(k,S,x=None,z=None,nord=False):                   # Punkt auf dem Hallenrand bei gegebenem x (Nord- oder Suedseite) oder z (West- oder Ostseite)
    A=np.linspace(0,2*math.pi,7200);R=hallenrand(k,A);X=S['x']+S['a']*R*np.cos(A);Z=S['z']+S['b']*R*np.sin(A);w=(np.abs(X-x)+1e3*((np.sin(A)<0)!=nord)) if x is not None else (np.abs(Z-z)+1e3*((np.cos(A)<0)!=nord));i=int(np.argmin(w));return X[i],Z[i],A[i]
def lampenpfahl(M,x,y,z,h=2.3):M.balken((x,y-.2,z),(x,y+h,z),.13,.13,tint=(.85,.70,.58));M.balken((x-.05,y+h-.12,z),(x+.42,y+h-.12,z),.09,.09,tint=(.85,.70,.58));M.balken((x,y+h-.55,z),(x+.30,y+h-.15,z),.06,.06,tint=(.75,.62,.5),fase=0);return grubenlampe(M,(x+.36,y+h-.16,z))
def kronleuchter(M,c,kette,r=1.55):                             # Leuchter aus Salzkristallen, wie in alten Bergwerken
    c=np.asarray(c,float);[M.dreh(c+UP*y,[(q-.035,-.03),(q+.035,-.03),(q+.035,.03),(q-.035,.03),(q-.035,-.03)],36,'eisen',(.36,.33,.31),glatt=False) for q,y in ((r,0),(r*.55,.62))];aus=[]
    for i in range(6):a=i*math.pi/3;d=v3(math.cos(a),0,math.sin(a));M.rohr([c+d*r,c+d*r*.55+UP*.62,c+UP*1.5],.016,'eisen',(.36,.33,.31),n=5)
    M.rohr([c+UP*1.5,c+UP*kette],.03,'eisen',(.30,.28,.27),n=6)
    for q,y,n in ((r,0,14),(r*.55,.62,8)):
        for i in range(n):
            a=2*math.pi*i/n;p=c+v3(math.cos(a)*q,y,math.sin(a)*q);M.dreh(p,[(.05,.03),(.055,.06),(.035,.07),(.035,.20),(0,.205)],8,'putz',(1.45,1.35,1.15));M.dreh(p+UP*.20,[(.0,0),(.026,.035),(.018,.075),(0,.13)],7,'putz',(1.3,1.0,.55),extra=LAMPE)
            for l,s in ((.16,.045),(.30,.055),(.46,.040)):b=p-UP*l+v3(math.cos(a),0,math.sin(a))*.01;salzwuerfel(M,F(b,ein(v3(math.cos(a+l*9),.6,math.sin(a+l*9))),ein(v3(-.4,1,.3))),s,s,s,KLAR if i%3 else ROSA,.0)
            M.rohr([p-UP*.03,p-UP*.46],.004,'eisen',EIS,n=3)
    [salzwuerfel(M,F(c+UP*(.62-.30*i),ein(v3(1,.6,0)),ein(v3(-.5,1,.3))),s,s,s,HELLROSA,.01) for i,s in enumerate((.10,.14,.17,.11))];return c+UP*.2
# ---------- Einrichtung der Hallen ----------
def kristallfeld(M,x,z,r,fl,seed,innen,dichte=1.,gross=.34):   # Kristallrasen: hier verstecken sich die Stoffmon (wie hohes Gras in den anderen Staedten)
    q=np.random.default_rng(seed);n=int(math.pi*r*r*.62*dichte)
    for i in range(n):
        a,b=q.uniform(0,6.28),r*math.sqrt(q.random());X,Z=x+math.cos(a)*b,z+math.sin(a)*b*.9
        l=min(math.hypot(X-u,Z-v)/w for u,v,w in LICHTUNG)
        if not innen(X,Z) or l<.42:continue
        s=gross*q.uniform(.35,1.)*(1.15-.55*b/r)*(1 if l>1.15 else .45);t=(ROSA,HELLROSA,KLAR,HELLROSA)[int(q.integers(4))];p=v3(X,fl(X,Z)-.02,Z)
        if s>gross*.78:kristallgruppe(M,p,UP,s*1.35,4,t,.30,.045)
        else:
            for _ in range(int(q.integers(2,5))):w=s*q.uniform(.22,.52);c=p+v3(q.normal(0,s*.55),0,q.normal(0,s*.55));salzwuerfel(M,zufallsrahmen(q,c+UP*w*.45,UP,.38),w,w*q.uniform(.8,1.3),w*q.uniform(.8,1.1),np.array(t)*q.uniform(.85,1.12),0)
def riesenkristall(M,p,s,ton,kipp,seed,k=5,n=UP):              # mannshohe Wuerfel, ineinander verwachsen, mit kleinen Kristallen am Fuss
    q=np.random.default_rng(seed);p=np.asarray(p,float);n=ein(np.asarray(n,float))
    for i in range(k):
        g=s*(1. if i==0 else q.uniform(.30,.66));a=q.uniform(0,6.28);d=0 if i==0 else s*q.uniform(.55,.95);h=v3(math.cos(a)*d,0,math.sin(a)*d);h=h-n*(h@n);f=zufallsrahmen(q,p+h+n*g*(.42+.30*(i==0)),n,kipp);salzwuerfel(M,f,g*.5*q.uniform(.9,1.1),g*.5*q.uniform(.95,1.25),g*.5*q.uniform(.9,1.1),np.array(ton)*q.uniform(.90,1.08),.035)
    for i in range(9):a=q.uniform(0,6.28);d=s*q.uniform(.6,1.25);h=v3(math.cos(a)*d,0,math.sin(a)*d);h=h-n*(h@n);w=s*q.uniform(.04,.11);salzwuerfel(M,zufallsrahmen(q,p+h+n*w*.5,n,.4),w,w,w,np.array(KLAR if i%3 else ton)*q.uniform(.9,1.1),0)
def salztropfen(M,p,l,r,q):                                    # haengender Zapfen aus Salz mit Ringen
    M.dreh(p,[(0,-l),(r*.10,-l*.97),(r*.22,-l*.80),(r*.34,-l*.62),(r*.46,-l*.44),(r*.66,-l*.24),(r*.92,-l*.08),(r*1.25,.05)],7,'salzfels',np.array(KLAR)*q.uniform(.85,1.05),extra=SALZ)
def leiter(M,a,b,br=.46):                                       # Holzleiter von a nach b
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);w=np.cross(d,UP);w=ein(w) if np.linalg.norm(w)>1e-3 else v3(1,0,0);L=np.linalg.norm(b-a);[M.balken(a+w*s*br/2,b+w*s*br/2,.07,.05,hoch=np.cross(w,d),tint=(1.0,.82,.66),fase=0) for s in (-1,1)]
    for i in range(1,int(L/.3)):M.rohr([a+d*i*.3-w*br/2,a+d*i*.3+w*br/2],.02,'planken',(.95,.76,.58),n=5)
def spitzhacke(M,p,d,l=.85):                                    # lehnt oder liegt: p = Stielende, d = Richtung des Stiels
    p=np.asarray(p,float);d=ein(np.asarray(d,float));w=ein(np.cross(d,UP)) if abs(d[1])<.95 else v3(1,0,0);e=p+d*l;M.rohr([p,e+d*.04],.018,'planken',(.95,.70,.46),n=6);n=np.cross(w,d);P=[e+w*(.30*t)-d*(.10*t*t) for t in (-1,-.6,-.2,.2,.6,1)];M.rohr(P,[.004,.016,.024,.024,.016,.004],'eisen',(.42,.41,.42),n=5)
def bohlensteg(M,P,b,y0,ton=(.98,.84,.72),pf=1.9,gel=(1,1),tief=1.4):     # Steg aus Bohlen auf Pfaehlen entlang (x,z), Oberkante y0
    P=[v3(x,y0,z) for x,z in P]
    for k,(a,c) in enumerate(zip(P,P[1:])):
        L=np.linalg.norm(c-a);d=(c-a)/L;s=ein(np.cross(d,UP));n=round(L/.24)
        for i in range(n):q=a+d*(i+.5)*L/n;M.balken(q-s*b-UP*.028,q+s*b-UP*.028,L/n*.93,.05,layer='planken_grau',tint=np.array(ton)*M.rng.uniform(.80,1.14),fase=0)
        for e in (-1,1):M.balken(a+s*e*(b-.18)-UP*.13,c+s*e*(b-.18)-UP*.13,.12,.16,tint=(.8,.66,.55),fase=0)
        m=max(1,round(L/pf))
        for i in range(m+(k==len(P)-2)):
            q=a+(c-a)*i/m
            for e,g in zip((-1,1),gel):M.rohr([q+s*e*(b-.02)-UP*tief,q+s*e*(b-.02)+UP*(1.0 if g else -.05)],.07,'balken',(.85,.70,.58),n=7)
        for e,g in zip((-1,1),gel):
            if g:M.balken(a+s*e*(b-.02)+UP*.98,c+s*e*(b-.02)+UP*.98,.11,.07,tint=(.95,.78,.64));M.balken(a+s*e*(b-.02)+UP*.52,c+s*e*(b-.02)+UP*.52,.05,.07,tint=(.85,.70,.58),fase=0)
def rohrleitung(M,P,r=.085):                                    # gebohrte Holzstaemme mit Eisenringen: so floss frueher die Sole
    P=[np.asarray(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);n=max(1,round(L/2.6));M.rohr([a,b],r,'balken',(1.05,.88,.74),n=9)
        for i in range(n+1):q=a+(b-a)*i/n;d=ein(b-a);M.rohr([q-d*.07,q+d*.07],r*1.22,'eisen',(.36,.33,.31),n=9)
    for p in P[1:-1]:M.dreh(p-UP*r*1.2,[(r*1.2*math.sin(t),r*1.2*(1-math.cos(t))) for t in np.linspace(0,math.pi,7)],9,'eisen',(.36,.33,.31))
def wandlampen(M,k,S,W,fl,ein_=1.5,h=2.2):                      # Pfahllampen am Hallenrand bei den Winkeln W
    aus=[]
    for a in W:R=hallenrand(k,a);x,z=S['x']+(S['a']*R-ein_)*math.cos(a),S['z']+(S['b']*R-ein_)*math.sin(a);aus.append(lampenpfahl(M,x,fl(x,z),z,h))
    return aus
def bergwerk(M,boden,innen):                                    # obere Halle: hier wird rosa Steinsalz gebrochen
    M.trocken=1.;S=BERGWERK;y=S['y'];q=np.random.default_rng(71);sx,sz,_=wandpunkt(0,S,x=8.35);rx,rz,_=wandpunkt(0,S,z=-91.,nord=True);fl,PW=halle(M,0,S,boden,innen,[((8.35,y+1.5,sz),2.75),((rx,y+1.2,-91.),2.2)],31,n=80,m=9,tief=1.5);drin=lambda x,z:innen[int((z+128)*4),int((x+128)*4)] and math.hypot((x-S['x'])/S['a'],(z-S['z'])/S['b'])<.93 and min(math.hypot(x-p_[0],z-p_[1]) for p_ in BAHN)>1.4
    rahmen_oeffnung(M,v3(8.35,y,sz-.35),v3(0,0,-1),2.02,3.68,1.35,hw=1.7,rand=KANTEN[0,0]);g=rahmen_oeffnung(M,v3(rx+.45,y,-91.0),v3(1,0,-.03),1.42,2.85,1.15,hw=1.45,rand=KANTEN[0,1]);holzschild(M,g.ab(0,0,.27),'BERGMANNSRUTSCHE',0,3.30,3.5,.46,.36,BRETT)
    L=wandlampen(M,0,S,(.18,.62,2.0,2.62,3.65,4.25,4.95,5.6),fl);L.append(kronleuchter(M,(3.6,y+4.35,-88.2),4.2))
    # Abbauwand im Osten: abgetreppte Bloecke, Keile, Leiter, Geruest
    for i,(x,z,b,h,t) in enumerate(((27.6,-93.6,1.5,1.7,1.3),(26.2,-96.2,1.3,1.2,1.2),(28.2,-90.6,1.2,2.5,1.4),(27.9,-88.0,1.4,1.5,1.2),(24.0,-98.2,1.3,1.8,1.2),(25.6,-94.9,.7,.7,.6),(27.2,-92.2,.8,3.2,1.0),(21.6,-99.4,1.4,1.1,1.1))):
        f=F(v3(x,fl(x,z)+h/2-.1,z),ein(v3(math.sin(i*1.7)*.35,0,1)),UP);salzwuerfel(M,f,b*.75,h/2,t*.75,np.array((ROSA,HELLROSA)[i%2])*q.uniform(.9,1.08),.03)
        for k in range(4):p=f.p(-b*.5+k*b*.33,h/2,.12);M.rohr([p,p+UP*.10],.022,'eisen',(.45,.42,.4),n=5)             # Keile
    kx,kz=23.2,-96.2;[M.balken((kx+a,y,kz+b),(kx+a,y+2.15,kz+b),.12,.12,tint=(.95,.78,.62),fase=0) for a in (-1.1,1.1) for b in (-.8,.8)];[M.balken((kx-1.35,y+2.10,kz+b),(kx+1.35,y+2.10,kz+b),.14,.10,tint=(.9,.74,.6),fase=0) for b in (-.8,.8)];[M.balken((kx-1.3+k*.29,y+2.18,kz-.95),(kx-1.3+k*.29,y+2.18,kz+.95),.27,.05,layer='planken_grau',tint=np.array((1.,.86,.74))*q.uniform(.82,1.12),fase=0) for k in range(10)];[M.balken((kx+a,y+.2,kz-.8),(kx+a,y+1.9,kz+.8),.08,.06,tint=(.85,.7,.56),fase=0) for a in (-1.1,1.1)];leiter(M,(kx-1.75,y,kz+.35),(kx-1.32,y+2.75,kz+.35))
    spitzhacke(M,(kx+.4,y+2.21,kz+.4),(-.8,.02,-.5));spitzhacke(M,(25.0,y+.02,-89.4),(.55,.72,-.12));spitzhacke(M,(25.35,y+.02,-89.8),(.5,.76,.1));eimer(M,22.0,y,-94.4,40);kiste(M,20.6,y,-97.6,20,1.1,.8,.62,('salzfels',ROSA));kiste(M,19.3,y,-98.4,-12,1.0,.8,.55,('salzfels',HELLROSA));fass(M,18.0,y,-99.0)
    # Brotzeitplatz der Bergleute
    picknicktisch(M,-1.6,y,-97.2,70,(1.05,.86,.68));f=F(v3(-4.0,y,-99.0),ein(v3(1,0,-.5)),UP);[salzwuerfel(M,F(f.p(u,.24+v,0),f.u,UP),.42,.24,.30,np.array(HELLROSA)*q.uniform(.88,1.05),.05) for u,v in ((-.5,0),(.45,0),(-.05,.49))]
    # Salzpfeiler, mit Balken eingefasst: er traegt die Decke
    c=v3(9.4,y,-91.6);n=11;W=np.linspace(0,2*math.pi,n,endpoint=False);R=np.array([[1.55+q.uniform(-.18,.18)-.42*math.sin(math.pi*j/7) for _ in W] for j in range(8)]);PP=[[c+v3(math.cos(a)*R[j,i],-.2+8.4*j/7,math.sin(a)*R[j,i]) for i,a in enumerate(W)] for j in range(8)]
    for j in range(7):
        for i in range(n):
            k=(i+1)%n;a,b,d,e=PP[j][i],PP[j][k],PP[j+1][k],PP[j+1][i]
            for T_ in ((a,e,b),(b,e,d)):m=np.cross(T_[1]-T_[0],T_[2]-T_[0]);m/=np.linalg.norm(m);w=T_[0]-c;s=1 if m[0]*w[0]+m[2]*w[2]>0 else -1;T_=T_ if s>0 else T_[::-1];M.add(list(T_),m*s,[(p_[0]+p_[2],-p_[1]) for p_ in T_],[0,1,2],'salzfels',np.array(PINK)*q.uniform(.82,1.12))
    for v in (.5,2.6):
        for i in range(8):a,b=i*math.pi/4+.2,(i+1)*math.pi/4+.2;M.balken(c+v3(math.cos(a)*1.86,v,math.sin(a)*1.86),c+v3(math.cos(b)*1.86,v,math.sin(b)*1.86),.18,.20,tint=(.82,.68,.56),fase=.01)
    for i in range(8):a=i*math.pi/4+.2;M.rohr([c+v3(math.cos(a)*1.84,-.1,math.sin(a)*1.84),c+v3(math.cos(a)*1.72,3.4,math.sin(a)*1.72)],.12,'balken',(.80,.66,.55),n=8)
    L+=[grubenlampe(M,c+v3(math.cos(a)*2.05,2.55,math.sin(a)*2.05)) for a in (.2+math.pi*.75,.2+math.pi*1.75)]
    for i,(x,z,r) in enumerate(HOCHGRAS['k']):kristallfeld(M,x,z,r*.88,fl,300+i,drin)
    for i,a in enumerate((.42,.95,2.35,2.9,3.95,4.6,5.25,5.95)):R=hallenrand(0,a);x,z=S['x']+S['a']*R*math.cos(a)*.975,S['z']+S['b']*R*math.sin(a)*.975;riesenkristall(M,v3(x,fl(x,z)-.1,z),q.uniform(.8,1.45),(ROSA,HELLROSA,KLAR)[i%3],.28,400+i,4)
    for i in range(16):                                         # Kristallnester an Wand und Decke
        p=an_wand(PW,q,3,8);n_=ein(v3(S['x'],y+2.5,S['z'])-p);kristallgruppe(M,p+n_*.10,n_,q.uniform(.35,.75),4,(ROSA,HELLROSA,KLAR)[i%3],.45,.05)
    M.trocken=0.;return dict(licht=L,fl=fl,rim=(sx,sz),west=rx)
def kaverne(M,boden,innen):                                     # untere Halle: mannshohe Kristalle um einen Solesee
    M.trocken=1.;S=KAVERNE;y=S['y'];q=np.random.default_rng(83);sx,sz,_=wandpunkt(1,S,x=-46.3);ox,oz,_=wandpunkt(1,S,z=-93.);fl,PW=halle(M,1,S,boden,innen,[((-46.35,y+1.5,sz),2.75),((ox,y+1.2,-93.1),2.2)],47,n=88,m=11,tief=2.2);drin=lambda x,z:innen[int((z+128)*4),int((x+128)*4)] and math.hypot((x-S['x'])/S['a'],(z-S['z'])/S['b'])<.93 and boden(x,z)>11.9
    rahmen_oeffnung(M,v3(-46.35,y,sz-.35),v3(0,0,-1),2.02,3.68,1.35,hw=1.7,rand=KANTEN[1,0]);rahmen_oeffnung(M,v3(ox-.45,y+.02,-93.1),v3(-1,0,-.05),1.42,2.85,1.15,hw=1.45,rand=KANTEN[1,1]);L=wandlampen(M,1,S,(.55,1.02,2.15,2.75,5.7),fl)
    # Riesenkristalle: am Rand, auf der Insel im See, haengend unter der Decke
    for i,(x,z,s,t,k) in enumerate(((-33.0,-80.4,3.0,0,7),(-28.8,-84.4,2.1,1,6),(-58.8,-80.4,2.7,1,7),(-64.0,-84.0,3.3,0,7),(-66.0,-90.4,1.9,2,6),(-35.4,-105.0,3.4,1,7),(-30.4,-101.4,2.4,0,6),(-42.2,-107.0,2.5,2,7),(-51.6,-106.0,3.9,0,8),(-60.0,-103.6,3.2,2,7),(-26.6,-98.0,1.8,2,5),(-39.8,-78.0,1.8,2,5),(-54.0,-78.4,2.0,0,5),(-66.4,-97.6,2.2,1,5))):riesenkristall(M,v3(x,min(fl(x,z),y)-.15,z),s,(ROSA,HELLROSA,KLAR)[t],.30,500+i,k)
    riesenkristall(M,v3(-56.8,9.9,-99.6),3.6,HELLROSA,.34,540,7);riesenkristall(M,v3(-47.0,10.3,-100.8),2.1,KLAR,.4,541,6);riesenkristall(M,v3(-60.4,10.8,-95.2),1.3,ROSA,.4,542,5)
    for i in range(44):                                         # an Wand und Decke
        p=an_wand(PW,q,2,10);n_=ein(v3(S['x'],y+3,S['z'])-p)
        if math.dist(p,(-46.35,y+2,sz))<4.5 or math.dist(p,(ox,y+2,-93.1))<4.:continue
        riesenkristall(M,p-n_*.1,q.uniform(.7,2.1),(ROSA,HELLROSA,KLAR)[i%3],.5,560+i,4,n_)
    for i in range(70):                                         # Salzzapfen in Gruppen
        p=an_wand(PW,q,6,10);l=q.uniform(.4,1.9)*(1.3 if q.random()<.2 else .8);salztropfen(M,p+UP*.1,l,.05+l*.085,q)
    # Bohlenweg vom Stollen zum See, Solepumpe, Holzrohr in den Stollen
    bohlensteg(M,[(-46.6,-85.8),(-48.2,-90.2),(-49.6,-95.4)],.85,12.10,gel=(1,1),tief=2.6);p=v3(-50.9,12.10,-94.6);bohlensteg(M,[(-49.4,-94.6),(-52.2,-94.0)],.8,12.086,gel=(0,1),tief=2.6)
    c=v3(-51.7,12.12,-94.1);M.dreh(c-UP*2.2,[(.17,0),(.17,3.7),(.20,3.74),(.20,3.84),(0,3.90)],12,'balken',(1.0,.84,.70));[M.dreh(c+UP*v,[(.18,0),(.185,.0),(.185,.07),(.18,.07)],12,'eisen',(.36,.33,.31)) for v in (.15,.85,1.45)];M.balken(c+v3(-.75,1.92,.30),c+v3(.42,1.50,-.16),.07,.09,tint=(.95,.76,.60));M.rohr([c+v3(.30,1.55,-.12),c+v3(.30,.55,-.12)],.02,'eisen',(.4,.38,.36),n=5)     # Pumpe mit Schwengel
    s_=[c+v3(0,1.28,.12),v3(-51.4,14.25,-90.6),v3(-50.6,14.30,-85.4),v3(-48.6,14.30,sz-1.2),v3(-47.75,14.30,sz+.9)];rohrleitung(M,s_);[(M.rohr([v3(a[0],fl(a[0],a[2])-.1,a[2]),a-UP*.05],.075,'balken',(.82,.68,.56),n=7)) for a in s_[1:4]]
    for i,(x,z,r) in enumerate(HOCHGRAS['z']):kristallfeld(M,x,z,r*.88,fl,320+i,drin,.9,.42)
    # Auslauf der Rutsche: Strohmatten und Schild
    for i in range(3):M.kasten(F(v3(-27.0-i*.95,12.03,-93.2-.02*i),(0,0,1),UP),-.75,.75,0,.16,-.44,.44,'reisig',(2.2,1.75,1.0),fase=.05,teil=.7)
    L+=[grubenlampe(M,v3(-49.9,13.55,-95.3)),lampenpfahl(M,-52.6,12.1,-94.6,1.9)];kiste(M,-49.0,12.,-83.0,15,1.0,.7,.55,('salzfels',KLAR));fass(M,-50.4,12.,-82.6);M.trocken=0.;return dict(licht=L,fl=fl,rim=(sx,sz),ost=ox)
def rutsche(M,x0,x1):                                           # Holzrutsche durch den Fels, daneben Stufen zum Hinaufsteigen
    M.trocken=1.;P=[v3(x,y,z) for x,z,y in RUTSCHBAHN];P=[P[0]+v3(1.6,0,.2),P[0]+v3(.8,0,.1)]+P;q=np.random.default_rng(9);D=[ein(v3(*(P[min(i+1,len(P)-1)]-P[max(i-1,0)]))) for i in range(len(P))];S=[ein(np.cross(v3(d[0],0,d[2]),UP)) for d in D];lauf=[0]
    for a,b in zip(P,P[1:]):lauf.append(lauf[-1]+np.linalg.norm(b-a))
    Q=[p for p in P if x1-.1<p[0]<x0+.1];St=[(v3(x0,np.interp(-x0,[-p[0] for p in P],[p[1] for p in P]),np.interp(-x0,[-p[0] for p in P],[p[2] for p in P])),v3(-1,0,-.06))]+[(p,ein(v3(d[0],0,d[2]))) for p,d in zip(P,D) if x1+.3<p[0]<x0-.3]+[(v3(x1,np.interp(-x1,[-p[0] for p in P],[p[1] for p in P]),-93.1),v3(-1,0,-.05))];gewoelbe(M,St,1.56,1.42,'salzfels',FE*1.12,.10,12,n=11)
    haut(M,[[c+ein(np.cross(d,UP))*x-UP*.0 for x in (-1.6,-.8,0,.8,1.6)] for c,d in St],'salzfels',FE*.8,mitte=St[0][0]-UP*50)
    pr=((-.62,.02),(-.62,.36),(-.56,.36),(-.53,.13),(0,.11),(.53,.13),(.56,.36),(.62,.36),(.62,.02));n0=len(P)-2
    for (a,av),(b,bv) in zip(pr,pr[1:]):
        for i in range(n0):
            u=[P[i]+S[i]*a+UP*av,P[i+1]+S[i+1]*a+UP*av,P[i+1]+S[i+1]*b+UP*bv,P[i]+S[i]*b+UP*bv];w=ein(S[i]*(av-bv)+np.cross(S[i],D[i])*(b-a));k=[(lauf[i],a),(lauf[i+1],a),(lauf[i+1],b),(lauf[i],b)];o=(0,1,2,3) if np.cross(u[1]-u[0],u[2]-u[0])@w>0 else (3,2,1,0);M.add([u[e] for e in o],w,[k[e] for e in o],[0,1,2,0,2,3],'planken',(1.35,1.02,.72))
    for s in (-.24,.24):M.rohr([p+k*s+UP*.17 for p,k in zip(P[:n0+1],S)],.075,'planken',(1.6,1.18,.80),n=8,extra=LACK)
    for s,h in ((-1,.95),):
        R=[p+k*s*.98+UP*h for p,k in zip(P[:n0+1],S)];M.rohr(R[1:],.022,'rinde',(1.2,.95,.65),n=6);[M.rohr([r-UP*(h+.05),r+UP*.03],.045,'balken',(.85,.70,.58),n=6) for r in R[1::3]]
    s=lauf[2]+.4;k=0
    while s<lauf[n0]:                                           # Stufen
        i=max(0,min(n0-1,int(np.searchsorted(lauf,s))-1));t=(s-lauf[i])/(lauf[i+1]-lauf[i]);p=P[i]+(P[i+1]-P[i])*t+S[i]*1.10;f=F(p,ein(v3(*S[i])),UP);M.kasten(f,-.40,.36,-.18,.06,-.16,.16,'planken',np.array((1.0,.82,.64))*q.uniform(.84,1.12),fase=0,ohne='v');s+=.44
    L=[]
    for x in np.arange(x0-2.2,x1+1,-4.4):i=min(range(len(P)),key=lambda i:abs(P[i][0]-x));tuerstock(M,P[i],ein(v3(D[i][0],0,D[i][2])),1.48,2.42);L.append(grubenlampe(M,P[i]+UP*2.42))
    M.trocken=0.;return L
def verladung(M,boden,fl=None):                                 # Ende der Grubenbahn im Freien: Ladebuehne, Kran, Salzbloecke; von hier geht es mit Schlitten ins Tal
    x,y,z=BAHN[0][0],17.,BAHN[0][1];stossluecke(M,x+.55,y+.02,z,-1.);n=round(5.2/.24);x0,x1,zb=16.4,21.6,-50.95
    for i in range(n):q=x0+(i+.5)*(x1-x0)/n;M.balken((q,y+.62,zb),(q,y+.62,zb+2.3),(x1-x0)/n*.93,.06,layer='planken_grau',tint=np.array((1.,.86,.74))*M.rng.uniform(.8,1.14),fase=0)
    [M.balken((x0,y+.50,zb+w),(x1,y+.50,zb+w),.18,.20,tint=HO*1.2) for w in (.16,2.14)];[M.balken((x0+.1+k*(x1-x0-.2)/3,boden(x0+.1+k*(x1-x0-.2)/3,zb+w)-.3,zb+w),(x0+.1+k*(x1-x0-.2)/3,y+.5,zb+w),.20,.20,tint=HO*1.2) for k in range(4) for w in (.16,2.14)]
    for k,(a,b,h) in enumerate(((17.2,-50.1,2),(18.3,-49.9,1),(20.6,-50.0,2))):[kiste(M,a,y+.65+i*.56,b,4+k*7+i*5,.95,.75,.55,('salzfels',(ROSA,HELLROSA,KLAR)[(k+i)%3])) for i in range(h)]
    q=v3(19.4,y+.65,-49.4);M.balken(q-UP*.9,q+UP*3.1,.22,.22,tint=HO*1.2);M.balken(q+UP*2.95,q+v3(.3,2.95+.75,-2.5),.18,.20,tint=HO*1.2);M.balken(q+UP*1.7,q+v3(.16,3.32,-1.30),.13,.13,tint=HO*1.1);k=q+v3(.29,3.62,-2.4);M.dreh(k-UP*.12-v3(.04,0,0),[(0,0),(.12,0),(.12,.08),(0,.08)],14,'eisen',(.36,.33,.31),achse=v3(1,0,0));M.rohr([k-UP*.12,k-UP*1.35],.012,'eisen',(.3,.28,.27),n=4);M.rohr([k-UP*1.35,k-UP*1.45,k-UP*1.55+v3(.06,0,0),k-UP*1.60,k-UP*1.52-v3(.06,0,0)],.016,'eisen',(.36,.33,.31),n=5)
    for i,(a,b,s_) in enumerate(((22.8,-48.9,.62),(23.6,-49.6,.5),(23.0,-49.9,.44))):salzwuerfel(M,F(v3(a,boden(a,b)+s_*.46,b),ein(v3(1,0,.3*i)),UP),s_*.6,s_*.5,s_*.5,np.array((ROSA,HELLROSA,ROSA)[i]),.04)
    schneehaufen(M,25.9,-51.4,1.3,.55);schneehaufen(M,14.6,-49.9,1.5,.5,40,1.5);return laterne(M,16.0,y,-50.4)
def kanzel(M,boden):                                            # Aussichtsplattform am Fels: Bohlenrund, Gelaender, Fernrohr, Bank, Tafel
    x,z,y,r=KANZEL;c=v3(x,y+.04,z);n=12;ho=HO*1.25;W=[2*math.pi*(i+.5)/n for i in range(n)];P=[c+v3(math.cos(a)*r,0,math.sin(a)*r) for a in W];k=round(2*r/.26)
    for i in range(k):
        u=-r+(i+.5)*2*r/k;h=math.sqrt(max(.01,(r*.985)**2-(abs(u)+r/k*.6)**2)) if abs(u)<r*.95 else r*.25;M.balken(c+v3(u,-.03,-h),c+v3(u,-.03,h),2*r/k*.93,.06,layer='planken_grau',tint=np.array((1.,.88,.77))*M.rng.uniform(.8,1.14),fase=0)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];M.balken(a-UP*.17,b-UP*.17,.18,.22,tint=ho);q=a*1.;b0=boden(q[0],q[2]);M.balken(v3(q[0],min(b0,y-.4)-.5,q[2]),a-UP*.1,.20,.20,tint=ho)
        m=(W[i]+math.pi/n)%(2*math.pi);offen=1.12<m<1.70;gegen=3.6<m<5.8                                  # Sueden: hier kommt der Weg an; hinten steht der Fels
        if not offen and not gegen:M.balken(a+UP*1.06,b+UP*1.06,.13,.10,tint=ho*1.1);M.balken(a+UP*.55,b+UP*.55,.07,.10,tint=ho);M.balken(a+UP*.16,b+UP*.16,.07,.10,tint=ho);leiste(M,a+UP*1.11,b+UP*1.11,.17,.13,seg=.5)
        if not gegen or not 3.6<(W[i]-math.pi/n)%(2*math.pi)<5.8:M.balken(a-UP*.1,a+UP*1.18,.14,.14,tint=ho);kissen(M,F(a+UP*1.18,v3(1,0,0),UP),-.10,.10,-.10,.10,0,.10)
    a=2.18;p=c+v3(math.cos(a),0,math.sin(a))*(r-.42);d=ein(v3(math.cos(a),0,math.sin(a)));M.dreh(p,[(.24,0),(.24,.05),(.06,.12),(.055,1.02),(.09,1.05),(.09,1.10),(0,1.10)],14,'eisen',(.24,.30,.34));e=ein(d+UP*-.10);o=p+UP*1.24;M.dreh(o-e*.36,[(0,.02),(.045,.02),(.055,0),(.055,.06),(.075,.07),(.075,.46),(.095,.47),(.095,.78),(.082,.78),(.082,.74),(0,.74)][::-1],14,'kupfer',(1.0,.66,.40),achse=e,extra=BLANK);M.dreh(o-UP*.16,[(.05,0),(.05,.10)],10,'eisen',(.24,.30,.34))
    a=2.75;p=c+v3(math.cos(a),0,math.sin(a))*(r-.30);d=v3(math.cos(a),0,math.sin(a));f=F(p,ein(np.cross(UP,-d)),UP);[M.balken(f.p(s*.62,0,0),f.p(s*.62,.92,0),.08,.08,tint=ho) for s in (-1,1)];g=F(f.p(0,.98,.02),f.u,ein(UP*.62-d*-.0+f.w*-.78));M.trocken=1.;M.kasten(g,-.78,.78,-.30,.30,-.03,.02,'lack',(.12,.22,.36),fase=.012);[schrift(M,g,t,0,.17-i*.13,.085 if i else .10,'putz',(1.35,1.3,1.2),w=.02,d=.004,font='LiberationSans-Bold') for i,t in enumerate(('KRISTALLTAL','Salinenturm · Bergsee','Gradierwerk · Siedehaus','Blick bis zu den Gipfeln'))];M.trocken=0.
    bank_(M,x-.9,y+.04,z-2.0,90);return laterne(M,x+2.3,y+.04,z-1.5)
