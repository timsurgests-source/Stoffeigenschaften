# Kleinteile der Stadt: Verkaufsstand, Fahrradstaender, Auto, Bordstein, Gullideckel, Schatztruhe
# f = Rahmen am Boden: Mitte des Gegenstands, u entlang der Front, v hoch, w nach vorn (rahmen(x,y,z,g))
from werke import *
from ausbau import FARBE,glyphe
SANS='LiberationSans-Bold';ZINK=(.56,.59,.62);WEISS_=(1.75,1.72,1.62)
def kugel(M,p,r,farbe,layer='putz',extra=0,n=10,q=(1,1,1)):
    p=np.asarray(p,float);M.dreh(p,[(max(r*math.sin(a),0)*q[0],-r*math.cos(a)*q[1]) for a in np.linspace(.0,math.pi,n)],n+4,layer,farbe,extra=extra)
# ---------- Marktbude aus Holz mit Giebel ----------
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
# ---------- Fahrzeuge ----------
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
# ---------- Guterhof, Strasse ----------
def bordstein(M,punkte,boden,h=.10,b=.16,seite=1):                # Kante entlang einer Linie, seite=+1: Strasse links der Laufrichtung
    r=M.rng
    for (x0,z0),(x1,z1) in zip(punkte,punkte[1:]):
        L=math.hypot(x1-x0,z1-z0);n=max(1,round(L/1.1));dx,dz=(x1-x0)/L,(z1-z0)/L
        for i in range(n):s0,s1=L*i/n+.006,L*(i+1)/n-.006;p=v3(x0+dx*s0,boden(x0+dx*s0,z0+dz*s0),z0+dz*s0);f=F(p,(dx,0,dz),(0,1,0));M.kasten(f,0,s1-s0,-.12,h,-b/2,b/2,'quader',A_(.95,.93,.90)*r.uniform(.88,1.08),fase=.02,ohne='v')
def gullideckel(M,x,y,z,r=.34):                                 # Gusseisen: Rahmen, versenkter Deckel mit Rippen
    g=A_(.30,.30,.33);M.dreh((x,y,z),[(r+.06,0),(r+.055,.012),(r+.01,.012),(r,.002)],22,'eisen',g);M.dreh((x,y,z),[(r-.012,.0),(r-.02,.006),(0,.006)],22,'eisen',g*.62);f=F((x,y+.006,z),(1,0,0),(0,0,-1))
    for v in np.linspace(-.24,.24,7):l=math.sqrt((r-.05)**2-v*v);M.kasten(f,-l,l,v-.014,v+.014,0,.007,'eisen',g*1.5,ohne='w')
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
