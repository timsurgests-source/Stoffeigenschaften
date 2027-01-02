# Kleinteile: Tafeln, Waescheleine, Kuerbisse, Gemuesebeet, Absperrkette
from bergwerk import *
kugel=ot.kugel
def stelle(M,fn,x,y,z,g=0.,*a,**k):                                                  # im Ursprung gebautes Teil aufstellen, g = Drehung um die Hochachse wie im Spiel (Grad)
    n=Netz();n.rng=M.rng;fn(n,*a,**k);c,s=math.cos(math.radians(g)),math.sin(math.radians(g));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);o=np.array([x,y,z])
    for i in range(len(n.P)):M.P.append(np.asarray(n.P[i])@R.T+o);M.N.append(np.asarray(n.N[i])@R.T);M.UV.append(n.UV[i]);M.L.append(n.L[i]);M.T.append(n.T[i]);M.X.append(n.X[i]);M.I.append(n.I[i]+M.n)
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
            y=boden(x,z)+.08;r=q.uniform(.12,.19);M.dreh((x,y,z),[(r*1.1,.0),(r*1.25,.09),(r*.72,.19),(0,.17)],7,'wiese',np.array((.75,1.05,.72))*q.uniform(.8,1.25))
    for i in range(kuerbisse):x,z=q.uniform(x0,x1),z1+q.uniform(.1,.6);kuerbis(M,x,boden(x,z),z,q.uniform(.15,.27),i+saat)
ru_=lambda p:[round(float(v),3) for v in p]
