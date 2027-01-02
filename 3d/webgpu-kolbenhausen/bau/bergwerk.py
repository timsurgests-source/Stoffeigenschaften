# Bergwerk: Stahlbau, Kran mit Magnet, Erzgleis mit Wagen, Stollengewoelbe, Grubenlampen (aus Erzberg uebernommen)
from wahrzeichen import *
import anlagen as an,ausbau as au,orte as ot
STEIN=np.array((1.16,1.08,.96));STAHLT=(.150,.225,.195);GELB=(.95,.62,.08);FELS=np.array((1.0,.94,.90))
# ---------- Stahlbau ----------
def stab(M,a,b,br=.10,ho=None,ton=STAHLT,hoch=UP,layer='stahl',ohne='vV'):M.balken(a,b,br,ho or br*.6,hoch=hoch,layer=layer,tint=ton,fase=0,ohne=ohne)
def profil(M,a,b,br,ho,hoch=UP,ton=STAHLT,layer='stahl',d=.05):           # Doppel-T-Traeger: hoch = Richtung des Stegs
    a,b=np.asarray(a,float),np.asarray(b,float);h=np.asarray(hoch,float);e=ein(b-a);h=ein(h-e*(h@e));[M.balken(a+h*s*(ho/2-d/2),b+h*s*(ho/2-d/2),br,d,hoch=h,layer=layer,tint=ton,fase=0) for s in (-1,1)];M.balken(a,b,d,ho-2*d,hoch=h,layer=layer,tint=np.asarray(ton)*.9,fase=0,ohne='vVwW')
def gitter(M,a,b,br,ho,hoch=UP,n=None,ton=STAHLT,ecke=.13,st=.07,layer='stahl',enden=True):   # Gitterstab: vier Eckprofile, auf jeder Seite Zickzack und Querstaebe
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;h=np.asarray(hoch,float);x=ein(np.cross(d,h));y=np.cross(x,d);E=[x*sx*br/2+y*sy*ho/2 for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))];n=n or max(2,round(L/max(br,ho)))
    for e in E:M.balken(a+e,b+e,ecke,ecke,hoch=y,layer=layer,tint=ton,fase=0,ohne='' if enden else 'vV')
    for k in range(4):
        p,q=E[k],E[(k+1)%4];nn=ein(p+q)
        for i in range(n+1):
            o=a+d*L*i/n
            if i in (0,n) or i%2==0:M.balken(o+p,o+q,st,st*.5,hoch=nn,layer=layer,tint=ton,fase=0,ohne='vV')
            if i<n:u=a+d*L*(i+1)/n;M.balken(o+(p if i%2 else q),u+(q if i%2 else p),st,st*.5,hoch=nn,layer=layer,tint=np.asarray(ton)*.95,fase=0,ohne='vV')
def kreuz(M,a,b,c,d,br=.10,ton=STAHLT,hoch=(0,0,1)):stab(M,a,c,br,ton=ton,hoch=hoch);stab(M,b,d,br*.96,br*.5,ton=ton,hoch=hoch)   # Auskreuzung im Feld a b c d
def gelaender(M,P,h=1.05,ton=(.75,.52,.10),pf=1.6,layer='stahl',knie=True,zu=False):  # Rohrgelaender entlang von Punkten
    P=[np.asarray(p,float) for p in P];P=P+[P[0]] if zu else P
    for k,(a,b) in enumerate(zip(P,P[1:])):
        L=np.linalg.norm(b-a);n=max(1,round(L/pf))
        for v in ((h,h*.52) if knie else (h,)):M.rohr([a+UP*v,b+UP*v],.024,layer,ton,n=5)
        for i in range(n+(k==len(P)-2 and not zu)):q=a+(b-a)*i/n;M.rohr([q,q+UP*h],.022,layer,ton,n=5)
def leiter(M,a,b,vor,ton=(.40,.40,.42),korb=True):       # Steigleiter von a nach b, vor = Richtung weg von der Wand
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);v=ein(np.asarray(vor,float));x=ein(np.cross(d,v));L=np.linalg.norm(b-a);[M.balken(a+x*s*.22+v*.18,b+x*s*.22+v*.18,.05,.03,hoch=v,layer='eisen',tint=ton,fase=0) for s in (-1,1)]
    for i in range(int(L/.36)):q=a+d*(.2+i*.36)+v*.18;M.rohr([q-x*.22,q+x*.22],.013,'eisen',ton,n=4)
    for i in range(int(L/2.6)+1):q=a+d*min(L-.1,.4+i*2.6);[M.rohr([q+x*s*.22,q+x*s*.22+v*.18],.014,'eisen',ton,n=4) for s in (-1,1)]
    if korb:
        for i in range(max(0,int((L-2.4)/1.1))):q=a+d*(2.4+i*1.1)+v*.18;M.rohr([q+x*math.cos(t)*.34*-1+v*math.sin(t)*.62+x*(.22-.34)*-0 for t in np.linspace(0,math.pi,8)],.014,'eisen',ton,n=4)
        [M.rohr([a+d*2.4+v*.18+x*math.cos(t)*.34+v*math.sin(t)*.62,b+v*.18+x*math.cos(t)*.34+v*math.sin(t)*.62],.012,'eisen',ton,n=4) for t in (.7,math.pi/2,math.pi-.7)]
