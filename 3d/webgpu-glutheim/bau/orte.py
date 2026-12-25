# Orte rund um den Markt: Muehle, Wetterstation, Uebungshaus der Feuerwehr, Koehlerei, Grillplatz, Steinbruch, Feuerwehrauto, Marktdinge
from wahrzeichen import *
from shapely.geometry import Point
from anlagen import marktstand,sack,windpumpe,bank_
LEDER=(.34,.14,.08);LAUB=(.62,.95,.42)
kugel=lambda M,p,r,layer,ton,n=8,extra=0,flach=1.:M.dreh(np.asarray(p,float)-UP*r*flach,[(r*math.sin(t),r*flach*(1-math.cos(t))) for t in np.linspace(0,math.pi,max(4,n//2+1))],n,layer,ton,extra=extra)
def wand_(M,f,u0,u1,v0,v1,w,layer,ton,raster=1.):M.flaeche(f,Box(u0,v0,u1,v1),layer,ton,raster=raster,w=w,off=M.off)
def russ(M,ab,orte,r=1.1,st=.8):              # Russ ueber Oeffnungen: dunkelt die Farbe aller Punkte ab Block ab; orte = Punkte, Fahne zieht nach oben
    for i in range(ab,len(M.P)):
        P=M.P[i];k=np.ones(len(P))
        for o in orte:d=P-np.asarray(o);h=np.hypot(d[:,0],d[:,2]);y=d[:,1];q=np.sqrt((h/r)**2+np.where(y>0,y/(2.1*r),y/(.45*r))**2);k*=1-st*np.exp(-q*q*1.6)
        M.T[i]=M.T[i]*k[:,None]
def blumenkasten(M,f,u,v,b,ton=None):          # Kasten mit Geranien vor dem Fenster
    q=M.rng;M.kasten(f,u-b/2,u+b/2,v,v+.17,.04,.24,'planken',(.85,.70,.58),fase=.008,ohne='w');c=((1.5,.12,.08),(1.6,.35,.45),(1.5,1.4,1.3))[int(q.integers(3))] if ton is None else ton
    for i in range(round(b/.11)):kugel(M,f.p(u-b/2+.06+(b-.12)*i/max(1,round(b/.11)-1),v+.20+q.uniform(-.02,.05),.14+q.uniform(-.05,.06)),q.uniform(.06,.095),'wiese',np.array(LAUB)*q.uniform(.8,1.3),n=5)
    for i in range(round(b/.075)):kugel(M,f.p(u-b/2+.04+(b-.08)*q.random(),v+.25+q.uniform(-.05,.07),.15+q.uniform(-.09,.11)),q.uniform(.024,.040),'putz',c,n=4)
# ---------- Muehle am Bach (Front nach Osten) ----------
def knall(M,f):                                # Zeichen fuer Explosion
    M.flaeche(f,Polygon([((.075 if i%2 else .155)*math.cos(i*math.pi/9+.2),.115+(.075 if i%2 else .155)*math.sin(i*math.pi/9+.2)*.9) for i in range(18)]).buffer(0),'putz',(.03,.03,.03),raster=9,w=.003)
def muehle(M,B,b=10.,t=9.):
    K=haus(M,B,b,t,eg=3.3,og=2.9,gi=4.9,first='w',unten='basalt',oben='planken',uton=(1.,.93,.86),giebel='bretter',dachart='schindel',laden=(.22,.36,.30),frei=(1,1,1),kragen=0,tuer_u=.44,fenster_eg=(.69,.893),vor=1);C=K['C'];tr=K['tr'];h=HOLZ
    schild(M,C.ab(0,0,.02),'M\u00dcHLE',b*.44,3.68,2.5,.52,(.20,.10,.05));y=tr+3.55;M.balken(C.p(b/2,y,-1.2),C.p(b/2,y,1.35),.20,.24,tint=h);M.balken(C.p(b/2,y-.75,.03),C.p(b/2,y-.12,.85),.13,.13,tint=h);M.dreh(C.p(b/2-.05,y-.28,1.15),[(.0,0),(.14,0),(.10,.05),(.14,.10),(0,.10)],14,'eisen',EIS,achse=C.u)
    M.rohr([C.p(b/2,y-.42,1.15),C.p(b/2,5.2,1.15)],.014,'putz',(.74,.60,.40),n=5);sack(M,*C.p(b/2,4.55,1.15),.3,l=.52,b=.46,h=.62,ton=(1.2,1.08,.88));warnschild(M,B,2.05,1.62,knall,['VORSICHT','MEHLSTAUB'],.86)
    for u,w,d in ((5.75,.55,.2),(6.35,.75,1.1),(6.05,.62,.6)):sack(M,*B.p(u,0 if d!=.6 else .25,w),d,ton=(1.25,1.14,.94))
    return K
# ---------- Wetterstation (Tuer nach Sueden) ----------
def wetterstation(M,x,z,y):                    # liefert Orte der bewegten Teile
    c=v3(x,y,z);r=2.7;k8=1/math.cos(math.pi/8);W=2*r*math.tan(math.pi/8);ok=dict(von=math.pi/8,bis=2*math.pi+math.pi/8);holz=HOLZ*1.05;M.dreh(c,[((r+.5)*k8,-1.4),((r+.5)*k8,.28),((r+.38)*k8,.34)],8,'basalt',(.95,.95,.98),glatt=False,umf=19,deckel=True,**ok)
    for i in range(8):
        a=math.pi/4*i;n=v3(math.cos(a),0,math.sin(a));u=v3(math.sin(a),0,-math.cos(a));f=F(c+n*r-u*W/2+UP*.34,u,UP)
        if i==2:mauer_wand(M,f,W,0,2.75,[dict(u=W/2,v=.01,b=1.0,h=2.1,s=0)],'planken',(1.15,1.02,.90),einf=False);tuer(M,f,W/2,.01,1.0,2.1,.02,tiefe=.10,layer='lack',tint=(.20,.40,.52),zwei=False);tuerf=f
        else:fachwand(M,f,W,0,2.75,(1.15,1.02,.90),holz,fe=[1],n=3,grund='planken',kreuz=False)
        M.balken(f.p(0,-.05,-.02),f.p(0,2.75,-.02),.2,.2,tint=holz)
    M.dreh(c,[((r+.62)*k8,2.92),((r+.55)*k8,3.0),(1.18*k8,4.72),(1.10*k8,4.75)],8,'kupfer',(1,1,1),glatt=False,umf=15,**ok);M.dreh(c,[((r+.60)*k8,2.93),(r*.9,3.05)][::-1],8,'planken',(.6,.5,.44),glatt=False,**ok)
    for i in range(8):a=math.pi/4*i;n=v3(math.cos(a),0,math.sin(a));u=v3(math.sin(a),0,-math.cos(a));f=F(c+n*1.02-u*.42+UP*4.7,u,UP);M.quad(f.p(.05,.08,0),f.p(.79,.08,0),f.p(.79,.78,0),f.p(.05,.78,0),'putz',(.8,1.,M.rng.random()),extra=GLAS);M.balken(f.p(0,0,0),f.p(0,.9,0),.10,.10,tint=(.6,.5,.42));[M.balken(f.p(0,h,0),f.p(.845,h,0),.09,.09,tint=(.6,.5,.42)) for h in (.03,.84)]
    M.dreh(c,[(1.30*k8,5.55),(1.22*k8,5.66),(.80*k8,6.15),(.20,6.42),(.08,6.5),(.05,6.9)],8,'kupfer',(1,1,1),**ok);schild(M,tuerf.ab(0,0,.02),'WETTERSTATION',W/2,2.42,2.12,.34,(.06,.15,.24),gr=.46)
    g=F(c+v3(-.75,0,r+1.1),(1,0,0),UP);[M.kasten(g,0,1.5,-.4,.17*(2-i),-.35*(i+1),-.35*i-.01,'quader',TUFF*.9,fase=.02,ohne='v') for i in range(2)]
    m=c+v3(5.2,0,-1.4);M.kasten(F(m,(1,0,0),UP),-.45,.45,-.4,.35,-.45,.45,'basalt',fase=.03,ohne='v');M.dreh(m,[(.11,.3),(.09,3.),(.075,6.),(.05,9.2)],10,'lack',(1.5,1.45,1.35));[M.rohr([m+UP*6.4,m+v3(math.cos(a)*3.4,-.05,math.sin(a)*3.4)],.010,'eisen',EIS,n=4) for a in (.6,2.7,4.8)]
    M.balken(m+v3(-1.0,8.3,0),m+v3(1.0,8.3,0),.06,.06,layer='eisen',tint=EIS);M.dreh(m+v3(-1.0,8.3,0),[(.03,0),(.03,.32)],8,'eisen',EIS);M.dreh(m+v3(1.0,8.3,0),[(.03,0),(.03,.32)],8,'eisen',EIS)
    q=F(c+v3(-4.7,0,-3.0),(1,0,0),UP);weiss=(1.6,1.55,1.45)                       # Wetterhuette mit Lamellen
    for a in (0,1.0):[M.balken(q.p(a,-.2,s),q.p(a,1.15,s),.08,.08,layer='lack',tint=weiss) for s in (0,-.8)]
    for f_,w_ in ((q,1.0),(F(q.p(1.0,0,0),(0,0,-1),UP),.8),(F(q.p(1.0,0,-.8),(-1,0,0),UP),1.0),(F(q.p(0,0,-.8),(0,0,1),UP),.8)):[M.kasten(F(f_.p(0,1.15+j*.10,.0),f_.u,ein(UP-f_.w*.75)),0,w_,0,.12,-.012,.012,'lack',weiss) for j in range(8)]
    M.kasten(q,-.15,1.15,1.98,2.05,-.95,.15,'kupfer',(1,1,1),fase=.01);M.dreh(c+v3(-3.2,0,-4.6),[(.05,-.2),(.05,1.0),(.12,1.02),(.12,1.42),(.10,1.42),(.03,1.2)],14,'eisen',(.75,.78,.8),extra=BLANK)
    t=c+v3(4.4,0,4.4)                                                               # Fernrohr auf Dreibein
    for a in (.3,2.4,4.5):M.balken(t+v3(math.cos(a)*.52,-.03,math.sin(a)*.52),t+UP*1.22,.05,.05,tint=(1.1,.9,.7))
    d=ein(v3(-.62,.10,.75));M.dreh(t+UP*1.36-d*.55,[(.0,0),(.03,.0),(.035,.10),(.05,.12),(.05,.5),(.065,.52),(.065,1.05),(.08,1.07),(.08,1.12),(.0,1.10)],14,'kupfer',MESS,achse=d,extra=BLANK);M.dreh(t+UP*1.18,[(.07,0),(.07,.08),(.03,.16)],10,'eisen',EIS)
    rad=windpumpe(M,x-5.6,y,z+2.6);P=[c+v3(math.cos(a)*8.0,0,math.sin(a)*8.0) for a in np.linspace(math.radians(28),math.radians(205),12)]
    for a,b in zip(P,P[1:]):balustrade(M,(a[0],a[2]),(b[0],b[2]),y-.02,pf=9) if 0 else [M.balken(a+UP*(-.3),a+UP*1.07,.12,.12,tint=(1.,.9,.8)),[M.balken(a+UP*h,b+UP*h,.06,.10,tint=(1.,.9,.8)) for h in (.55,1.0)]]
    M.balken(P[-1]-UP*.3,P[-1]+UP*1.07,.12,.12,tint=(1.,.9,.8));bank_(M,x+1.6,y,z+6.6,270+0)
    for i,(dx,dz) in enumerate(((-2.4,6.4),(-4.0,5.6),(-5.4,4.6))) if 0 else ():pass
    fa=[c+v3(*q) for q in ((-3.9,0,5.6),(-5.6,0,4.3),(-6.9,0,2.6))];[(M.dreh(p,[(.09,-.3),(.09,.10),(.055,.14),(.045,5.0),(.07,5.03),(.05,5.12),(0,5.16)],8,'lack',(1.5,1.45,1.35))) for p in fa]
    ru=lambda p:[round(float(v),3) for v in p];return dict(windrad=rad,fahnen=[ru(p+UP*4.95) for p in fa],becher=ru(m+v3(-1.0,8.62,0)),fahne=ru(m+v3(1.0,8.62,0)),haus=ru(c+UP*6.9),mast=ru(m+UP*9.2))
def schalenkreuz(M):                           # Windmesser, dreht um die Hochachse
    M.dreh((0,0,0),[(.03,-.03),(.035,.10),(0,.14)],8,'eisen',EIS)
    for i in range(3):a=2*math.pi*i/3;d=v3(math.cos(a),0,math.sin(a));q=v3(-math.sin(a),0,math.cos(a));M.rohr([v3(0,.06,0),d*.42+UP*.06],.010,'eisen',EIS,n=5);M.dreh(d*.42+UP*.06-q*.05,[(0,-.01),(.05,.005),(.085,.05),(.095,.10),(.085,.10),(.05,.025),(0,.012)],10,'kupfer',MESS,achse=q,extra=BLANK)
def wetterfahne(M):                            # Pfeil, dreht um die Hochachse
    f=F((0,0,0),(1,0,0),UP);M.dreh((0,-.03,0),[(.03,0),(.03,.18),(0,.22)],8,'eisen',EIS);M.rohr([v3(-.55,.08,0),v3(.62,.08,0)],.014,'kupfer',MESS,n=6,extra=BLANK);platte(M,f,Polygon([(.55,-.02),(.82,.08),(.55,.18)]),-.010,.010,'kupfer',MESS,extra=BLANK);platte(M,f,Polygon([(-.62,-.08),(-.28,.04),(-.28,.12),(-.62,.26),(-.52,.09)]),-.010,.010,'kupfer',MESS,extra=BLANK)
# ---------- Uebungshaus der Feuerwehr: vorn offen wie eine Buehne; Kueche | Flur | Wohnzimmer ----------
def moebel(M,f,u0,u1,v0,v1,t,ton,front=2,layer='lack',griff=True):   # Schrankkorpus an der Wand (f = Wandebene) mit Tueren
    M.kasten(f,u0,u1,v0,v1,0,t,layer,np.array(ton)*.9,fase=.010,ohne='w');b=(u1-u0)/front
    for i in range(front):
        a=u0+b*i;M.kasten(f,a+.02,a+b-.02,v0+.03,v1-.03,t,t+.018,layer,ton,fase=.006,ohne='w')
        if griff:x=a+b-.07 if i%2==0 else a+.07;M.rohr([f.p(x,(v0+v1)/2-.07,t+.018),f.p(x,(v0+v1)/2-.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.018)],.007,'eisen',FARBE['chrom'],n=5,extra=BLANK)
def stuhl(M,x,y,z,g,ton=(1.05,.9,.75)):
    f=rahmen(x,y,z,g);[M.balken(f.p(a,0,w),f.p(a,.46 if w>0 else .98,w-(0 if w>0 else .05)),.045,.045,tint=ton) for a in (-.19,.19) for w in (.19,-.19)];M.kasten(f,-.23,.23,.44,.48,-.23,.23,'planken',ton,fase=.012);[M.balken(f.p(-.19,h,-.225),f.p(.19,h,-.225),.03,.08,tint=ton) for h in (.68,.90)]
def pfanne(M,p,d,r=.155):M.dreh(p,[(0,0),(r*.82,.0),(r,.055),(r*.97,.058),(r*.8,.012),(0,.010)],20,'eisen',(.30,.30,.33),extra=BLANK);M.rohr([np.asarray(p)+d*r*.95+UP*.05,np.asarray(p)+d*(r+.12)+UP*.075,np.asarray(p)+d*(r+.26)+UP*.08],[.010,.012,.015],'putz',(.03,.03,.03),n=6)
def uebungshaus(M,B,b=13.,t=6.6):               # liefert Orte: herd, pfanne, decke, melder, kamin
    eg,og=3.25,3.1;X=(0.,5.0,7.8,b);wd=.30;d=t-wd;S,N_,R=seiten(B,b,t);M.off=(1.,2.);zi=np.array((1.,.95,.92));aus={};fv=.18;holz=HOLZ
    M.kasten(B,-.25,b+.25,-.7,fv,-t-.1,.55,'quader',TUFF*.86,fase=.03,ohne='v',teil=1.2)
    # Aussenwaende
    fe=[dict(u=t*(i+.5)/3,v=1.2,b=1.0,h=1.4,s=.15) for i in range(3)]
    for f,w in ((N_,t),(S,t)):mauer_wand(M,f,w,-.6,eg,[],'basalt',raster=1.4);ecken(M,f,w,.3,eg-.05,1+(f is S),1+(f is N_),fein=False)
    mauer_wand(M,R,b,-.6,eg,[dict(u=b-2.6,v=1.25,b=1.5,h=1.25,s=.12)],'basalt',raster=1.5);ecken(M,R,b,.3,eg-.05,fein=False)
    # Zimmer: Boden, Waende, Decke
    for (u0,u1),(bl,bt),wt in zip(zip(X,X[1:]),(('platten',(1.55,1.45,1.25)),('platten',(1.05,.72,.55)),('planken',(1.25,.95,.72))),((1.45,1.42,1.28),(1.30,1.02,.62),(1.02,.55,.40))):
        a0=u0+(.16 if u0 else wd);a1=u1-(.16 if u1<b else wd);wt=np.array(wt);M.quad(B.p(a0,fv+.006,0),B.p(a1,fv+.006,0),B.p(a1,fv+.006,-d),B.p(a0,fv+.006,-d),bl,bt,teil=1.);M.quad(B.p(a0,eg-.12,-d),B.p(a1,eg-.12,-d),B.p(a1,eg-.12,0),B.p(a0,eg-.12,0),'putz',(1.3,1.24,1.12),teil=1.3)
        lo=bogen(2.6,1.25,1.5,1.25,.12).buffer(-.006,join_style=2) if u0==0 else None;p=Box(a0,fv,a1,eg-.12);M.flaeche(B,p.difference(lo) if lo else p,'putz',wt,raster=.9,w=-d)
        if lo:M.leibung(B,lo,-d,-d-.17,'putz',wt);fenster(M,B.ab(0,0,-d),2.6,1.25,1.5,1.25,.12,tiefe=.17,spr=(2,2),bank='planken')
        for f in (F(B.p(a0,0,0),-B.w,UP),F(B.p(a1,0,-d),B.w,UP)):M.flaeche(f,Box(0,fv,d,eg-.12),'putz',wt,raster=.9)
        M.kasten(B,a0,a1,fv,fv+.12,-d,-d+.02,'lack',(1.3,1.25,1.12),ohne='wvuU')
    for u in X:M.kasten(B,max(-.02,u-.21),min(b+.02,u+.21),fv-.02,eg-.02,-.34,.04,'ziegel',zi,fase=.012,ohne='v',teil=1.);u in X[1:3] and M.kasten(B,u-.16,u+.16,fv,eg-.1,-d,-.3,'ziegel',zi*.9,ohne='uUvVwW')
    M.kasten(B,-.05,b+.05,eg-.36,eg+.02,-.40,.08,'balken',holz,fase=.02,quer=True,teil=1.5);schild(M,B.ab(0,0,.08),'\u00dcBUNGSHAUS DER FEUERWEHR',b/2,eg-.17+.36,7.6,.52,(.42,.05,.035),(1.45,1.32,1.0),gr=.52)
    [M.balken(B.p(u,eg-.14,-d),B.p(u,eg-.14,-.3),.16,.14,tint=holz) for u in np.arange(.9,b-.5,1.25) if min(abs(u-q) for q in X)>.3]
    # Kueche
    H=B.ab(0,fv,-d);gr=(.42,.66,.56);cr=(1.35,1.28,1.08);M.flaeche(B,Box(wd,fv+.9,4.84,fv+1.02),'lack',(.30,.62,.55),raster=2,w=-d+.012);M.flaeche(B,Box(wd,fv+.92,1.8,fv+1.55).union(Box(3.4,fv+.92,4.84,fv+1.55)),'lack',(1.35,1.40,1.35),raster=1,w=-d+.010)
    moebel(M,H,.55,1.70,.08,.86,.58,gr,2);moebel(M,H,2.42,4.30,.08,.86,.58,gr,3);[M.kasten(H,a,c,.86,.90,0,.63,'planken',(1.3,1.1,.85),fase=.008,ohne='w',teil=.8) for a,c in ((.52,1.72),(2.40,4.32))]
    M.kasten(H,1.74,2.38,.0,.89,0,.62,'lack',cr,fase=.012,ohne='w');M.kasten(H,1.80,2.32,.20,.58,.62,.635,'lack',np.array(cr)*.92,fase=.006,ohne='w');M.flaeche(H,Box(1.87,.28,2.25,.50),'putz',(.05,.045,.04),raster=9,w=.637,extra=LACK);M.rohr([H.p(1.84,.62,.635),H.p(1.84,.62,.675),H.p(2.28,.62,.675),H.p(2.28,.62,.635)],.010,'eisen',FARBE['chrom'],n=5,extra=BLANK);[M.dreh(H.p(1.84+i*.11,.76,.62),[(.026,0),(.024,.03),(0,.032)],10,'putz',(.04,.04,.04),achse=H.w) for i in range(5)];M.kasten(H,1.76,2.36,.89,.905,.02,.60,'eisen',(.30,.30,.32),fase=.004,extra=BLANK,ohne='v')
    br=[(1.91,.18),(2.21,.18),(1.91,.44),(2.21,.44)]
    for i,(u,w) in enumerate(br):
        M.dreh(H.p(u,.905,w),[(.05,0),(.05,.018),(.03,.022),(0,.022)],12,'eisen',(.2,.2,.22));[M.kasten(H,u-.10 if k<2 else u-.006,u+.10 if k<2 else u+.006,.930,.940,(w-.006) if k<2 else w-.10,(w+.006) if k<2 else w+.10,'eisen',(.15,.15,.16)) for k in (0,2)]
        if i==3:[M.dreh(H.p(u+math.cos(a)*.048,.925,w+math.sin(a)*.048),[(.0,-.004),(.007,.006),(0,.026)],4,'putz',(.15,.45,1.6),extra=LEUCHT) for a in np.arange(12)*math.pi/6]
    aus['herd']=H.p(2.21,.95,.44);pp=H.p(1.91,.942,.18);pfanne(M,pp,ein(-H.u*.8+H.w*.5));scheibe(M,pp+UP*.030,.13,'putz',(.85,.58,.12),extra=LACK,n=16);aus['pfanne']=pp+UP*.04;M.dreh(H.p(2.21,.942,.18),[(0,0),(.10,.0),(.105,.13),(.10,.13)],16,'lack',(.85,.18,.12),extra=LACK);M.dreh(H.p(2.21,1.075,.18),[(.107,0),(.08,.02),(.02,.03),(.02,.05),(0,.055)],16,'lack',(.85,.18,.12),extra=LACK)
    M.add(*[[H.p(1.62,1.72,0),H.p(2.50,1.72,0),H.p(2.50,1.72,.50),H.p(1.62,1.72,.50),H.p(1.86,2.25,0),H.p(2.26,2.25,0),H.p(2.26,2.25,.26),H.p(1.86,2.25,.26)],[ein(-H.u+UP*.4),ein(H.u+UP*.4),ein(H.w+H.u*.4),ein(H.w-H.u*.4)]*2,[(0,0),(1,0),(1,.5),(0,.5),(.2,.6),(.8,.6),(.8,.7),(.2,.7)],[3,2,6,3,6,7,2,1,5,2,5,6,0,3,7,0,7,4]],'kupfer',(1.0,.62,.42),extra=BLANK);M.kasten(H,1.86,2.26,2.25,eg-.12-fv,0,.26,'kupfer',(1.0,.62,.42),ohne='wvV',extra=BLANK)
    [moebel(M,H,a,c,1.62,2.36,.33,gr,n) for a,c,n in ((.55,1.55,2),(3.62,4.62,2))];M.dreh(H.p(3.0,.905,.33),[(.0,-.12),(.20,-.12),(.23,.0),(.25,.005)],18,'eisen',FARBE['chrom'],extra=BLANK);M.rohr([H.p(3.0,.90,.08),H.p(3.0,1.18,.08),H.p(3.0,1.22,.14),H.p(3.0,1.18,.24)],.013,'eisen',FARBE['chrom'],n=7,extra=BLANK)
    for i in range(4):flasche(M,H.p(3.55+i*.13,.90,.16),.036,.20+.03*(i%2),((.75,.30,.03),(.05,.25,.08),(1.1,.95,.6),(.5,.05,.03))[i])
    M.kasten(H.ab(0,0,0),.36,.52,.0,1.85,.02,.60,'lack',cr,ohne='wuUvV') if 0 else None;q=F(B.p(.30,fv,-2.2),-B.w,UP);M.kasten(q,0,.72,.03,1.72,0,.64,'lack',cr,fase=.05,ohne='w');M.kasten(q,.02,.70,.62,.64,.64,.648,'lack',(.4,.4,.4),ohne='w');[M.rohr([q.p(.62,v,.64),q.p(.62,v,.69),q.p(.62,v+.22,.69),q.p(.62,v+.22,.64)],.011,'eisen',FARBE['chrom'],n=6,extra=BLANK) for v in (.34,1.0)]
    tf=F(B.p(2.75,fv,-3.0),B.u,UP);tisch(M,tf,1.5,.85,.76,(1.25,1.0,.78));[stuhl(M,*tf.p(u,0,w),g_) for u,w,g_ in ((-.35,.72,0),(.4,.74,8),(0,-.78,180))];M.dreh(tf.p(.1,.76,0),[(0,0),(.08,.0),(.17,.06),(.18,.075),(.16,.07),(0,.02)],18,'lack',(1.2,1.15,1.0),extra=LACK);[kugel(M,tf.p(.1+x,.83,z_),.042,'putz',c_,n=8,extra=LACK) for x,z_,c_ in ((-.06,.02,(1.2,.12,.06)),(.05,.05,(1.2,.75,.08)),(.02,-.06,(.45,.9,.15)))]
    w=F(B.p(X[1]-.16,fv,-d),B.w,UP);M.kasten(w,1.35,1.75,1.30,1.72,0,.13,'lack',(1.05,.09,.05),fase=.02,ohne='w',extra=0);schrift(M,w,'L\u00d6SCH-',1.55,1.56,.062,'putz',(1.6,1.55,1.5),w=.13,d=.004,font='LiberationSans-Bold');schrift(M,w,'DECKE',1.55,1.45,.062,'putz',(1.6,1.55,1.5),w=.13,d=.004,font='LiberationSans-Bold');[M.kasten(w,1.45+i*.12,1.51+i*.12,1.16,1.31,.03,.05,'putz',(1.5,1.45,1.35)) for i in range(2)];aus['decke']=w.p(1.55,1.5,.13)
    # Flur
    c=B.p(6.4,eg-.12,-2.4);M.dreh(c-UP*.055,[(.0,0),(.05,.0),(.075,.02),(.075,.055)],18,'putz',(1.6,1.56,1.48));kugel(M,c-UP*.056+B.u*.03,.007,'putz',(1.6,.05,.03),n=6,extra=LEUCHT);aus['melder']=c-UP*.06
    for i in range(9):M.kasten(B,5.20,6.35,fv,fv+.19*(i+1),-d+.28*(8-i),-d+.28*(9-i),'planken',(1.1,.82,.62),fase=.010,ohne='vuw')
    [M.balken(B.p(6.35,fv+.19*(i+1),-d+.28*(8-i)+.14),B.p(6.35,fv+.19*(i+1)+.85,-d+.28*(8-i)+.14),.04,.04,tint=(1.3,1.1,.9)) for i in range(0,9)];M.balken(B.p(6.35,fv+1.0,-d+2.45),B.p(6.35,fv+2.6,-d+.1),.06,.07,tint=(.9,.7,.55))
    f=F(B.p(5.16,fv,0),-B.w,UP)                                                      # Garderobe mit Jacke und Helm
    M.kasten(f,1.1,2.5,1.62,1.74,0,.03,'planken',(1.2,.95,.75),ohne='w');[M.rohr([f.p(u,1.68,.03),f.p(u,1.66,.10),f.p(u,1.71,.12)],.010,'eisen',MESS,n=5,extra=BLANK) for u in (1.3,1.7,2.1,2.35)]
    M.add(*[[f.p(1.30-.20,1.62,.05),f.p(1.30+.20,1.62,.05),f.p(1.30+.26,.92,.06),f.p(1.30-.26,.92,.06),f.p(1.30-.12,1.66,.17),f.p(1.30+.12,1.66,.17),f.p(1.30+.22,.92,.22),f.p(1.30-.22,.92,.22)],[-f.u,f.u,f.u,-f.u,f.w,f.w,f.w,f.w],[(0,0),(.4,0),(.5,.7),(0,.7),(.1,0),(.3,0),(.45,.7),(.05,.7)],[7,6,5,7,5,4,3,7,4,3,4,0,6,2,1,6,1,5]],'putz_alt',(.20,.22,.30));[M.kasten(f.ab(1.30,0,.13),-.21,.21,v,v+.05,.07,.10,'putz',(1.4,1.35,.35),extra=LEUCHT if 0 else 0) for v in (1.02,1.28)]
    M.dreh(f.p(1.72,1.72,.13),[(.19,0),(.17,.02),(.13,.03),(.125,.10),(.08,.16),(0,.18)],16,'lack',(.95,.10,.05),extra=LACK);M.quad(B.p(5.55,fv+.012,-.6),B.p(7.25,fv+.012,-.6),B.p(7.25,fv+.012,-2.9),B.p(5.55,fv+.012,-2.9),'putz_alt',(.62,.13,.09));g=F(B.p(7.64,fv,-d),B.w,UP);M.kasten(g,3.1,4.3,.70,.76,0,.34,'planken',(1.1,.85,.65),fase=.01,ohne='w');[M.balken(g.p(u,0,.28),g.p(u,.72,.28),.05,.05,tint=(1,.8,.65)) for u in (3.18,4.22)];platte(M,g.ab(0,0,.02),kreis(3.7,1.62,.34,28,.45),0,.03,'kupfer',MESS,extra=BLANK,rueck=False);M.flaeche(g,kreis(3.7,1.62,.30,28,.41),'putz',(.75,.80,.85),raster=9,w=.054,extra=BLANK)
    # Wohnzimmer: Kamin an der Rueckwand
    k0,k1=9.35,11.75;km=(k0+k1)/2;p=Box(k0,0,k1,1.42);o=bogen(km,.10,1.25,.88,.22,10);K=B.ab(0,fv,-d+.55);M.flaeche(K,p.difference(o),'basalt',(1.02,1.0,1.02),raster=.6);M.leibung(K,p,0,-.55,'basalt',aussen=True,offen=[lambda m,d_:m[1]<.01],teil=.8);M.leibung(K,o,0,-.50,'ziegel',(.32,.26,.24),teil=.5);bogenring(M,K,km,.10,1.25,.88,.22,'quader',TUFF,breite=.20,vor=.03);M.flaeche(K,o,'ziegel',(.10,.09,.09),raster=.6,w=-.50);M.kasten(K,k0-.12,k1+.12,1.42,1.54,-.55,.14,'balken',holz*1.3,fase=.02,ohne='w',quer=True);M.kasten(K,k0-.1,k1+.1,0,.10,-.1,.42,'quader',TUFF*.85,fase=.02,ohne='v')
    M.kasten(K,km-.62,km+.62,1.54,eg-.12-fv,-.55,-.08,'putz',(1.35,1.28,1.12),ohne='wvV',teil=.8)
    for i,(u,w_,r_) in enumerate(((-.24,-.22,.07),(.02,-.20,.075),(.24,-.24,.065))):M.rohr([K.p(km+u-.24,.17,w_),K.p(km+u+.24,.17+.02*(i%2),w_-.04)],r_,'rinde',(.35,.30,.28),n=8)
    M.rohr([K.p(km-.30,.29,-.20),K.p(km+.28,.31,-.26)],.065,'rinde',(.45,.38,.34),n=8);[M.kasten(K,km+u-.03,km+u+.03,.11,.16,w_-.03,w_+.03,'putz',(1.5,.30,.03),extra=LEUCHT,fase=.01) for u,w_ in ((-.3,-.1),(-.12,-.12),(.08,-.08),(.26,-.13),(.0,-.28),(.36,-.3),(-.4,-.3))];aus['kamin']=K.p(km,.24,-.23)
    for u in (k0+.25,k0+.45,k1-.3):M.dreh(K.p(u,1.54,-.18),[(.045,0),(.05,.02),(.015,.05),(.015,.14),(.035,.17)],10,'kupfer',MESS,extra=BLANK);kerze(M,K.p(u,1.70,-.18),.022,.16)
    q=K.ab(km,2.12,-.075);M.kasten(q,-.40,.40,-.28,.28,0,.035,'balken',(1.0,.75,.5),fase=.01,ohne='w');M.flaeche(q,Box(-.34,-.22,.34,.22),'putz',(.55,.30,.22),raster=9,w=.036);M.flaeche(q,Polygon([(-.34,-.22),(.34,-.22),(.34,-.08),(.12,.0),(.02,.13),(-.05,.13),(-.16,.0),(-.34,-.10)]),'putz',(.10,.07,.08),raster=9,w=.038);M.flaeche(q,kreis(.18,.10,.05,16),'putz',(1.4,.7,.2),raster=9,w=.038)
    rg=np.array((.85,.20,.12));M.flaeche(F(B.p(0,fv+.012,0),B.u,-B.w,UP),Box(8.7,2.6,12.2,5.4),'putz_alt',rg,raster=1.5);M.flaeche(F(B.p(0,fv+.012,0),B.u,-B.w,UP),Box(8.9,2.8,12.0,5.2).difference(Box(9.02,2.92,11.88,5.08)),'putz_alt',(1.2,.95,.5),raster=1.5,w=.004)
    sofa(M,rahmen_an(B,10.6,fv,-2.25,180),2.0,(.24,.42,.38));sofa(M,rahmen_an(B,12.05,fv,-4.0,270-180+0),.95,(.24,.42,.38))
    r=F(B.p(b-wd,fv,-d),B.w,UP)                                                      # Buecherregal rechts
    M.kasten(r,.7,2.5,0,2.1,0,.32,'planken',(.62,.48,.38),ohne='uUvVwW');[M.kasten(r,.712,2.488,h,h+.03,0,.32,'planken',(1.0,.78,.6),ohne='w') for h in (0,.42,.84,1.26,1.68,2.08)];[M.kasten(r,u,u+.03,0,2.1,0,.327,'planken',(1.0,.78,.6),ohne='w') for u in (.7,1.58,2.47)];M.flaeche(r,Box(.7,0,2.5,2.1),'planken',(.45,.35,.28),raster=1,w=.01)
    for h in (.03,.45,.87,1.29,1.71):
        u=.76
        while u<2.4:
            l=M.rng.uniform(.028,.06);u+=l
            if abs(u-1.6)<.05 or M.rng.random()<.12:u+=.08;continue
            M.kasten(r,u-l,u-.004,h,h+M.rng.uniform(.22,.33),.05,.05+M.rng.uniform(.17,.22),'putz',((.45,.08,.05),(.08,.20,.28),(.10,.26,.14),(.75,.55,.25),(.30,.14,.08))[int(M.rng.integers(5))],ohne='wv')
    l_=B.p(8.35,fv,-d+.55);M.dreh(l_,[(.17,0),(.16,.03),(.02,.05),(.015,1.35)],14,'kupfer',MESS,extra=BLANK);M.dreh(l_+UP*1.32,[(.24,0),(.15,.30)],18,'putz',(1.3,.95,.6),extra=LEUCHT,umf=1.);aus['lampe']=l_+UP*1.4
    # Obergeschoss: Backstein mit russigen Fenstern
    ab=len(M.P);v0,v1=eg+.02,eg+og;fl=[dict(u=u,v=v0+.95,b=1.25,h=1.5,s=.22) for u in (1.7,4.6,b/2+1.9,b-1.7)];tuer_o=dict(u=b/2-.0,v=v0+.12,b=1.15,h=2.3,s=.2)
    alle=fl+[tuer_o] if 0 else fl
    M.flaeche(B,Box(0,v0,b,v1).difference(unary_union([bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8) for o in alle])),'ziegel',zi,raster=.42,off=M.off)
    for f,w in ((N_,t),(S,t),(R,b)):
        q=[dict(u=w*(i+.5)/n_,v=v0+.95,b=1.1,h=1.4,s=.2) for n_ in (2 if w==t else 4,) for i in range(n_)];M.flaeche(f,Box(0,v0,w,v1).difference(unary_union([bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8) for o in q])),'ziegel',zi,raster=.8,off=M.off);[(M.leibung(f,bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8),0,-.3,'ziegel',zi*.6),gewaende(M,f,o['u'],o['v'],o['b'],o['h'],o['s']),M.flaeche(f,bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8),'putz',(.03,.028,.028),raster=9,w=-.30)) for o in q];ecken(M,f,w,v0,v1-.1,fein=f is not R)
    for o in fl:p=bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8);M.leibung(B,p,0,-.32,'ziegel',zi*.5);gewaende(M,B,o['u'],o['v'],o['b'],o['h'],o['s']);M.flaeche(B,p,'putz',(.035,.03,.03),raster=9,w=-.32)
    ecken(M,B,b,v0,v1-.1);russ(M,ab,[B.p(o['u'],o['v']+o['h']+.05,0) for o in (fl[0],fl[2],fl[3])],1.0,.86);[M.kasten(f,-.10,w+.10,v1-.05+e,v1+.17-e,-.35,.12,'quader',TUFF,fase=.025,ohne='',teil=1.6) for f,w,e in ((B,b,0),(N_,t,.012),(S,t,.012),(R,b,0))];M.quad(B.p(0,v1+.02,0),B.p(b,v1+.02,0),B.p(b,v1+.02,-t),B.p(0,v1+.02,-t),'kiesel',(.6,.6,.6),teil=1.6)
    for f,w in ((B.ab(0,v1+.15,-.12),b),(N_.ab(0,v1+.15,-.12),t),(S.ab(0,v1+.15,-.12),t),(R.ab(0,v1+.15,-.12),b)):n_=round(w/1.9);[M.rohr([f.p(w*i/n_,0,0),f.p(w*i/n_,.95,0)],.022,'eisen',EIS,n=6) for i in range(n_+1)];[M.rohr([f.p(0,h,0),f.p(w,h,0)],.02,'eisen',EIS,n=6) for h in (.5,.95)]
    f=S;L=lambda q:(3.3,(v1+.75)*q,1.9+(.18-1.9)*q)                                  # Uebungsleiter an der Seitenwand
    for s_ in (-.24,.24):M.balken(f.p(L(0)[0]+s_,*L(0)[1:]),f.p(L(1)[0]+s_,*L(1)[1:]),.055,.09,layer='planken',tint=(1.7,1.35,.9))
    for i in range(20):q=L((i+.7)/20.6);M.rohr([f.p(q[0]-.24,q[1],q[2]),f.p(q[0]+.24,q[1],q[2])],.017,'balken',(1.6,1.3,.95),n=6)
    return {k:[round(float(x),3) for x in p] for k,p in aus.items()}
