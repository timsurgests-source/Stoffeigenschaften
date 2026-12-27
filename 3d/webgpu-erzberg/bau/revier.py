# Bergrevier und Ufer: Stollen mit zwei Mundloechern, Goldader, Ufermauer, Ziegenweide, Marktbrunnen, Pulverstand, Kleinteile
from huette import *
from plan import stollenlinie,MUNDLOCH,FLUSS,UFERMAUER,GOLD,WEIDE
FELS=np.array((.94,.70,.62))
def glattes_rauschen(q,n,m,k):                                                       # kleines weiches Zufallsfeld n x m
    a=cv2.resize(q.normal(size=(max(2,n//k+2),max(2,m//k+2))).astype(np.float32),(m,n),interpolation=cv2.INTER_CUBIC);return a/max(1e-6,a.std())
def fuehre(L,z):                                                                      # Punkt und Richtung der Stollenmitte bei z
    for (a,b,c),(d,e,f) in zip(L,L[1:]):
        if e<=z<=b:t=(b-z)/(b-e);return v3(a+(d-a)*t,c+(f-c)*t,z),ein(v3(d-a,0,e-b))
    a,b=(L[0],L[1]) if z>L[0][1] else (L[-2],L[-1]);d=ein(v3(b[0]-a[0],0,b[1]-a[1]));o=L[0] if z>L[0][1] else L[-1];return v3(o[0]+d[0]*(z-o[1])/d[2],o[2],z),d
def gewoelbe(M,St,r,hw,layer,ton,rau=0.,seed=1,loch=None,n=14,teil=None):              # Tonne aus Ringen: St = [(Mitte,Richtung)], hw = Hoehe der geraden Wand; Innenseite sichtbar. loch = (i0,i1,j0,j1) ausgelassene Felder
    q=np.random.default_rng(seed);pr=[(-r,-.06),(-r,hw*.36),(-r,hw*.70)]+[(-r*math.cos(t),hw+r*math.sin(t)) for t in np.linspace(0,math.pi,n)]+[(r,hw*.70),(r,hw*.36),(r,-.06)];m=len(pr);k=len(St);R1=glattes_rauschen(q,k,m,3)*rau+glattes_rauschen(q,k,m,1)*rau*.55 if rau else np.zeros((k,m))
    G=np.zeros((k,m,3));bog=np.concatenate([[0],np.cumsum([math.dist(a,b) for a,b in zip(pr,pr[1:])])]);lauf=np.concatenate([[0],np.cumsum([np.linalg.norm(b[0]-a[0]) for a,b in zip(St,St[1:])])])
    for i,(c,d) in enumerate(St):
        s=ein(np.cross(d,UP))
        for j,(x,y) in enumerate(pr):o=v3(0,0,0);nx,ny=(x,max(0,y-hw));l=math.hypot(nx,ny) or 1;f=1-max(0,R1[i,j])/r*1.0;G[i,j]=c+s*x*f+UP*(y if y<=hw else hw+(y-hw)*f)
    nn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9);mi=np.array([c+UP*hw*.8 for c,_ in St])[:,None];vz=-1 if (nn*(G-mi)).sum()>0 else 1;nn*=vz;I=[]
    for i in range(k-1):
        for j in range(m-1):
            if loch and loch[0]<=i<loch[1] and loch[2]<=j<loch[3]:continue
            a=i*m+j;I+=[a,a+m,a+1,a+1,a+m,a+m+1] if vz>0 else [a,a+1,a+m,a+1,a+m+1,a+m]
    M.add(G.reshape(-1,3),nn.reshape(-1,3),np.stack(np.broadcast_arrays(lauf[:,None],bog[None]),-1).reshape(-1,2),I,layer,ton);return G
def grubenlampe(M,p,an=True):                                                         # Lampe im Drahtkorb an einem Haken
    p=np.asarray(p,float);M.rohr([p,p-UP*.16],.010,'eisen',EIS,n=4);M.dreh(p-UP*.42,[(0,0),(.055,.0),(.062,.02),(.062,.19),(0,.20)],10,'putz',(1.5,1.2,.7),extra=LAMPE if an else 0);M.dreh(p-UP*.23,[(.085,0),(.075,.03),(.03,.07),(0,.075)],10,'eisen',(.34,.32,.32));M.dreh(p-UP*.46,[(0,0),(.075,0),(.075,.04),(0,.04)],10,'eisen',(.34,.32,.32));[M.rohr([p-UP*.43+v3(math.cos(a)*.075,0,math.sin(a)*.075),p-UP*.22+v3(math.cos(a)*.078,0,math.sin(a)*.078)],.006,'eisen',EIS,n=4) for a in np.arange(5)*2*math.pi/5];return p-UP*.32
def mundloch(M,c,d,b0,b1,ho,tief,text=None,r=2.35,hw=1.9,layer='bruch',laterne_=True):  # gemauertes Portal: c = Mitte am Boden, d = Blickrichtung nach aussen; b0/b1 = Breite links/rechts der Mitte
    f=F(c,np.cross(UP,ein(d)),UP);n=16;ln=[(-r,-.05),(-r,hw)]+[(-r*math.cos(t),hw+r*math.sin(t)) for t in np.linspace(0,math.pi,n)[1:-1]]+[(r,hw),(r,-.05)];loch=Polygon(ln);W=Polygon([(-b0,-.6),(b1,-.6),(b1,ho-.55),(1.6,ho-.55),(1.6,ho),(-1.6,ho),(-1.6,ho-.55),(-b0,ho-.55)]);M.flaeche(f,W.difference(loch),layer,(.98,.88,.84),raster=1.2);M.leibung(f,W,0,-tief,layer,(.92,.82,.78),aussen=True,teil=1.4)
    RK=F(f.p(0,0,-tief),-f.u,UP);M.flaeche(RK,Polygon([(-b1,-.6),(b0,-.6),(b0,ho-.55),(-b1,ho-.55)]).difference(loch.buffer(.38)),layer,(.8,.74,.7),raster=1.6)
    [M.kasten(f,a,b,ho-.55,ho-.33,-tief,.12,'quader',STEIN*.9,fase=.03,ohne='w',teil=1.6) for a,b in ((-b0-.12,-1.62),(1.62,b1+.12))];M.kasten(f,-1.78,1.78,ho,ho+.24,-tief,.16,'quader',STEIN*.95,fase=.04,ohne='w',teil=1.6);[M.kasten(f,s*(b_-.32)-.36,s*(b_-.32)+.36,-.6,ho-.56,-.3,.10,'quader',STEIN*.84,fase=.05,ohne='wv',teil=.75) for s,b_ in ((-1,b0),(1,b1))]
    for i in range(13):                                                              # Bogensteine
        a,b=math.pi*i/13+.014,math.pi*(i+1)/13-.014;R0,R1=r-.01,r+(.62 if i==6 else .46);v=.13 if i==6 else .08;P=lambda R,t,w:f.p(-R*math.cos(t),hw+R*math.sin(t),w);M.quad(P(R0,b,v),P(R0,a,v),P(R1,a,v),P(R1,b,v),'quader',STEIN*M.rng.uniform(.82,1.05)) if 0 else M.quad(P(R0,a,v),P(R0,b,v),P(R1,b,v),P(R1,a,v),'quader',STEIN*M.rng.uniform(.82,1.05));M.quad(P(R1,a,v),P(R1,b,v),P(R1,b,0),P(R1,a,0),'quader',STEIN*.8);M.quad(P(R0,b,v),P(R0,a,v),P(R0,a,-.35),P(R0,b,-.35),'quader',STEIN*.8);[M.quad(*(q if s>0 else q[::-1]),'quader',STEIN*.7) for t,s in ((a,1),(b,-1)) for q in [[P(R0,t,0),P(R0,t,v),P(R1,t,v),P(R1,t,0)]]]
    [M.kasten(f,s*(r+.23)-.24,s*(r+.23)+.24,hw*i/3+.01,hw*(i+1)/3-.01,-.32,.08,'quader',STEIN*M.rng.uniform(.82,1.05),fase=.025) for s in (-1,1) for i in range(3)]
    if text:schild(M,f.ab(0,0,.03),text,0,ho-.27,3.1,.42,(.06,.10,.085),GOLDTON)
    p=[lampe_(M,f.p(s*(r+1.05),2.75,.02),f.w) for s in (-1,1)] if laterne_ else [];return f,p
def lampe_(M,p,w):return an.laterne(M,*p,arm=tuple(w))
def stollen(M):                                                                       # Gang durch den Berg: gemauerte Enden, dazwischen Fels mit Tuerstoecken; Gleis westlich, Gehweg oestlich. Liefert Lampen
    L=stollenlinie();z0,z1=MUNDLOCH;aus=[];St=lambda a,b,s:[fuehre(L,z) for z in np.linspace(a,b,max(2,int(round(abs(b-a)/s))+1))];gewoelbe(M,St(z0-.05,-65.1,.6),2.35,1.9,'bruch',(.92,.80,.76));gewoelbe(M,St(-74.9,z1+.05,.6),2.35,1.9,'bruch',(.92,.80,.76))
    fe=St(-65.0,-75.0,.5);ni=(8,12);gewoelbe(M,fe,2.62,1.9,'fels',FELS*.86,.19,5,loch=(*ni,15,19))                                                          # Oeffnung fuer den Seitenstollen auf der Ostseite
    for z,s in ((-65.1,1),(-74.9,-1)):                                                # Absatz zwischen Mauerwerk und Fels
        c,d=fuehre(L,z);f=F(c,np.cross(d*s,UP)*-1,UP);P=lambda r,t:(-r*math.cos(t),1.9+r*math.sin(t));M.flaeche(f,Polygon([(-2.75,-.05)]+[P(2.75,t) for t in np.linspace(0,math.pi,18)]+[(2.75,-.05),(2.34,-.05)]+[P(2.34,t) for t in np.linspace(math.pi,0,18)]+[(-2.34,-.05)]).buffer(0),'quader',STEIN*.62,raster=1.2)
    # Boden: rote Erde mit Schotter im Gleis, Schwellen aus Stein an den Mundloechern
    B=St(z0+.32,z1-.42,.6);G=[[c+ein(np.cross(d,UP))*x+UP*(.018+y) for x,y in ((-2.75,.03),(-1.5,.0),(-.55,.0),(.4,.005),(1.6,.0),(2.75,.05))] for c,d in B];au.haut(M,G,'weg',(.62,.56,.54),mitte=G[0][2]-UP*50)
    q=np.random.default_rng(3)
    for c,d in B[2:-2]:
        s=ein(np.cross(d,UP))
        for k in range(9):x=q.choice([-1,1])*q.uniform(1.0,2.3) if k>3 else q.uniform(-1.4,.2);r=q.uniform(.03,.10 if abs(x)>1.6 else .055);a=q.uniform(0,3);p=c+s*x+d*q.uniform(-.3,.3)+UP*.02;M.kasten(F(p,(math.cos(a),.2,math.sin(a)),(.1,1,.2)),-r,r,-r*.4,r*.9,-r*.8,r*.8,'fels',FELS*q.uniform(.6,1.2),fase=0,ohne='v')
    # Tuerstoecke: zwei Stempel, Kappe, Bretter darueber
    zs=np.arange(-66.0,-74.6,-1.72)
    for i,z in enumerate(zs):
        c,d=fuehre(L,z);s=ein(np.cross(d,UP));ho=lambda:np.array((.70,.60,.52))*q.uniform(.85,1.15);[M.rohr([c+s*e*2.24-UP*.05,c+s*e*1.92+UP*3.12],.115,'balken',ho(),n=9) for e in (-1,1)];M.rohr([c-s*2.16+UP*3.24,c+s*2.16+UP*3.24],.13,'balken',ho(),n=9);[M.kasten(F(c+s*e*1.95+UP*3.02,s*e,UP),-.13,.13,-.16,.03,-.12,.12,'balken',(.6,.5,.44),fase=.02) for e in (-1,1)]
        if i<len(zs)-1:
            c2,_=fuehre(L,zs[i+1]);s2=s
            for k in range(7):x=-1.65+k*.55;M.balken(c+s*x+UP*(3.40+.02*(k%2)),c2+s2*x+UP*(3.40+.02*(k%2)),.30,.035,layer='planken',tint=np.array((.66,.55,.46))*q.uniform(.75,1.2),fase=0) if k!=4 or i%2 else None
            [M.balken(c+s*e*2.30+UP*y,c2+s2*e*2.30+UP*y,.035,.24,layer='planken',tint=np.array((.60,.50,.43))*q.uniform(.75,1.2),fase=0) for e in (-1,1) for y in (.55,1.5) if q.random()<.55 and not (e<0 if 0 else (e>0 and -70.9<z<-67.2))]
        if i%2==0:aus.append(grubenlampe(M,c+s*.75+UP*3.12))
    [aus.append(grubenlampe(M,fuehre(L,z)[0]+UP*4.24)) for z in (-63.6,-76.2)]
    # Erzadern in der Wand: glitzernde Streifen
    for k,(z,e,y,l,nei) in enumerate(((-66.9,-1,1.2,1.5,.35),(-68.4,-1,.8,1.9,.5),(-71.6,1,1.0,1.7,-.35),(-72.6,-1,1.5,1.6,-.45),(-73.6,1,.7,1.3,.4))):
        P=[]
        for t in np.linspace(0,1,9):c,d=fuehre(L,z-l*(t-.5));s=ein(np.cross(d,UP));yy=y+nei*(t-.5)*2+.07*math.sin(t*9+k);br=.05+.13*math.sin(math.pi*t)*(1+.4*math.sin(t*13+k));x=lambda v:2.50 if v<1.9 else math.sqrt(max(.1,2.50**2-(v-1.9)**2));P.append([c+s*e*x(yy+a*br)*(1-.02*(a==0))+UP*(yy+a*br) for a in (-1,0,1)])
        au.haut(M,P,'eisen',((1.5,1.05,.55),(1.15,1.18,1.25))[k%2],extra=ERZ,mitte=np.mean([p[1] for p in P],0)+ein(np.cross(fuehre(L,z)[1],UP))*e*3)
    # verschlossener Seitenstollen auf der Ostseite
    c,d=fuehre(L,-65.0-10*.5);s=ein(np.cross(d,UP));e=1. if s[0]>0 else -1.;f=F(c+s*e*2.30,d*(-e) if 0 else ein(np.cross(UP,-s*e)),UP);M.kasten(f,-1.12,-.90,0,2.32,-.45,.02,'balken',(.72,.6,.52),fase=.02);M.kasten(f,.90,1.12,0,2.32,-.45,.02,'balken',(.72,.6,.52),fase=.02);M.kasten(f,-1.25,1.25,2.30,2.56,-.5,.05,'balken',(.76,.64,.55),fase=.02)
    dn=FELS*.42;[M.quad(*z,'fels',dn,teil=.8) for z in ([f.p(-.95,0,-.3),f.p(-.95,0,-3.6),f.p(-.95,2.4,-3.6),f.p(-.95,2.4,-.3)],[f.p(.95,0,-.3),f.p(.95,0,-3.6),f.p(.95,2.4,-3.6),f.p(.95,2.4,-.3)][::-1],[f.p(-.95,0,-3.6),f.p(.95,0,-3.6),f.p(.95,2.4,-3.6),f.p(-.95,2.4,-3.6)],[f.p(-.95,2.4,-3.6),f.p(.95,2.4,-3.6),f.p(.95,2.4,-.3),f.p(-.95,2.4,-.3)],[f.p(-.95,.01,0),f.p(.95,.01,0),f.p(.95,.01,-3.6),f.p(-.95,.01,-3.6)])]
    [M.rohr([f.p(-.84+i*.187,.05,-.12),f.p(-.84+i*.187,2.26,-.12)],.017,'eisen',(.45,.42,.41),n=5) for i in range(10)];[M.balken(f.p(-.88,y,-.12),f.p(.88,y,-.12),.035,.06,layer='eisen',tint=(.42,.39,.38),fase=0) for y in (.3,1.2,2.1)];M.kasten(f,.55,.75,1.05,1.30,-.14,-.07,'eisen',(.75,.6,.3),fase=.01);haufen(M,*f.p(-.3,0,-2.),.6,.4,'halde',(.6,.45,.42),5)
    schild(M,f.ab(0,0,.05),'SOHLE 2 \u00b7 GESPERRT',0,2.43,1.9,.24,(.42,.05,.03),(1.4,1.3,1.1),gr=.5)
    # Portale
    c,d=fuehre(L,z0);S0,p0=mundloch(M,c,-d,5.05,3.9,5.75,3.5,'GL\u00dcCK AUF');c,d=fuehre(L,z1);S1,p1=mundloch(M,c,d,3.6,3.9,5.3,2.35,'ZUR STADT');schlaegel(M,S0,0,4.62+.0,.0 if 0 else .34,w=.15)
    for f in (S0,S1):M.kasten(f,-2.75,2.75,-.3,.035,-.45,.32,'quader',STEIN*.62,fase=.02,ohne='v',teil=1.2)
    return dict(lampen=aus,aussen=p0+p1,sued=S0,nord=S1)
QUARZ=(1.04,.98,.88)                                                                 # milchig weisser Quarz
def goldader(M,boden):                                                                # Ader in der Nordwand des Kessels: heller Quarz mit Gold, folgt der Felswand
    def wand(x,y):                                                                    # wo die Wand bei x die Hoehe y erreicht
        z=-96.
        while z>-112 and boden(x,z)<y:z-=.12
        return z
    q=np.random.default_rng(11);W=[(-67.6,15.2),(-65.4,16.9),(-63.6,17.3),(-61.6,19.2),(-59.4,19.7),(-57.2,21.8),(-55.2,22.4),(-53.4,24.4)];aus=[]
    def band(W,br,seed,spitz=1.):
        q=np.random.default_rng(seed);P=[];W=np.array(W,float);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(W,axis=0).T))]);n=int(s[-1]/.35)
        for i in range(n+1):
            t=s[-1]*i/n;x,y=np.interp(t,s,W[:,0])+.10*q.normal(),np.interp(t,s,W[:,1])+.10*q.normal();k=br*(.80+.20*math.sin(i*.6+seed)+.05*q.normal())*(1-spitz*abs(2*i/n-1)**3);e=.6;d=ein(v3(-(np.interp(t+e,s,W[:,1])-np.interp(t-e,s,W[:,1])),np.interp(t+e,s,W[:,0])-np.interp(t-e,s,W[:,0]),0));R=[]
            for a,h_ in ((-1,-.38),(-.62,.08),(0,.20),(.62,.08),(1,-.38)):      # Raender stecken in der Wand
                X,Y=x+d[0]*a*k,max(y+d[1]*a*k,15.0);R.append(v3(X,Y,wand(X,Y)+.10+h_+.05*q.normal()))
            P.append(R)
        return P
    P=band(W,.85,1);au.haut(M,P,'putz_alt',QUARZ,mitte=(-60,19,-130));aus.append(P)
    for W2,b,s in (([(-63.6,17.3),(-62.2,16.4),(-60.4,16.6),(-59.,15.4)],.62,2),([(-59.4,19.7),(-60.6,21.4),(-60.2,23.0)],.50,3),([(-57.2,21.8),(-55.4,20.4),(-53.6,20.6)],.55,4)):P=band(W2,b*.8,s);au.haut(M,P,'putz_alt',QUARZ,mitte=(-60,19,-130));aus.append(P)
    for P in aus:                                                                     # Gold: Baender und Klumpen im Quarz
        for s_,o in ((0,.0),(1,.35)):
            R=[]
            for i,r in enumerate(P):a=.5+.30*math.sin(i*.7+s_*2.3);k=.5+.4*math.sin(i*1.7+s_);u=r[1]*(1-a)+r[3]*a;d=ein(r[3]-r[1]);R.append([u-d*.17*k+v3(0,0,.045),u+v3(0,0,.125),u+d*.17*k+v3(0,0,.045)])
            au.haut(M,R,'kupfer',GOLDTON,extra=ADER,mitte=(-60,19,-130))
        for i in range(len(P)*2):r=P[int(q.integers(len(P)))];a=q.random();p=r[1]*(1-a)+r[3]*a+v3(0,0,.05);s=q.uniform(.03,.10);M.dreh(p,[(0,-s),(s*.8,-s*.5),(s,0),(s*.7,s*.6),(0,s*.9)],6,'kupfer',np.array(GOLDTON)*q.uniform(.8,1.1),achse=(q.normal()*.4,q.normal()*.4,1),extra=ADER)
    return [float(v) for v in np.mean([r[2] for r in aus[0]],0)]
