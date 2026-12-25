# Kleinteile von Erzberg: Blumenlore, Bahnuebergang, Schweissplatz, Ladebuehne, Schrottzaun, Waescheleine, Stand mit neuen Dingen aus Altmetall ...
from revier import *
kugel=ot.kugel
def stelle(M,fn,x,y,z,g=0.,*a,**k):                                                  # im Ursprung gebautes Teil aufstellen, g = Drehung um die Hochachse wie im Spiel (Grad)
    n=Netz();n.rng=M.rng;fn(n,*a,**k);c,s=math.cos(math.radians(g)),math.sin(math.radians(g));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);o=np.array([x,y,z])
    for i in range(len(n.P)):M.P.append(np.asarray(n.P[i])@R.T+o);M.N.append(np.asarray(n.N[i])@R.T);M.UV.append(n.UV[i]);M.L.append(n.L[i]);M.T.append(n.T[i]);M.X.append(n.X[i]);M.I.append(n.I[i]+M.n)
    M.n+=n.n
def tafel(M,f,u,v,text,ton,b=.72):q=f.ab(u,v,.03);M.rohr([q.p(-.22,.12,0),q.p(0,.30,0),q.p(.22,.12,0)],.006,'putz',(.74,.60,.40),n=4);M.kasten(q,-b/2,b/2,-.13,.13,-.01,.015,'lack',ton,fase=.01);schrift(M,q,text,0,0,.085,'putz',(1.6,1.5,1.3),w=.015,d=.004,font='LiberationSans-Bold')   # Schild an einer Schnur
def tafel_frei(M,x,y,z,g,zeilen,b=1.1,ton=(.55,.42,.05),h=1.25):                      # kleine Blechtafel am Pfosten
    f=rahmen(x,y,z,g);M.rohr([f.p(0,-.2,0),f.p(0,h+.18,0)],.03,'eisen',(.42,.42,.44),n=7);n=len(zeilen);k=.10+.13*n;M.kasten(f,-b/2,b/2,h-k/2,h+k/2,.03,.05,'lack',ton,fase=.008)
    [schrift(M,f,t,0,h+(n-1)*.065-i*.13,min(.085,(b-.12)/max(.1,au.breite(t,'LiberationSans-Bold'))),'putz',(.05,.05,.05),w=.05,d=.004,font='LiberationSans-Bold') for i,t in enumerate(zeilen)]
# ---------- Bahn ----------
def andreaskreuz(M,x,y,z,g):
    f=rahmen(x,y,z,g);M.dreh((x,y,z),[(.06,-.2),(.06,2.62),(0,2.66)],9,'lack',(1.4,1.38,1.3));from_=lambda a:[(math.cos(a)*s*.62-math.sin(a)*t*.075,2.25+math.sin(a)*s*.62+math.cos(a)*t*.075) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i,a in enumerate((.72,-.72)):
        p=Polygon(from_(a));p=p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]);platte(M,f,p,.065+i*.022,.085+i*.022,'lack',(1.45,1.42,1.35))
        for s in (-1,1):q=Polygon([(math.cos(a)*s*k-math.sin(a)*t*.076,2.25+math.sin(a)*s*k+math.cos(a)*t*.076) for k,t in ((.40,-1),(.62,-1),(.62,1),(.40,1))]).buffer(0);M.flaeche(f,q,'lack',(.75,.05,.03),raster=9,w=.087+i*.022)
def uebergang(M,x,z,y,br=2.6):                                                       # Bohlen zwischen den Schienen (Gleis laeuft laengs x), dazu zwei Andreaskreuze
    f=F((x,y,z),(1,0,0),UP);t=(1.0,.92,.84)
    for a,b_ in ((-SPUR+.07,SPUR-.07),(SPUR+.05,1.45),(-1.45,-SPUR-.05)):M.kasten(f,-br/2,br/2,-.06,.125,a,b_,'planken_grau',t,fase=.01,ohne='v',quer=True,teil=1.)
    andreaskreuz(M,x+br/2+.5,y-.05,z+1.9,90);andreaskreuz(M,x-br/2-.5,y-.05,z-1.9,270)
