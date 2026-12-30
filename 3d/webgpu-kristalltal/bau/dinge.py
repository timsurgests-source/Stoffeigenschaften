# Dinge fuer alle Orte: Stahlbau, Uhr, Glocke, Gleis, Grubenwagen, Gewoelbe, Grubenlampe, Zaeune, Tafeln, Moebel, Gefaesse, Truhe
from wahrzeichen import *
from shapely.geometry import Point
import haeuser as hs,ausbau as au,cv2
from schnee import *
STAHL=(.150,.225,.195);GOLDTON=(1.10,.74,.22);BACK=(.98,.90,.88);STAUB=np.array((.62,.78,1.02));SPUR=.38          # SPUR = halbe Spurweite
STEIN=np.array((1.04,1.02,1.0));PUTZE=dict(ocker=(1.24,1.02,.66),creme=(1.30,1.20,1.0),salbei=(.92,1.0,.84),rosa=(1.26,.98,.88),weiss=(1.42,1.38,1.28),grau=(1.02,1.02,1.0),blau=(.82,.94,1.04))
GRUENL=(.10,.25,.17);BLAUL=(.075,.17,.34);ROTB=(.36,.055,.04);BRAUN=np.array((.40,.30,.24));SCHIEF=(1.05,1.05,1.06);LEDER=(.34,.14,.08)
kugel=lambda M,p,r,layer,ton,n=8,extra=0,flach=1.:M.dreh(np.asarray(p,float)-UP*r*flach,[(r*math.sin(t),r*flach*(1-math.cos(t))) for t in np.linspace(0,math.pi,max(4,n//2+1))],n,layer,ton,extra=extra)
def stab(M,a,b,br=.10,ho=None,ton=STAHL,hoch=UP,layer='stahl',ohne='vV'):M.balken(a,b,br,ho or br*.6,hoch=hoch,layer=layer,tint=ton,fase=0,ohne=ohne)
def gelaender(M,P,h=1.05,ton=(.75,.52,.10),pf=1.6,layer='stahl',knie=True,zu=False):  # Rohrgelaender entlang von Punkten
    P=[np.asarray(p,float) for p in P];P=P+[P[0]] if zu else P
    for k,(a,b) in enumerate(zip(P,P[1:])):
        L=np.linalg.norm(b-a);n=max(1,round(L/pf))
        for v in ((h,h*.52) if knie else (h,)):M.rohr([a+UP*v,b+UP*v],.024,layer,ton,n=5)
        for i in range(n+(k==len(P)-2 and not zu)):q=a+(b-a)*i/n;M.rohr([q,q+UP*h],.022,layer,ton,n=5)
def leuchtkugel(M,p,r,c,n=12):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,8)],n,'putz',c,extra=LEUCHT)
def ball(M,p,r,c,n=14,extra=LACK,layer='putz'):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,n//2+2)],n,layer,c,extra=extra)
def zifferblatt_(M,f,r):                                  # Uhr ohne Zeiger (die drehen sich im Spiel)
    M.dreh(f.p(0,0,-.05),[(r*1.16,0),(r*1.16,.10),(r*1.04,.16),(r*1.0,.10),(0,.10)],36,'kupfer',GOLDTON,achse=f.w,extra=BLANK);M.flaeche(f,kreis(0,0,r),'putz',(1.50,1.44,1.26),raster=9,w=.058)
    for i in range(12):
        a=i*math.pi/6;d=np.array((math.sin(a),math.cos(a)));l=.20 if i%3==0 else .12;M.balken(f.p(*(d*r*(.93-l)),.062),f.p(*(d*r*.93),.062),r*(.075 if i%3==0 else .05),.012,hoch=f.w,layer='eisen',tint=SCHWARZ,fase=0,ohne='w')
def zeiger(M,l,br):                                       # Uhrzeiger, zeigt nach oben, dreht um die z-Achse
    f=F((0,0,0),(1,0,0),UP);platte(M,f,Polygon([(-br/2,-l*.16),(br/2,-l*.16),(br*.75,l*.55),(0,l),(-br*.75,l*.55)]),-.008,.008,'eisen',SCHWARZ);M.dreh((0,0,-.01),[(0,0),(br*.9,0),(br*.9,.03),(0,.034)],10,'eisen',SCHWARZ,achse=(0,0,1))
def glocke_(M,r=.40):M.dreh((0,-r*1.75,0),[(r*1.0,0),(r*.97,r*.10),(r*.74,r*.50),(r*.62,r*1.15),(r*.46,r*1.50),(r*.12,r*1.66),(0,r*1.68)],18,'kupfer',(.78,.58,.28),extra=BLANK);M.dreh((0,-r*1.95,0),[(0,0),(.05,.02),(.06,.10),(.02,.16),(.015,.6)],8,'eisen',EIS)
def nische(M,f,u,v,b,h,s=.22,tief=.62,ton=(.30,.06,.06),holz=GRUENL,spr=3):     # tiefes Schaufenster ohne Glas: man sieht die Ware wirklich; liefert Rahmen auf dem Boden der Auslage, Mitte vorn
    o=bogen(u,v,b,h,s,10);M.leibung(f,o,-.30,-tief,'putz',np.array(ton)*1.1,teil=.6);M.flaeche(f,o,'putz',ton,raster=.6,w=-tief);M.kasten(f,u-b/2-.12,u+b/2+.12,v-.10,v+.016,-.30,.16,'lack',holz,fase=.012,ohne='w',teil=1.2);M.quad(f.p(u-b/2,v+.004,-.05),f.p(u+b/2,v+.004,-.05),f.p(u+b/2,v+.004,-tief),f.p(u-b/2,v+.004,-tief),'putz',(.62,.58,.50),teil=.5)
    r=o.difference(bogen(u,v,b-.14,h-.07,max(.05,s-.03),10));M.flaeche(f,r,'lack',holz,raster=1.2,w=-.10);M.leibung(f,bogen(u,v,b-.14,h-.07,max(.05,s-.03),10),-.10,-.16,'lack',np.array(holz)*.8,teil=.8)
    for i in range(1,spr):x=u-b/2+b*i/spr;M.kasten(f,x-.022,x+.022,v,v+h-s*.35,-.15,-.10,'lack',holz,ohne='wvV')
    M.kasten(f,u-b/2,u+b/2,v+h*.68-.02,v+h*.68+.02,-.15,-.10,'lack',holz,ohne='wuU');return f.ab(u,v+.004,-.33)
def haenger(M,q,poly,layer,ton,d=.05,extra=0):platte(M,q,poly,-d/2,d/2,layer,ton,extra=extra)   # frei haengendes Zeichen, von beiden Seiten gleich
def vitrine(M,f,b=1.0,t=.6,h=.92,g=.34,holz=(.36,.20,.13),tuch=(.30,.03,.05)):           # Schaukasten auf Holzsockel, Ursprung Mitte Boden; liefert Rahmen auf dem Tuch
    M.kasten(f,-b/2+.04,b/2-.04,0,.08,-t/2+.04,t/2-.04,'planken',np.array(holz)*.6);M.kasten(f,-b/2,b/2,.08,h,-t/2,t/2,'planken',np.array(holz)*2.2,fase=.012,ohne='v',teil=1.);M.kasten(f,-b/2-.03,b/2+.03,h-.05,h,-t/2-.03,t/2+.03,'planken',np.array(holz)*2.8,fase=.010)
    [M.kasten(f,x-b*.20,x+b*.20,.20,h-.14,t/2,t/2+.012,'planken',np.array(holz)*1.7,fase=.006,ohne='w') for x in (-b/4,b/4)];M.kasten(f,-b/2+.03,b/2-.03,h,h+.03,-t/2+.03,t/2-.03,'putz',tuch,fase=.006,ohne='v')
    K=[(x*(b/2-.01),z*(t/2-.01)) for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))]                 # Messingkanten der Glashaube (Glas ist nur angedeutet)
    for (x,z),(x2,z2) in zip(K,K[1:]+K[:1]):M.rohr([f.p(x,h,z),f.p(x,h+g,z)],.009,'kupfer',MESS,n=5,extra=BLANK);M.rohr([f.p(x,h+g,z),f.p(x2,h+g,z2)],.009,'kupfer',MESS,n=5,extra=BLANK)
    return f.ab(0,h+.03,0)