def ufermauer(M,boden,wasser=7.4):                                                    # Mauer am Westufer, folgt dem Fluss; oben Gelaender oder Balustrade
    B=np.array([p for p in FLUSS if -60<p[1]<60],float);X=lambda z:np.interp(z,B[:,1],B[:,0]);H=lambda z:np.interp(z,B[:,1],B[:,3]);Y=lambda z:np.interp(z,B[:,1],B[:,2]);zs=np.linspace(UFERMAUER[0]+1.9,UFERMAUER[1]+1.,32);K=[(X(z)-H(z)-.28,z) for z in zs]
    ob=[max(boden(x-d,z+q) for d in (.5,.65,.8) for q in (-.9,0,.9))+.03 for x,z in K];an_=[Y(z)-1.3 for z in zs]
    for i in range(len(K)-1):
        a,b=K[i],K[i+1];A,C=v3(a[0],0,a[1]),v3(b[0],0,b[1]);f=F(C,A-C,UP);L=np.linalg.norm(A-C);y0=min(an_[i],an_[i+1]);h0,h1=ob[i+1],ob[i];M.off=(0.,0.);u0=float(sum(math.dist(K[j],K[j+1]) for j in range(i)));P=[f.p(0,y0,.10),f.p(L,y0,.10),f.p(L,h1-.02,0),f.p(0,h0-.02,0)]
        M.quad(*P,'bruch',(.90,.86,.84),uv=[(-u0-0,-y0),(-u0+L,-y0),(-u0+L,-h1),(-u0,-h0)],teil=1.3);N=lambda u,h,w:f.p(u,h,w);M.quad(N(-.02,h0,.14),N(L+.02,h1,.14),N(L+.02,h1,-.8),N(-.02,h0,-.8),'quader',STEIN*.88,teil=1.2);M.quad(N(L+.02,h1-.4,-.8),N(-.02,h0-.4,-.8),N(-.02,h0,-.8),N(L+.02,h1,-.8),'quader',STEIN*.80,teil=1.2);M.quad(N(-.02,h0-.22,.14),N(L+.02,h1-.22,.14),N(L+.02,h1,.14),N(-.02,h0,.14),'quader',STEIN*.80,teil=1.2);M.quad(N(L,h1-.22,-.0),N(0,h0-.22,-.0),N(0,h0-.22,.14),N(L,h1-.22,.14),'quader',STEIN*.6) if 0 else M.quad(N(0,h0-.22,0),N(L,h1-.22,0),N(L,h1-.22,.14),N(0,h0-.22,.14),'quader',STEIN*.6)
    return K,ob