def telegraf(M,P,boden,h=6.2):                                                       # Holzmasten mit zwei Draehten entlang der Bahn; liefert die Mastspitzen
    K=[]
    for i,(x,z) in enumerate(P):
        a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)];d=ein(v3(b[0]-a[0],0,b[1]-a[1]));q=ein(np.cross(d,UP));o=v3(x,boden(x,z),z);M.dreh(o,[(.13,-.4),(.12,1.),(.095,h),(0,h+.05)],8,'balken',(.95,.85,.75));M.balken(o+UP*(h-.45)-q*.75,o+UP*(h-.45)+q*.75,.10,.12,tint=(.8,.7,.62));E=[]
        for s in (-1,1):c=o+UP*(h-.39)+q*s*.62;M.dreh(c,[(.022,0),(.022,.08),(.055,.09),(.05,.15),(.03,.19),(0,.2)],8,'putz',(1.5,1.5,1.42),extra=LACK);E.append(c+UP*.16)
        K.append(E)
    for A,B in zip(K,K[1:]):
        for a,b in zip(A,B):M.rohr([a*(1-t)+b*t-UP*(4*.55*t*(1-t)) for t in np.linspace(0,1,8)],.014,'eisen',(.22,.22,.23),n=3)
    return [e[0]+UP*.3 for e in K]
def blumenlore(M,x,y,z,g):                                                           # ausgediente Lore voller Blumen auf einem Stueck Gleis
    a=math.radians(g);d=v3(math.cos(a),0,-math.sin(a));o=v3(x,y,z);erzgleis(M,[(*(o-d*1.5)[[0,2]],y-.06),(*(o+d*1.5)[[0,2]],y-.06)]);stelle(M,erzwagen,x,y+.08,z,g,voll=False);q=M.rng;f=F(o+UP*.08,d,UP);G=[[f.p(-.88+1.76*i/6,1.13+.10*math.sin(math.pi*i/6)*math.sin(math.pi*j/4),-.60+1.2*j/4) for j in range(5)] for i in range(7)];haut(M,G,'weg',(.45,.42,.40),mitte=f.p(0,.2,0));C=((1.5,.12,.08),(1.6,.35,.45),(1.5,1.4,1.3),(1.5,.85,.12))
    for i in range(46):u,w=q.uniform(-.84,.84),q.uniform(-.60,.60);kugel(M,f.p(u,1.26+q.uniform(-.03,.08),w),q.uniform(.08,.13),'wiese',np.array(ot.LAUB)*q.uniform(.8,1.3),n=5)
    for i in range(70):u,w=q.uniform(-.86,.86),q.uniform(-.62,.62);kugel(M,f.p(u,1.36+q.uniform(-.04,.08),w),q.uniform(.030,.050),'putz',C[int((u+.86)/.44)%4],n=4)
def haldenkipper(M,x,y,z,g):                                                          # Gleisende auf der Halde: ein Wagen steht gekippt am Prellbock, unten liegt frischer Abraum
    a=math.radians(g);d=v3(math.cos(a),0,-math.sin(a));o=v3(x,y,z);erzgleis(M,[(*(o-d*5.6)[[0,2]],y),(*(o+d*1.6)[[0,2]],y)]);stelle(M,erzwagen,*(o-d*2.6+UP*.14),g);f=F(o+d*1.7,ein(np.cross(d,UP)),UP);[M.balken(f.p(s*.55,-.4,-.05),f.p(s*.55,1.0,-.05),.16,.16,tint=(.8,.68,.58)) for s in (-1,1)];M.balken(f.p(-.8,.72,-.10),f.p(.8,.72,-.10),.20,.22,tint=(1.,.86,.74));stelle(M,erzwagen,*(o-d*.1+UP*.14),g,voll=False)