# ---------- Kran ----------
def kranbahn(M,x,z,y,h=9.6):                                                           # drehbarer Magnetkran: fester Unterbau. Liefert Drehpunkt
    c=v3(x,y,z);M.kasten(F(c,(1,0,0),UP),-1.9,1.9,-.7,.50,-1.9,1.9,'quader',STEIN*.72,fase=.06,ohne='v',teil=1.2);E=[c+v3(sx*1.35,.5,sz*1.35) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))];O=[c+v3(sx*.85,h,sz*.85) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(E,O):M.balken(a,b,.24,.24,layer='stahl',tint=GELB,fase=0)
    for i in range(4):
        j=(i+1)%4;n=ein(np.cross(E[j]-E[i],UP))
        for k in range(4):a,b=k/4,(k+1)/4;P=lambda e,t_:E[e]*(1-t_)+O[e]*t_;kreuz(M,P(i,a),P(j,a),P(j,b),P(i,b),.10,GELB,tuple(n));stab(M,P(i,b),P(j,b),.12,.12,GELB)
    M.dreh(c+UP*h,[(0,0),(1.25,0),(1.25,.30),(1.1,.34),(0,.34)],26,'eisen',(.38,.36,.36));leiter(M,c+v3(-1.35,.6,0),c+v3(-.95,h-.1,0),(-1,0,0),korb=False);return c+UP*(h+.34)
def kranarm(M,l=11.5):                                                                # drehbarer Oberteil: Haus, Ausleger nach +x, Gegengewicht; Seilrolle bei (l-.3, 3.35, 0)
    f=F((0,0,0),(1,0,0),UP);K=lambda *a,**k:M.kasten(f,*a,**k);K(-2.6,1.5,0,.22,-1.2,1.2,'stahl',(.23,.235,.24),fase=.02);K(-2.6,-.4,.22,2.3,-1.1,1.1,'stahl',GELB,fase=.05,teil=1.2);K(-3.5,-2.6,.05,1.5,-1.1,1.1,'eisen',(.36,.34,.34),fase=.05);K(-.35,1.45,.22,.95,.05,1.1,'stahl',GELB,fase=.04);K(-2.65,1.55,2.3,2.38,-1.15,1.15,'stahl',(.23,.235,.24),fase=.02)
    for a,b in ((-.33,1.43),):[M.balken(f.p(u,.9,w),f.p(u,2.3,w),.08,.08,layer='stahl',tint=(.23,.235,.24),fase=0) for u in (a,b) for w in (.07,1.08)]
    M.flaeche(F(f.p(1.44,0,1.1),-f.w,UP),Box(.06,.95,1.0,2.28),'putz',(1.1,.7,.6),raster=9,w=.0,extra=GLAS);M.flaeche(F(f.p(-.35,0,1.1),f.u,UP),Box(.06,.95,1.74,2.28),'putz',(.9,.4,.6),raster=9,w=.0,extra=GLAS)
    gitter(M,(1.2,.9,-.45),(l,3.2,-.45),.85,.9,hoch=UP,n=11,ton=GELB,ecke=.11,st=.06);[M.dreh((l-.3,3.35,-.45+s*.0-.10),[(0,0),(.32,0),(.32,.03),(.26,.05),(.26,.15),(.32,.17),(.32,.20),(0,.20)],18,'eisen',(.42,.38,.38),achse=(0,0,1)) for s in (0,)];M.balken((-1.6,2.3,-.45),(-.6,4.6,-.45),.14,.14,layer='stahl',tint=GELB,fase=0);M.balken((.3,2.3,-.45),(-.6,4.6,-.45),.14,.14,layer='stahl',tint=GELB,fase=0);[M.rohr([(-.6,4.6,-.45+s*.2),(l-.6,3.75,-.45+s*.2)],.022,'eisen',(.25,.25,.26),n=4) for s in (-1,1)];M.rohr([(-.6,4.6,-.45),(-2.4,2.35,-.45)],.03,'eisen',(.25,.25,.26),n=4)
    n_=F(f.p(-1.5,1.3,1.1),f.u,UP);M.kasten(n_,-.90,.90,-.27,.27,-.02,.014,'stahl_neu',GELB,fase=.004);schrift(M,n_,'MAGDA',0,0,.35,'putz',(.08,.08,.08),w=.018,d=.004,font='LiberationSans-Bold')   # frisch lackiertes Feld, damit der Name lesbar bleibt
def magnet(M):                                                                       # Hubmagnet, Aufhaengung im Ursprung; Unterseite bei -1.35
    M.dreh((0,-1.35,0),[(0,0),(.86,0),(.92,.05),(.92,.34),(.80,.42),(.42,.46),(.40,.62),(0,.64)],26,'stahl',(.12,.12,.13));M.dreh((0,-1.36,0),[(0,-.02),(.40,-.02),(.40,0),(0,0)],20,'eisen',(.6,.58,.56));M.dreh((0,-1.30,0),[(.925,0),(.935,.0),(.935,.10),(.925,.10)],26,'stahl',GELB,glatt=False);[M.rohr([(math.cos(a)*.62,-.93,math.sin(a)*.62),(0,-.12,0)],.022,'eisen',(.45,.43,.42),n=5) for a in np.arange(3)*2*math.pi/3];M.dreh((0,-.16,0),[(0,0),(.09,.02),(.10,.12),(.05,.20),(0,.2)],12,'eisen',(.5,.46,.45));M.rohr([(.15,-.80,.0),(.35,-.4,.1),(.12,.0,.05)],.018,'stahl',(.06,.06,.06),n=5)
def last(M,saat=3):                                                                   # Eisenschrott, der am Magneten haengt (Oberkante im Ursprung)
    q=np.random.default_rng(saat)
    for i in range(26):a=q.uniform(0,6.3);r_=q.uniform(.0,.88);c=v3(math.cos(a)*r_,-.06-.46*q.random()*(1-.6*r_),math.sin(a)*r_);d=ein(v3(q.normal(),-.5*q.random()-.1,q.normal()));s=q.uniform(.55,1.0);t=np.array((.62,.70,.82))*q.uniform(.7,1.2);(M.rohr([c,c+d*s],q.uniform(.03,.06),'eisen',t,n=7) if i%3==0 else profil(M,c-d*s*.4,c+d*s*.6,.12,.14,hoch=(0,1,.1),ton=t,layer='eisen',d=.025) if i%3==1 else M.kasten(F(c,d,(.1,1,.3)),-s*.45,s*.45,-s*.3,s*.3,-.010,.010,'eisen',t))
# ---------- Gleis und Wagen ----------
SPUR=.38                                                                             # halbe Spurweite
def erzgleis(M,P,schwellen=True,von=0.,bis=1e9,schotter=True):                          # Gleis entlang von (x,z,y); von/bis = Ausschnitt in Metern; Oberkante Schiene 14 cm ueber der Linie
    P=[v3(a,c,b) for a,b,c in P];x=0
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);s0,s1=max(0,von-x),min(L,bis-x);x+=L
        if s1<=s0:continue
        d=(b-a)/L;q=ein(np.cross(d,UP));u,v=a+d*(s0-.003),a+d*(s1+.003)
        for s in (-1,1):M.balken(u+q*s*SPUR+UP*.115,v+q*s*SPUR+UP*.115,.055,.05,layer='eisen',tint=(.95,.92,.90),fase=0);M.balken(u+q*s*SPUR+UP*.065,v+q*s*SPUR+UP*.065,.022,.06,layer='eisen',tint=(.5,.42,.38),fase=0,ohne='vV');M.balken(u+q*s*SPUR+UP*.030,v+q*s*SPUR+UP*.030,.11,.02,layer='eisen',tint=(.5,.42,.38),fase=0,ohne='vV')
        if schwellen:
            n=max(1,round((s1-s0)/.68))
            for i in range(n):c=a+d*(s0+(s1-s0)*(i+.5)/n)-UP*.035;M.balken(c-q*.70,c+q*.70,.18,.11,tint=np.array((.80,.70,.62))*M.rng.uniform(.8,1.15),fase=0,ohne='v')