def eisengelaender(M,P,h=1.02,pf=2.2,ton=(.16,.20,.19)):                                # schlichtes Gussgelaender entlang von Punkten (x,y,z) mit Kugelpfosten
    P=[np.asarray(p,float) for p in P];s=0
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);n=max(1,round(L/pf));d=(b-a)/n;w=ein(np.cross(d,UP))
        for i in range(n):
            p,q=a+d*i,a+d*(i+1);M.dreh(p,[(.055,0),(.055,.10),(.035,.13),(.032,h-.05),(.045,h-.02),(.045,h+.02),(.02,h+.05)],8,'eisen',ton);M.dreh(p+UP*(h+.03),[(0,0),(.05,.03),(.055,.06),(.04,.10),(0,.115)],8,'eisen',np.array(ton)*1.3);[M.rohr([p+UP*v,q+UP*v],r,'eisen',ton,n=6) for v,r in ((h-.06,.028),(.16,.020))];k=max(2,round(np.linalg.norm(d)/.17));[M.balken(p+(q-p)*(j+.5)/k+UP*.16,p+(q-p)*(j+.5)/k+UP*(h-.07),.016,.016,hoch=w,layer='eisen',tint=ton,fase=0,ohne='vV') for j in range(k)]
    M.dreh(P[-1],[(.055,0),(.055,.10),(.035,.13),(.032,h-.05),(.045,h-.02),(.045,h+.02),(.02,h+.05)],8,'eisen',ton);M.dreh(P[-1]+UP*(h+.03),[(0,0),(.05,.03),(.055,.06),(.04,.10),(0,.115)],8,'eisen',np.array(ton)*1.3)