def ladebuehne(M,x,y,z,g):                                                            # im Kessel: Buehne aus Balken mit Rutsche, hier faellt das Erz in die Wagen (Rutsche zeigt nach f.w)
    f=rahmen(x,y,z,g);h=(.92,.78,.66);[M.balken(f.p(u,-.4,w),f.p(u,2.5 if w<-1 else 2.1,w),.20,.20,tint=h) for u in (-1.6,1.6) for w in (-3.2,-.9)];[M.balken(f.p(-1.8,2.05,w),f.p(1.8,2.05,w),.18,.20,tint=h) for w in (-3.2,-2.,-.9)];M.kasten(f,-1.8,1.8,2.14,2.22,-3.4,-.8,'planken_grau',(.95,.85,.76),fase=0,teil=1.2);[M.balken(f.p(u,.2,-.9),f.p(u,1.9,-3.1),.12,.12,tint=h) for u in (-1.6,1.6)]
    A=[f.p(s*.75,2.18,-.9) for s in (-1,1)]+[f.p(s*.48,1.52,.35) for s in (1,-1)];M.quad(A[0],A[1],A[2],A[3],'planken',(.75,.60,.50),teil=.8) if np.cross(A[1]-A[0],A[3]-A[0])[1]>0 else M.quad(A[1],A[0],A[3],A[2],'planken',(.75,.60,.50),teil=.8);M.quad(A[3]-UP*.05,A[2]-UP*.05,A[1]-UP*.05,A[0]-UP*.05,'planken',(.55,.45,.38),teil=.8);[M.balken(a+UP*.12,b+UP*.12,.05,.30,tint=h,ohne='') for a,b in ((A[0],A[3]),(A[1],A[2]))];haufen(M,*f.p(-.2,2.2,-2.2),1.15,.95,'halde',(.88,.62,.56),5,flach=1.)
    for i in range(14):q=M.rng;s=q.uniform(.10,.22);p=f.p(q.uniform(-1.2,1.2),2.24+q.uniform(.1,.6),-2.2+q.uniform(-.8,.9));M.kasten(F(p,(math.cos(i),.2,math.sin(i)),(.1,1,.2)),-s,s,-s*.6,s*.6,-s*.8,s*.8,'fels',np.array((.95,.70,.62))*q.uniform(.8,1.25),fase=.02,extra=ERZ if i%3==0 else 0)
def absperrung(M,P,boden,h=.95):                                                      # Pfosten mit rot-weisser Kette
    P=[v3(x,boden(x,z),z) for x,z in P]
    for p in P:M.dreh(p,[(.17,0),(.17,.04),(.05,.08),(.035,.10),(.035,h),(.06,h+.02),(.045,h+.10),(0,h+.12)],10,'lack',(.75,.05,.03))
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);n=max(4,int(L/.14));q=[a*(1-t)+b*t+UP*(h-.06-4*.16*t*(1-t)) for t in np.linspace(0,1,n+1)]
        for i in range(n):M.rohr([q[i]*.92+q[i+1]*.08,q[i]*.08+q[i+1]*.92],.022,'lack',(.80,.05,.03) if i%2 else (1.45,1.42,1.35),n=5)
