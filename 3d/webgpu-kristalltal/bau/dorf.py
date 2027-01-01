# Dorf: Praxis mit Krankenwagen, Streufahrzeug, Wohnhaeuser, Bernds Hof mit Silo und Weide, Bootshaeuser, Steg, Eisbahn
from berg import *
import ausbau as au,anlagen as an,orte as ot
from ausbau import FARBE,LEUCHT,vorbau,platte,rahmen,tisch,schrift,breite,haufen,kiste
from wahrzeichen import kreis,schild,tor,EIS
from anlagen import marktstand
CH,SW=FARBE['chrom'],FARBE['schwarz'];ORANGE=(1.30,.34,.03);STROH=(2.3,1.85,1.05);KASTANIE=np.array((.62,.40,.27))
def an_kugel(M,p,r,ton):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,8)],10,'putz',ton,extra=LACK)
# ---------- Fahrzeuge (f wie beim Bus: u nach vorn, Ursprung hinten auf dem Boden) ----------
def scheibe_(M,q,p,r=.05,t_=.016):                              # Glas mit Zierrahmen
    p=p.buffer(-r).buffer(r,quad_segs=3);M.flaeche(q,p,'putz',(.9,1.,M.rng.random()*2),raster=9,w=.006,extra=GLAS+8);platte(M,q,p.buffer(.022,quad_segs=3).difference(p.buffer(-.004,quad_segs=3)),0,t_,'eisen',CH,extra=BLANK,rueck=False)
def karosse(M,f,u0,DA,ob,un,seiten_=(),W=1.08,BO=.52,GU=1.40,e=5.5):   # Aufbau von u0 bis zur Windschutzscheibe, davor die Haube
    P=lambda u,v,w:f.p(u,v,w);st=[(u,W,DA) for u in np.linspace(u0,4.6,max(2,round((4.6-u0)/.5)+1))]+[(4.68+.46*math.sin(a),W-.26*(1-math.cos(a)),DA-.24*(1-math.cos(a))) for a in np.linspace(.0,1.5,8)]
    se=lambda W_,D_,n=23:[(-W_*math.copysign(abs(math.cos(t))**(2/e),math.cos(t)),GU+(D_-GU)*abs(math.sin(t))**(2/e)) for t in np.linspace(0,math.pi,n)];MI=P((u0+5)/2,1.3,0);haut(M,[[P(u,v,w) for w,v in se(W_,D_)] for u,W_,D_ in st],'putz',ob,LACK,mitte=MI)
    for s in (-1,1):haut(M,[[P(u,v,s*W_*k) for v,k in ((GU,1),(1.1,1.012),(.8,1.0),(BO,.975))] for u,W_,_ in st],'putz',un,LACK,mitte=MI)
    u,W_,D_=st[-1];q=F(P(u,0,0),-f.w,f.v);M.flaeche(q,Polygon([(-w,v) for w,v in se(W_,D_)]).buffer(0),'putz',ob,raster=9,extra=LACK);M.flaeche(q,Polygon([(-W_,GU),(-W_*.975,BO),(W_*.975,BO),(W_,GU)]).buffer(0),'putz',un,raster=9,extra=LACK);q=F(P(u+.004,0,0),-f.w,f.v);[scheibe_(M,q,Box(a,1.52,b,2.08),.07) for a,b in ((-.71,-.03),(.03,.71))]
    for s in (-1,1):
        q=F(P(0,GU+.06,s*(W+.002)),f.u*s,f.v);[scheibe_(M,q,Box(*((a,.02,b,.66) if s>0 else (-b,.02,-a,.66)))) for a,b in seiten_];M.kasten(F(P(0,0,0),f.u,f.v),u0,4.66,GU-.017,GU+.017,min(s*W,s*(W+.014)),max(s*W,s*(W+.014)),'eisen',CH,extra=BLANK)
        for a in (3.86,4.66):M.kasten(q.ab(0,-.06-GU,0),*sorted((s*a-.006,s*a+.006)),.62,2.2,.0,.006,'putz',np.array(un)*.35,ohne='w')      # Fugen der Fahrertuer
        M.rohr([P(4.02,1.22,s*(W+.012)),P(4.02,1.22,s*(W+.05)),P(4.18,1.22,s*(W+.05)),P(4.18,1.22,s*(W+.012))],.011,'eisen',CH,n=5,extra=BLANK)
    vorbau(M,f,un,ob);return [(w,v) for w,v in se(W,DA)]
def aeskulap(M,f,u,v,h,ton=(.05,.16,.42),w=.02):                 # Stab mit Schlange, das Zeichen der Heilkunde
    M.rohr([f.p(u,v,w),f.p(u,v+h,w)],[h*.022,h*.034],'putz',ton,n=8,extra=LACK);M.dreh(f.p(u,v+h-.0,w)-UP*h*.02,[(0,-h*.05),(h*.05,0),(0,h*.05)],10,'putz',ton,extra=LACK);n=26;P=[]
    for i in range(n+1):t=i/n;a=t*math.pi*5;P.append(f.p(u+math.sin(a)*h*(.17-.07*t),v+h*(.10+.72*t),w+h*.045*math.cos(a)))
    P+=[f.p(u+h*.13,v+h*.88,w+h*.03),f.p(u+h*.20,v+h*.86,w+h*.03)];M.rohr(P,[h*(.012+.020*min(1,i/8)) for i in range(n+1)]+[h*.040,h*.012],'putz',ton,n=6,extra=LACK)
