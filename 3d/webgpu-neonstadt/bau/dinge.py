# Kleinteile der Stadt: Marktbuden und Waren, Backofen, Kueche, Fahrraeder, Auto, Park, Garten, Sportplatz, Testfeld, Umspannwerk, Strassenmoebel
# f = Rahmen am Boden: Mitte des Gegenstands, u entlang der Front, v hoch, w nach vorn (rahmen(x,y,z,g))
from werke import *
from ausbau import tisch,kiste,haufen,FARBE,glyphe
SANS='LiberationSans-Bold';HOLZ=(1.25,1.02,.84);DUNKEL_=(.72,.60,.52);ROT_=(1.45,.20,.13);TEAL=(.16,.46,.46);CREME=(1.62,1.45,1.15);GELB_=(1.75,1.10,.18);ZINK=(.56,.59,.62);WEISS_=(1.75,1.72,1.62)
def kugel(M,p,r,farbe,layer='putz',extra=0,n=10,q=(1,1,1)):
    p=np.asarray(p,float);M.dreh(p,[(max(r*math.sin(a),0)*q[0],-r*math.cos(a)*q[1]) for a in np.linspace(.0,math.pi,n)],n+4,layer,farbe,extra=extra)
def ei_(M,p,l,r,farbe,d,layer='putz',extra=0,n=9,hoch=.75):      # Laib: laengliche Form entlang d
    p=np.asarray(p,float);d=ein(np.asarray(d,float));G=[]
    q=np.cross(v3(0,1,0),d);q=ein(q)
    for a in np.linspace(0.02,math.pi-.02,n):G.append([p-d*l/2*math.cos(a)+(q*math.cos(b)+v3(0,1,0)*hoch*max(math.sin(b),-.35))*r*math.sin(a)**.7 for b in np.linspace(-.5,math.pi+.5,9)])
    haut(M,G,layer,farbe,extra,mitte=p)
def schirm(M,o,r,farbe,h=.2,extra=LAMPE,innen=(1.6,1.5,1.3)):     # Lampenschirm mit Birne, o = Unterkante Mitte
    M.dreh(o,[(r,0),(r*1.03,r*.12),(r*.70,r*.52),(r*.26,r*.80),(r*.20,r*1.15),(0,r*1.18)],14,'lack',farbe);M.dreh(o,[(r*.98,.004),(r*.66,r*.48),(.03,r*.62)][::-1],14,'putz',innen);M.dreh(o,[(0,-r*.16),(r*.22,-r*.08),(r*.27,r*.14),(r*.12,r*.42)],8,'putz',(1.6,1.35,.9),extra=extra);return [round(float(q),3) for q in np.asarray(o,float)-v3(0,r*.25,0)]