def schweissplatz(M,x,y,z):                                                           # Thermit: zwei Schienenstuecke auf Kloetzen, Form aus Sand, Tiegel auf dem Dreibein, gluehendes Eisen laeuft in die Luecke
    o=v3(x,y,z);[M.kasten(F(o+v3(u,0,0),(1,0,0),UP),-.12,.12,-.05,.30,-.42,.42,'balken',(.85,.72,.62),fase=.02,ohne='v') for u in (-1.9,-.75,.75,1.9)]
    for u0,u1 in ((-2.3,-.02),(.02,2.3)):f=o+UP*.30;M.balken(f+v3(u0,.115,0),f+v3(u1,.115,0),.065,.045,layer='eisen',tint=(.95,.92,.90),fase=0);M.balken(f+v3(u0,.065,0),f+v3(u1,.065,0),.022,.07,layer='eisen',tint=(.5,.42,.38),fase=0);M.balken(f+v3(u0,.012,0),f+v3(u1,.012,0),.12,.024,layer='eisen',tint=(.5,.42,.38),fase=0)
    k=F(o,(1,0,0),UP);M.kasten(k,-.17,.17,.24,.56,-.20,.20,'putz_alt',(.98,.88,.72),fase=.02);[M.kasten(k,a,b,.27,.53,-.23,.23,'eisen',(.35,.33,.33),fase=.01) for a,b in ((-.21,-.17),(.17,.21))];M.kasten(k,-.05,.05,.555,.575,-.07,.07,'putz',(1.6,.62,.10),extra=GLUT);c=o+UP*1.02
    M.dreh(c,[(.05,0),(.09,.02),(.24,.42),(.27,.44),(.27,.50),(.22,.50),(.20,.42),(0,.36)],16,'eisen',(.42,.36,.34));M.dreh(c+UP*.40,[(.205,0),(.10,.05),(0,.06)],14,'putz',(1.6,.60,.10),extra=GLUT);M.rohr([c+UP*.02,c-UP*.20,c-UP*.45],[.030,.022,.020],'putz',(1.6,.78,.20),n=8,extra=GLUT)
    for a in (.5,2.6,4.7):d=v3(math.cos(a),0,math.sin(a));M.rohr([o+d*.72,c+d*.27+UP*.40],.020,'eisen',(.40,.38,.38),n=6)
    M.rohr([c+UP*.40+v3(math.cos(t)*.285,0,math.sin(t)*.285) for t in np.linspace(0,2*math.pi,17)],.016,'eisen',(.4,.38,.38),n=5);sc=o+v3(.55,0,.62);M.dreh(sc,[(0,0),(.20,0),(.24,.09),(.21,.09),(.18,.03),(0,.03)],14,'eisen',(.35,.32,.31));M.dreh(sc+UP*.035,[(.18,0),(.08,.03),(0,.035)],12,'putz',(1.2,.30,.05),extra=GLUT)
    q=o+v3(-1.35,0,.75);kiste(M,*q,14,.62,.42,.36,('halde',(1.7,1.8,1.55)));M.balken(o+v3(-2.0,.02,.95),o+v3(-1.1,.06,1.25),.035,.035,tint=(1.4,1.15,.85));return ru_(c+UP*.45)
ru_=lambda p:[round(float(v),3) for v in p]
def schweissnaht(M,x,y,z):                                                            # fertige Naht im Gleis: heller Wulst um beide Schienen
    for s in (-1,1):f=F((x,y,z+s*SPUR),(1,0,0),UP);M.kasten(f,-.055,.055,.015,.13,-.050,.050,'putz',(.62,.60,.60),fase=.025,extra=BLANK)
# ---------- Dorf ----------
def waescheleine(M,a,b,boden,saat=1):                                                 # Leine mit Hemden, Tuechern, Hosen
    q=np.random.default_rng(saat);A,B=v3(a[0],boden(*a),a[1]),v3(b[0],boden(*b),b[1]);d=ein(v3(b[0]-a[0],0,b[1]-a[1]));[(M.balken(p-UP*.3,p+UP*2.0,.09,.09,tint=(.95,.82,.70)),M.balken(p+UP*1.92-np.cross(d,UP)*.35,p+UP*1.92+np.cross(d,UP)*.35,.07,.07,tint=(.95,.82,.70))) for p in (A,B)];L=np.linalg.norm(B-A);s_=lambda t:A*(1-t)+B*t+UP*(1.95-4*.14*t*(1-t));M.rohr([s_(t) for t in np.linspace(0,1,9)],.010,'putz',(1.2,1.1,.9),n=4)
    F_=((1.5,1.48,1.42),(.16,.30,.60),(1.3,.22,.14),(1.45,1.35,1.05),(.55,.72,.85),(.95,.55,.16));u=.45;k=0
    while u<L-.7:
        art=int(q.integers(3));w=(.62,.86,.46)[art];c=s_((u+w/2)/L);f=F(c,d*1.+np.cross(d,UP)*q.uniform(-.06,.06),ein(UP+np.cross(d,UP)*q.uniform(-.10,.10)))
        p=(Polygon([(-.20,0),(-.10,-.03),(.10,-.03),(.20,0),(.44,-.20),(.36,-.32),(.22,-.22),(.23,-.72),(-.23,-.72),(-.22,-.22),(-.36,-.32),(-.44,-.20)]),Box(-.43,-.66,.43,0),Polygon([(-.20,0),(.20,0),(.24,-.92),(.06,-.94),(0,-.30),(-.06,-.94),(-.24,-.92)]))[art];p=p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]);t=np.array(F_[k%6]);M.flaeche(f,p,'putz',t,raster=9);M.flaeche(f,p,'putz',t*.8,raster=9,rueck=True);u+=w+q.uniform(.25,.5);k+=1