def erzwagen(M,voll=True):                                                           # Kippwagen, Ursprung Mitte auf Schienenoberkante, laengs x
    f=F((0,0,0),(1,0,0),UP);c=np.array((.33,.12,.075));[M.kasten(f,-.98,.98,.40,.52,s*.36-.05,s*.36+.05,'eisen',(.36,.33,.32)) for s in (-1,1)];[M.kasten(f,s*.98-.05,s*.98+.05,.34,.56,-.50,.50,'eisen',(.36,.33,.32),fase=.01) for s in (-1,1)];[M.dreh(f.p(s*1.03,.46,0),[(0,0),(.05,0),(.05,.08),(.12,.09),(.12,.12),(0,.13)],12,'eisen',(.4,.38,.38),achse=f.u*s) for s in (-1,1)]
    for u in (-.55,.55):[M.dreh(f.p(u,.24,s*.33),[(0,0),(.26,0),(.26,.03),(.235,.035),(.235,.09),(.19,.09),(.17,.05),(0,.06)],16,'eisen',(.52,.48,.46),achse=f.w*s) for s in (-1,1)];M.rohr([f.p(u,.24,-.34),f.p(u,.24,.34)],.04,'eisen',EIS,n=6)
    pr=[(-.70,1.30),(-.62,.92),(-.28,.60),(.28,.60),(.62,.92),(.70,1.30)]
    for (a,b),(d,e) in zip(pr,pr[1:]):M.quad(f.p(.92,b,a),f.p(-.92,b,a),f.p(-.92,e,d),f.p(.92,e,d),'stahl',c,teil=.9) if 0 else M.quad(f.p(-.92,b,a),f.p(.92,b,a),f.p(.92,e,d),f.p(-.92,e,d),'stahl',c*.55,teil=.9);M.quad(f.p(.92,b,a),f.p(-.92,b,a),f.p(-.92,e,d),f.p(.92,e,d),'stahl',c,teil=.9)
    for s in (-1,1):q=F(f.p(s*.92,0,0),f.w*-s,UP);p=Polygon([(z*-s,y) for z,y in pr]);p=p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]);M.flaeche(q,p,'stahl',c,raster=1.5,w=.012);M.flaeche(q,p,'stahl',c*.55,raster=1.5,w=-.012,rueck=True);[M.balken(f.p(s*.95,.52,z),f.p(s*.95,1.22,z*1.9),.06,.05,hoch=f.u,layer='eisen',tint=EIS,fase=0) for z in (-.30,.30)]
    [M.rohr([f.p(-.95,1.30,s*.70),f.p(.95,1.30,s*.70)],.028,'eisen',EIS,n=5) for s in (-1,1)]
    if voll:
        r=np.random.default_rng(int(voll)+4);X=np.linspace(-.90,.90,9);Z=np.linspace(-.66,.66,7);H=np.array([[1.16+.26*(1-(z/.66)**2)*(1-(x/.9)**4)+r.uniform(-.05,.05) for z in Z] for x in X]);H[:,[0,-1]]=1.18;H[[0,-1]]=1.18;au.haut(M,[[f.p(x,H[i,j],z) for j,z in enumerate(Z)] for i,x in enumerate(X)],'asche',(.82,.60,.56),mitte=f.p(0,.6,0))
        for _ in range(16):x,z=r.uniform(-.75,.75),r.uniform(-.5,.5);s=r.uniform(.07,.15);a=r.uniform(0,3);M.kasten(F(f.p(x,1.22+.22*(1-(z/.66)**2)*(1-(x/.9)**4),z),(math.cos(a),.25,math.sin(a)),(.1,1,.2)),-s,s,-s*.6,s*.6,-s*.8,s*.8,'fels',np.array((.95,.72,.66))*r.uniform(.8,1.3),fase=.02)