def krankenwagen(M,f):                                          # Hecktueren stehen offen: Trage, Decke, Infusionsbeutel; liefert (Ort des Beutels, Licht)
    we,bl=(1.35,1.32,1.22),(.05,.15,.36);P=lambda u,v,w:f.p(u,v,w);G=F(f.o,f.u,f.v);DA=2.62;ri=karosse(M,f,.0,DA,we,bl,((2.35,3.3),(3.94,4.60)))
    q=F(P(0,0,0),f.w,f.v);au_=Polygon([(-w,v) for w,v in ri]+[(-1.053,.52),(1.053,.52)]).buffer(0);oe=Box(-.88,.66,.88,2.36);M.flaeche(q,au_.difference(oe),'putz',we,raster=9,extra=LACK);M.leibung(q,oe,0,-.10,'putz',np.array(we)*.8,teil=9)
    M.trocken=1.;a0,a1,l=.02,3.42,(1.18,1.22,1.20);M.quad(P(a0,.66,.95),P(a1,.66,.95),P(a1,.66,-.95),P(a0,.66,-.95),'lack',(.30,.34,.36),teil=1.);M.quad(P(a1,2.40,.95),P(a0,2.40,.95),P(a0,2.40,-.95),P(a1,2.40,-.95),'putz',l,teil=1.2);[M.flaeche(F(P(a0 if s<0 else a1,0,s*.95),f.u*(-s),f.v),Box(0,.66,a1-a0,2.40),'putz',l,raster=1.2) for s in (-1,1)];M.flaeche(F(P(a1,0,.95),-f.w,f.v),Box(0,.66,1.9,2.40),'putz',np.array(l)*.92,raster=1.2,rueck=True)
    k=lambda *a,**o:M.kasten(G,*a,**o);k(2.5,3.40,.66,1.55,.45,.93,'lack',(.75,.80,.82),fase=.01);k(2.48,3.40,1.55,1.59,.43,.94,'planken',(1.2,1.0,.8));[k(2.52+i*.29,2.78+i*.29,1.62,1.78,.62,.84,'putz',c,fase=.012,extra=LACK) for i,c in enumerate(((.80,.08,.05),(1.2,1.2,1.15),(.08,.30,.55)))]
    for v in (1.72,2.05):k(1.0,3.4,v,v+.03,.66,.94,'lack',(1.1,1.12,1.12));[M.kasten(G,1.08+i*.27,1.28+i*.27,v+.03,v+.17+.05*(i%2),.70,.90,'putz',((1.2,1.2,1.15),(.35,.60,.75),(1.1,.75,.30))[i%3],fase=.01) for i in range(8)]
    # Trage mit Decke und Kissen
    t=G.ab(0,0,-.30);[M.rohr([t.p(.12,1.06,s*.30),t.p(2.15,1.06,s*.30)],.022,'eisen',CH,n=7,extra=BLANK) for s in (-1,1)];[M.rohr([t.p(u,1.06,-.30),t.p(u,1.06,.30)],.018,'eisen',CH,n=6,extra=BLANK) for u in (.12,2.15)];[(M.rohr([t.p(u,1.05,s*.28),t.p(u+.22*(1 if u<1 else -1),.76,s*.28)],.016,'eisen',CH,n=5),M.dreh(t.p(u+.22*(1 if u<1 else -1),.73,s*.28-.02),[(0,0),(.07,0),(.07,.04),(0,.04)],12,'putz',SW,achse=f.w)) for u in (.45,1.8) for s in (-1,1)]
    M.kasten(t,.16,2.11,1.07,1.19,-.28,.28,'putz',(1.25,1.25,1.2),fase=.03);haut(M,[[t.p(u,1.205+.03*math.sin(u*7+x*6)+.05*math.cos(x*4.6),x*.66) for x in np.linspace(-.5,.5,7)] for u in np.linspace(.18,1.42,9)],'putz',(.07,.24,.50),mitte=t.p(.8,-9,0));M.kasten(t,1.72,2.08,1.19,1.29,-.23,.23,'putz',(1.4,1.4,1.36),fase=.045)
    # Infusion: Beutel am Haken, Tropfkammer, Schlauch
    b=t.p(.52,1.98,.10);M.rohr([b+UP*.40,b+UP*.20],.010,'eisen',CH,n=5);h=F(b,f.w,f.v);p=Box(-.15,-.22,.15,.20).buffer(-.05).buffer(.05);platte(M,h.ab(0,0,-.02),p,-.018,.018,'putz',(1.15,1.45,1.55),extra=LACK);M.kasten(h,-.115,.115,-.12,.13,-.002,.004,'putz',(1.5,1.5,1.45),ohne='w')
    [schrift(M,h,z,0,v,g_,'putz',c,w=.004,d=.002,font='LiberationSans-Bold') for z,v,g_,c in (('ISOTONISCHE',.095,.028,(.05,.05,.06)),('KOCHSALZL\u00d6SUNG',.058,.025,(.05,.05,.06)),('NaCl 0,9 %',.002,.042,(.55,.04,.03)),('500 ml',-.062,.030,(.05,.05,.06)))];M.dreh(b-UP*.38,[(0,0),(.018,.01),(.018,.10),(.008,.13),(.008,.17)],8,'putz',(1.2,1.5,1.6),extra=LACK);M.rohr([b-UP*.38,b-UP*.52+f.u*.05,b-UP*.66+f.u*.22,b-UP*.72+f.u*.42],.006,'putz',(1.2,1.4,1.5),n=5,extra=LACK)
    M.kasten(G,1.2,2.2,2.375,2.40,-.14,.14,'putz',(1.3,1.25,1.1),extra=LEUCHT);M.trocken=0.
    for s in (-1,1):                                            # Tuerfluegel, weit offen
        a=math.radians(108);d=ein(-f.w*s*math.cos(a)-f.u*math.sin(a));g=F(P(-.01,0,s*.90),d,f.v);M.kasten(g,.0,.87,.62,2.40,-.028,.028,'putz',we,fase=.012,extra=LACK)
        for r in (1,-1):z=F(g.p(0,0,0),g.u*r,g.v);scheibe_(M,F(z.o+z.w*.026,z.u,z.v),Box(*(sorted((r*.14,r*.74))[0],1.62,sorted((r*.14,r*.74))[1],2.18)),.06);M.kasten(z,*sorted((r*.02,r*.85)),1.30,1.42,.028,.033,'putz',bl,extra=LACK,ohne='w')
        q=F(P(0 if s>0 else 5.,0,s*1.094),f.u*s,f.v);x=1.20 if s>0 else 3.80;schrift(M,q,'RETTUNGSWAGEN',x,1.60,.140,'putz',bl,w=.0,d=.006,extra=LACK,font='LiberationSans-Bold');aeskulap(M,q,x,1.82,.52,bl,.012)
    for u in (4.45,):M.dreh(P(u,DA-.02,0),[(.13,0),(.13,.05),(.105,.06),(.10,.16),(.06,.22),(0,.235)],16,'putz',(.05,.16,1.05),extra=LEUCHT);M.dreh(P(u,DA-.02,0),[(.14,0),(.14,.05)],16,'eisen',CH,extra=BLANK)
    schneeplatte(M,P(.55,DA-.02,.80),f.u,-f.w,3.1,1.6,.15,(1,1,1,1),.6,.8);return b,P(1.6,2.2,0)
def streuwagen(M,f):                                            # orangefarbenes Streufahrzeug mit Raeumschild und Streuteller
    o=np.array(ORANGE);P=lambda u,v,w:f.p(u,v,w);G=F(f.o,f.u,f.v);k=lambda *a,**q:M.kasten(G,*a,**q);DA=2.42;ri=karosse(M,f,3.62,DA,o,o*.92,((3.94,4.60),));q=F(P(3.62,0,0),f.w,f.v);M.flaeche(q,Polygon([(-w,v) for w,v in ri]+[(-1.053,.52),(1.053,.52)]).buffer(0),'putz',o,raster=9,extra=LACK);scheibe_(M,F(P(3.615,0,0),f.w,f.v),Box(-.5,1.62,.5,2.08),.07)
    k(-.1,3.62,.66,.82,.30,.44,'eisen',(.24,.24,.25));k(-.1,3.62,.66,.82,-.44,-.30,'eisen',(.24,.24,.25));[k(.35,2.4,.44,.98,min(s*.98,s*1.06),max(s*.98,s*1.06),'putz',o*.9,fase=.02,extra=LACK) for s in (-1,1)]
    # Streukasten: oben breit, unten schmal
    pr=[(-1.06,2.02),(-1.06,1.62),(-.42,.90),(.42,.90),(1.06,1.62),(1.06,2.02)];MI=P(1.8,1.6,0);haut(M,[[P(u,v,w) for w,v in pr] for u in (.22,1.2,2.3,3.4)],'putz',o,LACK,mitte=P(1.8,1.75,0));[M.flaeche(F(P(u,0,0),f.w*s,f.v),Polygon([(w*s,v) for w,v in pr]).buffer(0),'putz',o*.95,raster=2,extra=LACK) for u,s in ((.22,1),(3.4,-1))]
    for s in (-1,1):
        for u in (.24,1.26,2.32,3.38):M.kasten(G,u-.035,u+.035,1.62,2.02,min(s*1.06,s*1.10),max(s*1.06,s*1.10),'putz',o*.8,extra=LACK)
        k(.18,3.44,2.0,2.06,min(s*1.02,s*1.11),max(s*1.02,s*1.11),'putz',o*.8,fase=.01,extra=LACK);q=F(P(0 if s>0 else 3.6,0,s*1.064),f.u*s,f.v);schrift(M,q,'WINTERDIENST',1.80,1.81,.24,'putz',(1.5,1.48,1.4),w=.042,d=.006,extra=LACK,font='LiberationSans-Bold')
    [k(u-.04,u+.04,2.0,2.06,-1.06,1.06,'putz',o*.8,extra=LACK) for u in (.22,3.4)];r=np.random.default_rng(4);X=np.linspace(.27,3.35,12);Z=np.linspace(-1.02,1.02,8);M.trocken=1.;haut(M,[[P(x,1.92+.34*(1-(z/1.02)**2)*(1-((x-1.8)/1.6)**4)+r.uniform(-.02,.02),z) for z in Z] for x in X],'kiesel',(.80,.78,.74),mitte=P(1.8,.5,0))   # Splitt mit wenig Salz
    [salzwuerfel(M,zufallsrahmen(r,P(x,1.93+.33*(1-(z/1.02)**2)*(1-((x-1.8)/1.6)**4),z),UP,.6),w,w,w,KLAR,0) for x,z,w in zip(r.uniform(.4,3.2,40),r.uniform(-.75,.75,40),r.uniform(.012,.03,40))];M.trocken=0.
    # Streuteller
    M.dreh(P(-.32,.36,0),[(0,0),(.40,.0),(.42,.02),(.40,.05),(.10,.06),(.06,.24),(0,.24)],22,'eisen',(.62,.62,.64),extra=BLANK);[M.kasten(F(P(-.32,.40,0),f.u*math.cos(a)+f.w*math.sin(a),UP),.08,.38,0,.07,-.01,.01,'eisen',(.55,.55,.57)) for a in np.arange(4)*math.pi/2+.3];haut(M,[[P(-.32+math.cos(a)*r_,v,math.sin(a)*r_) for a in np.linspace(0,2*math.pi,13)] for r_,v in ((.30,.98),(.13,.62))],'putz',o*.8,LACK,mitte=P(-.32,.8,0));k(-.62,.22,.96,1.02,-.34,.34,'putz',o*.85,extra=LACK)
    q=F(P(-.02,0,0),f.w,f.v);M.kasten(q,-.62,.62,1.12,1.48,.0,.03,'putz',(1.4,1.38,1.3),ohne='w');[schrift(M,q,t,0,v,g_,'putz',(.05,.05,.05),w=.03,d=.003,font='LiberationSans-Bold') for t,v,g_ in (('SPARSAM STREUEN',1.385,.082),('viel Splitt, wenig Salz',1.225,.068))];[M.kasten(q,-.98+i*.245,-.98+i*.245+.12,.72,.84,0,.03,'putz',(.95,.05,.03) if i%2 else (1.45,1.4,1.3),ohne='w') for i in range(8)]
    # Raeumschild vorn
    B=lambda s,t:P(7.25+.16*math.cos(t*2.3-.35)+.12*abs(s),.10+.95*t,s*1.42);haut(M,[[B(s,t) for t in np.linspace(0,1,8)] for s in np.linspace(-1,1,9)],'putz',o,LACK,mitte=P(5.5,.6,0));haut(M,[[B(s,t)-f.u*.012 for t in np.linspace(0,1,8)] for s in np.linspace(-1,1,9)],'eisen',(.35,.34,.33),mitte=P(9.5,.6,0));[M.rohr([P(6.4,.55,s*.4),P(7.2,.45,s*.6)],.045,'eisen',(.24,.24,.25),n=7) for s in (-1,1)]
    for i in range(10):s=-1+i*.2;M.quad(B(s+.2,.0)+f.u*.012,B(s,.0)+f.u*.012,B(s,.16)+f.u*.012,B(s+.2,.16)+f.u*.012,'putz',(1.3,.95,.05) if i%2 else (.05,.05,.05),extra=LACK)
    for s in (-.45,.45):M.dreh(P(4.35,DA-.02,s),[(.10,0),(.10,.05),(.085,.06),(.08,.15),(.05,.20),(0,.21)],14,'putz',(1.35,.62,.03),extra=LEUCHT)
    return P(-.32,.6,0)