def stahlzaun(M,p,boden,h=1.15,pf=2.6,tor=None):                                        # verzinkter Weidezaun: silbergraue Rohre mit grauen Flecken
    zk=np.array((.50,.53,.565));r=np.random.default_rng(8);Z=[]
    for (x0,z0),(x1,z1) in zip(p,p[1:]):
        n=max(1,round(math.dist((x0,z0),(x1,z1))/pf))
        for i in range(n):
            a,b=[(x0+(x1-x0)*t,z0+(z1-z0)*t) for t in (i/n,(i+1)/n)];A,B=v3(a[0],boden(*a),a[1]),v3(b[0],boden(*b),b[1]);M.rohr([A-UP*.2,A+UP*(h+.06)],.038,'putz',zk*r.uniform(.85,1.15),n=8);M.dreh(A+UP*(h+.05),[(.046,0),(.046,.03),(0,.045)],8,'putz',zk)
            if tor!=(len(Z)):[M.rohr([A+UP*v,B+UP*v],.024,'putz',zk*r.uniform(.85,1.15),n=7) for v in (h-.03,h*.66,h*.33)]
            Z.append((A,B))
    A=v3(p[-1][0],boden(*p[-1]),p[-1][1]);M.rohr([A-UP*.2,A+UP*(h+.06)],.038,'putz',zk,n=8);return Z
