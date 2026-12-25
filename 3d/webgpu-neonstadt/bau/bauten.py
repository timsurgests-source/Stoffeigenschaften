# Haus-Typen fuer Funkenstadt: Stadthaus, Rathaus, Reaktionslabor, Baeckerei, Lehrkueche, Schmiede, Eisdiele, Batteriewerkstatt, Feuerwerksfabrik, Kino
# Jede Funktion bekommt den Frontrahmen B (Ursprung unten links, u nach rechts, v hoch, w nach vorn), Breite b, Tiefe t
from haeuser import *
from ausbau import LEUCHT,LACK,BLANK,FARBE,rahmen,platte,schrift,haut
STROM,STROMGLAS,KOLBEN=11,12,13                 # leuchtet mit der Stadtversorgung (ab Kapitel 3), Glas der Strassenlampen, Glaskolben auf dem Labor
STEIN=(1.12,1.08,1.02);HELL=(1.40,1.34,1.22);EIS=(.42,.44,.50);GOLD=(1.0,.66,.24);KUPFER=(1.0,.50,.28);STAHL=(.62,.64,.68)
A_=lambda *a:np.array(a,float)
def kreis(u,v,r,n=32,a0=0.):return Polygon([(u+r*math.cos(a0+2*math.pi*i/n),v+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)])
def ringflaeche(u,v,r1,r0,n=32):return kreis(u,v,r1,n).difference(kreis(u,v,r0,n))
def wand(M,f,poly,oe,layer,tint,tiefe=.3,raster=1.1,w=0.,leib=None,lt=None):
    o=unary_union(oe) if oe else None;M.flaeche(f,poly.difference(o) if oe else poly,layer,tint,raster=raster,w=w,off=M.off)
    for p in oe:M.leibung(f,p,w,w-tiefe,leib or layer,np.asarray(lt if lt is not None else tint)*.94)
def gesims(M,f,b,y,prof,layer='quader',tint=STEIN,l=0,r=0,teil=2.5):   # prof: (unten, oben, Vorsprung) ab y; l/r = um freie Ecken herumfuehren
    for a,c,w in prof:M.kasten(f,-w*l,b+w*r,y+a,y+c,-.04,w,layer,tint,fase=min(.018,(c-a)*.25),ohne='w',teil=teil)
def zahnschnitt(M,f,b,y,h=.16,w=.12,ab=.36,br=.17,layer='quader',tint=STEIN):
    n=max(2,round(b/ab))
    for i in range(n):u=b*(i+.5)/n;M.kasten(f,u-br/2,u+br/2,y,y+h,-.02,w,layer,tint,ohne='wV')
def fen(M,f,u,v,b,h,st=.16,spr=(2,3),farbe=WEISS,ring='ziegel',rt=(.9,.9,.92),schluss=True,bank='quader',tiefe=.17,licht=None,w=0.):   # Fenster mit Bogen aus Ziegeln und Schlussstein
    f=f.ab(0,0,w) if w else f;fenster(M,f,u,v,b,h,st,tiefe=tiefe,farbe=farbe,spr=spr,bank=bank,licht=licht)
    if ring:
        if st:bogenring(M,f,u,v,b,h,st,ring,rt,breite=.25,vor=.03)
        else:M.kasten(f,u-b/2-.16,u+b/2+.16,v+h,v+h+.24,-.03,.05,ring,rt,fase=.012,ohne='w')
    if schluss:M.kasten(f,u-.10,u+.10,v+h-.05,v+h+.36,-.03,.085,'quader',STEIN,fase=.015,ohne='w')
def gaube(M,f,u,v,w,b=1.05,h=1.35,tiefe=1.7,farbe=WEISS,dl='schiefer',dt=(1,1,1),licht=None):      # Dachgaube mit rundem Dach
    B_=b+.34;g=f.ab(u-B_/2,v,w);R=B_/2+.07;H=h+.22;bo=[(B_/2+R*math.cos(a),H+R*.55*math.sin(a)) for a in np.linspace(0,math.pi,11)];P=Polygon([(0,0),(B_,0),(B_,H)]+bo+[(0,H)]).buffer(0);o=bogen(B_/2,.10,b,h,.22)
    M.flaeche(g,P.difference(o),'lack',farbe,raster=3);M.leibung(g,o,0,-.09,'lack',np.array(farbe)*.85);fenster(M,g,B_/2,.10,b,h,.22,tiefe=.09,farbe=farbe,spr=(2,2),bank=None,licht=licht)
    for s,x in ((1,B_),(-1,0)):a,c=g.p(x,-.4,0),g.p(x,-.4,-tiefe);M.quad(*((a,c,g.p(x,H,-tiefe),g.p(x,H,0)) if s>0 else (c,a,g.p(x,H,0),g.p(x,H,-tiefe))),dl,dt)
    for (x0,y0),(x1,y1) in zip(bo,bo[1:]):M.quad(g.p(x0,y0+.05,.10),g.p(x0,y0+.05,-tiefe),g.p(x1,y1+.05,-tiefe),g.p(x1,y1+.05,.10),'kupfer',(.55,.62,.62));M.quad(g.p(x0,y0-.03,.10),g.p(x0,y0+.05,.10),g.p(x1,y1+.05,.10),g.p(x1,y1-.03,.10),'kupfer',(.6,.66,.66))
def mansarde(M,B,b,t,y,h1=2.7,s1=.95,h2=1.5,gauben=(),dl='schiefer',dt=(1,1,1),wand_='ziegel',wt=(1,1,1),frei=(0,0),farbe=WEISS,hinten=True,schlote=(1,1)):   # steiles Dach vorn und hinten, Brandmauern an den Seiten
    S,N_,R=seiten(B,b,t);w0=.12;L1=math.hypot(h1,s1)
    for f in (B,R):
        o=f.p(0,y,w0);vv=(f.v*h1-f.w*s1)/L1;dach(M,o,f.u,vv,Box(0,0,b,L1),dl,dt,raster=1.5)
        M.kasten(F(f.p(0,y+h1,w0-s1),f.u,f.v),0,b,-.10,.08,-.12,.09,'kupfer',(.62,.68,.68),fase=.03,ohne='uU');L2=math.hypot(h2,t/2-s1+w0);v2=f.v*h2/L2-f.w*(t/2-s1+w0)/L2;dach(M,f.p(0,y+h1,w0-s1),f.u,v2,Box(0,0,b,L2),dl,np.array(dt)*.95,raster=2)
    for u in gauben:gaube(M,B,u,y+.42,-.42*s1/h1+.02,farbe=farbe,dt=dt)
    if hinten:
        for u in gauben[::2]:gaube(M,R,b-u,y+.42,-.42*s1/h1+.02,farbe=farbe,dt=dt)
    d=.24;pr=[(-w0+-.02,y-.3),(-w0-.02,y+.10),(s1-w0-.05,y+h1+.32),(t/2,y+h1+h2+.34),(t-s1+w0+.05,y+h1+.32),(t+w0+.02,y+.10),(t+w0+.02,y-.3)];P=Polygon(pr)
    for i,f in ((0,N_),(1,S)):                    # Brandmauern
        q=Polygon([(t-a,c) for a,c in pr]) if i==0 else P;platte(M,f,q,-d,0. if not frei[i] else .02,wand_,wt,raster=1.6);M.leibung(f,q.buffer(.05,join_style=2),.05,-d-.03,'quader',(.75,.74,.72),aussen=True,offen=[lambda m,e:m[1]<y+.05]);M.flaeche(f,q.buffer(.05,join_style=2).difference(q),'quader',(.75,.74,.72),raster=9,w=.05)
        if schlote[i]:
            for k in (.30,.72)[:schlote[i]]:schornstein(M,B.p(b-.32 if i else .32,y+h1+h2*.55,-t*k),1.75,b=.95,t=.55,layer=wand_,tint=np.array(wt)*.9)
def ladenfront(M,f,u0,u1,h,farbe,text=None,tuer_=None,felder=3,licht=26,schriftfarbe=(1.9,1.5,.7),sockel=.52,gross=.34):   # Schaufenster zwischen gusseisernen Saeulen, Tuer, Schriftband
    fa=np.array(farbe);b=u1-u0;n=felder;x=[u0+.12+(b-.24)*i/n for i in range(n+1)];kb=h-.86;M.kasten(f,u0,u1,kb,h-.10,-.16,.10,'lack',fa,fase=.02,ohne='w');M.kasten(f,u0-.06,u1+.06,h-.10,h+.02,-.1,.24,'lack',fa*.8,fase=.02,ohne='w')
    M.kasten(f,u0+.12,u1-.12,kb+.10,h-.22,.10,.118,'lack',fa*.62,ohne='w')
    if text:schrift(M,f,text,(u0+u1)/2,kb+.33,gross,'putz',schriftfarbe,w=.118,d=.03,font='LiberationSerif-Bold',weit=.12)
    M.quad(f.p(u0,.0,-.30),f.p(u1,.0,-.30),f.p(u1,kb,-.30),f.p(u0,kb,-.30),'lack',fa*.5)
    for i in range(n):
        a,c=x[i]+.10,x[i+1]-.10
        if tuer_==i:
            M.kasten(f,a-.05,c+.05,-.06,.10,-.30,.22,'quader',STEIN,fase=.02,ohne='w');tw=c-a
            for s in ((0,1) if tw>1.5 else (0,)):
                k=tw/2 if tw>1.5 else tw;g=f.ab(a+s*k,.10,-.24);o=Box(.14,.95,k-.14,2.22);M.flaeche(g,Box(.015,0,k-.015,2.36).difference(o),'lack',fa,raster=3);M.leibung(g,o,0,-.03,'lack',fa*.8);M.flaeche(g,o,'putz',(licht/128.,.6,M.rng.random()*2),raster=3,w=-.03,extra=GLAS);M.kasten(g,.16,k-.16,.16,.80,0,.02,'lack',fa*.85,fase=.01,ohne='w')
                M.rohr([g.p(k-.09 if s==0 else .09,1.0,.05),g.p(k-.09 if s==0 else .09,1.42,.05)],.017,'eisen',GOLD,n=6,extra=BLANK)
            M.flaeche(f,Box(a,2.58,c,kb-.08),'putz',(licht/128.,.6,.4),raster=3,w=-.24,extra=GLAS);M.kasten(f,a,c,2.46,2.58,-.27,-.12,'lack',fa,ohne='w')
        else:
            M.kasten(f,a-.06,c+.06,-.1,sockel,-.28,.0,'lack',fa*.9,fase=.015,ohne='wv');M.kasten(f,a+.08,c-.08,.10,sockel-.12,.0,.02,'lack',fa*.75,ohne='w');M.kasten(f,a-.04,c+.04,sockel,sockel+.07,-.28,.05,'quader',STEIN,fase=.012,ohne='w')
            M.flaeche(f,Box(a,sockel+.07,c,2.5),'putz',(licht/128.,.6,M.rng.random()*2),raster=3,w=-.20,extra=GLAS);M.flaeche(f,Box(a,2.58,c,kb-.08),'putz',(licht/128.,.6,.4),raster=3,w=-.20,extra=GLAS);M.kasten(f,a,c,2.5,2.58,-.22,-.10,'lack',fa,ohne='w')
            m=(a+c)/2;M.kasten(f,m-.02,m+.02,2.58,kb-.08,-.2,-.15,'lack',fa,ohne='wvV')
        for q,s in ((a,-1),(c,1)):M.kasten(f,min(q,q+s*.05),max(q,q+s*.05),sockel*.0,kb-.06,-.26,-.06,'lack',fa,ohne='wvV')
    for q in x:M.dreh(f.p(q,0,-.02),[(.13,-.1),(.13,.22),(.095,.28),(.075,.34),(.065,kb-.42),(.08,kb-.36),(.075,kb-.30),(.125,kb-.10),(.14,kb-.02)],10,'lack',fa*.9)
def markise(M,f,u0,u1,v,aus=1.35,fall=.72,farben=((1.5,.16,.10),(1.7,1.62,1.5)),streifen=.42,w=.12):   # gestreiftes Tuch mit Zackenrand
    n=max(3,round((u1-u0)/streifen));k=4;sa=lambda q:-.05*math.sin(math.pi*q)
    for i in range(n):
        a,c=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n;t=np.array(farben[i%2])
        for q in range(k):
            p0,p1=q/k,(q+1)/k;H=lambda s:v-fall*s+sa(s);P=[f.p(a,H(p1),w+aus*p1),f.p(c,H(p1),w+aus*p1),f.p(c,H(p0),w+aus*p0),f.p(a,H(p0),w+aus*p0)];M.quad(*P,'putz',t*.62);M.quad(*P[::-1],'putz',t*.40)
        y=v-fall;P=[f.p(a,y-.22,w+aus),f.p((a+c)/2,y-.30,w+aus),f.p(c,y-.22,w+aus),f.p(c,y,w+aus),f.p(a,y,w+aus)];U=[(0,0)]*5;M.add(P,f.w,U,[0,1,2,0,2,3,0,3,4],'putz',t*.62);M.add(P,-f.w,U,[0,2,1,0,3,2,0,4,3],'putz',t*.40)
    for u in (u0+.05,u1-.05):M.rohr([f.p(u,v-fall-.02,w+aus-.02),f.p(u,v-fall-.10,w)],.018,'eisen',EIS,n=5);q=[f.p(u,v-fall-.2,w),f.p(u,v-fall-.0,w+aus),f.p(u,v-fall+.02,w+aus),f.p(u,v,w)];q=q if u<(u0+u1)/2 else q[::-1];M.quad(*q,'putz',np.array(farben[0])*.5);M.quad(*q[::-1],'putz',np.array(farben[0])*.34)
def leuchtschrift(M,f,text,u,v,h,farbe,w=.10,extra=STROM,font='LiberationSans-Bold',weit=.16,platte_=None):   # Neonbuchstaben auf Abstandshaltern: dunkler Koerper, leuchtende Roehre vorn
    if platte_ is not None:
        from ausbau import glyphe;br=sum(glyphe(c,font)[1]+weit for c in text)*h;M.kasten(f,u-br/2-.18,u+br/2+.18,v-h*.78,v+h*.78,w-.10,w-.02,'lack',platte_,fase=.02)
    schrift(M,f,text,u,v,h,'lack',(.10,.10,.12),w=w,d=.05,font=font,weit=weit);schrift(M,f,text,u,v,h*.97,'putz',farbe,w=w+.05,d=.006,extra=extra,font=font,weit=weit+.026)
