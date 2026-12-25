# Bauwerke und Technik der Stadt: Funkenturm, Bruecken, Kanalmauern, Viadukt, Zug, Kraftwerk, Masten, Lampen, Buden, Garten-, Park- und Sportgeraet
from bauten import *
import anlagen as an
DUNKELBLAU=(.075,.115,.24);RUSS=(.42,.43,.47)
def ring_(M,o,r,h,layer='lack',tint=GOLD,extra=BLANK,n=32,d=.05,ueb=.05):M.dreh(o,[(r,h-d),(r+ueb,h-d),(r+ueb,h+d),(r,h+d)],n,layer,tint,extra=extra)
def achteck(M,o,r0,r1,h0,h1,layer,tint,deck=False,extra=0,teil=1.2,n=8):   # Pyramidenstumpf mit ebenen Seiten; flache Seiten nach den Himmelsrichtungen
    o=np.asarray(o,float);p=lambda r,k,h:o+v3(math.cos((k+.5)*2*math.pi/n)*r,h,math.sin((k+.5)*2*math.pi/n)*r)
    for k in range(n):M.quad(p(r0,k,h0),p(r0,k-1,h0),p(r1,k-1,h1),p(r1,k,h1),layer,tint,teil=teil,extra=extra)
    if deck:M.add([o+v3(0,h1,0)]+[p(r1,k,h1) for k in range(n)],(0,1,0),[(0,0)]+[(math.cos((k+.5)*2*math.pi/n)*r1,math.sin((k+.5)*2*math.pi/n)*r1) for k in range(n)],sum([[0,(k+1)%n+1,k+1] for k in range(n)],[]),layer,tint,extra)