def rahmen_an(B,u,v,w,g):                      # Rahmen mitten im Haus: g gegen die Hausfront gedreht
    c,s=math.cos(math.radians(g)),math.sin(math.radians(g));return F(B.p(u,v,w),B.u*c+B.w*s,UP)
def sofa(M,f,b,ton):                           # Polstermoebel, Front f.w
    t=np.array(ton);n=max(1,round(b/.95));M.kasten(f,-b/2,b/2,.10,.40,-.42,.38,'putz_alt',t*.9,fase=.05);M.kasten(f,-b/2,b/2,.36,.86,-.46,-.24,'putz_alt',t,fase=.07);[M.kasten(f,s*b/2-.09,s*b/2+.09,.10,.62,-.44,.40,'putz_alt',t,fase=.06) for s in (-1,1)];bi=b-.2
    for i in range(n):a=-bi/2+bi*i/n;M.kasten(f,a+.01,a+bi/n-.01,.38,.52,-.24,.40,'putz_alt',t*1.12,fase=.05);M.kasten(F(f.p(a+.03,.50,-.22),f.u,ein(UP-f.w*.22)),0,bi/n-.06,0,.36,0,.15,'putz_alt',t*1.06,fase=.055)
    [M.dreh(f.p(s*(b/2-.12),0,w),[(.02,0),(.03,.10)],8,'balken',(.8,.6,.5)) for s in (-1,1) for w in (-.36,.30)]