# ---------- Stadthaus der Gruenderzeit ----------
def wandbild(M,f,u0,u1,v0,v1,art):              # verwittertes Werbebild auf einer Brandmauer
    b,h=u1-u0,v1-v0;c=(u0+u1)/2;k='putz_alt';R_=Box(u0,v0,u1,v1);SE='LiberationSerif-Bold';SA='LiberationSans-Bold'
    gr,ra,he={'licht':((.10,.16,.36),(1.5,1.15,.42),(1.9,1.55,.75)),'brause':((.16,.62,.60),(1.7,1.5,1.1),(1.9,1.8,1.5)),'birne':((.42,.09,.08),(1.6,1.25,.55),(1.9,1.6,.9))}[art];g=lambda p,t,w:M.flaeche(f,p.intersection(R_),k,t,raster=2.,w=w)
    g(R_,ra,.012);g(R_.buffer(-.16,join_style=2),gr,.024);I_=R_.buffer(-.16,join_style=2)
    if art=='licht':
        o=(u0+b*.10,v0+h*.30);[g(Polygon([o,(o[0]+99*math.cos(a),o[1]+99*math.sin(a)),(o[0]+99*math.cos(a+.085),o[1]+99*math.sin(a+.085))]).intersection(I_),(.42,.40,.50),.036) for a in (.10,.34,.58,.82,1.06)];g(kreis(*o,h*.10,24),he,.048);g(kreis(*o,h*.05,18),gr,.060)
        schrift(M,f,'FUNKEN',c+b*.06,v0+h*.74,h*.20,k,he,w=.046,d=.004,font=SE,weit=.12);schrift(M,f,'LICHTSPIELE',c+b*.06,v0+h*.47,h*.145,k,he,w=.046,d=.004,font=SE,weit=.10)
        g(Box(u0+.3,v0+.30,u1-.3,v0+.30+h*.15),(.03,.03,.04),.040);n=int((b-.6)/.62);[g(Box(u0+.40+i*.62,v0+.36+h*.02,u0+.88+i*.62,v0+.24+h*.13),(1.2,1.05,.7) if i%3 else (.9,.5,.2),.052) for i in range(n)]
    elif art=='brause':
        x=u0+b*.21;fl=Polygon([(x-.17*h,v0+h*.08),(x+.17*h,v0+h*.08),(x+.17*h,v0+h*.52),(x+.06*h,v0+h*.72),(x+.06*h,v0+h*.90),(x-.06*h,v0+h*.90),(x-.06*h,v0+h*.72),(x-.17*h,v0+h*.52)]).buffer(.05);[g(Polygon([(x,v0+h*.45),(x+99*math.cos(a),v0+h*.45+99*math.sin(a)),(x+99*math.cos(a+.13),v0+h*.45+99*math.sin(a+.13))]).intersection(I_),(.24,.78,.74),.036) for a in np.arange(12)*math.pi/6]
        g(fl.buffer(.07),ra,.048);g(fl,(1.5,.62,.12),.060);g(Box(x-.17*h,v0+h*.22,x+.17*h,v0+h*.44),he,.072);platte(M,f,blitz(x,v0+h*.33,h*.09),.072,.084,k,(.9,.12,.08),rueck=False);r=np.random.default_rng(4);[g(kreis(x+r.uniform(-.13,.13)*h,v0+h*r.uniform(.46,.66),r.uniform(.03,.07),9),he,.072) for _ in range(12)]
        schrift(M,f,'VOLTA',c+b*.15,v0+h*.73,h*.165,k,he,w=.046,d=.004,font=SA,weit=.08);schrift(M,f,'BRAUSE',c+b*.15,v0+h*.48,h*.165,k,he,w=.046,d=.004,font=SA,weit=.08);schrift(M,f,'PRICKELT!',c+b*.15,v0+h*.22,h*.115,k,(1.5,.95,.25),w=.046,d=.004,font=SA,weit=.10)
    else:
        x,y=c,v0+h*.52;[g(Polygon([(x,y),(x+99*math.cos(a),y+99*math.sin(a)),(x+99*math.cos(a+.17),y+99*math.sin(a+.17))]).intersection(I_),(.60,.17,.12),.036) for a in np.arange(9)*math.pi/4.5];g(kreis(x,y+h*.06,h*.165,28).union(Box(x-h*.075,y-h*.16,x+h*.075,y)),he,.048);[g(Box(x-h*.07,y-h*(.19+.035*i),x+h*.07,y-h*(.17+.035*i)),(.8,.7,.6),.048) for i in range(3)];platte(M,f,blitz(x,y+h*.05,h*.10),.048,.060,k,(1.6,.55,.08),rueck=False)
        schrift(M,f,'GLÜHBIRNEN',c,v0+h*.87,h*.10,k,he,w=.046,d=.004,font=SE,weit=.10);schrift(M,f,'AUS FUNKENSTADT',c,v0+h*.13,h*.07,k,he,w=.046,d=.004,font=SE,weit=.10)