def ziegenstall(M,B,b=5.2,t=4.2):                                                     # Bretterhuette mit offener Tuer, Heu und Futterraufe
    M.off=(0,.4);S,N_,R=seiten(B,b,t);tr,gi=2.3,1.5;ho=(.86,.72,.60);M.flaeche(B,Box(0,-.3,b,tr).difference(Box(1.7,0,3.5,2.0)),'planken_grau',ho,raster=1.2);M.flaeche(B,Polygon([(0,tr),(b,tr),(b/2,tr+gi)]),'planken_grau',ho,raster=1.2);[M.flaeche(f,Box(0,-.3,w,tr),'planken_grau',ho,raster=1.4) for f,w in ((S,t),(N_,t),(R,b))];M.flaeche(R,Polygon([(0,tr),(b,tr),(b/2,tr+gi)]),'planken_grau',ho,raster=1.2)
    iw=(.36,.30,.25);M.flaeche(F(B.p(.05,0,-t+.06),B.u,UP),Box(0,0,b-.1,tr+.3),'planken_grau',iw,raster=2);[M.flaeche(f,Box(0,0,t-.1,tr),'planken_grau',iw,raster=2) for f in (F(B.p(.05,0,-.05),-B.w,UP),F(B.p(b-.05,0,-t+.05),B.w,UP))];M.quad(B.p(0,.03,0),B.p(b,.03,0),B.p(b,.03,-t),B.p(0,.03,-t),'putz',(1.0,.72,.28),teil=1.)
    [M.balken(B.p(x,-.3,.03),B.p(x,tr,.03),.14,.10,hoch=B.w,tint=(.7,.58,.5)) for x in (.055,1.63,3.57,b-.055)];M.balken(B.p(1.5,2.07,.03),B.p(3.7,2.07,.03),.10,.16,tint=(.7,.58,.5));satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'schindel',(1.05,1.,.95),ue=.35,og=(.5,.3),dick=.07,sparren=(1,1));haufen(M,*B.p(b/2-.8,.02,-3.),.9,.55,'putz',(1.15,.85,.32),4)