# ---------- Koehlerei ----------
def koehlerhuette(M,B,b=6.4,t=5.4):            # Blockhuette mit Schindeldach
    S,N_,R=seiten(B,b,t);r=.135;n=17;h=.12+n*2*r*.92;hz=np.array((1.15,.98,.84));M.kasten(B,-.25,b+.25,-.8,.12,-t-.25,.25,'basalt',(.9,.9,.92),fase=.03,ohne='v',teil=1.2);oe={id(B):[(b*.36,1.05,2.05,0),(b*.76,.9,1.75,.95)],id(R):[(b*.5,.9,1.75,.95)],id(S):[(t*.5,.9,1.75,.95)],id(N_):[]}
    for f,w,o_ in ((B,b,0),(R,b,0),(N_,t,1),(S,t,1)):
        for i in range(n):
            y=.12+r+i*2*r*.92+(r*.92 if o_ else 0);st=[(-.30,w+.30)]
            for u,br,ob,un in oe[id(f)]:st=[x for a,c in st for x in ((a,min(c,u-br/2)),(max(a,u+br/2),c)) if x[1]-x[0]>.05] if un<y<ob+.12 else st
            for a,c in st:k=M.rng.uniform(.94,1.05);M.rohr([f.p(a,y,-r),f.p(c,y,-r)],[r*k,r*(2-k)],'rinde',hz*M.rng.uniform(.85,1.15),n=7);[M.dreh(f.p(e,y,-r)+f.u*(-.002 if d<0 else .002),[(r*.98,0),(0,.004)],7,'balken',(1.6,1.32,1.0),achse=f.u*d) for e,d in ((a,-1),(c,1)) if abs(e+.3)<.01 or abs(e-w-.3)<.01]
        M.flaeche(f,Box(.1,.12,w-.1,h),'planken',(.30,.26,.24),raster=2.,w=-.24)
    u,br,ob,_=oe[id(B)][0];M.kasten(B,u-br/2,u+br/2,.12,ob+.1,-.20,-.10,'planken',(1.0,.8,.62),fase=.01,ohne='w');[M.balken(B.p(u+s*(br/2+.05),.12,-.05),B.p(u+s*(br/2+.05),ob+.15,-.05),.12,.18,tint=HOLZ) for s in (-1,1)];M.balken(B.p(u-br/2-.1,ob+.18,-.05),B.p(u+br/2+.1,ob+.18,-.05),.18,.14,tint=HOLZ);[M.kasten(B,u-br/2+.04,u+br/2-.12,v,v+.07,-.10,-.08,'eisen',EIS) for v in (.5,1.6)]
    for f,w in ((B,b),(R,b),(S,t)):
        for u,br,ob,un in oe[id(f)]:
            if un:fenster(M,f,u,un+.02,br,ob-un+.04,None,tiefe=.12,farbe=HOLZ*2.2,spr=(2,2),bank='planken')
    for f,w in ((N_,t),(S,t)):gi_=2.2;M.flaeche(f,Polygon([(0,h),(w,h),(w/2,h+gi_)]),'planken',(.95,.80,.68),raster=1.1)
    K=satteldach(M,B.p(0,h,0),B.u,-B.w,b,t,2.2,'schindel',(1.02,.95,.90),ue=.75,og=(.6,.6));schornstein(M,K[1].p(K[1].sg*1.4,2.1,-.1),1.35,b=.7,t=.7,layer='basalt',tint=(1,1,1));holzstapel(M,F(S.p(.2,0,.05),S.u,UP),.1,2.0,1.5);return h