# ---------- Kleinigkeiten im Schnee ----------
def schneemann(M,x,y,z,g,s=1.,hut='zylinder'):
    f=rahmen(x,y,z,g);M.trocken=1.
    for v,r in ((.38,.46),(1.02,.34),(1.50,.23)):M.dreh(f.p(0,(v-r*.92)*s,0),[(r*s*math.sin(t),r*s*.92*(1-math.cos(t))) for t in np.linspace(0,math.pi,11)],16,'schnee',(1.18,1.2,1.24))
    M.dreh(f.p(0,1.52*s,.20*s),[(.032*s,0),(.020*s,.12*s),(0,.24*s)],8,'putz',(1.3,.42,.04),achse=f.w);[M.dreh(f.p(u*s,v*s,w*s),[(.022*s,-.01),(.022*s,.01),(0,.02)],6,'putz',(.04,.04,.045),achse=f.w) for u,v,w in ((-.075,1.59,.205),(.075,1.59,.205),(0,1.16,.315),(0,1.00,.335),(0,.84,.315))]
    [M.rohr([f.p(e*.30*s,1.06*s,0),f.p(e*.62*s,1.24*s,.06),f.p(e*.80*s,1.44*s,.08)],[.018*s,.013*s,.006],'rinde',(.5,.38,.3),n=5) for e in (-1,1)];M.dreh(f.p(0,1.29*s,0),[(.24*s,0),(.255*s,.04*s),(.24*s,.09*s),(.18*s,.10*s)],14,'putz',(.62,.05,.04));M.kasten(F(f.p(.10*s,1.32*s,.22*s),ein(f.u+f.v*.1),f.v),-.045*s,.045*s,-.38*s,0,0,.03*s,'putz',(.62,.05,.04))
    if hut=='zylinder':M.dreh(f.p(0,1.67*s,0),[(.27*s,0),(.27*s,.02*s),(.16*s,.03*s),(.155*s,.26*s),(.0,.265*s)],16,'putz',(.05,.05,.06))
    else:M.dreh(f.p(0,1.62*s,0),[(.225*s,0),(.23*s,.07*s),(.19*s,.17*s),(.08*s,.25*s),(0,.27*s)],14,'putz',(.08,.24,.45));M.dreh(f.p(0,1.86*s,0),[(0,0),(.06*s,.03*s),(.06*s,.07*s),(0,.11*s)],9,'putz',(1.35,1.3,1.2))
    M.trocken=0.
def skier(M,f,u,ton=(.55,.07,.05)):                             # ein Paar Holzski mit Stoecken, an die Wand gelehnt
    for i in (0,1):
        P=[f.p(u+i*.13,.0,.42),f.p(u+i*.12,1.4,.12),f.p(u+i*.11,1.72,.06),f.p(u+i*.11,1.86,.10)]
        for a,b in zip(P,P[1:]):M.balken(a,b,.085,.018,hoch=f.w,layer='planken',tint=np.array(ton)*1.4,fase=0)
        M.rohr([f.p(u+.42+i*.16,.0,.36),f.p(u+.40+i*.10,1.25,.06)],.011,'planken',(1.3,1.0,.7),n=5);M.dreh(f.p(u+.42+i*.157,.10,.336),[(.075,0),(.08,.01),(.075,.02)],10,'rinde',(.6,.45,.35))
def rodel(M,x,y,z,g,lehnt=False,ton=(1.25,.98,.70)):             # Kinderschlitten
    M.trocken=1.;f=rahmen(x,y,z,g);f=f if not lehnt else F(f.p(0,.02,.30),ein(f.v*.93-f.w*.34),ein(f.w*.93+f.v*.34));h=np.array(ton)
    for s in (-1,1):M.rohr([f.p(-.02 if lehnt else -.55,.03,s*.19),f.p(.95 if lehnt else .42,.03,s*.19),f.p(1.12 if lehnt else .58,.10,s*.19),f.p(1.17 if lehnt else .62,.24,s*.18)],.017,'planken',h,n=6);[M.rohr([f.p(u,.03,s*.19),f.p(u,.24,s*.16)],.015,'planken',h*.9,n=5) for u in ((.2,.8) if lehnt else (-.35,.30))]
    o=.55 if lehnt else 0;[M.kasten(f,o-.55,o+.52,.24,.262,w-.035,w+.035,'planken',h*M.rng.uniform(.88,1.1),fase=.005) for w in (-.15,-.075,0,.075,.15)];M.trocken=0.
def vogelhaus(M,x,y,z,g):
    f=rahmen(x,y,z,g);h=BRAUN*1.7;M.balken(f.p(0,-.3,0),f.p(0,1.45,0),.08,.08,tint=h);M.kasten(f,-.24,.24,1.45,1.48,-.20,.20,'planken',h*1.1);[M.balken(f.p(u,1.48,w),f.p(u,1.76,w),.03,.03,tint=h,fase=0) for u in (-.19,.19) for w in (-.15,.15)]
    satteldach(M,f.p(-.24,1.76,.20),f.u,-f.w,.48,.40,.17,'schindel',(1,.95,.9),ue=.06,og=(.05,.05),holz=h,dick=.02,schnee=.10,ras=.3,eis=.0,sparren=(0,0));M.dreh(f.p(0,1.485,0),[(.10,0),(.07,.025),(0,.035)],8,'kiesel',(1.2,.9,.5))
