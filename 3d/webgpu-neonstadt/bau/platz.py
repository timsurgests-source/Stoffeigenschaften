# Alles zwischen den Haeusern: Spiegelbecken, Laternen, Flammenschalen, grosse Reklamen, Staende, Bushaltestelle, Neonfeld, Schwimmbad, Salzberg mit Hoehle, Schilder, Truhen, Autos, Absperrungen
from hochhaus import *
from haeuser import *
from dinge import *
from neon import *
from hochhaus import *
from anlagen import bank_,sack
from ausbau import bus,haltestelle,kiste
import sonderbauten as so,orte,plan as pl
Y=pl.BODEN;v2=lambda x,z:v3(x,Y,z);EISEN=(.115,.12,.135);DU=('lack',(.075,.08,.09))
# ---------- Laternen ----------
def natriumlaterne(M,x,z,g,f):                    # sechseckiger Fuss, schlanker Mast, gebogener Arm, flacher Hut mit orangem Glas; leuchtet ab Kapitel 1
    o=v2(x,z);d=v3(1 if g==0 else -1,0,0);M.dreh(o,[(.36,-.05),(.34,.12),(.20,.86),(.115,1.0)],6,'lack',EISEN,extra=LACK,glatt=False,deckel=True);M.dreh(o,[(.40,-.05),(.40,.06),(.35,.09)],6,'granit',(1.1,1.1,1.1),glatt=False)
    M.rohr([o+v3(0,.95,0),o+v3(0,3.,0),o+v3(0,5.4,0)],[.078,.068,.058],'lack',EISEN,n=9,extra=LACK);M.dreh(o+v3(0,1.5,0),[(.075,0),(.10,.03),(.10,.09),(.075,.12)],10,'lack',(.55,.38,.18),extra=BLANK)
    b=[o+v3(0,5.4,0)]+[o+d*(1.45*(1-math.cos(a)))+v3(0,5.4+.95*math.sin(a),0) for a in np.linspace(0,1.45,8)[1:]]+[o+d*1.62+v3(0,6.32,0)];M.rohr(b,.045,'lack',EISEN,n=8,extra=LACK);M.rohr([o+v3(0,5.0,0),o+d*.35+v3(0,5.55,0),o+d*.75+v3(0,6.02,0)],.018,'lack',(.5,.35,.18),n=5,extra=BLANK)
    k=o+d*1.75+v3(0,6.02,0);M.dreh(k,[(.47,.0),(.49,.05),(.30,.23),(.10,.31),(.07,.42),(0,.46)],6,'lack',EISEN,extra=LACK,glatt=False);M.dreh(k,[(.46,.0),(.28,.20),(0,.24)][::-1],6,'lack',(1.2,.8,.35),glatt=False)
    with gruppe(M,1,f):M.dreh(k,[(0,-.25),(.18,-.21),(.31,-.11),(.365,.02)],12,'putz',NATRIUM,extra=LAMPE);licht(M,k+v3(0,-.32,0),2.3,NATRIUM,reich=26.,richt=(d[0]*.12,-1,0),schein=1.5,weich=.14)
    k=rahmen(x,Y,z,90);M.kasten(F(k.p(0,.12,.294),k.u,ein(k.v*.74-k.w*.121)),-.10,.10,.14,.48,-.01,.016,'lack',(.16,.16,.18),fase=.004,ohne='w')     # Klappe auf einer Seite des sechseckigen Fusses
    q=rahmen(x,Y,z,180 if g==0 else 0);M.kasten(q,-.17,.17,1.63,1.97,.05,.095,'lack',(.05,.05,.06),fase=.01)                  # Schild mit der Kachel des Natriums, der Strasse zugewandt
    with gruppe(M,1,f):elementkachel(M,q,0,1.80,.32,11,w=.098,farbe=NATRIUM)
    if abs(x-orte.ALLTAG['laterne'][0])<.2 and abs(z-orte.ALLTAG['laterne'][2])<.2:ALLTAG['laterne']=q.p(0,1.80,.10)
def kugellampe(M,x,z,g=0,h=4.3,st=1.0,doppelt=True):     # Quecksilberdampf: zwei Milchglaskugeln, blaeulich weiss, immer an
    f=rahmen(x,Y,z,g);M.dreh(f.o,[(.24,-.05),(.24,.10),(.13,.22),(.10,.62),(.055,.72)],12,'lack',EISEN,extra=LACK);M.rohr([f.p(0,.7,0),f.p(0,h,0)],[.055,.045],'lack',EISEN,n=8,extra=LACK);M.dreh(f.p(0,h,0),[(.05,0),(.09,.05),(.04,.16),(.0,.24)],8,'lack',(.55,.38,.18),extra=BLANK)
    for s in ((-1,1) if doppelt else (1,)):
        M.rohr([f.p(0,h-.45,0)]+[f.p(s*.62*(1-math.cos(a)),h-.45+.38*math.sin(a),0) for a in np.linspace(.2,1.5,6)],.026,'lack',EISEN,n=6,extra=LACK);k=f.p(s*.62,h+.06,0);M.dreh(k-v3(0,.17,0),[(.05,0),(.12,.03),(.13,.07)],10,'lack',(.55,.38,.18),extra=BLANK);kugel(M,k+v3(0,.10,0),.20,QUECK,extra=LAMPE,n=10);licht(M,k+v3(0,.10,0),st*.9,(.62,.86,1.),reich=17.,schein=.95,weich=.16,frei=.3)
def mastleuchte(M,x,z,g,h=8.2):                   # hohe Peitschenleuchte der grossen Strasse, kaltes Licht, immer an
    f=rahmen(x,Y,z,g);M.dreh(f.o,[(.17,-.05),(.17,.9),(.10,1.0)],10,'lack',(.30,.32,.35));M.rohr([f.p(0,.9,0),f.p(0,h-1.2,0)]+[f.p(0,h-1.2+1.1*math.sin(a),2.2*(1-math.cos(a))) for a in np.linspace(.25,1.45,6)],[.085,.065]+[.05]*6,'lack',(.30,.32,.35),n=8);k=f.ab(0,h-.08,2.3);M.kasten(k,-.17,.17,-.05,.12,-.45,.55,'lack',(.30,.32,.35),fase=.04);M.quad(k.p(-.13,-.055,-.38),k.p(.13,-.055,-.38),k.p(.13,-.055,.48),k.p(-.13,-.055,.48),'putz',(.72,.88,1.),extra=LAMPE);licht(M,k.p(0,-.3,0),2.5,(.60,.80,1.),reich=26.,richt=(0,-1,0),schein=1.3,weich=.14)
# ---------- Platz ----------
def becken(M):
    x0,x1,z0,z1=pl.BECKEN;f=F((0,Y,0),(1,0,0),(0,0,-1));k=lambda a,b,c,d,h0,h1,la,ti,**q:M.kasten(F((0,Y,0),(1,0,0),(0,1,0)),a,b,h0,h1,c,d,la,ti,**q)
    for a,b,c,d in ((x0-.55,x1+.55,z0-.55,z0),(x0-.55,x1+.55,z1,z1+.55),(x0-.55,x0,z0,z1),(x1,x1+.55,z0,z1)):k(a,b,c,d,.02,.17,'granit',(1.35,1.32,1.32),fase=.02,teil=1.5,ohne='v');k(a+.08,b-.08,c+.08,d-.08,-.1,.03,'granit',(.5,.5,.5),teil=2.)
    for a,b,n in (((x0,z0),(x1,z0),(0,0,1)),((x1,z1),(x0,z1),(0,0,-1)),((x0,z1),(x0,z0),(1,0,0)),((x1,z0),(x1,z1),(-1,0,0))):q=[v3(a[0],Y-.62,a[1]),v3(b[0],Y-.62,b[1]),v3(b[0],Y+.04,b[1]),v3(a[0],Y+.04,a[1])];M.quad(*q,'granit',(.7,.75,.8),teil=1.6)
    with gruppe(M,0,.2):M.quad(v3(x0,Y-.06,z1),v3(x1,Y-.06,z1),v3(x1,Y-.06,z0),v3(x0,Y-.06,z0),'putz',(1,1,1),extra=WASSER,teil=2.)
    z=[(x0-.47,-z0+.47),(x0-.47,-z1-.47),(x1+.47,-z1-.47),(x1+.47,-z0+.47),(x0-.47,-z0+.47)];roehre(M,f,z,.052,.016,XENON,enden=False);roehrenlicht(M,f,[z],.05,XENON,.045,vor=.12,ab=1.2)
    for a,b in zip(z,z[1:]):roehrenlicht(M,f,[[a,b]],.05,XENON,.05,vor=.14,ab=2.)
def flammenschale(M,x,z,sy):                      # Schale aus Bronze auf schwarzem Granit; brennt ab Kapitel 1 in der Farbe des Elements
    fa=dict(Li=LITHIUM,Na=NATRIUM,K=KALIUM)[sy];Z=dict(Li=3,Na=11,K=19)[sy];o=v2(x,z);f=rahmen(x,Y,z,0);M.kasten(f,-.52,.52,-.05,.14,-.52,.52,'granit',(1.1,1.1,1.1),fase=.02);M.kasten(f,-.36,.36,.14,1.06,-.36,.36,'granit',(.75,.75,.78),fase=.03,teil=.8)
    M.dreh(o+v3(0,1.06,0),[(.16,0),(.12,.10),(.20,.18),(.52,.38),(.66,.62),(.70,.64),(.70,.68),(.62,.68)],20,'lack',(.62,.36,.16),extra=BLANK);M.dreh(o+v3(0,1.06,0),[(.62,.68),(.50,.52),(0,.46)],20,'kies',(.30,.28,.27))
    with gruppe(M,1):
        for g in (0,180):q=rahmen(x,Y,z,g).ab(0,0,.365);elementkachel(M,q,0,.62,.54,Z,w=.004)
        licht(M,o+v3(0,2.35,0),3.0,fa,reich=26.,schein=2.4,weich=.10,frei=.5);kugel(M,o+v3(0,1.62,0),.20,fa,extra=FEUER,n=8,q=(1.9,.5,1.9))
    INFO['flammen'].append([x,Y+1.60,z,.62,1.75,'k1',[round(c,3) for c in fa]])