def kuerbis(M,x,y,z,r,saat=1):
    q=np.random.default_rng(saat);t=np.array((1.25,.46,.05))*q.uniform(.75,1.1);M.dreh((x,y-.02,z),[(r*.45,0),(r*.86,r*.18),(r,r*.55),(r*.86,r*.95),(r*.45,r*1.18),(r*.12,r*1.10)],11,'putz',t);M.rohr([(x,y+r*1.05,z),(x+r*.05,y+r*1.3,z),(x+r*.22,y+r*1.42,z)],[r*.13,r*.09,r*.08],'wiese',(.9,.9,.6),n=5)
def beet(M,x0,x1,z0,z1,boden,saat=1,kuerbisse=5):                                     # Gemuesebeet: Reihen mit Kohl, am Rand Kuerbisse
    q=np.random.default_rng(saat);n=max(2,round((x1-x0)/.9))
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;P=[v3(x,boden(x,z)-.05,z) for z in np.linspace(z0,z1,max(3,round((z1-z0)/1.6)))]
        for a,b in zip(P,P[1:]):M.balken(a,b,.55,.22,layer='weg',tint=(.55,.50,.48),fase=.08)
        for z in np.arange(z0+.35,z1-.2,.62):
            if q.random()<.18:continue
            y=boden(x,z)+.08;r=q.uniform(.12,.19);[M.dreh((x,y+.02*k,z),[(r*(1.1-.25*k),.0),(r*(1.25-.3*k),.10+.03*k),(r*.9*(1-.3*k),.16+.05*k),(0,.13+.05*k)],7,'wiese',np.array((.75,1.05,.72))*q.uniform(.8,1.25)) for k in range(2)]
    for i in range(kuerbisse):x,z=q.uniform(x0,x1),z1+q.uniform(.1,.6);kuerbis(M,x,boden(x,z),z,q.uniform(.15,.27),i+saat)
def seilrad_denkmal(M,x,y,z,g):                                                       # altes Seilscheibenrad auf einem Steinsockel
    f=rahmen(x,y,z,g);M.kasten(f,-1.15,1.15,-.3,.62,-.55,.55,'bruch',(.95,.94,.94),fase=.04,ohne='v',teil=1.);M.kasten(f,-1.3,1.3,.62,.78,-.68,.68,'quader',STEIN,fase=.03)
    o=f.p(0,3.05,0);stelle(M,seilscheibe,*o,90-g+90,ton=(.30,.10,.06));[(M.balken(f.p(s*.80,.78,w),f.p(0,3.05,w),.14,.14,layer='lack',tint=(.10,.11,.12),fase=0)) for s in (-1,1) for w in (-.32,.32)];M.kasten(f,-.55,.55,.12,.46,.55,.58,'kupfer',GOLDTON,fase=.008,extra=BLANK);schrift(M,f,'SEILSCHEIBE',0,.35,.085,'putz',(.05,.05,.05),w=.58,d=.003);schrift(M,f,'1887',0,.21,.085,'putz',(.05,.05,.05),w=.58,d=.003)