def lichterkette(M,a,b,durch=.6,ab=.55,farben=((2.,1.45,.65),),extra=STROM,r=.05):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);n=max(3,round(L/ab));p=lambda t:a*(1-t)+b*t-v3(0,4*durch*t*(1-t),0);M.rohr([p(t) for t in np.linspace(0,1,max(7,n//2+2))],.010,'eisen',(.25,.25,.28),n=3)
    for i in range(1,n):c=p(i/n);M.dreh(c,[(.0,-r*2.3),(r*.8,-r*1.7),(r,-r*1.0),(r*.45,-r*.2),(r*.42,r*.3)],6,'putz',farben[i%len(farben)],extra=extra)
# ---------- Marktbude aus Holz mit Giebel ----------
def bude(M,x,y,z,g,text,akzent,b=2.8,t=2.0,holz=HOLZ,lampe_=LAMPE,ketten=True,gross=.24):
    f=rahmen(x,y,z,g);h=2.35;gi=.95;tr=.96;hb,ht=b/2,t/2;ak=A_(*akzent);F_=f.ab(-hb,0,ht);S=F(f.p(hb,0,ht),-f.w,f.v);N_=F(f.p(-hb,0,-ht),f.w,f.v);R=F(f.p(hb,0,-ht),-f.u,f.v)
    M.kasten(f,-hb-.06,hb+.06,-.3,.10,-ht-.06,ht+.10,'planken_grau',(.9,.86,.8),fase=.01,teil=.9);M.quad(f.p(-hb+.05,.102,ht),f.p(hb-.05,.102,ht),f.p(hb-.05,.102,-ht),f.p(-hb+.05,.102,-ht),'planken',(.8,.7,.6),teil=.9)
    gp=lambda L:Polygon([(0,.10),(L,.10),(L,h),(L/2,h+gi),(0,h)])
    M.flaeche(R,gp(b),'planken',holz,raster=1.);M.flaeche(F(f.p(-hb,0,-ht+.05),f.u,f.v),gp(b),'planken',A_(*holz)*.95,raster=1.)
    for q,s in ((S,1),(N_,-1)):M.flaeche(q,Box(0,.10,t,h),'planken',holz,raster=1.);M.flaeche(F(q.p(0 if s>0 else 0,0,-.05),q.u,q.v),Box(0,.10,t,h),'planken',A_(*holz)*.95,raster=1.,rueck=True)
    M.kasten(F_,0,b,.10,tr-.06,-.06,0,'lack',ak,fase=.01);n=round(b/.46)
    for i in range(n):M.kasten(F_,b*i/n+.05,b*(i+1)/n-.05,.20,tr-.16,0,.02,'lack',ak*1.25,fase=.008,ohne='w')
    M.kasten(F_,-.05,b+.05,tr-.06,tr,-.62,.30,'planken',(1.55,1.32,1.05),fase=.012,teil=.8)
    for u in (0,b):M.kasten(F_,u-.06,u+.06,.0,h,-.08,.05,'balken',DUNKEL_,fase=.01);M.kasten(R,u-.06,u+.06,.0,h,-.06,.05,'balken',DUNKEL_,fase=.01)
    M.kasten(F_,.06,b-.06,h-.24,h-.10,-.09,.03,'balken',DUNKEL_,fase=.01);G=Polygon([(0,h-.10),(b,h-.10),(hb,h+gi-.05)]);M.flaeche(F_,G,'planken',A_(*holz)*1.05,raster=1.);M.flaeche(F(F_.p(0,0,-.05),F_.u,F_.v),G,'planken',A_(*holz)*.8,raster=1.,rueck=True)
    br=(sum(glyphe(c,SANS)[1]+.12 for c in text)-.12)*gross;gr=gross*min(1,(b-.5)/br);M.kasten(F_,hb-min(br/2,b/2-.2)-.14,hb+min(br/2,b/2-.2)+.14,h-.17,h-.17+gr*1.9,.03,.08,'lack',ak*.7,fase=.015,ohne='w');schrift(M,F_,text,hb,h-.17+gr*.95,gr,'putz',(1.9,1.65,1.05),w=.08,d=.02,font=SANS,weit=.12)
    # Dach mit Ueberstand, Schindeln
    ue=.34;sl=math.hypot(hb,gi);a,c=hb/sl,gi/sl
    for s in (-1,1):
        vv=f.u*(-s)*a+f.v*c;o=f.p(s*hb,h,0)-vv*ue;uu=f.w*(-s);oo=o+f.w*(s*(ht+.16)) if s>0 else o-f.w*(ht+.16)
        L=t+.16+.42;oo=(f.p(hb,h,ht+.42)-vv*ue) if s>0 else (f.p(-hb,h,-ht-.16)-vv*ue);uu=-f.w if s>0 else f.w;g_=F(oo,uu,vv);M.kasten(g_,0,L,0,sl+ue+.03,.0,.05,'schiefer',(1.05,.95,.92),teil=1.2);M.flaeche(g_,Box(0,0,L,sl+ue),'planken',A_(*holz)*.7,raster=1.5,w=-.002,rueck=True)
        w0=L if s>0 else L
        q=(-.01,.05) if s>0 else (L-.05,L+.01);M.kasten(g_,q[0],q[1],-.02,sl+ue+.06,-.10,.09,'lack',ak,fase=.01)
        if ketten:lichterkette(M,g_.p(.02 if s>0 else L-.02,.05,-.12),g_.p(.02 if s>0 else L-.02,sl+ue,-.12),.02,.26,r=.036)
    M.kasten(f,-hb+.12,hb-.12,1.46,1.50,-ht+.05,-ht+.38,'planken',(1.4,1.2,1.0),fase=.008,ohne='w');M.kasten(f,-hb+.12,hb-.12,1.92,1.96,-ht+.05,-ht+.34,'planken',(1.4,1.2,1.0),fase=.008,ohne='w')
    M.rohr([f.p(0,h+gi-.06,.1),f.p(0,h+.02,.1)],.008,'eisen',(.2,.2,.2),n=4);li=schirm(M,f.p(0,h-.16,.1),.17,ak*.8,extra=lampe_);return f,tr,li      # Waren: Theke bei v=tr, w von ht-.62 bis ht+.30; Borde bei 1.50 und 1.96
def stand(M,x,y,z,g,farben,b=2.5,t=1.35,text=None,h=2.45,tuch=True):    # offener Stand mit gestreiftem Dach
    f=rahmen(x,y,z,g);hb,ht=b/2,t/2
    for u in (-hb,hb):
        for w,hh in ((ht,h-.42),(-ht,h)):M.rohr([f.p(u,-.1,w),f.p(u,hh,w)],.028,'lack',(.9,.86,.8),n=7)
    M.rohr([f.p(-hb,h,-ht),f.p(hb,h,-ht)],.022,'lack',(.9,.86,.8),n=6);k=f.ab(0,0,-ht);markise(M,k,-hb-.10,hb+.10,h+.02,aus=t+.40,fall=.56,farben=farben,streifen=.36,w=-.04)
    T_=.90;M.kasten(f,-hb+.06,hb-.06,T_-.05,T_,-ht+.10,ht-.02,'planken',(1.5,1.3,1.05),fase=.01,teil=.8)
    if tuch:
        n=round(b/.36);fa=[A_(*q)*.62 for q in farben]
        for i in range(n):u0,u1=-hb+.05+(b-.1)*i/n,-hb+.05+(b-.1)*(i+1)/n;M.quad(f.p(u0,.10,ht),f.p(u1,.10,ht),f.p(u1,T_-.0,ht-.012),f.p(u0,T_-.0,ht-.012),'putz',fa[i%2],teil=.5)
        for s in (-1,1):q=[f.p(s*(hb-.05),.10,-s*(ht-.1) if s<0 else ht),f.p(s*(hb-.05),.10,ht if s<0 else -ht+.1),f.p(s*(hb-.05),T_,ht if s<0 else -ht+.1),f.p(s*(hb-.05),T_,-ht+.1 if s<0 else ht)];q=[f.p(hb-.05,.1,ht),f.p(hb-.05,.1,-ht+.1),f.p(hb-.05,T_,-ht+.1),f.p(hb-.05,T_,ht)] if s>0 else [f.p(-hb+.05,.1,-ht+.1),f.p(-hb+.05,.1,ht),f.p(-hb+.05,T_,ht),f.p(-hb+.05,T_,-ht+.1)];M.quad(*q,'putz',fa[0]*.9,teil=.5)
    if text:
        M.kasten(f,-hb*.80,hb*.80,h-.50,h-.14,ht+.30,ht+.335,'lack',A_(*farben[0])*.50,fase=.012);schrift(M,f,text,0,h-.32,.185,'putz',WEISS_,w=ht+.335,d=.012,font=SANS,weit=.10)
        for u in (-hb*.7,hb*.7):M.rohr([f.p(u,h-.45,ht+.30),f.p(u,h-.10,-.1)],.012,'eisen',(.4,.4,.45),n=5)
    return f,T_
def tafel(M,x,y,z,g,zeilen,b=.62,h=.95,farbe=(.05,.075,.07)):          # Klapptafel mit Kreideschrift
    f=rahmen(x,y,z,g)
    for s in (1,-1):
        a=ein(f.v-f.w*s*.20);q=F(f.p(-b/2*s,0,s*.22),f.u*s,a);M.kasten(q,0,b,.06,h,-.018,.0,'balken',(1.2,.95,.75),fase=.006);M.flaeche(q,Box(.045,.11,b-.045,h-.045),'putz',farbe,raster=9,w=.004)
        if s>0:
            for i,tx in enumerate(zeilen):schrift(M,q,tx,b/2,h-.17-i*.155,min(.095,.42/max(len(tx),1)*1.15),'putz',((1.5,1.45,1.3),(1.7,1.2,.4),(.7,1.4,1.4))[i%3],w=.005,d=.002,font='LiberationSans-Regular')
# ---------- Waren ----------
def kerze_(M,p,r,h,farbe,an_=True,extra=0):
    p=np.asarray(p,float);M.dreh(p,[(r,0),(r,h*.96),(r*.9,h),(r*.55,h-.012),(0,h-.014)],10,'putz',farbe,extra=LACK);M.rohr([p+v3(0,h-.015,0),p+v3(0,h+.022,0)],.004,'putz',(.04,.04,.04),n=4)
    if an_:M.dreh(p+v3(0,h+.014,0),[(.004,0),(.013,.018),(.011,.036),(.003,.062),(0,.066)],7,'putz',(1.9,1.25,.45),extra=FEUER)
def kerzenwaren(M,f,tr,ht,r):
    fa=((1.5,.14,.10),(1.7,1.55,1.2),(.12,.42,.85),(.20,.80,.35),(1.6,.95,.12),(.75,.22,.95),(1.55,.40,.65))
    for i in range(15):u=-1.2+i*.171;kerze_(M,f.p(u,tr,ht+.10+.07*(i%2)),r.uniform(.028,.042),r.uniform(.12,.30),fa[i%7],i%2==0)
    for i in range(12):u=-1.15+i*.21;kerze_(M,f.p(u,tr,ht-.16+.05*(i%3)),r.uniform(.035,.055),r.uniform(.10,.24),fa[(i*3+1)%7],i%3==0)
    for v,m in ((1.50,14),(1.96,12)):
        for i in range(m):kerze_(M,f.p(-1.18+i*2.36/(m-1),v,-ht+.21),r.uniform(.03,.055),r.uniform(.14,.34),fa[int(r.integers(7))],False)
    for s in (-1,1):                               # Kerzenleuchter auf der Theke
        o=f.p(s*1.12,tr,ht-.02);M.dreh(o,[(.075,0),(.06,.02),(.014,.05),(.014,.30),(.03,.32),(0,.33)],10,'lack',GOLD,extra=BLANK)
        for q in (-1,0,1):e=o+f.u*q*.11+v3(0,.36-.03*abs(q),0);M.rohr([o+v3(0,.24,0),o+f.u*q*.07+v3(0,.22,0),e-v3(0,.03,0)],.008,'lack',GOLD,n=5,extra=BLANK);M.dreh(e,[(.0,-.03),(.03,-.02),(.034,.0)],8,'lack',GOLD,extra=BLANK);kerze_(M,e,.013,.13,WEISS_,True)
def wunderwaren(M,f,tr,ht,r):
    for i in range(7):                             # Buendel in Bechern
        o=f.p(-1.1+i*.36,tr,ht-.05);M.dreh(o,[(.05,0),(.062,.14),(.055,.14),(.05,.02)],10,'lack',((1.3,.2,.4),(.2,.4,1.),(1.5,.9,.15))[i%3])
        for k in range(9):a,q=r.uniform(0,6.28),r.uniform(.02,.10);e=o+v3(math.cos(a)*q*1.3,.44+r.uniform(-.05,.04),math.sin(a)*q*1.3);m=o+(e-o)*.42;M.rohr([o+v3(0,.05,0),m],.003,'eisen',(.9,.9,.95),n=3);M.rohr([m,e],.0065,'putz',(.42,.42,.46),n=4)
    for i in range(6):                             # Schachteln mit Stern
        q=f.ab(-1.12+i*.42,tr,ht+.12);c=((.10,.08,.28),(1.2,.10,.18),(.06,.28,.40))[i%3];M.kasten(q,0,.30,0,.19,-.05,.03,'lack',c,fase=.006);platte(M,q,Polygon([(.15+R_*math.sin(j*math.pi/5),.095+R_*math.cos(j*math.pi/5)) for j in range(10) for R_ in ((.075 if j%2==0 else .032),)]),.03,.034,'lack',GOLD,extra=BLANK,rueck=False)
    for v in (1.50,1.96):
        for i in range(9):q=f.ab(-1.2+i*.27,v,-ht+.30);M.kasten(q,0,.21,0,r.uniform(.2,.33),-.16,0,'lack',((1.2,.10,.18),(.10,.08,.28),(1.6,.95,.15),(.06,.28,.40))[int(r.integers(4))],fase=.006)
def stabwaren(M,f,tr,ht,r):
    fa=((.35,2.,.45),(2.,.55,1.2),(.4,1.1,2.),(2.,1.35,.25),(1.3,.5,2.))
    for i in range(6):
        o=f.p(-1.08+i*.43,tr,ht-.04);M.dreh(o,[(.07,0),(.08,.20),(.074,.20),(.066,.01)],12,'putz',(1.1,1.2,1.25),extra=LACK)
        for k in range(8):a,q=r.uniform(0,6.28),r.uniform(.01,.05);b_=o+v3(math.cos(a)*q,.02,math.sin(a)*q);e=b_+v3(math.cos(a)*q*1.6,.40+r.uniform(-.06,.03),math.sin(a)*q*1.6);M.rohr([b_,e],.0085,'putz',fa[i%5],n=5,extra=LEUCHT);kugel(M,e,.010,(.2,.2,.2),n=5)
    for i in range(5):                             # Leuchtringe an der Wand
        c=f.p(-1.0+i*.5,2.16-.28*(i%2)*0,-ht+.09);R_=.13;q=F(c,f.u,f.v);M.rohr([q.p(R_*math.cos(a),-.02+R_*math.sin(a),0) for a in np.linspace(0,2*math.pi,17)],.010,'putz',fa[(i+2)%5],n=5,extra=LEUCHT)
    for i in range(16):q=f.p(-1.15+i*.153,1.51,-ht+.2);M.rohr([q,q+v3(0,.24,0)],.012,'putz',fa[i%5],n=5,extra=LEUCHT)
    for i in range(4):q=f.p(-.75+i*.5,tr+.012,ht+.17);M.rohr([q-f.u*.13,q+f.u*.05+f.w*.012,q+f.u*.13+f.w*.05],.010,'putz',fa[i%5],n=6,extra=LEUCHT)
def kissen_(M,c,u,w,b,t,h,farbe,layer='lack',extra=LACK,n=7,q=3.2):      # weiches Kissen
    c=np.asarray(c,float);u,w=ein(np.asarray(u,float)),ein(np.asarray(w,float));v=np.cross(w,u);v=v if v[1]>0 else -v;k=lambda s:max(0,1-abs(s)**q)**.5
    for sg in (1,-1):haut(M,[[c+u*(b/2*(-1+2*i/n))+w*(t/2*(-1+2*j/n))+v*(h/2+sg*h/2*k(-1+2*i/n)*k(-1+2*j/n)) for j in range(n+1)] for i in range(n+1)],layer,farbe,extra,mitte=c+v*h/2)
def kissenwaren(M,f,T_,ht,r):
    fa=((1.35,.10,.10),(.10,.38,1.05),(1.6,.62,.10),(.35,.12,.75),(.10,.62,.42))
    for i in range(7):
        for j in range(2):
            c=f.p(-1.0+i*.33,T_,-.28+j*.36);a=r.uniform(-.3,.3);u=f.u*math.cos(a)+f.w*math.sin(a);kissen_(M,c,u,np.cross(u,v3(0,1,0)),.24,.17,.055,fa[(i+j*2)%5] if not (i==4 and j==1) else (1.7,1.75,1.8));M.dreh(c+v3(0,.052,0)+u*.06,[(.022,0),(.022,.006),(0,.008)],10,'lack',STAHL,extra=BLANK)
    kissen_(M,f.p(-.15,T_+.05,-.45),f.u,ein(f.v*.8-f.w*.5),.42,.30,.08,(1.5,.12,.10))
def imbiss(M,x,y,z,g,farbe=(.42,1.0,.98)):                    # runder Anhaenger mit Klappe; Front = Verkaufsseite
    f=rahmen(x,y,z,g);l,t,h0,h1=3.7,1.95,.48,2.62;fa=A_(*farbe);n=15;u0,u1=-l/2,l/2;cr=A_(*CREME)*.58
    pr=lambda k:[(-l/2*k*math.copysign(abs(math.cos(a))**.55,math.cos(a)),(h0+h1)/2+(h1-h0)/2*k*math.copysign(abs(math.sin(a))**.55,math.sin(a))) for a in np.linspace(0,2*math.pi,41)[:-1]]
    P=Polygon(pr(1.));oe=Box(-1.05,1.20,1.25,2.20)
    for s,ww in ((1,t/2),(-1,-t/2)):
        q=F(f.p(0,0,ww),f.u*s,f.v);p=P if s>0 else P;d=p.difference(oe) if s>0 else p;lo=d.intersection(Box(-9,0,9,1.10));ho=d.intersection(Box(-9,1.10,9,9));M.flaeche(q,lo,'lack',fa,raster=2,extra=LACK);M.flaeche(q,ho,'lack',cr,raster=2,extra=LACK);M.kasten(q,-l/2+.02,l/2-.02,1.07,1.13,0,.02,'lack',STAHL,ohne='w',extra=BLANK)
    pp=pr(1.);k=len(pp)
    for i in range(k):
        (a,b_),(c,d)=pp[i],pp[(i+1)%k];nn=ein(f.u*(d-b_)-f.v*(c-a));nn=nn if (nn@(f.u*(a+c)/2+f.v*((b_+d)/2-(h0+h1)/2)))>0 else -nn;q=[f.p(a,b_,t/2),f.p(a,b_,-t/2),f.p(c,d,-t/2),f.p(c,d,t/2)];sg=np.cross(q[1]-q[0],q[2]-q[0])@nn;M.quad(*(q if sg>0 else q[::-1]),'lack',cr if (b_+d)/2>1.10 else fa,extra=LACK,teil=0)
    F_=F(f.p(0,0,t/2),f.u,f.v);M.leibung(F_,oe,0,-.08,'lack',STAHL);M.kasten(F_,-1.15,1.35,1.12,1.18,-.30,.34,'lack',STAHL,fase=.01,extra=BLANK)      # Theke
    q=innenraum(M,F_,-1.35,1.5,.10,t-.12,2.45,boden=('riffel',(1,1,1)),wand_=('lack',(.95,.95,.92)),decke=('lack',(1.0,1.0,.95)),fl=.55)
    a=ein(f.w*1.0+f.v*.52);kl=F(F_.p(-1.05,2.20,.0),f.u,a);M.kasten(kl,0,2.3,0,1.0,-.03,0,'lack',fa,fase=.01,extra=LACK)       # Klappe
    for u in (-1.0,1.2):M.rohr([F_.p(u,1.75,.01),kl.p(u+1.05,.72,-.03)],.012,'eisen',STAHL,n=5)
    M.kasten(F_,-.95,1.15,3.02,3.44,-.34,-.24,'lack',ROT_,fase=.03);leuchtschrift(M,F_,'IMBISS',.10,3.23,.26,(2.,1.4,.6),w=-.24);[M.rohr([F_.p(u,2.5,-.29),F_.p(u,3.05,-.29)],.025,'lack',STAHL,n=6) for u in (-.7,.9)];schrift(M,F_,'IMBISS',-1.02,.80,.19,'lack',CREME,w=.004,d=.004,font='LiberationSerif-Bold',weit=.14)
    for i in range(9):M.dreh(kl.p(.14+i*.25,.97,-.05),[(0,-.05),(.03,-.02),(.03,.02)],6,'putz',(2.,1.5,.7),extra=STROM)
    # Herdplatte mit Pfanne und Spiegelei auf der Theke
    M.kasten(F_,-.62,.18,1.18,1.26,-.36,.20,'eisen',(.45,.45,.5),fase=.012);o=F_.p(-.28,1.262,-.06);M.dreh(o,[(.0,.006),(.15,.006),(.19,.045),(.198,.045),(.155,-.002),(0,-.002)][::-1],20,'eisen',(.25,.25,.27));M.rohr([o+f.w*.19+v3(0,.035,0),o+f.w*.42+v3(0,.07,0)],.013,'eisen',(.2,.2,.22),n=6)
    G=[];r=M.rng;ph=r.random(4)*6
    M.add([o+v3(0,.016,0)]+[o+v3(math.cos(a)*(.105+.02*math.sin(3*a+ph[0])+.012*math.sin(5*a+ph[1])),.011,math.sin(a)*(.105+.02*math.sin(3*a+ph[0])+.012*math.sin(5*a+ph[1]))) for a in np.linspace(0,2*math.pi,22,endpoint=False)],(0,1,0),[(0,0)]*23,sum([[0,(i+1)%22+1,i+1] for i in range(22)],[]),'putz',WEISS_,LACK);M.dreh(o+v3(.015,.014,.01),[(.042,0),(.034,.016),(.018,.024),(0,.026)],12,'putz',(1.9,1.02,.10),extra=LACK)
    M.dreh(o+f.u*.62+f.w*.05,[(.035,0),(.038,.10),(.02,.14),(.012,.18),(0,.185)],10,'lack',ROT_);M.dreh(o+f.u*.72+f.w*.05,[(.035,0),(.038,.10),(.02,.14),(.012,.18),(0,.185)],10,'lack',GELB_)
    for i in range(3):M.dreh(F_.p(.62+i*.20,1.18,-.05),[(.0,.004),(.07,.004),(.085,.018),(.078,.0),(0,0)][::-1],14,'putz',WEISS_,extra=LACK)
    for s in (-1,1):                               # Raeder, Kotfluegel, Stuetzen, Deichsel
        o=f.p(.35,.34,s*(t/2-.10));M.dreh(o,[(0,-.10),(.33,-.10),(.345,-.07),(.345,.07),(.33,.10),(.21,.10)],20,'putz',(.05,.05,.055),achse=f.w*s);M.dreh(o,[(.21,.09),(.17,.07),(.09,.10),(.05,.115),(0,.12)],16,'lack',cr,achse=f.w*s,extra=LACK);haut(M,[[f.p(.35+math.cos(a)*(R_),.34+math.sin(a)*R_,s*(t/2+w)) for w,R_ in ((-.02,.44),(.10,.43),(.13,.38))] for a in np.linspace(-.1,math.pi+.1,13)],'lack',fa*.8,LACK,mitte=f.p(.35,.34,0),rueck=.3)
        for u in (-1.5,1.5):M.rohr([f.p(u,.55,s*.7),f.p(u,.0,s*.7)],.03,'eisen',(.6,.6,.65),n=6)
    M.kasten(f,-l/2+.3,l/2-.3,.40,.52,-t/2+.2,t/2-.2,'eisen',(.4,.4,.45));M.rohr([f.p(l/2-.3,.46,.5),f.p(l/2+.95,.44,0),f.p(l/2-.3,.46,-.5)],.035,'eisen',(.5,.5,.55),n=6);M.dreh(f.p(l/2+.95,.44,0),[(0,-.05),(.06,-.03),(.06,.05),(0,.07)],10,'eisen',(.5,.5,.55));M.rohr([f.p(l/2+.7,.46,0),f.p(l/2+.7,.0,0)],.028,'eisen',(.5,.5,.55),n=6)
    li=schirm(M,F_.p(.1,2.0,-.55),.16,fa*.6,extra=LAMPE);return li,o
def automat(M,x,y,z,g,text='HANDWÄRMER',farbe=ROT_):            # Warenautomat
    f=rahmen(x,y,z,g);b,t,h=1.05,.78,1.98;fa=A_(*farbe)*.72;k=f.ab(-b/2,0,0);M.kasten(k,0,b,.06,h,-t,0,'lack',fa,fase=.035,extra=LACK,ohne='wvW');M.kasten(k,.06,b-.06,.0,.08,-t+.04,-.06,'eisen',(.3,.3,.33))
    fe=Box(.09,.62,.74,1.62);fr=Box(.0,.06,b,h);M.flaeche(k,fr.buffer(-.03).difference(fe),'lack',fa,raster=2,w=.001,extra=LACK);M.leibung(k,fe,0,-.30,'lack',(.9,.9,.9));M.flaeche(k,fe,'putz',(1.15,1.25,1.3),raster=9,w=-.30,extra=STROM)
    platte(M,k,fe.buffer(.03,join_style=1).difference(fe),0,.02,'lack',STAHL,extra=BLANK,rueck=False);M.kasten(k,.10,b-.10,1.70,1.90,0,.015,'lack',(.06,.06,.08),ohne='w');leuchtschrift(M,k,text,b/2,1.80,.072,(2.,1.35,.4),w=.01,weit=.12)
    for i in range(4):
        v=.64+i*.245;M.kasten(k,.09,.74,v,v+.012,-.29,-.03,'lack',STAHL,extra=BLANK)
        for j in range(5):q=k.ab(.115+j*.125,v+.012,-.07);c=((1.4,.32,.06),(.10,.42,.75),(1.55,.95,.12),(.12,.55,.35))[i];M.kasten(q,0,.095,0,.145,-.10,0,'lack',c,fase=.008);M.kasten(q,.02,.075,.05,.10,0,.002,'putz',WEISS_,ohne='w')
    M.kasten(k,.81,.97,1.28,1.52,0,.02,'lack',(.08,.08,.10),fase=.006,ohne='w');M.kasten(k,.83,.95,1.42,1.49,.02,.024,'putz',(.3,1.9,.6),extra=STROM,ohne='w')
    for i in range(9):M.kasten(k,.835+(i%3)*.042,.865+(i%3)*.042,1.30+(i//3)*.036,1.326+(i//3)*.036,.02,.03,'lack',STAHL,extra=BLANK,ohne='w')
    M.kasten(k,.85,.93,1.10,1.20,0,.025,'lack',STAHL,extra=BLANK,ohne='w');M.kasten(k,.14,.70,.26,.50,0,.012,'lack',(.05,.05,.06),ohne='w');M.kasten(k,.18,.66,.29,.47,.012,.022,'lack',STAHL,ohne='w',extra=BLANK)
    for i in range(3):kissen_(M,k.p(.24+i*.17,.17,-.02)*0+k.p(.24+i*.17,.24,.05),f.u,ein(f.v+f.w*.3),.12,.09,.022,(1.5,.75,.3))
def kiosk(M,x,y,z,g,text='BATTERIEN',farbe=(.10,.34,.40)):       # achteckiger Kiosk mit Kupferkuppel
    f=rahmen(x,y,z,g);o=f.o;R_=1.62;fa=A_(*farbe);a0=math.atan2(f.w[2],f.w[0]);p=lambda k,r,h:o+v3(math.cos(a0+(k-.5)*math.pi/4)*r,h,math.sin(a0+(k-.5)*math.pi/4)*r);L=2*R_*math.sin(math.pi/8)
    for k in range(8):
        a,b=p(k+1,R_,0),p(k,R_,0);q=F(a,b-a,(0,1,0));q=q if q.w@(a-o)>0 else F(b,a-b,(0,1,0));M.kasten(q,-.05,L+.05,-.2,.16,-.2,.06,'quader',STEIN,fase=.02,ohne='wv');offen=k in (0,1,7);wa=Box(0,.16,L,2.62);fe=Box(.10,1.0,L-.10,2.25)
        M.flaeche(q,wa.difference(fe),'lack',fa,raster=1.5);M.leibung(q,fe,0,-.06,'lack',fa*.9);M.kasten(q,.14,L-.14,.28,.86,0,.02,'lack',fa*.7,fase=.008,ohne='w')
        if not offen:M.flaeche(q,fe,'putz',(8/128.,.6,.5),raster=9,w=-.05,extra=GLAS);M.kasten(q,L/2-.02,L/2+.02,1.0,2.25,-.05,-.01,'lack',fa,ohne='wvV');M.flaeche(q,Box(.02,.18,L-.02,2.6),'planken',(1.1,.95,.8),raster=1.5,w=-.07,rueck=True)
        else:M.kasten(q,-.02,L+.02,.96,1.02,-.40,.26,'planken',(1.5,1.25,1.),fase=.012)
        M.kasten(q,-.03,L+.03,2.30,2.72,.0,.05,'lack',(.05,.12,.15),fase=.01,ohne='w');M.dreh(b,[(.055,0),(.055,2.62)],8,'lack',GOLD,extra=BLANK)
        if k in (0,2,6):leuchtschrift(M,q,text if k==0 else '+  −',L/2,2.51,.15 if k==0 else .24,(1.9,1.45,.4),w=.05,weit=.06)
        c,d=p(k+1,R_+.42,2.70),p(k,R_+.42,2.70);M.quad(c,d,p(k,.70,3.42),p(k+1,.70,3.42),'kupfer',(.70,.85,.80),teil=.8);M.quad(d,c,p(k+1,R_-.05,2.72),p(k,R_-.05,2.72),'planken',(.9,.8,.7));M.add([p(k,R_,2.66),p(k+1,R_,2.66),o+v3(0,2.66,0)],(0,-1,0),[(0,0),(1.2,0),(.6,1.5)],[0,1,2] if np.cross(p(k+1,R_,0)-p(k,R_,0),o-p(k,R_,0))[1]<0 else [0,2,1],'planken',(1.1,.95,.8));M.kasten(F(c,d-c,(0,1,0)) if F(c,d-c,(0,1,0)).w@(c-o)>0 else F(d,c-d,(0,1,0)),0,np.linalg.norm(c-d),-.06,.05,-.05,.02,'lack',GOLD,ohne='w',extra=BLANK)
    M.quad(*[o+v3(math.cos(a0+s*math.pi/2+.78)*1.6,.12,math.sin(a0+s*math.pi/2+.78)*1.6) for s in (3,2,1,0)],'planken',(.9,.8,.7));M.dreh(o,[(.72,3.40),(.66,3.72),(.40,3.98),(.12,4.08),(.10,4.2),(.0,4.22)],16,'kupfer',(.70,.85,.80))
    b_=o+v3(0,4.18,0);M.dreh(b_,[(0,0),(.21,0),(.21,.42)],16,'lack',(.08,.09,.11));M.dreh(b_,[(.212,.42),(.212,.70),(.19,.73),(.07,.74),(.07,.80),(0,.80)],16,'lack',(1.45,.62,.12))
    q=F(o,f.u,f.v);r=M.rng                          # Waren: Batterien und Taschenlampen
    for i in range(3):
        for j in range(4):c=q.p(-.45+i*.12,1.02,1.45+.0-j*.10);M.dreh(c,[(.026,0),(.026,.075)],8,'lack',(.08,.09,.11));M.dreh(c,[(.0265,.075),(.0265,.105),(.010,.107),(.010,.118),(0,.118)],8,'lack',(1.45,.62,.12))
    for i in range(3):c=q.p(.16+i*.17,1.06,1.42);M.dreh(c,[(.0,0),(.028,.0),(.028,.17),(.045,.21),(.045,.25),(.04,.25)],10,'lack',((1.4,.12,.10),(1.5,1.0,.1),(.1,.4,.8))[i],achse=f.w);M.dreh(c+f.w*.245,[(.041,0),(0,.004)],10,'putz',(2.,1.8,1.3),achse=f.w,extra=LAMPE if i==0 else LACK)
    li=schirm(M,o+v3(0,2.42,0),.2,(1.4,1.3,1.1),extra=LAMPE);return li
def backofen(M,x,y,z,g):                                          # gemauerter Holzbackofen; Rueckgabe Muendung (Mitte)
    f=rahmen(x,y,z,g);b,t=2.5,2.3;tw=(.95,.88,.84);k=f.ab(-b/2,0,0);S,N_,R=seiten(k,b,t);nis=bogen(b/2,.12,1.25,.62,.18);mu=bogen(b/2,1.08,1.0,.62,.42,10);P=Box(0,-.3,b,2.05)
    M.flaeche(k,P.difference(unary_union([nis,mu])),'ziegel2',tw,raster=.8);M.leibung(k,nis,0,-.7,'ziegel2',A_(*tw)*.7);M.flaeche(k,nis,'putz',(.03,.025,.02),raster=9,w=-.7);M.leibung(k,mu,0,-.95,'ziegel2',A_(*tw)*.55);M.flaeche(k,mu,'putz',(.05,.035,.025),raster=9,w=-.95);bogenring(M,k,b/2,1.08,1.0,.62,.42,'ziegel',(.8,.75,.75),breite=.2,vor=.03)
    for q,l in ((S,t),(N_,t),(R,b)):M.flaeche(q,Box(0,-.3,l,2.05),'ziegel2',tw,raster=.9)
    M.kasten(k,.35,b-.35,1.0,1.08,-.05,.42,'quader',STEIN,fase=.02);M.kasten(k,-.08,b+.08,2.05,2.17,-t-.08,.08,'quader',STEIN,fase=.02,teil=.9);M.dreh(k.p(b/2,2.15,-t/2),[(1.12,0),(1.08,.22),(.85,.50),(.45,.68),(0,.74)],22,'putz',(1.35,1.2,1.0),umf=5);schornstein(M,k.p(b/2,1.9,-t+.35),1.95,b=.55,t=.5,layer='ziegel',tint=(.9,.84,.8))
    r=M.rng
    for i in range(11):M.dreh(k.p(b/2-.5+(i%5)*.23+(i//5)*.09,.19+(i//5)*.17,-.62),[(0,0),(.078,0),(.078,.52),(0,.52)],8,'balken',A_(1.2,1.,.85)*r.uniform(.8,1.1),achse=f.w,glatt=False)
    for i,(u,c) in enumerate(((-.22,(1.25,.62,.22)),(.24,(1.35,.75,.30)))):o=k.p(b/2+u,1.08,-.34-.1*i);M.dreh(o,[(.10,0),(.145,.10),(.14,.10)],14,'eisen',(.5,.5,.55));M.dreh(o,[(.14,.085),(.15,.13),(.12,.19),(.06,.215),(0,.22)],14,'putz',c)
    o=k.p(b+.05,0,.35);M.rohr([o,k.p(b-.10,2.3,.10)],.018,'balken',(1.3,1.05,.8),n=6);q=F(k.p(b-.10,2.3,.10),f.u,f.v);platte(M,q,Box(-.13,-.02,.13,.34).buffer(.03),-.008,.008,'planken',(1.4,1.2,.95));return k.p(b/2,1.34,-.35)
def ofenfeuer(M,p,f):                                             # Glut in der Muendung (ab Kapitel 1)
    r=M.rng
    for i in range(14):c=p+f.u*r.uniform(-.42,.42)-f.w*r.uniform(.35,.80)-v3(0,.25,0);kugel(M,c,r.uniform(.03,.055),(1.9,.55,.12),extra=FEUER,n=5)
def brotregal(M,x,y,z,g):
    f=rahmen(x,y,z,g);b,t=1.75,.52;r=M.rng
    for u in (-b/2,b/2):
        for w in (-t/2,t/2):M.kasten(f,u-.03,u+.03,0,1.92,w-.03,w+.03,'balken',HOLZ,fase=.006)
    br=((1.25,.62,.24),(1.05,.46,.16),(1.45,.82,.36),(.85,.36,.13))
    for i,v in enumerate((.42,.84,1.26,1.68)):
        q=F(f.p(-b/2,v,t/2),f.u,ein(-f.w+f.v*.16));M.kasten(q,0,b,0,t*1.02,-.03,0,'planken',(1.4,1.15,.9),fase=.005,teil=.8);M.kasten(q,0,b,-.02,.0,-.03,.07,'planken',(1.4,1.15,.9),fase=.004);m=(6,5,7,5)[i]
        for j in range(m):
            c=q.p(b*(j+.5)/m,.24,.045)
            if i==2:ei_(M,c,.36,.07,A_(*br[2])*r.uniform(.9,1.1),q.v,n=8);continue
            l=(.30,.26,.0,.27)[i];ei_(M,c,l,.115,A_(*br[(i+j)%4])*r.uniform(.9,1.1),f.u+f.w*r.uniform(-.2,.2),n=8)
            for k in (-1,0,1):ei_(M,c+v3(0,.074-.006*abs(k),0)+f.u*k*.065,.12,.013,(1.75,1.35,.85),ein(q.v+f.u*.35),n=5)
    M.kasten(f,-b/2-.10,b/2+.10,1.95,2.0,-t/2-.12,t/2+.14,'planken',(1.1,.32,.22),fase=.01);M.kasten(f,-.42,.42,1.72,1.94,t/2+.04,t/2+.07,'lack',(.30,.12,.07),fase=.01);schrift(M,f,'BROT',0,1.83,.13,'putz',(1.8,1.5,.9),w=t/2+.07,d=.01,font='LiberationSerif-Bold')
def backpulver(M,p,g,s=1.):f=rahmen(*p,g);M.kasten(f,-.045*s,.045*s,0,.13*s,-.012*s,.012*s,'lack',GELB_,fase=.004);M.kasten(f,-.032*s,.032*s,.045*s,.10*s,.012*s,.0125*s,'putz',WEISS_,ohne='w');M.kasten(f,-.026*s,.026*s,.065*s,.082*s,.0125*s,.013*s,'putz',(1.2,.1,.08),ohne='w')
def milchkanne(M,x,y,z,s=1.):
    M.dreh((x,y,z),[(0,.0),(.17*s,.0),(.185*s,.03*s),(.185*s,.42*s),(.17*s,.50*s),(.095*s,.60*s),(.095*s,.68*s),(.12*s,.70*s),(.12*s,.73*s),(.09*s,.74*s),(.09*s,.78*s),(.03*s,.80*s),(0,.80*s)],22,'lack',STAHL,extra=BLANK)
    for sg in (-1,1):M.rohr([(x+sg*.16*s,y+.50*s,z),(x+sg*.215*s,y+.55*s,z),(x+sg*.20*s,y+.63*s,z),(x+sg*.10*s,y+.65*s,z)],.013*s,'lack',STAHL,n=6,extra=BLANK)
def glas_(M,p,r,h,inhalt,farbe=(1.5,1.6,1.6),fuell=.75):     # Trinkglas: Inhalt sichtbar, Rand
    p=np.asarray(p,float);M.dreh(p,[(0,.004),(r*.86,.004),(r*.93,h*fuell),(0,h*fuell)],14,'putz',inhalt,extra=LACK);M.dreh(p,[(r*.93,h*fuell),(r,h),(r*.93,h),(r*.88,h*fuell)],14,'putz',farbe,extra=LACK)
def waschbecken(M,x,y,z,g):                                      # an der Wand; Kalkflecken und Schaum
    f=rahmen(x,y,z,g);pz=(1.72,1.72,1.68);M.kasten(f,-.62,.62,.55,1.85,-.05,.015,'putz',(.5,.95,.95),ohne='w');fliesen(M,f.ab(0,0,.015),-.60,.60,.58,1.82,.15,((1.05,1.12,1.12),))
    M.kasten(f,-.46,.46,.80,.93,0,.52,'putz',pz,fase=.05,extra=LACK);M.flaeche(F(f.p(0,.932,.27),f.u,-f.w),kreis(0,0,.20,24),'putz',(1.25,1.28,1.28),raster=9,extra=LACK);M.dreh(f.p(0,.80,.24),[(.0,-.18),(.14,-.12),(.24,.0)],16,'putz',pz,extra=LACK);M.rohr([f.p(0,.66,.20),f.p(0,.45,.18),f.p(0,.42,.05)],.028,'lack',STAHL,n=7,extra=BLANK)
    M.dreh(f.p(0,.93,.07),[(.035,0),(.03,.05),(.022,.10)],10,'lack',STAHL,extra=BLANK);M.rohr([f.p(0,1.0,.07),f.p(0,1.13,.08),f.p(0,1.14,.20),f.p(0,1.08,.23)],.016,'lack',STAHL,n=7,extra=BLANK)
    for s in (-1,1):M.dreh(f.p(s*.10,.93,.07),[(.028,0),(.024,.05),(.036,.06),(.03,.085),(0,.09)],10,'lack',STAHL,extra=BLANK)
    r=M.rng
    for i in range(26):a,q=r.uniform(0,6.28),r.uniform(0,.13);kugel(M,f.p(.02+math.cos(a)*q,.934,.22+math.sin(a)*q*.8),r.uniform(.012,.034),WEISS_,n=5,extra=LACK)
    M.dreh(f.p(.34,.93,.30),[(.04,0),(.045,.13),(.02,.17),(.018,.20),(0,.20)],10,'lack',(.12,.62,.35));M.kasten(f.ab(0,0,.02),-.32,.32,1.30,1.75,0,.01,'putz',(1.2,1.35,1.4),ohne='w',extra=DUNKEL)
def flasche_geplatzt(M,p,f):                                      # Wasserflasche, vom Eis gesprengt
    p=np.asarray(p,float);d=ein(f.u+f.w*.25);q=ein(np.cross(d,v3(0,1,0)));n=16;c=p+v3(0,.045,0);L=[(-.13,.0),(-.13,.040),(-.10,.045),(-.02,.050),(.03,.052),(.07,.045),(.11,.022),(.15,.016),(.165,.016)]
    L=[(a,r) for a,r in zip(np.linspace(-.13,.165,24),np.interp(np.linspace(-.13,.165,24),[x for x,_ in L[1:]],[y for _,y in L[1:]]))];L=[(-.13,.0)]+L;ri=lambda i,a:(.62*max(0,1-abs(a+.02)/.10)**.5)*(1+.35*(-1)**i);haut(M,[[c+d*a+(q*math.cos(w)+v3(0,1,0)*math.sin(w))*r for w in np.linspace(1.1+ri(i,a),2*math.pi+1.1-ri(i+1,a),n)] for i,(a,r) in enumerate(L)],'putz',(.45,1.0,1.15),LACK,mitte=c);haut(M,[[c+d*a+(q*math.cos(w)+v3(0,1,0)*math.sin(w))*r*(.90+.34*max(0,1-abs(a+.02)/.09)*max(0,1-abs(w-1.1)/.75)) for w in np.linspace(0,2*math.pi,n+8)] for a,r in L[:-4]],'putz',(1.6,1.75,1.8),LACK,mitte=c);M.dreh(c+d*.16,[(.02,0),(.02,.028),(0,.029)],10,'lack',(.1,.3,.9),achse=d);r=M.rng
    for i in range(12):a,w=r.uniform(-.2,.2),r.uniform(.04,.14);kugel(M,p+d*a+q*w*(-1 if i%3 else 1),r.uniform(.006,.016),(1.6,1.75,1.8),n=4,extra=LACK)
def eisstaender(M,p,g):                                          # Eis am Stiel, tropft
    f=rahmen(*p,g);M.kasten(f,-.26,.26,0,.05,-.07,.07,'planken',(1.5,1.3,1.05),fase=.008)
    for i,fa in enumerate(((1.7,.30,.35),(1.65,1.25,.35),(.45,1.35,.95),(.55,.24,.12))):
        u=-.18+i*.12;M.kasten(f,u-.008,u+.008,.04,.13,-.003,.003,'planken',(1.6,1.3,.95));P=Box(u-.034,.11,u+.034,.215).union(kreis(u,.215,.034,14));platte(M,f,P.buffer(-.004).buffer(.004),-.013,.013,'lack',fa,extra=LACK);
        if i in (0,2):M.dreh(f.p(u+.01,.085,.004),[(0,-.008),(.006,0),(.003,.014),(0,.026)],6,'lack',fa,extra=LACK);M.dreh(f.p(u+.01,.051,.03),[(.022,0),(.014,.004),(0,.005)],8,'lack',fa,extra=LACK)
def grill(M,x,y,z,g):                                            # gemauerter Holzgrill; Rueckgabe Glut
    f=rahmen(x,y,z,g);tw=(.92,.86,.82);b,t=1.7,.95
    for u in (-b/2,b/2-.26):M.kasten(f,u,u+.26,-.2,1.12,-t/2,t/2,'ziegel2',tw,ohne='v',teil=.8)
    M.kasten(f,-b/2,b/2,-.2,1.75,-t/2-.26,-t/2,'ziegel2',tw,ohne='v',teil=.8);M.kasten(f,-b/2,b/2,-.2,.62,-t/2,t/2-.12,'ziegel2',tw,ohne='vuU',teil=.8);M.kasten(f,-b/2+.26,b/2-.26,.62,.68,-t/2,t/2-.06,'quader',A_(*STEIN)*.7,ohne='uU')
    for u in (-b/2-.03,b/2-.29):M.kasten(f,u,u+.32,1.12,1.18,-t/2,t/2+.04,'quader',STEIN,fase=.012)
    M.kasten(f,-b/2-.04,b/2+.04,1.75,1.82,-t/2-.30,-t/2+.05,'quader',STEIN,fase=.012);r=M.rng
    for i in range(24):M.rohr([f.p(-.58+i*1.16/23,1.0,-t/2+.03),f.p(-.58+i*1.16/23,1.0,t/2-.03)],.006,'eisen',(.9,.9,.95),n=4)
    for w in (-t/2+.05,t/2-.05):M.rohr([f.p(-.6,1.0,w),f.p(.6,1.0,w)],.012,'eisen',(.8,.8,.85),n=5)
    for i in range(7):a=r.uniform(-.5,.5);c=f.p(r.uniform(-.35,.35),.72+.05*(i%2),r.uniform(-.2,.2));d=f.u*math.cos(a)+f.w*math.sin(a);M.dreh(c-d*.22,[(0,0),(.04,0),(.042,.44),(0,.44)],7,'balken',(.35,.28,.24),achse=d)
    for i in range(16):kugel(M,f.p(r.uniform(-.42,.42),.71,r.uniform(-.28,.28)),r.uniform(.03,.05),(1.9,.50,.10),extra=FEUER,n=5)
    for i in range(6):c=f.p(-.42+i*.14,1.025,-.05);ei_(M,c,.17,.022,(.95,.34,.14),f.w+f.u*.2,extra=LACK,n=6,hoch=1.)
    for i in range(3):c=f.p(.40,1.025,-.15+i*.13);ei_(M,c,.13,.05,(1.3,.78,.30),f.u,extra=LACK,n=6,hoch=.5)
    return f.p(0,.80,0)
def holzstapel(M,x,y,z,g,n=6,k=4,l=.6):
    f=rahmen(x,y,z,g);r=M.rng
    for j in range(k):
        for i in range(n-(j%2)):M.dreh(f.p((i-(n-1-(j%2))/2)*.185,.095+j*.158,-l/2),[(0,0),(.088,0),(.088,l),(0,l)],8,'balken',A_(1.25,1.05,.88)*r.uniform(.8,1.12),achse=f.w,glatt=False)
    for s in (-1,1):M.balken(f.p(s*(n*.0925+.06),-.05,.1),f.p(s*(n*.0925+.06),k*.18+.1,.1),.07,.07,tint=DUNKEL_)
def streichholz(M,p,g):                                          # Schachtel halb offen, zwei Hoelzer
    f=rahmen(*p,g);M.kasten(f,-.05,.05,0,.026,-.032,.032,'lack',(1.35,.20,.10),fase=.002);M.kasten(f,.04,.085,.003,.022,-.029,.029,'planken',(1.6,1.4,1.1));M.kasten(f,-.035,.035,.026,.0265,-.02,.02,'putz',(1.8,1.35,.4),ohne='v');M.kasten(f,-.05,.05,.004,.022,.032,.0325,'putz',(.25,.12,.09),ohne='w')
    for i in range(3):M.rohr([f.p(.10+i*.012,.006,-.03+i*.03),f.p(.17+i*.01,.006,.0+i*.028)],.0025,'planken',(1.7,1.5,1.1),n=4);kugel(M,f.p(.17+i*.01,.006,.0+i*.028),.0045,(1.3,.12,.08),n=5)
# ---------- Fahrzeuge ----------
def fahrrad(M,f,farbe,rost=False,neig=.10):                      # u = Fahrtrichtung, lehnt um neig zur Seite
    q=F(f.o,f.u,ein(f.v+f.w*neig));fa=('eisen',(2.7,1.05,.42),0) if rost else ('lack',farbe,0);st=('eisen',(1.8,.85,.42),0) if rost else ('lack',STAHL,BLANK);R_=.335;ro=lambda P,r,a=fa,n=6:M.rohr([q.p(*p) for p in P],r,a[0],a[1],n=n,extra=a[2])
    for u in (-.52,.55):
        c=[(u+R_*math.cos(a),R_+R_*math.sin(a),0) for a in np.linspace(0,2*math.pi,25)];ro(c,.019,('putz',(.05,.05,.055),0),6);ro([(u+.305*math.cos(a),R_+.305*math.sin(a),0) for a in np.linspace(0,2*math.pi,21)],.010,st,4)
        for k in range(9):a=k*math.pi/9;ro([(u+.30*math.cos(a),R_+.30*math.sin(a),0),(u-.30*math.cos(a),R_-.30*math.sin(a),0)],.0022,st,3)
        M.dreh(q.p(u,R_,-.04),[(0,0),(.022,0),(.022,.08),(0,.08)],8,st[0],st[1],achse=q.w,extra=st[2])
    ro([(-.10,.30,0),(-.22,.80,0)],.016);ro([(-.10,.30,0),(.36,.72,0)],.018);ro([(-.19,.72,0),(.35,.80,0)],.016);ro([(.335,.86,0),(.40,.62,0)],.019);ro([(.40,.62,.035),(.46,.45,.04),(.55,R_,.045)],.011);ro([(.40,.62,-.035),(.46,.45,-.04),(.55,R_,-.045)],.011)
    for s in (-1,1):ro([(-.10,.30,s*.03),(-.52,R_,s*.045)],.010);ro([(-.20,.74,s*.015),(-.52,R_,s*.045)],.009)
    ro([(-.22,.80,0),(-.245,.92,0)],.012,st);ro([(.335,.86,0),(.32,.96,0)],.012,st);ro([(.26,1.0,-.27),(.30,.99,-.16),(.33,.97,0),(.30,.99,.16),(.26,1.0,.27)],.011,st)
    for s in (-1,1):ro([(.26,1.0,s*.27),(.18,.995,s*.285)],.016,('putz',(.12,.08,.06),0))
    ei_(M,q.p(-.25,.935,0),.26,.075,(.10,.07,.05) if not rost else (.30,.20,.14),q.u,extra=LACK,n=7,hoch=.6);M.dreh(q.p(-.10,.30,-.05),[(.0,0),(.09,0),(.09,.008),(0,.008)],14,st[0],st[1],achse=q.w,extra=st[2])
    for s in (-1,1):ro([(-.10,.30,s*.05),(-.10+s*.10,.30-s*.13,s*.07)],.008,st,4);M.kasten(F(q.p(-.10+s*.10,.30-s*.13,s*.07),q.u,q.v),-.045,.045,-.012,.012,0 if s>0 else -.08,.08 if s>0 else 0,'putz',(.07,.07,.08))
    ro([(-.52,R_+.045,-.045),(-.10,.30+.085,-.045)],.004,st,3);ro([(-.52,R_-.045,-.045),(-.10,.30-.085,-.045)],.004,st,3)
    for u,a0,a1 in ((-.52,.3,2.6),(.55,.7,2.9)):haut(M,[[q.p(u+math.cos(a)*(R_+.035-abs(w)*.25),R_+math.sin(a)*(R_+.035-abs(w)*.25),w) for w in (-.028,0,.028)] for a in np.linspace(a0,a1,9)],fa[0],fa[1],fa[2],mitte=q.p(u,R_,0),rueck=.4)
def fahrradstaender(M,x,y,z,g,n=6):
    f=rahmen(x,y,z,g);L=n*.62
    for i in range(n+1):u=-L/2+i*.62;M.rohr([f.p(u,-.05,-.28),f.p(u,.62,-.28),f.p(u,.80,-.14),f.p(u,.80,.14),f.p(u,.62,.28),f.p(u,-.05,.28)],.021,'lack',STAHL,n=7,extra=BLANK)
    for w in (-.28,.28):M.rohr([f.p(-L/2,.06,w),f.p(L/2,.06,w)],.018,'lack',STAHL,n=6,extra=BLANK)
    M.kasten(f,-L/2-.4,-L/2-.34,0,2.1,-.03,.03,'eisen',(.5,.5,.55));M.kasten(f,-L/2-.62,-L/2-.12,1.62,2.1,.03,.05,'lack',(.06,.22,.50),fase=.01);k=f.ab(-L/2-.37,1.86,.052)
    for u in (-.10,.10):M.rohr([k.p(u+.065*math.cos(a),-.05+.065*math.sin(a),0) for a in np.linspace(0,2*math.pi,15)],.007,'putz',WEISS_,n=4)
    M.rohr([k.p(-.10,-.05,0),k.p(-.03,.06,0),k.p(.07,.06,0),k.p(.0,-.05,0),k.p(-.03,.06,0)],.007,'putz',WEISS_,n=4);M.rohr([k.p(.10,-.05,0),k.p(.06,.11,0),k.p(.10,.12,0)],.007,'putz',WEISS_,n=4)
    return f,L
def auto(M,x,y,z,g,farbe=(.62,.055,.04),dach=(.78,.72,.58),heben=0.):         # runder Kleinwagen der 50er; g: Front schaut nach g; heben = Heck angehoben (Rampe)
    r=rahmen(x,y,z,g);f=F(r.o,r.w,(0,1,0));f=F(f.o+v3(0,.0,0),ein(f.u-f.v*math.sin(heben)),ein(f.v+f.u*math.sin(heben)));P=lambda u,v,w:f.p(u,v+heben*1.05,w);fa=A_(*farbe);sw=(.03,.032,.036);ch=STAHL;W=.74
    # untere Karosserie: Querschnitte laengs (u von hinten nach vorn): (u, halbe Breite, Unterkante, Oberkante)
    S=[(-1.72,.30,.52,.70),(-1.66,.50,.42,.80),(-1.50,.62,.34,.90),(-1.20,.70,.28,.98),(-.80,.735,.26,1.02),(-.30,.75,.25,1.03),(.25,.75,.25,1.02),(.70,.74,.26,1.00),(1.05,.70,.28,.95),(1.35,.63,.32,.88),(1.55,.54,.38,.80),(1.68,.40,.46,.70),(1.73,.22,.54,.63)]
    se=lambda b,u0,o,n=22:[(-b*math.copysign(abs(math.cos(a))**.62,math.cos(a)),(u0+o)/2+(o-u0)/2*math.copysign(abs(math.sin(a))**.72,math.sin(a))) for a in np.linspace(0,2*math.pi,n+1)]
    MI=P(0,.6,0);haut(M,[[P(u,v,w) for w,v in se(b,a,o)] for u,b,a,o in S],'putz',fa,LACK,mitte=MI)
    for (u,b,a,o),s in ((S[0],-1),(S[-1],1)):c=se(b,a,o)[:-1];q=[P(u,v,w) for w,v in c];n=len(q);m=P(u,(a+o)/2,0);nn=f.u*s;t=[[0,i+1,(i+1)%n+1] for i in range(n)];t=[k if np.cross(q[1]-m,q[2]-m)@nn*0+np.cross(([m]+q)[k[1]]-m,([m]+q)[k[2]]-m)@nn>0 else [k[0],k[2],k[1]] for k in t];M.add([m]+q,nn,[(0,0)]*(n+1),sum(t,[]),'putz',fa,LACK)
    M.quad(P(-1.4,.275,-.56),P(1.4,.275,-.56),P(1.4,.275,.56),P(-1.4,.275,.56),'lack',(.03,.03,.035))          # Unterseite, im nassen Boden zu sehen
    # Kabine
    K=[(-1.22,.40,.96,1.06),(-1.02,.54,.95,1.26),(-.72,.58,.95,1.38),(-.30,.60,.95,1.43),(.10,.60,.95,1.42),(.42,.575,.95,1.34),(.66,.54,.95,1.18),(.86,.50,.95,1.02)];ko=lambda b,u0,o,n=16:[(-(b+(1-abs(math.sin(a)))*.10)*math.copysign(abs(math.cos(a))**.55,math.cos(a)),u0+(o-u0)*abs(math.sin(a))**.62) for a in np.linspace(0,math.pi,n+1)]
    haut(M,[[P(u,v,w) for w,v in ko(b,a,o)] for u,b,a,o in K],'putz',A_(*dach),LACK,mitte=P(-.2,1.0,0))
    # Glas liegt gewoelbt dicht auf der Kabine: haut_w = halbe Breite in Hoehe v, haut_v = Hoehe im Abstand w von der Mitte
    form=lambda u:[float(np.interp(u,[k[0] for k in K],[k[i] for k in K])) for i in (1,2,3)]
    def haut_w(u,v):b_,u0,o=form(u);q=min(1.,max(0.,(v-u0)/(o-u0)))**(1/.62);return (b_+(1-q)*.10)*max(0.,1-q*q)**.275
    def haut_v(u,w):b_,u0,o=form(u);a=np.linspace(0,math.pi/2,160);q=np.sin(a);return u0+(o-u0)*float(np.interp(-abs(w),-(b_+(1-q)*.10)*np.cos(a)**.55,q**.62))
    def scheibe(Q,punkt,n=5,m=4):                   # Q = vier Ecken, die punkt auf die Kabine legt
        G=np.array([[P(*punkt(*[(1-j/m)*((1-i/n)*Q[0][k]+i/n*Q[1][k])+j/m*((1-i/n)*Q[3][k]+i/n*Q[2][k]) for k in (0,1)])) for i in range(n+1)] for j in range(m+1)]);N_=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0));N_/=np.linalg.norm(N_,axis=-1,keepdims=True)+1e-9;r_=np.sign(((G-P(-.2,1.0,0))*N_).sum());N_*=r_;G=G+N_*.014
        I=[]
        for j in range(m):
            for i in range(n):a=j*(n+1)+i;I+=[a,a+1,a+n+2,a,a+n+2,a+n+1]
        I=np.array(I).reshape(-1,3);M.add(G.reshape(-1,3),N_.reshape(-1,3),[(i/n*.7,j/m*.3) for j in range(m+1) for i in range(n+1)],I if r_>0 else I[:,::-1],'putz',(.9,1.,.5),DUNKEL);M.rohr([*G[0],*G[1:,-1],*G[-1,::-1][1:],*G[::-1,0][1:]],.012,'lack',ch,n=4,extra=BLANK)
    for s in (-1,1):
        for Q in ([(-.16,1.07),(.56,1.07),(.32,1.29),(-.14,1.345)],[(-.24,1.07),(-.88,1.07),(-.72,1.29),(-.23,1.345)]):scheibe(Q,lambda u,v:(u,v,s*haut_w(u,v)))
    scheibe([(.80,-.40),(.80,.40),(.47,.37),(.47,-.37)],lambda u,w:(u,haut_v(u,w),w),8);scheibe([(-1.16,-.32),(-1.16,.32),(-.90,.34),(-.90,-.34)],lambda u,w:(u,haut_v(u,w),w),6)
    for u in (-1.02,1.06):
        for s in (-1,1):
            haut(M,[[P(u+math.cos(a)*(.335+d),.32+math.sin(a)*(.335+d),s*w) for w,d in ((.56,.05),(.70,.055),(.79,.035),(.815,-.02))] for a in np.linspace(-.25,math.pi+.25,15)],'putz',fa*.95,LACK,mitte=P(u,.32,s*.6),rueck=.35);o=P(u,.285,s*.62);ax=f.w*s;M.dreh(o,[(0,-.05),(.24,-.05),(.28,-.03),(.285,.0),(.285,.10),(.27,.13),(.19,.14)],20,'putz',sw,achse=ax);M.dreh(o,[(.19,.135),(.15,.11),(.10,.13),(.05,.155),(0,.16)],16,'lack',ch,achse=ax,extra=BLANK)
    for s in (-1,1):
        o=P(1.50,.72,s*.47);M.dreh(o,[(0,-.10),(.09,-.06),(.11,.0),(.115,.05),(.10,.06)],16,'lack',ch,achse=f.u,extra=BLANK);M.dreh(o,[(.10,.05),(.08,.075),(0,.09)],14,'putz',(1.7,1.6,1.35),achse=f.u,extra=LACK);M.dreh(P(-1.60,.70,s*.44),[(.055,0),(.045,.035),(0,.045)],12,'putz',(1.3,.08,.05),achse=-f.u,extra=LACK)
        M.rohr([P(-.40,.80,s*.758),P(-.28,.80,s*.765)],.012,'lack',ch,n=6,extra=BLANK)
    for u,s in ((1.74,1),(-1.76,-1)):M.rohr([P(u-s*.22,.42,-.66),P(u,.42,-.45),P(u+s*.03,.42,0),P(u,.42,.45),P(u-s*.22,.42,.66)],.035,'lack',ch,n=8,extra=BLANK)
    q=F(P(1.72,.60,0),-f.w*1.,f.v);M.kasten(q,-.17,.17,-.05,.03,-.02,.03,'lack',ch,fase=.01,extra=BLANK);q=F(P(-1.735,.54,0),f.w,f.v);M.kasten(q,-.20,.20,-.05,.05,0,.012,'putz',WEISS_,ohne='w');schrift(M,q,'NE · 10',0,0,.055,'putz',(.03,.03,.03),w=.012,d=.002,font=SANS)
    # Auspuff mit Katalysator unter dem Heck
    M.rohr([P(.3,.27,.18),P(-.55,.25,.20)],.028,'lack',(.55,.54,.52),n=8);M.dreh(P(-.55,.25,.20),[(.03,0),(.10,.07),(.115,.12),(.115,.44),(.10,.49),(.03,.56)],14,'lack',(1.05,.78,.42),achse=-f.u,extra=BLANK);M.rohr([P(-1.1,.25,.20),P(-1.45,.26,.24),P(-1.86,.27,.24)],.028,'lack',(.55,.54,.52),n=8);return P(-.85,.25,.20)
# ---------- Park ----------
def pavillon(M,x,y,z):
    o=v3(x,y,z);n=8;R=lambda r:r/math.cos(math.pi/8);r0=4.1;h=.62;p=lambda k,r,v:o+v3(math.cos((k+.5)*math.pi/4)*r,v,math.sin((k+.5)*math.pi/4)*r);achteck(M,o,R(r0+.12),R(r0+.10),-.3,h-.10,'ziegel2',(.95,.88,.84));achteck(M,o,R(r0+.22),R(r0+.22),h-.10,h,'quader',STEIN);achteck(M,o,R(r0+.22),R(r0+.20),h,h+.005,'planken',(1.25,1.08,.92),deck=True)
    LI=[]
    for k in range(8):
        a=p(k,r0,h);M.dreh(a,[(.15,0),(.15,.10),(.09,.16),(.065,.24),(.055,2.55),(.08,2.60),(.075,2.68),(.13,2.82)],12,'lack',TEAL);b,c=p(k,r0,h+2.80),p(k+1,r0,h+2.80);M.balken(b,c,.14,.24,layer='lack',tint=CREME,fase=.02)
        for q,e in ((p(k,r0,h+2.72),p(k+1,r0,h+2.72)),(p(k+1,r0,h+2.72),p(k,r0,h+2.72))):d=ein(e-q);M.rohr([q-v3(0,.62,0),q-v3(0,.28,0)+d*.16,q+d*.52-v3(0,.02,0)],.022,'lack',TEAL,n=5);M.rohr([q+d*(.24+.10*math.cos(w))+v3(0,-.17+.10*math.sin(w),0) for w in np.linspace(0,2*math.pi,11)],.014,'lack',GOLD,n=4,extra=BLANK)
        if k%2==1 and k!=99 and k not in (5,1):pass
        off=k in (1,5)                               # Aufgaenge im Sueden und Norden
        g=F(p(k+1,r0,h),p(k,r0,h)-p(k+1,r0,h),(0,1,0));L=np.linalg.norm(p(k,r0,h)-p(k+1,r0,h))
        if not off:gelaender(M,g,.12,L-.12,h=.92,ab=1.1,farbe=TEAL)
        else:
            w=ein((p(k,1,0)+p(k+1,1,0))/2-o);q=F(o+w*(r0+.2)-np.cross(v3(0,1,0),w)*1.5,np.cross(v3(0,1,0),w),(0,1,0))
            for i in range(3):M.kasten(q,0,3.0,-.3,h*(3-i)/4,-.05+i*.32,(i+1)*.32,'quader',A_(*STEIN)*(.96+.03*i),fase=.02,ohne='w')
        e0,e1=p(k,R(4.75),h+2.86),p(k+1,R(4.75),h+2.86);prev=(e1,e0)
        for r,v in ((R(3.6),h+3.28),(R(2.1),h+4.05),(R(.95),h+5.05),(R(.62),h+5.55)):c,d=p(k+1,r,v),p(k,r,v);M.quad(prev[0],prev[1],d,c,'kupfer',(.60,.80,.74),teil=1.1);prev=(c,d)
        M.quad(e0,e1,p(k+1,r0-.1,h+2.92),p(k,r0-.1,h+2.92),'planken',CREME,teil=1.5);M.quad(p(k,r0,h+2.95),p(k+1,r0,h+2.95),o+v3(0,h+3.35,0),o+v3(0,h+3.35,0),'planken',CREME,teil=0) if 0 else M.add([p(k,r0,h+2.93),p(k+1,r0,h+2.93),o+v3(0,h+3.5,0)],(0,-1,0),[(0,0),(3.1,0),(1.5,4)],[0,1,2],'planken',A_(*CREME)*.8);M.kasten(F(e1,e0-e1,(0,1,0)),0,np.linalg.norm(e0-e1),-.10,.05,-.06,.03,'lack',GOLD,ohne='w',extra=BLANK)
        m=6
        for i in range(m):t=(i+.5)/m;M.dreh(e0*(1-t)+e1*t-v3(0,.13,0),[(0,-.07),(.035,-.045),(.042,0),(.018,.05)],6,'putz',(2.,1.5,.7),extra=STROM)
    M.dreh(o,[(.64,h+5.5),(.60,h+6.1),(.75,h+6.15),(.42,h+6.55),(.10,h+6.8),(.06,h+7.2),(.13,h+7.32),(.06,h+7.45),(0,h+7.5)],16,'lack',GOLD,extra=BLANK);LI.append(schirm(M,o+v3(0,h+2.55,0),.30,TEAL,extra=STROMGLAS));M.rohr([o+v3(0,h+2.85,0),o+v3(0,h+3.5,0)],.012,'eisen',(.3,.3,.3),n=4);return LI[0]
def blumenbeet(M,x,y,z,r0,r1,a0,a1,saat=1,dichte=26,boden=None):  # Bogenbeet mit Blumen
    r=np.random.default_rng(saat);fa=((1.6,.22,.20),(1.7,1.15,.20),(.95,.35,1.3),(1.7,1.6,1.5),(1.6,.50,.80))
    n=max(6,int((a1-a0)*r1/.5));G=[[v3(x+math.cos(a)*q,(boden(x+math.cos(a)*q,z+math.sin(a)*q) if boden else y)+h_,z+math.sin(a)*q) for q,h_ in ((r0,-.02),(r0+.12,.09),((r0+r1)/2,.15),(r1-.12,.09),(r1,-.02))] for a in np.linspace(a0,a1,n+1)];haut(M,G,'erde',(.62,.52,.45),uvs=1.,mitte=v3(x,y-9,z))
    for i in range(int(dichte*(a1-a0)*(r1+r0)/2*(r1-r0))):
        a,q=r.uniform(a0+.03,a1-.03),r.uniform(r0+.12,r1-.12);b=v3(x+math.cos(a)*q,(boden(x+math.cos(a)*q,z+math.sin(a)*q) if boden else y)+.10,z+math.sin(a)*q);h=r.uniform(.14,.32);e=b+v3(r.uniform(-.05,.05),h,r.uniform(-.05,.05));c=fa[int((a*3+q*2)%5)];M.rohr([b,e],.006,'wiese',(.8,1.1,.5),n=3)
        for k in range(3):w=r.uniform(0,6.28);d=v3(math.cos(w),0,math.sin(w));s=v3(-d[2],0,d[0])*.025;M.add([b+s,b-s,b+d*.09+v3(0,h*.55,0)],ein(v3(0,1,0)+d*.3),[(0,0)]*3,[0,1,2,0,2,1],'wiese',(.7,1.05,.45))
        M.dreh(e,[(.0,-.02),(.04,-.005),(.052,.022),(.03,.03),(0,.024)],6,'putz',A_(*c)*r.uniform(.85,1.1),glatt=False)
def litfass(M,x,y,z):
    M.dreh((x,y,z),[(.78,-.1),(.78,.22),(.66,.30),(.62,.34),(.62,2.55),(.70,2.60),(.74,2.72),(.86,2.78),(.88,2.90),(.60,3.12),(.22,3.42),(.12,3.5),(.10,3.62),(.16,3.74),(.08,3.86),(0,3.9)],24,'lack',TEAL);M.dreh((x,y,z),[(.632,.42),(.632,2.48)],24,'putz',(1.1,1.0,.82))
    PL=[('FUNKENFEST',(.07,.09,.26),(1.9,1.3,.3)),('LICHTSPIELE',(.95,.16,.10),(1.8,1.6,1.1)),('STROM!',(1.55,1.05,.18),(.05,.05,.06)),('TANZTEE',(.10,.42,.40),(1.7,1.6,1.3)),('ZIRKUS',(.42,.10,.45),(1.8,1.3,.3)),('EIS',(1.5,.55,.70),(1.8,1.7,1.6)),('TURM 1899',(.12,.30,.50),(1.7,1.4,.6))]
    for i,(tx,fa,fs) in enumerate(PL):
        a0=i*2*math.pi/7;w=.36;r=.64;m=5
        for j in range(m):b,c=a0-w+2*w*j/m,a0-w+2*w*(j+1)/m;q=lambda a,v:v3(x+math.cos(a)*r,y+v,z+math.sin(a)*r);v0=.62+.12*(i%3);v1=v0+1.45+.1*(i%2);P=[q(c,v0),q(b,v0),q(b,v1),q(c,v1)];N=[v3(math.cos(a),0,math.sin(a)) for a in (c,b,b,c)];M.add(P,N,[(0,0)]*4,[0,1,2,0,2,3],'putz',fa)
        d=v3(math.cos(a0),0,math.sin(a0));f=F(v3(x,y+v0,z)+d*(r-.012),np.cross(v3(0,1,0),d),(0,1,0));h=min(.10,.36/len(tx));schrift(M,f,tx,0,1.28,h,'putz',fs,w=.012,d=.003,font=SANS)
        if i%3==0:platte(M,f,blitz(0,.68,.36),.01,.018,'putz',fs,rueck=False)
        elif i%3==1:M.dreh(f.p(0,.68,.004),[(.22,0),(.22,.014),(.17,.014),(.17,0)],20,'putz',fs,achse=f.w);M.dreh(f.p(0,.68,.004),[(.09,0),(.09,.014),(0,.014)],14,'putz',fs,achse=f.w)
        else:platte(M,f,Polygon([(R_*math.sin(j*math.pi/5),.68+R_*math.cos(j*math.pi/5)) for j in range(10) for R_ in ((.23 if j%2==0 else .10),)]),.004,.014,'putz',fs,rueck=False)
def strassenuhr(M,x,y,z,g=0,h=3.7):
    M.dreh((x,y,z),[(.28,-.1),(.28,.12),(.20,.18),(.16,.55),(.19,.60),(.09,.75),(.07,1.6),(.09,1.66),(.055,1.8),(.050,h-.6),(.10,h-.5)],14,'eisen',(.26,.42,.42));f=rahmen(x,y+h,z,g)
    for s in (1,-1):q=F(f.p(0,0,s*.10),f.u*s,f.v);zifferblatt(M,q,0,0,.42)
    M.dreh(f.p(0,0,-.10),[(.47,0),(.47,.20)],28,'lack',GOLD,achse=f.w,extra=BLANK);M.dreh(f.p(0,.46,0),[(.16,0),(.10,.08),(.03,.12),(.05,.2),(0,.28)],10,'lack',GOLD,extra=BLANK)
def wegweiser(M,x,y,z,g,titel,zeilen):                              # Tafel zwischen zwei Gusspfosten
    f=rahmen(x,y,z,g);b=3.05;TA=(.055,.17,.20)
    for s in (-1,1):M.dreh(f.p(s*(b/2+.09),0,0),[(.14,-.1),(.14,.10),(.08,.16),(.055,.24),(.05,2.35),(.075,2.40),(.06,2.46),(.09,2.55),(.05,2.66),(0,2.70)],12,'eisen',(.26,.42,.42))
    p=Box(-b/2,.78,b/2,2.10).union(Polygon([(-b/2,2.08),(b/2,2.08)]+[(b/2*math.cos(a),2.08+.30*math.sin(a)) for a in np.linspace(.02,math.pi-.02,17)]).buffer(0))
    for s in (1,-1):q=f if s>0 else F(f.o,-f.u,f.v);M.flaeche(q,p,'lack',TA,raster=9,w=.035);M.flaeche(q,p.difference(p.buffer(-.03)),'lack',GOLD,raster=9,w=.04,extra=BLANK)
    M.leibung(f,p,.04,-.04,'lack',GOLD,aussen=True,teil=9)
    for s in (1,-1):
        q=f if s>0 else F(f.o,-f.u,f.v);schrift(M,q,titel,0,2.13,.155,'putz',(1.9,1.45,.55),w=.036,d=.006,weit=.16)
        if s>0:
            h=min((b-.60)/sum(glyphe(c,SANS)[1]+.10 for c in tx) for pf,tx in zeilen);h=min(h,.095)
            for i,(pf,tx) in enumerate(zeilen):v=1.80-i*.265;br=sum(glyphe(c,SANS)[1]+.10 for c in tx);schrift(M,q,pf,-b/2+.18,v,.15,'putz',(1.9,1.1,.25),w=.036,d=.006,font=SANS);schrift(M,q,tx,-b/2+.38+br*h/2,v,h,'putz',WEISS_,w=.036,d=.004,font=SANS,weit=.10)
        else:platte(M,q,blitz(0,1.42,.48),.036,.05,'lack',GOLD,extra=BLANK,rueck=False)
# ---------- Garten ----------
def salat(M,p,r,farbe,n=8,h=.5,rng=None):
    p=np.asarray(p,float);a0=(rng or M.rng).uniform(0,6)
    for k in range(n):
        a=a0+k*2*math.pi/n*1.0;q=1. if k%2 else .68;d=v3(math.cos(a),0,math.sin(a));s=v3(-d[2],0,d[0]);R_=r*q;P=[p,p+d*R_*.55+s*R_*.38+v3(0,R_*h*(.9 if k%2 else 1.6),0),p+d*R_*1.05+v3(0,R_*h*(.8 if k%2 else 1.9),0),p+d*R_*.55-s*R_*.38+v3(0,R_*h*(.9 if k%2 else 1.6),0)];nn=ein(v3(0,1,0)-d*.35);c=A_(*farbe)*(1. if k%2 else 1.18);M.add(P,nn,[(0,0),(.3,.1),(.5,0),(.3,-.1)],[0,1,2,0,2,3],'putz',c);M.add(P,ein(d*.75+v3(0,.65,0)),[(0,0),(.3,.1),(.5,0),(.3,-.1)],[0,2,1,0,3,2],'putz',c*.8)   # Rueckseite: Licht scheint durch das Blatt
def hochbeet(M,x,y,z,g,b=3.4,t=1.7,art=0):
    f=rahmen(x,y,z,g);h=.42;q=f.ab(-b/2,0,t/2);r=M.rng
    for i in range(2):v0,v1=h*i/2,h*(i+1)/2-.01;M.kasten(q,0,b,v0-.1*(i==0),v1,-.05,0,'planken',HOLZ,fase=.006,teil=.9);M.kasten(q,0,b,v0-.1*(i==0),v1,-t,-t+.05,'planken',HOLZ,fase=.006,teil=.9);M.kasten(q,0,.05,v0-.1*(i==0),v1,-t+.05,-.05,'planken',A_(*HOLZ)*.92,teil=.9);M.kasten(q,b-.05,b,v0-.1*(i==0),v1,-t+.05,-.05,'planken',A_(*HOLZ)*.92,teil=.9)
    for u in (-.01,b-.07):
        for w in (0.02,-t-.02):M.kasten(q,u,u+.08,-.1,h+.06,w-.04,w+.04,'balken',DUNKEL_,fase=.006)
    M.quad(q.p(.05,h-.07,-.05),q.p(b-.05,h-.07,-.05),q.p(b-.05,h-.07,-t+.05),q.p(.05,h-.07,-t+.05),'erde',(.55,.45,.38),teil=.7);y0=h-.07;W=lambda u,w:q.p(u,y0,-w)
    if art==0:[salat(M,W(.32+i*.45,.32+j*.52),.20,((.42,.95,.18),(.70,.22,.30))[(i//2+j)%2]) for i in range(int((b-.2)/.45)) for j in range(3)]
    elif art==1:[salat(M,W(.36+i*.55,.42+j*.84),.30,(.32,.72,.52),n=10,h=.6) or kugel(M,W(.36+i*.55,.42+j*.84)+v3(0,.12,0),.12,(.62,1.05,.62),n=7) for i in range(int((b-.2)/.55)) for j in range(2)]
    elif art==2:                                   # Tomaten an Stangen
        for i in range(6):
            for j in range(2):
                c=W(.32+i*.55,.45+j*.8);M.rohr([c,c+v3(0,1.35,0)],.012,'balken',(1.4,1.2,.9),n=5)
                for k in range(9):a=r.uniform(0,6.28);h_=.12+k*.13;salat(M,c+v3(math.cos(a)*.05,h_,math.sin(a)*.05),.17,(.28,.62,.16),n=4,h=.3)
                for k in range(5):a=r.uniform(0,6.28);kugel(M,c+v3(math.cos(a)*.10,r.uniform(.3,1.05),math.sin(a)*.10),.038,(1.45,.16,.06) if k else (1.4,.75,.1),n=4,extra=LACK)
    else:                                          # Moehren: Kraut
        for i in range(int((b-.2)/.2)):
            for j in range(4):
                c=W(.18+i*.2,.24+j*.38)
                for k in range(4):a=r.uniform(0,6.28);d=v3(math.cos(a),0,math.sin(a));s=v3(-d[2],0,d[0])*.02;P=[c+s,c-s,c+d*.10+v3(0,r.uniform(.2,.32),0)];M.add(P,ein(v3(0,1,0)+d),[(0,0)]*3,[0,1,2,0,2,1],'putz',(.36,.85,.20))
def kompost(M,x,y,z,g):
    f=rahmen(x,y,z,g);b,t,h=1.5,1.35,.95;r=M.rng
    for k in range(2):
        q=f.ab(-b+k*b,0,t/2)
        for s in range(5):
            v=.04+s*.18
            for a in ((0,1),(1,0),(0,0)):pass
            M.kasten(q,.0,b,v,v+.12,-t,-t+.025,'planken_grau',HOLZ,teil=.9);[M.kasten(q,u,u+.025,v,v+.12,-t,0,'planken_grau',HOLZ,teil=.9) for u in ((0,b-.025) if k==1 else (0,))]
            if s<2 or k==0:M.kasten(q,.0,b,v,v+.12,-.025,0,'planken_grau',HOLZ,teil=.9)
        for u in (-.01,b-.06):
            for w in (-t-.01,-.06):M.kasten(q,u,u+.07,-.1,h+.08,w,w+.07,'balken',DUNKEL_,fase=.006)
    c=f.p(b/2,0,0);haufen(M,c[0],y,c[2],.76,.70,'erde',(.62,.46,.34),4,misch=(.95,.80,.42),flach=2.);c2=f.p(-b/2,0,0);haufen(M,c2[0],y,c2[2],.72,.50,'erde',(.5,.38,.30),5,flach=2.)
    for i in range(34):a,q=r.uniform(0,6.28),r.uniform(0,.55);p=c+v3(math.cos(a)*q,.70*(1-(q/.76)**2)+.02,math.sin(a)*q);salat(M,p,r.uniform(.05,.11),((1.1,.75,.20),(.45,.80,.20),(1.2,.45,.12),(.85,.60,.30))[i%4],n=3,h=.3)
    for i in range(6):a,q=r.uniform(0,6.28),r.uniform(.1,.5);kugel(M,c+v3(math.cos(a)*q,.70*(1-(q/.76)**2)+.02,math.sin(a)*q),.04,((1.5,.15,.08),(1.5,.75,.1))[i%2],n=5)
    M.rohr([c+v3(.15,.45,.1),c+v3(.55,1.65,.35)],.018,'balken',(1.4,1.1,.8),n=6);return c+v3(0,.7,0)
def gewaechshaus(M,x,y,z,g,b=5.2,t=3.2):
    f=rahmen(x,y,z,g).ab(-b/2,0,t/2);h=2.0;gi=1.15;S,N_,R=seiten(f,b,t);e=(1.2,1.25,1.2);r=M.rng
    for q,l in ((f,b),(S,t),(N_,t),(R,b)):M.kasten(q,-.02,l+.02,-.2,.45,-.10,.04,'ziegel2',(1,.95,.9),teil=1.)
    def feld(q,P,nx,ny,w=.0):
        x0,y0,x1,y1=P.bounds
        for i in range(nx+1):u=x0+(x1-x0)*i/nx;s=P.intersection(LineString([(u,-9),(u,99)]));(not s.is_empty and s.length>.05) and M.balken(q.p(u,s.bounds[1],w+.01),q.p(u,s.bounds[3],w+.01),.045,.045,layer='lack',tint=e,fase=0)
        for j in range(ny+1):v=y0+(y1-y0)*j/ny;s=P.intersection(LineString([(-9,v),(99,v)]));(not s.is_empty and s.length>.05) and M.balken(q.p(s.bounds[0],v,w+.01),q.p(s.bounds[2],v,w+.01),.045,.045,layer='lack',tint=e,fase=0)
    from shapely.geometry import LineString
    for q in (f,R):feld(q,Box(0,.45,b,h),7,2)
    for q in (S,N_):feld(q,Polygon([(0,.45),(t,.45),(t,h),(t/2,h+gi),(0,h)]),4,3)
    sl=math.hypot(t/2,gi)
    for q in (f,R):o=q.p(0,h,0);vv=ein(-q.w*t/2+q.v*gi);k=F(o,q.u,vv);feld(k,Box(0,0,b,sl),7,3)
    M.rohr([f.p(-.05,h+gi+.03,-t/2),f.p(b+.05,h+gi+.03,-t/2)],.05,'lack',e,n=6);M.kasten(S,t/2-.45,t/2+.45,.0,2.05,.0,.05,'lack',e,fase=.01,ohne='w');M.kasten(S,t/2-.36,t/2+.36,.10,.9,.05,.055,'lack',(.75,.85,.8),ohne='w')
    M.quad(f.p(0,.03,0),f.p(b,.03,0),f.p(b,.03,-t),f.p(0,.03,-t),'weg',(.9,.85,.8))
    for w,ar in ((-.62,2),(-t+.62,0)):
        q=f.ab(.15,.0,w+.36);M.kasten(q,0,b-.3,.0,.62,-.72,0,'planken',HOLZ,fase=.01,teil=.8,ohne='V');M.quad(q.p(0,.56,0),q.p(b-.3,.56,0),q.p(b-.3,.56,-.72),q.p(0,.56,-.72),'erde',(.5,.4,.33))
        for i in range(int((b-.4)/.42)):
            c=q.p(.25+i*.42,.56,-.36)
            if ar==0:salat(M,c,.21,((.42,.95,.18),(.32,.72,.52))[i%2],n=9)
            else:M.rohr([c,c+v3(0,1.15,0)],.012,'balken',(1.4,1.2,.9),n=4);[salat(M,c+v3(r.uniform(-.05,.05),.12+k*.15,r.uniform(-.05,.05)),.19,(.28,.62,.16),n=4,h=.3) for k in range(7)];[kugel(M,c+v3(r.uniform(-.12,.12),r.uniform(.3,1.0),r.uniform(-.12,.12)),.040,(1.45,.16,.06),n=6,extra=LACK) for k in range(4)]
    M.rohr([f.p(b/2,h+gi,-t/2),f.p(b/2,2.25,-t/2)],.008,'eisen',(.2,.2,.2),n=4);return schirm(M,f.p(b/2,2.05,-t/2),.18,TEAL,extra=LAMPE)
def schuppen(M,x,y,z,g,b=3.0,t=2.4):
    f=rahmen(x,y,z,g).ab(-b/2,0,t/2);S,N_,R=seiten(f,b,t);h=2.15;ho=(1.0,.40,.30);tu=Box(b/2-.5,-.1,b/2+.5,1.95)
    M.flaeche(f,Box(0,-.2,b,h+.35).difference(tu),'planken',ho,raster=1.);M.flaeche(R,Box(0,-.2,b,h),'planken',ho,raster=1.);M.flaeche(S,Polygon([(0,-.2),(t,-.2),(t,h),(0,h+.35)]),'planken',ho,raster=1.);M.flaeche(N_,Polygon([(0,-.2),(t,-.2),(t,h+.35),(0,h)]),'planken',ho,raster=1.)
    M.kasten(f,b/2-.5,b/2+.5,.0,1.95,-.06,.0,'planken',(1.5,1.35,1.1),fase=.01);M.dreh(f.p(b/2+.38,1.0,0),[(.02,0),(.02,.04),(.035,.05),(0,.07)],8,'eisen',(.3,.3,.3),achse=f.w);[M.kasten(f,u-.05,u+.05,-.1,h+.3,-.02,.04,'lack',CREME,ohne='w') for u in (.03,b-.03,b/2-.56,b/2+.56)]
    q=F(f.p(-.25,h+.40,.35),f.u,ein(-f.w*(t+.6)-f.v*.42));M.kasten(q,0,b+.5,0,math.hypot(t+.6,.42),-.0,.07,'schiefer',(1.,1.,1.));M.flaeche(q,Box(0,0,b+.5,3.1),'planken',(.8,.7,.6),raster=3,w=-.002,rueck=True)
def zaun(M,punkte,h=.95,tint=(1.55,1.5,1.35),ab=.17,boden=None,luecken=(),art='latten'):    # Lattenzaun entlang der Punkte [(x,z)]
    r=M.rng
    for (x0,z0),(x1,z1) in zip(punkte,punkte[1:]):
        L=math.hypot(x1-x0,z1-z0);n=max(1,round(L/2.2));dx,dz=(x1-x0)/L,(z1-z0)/L;y=lambda s:boden(x0+dx*s,z0+dz*s);u=v3(dx,0,dz);w=v3(-dz,0,dx);p=lambda s,v,q=0.:v3(x0+dx*s,y(s)+v,z0+dz*s)+w*q
        frei=lambda s:not any(math.hypot(x0+dx*s-a,z0+dz*s-b)<c for a,b,c in luecken)
        for i in range(n+1):s=L*i/n;frei(s) and M.balken(p(s,-.15),p(s,h+.06),.09,.09,layer='planken',tint=tint,fase=.008)
        for i in range(n):
            a,b=L*i/n,L*(i+1)/n
            if not(frei(a) and frei(b) and frei((a+b)/2)):continue
            for v in (.24,h*.74):M.balken(p(a,v),p(b,v),.035,.075,layer='planken',tint=A_(*tint)*.9,fase=0)
            if art=='latten':
                for s in np.arange(a+.10,b-.02,ab):o=p(s,.06,.03);hh=h*r.uniform(.94,1.0);f=F(o,u,(0,1,0));sg=1;M.add([f.p(-.045,0,0),f.p(.045,0,0),f.p(.045,hh-.08,0),f.p(0,hh,0),f.p(-.045,hh-.08,0)],f.w,[(0,0),(.09,0),(.09,-hh),(.045,-hh),(0,-hh)],[0,1,2,0,2,3,0,3,4],'planken',A_(*tint)*r.uniform(.9,1.05));M.add([f.p(-.045,0,-.02),f.p(.045,0,-.02),f.p(.045,hh-.08,-.02),f.p(0,hh,-.02),f.p(-.045,hh-.08,-.02)],-f.w,[(0,0),(.09,0),(.09,-hh),(.045,-hh),(0,-hh)],[0,2,1,0,3,2,0,4,3],'planken',A_(*tint)*.9)
def vogelscheuche(M,x,y,z,g):
    f=rahmen(x,y,z,g);M.balken(f.p(0,-.1,0),f.p(0,1.75,0),.06,.06,tint=HOLZ);M.balken(f.p(-.62,1.32,0),f.p(.62,1.32,0),.05,.05,tint=HOLZ);kugel(M,f.p(0,1.74,0),.15,(1.55,1.2,.7),n=9);M.dreh(f.p(0,1.80,0),[(.30,0),(.28,.03),(.14,.05),(.12,.20),(0,.22)],14,'putz',(.75,.52,.22));haut(M,[[f.p(math.cos(a)*b*1.0,v,math.sin(a)*b*.55) for a in np.linspace(0,2*math.pi,13)] for v,b in ((.62,.34),(.9,.27),(1.2,.22),(1.42,.16))],'putz',(.95,.18,.12),mitte=f.p(0,1.,0))
    for s in (-1,1):M.rohr([f.p(s*.15,1.36,0),f.p(s*.58,1.32,0)],[.085,.07],'putz',(.95,.18,.12),n=8);[M.rohr([f.p(s*.58,1.32,0),f.p(s*(.70+.02*i),1.26+.04*i,.03*(i-1))],.008,'putz',(1.6,1.3,.6),n=3) for i in range(4)];kugel(M,f.p(s*.05,1.77,.135),.018,(.03,.03,.03),n=5)
# ---------- Sportplatz ----------
def tor_(M,x,y,z,g,b=5.0,h=2.05,t=1.3):
    f=rahmen(x,y,z,g);w_=(1.9,1.88,1.8);ne=(1.3,1.3,1.3)
    for s in (-1,1):M.rohr([f.p(s*b/2,-.1,0),f.p(s*b/2,h,0)],.05,'lack',w_,n=8);M.rohr([f.p(s*b/2,h,0),f.p(s*b/2,h,-.5),f.p(s*b/2,0,-t)],.022,'lack',w_,n=6)
    M.rohr([f.p(-b/2-.04,h,0),f.p(b/2+.04,h,0)],.05,'lack',w_,n=8);M.rohr([f.p(-b/2,0.02,-t),f.p(b/2,.02,-t)],.018,'lack',w_,n=5)
    pr=lambda s:(h,-.5*s/.2) if s<.2 else (h*(1-(s-.2)/.8),-.5-(t-.5)*(s-.2)/.8)
    for i in range(1,17):u=-b/2+b*i/17;M.rohr([f.p(u,*pr(s)) for s in (0,.2,1.)],.006,'putz',ne,n=3)
    for j in range(1,9):s=j/9;M.rohr([f.p(-b/2,*pr(s)),f.p(b/2,*pr(s))],.006,'putz',ne,n=3)
    for q in (-1,1):
        for j in range(1,6):v=h*j/6;M.rohr([f.p(q*b/2,v,0),f.p(q*b/2,v,-(.5+(t-.5)*(1-v/h)))],.006,'putz',ne,n=3)
def flutlicht(M,x,y,z,g,h=11.):                                   # Mast mit vier Strahlern, Rueckgabe Lichtpunkt
    f=rahmen(x,y,z,g);M.dreh(f.o,[(.34,-.2),(.34,.18),(.20,.26),(.17,.9),(.09,h)],12,'lack',ZINK);M.kasten(f,-.95,.95,h-.08,h+.02,-.05,.05,'lack',ZINK);M.kasten(f,-.95,.95,h-.78,h-.70,-.05,.05,'lack',ZINK);d=ein(f.w-f.v*.9)
    for v in (h-.03,h-.74):
        for u in (-.62,.62):q=F(f.p(u,v,.16),f.u,ein(np.cross(d,f.u)*1.));q=q if q.v[1]>0 else F(f.p(u,v,.16),-f.u,-q.v);M.kasten(q,-.26,.26,-.22,.22,-.10,.08,'eisen',(.4,.42,.46),fase=.02,ohne='w');M.flaeche(q,Box(-.22,-.18,.22,.18),'putz',(2.,1.9,1.7),raster=9,w=.092,extra=STROMGLAS)
    return [round(float(q),3) for q in f.p(0,h-.4,.8)]
def anzeigetafel(M,x,y,z,g):
    f=rahmen(x,y,z,g)
    for s in (-1.4,1.4):M.kasten(f,s-.07,s+.07,-.3,3.5,-.07,.07,'lack',ZINK,fase=.01)
    M.kasten(f,-1.9,1.9,1.75,3.5,-.10,.10,'lack',(.05,.16,.12),fase=.03);schrift(M,f,'SPORTPLATZ FUNKENSTADT',0,3.27,.135,'putz',WEISS_,w=.10,d=.008,font=SANS)
    for s,tx,n in ((-1,'FUNKEN','3'),(1,'BLITZE','2')):schrift(M,f,tx,s*.95,2.90,.15,'putz',(1.8,1.3,.4),w=.10,d=.008,font=SANS);M.kasten(f,s*.95-.32,s*.95+.32,1.92,2.68,.10,.112,'lack',(.02,.02,.025),ohne='w');schrift(M,f,n,s*.95,2.30,.52,'putz',(2.,.85,.25),w=.112,d=.004,extra=STROM,font=SANS)
    schrift(M,f,':',0,2.30,.42,'putz',(2.,.85,.25),w=.10,d=.004,extra=STROM,font=SANS)
def huerde(M,x,y,z,g):f=rahmen(x,y,z,g);[M.rohr([f.p(s*.55,.02,.42),f.p(s*.55,.03,0),f.p(s*.55,.78,0)],.018,'lack',STAHL,n=5,extra=BLANK) for s in (-1,1)];M.kasten(f,-.60,.60,.74,.82,-.012,.012,'lack',WEISS_,fase=.004);[M.kasten(f,-.60+i*.4,-.42+i*.4,.745,.815,.012,.014,'lack',(1.4,.12,.10),ohne='w') for i in range(3)]
def erstehilfe(M,x,y,z,g):                                        # Schrank auf Pfosten, offen, mit Kuehlpacks
    f=rahmen(x,y,z,g);M.kasten(f,-.05,.05,-.2,1.75,-.35,-.25,'lack',ZINK);gr=(.08,.52,.24);k=f.ab(-.30,1.0,0);b,h,t=.60,.72,.24
    M.kasten(k,0,b,0,h,-t,-t+.02,'lack',WEISS_);M.kasten(k,0,.02,0,h,-t,0,'lack',WEISS_);M.kasten(k,b-.02,b,0,h,-t,0,'lack',WEISS_);M.kasten(k,0,b,0,.02,-t,0,'lack',WEISS_);M.kasten(k,-.03,b+.03,h,h+.03,-t-.02,.03,'lack',gr);M.kasten(k,.02,b-.02,.34,.36,-t+.02,-.02,'lack',WEISS_)
    q=F(k.p(b,0,0),ein(f.u*.55+f.w*.85),f.v);M.kasten(q,0,b,0,h,-.02,0,'lack',WEISS_,fase=.005);
    for w,s in ((.001,1),(-.021,-1)):qq=q if s>0 else F(q.p(b,0,-.02),-q.u,q.v);M.flaeche(qq,Box(b/2-.18,h/2-.055,b/2+.18,h/2+.055).union(Box(b/2-.055,h/2-.18,b/2+.055,h/2+.18)),'lack',gr,raster=9,w=.002)
    for i in range(3):kissen_(M,k.p(.12+i*.18,.37,-.12),f.u,ein(f.v+f.w*.1),.15,.20,.05,(.18,.62,1.5));M.kasten(k,.06+i*.17,.20+i*.17,.02,.16+.04*(i%2),-.19,-.05,'lack',((1.6,1.55,1.4),(.2,.5,.9),(1.5,.3,.25))[i],fase=.005)
def kuehlpack(M,p,g):f=rahmen(*p,g);kissen_(M,p,f.u,f.w,.24,.17,.05,(.20,.70,1.6));M.kasten(f,-.05,.05,.048,.051,-.045,.045,'putz',WEISS_,ohne='v')
def traubenzucker(M,p,g):
    f=rahmen(*p,g)
    for i in range(5):q=f.ab(-.16+i*.08,0,.03*(i%2));M.kasten(q,-.028,.028,0,.018,-.028,.028,'putz',(1.75,1.75,1.72),fase=.004)
    M.kasten(f,.22,.34,0,.10,-.04,.04,'lack',(.95,.12,.10),fase=.005);schrift(M,f,'ENERGIE',.28,.052,.017,'putz',WEISS_,w=.04,d=.001,font=SANS)
# ---------- Feuerwerk-Testfeld ----------
def rakete(M,p,farbe,s=1.,neig=(0,0)):
    p=np.asarray(p,float);d=ein(v3(neig[0],1,neig[1]));M.rohr([p,p+d*.95*s],.007*s,'balken',(1.5,1.25,.95),n=4);o=p+d*.62*s+v3(.022*s,0,0);M.dreh(o,[(0,0),(.034*s,0),(.034*s,.26*s)],9,'lack',farbe,achse=d);M.dreh(o+d*.26*s,[(.044*s,0),(.0,.10*s)],9,'lack',A_(*farbe[::-1])*1.1,achse=d);M.dreh(o,[(.038*s,.09*s),(.038*s,.13*s)],9,'lack',GOLD,achse=d,extra=BLANK)
def abschuss(M,x,y,z,g,n=7):                                      # Gestell mit Raketen
    f=rahmen(x,y,z,g);L=n*.32;r=M.rng
    for u in (-L/2-.1,L/2+.1):
        for s in (-1,1):M.balken(f.p(u,-.05,s*.42),f.p(u,1.0,0),.07,.07,tint=HOLZ)
    for v in (.34,.92):M.balken(f.p(-L/2-.2,v,.04),f.p(L/2+.2,v,.04),.09,.06,tint=HOLZ)
    fa=((1.5,.15,.10),(.12,.35,1.0),(1.6,1.0,.12),(.15,.75,.35),(.85,.2,1.1))
    for i in range(n):u=-L/2+(i+.5)*.32;M.rohr([f.p(u,.22,.10),f.p(u,1.02,.10)],.030,'eisen',(.8,.8,.85),n=8);rakete(M,f.p(u,.30,.10),fa[i%5],1.25,(r.uniform(-.02,.02),r.uniform(-.02,.02)))
def moerser(M,x,y,z,g,n=5):
    f=rahmen(x,y,z,g);b=n*.30+.1;M.kasten(f,-b/2,b/2,0,.34,-.22,.22,'planken',HOLZ,fase=.01,teil=.8)
    for i in range(n):a=(i-(n-1)/2)*.09;o=f.p(-b/2+.2+i*.30,.14,0);d=ein(f.v+f.u*a);M.dreh(o,[(.11,0),(.11,.62),(.125,.62),(.125,.68),(.09,.68),(.085,.2)],14,'lack',(.12,.13,.16) if i%2 else (.55,.10,.08),achse=d)
def steuerpult(M,x,y,z,g):                                        # Pult mit rotem Knopf hinter Sandsaecken
    f=rahmen(x,y,z,g);M.kasten(f,-.62,.62,0,.86,-.26,.22,'lack',(.12,.34,.40),fase=.02);q=F(f.p(-.66,.86,.26),f.u,ein(f.v*.42-f.w));M.kasten(q,0,1.32,0,.56,-.03,.03,'lack',(.75,.77,.80),fase=.012);M.dreh(q.p(.66,.27,.03),[(.13,0),(.13,.03),(.10,.05),(.095,.05)],20,'lack',(.06,.06,.07),achse=q.w);M.dreh(q.p(.66,.27,.05),[(.09,0),(.085,.05),(.05,.07),(0,.075)],18,'lack',(1.6,.10,.06),achse=q.w)
    for i in range(6):c=q.p(.16+(i%3)*.12+(.62 if i>2 else 0),.36,.03);M.dreh(c,[(.026,0),(.02,.02),(0,.026)],8,'putz',((.3,1.8,.5),(1.8,1.2,.2),(1.8,.2,.1))[i%3],achse=q.w,extra=STROM);M.rohr([q.p(.16+(i%3)*.12+(.62 if i>2 else 0),.18,.03),q.p(.16+(i%3)*.12+(.62 if i>2 else 0),.15,.09)],.010,'lack',STAHL,n=5,extra=BLANK)
def sandwall(M,x,y,z,g,l=3.,lagen=4):
    f=rahmen(x,y,z,g);r=M.rng
    for j in range(lagen):
        n=int(l/.55)
        for i in range(n):c=f.p(-l/2+(i+.5+(j%2)*.5-.25)*l/n,.02+j*.15,r.uniform(-.03,.03));kissen_(M,c,f.u+f.w*r.uniform(-.08,.08),f.w,.60,.36,.19,A_(.62,.50,.33)*r.uniform(.85,1.1),'putz',0,n=7,q=7)
def warnschild(M,x,y,z,g,zeilen,farbe=(1.7,1.12,.12),h=1.9,b=1.3,sym='blitz'):
    f=rahmen(x,y,z,g);M.rohr([f.p(-b/2+.14,-.2,-.03),f.p(-b/2+.14,h,-.03)],.025,'eisen',(.7,.7,.75),n=6);M.rohr([f.p(b/2-.14,-.2,-.03),f.p(b/2-.14,h,-.03)],.025,'eisen',(.7,.7,.75),n=6);p=Box(-b/2,h-.62,b/2,h).buffer(-.04).buffer(.04);platte(M,f,p,-.012,.0,'lack',farbe);M.flaeche(f,p.buffer(-.025).difference(p.buffer(-.045)),'lack',(.03,.03,.03),raster=9,w=.003)
    if sym:M.flaeche(f,Polygon([(-b/2+.08,h-.50),(-b/2+.50,h-.50),(-b/2+.29,h-.13)]),'lack',(.03,.03,.03),raster=9,w=.004);M.flaeche(f,blitz(-b/2+.29,h-.36,.12),'lack',farbe,raster=9,w=.006)
    c=(b/2+(-b/2+.52 if sym else -b/2))/2;br=b-.62 if sym else b-.14
    for i,tx in enumerate(zeilen):w=sum(glyphe(q,SANS)[1]+.08 for q in tx);s=min(.12,br/w);schrift(M,f,tx,c,h-.31+(len(zeilen)-1)*.085-i*.17,s,'lack',(.03,.03,.03),w=.003,d=.002,font=SANS,weit=.08)
# ---------- Umspannwerk ----------
def trafo(M,x,y,z,g):                                             # Oeltransformator mit Kuehlrippen und Durchfuehrungen, Rueckgabe Anschluesse
    f=rahmen(x,y,z,g);gr=(.58,.70,.66);M.kasten(f,-1.9,1.9,-.2,.22,-1.3,1.3,'quader',STEIN,fase=.03,teil=1.);M.kasten(f,-1.35,1.35,.28,2.35,-.75,.75,'lack',gr,fase=.03);M.kasten(f,-1.45,1.45,2.35,2.45,-.85,.85,'lack',A_(*gr)*.9,fase=.015)
    for s in (-1,1):
        for i in range(9):M.kasten(f,-1.2+i*.30-.03,-1.2+i*.30+.03,.45,2.15,min(s*.75,s*1.12),max(s*.75,s*1.12),'lack',A_(*gr)*.92,ohne='W' if s<0 else 'w')
        M.rohr([f.p(-1.25,2.05,s*.94),f.p(1.25,2.05,s*.94)],.05,'lack',gr,n=6);M.rohr([f.p(-1.25,.55,s*.94),f.p(1.25,.55,s*.94)],.05,'lack',gr,n=6)
    M.dreh(f.p(-1.1,3.05,-.45),[(0,0),(.24,0),(.26,.05),(.26,1.35),(.24,1.40),(0,1.40)],18,'lack',gr,achse=f.u);M.rohr([f.p(-.6,2.45,-.45),f.p(-.6,2.9,-.45)],.06,'lack',gr,n=7);M.rohr([f.p(.0,2.45,-.45),f.p(.0,2.9,-.45)],.05,'lack',gr,n=7);A=[]
    for i in range(3):
        o=f.p(-.85+i*.85,2.45,.30);M.dreh(o,[(.13,0),(.13,.08)],12,'eisen',(.8,.8,.85))
        for j in range(6):M.dreh(o+v3(0,.08+j*.15,0),[(.06,0),(.15-.008*j,.015),(.15-.008*j,.05),(.06,.15)],12,'putz',(.55,.22,.11),extra=LACK)
        M.dreh(o+v3(0,.98,0),[(.05,0),(.05,.16),(.08,.18),(0,.24)],8,'lack',KUPFER,extra=BLANK);A.append(o+v3(0,1.2,0))
    q=F(f.p(0,0,1.13),f.u,f.v);M.flaeche(q,Polygon([(-.28,1.2),(.28,1.2),(0,1.70)]),'lack',(1.7,1.12,.12),raster=9,w=.005);M.flaeche(q,blitz(0,1.37,.15),'lack',(.03,.03,.03),raster=9,w=.008);M.kasten(f,1.35,1.62,.6,1.6,-.35,.35,'lack',A_(*gr)*1.1,fase=.02);return A
def drahtzaun(M,punkte,h=2.0,boden=None,tor=None,ab=2.4):         # Metallzaun mit senkrechten Staeben; tor = (x,z,Halbbreite)
    e=(.42,.50,.52)
    for (x0,z0),(x1,z1) in zip(punkte,punkte[1:]):
        L=math.hypot(x1-x0,z1-z0);n=max(1,round(L/ab));dx,dz=(x1-x0)/L,(z1-z0)/L;p=lambda s,v:v3(x0+dx*s,boden(x0+dx*s,z0+dz*s)+v,z0+dz*s);frei=lambda s:tor is None or math.hypot(x0+dx*s-tor[0],z0+dz*s-tor[1])>tor[2]
        for i in range(n+1):
            s=L*i/n
            if frei(s):M.balken(p(s,-.2),p(s,h+.05),.07,.07,layer='eisen',tint=e,fase=0);M.dreh(p(s,h+.05),[(.06,0),(.03,.05),(0,.09)],6,'eisen',e)
        for i in range(n):
            a,b=L*i/n,L*(i+1)/n
            if not(frei(a) and frei(b)):continue
            for v in (.15,h*.55,h-.10):M.balken(p(a,v),p(b,v),.03,.045,layer='eisen',tint=e,fase=0)
            for s in np.linspace(a,b,round((b-a)/.16)+1)[1:-1]:M.balken(p(s,.05),p(s,h),.018,.018,layer='eisen',tint=e,fase=0)
def portal(M,x0,x1,z,y,h=7.):                                     # Abspanngeruest: zwei Gittermasten mit Querbalken
    e=ZINK
    for x in (x0,x1):
        for i in range(8):
            a,b=h*i/8,h*(i+1)/8;w=lambda v:.42-.20*v/h
            for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1)):M.rohr([(x+sx*w(a),y+a,z+sz*w(a)),(x+sx*w(b),y+b,z+sz*w(b))],.035,'lack',e,n=4)
            for (ax,az),(bx,bz) in (((-1,-1),(1,-1)),((1,1),(-1,1)),((1,-1),(1,1)),((-1,1),(-1,-1))):M.rohr([(x+ax*w(a),y+a,z+az*w(a)),(x+bx*w(b),y+b,z+bz*w(b))],.018,'lack',e,n=3)
    for v in (h,h-.45):
        for s in (-.2,.2):M.rohr([(x0-.6,y+v,z+s),(x1+.6,y+v,z+s)],.035,'lack',e,n=4)
    n=round((x1-x0)/.7)
    for i in range(n):a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;[M.rohr([(a,y+(h if i%2 else h-.45),z+s),(b,y+(h-.45 if i%2 else h),z+s)],.018,'lack',e,n=3) for s in (-.2,.2)]
    A=[]
    for k in range(3):
        c=v3(x0+(x1-x0)*(k+.5)/3,y+h-.45,z)
        for i in range(5):M.dreh(c-v3(0,.25+i*.2,0),[(.05,0),(.15,.02),(.15,.08),(.05,.18)],8,'putz',(.30,.95,.72),extra=LACK)
        A.append(c-v3(0,1.2,0))
    return A
# ---------- Guterhof, Strasse ----------
def kabeltrommel(M,x,y,z,g,r=.95,b=.85,voll=.72):                 # Holztrommel mit Kupferkabel
    f=rahmen(x,y+r,z,g)
    for s in (-1,1):
        w=s*b/2;M.dreh(f.p(0,0,w-.035),[(0,0),(r,0),(r,.07),(0,.07)],26,'planken',HOLZ,achse=f.w,glatt=False)
        for k in range(8):a=k*math.pi/4;d=f.u*math.cos(a)+f.v*math.sin(a);M.dreh(f.p(0,0,w+s*.035)+d*r*.82,[(.02,0),(.02,.015),(0,.02)],6,'eisen',(.5,.5,.55),achse=f.w*s)
        M.dreh(f.p(0,0,w+s*.035),[(.12,0),(.12,.02),(.05,.02)],12,'eisen',(.5,.5,.55),achse=f.w*s)
    R_=r*voll;m=max(4,round(b/.10));P=[]
    for i in range(m):w=-b/2+.035+(b-.07)*(i+.5)/m;q=(b-.07)/m/2;M.dreh(f.p(0,0,w),[(R_-.01,-q),(R_+q*.75,-q*.55),(R_+q,0),(R_+q*.75,q*.55),(R_-.01,q)],24,'lack',KUPFER if voll>.6 else (.10,.10,.12),achse=f.w,extra=BLANK if voll>.6 else 0)
def palette(M,x,y,z,g,h=0.):
    f=rahmen(x,y+h,z,g)
    for i in range(7):M.kasten(f,-.60,.60,.115,.14,-.40+i*.118,-.40+i*.118+.09,'planken_grau',HOLZ)
    for w in (-.36,0,.36):M.kasten(f,-.60,.60,.0,.115,w-.05,w+.05,'planken_grau',A_(*HOLZ)*.8,ohne='v')
def bordstein(M,punkte,boden,h=.10,b=.16,seite=1):                # Kante entlang einer Linie, seite=+1: Strasse links der Laufrichtung
    r=M.rng
    for (x0,z0),(x1,z1) in zip(punkte,punkte[1:]):
        L=math.hypot(x1-x0,z1-z0);n=max(1,round(L/1.1));dx,dz=(x1-x0)/L,(z1-z0)/L
        for i in range(n):s0,s1=L*i/n+.006,L*(i+1)/n-.006;p=v3(x0+dx*s0,boden(x0+dx*s0,z0+dz*s0),z0+dz*s0);f=F(p,(dx,0,dz),(0,1,0));M.kasten(f,0,s1-s0,-.12,h,-b/2,b/2,'quader',A_(.95,.93,.90)*r.uniform(.88,1.08),fase=.02,ohne='v')
def gullideckel(M,x,y,z,r=.34):                                 # Gusseisen: Rahmen, versenkter Deckel mit Rippen
    g=A_(.30,.30,.33);M.dreh((x,y,z),[(r+.06,0),(r+.055,.012),(r+.01,.012),(r,.002)],22,'eisen',g);M.dreh((x,y,z),[(r-.012,.0),(r-.02,.006),(0,.006)],22,'eisen',g*.62);f=F((x,y+.006,z),(1,0,0),(0,0,-1))
    for v in np.linspace(-.24,.24,7):l=math.sqrt((r-.05)**2-v*v);M.kasten(f,-l,l,v-.014,v+.014,0,.007,'eisen',g*1.5,ohne='w')
def briefkasten(M,x,y,z,g):f=rahmen(x,y,z,g);M.dreh(f.o,[(.10,0),(.05,.05),(.045,.75)],10,'eisen',(.3,.3,.33));M.kasten(f,-.24,.24,.72,1.22,-.16,.16,'lack',(1.65,1.05,.08),fase=.03,extra=LACK);M.kasten(f,-.17,.17,1.08,1.12,.16,.175,'lack',(.04,.04,.05),ohne='w');M.dreh(f.p(0,.90,.16),[(.07,0),(.07,.008),(.05,.008)],16,'lack',(.04,.04,.05),achse=f.w)
def rundbank(M,x,y,z,r=1.5):                                      # Bank rund um Baum oder Lampe
    n=12
    for k in range(n):
        a,b=2*math.pi*k/n,2*math.pi*(k+1)/n
        for q in range(4):r0=r-.42+q*.115;P=[(x+math.cos(w)*rr,z+math.sin(w)*rr) for w,rr in ((a+.01,r0),(b-.01,r0),(b-.01,r0+.095),(a+.01,r0+.095))];M.add([v3(p,y+.46,s) for p,s in P],(0,1,0),[(0,0),(.7,0),(.7,.1),(0,.1)],[0,1,2,0,2,3] if np.cross(v3(P[1][0]-P[0][0],0,P[1][1]-P[0][1]),v3(P[2][0]-P[0][0],0,P[2][1]-P[0][1]))[1]>0 else [0,2,1,0,3,2],'planken',(1.25,.95,.75));M.quad(v3(P[2][0],y+.42,P[2][1]),v3(P[3][0],y+.42,P[3][1]),v3(P[3][0],y+.46,P[3][1]),v3(P[2][0],y+.46,P[2][1]),'planken',(1.0,.75,.6)) if q==3 else None
        d=v3(math.cos(a),0,math.sin(a));M.rohr([v3(x,y-.05,z)+d*(r-.38),v3(x,y+.42,z)+d*(r-.38),v3(x,y+.42,z)+d*(r+.02),v3(x,y-.05,z)+d*(r+.02)],.018,'eisen',(.35,.42,.42),n=5)
def kahn(M,x,y,z,l=9.,b=2.6):                                     # Lastkahn laengs z, beladen mit Kisten und Kupferbarren
    S=[(-l/2,.03,.85),(-l/2+.35,.62,.72),(-l/2+.7,.88,.68),(-l/2+1.3,1.12,.62),(-l/4,b/2,.58),(0,b/2,.56),(l/4,b/2,.58),(l/2-1.2,1.15,.64),(l/2-.4,.80,.74),(l/2,.03,.90)];MI=v3(x,y+.2,z)
    for s in (-1,1):haut(M,[[v3(x+s*w*q,y+v,z+u) for q,v in ((1.0,h),(1.03,h*.6),(.98,.10),(.80,-.35))] for u,w,h in S],'planken',(.20,.36,.38),LACK*0,mitte=MI);haut(M,[[v3(x+s*max(w-.06,.02)*q,y+v,z+u) for q,v in ((1.0,h),(.95,.18))] for u,w,h in S],'planken',(.75,.62,.5),mitte=v3(x+s*9,y,z));M.rohr([v3(x+s*(w-.02),y+h+.02,z+u) for u,w,h in S],.055,'balken',(1.0,.8,.62),n=6)
    P=[v3(x-max(w-.05,.0),y+.18,z+u) for u,w,h in S];Q=[v3(x+max(w-.05,.0),y+.18,z+u) for u,w,h in S];[M.quad(P[i+1],Q[i+1],Q[i],P[i],'planken_grau',(.9,.8,.7)) for i in range(len(S)-1)];f=rahmen(x,y+.18,z+l/2-2.2,90);M.kasten(f,-.85,.85,0,1.45,-.95,.95,'planken',(1.35,1.2,.95),fase=.02);M.kasten(f,-1.0,1.0,1.45,1.55,-1.1,1.1,'lack',(.20,.36,.38),fase=.03)
    for s in (-1,1):q=F(f.p(s*.85,0,s*.0),f.w*(-s),f.v);M.flaeche(q,kreis(-.35*s,.85,.2,16),'putz',(4/128.,.5,.4),raster=9,w=.01,extra=GLAS);M.flaeche(q,kreis(.35*s,.85,.2,16),'putz',(4/128.,.5,.4),raster=9,w=.01,extra=GLAS)
    r=M.rng
    for i in range(3):
        for j in range(2+(i<2)):q=rahmen(x-.45+.9*(i%2),y+.18+j*.14,z-1.9+i*.55,90);[M.kasten(q,-.28+k*.15,-.16+k*.15,0,.12,-.22,.22,'lack',KUPFER,fase=.015,extra=BLANK) for k in range(4)]
def truhe(M,x,y,z,g,offen=False):                                 # Schatztruhe mit Messingbaendern; offen: Deckel aufgeklappt, innen leuchtet es golden
    f=rahmen(x,y,z,g);B,T_,H,bo=.48,.31,.46,.25;HO=(1.05,.70,.48);ME=(1.55,.98,.30);D_=(.42,.26,.18);wi=math.radians(104) if offen else 0.;co,si=math.cos(wi),math.sin(wi)
    M.kasten(f,-B+.03,B-.03,.05,.09,-T_+.03,T_-.03,'planken',D_)
    for i in range(3):
        v0,v1=.055+i*(H-.055)/3,.055+(i+1)*(H-.055)/3-.006;t=A_(*HO)*(1,.90,1.08)[i]
        for w0,w1 in ((T_-.035,T_),(-T_,-T_+.035)):M.kasten(f,-B,B,v0,v1,w0,w1,'planken',t,fase=.007)
        for u0,u1 in ((-B,-B+.035),(B-.035,B)):M.kasten(f,u0+(.001 if u0<0 else 0),u1-(.001 if u0>0 else 0),v0,v1,-T_+.02,T_-.02,'planken',t*.92,fase=.007)
    for u in (-.36,.36):
        for w0,w1 in ((T_,T_+.012),(-T_-.012,-T_)):M.kasten(f,u-.038,u+.038,.03,H,w0,w1,'lack',ME,fase=.004,extra=BLANK)
        for v in (.12,.38):
            kugel(M,f.p(u,v,T_+.012),.011,ME,'lack',BLANK,5)
    for su in (-1,1):
        for sw in (-1,1):M.kasten(f,min(su*B,su*(B+.012))-.0,max(su*B,su*(B+.012)),.02,H,min(sw*T_,sw*(T_-.07)),max(sw*T_,sw*(T_-.07)),'lack',ME,fase=.004,extra=BLANK);M.kasten(f,su*B-.045,su*B+.045,.0,.05,sw*T_-.045,sw*T_+.045,'lack',A_(*ME)*.8,fase=.006,extra=BLANK)
        q=[f.p(su*(B+.014),.30,-.10),f.p(su*(B+.050),.27,-.085),f.p(su*(B+.054),.255,0),f.p(su*(B+.050),.27,.085),f.p(su*(B+.014),.30,.10)];M.rohr(q,.013,'lack',ME,n=6,extra=BLANK)
    for w0,w1 in ((T_-.045,T_+.010),(-T_-.010,-T_+.045)):M.kasten(f,-B-.01,B+.01,H-.012,H+.004,w0,w1,'lack',ME,fase=.003,extra=BLANK)
    for u0,u1 in ((-B-.01,-B+.045),(B-.045,B+.01)):M.kasten(f,u0,u1,H-.012,H+.0035,-T_+.045,T_-.045,'lack',ME,fase=.003,extra=BLANK)
    # Deckel: Halbbogen, dreht sich um die hintere Kante
    def L(u,w,v):a,b=w+T_,v;return f.p(u,H+.006+a*si+b*co,-T_+a*co-b*si)
    n=12;bog=lambda r,k,u:L(u,(T_+r)*math.cos(math.pi*k/n),max((bo+r)*math.sin(math.pi*k/n),0.));mi=L(0,0,.02)
    haut(M,[[bog(0,k,u) for k in range(n+1)] for u in np.linspace(-B,B,7)],'planken',HO,mitte=mi)
    if offen:haut(M,[[bog(-.02,k,u) for k in range(n+1)] for u in np.linspace(-B,B,7)],'planken',A_(*D_)*1.7,mitte=mi,_um=True)
    for u in (-.36,.36):
        haut(M,[[bog(.012,k,q) for k in range(n+1)] for q in (u-.038,u+.038)],'lack',ME,BLANK,mitte=mi)
        for q,d in ((u-.038,-1),(u+.038,1)):haut(M,[[bog(r,k,q) for k in range(n+1)] for r in (-.002,.012)],'lack',ME,BLANK,mitte=L(u,0,.1))
    for su in (-1,1):
        q=F(L(su*B,-T_ if su<0 else T_,0),ein(L(0,1,0)-L(0,0,0))*(-su),ein(L(0,0,1)-L(0,0,0)));pg=Polygon([(T_-T_*math.cos(math.pi*k/n),bo*math.sin(math.pi*k/n)) for k in range(n+1)]);M.flaeche(q,pg,'planken',A_(*HO)*.85,raster=.4)
        if offen:M.flaeche(q,pg,'planken',A_(*D_)*1.6,raster=.4,w=-.016,rueck=True)
        M.rohr([bog(.004,k,su*(B-.004)) for k in range(n+1)],.014,'lack',ME,n=6,extra=BLANK)
    q=F(L(0,0,0),f.u,ein(L(0,0,1)-L(0,0,0)))
    for w0,w1 in ((T_-.040,T_+.009),(-T_-.009,-T_+.040)):M.kasten(q,-B-.009,B+.009,.0,.016,w0,w1,'lack',ME,fase=.003,extra=BLANK)
    for u0,u1 in ((-B-.009,-B+.040),(B-.040,B+.009)):M.kasten(q,u0,u1,.0,.0155,-T_+.040,T_-.040,'lack',ME,fase=.003,extra=BLANK)
    # Schloss
    q=F(L(-.065,T_,-.0) if offen else f.p(-.065,H+.006,T_),f.u,ein(L(0,0,1)-L(0,0,0)));M.kasten(q,0,.13,-.0,.075,.006,.026,'lack',ME,fase=.005,extra=BLANK);M.kasten(f,-.075,.075,H-.15,H-.004,T_+.004,T_+.026,'lack',ME,fase=.006,extra=BLANK);M.kasten(f,-.010,.010,H-.115,H-.055,T_+.026,T_+.0275,'lack',(.05,.04,.03))
    if not offen:M.kasten(f,-B+.04,B-.04,H+.001,H+.006,T_-.002,T_+.003,'putz',(2.2,1.35,.38),extra=LEUCHT);return f
    GO=(2.3,1.45,.42);G=[[f.p(-B+.04+(2*B-.08)*i/8,.30+.075*math.sin(math.pi*i/8)**.6*math.sin(math.pi*j/5)**.6+.018*math.sin(i*2.7+j*3.9),-T_+.04+(2*T_-.08)*j/5) for j in range(6)] for i in range(9)];haut(M,G,'putz',GO,LEUCHT,mitte=f.p(0,-1,0))
    r=np.random.default_rng(4)
    for i in range(16):p=f.p(r.uniform(-.38,.38),.385,r.uniform(-.2,.2));M.dreh(p,[(.030,0),(.030,.007),(0,.008)],9,'lack',ME,extra=BLANK)
    p=f.p(.20,.40,.02);kugel(M,p+v3(0,.045,0),.062,(.30,1.7,2.1),'putz',LEUCHT,9);M.dreh(p+v3(0,.09,0),[(.026,0),(.022,.055),(.027,.062),(.0,.062)],9,'lack',(1.5,1.5,1.4),extra=BLANK)
    p=f.p(-.17,.40,.0);kugel(M,p+v3(0,.05,0),.088,(1.35,.92,.55),'putz',0,10,(1,.85,1));M.dreh(p+v3(0,.115,0),[(.035,0),(.024,.022),(.052,.062),(.0,.050)],10,'putz',(1.35,.92,.55));M.dreh(p+v3(0,.132,0),[(.030,-.006),(.030,.006),(.0,.007)],9,'putz',(1.4,.30,.20))
    return f