def samtkissen(M,p,r=.12,ton=(.035,.05,.12)):M.dreh(p,[(0,0),(r*.92,.006),(r,.025),(r*.86,.05),(r*.35,.058),(0,.052)],18,'putz',ton)
def topf(M,p,r=.13,h=.13,ton=(1.05,.46,.24)):                                         # Kupfertopf mit zwei Griffen und Deckel daneben
    p=np.asarray(p,float);M.dreh(p,[(0,0),(r*.96,0),(r,.012),(r,h),(r*1.05,h+.006),(r*.95,h),(r*.93,.02),(0,.016)],26,'kupfer',ton,extra=BLANK);[M.rohr([p+v3(s*r,h*.72,-.035),p+v3(s*(r+.045),h*.78,-.03),p+v3(s*(r+.045),h*.78,.03),p+v3(s*r,h*.72,.035)],.007,'kupfer',MESS,n=6,extra=BLANK) for s in (-1,1)]
def au_rahmen(B,u,v,w,g):c,s=math.cos(math.radians(g)),math.sin(math.radians(g));return F(B.p(u,v,w),B.u*c+B.w*s,UP)
def aufkleber(M,f,u,w,b,text):                                                       # kleines Kaertchen, das schraeg steht
    q=F(f.p(u,0,w),f.u,UP*.8-f.w*.6);M.kasten(q,-b/2,b/2,0,b*.62,-.003,.003,'putz',(1.5,1.44,1.28));[schrift(M,q,t_,0,b*(.42-.20*i),b*.105,'putz',(.08,.06,.05),w=.004,d=.0006,font='LiberationSans-Bold') for i,t_ in enumerate(text)]