def meiler(M,x,y,z,r=3.0,h=2.5):               # Kohlenmeiler; liefert Ort der Rauchloecher
    q=np.random.default_rng(8);n=30;pr=[(r+.25,-.05),(r+.05,.32),(r*.93,.75),(r*.78,1.30),(r*.56,1.85),(r*.30,h*.92),(r*.12,h),(0,h+.02)];P=[];U=[];I=[]
    for j,(a,b) in enumerate(pr):
        for i in range(n+1):t=2*math.pi*i/n;k=1+.035*math.sin(3*t+j)+.025*math.sin(7*t+j*2.1);P.append((x+math.cos(t)*a*k,y+b+(.05*math.sin(5*t+j*1.7) if 0<j<7 else 0),z+math.sin(t)*a*k));U.append((t*r*.9,-j*.5))
    for j in range(len(pr)-1):
        for i in range(n):a=j*(n+1)+i;I+=[a,a+n+1,a+1,a+1,a+n+1,a+n+2]
    P=np.array(P);t=np.array(I).reshape(-1,3);fn=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);nn=np.zeros_like(P);[np.add.at(nn,t[:,k],fn) for k in range(3)];nn[n::n+1]+=nn[0::n+1];nn[0::n+1]=nn[n::n+1];M.add(P,nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9),U,I,'asche',(.86,.74,.66))
    for i in range(34):t=2*math.pi*i/34;d=v3(math.cos(t),0,math.sin(t));e=ein(-d*.62+UP);M.rohr([v3(x,y-.05,z)+d*(r+.42),v3(x,y-.05,z)+d*(r+.42)+e*q.uniform(.75,1.05)],q.uniform(.06,.09),'rinde',np.array((1.,.9,.8))*q.uniform(.7,1.1),n=6)
    lo=[]
    for i in range(7):t=2*math.pi*i/7+.3;d=v3(math.cos(t),0,math.sin(t));p=v3(x,y+1.28,z)+d*r*.80;M.dreh(p-d*.02,[(.0,.02),(.07,.03),(.11,.07),(.15,.03)],8,'asche',(.5,.4,.36),achse=ein(d+UP*.5));M.dreh(p,[(0,.035),(.065,.034)][::-1],8,'putz',(1.4,.30,.04),achse=ein(d+UP*.5),extra=LEUCHT);lo.append(p)
    for s in (-.22,.22):M.balken(v3(x+s,y-.1,z+r+1.15),v3(x+s,y+h+.35,z+.45),.07,.07,tint=(1.4,1.15,.9))
    for i in range(9):k=(i+.8)/9.4;M.rohr([v3(x-.24,y-.1+(h+.45)*k,z+r+1.15+(.45-r-1.15)*k),v3(x+.24,y-.1+(h+.45)*k,z+r+1.15+(.45-r-1.15)*k)],.022,'balken',(1.4,1.15,.9),n=6)
    return [x,y+h+.05,z]