def reklametafel(M,x,z,g):                        # Alltagsfund neon: Schaustueck des Leuchtwerks
    f=rahmen(x,Y,z,g);[M.rohr([f.p(u,-.05,0),f.p(u,.95,0)],.035,'lack',EISEN,n=7) for u in (-.75,.75)];[M.dreh(f.p(u,0,0),[(.16,-.03),(.15,.03),(.05,.06)],10,'lack',EISEN) for u in (-.75,.75)]
    M.kasten(f,-1.05,1.05,.92,1.98,-.09,.09,'lack',(.030,.028,.036),fase=.02)
    for s in (0,1):q=f if not s else F(f.o,-f.u,f.v);neonschrift(M,q,'NEON',0,1.45,.56,NEON,w=.15,r=.017,hinten=.095,licht_=1.5);rahmenrohr(M,q,-.96,.96,1.00,1.90,HELIUM,w=.125,r=.011,ecke=.10,licht_=.4,schein_=0)
    ALLTAG['neon']=f.p(0,1.45,.12)
def pult(M,x,z,g):                                # Alltagsfund atom: steinernes Pult mit dem Periodensystem zum Nachschlagen
    f=rahmen(x,Y,z,g);M.kasten(f,-.95,.95,-.05,.10,-.42,.42,'granit',(1.2,1.2,1.2),fase=.02);[M.kasten(f,u-.09,u+.09,.10,.95,-.22,.20,'granit',(.85,.85,.88),fase=.02,ohne='vV') for u in (-.7,.7)];k=F(f.p(0,1.0,-.02),f.u,ein(f.v*.80-f.w*.60));M.kasten(k,-1.05,1.05,-.42,.48,-.05,.0,'lack',(.06,.06,.07),fase=.012)
    c=.104
    for Z in range(1,119):s,z_=el.platz(Z);u,v=(s-9.5)*c,.40-((z_-.5) if z_<8 else z_-1.05)*c*.86;elementkachel(M,k,u,v,c*.88,Z,w=.004)
    M.kasten(k,-1.05,1.05,-.42,-.385,0,.02,'lack',(1.1,.72,.30),extra=BLANK,ohne='w');licht(M,k.p(0,0,.5),.22,(.6,.8,1.),reich=6.,richt=k.w,schein=0);ALLTAG['atom']=k.p(0,.05,.03)
def ballons(M,o,n,r=.19,seed=3,h=(1.5,2.6),weit=.62,knoten=None):   # Heliumballons an Schnueren; o = Knoten
    q=np.random.default_rng(seed);o=np.asarray(o,float);P=[];fa=((1.0,.045,.07),(1.0,.42,.03),(.06,.30,1.0),(.55,.10,1.0),(.05,.75,.30),(1.0,.12,.50),(1.0,.75,.08),(.03,.65,.80))
    for i in range(n*40):
        if len(P)>=n:break
        a,d=q.uniform(0,6.28),weit*math.sqrt(q.random());p=v3(math.cos(a)*d,q.uniform(*h),math.sin(a)*d)
        if all(np.linalg.norm(p-k)>r*1.95 for k in P):P.append(p)
    for i,p in enumerate(P):
        c=np.array(fa[i%8]);k=o+p;M.dreh(k,[(0,-1.22*r),(.09*r,-1.20*r),(.06*r,-1.12*r),(.42*r,-.92*r),(.80*r,-.52*r),(1.0*r,0),(.93*r,.42*r),(.66*r,.80*r),(.33*r,.96*r),(0,1.*r)],12,'putz',c*.95,extra=LACK);z=k-v3(0,1.2*r,0);M.rohr([o,o+(z-o)*.5+v3(p[0]*.12,-.05,p[2]*.12),z],.0035,'putz',(.9,.9,.9),n=3)
    return P
def ballonstand(M,x,z,g):
    f,T_=stand(M,x,Y,z,g,((1.5,.16,.30),(1.6,1.5,1.4)),b=2.9,t=1.5,h=2.6);M.kasten(f,-1.25,1.25,2.02,2.46,1.03,1.06,'lack',(.05,.03,.05),fase=.01);neonschrift(M,f.ab(0,0,1.06),'BALLONS',0,2.24,.27,HELIUM,w=.05,licht_=1.4,hinten=.01)
    for u,w in ((-1.0,-.30),(-.55,-.42),(.95,-.3)):zy=f.p(u,0,w-.45);M.dreh(zy,[(.0,0),(.115,.01),(.115,1.05),(.085,1.16),(.03,1.20),(.03,1.28)],12,'lack',(.45,.06,.10) if u!=-.55 else (.55,.50,.42),extra=LACK);M.rohr([zy+v3(0,1.28,0),zy+v3(.10,1.32,0),zy+v3(.12,1.20,.1)],.010,'lack',(1.2,.9,.4),n=5,extra=BLANK)
    ballons(M,f.p(-.95,T_+.02,.2),9,.17,3,(.95,1.75),.55);ballons(M,f.p(1.75,.35,.6),15,.20,8,(1.7,3.1),.75);ballons(M,f.p(-1.75,.30,.5),11,.20,5,(1.8,3.0),.62);[M.kasten(rahmen(*f.p(u,0,.55),g),-.12,.12,0,.32,-.12,.12,'granit',(1.1,1.1,1.1),fase=.02) for u in (1.75,-1.75)]
    for u in (-.35,.0,.35,.62):M.kasten(f,u-.12,u+.12,T_,T_+.05,-.2,.05,'putz',((1.0,.1,.12),(.1,.35,1.),(1.,.7,.1),(.5,.12,.9))[int(u*3)%4],fase=.01)
    for u in (-.8,.8):licht(M,f.p(u,2.0,.25),.55,HELIUM,reich=11.,schein=0,frei=.3)
    M.dreh(f.p(.1,2.35,.2),[(0,0),(.07,.02),(.08,.08),(.03,.14)],10,'putz',(1.,.62,.40),extra=LAMPE);licht(M,f.p(.1,2.3,.25),.03,WARM,schein=.8,reich=3.);ALLTAG['helium']=f.p(-.95,1.25,.45)
def drogerie(M,x,z,g):
    f,T_=stand(M,x,Y,z,g,((.05,.62,.50),(1.5,1.5,1.45)),b=2.9,t=1.5,h=2.6);M.kasten(f,-1.25,1.25,2.02,2.46,1.03,1.06,'lack',(.03,.05,.05),fase=.01);neonschrift(M,f.ab(0,0,1.06),'DROGERIE',0,2.24,.25,TUERKIS,w=.05,licht_=1.4,hinten=.01);r=M.rng
    so.regal(M,f.ab(0,0,-.72),2.6,2.0,.30,(.95,1.32,1.68,1.98),(.62,.70,.68));fa=((.80,.82,.80),(.05,.42,.62),(.80,.12,.16),(.10,.55,.30),(.85,.60,.15),(.45,.20,.60))
    for y in (.95,1.32,1.68):
        u=-1.24
        while u<1.15:
            b_,h_=r.uniform(.05,.10),r.uniform(.14,.27);c=fa[int(r.integers(6))]
            if r.random()<.5:M.kasten(f,u,u+b_,y,y+h_,-.66,-.50,'putz',c,fase=.004,ohne='wv')
            else:M.dreh(f.p(u+b_/2,y,-.56),[(b_*.48,0),(b_*.5,h_*.7),(b_*.2,h_*.8),(b_*.2,h_),(0,h_)],9,'putz',c,extra=LACK)
            u+=b_+.022
    def tube(o,s,ax,farbe):q=F(o,ax,v3(0,1,0));G=[[q.p(s*a,.0+s*(.075*(1-k)*math.sin(t)+.075*(1-k)),s*(.085+.045*k)*math.cos(t)) for t in np.linspace(0,2*math.pi,13)] for a,k in ((0,0),(.08,0),(.30,.25),(.52,.7),(.58,1.))];haut(M,G,'putz',(1.6,1.6,1.55),LACK,mitte=q.p(s*.25,s*.05,0));M.dreh(q.p(-.09*s,.075*s,0),[(0,0),(.052*s,.0),(.048*s,.09*s)],10,'putz',farbe,achse=ax,extra=LACK);M.kasten(q,.10*s,.40*s,.128*s,.134*s,-.05*s,.05*s,'putz',farbe)
    tube(f.p(-.42,T_+.02,.18),1.05,ein(f.u*.95+f.w*.15),(.04,.35,.95));tube(f.p(.35,T_+.02,.28),.62,ein(f.u*.8-f.w*.5),(.85,.10,.12));tube(f.p(.62,T_+.02,.05),.62,ein(f.u*.8+f.w*.5),(.05,.60,.40));ALLTAG['zahnpasta']=f.p(-.15,T_+.14,.18);plakat(M,f.ab(0,0,.745),-.70,.70,.18,.80,'drogerie',w=.0,leucht=.55)
    for u in (-.8,.8):licht(M,f.p(u,2.0,.25),.55,(.75,1.,.92),reich=11.,schein=0,frei=.3)
    M.dreh(f.p(.1,2.35,.2),[(0,0),(.07,.02),(.08,.08),(.03,.14)],10,'putz',(.75,1.,.9),extra=LAMPE)
def leuchtstele(M,x,z,g,titel,vorn,hinten=None,farbe=XENON,h=2.75,b=1.75):      # Wegweiser: dunkle Stele mit leuchtender Schrift, beide Seiten mit eigenen Pfeilen
    f=rahmen(x,Y,z,g);M.kasten(f,-b/2-.10,b/2+.10,-.05,.12,-.22,.22,'granit',(1.2,1.2,1.2),fase=.02);M.kasten(f,-b/2,b/2,.12,h,-.09,.09,'lack',(.040,.044,.055),fase=.02,teil=1.)
    for s,L in ((0,vorn),(1,hinten or vorn)):
        q=f if not s else F(f.o,-f.u,f.v);rahmenrohr(M,q,-b/2+.06,b/2-.06,.20,h-.08,farbe,w=.115,r=.012,ecke=.08,licht_=.5,schein_=.6);neonschrift(M,q,titel,0,h-.33,.20,farbe,w=.13,r=.010,hinten=.095,licht_=.8)
        d=min(.235,(h-1.0)/len(L))
        for i,(pf,tx) in enumerate(L):
            v=h-.70-i*d;p=dict(o=90,u=270,l=180,r=0)[pf]
            for a in pfeil(-b/2+.24,v,.13,p):roehre(M,q,a,.10,.010,GELB,enden=False)
            hh=.098;br=sum(glyphe(c,SANS)[1]+.10 for c in tx)*hh;schrift(M,q,tx,-b/2+.40+min(br,b-.52)/2,v,hh*min(1.,(b-.52)/br),'putz',(.95,.93,.86),w=.092,d=.004,font=SANS,weit=.10,extra=LEUCHT)