def holzzaun(M,P,boden,h=1.05,pf=2.1,ton=(.85,.70,.58)):         # Weidezaun aus Stangen, Schnee auf den Latten
    for a,b in zip(P,P[1:]):
        L=math.dist(a,b);n=max(1,round(L/pf));Q=[v3(a[0]+(b[0]-a[0])*i/n,0,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)];Q=[v3(q[0],boden(q[0],q[2]),q[2]) for q in Q];d=ein(Q[-1]-Q[0]);w=ein(np.cross(d,UP))
        for q in Q[int(a is not P[0]):]:M.rohr([q-UP*.3,q+UP*(h+.10)],.065,'balken',np.array(ton)*M.rng.uniform(.85,1.1),n=7);kissen(M,F(q+UP*(h+.10),d,UP),-.07,.07,-.07,.07,0,.08)
        for p,q in zip(Q,Q[1:]):
            for v in (.38,.70,h-.02):M.rohr([p+UP*(v+M.rng.uniform(-.02,.02))+w*.07,q+UP*(v+M.rng.uniform(-.02,.02))+w*.07],.042,'balken',np.array(ton)*M.rng.uniform(.85,1.1),n=6)
            leiste(M,p+UP*(h+.02)+w*.07,q+UP*(h+.02)+w*.07,.10,.075,quer=w,seg=.6)
# ---------- Haeuser nach Lageplan ----------
WE,CR,RS,SB,OK_,GR,BLA=(PUTZE[k] for k in ('weiss','creme','rosa','salbei','ocker','grau','blau'));L_B,L_R,L_G,L_H=(.09,.18,.32),(.36,.055,.04),(.055,.20,.12),(.42,.26,.16)
ALP=dict(giebel='bretter',holz=BRAUN*1.05,dachart='schindel',gi=4.0)
DORF=dict(                                                     # unten verputzter Stein, oben dunkles Holz mit Balkonen
 n1=dict(unten='putz',uton=RS,oben='blockholz',laden=L_G,lauben=(.05,.95),tuer_u=.36,gauben=(0,0)),n2=dict(unten='bruch',uton=(1.02,1,.98),oben='putz',farbe=OK_,laden=L_R,first='u',gauben=(2,0),tuer_u=.62),
 n3=dict(unten='putz',uton=BLA,oben='blockholz',laden=L_R,lauben=(.10,.90),tuer_u=.66),n4=dict(unten='putz',uton=CR,oben='blockholz',laden=L_B,lauben=(.05,.95),tuer_u=.35),n5=dict(unten='bruch',uton=(1.02,1,.98),oben='putz',farbe=RS,laden=L_G,first='u',gauben=(1,0),tuer_u=.35),
 w1=dict(unten='putz',uton=SB,oben='blockholz',laden=L_R,lauben=(.05,.95),tuer_u=.64),w2=dict(unten='bruch',uton=(1.02,1,.98),oben='blockholz',laden=L_G,first='u',gauben=(1,0),tuer_u=.36),
 e1=dict(unten='putz',uton=CR,oben='blockholz',laden=L_G,lauben=(.05,.95),tuer_u=.36),e2=dict(unten='bruch',uton=(1.02,1,.98),oben='putz',farbe=GR,laden=L_R,first='u',gauben=(2,0),tuer_u=.38),e3=dict(unten='putz',uton=OK_,oben='blockholz',laden=L_B,lauben=(.10,.90),tuer_u=.64),e4=dict(unten='putz',uton=WE,oben='blockholz',laden=L_R,lauben=(.05,.95),tuer_u=.64),
 m1=dict(unten='putz',uton=OK_,oben='blockholz',laden=L_G,lauben=(.05,.95),tuer_u=.36),m2=dict(unten='bruch',uton=(1.02,1,.98),oben='putz',farbe=SB,laden=L_R,first='u',gauben=(2,0),tuer_u=.62),m3=dict(unten='putz',uton=CR,oben='blockholz',laden=L_B,lauben=(.05,.95),tuer_u=.36),m4=dict(unten='putz',uton=BLA,oben='blockholz',laden=L_R,lauben=(.05,.95),tuer_u=.64),m5=dict(unten='bruch',uton=(1.02,1,.98),oben='blockholz',laden=L_G,first='u',gauben=(1,0),tuer_u=.36),
 hofhaus=dict(unten='putz',uton=WE,oben='blockholz',laden=L_G,lauben=(.04,.96),tuer_u=.5,gi=4.6))
def wohnhaus(M,n,B,b,t,boden,seed):                             # Haus mit Blumenkaesten voller Tannengruen, Holzstapel, Schneewehen, Bank oder Schlitten vor der Tuer
    M.rng=np.random.default_rng(seed);k={**ALP,**DORF[n]};K=hs.haus(M,B,b,t,eg=2.95,og=2.6,**k);r=M.rng;tu=K['tu'];w=[b*(i+.5)/round(b/2.35) for i in range(round(b/2.35))];[kasten_gruen(M,B,u,.70,1.1) for u in w if abs(u-tu)>1.35 and r.random()<.8]
    if k.get('lauben'):n_=round(b/2.6);[kasten_gruen(M,K['C'].ab(0,0,1.02),b*(i+.5)/n_,2.97+.72,1.5) for i in range(n_)]
    S,N_,R=seiten(B,b,t);s=S if tu<b/2 else N_;hs.holzstapel(M,F(s.p(0,0,.10),s.u,UP),1.0,1.0+r.uniform(2.6,4.4),r.uniform(.56,.80) if n!='hofhaus' else 1.3)
    for f,l in ((N_ if s is S else S,t),(R,b)):wehe(M,f,.3,l-.3,.9,.42,.05)
    a,c=(0.3,tu-1.0) if tu>b/2 else (tu+1.0,b-.3);wehe(M,B,a,c,.55,.22,.09);d=int(r.integers(4));e=(tu+1.25,1) if tu<b/2 else (tu-1.25,-1)
    if d==0:an.bank_(M,*B.p(e[0]+e[1]*1.1,0,.75),math.degrees(math.atan2(B.u[0],B.u[2])))
    elif d==1:rodel(M,*B.p(e[0]+.1*e[1],.02,.10),math.degrees(math.atan2(B.u[0],B.u[2])),True)
    elif d==2:skier(M,B,e[0]-.25 if e[1]<0 else e[0]-.1)
    else:rodel(M,*B.p(e[0]+e[1]*.6,.02,.9),math.degrees(math.atan2(B.u[0],B.u[2]))+20)
    return K
def praxis(M,B,b=14.,t=12.):                                    # Arztpraxis von Dr. Mina
    K=hs.haus(M,B,b,t,eg=3.1,og=2.7,gi=4.4,first='u',unten='putz',uton=WE,oben='blockholz',giebel='bretter',holz=BRAUN*1.05,dachart='schindel',laden=(.07,.22,.36),tuer_u=10/14,tuer_ton=(.07,.22,.36),gauben=(2,0),lauben=(.04,.60),fenster_eg=(.10,.27,.44,.89))
    holzschild(M,K['C'].ab(0,0,.03),'ARZTPRAXIS',10.9,3.62,4.6,.62,.56,(.06,.15,.24));M.rohr([B.p(12.15,2.95,.0),B.p(12.15,2.95,.95)],.022,'eisen',EIS,n=6);[M.rohr([B.p(12.15,2.95,w),B.p(12.15,2.80,w)],.012,'eisen',EIS,n=4) for w in (.25,.85)]
    for s in (1,-1):
        g=F(B.p(12.15,1.98,.55),B.w*s,UP);M.kasten(g,-.40,.40,0,.80,-.04,.045,'putz',(1.35,1.38,1.36),fase=.02,extra=LACK);aeskulap(M,g,0,.10,.60,(.05,.20,.42),.075)
    kasten_gruen(M,B,1.4,.70,1.1);kasten_gruen(M,B,3.8,.70,1.1);kasten_gruen(M,B,6.2,.70,1.1);[kasten_gruen(M,K['C'].ab(0,0,1.02),u,3.12+.72,1.6) for u in (1.7,4.4,7.1)];S,N_,R=seiten(B,b,t);[wehe(M,f,.3,l-.3,.9,.4,.05) for f,l in ((N_,t),(S,t),(R,b))];an.bank_(M,*B.p(8.2,0,.8),math.degrees(math.atan2(B.u[0],B.u[2])));return dict(tuer=10.,K=K)