def kohlehaufen(M,x,y,z,r,h,saat=4):haufen(M,x,y,z,r,h,'asche',(.36,.35,.37),saat);q=np.random.default_rng(saat);[M.kasten(F((x+math.cos(a)*d,y+h*max(0,1-d/r)**.8-.03,z+math.sin(a)*d),(math.cos(a*5),.2,math.sin(a*5)),(.2*math.sin(a*3),1,.1)),-s,s,0,s*1.3,-s*.8,s*.8,'putz',np.array((.050,.048,.052))*q.uniform(.7,1.5),fase=s*.25,ohne='v') for a,d,s in zip(q.uniform(0,6.28,60),r*1.12*np.sqrt(q.random(60)),q.uniform(.035,.085,60))]
# ---------- Grillplatz ----------
def grill(M,x,y,z,g):                          # gemauerter Grill mit Rost und Glut; liefert Ort der Glut
    f=rahmen(x,y,z,g);b,t=1.7,.95;M.kasten(f,-b/2,b/2,-.3,.72,-t/2,t/2,'basalt',(1,1,1),fase=.02,ohne='vV',teil=.8);[M.kasten(f,a,c,.72,.98,-t/2,t/2 if a==-b/2 or c==b/2 else -t/2+.2,'basalt',(1,1,1),fase=.02,ohne='v',teil=.8) for a,c in ((-b/2,-b/2+.22),(b/2-.22,b/2),(-b/2+.22,b/2-.22))];M.quad(f.p(-b/2,.72,t/2),f.p(b/2,.72,t/2),f.p(b/2,.72,-t/2),f.p(-b/2,.72,-t/2),'asche',(.8,.8,.8),teil=.5);q=np.random.default_rng(3)
    for i in range(75):u,w,s=q.uniform(-.58,.58),q.uniform(-.26,.44),q.uniform(.025,.05);gl=q.random()<.45;M.kasten(F(f.p(u,.73,w),(math.cos(i),.1,math.sin(i)),UP),-s,s,0,s*1.4,-s,s,'putz',(1.5,.30,.03) if gl else (.05,.045,.045),extra=LEUCHT if gl else 0,fase=s*.3,ohne='v')
    for i in range(19):M.rohr([f.p(-.63,1.0,-.25+i*.038),f.p(.63,1.0,-.25+i*.038)],.0065,'eisen',(.6,.6,.62),n=4,extra=BLANK)
    for i,(u,w) in enumerate(((-.42,.0),(-.42,.14),(-.40,.28),(-.12,.05),(-.10,.20),(.42,.02))):M.rohr([f.p(u-.09,1.02,w),f.p(u-.03,1.032,w+.012),f.p(u+.03,1.032,w+.012),f.p(u+.09,1.02,w)],[.012,.019,.019,.012],'putz',(.62,.22,.09),n=7,extra=LACK)
    for u,w in ((.26,.08),(.30,.28)):M.dreh(f.p(u,1.008,w),[(0,0),(.075,.0),(.085,.015),(.07,.03),(0,.032)],12,'putz',(.42,.17,.08))
    M.kasten(f,b/2+.02,b/2+.62,.86,.91,-t/2+.05,t/2-.05,'planken',(1.2,1.,.8),fase=.008);[M.balken(f.p(b/2+.1,.45,w),f.p(b/2+.55,.86,w),.05,.06) for w in (-.3,.3)];return f.p(0,.78,.1)