# ---------- Strassen ----------
def absperrung(M,x,z,l,g=0,n=None):               # rot-weisse Baken mit Blinklichtern quer ueber die Strasse
    n=n or max(1,round(l/2.6))
    for i in range(n):
        f=rahmen(x,Y,z,g).ab(-l/2+l*(i+.5)/n,0,0);b=l/n*.92
        for y in (.95,.55):
            M.kasten(f,-b/2,b/2,y-.11,y+.11,-.02,.02,'lack',(1.4,1.4,1.35),fase=.004);k=round(b/.42)
            for j in range(k):a=-b/2+b*j/k;M.quad(f.p(a,y-.11,.0215),f.p(a+b/k*.5,y-.11,.0215),f.p(a+b/k*.8,y+.11,.0215),f.p(a+b/k*.3,y+.11,.0215),'putz',(1.1,.05,.03));M.quad(f.p(a+b/k*.5,y-.11,-.0215),f.p(a,y-.11,-.0215),f.p(a+b/k*.3,y+.11,-.0215),f.p(a+b/k*.8,y+.11,-.0215),'putz',(1.1,.05,.03))
        for u in (-b*.38,b*.38):M.rohr([f.p(u,0,.28),f.p(u,1.05,0)],.022,'lack',(.7,.7,.7),n=5);M.rohr([f.p(u,0,-.28),f.p(u,1.05,0)],.022,'lack',(.7,.7,.7),n=5)
        with gruppe(M,0,1.):M.dreh(f.p(-b*.38,1.06,0),[(.05,0),(.09,.03),(.09,.17),(.05,.22),(0,.23)],10,'putz',(1.,.42,.02),extra=LEUCHT);licht(M,f.p(-b*.38,1.17,0),.10,(1.,.42,.02),reich=6.,schein=.9)
def parkbank(M,x,z,g):                            # Bank aus Holzlatten auf Gussfuessen
    f=rahmen(x,Y,z,g);[(M.kasten(f,u-.03,u+.03,0,.42,-.22,.20,'lack',EISEN,fase=.01),M.balken(f.p(u,.40,-.20),f.p(u,.86,-.34),.05,.05,layer='lack',tint=EISEN,fase=0)) for u in (-.72,.72)];[M.kasten(f,-.88,.88,.42,.455,-.20+i*.11,-.11+i*.11,'planken',(1.25,.95,.70),fase=.006,quer=False) for i in range(4)];[M.kasten(F(f.p(0,.55+i*.14,-.255-i*.043),f.u,ein(f.v-f.w*.3)),-.88,.88,0,.10,0,.03,'planken',(1.25,.95,.70),fase=.006) for i in range(3)]
def eimer(M,x,z):o=v2(x,z);M.dreh(o,[(.20,0),(.23,.02),(.25,.78),(.28,.80),(.28,.86),(.23,.87),(.22,.60)],14,'riffel',(.7,.72,.75));M.dreh(o+v3(0,.60,0),[(.22,0),(0,.03)],14,'lack',(.05,.05,.05))
def hydrant(M,x,z):o=v2(x,z);M.dreh(o,[(.17,0),(.17,.05),(.11,.08),(.11,.52),(.14,.54),(.14,.60),(.11,.66),(.05,.74),(.03,.80),(0,.80)],12,'lack',(.95,.10,.05),extra=LACK);[M.dreh(o+v3(0,.42,0),[(.05,.08),(.065,.10),(.065,.19),(0,.20)],8,'lack',(.95,.10,.05),achse=a,extra=LACK) for a in ((1,0,0),(-1,0,0),(0,0,1))]
def telefon(M,x,z,g):                             # Telefonzelle aus Stahl und Glas mit Leuchtkopf
    f=rahmen(x,Y,z,g);ro=(.75,.06,.04)
    for u in (-.46,.40):[M.kasten(f,u,u+.06,0,2.35,w,w+.06,'lack',ro,ohne='vV',extra=LACK) for w in (-.46,.40)]
    M.kasten(f,-.48,.48,2.10,2.42,-.48,.48,'lack',ro,fase=.02,extra=LACK);M.kasten(f,-.48,.48,-.02,.08,-.48,.48,'granit',(1.1,1.1,1.1));[M.kasten(f,-.40,.40,y,y+.05,-.44,-.42,'lack',ro) for y in (.7,1.4)];[M.kasten(f,s*.43-.01,s*.43+.01,y,y+.05,-.40,.40,'lack',ro) for s in (-1,1) for y in (.7,1.4)]
    for i in range(4):q=F(f.o,(f.u,f.w,-f.u,-f.w)[i],f.v);M.quad(q.p(-.40,2.17,.492),q.p(.40,2.17,.492),q.p(.40,2.36,.492),q.p(-.40,2.36,.492),'putz',(1.,.80,.42),extra=LEUCHT);schrift(M,q,'TELEFON',0,2.265,.10,'putz',(.05,.05,.05),w=.497,d=.006,font=SANS,weit=.1)
    M.kasten(f,-.20,.20,1.05,1.75,-.425,-.26,'lack',(.10,.11,.12),fase=.02,extra=LACK);[M.kasten(f,-.10+i*.075,-.05+i*.075,1.22+j*.07,1.265+j*.07,-.26,-.25,'lack',(1.3,1.3,1.3)) for i in range(3) for j in range(4)];M.rohr([f.p(-.24,1.25,-.30),f.p(-.27,1.30,-.24),f.p(-.27,1.55,-.24),f.p(-.24,1.60,-.30)],.026,'lack',(.05,.05,.05),n=6,extra=LACK);licht(M,f.p(0,2.0,0),.30,(1.,.86,.60),reich=6.,schein=0,frei=.2)
def zeitungskiosk(M,x,z,g):                       # kleiner Kiosk mit Zeitungen, Leuchtkasten auf dem Dach
    f=rahmen(x,Y,z,g);b,t,h=2.6,1.7,2.5;fa=(.05,.13,.16);M.kasten(f,-b/2,b/2,-.05,.95,-t/2,t/2,'lack',fa,fase=.02,extra=LACK,ohne='v');[M.kasten(f,u,u+.10,.95,h,w,w+.10,'lack',fa,ohne='vV',extra=LACK) for u in (-b/2,b/2-.10) for w in (-t/2,t/2-.10)];M.kasten(f,-b/2,b/2,.95,h,-t/2,-t/2+.06,'lack',np.array(fa)*1.6,ohne='vV');M.kasten(f,-b/2-.25,b/2+.25,h,h+.14,-t/2-.1,t/2+.55,'lack',fa,fase=.03,extra=LACK);r=M.rng
    M.kasten(f,-b/2+.12,b/2-.12,h+.14,h+.62,-.06,.10,'lack',(.04,.04,.05),fase=.02);[neonschrift(M,(f if s else F(f.o,-f.u,f.v)).ab(0,0,.10 if s else .06),'ZEITUNGEN',0,h+.38,.28,GELB,w=.05,licht_=1.2,hinten=.012) for s in (1,0)];M.kasten(f,-b/2,b/2,.95,1.0,-t/2,t/2+.22,'planken',(1.2,.9,.65),fase=.008)
    for i in range(7):u=-b/2+.26+i*.345;plakat(M,F(f.p(0,1.01,.62),f.u,ein(f.v*.35-f.w*.94)),u-.14,u+.14,-.20,.20,'zeitung',w=.01+.004*(i%2),rand=False)
    for i in range(5):u=-b/2+.32+i*.48;plakat(M,f.ab(0,0,-t/2+.06),u-.19,u+.19,1.45,2.05,('zeitung','games','kino','helium','carbon')[i],w=.012,rand=False)
    M.quad(f.p(-1.0,h-.01,-.5),f.p(1.0,h-.01,-.5),f.p(1.0,h-.01,.4),f.p(-1.0,h-.01,.4),'putz',(1.,.78,.45),extra=LEUCHT);[licht(M,f.p(u,h-.2,.2),.45,WARM,reich=9.,schein=0,frei=.3) for u in (-.6,.6)];[M.kasten(f,-.9+i*.55,-.55+i*.55,.14,.55,t/2,t/2+.012,'putz',((.9,.88,.8),(.8,.3,.1),(.3,.5,.6),(.9,.8,.3))[i],ohne='w') for i in range(4)]
def wartehaus(M,x,z,g):                           # Unterstand der Linie 7 mit Fahrplan im Leuchtkasten
    f=rahmen(x,Y,z,g);b,t,h=3.8,1.5,2.5;st=(.22,.24,.27);[M.kasten(f,u-.05,u+.05,-.05,h,w-.05,w+.05,'lack',st,ohne='vV',extra=LACK) for u in (-b/2,0,b/2) for w in (-t+.1,)];[M.kasten(f,u-.05,u+.05,-.05,h,-.10,0,'lack',st,ohne='vV',extra=LACK) for u in (-b/2,b/2)]
    M.kasten(f,-b/2-.25,b/2+.25,h,h+.12,-t-.1,.35,'lack',st,fase=.03,extra=LACK);[M.kasten(f,u-.012,u+.012,.35,h-.15,-t+.15,-.12,'lack',(.10,.16,.18),extra=DUNKEL) for u in (-b/2,)];[M.kasten(f,a,c,.35,h-.15,-t+.09,-t+.115,'lack',(.10,.16,.18),extra=DUNKEL) for a,c in ((-b/2+.06,-.06),)]
    plakat(M,f.ab(0,0,-t+.12),.18,1.72,.55,2.15,'fahrplan',w=.0,leucht=1.0);plakat(M,F(f.p(b/2-.02,0,-.75),-f.w,f.v),-.48,.48,.5,2.0,'kino',w=.02,leucht=.9);plakat(M,F(f.p(b/2+.02,0,-.75),f.w,f.v),-.48,.48,.5,2.0,'helium',w=.02,leucht=.9)
    [M.kasten(f,-1.6,.0,.42,.47,-t+.25+i*.13,-t+.36+i*.13,'planken',(1.2,.9,.65),fase=.006) for i in range(3)];[M.kasten(f,u-.03,u+.03,0,.42,-t+.3,-t+.55,'lack',st) for u in (-1.4,-.2)];neonschrift(M,f.ab(0,0,.35),'LINIE 7',0,h+.36,.32,GELB,w=.06,licht_=1.2,hinten=.0);[M.rohr([f.p(u,h+.1,.30),f.p(u,h+.55,.30)],.012,'lack',st,n=4) for u in (-.7,.7)];M.quad(f.p(-1.5,h-.005,-1.2),f.p(1.5,h-.005,-1.2),f.p(1.5,h-.005,-.9),f.p(-1.5,h-.005,-.9),'putz',(.80,.92,1.),extra=LEUCHT);[licht(M,f.p(u,h-.25,-.8),.5,KALT,reich=9.,schein=0,frei=.3) for u in (-1,1)]