def heuballen(M,f,u,v,w,l=1.1,h=.5,t=.55,dr=0.):g=F(f.p(u,v,w),f.u,f.v).dreh(dr) if dr else F(f.p(u,v,w),f.u,f.v);M.kasten(g,-l/2,l/2,0,h,-t/2,t/2,'reisig',np.array(STROH)*M.rng.uniform(.8,1.12),fase=.05,teil=.8);[M.kasten(g,x-.012,x+.012,-.004,h+.006,-t/2-.006,t/2+.006,'putz',(.9,.7,.4)) for x in (-l*.25,l*.25)]
def scheune(M,B,b=20.,t=14.):                                   # Bernds Stall: Tor offen, drinnen Heu, Licht und Werkzeug
    of=(10.,-.6,4.6,4.0,.35);K=hs.haus(M,B,b,t,eg=4.1,og=0,ng=0,gi=6.2,first='u',unten='planken',uton=(.98,.80,.66),giebel='bretter',holz=BRAUN*1.15,dachart='schindel',laden=L_R,offen=[of],fenster_eg=(.078,.198,.802,.922),schlote=0)
    [M.balken(B.p(10+s*2.45,-.1,.05),B.p(10+s*2.45,4.05,.05),.28,.26,tint=HO*1.1) for s in (-1,1)];M.balken(B.p(7.3,3.86,.07),B.p(12.7,3.86,.07),.32,.28,tint=HO*1.1)
    for s in (-1,1):                                            # Torfluegel, aussen an die Wand geklappt
        x=10+s*(2.6+1.18);g=B.ab(0,0,.12);[M.kasten(g,x-1.15+i*.23,x-.925+i*.23,.08,3.55,0,.05,'planken',np.array((.95,.34,.24))*M.rng.uniform(.82,1.1),ohne='w') for i in range(10)];[M.balken(g.p(x-1.15,v,.07),g.p(x+1.15,v,.07),.16,.05,hoch=g.w,tint=KASTANIE*1.5) for v in (.45,1.85,3.2)];[M.balken(g.p(x-s*1.05,v,.07),g.p(x+s*1.05,v+1.25,.07),.14,.045,hoch=g.w,tint=KASTANIE*1.5) for v in (.52,1.92)]
    raum(M,B,.4,b-.4,.40,9.6,.02,4.0,('planken_grau',(.72,.62,.54)),('planken',(.86,.70,.58)),('planken',(.44,.35,.30)),lo=Box(7.7,-1,12.3,3.95),balken=(2.2,4.4,6.6,8.8),ho=BRAUN*1.2)
    f=B.ab(0,.02,0);[heuballen(M,f,2.0+i*1.16+(j%2)*.3,j*.5,-8.6+.58*k,dr=M.rng.uniform(-.05,.05)) for j in range(5) for i in range(4) for k in range(2) if j<4 or i%2];[heuballen(M,f,13.4+i*1.16,j*.5,-9.0,dr=M.rng.uniform(-.05,.05)) for j in range(3) for i in range(4-j)];haufen(M,*f.p(9.6,.0,-7.6),1.7,1.0,'reisig',STROH,9,flach=1.2)
    for u,a in ((6.6,.10),(7.0,.16)):M.rohr([f.p(u,.0,-9.0),f.p(u+a,1.6,-9.5)],.018,'planken',(1.3,1.0,.7),n=6);[M.rohr([f.p(u+a+x*.10,1.55,-9.49),f.p(u+a+x*.11,1.95,-9.42)],.007,'eisen',EIS,n=4) for x in (-1,-.33,.33,1)]
    for i in range(3):M.dreh(f.p(17.4+i*.52,0,-1.6-.1*i),[(.17,0),(.19,.03),(.19,.48),(.12,.60),(.12,.66),(.15,.68),(.15,.74),(0,.77)],14,'eisen',(.80,.80,.82),extra=BLANK)      # Milchkannen
    M.kasten(f,14.2,17.0,0,.55,-3.4,-2.7,'planken',(.95,.78,.62),fase=.02);haufen(M,*f.p(15.6,.42,-3.05),1.2,.35,'reisig',STROH,11,kiste=(f.ab(15.6,0,-3.05),1.36,.31));L=[haengelampe(M,B.p(u,3.9,w),.6) for u,w in ((10.,-2.6),(5.,-5.8),(15.,-5.8))];M.trocken=0.
    S,N_,R=seiten(B,b,t);[wehe(M,g,.4,l-.4,1.1,.5,.05) for g,l in ((N_,t),(S,t),(R,b))];hs.holzstapel(M,F(S.p(0,0,.10),S.u,UP),1.,6.5,1.3);return dict(innen=L,lampen=[B.p(10+s*2.9,3.0,0) for s in (-1,1)],K=K)
def silo(M,x,y,z,r,h):                                          # Holzsilo mit Eisenringen, Leiter und verschneitem Kegeldach
    n=30;[M.quad(v3(x+math.cos(b)*r,y-.4,z+math.sin(b)*r),v3(x+math.cos(a)*r,y-.4,z+math.sin(a)*r),v3(x+math.cos(a)*r,y+h,z+math.sin(a)*r),v3(x+math.cos(b)*r,y+h,z+math.sin(b)*r),'planken',np.array((.80,.62,.48))*M.rng.uniform(.82,1.12),teil=2.) for a,b in ((2*math.pi*i/n,2*math.pi*(i+1)/n) for i in range(n))]
    [M.dreh((x,y+v,z),[(r+.01,-.04),(r+.035,-.04),(r+.035,.04),(r+.01,.04)],n,'eisen',(.38,.34,.31)) for v in np.linspace(.5,h-.5,8)];M.dreh((x,y+h,z),[(r-.05,-.08),(r+.35,-.10),(r+.35,.02),(r*.5,h*.0+1.15),(0,2.0)],24,'schindel',(1,.95,.9));sn=[(r+.28,-.10),(r+.42,-.11),(r+.50,.02),(r+.46,.16),(r+.30,.30),(r*.72,.95),(r*.38,1.62),(.30,2.16),(.0,2.30)];M.dreh((x,y+h,z),sn,28,'schnee',(1,1,1));M.trocken=0.
    zapfen(M,[(v3(x+math.cos(a)*(r+.36),y+h-.08,z+math.sin(a)*(r+.36)),M.rng.uniform(.15,.75),M.rng.uniform(.02,.05)) for a in np.arange(0,6.28,.13) if M.rng.random()<.62]);leiter(M,(x-.3,y,z-r-.16),(x-.3,y+h-.2,z-r-.10),.44)
def leckstein(M,x,y,z,g):                                       # Salzleckstein unter einem Daechlein am Weidezaun; liefert seinen Ort
    f=rahmen(x,y,z,g);h=BRAUN*1.6;[M.balken(f.p(s*.62,-.4,0),f.p(s*.62,1.62,0),.11,.11,tint=h) for s in (-1,1)];M.balken(f.p(-.74,1.56,0),f.p(.74,1.56,0),.11,.12,tint=h);satteldach(M,f.p(-.78,1.62,.36),f.u,-f.w,1.56,.72,.30,'schindel',(1,.95,.9),ue=.08,og=(.06,.06),holz=h,dick=.03,schnee=.16,ras=.5,eis=.7,sparren=(0,0));M.rohr([f.p(0,1.50,0),f.p(0,1.18,0)],.012,'putz',(1.0,.8,.5),n=5)
    M.trocken=1.;salzwuerfel(M,F(f.p(0,.98,0),f.u,UP),.17,.21,.13,(1.45,.80,.72),.18);[M.dreh(f.p(u,v,w),[(.0,-.004),(.075,0),(.06,.015),(0,.02)],10,'salzfels',(1.6,.95,.86),achse=f.w*(1 if w>0 else -1),extra=SALZ) for u,v,w in ((.04,1.03,.128),(-.05,.92,-.128))];M.trocken=0.;return f.p(0,.98,0)
