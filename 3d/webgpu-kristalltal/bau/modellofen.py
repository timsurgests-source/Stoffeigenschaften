# Ottos Schnittmodell neben der Giesshalle: ein aufgeschnittener Hochofen auf einem Steinsockel. Alle Masse in Metern, h = Hoehe ueber dem Sockel.
# Hier entsteht nur, was fest ist. Schuettung, Schmelze, Glut, Kuebel und Schilder zeichnet src/modellofen.js (dort stehen HOHL und die Orte noch einmal)
from huette import *
HEISS=14                                                                     # Sonderwert: Mauerwerk innen, glueht im Betrieb je nach Hoehe (stadt.js)
SOCKEL=.30;OFFEN=math.radians(108)                                             # Oberkante des Sockels; der Mantel fehlt vorn zwischen +108 und -108 Grad (180 = vorn)
HOHL=[(.36,.26),(.36,.60),(.50,.86),(.50,.96),(.32,1.86),(.32,2.02)]           # Hohlraum (Radius, Hoehe): Gestell, Rast, Kohlensack, Schacht, Gicht
MANTEL=[(.52,.20),(.52,.62),(.625,.86),(.625,.98),(.435,1.88),(.435,2.02)]
BLAUGRAU=(.10,.27,.33);HELLGRAU=(.52,.55,.56);SCHNITT=(.86,.10,.05);DUNKEL_=(.13,.15,.16);WEISS_=(1.35,1.33,1.26);SCHAM=np.array((1.50,1.18,.72));UVS=5.
r_an=lambda P,h:float(np.interp(h,[p[1] for p in P],[p[0] for p in P]))
def modellofen(M,x,z,y):                                                        # Mitte des Ofens auf dem Boden, Blick von Westen
    g=F((x,y,z),(0,0,1),UP);f=g.ab(0,SOCKEL,0);c=f.o;R=lambda t,r,h:c+v3(math.cos(t)*r,h,math.sin(t)*r)
    # Sockel aus Quadern mit Deckplatte und Messingschild
    M.kasten(g,-1.60,1.64,-.25,.245,-.70,.76,'quader',STEIN*.80,fase=.02,ohne='v',teil=.6);M.kasten(g,-1.66,1.70,.245,SOCKEL,-.74,.82,'platten',(.95,.92,.90),fase=.012,teil=.4)
    s=g.ab(0,.125,.76);M.kasten(s,-.90,.90,-.075,.075,.0,.012,'kupfer',(1.0,.70,.24),fase=.009,ohne='w',extra=BLANK);schrift(M,s,'HOCHOFEN \u00b7 SCHNITTMODELL',0,0,.070,'stahl_neu',(.05,.035,.025),w=.0145,d=.004);[M.dreh(s.p(a,b,.012),[(.009,0),(.007,.005),(0,.007)],6,'eisen',(.5,.42,.3),achse=s.w) for a in (-.87,.87) for b in (-.05,.05)]
    # Fundament, Mantel aus Stahl, Auskleidung aus Schamotte (Steine in passender Groesse: Muster enger gelegt)
    D=lambda p,n,l,t,uv=1.,o=0.,**k:(M.dreh(c+UP*o,p,n,l,t,**k),M.UV.__setitem__(-1,M.UV[-1]*uv));V_=dict(von=-OFFEN,bis=OFFEN)
    D([(.68,0),(.68,.15),(.64,.20),(0,.20)],36,'quader',(.95,.90,.86),glatt=False);D(MANTEL,34,'stahl_neu',BLAUGRAU,**V_);D([(.435,2.02),(.32,2.02)],34,'eisen',(.5,.46,.44),**V_)
    fein=lambda P,k:[(misch_(a[0],b[0],i/k),misch_(a[1],b[1],i/k)) for a,b in zip(P,P[1:]) for i in range(k)]+[P[-1]];misch_=lambda a,b,t:a+(b-a)*t
    D(fein(HOHL,2)[::-1],30,'quader',SCHAM,UVS,extra=HEISS,**V_);D([(.36,.26),(0,.26)],30,'quader',SCHAM*.8,UVS,extra=HEISS);D([(.52,.20),(.52,.26),(.36,.26)],16,'quader',SCHAM,UVS,von=OFFEN,bis=2*math.pi-OFFEN,glatt=False)
    kern=[(r_an(HOHL,h)*.84,h) for h in (.44,.60,.73,.86,.96,1.18,1.40,1.62,1.84)]+[(.16,1.885),(0,1.89)];D(kern,30,'halde',(.46,.38,.36),2.6,extra=HEISS)   # Schuettung: dunkler Kern, davor liegen im Spiel die beweglichen Stuecke
    for s_ in (-1,1):                                                              # Schnittflaechen: Schamotte hell, Stahl rot
        t=s_*OFFEN;d=v3(math.cos(t),0,math.sin(t));q=F(c,d*s_,UP);A=[(r-.022,h) for r,h in MANTEL];P=lambda l:Polygon([(r*s_,h) for r,h in l]).buffer(0);M.flaeche(q,P(HOHL+A[::-1]),'quader',SCHAM*1.12,raster=.16);M.UV[-1]*=UVS;M.flaeche(q,P(A+MANTEL[::-1]),'stahl_neu',SCHNITT,raster=.3)
        for i in range(19):                                                        # Fugen im Mauerwerk
            h=.345+i*.09;a,b=r_an(HOHL,h),r_an(A,h);M.flaeche(q,Box(min(a*s_,b*s_),h-.003,max(a*s_,b*s_),h+.003),'quader',SCHAM*.50,w=.0015)
            if i<18:m=(a+b)/2+(.02 if i%2 else -.02);M.flaeche(q,Box(m*s_-.003,h+.003,m*s_+.003,h+.087),'quader',SCHAM*.50,w=.0015)
        for h in (.30,.66,.93,1.28,1.60,1.93):r=r_an(MANTEL,h);M.flaeche(q,Box(min(r*s_,(r+.016)*s_),h,max(r*s_,(r+.016)*s_),h+.034),'stahl_neu',SCHNITT)
    for h in (.30,.66,.93,1.28,1.60,1.93):                                          # genietete Baender
        r=max(r_an(MANTEL,h),r_an(MANTEL,h+.034));M.dreh(c+UP*h,[(r-.01,0),(r+.016,0),(r+.016,.034),(r-.01,.034)],34,'stahl_neu',DUNKEL_,glatt=False,**V_)
        for i in range(-9,10):
            t=i*math.radians(11.4)
            if abs(t)>.6:M.dreh(R(t,r+.016,h+.017),[(.0075,0),(.0055,.005),(0,.0065)],5,'eisen',(.62,.58,.54),achse=v3(math.cos(t),0,math.sin(t)))
    # Heisswind: Leitung von links, Ring, Duesen in das Gestell
    HW=(.56,.40,.34);RW=.80;hw=.93;W_=math.radians(113);T_=np.linspace(-W_,W_,27);M.rohr([R(t,RW,hw) for t in T_],.060,'stahl_neu',HW,n=12)
    for s_ in (-1,1):
        t=s_*W_;a=v3(-math.sin(t),0,math.cos(t))*s_;p=R(t,RW,hw);M.dreh(p,[(.060,0),(.045,0)],12,'stahl_neu',SCHNITT,achse=a);M.dreh(p,[(.045,0),(.045,-.03),(0,-.03)],12,'eisen',(.2,.16,.15),achse=a,glatt=False,extra=HEISS)
        for t in (math.radians(98),math.radians(66),math.radians(30)):
            t*=s_;M.rohr([R(t,.80,.885),R(t,.775,.74),R(t,.68,.645),R(t,.52,.595),R(t,.345,.575)],[.030,.028,.025,.021,.015],'eisen',(.72,.62,.56),n=8);M.dreh(R(t,.345,.575),[(.015,0),(0,.0)],8,'eisen',(.5,.4,.35),achse=v3(-math.cos(t),-.05,-math.sin(t)),extra=HEISS);M.dreh(R(t,.515,.594),[(0,0),(.040,0),(.040,.018),(0,.020)],10,'eisen',(.42,.38,.36),achse=v3(math.cos(t),0,math.sin(t)),glatt=False);M.balken(R(t*.86,.60,hw),R(t*.86,.76,hw),.022,.022,layer='stahl_neu',tint=DUNKEL_,fase=0)
    e=f.p(-RW*math.sin(math.radians(104)),hw,-RW*math.cos(math.radians(104)));k=e[2]-c[2];q=f.ab(0,hw,-RW*math.cos(math.radians(104)));M.rohr([q.p(k,0,0),q.p(-1.46,0,0)],.055,'stahl_neu',HW,n=12);fl=lambda p,d,r:M.dreh(np.asarray(p)-ein(d)*.012,[(r,0),(r+.026,0),(r+.026,.024),(r,.024)],14,'eisen',(.50,.46,.43),achse=ein(d),glatt=False);[fl(q.p(u,0,0),q.u,.055) for u in (-.96,-1.24,-1.46)]
    M.dreh(q.p(-1.47,0,0),[(.055,0),(.042,0),(.042,-.05),(0,-.05)],12,'eisen',(.2,.16,.15),achse=-q.u,glatt=False);stuetze=lambda p,b=.022:(M.balken(p,(p[0],c[1],p[2]),b,b,hoch=(1,0,0),layer='stahl_neu',tint=DUNKEL_,fase=0),M.kasten(F((p[0],c[1],p[2]),(0,0,1),UP),-.05,.05,0,.012,-.05,.05,'stahl_neu',DUNKEL_));stuetze(q.p(-1.10,-.05,0));stuetze(q.p(-1.38,-.05,0));M.flaeche(q,Polygon([(-1.20,-.010),(-1.09,-.010),(-1.09,-.028),(-1.04,0),(-1.09,.028),(-1.09,.010),(-1.20,.010)]),'putz',WEISS_,raster=1,w=.0565)
    # Gicht: Haube, Trichter mit Erz, Koks und Kalk, Rohr fuer das Gas nach rechts
    D([(.435,2.02),(.425,2.05),(.22,2.13),(.205,2.17),(.29,2.33),(.305,2.33)],28,'stahl_neu',BLAUGRAU);D([(0,2.135),(.20,2.13),(.415,2.045),(.425,2.02)],28,'eisen',(.42,.38,.36));D([(.305,2.33),(.285,2.33),(.242,2.265),(0,2.275)],28,'halde',(.36,.30,.28),2.6,glatt=False);q_=np.random.default_rng(5)
    for i in range(46):a,d=q_.uniform(0,6.28),.205*math.sqrt(q_.random());s=q_.uniform(.022,.036);p=c+v3(math.cos(a)*d,2.295+.045*(1-d/.2)+q_.uniform(-.012,.012),math.sin(a)*d);k=i%7;M.kasten(F(p,(math.cos(i),.3,math.sin(i)),(.2,1,.1*i%1)),-s,s,-s*.8,s*.8,-s*.9,s*.9,'fels',np.array((1.1,.52,.40) if k<3 else (.20,.20,.22) if k<6 else (1.9,1.95,1.9))*q_.uniform(.85,1.2),ohne='v')
    G=[f.p(.20,2.09,.02),f.p(.33,2.265,.02),*[f.p(.62+.30*math.sin(w),2.165+.30*math.cos(w),.02) for w in np.linspace(-.92,.92,11)],f.p(1.22,1.95,.02)];M.rohr(G,.060,'stahl_neu',HELLGRAU,n=12);[fl(G[i]*(1-t)+G[i+1]*t,G[i+1]-G[i],.060) for i,t in ((0,.75),(12,.06),(12,.52),(12,1.))];d=ein(G[-1]-G[-2]);M.dreh(G[-1],[(.060,0),(.046,0),(.046,-.05),(0,-.05)],12,'eisen',(.16,.15,.15),achse=d,glatt=False)
    m_=G[12]*.40+G[13]*.60;stuetze(m_+v3(.13,0,0),.028);M.balken(m_+v3(.13,-.02,0),m_+v3(.05,-.02,0),.03,.03,layer='stahl_neu',tint=DUNKEL_,fase=0)
    # Schraegaufzug von links zur Gicht (der Kuebel faehrt im Spiel)
    a,b=f.p(-1.47,.03,-.0),f.p(-.33,2.40,-.0);d=ein(b-a);n=ein(kr3(d,(1,0,0)));n=n if n[1]>0 else -n;L=float(np.linalg.norm(b-a))
    for s_ in (-1,1):M.balken(a+v3(s_*.085,0,0),b+v3(s_*.085,0,0),.020,.050,hoch=n,layer='stahl_neu',tint=GELB,fase=0);M.rohr([a+v3(s_*.060,0,0)+n*.032,b+v3(s_*.060,0,0)+n*.032],.008,'eisen',(.75,.72,.70),n=6)
    for i in range(17):p=a+d*L*(i+.5)/17;M.balken(p-v3(.080,0,0),p+v3(.080,0,0),.016,.030,hoch=n,layer='stahl_neu',tint=GELB,fase=0,ohne='vV')
    for t_,h in ((.62,1.50),(.90,2.16)):p=a+(b-a)*t_-n*.03;[M.balken(p+v3(s_*.085,0,0),v3(c[0]+s_*.085,p[1]-.02,c[2]-r_an(MANTEL,min(2.0,p[1]-c[1]))+.01),.020,.030,layer='stahl_neu',tint=DUNKEL_,fase=0) for s_ in (-1,1)]
    M.kasten(F(a-UP*.03,(0,0,1),UP),-.10,.14,0,.02,-.13,.13,'stahl_neu',DUNKEL_)
    # Abstiche: oben laeuft Schlacke, ganz unten Roheisen in eine Rinne und dann in die Pfanne
    for t,h,u1,h1,(pu,pr,ph,pb) in ((84,.455,1.235,.400,(1.33,.120,.235,.085)),(100,.292,.875,.262,(.965,.112,.190,.015))):
        t=math.radians(t);w=-.53*math.cos(t);u0=.53*math.sin(t);q=f.ab(0,0,w);M.kasten(F(R(t,.525,h),(-math.sin(t),0,math.cos(t)),UP),-.055,.055,-.045,.055,-.02,.02,'eisen',(.42,.38,.36),fase=.009);p0,p1=q.p(u0,h-.026,0),q.p(u1,h1-.026,0);M.balken(p0,p1,.076,.014,layer='eisen',tint=(.52,.44,.40),fase=0);[M.balken(p0+v3(s_*.034,.021,0),p1+v3(s_*.034,.021,0),.012,.040,layer='eisen',tint=(.52,.44,.40),fase=0) for s_ in (-1,1)]
        if u1>1:stuetze(q.p(1.14,h1-.02,0),.020)
        p=q.p(pu,pb,0);M.dreh(p,[(0,0),(pr*.72,0),(pr*.80,.012),(pr*.98,ph-.012),(pr*1.08,ph-.010),(pr*1.08,ph),(pr*.90,ph),(pr*.70,.022),(0,.020)],22,'rost',(1.0,.72,.62) if u1<1 else (.62,.66,.72));[M.dreh(p+v3(0,ph*.60,s_*pr*.88),[(.022,0),(.022,.022),(0,.022)],8,'eisen',(.5,.46,.44),achse=(0,0,s_),glatt=False) for s_ in (-1,1)]
        if pb>.05:[M.balken(p+v3(sx*.06,-.004,sz*.06),p+v3(sx*.075,-pb,sz*.075),.018,.018,hoch=(1,0,0),layer='stahl_neu',tint=DUNKEL_,fase=0) for sx in (-1,1) for sz in (-1,1)]
    return c
