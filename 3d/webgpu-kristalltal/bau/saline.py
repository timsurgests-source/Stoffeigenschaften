# Weg der Sole: Gradierwerk im Kurpark, Solebecken, Holzrinnen auf Stuetzen, Schornstein des Siedehauses
from markt import *
RIESEL=10                                                      # Reisigwand: im Winterschlaf mit Reif, nach Kapitel 4 nass und rieselnd (src/stadt.js)
def reisigwand(M,o,d,q,L,h0,h1,b0,b1,seed=1):                  # Wand aus Schlehenreisig: o = Fusspunkt der Mitte, d = Laengsrichtung, q = nach aussen; b0 -> b1 = Abstand von der Mitte unten und oben
    r=np.random.default_rng(seed);nx=max(2,round(L/.42));lg=.5;nl=round((h1-h0)/lg);W=cv2.resize(r.normal(size=(nl*2+2,nx//3+2)).astype(np.float32),(nx+1,nl*3+1),interpolation=cv2.INTER_CUBIC);G=[]
    for j in range(nl*3+1):
        v=j/3*lg*(h1-h0)/(nl*lg);t=v/(h1-h0);wo=(0,.10,.075)[j%3];G.append([o+d*(L*i/nx)+UP*(h0+v)+q*(b0+(b1-b0)*t+wo*(.75+.5*r.random())+.035*W[j,i]) for i in range(nx+1)])
    G=np.array(G);n=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0));n/=np.linalg.norm(n,axis=2,keepdims=True);vz=1 if (n@q).mean()>0 else -1;n*=vz;m=nx+1;I=[]
    for j in range(len(G)-1):
        for i in range(nx):a=j*m+i;I+=[a,a+1,a+m,a+1,a+m+1,a+m] if vz>0 else [a,a+m,a+1,a+1,a+m,a+m+1]
    fl=.72+.42*cv2.resize(r.random((max(2,nl//2),max(2,nx//8))).astype(np.float32),(m,len(G)),interpolation=cv2.INTER_CUBIC);U=np.stack(np.broadcast_arrays(np.linspace(0,L,m)[None],-np.linspace(0,h1-h0,len(G))[:,None]),-1)
    M.add(G.reshape(-1,3),n.reshape(-1,3),U.reshape(-1,2),I,'reisig',np.repeat(fl.reshape(-1,1),3,1)*np.array((1.15,1.05,.95)),RIESEL)
    for _ in range(int(L*(h1-h0)*7.5)):                        # Zweigspitzen, die herausstehen
        x,v=r.uniform(.05,L-.05),r.uniform(.08,h1-h0-.05);p=o+d*x+UP*(h0+v)+q*(b0+(b1-b0)*v/(h1-h0)+.05);e=ein(q*r.uniform(.6,1.)+d*r.uniform(-.75,.75)+UP*r.uniform(-.55,.25));l=r.uniform(.14,.38);s=ein(np.cross(e,UP))*r.uniform(.010,.018);u=np.cross(e,s);z=p+e*l
        M.add([p+s,p-s*.5+u,p-s*.5-u,z],[ein(s),ein(-s*.5+u),ein(-s*.5-u),e],[(0,0),(.03,0),(.06,0),(.03,l)],[0,1,3,1,2,3,2,0,3],'reisig',np.array((1.5,1.25,1.05))*r.uniform(.8,1.2),RIESEL)
def gradierwerk(M,T,boden,z0=-22.,z1=28.,xm=-61.8,y0=9.,t0=-1.2,t1=5.2):   # 50 m lang; Torturm in der Mitte, durch ihn fuehrt der Weg in den Kurpark
    ho=BRAUN*1.15;top=8.2;d=v3(0,0,1);aus={};st=lambda a,b,s=.24,t=.24,**k:M.balken(a,b,s,t,tint=ho,fase=k.pop('fase',0),**k);X=lambda x,y,z:v3(xm+x,y0+y,z)
    for a,b,sd in ((z0,t0,3),(t1,z1,4)):
        L=b-a;n=round(L/3.1)
        for q in (-1,1):reisigwand(M,X(0,0,a+.12),d,v3(q,0,0),L-.24,.95,8.16,2.25,1.16,sd*10+q)
        for i in range(n+1):
            z=min(max(a+L*i/n,a+.13),b-.13)
            for q in (-1,1):
                st(X(q*2.62,-.5,z),X(q*1.42,top,z),.26,.24,hoch=d);st(X(q*3.12,-.4,z),X(q*2.02,4.4,z),.20,.18,hoch=d);st(X(q*2.95,.42,z),X(q*2.3,.42,z),.16,.18)
            for y,w in ((.62,2.62),(3.2,2.25),(5.7,1.85)):st(X(-w-.32,y,z),X(w+.32,y,z),.17,.20,ohne='')
            st(X(-2.1,top-.05,z),X(2.1,top-.05,z),.22,.26);[st(X(q*2.02,top-.10,z),X(q*1.62,top-1.0,z),.12,.12,hoch=d) for q in (-1,1)]
        for q in (-1,1):                                        # Laengsbalken aussen vor dem Reisig, Riegel und Kreuze
            for y,w in ((3.2,2.42),(5.7,2.02)):st(X(q*(w+.1),y+.13,a),X(q*(w+.1),y+.13,b),.13,.16)
        # Auffangbecken aus Bohlen
        for q in (-1,1):f=F(X(q*3.05,0,a if q<0 else b),v3(0,0,1 if q<0 else -1),UP);M.kasten(f,0,L,-.6,.52,-.08,0,'planken',(.72,.58,.48),fase=0,teil=1.6);M.kasten(f,-.02,L+.02,.50,.58,-.16,.05,'planken_grau',(1.0,.88,.76),fase=.01,teil=2.);leiste(M,f.p(.05,.58,-.05),f.p(L-.05,.58,-.05),.20,.11,quer=f.w,seg=.8)
        for z,s in ((a,-1),(b,1)):
            if abs(z-t0)<.1 or abs(z-t1)<.1:continue
            f=F(X(3.05,0,z),v3(-1,0,0),UP) if s<0 else F(X(-3.05,0,z),v3(1,0,0),UP);M.kasten(f,.012,6.088,-.6,.56,-.08,.012,'planken',(.72,.58,.48),teil=1.6)
            pr=Polygon([(.62,.56),(5.48,.56),(4.42,7.9),(1.68,7.9)]);M.flaeche(f,pr,'planken',(.50,.41,.35),raster=1.4,w=-.05);k=lambda p,q,s_=.2,v=0:M.balken(f.p(*p,.02+v),f.p(*q,.02+v),s_,.13,hoch=f.w,tint=ho,ohne='w',fase=0)   # v: Hoelzer, die sich kreuzen, liegen 14 mm versetzt
            k((.55,.6),(1.6,7.9),.24);k((5.55,.6),(4.5,7.9),.24);[k((.55+(y-.6)*.144,y),(5.55-(y-.6)*.144,y),.2,.014) for y in (.72,3.2,5.7,7.8)];[k(*z_,.16,-.014-.014*(j%2)) for j,z_ in enumerate((((1.0,.8),(5.1,3.1)),((5.1,.8),(1.0,3.1)),((1.3,3.3),(4.8,5.6)),((4.8,3.3),(1.3,5.6))))]
            aus.setdefault('koepfe',[]).append(f)
        M.quad(X(-3.0,.10,b),X(3.0,.10,b),X(3.0,.10,a),X(-3.0,.10,a),'planken',(.35,.30,.27),teil=1.5)
        S_=T('nach_k4');S_.quad(X(-3.0,.36,b-.05),X(3.0,.36,b-.05),X(3.0,.36,a+.05),X(-3.0,.36,a+.05),'schnee',(.40,.42,.42),teil=1.,extra=WASSER);E_=T('vor_k4');gitterhaut(E_,[[X(x,.20+.10*math.sin(x*1.7+z*.9)+.08*math.sin(z*2.3),z) for z in np.linspace(a+.05,b-.05,round(L/.9))] for x in np.linspace(-3.0,3.0,6)][::-1])
        # Laufsteg oben mit Rinne, Gelaender, Schnee
        M.kasten(F(X(-1.95,top+.08,a),v3(1,0,0),UP),0,3.9,0,.06,0,L,'planken_grau',(.95,.84,.74),teil=1.2,quer=True)
        for q in (-1,1):                                        # Soletroege links und rechts, daraus tropft es auf das Reisig
            f=F(X(q*1.28,top+.14,a),d,UP);[M.kasten(f,0,L,0,.26,w-.02,w+.02,'planken',(.80,.64,.52),teil=1.6) for w in (-.17,.17)];M.kasten(f,0,L,0,.03,-.17,.17,'planken',(.6,.48,.40),teil=1.6);S_.quad(*(f.p(u,.17,w) for u,w in ((0,.15),(L,.15),(L,-.15),(0,-.15))),'schnee',(.40,.42,.42),teil=2.,extra=WASSER);leiste(E_,f.p(.05,.16,0),f.p(L-.05,.16,0),.30,.16,quer=f.w,seg=.8)
            g=F(X(q*1.98,top+.10,a),d,UP);m=round(L/2.05)
            for i in range(m+1):M.balken(g.p(L*i/m,-.1,0),g.p(L*i/m,1.05,0),.10,.10,tint=ho,fase=0)
            [M.balken(g.p(0,v,0),g.p(L,v,0),s1_,.08,tint=ho*1.1,fase=0) for v,s1_ in ((1.08,.14),(.60,.07))];leiste(M,g.p(.05,1.125,0),g.p(L-.05,1.125,0),.15,.10,quer=g.w,seg=.8);ZAPFEN.append((g.p(0,-.04,.0),g.p(L,-.04,.0),.8,.8))
        gitterhaut(M,[[X(x,top+.13+.10*(1-(x/1.0)**4)*(.8+.3*math.sin(z*1.3+x*2)),z) for z in np.linspace(a+.05,b-.05,round(L/1.1))] for x in (-1.0,-.86,-.4,.1,.6,.9,1.0)][::-1])                                                    # Schnee auf dem Steg
    # Torturm
    B=F(v3(-57.1,y0,t1),v3(0,0,-1),UP);b,t=t1-t0,9.4;S,N_,R=seiten(B,b,t);du=bogen(3.2,-.6,3.5,4.35,.75,12);eg=4.35;M.off=(.4,1.2);W=PUTZE['weiss'];A=((B,b),(S,t),(R,b),(N_,t))
    for f in (B,R):M.flaeche(f,Box(0,-.6,b,eg).difference(du),'bruch',(1.04,1.02,1.0),raster=.9);M.leibung(f,du,0,-.45,'bruch',(.95,.93,.92));bogenring(M,f,3.2,0,3.5,3.75,.75,'quader',STEIN,breite=.34,vor=.05)
    for f in (S,N_):M.flaeche(f,Box(0,-.6,t,eg),'bruch',(1.04,1.02,1.0),raster=1.4)
    for f,w in A:ecken(M,f,w,.1,eg-.05,fein=f is B);M.kasten(f,-.05,w+.05,eg-.12,eg+.12,-.05,.10,'quader',STEIN,fase=.015,ohne='w',teil=2.)
    M.trocken=1.;[M.flaeche(f,Box(0,-.6,t-.9,3.9),'bruch',(.80,.78,.76),raster=1.2) for f in (F(B.p(1.45,0,-.45),-B.w,UP),F(B.p(4.95,0,-t+.45),B.w,UP))];M.quad(B.p(1.45,3.75,-t+.45),B.p(4.95,3.75,-t+.45),B.p(4.95,3.75,-.45),B.p(1.45,3.75,-.45),'planken',(.55,.45,.38),teil=1.2);[M.flaeche(f,Box(1.45,2.6,4.95,3.8).difference(du),'bruch',(.80,.78,.76),raster=9,w=-.45,rueck=True) for f in (B,R)];[M.balken(B.p(1.4,3.62,-w),B.p(5.0,3.62,-w),.20,.24,tint=ho) for w in (1.6,3.2,4.8,6.4,8.0)];lm=[haengelampe(M,B.p(3.2,3.6,-w),.35) for w in (2.4,7.0)];M.trocken=0.
    og=8.45
    for f,w in A:
        n=2 if w<7 else 3;fe=[(w*(i+.5)/n,eg+1.35,1.0,1.45) for i in range(n)];M.flaeche(f,Box(0,eg,w,og).difference(unary_union([bogen(*q) for q in fe])),'blockholz',BB,raster=1.2,off=(M.rng.random()*2,0));[fenster(M,f,*q,tiefe=.05,spr=(2,3),laden=GRUENL,licht=20) for q in fe];k=lambda p,q,s=.2,t_=.14:M.balken(f.p(*p,.02),f.p(*q,.02),s,t_,hoch=f.w,tint=HO,fase=.01,ohne='w');[k((-.02,y),(w+.02,y),.26,.18) for y in (eg+.25,og-.14)];[k((x,eg),(x,og)) for x in (.10,w-.10)];[k((x,eg+.4),(x+s*.85,og-.3),.15,.11) for x,s in ((.22,1),(w-.22,-1)) if n==2]
    g=.55;D=B.ab(-g,0,g);w2,t2=b+2*g,t+2*g;M.kasten(D,0,w2,og,og+.18,-t2,0,'planken_grau',(.95,.85,.76),teil=2.)
    for ks,(f,w) in enumerate(((D,w2),)+tuple(zip(seiten(D,w2,t2),(t2,t2,w2)))):      # jede Seite baut nur ihren linken Eckpfosten
        o_=.014*(ks in (1,2));M.kasten(f,-.03+o_,w+.03-o_,og-.16-o_,og+.20-o_,-.10,.05,'balken',HO,teil=2.);m=round(w/1.05)
        for i in range(m+1):x=.12+(w-.24)*i/m;M.balken(f.p(x,og-.85,-g+.02),f.p(x,og-.12,-.15),.13,.15,tint=HO,fase=0)
        for x in np.linspace(.14,w-.14,max(4,round(w/1.9)+1))[:-1]:M.balken(f.p(x,og+.18,-.14),f.p(x,og+1.22,-.14),.13,.13,tint=HO)
        M.balken(f.p(0,og+1.25,-.14),f.p(w,og+1.25,-.14),.17,.12,tint=HO*1.1);M.balken(f.p(0,og+.40,-.14),f.p(w,og+.40,-.14),.08,.10,tint=HO);leiste(M,f.p(.05,og+1.31,-.14),f.p(w-.05,og+1.31,-.14),.20,.13,quer=f.w,seg=.7)
        [M.kasten(f,x-.055,x+.055,og+.44,og+1.18,-.165,-.135,'planken',np.array((.62,.50,.42))*M.rng.uniform(.8,1.15),ohne='vV') for x in np.arange(.2,w-.1,.17)]
        for x in (.62,w-.62) if w<9 else (.62,w/2,w-.62):x>w-.7 or M.balken(f.p(x,og+.18,-.62),f.p(x,og+3.35,-.62),.24,.24,tint=HO);[M.balken(f.p(x,og+2.45,-.62),f.p(x+s*.75,og+3.3,-.62),.12,.12,tint=HO) for s in (-1,1) if .7<x+s*.75<w-.7]
        M.balken(f.p(.4,og+3.38,-.62),f.p(w-.4,og+3.38,-.62),.28,.26,tint=HO)
    tr=og+3.5;satteldach(M,B.p(-.1,tr,.1),-B.w,B.u,t+.2,b+.2,4.3,'schindel',(1,.96,.92),ue=1.25,og=(1.,1.),walm=(1,1),holz=HO,schnee=.42,ras=.9,eis=1.6);sp=B.p(b/2,tr+4.55,-t/2);M.dreh(sp,[(.20,-.4),(.14,.1),(.06,.3),(.05,1.5),(0,1.52)],8,'kupfer',(1.05,.52,.32));salzwuerfel(M,F(sp+UP*.75,ein(v3(1,.0,1)),ein(v3(.4,1,-.4))),.24,.24,.24,(1.36,1.22,1.24))
    M.quad(B.p(-.05,tr-.02,-t),B.p(b+.05,tr-.02,-t),B.p(b+.05,tr-.02,0),B.p(-.05,tr-.02,0),'planken',(.50,.42,.36),teil=2.)
    holzschild(M,B.ab(0,0,.10),'GRADIERWERK',b/2,eg+.62,5.2,.62,.52);holzschild(M,R.ab(0,0,.10),'KURPARK',b/2,eg+.62,4.2,.62,.56);aus.update(lampen=[B.p(b/2+s*2.45,2.9,0) for s in (-1,1)]+[R.p(b/2+s*2.45,2.9,0) for s in (-1,1)],innen=lm,steg=X(0,top+.2,0),turm=B.p(b/2,tr+2,-t/2));return aus
def solebecken(M,T,boden,cx=-85.,cz=3.,a=9.5,b=6.5,wy=8.86,rand=9.):
    n=72;W=[2*math.pi*i/n for i in range(n+1)];E=lambda t,k,y:v3(cx+math.cos(t)*(a+k),y,cz+math.sin(t)*(b+k));M.trocken=1.                              # warm: hier bleibt kein Schnee liegen
    pr=[(.95,rand-.25),(.95,rand+.06),(.90,rand+.10),(.12,rand+.10),(.02,rand+.07),(-.02,rand+.0),(-.06,7.55)];haut(M,[[E(t,k,y) for t in W] for k,y in pr],'quader',STEIN*.92,mitte=v3(cx,-40,cz));haut(M,[[E(t,k,y) for t in W] for k,y in ((-.05,7.86),(-1.0,7.84),(-3.4,7.83),(-6.499,7.83))],'putz',(.30,.86,.98),mitte=v3(cx,-40,cz));
    [M.kasten(F(v3(cx+a-.05-i*.42,7.8,cz+1.3),(0,0,-1),UP),0,2.6,0,1.06-i*.26,-.42,.0,'quader',STEIN*1.02,fase=.012,ohne='v') for i in range(4)]        # Stufen auf der Ostseite
    for z in (-1.42,1.42):M.rohr([v3(cx+a+.75,rand+.1,cz+z),v3(cx+a+.75,rand+1.0,cz+z),v3(cx+a+.1,rand+1.0,cz+z),v3(cx+a-1.6,rand-.15,cz+z),v3(cx+a-1.62,7.85,cz+z)],.026,'kupfer',MESS,n=8,extra=BLANK)
    # Solepilz in der Mitte: von seinem Hut laeuft warme Sole
    c=v3(cx-1.6,7.8,cz);M.dreh(c,[(.62,0),(.55,.25),(.26,.55),(.20,1.6),(.26,2.35),(.75,2.72),(1.35,2.80),(1.42,2.88),(1.30,3.02),(.80,3.24),(0,3.34)],28,'kupfer',(1.0,.66,.44),extra=BLANK);M.trocken=0.
    w=T('becken_wasser');w.trocken=1.;haut(w,[[E(t,k,0) for t in W] for k in (-.02,-1.6,-3.4,-5.0,-6.499)],'schnee',(.30,.46,.50),WASSER,mitte=v3(cx,-90,cz));v=T('vor_k4')
    G=[[v3(cx+math.cos(t)*(a-.02)*q,7.92+.16*(1-q**6)+.05*math.sin(5*t+q*4),cz+math.sin(t)*(b-.02)*q) for t in W] for q in (1.,.92,.75,.5,.25,.02)];gitterhaut(v,G)                                   # leer: eine duenne Schneedecke auf dem Boden
    k=T('nach_k4');k.trocken=1.;q=np.random.default_rng(17)                                  # Vorhang aus duennen Wasserfaeden, sie reissen unten in Tropfen auf
    for i in range(46):
        t=2*math.pi*(i+q.uniform(-.3,.3))/46;z=v3(math.cos(t),0,math.sin(t));p=c+z*1.41+UP*2.86;l=q.uniform(1.0,1.78);s_=q.uniform(.009,.017);P=[p+z*(.10*math.sqrt(u))-UP*(l*u) for u in (0,.22,.55,1.)];k.rohr(P,[s_*1.5,s_,s_*.8,s_*.45],'schnee',(.92,1.06,1.10),n=4,extra=FROST)
        if l<1.6:[k.dreh(p+z*(.11+.02*w)-UP*(l+.13+.16*w),[(0,0),(.013,.018),(.010,.04),(0,.058)],5,'schnee',(.95,1.08,1.12),extra=FROST) for w in range(int((1.76-l)/.18)+1)]
    G=[]                                                                                          # Schnee liegt rings um den Beckenrand und deckt die Kante zum Boden zu; an der Treppe ist er weggeschaufelt
    for u,h_ in ((0,-.10),(.10,.05),(.30,.12),(.60,.10),(.85,.02),(1.,-.16)):G.append([E(t,.76+u*(1.35+.30*math.sin(5*t)+.18*math.sin(11*t+1)),rand+.05+h_*(1+.35*math.sin(3*t+2))*(1-.9*math.exp(-(math.sin(t/2)/.09)**2)) if u else rand-.04) for t in W])
    gitterhaut(M,G,'schnee')
    return dict(pilz=c+UP*2.9,mitte=v3(cx,wy,cz))
def solerinne(M,T,P,boden,schritt=3.6,name=None):              # offene Holzrinne auf Boecken; P = (x,z,Hoehe der Rinnensohle)
    P=[v3(x,y,z) for x,z,y in P];h=np.array((.86,.69,.56));S_=T('nach_k4');E_=T('vor_k4');weg=0.;b=.19
    for a,c in zip(P,P[1:]):
        L=np.linalg.norm(c-a);d=(c-a)/L;q=ein(np.cross(d,UP));up=np.cross(q,d);f=F(a-d*.06,d,up);l=L+.12;M.kasten(f,0,l,-.05,0,-b-.04,b+.04,'planken',h*.8,teil=1.4,ohne='');[M.kasten(f,0,l,0,.26,s*b-.022,s*b+.022,'planken',h*(1. if s>0 else .92),teil=1.4,fase=.006) for s in (-1,1)]
        S_.quad(f.p(0,.15,b-.02),f.p(l,.15,b-.02),f.p(l,.15,-b+.02),f.p(0,.15,-b+.02),'schnee',(.40,.42,.42),teil=1.2,extra=WASSER);leiste(E_,f.p(.04,.13,0),f.p(l-.04,.13,0),.34,.18,quer=f.w,seg=.6);[leiste(M,f.p(.03,.265,s*b),f.p(l-.03,.265,s*b),.06,.05,quer=f.w,seg=.7) for s in (-1,1)];ZAPFEN.append((f.p(.1,-.04,b),f.p(l-.1,-.04,b),.7,.8))
        n=max(1,round(L/schritt))
        for i in range(n+(c is P[-1])):                         # Boecke: zwei schraege Beine, Querholz
            p=a+(c-a)*i/n;yb=boden(p[0],p[2]);H=p[1]-yb;s=.30+H*.13
            for e in (-1,1):q0=p+q*e*s;q0[1]=boden(q0[0],q0[2])-.3;M.balken(q0,p+q*e*.20-UP*.06,.15,.15,tint=h*.72,fase=0,hoch=d)
            M.balken(p-q*.36-UP*.12,p+q*.36-UP*.12,.14,.14,tint=h*.75,fase=0)
            for k in ((.5,) if H<3.2 else (.33,.68)):e=.20+(s-.20)*(1-k)*.95;M.balken(p-q*(e+.12)-UP*(H*(1-k)),p+q*(e+.12)-UP*(H*(1-k)),.10,.12,tint=h*.7,fase=0)
            M.kasten(F(p,d,up),-.05,.05,-.07,.30,-b-.075,-b-.02,'eisen',(.45,.42,.4));M.kasten(F(p,d,up),-.05,.05,-.07,.30,b+.02,b+.075,'eisen',(.45,.42,.4))
def liege(M,x,y,z,g):                                           # Liege aus Holzlatten mit Wolldecke
    f=rahmen(x,y,z,g);h=np.array((1.15,.92,.70));[M.balken(f.p(-.9,.30,s*.30),f.p(.35,.30,s*.30),.06,.08,tint=h*.8) for s in (-1,1)];[M.balken(f.p(u,0,s*.30),f.p(u,.30,s*.30),.07,.07,tint=h*.8) for u in (-.8,.3) for s in (-1,1)];[M.kasten(f,u-.045,u+.045,.34,.37,-.36,.36,'planken',h*M.rng.uniform(.88,1.08),ohne='v') for u in np.arange(-.88,.36,.115)];q=F(f.p(.36,.34,0),ein(f.u*.72+UP*.69),ein(UP*.72-f.u*.69));[M.kasten(q,u-.045,u+.045,0,.03,-.36,.36,'planken',h*M.rng.uniform(.88,1.08)) for u in np.arange(.06,.80,.115)];M.trocken=1.;haut(M,[[f.p(u,.385+.02*math.sin(u*9+w*5),w) for w in np.linspace(-.38,.38,5)] for u in np.linspace(-.86,-.15,6)],'putz',(.62,.10,.07),mitte=f.p(-.5,-9,0));M.trocken=0.