def raeufe_unterstand(M,B,b=5.,t=3.):                           # offener Unterstand fuer die Kuehe mit Heuraufe
    h=np.array((.92,.74,.60));[M.balken(B.p(u,-.3,w),B.p(u,2.2 if w<-.1 else 2.75,w),.16,.16,tint=h*.9) for u in (.1,b/2,b-.1) for w in (-.1,-t+.1)];S,N_,R=seiten(B,b,t);[M.flaeche(f,Polygon([(0,0),(l,0),(l,h1),(0,h0)]),'planken',(.90,.70,.55),raster=1.4,w=0) for f,l,h0,h1 in ((R,b,2.2,2.2),(S,t,2.7,2.2),(N_,t,2.2,2.7))];[M.flaeche(f,Polygon([(0,0),(l,0),(l,h1),(0,h0)]),'planken',(.62,.50,.42),raster=1.4,w=-.05,rueck=True) for f,l,h0,h1 in ((R,b,2.2,2.2),(S,t,2.7,2.2),(N_,t,2.2,2.7))]
    vv=ein(-B.w*t+UP*-.55);o=B.p(-.35,2.92,.5);l=math.hypot(t,.55)+.85;e=F(o,B.u,vv);e=e if e.w[1]>0 else F(o+B.u*(b+.7),-B.u,vv);M.flaeche(e,Box(0,0,b+.7,l),'schindel',(1,.95,.9),raster=2.);M.kasten(e,0,b+.7,0,l,-.05,0,'planken',(.5,.43,.38),ohne='wW');g=F(o-UP*.05,B.u,vv);M.flaeche(g if g.w[1]<0 else F(o+B.u*(b+.7)-UP*.05,-B.u,vv),Box(0,0,b+.7,l),'planken',(.5,.43,.38),raster=2.);schneeplatte(M,o+UP*.02-B.u*.04+B.w*.06,B.u,vv,b+.78,l+.1,.32,(1,1,1,1),.7,.9);ZAPFEN.append((B.p(-.3,2.88,.52),B.p(b+.3,2.88,.52),.7,1.))
    M.trocken=1.;haufen(M,*B.p(b*.5,.05,-t*.62),1.3,.55,'reisig',STROH,21,flach=1.3);M.trocken=0.
def duengersaecke(M,x,y,z,g):                                   # Palette am Feldrand
    f=rahmen(x,y,z,g);[M.kasten(f,-.62,.62,.10,.13,w-.06,w+.06,'planken',(1.1,.9,.7)) for w in np.arange(-.42,.5,.17)];[M.kasten(f,u-.05,u+.05,0,.10,-.48,.48,'planken',(1.0,.8,.62)) for u in (-.55,0,.55)];a=math.radians(90-g)
    for i,(u,v,w,d) in enumerate(((-.30,.13,-.22,0),(-.30,.13,.24,.05),(.34,.13,-.22,-.06),(.34,.13,.24,.04),(-.28,.37,-.02,.08),(.30,.37,.02,-.05))):an.sack(M,*f.p(u,v,w),a+d+math.pi/2,.78,.46,.26,(1.35,1.33,1.22))
    q=F(f.p(.0,.62,.12),f.u,ein(UP*.9-f.w*.42));an.sack(M,*f.p(0,.60,.08),a+.02,.95,.55,.30,(1.35,1.33,1.22));q=F(f.p(0,.16,.56),f.u,ein(UP*.97-f.w*.24));M.kasten(q,-.40,.40,0,.62,-.10,.06,'putz',(1.35,1.33,1.22),fase=.05);M.kasten(q,-.40,.40,.40,.52,-.10,.064,'putz',(.10,.34,.16),fase=.01);schrift(M,q,'D\u00dcNGER',0,.46,.085,'putz',(1.45,1.4,1.3),w=.064,d=.003,font='LiberationSans-Bold');[schrift(M,q,t,0,.325-i*.075,.050,'putz',(.05,.05,.05),w=.06,d=.003,font='LiberationSans-Bold') for i,t in enumerate(('enth\u00e4lt','Kaliumnitrat'))];return f.p(0,.55,.6)
def eisprobe(M,f):                                              # Tisch fuer "Salz auf Eis": zwei Schalen, Thermometer, Streusalz; f = Mitte vorn am Boden. Die Eisbloecke sind eigene Teile
    tisch(M,f,1.9,.75,.82,(1.05,.86,.68));M.trocken=1.
    for u,t in ((-.52,'OHNE SALZ'),(.38,'MIT SALZ')):M.kasten(f,u-.28,u+.28,.82,.845,-.24,.24,'eisen',(.62,.64,.68),fase=.006,extra=BLANK);[M.kasten(f,*q,'eisen',(.62,.64,.68),extra=BLANK) for q in ((u-.28,u+.28,.845,.88,.225,.24),(u-.28,u+.28,.845,.88,-.24,-.225),(u-.28,u-.265,.845,.88,-.24,.24),(u+.265,u+.28,.845,.88,-.24,.24))];M.kasten(f,u-.27,u+.27,.66,.78,.376,.39,'putz',(1.4,1.38,1.28));schrift(M,f,t,u,.72,.052,'putz',(.05,.05,.05),w=.39,d=.003,font='LiberationSans-Bold')
    M.kasten(f,-.13,.0,.82,1.52,-.30,-.27,'planken',(1.3,1.05,.8),fase=.01);M.kasten(f,-.122,-.008,.84,1.505,-.285,-.262,'putz',(1.35,1.33,1.25),fase=.006);M.rohr([f.p(-.065,.90,-.256),f.p(-.065,1.40,-.256)],.014,'putz',(1.3,1.4,1.45),n=7,extra=LACK);M.rohr([f.p(-.065,.90,-.249),f.p(-.065,1.10,-.249)],.012,'putz',(.08,.20,.85),n=6);an_kugel(M,f.p(-.065,.89,-.25),.026,(.08,.20,.85));[M.kasten(f,-.045,-.012 if i%2 else .0,.95+i*.05,.956+i*.05,-.264,-.258,'putz',(.05,.05,.05)) for i in range(9)];schrift(M,f,'\u22125 \u00b0C',-.065,1.452,.040,'putz',(.05,.05,.05),w=-.262,d=.004,font='LiberationSans-Bold')
    M.dreh(f.p(.82,.82,.05),[(0,0),(.10,0),(.11,.02),(.11,.24),(.105,.24),(.10,.20),(0,.20)],14,'putz',(1.3,1.25,1.1));M.trocken=0.;return [f.p(u,.846,0) for u in (-.52,.38)]