def raufe(M,x,y,z,g):                                                                # Heuraufe
    f=rahmen(x,y,z,g);h=(.95,.78,.64);[M.balken(f.p(a,0,c),f.p(a*.96,1.15,c*.35),.08,.08,tint=h) for a in (-.95,.95) for c in (-.5,.5)];[M.balken(f.p(-1.,v,c),f.p(1.,v,c),.06,.08,tint=h) for v,c in ((.55,-.30),(.55,.30),(1.12,-.42),(1.12,.42))];[M.rohr([f.p(-.9+i*.2,.55,s*.12),f.p(-.9+i*.2,1.12,s*.42)],.016,'balken',h,n=5) for i in range(10) for s in (-1,1)];haufen(M,*f.p(0,.62,0),.62,.62,'putz',(1.15,.85,.32),6,flach=.9);[M.kasten(f,-.85,.85,.6,1.0,-.24,.24,'putz',(1.1,.82,.30),fase=.1)]
def trog(M,x,y,z,g,l=2.2):                                                          # Steintrog mit Wasser und Pumpe
    f=rahmen(x,y,z,g);st=STEIN*.75;M.kasten(f,-l/2,l/2,-.1,.52,-.42,.42,'quader',st,fase=.03,ohne='v');[M.kasten(f,a,b,.50,.58,c,d,'quader',st) for a,b,c,d in ((-l/2,l/2,.30,.42),(-l/2,l/2,-.42,-.30),(-l/2,-l/2+.12,-.30,.30),(l/2-.12,l/2,-.30,.30))];M.quad(f.p(-l/2+.12,.545,.30),f.p(l/2-.12,.545,.30),f.p(l/2-.12,.545,-.30),f.p(-l/2+.12,.545,-.30),'kiesel',(.40,.47,.47),extra=WASSER);M.dreh(f.p(-l/2-.35,0,0),[(.12,0),(.10,.05),(.07,.10),(.07,1.05),(.09,1.08),(.05,1.18),(0,1.2)],10,'eisen',(.16,.30,.22));M.rohr([f.p(-l/2-.35,.82,0),f.p(-l/2-.10,.84,0),f.p(-l/2+.06,.78,0),f.p(-l/2+.10,.68,0)],.032,'eisen',(.16,.30,.22),n=7);M.rohr([f.p(-l/2-.35,1.12,0),f.p(-l/2-.62,1.05,0),f.p(-l/2-.82,.70,0)],.016,'eisen',EIS,n=5)