def litfass_(M,x,z):                              # dreiseitige Plakatsaeule, von innen beleuchtet
    M.dreh(v2(x,z),[(1.02,-.05),(1.02,.22),(.92,.26)],6,'granit',(1.1,1.1,1.1),glatt=False);M.dreh(v3(x,Y+3.1,z),[(.98,0),(1.02,.08),(.60,.42),(0,.55)],6,'lack',(.06,.16,.18),extra=LACK,glatt=False)
    for i,n in enumerate(('helium','kino','sauerstoff','games','magnesia','gold')):a=math.pi/6+i*math.pi/3;d=v3(math.cos(a),0,math.sin(a));f=F(v2(x,z)+d*.80,np.cross(v3(0,1,0),d),(0,1,0));plakat(M,f,-.40,.40,.55,2.85,n,w=.0,leucht=.75);M.kasten(f,-.47,.47,.2,3.12,-.10,.0,'lack',(.06,.16,.18),ohne='w')
def gullydampf(M,x,z,s=1.):gullideckel(M,x,Y+.004,z);so.rauch(v3(x,Y+.05,z),3.2*s,.22,1.1*s,5.,1.,.42,'immer',5)
def muell(M,x,z,g):                               # Tonnen, Saecke und Kartons in der Gasse
    r=M.rng;f=rahmen(x,Y,z,g)
    for i in range(2):o=f.p(-.8+i*.75,0,0);M.dreh(o,[(.27,0),(.29,.05),(.31,.78),(.33,.80)],14,'wellblech',(.75,.75,.78));M.dreh(o+v3(0,.80,0),[(.34,0),(.34,.04),(.10,.13),(0,.13)],14,'wellblech',(.8,.8,.82))
    for i in range(4):p=f.p(.35+.42*i+r.uniform(-.1,.1),.20,r.uniform(-.15,.25));kugel(M,p,.30,(.030,.030,.034),'putz',LACK,8,(1.1,.75,.95));M.dreh(p+v3(0,.20,0),[(.08,0),(.03,.06),(.09,.13)],7,'putz',(.030,.030,.034),extra=LACK)
    for i in range(3):k=rahmen(*f.p(1.9+r.uniform(-.1,.3),.36*(i//2),-.15+.35*(i%2)),g+r.uniform(-20,20));s=r.uniform(.2,.3);M.kasten(k,-s,s,0,.36-.03*(i%2),-s*.8,s*.8,'planken',(3.2,2.3,1.5),fase=.004)
# ---------- Neonfeld ----------
def neonfeld(M):                                  # Glasroehren wachsen wie Schilf aus dem Feld, am Rand niedrige Steine; das Gras selbst leuchtet (src/gras.js)
    cx,cz,rx,rz=pl.GRAS['u'];q=np.random.default_rng(12);P=[];weg=[w for w in pl.WEGE]
    frei=lambda x,z:all(pl._abstand(x,z,p)>w+1.0 for _,p,w in weg)
    schildfrei=lambda x,z:math.hypot(x-40.6,z-43.4)>5.5
    for _ in range(900):
        if len(P)>=22:break
        a,d=q.uniform(0,6.283),math.sqrt(q.uniform(.02,.92));x,z=cx+math.cos(a)*d*rx,cz+math.sin(a)*d*rz
        if frei(x,z) and schildfrei(x,z) and all(math.hypot(x-p[0],z-p[1])>5.2 for p in P) and math.hypot(x-36.4,z-48.8)>5:P.append((x,z))
    INFO['roehren']=[[round(float(x),2),round(float(z),2)] for x,z in P]      # Stoffmon und Kamera halten Abstand (src/stoffmon.js)
    for i,(x,z) in enumerate(P):                  # Buendel aus 5-8 Roehren einer Farbe
        fa=(NEON,ARGON,HELIUM,XENON,NEON,ARGON,GRUEN)[i%7];n=int(q.integers(5,9))
        for k in range(n):
            a,d=q.uniform(0,6.283),q.uniform(.05,.75);o=v2(x+math.cos(a)*d,z+math.sin(a)*d);h=q.uniform(1.0,3.3)*(1.15-d*.5);nx,nz=math.cos(a)*q.uniform(.02,.22),math.sin(a)*q.uniform(.02,.22);pk=[o+v3(nx*t*t*h*.5,t*h,nz*t*t*h*.5) for t in (0,.35,.7,1.)]
            M.dreh(o,[(.06,-.05),(.06,.10),(.04,.12)],8,'lack',(.10,.10,.11));M.rohr(pk,.026,'putz',np.array(fa)*q.uniform(.75,1.05),n=7,extra=ROEHRE);kugel(M,pk[-1],.05,fa,extra=ROEHRE,n=6)
        licht(M,v2(x,z)+v3(0,1.5,0),1.0,fa,reich=13.,schein=1.6,weich=.2)
    for i in range(64):
        a=i/64*6.283;x,z=cx+math.cos(a)*(rx+.3),cz+math.sin(a)*(rz+.3)
        if frei(x,z):s=q.uniform(.16,.34);kugel(M,v2(x,z)+v3(0,s*.25,0),s,(1.0,1.,1.05),'quader',0,6,(1.2,.75,1.))
    f=rahmen(cx-rx+1.,Y,cz-8.,0)                  # Leuchtschrift am Eingang
    x,z=40.6,43.4;f=rahmen(x,Y,z,20);[M.balken(f.p(u,-.1,0),f.p(u,2.9,0),.10,.10,layer='eisen',tint=(.4,.4,.44),fase=0) for u in (-2.4,2.4)];M.kasten(f,-2.6,2.6,1.75,2.85,-.07,.07,'lack',(.03,.03,.038),fase=.02)
    for s in (0,1):g=f if not s else F(f.o,-f.u,f.v);neonschrift(M,g,'NEONFELD',0,2.30,.56,NEON,w=.13,hinten=.075,licht_=1.4);rahmenrohr(M,g,-2.5,2.5,1.84,2.76,ARGON,w=.10,r=.013,ecke=.1,licht_=.5,schein_=.4)
# ---------- Schwimmbad ----------
def schwimmbad(M):
    x0,x1,z0,z1=pl.SCHWIMMBAD;a,b,c,d=pl.POOL;W=F((0,Y,0),(1,0,0),(0,1,0));ka=lambda u0,u1,w0,w1,y0,y1,la,ti,**k:M.kasten(W,u0,u1,y0,y1,w0,w1,la,ti,**k);blau=(.10,.42,.75)
    for p,q,n in (((a,c),(b,c),0),((b,d),(a,d),0),((a,d),(a,c),1),((b,c),(b,d),1)):
        A,E=v3(p[0],0,p[1]),v3(q[0],0,q[1]);u=ein(E-A);L=np.linalg.norm(E-A);f=F(v3(p[0],Y,p[1]),u,(0,1,0));M.quad(f.p(0,-2.45,0),f.p(L,-2.45,0),f.p(L,-.30,0),f.p(0,-.30,0),'kacheln',(.45,.95,1.1),teil=2.);M.quad(f.p(0,-.30,0),f.p(L,-.30,0),f.p(L,.02,0),f.p(0,.02,0),'mosaik',(.18,.75,1.5),teil=2.)
    for q in ((a-.5,b+.5,c-.5,c),(a-.5,b+.5,d,d+.5),(a-.5,a,c,d),(b,b+.5,c,d)):ka(*q,.0,.12,'kacheln',(1.25,1.3,1.3),fase=.02,teil=2.,ohne='v')
    with gruppe(M,2,.75):M.quad(v3(a,Y-.06,d),v3(b,Y-.06,d),v3(b,Y-.06,c),v3(a,Y-.06,c),'putz',(1,1,1),extra=WASSER,teil=2.)
    n=5;B_=(d-c)/n                                 # Bahnen laufen von West nach Ost
    for i in range(1,n):
        z=c+B_*i
        for k in range(48):x=a+.6+(b-a-1.2)*k/47;M.dreh(v3(x-.13,Y-.03,z),[(.03,0),(.075,.03),(.075,.17),(.03,.20)],7,'putz',(1.3,.08,.05) if k%6<3 else (1.5,1.5,1.45),achse=(1,0,0),extra=LACK)
    for i in range(n):                            # Startbloecke am Ostende
        z=c+B_*(i+.5);f=rahmen(b+.55,Y,z,0);M.kasten(f,-.28,.28,.0,.62,-.42,.05,'kacheln',(1.2,1.25,1.3),fase=.02,ohne='v');k=F(f.p(0,.62,-.18),f.u,ein(-f.w+f.v*.13));M.kasten(k,-.30,.30,-.25,.30,0,.05,'lack',blau,fase=.012,extra=LACK);schrift(M,F(f.p(0,.34,-.42),-f.u,f.v),str(i+1),0,0,.26,'putz',(.03,.12,.35),w=.0,d=.006,font=SANS)
    with gruppe(M,2):                              # Unterwasserlicht und Beleuchtung ab Kapitel 2
        for x in np.linspace(a+2.5,b-2.5,6):
            for z in (c,d):licht(M,v3(x,Y+.55,z+(1.2 if z==c else -1.2)),1.15,(.05,.80,1.),reich=17.,schein=0,weich=.05,frei=.2)
        for x,z in ((x0+2,z0+3),(x0+2,z1-3),(x1-2,z1-3),((x0+x1)/2,z0+2)):
            M.dreh(v2(x,z),[(.14,-.05),(.14,.5),(.07,.6)],10,'lack',(1.1,1.15,1.2));M.rohr([v3(x,Y+.5,z),v3(x,Y+6.4,z)],[.06,.045],'lack',(1.1,1.15,1.2),n=8);f=F(v3(x,Y+6.4,z),ein(np.cross(v3(0,1,0),v3((a+b)/2-x,0,(c+d)/2-z))),(0,1,0))
            for s in (-.32,.32):k=F(f.p(s,.15,0),f.u,ein(f.v*.8+f.w*.6));M.kasten(k,-.26,.26,-.2,.2,-.12,.10,'lack',(.3,.32,.35),fase=.02);M.quad(k.p(-.22,-.16,.105),k.p(.22,-.16,.105),k.p(.22,.16,.105),k.p(-.22,.16,.105),'putz',(.8,.95,1.),extra=LAMPE);licht(M,k.p(0,0,.35),2.0,(.70,.92,1.),reich=26.,richt=k.w*.7-v3(0,.7,0),schein=.9,weich=.06)
    def leiter(x,z,s):[M.rohr([v3(x+u,Y-1.2,z),v3(x+u,Y+.55,z),v3(x+u,Y+.78,z+s*.18),v3(x+u,Y+.70,z+s*.42),v3(x+u,Y,z+s*.46)],.022,'eisen',(1.7,1.75,1.8),n=6,extra=BLANK) for u in (-.24,.24)];[M.rohr([v3(x-.24,Y-.2-.3*i,z),v3(x+.24,Y-.2-.3*i,z)],.018,'eisen',(1.7,1.75,1.8),n=5,extra=BLANK) for i in range(3)]
    for x in (a+1.6,b-1.6):leiter(x,c+.04,-1);leiter(x,d-.04,1)
    # Sprungturm am Westende: 1 m und 3 m
    x=a-1.7;z=(c+d)/2;ka(x-1.2,x+.2,z-3.2,z-1.9,.0,1.0,'kacheln',(1.2,1.25,1.3),fase=.03,ohne='v',teil=1.4);ka(x-1.0,a+1.5,z-2.8,z-2.3,1.0,1.07,'lack',blau,fase=.012,extra=LACK);[ka(x-1.3,x+.3,z-.6+i*2.3,z-.35+i*2.3,.0,3.0,'beton',(1.1,1.12,1.15),fase=.03,ohne='v',teil=1.4) for i in (0,1)];ka(x-1.4,x+.5,z-.7,z+2.1,3.0,3.18,'beton',(1.1,1.12,1.15),fase=.03,teil=1.4);ka(x-1.2,a+2.0,z+.45,z+.95,3.18,3.26,'lack',blau,fase=.012,extra=LACK)
    [M.rohr([v3(x-1.3,Y+4.15,zz),v3(x+.4,Y+4.15,zz)],.022,'eisen',(1.6,1.65,1.7),n=6,extra=BLANK) for zz in (z-.65,z+2.05)];[M.rohr([v3(xx,Y+3.18,zz),v3(xx,Y+4.15,zz)],.020,'eisen',(1.6,1.65,1.7),n=5,extra=BLANK) for xx in (x-1.3,x-.45,x+.4) for zz in (z-.65,z+2.05)];[M.rohr([v3(x-1.42,Y,z+.45+s),v3(x-1.42,Y+4.1,z+.45+s)],.025,'eisen',(1.6,1.65,1.7),n=6,extra=BLANK) for s in (0,.5)];[M.rohr([v3(x-1.42,Y+.35+.33*i,z+.45),v3(x-1.42,Y+.35+.33*i,z+.95)],.017,'eisen',(1.6,1.65,1.7),n=5,extra=BLANK) for i in range(9)]
    # Umkleiden mit Kasse an der Suedseite
    f=rahmen((x0+x1)/2-3.,Y,z1-1.,270).ab(-9.,0,0);l=18.;M.kasten(f,0,l,-.05,3.2,-2.9,0,'kacheln',(1.05,1.15,1.2),fase=.03,ohne='v',teil=1.6);M.kasten(f,-.35,l+.35,3.2,3.42,-3.2,1.3,'lack',(.30,.42,.50),fase=.04,extra=LACK,teil=2.)
    for i in range(7):
        u=1.3+i*2.1
        if i==3:so.scheibe(M,f,u-.75,u+.75,.95,2.5,.02,0,1.2,.3);rahmen_(M,f,u-.8,u+.8,.9,2.55,.02,(.9,.95,1.));M.kasten(f,u-.9,u+.9,.86,.93,0,.35,'lack',(1.3,1.35,1.4),fase=.01)
        else:c_=((.9,.12,.08),(.95,.62,.08),(.06,.45,.75),(.1,.6,.35))[i%4];M.kasten(f,u-.42,u+.42,.12,2.15,.0,.05,'planken',np.array(c_)*2.4,fase=.01,ohne='w',teil=1.);[M.kasten(f,u-.30,u+.30,1.5+k*.09,1.55+k*.09,.05,.07,'planken',np.array(c_)*1.8,ohne='w') for k in range(5)];M.dreh(f.p(u+.33,1.05,.05),[(.03,0),(.03,.03),(0,.04)],8,'eisen',(1.6,1.6,1.6),achse=f.w,extra=BLANK)
    for u in (2.4,6.6,10.8,15.):M.dreh(f.p(u,3.19,.7),[(.0,-.05),(.12,-.04),(.14,.0)][::-1],12,'putz',(.85,.95,1.),extra=LAMPE);licht(M,f.p(u,2.9,.7),.45,(.75,.92,1.),reich=9.,richt=(0,-1,0),schein=.5)
    k=f.ab(l/2,3.42,.6);[M.balken(k.p(u,0,-.1),k.p(u,1.75,-.1),.07,.07,layer='eisen',tint=(.5,.52,.55),fase=0) for u in (-5.4,-1.8,1.8,5.4)];neonschrift(M,k,'SCHWIMMBAD',0,1.05,1.05,TUERKIS,w=.05,r=.030,licht_=1.3,hinten=-.05,schein_=.8)
    with gruppe(M,2):                              # Welle und Schwimmer aus Roehren ueber dem Eingang
        w=[(-6.+12.*i/60,.22+.13*math.sin(i*.63)) for i in range(61)];roehre(M,k,w,.05,.026,XENON,enden=False);roehrenlicht(M,k,[w],.05,XENON,.05)
    # Zaun mit Eingaengen im Osten (z 52) und Sueden (x -29), Hochsitz, Liegen, Schirme
    pf=set()
    def zaun_(p,q):
        A,E=v2(*p),v2(*q);L=np.linalg.norm(E-A);n=max(1,round(L/2.4));u=ein(E-A)
        for i in range(n+1):
            o=A+(E-A)*i/n;k_=(round(o[0],2),round(o[2],2));k_ in pf or M.kasten(F(o,u,(0,1,0)),-.03,.03,0,1.5,-.03,.03,'lack',(.85,.95,1.),ohne='v');pf.add(k_)      # Eckpfosten nur einmal
        for y in (.18,1.38):M.rohr([A+v3(0,y,0),E+v3(0,y,0)],.018,'lack',(.85,.95,1.),n=5)
        m=round(L/.14);[M.quad(*[A+(E-A)*(i+.5)/m+u*s+v3(0,y,0) for s,y in ((-.008,.18),(.008,.18),(.008,1.38),(-.008,1.38))],'lack',(.85,.95,1.)) for i in range(m)];[M.quad(*[A+(E-A)*(i+.5)/m+u*s+v3(0,y,0) for s,y in ((.008,.18),(-.008,.18),(-.008,1.38),(.008,1.38))],'lack',(.85,.95,1.)) for i in range(m)]
    for p,q in (((x1,z0),(x1,49.6)),((x1,54.4),(x1,z1+.6)),((x0,z0),(x1,z0)),((x0,z1+.6),(x0,z0)),((x0,z1+.6),(-32.,z1+.6))):zaun_(p,q)
    f=rahmen(x1,Y,52.,180);[M.kasten(f,u-.16,u+.16,-.05,3.0,-.16,.16,'kacheln',(1.1,1.2,1.25),fase=.02,ohne='v') for u in (-2.5,2.5)];M.kasten(f,-2.8,2.8,3.0,3.75,-.14,.14,'lack',(.03,.05,.06),fase=.02);[neonschrift(M,(f if s else F(f.o,-f.u,f.v)).ab(0,0,.14),'SCHWIMMBAD',0,3.38,.44,TUERKIS,w=.05,licht_=1.2,hinten=.01) for s in (1,0)]
    o=v2((a+b)/2-3.,c-1.5);M.rohr([o+v3(-.5,0,-.5),o+v3(-.3,1.9,-.3)],.03,'lack',(1.2,1.25,1.3),n=6);M.rohr([o+v3(.5,0,-.5),o+v3(.3,1.9,-.3)],.03,'lack',(1.2,1.25,1.3),n=6);M.rohr([o+v3(-.5,0,.5),o+v3(-.3,1.9,.3)],.03,'lack',(1.2,1.25,1.3),n=6);M.rohr([o+v3(.5,0,.5),o+v3(.3,1.9,.3)],.03,'lack',(1.2,1.25,1.3),n=6);k=F(o,(1,0,0),(0,1,0));M.kasten(k,-.42,.42,1.88,1.95,-.40,.40,'planken',(1.5,1.4,1.2),fase=.01);M.kasten(k,-.42,.42,1.95,2.6,-.42,-.36,'planken',(1.5,1.4,1.2),fase=.01);[M.rohr([o+v3(-.36,.4+.35*i,.42-.04*i),o+v3(.36,.4+.35*i,.42-.04*i)],.016,'lack',(1.2,1.25,1.3),n=5) for i in range(4)]
    for i in range(6):
        x=a+3.4+i*3.9;f=rahmen(x,Y,z1-5.2,270);M.kasten(f,-.32,.32,.28,.33,-1.0,.45,'lack',(1.2,1.25,1.3),fase=.01);k=F(f.p(0,.32,-1.0),f.u,ein(f.v*.75-f.w*.66));M.kasten(k,-.32,.32,0,.72,-.05,0,'lack',(1.2,1.25,1.3),fase=.01);[M.kasten(f,s*.28-.02,s*.28+.02,0,.28,w,w+.04,'lack',(1.2,1.25,1.3)) for s in (-1,1) for w in (-.9,.35)];M.kasten(f,-.26,.26,.33,.345,-.9,.42,'putz',((.95,.15,.12),(.95,.75,.15),(.10,.45,.80))[i%3])
        if i%2:o=f.p(.95,0,-.4);M.rohr([o,o+v3(0,2.2,0)],.022,'lack',(1.3,1.3,1.3),n=6);markisenschirm(M,o+v3(0,1.95,0),1.25,((.95,.18,.12),(1.5,1.5,1.45)))
    # Alltagsfund chlor: Kanister, Messkoffer und Becherglas am Beckenrand
    f=rahmen(-30.,Y,57.,180);M.kasten(f,-.55,.55,.0,.72,-.30,.30,'lack',(1.1,1.2,1.25),fase=.02,ohne='v',extra=LACK);M.kasten(f,-.46,-.06,.72,1.12,-.14,.14,'putz',(.10,.35,.80),fase=.03,extra=LACK);M.dreh(f.p(-.26,1.12,0),[(.05,0),(.05,.05),(0,.055)],10,'putz',(1.2,.15,.1),extra=LACK);M.kasten(f,-.42,-.10,.82,1.02,.14,.143,'putz',(1.6,1.6,1.5),ohne='w');schrift(M,f,'CHLOR',-.26,.92,.075,'putz',(.05,.05,.06),w=.143,d=.002,font=SANS)
    for i in range(3):M.dreh(f.p(.10+i*.14,.72,.05),[(.045,0),(.045,.16),(.040,.16),(.040,.012)],12,'putz',((1.5,1.5,.4),(1.6,.55,.65),(1.2,1.5,1.4))[i],extra=GEFAESS if i==1 else LACK)
    ALLTAG['chlor']=f.p(-.10,1.05,.16);licht(M,f.p(0,1.7,.4),.25,(.8,.95,1.),reich=6.,schein=0)
def markisenschirm(M,o,r,farben,n=12):            # Sonnenschirm: Kegel aus Streifen
    for i in range(n):
        a,e=2*math.pi*i/n,2*math.pi*(i+1)/n;p,q=o+v3(math.cos(a)*r,0,math.sin(a)*r),o+v3(math.cos(e)*r,0,math.sin(e)*r);s=o+v3(0,.42,0);N_=ein(np.cross(q-p,s-p));N_=N_ if N_[1]>0 else -N_;t=np.array(farben[i%2]);M.add([p,q,s],N_,[(0,0),(.4,0),(.2,.8)],[0,2,1],'putz',t);M.add([p,q,s],-N_,[(0,0),(.4,0),(.2,.8)],[0,1,2],'putz',t*.7)
# ---------- Salzberg und Salzhoehle ----------
def _rausch(seed,n=48):                           # weiches Rauschen, periodisch
    g=np.random.default_rng(seed).random((n,n))
    def f(x,y):x,y=np.asarray(x,float)%n,np.asarray(y,float)%n;i,j=np.floor(x).astype(int),np.floor(y).astype(int);a,b=x-i,y-j;a,b=a*a*(3-2*a),b*b*(3-2*b);q=lambda p,o:g[o%n,p%n];return (q(i,j)*(1-a)+q(i+1,j)*a)*(1-b)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*b-.5
    return f
TOR=dict(x=-74.4,z=2.,b=5.,h=4.3,innen=-82.4)
def torprofil(d=0.):                              # Querschnitt des Gangs von links unten ueber den Scheitel nach rechts unten; d = Zugabe nach aussen
    b,h=TOR['b']/2+d,TOR['h']+d;return [(-b,-.1),(-b,1.),(-b,2.)]+[(math.cos(a)*b,2.+(h-2.)*math.sin(a)) for a in np.linspace(math.pi*.93,math.pi*.07,9)]+[(b,2.),(b,1.),(b,-.1)]
def bergform(x,z):                                # Hoehe des Salzbergs ueber dem Boden
    S=pl.SALZBERG;f=bergform.f;x,z=np.asarray(x,float),np.asarray(z,float);dx,dz=x-S['x'],z-S['z'];a=np.arctan2(dz,dx);r=np.hypot(dx,dz)/(S['r']*(1+.07*np.sin(a*3+1.)+.04*np.sin(a*7+2.)));h=S['h']*np.clip(1-r,0,2)**.92
    h=np.minimum(h,S['h']*.93+np.clip(h-S['h']*.93,0,9)*.4);h=h+(f(x*.16,z*.16)*2.6+f(x*.42+9,z*.42)*1.1+f(x*1.1,z*1.1+5)*.35)*np.clip((1.02-r)*5,0,1)
    t=np.clip(1-np.abs(z-TOR['z'])/5.6,0,1);t=t*t*(3-2*t);g=np.clip((x+92)/6,0,1);dach=(6.1+f(x*.5,z*.5+3)*.8)*np.clip(t*1.7,0,1);h=np.where((x>-92)&(x<=TOR['x']),np.maximum(h,dach*g),h);return np.where(x>TOR['x'],np.minimum(h,np.clip(np.abs(z-TOR['z'])-6.1,0,99)*1.15),h)
bergform.f=_rausch(5)
def salzberg(M):
    n=1.0;X=np.arange(-126,TOR['x']+4.,n);X=np.sort(np.append(X[np.abs(X-TOR['x'])>.4],[TOR['x'],TOR['x']+.02]));Zz=np.arange(-28,27,n);GX,GZ=np.meshgrid(X,Zz);Hh=bergform(GX,GZ);e=.05;hx=(bergform(GX+e,GZ)-bergform(GX-e,GZ))/2/e;hz=(bergform(GX,GZ+e)-bergform(GX,GZ-e))/2/e;N_=np.stack([-hx,np.ones_like(hx),-hz],-1);N_/=np.linalg.norm(N_,axis=-1,keepdims=True)
    P=np.stack([GX,Y+Hh-.12,GZ],-1).reshape(-1,3);m=GX.shape[1];I=[]
    for j in range(len(Zz)-1):
        for i in range(m-1):
            if Hh[j:j+2,i:i+2].max()<.03 or (X[i]>=TOR['x']-.01 and abs(Zz[j]+n/2-TOR['z'])<6.2):continue
            a=j*m+i;I+=[a,a+m,a+1,a+1,a+m,a+m+1]
    ink=np.unique(I);um=np.full(len(P),-1);um[ink]=np.arange(len(ink));s=np.hypot(hx,hz).reshape(-1)[ink];M.add(P[ink],N_.reshape(-1,3)[ink],np.stack([P[ink,0]+P[ink,1]*.4,P[ink,2]-P[ink,1]*.4],1),um[np.array(I)],'salz',np.clip(np.stack([1.02-.05*s,1.02-.03*s,1.04-.01*s],1),.6,1.3),SALZ)
    f=rahmen(TOR['x'],Y,TOR['z'],180);b,h=TOR['b'],TOR['h'];oben=lambda u:float(bergform(TOR['x']-.05,TOR['z']-u))+.25     # Stirnwand mit Tor
    U=np.linspace(-6.4,6.4,33);p=Polygon([(-6.4,-.2)]+[(6.4,-.2)]+[(u,max(.3,oben(u))) for u in U[::-1]]).buffer(0);q_=Polygon(torprofil());M.flaeche(f,p.difference(unary_union([q_,Box(-b/2,-.3,b/2,0)])),'quader',(1.15,1.08,1.06),raster=1.2);M.leibung(f,q_,0,-.85,'quader',(1.0,.95,.93))
    for u,v in zip(U[::2],U[2::2]):M.kasten(F(f.p(u,oben(u),-.15),ein(f.u*(v-u)+f.v*(oben(v)-oben(u))),(0,1,0)),0,math.hypot(v-u,oben(v)-oben(u)),-.10,.18,-.25,.32,'quader',(1.25,1.2,1.18),fase=.03,ohne='w')
    for s in (-1,1):M.kasten(f,s*(b/2+.32)-.26,s*(b/2+.32)+.26,-.1,3.2,-.1,.24,'quader',(1.3,1.25,1.2),fase=.03,ohne='wv');so.werke.wandlampe(M,f.p(s*(b/2+1.4),2.7,0),f.w,LAMPE,1.3);licht(M,f.p(s*(b/2+1.4),2.2,.9),.42,WARM,reich=12.,richt=f.w*.4-f.v,schein=.7)
    with gruppe(M,0):M.kasten(f,-3.6,3.6,4.55,5.55,.02,.18,'lack',(.05,.05,.06),fase=.03,ohne='w');neonschrift(M,f.ab(0,0,.18),'SALZHÖHLE',0,5.02,.62,(1.,.52,.42),w=.07,licht_=1.5,hinten=.012)
    with gruppe(M,2):                              # Flutlicht: der Berg strahlt weiss und blau ueber die Stadt
        for x,z,fa,s in ((-73.,-9.,(.55,.80,1.),4.),(-73.,13.,(.55,.80,1.),4.),(-86.,-25.,(.75,.50,1.),4.),(-86.,23.5,(.75,.50,1.),4.),(-79.,-19.,(.55,.80,1.),4.),(-79.,18.,(.55,.80,1.),4.)):
            d=ein(v3(pl.SALZBERG['x']-x,9.,pl.SALZBERG['z']-z));o=v2(x,z)+v3(0,.35,0);k=F(o,ein(np.cross(v3(0,1,0),d)),v3(0,1,0));M.kasten(k,-.32,.32,-.35,.30,-.22,.22,'lack',(.2,.2,.22),fase=.03);M.quad(k.p(-.27,-.18,.225),k.p(.27,-.18,.225),k.p(.27,.26,.225),k.p(-.27,.26,.225),'putz',fa,extra=LAMPE);licht(M,o+d*1.4+v3(0,.9,0),s*2.0,fa,reich=50.,richt=d,schein=0,weich=.02,weit=14.);licht(M,o+d*.5,.05,fa,schein=1.5,reich=3.)
def wuerfelgruppe(M,o,s,seed,farbe=(1.,.93,.92),leucht=None,n=6,hin=(0,0,0)):       # Steinsalz: verwachsene Wuerfel
    q=np.random.default_rng(seed);o=np.asarray(o,float)
    for i in range(n):
        k=s*q.uniform(.35,1.) if i else s;d=v3(q.uniform(-1,1),0,q.uniform(-1,1))*s*(.9 if i else 0);a=q.uniform(0,6.28);h=ein(v3(q.uniform(-.35,.35),1,q.uniform(-.35,.35)));x=ein(np.cross(h,v3(math.cos(a),0,math.sin(a))));f=F(o+d+v3(0,k*.32,0),x,h);M.kasten(f,-k/2,k/2,-k/2,k/2,-k/2,k/2,'salzfels',np.array(farbe)*q.uniform(.9,1.1),fase=k*.04,extra=SALZ)
    if leucht:farbe_,g,st=leucht;[M.kasten(F(o+v3(u*s,h*s,w*s),(math.cos(j*2.1+seed),0,math.sin(j*2.1+seed)),ein(v3(.22*math.cos(j*2.),1,.22*math.sin(j*2.)))),-k*s,k*s,-k*s,k*s,-k*s,k*s,'salzfels',np.array(farbe_)*.42,fase=.02,extra=LEUCHT) for j,(u,h,w,k) in enumerate(((.05,.78,-.05,.36),(-.42,.58,.30,.25),(.44,.50,.26,.21),(.10,1.18,.02,.15)))]
    if leucht:
        with gruppe(M,g):licht(M,o+v3(0,s*1.35,0)+np.asarray(hin,float),st*.55,farbe_,reich=15.,schein=s*1.3,weich=.62,frei=.6)
def hoehle(M):                                    # Halle unter dem Salzberg: Kuppel aus Salzfels, Saeulen, Wuerfelkristalle in drei Farben
    H_=pl.HOEHLE;f=_rausch(11);cx,cz=H_['x'],H_['z'];na,ne=104,18;ruhig=lambda a:min(1.,max(0.,(abs((a+math.pi)%(2*math.pi)-math.pi)-.30)/.45));P=np.zeros((ne+1,na+1,3));A_n=np.linspace(0,2*math.pi,na+1);E=np.linspace(0,math.pi/2,ne+1)
    for j,e in enumerate(E):
        for i,a in enumerate(A_n):
            c,s=math.cos(e)**.62 if e<math.pi/2-1e-6 else 0.,math.sin(e)**.85;n_=1+ruhig(a)*(.16*float(f((a%(2*math.pi-1e-9))*3.8197,e*4+2))*(1-s*.5)+.07*float(f((a%(2*math.pi-1e-9))*7.6394+3,e*9)));P[j,i]=(cx+math.cos(a)*H_['rx']*c*n_,Y-.1+H_['h']*s*(1+.10*float(f((a%(2*math.pi-1e-9))*3.8197+7,e*3)))*(1 if s<.98 else .97),cz+math.sin(a)*H_['rz']*c*n_)
    for _ in range(24):                           # Hoehlenwand muss ueberall unter der Bergflaeche liegen (sonst sperrt diese das Licht aus: schwarze Flecken)
        z_=(np.asarray(bergform(P[...,0],P[...,2]))+Y-.12<P[...,1]+.7)&(P[...,1]>Y+.2);P[...,0]=np.where(z_,cx+(P[...,0]-cx)*.975,P[...,0]);P[...,2]=np.where(z_,cz+(P[...,2]-cz)*.975,P[...,2])
    P[:,na]=P[:,0];P[ne]=P[ne].mean(0);du=np.roll(P[:,:na],-1,1)-np.roll(P[:,:na],1,1);du=np.concatenate([du,du[:,:1]],1);dv=np.gradient(P,axis=0);N_=np.cross(du,dv);N_/=np.linalg.norm(N_,axis=-1,keepdims=True)+1e-9;mi=np.array([cx,Y+3,cz]);N_*=np.sign(((mi-P)*N_).sum(-1,keepdims=True))+1e-9;N_[ne]=(0,-1,0)
    I=[];tz,tb,th=TOR['z'],TOR['b']/2-.05,TOR['h']-.1
    for j in range(ne):
        for i in range(na):
            c=P[j:j+2,i:i+2].reshape(-1,3).mean(0)
            if c[0]>-88 and abs(c[2]-tz)<tb+.45 and c[1]<Y+th+.4:continue
            a,b_,c_,d=j*(na+1)+i,j*(na+1)+i+1,(j+1)*(na+1)+i+1,(j+1)*(na+1)+i;I+=[a,b_,c_,a,c_,d]
    L_=np.cumsum(np.linalg.norm(np.diff(P[::-1],axis=0,prepend=P[-1:]),axis=-1).mean(1))[::-1].repeat(na+1);Q=P.reshape(-1,3);W_=np.tile(A_n,ne+1);Nn=N_.reshape(-1,3);t=Q[I[:3]];k=np.cross(t[1]-t[0],t[2]-t[0]);I=np.array(I).reshape(-1,3);I=I if k@Nn[I[0,0]]>0 else I[:,::-1];sch=np.clip(.86+.25*np.array([float(f(p[1]*2.2+p[0]*.12,p[2]*.1)) for p in Q]),.55,1.2)[:,None];M.add(Q,Nn,np.stack([np.cos(W_)*L_,np.sin(W_)*L_],1),I,'salzfels',np.array([1.04,.94,.92])*sch,SALZ)
    xs=np.linspace(TOR['x']-.85,TOR['innen'],8);G=[]       # Gang von der Stirnwand bis in die Halle
    for x in xs:
        r_=0. if x in (xs[0],xs[-1]) else 1.;G.append([v3(x,Y+v,tz-u)+v3(0,1,0)*float(f(x*1.1+u,v*1.3))*.25*(v>.5)*r_+v3(0,0,1)*float(f(x*1.3,v*1.1+u))*.35*(-1 if u<0 else 1)*r_ for u,v in torprofil()])
    Gp=np.array(G);nr,nk=Gp.shape[:2];du=np.gradient(Gp,axis=0);dv=np.gradient(Gp,axis=1);Nn=np.cross(du,dv);Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)+1e-9;Nn*=np.sign(((np.array([0,Y+1.8,tz])*np.array([0,1,1])+Gp*np.array([1,0,0])-Gp)*Nn).sum(-1,keepdims=True))+1e-9;I=[]
    for j in range(nr-1):
        for i in range(nk-1):a=j*nk+i;I+=[[a,a+1,a+nk+1],[a,a+nk+1,a+nk]]
    Q=Gp.reshape(-1,3);I=np.array(I);k=np.cross(Q[I[0,1]]-Q[I[0,0]],Q[I[0,2]]-Q[I[0,0]]);I=I if k@Nn.reshape(-1,3)[I[0,0]]>0 else I[:,::-1];M.add(Q,Nn.reshape(-1,3),np.stack([Q[:,0],Q[:,1]+Q[:,2]],1),I,'salzfels',(1.02,.93,.91),SALZ)
    q_=Polygon(torprofil(.02));g=rahmen(TOR['innen']-.25,Y,tz,0);a_=Polygon([(-tb-1.3,-.2),(tb+1.3,-.2),(tb+1.3,2.6),(tb+.5,th+1.1),(-tb-.5,th+1.1),(-tb-1.3,2.6)]);M.flaeche(g,a_.difference(unary_union([q_,Box(-tb-.05,-.3,tb+.05,0)])),'quader',(1.10,1.02,1.0),raster=1.);M.leibung(g,q_,0,-.3,'quader',(1.0,.95,.93));M.leibung(g,a_,0,-2.6,'quader',(1.05,.98,.96),aussen=True)      # gemauerter Bogen am Eingang der Halle
    for x in (-76.4,-79.6,-82.1):                 # Holzausbau im Gang
        for s in (-1,1):M.balken(v3(x,Y-.1,tz+s*(tb-.28)),v3(x,Y+3.3,tz+s*(tb-.42)),.22,.22,layer='planken',tint=(1.1,.9,.72))
        M.balken(v3(x,Y+3.35,tz-tb+.15),v3(x,Y+3.35,tz+tb-.15),.24,.24,layer='planken',tint=(1.1,.9,.72));o=v3(x,Y+3.2,tz);M.rohr([o,o-v3(0,.25,0)],.012,'eisen',(.5,.5,.5),n=4);M.dreh(o-v3(0,.52,0),[(.0,0),(.09,.03),(.10,.20),(.05,.27)],10,'putz',(1.,.62,.30),extra=LAMPE);licht(M,o-v3(0,.45,0),.12,WARM,reich=10.,schein=.8,frei=.3)
    q=np.random.default_rng(3);rand=[]
    for i,a in enumerate(np.linspace(.42,2*math.pi-.42,17)):        # Kristallgruppen am Rand der Halle
        r=q.uniform(.86,.95);p=(cx+math.cos(a)*H_['rx']*r,Y-.1,cz+math.sin(a)*H_['rz']*r);fa,g,st=((NATRIUM,0,.26),((.55,.12,1.),0,.30),((1.,.07,.03),0,.25),((.35,.75,1.),2,.36),((1.,.40,.55),2,.36))[i%5];wuerfelgruppe(M,p,q.uniform(.75,1.35),40+i,(1.03,.95,.94),(fa,g,st),7,(-math.cos(a)*1.5,.2,-math.sin(a)*1.5))
    for i,(x,z,s) in enumerate(((-101.5,-4.5,1.25),(-90.5,-5.,1.0),(-98.,5.2,1.1),(-105.,2.5,.9))):wuerfelgruppe(M,(x,Y-.05,z),s,80+i,(1.05,.92,.90),(((.55,.12,1.),NATRIUM,(1.,.07,.03),(.35,.75,1.))[i],0,.30),6)
    for i in range(26):                           # Zapfen an der Decke
        a,r=q.uniform(0,6.28),q.uniform(.1,.74);x,z=cx+math.cos(a)*H_['rx']*r,cz+math.sin(a)*H_['rz']*r;y=Y+H_['h']*(1-r**2.6)**.5*.97;l=q.uniform(.5,1.8);M.dreh((x,y-l,z),[(0,0),(.05,l*.25),(.13,l*.7),(.30,l+.15)],8,'salzfels',(1.08,1.0,.98),extra=SALZ)
    for x,z,r in ((-104.8,-6.6,.62),(-88.6,5.6,.55),(-107.2,4.6,.5)):M.dreh((x,Y-.1,z),[(r*1.9,0),(r*1.2,.7),(r*.8,2.2),(r*.75,3.6),(r*1.0,5.0),(r*2.0,6.6)],14,'salzfels',(1.04,.95,.93),extra=SALZ,umf=6.)
    with gruppe(M,2):licht(M,(cx,Y+6.2,cz),.8,(1.,.66,.55),reich=26.,richt=(0,-1,0),schein=0,frei=1.2,weich=.16)
    licht(M,(cx,Y+4.6,cz),.24,(.80,.62,1.),reich=24.,schein=0,frei=1.2,weich=1.5);lore(M,-86.4,-3.4,20)
def lore(M,x,z,g):                                # Grubenwagen voll Salz auf einem Stueck Gleis
    f=rahmen(x,Y,z,g);[M.kasten(f,-2.4,2.4,.02,.10,s*.35-.03,s*.35+.03,'eisen',(.7,.6,.55)) for s in (-1,1)];[M.kasten(f,-2.2+i*.75,-2.0+i*.75,-.02,.05,-.55,.55,'planken',(.9,.75,.6)) for i in range(7)]
    for u in (-.42,.42):[M.dreh(f.p(u,.24,s*.32),[(.17,0),(.17,.07),(.13,.08),(0,.08)],14,'eisen',(.7,.68,.68),achse=f.w*s) for s in (-1,1)]
    p=[(-.75,.95),(-.55,.32),(.55,.32),(.75,.95)];[M.quad(f.p(p[i][0],p[i][1],-.42),f.p(p[i+1][0],p[i+1][1],-.42),f.p(p[i+1][0],p[i+1][1],.42),f.p(p[i][0],p[i][1],.42),'eisen',(1.1,.75,.5)) for i in range(3)];[M.flaeche(F(f.p(0,0,s*.42),f.u*s,f.v),Polygon([(x_*s,y) for x_,y in p]).buffer(0),'eisen',(1.2,.8,.55),raster=9) for s in (1,-1)];n=8;[M.add([f.p(0,1.25,0),f.p(math.cos(a)*.74,.93+.02*(i%2),math.sin(a)*.41),f.p(math.cos(a+math.pi/4)*.74,.93,math.sin(a+math.pi/4)*.41)],ein(f.v+(f.u*math.cos(a+.39)+f.w*math.sin(a+.39))*.5),[(0,0),(.6,0),(.6,.4)],[0,2,1],'salz',(1.,1.,1.),SALZ) for i,a in enumerate(np.linspace(0,2*math.pi,n,endpoint=False))]
def salzlager(M):                                 # Alltagsfund kochsalz: Haufen, Saecke und ein Salzstreuer als Schaustueck
    from anlagen import salzhaufen
    x,z=orte.ALLTAG['kochsalz'][0],orte.ALLTAG['kochsalz'][2];salzhaufen(M,x-1.6,Y-.05,z+1.6,1.7,1.35);[sack(M,x+1.3+.1*i,Y+.24*i,z+1.2,20*i) for i in range(2)];sack(M,x+2.1,Y,z+1.4,70);f=rahmen(x,Y,z,270);M.kasten(f,-.35,.35,0,.62,-.35,.35,'planken',(1.3,1.0,.75),fase=.015,ohne='v',teil=.8);M.dreh(f.p(0,.62,0),[(.14,0),(.17,.03),(.13,.34),(.12,.36)],14,'putz',(1.3,1.4,1.45),extra=LACK);M.dreh(f.p(0,.62,0),[(.125,.36),(.12,.46),(.06,.52),(0,.53)],14,'eisen',(1.7,1.7,1.75),extra=BLANK);ALLTAG['kochsalz']=f.p(0,.86,0);licht(M,f.p(0,1.9,.5),.35,WARM,reich=8.,schein=0)
# ---------- Alles setzen ----------
def baue(teil,soll,boden):
    if soll('reklame'):so_=teil('reklame',51);ausleger(so_,rahmen(-7.,Y,78.,180).ab(-8.,0,0),'ARGON',14.9,6.2,1.72,ARGON,(.55,.22,1.),b=3.1,aus=.55,licht_=1.5)
    if soll('reklame'):so_=teil('reklame',51);ausleger(so_,rahmen(7.,Y,67.,0).ab(-7.5,0,0),'NEON',1.1,6.2,2.05,NEON,WARM,b=3.5,aus=.55,licht_=1.6)
    if soll('mitte'):
        M=teil('mitte',61);becken(M);[flammenschale(M,*q) for q in pl.FLAMMEN];reklametafel(M,orte.ALLTAG['neon'][0],orte.ALLTAG['neon'][2],180);pult(M,0.,-7.5,90);ballonstand(M,-13.,11.,90);drogerie(M,13.,11.,90)
        for x,z,g in ((-18.6,-7.2,0),(18.6,-7.2,0),(-17.,17.4,0),(17.,17.4,0),(-9.4,2.2,90),(9.4,2.2,90)):kugellampe(M,x,z,g)
        for x,z,g in ((-17.,-1.,180),(17.,-1.,0),(-17.,3.6,180),(17.,5.4,0),(-5.,-7.2,270),(5.,-7.2,270),(-21.8,16.,180)):parkbank(M,x,z,g)
        for x,z in ((-17.,1.3),(17.,1.9),(7.6,-7.6),(-11.4,20.8),(11.4,20.8)):eimer(M,x,z)
        litfass_(M,-19.2,8.6);telefon(M,23.9,6.2,0);hydrant(M,-8.6,22.6);hydrant(M,24.2,-21.)
        for x0,x1,z0,z1 in pl.BEETE:                # Pflanzbeete an der Tafelwand
            f=F((0,Y,0),(1,0,0),(0,1,0));[M.kasten(f,a,b,-.05,.46,c,d,'granit',(1.2,1.2,1.2),fase=.03,ohne='v',teil=1.4) for a,b,c,d in ((x0,x1,z0,z0+.22),(x0,x1,z1-.22,z1),(x0,x0+.22,z0+.21,z1-.21),(x1-.22,x1,z0+.21,z1-.21))];M.quad(v3(x0,Y+.38,z1),v3(x1,Y+.38,z1),v3(x1,Y+.38,z0),v3(x0,Y+.38,z0),'erde',(.8,.8,.8),teil=1.);r=M.rng;[busch(M,v3(r.uniform(x0+.5,x1-.5),Y+.38,r.uniform(z0+.4,z1-.4)),r.uniform(.25,.5),n=14) for _ in range(10)]
        leuchtstele(M,*orte.SCHILDER['wegweiser'],90,'NEONSTADT',[('o','ELEMENTARIUM'),('r','ELEMENTLABOR'),('r','ARCHIV'),('r','ATOMSCHMIEDE'),('r','KERNLABOR'),('l','LEUCHTWERK'),('l','ELEKTROLADEN'),('l','SALINE + SALZHÖHLE')],[('o','LICHTERSTRASSE'),('o','ROHSTOFFAMT'),('o','BUS LINIE 7'),('r','SCHWIMMBAD'),('l','NEONFELD'),('u','ELEMENTARIUM')])
        leuchtstele(M,*orte.SCHILDER['tafel'],90,'DIE TAFEL',[('r','SPALTEN = FAMILIEN'),('u','ZEILEN = SCHALEN')],farbe=HELIUM,h=1.75)
    if soll('strassen'):
        M=teil('laternen',62);n=len(pl.LATERNEN);[natriumlaterne(M,x,z,g,min(1.,max(0.,(z-28)/66))*.9) for x,z,g in pl.LATERNEN]
        M=teil('strasse_s',63)
        for s in (-1,1):
            for z0,z1 in (((25.,49.8),(54.4,91.2)) if s<0 else ((25.,55.),(59.4,91.2))):bordstein(M,[(s*4.1,z0),(s*4.1,z1)],boden,h=.07,b=.18,seite=-s)
        for x,z in ((-1.6,34.),(1.8,71.)):gullydampf(M,x,z)
        for x,z in ((2.2,44.),(-2.,63.),(1.5,84.)):gullideckel(M,x,Y+.004,z)
        for x,z,g in ((-6.,34.6,180),(6.1,39.2,0),(-6.1,66.,180),(6.1,75.6,0)):parkbank(M,x,z,g)
        for x,z in ((-6.2,36.2),(6.2,37.6),(-6.2,67.8),(6.2,60.2),(6.3,77.4)):eimer(M,x,z)
        hydrant(M,-4.9,46.6);hydrant(M,4.9,64.4);muell(M,-9.2,55.3,270);muell(M,10.4,55.6,90)
        auto(M,-3.0,Y,44.,270,(.05,.20,.26),(.40,.38,.33));auto(M,3.0,Y,68.6,90,(.36,.040,.045),(.42,.38,.31));auto(M,3.05,Y,79.,90,(.46,.31,.045),(.10,.10,.11))
        M=teil('strasse_g',64)                      # grosse Strasse im Sueden
        for i,x in enumerate((-96.,-72.,-48.,-24.,24.,48.,72.,96.)):mastleuchte(M,x,103.0 if i%2 else 90.9,270 if i%2 else 90)
        for x0,x1 in ((-106.,-30.6),(-27.4,-7.),(7.,28.3),(31.7,102.)):bordstein(M,[(x0,91.4),(x1,91.4)],boden,h=.07,b=.18,seite=-1)
        bordstein(M,[(-106.,102.6),(102.,102.6)],boden,h=.07,b=.18,seite=1);absperrung(M,103.6,97.,11.,0);absperrung(M,-107.2,97.,11.,0)
        haltestelle(M,8.4,Y,91.0,90);wartehaus(M,pl.HALTE['x']+5.4,pl.HALTE['z']-.2,90);eimer(M,20.6,89.4);fahrradstaender(M,25.4,Y,88.6,90,5)
        for x,g,c,d in ((-20.,180,(.42,.04,.035),(.42,.38,.31)),(-38.,180,(.04,.16,.32),(.38,.39,.40)),(37.,180,(.38,.36,.31),(.08,.08,.09)),(52.,180,(.05,.24,.17),(.40,.38,.32))):auto(M,x,Y,93.0 if x<0 else 93.0,g,c,d)
        for x in (-31.,33.,70.):gullydampf(M,x,97.,1.2)
        
        M=teil('strasse_o',65)                      # Oststrasse zur Atomschmiede, Weg zum Kernlabor
        for x,z in ((31.,-.4),(43.,6.4),(57.5,-.4),(69.,6.4)):kugellampe(M,x,z,0)
        for x,z in ((33.,-26.4),(48.,-26.2),(59.6,-30.6),(74.4,-14.)):kugellampe(M,x,z,0)
        for s,L in ((1,((27.,.4),(73.,.4))),(-1,((27.,5.6),(73.,5.6)))):bordstein(M,[*L],boden,h=.07,b=.16,seite=s)
        for x,z in ((38.,3.4),):gullydampf(M,x,z)
        auto(M,60.5,Y,1.75,180,(.05,.22,.24),(.40,.38,.33));muell(M,41.2,-1.4,90);eimer(M,57.2,-.2)
        M=teil('strasse_w',66)
        for x,z in ((-31.,-.6),(-43.,6.3),(-55.6,-.7),(-68.,6.3)):kugellampe(M,x,z,0)
        for x,z in ((-34.,-26.6),(-48.8,-14.),(-51.6,-33.)):kugellampe(M,x,z,0)
        for s,L in ((-1,((-27.,.4),(-43.6,.4))),(-1,((-48.4,.4),(-71.,.4))),(1,((-27.,5.6),(-71.,5.6)))):bordstein(M,[*L],boden,h=.07,b=.16,seite=s)
        auto(M,-35.5,Y,1.75,0,(.42,.25,.05),(.40,.38,.33));gullydampf(M,-52.5,3.2);muell(M,-37.8,8.2,180);salzlager(M)
    if soll('feld'):M=teil('feld',67);neonfeld(M);[kugellampe(M,x,z,0,3.6,.7) for x,z in ((20.4,54.4),(60.2,29.))]
    if soll('bad'):schwimmbad(teil('bad',68));M=teil('bad');[kugellampe(M,x,z,0,3.6,.7) for x,z in ((-17.,49.4),(-27.,80.),(-53.,39.),(-36.,39.))]
    if soll('salz'):salzberg(teil('salzberg',69));hoehle(teil('hoehle',70))
    if soll('bus'):bus(teil('bus',23),F((pl.BUS['x'],Y+.02,pl.BUS['z']-.0),(1,0,0),(0,1,0)))
    for i,(x,z,g) in orte.TRUHEN.items():
        if soll('truhen'):truhe(teil(f'vor_t{i}',90+i),x,Y,z,g);truhe(teil(f'nach_t{i}',90+i),x,Y,z,g,True);licht(teil(f'nach_t{i}'),(x,Y+.6,z),.15,WARM,reich=4.,schein=.6)