def ortsschild(M,x,y,z,g,text,b=3.2,ton=(.30,.17,.09)):f=rahmen(x,y,z,g);h=BRAUN*1.5;[M.balken(f.p(s*(b/2+.12),-.4,0),f.p(s*(b/2+.12),2.35,0),.16,.16,tint=h) for s in (-1,1)];M.kasten(f,-b/2,b/2,1.55,2.12,-.035,.03,'planken',np.array(ton)*.9,fase=.01);holzschild(M,f.ab(0,0,.03),text,0,1.835,b,.57,.52,ton);M.balken(f.p(-b/2-.35,2.32,0),f.p(b/2+.35,2.32,0),.17,.15,tint=h);leiste(M,f.p(-b/2-.33,2.40,0),f.p(b/2+.33,2.40,0),.21,.14)
def leitprobe(M,f):                                             # Versuch im Siedehaus: links reines Wasser, Lampe dunkel; rechts Salzwasser, Lampe hell. f = Mitte vorn am Boden; liefert (Ort, Lampe)
    tisch(M,f,1.7,.72,.84,(1.0,.80,.62));vo=M.trocken;M.trocken=1.
    for u,t,an_ in ((-.44,'REINES WASSER',0),(.44,'SALZWASSER',1)):
        M.dreh(f.p(u+.16,.84,.02),[(0,.004),(.085,.004),(.092,.02),(.092,.20),(.086,.20),(.086,.165),(0,.165)],16,'putz',(1.15,1.4,1.5),extra=LACK);[M.kasten(f,u+.16+s*.045-.012,u+.16+s*.045+.012,.90,1.10,.015,.024,'eisen',(.75,.72,.68),extra=BLANK) for s in (-1,1)]      # Glas mit zwei Staeben
        M.kasten(f,u-.24,u-.10,.84,.90,-.07,.07,'planken',(.62,.42,.30),fase=.008);M.dreh(f.p(u-.17,.90,0),[(.032,0),(.032,.03),(.024,.045)],10,'kupfer',MESS,extra=BLANK);M.dreh(f.p(u-.17,.94,0),[(.022,0),(.045,.04),(.052,.075),(.040,.115),(0,.135)],12,'putz',(1.55,1.35,.72) if an_ else (.55,.56,.52),extra=LEUCHT if an_ else LACK)
        M.kasten(f,u-.09,u+.05,.84,.93,-.20,-.10,'putz',(.75,.10,.05),fase=.008,extra=LACK);M.rohr([f.p(u+.115,1.10,.02),f.p(u+.02,1.16,.0),f.p(u-.09,.98,.0),f.p(u-.11,.89,.02)],.006,'putz',(.70,.05,.04),n=5);M.rohr([f.p(u+.205,1.10,.02),f.p(u+.21,1.14,-.10),f.p(u+.10,1.0,-.17),f.p(u+.04,.92,-.15)],.006,'putz',(.05,.10,.45),n=5);M.rohr([f.p(u-.08,.92,-.15),f.p(u-.14,.96,-.10),f.p(u-.17,.905,-.03)],.006,'putz',(.05,.05,.06),n=5)
        M.kasten(f,u-.32,u+.32,.67,.79,.336,.35,'putz',(1.4,1.38,1.28));schrift(M,f,t,u,.73,.050,'putz',(.05,.05,.05),w=.35,d=.003,font='LiberationSans-Bold')
    M.trocken=vo;return f.p(0,1.0,.1),f.p(.27,1.02,.05)
def kochstelle(M,q):                                            # Tisch-Aufbau zum Eindampfen: Brenner, Dreibein, Schale; q = Mitte der Tischplatte. Liefert die Mitte der Schale (Wasser und Salz sind eigene Teile)
    vo=M.trocken;M.trocken=1.;M.dreh(q.p(0,0,0),[(0,0),(.055,0),(.055,.02),(.018,.03),(.016,.12),(.020,.125),(.012,.13),(0,.10)],12,'kupfer',MESS,extra=BLANK);[M.rohr([q.p(math.cos(a)*.15,.0,math.sin(a)*.15),q.p(math.cos(a)*.115,.225,math.sin(a)*.115)],.007,'eisen',EIS,n=5) for a in (.5,2.6,4.7)];M.dreh(q.p(0,.22,0),[(.12,0),(.13,0),(.13,.010),(.12,.010),(.12,0)],18,'eisen',EIS)
    M.dreh(q.p(0,.225,0),[(0,0),(.05,.004),(.10,.028),(.145,.075),(.150,.078),(.147,.084),(.095,.036),(.05,.014),(0,.012)],24,'putz',(1.5,1.49,1.45),extra=LACK);M.kasten(q,.30,.52,0,.05,-.13,.09,'putz',(1.1,1.08,1.0),fase=.01,extra=LACK);M.dreh(q.p(.41,.05,-.02),[(0,0),(.02,.0),(.02,.03),(.095,.035),(.095,.045),(0,.045)],16,'eisen',(.75,.75,.76),extra=BLANK);M.kasten(q,.33,.49,.012,.042,.09,.094,'putz',(.05,.09,.07));schrift(M,q,'150,0 g',.41,.027,.022,'putz',(.25,1.5,.55),w=.094,d=.001,font='LiberationSans-Bold')
    [salzglas(M,q.p(-.30-.13*i,0,-.05+.04*i),.045,.12) for i in range(2)];M.trocken=vo;return q.p(0,.252,0)
# ---------- See: Bootshaeuser, Steg, Eisbahn ----------
def bootshaus(M,B,b,t,boden,ton,seed):                          # Holzhaus auf Pfaehlen, Tor zum See
    r=M.rng=np.random.default_rng(seed);h=2.7;S,N_,R=seiten(B,b,t);ton=np.array(ton);T_=Box(b/2-1.7,-.12,b/2+1.7,2.35);M.quad(B.p(-.9,0,1.2),B.p(b+.9,0,1.2),B.p(b+.9,0,-t-.6),B.p(-.9,0,-t-.6),'planken_grau',(1.,.86,.74),teil=1.2);[M.kasten(f,a,b_,-.24,-.01,w0,w1,'planken',(.72,.58,.47),teil=2.) for f,a,b_,w0,w1 in ((B,-.90,b+.90,1.14,1.22),(R,-.90,b+.90,.54,.62),(S,-1.2,t+.6,.84,.92),(N_,-.6,t+1.2,.84,.92))]
    [(M.rohr([v3(p[0],boden(p[0],p[2])-1.2,p[2]),p-UP*.02],.13,'balken',(.80,.66,.55),n=8)) for u in (-.7,b*.33,b*.67,b+.7) for w in (1.0,-t*.33,-t*.68,-t-.4) for p in [B.p(u,0,w)]]
    M.flaeche(B,Box(0,-.1,b,h).difference(T_),'planken',ton,raster=1.2);tu=Box(b*.3-.5,0,b*.3+.5,2.1);M.flaeche(R,Box(0,-.1,b,h).difference(unary_union([tu,Box(b*.68-.45,.95,b*.68+.45,1.95)])),'planken',ton,raster=1.2);[M.flaeche(f,Box(0,-.1,t,h).difference(unary_union([Box(x-.45,.95,x+.45,1.95) for x in (t*.3,t*.7)])),'planken',ton*r.uniform(.92,1.06),raster=1.2) for f in (S,N_)]
    [fenster(M,f,x,.95,.9,1.0,tiefe=.04,spr=(2,2),laden=None) for f,x in ((R,b*.68),(S,t*.3),(S,t*.7),(N_,t*.3),(N_,t*.7))];M.flaeche(R,tu,'lack',ton*.55,raster=1.4,w=-.05);[M.balken(R.p(x,0,.01),R.p(x,2.16,.01),.12,.10,tint=HO*1.2) for x in (b*.3-.56,b*.3+.56)];M.balken(R.p(b*.3-.66,2.17,.02),R.p(b*.3+.66,2.17,.02),.12,.12,tint=HO*1.2);M.dreh(R.p(b*.3+.36,1.05,-.05),[(0,0),(.035,0),(.04,.05),(0,.07)],8,'eisen',(.7,.65,.5),achse=R.w,extra=BLANK)
    for f,w in ((B,b),(S,t),(R,b),(N_,t)):[M.balken(f.p(x,-.1,.01),f.p(x,h,.01),.16,.12,tint=HO*1.2) for x in (.07,w-.07)];M.balken(f.p(0,h-.06,.01),f.p(w,h-.06,.01),.19,.12,tint=HO*1.2)
    [M.flaeche(B.ab(0,0,0),Box(*q),'planken',ton*.62,raster=1.2,w=-.12) for q in ((b/2-1.7,.1,b/2-.02,2.3),(b/2+.02,.1,b/2+1.7,2.3))];M.leibung(B,T_,0,-.12,'balken',HO);[M.balken(B.p(b/2+s*x,.15,-.08),B.p(b/2+s*x,2.28,-.08),.13,.05,hoch=B.w,tint=ton*.9) for s in (-1,1) for x in (.12,1.6)];[M.balken(B.p(b/2+s*.12,v,-.066),B.p(b/2+s*1.6,v,-.066),.13,.05,hoch=B.w,tint=ton*.9) for s in (-1,1) for v in (.28,1.2,2.16)]
    giebelwand(M,B,b,h,2.9,0,'bretter',WE,HO*1.2,1);giebelwand(M,R,b,h,2.9,0,'bretter',WE,HO*1.2,1,fenst=False);satteldach(M,B.p(0,h,0),-B.w,B.u,t,b,2.9,'schindel',(1,.96,.92),ue=.5,og=(.8,.4),holz=HO*1.2,schnee=.36)
    M.dreh(B.p(b/2,2.75,.03),[(.20,-.03),(.33,-.03),(.33,.04),(.20,.04),(.20,-.03)],20,'putz',(1.35,1.3,1.2),achse=B.w,extra=LACK,glatt=False);[M.dreh(B.p(b/2+math.cos(a)*.265,2.75+math.sin(a)*.265,.03),[(0,-.05),(.075,-.05),(.075,.055),(0,.055)],6,'putz',(.85,.07,.04),achse=B.w,extra=LACK) for a in (.78,2.36,3.93,5.5)]
    [M.rohr([B.p(u,-.02,1.0),B.p(u,.55,1.0)],.09,'balken',(.80,.66,.55),n=8) for u in (.1,b-.1)];return B.p(b/2,h+2.9,.4)