# ---------- Stollen ----------
def glattes_rauschen(q,n,m,k):                                                       # kleines weiches Zufallsfeld n x m
    a=cv2.resize(q.normal(size=(max(2,n//k+2),max(2,m//k+2))).astype(np.float32),(m,n),interpolation=cv2.INTER_CUBIC);return a/max(1e-6,a.std())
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
def eisengelaender(M,P,h=1.02,pf=2.2,ton=(.16,.20,.19)):                                # schlichtes Gussgelaender entlang von Punkten (x,y,z) mit Kugelpfosten
    P=[np.asarray(p,float) for p in P];s=0
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);n=max(1,round(L/pf));d=(b-a)/n;w=ein(np.cross(d,UP))
        for i in range(n):
            p,q=a+d*i,a+d*(i+1);M.dreh(p,[(.055,0),(.055,.10),(.035,.13),(.032,h-.05),(.045,h-.02),(.045,h+.02),(.02,h+.05)],8,'eisen',ton);M.dreh(p+UP*(h+.03),[(0,0),(.05,.03),(.055,.06),(.04,.10),(0,.115)],8,'eisen',np.array(ton)*1.3);[M.rohr([p+UP*v,q+UP*v],r,'eisen',ton,n=6) for v,r in ((h-.06,.028),(.16,.020))];k=max(2,round(np.linalg.norm(d)/.17));[M.balken(p+(q-p)*(j+.5)/k+UP*.16,p+(q-p)*(j+.5)/k+UP*(h-.07),.016,.016,hoch=w,layer='eisen',tint=ton,fase=0,ohne='vV') for j in range(k)]
    M.dreh(P[-1],[(.055,0),(.055,.10),(.035,.13),(.032,h-.05),(.045,h-.02),(.045,h+.02),(.02,h+.05)],8,'eisen',ton);M.dreh(P[-1]+UP*(h+.03),[(0,0),(.05,.03),(.055,.06),(.04,.10),(0,.115)],8,'eisen',np.array(ton)*1.3)