def baumstammbank(M,x,y,z,g,l=2.2):f=rahmen(x,y,z,g);M.rohr([f.p(-l/2,.34,0),f.p(l/2,.34,0)],.21,'rinde',(1.,.9,.82),n=10);[M.dreh(f.p(s*l/2,.34,0),[(.21,0),(0,.01)],10,'balken',(1.7,1.4,1.05),achse=f.u*s) for s in (-1,1)];[M.rohr([f.p(s*l*.3,.12,-.34),f.p(s*l*.3,.12,.34)],.11,'rinde',(.8,.72,.66),n=8) for s in (-1,1)]
def picknicktisch(M,x,y,z,g,ton=(1.3,1.1,.88)):
    f=rahmen(x,y,z,g);t=np.array(ton);[M.kasten(f,-.95,.95,.72,.765,-.375+i*.152,-.235+i*.152,'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for i in range(5)]
    for s in (-1,1):[M.kasten(f,-.95,.95,.43,.47,min(s*a,s*(a+.135)),max(s*a,s*(a+.135)),'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for a in (.60,.745)];q=F(f.p(s*.68,0,0),-f.w if s>0 else f.w,UP);[M.balken(q.p(e*.72,0,0),q.p(e*.24,.72,0),.09,.05,hoch=q.w,tint=t*.85) for e in (-1,1)];M.balken(q.p(-.84,.39,.05),q.p(.84,.39,.05),.05,.10,tint=t*.85)
# ---------- Steinbruch mit Basaltsaeulen ----------
def sechseck(M,x,y0,y1,z,r,a,ton,kipp=(0,0)):   # einzelne Saeule; Kopf leicht heller
    n=6;W=[v3(math.cos(a+k*math.pi/3)*r,0,math.sin(a+k*math.pi/3)*r) for k in range(n)];U0=v3(x,y0,z);U1=v3(x+kipp[0],y1,z+kipp[1]);o=M.rng.random(2)*5
    for k in range(n):p,q=W[k],W[(k+1)%n];nn=ein(p+q);h=y1-y0;M.add([U0+q,U0+p,U1+p,U1+q],nn,[(o[0]+k*r,o[1]),(o[0]+k*r+r,o[1]),(o[0]+k*r+r,o[1]-h),(o[0]+k*r,o[1]-h)],[0,1,2,0,2,3],'fels',ton)
    M.add([U1]+[U1+w for w in W],UP,[(0,0)]+[(w[0],w[2]) for w in W],sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),'fels',np.asarray(ton)*1.25)
def saeulenwand(M,h,X,Z,stufe,oben,gebiet,saat=5,dichte=.86,streu=(.0,1.5)):   # Saeulen an der Kante, wo das Gelaende die Hoehe `stufe` schneidet
    import cv2;q=np.random.default_rng(saat);m=((h>stufe)&gebiet).astype(np.uint8);K,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);n=0
    for k in K:
        P=k[:,0,:].astype(float)/4-128
        if len(P)<14:continue
        l=0
        for a,b in zip(P,P[1:]):
            l+=np.hypot(*(b-a))
            if l<dichte:continue
            l=0;i,j=int((b[0]+128)*4),int((b[1]+128)*4)
            if not(6<i<1017 and 6<j<1017) or not gebiet[j,i]:continue
            g=np.array([h[j,i+4]-h[j,i-4],h[j+4,i]-h[j-4,i]]);L=np.hypot(*g)
            if L<1.6:continue
            g/=L
            for e in range(2):
                d=q.uniform(-.1,.35) if e==0 else q.uniform(.55,.95);x,z=b-g*d+q.normal(0,.10,2);r=q.uniform(.40,.60);u=int((x+128)*4),int((z+128)*4);bo=h[u[1],u[0]];top=oben+q.uniform(-.25,.35) if e==0 else bo+(oben-bo)*q.uniform(.12,.80)
                if top-bo<.25 and e:continue
                sechseck(M,x,min(bo,stufe)-1.,top,z,r,q.uniform(0,1.05),np.array((.80,.80,.86))*q.uniform(.82,1.12),(q.normal(0,.05),q.normal(0,.05)));n+=1
    return n
def holzkran(M,x,y,z,g):                       # Drehkran aus Balken mit Steinblock am Seil
    f=rahmen(x,y,z,g);t=(1.,.88,.75);[M.balken(f.p(a,.08,b),f.p(c,.08,d),.24,.22+.02*(b!=0),tint=t) for a,b,c,d in ((-1.5,0,1.5,0),(0,-1.5,0,1.5))];M.balken(f.p(0,0,0),f.p(0,5.6,0),.30,.30,tint=t);[M.balken(f.p(a,.2,b),f.p(0,2.0,0),.15,.15,tint=t) for a,b in ((1.3,0),(-1.3,0),(0,1.3),(0,-1.3))];M.balken(f.p(-1.4,5.3,0),f.p(4.2,6.1,0),.22,.26,tint=t);M.balken(f.p(0,3.2,0),f.p(2.7,5.75,0),.16,.18,tint=t);M.kasten(f,-1.7,-.9,4.6,5.2,-.4,.4,'fels',(.8,.8,.85),fase=.04);M.dreh(f.p(4.05,5.9,-.07),[(0,0),(.20,.0),(.15,.07),(.20,.14),(0,.14)],16,'eisen',EIS,achse=f.w);M.rohr([f.p(4.22,5.9,0),f.p(4.22,2.1,0)],.016,'putz',(.74,.60,.40),n=5);M.rohr([f.p(.05,1.1,.28),f.p(1.6,3.8,.12),f.p(3.95,6.1,0)],.014,'putz',(.74,.60,.40),n=5);M.dreh(f.p(-.30,1.1,.30),[(.16,0),(.16,.6)],12,'putz',(.74,.60,.40),achse=f.u);c=f.p(4.22,1.25,0);sechs=F(c,f.u,UP);M.kasten(sechs,-.42,.42,0,.62,-.34,.34,'fels',(.85,.85,.9),fase=.03);[M.rohr([c+UP*.86,sechs.p(a,.62,b)],.012,'eisen',EIS,n=4) for a in (-.36,.36) for b in (-.28,.28)]
def gleis(M,p,boden):                          # Schienen entlang von Punkten (x,z)
    p=[v3(a,boden(a,b)+.10,b) for a,b in p]
    for a,b in zip(p,p[1:]):
        d=ein(b-a);q=ein(np.cross(d,UP));L=np.linalg.norm(b-a);[M.balken(a+q*s*.32,b+q*s*.32,.055,.09,layer='eisen',tint=(.55,.5,.48),fase=0) for s in (-1,1)]
        for i in range(int(L/.62)+1):c=a+d*min(L,i*.62)-UP*.08;M.balken(c-q*.52,c+q*.52,.16,.10,tint=(.8,.72,.66),fase=0,ohne='v')
def lore(M,x,y,z,g,ton=(.42,.30,.25)):          # Kipplore mit Bloecken
    f=rahmen(x,y,z,g);c=np.array(ton);P=lambda u,v,w:f.p(u,v,w);[M.kasten(f,-.62,.62,.30,.38,s*.30-.04,s*.30+.04,'eisen',EIS) for s in (-1,1)]
    for u in (-.40,.40):[M.dreh(P(u,.19,s*.32-.03*s),[(0,0),(.19,.0),(.19,.03),(.16,.05),(.05,.05),(0,.08)],16,'eisen',(.4,.38,.38),achse=f.w*s) for s in (-1,1)];M.rohr([P(u,.19,-.36),P(u,.19,.36)],.03,'eisen',EIS,n=6)
    k=[(-.26,.42),(-.52,1.02)];lo=[(.62,.26),(.80,.52)]
    un=[P(a,.42,b) for a,b in ((-.62,-.26),(.62,-.26),(.62,.26),(-.62,.26))];ob=[P(a,1.02,b) for a,b in ((-.80,-.52),(.80,-.52),(.80,.52),(-.80,.52))]
    for i in range(4):j=(i+1)%4;q=[un[j],un[i],ob[i],ob[j]];M.quad(*q,'lack',c,teil=.6);M.quad(*[q[1],q[0],q[3],q[2]],'lack',c*.7,teil=.6);M.rohr([ob[i],ob[j]],.022,'eisen',EIS,n=5)
    r=np.random.default_rng(int(abs(x)));[M.kasten(F(P(r.uniform(-.5,.5),.86+r.uniform(-.06,.10),r.uniform(-.28,.28)),(math.cos(i),.2,math.sin(i)),(.1,1,.15)),-s,s,-s*.8,s*.8,-s*.7,s*.7,'fels',np.array((.85,.85,.9))*r.uniform(.8,1.2),fase=.02) for i,s in enumerate(r.uniform(.14,.24,11))]
# ---------- Feuerwehrauto (Oldtimer) ----------
def feuerwehrauto(M,f):                        # f wie beim Bus: u nach vorn, Ursprung hinten auf dem Boden
    ro=np.array((.62,.045,.025));ch,sw=FARBE['chrom'],FARBE['schwarz'];go=(1.3,.95,.40);P=lambda u,v,w:f.p(u,v,w);G=F(f.o,f.u,f.v);vorbau(M,f,ro,ro*1.02);k=lambda *a,**o:M.kasten(G,*a,**o)
    k(1.9,5.34,.36,.42,-1.20,-.92,'eisen',(.25,.25,.27),fase=.01);k(1.9,5.34,.36,.42,.92,1.20,'eisen',(.25,.25,.27),fase=.01);k(.0,5.05,.52,.66,-.92,.92,'eisen',(.2,.2,.22),fase=.01)
    k(.05,3.55,.66,1.62,-1.02,1.02,'putz',ro,fase=.03,extra=LACK,teil=.9);k(.02,3.58,1.60,1.67,-1.06,1.06,'putz',ro*.8,fase=.015,extra=LACK)
    for s in (-1,1):
        q=F(P(0 if s>0 else 3.6,0,s*1.02),f.u*s,f.v);[(M.kasten(q,a,a+.98,.99,1.30,0,.014,'putz',ro*1.05,fase=.006,extra=LACK,ohne='w'),platte(M,q,Box(a+.03,1.02,a+.95,1.27).difference(Box(a+.045,1.035,a+.935,1.255)),.014,.018,'kupfer',go,extra=BLANK,rueck=False),M.rohr([q.p(a+.40,1.21,.014),q.p(a+.40,1.21,.045),q.p(a+.58,1.21,.045),q.p(a+.58,1.21,.014)],.009,'eisen',ch,n=5,extra=BLANK)) for a in (.24,1.31,2.38)]
        schrift(M,q,'FEUERWEHR',1.80,1.45,.155,'putz',go,w=.004,d=.004,extra=BLANK,weit=.12);k(.05,4.95,.93,.955,min(s*1.02,s*1.035),max(s*1.02,s*1.035),'eisen',ch,extra=BLANK)
        for a in (.3,1.35,2.4,3.4):M.rohr([P(a,1.66,s*.96),P(a,1.98,s*.96)],.014,'kupfer',MESS,n=6,extra=BLANK)
        M.rohr([P(.2,1.98,s*.96),P(3.5,1.98,s*.96)],.018,'kupfer',MESS,n=7,extra=BLANK);M.dreh(P(-.32,1.05,s*.30),[(.0,-.03),(.10,-.03),(.10,.03),(.50,.035),(.56,.03),(.56,.0),(.50,-.005)],26,'putz',ro,achse=f.w*s,extra=LACK);[M.rohr([P(-.32,1.05,s*.32),P(-.32+math.cos(a)*.52,1.05+math.sin(a)*.52,s*.32)],.016,'putz',ro*1.1,n=5,extra=LACK) for a in np.arange(8)*math.pi/4]
        k(3.62,4.98,.66,1.16,min(s*.98,s*1.02),max(s*.98,s*1.02),'putz',ro,fase=.02,extra=LACK);M.dreh(P(4.86,1.72,s*.94),[(.0,-.10),(.07,-.09),(.10,.0),(.105,.02),(0,.03)],14,'kupfer',MESS,achse=f.u,extra=BLANK)
    M.dreh(P(-.32,1.05,-.27),[(.42,0),(.45,.05),(.42,.10),(.45,.15),(.42,.20),(.45,.25),(.42,.30),(.45,.35),(.42,.40),(.45,.45),(.42,.54)],22,'putz',(1.1,1.0,.78),achse=f.w);M.balken(P(-.32,1.05,-.4),P(-.32,1.05,.4),.05,.05,layer='eisen',tint=EIS);[M.balken(P(-.32,1.05,s*.40),P(.08,.72,s*.40),.06,.06,layer='eisen',tint=EIS) for s in (-1,1)]
    k(3.55,5.02,.62,.70,-.98,.98,'planken',(.9,.75,.62));[k(a,a+.52,.70,1.02,-.90,.90,'putz',LEDER,fase=.05,extra=LACK) for a in (3.66,)];M.kasten(F(P(3.64,.98,0),f.w,ein(f.v-f.u*.16)),-.90,.90,0,.55,-.07,.07,'putz',LEDER,fase=.05,extra=LACK);M.dreh(P(4.62,1.30,-.42),[(.19,-.012),(.205,.0),(.19,.012),(.178,0)],22,'putz',sw,achse=ein(f.u*-.72+f.v*.7));M.rohr([P(4.62,1.30,-.42),P(4.95,.95,-.42)],.02,'eisen',ch,n=6);[M.rohr([P(4.62,1.30,-.42)+ein(f.w*math.cos(a)+(f.v*.72+f.u*.7)*math.sin(a))*.19,P(4.62,1.30,-.42)],.009,'eisen',ch,n=4) for a in (0,2.1,4.2)]
    w=F(P(4.98,1.38,0),-f.w,ein(f.v-f.u*.12))
    for a,c in ((-.86,-.03),(.03,.86)):p=Box(a,0,c,.62);M.flaeche(w,p.buffer(-.02),'putz',(.9,1.,.5),raster=9,w=.0,extra=GLAS+8);M.flaeche(w,p.buffer(-.02),'putz',(.9,1.,.5),raster=9,w=-.006,extra=GLAS+8,rueck=True);platte(M,w,p.difference(p.buffer(-.03,join_style=2)),-.015,.015,'kupfer',MESS,extra=BLANK)
    k(4.94,5.10,.66,1.40,-.92,.92,'putz',ro,fase=.03,extra=LACK);M.dreh(P(5.16,1.52,.34),[(.0,.20),(.06,.19),(.09,.14),(.11,.05),(.15,.0),(.135,.0),(0,.06)][::-1],16,'kupfer',MESS,extra=BLANK);M.rohr([P(5.16,1.40,.55),P(5.16,1.80,.55),P(5.16,1.80,.34),P(5.16,1.72,.34)],.013,'kupfer',MESS,n=6,extra=BLANK)
    ho=(1.75,1.35,.85)                                                              # Holzleiter obenauf
    for s in (-.26,.26):M.balken(P(-.75,2.10,s),P(5.35,2.16,s),.055,.10,layer='planken',tint=ho)
    for i in range(18):a=-.62+i*.34;M.rohr([P(a,2.10+.06*(a+.75)/6.1,-.26),P(a,2.10+.06*(a+.75)/6.1,.26)],.017,'balken',ho,n=6)
    for a in (.35,3.35):M.balken(P(a,2.02,-.98),P(a,2.02,.98),.06,.05,layer='eisen',tint=ch);[M.balken(P(a,1.66,s*.40),P(a,2.02,s*.40),.05,.05,layer='eisen',tint=ch) for s in (-1,1)]
    M.balken(P(5.02,2.10,-.40),P(5.02,2.10,.40),.05,.05,layer='eisen',tint=ch);[M.rohr([P(5.02,1.40,s*.40),P(5.02,2.10,s*.40)],.016,'eisen',ch,n=6) for s in (-1,1)]
    for u,w_ in ((1.0,.55),(1.35,-.5),(2.2,.6),(2.6,-.55)):M.dreh(P(u,1.68,w_),[(.13,0),(.15,.02),(.13,.26),(.12,.26),(.11,.05)],12,'putz',(1.1,1.0,.78) if u>2 else ro,extra=LACK if u<2 else 0)
# ---------- Dinge auf dem Markt ----------
def kerzenware(M,f):                           # Auslage: Kerzen aller Groessen, gezogene Kerzen am Gestell; brennende kommen im Spiel dazu
    q=np.random.default_rng(4);T=((1.45,1.32,1.02),(1.2,.18,.10),(1.3,.72,.16),(.20,.36,.62),(1.5,1.44,1.32),(.30,.55,.25))
    for i in range(17):kerze(M,f.p(.12+i*.147,.88,-.12-.20*(i%3)+q.uniform(-.03,.03)),q.uniform(.026,.055),q.uniform(.10,.34),ton=T[int(q.integers(6))])
    for w in (-.95,):
        M.balken(f.p(.1,1.72,w),f.p(2.5,1.72,w),.04,.04,tint=(1.2,1.,.8))
        for i in range(20):kerze(M,f.p(.2+i*.115,1.36-.06*(i%2),w),.014,.28,ton=T[i%5]);M.rohr([f.p(.2+i*.115,1.62-.06*(i%2),w),f.p(.2+i*.115,1.72,w)],.003,'putz',(1.2,1.1,.9),n=3)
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
def brotware(M,f):
    q=np.random.default_rng(6)
    for i in range(6):
        c=f.p(.28+i*.41,.88,-.22);M.dreh(c,[(.14,0),(.17,.10),(.165,.11),(0,.05)],12,'putz_alt',(.95,.70,.42));n=4 if i%2 else 3
        for k in range(n):a=k*6.28/n;p=c+v3(math.cos(a)*.07,.10,math.sin(a)*.07);(M.dreh(p,[(0,-.035),(.06,-.02),(.068,.01),(.045,.045),(0,.055)],10,'putz',np.array((.85,.45,.15))*q.uniform(.8,1.15)) if i%2 else M.rohr([p+v3(-.13,.0,.02),p+v3(-.05,.03,0),p+v3(.05,.03,0),p+v3(.13,.0,-.02)],[.02,.045,.045,.02],'putz',np.array((.80,.40,.13))*q.uniform(.85,1.15),n=8))
def obstware(M,f):                                # Aepfel, Birnen, Kuerbisse, Pflaumen und Kartoffeln in flachen Holzkisten
    q=np.random.default_rng(8);h=(1.25,.95,.62)
    for i,(t,r,fl,x) in enumerate((((.60,.07,.045),.047,.92,LACK),((.50,.52,.10),.044,1.12,0),((.85,.33,.05),.088,.70,0),((.17,.06,.19),.041,.95,LACK),((.44,.31,.17),.046,.78,0))):
        u=.30+i*.50;M.kasten(f,u-.225,u+.225,.88,.895,-.46,-.08,'planken',h);[M.kasten(f,u-.225,u+.225,.895,.965,w,w+.014,'planken',np.array(h)*q.uniform(.9,1.1)) for w in (-.46,-.094)];[M.kasten(f,a,a+.014,.895,.965,-.446,-.094,'planken',np.array(h)*q.uniform(.9,1.1)) for a in (u-.225,u+.211)]
        nx,nz=int(.42/(2*r)),int(.35/(2*r))
        for a in range(nx):
            for b in range(nz):kugel(M,f.p(u+(a-(nx-1)/2)*.42/nx+q.normal()*.004,.895+r*fl+q.uniform(0,.018),-.27+(b-(nz-1)/2)*.35/nz+q.normal()*.004),r*q.uniform(.92,1.04),'putz',np.array(t)*q.uniform(.78,1.2),n=7 if r>.06 else 6,extra=x,flach=fl)
def brezel(M,f,s=1.):                          # goldene Brezel (Zeichen der Baeckerei), Mitte (0,0)
    P=np.array([(.17,-.17),(.12,-.06),(0,.10),(-.16,.27),(-.33,.20),(-.37,0),(-.24,-.22),(0,-.31),(.24,-.22),(.37,0),(.33,.20),(.16,.27),(0,.10),(-.12,-.06),(-.17,-.17)]);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);k=5;q=[.5*(2*Q[i]+(Q[i+1]-Q[i-1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(3*Q[i]-Q[i-1]-3*Q[i+1]+Q[i+2])*t**3) for i in range(1,len(P)) for t in np.arange(k)/k]+[P[-1]];n=len(q)-1
    M.rohr([f.p(a*s,b*s,.035*s*math.cos(math.pi*i/n)) for i,(a,b) in enumerate(q)],[(.028+.040*math.sin(math.pi*i/n)**2)*s for i in range(n+1)],'kupfer',(1.25,.75,.25),n=8,extra=BLANK)
def maronenofen(M,x,y,z,g):                    # Maroni-Ofen mit Glut; liefert Ort des Rauchs
    f=rahmen(x,y,z,g);c=f.p(0,0,0);[M.dreh(f.p(s*.55,.30,0)-f.u*.02*s,[(.24,0),(.30,.0),(.30,.05),(.24,.05),(.24,0)],18,'eisen',EIS,achse=f.u) for s in (-1,1)];M.kasten(f,-.50,.50,.42,.50,-.36,.36,'eisen',(.28,.28,.30),fase=.01);M.dreh(f.p(0,.5,0),[(.36,0),(.38,.03),(.38,.42),(.41,.45),(.41,.50),(.34,.50),(.33,.44),(0,.43)],22,'eisen',(.26,.25,.27));M.kasten(f,-.13,.13,.62,.80,.33,.392,'eisen',(.22,.22,.24),fase=.008);M.quad(f.p(-.10,.645,.394),f.p(.10,.645,.394),f.p(.10,.775,.394),f.p(-.10,.775,.394),'putz',(1.5,.38,.04),extra=LEUCHT);M.rohr([f.p(-.26,.95,-.2),f.p(-.26,2.0,-.2),f.p(-.32,2.12,-.24)],.055,'eisen',EIS,n=10);M.dreh(f.p(-.26,2.0,-.2),[(.12,.06),(.03,.16),(0,.17)],10,'eisen',EIS);q=np.random.default_rng(2)
    for i in range(46):a,d=q.uniform(0,6.28),.29*math.sqrt(q.random());kugel(M,c+v3(math.cos(a)*d,.955+q.uniform(0,.03),math.sin(a)*d),q.uniform(.020,.028),'putz',np.array((.30,.10,.045))*q.uniform(.7,1.5),n=5,extra=LACK,flach=.75)
    M.balken(f.p(.52,.48,-.28),f.p(1.35,.86,-.28),.04,.04);M.balken(f.p(.52,.48,.28),f.p(1.35,.86,.28),.04,.04);return f.p(-.32,2.15,-.24)
def stahlwolletisch(M,x,y,z,g):                 # Tisch mit kleiner Balkenwaage, Stahlwolle, Batterie; liefert Ort der Wolle
    f=rahmen(x,y,z,g);tisch(M,f,1.6,.8,.84);o=f.p(-.05,.84,-.08);M.dreh(o,[(.15,0),(.14,.025),(.03,.045),(.02,.42),(.035,.45),(0,.49)],14,'kupfer',MESS,extra=BLANK);M.balken(o+UP*.43-f.u*.42,o+UP*.43+f.u*.42,.022,.03,layer='kupfer',tint=MESS,fase=0);or_=None
    for s in (-1,1):
        e=o+UP*.43+f.u*s*.41;c=e-UP*.33;[M.rohr([e,c+v3(math.cos(a)*.13,.012,math.sin(a)*.13)],.0035,'kupfer',MESS,n=3) for a in (.4,2.5,4.6)];M.dreh(c,[(0,-.008),(.10,.0),(.145,.018),(.14,.02),(0,.004)],16,'kupfer',MESS,extra=BLANK);wolle(M,c+UP*.055,.105,s+3);or_=c+UP*.06 if s<0 else or_
    b_=f.p(.55,.84,.12);M.kasten(F(b_,f.u,UP),-.026,.026,0,.045,-.016,.016,'putz',(.03,.03,.03),extra=LACK);M.kasten(F(b_,f.u,UP),-.026,.026,.032,.045,-.0165,.0165,'putz',(1.3,.55,.08),extra=LACK);[M.dreh(F(b_,f.u,UP).p(s*.013,.045,0),[(.006,0),(.006,.006),(0,.006)],6,'eisen',FARBE['chrom'],extra=BLANK) for s in (-1,1)];wolle(M,f.p(.42,.88,-.18),.09,9);return or_
def wolle(M,p,r,saat):                          # Knaeuel aus feinen Stahlfaeden
    q=np.random.default_rng(saat);kugel(M,p,r*.72,'eisen',(.16,.16,.17),n=8,flach=.7)
    for i in range(30):a=q.normal(size=3);a/=np.linalg.norm(a);b=np.cross(a,q.normal(size=3));b/=np.linalg.norm(b);t0=q.uniform(0,6.28);M.rohr([np.asarray(p)+(a*math.cos(t)+b*math.sin(t))*r*q.uniform(.75,1.05)*np.array((1,.72,1)) for t in np.linspace(t0,t0+2.6,6)],.0032,'eisen',np.array((.55,.56,.60))*q.uniform(.7,1.3),n=3,extra=BLANK)
def feuerloescher(M,x,y,z,g):                   # Loescher am Pfosten mit Schild; liefert Ort
    f=rahmen(x,y,z,g);M.balken(f.p(0,-.3,-.10),f.p(0,1.95,-.10),.12,.08,layer='lack',tint=(1.0,.09,.05));M.kasten(f,-.27,.27,1.42,1.96,-.06,-.035,'lack',(1.05,.08,.045),fase=.008);w=(1.6,1.55,1.5);q=f.ab(0,1.72,-.035);M.flaeche(q,Box(-.075,-.19,.045,.10).buffer(.02),'putz',w,raster=9,w=.008);M.flaeche(q,Box(-.045,.10,.015,.16),'putz',w,raster=9,w=.008);M.flaeche(q,LineString([(-.015,.15),(.08,.16),(.12,.05),(.12,-.08)]).buffer(.012),'putz',w,raster=9,w=.008);flammenzeichen(M,q,.19,-.19,.13,.008)
    M.dreh(f.p(0,.55,.03),[(.0,0),(.085,.0),(.095,.02),(.095,.40),(.075,.47),(.03,.50),(.03,.54),(0,.54)],18,'lack',(1.05,.07,.04),extra=LACK);M.dreh(f.p(0,.55,.03),[(.099,.17),(.099,.32)],18,'putz',(1.4,1.35,1.2),umf=.6);M.kasten(f,-.02,.02,1.09,1.13,-.03,.13,'eisen',(.1,.1,.1));M.balken(f.p(0,1.14,-.02),f.p(0,1.20,.16),.025,.015,layer='lack',tint=(.1,.1,.1));M.rohr([f.p(.02,1.10,.03),f.p(.10,1.06,.05),f.p(.125,.88,.06),f.p(.11,.68,.06)],.012,'putz',(.03,.03,.03),n=6);M.dreh(f.p(.11,.60,.06),[(.022,0),(.014,.10)],8,'putz',(.03,.03,.03));[M.rohr([f.p(math.cos(a)*.099,v,.03+math.sin(a)*.099) for a in np.linspace(-2.9,-.25,9)],.007,'eisen',FARBE['chrom'],n=4,extra=BLANK) for v in (.68,.98)];return f.p(0,.85,.05)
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
def ballons(M):                                 # Traube aus Gasballons, Schnuere treffen sich im Ursprung
    q=np.random.default_rng(12)
    for i,c in enumerate(((1.35,.10,.06),(1.4,.75,.05),(.10,.42,1.1),(1.4,1.32,1.2),(.12,.75,.25),(1.3,.35,.05),(1.1,.12,.75))):
        a=i*2.4;p=v3(math.cos(a)*(.18+.09*i%.6),2.3+.26*(i%4)+.1*i/7,math.sin(a)*(.18+.10*i%.55));r=.235;M.dreh(p-UP*r*1.25,[(.0,0),(.03,.0),(.012,.035)]+[(r*math.sin(t)*(1 if t<math.pi/2 else 1.),.04+r*1.2*(1-math.cos(t))) for t in np.linspace(.22,math.pi,11)],16,'putz',c,extra=LACK);M.rohr([v3(0,0,0),p*.5+v3(0,-.1,0),p-UP*r*1.25],.004,'putz',(1.2,1.15,1.),n=3)