def ruderboot(M):                                    # Ursprung Mitte auf der Wasserlinie, laengs x
    n=13;X=np.linspace(-1.9,1.9,n);B_=lambda x:.62*(1-abs(x/2.02)**2.6);K_=lambda x:-.16+.30*abs(x/1.9)**3.2;D_=lambda x:.34+.16*abs(x/1.9)**2;c=(.62,.10,.06)
    A=[[v3(x,K_(x)+(D_(x)-K_(x))*t,s*B_(x)*math.sin(t*math.pi/2)**.62) for t in (0,.2,.45,.72,1.)] for s in (-1,1) for x in X];A=[A[:n],A[n:]];[haut(M,A[i],'putz',(1.2,1.12,1.0),LACK,mitte=v3(0,.6,0)) for i in (0,1)]
    for i in (0,1):I_=[[p*np.array((.975,1,.93))+v3(0,.03,0) for p in r] for r in A[i]];haut(M,I_,'planken',(1.1,.86,.62),mitte=I_[n//2][2]*np.array((0,1,30.)))
    for s in (-1,1):M.rohr([v3(x,D_(x),s*B_(x)) for x in X],.035,'planken',c,n=6,extra=LACK)
    [M.kasten(F((x,.16,0),(1,0,0),UP),-.13,.13,0,.03,-B_(x)*.93,B_(x)*.93,'planken',(1.15,.90,.66)) for x in (-1.05,0,.95)];[M.rohr([v3(-1.1,.42,s*.30),v3(1.35,.40,s*.24)],.02,'planken',(1.3,1.02,.72),n=6) for s in (-1,1)]
def kakaostand(M,x,y,z,g):                                      # heisser Kakao fuer die Eislaeufer
    def waren(M,f):
        M.trocken=1.;M.dreh(f.p(.55,.88,-.35),[(0,0),(.20,0),(.22,.03),(.22,.34),(.20,.36),(.20,.33),(0,.33)],18,'kupfer',(1.0,.62,.40),extra=BLANK);M.dreh(f.p(.55,1.225,-.35),[(0,0),(.195,.0)][::-1],18,'putz',(.22,.10,.05));M.rohr([f.p(.62,1.15,-.35),f.p(.80,1.62,-.28)],.012,'eisen',CH,n=5)
        for i in range(8):p=f.p(1.1+(i%4)*.24,.88,-.16-.24*(i//4));c=((.62,.07,.05),(1.35,1.3,1.2),(.08,.24,.45))[i%3];M.dreh(p,[(0,0),(.05,0),(.058,.02),(.058,.11),(.05,.11),(.05,.095),(0,.095)],12,'putz',c,extra=LACK);M.rohr([p+f.u*.055+UP*.03,p+f.u*.095+UP*.04,p+f.u*.095+UP*.08,p+f.u*.055+UP*.09],.008,'putz',c,n=5,extra=LACK)
        M.trocken=0.
    f=marktstand(M,x,y,z,g,(.10,.30,.45),waren);q=f.ab(1.3,2.98,.10);[M.balken(f.p(u,2.2,.0),f.p(u,3.2,.06),.06,.06) for u in (.12,2.48)];holzschild(M,q,'HEISSER KAKAO',0,0,2.75,.50,.33,(.32,.17,.09));schneeplatte(M,f.p(-.16,2.14,.58),f.u,ein(UP*.52-f.w*2.1),2.6*1.12,2.16,.17,(1,1,1,1),.42,.8);return f.p(.55,1.3,-.35)
def eistafel(M,x,y,z,g):                                        # Schild, Rettungsring und Leiter am Zugang zur Eisbahn
    f=rahmen(x,y,z,g);h=BRAUN*1.5;[M.balken(f.p(s*1.02,-.4,0),f.p(s*1.02,2.25,0),.13,.13,tint=h) for s in (-1,1)];M.trocken=1.;M.kasten(f,-.95,.95,1.25,2.10,-.03,.03,'planken',(.12,.30,.18),fase=.01);[schrift(M,f_,t,0,v,g_,'putz',(1.45,1.42,1.3),w=.03,d=.008,font='LiberationSans-Bold') for f_ in (f,F(f.o,-f.u,UP)) for t,v,g_ in (('EISFL\u00c4CHE',1.90,.175),('FREIGEGEBEN',1.64,.175),('Eisdicke 18 cm',1.39,.11))];M.trocken=0.;leiste(M,f.p(-1.1,2.27,0),f.p(1.1,2.27,0),.18,.12);M.balken(f.p(-1.12,2.20,0),f.p(1.12,2.20,0),.13,.12,tint=h)
    M.dreh(f.p(-1.02,1.0,.13),[(.20,-.04),(.31,-.04),(.33,0),(.31,.04),(.20,.04),(.18,0),(.20,-.04)],22,'putz',(.95,.16,.05),achse=f.w,extra=LACK);leiter(M,f.p(1.45,.02,.25),f.p(1.35,2.6,-.10),.42)
def hockeytor(M,x,y,z,g):f=rahmen(x,y,z,g);r=.03;M.rohr([f.p(-.9,0,0),f.p(-.9,1.1,0),f.p(.9,1.1,0),f.p(.9,0,0)],r,'putz',(.80,.06,.04),n=7,extra=LACK);[M.rohr([f.p(s*.9,1.1,0),f.p(s*.8,.9,-.45),f.p(s*.8,.02,-.75),f.p(s*.9,.02,0)],.018,'putz',(.80,.06,.04),n=5,extra=LACK) for s in (-1,1)];M.rohr([f.p(-.8,.02,-.75),f.p(.8,.02,-.75)],.018,'putz',(.80,.06,.04),n=5,extra=LACK);[M.rohr([f.p(-.86+i*.172,1.08,-.02),f.p(-.80+i*.16,.88,-.45),f.p(-.80+i*.16,.03,-.74)],.004,'putz',(1.3,1.3,1.3),n=3) for i in range(11)];[M.rohr([f.p(-.85,v,w),f.p(.85,v,w)],.004,'putz',(1.3,1.3,1.3),n=3) for v,w in ((.95,-.38),(.72,-.51),(.48,-.60),(.24,-.68))]
def lichtmast(M,x,y,z,h=4.2):M.rohr([(x,y-.4,z),(x,y+h,z)],[.09,.06],'balken',(.95,.78,.64),n=8);M.dreh((x,y-.1,z),[(.5,0),(.42,.18),(.20,.30),(.08,.34)],10,'schnee',(1,1,1));return v3(x,y+h-.1,z)