def turm(M,x,y,z,F_=None):                       # Funkenturm: Stufensockel, Kupferspule, Isolatoren, goldene Kugel; M fest, F_ = Kugel und Ringe (eigenes Teil)
    o=v3(x,y,z);R=lambda r:r/math.cos(math.pi/8)
    for i in range(3):achteck(M,o,R(6.4-i*.42),R(6.4-i*.42),i*.17-.3 if i==0 else i*.17,(i+1)*.17,'quader',A_(1.02,1.0,.98)*(.97+.03*i),deck=True)
    y0=.51;achteck(M,o,R(4.15),R(4.05),y0,y0+.55,'feldstein',(1.25,1.22,1.2));achteck(M,o,R(4.15),R(4.0),y0+.55,y0+.66,'quader',STEIN,deck=True)
    # Sockelgeschoss: dunkelblaue Emailletafeln mit Goldrippen, Tuer, Messgeraete
    r0,r1,h0,h1=3.55,3.05,y0+.66,4.6;achteck(M,o,R(r0),R(r1),h0,h1,'lack',DUNKELBLAU,extra=LACK,teil=1.)
    for k in range(8):
        a=(k+.5)*math.pi/4;d=lambda r,h:o+v3(math.cos(a)*r,h,math.sin(a)*r);M.balken(d(R(r0)+.02,h0-.02),d(R(r1)+.02,h1),.24,.24,hoch=(math.cos(a),0,math.sin(a)),layer='lack',tint=GOLD,fase=.03)
        M.dreh(d(R(r0)+.02,h0),[(.24,0),(.24,.12),(.18,.18)],10,'lack',GOLD,extra=BLANK)
    achteck(M,o,R(r1)-.05,R(r1)+.42,h1-.03,h1+.30,'lack',GOLD,extra=BLANK);achteck(M,o,R(r1)+.42,R(r1)+.42,h1+.30,h1+.42,'lack',GOLD,deck=False,extra=BLANK);achteck(M,o,R(r1)+.42,R(r1)+.40,h1+.42,h1+.44,'riffel',(1.1,1.1,1.15),deck=True)
    for k in range(8):                             # Tafeln: Tuer im Osten, Zeiger und Schauglaeser
        a=k*math.pi/4;d=v3(math.cos(a),0,math.sin(a));u=np.cross(v3(0,1,0),d);nn=ein(d*(h1-h0)+v3(0,1,0)*(r0-r1));f=F(o+d*r0+v3(0,h0,0),u,ein(np.cross(nn,u)));b=2*r0*math.tan(math.pi/8)*.5
        if k==0:
            p=bogen(0,.02,1.15,2.3,.575,12);M.flaeche(f,p.buffer(.14,join_style=1).difference(p),'lack',GOLD,raster=9,w=.07,extra=BLANK);M.leibung(f,p.buffer(.14,join_style=1),.07,0,'lack',GOLD,aussen=True,teil=9);M.flaeche(f,p,'lack',(.60,.17,.09),raster=9,w=.02);M.flaeche(f,blitz(0,1.45,.42),'putz',(2.,1.5,.4),raster=9,w=.03,extra=STROM);M.rohr([f.p(.38,.95,.06),f.p(.38,1.25,.06)],.02,'lack',GOLD,n=6,extra=BLANK)
        elif k%2==0:
            M.dreh(f.p(0,2.0,.0),[(.62,0),(.62,.10),(.54,.15),(.52,.07)],26,'lack',GOLD,achse=f.w,extra=BLANK);M.flaeche(f,kreis(0,2.0,.53,26),'putz',(1.6,1.45,1.1),raster=9,w=.065,extra=STROM)
            for i in range(9):q=math.radians(-120+i*30);g=F(f.p(math.sin(q)*.43,2.0+math.cos(q)*.43,.07),f.u*math.cos(q)-f.v*math.sin(q),f.v*math.cos(q)+f.u*math.sin(q));M.flaeche(g,Box(-.014,-.05,.014,.05),'putz',(.05,.05,.06) if i<7 else (1.6,.10,.06),raster=9)
            q=math.radians(35*(k/2-2.2));g=F(f.p(0,2.0,.08),f.u*math.cos(q)-f.v*math.sin(q),f.v*math.cos(q)+f.u*math.sin(q));M.flaeche(g,Polygon([(-.03,-.10),(.03,-.10),(.006,.40),(-.006,.40)]),'putz',(1.4,.10,.06),raster=9);M.dreh(g.p(0,0,0),[(.06,0),(.05,.03),(0,.035)],10,'lack',GOLD,achse=g.w,extra=BLANK)
            for s in (-.36,0,.36):M.dreh(f.p(s,.85,0),[(.115,0),(.115,.06),(.09,.09)],14,'lack',GOLD,achse=f.w,extra=BLANK);M.dreh(f.p(s,.85,.05),[(.09,0),(.07,.045),(0,.06)],12,'putz',((.3,1.6,.6),(2.,1.1,.2),(1.8,.25,.15))[int((s+.36)/.36+.1)],achse=f.w,extra=STROM)
        else:
            for i in range(5):M.kasten(f,-.62,.62,.55+i*.20,.67+i*.20,.0,.05,'lack',A_(*DUNKELBLAU)*.55,fase=.015,ohne='w')
            M.kasten(f,-.55,.55,2.05,2.75,.0,.06,'lack',GOLD,fase=.02,ohne='w',extra=BLANK);M.flaeche(f,Box(-.48,2.12,.48,2.68),'lack',A_(*DUNKELBLAU)*.6,raster=9,w=.065);schrift(M,f,('FUNKEN','TURM','FUNKEN','TURM')[k//2],0,2.40,.125,'lack',GOLD,w=.065,d=.012,extra=BLANK)
    M.kasten(rahmen(x,y,z,180),-1.0,1.0,.5,h0,3.3,4.9,'quader',STEIN,fase=.02,ohne='wv') if 0 else None
    # Gelaender der Plattform
    yp=h1+.44;rg=R(r1)+.30
    for k in range(8):
        a,b_=(k+.5)*math.pi/4,(k+1.5)*math.pi/4;p=lambda q,h:o+v3(math.cos(q)*rg,h,math.sin(q)*rg)
        for h_ in (.55,1.05):M.rohr([p(a,yp+h_),p(b_,yp+h_)],.028,'lack',GOLD,n=6,extra=BLANK)
        for t_ in (0,.33,.67):c=p(a,yp)*(1-t_)+p(b_,yp)*t_;M.dreh(c,[(.035,0),(.03,1.02),(.055,1.06),(.05,1.13),(0,1.16)],7,'lack',GOLD,extra=BLANK)
    # Saeule mit Spule
    M.dreh(o,[(2.15,yp-.02),(2.15,yp+.30),(1.75,yp+.42),(1.42,yp+.95),(1.30,yp+1.15),(1.30,18.6),(1.55,18.9),(1.75,19.05),(.6,19.06)],28,'eisen',(.55,.57,.64),umf=9)
    w0,w1=yp+1.55,17.7;n=27;S=20;P=[o+v3(math.cos(q)*1.62,w0+(w1-w0)*q/(2*math.pi*n),math.sin(q)*1.62) for q in np.linspace(0,2*math.pi*n,n*S+1)];M.rohr(P,.165,'lack',KUPFER,n=7,extra=BLANK)
    for h_ in (w0-.35,w0+(w1-w0)*.335,w0+(w1-w0)*.665,w1+.35):
        M.dreh(o,[(1.35,h_-.20),(1.98,h_-.20),(2.08,h_-.12),(2.08,h_+.12),(1.98,h_+.20),(1.35,h_+.20)],32,'lack',GOLD,extra=BLANK)
        for k in range(8):a=(k+.5)*math.pi/4;d=v3(math.cos(a),0,math.sin(a));M.dreh(o+v3(0,h_,0)+d*2.06,[(.09,0),(.08,.06),(0,.08)],8,'lack',A_(*GOLD)*.7,achse=d,extra=BLANK)
    for k in range(4):                             # vier Holme aus Isolierstoff
        a=k*math.pi/2+math.pi/4;d=v3(math.cos(a),0,math.sin(a));M.rohr([o+d*1.95+v3(0,w0-.3,0),o+d*1.95+v3(0,w1+.3,0)],.075,'lack',(.32,.12,.07),n=7)
    # Isolatoren: glasierte Teller
    yi=19.05
    for i in range(5):r=1.75-.13*i;h_=yi+i*.52;M.dreh(o+v3(0,h_,0),[(.70,0),(r,.02),(r+.04,.08),(r*.98,.15),(.86,.36),(.70,.52)],30,'putz',(.62,.24,.12) if i%2==0 else (1.65,1.58,1.4),extra=LACK)
    yt=yi+2.6;return yt
def turmkrone(M,x,y,z,yt):                      # Ringwulst, goldene Kugel, Spitze
    o=v3(x,y+yt,z);n=36;m=14;Rg,rg=2.35,.58;P=[];N=[];U=[];I=[]
    for i in range(n+1):
        for j in range(m+1):a,b_=2*math.pi*i/n,2*math.pi*j/m;d=v3(math.cos(a),0,math.sin(a));q=d*math.cos(b_)+v3(0,math.sin(b_),0);P.append(o+v3(0,.62,0)+d*Rg+q*rg);N.append(q);U.append((Rg*a,rg*b_))
    for i in range(n):
        for j in range(m):a=i*(m+1)+j;I+=[a,a+1,a+m+1,a+1,a+m+2,a+m+1]
    M.add(P,N,U,I,'lack',(.92,.88,.82),BLANK);M.dreh(o,[(.8,0),(1.0,.12),(1.0,.30),(.62,.55),(.62,1.0),(.9,1.18),(.9,1.30),(.55,1.42),(.50,1.75)],26,'lack',GOLD,extra=BLANK)
    for k in range(8):a=k*math.pi/4;d=v3(math.cos(a),0,math.sin(a));M.rohr([o+d*.85+v3(0,.28,0),o+d*(Rg-rg+.08)+v3(0,.55,0)],.07,'lack',GOLD,n=6,extra=BLANK)
    c=o+v3(0,3.05,0);r=1.42;M.dreh(c,[(max(r*math.sin(a),0),-r*math.cos(a)) for a in np.linspace(.35,math.pi,22)],34,'lack',(1.05,.70,.24),extra=BLANK)
    for t_ in (0,math.pi/3,2*math.pi/3):M.dreh(c,[(r+.0,-.05),(r+.05,-.05),(r+.05,.05),(r,.05)],36,'lack',KUPFER,extra=BLANK,achse=(math.sin(t_),.0 if t_ else .0,math.cos(t_)))
    M.dreh(c+v3(0,r-.05,0),[(.24,0),(.20,.10),(.075,.22),(.05,.9),(.11,1.0),(.13,1.1),(.10,1.2),(.03,1.3),(.012,2.5),(0,2.52)],12,'lack',GOLD,extra=BLANK);return c,r
def elektrode(M,x,y,z):                          # Funkenmast mit Kupferkugel (faengt im Finale die Blitze)
    o=v3(x,y,z);M.dreh(o,[(.42,-.1),(.42,.20),(.30,.30),(.26,.80),(.30,.90),(.13,1.05),(.095,3.1),(.13,3.2)],14,'eisen',(.62,.66,.78))
    for i in range(3):M.dreh(o+v3(0,3.2+i*.19,0),[(.09,0),(.24-.02*i,.02),(.24-.02*i,.07),(.09,.19)],14,'putz',(1.6,1.5,1.35),extra=LACK)
    M.dreh(o+v3(0,3.75,0),[(.07,0),(.07,.3)],8,'lack',KUPFER,extra=BLANK);c=o+v3(0,4.28,0);M.dreh(c,[(max(.30*math.sin(a),0),-.30*math.cos(a)) for a in np.linspace(.25,math.pi,12)],18,'lack',KUPFER,extra=BLANK);M.dreh(o,[(.44,.02),(.46,.06),(.44,.10)],16,'lack',GOLD,extra=BLANK);return c
# ---------- Lampen ----------
def bogenlampe(M,x,y,z,g=0,h=5.0,doppelt=False,arm=1.05):    # elektrische Strassenlampe: Gusssaeule, Bischofsstab, Opalglaskugel; Rueckgabe Lichtpunkte
    o=v3(x,y,z);e=(.30,.36,.40);M.dreh(o,[(.26,0),(.26,.14),(.20,.20),(.17,.62),(.20,.68),(.10,.82),(.075,1.5),(.10,1.56),(.068,1.66),(.050,h-.6),(.075,h-.54),(.055,h-.46),(.045,h)],12,'eisen',e);M.dreh(o+v3(0,h,0),[(.06,0),(.075,.05),(.03,.12),(.05,.18),(0,.26)],8,'lack',GOLD,extra=BLANK);L=[]
    for s in ((1,-1) if doppelt else (1,)):
        d=v3(-math.cos(math.radians(g)),0,math.sin(math.radians(g)))*s;P=[o+v3(0,h-.75,0),o+d*.18+v3(0,h-.22,0),o+d*.50+v3(0,h+.12,0),o+d*.85+v3(0,h+.14,0),o+d*arm+v3(0,h-.06,0),o+d*arm+v3(0,h-.20,0)];M.rohr(P,.026,'eisen',e,n=6)
        q=[o+d*.10+v3(0,h-.52,0)]+[o+d*(.34+.15*math.cos(a))+v3(0,h-.36+.15*math.sin(a),0) for a in np.linspace(math.pi*1.1,-math.pi*.9,11)];M.rohr(q,.013,'eisen',e,n=4)
        c=o+d*arm+v3(0,h-.52,0);M.dreh(c,[(.13,.23),(.17,.25),(.15,.30),(.05,.36),(.0,.40)],12,'eisen',e);M.dreh(c,[(max(.215*math.sin(a),0),-.225*math.cos(a)) for a in np.linspace(.0,math.pi-.55,11)],14,'putz',(1.7,1.55,1.3),extra=STROMGLAS);L.append([round(float(v),3) for v in c])
    return L
def wandlampe(M,p,w,extra=STROMGLAS,s=1.):         # Schwanenhals mit Emailleschirm; p an der Wand, w = nach aussen
    p=np.asarray(p,float);w=np.asarray(w,float);e=(.32,.36,.40);M.dreh(p,[(.10*s,0),(.10*s,.03),(.05*s,.05)],10,'eisen',e,achse=w);M.rohr([p,p+w*.22*s+v3(0,.20*s,0),p+w*.52*s+v3(0,.26*s,0),p+w*.70*s+v3(0,.12*s,0),p+w*.72*s+v3(0,.0,0)],.018*s,'eisen',e,n=5);o=p+w*.72*s-v3(0,.20*s,0);M.dreh(o,[(.23*s,0),(.235*s,.025*s),(.15*s,.10*s),(.06*s,.16*s),(.05*s,.22*s),(0,.23*s)],14,'lack',(.10,.30,.32));M.dreh(o,[(.225*s,.004),(.14*s,.09*s),(.03,.13*s)][::-1],14,'putz',(1.6,1.5,1.3));M.dreh(o+v3(0,.0,0),[(0,-.045*s),(.05*s,-.02*s),(.06*s,.04*s)],8,'putz',(1.7,1.5,1.1),extra=extra);return [round(float(v),3) for v in o-v3(0,.06*s,0)]
# ---------- Kanal ----------
def ufermauer(M,x,z0,z1,y,tief,sg,luecken=(),gel=True,rost=()):    # senkrechte Mauer bei x; sg=+1: Wasser liegt oestlich; Deckstein, Gelaender
    f=F((x,0,z1 if sg>0 else z0),(0,0,-sg),(0,1,0));L=z1-z0;M.flaeche(f,Box(0,tief,L,y-.16),'feldstein',(1,1,1),raster=2.);K=lambda z:(z1-z) if sg>0 else z-z0
    M.kasten(f,0,L,y-.18,y+.10,-.62,.09,'quader',STEIN,fase=.03,ohne='v',teil=1.6)
    for q in np.arange(2.,L,8.):M.kasten(f,q-.35,q+.35,tief,y-.18,0,.16,'feldstein',(.92,.92,.92),fase=.03,ohne='wvV')
    if gel:
        lu=sorted((min(K(a),K(b)),max(K(a),K(b))) for a,b in luecken);st=[];c=0
        for a,b in lu+[(L,L)]:
            if a-c>.4:st.append((c,a))
            c=b
        for a,b in st:gelaender(M,f.ab(0,y+.10,-.26),a,b,rost=[(min(K(p),K(q)),max(K(p),K(q))) for p,q in rost])
def gelaender(M,f,a,b,h=1.0,ab=2.0,rost=(),farbe=(.40,.52,.50),stab=.0):    # Eisengelaender mit Knaufpfosten, Kreuzfuellung
    n=max(1,round((b-a)/ab));X=np.linspace(a,b,n+1)
    def fa(u):return ('eisen',(3.4,1.35,.55)) if any(p<=u<=q for p,q in rost) else ('eisen',farbe)
    for u in X:l,t=fa(u);M.dreh(f.p(u,0,0),[(.07,0),(.07,.05),(.04,.09),(.035,h-.12),(.055,h-.08),(.055,h+.02),(.0,h+.10)],8,l,t)
    for u0,u1 in zip(X,X[1:]):
        l,t=fa((u0+u1)/2);M.rohr([f.p(u0,h-.03,0),f.p(u1,h-.03,0)],.030,l,t,n=6);M.rohr([f.p(u0,.16,0),f.p(u1,.16,0)],.018,l,t,n=5);M.rohr([f.p(u0,h-.20,0),f.p(u1,h-.20,0)],.016,l,t,n=5);m=(u0+u1)/2
        for p,q in ((u0,u1),(u1,u0)):M.rohr([f.p(p,.16,0),f.p(q,h-.20,0)],.012,l,t,n=4)
        M.rohr([f.p(m+.13*math.cos(w),.48+.13*math.sin(w),0) for w in np.linspace(0,2*math.pi,11)],.013,l,t,n=4)
def bruecke(M,x0,x1,z0,z1,y,wasser):              # Bogenbruecke aus Eisen mit Kupferlaternen; begehbar auf y
    b=x1-x0;t=z1-z0;f=F((x0-.6,y,z1),(1,0,0),(0,1,0));L=b+1.2;H=lambda u:.34*(1-((u-L/2)/(L/2))**2)       # leichte Woelbung
    n=16;U=np.linspace(0,L,n+1)
    for i in range(n):
        a,c=U[i],U[i+1];M.quad(f.p(a,H(a)+.02,0),f.p(c,H(c)+.02,0),f.p(c,H(c)+.02,-t),f.p(a,H(a)+.02,-t),'strasse',(1.1,1.08,1.05),teil=1.1)
        for w,sg in ((.0,1),(-t,-1)):
            q=[f.p(a,H(a)-.55,w),f.p(c,H(c)-.55,w),f.p(c,H(c)+.12,w),f.p(a,H(a)+.12,w)];M.quad(*(q if sg>0 else [q[1],q[0],q[3],q[2]]),'lack',(.12,.34,.36),teil=.9)
        for w0,w1 in ((-.45,.06),(-t-.06,-t+.45)):M.quad(f.p(a,H(a)+.16,w1),f.p(c,H(c)+.16,w1),f.p(c,H(c)+.16,w0),f.p(a,H(a)+.16,w0),'quader',STEIN);M.quad(f.p(a,H(a)+.0,w1),f.p(c,H(c)+.0,w1),f.p(c,H(c)+.16,w1),f.p(a,H(a)+.16,w1),'quader',STEIN);M.quad(f.p(c,H(c)+.0,w0),f.p(a,H(a)+.0,w0),f.p(a,H(a)+.16,w0),f.p(c,H(c)+.16,w0),'quader',STEIN)
        M.quad(f.p(c,H(c)-.55,0),f.p(a,H(a)-.55,0),f.p(a,H(a)-.55,-t),f.p(c,H(c)-.55,-t),'eisen',(.6,.62,.66),teil=1.5)
    B0=lambda u:-.62-1.0*(((u-L/2)/(L/2))**2)*.92
    for w in (-.12,-t+.12):                      # Boegen mit Stegen und goldenen Rosetten
        M.rohr([f.p(u,B0(u)+H(u),w) for u in np.linspace(.6,L-.6,15)],.13,'lack',(.12,.34,.36),n=6)
        for u in np.linspace(1.3,L-1.3,8):M.rohr([f.p(u,B0(u)+H(u),w),f.p(u,H(u)-.5,w)],.05,'lack',(.12,.34,.36),n=5)
    for w,sg in ((.0,1),(-t,-1)):
        g=F(f.p(L/2,-.10,w+sg*.0),f.u*sg,f.v);M.dreh(g.p(0,.14,0),[(.42,0),(.42,.05),(.34,.09),(.32,.04)],24,'lack',GOLD,achse=g.w,extra=BLANK);M.flaeche(g,kreis(0,.14,.33,20),'lack',DUNKELBLAU,raster=9,w=.045);platte(M,g,blitz(0,.14,.27),.045,.07,'lack',GOLD,extra=BLANK,rueck=False)
    for w in (-.20,-t+.20):
        P=[f.p(u,H(u)+.16,w) for u in U];K=[(0,3),(3,6),(6,10),(10,13),(13,16)]
        for a,c in K:p,q=P[a],P[c];d=ein(q-p);gelaender(M,F(p,d,v3(0,1,0)),.0,np.linalg.norm(q-p)*1.0,ab=.92,farbe=(.36,.62,.60))
        for i in (0,3,13,16):p=P[i];M.kasten(F(p,(1,0,0),(0,1,0)),-.22,.22,-.2,1.12,-.22,.22,'quader',STEIN,fase=.03);M.kasten(F(p,(1,0,0),(0,1,0)),-.28,.28,1.12,1.24,-.28,.28,'quader',STEIN,fase=.03)
    return [f.p(U[i],H(U[i])+1.40,w).tolist() for i in (3,13) for w in (-.20,-t+.20)]
def steg_eisen(M,x0,x1,zc,y,b=2.0):               # schmaler Fussgaengersteg
    f=F((x0-.5,y,zc+b/2),(1,0,0),(0,1,0));L=x1-x0+1.
    for i in range(int(L/.24)):M.kasten(f,i*.24+.01,i*.24+.23,.035,.095,-b,0,'planken_grau',A_(1.05,1.,.95)*M.rng.uniform(.88,1.1),ohne='v')
    for w in (-.05,-b+.05):M.kasten(f,0,L,-.28,.02,w-.05,w+.05,'eisen',(.62,.66,.70),fase=.01);gelaender(M,f.ab(0,.08,w),.1,L-.1,ab=1.5,farbe=(.36,.62,.60))
    for u in (L*.5,):
        for w in (-.1,-b+.1):M.rohr([f.p(u,-.2,w),f.p(u,-2.9,w)],.11,'eisen',(.62,.66,.70),n=8)
# ---------- Viadukt mit Zug ----------
def viadukt(M,z0,z1,y,h,x0,x1,teil_,wasser=None,kanal=(-40.,-32.)):   # Ziegelboegen von West nach Ost, Bogen ueber dem Kanal
    t=z1-z0;n=round((x1-x0)/teil_);tw=A_(.86,.80,.80);f=F((x0,y,z1),(1,0,0),(0,1,0));g=F((x1,y,z0),(-1,0,0),(0,1,0));L=x1-x0;b=teil_;lb=b-1.9;hb=h-1.7
    for q in (f,g):
        M.off=(.3,.4);oe=[bogen(b*(i+.5),-3.2,lb,hb+3.2,lb/2,16) for i in range(n)]
        for i in range(n):M.flaeche(q,Box(b*i,-3.2,b*(i+1),h).difference(oe[i]),'ziegel2',tw,raster=1.7,off=M.off);bogenring(M,q,b*(i+.5),-3.2,lb,hb+3.2,lb/2,'ziegel',(.75,.72,.74),breite=.5,vor=.06)
        for i in range(n+1):M.kasten(q,max(b*i-.55,0),min(b*i+.55,L),-1.,h-.5,-.02,.20,'ziegel2',tw*.92,ohne='wvV',teil=2.2);M.kasten(q,max(b*i-.94,0),min(b*i+.94,L),-1.,.95,-.02,.34,'feldstein',(.95,.94,.94),fase=.03,ohne='wv',teil=1.6)
        for a,c,w in ((h-.5,h-.3,.16),(h-.3,h,.34)):M.kasten(q,0,L,a,c,-.05,w,'quader',A_(*STEIN)*.8,fase=.03,ohne='w',teil=3)
        M.kasten(q,0,L,h,h+.95,-.42,.06,'ziegel2',tw,ohne='v',teil=2.2);M.kasten(q,0,L,h+.95,h+1.07,-.5,.14,'quader',A_(*STEIN)*.8,fase=.02,teil=3)
    for i in range(n):M.leibung(f,oe[i],0,-t,'ziegel2',tw*.85,teil=1.6,offen=[lambda m,d:m[1]<-3.1])
    M.quad(f.p(0,h+.12,0),f.p(L,h+.12,0),f.p(L,h+.12,-t),f.p(0,h+.12,-t),'kies',(.42,.40,.40),teil=4.)
    for w in (-1.75,-3.25):M.kasten(f,0,L,h+.24,h+.36,w-.035,w+.035,'eisen',(1.3,1.3,1.4),ohne='v')
    for i in range(int(L/1.3)):M.kasten(f,i*1.3,i*1.3+.26,h+.12,h+.24,-3.7,-1.3,'balken',(.8,.75,.7),ohne='v')
def zug(M,o):                                   # elektrischer Vorortzug, zwei Wagen, Ursprung hinten unten, faehrt nach +x
    for k in range(2):
        f=F(v3(*o)+v3(k*15.2,0,1.35),(1,0,0),(0,1,0));l=14.6
        M.kasten(f,0,l,.75,2.05,-2.7,0,'lack',(.36,.055,.045),fase=.06,extra=LACK);M.kasten(f,0,l,2.05,3.15,-2.68,-.02,'lack',(.72,.58,.34),fase=.03,extra=LACK);M.kasten(f,-.05,l+.05,3.15,3.42,-2.75,.05,'eisen',(.8,.8,.85),fase=.10)
        for q,s in ((f.ab(0,0,.0),1),(F(f.p(l,0,-2.7),-f.u,f.v),1)):
            for i in range(9):M.flaeche(q,Box(.55+i*1.55,2.15,1.65+i*1.55,2.95),'putz',(1.9,1.35,.65),raster=9,w=.012,extra=STROM)
            M.kasten(q,0,l,1.98,2.06,0,.03,'lack',GOLD,ohne='w',extra=BLANK)
        for u in (2.2,3.6,11.,12.4):
            for w in (.02,-2.72):M.dreh(f.p(u,.45,w-.06),[(0,0),(.45,0),(.45,.12),(0,.12)],14,'eisen',(.5,.5,.55),achse=f.w,glatt=False)
        for u,s in ((0,-1),(l,1)):q=F(f.p(u,0,0 if s>0 else -2.7),f.w*(-1 if s>0 else 1),f.v);M.flaeche(q,Box(.35,2.15,2.35,2.95),'putz',(1.9,1.35,.65),raster=9,w=.05,extra=STROM);[M.dreh(q.p(w,1.2,.04),[(.14,0),(.12,.05),(0,.07)],10,'putz',(2.,1.8,1.4) if s>0 else (1.8,.12,.06),achse=q.w,extra=STROM) for w in (.5,2.2)]
        if k==1:M.rohr([f.p(5,3.42,-.8),f.p(5.8,4.25,-.8),f.p(5,5.0,-.8)],.03,'eisen',(.8,.8,.85),n=4);M.rohr([f.p(5,3.42,-1.9),f.p(5.8,4.25,-1.9),f.p(5,5.0,-1.9)],.03,'eisen',(.8,.8,.85),n=4);M.rohr([f.p(5,5.0,-.6),f.p(5,5.0,-2.1)],.03,'eisen',(.8,.8,.85),n=4)
# ---------- Fabrikkulisse und Kraftwerk ----------
def fabrikschlot(M,x,y,z,h,r=1.5,rot=False):
    o=v3(x,y,z);p=[(r*1.35,-.5),(r*1.35,2.2),(r*1.18,2.5),(r*.72,h-1.6),(r*.86,h-1.2),(r*.86,h-.6),(r*.74,h-.4),(r*.74,h)];M.dreh(o,p,18,'ziegel',(.80,.74,.74),umf=9.);hs_=[round(x,2),round(y+h+.4,2),round(z,2),round(r*1.2,2)]
    for i in range(3):q=h*(.45+.16*i);rr=r*1.18+(r*.72-r*1.18)*(q-2.5)/(h-4.1);M.dreh(o+v3(0,q,0),[(rr+.0,-.08),(rr+.07,-.08),(rr+.07,.08),(rr,.08)],18,'eisen',(.7,.7,.75))
    M.dreh(o+v3(0,h-.05,0),[(r*.74,0),(r*.5,-.4)],18,'eisen',(.25,.25,.25));return hs_
def shedhalle(M,x0,x1,z1,t,y,tr,n,ton=(.8,.76,.76),licht=(10,60)):     # Fabrikhalle mit Saegezahndach, Front nach Sueden bei z1
    b=x1-x0;f=F((x0,y,z1),(1,0,0),(0,1,0));S,N_,R=seiten(f,b,t);m=max(2,round(b/4.));fe=[(b*(i+.5)/m,1.4,2.6,3.6,.8,(4,5)) for i in range(m)];wand(M,f,Box(0,-.5,b,tr),[bogen(*q[:5],8) for q in fe],'ziegel2',ton,raster=2.2)
    for q in fe:fenster(M,f,*q[:5],spr=q[5],farbe=(.12,.13,.15),bank=None,licht=int(M.rng.integers(*licht)));M.kasten(f,q[0]-2.02,q[0]-1.62,-.5,tr-.2,0,.16,'ziegel2',A_(*ton)*.9,ohne='wv',teil=3)
    for q,l in ((S,t),(N_,t),(R,b)):M.flaeche(q,Box(0,-.5,l,tr),'ziegel2',A_(*ton)*.95,raster=2.6)
    M.kasten(f,-.1,b+.1,tr-.2,tr+.12,-.3,.22,'quader',A_(*STEIN)*.75,fase=.03,teil=3);w=b/n
    for i in range(n):
        a=i*w;P=[f.p(a,tr,0),f.p(a,tr+2.6,0),f.p(a+w,tr,0)];M.quad(f.p(a,tr,-t),f.p(a,tr,0),f.p(a,tr+2.6,0),f.p(a,tr+2.6,-t),'putz',(int(M.rng.integers(20,80))/128.,.5,.5),extra=GLAS);M.quad(f.p(a,tr+2.6,0),f.p(a+w,tr,0),f.p(a+w,tr,-t),f.p(a,tr+2.6,-t),'wellblech',(.42,.44,.48),teil=3.);M.add([P[0],P[2],P[1]],f.w,[(0,0),(w,0),(0,-2.6)],[0,1,2],'ziegel2',ton)
def gasometer(M,x,y,z,r=9.,h=15.):
    o=v3(x,y,z);n=16;M.dreh(o,[(r-.8,-.5),(r-.8,h*.62),(r-1.4,h*.62+.35),(r*.5,h*.62+1.3),(0,h*.62+1.7)],36,'lack',(.36,.42,.42));[ring_(M,o,r-.8,h*.62*q,'eisen',(.9,.9,.95),0,36,.08,.08) for q in (.25,.5,.75,1.)]
    for k in range(n):
        a=2*math.pi*k/n;d=v3(math.cos(a),0,math.sin(a));b=2*math.pi*(k+1)/n;e=v3(math.cos(b),0,math.sin(b));M.rohr([o+d*r-v3(0,.5,0),o+d*r+v3(0,h,0)],.16,'eisen',(.75,.75,.8),n=6)
        for q in (.36,.68,1.):M.rohr([o+d*r+v3(0,h*q,0),o+e*r+v3(0,h*q,0)],.11,'eisen',(.75,.75,.8),n=5)
        for q in (.36,.68):M.rohr([o+d*r+v3(0,h*q,0),o+e*r+v3(0,h*(q+.32),0)],.045,'eisen',(.75,.75,.8),n=4)
def wasserturm(M,x,y,z,h=17.):
    o=v3(x,y,z);M.dreh(o,[(2.5,-.5),(2.4,1.),(1.75,h*.62),(3.0,h*.70)],18,'ziegel',(.86,.78,.76),umf=12);M.dreh(o,[(3.0,h*.70),(3.35,h*.72),(3.35,h*.96),(3.55,h*.98)],20,'ziegel2',(1.1,1.,.98),umf=20);M.dreh(o,[(3.75,h*.975),(2.2,h*1.10),(.4,h*1.19),(.3,h*1.24),(0,h*1.27)],20,'kupfer',(.62,.78,.72))
    for k in range(9):a=2*math.pi*k/9;d=v3(math.cos(a),0,math.sin(a));q=F(o+d*3.36+v3(0,h*.84,0),np.cross(v3(0,1,0),d),(0,1,0));M.flaeche(q,bogen(0,-.9,.85,1.8,.42,8),'putz',(int(M.rng.integers(10,90))/128.,.5,.5),raster=9,w=.02,extra=GLAS)
def kuehlturm(M,x,y,z,r=17.,h=46.):
    o=v3(x,y,z);p=[]
    for i in range(15):t=i/14;v=t*h;p.append((r*(.60+.40*((t-.74)/.74)**2 if t<.74 else .60+.10*((t-.74)/.26)**1.6),v+3.))
    M.dreh(o,p,40,'putz',(.78,.78,.80),umf=60.);M.dreh(o,[(p[-1][0]-.5,p[-1][1]-3.),(p[-1][0]-.35,p[-1][1])][::-1],40,'putz',(.35,.35,.38));k=26
    for i in range(k):a=2*math.pi*i/k;b=2*math.pi*(i+.5)/k;c=2*math.pi*(i+1)/k;q=lambda w,R,h_:o+v3(math.cos(w)*R,h_,math.sin(w)*R);M.rohr([q(b,p[0][0]+1.2,-.5),q(a,p[0][0],3.2)],.35,'putz',(.7,.7,.72),n=4);M.rohr([q(b,p[0][0]+1.2,-.5),q(c,p[0][0],3.2)],.35,'putz',(.7,.7,.72),n=4)
    for t in (.80,.92):
        i=t*14;j=int(i);rr=p[j][0]+(p[j+1][0]-p[j][0])*(i-j);M.dreh(o,[(rr-.3,3+t*h-1.7),(rr+.16,3+t*h-1.6),(rr+.20,3+t*h+1.6),(rr-.3,3+t*h+1.7)],40,'putz',(1.25,.16,.12))
    return [round(x,1),round(y+h+3.5,1),round(z,1),round(p[-1][0],1)]
def gittermast(M,x,y,z,h=26.,g=0.,arme=((.70,5.2),(.82,4.0),(.94,2.6)),fein=True):      # Hochspannungsmast; g = Richtung der Leitung in Grad (0 = x-Achse); Rueckgabe Seilpunkte
    o=v3(x,y,z);l=v3(math.cos(math.radians(g)),0,math.sin(math.radians(g)));q=v3(-l[2],0,l[0]);e=(.85,.88,.92);b0,b1=1.75,.32;w=lambda t:b0+(b1-b0)*min(1,t/.72) if t<.72 else b1;n=9 if fein else 6;T=[1-(1-i/n)**1.0 for i in range(n+1)];E=[(1,1),(1,-1),(-1,-1),(-1,1)];p=lambda t,k:o+(l*E[k%4][0]+q*E[k%4][1])*w(t)+v3(0,h*t,0);r=.075
    for k in range(4):M.rohr([p(0,k)-v3(0,.4,0),p(.72,k),p(1,k)],r,'eisen',e,n=4)
    for i in range(n):
        for k in range(4):M.rohr([p(T[i],k),p(T[i+1],k+1)],r*.55,'eisen',e,n=3);M.rohr([p(T[i],k+1),p(T[i+1],k)],r*.55,'eisen',e,n=3)
    P=[]
    for t,a in arme:
        for s in (-1,1):
            c=o+v3(0,h*t,0);sp=c+q*s*a;M.rohr([c+q*s*b1+l*b1,sp],r*.7,'eisen',e,n=4);M.rohr([c+q*s*b1-l*b1,sp],r*.7,'eisen',e,n=4);M.rohr([c+q*s*b1+v3(0,1.3,0),sp],r*.7,'eisen',e,n=4)
            for i in range(5):M.dreh(sp-v3(0,.35+i*.24,0),[(.05,0),(.17,.02),(.17,.09),(.05,.2)],8,'putz',(.30,.95,.72),extra=LACK)
            P.append(sp-v3(0,1.55,0))
    return P
def leitung(M,a,b,d,r=.028,n=12,tint=(.35,.36,.40)):a,b=np.asarray(a,float),np.asarray(b,float);M.rohr([a*(1-t)+b*t-v3(0,d*4*t*(1-t),0) for t in np.linspace(0,1,n)],r,'eisen',tint,n=3)