# ---------- Schrottplatz ----------
def blechzaun(M,P,boden,h=1.95):                                                     # Zaun aus alten Wellblechtafeln, jede anders
    q=np.random.default_rng(6);F_=((.80,.46,.32),(.62,.66,.68),(.42,.56,.50),(.90,.60,.42),(.50,.58,.70),(.72,.68,.62))
    for a,b in zip(P,P[1:]):
        L=math.dist(a,b);n=max(1,round(L/2.1));o=lambda t:v3(a[0]+(b[0]-a[0])*t,boden(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),a[1]+(b[1]-a[1])*t)
        for i in range(n+1):p=o(i/n);M.neu(p,.3) and M.balken(p-UP*.4,p+UP*(h+.12),.11,.11,tint=(.72,.62,.54))
        for i in range(n):
            p0,p1=o(i/n),o((i+1)/n);k=h+q.uniform(-.14,.10);d=ein(v3(p1[0]-p0[0],0,p1[2]-p0[2]));w=np.cross(d,UP)*.07;t=np.array(F_[int(q.integers(6))])*q.uniform(.85,1.15)
            M.quad(p0+w-UP*.1,p1+w-UP*.1,p1+w+UP*k,p0+w+UP*k,'blech',t,teil=1.4);M.quad(p1+w*.9-UP*.1,p0+w*.9-UP*.1,p0+w*.9+UP*k,p1+w*.9+UP*k,'blech',t*.7,teil=1.4);[M.balken(p0+UP*v,p1+UP*v,.05,.09,tint=(.8,.7,.6),fase=0) for v in (.45,h-.35)]
def wuerfel(M,x,y,z,g,ton,layer='rost',extra=0,n=(3,2,2),saat=1):                      # gepresste, nach Metall sortierte Wuerfel
    q=np.random.default_rng(saat);s=.50
    for k in range(n[2]):
        for i in range(n[0]-k):
            for j in range(n[1]):a=math.radians(g)+q.uniform(-.05,.05);d=v3(math.cos(a),0,math.sin(a));e=v3(-d[2],0,d[0]);c=v3(x,y+k*1.01,z)+d*(i-(n[0]-k-1)/2)*1.08+e*(j-(n[1]-1)/2)*1.10;f=F(c,d,UP);M.kasten(f,-s,s,0,2*s,-s,s,layer,np.array(ton)*q.uniform(.80,1.05),fase=.05,extra=extra,ohne='v');[M.kasten(f,-s-.006,s+.006,v,v+.03,-s-.006,s+.006,'eisen',(.3,.28,.27),ohne='vV') for v in (.3,.68)]