def stadthaus(M,B,b,t,og=2,ton=None,farbe=None,frei=(0,0),laden=None,ladenfarbe=(.16,.34,.30),dachton=(1,1,1),tuer_=None,erker=False,putzig=False,schlote=(1,1),markise_=None,licht=None,bild=(None,None),rohr=None):
    r=M.rng;ru=b-.14 if rohr is None else rohr;st='ziegel' if not putzig else 'putz';tw=np.array(ton if ton is not None else (1,1,1))*r.uniform(.94,1.06);rf=WEISS if farbe is None else farbe;M.off=tuple(r.random(2)*4);S,N_,R=seiten(B,b,t);eg,hg=4.05,3.25;tr=eg+og*hg+.30;n=max(2,round((b-.9)/2.25));X=[.75+(b-1.5)*(i+.5)/n for i in range(n)]
    nf=max(2,round(b/2.6));ladenfront(M,B,.36,b-.36,eg-.25,ladenfarbe,laden,tuer_=(tuer_ if tuer_ is not None else int(r.integers(nf))),felder=nf)
    for u0,u1 in ((-.01 if frei[0] else 0,.36),(b-.36,b+(.01 if frei[1] else 0))):M.kasten(B,u0,u1,-.5,eg-.10,-.32,.06,'quader',STEIN,fase=.02,ohne='wv',teil=1.3)
    if markise_ is not None:markise(M,B,.5,b-.5,eg-1.05,farben=markise_)
    oe=[];F_=[]
    for g in range(og):
        for i,u in enumerate(X):
            if erker and i==n//2:continue
            h=2.05 if g<og-1 or og==1 else 1.9;F_.append((u,eg+.72+hg*g,1.12,h,.20 if g%2==0 else .56));oe.append(bogen(*F_[-1],10))
    wand(M,B,Box(0,eg-.42,b,tr),oe,st,tw,leib=st)
    for q in F_:fen(M,B,*q[:4],q[4],farbe=rf,ring=st if st=='ziegel' else 'quader',rt=tw*.82 if st=='ziegel' else STEIN,licht=licht)
    gesims(M,B,b,eg,((-.12,.0,.10),(.0,.14,.20),(.14,.20,.13)),l=frei[0],r=frei[1])
    for g in range(1,og):gesims(M,B,b,eg+hg*g+.10,((0,.12,.07),(.12,.18,.11)),l=frei[0],r=frei[1])
    for u0 in (0,b-.42):M.kasten(B,u0,u0+.42,eg+.2,tr-.4,-.02,.075,st,tw*.9,ohne='wvV',teil=1.6)
    gesims(M,B,b,tr,((-.52,-.40,.09),(-.12,.02,.26),(.02,.16,.36),(.16,.24,.30)),l=frei[0],r=frei[1]);zahnschnitt(M,B,b,tr-.32,h=.20,w=.20)
    if erker:                                    # Erker aus Holz ueber zwei Stockwerke
        u=X[n//2];e=B.ab(u-1.05,eg+.35,0);he=hg*og-.75;P=[(0,0),(.55,.75),(1.55,.75),(2.1,0)]
        for (a,wa),(c,wc) in zip(P,P[1:]):
            q=F(e.p(a,0,wa),e.u*(c-a)+e.w*(wc-wa),e.v);L=math.hypot(c-a,wc-wa);oo=[Box(.13,.75+hg*g,L-.13,2.55+hg*g) for g in range(og)];M.flaeche(q,Box(0,0,L,he).difference(unary_union(oo)),'lack',ladenfarbe,raster=2)
            for g,o_ in enumerate(oo):fenster(M,q,L/2,.75+hg*g,L-.26,1.8,None,tiefe=.05,farbe=rf,spr=(2 if L>.95 else 1,3),bank=None);M.kasten(q,.10,L-.10,.12+hg*g,.62+hg*g,0,.025,'lack',np.array(ladenfarbe)*.8,ohne='w')
            M.kasten(q,-.04,L+.04,he,he+.14,-.1,.10,'lack',np.array(ladenfarbe)*.85,fase=.02);M.quad(q.p(-.03,he+.14,.08),q.p(L+.03,he+.14,.08),e.p(1.55,he+.62,.0),e.p(.55,he+.62,.0),'kupfer',(.6,.68,.66));M.quad(e.p(1.4,-.42,0),q.p(L,0,0),q.p(0,0,0),e.p(.7,-.42,0),'lack',np.array(ladenfarbe)*.7)
    mansarde(M,B,b,t,tr+.12,gauben=[x for i,x in enumerate(X)] if n<4 else X[::2]+([X[-1]] if n%2==0 else []),dt=dachton,wand_=st,wt=tw*.95,frei=frei,farbe=rf,schlote=schlote)
    for i,f in ((0,N_),(1,S)):
        oe=[];fl=[]
        if frei[i]:
            fl=[(t*q,eg+.72+hg*g,1.0,1.8,.18) for g in range(og) for q in (.27,.68)] if not bild[i] else [];oe=[bogen(*x) for x in fl]
            for x in fl:fen(M,f,*x[:4],x[4],farbe=rf,ring=st if st=='ziegel' else 'quader',rt=tw*.82,schluss=False)
            M.kasten(f,0,t,-.5,.75,-.05,.07,'feldstein',(1.1,1.08,1.05),fase=.02,ohne='wv',teil=1.6)
        wand(M,f,Box(0,-.4,t,tr+.1),oe,st,tw*.96,raster=1.5 if frei[i] else 2.4)
        if bild[i]:wandbild(M,f,.9,t-.9,eg+.55,min(tr-.9,eg+.55+(t-1.8)*.68),bild[i])
    fl=[(b*q,.9+3.2*g,1.0,1.7,.18) for g in range(og+1) for q in ((.25,.75) if b<9 else (.2,.5,.8))];wand(M,R,Box(0,-.4,b,tr+.1),[bogen(*x) for x in fl],st,tw*.95,raster=1.6)
    for x in fl:fen(M,R,*x[:4],x[4],farbe=rf,ring=st if st=='ziegel' else 'quader',rt=tw*.8,schluss=False)
    gesims(M,R,b,tr,((-.12,.10,.14),),tint=STEIN);M.rohr([B.p(ru,tr-.55,.16),B.p(ru,eg+.4,.13),B.p(ru,.3,.13)],.05,'kupfer',(.45,.52,.52),n=6)
    return tr
# ---------- Bausteine fuer die grossen Haeuser ----------
def walmdach(M,B,b,t,y,h,platt=(0.,0.),ue=.45,layer='kupfer',tint=(1,1,1),falz=.0,raster=1.6):   # Walmdach mit ebener Mitte platt=(Breite,Tiefe), Rueckgabe Hoehe
    pb,pt=platt;e=[B.p(-ue,y,ue),B.p(b+ue,y,ue),B.p(b+ue,y,-t-ue),B.p(-ue,y,-t-ue)];o=[B.p(b/2-pb/2,y+h,-t/2+pt/2),B.p(b/2+pb/2,y+h,-t/2+pt/2),B.p(b/2+pb/2,y+h,-t/2-pt/2),B.p(b/2-pb/2,y+h,-t/2-pt/2)]
    for i in range(4):
        a,c,d,g=e[i],e[(i+1)%4],o[(i+1)%4],o[i];u=ein(c-a);L=np.linalg.norm(c-a);x0,x1=(g-a)@u,(d-a)@u;v=(g-a)-u*x0;H=np.linalg.norm(v);f=F(a,u,v);P=Polygon([(0,0),(L,0),(x1,H)]+([(x0,H)] if x1-x0>.05 else []));M.flaeche(f,P,layer,tint,raster=raster,off=tuple(M.rng.random(2)*3))
        if falz:
            for q in np.arange(falz/2,L,falz):
                ho=H*min(1.,q/max(x0,1e-6),(L-q)/max(L-x1,1e-6)) if q<x0 or q>x1 else H
                if ho>.25:M.kasten(f,q-.022,q+.022,0,ho-.03,0,.055,layer,np.array(tint)*.9,ohne='wvV',teil=0)
        M.kasten(f,0,L,-.05,.07,-.16,.02,layer,np.array(tint)*.8,fase=.02)
        M.rohr([a,g],.075,layer,np.array(tint)*.85,n=6)
    if pb*pt>0:M.quad(o[0],o[1],o[2],o[3],layer,np.array(tint)*.8,teil=2)
    return y+h
def saeule(M,p,h,r,layer='putz',tint=HELL,n=18):
    p=np.asarray(p,float);M.dreh(p,[(r*1.42,0),(r*1.42,.16),(r*1.2,.20),(r*1.24,.30),(r*1.02,.38),(r*1.0,h*.35),(r*.86,h-.52),(r*.94,h-.48),(r*.90,h-.42),(r*1.22,h-.22),(r*1.30,h-.20)],n,layer,tint);f=F(p,(1,0,0),(0,1,0));k=r*1.42;M.kasten(f,-k,k,h-.20,h,-k,k,layer,tint,fase=.02)
def zifferblatt(M,f,u,v,r,stunde=8.62,extra=STROM):
    M.dreh(f.p(u,v,0),[(r*1.13,0),(r*1.13,.10),(r*1.03,.14),(r,.09)],36,'lack',GOLD,achse=f.w,extra=BLANK);M.flaeche(f,kreis(u,v,r,36),'putz',(1.35,1.15,.78),raster=9,w=.085,extra=extra)
    for i in range(12):a=i*math.pi/6;q=F(f.p(u+math.sin(a)*r*.84,v+math.cos(a)*r*.84,.09),f.u*math.cos(a)-f.v*math.sin(a),f.v*math.cos(a)+f.u*math.sin(a));M.kasten(q,-r*.022*(2 if i%3==0 else 1),r*.022*(2 if i%3==0 else 1),-r*.10,r*.08,0,.012,'lack',(.05,.05,.06),ohne='w')
    for a,l,br in ((stunde/12*2*math.pi,.52,.045),(stunde%1*2*math.pi,.80,.030)):q=F(f.p(u,v,.105),f.u*math.cos(a)-f.v*math.sin(a),f.v*math.cos(a)+f.u*math.sin(a));M.kasten(q,-r*br,r*br,-r*.14,r*l,0,.012,'lack',(.04,.04,.05),ohne='w')
def stufen(M,f,u0,u1,n,hh=.16,tt=.34,layer='quader',tint=STEIN,rund=False):       # Stufen vor der Front, oberste schliesst an w=0 an
    for i in range(n):M.kasten(f,u0-(n-1-i)*tt*(1 if rund else 0),u1+(n-1-i)*tt*(1 if rund else 0),-.4,(i+1)*hh,-.05,(n-i)*tt,layer,np.array(tint)*M.rng.uniform(.93,1.04),fase=.02,ohne='wv',teil=1.6)
# ---------- Rathaus: weisse Saeulen, gruenes Kupferdach, Uhrtuermchen mit Fahne ----------
def rathaus(M,B,b,t,**k):
    M.off=(1.3,.4);S,N_,R=seiten(B,b,t);p=A_(1.26,1.21,1.11);tr=9.6;so=.96;kf=(.62,.80,.74);uo=b/2-5.7,b/2+5.7
    xs=[1.9,4.3];xs=xs+[b-x for x in xs[::-1]]
    fl=[(x,so+.75,1.35,2.75,.675,(2,4)) for x in xs]+[(x,so+4.75,1.35,2.2,None,(2,3)) for x in xs]+[(b/2+q,so+.75,1.35,2.75,.675,(2,4)) for q in (-3.9,3.9)]+[(b/2+q,so+4.95,1.35,2.0,None,(2,3)) for q in (-3.9,-1.95+.0,0,1.95,3.9)]
    to=bogen(b/2,so,2.3,3.75,1.15,14);oe=[bogen(*q[:5],10) for q in fl]+[to];wand(M,B,Box(0,so-.1,b,tr),oe,'putz',p,raster=1.1)
    for q in fl:
        fenster(M,B,*q[:5],spr=q[5],farbe=(.55,.50,.45),bank='quader')
        if q[4]:bogenring(M,B,*q[:5],'quader',STEIN,breite=.24,vor=.05);M.kasten(B,q[0]-.13,q[0]+.13,q[1]+q[3]-.06,q[1]+q[3]+.34,-.02,.10,'quader',STEIN,fase=.02,ohne='w')
        else:M.kasten(B,q[0]-.92,q[0]+.92,q[1]+q[3]+.06,q[1]+q[3]+.22,-.03,.18,'quader',STEIN,fase=.02,ohne='w');M.flaeche(B,Polygon([(q[0]-.86,q[1]+q[3]+.22),(q[0]+.86,q[1]+q[3]+.22),(q[0],q[1]+q[3]+.62)]),'quader',STEIN,raster=9,w=.08);M.leibung(B,Polygon([(q[0]-.86,q[1]+q[3]+.22),(q[0]+.86,q[1]+q[3]+.22),(q[0],q[1]+q[3]+.62)]),.08,0,'quader',STEIN,aussen=True)
    tuer(M,B,b/2,so,2.3,3.75,1.15,tiefe=.30,layer='planken',tint=(1.5,.75,.55));bogenring(M,B,b/2,so,2.3,3.75,1.15,'quader',STEIN,breite=.32,vor=.07)
    for f,l in ((S,t),(N_,t),(R,b)):
        n=5 if l==t else 8;fl=[(l*(i+.5)/n,so+.75,1.3,2.6,.65,(2,4)) for i in range(n)]+[(l*(i+.5)/n,so+4.95,1.3,2.0,None,(2,3)) for i in range(n)];wand(M,f,Box(0,so-.1,l,tr),[bogen(*q[:5],8) for q in fl],'putz',p*.97,raster=1.4)
        for q in fl:fenster(M,f,*q[:5],spr=q[5],farbe=(.55,.50,.45))
    for f,l,fr in ((B,b,0),(S,t,0),(N_,t,0),(R,b,0)):
        M.kasten(f,-.10,l+.10,-.5,so+.012,-.05,.10,'quader',A_(*STEIN)*.95,fase=.03,ohne='wv',teil=1.6)
        for u0 in (-.05,l-.85):M.kasten(f,u0,u0+.9,so,tr-.7,-.03,.09,'quader',STEIN,fase=.015,ohne='wvV',teil=1.6)
        gesims(M,f,l,so+4.05,((0,.16,.08),(.16,.26,.13)),l=1,r=1);gesims(M,f,l,tr-.7,((0,.30,.10),(.52,.64,.42),(.64,.78,.52)),l=1,r=1);zahnschnitt(M,f,l,tr-.40,h=.22,w=.30,ab=.42,br=.2)
    # Portikus mit sechs Saeulen
    P=B.ab(uo[0],0,0);pb=uo[1]-uo[0];pt=3.0;M.kasten(P,-.15,pb+.15,-.5,so,0,pt+.2,'quader',STEIN,fase=.03,ohne='wv',teil=1.5);stufen(M,P.ab(0,0,pt+.2),.4,pb-.4,6,hh=so/6,tt=.33)
    for s in (0,1):M.kasten(P.ab(0,0,pt+.2),-.15 if s==0 else pb-.45,.45 if s==0 else pb+.15,-.5,so+.05,-.02,2.2,'quader',STEIN,fase=.03,ohne='wv',teil=1.4)
    hs_=7.05
    for i in range(6):saeule(M,P.p(.55+(pb-1.1)*i/5,so,pt-.45),hs_,.40)
    for i in (0,5):M.kasten(P,.55+(pb-1.1)*i/5-.36,.55+(pb-1.1)*i/5+.36,so,so+hs_,-.02,.16,'putz',HELL,fase=.02,ohne='wv')
    y=so+hs_;gesims(M,P.ab(0,0,pt-.02),pb,y,((0,.55,.0),),layer='putz',tint=HELL)
    for a,c,w in ((.0,.62,.06),(.62,.74,.30),(.74,.90,.42)):M.kasten(P,-w,pb+w,y+a,y+c,-.02,pt+w,'putz' if a==0 else 'quader',HELL if a==0 else STEIN,fase=.02,ohne='w',teil=2.5)
    zahnschnitt(M,P.ab(0,0,pt+.06),pb,y+.42,h=.18,w=.16,ab=.40,br=.2);M.flaeche(F(P.p(0,y-.015,0),P.u,P.w),Box(0,0,pb,pt),'putz',p*.95,raster=1.5)
    if 1:
        q=P.ab(0,y+.90,pt);tp=Polygon([(-.1,0),(pb+.1,0),(pb/2,2.45)]);M.flaeche(q,tp,'putz',p*1.03,raster=1.2,w=-.12)
        for s in (0,1):a,c=(q.p(-.45,-.02,.10),q.p(pb/2,2.72,.10)) if s==0 else (q.p(pb/2,2.72,.10),q.p(pb+.45,-.02,.10));d=ein(c-a);g=F(a,d,ein(q.v-d*(q.v@d)),q.w);L=np.linalg.norm(c-a);M.kasten(g,0,L,0,.22,-.35,.30,'quader',STEIN,fase=.02,teil=2.2);M.kasten(g,0,L,-.16,0,-.3,.14,'quader',A_(*STEIN)*.95,ohne='w',teil=2.2)
        for s in (-1,1):a=q.p(pb/2+s*(pb/2+.55),.10,.40);c=q.p(pb/2,2.98,.40);d=c-a;P4=[a,c,c-q.w*(pt+3.2),a-q.w*(pt+.4)];M.quad(*(P4 if s<0 else [P4[1],P4[0],P4[3],P4[2]]),'kupfer',kf,teil=1.6)
        M.dreh(q.p(pb/2,1.02,-.12),[(.78,0),(.78,.10),(.68,.15),(.66,.08),(0,.08)],32,'lack',GOLD,achse=q.w,extra=BLANK)       # Stadtwappen: Funke im Ring
        st=Polygon([(pb/2+r*math.sin(a),1.02+r*math.cos(a)) for i in range(16) for a,r in ((i*math.pi/8,.56 if i%2==0 else .20),)]);platte(M,q,st,-.05,.03,'lack',GOLD,extra=BLANK,rueck=False)
    # Dach mit Falzen, Uhrturm
    y=walmdach(M,B,b,t,tr+.10,3.3,(8.,3.),ue=.55,tint=kf,falz=.62);T=B.ab(b/2,0,-t/2);g0=y-2.2;c=2.3
    for i,s in enumerate((0,90,180,270)):
        a=math.radians(s);f=F(T.p(0,0,0)+(T.u*math.sin(a)+T.w*math.cos(a))*c-(T.u*math.cos(a)-T.w*math.sin(a))*c,T.u*math.cos(a)-T.w*math.sin(a),T.v);M.flaeche(f,Box(0,g0,2*c,y+3.6),'putz',p,raster=1.2)
        for u0 in (0,2*c-.5):M.kasten(f,u0-(.06 if u0==0 else 0),u0+.5+(.06 if u0 else 0),g0,y+3.4,-.02,.08,'quader',STEIN,fase=.015,ohne='wvV',teil=1.6)
        zifferblatt(M,f,c,y+2.05,1.05);gesims(M,f,2*c,y+3.4,((0,.14,.12),(.14,.30,.34),(.30,.40,.42)),l=1,r=1)
        o=bogen(c,y+4.15,1.9,2.6,.95,12);wand(M,f.ab(0,0,-.35),Box(.35,y+3.75,2*c-.35,y+7.2),[o],'putz',p,tiefe=.4,raster=1.4);M.flaeche(f.ab(0,0,-.75),Box(.75,y+3.75,2*c-.75,y+7.2).difference(o),'putz',p*.9,raster=1.6,rueck=True);bogenring(M,f.ab(0,0,-.35),c,y+4.15,1.9,2.6,.95,'quader',STEIN,breite=.22,vor=.05);gesims(M,f.ab(.35,0,-.35),2*c-.7,y+7.0,((0,.16,.14),(.16,.30,.32)),l=1,r=1)
        for k_ in range(9):u=c-.84+k_*.21;M.dreh(f.p(u,y+4.15,-.55),[(.05,0),(.07,.25),(.04,.6),(.05,.78)],6,'putz',HELL)
        M.kasten(f,c-.95,c+.95,y+4.93,y+5.03,-.64,-.46,'quader',STEIN)
    M.quad(T.p(-c,y+3.78,c),T.p(c,y+3.78,c),T.p(c,y+3.78,-c),T.p(-c,y+3.78,-c),'kupfer',kf);M.dreh(T.p(0,y+4.3,0),[(.10,1.7),(.16,1.68),(.45,1.2),(.60,.45),(.72,.10),(.76,0)][::-1],16,'lack',GOLD,extra=BLANK)      # Glocke
    M.quad(T.p(-c+.4,y+6.95,-c+.4),T.p(c-.4,y+6.95,-c+.4),T.p(c-.4,y+6.95,c-.4),T.p(-c+.4,y+6.95,c-.4),'putz',p*.8)
    yk=y+7.3;M.dreh(T.p(0,yk,0),[(2.28,-.02),(2.32,.08),(2.12,.30),(2.05,.85),(1.80,1.55),(1.32,2.15),(.72,2.55),(.42,2.70),(.40,2.80)],16,'kupfer',kf,umf=9.)
    for i in range(8):a=i*math.pi/4+math.pi/8;q=T.u*math.cos(a)+T.w*math.sin(a);M.rohr([T.p(0,yk,0)+q*r+T.v*h_ for r,h_ in ((2.14,.30),(2.07,.85),(1.82,1.55),(1.34,2.15),(.74,2.55))],.045,'kupfer',A_(*kf)*.8,n=5)
    M.dreh(T.p(0,yk+2.75,0),[(.44,0),(.46,.12),(.30,.18),(.30,.75),(.42,.80),(.34,1.02),(.10,1.28),(.05,1.34)],12,'kupfer',kf);yf=yk+4.0;M.dreh(T.p(0,yf,0),[(.05,0),(.035,3.4),(0,3.42)],8,'eisen',(2.2,2.2,2.3));M.dreh(T.p(0,yf+3.38,0),[(0,0),(.10,.05),(.13,.13),(.10,.21),(0,.26)],10,'lack',GOLD,extra=BLANK)
    fg=F(T.p(0,yf+2.05,0),ein(T.u*.92+T.w*.38),T.v);n=12;G=lambda i,h_,s=1:fg.p(.04+i*.17,h_-.018*i,.10*math.sin(i*.95)*min(1,i/4))
    for i in range(n):
        for v0,v1,fa in ((0,.42,(.12,.30,.62)),(.42,.84,(1.5,.95,.12)),(.84,1.26,(.12,.30,.62))):M.quad(G(i,v0),G(i+1,v0),G(i+1,v1),G(i,v1),'putz',fa);M.quad(G(i+1,v0),G(i,v0),G(i,v1),G(i+1,v1),'putz',fa)
    schrift(M,B.ab(0,0,pt+.06),'RATHAUS',b/2,so+hs_+.30,.36,'lack',GOLD,w=.0,d=.03,extra=BLANK,weit=.35);return yk
# ---------- Reaktionslabor: Kupferdach mit riesigem Rundkolben ----------
def labor(M,B,b,t,**k):
    M.off=(.6,1.9);S,N_,R=seiten(B,b,t);st='ziegel2';tw=A_(1.35,1.12,1.02);tr=7.6;so=.72;kf=(1.70,.60,.62);xb=b/2
    fl=[(x,so+.85,2.15,4.55,1.075,(4,6)) for x in (2.05,5.0,b-5.0,b-2.05)];wand(M,B,Box(0,so-.1,b,tr),[bogen(*q[:5],14) for q in fl]+[Box(xb-1.9,-.2,xb+1.9,6.0)],st,tw)
    for q in fl:fen(M,B,*q[:5],farbe=(.16,.20,.22),spr=q[5],ring='quader',rt=STEIN,tiefe=.22);M.kasten(B,q[0]-1.08,q[0]+1.08,q[1]+3.42,q[1]+3.52,-.22,-.13,'lack',(.16,.20,.22),ohne='w')
    for f,l in ((S,t),(N_,t),(R,b)):
        n=4 if l==t else 6;fl=[(l*(i+.5)/n,so+.85,1.9,4.4,.95,(4,6)) for i in range(n)];wand(M,f,Box(0,so-.1,l,tr),[bogen(*q[:5],12) for q in fl],st,tw,raster=1.4)
        for q in fl:fen(M,f,*q[:5],farbe=(.16,.20,.22),spr=q[5],ring='quader',rt=STEIN,tiefe=.22,schluss=f is not R)
    for f,l in ((B,b),(S,t),(N_,t),(R,b)):
        M.kasten(f,-.10,l+.10,-.5,so,-.05,.12,'feldstein',(1.15,1.12,1.08),fase=.03,ohne='wv',teil=1.5);n=4 if l==t else 6;xs=[0,3.55,6.45,b-6.45,b-3.55,b] if f is B else [l*i/n for i in range(n+1)]
        for x in xs:u0=min(max(x-.32,-.10),l-.54);M.kasten(f,u0,u0+.64,so,tr-.75,-.02,.13,st,tw*.88,ohne='wvV',teil=1.6);M.kasten(f,u0-.05,u0+.69,tr-.78,tr-.60,-.02,.18,'quader',STEIN,fase=.015,ohne='w')
        gesims(M,f,l,tr-.60,((0,.22,.12),(.46,.58,.40),(.58,.74,.50)),l=1,r=1);zahnschnitt(M,f,l,tr-.38,h=.24,w=.28,ab=.40,br=.2)
    # Eingang: vorgezogener Portalbau mit Schriftband
    P=B.ab(xb-2.45,0,1.05);pb=4.9;ph=6.3;to=bogen(pb/2,.62,2.5,3.6,1.25,16);Sp,Np,_=seiten(P,pb,1.05);wand(M,P,Polygon([(0,-.4),(pb,-.4),(pb,ph),(pb/2,ph+1.35),(0,ph)]),[to],st,tw,tiefe=.42,raster=1.1)
    for f in (Sp,Np):M.flaeche(f,Box(0,-.4,1.05,ph),st,tw,raster=1.4,off=M.off);M.kasten(f,0,1.05,-.5,so,-.05,.10,'feldstein',(1.15,1.12,1.08),fase=.02,ohne='wv')
    for a,c in ((0,1.2),(3.7,pb)):M.kasten(P,a-.08,c+.08,-.5,so,-.05,.10,'feldstein',(1.15,1.12,1.08),fase=.02,ohne='wv')
    tuer(M,P,pb/2,.62,2.5,3.6,1.25,tiefe=.42,layer='lack',tint=(.10,.42,.44));bogenring(M,P,pb/2,.62,2.5,3.6,1.25,'quader',STEIN,breite=.34,vor=.08);M.kasten(P,pb/2-.16,pb/2+.16,4.15,4.62,-.02,.16,'quader',STEIN,fase=.02,ohne='w');stufen(M,P,pb/2-1.5,pb/2+1.5,4,hh=.158,tt=.33)
    for s in (-1,1):o=pb/2+s*.63;M.flaeche(P,Box(o-.38,1.75,o+.38,2.85),'putz',(.12,.6,.5),raster=9,w=-.40,extra=GLAS)
    M.kasten(P,.18,pb-.18,4.86,5.62,-.02,.07,'lack',(.08,.20,.22),fase=.015,ohne='w');schrift(M,P,'REAKTIONSLABOR',pb/2,5.24,.30,'lack',GOLD,w=.07,d=.03,extra=BLANK,weit=.10)
    for s in (0,1):
        a,c=(P.p(-.30,ph-.20,.02),P.p(pb/2,ph+1.55,.02)) if s==0 else (P.p(pb/2,ph+1.55,.02),P.p(pb+.30,ph-.20,.02));d=ein(c-a);g=F(a,d,ein(P.v-d*(P.v@d)),P.w);L=np.linalg.norm(c-a);M.kasten(g,0,L,0,.18,-1.6,.22,'kupfer',kf,fase=.02,teil=1.6);M.kasten(g,0,L,-.14,0,-.1,.12,'quader',STEIN,ohne='w')
    # runde Tafel mit Reaktionspfeil (Ausstoss: zwei Pfeile im Kreis)
    c=(pb/2,ph+.42);M.dreh(P.p(*c,0),[(.62,0),(.62,.07),(.54,.11),(.52,.06),(0,.06)],32,'lack',GOLD,achse=P.w,extra=BLANK);M.flaeche(P,kreis(*c,.515,30),'lack',(.06,.22,.24),raster=9,w=.068);M.flaeche(P,Box(c[0]-.36,c[1]-.05,c[0]+.12,c[1]+.05).union(Polygon([(c[0]+.10,c[1]-.17),(c[0]+.38,c[1]),(c[0]+.10,c[1]+.17)])),'putz',(1.5,.62,.10),raster=9,w=.078,extra=LEUCHT)
    # Dach und Riesenkolben
    y=walmdach(M,B,b,t,tr+.12,2.7,(7.2,4.4),ue=.52,tint=kf,falz=.66);T=B.ab(b/2,0,-t/2)
    for u,w in ((-3.6,2.2),(3.6,2.2),(3.6,-2.2),(-3.6,-2.2)):M.dreh(T.p(u,y-.1,w),[(.10,0),(.10,.75),(.16,.80),(0,.98)],8,'lack',GOLD,extra=BLANK)
    for (a,c_) in (((-3.6,2.2),(3.6,2.2)),((3.6,2.2),(3.6,-2.2)),((3.6,-2.2),(-3.6,-2.2)),((-3.6,-2.2),(-3.6,2.2))):
        for h_ in (.35,.68):M.rohr([T.p(a[0],y+h_,a[1]),T.p(c_[0],y+h_,c_[1])],.028,'lack',KUPFER,n=5,extra=BLANK)
    R_=2.05;cy=y+.95+R_;M.dreh(T.p(0,y,0),[(1.75,-.1),(1.75,.16),(1.45,.24),(1.30,.55),(1.42,.72),(1.34,.80),(1.18,.62),(0,.50)],28,'lack',KUPFER,extra=BLANK)
    for i in range(4):a=math.pi/4+i*math.pi/2;q=T.u*math.cos(a)+T.w*math.sin(a);M.rohr([T.p(0,y,0)+q*1.9,T.p(0,y+1.6,0)+q*2.15,T.p(0,cy+.1,0)+q*(R_+.10)],.075,'lack',KUPFER,n=7,extra=BLANK)
    M.dreh(T.p(0,cy+.05,0),[(R_+.03,-.08),(R_+.11,-.08),(R_+.11,.08),(R_+.03,.08)],40,'lack',KUPFER,extra=BLANK)
    n=30;pr=[(max(R_*math.sin(a),.02),-R_*math.cos(a)) for a in np.linspace(.02,math.pi-.33,18)]+[(.60,R_*.95+.22),(.56,R_+.55),(.55,R_+1.45),(.70,R_+1.52),(.70,R_+1.62)];von=len(M.P);M.dreh(T.p(0,cy,0),pr,n,'putz',(.30,.95,.95),extra=KOLBEN);U=M.UV[-1];i_=np.repeat(np.arange(len(pr)),n+1);U[:,1]=np.array([q[1] for q in pr])[i_]/R_     # Hoehe im Kolben (-1..1) fuer den Fuellstand
    M.dreh(T.p(0,cy+R_+1.40,0),[(.50,0),(.50,.30),(.58,.34),(.58,.52),(.0,.52)],16,'putz',(.42,.26,.14))
    # Rohre: Steigrohr aus dem Stopfen, Kuehlschlange, Kessel
    M.rohr([T.p(0,cy+R_+1.8,0)]+[T.p(-.9+.9*math.cos(a),cy+R_+2.45+.9*math.sin(a)*.8,0) for a in np.linspace(0,math.pi,9)]+[T.p(-1.8,cy+1.0,0),T.p(-2.9,cy+.5,-.4),T.p(-3.0,y+1.9,-.6)],.13,'lack',KUPFER,n=9,extra=BLANK)
    M.dreh(T.p(-3.0,y-.1,-.6),[(.62,0),(.62,1.55),(.55,1.78),(.30,1.95),(.16,2.0),(.16,2.2)],20,'lack',KUPFER,extra=BLANK)
    for h_ in (.35,1.35):M.dreh(T.p(-3.0,y+h_,-.6),[(.63,0),(.66,.02),(.66,.08),(.63,.10)],20,'lack',GOLD,extra=BLANK)
    s=T.p(2.9,y,-.5);M.rohr([s+T.v*(.3+i*.022)+(T.u*math.cos(i*.42)+T.w*math.sin(i*.42))*.52 for i in range(96)],.06,'lack',KUPFER,n=6,extra=BLANK);M.dreh(s,[(.18,-.1),(.18,2.7),(.10,2.85),(0,2.9)],10,'eisen',(1.6,1.6,1.7));M.rohr([s+T.v*2.4+T.u*.52,T.p(2.6,cy+1.6,-.2),T.p(1.1,cy+R_+1.0,0),T.p(.5,cy+R_+1.1,0)],.06,'lack',KUPFER,n=7,extra=BLANK)
    for u in (3.2,b-3.2):schornstein(M,B.p(u,tr+1.6,-t+2.6),2.6,b=.95,t=.95,layer=st,tint=tw*.85)
    return T.p(0,cy,0),R_
# ---------- Baeckerei: rotes Dach, Riesenbrezel im Giebel ----------
def brezel(M,f,u,v,s,w=.0,farbe=(.62,.25,.065)):                 # Brezel als Rohr; dick unten, duenne Arme
    p=[(-.10,.12),(-.34,-.26),(-.52,-.60),(-.38,-.10),(.10,.24),(.54,.62),(.98,.62),(1.12,.18),(.92,-.40),(.46,-.78),(0,-.88)];pts=[(-x,y) for x,y in p][::-1];q=[(x,y) for x,y in p]+[(-x,y) for x,y in p[::-1][1:]]
    q=[(-.42,-.62),(-.20,-.18),(.12,.14),(.48,.50),(.86,.66),(1.14,.40),(1.10,-.10),(.80,-.60),(.36,-.86),(0,-.92)];q=q+[(-x,y) for x,y in q[::-1][1:]];Q=[]
    for i in range(len(q)-1):
        a,b_,c,d=(A_(*q[max(0,min(len(q)-1,i+k))]) for k in (-1,0,1,2))
        for tt in np.linspace(0,1,4,endpoint=False):Q.append(.5*((2*b_)+(-a+c)*tt+(2*a-5*b_+4*c-d)*tt**2+(-a+3*b_-3*c+d)*tt**3))
    Q.append(A_(*q[-1]));n=len(Q);r=[s*(.095+.155*math.sin(math.pi*i/(n-1))**1.5) for i in range(n)];pts=[f.p(u+x*s,v+y*s,w+s*(.16+.13*math.cos(2*math.pi*(i/(n-1)-.5)*1.0)*0+(.14 if i<n*.22 else -.02 if i>n*.78 else .0))) for i,(x,y) in enumerate(Q)];M.rohr(pts,r,'putz',farbe,n=11,extra=LACK)
    rg=np.random.default_rng(5)
    for i in range(int(n*.30),int(n*.70)):
        for _ in range(2):a=rg.uniform(-1.2,1.2);d=ein(pts[min(i+1,n-1)]-pts[i-1]);x=ein(np.cross(d,f.w));o=pts[i]+(f.w*math.cos(a)+x*math.sin(a))*r[i]*.98+d*rg.uniform(-.1,.1)*s;g=F(o,x,ein(np.cross(f.w,x)+rg.normal(size=3)*.3));e=s*.032;M.kasten(g,-e,e,-e,e,-e,e,'putz',(1.6,1.6,1.55))
def giebelhaus(M,B,b,t,tr,gi,loecher,layer,tint,seite=(),hinten=(),dl='pfannen',dt=(1,1,1),ue=.45,raster=1.1,tiefe=.28):   # First senkrecht zur Strasse; Waende und Dach
    S,N_,R=seiten(B,b,t);P=Polygon([(0,-.4),(b,-.4),(b,tr),(b/2,tr+gi),(0,tr)]);wand(M,B,P,loecher,layer,tint,tiefe=tiefe,raster=raster);wand(M,R,P,list(hinten),layer,A_(*tint)*.97,raster=1.5)
    for i,f in ((0,N_),(1,S)):wand(M,f,Box(0,-.4,t,tr),list(seite[i]) if seite else [],layer,A_(*tint)*.98,raster=1.3)
    sl=math.hypot(b/2,gi);a,h_=b/2/sl,gi/sl
    for f,u_ in ((N_,1),(S,-1)):
        vv=B.u*u_*a+B.v*h_;nn=np.cross(f.u,vv);o=(B.p(0,tr,-t-ue) if u_>0 else B.p(b,tr,ue))-vv*ue+nn*.14;L=t+2*ue;g=dach(M,o,f.u,vv,Box(0,0,L,sl+ue+.05),dl,dt);M.flaeche(g,Box(0,0,L,sl+ue),'planken',(.9,.8,.72),raster=2.4,w=-.13,rueck=True)
        for x in (0,L-.05):M.kasten(g,x,x+.05,-.02,sl+ue,-.26,.05,'lack',WEISS,fase=.01,teil=2.4)
        M.kasten(g,0,L,-.03,.0,-.15,.0,'balken',(.8,.7,.65),ohne='V');M.rohr([g.p(0,-.08,-.04),g.p(L,-.08,-.04)],.065,'kupfer',(.55,.62,.62),n=7)
    M.rohr([B.p(b/2,tr+gi+.24,ue),B.p(b/2,tr+gi+.24,-t-ue)],.15,dl,A_(*dt)*.92,n=8)
    for w,s in ((ue,1),(-t-ue,-1)):M.dreh(B.p(b/2,tr+gi+.24,w),[(.15,0),(.0,.02)],8,dl,A_(*dt)*.8,achse=B.w*s)
def baeckerei(M,B,b,t,**k):
    M.off=(2.2,.7);S,N_,R=seiten(B,b,t);p=A_(1.45,1.22,.92);tr=6.7;gi=5.3;rot=(1.25,.95,.88);eg=3.7;hz=(1.25,.42,.32)
    og=[(b*q,eg+.75,1.25,1.65,.22,(2,3)) for q in (.16,.39,.61,.84)];sl=[[(t*q,1.1,1.1,1.6,.18,(2,3)) for q in (.3,.7)]+[(t*q,eg+.75,1.1,1.6,.18,(2,3)) for q in (.3,.7)]]*2
    giebelhaus(M,B,b,t,tr,gi,[bogen(*q[:5]) for q in og]+[Box(.45,-.4,b-.45,eg-.35)],'putz',p,[[bogen(*q[:5]) for q in s] for s in sl],[bogen(*q[:5]) for q in og],dt=rot)
    for q in og:
        for f in (B,R):fenster(M,f,*q[:5],spr=q[5],farbe=WEISS,laden=hz if f is B and q in og[1:3] else None);bogenring(M,f,*q[:5],'ziegel',(1,.95,.9),breite=.22,vor=.03)
    for f,s in ((N_,sl[0]),(S,sl[1])):
        for q in s:fenster(M,f,*q[:5],spr=q[5]);bogenring(M,f,*q[:5],'ziegel',(1,.95,.9),breite=.22,vor=.03)
        M.kasten(f,0,t,-.5,.8,-.05,.08,'ziegel',(.95,.9,.88),fase=.02,ohne='wv',teil=1.5)
    M.kasten(R,0,b,-.5,.8,-.05,.08,'ziegel',(.95,.9,.88),fase=.02,ohne='wv',teil=1.5)
    for u0,u1 in ((-.01,.45),(b-.45,b+.01)):M.kasten(B,u0,u1,-.5,eg-.35,-.3,.08,'ziegel',(1,.95,.9),fase=.02,ohne='wv',teil=1.2)
    # Laden: Auslagen links und rechts, Tuer in der Mitte
    lf=(1.35,.30,.20);ladenfront(M,B,.45,b-.45,eg-.35,lf,'BÄCKEREI',tuer_=2,felder=5,licht=14,gross=.40,schriftfarbe=(2.,1.7,1.1));markise(M,B,.55,b-.55,eg-1.10,aus=1.45,fall=.66)
    gesims(M,B,b,eg-.18,((0,.12,.10),(.12,.22,.16)),tint=STEIN)
    # Giebel: Zierfachwerk und Brezel
    y=tr+.1;hz=(.55,.42,.34);M.balken(B.p(0,y,.03),B.p(b,y,.03),.24,.14,hoch=B.w,tint=hz)
    brezel(M,B,b/2,tr+2.15,1.32,w=.10);M.dreh(B.p(b/2,tr+2.02,0),[(1.92,0),(1.92,.05),(1.80,.09),(1.78,.04)],44,'lack',GOLD,achse=B.w,extra=BLANK);M.flaeche(B,kreis(b/2,tr+2.02,1.79,40),'putz',(1.60,1.42,1.08),raster=1.,w=.03)
    q=b/2*(1-4.35/gi);M.balken(B.p(b/2-q,tr+4.35,.03),B.p(b/2+q,tr+4.35,.03),.16,.12,hoch=B.w,tint=hz)
    for s in (-1,1):M.balken(B.p(b/2+s*b*.46,y+.1,.03),B.p(b/2+s*2.1,y+2.6,.03),.15,.12,hoch=B.w,tint=hz);M.balken(B.p(b/2+s*2.75,y,.03),B.p(b/2+s*2.75,tr+gi*(1-2.75/(b/2)),.03),.16,.12,hoch=B.w,tint=hz)
    schornstein(M,B.p(b*.80,tr+gi*.52,-t*.62),4.0,b=1.5,t=1.3,layer='ziegel',tint=(1.0,.95,.92));return tr
# ---------- Lehrkueche: offener Raum mit Herden, Tisch und Tafel (begehbar) ----------
def innenraum(M,B,u0,u1,t0,t1,h,boden=('platten',(1.25,1.2,1.12)),wand_=('putz',(1.5,1.45,1.32)),decke=('putz',(1.35,1.32,1.25)),vorn=None,fl=.10,oeff=()):   # Waende von innen; t0 = vordere, t1 = hintere Tiefe
    b,t=u1-u0,t1-t0;f=B.ab(u0,0,-t0);M.quad(f.p(0,fl,0),f.p(b,fl,0),f.p(b,fl,-t),f.p(0,fl,-t),boden[0],boden[1],teil=.9);M.quad(f.p(0,h,-t),f.p(b,h,-t),f.p(b,h,0),f.p(0,h,0),decke[0],decke[1],teil=1.2)
    M.flaeche(f.ab(0,0,-t),Box(0,fl,b,h),wand_[0],wand_[1],raster=.9)
    M.flaeche(F(f.p(0,0,0),-f.w,f.v),Box(0,fl,t,h),wand_[0],wand_[1],raster=.9);M.flaeche(F(f.p(b,0,-t),f.w,f.v),Box(0,fl,t,h),wand_[0],wand_[1],raster=.9)
    if vorn is not None:M.flaeche(f,Box(0,fl,b,h).difference(vorn),wand_[0],wand_[1],raster=.9,rueck=True)
    return f
def fliesen(M,f,u0,u1,v0,v1,g=.15,farben=((1.7,1.68,1.6),),w=.012):         # Wandfliesen mit Fuge
    M.quad(f.p(u0,v0,.002),f.p(u1,v0,.002),f.p(u1,v1,.002),f.p(u0,v1,.002),'putz',(.55,.54,.52));nu,nv=round((u1-u0)/g),round((v1-v0)/g)
    for i in range(nu):
        for j in range(nv):a,c=u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv;e=.004;fa=np.array(farben[(i+j)%len(farben)])*M.rng.uniform(.95,1.04);M.quad(f.p(a+e,c+e,w),f.p(a+(u1-u0)/nu-e,c+e,w),f.p(a+(u1-u0)/nu-e,c+(v1-v0)/nv-e,w),f.p(a+e,c+(v1-v0)/nv-e,w),'putz',fa,extra=LACK)
def haengelampe(M,p,l,farbe=(.10,.30,.32),r=.24,extra=LAMPE):            # Emaille-Schirm an Kabel; p = Deckenpunkt; Rueckgabe Lichtpunkt
    p=np.asarray(p,float);M.rohr([p,p-v3(0,l,0)],.012,'eisen',(.3,.3,.32),n=4);o=p-v3(0,l+.26,0);M.dreh(o,[(r,0),(r*1.02,.03),(r*.72,.13),(r*.28,.20),(r*.20,.30),(.0,.31)],16,'lack',farbe);M.dreh(o,[(r*.98,.004),(r*.70,.12),(.05,.17)][::-1],16,'putz',(1.6,1.5,1.3));M.dreh(o+v3(0,.02,0),[(0,-.05),(.05,-.03),(.065,.03),(.03,.10)],10,'putz',(1.5,1.2,.7),extra=extra);return [round(float(q),3) for q in o+v3(0,-.02,0)]
def kueche(M,B,b,t,**k):
    M.off=(.5,.3);S,N_,R=seiten(B,b,t);h=3.75;tw=A_(1.55,1.38,1.12);gr=(.22,.50,.46);u0,u1=2.0,b-2.0;of=Box(u0,-.4,u1,3.05);fe=[(1.0,.95,1.15,1.9,.2),(b-1.0,.95,1.15,1.9,.2)]
    wand(M,B,Box(0,-.4,b,h),[bogen(*q) for q in fe]+[of],'ziegel2',tw,tiefe=.30,raster=1.);sl=[(t*q,1.05,1.3,1.8,.2) for q in (.3,.72)]
    for q in fe:fen(M,B,*q,farbe=gr,spr=(2,3),ring='ziegel2',rt=tw*.8,licht=20)
    for f in (S,N_):
        wand(M,f,Box(0,-.4,t,h),[bogen(*q) for q in sl],'ziegel2',tw,raster=1.2)
        for q in sl:fen(M,f,*q,farbe=gr,spr=(2,3),ring='ziegel2',rt=tw*.8,licht=20)
    M.flaeche(R,Box(0,-.4,b,h),'ziegel2',tw,raster=1.4,off=M.off)
    for f,l in ((S,t),(N_,t),(R,b)):M.kasten(f,-.06,l+.06,-.5,.55,-.05,.07,'quader',STEIN,fase=.02,ohne='wv',teil=1.5)
    for a,c in ((-.06,u0),(u1,b+.06)):M.kasten(B,a,c,-.5,.55,-.05,.07,'quader',STEIN,fase=.02,ohne='wv',teil=1.5)
    M.kasten(B,u0-.05,u1+.05,-.3,.10,-.32,.30,'quader',STEIN,fase=.02,ohne='wv',teil=1.4)
    # Glasfaltwand: Fluegel zur Seite geschoben, Rahmen
    M.kasten(B,u0-.10,u1+.10,3.035,3.23,-.32,.105,'lack',gr,fase=.015)
    for u in (u0,u1):M.kasten(B,u-.09,u+.09,.1,3.05,-.32,.085,'lack',gr,fase=.012,ohne='v')
    for s,u in ((1,u0+.10),(-1,u1-.10)):
        for i in range(3):
            g=F(B.p(u+s*(i*.10),.12,-.02),ein(B.w*1.0+B.u*s*.10),B.v);w_=.82;o=Box(.07,.62,w_-.07,2.80);M.flaeche(g,Box(0,0,w_,2.9).difference(o),'lack',gr,raster=3,w=.02);M.flaeche(g,Box(0,0,w_,2.9).difference(o),'lack',gr,raster=3,w=-.02,rueck=True);M.leibung(g,Box(0,0,w_,2.9),.02,-.02,'lack',gr,aussen=True,teil=9);M.leibung(g,o,.02,-.02,'lack',gr,teil=9)
    # Schild und Dach
    M.kasten(B,u0+.35,u1-.35,3.32,3.92,.02,.10,'lack',(.10,.28,.27),fase=.02);schrift(M,B,'LEHRKÜCHE',b/2,3.60,.32,'putz',(1.9,1.7,1.2),w=.10,d=.03,weit=.14);gesims(M,B,b,h-.0,((0,.14,.12),(.14,.26,.28)),l=1,r=1)
    for f,l in ((S,t),(N_,t),(R,b)):gesims(M,f,l,h,((0,.14,.12),(.14,.26,.28)),l=1,r=1)
    walmdach(M,B,b,t,h+.26,2.0,(b-t+1.2,.0),ue=.40,layer='schiefer',tint=(1.05,1.05,1.05))
    M.rohr([B.p(t/2-.4,h+2.28,-t/2),B.p(b-t/2+.4,h+2.28,-t/2)],.12,'kupfer',(.6,.68,.66),n=8)
    # Innenraum: Fliesenspiegel, Arbeitsplatte, Tafel, Tisch
    f=innenraum(M,B,.30,b-.30,.30,t-.25,3.45,vorn=unary_union([of]+[bogen(*q) for q in fe]).buffer(.0),fl=.10) if 0 else innenraum(M,B.ab(0,0,0),.30,b-.30,.30,t-.25,3.45,fl=.10);W=b-.6;T_=t-.55
    M.flaeche(B.ab(.30,0,-.30),Box(0,.1,W,3.45).difference(unary_union([Box(u0-.3,-1,u1-.3,3.05)]+[bogen(q[0]-.3,*q[1:]) for q in fe])),'putz',(1.5,1.45,1.32),raster=.9,rueck=True)
    rw=f.ab(0,0,-T_);fliesen(M,rw,.05,W-.05,.95,1.70,.15,((1.75,1.72,1.62),(.55,1.02,1.0)))
    M.kasten(rw,.05,2.45,.10,.90,.03,.62,'lack',gr,fase=.01,ohne='wv');M.kasten(rw,.0,2.50,.90,.95,.0,.66,'planken',(1.7,1.5,1.25),fase=.008,ohne='w',teil=.8);M.kasten(rw,W-2.45,W-.05,.10,.90,.03,.62,'lack',gr,fase=.01,ohne='wv');M.kasten(rw,W-2.50,W-.0,.90,.95,.0,.66,'planken',(1.7,1.5,1.25),fase=.008,ohne='w',teil=.8)
    for u in (.12,.90,1.68,W-2.38,W-1.60,W-.82):M.kasten(rw,u,u+.70,.18,.84,.62,.64,'lack',A_(*gr)*1.15,fase=.006,ohne='w');M.rohr([rw.p(u+.25,.74,.665),rw.p(u+.45,.74,.665)],.010,'lack',GOLD,n=5,extra=BLANK)
    M.kasten(rw,.35,2.1,1.98,2.02,.0,.26,'planken',(1.5,1.3,1.1),fase=.006,ohne='w');M.kasten(rw,W-2.1,W-.35,1.98,2.02,.0,.26,'planken',(1.5,1.3,1.1),fase=.006,ohne='w')
    for i in range(6):
        for u in (.50+i*.28,W-1.95+i*.28):r_=M.rng.uniform(.05,.075);h_=M.rng.uniform(.12,.20);M.dreh(rw.p(u,2.02,.13),[(0,0),(r_,0),(r_,h_*.8),(r_*.7,h_*.9),(r_*.72,h_),(0,h_)],10,'putz',((1.6,1.5,1.3),(.4,.75,.75),(1.3,.45,.25),(1.5,1.1,.4))[int(M.rng.integers(4))],extra=LACK)
    sd=F(f.p(W,0,-T_),f.w,f.v);M.kasten(sd,1.2,3.6,1.25,2.55,.0,.05,'balken',(1.4,1.1,.85),fase=.01,ohne='w');M.kasten(sd,1.27,3.53,1.32,2.48,.05,.056,'putz',(.055,.085,.075),ohne='w')
    for i,tx in enumerate(('KARAMELL','ZUCKER','+ WÄRME')):schrift(M,sd,tx,2.40,2.22-i*.32,.15,'putz',(1.4,1.35,1.2),w=.057,d=.002,font='LiberationSans-Regular')
    return f,rw,W,T_
# ---------- Schmiede: dunkler Backstein, zwei Schornsteine, offenes Tor mit Esse ----------
# Maschinenhammer: M steht fest, BA = Baer (geht auf und ab, hier ganz oben), R = Schwungrad. f: Mitte am Boden, w = vorn. h = Hoehe der Transmission. Rueckgabe: Amboss-Bahn, Radmitte, Radachse
HUB=.36
def lufthammer(M,BA,R,f,h=4.1):
    gr=(.11,.27,.22);ei=(.50,.50,.54);hell=A_(*STAHL)*.62;s=F(f.o,f.w,f.v)
    P=Polygon([(-1.02,.22),(.02,.22),(-.10,.50),(-.20,.95),(-.17,1.34),(.0,1.60),(.24,1.70),(.24,2.52),(-.08,2.66),(-.52,2.62),(-.84,2.34),(-.98,1.75),(-1.04,1.0)]).buffer(-.07,join_style=1).buffer(.07,join_style=1)
    platte(M,s,P,-.15,.15,'putz',gr,raster=.28,extra=LACK);rd=P.difference(P.buffer(-.075));platte(M,s,Polygon(rd.exterior,[q for q in rd.interiors]),-.21,.21,'putz',A_(*gr)*.85,raster=.4,extra=LACK)
    M.kasten(f,-.50,.50,-.03,.16,-1.16,.92,'eisen',ei,fase=.02,ohne='v');M.kasten(f,-.38,.38,.16,.25,-1.08,.82,'eisen',ei,fase=.02,ohne='v')
    for u in (-.43,.43):
        for w in (-1.05,-.1,.80):M.dreh(f.p(u,.16,w),[(.045,0),(.045,.035),(.02,.04),(.02,.07),(0,.07)],6,'eisen',ei,glatt=False)
    M.dreh(f.p(0,.25,.50),[(.30,0),(.27,.10),(.20,.18),(.19,.46),(.21,.52),(0,.52)],20,'eisen',ei);M.kasten(f,-.13,.13,.77,.915,.37,.63,'lack',hell,fase=.012,ohne='v',extra=BLANK)
    M.dreh(f.p(0,1.60,.50),[(.13,0),(.26,.0),(.26,.07),(.215,.08),(.215,.98),(.26,.99),(.26,1.06),(.20,1.08),(.12,1.13),(.05,1.13),(.05,1.20),(0,1.20)],22,'putz',gr,extra=LACK)
    for a in range(8):q=a*math.pi/4;M.dreh(f.p(.238*math.cos(q),2.66,.50+.238*math.sin(q)),[(.018,0),(.018,.025),(0,.028)],6,'eisen',ei,glatt=False)
    M.kasten(f,-.13,.13,1.95,2.12,.70,.745,'lack',KUPFER,fase=.006,extra=BLANK);M.rohr([f.p(-.30,2.5,-.2),f.p(-.33,2.72,.1),f.p(-.16,2.78,.42)],.025,'lack',KUPFER,n=8,extra=BLANK)
    # Tritt und Oeler
    M.rohr([f.p(-.42,.30,-.4),f.p(-.46,.30,1.02),f.p(.46,.30,1.02),f.p(.42,.30,-.4)],.022,'eisen',ei,n=7)
    # Baer: Kolbenstange und Hammerbahn
    BA.kasten(f,-.13,.13,.965+HUB,1.115+HUB,.37,.63,'lack',hell,fase=.012,extra=BLANK);BA.dreh(f.p(0,1.115+HUB,.50),[(.16,0),(.16,.05),(.115,.09),(.115,.95),(0,.95)],18,'lack',hell,extra=BLANK)
    # Schwungrad rechts, Welle, Riemen zur Transmission unter der Decke
    c=f.p(.40,1.95,-.42);x=f.u;r=.50;R.dreh(c-x*.06,[(r-.07,0),(r,.0),(r+.012,.06),(r,.12),(r-.07,.12),(r-.07,0)],36,'eisen',ei,achse=x,umf=8);R.dreh(c-x*.09,[(0,0),(.09,0),(.09,.18),(.05,.20),(.05,.23),(0,.23)],14,'eisen',ei,achse=x)
    for i in range(5):a=i*2*math.pi/5;d=f.v*math.cos(a)+f.w*math.sin(a);R.balken(c+d*.07,c+d*(r-.05),.075,.035,layer='eisen',tint=ei,fase=0)
    M.rohr([c-x*.22,c+x*.02],.05,'eisen',ei,n=9)
    t=f.p(.40,h,-.42);le=(.62,.36,.20);r2=.20
    for sg in (-1,1):riemen(M,c+f.w*sg*(r+.014),t+f.w*sg*(r2+.012),x,.10,le)
    return f.p(0,.918,.50),c,x,t
def riemen(M,a,b,x,br,farbe):
    d=ein(b-a);n=np.cross(x,d);M.kasten(F(a,x,d),-br/2,br/2,0,float(np.linalg.norm(b-a)),-.006,.006,'planken',farbe,fase=0,quer=True)
def transmission(M,a,b,scheiben,decke):            # Welle unter der Decke mit Haengelagern und Riemenscheiben
    a,b=v3(*a),v3(*b);x=ein(b-a);l=float(np.linalg.norm(b-a));M.rohr([a,b],.035,'lack',STAHL,n=10,extra=BLANK)
    for q in np.linspace(.35,l-.35,max(2,round(l/3.2)+1)):p=a+x*q;M.dreh(p-x*.07,[(0,0),(.085,0),(.085,.14),(0,.14)],12,'eisen',(.5,.5,.54),achse=x);M.balken(p,v3(p[0],decke,p[2]),.07,.09,layer='eisen',tint=(.5,.5,.54),fase=0)
    for p,r in scheiben:M.dreh(v3(*p)-x*.075,[(0,0),(.055,0),(.055,.02),(r-.03,.02),(r-.03,0),(r,0),(r+.01,.075),(r,.15),(r-.03,.15),(r-.03,.13),(.055,.13),(.055,.15),(0,.15)],26,'eisen',(.55,.55,.6),achse=x)
def amboss(M,f,s,farbe=(.62,.60,.62),ohne_fuss=False):                       # f: Mitte unten, u laengs
    P=[(-.30,0),(.30,0),(.26,.10),(.13,.16),(.13,.30),(.34,.40),(.34,.56),(-.36,.56),(-.36,.42),(-.14,.32),(-.14,.16),(-.26,.10)];g=f;platte(M,g,Polygon([(x*s,y*s) for x,y in P]),-.13*s,.13*s,'eisen',farbe)
    M.dreh(g.p(.34*s,.475*s,0),[(.10*s,0),(.085*s,.18*s),(.055*s,.32*s),(0,.42*s)],10,'eisen',farbe,achse=g.u);M.kasten(g,-.44*s,-.34*s,.46*s,.56*s,-.13*s,.13*s,'eisen',farbe,fase=.01)
def schmiede(M,B,b,t,**kw):
    M.off=(1.7,2.3);S,N_,R=seiten(B,b,t);tw=A_(.52,.52,.56);st='ziegel2';tr=5.4;gi=3.6;to=bogen(3.9,-.05,4.4,4.1,1.5,16);fe=[(q,1.05,1.35,2.5,.5,(3,4)) for q in (8.2,10.2,12.2)];hz=(.45,.36,.30)
    M.flaeche(B,Box(0,-.4,b,tr).difference(unary_union([bogen(*q[:5]) for q in fe]+[to])),st,tw,raster=1.,off=M.off);M.leibung(B,to,0,-.45,st,tw*.9,offen=[lambda m,d:m[1]<.0])
    for q in fe:M.leibung(B,bogen(*q[:5]),0,-.3,st,tw*.9);fen(M,B,*q[:5],spr=q[5],farbe=(.10,.10,.11),ring='ziegel',rt=(.62,.55,.55),licht=6)
    bogenring(M,B,3.9,-.05,4.4,4.1,1.5,'quader',A_(*STEIN)*.8,breite=.38,vor=.07)
    for f,l in ((S,t),(N_,t)):
        P=Polygon([(0,-.4),(l,-.4),(l,tr),(l/2,tr+gi),(0,tr)]);q=[(l*.28,1.05,1.3,2.3,.45,(3,4)),(l*.72,1.05,1.3,2.3,.45,(3,4)),(l*.5,tr+.5,1.2,1.5,.6,(2,3))];wand(M,f,P,[bogen(*x[:5]) for x in q],st,tw,raster=1.2)
        for x in q:fen(M,f,*x[:5],spr=x[5],farbe=(.10,.10,.11),ring='ziegel',rt=(.62,.55,.55),schluss=False,licht=8)
    M.flaeche(R,Box(0,-.4,b,tr),st,tw,raster=1.4,off=M.off)
    for f,l in ((B,b),(S,t),(N_,t),(R,b)):
        for a,c in (((-.08,1.62),(6.18,b+.08)) if f is B else ((-.08,l+.08),)):M.kasten(f,a,c,-.5,.75,-.05,.10,'feldstein',(.8,.78,.78),fase=.03,ohne='wv',teil=1.4)
        for x in ([.0,6.7,b-.6] if f is B else [0,l-.6]):M.kasten(f,x,x+.6,.75,tr-.4,-.02,.12,st,tw*.9,ohne='wvV',teil=1.6)
    for f in (B,R):gesims(M,f,b,tr-.36,((0,.14,.10),(.14,.30,.20)),layer=st,tint=tw*.8,l=1,r=1)
    # Satteldach, First laengs zur Strasse
    ue=.5;sl=math.hypot(t/2,gi);a,h_=t/2/sl,gi/sl
    for f,o0 in ((B,B.p(-ue,tr,0)),(R,R.p(-ue,tr,0))):
        vv=-f.w*a+f.v*h_;nn=np.cross(f.u,vv);o=o0-vv*ue+nn*.12;g=dach(M,o,f.u,vv,Box(0,0,b+2*ue,sl+ue+.03),'schiefer',(.9,.9,.92));M.flaeche(g,Box(0,0,b+2*ue,sl+ue),'planken',(.7,.6,.55),raster=2.4,w=-.12,rueck=True);M.kasten(g,0,b+2*ue,-.03,.02,-.20,-.0,'balken',hz,ohne='V',quer=True)
        for x in (0,b+2*ue-.07):M.kasten(g,x,x+.07,-.02,sl+ue,-.26,.05,'balken',hz,fase=.01,teil=2.4)
    M.rohr([B.p(-ue,tr+gi+.18,-t/2),B.p(b+ue,tr+gi+.18,-t/2)],.13,'eisen',(.6,.6,.65),n=7)
    for u in (3.0,10.6):schornstein(M,B.p(u,tr+gi*.62,-t*.70),4.6,b=1.35,t=1.35,layer='ziegel',tint=(.72,.62,.60))
    # Schild und Amboss auf der Traufe
    M.kasten(B,7.35,13.1,4.18,4.80,.02,.10,'eisen',(.55,.55,.60),fase=.015);schrift(M,B,'SCHMIEDE',10.22,4.49,.36,'lack',(1.35,.62,.22),w=.10,d=.03,extra=BLANK,weit=.30)
    k=B.ab(3.9,tr+.05,.42);M.kasten(k,-.85,.85,-.32,.0,-.5,.30,'quader',A_(*STEIN)*.7,fase=.03);amboss(M,k.ab(0,.0,-.05),1.75,(1.0,1.0,1.08))
    # innen: Boden, Esse mit Haube, Amboss, Blasebalg, Werkbank
    f=innenraum(M,B,.45,b-.45,.45,t-.40,4.6,boden=('strasse',(.75,.72,.70)),wand_=(st,tw*1.15),decke=('planken',(.6,.52,.48)),fl=.03);W=b-.9;T_=t-.85
    M.flaeche(B.ab(.45,0,-.45),Box(0,.03,W,4.6).difference(unary_union([bogen(3.45,-.2,4.4,4.25,1.5,16)]+[bogen(q[0]-.45,*q[1:5]) for q in fe])),st,tw*1.15,raster=1.2,rueck=True)
    for q in np.linspace(.6,W-.6,6):M.balken(f.p(q,4.42,0),f.p(q,4.42,-T_),.22,.30,tint=hz)
    e=f.ab(3.4,.03,-T_+.02);M.kasten(e,-1.5,1.5,0,.92,0,1.55,'feldstein',(.9,.85,.82),fase=.03,ohne='wv',teil=.8);M.kasten(e,-1.6,1.6,.92,1.04,0,1.68,'quader',A_(*STEIN)*.65,fase=.02,ohne='w',teil=.8);M.kasten(e,-.62,.62,.16,.62,1.50,1.57,'putz',(.03,.025,.02),ohne='w')
    M.dreh(e.p(0,1.035,.82),[(.72,.0),(.70,.10),(.56,.10),(.50,.02),(0,.02)],20,'eisen',(.5,.5,.52))
    for s in (-1,1):M.kasten(e,min(s*1.5,s*1.18),max(s*1.5,s*1.18),1.04,2.35,0,.5,st,tw,teil=.9,ohne='wv')
    P0=[e.p(-1.65,2.30,1.60),e.p(1.65,2.30,1.60),e.p(1.65,2.30,.0),e.p(-1.65,2.30,.0)];P1=[e.p(-.6,3.9,.75),e.p(.6,3.9,.75),e.p(.6,3.9,0),e.p(-.6,3.9,0)]
    for i in range(3):j=(i+1)%4 if i<2 else 3;a_,c_=(0,1) if i==0 else (1,2) if i==1 else (3,0);M.quad(P0[a_],P0[c_],P1[c_],P1[a_],'eisen',(.95,.90,.90),teil=.8)
    M.kasten(e,-1.68,1.68,2.22,2.34,1.52,1.64,'lack',KUPFER,extra=BLANK);M.kasten(e,-.6,.6,3.9,4.58,0,.75,'eisen',(.7,.68,.68),ohne='wvV')
    am=f.ab(3.1,.03,-T_+3.9);M.dreh(am.p(0,0,0),[(.36,0),(.34,.30),(.33,.52)],14,'balken',(1.1,1.,.9));M.quad(am.p(-.33,.52,.33)*0+am.p(-.30,.521,.30),am.p(.30,.521,.30),am.p(.30,.521,-.30),am.p(-.30,.521,-.30),'balken',(1.1,1.,.9));amboss(M,am.ab(0,.52,0),1.0,(1.2,1.2,1.3))
    # Maschinenhammer mit Transmission, Bock fuer das Werkstueck, zwei Haengelampen
    hf=f.ab(7.32,.03,-T_+3.9).dreh(-90);hp,hc,hx,ht=lufthammer(M,*kw['ham'],hf,h=3.98);transmission(M,f.p(7.74,4.01,-.25),f.p(7.74,4.01,-T_+.25),[(ht,.20),(f.p(7.74,4.01,-T_+7.6),.26)],f.p(0,4.30,0)[1])
    bo=hf.ab(0,0,1.55);M.dreh(bo.o,[(.22,0),(.20,.03),(.035,.06),(.03,.84),(0,.84)],12,'eisen',(.6,.6,.64));M.rohr([bo.p(-.16,.885,0),bo.p(.16,.885,0)],.03,'eisen',(.8,.8,.85),n=8)
    lp=[f.p(4.9,3.1,-3.4),f.p(9.6,3.1,-5.6)]
    from dinge import schirm
    for p in lp:schirm(M,p,.24,(.16,.26,.24));M.rohr([p+v3(0,.18,0),v3(p[0],f.p(0,4.42,0)[1],p[2])],.012,'eisen',(.4,.4,.45),n=5)
    wb=F(f.p(W,0,-T_+.4),f.w,f.v);M.kasten(wb,.3,4.6,.80,.90,.0,.78,'planken',(1.2,1.0,.85),fase=.012,ohne='w',teil=.8)
    for u in (.4,2.4,4.4):M.balken(wb.p(u,0,.68),wb.p(u,.8,.68),.12,.12,tint=hz)
    M.kasten(wb,.5,4.4,1.45,2.35,.0,.03,'planken',(.8,.7,.62),ohne='w',teil=1.)
    for i in range(9):                               # Werkzeug an der Wand
        u=.75+i*.42;l=M.rng.uniform(.38,.62);M.balken(wb.p(u,2.18-l,.06),wb.p(u,2.18,.06),.032,.032,tint=(1.4,1.1,.8),fase=0)
        if i%3!=2:M.kasten(wb,u-.075,u+.075,2.12,2.20,.035,.095,'eisen',(1.1,1.1,1.2),fase=.008)
        else:M.rohr([wb.p(u-.05,2.24,.06),wb.p(u-.06,2.14,.06),wb.p(u,2.08,.06),wb.p(u+.06,2.14,.06),wb.p(u+.05,2.24,.06)],.016,'eisen',(1.1,1.1,1.2),n=5)
    return e.p(0,1.06,.82),am.p(0,1.09,0),k.p(0,1.0,-.05),(hf,hp,hc,hx),lp
# ---------- Eisdiele: Pavillon mit runden Ecken und Riesen-Eistuete ----------
def eistuete(M,o,s):                             # o: Spitze der Waffel
    M.dreh(o,[(.03,0),(.30*s,1.0*s),(.60*s,2.0*s),(.64*s,2.12*s),(.70*s,2.14*s),(.70*s,2.40*s),(.62*s,2.44*s)],26,'putz',(1.18,.66,.26),glatt=True)
    for sg in (-1,1):                              # Waffelmuster: gekreuzte Stege
        for k in range(12):
            P=[];a0=k*math.pi/6
            for q in np.linspace(.12,.98,9):r=.30*s*q*2.0+.006;P.append(o+v3(math.cos(a0+sg*q*1.5)*r,2.0*s*q,math.sin(a0+sg*q*1.5)*r))
            M.rohr(P,.016*s,'putz',(.95,.48,.16),n=4)
    kg=lambda c,r,fa,sa=0:M.dreh(o+v3(*c)*s,[(max(r*s*math.sin(a)*(1+.035*math.sin(a*9+sa)),.0),-r*s*math.cos(a)) for a in np.linspace(.35,math.pi,15)],22,'putz',fa,extra=LACK)
    kg((-.36,2.78,.10),.56,(1.75,.72,.80),1);kg((.38,2.80,.06),.55,(.72,1.62,1.25),2);kg((.02,3.42,.0),.58,(1.75,1.45,.82),3)
    for i in range(12):a=i*math.pi/6;r=.60*s;M.dreh(o+v3(math.cos(a)*r,2.34*s,math.sin(a)*r),[(.0,-.10*s-.05*s*(i*7%3)),(.075*s,-.02*s),(.10*s,.10*s),(.0,.20*s)],8,'putz',((1.75,.72,.80),(.72,1.62,1.25))[int(abs(a-math.pi)<math.pi/2)==0],extra=LACK)
    M.dreh(o+v3(.05,3.98,.0)*s,[(.0,-.16*s),(.12*s,-.10*s),(.16*s,.02*s),(.11*s,.13*s),(0,.17*s)],14,'putz',(1.35,.06,.05),extra=LACK);M.rohr([o+v3(.05,4.12,0)*s,o+v3(.12,4.42,.05)*s,o+v3(.28,4.60,.05)*s],.02*s,'balken',(1.2,1.3,.6),n=5);d=ein(v3(.45,1,-.25));w_=o+v3(.36,3.3,-.2)*s;M.rohr([w_,w_+d*1.35*s],.10*s,'putz',(1.25,.62,.22),n=10,extra=LACK)
def eisdiele(M,B,b,t,**k):
    M.off=(0,0);rr=1.7;h=3.6;tk=(.40,1.05,.98);ro=(1.75,.68,.78);cr=(1.65,1.55,1.32);n=7
    def weg(r,vor=0.):                             # Umriss im Uhrzeigersinn von oben gesehen, vorn gerundet; Liste (Punkt u,w ; Normale)
        L=[((0-vor,-t),(-1,0)),((0-vor,-rr),(-1,0))]+[((rr-(rr+vor)*math.cos(a),-rr+(rr+vor)*math.sin(a)),(-math.cos(a),math.sin(a))) for a in np.linspace(0,math.pi/2,n)[1:]]+[((b-rr+(rr+vor)*math.sin(a),-rr+(rr+vor)*math.cos(a)),(math.sin(a),math.cos(a))) for a in np.linspace(0,math.pi/2,n)]+[((b+vor,-t),(1,0))];return L
    def band(v0,v1,vor,layer,tint,extra=0,oben=False,unten=False,teil=1.3):
        L=weg(rr,vor);P=[];N=[];U=[];I=[];l=0;k=0
        for i,((u,w),(nu,nw)) in enumerate(L):
            if i:l+=math.dist(L[i-1][0],(u,w))
            nn=B.u*nu+B.w*nw;P+=[B.p(u,v0,w),B.p(u,v1,w)];N+=[nn,nn];U+=[(l,0),(l,v0-v1)]
        for i in range(len(L)-1):a=2*i;I+=[a,a+2,a+3,a,a+3,a+1]
        m=int(teil and 1);M.add(P,N,U,I,layer,tint,extra)
        for ja,v,sg in ((oben,v1,1),(unten,v0,-1)):
            if ja:
                Q=[B.p(u,v,w) for (u,w),_ in L];c=B.p(b/2,v,-t/2);M.add([c]+Q,B.v*sg,[(q@B.u,q@B.w) for q in [c]+Q],sum([[0,i+2,i+1] if sg<0 else [0,i+1,i+2] for i in range(len(Q)-1)],[])+([0,1,len(Q)] if sg<0 else [0,len(Q),1]),layer,tint)
    band(-.4,.35,.05,'quader',STEIN);band(.35,1.02,.0,'putz',tk,LACK);band(1.02,1.10,.05,'lack',STAHL,BLANK,oben=True);band(1.10,2.72,-.04,'putz',(14/128.,.6,.3),GLAS);band(2.72,2.82,.05,'lack',STAHL,BLANK,oben=True,unten=True);band(2.82,h,.0,'putz',cr,LACK);band(3.02,3.12,.03,'lack',ro);band(3.26,3.36,.03,'lack',tk)
    band(h,h+.16,.85,'putz',cr,LACK,oben=True,unten=True);band(h+.16,h+.30,.72,'putz',ro,LACK,oben=True);band(h+.05,h+.10,.875,'putz',(1.75,.45,.75),STROM);S,N_,R=seiten(B,b,t);M.flaeche(R,Box(0,-.4,b,h+.2),'putz',cr,raster=1.4)
    L=weg(rr,.0)
    for i in list(range(1,len(L)-1)):
        (u,w),_=L[i];
        if i in (1,1+n-1,n+n-1) or i%2==0:M.dreh(B.p(u,1.10,w-.0),[(.045,0),(.045,1.62)],7,'lack',STAHL,extra=BLANK)
    for u in (rr+1.4,b-rr-1.4,b/2+1.35):M.kasten(B,u-.03,u+.03,1.1,2.72,-.06,.03,'lack',STAHL,ohne='w',extra=BLANK)
    # Tuer und Ausgabefenster, Theke
    M.kasten(B,b/2-.70,b/2+.70,-.1,.10,-.2,.55,'quader',STEIN,fase=.02,ohne='w');M.kasten(B,b/2-.72,b/2+.72,.10,2.70,-.05,.045,'lack',ro,ohne='w');M.flaeche(B,Box(b/2-.60,.95,b/2-.04,2.55).union(Box(b/2+.04,.95,b/2+.60,2.55)),'putz',(14/128.,.6,.7),raster=3,w=.057,extra=GLAS);M.kasten(B,b/2-.035,b/2+.035,.12,2.68,.045,.07,'lack',A_(*ro)*.7,ohne='w')
    for s in (-1,1):M.rohr([B.p(b/2+s*.12,1.0,.10),B.p(b/2+s*.12,1.7,.10)],.018,'lack',STAHL,n=6,extra=BLANK)
    markise(M,B,rr+.1,b-rr-.1,3.0,aus=1.7,fall=.50,farben=((1.75,.60,.74),(1.7,1.65,1.55)),streifen=.40)
    # Dachaufbau: Leuchtband EISDIELE, Neon EIS, Riesentuete
    M.kasten(B,1.7,7.2,h+.30,h+1.25,-.65,-.40,'putz',tk,fase=.06,extra=LACK);leuchtschrift(M,B,'EISDIELE',4.45,h+.78,.52,(1.9,.55,.95),w=-.40)
    o=B.p(b-2.5,h+.30,-2.4);M.dreh(o,[(1.05,0),(1.05,.30),(.80,.42),(.62,.95),(.70,1.05),(.52,1.10)],24,'putz',tk,extra=LACK);eistuete(M,o+v3(0,.55,0),1.35);return o
# ---------- Batteriewerkstatt: zwei Riesenbatterien mit Gluehbirne ----------
def blitz(u,v,s):return Polygon([(u+x*s,v+y*s) for x,y in ((.10,1.0),(-.55,-.12),(-.08,-.12),(-.22,-1.0),(.55,.22),(.06,.22),(.42,1.0))])
def batterie(M,B,b,t,**k):
    M.off=(.9,1.1);S,N_,R=seiten(B,b,t);p=A_(.42,.98,.98);tr=6.6;st='putz';zg=A_(1.15,1.0,.92);n=5;X=[b*(i+.5)/n for i in range(n)];fe=[(x,1.05,2.9,4.1,.9,(5,6)) for i,x in enumerate(X) if i!=2];to=Box(b/2-1.75,-.2,b/2+1.75,3.7)
    wand(M,B,Box(0,.9,b,tr),[bogen(*q[:5],12) for q in fe]+[to],st,p,raster=1.1)
    for q in fe:fen(M,B,*q[:5],spr=q[5],farbe=(.12,.14,.16),ring='ziegel',rt=zg,tiefe=.24)
    for f,l,m in ((S,t,3),(N_,t,3),(R,b,5)):
        fl=[(l*(i+.5)/m,1.05,2.9,4.1,.9,(5,6)) for i in range(m)];wand(M,f,Box(0,.9,l,tr),[bogen(*q[:5],12) for q in fl],st,p,raster=1.4)
        for q in fl:fen(M,f,*q[:5],spr=q[5],farbe=(.12,.14,.16),ring='ziegel',rt=zg,tiefe=.24,schluss=False)
    for f,l,m in ((B,b,5),(S,t,3),(N_,t,3),(R,b,5)):
        for a,c in (((-.1,b/2-1.75),(b/2+1.75,b+.1)) if f is B else ((-.1,l+.1),)):M.kasten(f,a,c,-.5,.95,-.05,.14,'ziegel',zg*.9,fase=.02,ohne='wv',teil=1.5)
        for i in range(m+1):u=min(max(l*i/m-.38,-.1),l-.66);M.kasten(f,u,u+.76,.95,tr-.5,-.02,.16,'ziegel',zg,ohne='wvV',teil=1.5);M.kasten(f,u-.05,u+.81,tr-.52,tr-.34,-.02,.22,'quader',STEIN,fase=.015,ohne='w')
        gesims(M,f,l,tr-.34,((0,.20,.16),(.20,.36,.34)),l=1,r=1);M.kasten(f,-.02,l+.02,tr,tr+.95,-.30,.05,'ziegel',zg,teil=1.6,ohne='v');M.kasten(f,-.08,l+.08,tr+.95,tr+1.07,-.36,.12,'quader',STEIN,fase=.02)
    # Rolltor, Schild
    M.flaeche(B,to,'wellblech',(.55,.80,.80),raster=1.2,w=-.35,quer=False);M.leibung(B,to.buffer(-.012,join_style=2),0,-.35,'ziegel',zg*.9);M.kasten(B,b/2-1.95,b/2+1.95,3.675,4.05,-.05,.12,'eisen',(.8,.8,.9),fase=.02,ohne='w')
    for s in (-1,1):M.kasten(B,b/2+s*1.835-.115,b/2+s*1.835+.115,-.1,3.7,-.3,.10,'eisen',(.8,.8,.9),fase=.015,ohne='wv')
    for i in range(8):M.quad(B.p(b/2-1.7+i*.425,.02,-.33),B.p(b/2-1.5+i*.425,.02,-.33),B.p(b/2-1.3+i*.425,.34,-.33),B.p(b/2-1.5+i*.425,.34,-.33),'lack',(2.2,1.45,.10))
    M.kasten(B,b/2-4.6,b/2+4.6,5.15,6.05,.16,.28,'lack',(.06,.20,.24),fase=.02);schrift(M,B,'BATTERIEWERKSTATT',b/2,5.60,.46,'putz',(2.,1.75,1.0),w=.28,d=.035,weit=.10,font='LiberationSans-Bold')
    # Dach: Kies, Sheds aus Glas hinten, zwei Batterien vorn
    M.quad(B.p(0,tr+.15,0),B.p(b,tr+.15,0),B.p(b,tr+.15,-t),B.p(0,tr+.15,-t),'kies',(.55,.55,.55),teil=1.6)
    for i in range(3):
        a=2.+i*6.2;w0,w1=-6.6,-12.6;y=tr+.15;G=[B.p(a,y,w0),B.p(a+5.6,y,w0),B.p(a+5.6,y+.5,w0),B.p(a,y+.5,w0)]
        M.quad(B.p(a,y,w0),B.p(a+5.6,y,w0),B.p(a+5.6,y+2.0,w0-1.0),B.p(a,y+2.0,w0-1.0),'putz',(34/128.,.5,.5),extra=GLAS,teil=0);M.quad(B.p(a+5.6,y,w1),B.p(a,y,w1),B.p(a,y+2.0,w0-1.0),B.p(a+5.6,y+2.0,w0-1.0),'wellblech',(.75,.8,.82),teil=1.6)
        for u,sg in ((a,-1),(a+5.6,1)):q=[B.p(u,y,w0),B.p(u,y,w1),B.p(u,y+2.0,w0-1.0)];M.add(q if sg>0 else q[::-1],B.u*sg,[(0,0),(6,0),(1,-2)] if sg>0 else [(1,-2),(6,0),(0,0)],[0,1,2],'ziegel',zg)
        for j in range(1,7):u=a+5.6*j/7;M.balken(B.p(u,y,w0+.02),B.p(u,y+2.0,w0-.98),.05,.05,layer='eisen',tint=(.5,.5,.55),fase=0)
    y=tr+.15;O=[]
    for s,z in ((-1,'-'),(1,'+')):
        o=B.p(b/2+s*4.6,y,-3.1);O.append(o);M.dreh(o,[(1.75,-.1),(1.75,.34),(1.55,.42)],24,'quader',STEIN);ok=(1.45,.62,.12) if s>0 else (.10,.11,.13);un=(.10,.11,.13) if s>0 else (.30,.95,.98)
        M.dreh(o+v3(0,.42,0),[(1.40,0),(1.46,.06),(1.46,3.35)],32,'lack',un);M.dreh(o+v3(0,3.77,0),[(1.47,0),(1.47,1.55),(1.38,1.68)],32,'lack',ok if s>0 else (.9,.92,.96),extra=0 if s>0 else BLANK);M.dreh(o+v3(0,5.45,0),[(1.40,0),(1.40,.05),(1.2,.10),(.52,.12),(.50,.52),(.40,.60),(0,.60)],28,'lack',GOLD if s>0 else STAHL,extra=BLANK)
        for v in (.50,3.72):M.dreh(o+v3(0,v,0),[(1.47,0),(1.50,.03),(1.47,.06)],32,'lack',GOLD,extra=BLANK)
        q=F(o,B.u,B.v);z_=[Box(-.62,-.17,.62,.17)]+([Box(-.17,-.62,.17,.62)] if s>0 else []);P=unary_union(z_)
        for (cu,cv,g_) in ((0,2.2,0),):                 # Vorzeichen auf den Mantel gebogen
            for g in ([Box(-.62,-.17,.62,.17)] if s<0 else [Box(-.62,-.17,-.17,.17),Box(-.17,-.62,.17,.62),Box(.17,-.17,.62,.17)]):
                a0,c0,a1,c1=g.bounds;m=6
                for i in range(m):
                    x0,x1=a0+(a1-a0)*i/m,a0+(a1-a0)*(i+1)/m;w=lambda x:1.49*math.cos(x/1.49);u_=lambda x:1.49*math.sin(x/1.49);M.quad(q.p(u_(x0),cv+.42+c0,w(x0)),q.p(u_(x1),cv+.42+c0,w(x1)),q.p(u_(x1),cv+.42+c1,w(x1)),q.p(u_(x0),cv+.42+c1,w(x0)),'putz',(2.,1.9,1.6) if s<0 else (2.0,1.35,.25),extra=STROM)
    a,c=O[0]+v3(0,6.05,0),O[1]+v3(0,6.05,0);mi=(a+c)/2+v3(0,1.15,0);P=lambda p,q,h_:[p*(1-x)+q*x+v3(0,h_*4*x*(1-x),0) for x in np.linspace(0,1,12)]
    M.rohr(P(a,mi+v3(0,.0,0)-B.u*.22,.55),.075,'lack',(.12,.12,.14),n=8);M.rohr(P(mi+B.u*.22,c,.55),.075,'lack',(1.4,.16,.08),n=8);M.dreh(mi+v3(0,.22,0),[(0,.36),(.20,.34),(.24,.22),(.24,-.20),(.30,-.26),(.30,-.36)][::-1],16,'lack',GOLD,extra=BLANK)
    for i in range(4):M.dreh(mi+v3(0,.06+i*.09,0),[(.245,0),(.275,.03),(.245,.06)],16,'lack',GOLD,extra=BLANK)
    M.dreh(mi-v3(0,.14,0),[(0,-1.32),(.26,-1.28),(.50,-1.10),(.62,-.82),(.60,-.55),(.46,-.28),(.28,-.10),(.25,0)],24,'putz',(2.,1.55,.75),extra=STROM);b_=mi-v3(0,.9,0)
    # runde Blitztafel am Pfeiler
    e=B.ab(b/2+3.2-.0,0,0);g=F(B.p(b-.35,4.6,.16),B.w,B.v);c=(1.15,0);M.rohr([g.p(0,.75),g.p(1.15,.80)],.035,'eisen',(.7,.7,.75),n=6);M.rohr([g.p(0,-.2),g.p(.55,.74)],.025,'eisen',(.7,.7,.75),n=5)
    for s in (1,-1):q=g if s>0 else F(g.p(2*c[0],0,0),-g.u,g.v);M.flaeche(q,kreis(*c,.72,30),'lack',(2.1,1.45,.12),raster=9,w=.05);M.flaeche(q,ringflaeche(*c,.72,.62,30),'lack',(.05,.05,.06),raster=9,w=.056);M.flaeche(q,blitz(c[0],0,.50),'putz',(.05,.05,.06),raster=9,w=.058)
    M.leibung(g,kreis(*c,.72,30),.05,-.05,'lack',(.05,.05,.06),aussen=True,teil=9);return b_
# ---------- Feuerwerksfabrik: violett, zwei Kegeltuerme, Sternrad ----------
def feuerwerk(M,B,b,t,**k):
    M.off=(.2,.9);S,N_,R=seiten(B,b,t);p=A_(.66,.42,.98);tr=6.4;gi=4.3;st='putz';hl=(1.7,1.45,.95);c=b/2;gb=9.0;to=bogen(c,-.05,3.2,3.9,1.6,16);fe=[(x,1.15,1.35,2.6,.675,(2,4)) for x in (3.35,5.55,b-5.55,b-3.35)]+[(x,4.55,1.2,1.35,.6,(2,2)) for x in (3.35,5.55,b-5.55,b-3.35)]
    P=Polygon([(0,.7),(b,.7),(b,tr),(c+gb/2,tr),(c+gb/2,tr+.5),(c+gb/2-1.2,tr+.9),(c+gb/2-1.5,tr+2.2),(c+gb/2-2.7,tr+2.7),(c+1.3,tr+gi)]+[(c+1.3*math.cos(a),tr+gi+1.0*math.sin(a)) for a in np.linspace(.2,math.pi-.2,8)]+[(c-1.3,tr+gi),(c-gb/2+2.7,tr+2.7),(c-gb/2+1.5,tr+2.2),(c-gb/2+1.2,tr+.9),(c-gb/2,tr+.5),(c-gb/2,tr),(0,tr)])
    wand(M,B,P,[bogen(*q[:5],10) for q in fe]+[to],st,p,raster=1.1);gp=P.intersection(Box(-1,tr+.3,b+1,99));M.flaeche(B,gp,st,p*.9,raster=2,w=-.4,rueck=True);M.leibung(B,P,0,-.4,'quader',STEIN,aussen=True,offen=[lambda m,d:m[1]<tr+.2]);kr=gp.buffer(.09,join_style=1).difference(gp).intersection(Box(-1,tr+.32,b+1,99));M.flaeche(B,kr,'quader',STEIN,raster=9,w=.07);M.flaeche(B,kr,'quader',STEIN,raster=9,w=-.47,rueck=True)
    for g in (kr.geoms if hasattr(kr,'geoms') else [kr]):M.leibung(B,g,.07,-.47,'quader',STEIN,aussen=True,teil=9)
    for q in fe:fen(M,B,*q[:5],spr=q[5],farbe=hl,ring='quader',rt=STEIN,schluss=True)
    bogenring(M,B,c,-.05,3.2,3.9,1.6,'quader',STEIN,breite=.36,vor=.08);tuer(M,B,c,-.05,3.2,3.9,1.6,tiefe=.35,layer='lack',tint=(1.5,.85,.12))
    for f,l,m in ((S,t,3),(N_,t,3),(R,b,5)):
        fl=[(l*(i+.5)/m,1.15,1.35,2.6,.675,(2,4)) for i in range(m)];wand(M,f,Box(0,.7,l,tr),[bogen(*q[:5],8) for q in fl],st,p,raster=1.4)
        for q in fl:fen(M,f,*q[:5],spr=q[5],farbe=hl,ring='quader',rt=STEIN,schluss=False)
    for f,l in ((B,b),(S,t),(N_,t),(R,b)):
        for a,d in (((0,c-1.6),(c+1.6,b)) if f is B else ((-.08,l+.08),)):M.kasten(f,a,d,-.5,.78,-.05,.10,'feldstein',(1.1,1.05,1.1),fase=.03,ohne='wv',teil=1.5)
        if f is not B:gesims(M,f,l,tr-.3,((0,.16,.12),(.16,.34,.30)),l=1,r=1)
        else:
            for a,d in ((0,c-gb/2),(c+gb/2,b)):gesims(M,f.ab(a,0,0),d-a,tr-.3,((0,.16,.12),(.16,.34,.30)))
    gesims(M,B,b,4.12,((0,.12,.08),(.12,.20,.13)))
    y=walmdach(M,B.ab(0,0,-.4),b,t-.4,tr+.05,2.6,(b-t+1.5,.0),ue=.35,layer='schiefer',tint=(1.0,.85,1.35))
    # Rundtuerme an den Ecken
    for s,u in ((-1,.55),(1,b-.55)):
        o=B.p(u,0,-.35);r=1.62;M.dreh(o,[(r+.16,-.5),(r+.16,.72),(r+.05,.80)],22,'feldstein',(1.1,1.05,1.1),umf=12);M.dreh(o,[(r,.8),(r,tr+1.7)],22,st,p*1.02,umf=10.2)
        for v in (4.12,tr-.3,tr+1.55):M.dreh(o,[(r,v),(r+.16,v+.02),(r+.16,v+.18),(r,v+.20)],22,'quader',STEIN)
        for a in (-.95,-.15,.65) if s<0 else (.95,.15,-.65):
            d=B.w*math.cos(a)+B.u*math.sin(a);q=F(o+d*(r-.02),np.cross(B.v,d),B.v)
            for v,h_ in ((1.5,2.0),(tr+.1,1.15)):
                g=bogen(0,v,.72,h_,.36,8);M.flaeche(q,g.buffer(.11,join_style=2).difference(g),'quader',STEIN,raster=9,w=.07);M.leibung(q,g.buffer(.11,join_style=2),.07,-.10,'quader',STEIN,aussen=True,teil=9);M.leibung(q,g,.07,-.02,'quader',STEIN,teil=9);M.flaeche(q,g,'putz',(int(M.rng.integers(12,60))/128.,.6,.6),raster=9,w=.028,extra=GLAS);M.kasten(q,-.02,.02,v,v+h_-.05,.0,.05,'lack',hl,ohne='wvV')
        yt=tr+1.72;M.dreh(o+v3(0,yt,0),[(r+.42,-.05),(r+.46,.03),(r*.86,1.15),(r*.52,2.75),(r*.20,4.3),(.05,5.1)],20,'schiefer',(1.15,.80,1.7),umf=10);M.dreh(o+v3(0,yt-.05,0),[(r-.05,-.02),(r+.42,.0)],20,'planken',(.8,.7,.7));M.dreh(o+v3(0,yt+5.0,0),[(.06,0),(.10,.08),(.04,.18),(.04,.7),(.17,.86),(.21,1.02),(.17,1.18),(0,1.30)],12,'lack',GOLD,extra=BLANK)
        for i in range(3):a=i*2.1+.4;d=B.w*math.cos(a)+B.u*math.sin(a);n_=ein(d*2.75+B.v*(r*.34));q=F(o+v3(0,yt+1.95,0)+d*(r*.69)+n_*.05,np.cross(B.v,d),ein(np.cross(n_,np.cross(B.v,d))));platte(M,q,Polygon([(R_*math.sin(j*math.pi/5),R_*math.cos(j*math.pi/5)) for j in range(10) for R_ in ((.36 if j%2==0 else .15),)]),-.02,.03,'lack',GOLD,extra=BLANK,rueck=False)
    # Sternrad im Giebel
    m=(c,tr+2.05);M.dreh(B.p(*m,0),[(1.72,0),(1.72,.10),(1.58,.15),(1.55,.05),(0,.05)],40,'lack',(.12,.07,.24),achse=B.w)
    for i in range(16):
        a=i*math.pi/8;fa=((1.9,.35,.25),(1.9,1.35,.25),(.30,1.35,1.7),(1.6,.45,1.6))[i%4];l=1.45 if i%2==0 else 1.08;q=F(B.p(m[0],m[1],.06),B.u*math.cos(a)-B.v*math.sin(a),B.v*math.cos(a)+B.u*math.sin(a));M.flaeche(q,Polygon([(-.035,.30),(.035,.30),(.095,l-.18),(0,l),(-.095,l-.18)]),'putz',fa,raster=9,w=.03,extra=STROM)
        M.dreh(q.p(0,l+.02,.03),[(.0,-.07),(.06,-.03),(.07,.02),(0,.07)],7,'putz',fa,extra=STROM)
    M.dreh(B.p(*m,.05),[(.27,0),(.24,.09),(.12,.14),(0,.15)],18,'putz',(2.,1.6,.7),achse=B.w,extra=STROM)
    M.kasten(B,c-4.15,c+4.15,4.42,5.18,.02,.12,'lack',(.12,.07,.24),fase=.02);schrift(M,B,'FEUERWERKSFABRIK',c,4.80,.42,'putz',(2.0,1.45,.40),w=.12,d=.035,weit=.10);return B.p(*m,.1)
# ---------- Lichtspiele: Kino mit Leuchtreklame ----------
def kino(M,B,b,t,**k):
    M.off=(.1,.2);S,N_,R=seiten(B,b,t);p=A_(.98,.80,.62);nb=(.10,.14,.30);tr=9.2;c=b/2;P=Polygon([(0,-.4),(b,-.4),(b,tr),(c+3.6,tr),(c+3.6,tr+.9),(c+2.2,tr+.9),(c+2.2,tr+1.9),(c-2.2,tr+1.9),(c-2.2,tr+.9),(c-3.6,tr+.9),(c-3.6,tr),(0,tr)]);ein_=Box(1.4,-.3,b-1.4,3.5)
    fe=[(1.35,5.0,1.1,3.0),(b-1.35,5.0,1.1,3.0)];wand(M,B,P,[bogen(*q) for q in fe]+[ein_],'putz',p,raster=1.1);M.leibung(B,P,0,-.5,'quader',STEIN,aussen=True,offen=[lambda m,d:m[1]<tr-.05]);M.flaeche(B,P.intersection(Box(-1,tr-.4,99,99)),'putz',p*.9,raster=2,w=-.5,rueck=True)
    for q in fe:fenster(M,B,*q,spr=(1,5),farbe=nb,licht=24)
    for i,u in enumerate((-3.15,-2.65,2.65,3.15)):M.kasten(B,c+u-.14,c+u+.14,3.9,tr+(1.25 if abs(u)<3 else .75),-.02,.24,'putz',A_(1.6,1.45,1.15),fase=.03,ohne='w',teil=2)
    for i in range(7):u=c-1.8+i*.6;M.kasten(B,u-.10,u+.10,4.6,tr+1.55-abs(i-3)*.18,-.02,.14,'lack',nb,fase=.02,ohne='w',teil=2)
    M.kasten(B,0,b,-.5,.6,-.05,.08,'quader',A_(*STEIN)*.7,fase=.02,ohne='wv',teil=1.5) if 0 else None
    # Foyer hinter Glastueren, Vordach mit Lampen
    f=B.ab(1.4,0,0);w=b-2.8;M.quad(f.p(0,.06,.0),f.p(w,.06,.0),f.p(w,.06,-1.6),f.p(0,.06,-1.6),'platten',(.9,.55,.45),teil=.8);M.quad(f.p(0,3.488,-1.6),f.p(w,3.488,-1.6),f.p(w,3.488,0),f.p(0,3.488,0),'putz',(1.6,1.4,1.0),teil=1.);M.flaeche(F(f.p(.012,0,0),-f.w,f.v),Box(0,0,1.6,3.5),'putz',(1.2,.30,.26),raster=1);M.flaeche(F(f.p(w-.012,0,-1.6),f.w,f.v),Box(0,0,1.6,3.5),'putz',(1.2,.30,.26),raster=1)
    r=f.ab(0,0,-1.6);n=5;M.flaeche(r,Box(0,.0,w,2.62),'lack',(.25,.12,.08),raster=3,w=-.04)
    for i in range(n):a,d=w*i/n+.05,w*(i+1)/n-.05;M.kasten(r,a,d,.06,2.62,-.05,.0,'lack',(1.3,.75,.25),ohne='wv');M.flaeche(r,Box(a+.14,.35,d-.14,2.45),'putz',(16/128.,.6,.5),raster=9,w=.004,extra=GLAS);M.rohr([r.p(d-.10,.95,.05),r.p(d-.10,1.55,.05)],.02,'lack',GOLD,n=6,extra=BLANK)
    M.flaeche(r,Box(0,2.62,w,3.5),'putz',(1.2,.30,.26),raster=1);va=2.3;g=B.ab(.7,3.55,0);gb=b-1.4
    M.kasten(g,0,gb,0,.78,-.05,va,'lack',nb,fase=.05,teil=1.4,ohne='w');M.kasten(g,.14,gb-.14,.12,.66,va,va+.02,'putz',(1.75,1.6,1.2),extra=STROM,ohne='w');schrift(M,g,'HEUTE: DER ERSTE FUNKE',gb/2,.40,.30,'lack',(.05,.05,.07),w=va+.02,d=.01,font='LiberationSans-Bold',weit=.10)
    for s,u in ((-1,0),(1,gb)):q=F(g.p(u,0,0 if s>0 else 0),g.w*(1 if s<0 else 1),g.v);q=F(g.p(u,0,0),g.w,g.v) if s<0 else F(g.p(u,0,va),-g.w,g.v);M.flaeche(q,Box(.14,.12,va-.14,.66),'putz',(1.75,1.6,1.2),raster=9,w=.02,extra=STROM)
    for i in range(int(gb/.34)):M.dreh(g.p(.17+i*.34,-.015,va-.12),[(0,-.05),(.045,-.02),(.05,.02)],7,'putz',(2.,1.5,.7),extra=STROM);M.dreh(g.p(.17+i*.34,.80,va-.05),[(.05,-.02),(.045,.03),(0,.06)],7,'putz',(2.,1.5,.7),extra=STROM)
    for i in range(6):
        for j in range(3):M.dreh(g.p(1.0+i*(gb-2)/5,-.01,.45+j*.62),[(0,-.04),(.06,-.015),(.07,.02)],7,'putz',(2.,1.6,.9),extra=STROM)
    # Fahnenschild KINO an der Ecke, Plakate
    q=F(B.p(b-.45,0,.10),B.w,B.v);M.kasten(q,.25,1.25,4.6,9.4,-.14,.14,'lack',(1.25,.10,.10),fase=.05,teil=1.6);M.kasten(q,.30,1.20,9.4,9.75,-.10,.10,'lack',nb,fase=.04)
    for v in (5.2,7.0,8.8):M.kasten(q,0,.25,v-.05,v+.05,-.05,.05,'eisen',(.6,.6,.65))
    for s in (1,-1):
        e=q if s>0 else F(q.p(1.5,0,0),-q.u,q.v)
        for i,z in enumerate('KINO'):leuchtschrift(M,e,z,.75,8.75-i*1.10,.66,(2.,1.35,.35),w=.09)
        for x in (.31,1.19):M.kasten(e,x-.02,x+.02,4.75,9.25,.14,.16,'putz',(1.9,.35,.65),extra=STROM,ohne='w')
    for u,fa,tx in ((.70,(.95,.42,.12),'FUNKE'),(b-.70,(.12,.42,.60),'BLITZ')):M.kasten(B,u-.50,u+.50,.95,2.55,.0,.06,'lack',GOLD,extra=BLANK,ohne='w');M.flaeche(B,Box(u-.44,1.01,u+.44,2.49),'putz',fa,raster=9,w=.064);platte(M,B,blitz(u,1.88,.42),.064,.070,'putz',(2.,1.7,.6),rueck=False);schrift(M,B,tx,u,1.22,.17,'putz',(1.9,1.8,1.5),w=.064,d=.004,font='LiberationSans-Bold')
    zg=(.9,.85,.82)
    for f,l in ((S,t),(N_,t),(R,b)):                # Seiten und Rueckwand: Sockel, Lisenen, Gesims, Gemaelde, Plakate, Notausgang
        no=[bogen(l-2.4,.0,1.5,2.5,.0)] if f is R else [];M.flaeche(f,Box(0,-.4,l,tr).difference(unary_union(no)) if no else Box(0,-.4,l,tr),'ziegel',zg,raster=1.4,off=M.off);M.kasten(f,-.02,l,tr-.02,tr+.12,-.3,.10,'quader',STEIN,fase=.02);M.kasten(f,0,l-(3.3 if no else 0),-.4,.55,.0,.07,'quader',A_(*STEIN)*.85,fase=.02,ohne='w',teil=1.8);M.kasten(f,0,l,3.55,3.78,.0,.09,'quader',STEIN,fase=.02,ohne='w',teil=2.);m=4 if l>13 else 3
        for i in range(m+1):x=.26+(l-.52)*i/m;M.kasten(f,x-.26,x+.26,.55,3.55 if f is N_ and 0<i<m else tr-.02,.0,.12,'ziegel',A_(*zg)*.9,fase=.02,ohne='wv',teil=1.6)
        for q in no:M.leibung(f,q,0,-.12,'ziegel',A_(*zg)*.7);M.flaeche(f,q,'lack',(.12,.16,.20),raster=2,w=-.12);[M.rohr([f.p(l-2.4+s*.12,1.0,-.07),f.p(l-2.4+s*.12,1.35,-.07)],.016,'lack',STAHL,n=5,extra=BLANK) for s in (-1,1)];schrift(M,f,'BÜHNE',l-2.4,2.78,.20,'lack',(1.5,1.4,1.2),w=.01,d=.02,font='LiberationSans-Bold')
    wandbild(M,N_,.75,t-.75,4.15,tr-.45,'licht')
    for f,l,X in ((N_,t,(1.95,5.3,8.7,12.05)),(S,t,(5.3,8.7)),(R,b,(2.2,6.))):
        for i,u in enumerate(X):fa,tx=(((.95,.42,.12),'FUNKE'),((.12,.42,.60),'BLITZ'),((.42,.10,.34),'GLUT'),((.10,.38,.22),'DAMPF'))[(i+int(l))%4];M.kasten(f,u-.62,u+.62,.95,2.85,.0,.07,'lack',GOLD,extra=BLANK,ohne='w');M.flaeche(f,Box(u-.55,1.02,u+.55,2.78),'putz',fa,raster=9,w=.074);platte(M,f,blitz(u,2.08,.48),.074,.084,'putz',(2.,1.7,.6),rueck=False);schrift(M,f,tx,u,1.26,.20,'putz',(1.9,1.8,1.5),w=.074,d=.006,font='LiberationSans-Bold')
    M.rohr([R.p(.7,.4,.12),R.p(.7,tr,.12)],.05,'kupfer',(1,1,1),n=6)
    M.quad(B.p(0,tr-.3,-.1),B.p(b,tr-.3,-.1),B.p(b,tr-.3,-t),B.p(0,tr-.3,-t),'kies',(.5,.5,.5),teil=2.5);return tr