def flansch(M,p,d,r,b=.10,ton=(.40,.36,.34)):M.dreh(np.asarray(p,float)-ein(np.asarray(d,float))*b/2,[(r,0),(r+.10,0),(r+.10,b),(r,b)],18,'eisen',ton,achse=ein(np.asarray(d,float)),glatt=False)
def dickrohr(M,P,r,ton=STAUB,layer='rost',n=16,fl=True):
    M.rohr(P,r,layer,ton,n=n)
    if fl:[flansch(M,p,np.asarray(q)-np.asarray(p),r) for p,q in zip(P,P[1:])];flansch(M,P[-1],np.asarray(P[-1])-np.asarray(P[-2]),r)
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
        r=np.random.default_rng(int(voll)+4);X=np.linspace(-.90,.90,9);Z=np.linspace(-.66,.66,7);H=np.array([[1.16+.26*(1-(z/.66)**2)*(1-(x/.9)**4)+r.uniform(-.05,.05) for z in Z] for x in X]);H[:,[0,-1]]=1.18;H[[0,-1]]=1.18;au.haut(M,[[f.p(x,H[i,j],z) for j,z in enumerate(Z)] for i,x in enumerate(X)],'salzfels',(1.25,.72,.68),mitte=f.p(0,.6,0))
        for _ in range(26):x,z=r.uniform(-.75,.75),r.uniform(-.52,.52);s=r.uniform(.09,.20);salzwuerfel(M,zufallsrahmen(r,f.p(x,1.20+.24*(1-(z/.66)**2)*(1-(x/.9)**4),z),UP,.6),s*.6,s*.6*r.uniform(.7,1.2),s*.6,np.array((ROSA,HELLROSA,KLAR)[int(r.integers(3))])*r.uniform(.8,1.1))
def stossluecke(M,x,y,z,s):                                                           # Gleisende mit Bremsbock (s = Richtung der Luecke)
    f=F((x,y,z),(s,0,0),UP);[M.balken(f.p(-.55,.10,e*SPUR),f.p(.25,.85,e*SPUR),.10,.10,layer='stahl',tint=(.75,.09,.05),fase=0) for e in (-1,1)];M.kasten(f,.18,.34,.70,.98,-.72,.72,'balken',(1.35,1.2,1.05),fase=.02);[M.kasten(f,.342,.350,.72,.96,-.66+i*.44,-.44+i*.44,'putz',(1.0,.10,.05),ohne='w') for i in range(3)]