def bergmannsbrunnen(M,x,z,y):                                                       # Marktbrunnen mit kupfernem Schlaegel und Eisen auf der Saeule
    c,aus=brunnen(M,x,z,y);[schlaegel(M,F(c+UP*3.08,(s,0,0),UP),0,0,1.05,(1.08,.50,.27),w=.0,d=.035) for s in (-1,1)];return c,aus
def pulverstand(M,x,y,z,g):                                                          # Aurelius' Stand: Klapptisch, Schirm, Glaeser voll "Goldpulver", falsches Goldschild
    f=rahmen(x,y,z,g);lila=np.array((.20,.045,.24));M.kasten(f,-.85,.85,.80,.86,-.42,.42,'planken',(.9,.7,.5),fase=.01);M.kasten(f,-.88,.88,.08,.81,.40,.43,'lack',lila,fase=.005);[M.kasten(f,s*.86-.012,s*.86+.012,.08,.81,-.42,.42,'lack',lila*.9) for s in (-1,1)];[M.kasten(f,-.88+i*.22,-.77+i*.22,.76,.80,.43,.440,'kupfer',GOLDTON,extra=BLANK) for i in range(8)]
    schrift(M,f,'GOLDPULVER',0,.55,.155,'kupfer',GOLDTON,w=.432,d=.010,extra=BLANK,font='LiberationSerif-Bold');schrift(M,f,'macht alles zu Gold!',0,.35,.075,'putz',(1.6,1.45,1.0),w=.432,d=.004)
    M.rohr([f.p(0,.0,-.55),f.p(0,2.75,-.55)],.03,'balken',(1.1,.9,.7),n=7);S=f.p(0,2.35,-.25)
    for i in range(10):a,b=2*math.pi*i/10,2*math.pi*(i+1)/10;P=[S+v3(math.cos(t)*1.25,-.0,math.sin(t)*1.25) for t in (a,b)];q=S+UP*.55;T=(lila*1.6,np.array((1.45,1.05,.30)))[i%2];n=ein(np.cross(P[0]-q,P[1]-q));n=n if n[1]>0 else -n;ix=[0,1,2] if np.dot(np.cross(P[0]-q,P[1]-q),n)>0 else [0,2,1];M.add([q,*P],n,[(0,0),(1,0),(0,1)],ix,'putz',T);M.add([q-UP*.02,*[p-UP*.02 for p in P]],-n,[(0,0),(1,0),(0,1)],ix[::-1],'putz',T*.5);k=[p-UP*.16 for p in P];z_=(P[0],P[1],k[1],k[0]);z_=z_ if np.dot(np.cross(P[1]-P[0],k[1]-P[0]),(P[0]-S))>0 else (P[1],P[0],k[0],k[1]);M.quad(*z_,'putz',T);M.quad(z_[1],z_[0],z_[3],z_[2],'putz',T*.55)
    for i,(u,w,h_) in enumerate(((-.62,.05,.24),(-.40,.12,.30),(-.18,-.02,.24),(.06,.14,.30),(.30,.0,.24),(.52,.12,.30),(.70,-.08,.22),(-.55,-.24,.30),(.14,-.24,.32),(.45,-.24,.26))):p=f.p(u,.86,w);M.dreh(p,[(0,0),(.062,0),(.066,.02),(.066,h_*.72),(.050,h_*.80),(0,h_*.80)],12,'putz',(1.5,1.02,.16) if i!=8 else (.55,.42,.30),extra=LACK);M.dreh(p+UP*h_*.80,[(.052,0),(.056,.01),(.056,.05),(0,.055)],10,'balken',(1.2,.9,.6));M.kasten(F(p+f.w*.062,f.u,UP),-.036,.036,.05,.05+h_*.34,0,.006,'putz',(1.5,1.4,1.15))
    kf=rahmen(*f.p(1.35,0,.15),g+18);M.kasten(kf,-.42,.42,0,.34,-.28,.28,'planken',(.62,.42,.30),fase=.012,ohne='v',teil=.5);[M.kasten(kf,s*.39-.045,s*.39+.045,0,.36,-.30,.30,'kupfer',GOLDTON,fase=.006,extra=BLANK) for s in (-1,1)];return f