def altneu(M,f):                                                                      # Auslage des neuen Standes: Lampen aus Rohren, Voegel aus Loeffeln, Becher aus Dosen, Kerzenhalter aus Zahnraedern
    y=.88;schild(M,f.ab(0,0,.565),'AUS ALT MACH NEU',1.3,2.42,2.3,.32,(.05,.20,.14),GOLDTON,gr=.52)
    for i,u in enumerate((.30,.72)):p=f.p(u,y,-.62);M.dreh(p,[(0,0),(.11,0),(.11,.03),(.02,.04)],12,'eisen',(.6,.5,.45));M.rohr([p+UP*.03,p+UP*.34,p+UP*.42+f.u*.06,p+UP*.40+f.u*.16],.018,'kupfer',(1.05,.46,.24),n=7,extra=BLANK);M.dreh(p+UP*.28+f.u*.16,[(.085,0),(.05,.09),(.02,.11),(0,.11)],12,'kupfer',MESS,extra=BLANK);leuchtkugel(M,p+UP*.30+f.u*.16,.035,(1.6,1.2,.65),8)
    for i in range(5):p=f.p(1.05+.15*(i%3),y,-.30-.20*(i//3));M.dreh(p,[(0,0),(.034,0),(.036,.01),(.036,.115),(.032,.12),(.030,.02),(0,.015)],12,'kupfer',[(1.05,1.07,1.12),(1.05,.46,.24)][i%2],extra=BLANK)
    for i in range(3):                                                                # Voegel auf Staeben
        p=f.p(1.62+i*.24,y,-.55-.1*(i%2));M.rohr([p,p+UP*.22],.006,'eisen',EIS,n=4);kugel(M,p+UP*.27,.055,'kupfer',(1.15,1.17,1.22),n=8,extra=BLANK,flach=.8);kugel(M,p+UP*.32+f.u*.05,.032,'kupfer',(1.15,1.17,1.22),n=7,extra=BLANK);M.dreh(p+UP*.32+f.u*.078,[(.010,0),(0,.035)],6,'kupfer',MESS,achse=f.u,extra=BLANK);M.dreh(p+UP*.275-f.u*.04,[(.012,0),(.035,.10),(.0,.115)],7,'kupfer',(1.05,.46,.24),achse=ein(-f.u+UP*.3),extra=BLANK)
    for i in range(3):p=f.p(.42+i*.30,y,-.20);M.dreh(p,[(0,0),(.07,0),(.07,.02),(.03,.03),(.03,.045),(0,.045)],14,'eisen',(.75,.72,.70));M.dreh(p+UP*.045,[(.022,0),(.022,.09),(0,.095)],8,'putz',(1.4,1.25,.95))
    for i in range(4):p=f.p(1.75+i*.17,y,-.18);M.kasten(F(p,f.u,UP),-.06,.06,0,.025,-.045,.045,'kupfer',((1.05,1.07,1.12),(1.05,.46,.24),MESS,(.9,.9,.95))[i],fase=.008,extra=BLANK)
def silberauslage(M,D):                                                               # Kapitel 1: vier Silberbarren und ein Silberkorn auf Samt
    M.kasten(D,.05,1.15,0,.03,-.22,.24,'putz',(.05,.08,.24),fase=.008);[barren(M,D,.32+.32*(i%2)+.16*(i//2),.03+.056*(i//2),.02-.02*(i//2),.27,.11,.056,g=.06*(i-1)) for i in range(4)];M.dreh(D.p(.98,.03,.05),[(0,0),(.07,.0),(.085,.02),(.06,.05),(0,.055)],14,'putz',(1.25,1.27,1.32),extra=BLANK);aufkleber(M,D,.95,.17,.13,('Silber aus','Silberoxid'))
def kupferwagen(M,x,y,z,g):                                                           # Kapitel 3: das erste Kupfer aus Kupferoxid und Kohle, frisch gegossen
    f=rahmen(x,y,z,g);h=(.92,.74,.58);M.kasten(f,-.85,.85,.46,.54,-.45,.45,'planken',h,fase=.01);[M.balken(f.p(-.85,.50,w),f.p(1.55,.86,w),.06,.07,tint=np.array(h)*.8) for w in (-.38,.38)]
    for u in (-.55,.55):[M.dreh(f.p(u,.24,s*.50),[(.0,0),(.05,0),(.05,.03),(.20,.03),(.24,.02),(.24,.07),(.20,.06),(.05,.07),(0,.07)],16,'eisen',(.4,.36,.35),achse=f.w*s) for s in (-1,1)];M.rohr([f.p(u,.24,-.5),f.p(u,.24,.5)],.025,'eisen',EIS,n=6)
    [barren(M,f,-.58+.38*(i%4)+.19*(i//4),.54+.085*(i//4),-.10,.32,.15,.085,ton=(1.08,.42,.20),g=.04*((i*7)%3-1)) for i in range(7)];[M.kasten(f,-.60+i*.62,-.20+i*.62,.54,.62,.12,.36,'putz_alt',(.95,.85,.70),fase=.01) for i in range(2)];[M.quad(f.p(-.55+i*.62,.625,.32),f.p(-.25+i*.62,.625,.32),f.p(-.25+i*.62,.625,.16),f.p(-.55+i*.62,.625,.16),'putz',(1.08,.42,.20),extra=BLANK) for i in range(2)];tafel(M,f.ab(0,.30,.47),0,0,'KUPFER',(.10,.20,.18))