def glattes_rauschen(q,n,m,k):                                                       # kleines weiches Zufallsfeld n x m
    a=cv2.resize(q.normal(size=(max(2,n//k+2),max(2,m//k+2))).astype(np.float32),(m,n),interpolation=cv2.INTER_CUBIC);return a/max(1e-6,a.std())
def gewoelbe(M,St,r,hw,layer,ton,rau=0.,seed=1,loch=None,n=14,teil=None):              # Tonne aus Ringen: St = [(Mitte,Richtung)], hw = Hoehe der geraden Wand; Innenseite sichtbar. loch = (i0,i1,j0,j1) ausgelassene Felder
    q=np.random.default_rng(seed);pr=[(-r,-.06),(-r,hw*.36),(-r,hw*.70)]+[(-r*math.cos(t),hw+r*math.sin(t)) for t in np.linspace(0,math.pi,n)]+[(r,hw*.70),(r,hw*.36),(r,-.06)];m=len(pr);k=len(St);R1=glattes_rauschen(q,k,m,3)*rau+glattes_rauschen(q,k,m,1)*rau*.55 if rau else np.zeros((k,m))
    G=np.zeros((k,m,3));bog=np.concatenate([[0],np.cumsum([math.dist(a,b) for a,b in zip(pr,pr[1:])])]);lauf=np.concatenate([[0],np.cumsum([np.linalg.norm(b[0]-a[0]) for a,b in zip(St,St[1:])])]);R1=R1*np.clip((np.minimum(lauf,lauf[-1]-lauf)-.6)/1.2,0,1)[:,None]   # an beiden Enden glatt, damit am Uebergang keine Ritze bleibt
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
def raufe(M,x,y,z,g):                                                                # Heuraufe
    f=rahmen(x,y,z,g);h=(.95,.78,.64);[M.balken(f.p(a,0,c),f.p(a*.96,1.15,c*.35),.08,.08,tint=h) for a in (-.95,.95) for c in (-.5,.5)];[M.balken(f.p(-1.,v,c),f.p(1.,v,c),.06,.08,tint=h) for v,c in ((.55,-.30),(.55,.30),(1.12,-.42),(1.12,.42))];[M.rohr([f.p(-.9+i*.2,.55,s*.12),f.p(-.9+i*.2,1.12,s*.42)],.016,'balken',h,n=5) for i in range(10) for s in (-1,1)];haufen(M,*f.p(0,.62,0),.62,.62,'putz',(1.15,.85,.32),6,flach=.9);[M.kasten(f,-.85,.85,.6,1.0,-.24,.24,'putz',(1.1,.82,.30),fase=.1)]
def trog(M,x,y,z,g,l=2.2):                                                          # Steintrog mit Wasser und Pumpe
    f=rahmen(x,y,z,g);st=STEIN*.75;M.kasten(f,-l/2,l/2,-.1,.52,-.42,.42,'quader',st,fase=.03,ohne='v');[M.kasten(f,a,b,.50,.58,c,d,'quader',st) for a,b,c,d in ((-l/2,l/2,.30,.42),(-l/2,l/2,-.42,-.30),(-l/2,-l/2+.12,-.30,.30),(l/2-.12,l/2,-.30,.30))];M.quad(f.p(-l/2+.12,.545,.30),f.p(l/2-.12,.545,.30),f.p(l/2-.12,.545,-.30),f.p(-l/2+.12,.545,-.30),'kiesel',(.40,.47,.47),extra=WASSER);M.dreh(f.p(-l/2-.35,0,0),[(.12,0),(.10,.05),(.07,.10),(.07,1.05),(.09,1.08),(.05,1.18),(0,1.2)],10,'eisen',(.16,.30,.22));M.rohr([f.p(-l/2-.35,.82,0),f.p(-l/2-.10,.84,0),f.p(-l/2+.06,.78,0),f.p(-l/2+.10,.68,0)],.032,'eisen',(.16,.30,.22),n=7);M.rohr([f.p(-l/2-.35,1.12,0),f.p(-l/2-.62,1.05,0),f.p(-l/2-.82,.70,0)],.016,'eisen',EIS,n=5)
def stahlzaun(M,p,boden,h=1.15,pf=2.6,tor=None):                                        # verzinkter Weidezaun: silbergraue Rohre mit grauen Flecken
    zk=np.array((.50,.53,.565));r=np.random.default_rng(8);Z=[]
    for (x0,z0),(x1,z1) in zip(p,p[1:]):
        n=max(1,round(math.dist((x0,z0),(x1,z1))/pf))
        for i in range(n):
            a,b=[(x0+(x1-x0)*t,z0+(z1-z0)*t) for t in (i/n,(i+1)/n)];A,B=v3(a[0],boden(*a),a[1]),v3(b[0],boden(*b),b[1]);M.rohr([A-UP*.2,A+UP*(h+.06)],.038,'putz',zk*r.uniform(.85,1.15),n=8);M.dreh(A+UP*(h+.05),[(.046,0),(.046,.03),(0,.045)],8,'putz',zk)
            if tor!=(len(Z)):[M.rohr([A+UP*v,B+UP*v],.024,'putz',zk*r.uniform(.85,1.15),n=7) for v in (h-.03,h*.66,h*.33)]
            Z.append((A,B))
    A=v3(p[-1][0],boden(*p[-1]),p[-1][1]);M.rohr([A-UP*.2,A+UP*(h+.06)],.038,'putz',zk,n=8);return Z
def stelle(M,fn,x,y,z,g=0.,*a,**k):                                                  # im Ursprung gebautes Teil aufstellen, g = Drehung um die Hochachse wie im Spiel (Grad)
    n=Netz();n.rng=M.rng;n.trocken=M.trocken;fn(n,*a,**k);c,s=math.cos(math.radians(g)),math.sin(math.radians(g));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);o=np.array([x,y,z])
    for i in range(len(n.P)):M.P.append(np.asarray(n.P[i])@R.T+o);M.N.append(np.asarray(n.N[i])@R.T);M.UV.append(n.UV[i]);M.L.append(n.L[i]);M.T.append(n.T[i]);M.X.append(n.X[i]);M.Z.append(n.Z[i]);M.I.append(n.I[i]+M.n)
    M.n+=n.n
def tafel(M,f,u,v,text,ton,b=.72):q=f.ab(u,v,.03);M.rohr([q.p(-.22,.12,0),q.p(0,.30,0),q.p(.22,.12,0)],.006,'putz',(.74,.60,.40),n=4);M.kasten(q,-b/2,b/2,-.13,.13,-.01,.015,'lack',ton,fase=.01);schrift(M,q,text,0,0,.085,'putz',(1.6,1.5,1.3),w=.015,d=.004,font='LiberationSans-Bold')   # Schild an einer Schnur
def tafel_frei(M,x,y,z,g,zeilen,b=1.1,ton=(.55,.42,.05),h=1.25):                      # kleine Blechtafel am Pfosten
    f=rahmen(x,y,z,g);M.rohr([f.p(0,-.2,0),f.p(0,h+.18,0)],.03,'eisen',(.42,.42,.44),n=7);n=len(zeilen);k=.10+.13*n;M.kasten(f,-b/2,b/2,h-k/2,h+k/2,.03,.05,'lack',ton,fase=.008)
    [schrift(M,f,t,0,h+(n-1)*.065-i*.13,min(.085,(b-.12)/max(.1,au.breite(t,'LiberationSans-Bold'))),'putz',(.05,.05,.05),w=.05,d=.004,font='LiberationSans-Bold') for i,t in enumerate(zeilen)]
def absperrung(M,P,boden,h=.95):                                                      # Pfosten mit rot-weisser Kette
    P=[v3(x,boden(x,z),z) for x,z in P]
    for p in P:M.dreh(p,[(.17,0),(.17,.04),(.05,.08),(.035,.10),(.035,h),(.06,h+.02),(.045,h+.10),(0,h+.12)],10,'lack',(.75,.05,.03))
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);n=max(4,int(L/.14));q=[a*(1-t)+b*t+UP*(h-.06-4*.16*t*(1-t)) for t in np.linspace(0,1,n+1)]
        for i in range(n):M.rohr([q[i]*.92+q[i+1]*.08,q[i]*.08+q[i+1]*.92],.022,'lack',(.80,.05,.03) if i%2 else (1.45,1.42,1.35),n=5)
def picknicktisch(M,x,y,z,g,ton=(1.3,1.1,.88)):
    f=rahmen(x,y,z,g);t=np.array(ton);[M.kasten(f,-.95,.95,.72,.765,-.375+i*.152,-.235+i*.152,'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for i in range(5)]
    for s in (-1,1):[M.kasten(f,-.95,.95,.43,.47,min(s*a,s*(a+.135)),max(s*a,s*(a+.135)),'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for a in (.60,.745)];q=F(f.p(s*.68,0,0),-f.w if s>0 else f.w,UP);[M.balken(q.p(e*.72,0,0),q.p(e*.24,.72,0),.09,.05,hoch=q.w,tint=t*.85) for e in (-1,1)];M.balken(q.p(-.84,.39,.05),q.p(.84,.39,.05),.05,.10,tint=t*.85)
def korb(M,x,y,z,g=0,s=1.,voll='apfel',n=20,ringe=6): # geflochtener Korb mit Henkel: helle und dunkle Felder, abwechselnd vor- und zurueckgesetzt
    q=np.random.default_rng(int(abs(x*7+z*13)*10));a=math.radians(g);c_,s_=math.cos(a),math.sin(a);o=v3(x,y,z);welt=lambda X,Y,Z:o+s*v3(X*c_-Z*s_,Y,X*s_+Z*c_)
    def p(i,t,d=0.,m=n):w=2*math.pi*i/m;r=.74+.26*t**.8;return welt(math.cos(w)*(.25*r+d),t*.19,math.sin(w)*(.19*r+d))
    for j in range(ringe):
        for i in range(n):h=(i+j)%2;d=.0035 if h else -.0035;t0,t1=j/ringe,(j+1)/ringe;M.quad(p(i+1,t0,d),p(i,t0,d),p(i,t1,d),p(i+1,t1,d),'putz',np.array((.54,.355,.165) if h else (.33,.205,.095))*q.uniform(.85,1.12))
    for i in range(10):M.quad(p(i,.5,-.012,10),p(i+1,.5,-.012,10),p(i+1,1,-.012,10),p(i,1,-.012,10),'putz',(.20,.125,.06))
    M.rohr([p(i,1.,0.,16) for i in range(17)],.0115*s,'putz',(.48,.31,.145),n=5);M.rohr([p(i,.02,.002,16) for i in range(17)],.009*s,'putz',(.42,.27,.13),n=4);M.rohr([welt(0,.17+.26*math.sin(t),-.19*math.cos(t)) for t in np.linspace(0,math.pi,11)],.011*s,'putz',(.44,.285,.13),n=5)
    M.dreh(o,[(.165*s,.125*s),(0,.135*s)],10,'putz',(.10,.065,.04))
    if voll=='holz':
        for i in range(9):w=q.uniform(-.35,.35);X,Z=q.uniform(-.05,.05),(i%5-2)*.055;l=q.uniform(.17,.23);h=.155+.045*(i//5)+q.uniform(0,.01);M.rohr([welt(X-math.cos(w)*l,h,Z-math.sin(w)*l),welt(X+math.cos(w)*l,h+q.uniform(-.01,.02),Z+math.sin(w)*l)],.024*s,'rinde',(1.05,.9,.78),n=6)
    else:
        for i in range(13):
            w,r=(i*2.4,.155*math.sqrt((i+.5)/9)) if i<9 else (i*1.6,.06);T_=dict(apfel=(.62,.07,.045) if i%3 else (.45,.50,.10),kohle=(.045,.043,.045),brot=(.70,.40,.15))[voll];kugel(M,welt(math.cos(w)*r*1.2,.165+.058*(i>8),math.sin(w)*r*.9),(.044 if voll!='kohle' else q.uniform(.034,.05))*s,'putz',np.array(T_)*q.uniform(.85,1.15),n=7 if voll!='kohle' else 5,extra=LACK if voll=='apfel' else 0,flach=.88)
def dauben(M,o,prof,n,ton,g=0.,innen=0.,fuge=.0035): # Gefaess aus Brettern: Profil [(r,h)...], jedes Brett fuer sich, Fugen dunkel hinterlegt
    q=np.random.default_rng(int(abs(o[0]*7+o[2]*13)*10));t=np.array(ton);p=lambda r,h,a:o+v3(math.cos(a)*r,h,math.sin(a)*r);L=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(prof,prof[1:])])]
    for i in range(n):
        a,b=g+2*math.pi*i/n,g+2*math.pi*(i+1)/n;m=(a+b)/2;f=t*q.uniform(.78,1.18);u=q.random()*3;v=q.random()*3;P=[];N=[];U=[];I=[];k=3
        for j,(r,h) in enumerate(prof):
            r0,h0=prof[max(0,j-1)];r1,h1=prof[min(len(prof)-1,j+1)];d=ein(v3(h1-h0,-(r1-r0),0))
            for w,e in ((a+fuge/r,0.),(m,.0022),(b-fuge/r,0.)):P.append(p(r+e,h,w));z=m+(w-m)*1.25;N.append(v3(math.cos(z)*d[0],d[1],math.sin(z)*d[0]));U.append((u+(w-m)*r,v-L[j]))
        for j in range(len(prof)-1):
            for e in range(k-1):c=j*k+e;I+=[c,c+k,c+1,c+1,c+k,c+k+1]
        M.add(P,N,U,I,'planken',f)
        if innen:r,h=prof[-1];M.quad(p(r+.001,h,a),p(r-innen,h,a),p(r-innen,h,b),p(r+.001,h,b),'planken',f*1.1)
    M.dreh(o,[(r-.006,h) for r,h in prof],n,'putz',(.05,.035,.022))
def reifen(M,o,r0,h0,r1,h1,n=20,ton=(.62,.60,.60)):M.dreh(o,[(r0,h0),(r0+.007,h0),(r1+.007,h1),(r1,h1)],n,'eisen',ton,glatt=False)
def fass(M,x,y,z,g=0.,s=1.,ton=(.80,.50,.27)):           # Holzfass mit vier Eisenreifen, der Deckel liegt etwas tiefer
    o=v3(x,y,z);H=.86*s;R=lambda t:(.262+.070*(1-(2*t-1)**2))*s;pr=[(R(t),H*t) for t in (0,.12,.3,.5,.7,.88,1)];dauben(M,o,pr,16,ton,math.radians(g),innen=.022*s)
    for t in (.035,.25,.75,.965):h=.021/.86;reifen(M,o,R(t-h),H*(t-h),R(t+h),H*(t+h))
    r=R(1)-.022*s;h=H-.030*s;q=math.radians(g);f=F(o+v3(0,h,0),v3(math.cos(q),0,math.sin(q)),v3(math.sin(q),0,-math.cos(q)));M.dreh(o,[(r,H),(r,h)],16,'planken',np.array(ton)*.55)
    for i in range(5):a,b=-r+i*2*r/5+.002,-r+(i+1)*2*r/5-.002;M.flaeche(f,Point(0,0).buffer(r,8).intersection(Box(a,-r,b,r)),'planken',np.array(ton)*M.rng.uniform(.85,1.2),raster=9,off=(M.rng.random()*2,M.rng.random()*2),rueck=False)
def eimer(M,x,y,z,g=0.,s=1.,ton=(1.0,.70,.42),voll=True): # Holzeimer mit Buegel, halb voll Wasser
    o=v3(x,y,z);H=.31*s;R=lambda t:(.118+.040*t)*s;q=math.radians(g);dauben(M,o,[(R(t),H*t) for t in (0,.33,.67,1)],12,ton,q,innen=.013*s,fuge=.002);[reifen(M,o,R(a),H*a,R(b),H*b,14) for a,b in ((.12,.20),(.76,.84))]
    r=R(1)-.013*s;M.dreh(o,[(r,H),(R(.72)-.013*s,H*.72)],12,'planken',np.array(ton)*.6);M.dreh(o,[(R(.74)-.012*s,H*.74),(0,H*.74)],12,'putz',(.10,.12,.13),extra=LACK)
    c,d=math.cos(q),math.sin(q);[M.kasten(F(o+v3(c*R(1)*e,H,d*R(1)*e),v3(-d,0,c)*e,UP),-.022,.022,-.03,.045,-.010,.006,'planken',np.array(ton)*.95,fase=.004) for e in (-1,1)]
    M.rohr([o+v3(c*R(1)*math.cos(t),H+.022+math.sin(t)*.045*s,d*R(1)*math.cos(t))+v3(-d,0,c)*math.sin(t)*.125*s for t in np.linspace(0,math.pi,9)],.0045*s,'eisen',(.5,.5,.5),n=5)
def zaun(M,p,boden,h=1.0,ton=(1.15,1.0,.86),d=.17):   # Lattenzaun entlang von Punkten (x,z)
    p=[np.array(q,float) for q in p]
    for a,b in zip(p,p[1:]):
        L=np.hypot(*(b-a));n=max(1,round(L/1.9));o=lambda t,k=0:v3(a[0]+(b[0]-a[0])*t,boden(*(a+(b-a)*t))+k,a[1]+(b[1]-a[1])*t);u=ein(v3(b[0]-a[0],0,b[1]-a[1]));w=np.cross(u,UP)
        for i in range(n+1):M.balken(o(i/n,-.3),o(i/n,h+.08),.10,.10,tint=np.array(ton)*.85) if M.neu(o(i/n)) else M.rng.random(3)
        for i in range(n):[M.balken(o(i/n,k),o((i+1)/n,k),.035,.08,tint=np.array(ton)*.9,fase=0) for k in (.28,h-.22)]
        for i in range(int(L/d)):c=o((i+.5)*d/L)+w*.035;k=h*M.rng.uniform(.93,1.04);f=F(c,u,UP);M.kasten(f,-.045,.045,.06,k-.07,-.012,.012,'planken_grau',np.array(ton)*M.rng.uniform(.8,1.1),ohne='vV');M.add([f.p(-.045,k-.07,.012),f.p(.045,k-.07,.012),f.p(0,k,.012),f.p(-.045,k-.07,-.012),f.p(.045,k-.07,-.012),f.p(0,k,-.012)],[f.w]*3+[-f.w]*3,[(0,0),(.09,0),(.045,-.07)]*2,[0,1,2,4,3,5],'planken_grau',ton)
def truhe(M,teil='unten'):                      # Schatztruhe im Ursprung (Front +z), Deckel dreht um die hintere obere Kante
    f=F((0,0,0),(1,0,0),UP);h=(.95,.72,.55)
    if teil=='unten':
        for i in range(3):v=.04+i*.155;[M.kasten(f,-.42,.42,v,v+.15,a,b,'planken',h,fase=.006) for a,b in ((.23,.26),(-.26,-.23))];[M.kasten(f,a,b,v,v+.15,-.23,.23,'planken',np.array(h)*.9,fase=.004) for a,b in ((-.42,-.39),(.39,.42))]
        M.kasten(f,-.40,.40,.02,.06,-.24,.24,'planken',np.array(h)*.5);[M.kasten(f,s*.30-.035,s*.30+.035,.0,.51,-.272,.272,'kupfer',MESS,fase=.004,extra=BLANK,ohne='vV') for s in (-1,1)];M.kasten(f,-.075,.075,.34,.50,.26,.285,'kupfer',MESS,fase=.008,extra=BLANK);[kugel(M,f.p(x,.40+y,z_),.035,'putz',(1.6,1.15,.25),n=6,extra=LEUCHT) for x,y,z_ in ((-.2,.0,.05),(-.06,.02,-.06),(.08,.0,.06),(.2,.02,-.04),(.0,.05,.02))];M.quad(f.p(-.39,.40,.23),f.p(.39,.40,.23),f.p(.39,.40,-.23),f.p(-.39,.40,-.23),'putz',(1.3,.85,.15),extra=LEUCHT)
    else:                                         # Ursprung = Scharnier hinten oben
        n=9;P=lambda t,r,x:v3(x,.17*math.sin(t)*r/.26*1.05,.26-math.cos(t)*r)
        for i in range(n):a,b=math.pi*i/n,math.pi*(i+1)/n;q=[P(a,.265,.42),P(a,.265,-.42),P(b,.265,-.42),P(b,.265,.42)];M.quad(*q,'planken',h);M.quad(*[P(t,.235,x) for t,x in ((a,-.40),(a,.40),(b,.40),(b,-.40))],'planken',np.array(h)*.6);[M.quad(P(a,.275,s*.30+.035),P(a,.275,s*.30-.035),P(b,.275,s*.30-.035),P(b,.275,s*.30+.035),'kupfer',MESS,extra=BLANK) for s in (-1,1)]
        for s in (-1,1):q=[P(math.pi*i/n,.265,s*.42) for i in range(n+1)];M.add(q,(s,0,0),[(p[2],-p[1]) for p in q],sum([[0,i+1,i] if s>0 else [0,i,i+1] for i in range(1,n)],[]),'planken',np.array(h)*.9);M.add(q[::-1],(-s,0,0),[(p[2],-p[1]) for p in q],sum([[0,i+1,i] if s>0 else [0,i,i+1] for i in range(1,n)],[]),'planken',np.array(h)*.6)
def moebel(M,f,u0,u1,v0,v1,t,ton,front=2,layer='lack',griff=True):   # Schrankkorpus an der Wand (f = Wandebene) mit Tueren
    M.kasten(f,u0,u1,v0,v1,0,t,layer,np.array(ton)*.9,fase=.010,ohne='w');b=(u1-u0)/front
    for i in range(front):
        a=u0+b*i;M.kasten(f,a+.02,a+b-.02,v0+.03,v1-.03,t,t+.018,layer,ton,fase=.006,ohne='w')
        if griff:x=a+b-.07 if i%2==0 else a+.07;M.rohr([f.p(x,(v0+v1)/2-.07,t+.018),f.p(x,(v0+v1)/2-.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.018)],.007,'eisen',FARBE['chrom'],n=5,extra=BLANK)
