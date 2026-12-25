# Wahrzeichen von Glutheim: Feuerwache mit Schlauchturm, Brennlabor, Atom-Werkstatt, Apotheke, Gaspruefstelle, Wasserwerk, Muehle, Stadttor, Bruecke, Staumauer, Mauern, Feuerschale, Brunnen
from haeuser import *
from ausbau import *
EIS=(.30,.31,.34);SCHWARZ=(.13,.125,.13);MESS=FARBE['messing'];KUPF=FARBE['kupfer'];ROTL=(.62,.075,.045)
kreis=lambda x,y,r,n=32,ry=None:Polygon([(x+r*math.cos(t),y+(ry or r)*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
def flamme(x,y,s=1.,k=1.):              # Umriss einer Flamme (Fuss bei y), k = Verkleinerung nach innen
    a=np.array([(0,0),(.20,.02),(.33,.14),(.36,.32),(.28,.52),(.20,.62),(.19,.78),(.24,.95),(.08,.84),(-.02,.68),(-.05,.86),(-.02,1.16),(-.20,.92),(-.31,.66),(-.27,.50),(-.36,.36),(-.34,.16),(-.20,.02)]);p=Polygon([(x+q[0]*s*k,y+(q[1]*k+.10*(1-k))*s) for q in a]);return p.buffer(.03*s).buffer(-.03*s,quad_segs=3)
def flammenzeichen(M,f,x,y,s,w=.02):
    for q,c in ((flamme(x,y,s),(1.35,.20,.03)),(flamme(x,y,s,.68),(1.5,.55,.05)),(flamme(x,y,s,.38),(1.6,1.15,.35))):M.flaeche(f,q,'putz',c,raster=99,w=w,extra=LEUCHT);w+=.006
def schild(M,f,text,u,v,b,h,ton=(.16,.13,.12),gold=MESS,font='LiberationSerif-Bold',gr=.56):  # Schriftbrett mit Messingrahmen
    M.kasten(f,u-b/2,u+b/2,v-h/2,v+h/2,.0,.06,'lack',ton,fase=.014,ohne='w',teil=1.4);p=Box(u-b/2,v-h/2,u+b/2,v+h/2);platte(M,f,p.buffer(-.035,join_style=2).difference(p.buffer(-.065,join_style=2)),.06,.075,'kupfer',gold,extra=BLANK,rueck=False);schrift(M,f,text,u,v,h*gr,'putz',gold,w=.06,d=.028,extra=BLANK,weit=.09,font=font)
def ausleger(M,f,u,v,g_=.95):           # schmiedeeiserner Arm; liefert Rahmen der haengenden Tafel (quer zur Wand), Mitte des Schilds bei (0,0)
    o=f.p(u,v,0);g=F(o,f.w,f.v);M.rohr([g.p(0,.0),g.p(.3,.06),g.p(g_+.25,.05),g.p(g_+.36,-.02),g.p(g_+.30,-.08)],.022,'eisen',EIS,n=6);M.rohr([g.p(0,-.55),g.p(.10,-.25),g.p(.42,.02)],.016,'eisen',EIS,n=5);M.dreh(o,[(.09,0),(.09,.03),(.04,.05)],8,'eisen',EIS,achse=f.w)
    for x in (g_*.55-.02,g_*.55+.40):M.rohr([g.p(x,.05),g.p(x,-.16)],.009,'eisen',EIS,n=4)
    return F(g.p(g_*.55+.19,-.55),g.u,g.v)
def beidseits(M,g,fn):
    fn(g);fn(F(g.o,-g.u,g.v))
def rundschild(M,g,r,ton,fn,ring=MESS):  # runde Tafel, von beiden Seiten lesbar
    platte(M,g,kreis(0,0,r).difference(kreis(0,0,r-.045)),-.035,.035,'eisen',ring,extra=BLANK);platte(M,g,kreis(0,0,r-.045),-.012,.012,'lack',ton);beidseits(M,g,fn)
def tor(M,f,u,v0,b,h,s,ton=ROTL,tiefe=.30,fenster_=True,licht=None,sprosse=WEISS):   # zweifluegeliges Tor mit verglastem Oberteil
    o=bogen(u,v0,b,h,s,14);y0,y1=v0+h*.44,v0+h-s-.06;ton=np.array(ton);gl=[]
    if fenster_:
        gl=[Box(l+.17,y0,r-.17,y1) for l,r in ((u-b/2,u),(u,u+b/2))]+[o.buffer(-.13).intersection(Box(l,y1+.17,r,99)) for l,r in ((u-b/2,u-.09),(u+.09,u+b/2))]
    M.flaeche(f,o.difference(unary_union(gl)) if gl else o,'lack',ton,raster=1.2,w=-tiefe);k=int(M.rng.integers(60,200)) if licht is None else licht
    for g in gl:
        M.flaeche(f,g,'putz',(k/128.,M.rng.random()*2,M.rng.random()*2),raster=9,w=-tiefe-.03,extra=GLAS);M.leibung(f,g if g.geom_type=='Polygon' else g.geoms[0],-tiefe,-tiefe-.03,'lack',ton*.8,teil=9);x0,yy,x1,y2=g.bounds
        for i in (1,2):x=x0+(x1-x0)*i/3;M.kasten(f,x-.022,x+.022,yy,y2,-tiefe-.03,-tiefe+.01,'lack',sprosse,ohne='wvV')
        if y2<=y1+.01:y=(yy+y2)/2;M.kasten(f,x0,x1,y-.022,y+.022,-tiefe-.03,-tiefe+.008,'lack',sprosse,ohne='wuU')
    B=lambda p,q,br=.13,d=.05:M.balken(f.p(*p,-tiefe+.02),f.p(*q,-tiefe+.02),br,d,hoch=f.w,layer='lack',tint=ton*.82,fase=0,ohne='w')
    for l,r in ((u-b/2,u),(u,u+b/2)):
        a,c=l+.10,r-.06 if r==u else r-.10;a=a if l!=u else l+.06;yb=v0+.12;yt=y0-.10
        for y in (yb,yt):B((a,y),(c,y))
        for x in (a+.03,c-.03):B((x,v0+.05),(x,y1+.1),d=.06)
        B((a+.08,yb+.05),(c-.08,yt-.05),.10,.04);B((a+.08,yt-.05),(c-.08,yb+.05),.10,.03)
        for y in (v0+h*.16,v0+h*.52):
            e=l+.02 if l!=u else r-.02;d=.62 if l!=u else -.62;M.kasten(f,min(e,e+d),max(e,e+d),y-.035,y+.035,-tiefe+.04,-tiefe+.06,'eisen',(.35,.35,.38),ohne='w')
    M.kasten(f,u-.035,u+.035,v0,v0+h-.06,-tiefe,-tiefe+.06,'lack',ton*.75,ohne='wvV');M.dreh(f.p(u+.13,v0+1.1,-tiefe+.04),[(.05,0),(.05,.03),(.02,.05)],8,'eisen',(.8,.75,.6),achse=f.w)
def zifferblatt(M,f,u,v,r):
    M.dreh(f.p(u,v,0),[(r*1.12,0),(r*1.12,.08),(r*1.02,.13),(r,.08),(0,.08)],32,'kupfer',MESS,achse=f.w,extra=BLANK);M.flaeche(f,kreis(u,v,r),'putz',(1.45,1.38,1.18),raster=9,w=.085)
    for i in range(12):a=i*math.pi/6;d=np.array((math.sin(a),math.cos(a)));l=.20 if i%3==0 else .12;M.balken(f.p(u+d[0]*r*(.93-l),v+d[1]*r*(.93-l),.09),f.p(u+d[0]*r*.93,v+d[1]*r*.93,.09),r*.055,.012,hoch=f.w,layer='eisen',tint=SCHWARZ,fase=0,ohne='w')
    for a,l,br,w in ((3.93,.55,.09,.105),(.62,.82,.06,.119)):d=np.array((math.sin(a),math.cos(a)));M.balken(f.p(u-d[0]*r*.12,v-d[1]*r*.12,w),f.p(u+d[0]*r*l,v+d[1]*r*l,w),r*br,.012,hoch=f.w,layer='eisen',tint=SCHWARZ,fase=0,ohne='w')
# ---------- Feuerwache (Front nach Sueden) ----------
def feuerwache(M,B,b=22.,t=12.5):
    M.off=(1.,2.);S,N_,R=seiten(B,b,t);eg,og,gi=5.1,3.0,5.4;holz=HOLZ*.92;tore=(8.,13.,18.);oe=[dict(u=u,v=.03,b=3.7,h=4.05,s=.85) for u in tore]+[dict(u=3.6,v=.16,b=1.3,h=2.6,s=.3),dict(u=1.5,v=1.15,b=1.1,h=1.75,s=.25),dict(u=5.15,v=1.15,b=.9,h=1.75,s=.2)]
    mauer_wand(M,B,b,-.6,eg,oe);[tor(M,B,u,.03,3.7,4.05,.85) for u in tore];tuer(M,B,3.6,.16,1.3,2.6,.3,layer='lack',tint=ROT,zwei=False)
    for o in oe[4:]:fenster(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,3))
    for u in (10.5,15.5):M.kasten(B,u-.42,u+.42,-.6,4.2,-.05,.20,'basalt',(.86,.86,.88),fase=.03,ohne='wv',teil=1.2);M.kasten(B,u-.5,u+.5,4.2,4.42,-.05,.28,'quader',TUFF,fase=.03,ohne='w')
    for f,w in ((N_,t),(S,t),(R,b)):
        q=[dict(u=w*(i+.5)/round(w/3),v=1.3,b=1.1,h=1.75,s=.25) for i in range(round(w/3))] if f is not S else [];mauer_wand(M,f,w,-.6,eg,q,raster=1.4)
        for o in q:fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,3))
    for f,w in ((B,b),(N_,t),(R,b)):ecken(M,f,w,.5,eg-.1,rechts=0 if f is B else 1,fein=f is B);f is B or M.kasten(f,-.03,w+.03,-.7,.45,-.05,.09,'basalt',(.72,.72,.74),fase=.02,ohne='wv',teil=1.5)
    for a,c in ((0,.9),(2.05,2.94),(4.26,6.),):M.kasten(B,a,c,-.7,.45,-.05,.09,'basalt',(.72,.72,.74),fase=.02,ohne='wv',teil=1.5)
    k=.34;C=B.ab(0,0,k);T=t+k;S,N_,R=seiten(C,b,T);tr=eg+og
    for i in range(24):x=.1+(b-.2)*i/23;M.balken(C.p(x,eg-.09,-k-.2),C.p(x,eg-.09,.08),.16,.20,tint=holz)
    M.quad(C.p(0,eg-.005,-k-.1),C.p(b,eg-.005,-k-.1),C.p(b,eg-.005,0),C.p(0,eg-.005,0),'planken',(.5,.43,.38))
    fachwand(M,C,b,eg,tr,CREME,holz,n=18,laden=None);fachwand(M,N_,T,eg,tr,CREME,holz,fein=False,kreuz=False);fachwand(M,R,b,eg,tr,CREME,holz,fein=False,kreuz=False);M.flaeche(S,Box(0,eg,T,tr),'putz',CREME,raster=2.)
    giebelwand(M,N_,T,tr,gi,.32,'fach',CREME,holz);giebelwand(M,S,T,tr,gi,.32,'fach',CREME,holz,0,False);fl=satteldach(M,C.p(0,tr,0),C.u,-C.w,b,T,gi,'schiefer',(1.,.98,.98),og=(.5,.15),walm=(.32,.32),holz=holz)
    f=fl[0];sl=math.hypot(T/2,gi);[gaube(M,f,x,sl*.22,b=1.5,h=1.3,gh=.7,layer='schiefer',farbe=CREME,holz=holz) for x in (4.2,8.6,17.4,20.6)]
    # Zwerchhaus ueber dem mittleren Tor: Notruf 112
    fe=[(1.,.55,.95,1.25),(2.5,.55,1.0,1.25),(4.,.55,.95,1.25)];zwerchhaus(M,f,13.,5.,2.15,2.5,'schiefer',(1,.98,.98),CREME,holz,fe);g=F(C.p(13.,tr+2.15+.98,.03),C.u,UP);platte(M,g,kreis(0,0,.66),0,.07,'lack',ROTL,rueck=False);platte(M,g,kreis(0,0,.70).difference(kreis(0,0,.62)),.0,.10,'kupfer',MESS,extra=BLANK,rueck=False);schrift(M,g,'112',0,0,.44,'putz',(1.5,1.45,1.3),w=.07,d=.03,font='LiberationSans-Bold',weit=.05)
    schild(M,C,'FEUERWACHE',13.,eg+.47,6.4,.76,(.42,.05,.035),(1.45,1.32,1.0),gr=.56)
    schornstein(M,fl[1].p(fl[1].sg*4.,sl*.72,-.1),2.4);schornstein(M,fl[1].p(fl[1].sg*17.,sl*.72,-.1),2.4)
    return C
def zwerchhaus(M,f,s,b,h,gh,layer,ton,farbe,holz,fen,og=.42,ue=.40,w=.02):   # grosser Giebel auf der Traufe
    hz=math.hypot(f.v[0],f.v[2]);ta=f.v[1]/hz;q=F(f.p(f.sg*s-b/2,0,0)+0*UP,f.u,UP);q.o=q.o-f.w*.12+q.w*w;lo=[bogen(*a) for a in fen];p=Polygon([(0,-.1),(b,-.1),(b,h),(b/2,h+gh),(0,h)]);M.flaeche(q,p.difference(unary_union(lo)),'putz',farbe,raster=1.,off=M.off);[fenster(M,q,*a,tiefe=.03,spr=(2,3),bank=None) for a in fen]
    B=lambda x0,y0,x1,y1,s_=.15,d=.13:M.balken(q.p(x0,y0,0),q.p(x1,y1,0),s_,d,hoch=q.w,tint=holz,ohne='w');B(-.005,.06,b+.005,.06,.18,.16);B(-.005,h-.06,b+.005,h-.06,.18,.16);[B(x,0,x,h,.16,.145) for x in (.07,b-.07)]
    for a in fen:[B(a[0]+r*(a[2]/2+.07),.1,a[0]+r*(a[2]/2+.07),h-.1,.12) for r in (-1,1)];B(a[0]-a[2]/2,a[1]-.06,a[0]+a[2]/2,a[1]-.06,.10,.115);B(a[0]-a[2]/2,a[1]+a[3]+.06,a[0]+a[2]/2,a[1]+a[3]+.06,.10,.115)
    for r in (-1,1):B(b/2+r*b*.40,h+.05,b/2+r*b*.17,h+gh*.60,.13);B(b/2+r*b*.19,h,b/2+r*b*.19,h+gh*.60,.13,.115)
    for x,r in ((0,0),(b,1)):P=[q.p(x,-.1,0),q.p(x,h,0),q.p(x,h,-h/ta)];P=P if r==0 else P[::-1];n=ein(np.cross(P[1]-P[0],P[2]-P[0]));M.add(P,n,[(0,0),(0,-h),(h/ta,-h)] if r==0 else [(h/ta,-h),(0,-h),(0,0)],[0,1,2],'putz',farbe)
    sl=math.hypot(b/2,gh);d2=(h+gh)/ta
    for r in (-1,1):
        vv=ein(UP*gh-q.u*r*b/2);e=q.p(b/2+r*b/2,h,og);hu=h-ue*gh/sl;pt=[(0,-ue),(og+hu/ta,-ue),(og+d2,sl),(0,sl)];g=flaechig(M,e,-q.w,vv,pt,layer,ton,raster=1.,w=.10);M.flaeche(g,Polygon([(g.sg*x,y) for x,y in pt]),'planken',(.5,.43,.38),raster=2.2,w=-.10,rueck=True);x=(0,.045) if g.sg>0 else (-.045,0);M.kasten(g,x[0]-.02,x[1],-ue,sl,-.2,.035,'balken',holz*1.05)
    M.rohr([q.p(b/2,h+gh+.12,og-d*(og+d2)/12) for d in range(13)],[.115+.012*(i%2) for i in range(13)],layer,ton,n=7);return q
def schlauchturm(M,x0,x1,z1,y,h1=12.4):       # Turm zum Trocknen der Schlaeuche
    b=x1-x0;B=F((x0,y,z1),(1,0,0),UP);M.off=(3.,1.);S,N_,R=seiten(B,b,b);holz=HOLZ*.92
    for i,f in enumerate((B,S,N_,R)):
        fe=[dict(u=b/2,v=v,b=.8,h=1.7,s=.4) for v in ((5.2,9.0) if i else (4.6,9.0))]
        if i==0:fe.append(dict(u=b/2,v=.16,b=1.4,h=2.7,s=.5))
        mauer_wand(M,f,b,-.8,h1,fe,raster=1.25)
        for o in fe[:2]:fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,4))
        if i==0:tuer(M,f,b/2,.16,1.4,2.7,.5,layer='lack',tint=ROT,zwei=False)
        e=.012*(0<i<3);ecken(M,f,b,.7,h1-.2,fein=False);M.kasten(f,-.10,b+.10,-.8,.65-e,-.05,.14,'basalt',(.72,.72,.74),fase=.03,ohne='wv',teil=1.4)
        for v,w in ((h1-.18,.16-e),(3.9,.09-e)):M.kasten(f,-w,b+w,v+e,v+.18-e,-.05,w,'quader',TUFF,fase=.02,ohne='w',teil=2.)
    k=.42;C=F(B.p(-k,h1,k),B.u,UP);b2=b+2*k;v1=3.0;v2=v1+2.7;sd=(C,*seiten(C,b2,b2))
    for nr,f in enumerate(sd):
        uk=-.005-.006*(0<nr<3)
        for i in range(8):x=.1+(b2-.2)*i/7;M.balken(f.p(x,-.10,-k-.1),f.p(x,-.10,.07),.15,.19,tint=holz);M.balken(f.p(x,-.75,-k+.02),f.p(x,-.18,-.05),.12,.12,tint=holz)
        M.quad(f.p(0,uk,-k-.1),f.p(b2,uk,-k-.1),f.p(b2,uk,0),f.p(0,uk,0),'planken',(.5,.43,.38));fachwand(M,f,b2,0,v1,CREME,holz,fe=[],n=5,fein=False)
        for i in range(4):x=.10+(b2-.20)*i/3;M.balken(f.p(x,v1,-.09),f.p(x,v2,-.09),.20,.20,tint=holz) if i<3 else M.rng.random(3)      # den Eckpfosten rechts baut die naechste Seite
        for i in range(3):
            a,c=.10+(b2-.20)*i/3,.10+(b2-.20)*(i+1)/3;M.balken(f.p(a,v2-.75,-.09),f.p(a+.55,v2-.1,-.09),.11,.12,tint=holz);M.balken(f.p(c,v2-.75,-.09),f.p(c-.55,v2-.1,-.09),.11,.12,tint=holz)
            for j in range(8):x=a+.12+(c-a-.24)*(j+.5)/8;M.kasten(f,x-.03,x+.03,v1+.12,v1+.95,-.11,-.07,'balken',holz*1.2,ohne='vV')
        M.balken(f.p(.02,v1+1.0,-.09),f.p(b2-.02,v1+1.0,-.09),.13,.10,tint=holz*1.1);M.balken(f.p(-.03,v2-.08+uk,-.09),f.p(b2+.03,v2-.08+uk,-.09),.22,.20,tint=holz)
    zifferblatt(M,F(C.p(b2/2,1.52,.09),C.u,UP),0,0,.98);f=sd[2];zifferblatt(M,F(f.p(b2/2,1.52,.09),f.u,UP),0,0,.98)
    M.quad(C.p(0,v1+.02,0),C.p(b2,v1+.02,0),C.p(b2,v1+.02,-b2),C.p(0,v1+.02,-b2),'planken',(.8,.7,.6),teil=2);M.quad(C.p(0,v2-.02,-b2),C.p(b2,v2-.02,-b2),C.p(b2,v2-.02,0),C.p(0,v2-.02,0),'planken',(.5,.43,.38),teil=2)
    c=C.p(b2/2,v2,-b2/2);e=b2/2+.55;q2=math.sqrt(2);hr=7.4;M.dreh(c,[(e*q2,-.12),(e*q2*.80,.85),(e*q2*.42,3.4),(.10,hr)],4,'schiefer',(1.,.98,.98),glatt=False,umf=4*b2*1.15,von=math.pi/4,bis=2*math.pi+math.pi/4)
    M.quad(*[c+v3(sx*e,-.13,sz*e) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))],'planken',(.5,.43,.38));[M.kasten(F(c+v3(0,-.13,0),a,UP),-e-.03,e-.03,-.10,.03,e-.03,e+.03,'balken',holz,quer=True) for a in ((1,0,0),(0,0,1),(-1,0,0),(0,0,-1))]
    M.dreh(c+v3(0,hr-.1,0),[(.13,0),(.13,.2),(.30,.34),(.30,.55),(.13,.68),(.04,.8),(.035,2.0),(0,2.0)],12,'kupfer',MESS,extra=BLANK);g=F(c+v3(0,hr+1.55,0),(.8,0,.6),UP);platte(M,g,flamme(.42,-.28,.62),-.014,.014,'kupfer',MESS,extra=BLANK);M.rohr([g.p(-.6,0),g.p(.75,0)],.018,'kupfer',MESS,n=6,extra=BLANK)
    # Glocke und haengende Schlaeuche
    o=C.p(b2/2,v2-.35,-b2/2);M.dreh(o+v3(0,-1.25,0),[(.62,0),(.60,.06),(.46,.30),(.40,.72),(.30,.92),(.0,1.02)],20,'kupfer',(.70,.52,.26),extra=BLANK);M.balken(C.p(0,v2-.3,-b2/2),C.p(b2,v2-.3,-b2/2),.2,.22,tint=holz)
    SCH=[]
    for i,(u,l,tn) in enumerate(((.62,9.4,(1.10,1.02,.82)),(1.02,8.6,(1.02,.20,.12)),(1.46,9.9,(1.12,1.04,.86)),(4.98,9.1,(1.06,.98,.80)),(5.42,9.7,(1.02,.20,.12)))):
        w=k*0+.16;p0=C.p(u,v2-.5,w);M.rohr([C.p(u,v2-.45,-.3),p0+v3(0,.10,-.06),p0]+[C.p(u+.03*math.sin(d*1.7+i),v2-.5-l*d/9,w+.02*math.cos(d*2+i)) for d in range(1,10)],.055,'putz',tn,n=7);M.dreh(C.p(u+.03*math.sin(9*1.7+i),v2-.5-l-.20,w+.02*math.cos(18+i)),[(.0,0),(.075,0),(.085,.05),(.07,.10),(.075,.2),(.05,.22)],10,'kupfer',MESS,extra=BLANK)
    return [round(float(v),3) for v in c+v3(0,hr+2.0,0)],[round(float(v),3) for v in o]
# ---------- Backsteinhalle: Brennlabor (Front nach Westen) ----------
def zahnfries(M,f,p,q,n,s=1,layer='ziegel',ton=(.92,.88,.86)):   # kleine Konsolen entlang einer Linie
    for i in range(n):a=np.array(p)*(1-(i+.5)/n)+np.array(q)*(i+.5)/n;M.kasten(f,a[0]-.09,a[0]+.09,a[1]-.26,a[1],0,.11,layer,ton,ohne='w')
def halle(M,B,b,t,tr,gi,front,seite_=(1,1,1),ton=(1.,.95,.93),dachart='schiefer',dachton=(1,1,1),rund=None,laterne_=None,n=5,fb=1.5,fh=4.0,fv=1.7,attika=.42,licht=None):
    M.off=(2.,3.);S,N_,R=seiten(B,b,t);g=Polygon([(0,-.6),(b,-.6),(b,tr),(b/2,tr+gi),(0,tr)]);at=Polygon([(0,-.6),(b,-.6),(b,tr+attika),(b/2,tr+gi+attika*1.45),(0,tr+attika)]);mauer_wand(M,B,b,at,0,front+([rund] if rund else []),'ziegel',ton,raster=1.05)
    for o in front:
        if o.get('art')=='tor':tor(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],o.get('ton',(.10,.22,.22)),sprosse=(.5,.55,.55))
        else:fenster(M,B,o['u'],o['v'],o['b'],o['h'],o.get('s'),spr=o.get('spr',(3,6)),farbe=(.30,.33,.33),rahm=.05,licht=licht)
    lb,mx=max(.55,b*.05),[(front[i]['u']+front[i]['b']/2+front[i+1]['u']-front[i+1]['b']/2)/2 for i in range(len(front)-1)] if len(front)>1 else []
    for u0,u1 in [(0,lb*1.5),(b-lb*1.5,b)]+[(x-lb/2,x+lb/2) for x in mx]:
        ho=tr+attika*.6 if u0==0 or u1==b else tr+gi*(1-abs((u0+u1)/2-b/2)/(b/2))*.86;M.kasten(B,u0,u1,-.6,ho,0,.13,'ziegel',np.array(ton)*.97,ohne='wv',teil=1.3);M.kasten(B,u0-.05,u1+.05,ho,ho+.14,-.02,.20,'quader',TUFF,fase=.02,ohne='w')
    for r in (-1,1):
        p,q=(b/2+r*b/2,tr+attika),(b/2,tr+gi+attika*1.45);zahnfries(M,B,(p[0]-r*.4,p[1]-.05),(q[0]+r*.2,q[1]-.32),round(math.hypot(q[0]-p[0],q[1]-p[1])/.42),ton=np.array(ton)*.92);d=ein(B.u*(q[0]-p[0])+B.v*(q[1]-p[1]));L=math.hypot(q[0]-p[0],q[1]-p[1]);h=F(B.p(*p,-.45),d if r>0 else d,B.w);M.balken(B.p(*p,-.16)-d*.12,B.p(*q,-.16)+d*.1,.62-.02*(r>0),.13,hoch=np.cross(d,B.w)*r*-1,layer='quader',tint=TUFF,fase=.02)
    M.leibung(B,Polygon([(0,tr),(b,tr),(b,tr+attika),(b/2,tr+gi+attika*1.45),(0,tr+attika)]),-.40,0,'ziegel',ton,aussen=True,offen=[lambda m,d:m[1]<tr+.01],teil=2.);M.flaeche(B,at.intersection(Box(-1,tr-1,b+1,99)),'ziegel',np.array(ton)*.9,raster=2,w=-.40,rueck=True)
    for i,(f,w) in enumerate(((N_,t),(S,t),(R,b))):
        an=seite_[i];m=n if w==t else 3;q=[dict(u=w*(j+.5)/m,v=fv,b=fb,h=fh,s=fb*.5) for j in range(m)] if an else [];W=Polygon([(0,-.6),(b,-.6),(b,tr),(b/2,tr+gi),(0,tr)]) if f is R else None
        mauer_wand(M,f,w,W if W is not None else -.6,tr,q,'ziegel',ton,raster=1.25 if an else 2.4)
        for o in q:fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(3,5),farbe=(.30,.33,.33),rahm=.05,licht=licht)
        if an:
            for j in range(m+1):x=min(max(w*j/m,.3),w-.3);M.kasten(f,x-.3,x+.3,-.6,tr-.5,0,.14,'ziegel',np.array(ton)*.97,ohne='wv',teil=1.5);M.kasten(f,x-.34,x+.34,tr-.5,tr-.36-.012*(i<2),0,.2,'quader',TUFF,ohne='w')
            M.kasten(f,0,w,tr-.30,tr-.05,0,.14,'quader',TUFF,ohne='w',teil=2.5) if f is not R else None
        M.kasten(f,-.05,w+.05,-.7,.9-.012*(i<2),-.05,.17,'basalt',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5) if an else None
    x=0
    for o in sorted(front,key=lambda o:o['u']):
        if o['v']<.9:M.kasten(B,x-.05 if x==0 else x,o['u']-o['b']/2-.16,-.7,.9,-.05,.17,'basalt',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5);x=o['u']+o['b']/2+.16
    M.kasten(B,x-(.05 if x==0 else 0),b+.05,-.7,.9,-.05,.17,'basalt',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5)
    fl=satteldach(M,B.p(0,tr,-.42),-B.w,B.u,t-.42,b,gi,dachart,dachton,ue=.42,og=(0,.3),sparren=(seite_[0],seite_[1]),dick=.10)
    if laterne_:                              # verglaster Aufsatz auf dem First
        a,c,w,h=laterne_;y=tr+gi-w*gi/b+.05
        for s in (-1,1):
            f=F(B.p(b/2+s*w/2,y,-a if s>0 else -c),-B.w if s>0 else B.w,UP);k=c-a;m=round(k/1.0);M.flaeche(f,Box(0,-.25,k,.12).union(Box(0,h-.12,k,h)),'planken',(.55,.48,.42),raster=1.5)
            for j in range(m):M.flaeche(f,Box(k*j/m+.05,.12,k*(j+1)/m-.05,h-.12),'putz',(.9,M.rng.random()*2,M.rng.random()*2),raster=9,w=-.03,extra=GLAS);M.kasten(f,k*j/m-.05,k*j/m+.05,0,h,-.03,.04,'balken',HOLZ,ohne='wvV')
            M.kasten(f,k-.05,k+.05,0,h,-.03,.04,'balken',HOLZ,ohne='wvV')
        for z,r in ((-a,1),(-c,-1)):f=F(B.p(b/2-r*w/2,y,z),B.u*r,UP);M.flaeche(f,Polygon([(0,-1.2),(w,-1.2),(w,h),(w/2,h+w*.32),(0,h)]),'planken',(.62,.54,.47),raster=1.4)
        satteldach(M,B.p(b/2-w/2,y+h,-a),-B.w,B.u,c-a,w,w*.32,dachart,dachton,ue=.28,og=(.25,.25),sparren=(0,0),dick=.06)
    return dict(tr=tr,first=tr+gi,fl=fl,S=S,N=N_)
def rundschlot(M,c,h,r=1.05,r1=.72,ton=(1.,.92,.90)):        # hoher runder Schornstein
    c=np.asarray(c,float);f=F(c+v3(-r*1.25,0,-r*1.25)+v3(0,0,2*r*1.25),(1,0,0),UP);M.kasten(F(c,(1,0,0),UP),-r*1.25,r*1.25,-1,4.2,-r*1.25,r*1.25,'ziegel',ton,teil=1.3);M.kasten(F(c,(1,0,0),UP),-r*1.36,r*1.36,4.2,4.42,-r*1.36,r*1.36,'quader',TUFF,fase=.04);M.dreh(c,[(r*1.12,4.4),(r,5.2)]+[(r+(r1-r)*k,5.2+(h-6.4)*k) for k in (.25,.5,.75,1.)]+[(r1*1.18,h-.9),(r1*1.24,h-.45),(r1*1.12,h-.4),(r1*1.12,h),(r1*.72,h),(r1*.7,h-1.5)],20,'ziegel',ton,umf=6.)
    for k in (.12,.32,.52,.72,.9):R=r+(r1-r)*k;M.dreh(c,[(R+.012,5.2+(h-6.4)*k-.07),(R+.03,5.2+(h-6.4)*k-.05),(R+.03,5.2+(h-6.4)*k+.05),(R+.012,5.2+(h-6.4)*k+.07)],20,'eisen',(.45,.42,.42))
    for i in range(int((h-5)/.45)):y=4.9+i*.45;R=r+(r1-r)*min(1,(y-5.2)/(h-6.4)) if y>5.2 else r*1.05;M.rohr([c+v3(-.16,y,R-.02),c+v3(-.16,y,R+.14),c+v3(.16,y,R+.14),c+v3(.16,y,R-.02)],.012,'eisen',(.5,.45,.42),n=4)
    SCHLOTE.append([round(float(v),2) for v in (*(c+v3(0,h+.2,0)),1.5)])
def brennlabor(M,B,b=13.,t=16.,licht=None):
    K=halle(M,B,b,t,7.2,4.7,[dict(u=2.75,v=1.35,b=1.75,h=4.3,s=.87),dict(u=6.5,v=.03,b=2.9,h=3.9,s=1.45,art='tor',ton=(.075,.20,.20)),dict(u=10.25,v=1.35,b=1.75,h=4.3,s=.87)],(1,1,1),rund=None,laterne_=(3.,12.4,2.3,1.0),licht=licht)
    f=B;c=(b/2,8.75);M.dreh(f.p(*c,0),[(1.18,0),(1.18,.16),(1.0,.18),(.98,.05)],32,'quader',TUFF,achse=f.w);M.flaeche(f,kreis(*c,.99),'lack',(.10,.12,.13),raster=9,w=.03);flammenzeichen(M,f,c[0],c[1]-.72,1.25,.04);schild(M,f.ab(0,0,.13),'BRENNLABOR',b/2,5.35,4.3,.70,(.075,.17,.17),gr=.50)
    for u in (4.95,8.05):M.dreh(f.p(u,1.35,.42),[(.0,0),(.05,.0),(.09,.45),(.20,.55),(.20,.62),(.0,.60)],10,'eisen',EIS);M.rohr([f.p(u,1.5,.13),f.p(u,1.42,.32),f.p(u,1.40,.42)],.025,'eisen',EIS,n=6)
    rundschlot(M,B.p(b-2.2,0,-t+2.4),21.5);return K
def atomzeichen(M,f,u,v,r):                   # drei Bahnen, Kern und Elektronen
    c=f.p(u,v,.0);platte(M,f,kreis(u,v,r*1.06),.0,.09,'lack',(.055,.13,.16),rueck=False,raster=1.2);platte(M,f,kreis(u,v,r*1.10,48).difference(kreis(u,v,r*1.0,48)),.0,.16,'kupfer',KUPF,extra=BLANK,rueck=False)
    for k in range(3):
        a=math.radians(90+60*k);d=f.u*math.cos(a)+f.v*math.sin(a);q=-f.u*math.sin(a)+f.v*math.cos(a);P=[c+f.w*(.20+.05*k)+d*math.cos(t)*r*.92+q*math.sin(t)*r*.34 for t in np.linspace(0,2*math.pi,37)];M.rohr(P,.038*r/1.6,'kupfer',MESS,n=7,extra=BLANK)
        e=P[int(5+k*13)%36];M.dreh(e-f.w*.0-UP*.12*r/1.6,[(.12*r/1.6*math.sin(t),.12*r/1.6*(1-math.cos(t))) for t in np.linspace(0,math.pi,8)],12,'putz',(.30,1.0,1.5),extra=LEUCHT)
    for i,(x,y,z) in enumerate(((0,.13,.0),(.13,-.02,.02),(-.12,.02,.02),(.02,-.13,.02),(0,0,.15),(.10,.10,.10),(-.09,-.09,.10))):s=.115*r/1.6;M.dreh(c+(f.u*x+f.v*y)*r/1.6+f.w*(.20+z)-UP*s,[(s*math.sin(t),s*(1-math.cos(t))) for t in np.linspace(0,math.pi,8)],12,'putz',((1.45,.28,.10),(1.5,1.1,.4))[i%2],extra=LEUCHT)
def atomwerk(M,B,b=12.4,t=14.):
    K=halle(M,B,b,t,6.3,6.0,[dict(u=2.35,v=1.25,b=2.5,h=2.9,s=.5,spr=(5,5)),dict(u=6.2,v=.03,b=2.7,h=3.5,s=.75,art='tor',ton=(.30,.19,.10)),dict(u=10.05,v=1.25,b=2.5,h=2.9,s=.5,spr=(5,5))],(0,1,1),(.86,.80,.80),'pfannen',(1.,.95,.92),n=4,fb=1.9,fh=3.0,fv=1.6)
    atomzeichen(M,B,b/2,8.15,1.62);schild(M,B.ab(0,0,.13),'ATOM-WERKSTATT',b/2,5.05,5.1,.60,(.055,.13,.16),gr=.50);schornstein(M,K['fl'][1].p(K['fl'][1].sg*5.,4.6,-.1),2.3,b=.8,t=.8);return K
# ---------- Apotheke (Front nach Osten) ----------
def erker(M,f,u,v0,b,h,tief,farbe,holz,layer='pfannen',ton=(1,1,1)):  # Kastenerker auf Konsolen
    q=f.ab(u-b/2,v0,tief);S,N_,_=seiten(q,b,tief);n=3;fachwand(M,q,b,0,h,farbe,holz,fe=[0,1,2],n=3,spr=(2,3));[fachwand(M,g,tief,0,h,farbe,holz,fe=[],n=1) for g in (S,N_)];M.quad(q.p(0,-.008,-tief),q.p(b,-.008,-tief),q.p(b,-.008,0),q.p(0,-.008,0),'planken',(.5,.43,.38))
    for x in (.12,b/2,b-.12):M.balken(q.p(x,-.85,-tief+.02),q.p(x,-.1,-.12),.14,.14,tint=holz)
    M.balken(q.p(0,-.08,0),q.p(b,-.08,0),.16,.16,tint=holz);o=[q.p(-.25,h-.03,.25),q.p(b+.25,h-.03,.25),q.p(b+.25,h-.03,-tief),q.p(-.25,h-.03,-tief)];t0,t1=q.p(.45,h+.85,-tief),q.p(b-.45,h+.85,-tief)
    for P in ((o[0],o[1],t1,t0),(o[1],o[2],t1),(o[3],o[0],t0)):
        P=[np.asarray(p) for p in P];u_=ein(P[1]-P[0]);n_=ein(np.cross(P[1]-P[0],P[2]-P[0]));g=F(P[0],u_,np.cross(n_,u_));M.flaeche(g,Polygon([((p-P[0])@g.u,(p-P[0])@g.v) for p in P]),layer,ton,raster=.7)
    M.quad(o[3],o[2],o[1],o[0],'planken',(.5,.43,.38))
def flasche(M,p,r,h,c):M.dreh(p,[(0,0),(r,.0),(r*1.04,h*.08),(r,h*.58),(r*.36,h*.76),(r*.34,h*.92),(r*.48,h*.94),(r*.48,h),(0,h)],12,'putz',c,extra=LACK)
def apotheke(M,B,K,b=10.):
    g=ausleger(M,B,b*.5+1.75,3.05,1.0)
    def moerser(q):
        M.flaeche(q,Polygon([(-.17,-.20),(.17,-.20),(.13,-.12),(.10,-.09),(.22,.10),(.23,.15),(-.23,.15),(-.22,.10),(-.10,-.09),(-.13,-.12)]),'putz',(1.5,1.28,.72),raster=9,w=.016);M.flaeche(q,LineString([(.02,.05),(.20,.31)]).buffer(.028),'putz',(1.5,1.28,.72),raster=9,w=.018)
    rundschild(M,g,.42,(.05,.22,.13),moerser);r=M.rng
    for u in (b*.17,b*.83):
        for i in range(6):flasche(M,B.p(u-.75+i*.30,.925,-.09),r.uniform(.055,.075),r.uniform(.22,.40),((.05,.18,.75),(.75,.30,.03),(.04,.42,.16),(1.1,.95,.6),(.55,.05,.25),(.05,.40,.50))[(i+int(u))%6])
# ---------- Mauern, Treppen, Gelaender ----------
def stuetzmauer(M,a,b,y0,y1,layer='saeulen',ton=(1,1,1),kopf=True,neig=.05,dick=.5):   # a,b = (x,z) von links nach rechts gesehen (von der Talseite), y0/y1 = Fuss und Krone (Zahl oder zwei Werte)
    A,C=v3(a[0],0,a[1]),v3(b[0],0,b[1]);L=np.linalg.norm(C-A);f=F(A,C-A,UP);n=max(1,round(L/1.2));zw=lambda q:q if hasattr(q,'__len__') else (q,q);u0,u1=zw(y0);o0,o1=zw(y1);q=M.rng.random(2)*4;Y0=lambda s:u0+(u1-u0)*s;Y1=lambda s:o0+(o1-o0)*s
    m=max(1,round((max(o0,o1)-min(u0,u1))/1.1));P=[];U=[];I=[]
    for j in range(m+1):
        for i in range(n+1):s=i/n;y=Y0(s)-.5+(Y1(s)-Y0(s)+.5)*j/m;P.append(f.p(L*s,y,(Y1(s)-y)*neig));U.append((q[0]+L*s,q[1]-y))
    for j in range(m):
        for i in range(n):k=j*(n+1)+i;I+=[k,k+1,k+n+2,k,k+n+2,k+n+1]
    M.add(P,ein(f.w+UP*neig),U,I,layer,ton)
    if kopf:
        x=0
        while x<L-.05:
            l=min(L-x,M.rng.uniform(1.0,1.6));l=L-x if L-x-l<.5 else l;t=TUFF*M.rng.uniform(.84,1.04)
            if o0==o1:M.kasten(f,x+.006,x+l-.006,o0-.12,o0+.06+M.rng.uniform(-.006,.008),-dick,.10,'quader',t,fase=.022,teil=.9)
            else:M.balken(f.p(x+.006,Y1(x/L)-.03,(.10-dick)/2),f.p(x+l-.006,Y1((x+l)/L)-.03,(.10-dick)/2),dick+.10,.18,layer='quader',tint=t,fase=.022)
            x+=l
def balustrade(M,a,b,y,h=.95,pf=2.4,eisen=True):        # Pfeiler aus Tuff mit eisernem Gelaender
    A,C=v3(a[0],y,a[1]),v3(b[0],y,b[1]);L=np.linalg.norm(C-A);f=F(A,C-A,UP);n=max(1,round(L/pf))
    for i in range(n+1):
        u=L*i/n
        if M.neu(f.p(u,0),.3):M.kasten(f,u-.19,u+.19,0,h+.05,-.19,.19,'basalt',(.95,.95,.97),fase=.02,ohne='v',teil=.7);M.kasten(f,u-.25,u+.25,h+.05,h+.19,-.25,.25,'quader',TUFF,fase=.03)
        if i<n:
            u1=L*(i+1)/n;k=round((u1-u-.4)/.17)
            for v,r in ((.12,.018),(h-.02,.028)):M.rohr([f.p(u+.17,v,0),f.p(u1-.17,v,0)],r,'eisen',EIS,n=6)
            for j in range(k):x=u+.25+(u1-u-.5)*(j+.5)/k;M.rohr([f.p(x,.12,0),f.p(x,h-.02,0)],.0105,'eisen',EIS,n=4)
def treppenlauf(M,T_,y0,y1):                 # breite Freitreppe vom Markt zur Feuerwache (steigt nach Norden)
    x0,x1,z0,z1,n=T_['x0'],T_['x1'],T_['z0'],T_['z1'],T_['n'];hh=(y1-y0)/n;tt=(z1-z0)/n;r=M.rng
    for i in range(n):
        x=x0;z=z1-i*tt
        while x<x1-.01:l=min(x1-x,r.uniform(1.4,2.3));l=x1-x if x1-x-l<.6 else l;M.kasten(F((x,y0+i*hh-.4,z),(1,0,0),UP),.004+.003*(i%2),l-.004-.003*(i%2),0,.4+hh,-tt-.10,0,'quader',np.array((.86,.84,.82))*r.uniform(.86,1.06),fase=.016,ohne='vw');x+=l
    for s,x in ((-1,x0),(1,x1)):
        f=F((x+(-.62 if s<0 else 0),y0,z1+.35),(1,0,0),UP);g=F((x+(0 if s<0 else .62),0,z1+.35),(0,0,-1),UP);L=z1-z0+.35;po=Polygon([(0,y0-.6),(L,y0-.6),(L,y1+.62),(1.2,y0+.95),(0,y0+.95)])
        for w,rk in ((0,False),(-.62,True)):M.flaeche(g,po,'basalt',(1,1,1),raster=1.1,w=w,rueck=rk)
        M.quad(f.p(0,-.6,0),f.p(.62,-.6,0),f.p(.62,.95,0),f.p(0,.95,0),'basalt')
        d=v3(0,y1+.62-(y0+.95),-(L-1.2));M.balken(v3(x+s*.31,y0+.99,z1+.42),v3(x+s*.31,y0+.99,z1+.35-1.2),.78,.13,layer='quader',tint=TUFF,fase=.02);M.balken(v3(x+s*.31,y0+.99,z1+.35-1.2),v3(x+s*.31,y0+.99,z1+.35-1.2)+d,.78,.13,layer='quader',tint=TUFF,fase=.02)
        M.kasten(F((x+s*.31,y0,z1+.02),(1,0,0),UP),-.46,.46,-.5,1.35,-.46,.46,'basalt',(.92,.92,.94),fase=.03,ohne='v',teil=.8);M.kasten(F((x+s*.31,y0,z1+.02),(1,0,0),UP),-.54,.54,1.35,1.52,-.54,.54,'quader',TUFF,fase=.035)
def feuerkorb(M,x,y,z,s=1.):                 # kleine Feuerschale auf Sockel oder Boden; liefert Ort der Flamme
    M.dreh((x,y,z),[(.10*s,0),(.13*s,.03*s),(.05*s,.10*s),(.05*s,.20*s),(.20*s,.27*s),(.38*s,.42*s),(.42*s,.55*s),(.39*s,.55*s),(.30*s,.42*s),(0,.38*s)],16,'eisen',EIS);r=np.random.default_rng(int(abs(x*7+z*3)))
    for i in range(9):a,q=r.uniform(0,6.28),.20*s*math.sqrt(r.random());M.kasten(F((x+math.cos(a)*q,y+.44*s,z+math.sin(a)*q),(math.cos(a*3),0,math.sin(a*3)),UP),-.07*s,.07*s,-.03,.07*s+.004*i,-.05*s,.05*s,'putz',(1.3,.24,.03) if i%2 else (.05,.045,.045),extra=LEUCHT if i%2 else 0,fase=.012)
    return [x,y+.52*s,z]

# ---------- Gaspruefstelle, Gasometer ----------
def ventilrad(M,f,u,v,w,r=.16,c=ROTL):      # Handrad (Achse f.w)
    o=f.p(u,v,w);M.rohr([o+f.u*math.cos(t)*r+f.v*math.sin(t)*r for t in np.linspace(0,2*math.pi,19)],.018,'lack',c,n=6);[M.rohr([o,o+f.u*math.cos(t)*r+f.v*math.sin(t)*r],.012,'lack',c,n=5) for t in np.arange(4)*math.pi/2+.4];M.rohr([o-f.w*.16,o+f.w*.02],.022,'eisen',EIS,n=6)
def gaszeichen(M,q):
    for x,y,r,c in ((-.09,.05,.15,(1.5,1.35,1.0)),(.13,-.04,.11,(.35,1.0,1.5)),(.02,-.20,.075,(1.5,.75,.25)),(.17,.19,.06,(1.5,1.35,1.0))):M.flaeche(q,kreis(x,y,r,20).difference(kreis(x,y,r-.026,20)),'putz',c,raster=9,w=.016)
def gasstelle(M,B,b=13.,t=10.):
    K=haus(M,B,b,t,eg=3.9,og=2.7,gi=4.4,first='u',unten='putz_alt',uton=(1.05,1.02,.94),farbe=(1.18,1.12,.96),frei=(1,1,1),gauben=(3,0),tuer_u=.5,fenster_eg=(.10,.26,.74,.90),vor=0,laden=(.20,.42,.46),schlote=1);schild(M,K['C'],'GASPR\u00dcFSTELLE',b/2,4.32,5.4,.60,(.08,.19,.22));rundschild(M,ausleger(M,B,b-.9,3.35,.95),.40,(.07,.20,.24),lambda q:gaszeichen(M,q));g=(.95,.62,.12)
    for v,w in ((.55,.16),):M.rohr([B.p(b+.02,v,w),B.p(b*.62,v,w)],.06,'lack',g,n=8);M.rohr([B.p(b*.38,v,w),B.p(-.2,v,w),B.p(-.5,v,w-.3),B.p(-.5,v,-t)],.06,'lack',g,n=8)
    for u in (b*.70,b*.18,b*.32,b*.82):M.dreh(B.p(u,.55,.16)-B.u*.07,[(.0,0),(.095,0),(.095,.14),(0,.14)],10,'eisen',EIS,achse=B.u);ventilrad(M,B,u,.80,.30,.13);M.rohr([B.p(u,.55,.16),B.p(u,.80,.16)],.03,'eisen',EIS,n=6)
    return K
GASE=(((.25,.85,1.6),'Sauerstoff'),((1.55,.95,.35),'Wasserstoff'),((1.35,.25,.18),'Kohlenstoffdioxid'),((.55,1.45,.55),'Stickstoff'),((1.2,.45,1.5),'Edelgas'))
def glasroehren(M,f,us,v0=.95,h=2.35,an=True):   # hohe Glasroehren mit leuchtendem Gas, je Gas ein Ort laengs der Wand
    for u,(c,_) in zip(us,GASE):
        o=f.p(u,v0,.42);[M.dreh(o+UP*(-.10 if k==0 else h),[(.0,0),(.17,.0),(.17,.05),(.14,.10),(0,.10)],14,'kupfer',MESS,extra=BLANK) for k in (0,1)];M.dreh(o,[(.125,0),(.125,h)],14,'putz',c if an else (.10,.12,.13),extra=LEUCHT if an else LACK,umf=1.);M.kasten(f,u-.22,u+.22,-.3,v0-.10,.12,.70,'basalt',(.95,.95,.98),fase=.02,ohne='v',teil=.8)
        for v in (.25,h-.25):M.rohr([f.p(u,v0+v,.02),f.p(u,v0+v,.30)],.02,'eisen',EIS,n=5);M.dreh(o+UP*(v-.03),[(.135,0),(.145,.0),(.145,.06),(.135,.06)],14,'eisen',EIS)
def gasometer(M,x,z,r,y):
    c=v3(x,y,z);n=36;M.dreh(c,[(r+.25,-1.5),(r+.25,.75),(r+.05,.90),(r-.35,.90),(r-.35,.35)],n,'basalt',(1,1,1),umf=2*math.pi*r);g=np.array((.36,.44,.40));R=r-.55;H=4.7;M.dreh(c,[(R,.3),(R,H)],n,'lack',g,umf=2*math.pi*r);M.dreh(c,[(R+.10,H-.10),(R+.12,H),(R+.02,H+.08),(R*.75,H+.55),(R*.4,H+.86),(0,H+.95)],n,'lack',g*1.05,umf=20);M.dreh(c+UP*(H+.9),[(.35,0),(.35,.12),(.12,.18),(.12,.42),(0,.45)],12,'eisen',EIS)
    for i in range(18):t=2*math.pi*i/18;d=v3(math.cos(t),0,math.sin(t));M.balken(c+d*(R+.02)+UP*.4,c+d*(R+.02)+UP*(H-.05),.09,.07,hoch=d,layer='lack',tint=g*.82,fase=0,ohne='w')
    for h in (1.6,3.1):M.dreh(c,[(R+.01,h-.05),(R+.05,h-.04),(R+.05,h+.04),(R+.01,h+.05)],n,'lack',g*.82)
    m=10;S=8.6;P=[c+v3(math.cos(2*math.pi*i/m)*(r-.02),0,math.sin(2*math.pi*i/m)*(r-.02)) for i in range(m)];e=(.34,.33,.33)
    for i in range(m):
        d=ein((P[i]-c)*v3(1,0,1));M.balken(P[i]+UP*.8,P[i]+UP*S,.20,.24,hoch=d,layer='eisen',tint=e);M.dreh(P[i]+UP*S,[(.16,0),(.16,.06),(.07,.12),(.10,.22),(0,.30)],8,'eisen',e);q=P[(i+1)%m]
        for h in (3.6,S-.15):M.balken(P[i]+UP*h,q+UP*h,.10,.22,layer='eisen',tint=e,fase=0)
        for a,b in ((3.7,S-.3),(S-.3,3.7)):M.rohr([P[i]+UP*a,q+UP*b],.022,'eisen',e,n=4)
        M.dreh(P[i]-d*.32+UP*(H-.15),[(0,-.05),(.11,-.05),(.11,.05),(0,.05)],10,'eisen',e,achse=np.cross(d,UP))
    return c
# ---------- Wasserwerk, Staumauer, Bruecke, Muehle ----------
def wasserwerk(M,B,b=12.,t=10.):
    M.off=(2.,2.);S,N_,R=seiten(B,b,t);tr,gi=5.2,3.6;oe=[dict(u=u,v=1.3,b=1.5,h=3.1,s=.75) for u in (1.9,4.3,10.1)]+[dict(u=7.3,v=.05,b=2.0,h=3.3,s=1.0)];mauer_wand(M,B,b,-1.2,tr,oe);tor(M,B,7.3,.05,2.0,3.3,1.0,(.08,.20,.30))
    for o in oe[:3]:fenster(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(3,5),farbe=(.34,.40,.44),rahm=.05)
    for f,w in ((N_,t),(S,t),(R,b)):
        q=[dict(u=w*(i+.5)/3,v=1.3,b=1.4,h=3.0,s=.7) for i in range(3)];mauer_wand(M,f,w,-1.2,tr,q,raster=1.3);[fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(3,5),farbe=(.34,.40,.44),rahm=.05) for o in q]
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):ecken(M,f,w,.5,tr-.3,fein=f is B);M.kasten(f,-.05,w+.05,tr-.26,tr,-.05,.12,'quader',TUFF,fase=.02,ohne='w',teil=2);[M.kasten(f,a,c,-1.3,.5,-.05,.10,'basalt',(.74,.74,.76),fase=.02,ohne='wv',teil=1.5) for a,c in (((-.05,6.15),(8.45,w+.05)) if f is B else ((-.05,w+.05),))]
    fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'schiefer',(1,.98,.98),walm=(1.,1.),og=(.5,.5),ue=.6);schild(M,B,'WASSERWERK',b/2-1.,4.80,4.2,.44,(.05,.13,.22));c=B.p(b/2,tr+gi+.05,-t/2);M.dreh(c,[(.9,-.5),(.9,.6),(1.15,.65),(.85,1.1),(.10,1.9),(.10,2.1),(.2,2.3),(0,2.5)],8,'kupfer',(1,1,1),glatt=False)
    f=B.ab(.2,0,1.6);r=(.10,.30,.50);M.dreh(f.p(0,.0,0),[(.5,-.4),(.5,.25),(.30,.30),(.30,1.2),(.40,1.22),(.40,1.32),(.0,1.40)],16,'lack',r);ventilrad(M,F(f.p(0,1.72,0),B.u,-B.w),0,0,0,.42,ROTL);M.dreh(f.p(0,1.05,.30),[(.0,0),(.15,.0),(.15,.06),(.12,.08),(0,.07)],16,'kupfer',MESS,achse=B.w,extra=BLANK)
def staumauer(M,S_,ub,wl):                  # ub = Mitte des Ueberlaufs (x), wl = Wasserspiegel oben
    a,b=S_['a'],S_['b'];y1=S_['y'];yo=S_['unten']-1.;z=(a[1]+b[1])/2;f=F((a[0]-3,0,z+.55),(1,0,0),UP);L=b[0]-a[0]+9.;u=ub-a[0]+3;w=3.75;n=.05;ue=wl-.12;pol=Polygon([(0,yo),(L,yo),(L,y1),(u+w,y1),(u+w,ue),(u-w,ue),(u-w,y1),(0,y1)])
    P=F(f.o,f.u,ein(UP-f.w*n));M.flaeche(P,pol,'basalt',(.92,.92,.95),raster=1.25);T=1.5;R=F(f.p(L,0,-T),-f.u,UP);M.flaeche(R,Polygon([(L-x,y) for x,y in pol.exterior.coords]),'basalt',(.8,.8,.82),raster=2.5);M.quad(f.p(u-w,ue,-T),f.p(u-w,ue,0),f.p(u+w,ue,0),f.p(u+w,ue,-T),'quader',(.55,.56,.55),teil=1.2)
    for s in (-1,1):q=[f.p(u+s*w,ue-.3,-T),f.p(u+s*w,ue-.3,0),f.p(u+s*w,y1,0),f.p(u+s*w,y1,-T)];M.quad(*(q if s<0 else [q[1],q[0],q[3],q[2]]),'basalt')
    for x0,x1 in ((0,u-w),(u+w,L)):
        M.kasten(f,x0,x1,y1-.02,y1+.16,-T-.12,.14,'quader',TUFF*.92,fase=.03,teil=1.3);k=max(1,round((x1-x0)/2.6))
        for i in range(k+1):
            x=x0+(x1-x0)*i/k
            if i<k+0 or 1:M.kasten(f,min(max(x,x0+.35),x1-.35)-.35,min(max(x,x0+.35),x1-.35)+.35,yo,y1-1.1,-.2,.55,'basalt',(.8,.8,.83),fase=.03,ohne='wv',teil=1.5)
    M.kasten(f,u-w-.4,u+w+.4,y1+.10,y1+.19,-1.15,-.05,'planken_grau',(.95,.9,.85),teil=1.2,quer=True)
    for zz in (-T,.02):
        for i in range(round(L/1.9)+1):x=L*i/round(L/1.9);M.rohr([f.p(x,y1+.12,zz),f.p(x,y1+1.12,zz)],.024,'eisen',EIS,n=6)
        for h in (.62,1.12):M.rohr([f.p(0,y1+h,zz),f.p(L,y1+h,zz)],.022,'eisen',EIS,n=6)
    return f
def rohrleitung(M,p,r,ton=(.10,.27,.42)):      # dickes Rohr mit Flanschen und Stuetzen
    p=[v3(*q) for q in p];M.rohr(p,r,'lack',ton,n=16)
    for a,b in zip(p,p[1:]):
        L=np.linalg.norm(b-a);d=(b-a)/L
        for k in range(1,max(2,int(L/2.6))):c=a+d*L*k/max(2,int(L/2.6));M.dreh(c-d*.05,[(r,0),(r+.09,0),(r+.09,.10),(r,.10)],16,'lack',np.array(ton)*.8,achse=d)
def bogenbruecke(M,a,b,y,br,wl):              # Steinbogen, Fahrbahn auf Hoehe y, Wasser bei wl
    A,C=v3(a[0],0,a[1]),v3(b[0],0,b[1]);L=np.linalg.norm(C-A);M.off=(0,1);f=F(A,C-A,UP);W=br/2;o=bogen(L/2,wl-1.6,5.0,y-wl+1.35,1.35,14);p=Polygon([(-1.2,wl-1.6),(L+1.2,wl-1.6),(L+1.2,y+.02),(-1.2,y+.02)]).difference(o)
    for s in (1,-1):
        g=F(f.p(0,0,W*s),f.u*s,UP) if s>0 else F(f.p(L,0,-W),-f.u,UP);M.flaeche(g,p if s>0 else Polygon([(L-x,z) for x,z in p.exterior.coords]),'basalt',(1,1,1),raster=.95);bogenring(M,g,L/2,wl-1.6,5.0,y-wl+1.35,1.35,'quader',TUFF,breite=.42,vor=.05)
        M.kasten(F(f.p(0,y,W*s-(.36 if s>0 else 0)),f.u,UP),-1.3,L+1.3,.02,.78,0,.36,'basalt',(1,1,1),ohne='vV',teil=1.);x=-1.4
        while x<L+1.35:l=M.rng.uniform(.8,1.2);x1=min(L+1.4,x+l);M.kasten(F(f.p(0,y,W*s-(.36 if s>0 else 0)),f.u,UP),x+.006,x1-.006,.78,.93,-.07,.43,'quader',TUFF*M.rng.uniform(.86,1.05),fase=.02);x=x1
        for x in (-1.3,L+1.3):M.kasten(F(f.p(x,y,W*s-.18*s),f.u,UP),-.32,.32,-.3,1.25,-.32,.32,'basalt',(.9,.9,.93),fase=.03,ohne='v');M.kasten(F(f.p(x,y,W*s-.18*s),f.u,UP),-.40,.40,1.25,1.42,-.40,.40,'quader',TUFF,fase=.035)
    M.leibung(f,o,W,-W,'basalt',(.8,.8,.82),teil=1.2);M.quad(f.p(-1.4,y+.02,W-.3),f.p(L+1.4,y+.02,W-.3),f.p(L+1.4,y+.02,-W+.3),f.p(-1.4,y+.02,-W+.3),'pflaster',teil=1.)
    return [f.p(x,y+1.42,W*s-.18*s) for x in (-1.3,L+1.3) for s in (1,-1)]
def muehlrad(M,r=2.35,w=1.25,n=14):           # Achse = x, Mitte im Ursprung
    h=np.array((.92,.80,.70));A=v3(1,0,0)
    for s in (-1,1):
        P=[v3(s*w/2,math.cos(t)*(r-.22),math.sin(t)*(r-.22)) for t in np.linspace(0,2*math.pi,n+1)]
        for i,(a,b) in enumerate(zip(P,P[1:])):M.balken(a,b,.09+.012*(i%2),.34,hoch=ein((a+b)*v3(0,1,1)),tint=h)
        for k in range(6):t=math.pi*k/6;d=v3(0,math.cos(t),math.sin(t));M.balken(v3(s*(w/2-.1),0,0)-d*(r-.3),v3(s*(w/2-.1),0,0)+d*(r-.3),.10,.14,hoch=A,tint=h*.95)
    for k in range(n):t=2*math.pi*(k+.5)/n;d=v3(0,math.cos(t),math.sin(t));q=v3(0,-math.sin(t),math.cos(t));M.kasten(F(d*(r-.46)-A*w/2,A,ein(d+q*.42)),.05,w-.05,0,.58,-.02,.02,'planken_grau',h,fase=.006,teil=.8)
    M.dreh(v3(-w/2-.9,0,0),[(0,0),(.17,.0),(.17,w+1.8),(0,w+1.8)],12,'balken',h*.8,achse=A);[M.dreh(v3(x,0,0),[(.17,0),(.22,.0),(.22,.10),(.17,.10)],12,'eisen',EIS,achse=A) for x in (-w/2-.25,w/2+.15)]
def warnschild(M,f,u,v,zeichen,text=None,s=.62):   # gelbes Warndreieck
    p=Polygon([(u-s/2,v),(u+s/2,v),(u,v+s*.88)]).buffer(.03,quad_segs=3);platte(M,f,p,.0,.022,'putz',(.03,.03,.03),rueck=False);M.flaeche(f,p.buffer(-.045,join_style=2),'putz',FARBE['gelb'],raster=9,w=.026,extra=LACK);zeichen(M,f.ab(u,v+s*.10,.028))
    if text:M.kasten(f,u-s*.75,u+s*.75,v-.34,v-.08,.0,.02,'putz',FARBE['gelb'],extra=LACK,ohne='w');[schrift(M,f,z,u,v-.16-i*.10 if len(text)>1 else v-.21,.070,'putz',(.03,.03,.03),w=.02,d=.003,font='LiberationSans-Bold') for i,z in enumerate(text)]
def wegweiser(M,x,y,z,titel,geradeaus,ziele):  # Pfosten mit Ortstafel (zeigt nach Sueden) und Pfeilbrettern: (Text, Zielort x, z). Bretter hoechstens 35 Grad aus der Tafelebene gedreht, damit man sie von vorn lesen kann
    cr=(1.5,1.38,1.08);ho=(.80,.62,.48);M.dreh((x,y,z),[(.34,-.2),(.34,.10),(.24,.22),(.15,.27)],10,'basalt',(1,1,1));M.balken((x,y+.2,z),(x,y+3.02,z),.16,.16,tint=ho);M.dreh((x,y+3.0,z),[(.15,0),(.15,.05),(.05,.16),(.045,.20),(.0,.26)],10,'kupfer',KUPF)
    f=rahmen(x,y,z,90);M.kasten(f,-.98,.98,2.36,2.92,.09,.14,'planken',(.42,.24,.17),fase=.012);p=Box(-.94,2.40,.94,2.88);platte(M,f,p.difference(p.buffer(-.022,join_style=2)),.14,.15,'kupfer',MESS,extra=BLANK,rueck=False);schrift(M,f,titel,0,2.72,.17,'putz',MESS,w=.14,d=.014,extra=BLANK,weit=.14)
    q=min(.095,1.52/breite(geradeaus));br=breite(geradeaus)*q/2;schrift(M,f,geradeaus,.07,2.50,q,'putz',cr,w=.14,d=.006);M.flaeche(f,Polygon([(-br-.05,2.44),(-br-.02,2.44),(-br-.02,2.52),(-br+.03,2.52),(-br-.035,2.575),(-br-.10,2.52),(-br-.05,2.52)]),'putz',cr,raster=9,w=.146)
    hoch={1:2.16,-1:2.16}
    for t,zx,zz in ziele:
        a=math.atan2(zz-z,zx-x);s=1 if math.cos(a)>0 else -1;a=max(-.61,min(.61,math.atan2(zz-z,abs(zx-x))));d=v3(math.cos(a)*s,0,math.sin(a));v=hoch[s];hoch[s]-=.27;g=F(v3(x,y+v,z),d,UP);l=breite(t)*.095+.36;b_=Polygon([(.02,-.105),(l-.16,-.105),(l,0),(l-.16,.105),(.02,.105)]);w=.09 if s>0 else -.09
        platte(M,g,b_,w-.02,w+.02,'planken',(.42,.24,.17) if s>0 else (.24,.30,.22),raster=.6);schrift(M,F(g.o+g.w*(w+.02),g.u,UP),t,(l-.02)/2,0,.095,'putz',cr,w=0,d=.005);schrift(M,F(g.o+g.w*(w-.02),-g.u,UP),t,-(l-.02)/2,0,.095,'putz',cr,w=0,d=.005)
def gebietstafel(M,f,titel,zeile,b=1.95):      # Holztafel zwischen zwei Pfosten mit Warndreieck: hier leben wilde Stoffmon
    cr=(1.5,1.38,1.08);ho=(.80,.62,.48);[(M.balken(f.p(s*(b/2+.07),-.3,0),f.p(s*(b/2+.07),2.06,0),.13,.13,tint=ho),M.dreh(f.p(s*(b/2+.07),-.05,0),[(.20,0),(.16,.12),(.07,.17)],9,'basalt',(1,1,1))) for s in (-1,1)]
    M.kasten(f,-b/2,b/2,.98,1.86,-.03,.03,'planken',(.46,.33,.25),fase=.008,teil=.7);[M.balken(f.p(-b/2-.2,v,0),f.p(b/2+.2,v,0),.075,.09,tint=ho) for v in (.95,1.89)]
    warnschild(M,f.ab(0,0,.03),-b/2+.39,1.20,lambda M,q:(M.flaeche(q,Polygon([(-.030,.13),(.030,.13),(.042,.36),(-.042,.36)]),'putz',(.03,.03,.03),raster=9,w=.004),M.flaeche(q,kreis(0,.065,.038),'putz',(.03,.03,.03),raster=9,w=.004)),s=.52);u=.30
    schrift(M,f,titel,u,1.61,min(.165,1.18/breite(titel,weit=.10)),'putz',MESS,w=.03,d=.012,extra=BLANK,weit=.10);[schrift(M,f,t,u,1.36-i*.17,.088,'putz',cr,w=.03,d=.005) for i,t in enumerate(zeile)]
# ---------- Stadttor ----------
def stadttor(M,T_,y):
    b,t=T_['b'],T_['z1']-T_['z0'];B=F((T_['x']-b/2,y,T_['z1']),(1,0,0),UP);M.off=(1,1);H=6.4;oh=5.0;ob=4.5;S,N_,R=seiten(B,b,t);holz=HOLZ*.95
    for f in (B,R):
        o=bogen(b/2,-.4,ob,oh+.4,2.0,14);M.flaeche(f,Box(0,-.8,b,H).difference(o),'basalt',raster=1.05,off=M.off);bogenring(M,f,b/2,-.4,ob,oh+.4,2.0,'quader',TUFF,breite=.46,vor=.07)
        for s in (-1,1):M.kasten(f,b/2+s*(ob/2+.23)-.23,b/2+s*(ob/2+.23)+.23,-.5,oh-2.0,-.02,.08,'quader',TUFF,fase=.02,ohne='wv',teil=.8);M.kasten(f,b/2+s*(ob/2+.2)-.34,b/2+s*(ob/2+.2)+.34,oh-2.02,oh-1.82,-.02,.14,'quader',TUFF,fase=.025,ohne='w')
        ecken(M,f,b,.6,H-.25);[M.kasten(f,a,c,-.9,.6,-.05,.14,'basalt',(.74,.74,.76),fase=.03,ohne='wv',teil=1.3) for a,c in ((-.1,b/2-ob/2-.46),(b/2+ob/2+.46,b+.1))];q=F(f.p(b/2,oh+.78,.03),f.u,UP);w=Polygon([(-.52,.55),(.52,.55),(.52,-.05),(.40,-.38),(0,-.68),(-.40,-.38),(-.52,-.05)]).buffer(.03);platte(M,q,w,0,.07,'kupfer',MESS,extra=BLANK,rueck=False);M.flaeche(q,w.buffer(-.075),'lack',(.10,.10,.12),raster=9,w=.074);flammenzeichen(M,q,0,-.42,.74,.078)
    for f in (S,N_):M.flaeche(f,Box(0,-.8,t,H),'basalt',raster=1.2,off=M.off);ecken(M,f,t,.6,H-.25,fein=False);M.kasten(f,-.1,t+.1,-.9,.588,-.05,.14,'basalt',(.74,.74,.76),fase=.03,ohne='wv',teil=1.3)
    M.leibung(B,bogen(b/2,-.4,ob,oh+.4,2.0,14),0,-t,'basalt',(.92,.92,.94),teil=1.1)
    k=.40;C=F(B.p(-k,H,k),B.u,UP);b2,t2=b+2*k,t+2*k;og=2.75;sd=((C,b2),(N_:=seiten(C,b2,t2)[1],t2),(seiten(C,b2,t2)[0],t2),(seiten(C,b2,t2)[2],b2))
    for nr,(f,w) in enumerate(sd):
        n=round(w/.95);uk=-.005-.006*(0<nr<3)
        for i in range(n+1):x=.1+(w-.2)*i/n;M.balken(f.p(x,-.10,-k-.1),f.p(x,-.10,.07),.15,.19,tint=holz);M.balken(f.p(x,-.70,-k+.02),f.p(x,-.18,-.05),.12,.12,tint=holz)
        M.quad(f.p(0,uk,-k-.1),f.p(w,uk,-k-.1),f.p(w,uk,0),f.p(0,uk,0),'planken',(.5,.43,.38));fachwand(M,f,w,0,og,CREME,holz)
    satteldach(M,C.p(0,og,0),C.u,-C.w,b2,t2,3.9,'pfannen',(1,.96,.92),og=(.5,.5),walm=(1.,1.),holz=holz);f=C.ab(0,0,.02);schild(M,f,'GLUTHEIM',b2/2,.47,4.0,.70,(.10,.09,.09),gr=.62);schild(M,F(sd[3][0].o,sd[3][0].u,UP),'GL\u00dcCK AUF',b2/2,.47,3.6,.62,(.10,.09,.09),gr=.60)
    for s in (-1,1):                          # offene Torfluegel an den Wangen
        g=F(B.p(b/2+s*(ob/2-.06),0,-.9),-B.w,UP);L=2.15;M.kasten(g,0,L,-.05,3.1,-.05,.05,'planken',(.85,.72,.62),fase=.01,teil=1.);[M.kasten(g,.02,L-.02,v-.06,v+.06,-.075,.075,'eisen',(.4,.38,.38),fase=.01) for v in (.4,1.5,2.7)]
    return B
def stadtmauer(M,a,b,ya,yb,h=3.3):            # Mauerstueck mit Deckplatten und Pfeilern, a,b = (x,z)
    A,C=v3(a[0],0,a[1]),v3(b[0],0,b[1]);L=np.linalg.norm(C-A);f=F(A,C-A,UP);n=max(1,round(L/1.3));Y=lambda x:ya+(yb-ya)*x/L
    for s in (1,-1):
        for i in range(n):
            x0,x1=L*i/n,L*(i+1)/n;g=lambda x,v:f.p(x,Y(x)+v,.33*s);P=[g(x0,-.8),g(x1,-.8),g(x1,h),g(x0,h)];uv=[(x0,.8),(x1,.8),(x1,-h),(x0,-h)];P,uv=(P,uv) if s>0 else ([P[1],P[0],P[3],P[2]],[uv[1],uv[0],uv[3],uv[2]]);M.quad(*P,'basalt',uv=uv,teil=1.2)
    for i in range(n):x0,x1=L*i/n,L*(i+1)/n;M.balken(f.p(x0+.01,Y(x0)+h+.06,0),f.p(x1-.01,Y(x1)+h+.06,0),.86,.14,layer='quader',tint=TUFF*M.rng.uniform(.86,1.04),fase=.025)
    for x in (0,L):
        if M.neu(f.p(x,Y(x),0),.3):M.kasten(F(f.p(x,Y(x),0),f.u,UP),-.45,.45,-.8,h+.35,-.45,.45,'basalt',(.9,.9,.93),fase=.03,ohne='v',teil=1.1);M.kasten(F(f.p(x,Y(x),0),f.u,UP),-.54,.54,h+.35,h+.55,-.54,.54,'quader',TUFF,fase=.04)
# ---------- Marktplatz ----------
def feuerschale(M,x,z,y):                    # grosse Kupferschale auf Stufen; liefert Ort der Flamme
    c=v3(x,y,z)
    for r,h0,h1 in ((3.0,-.3,.20),(2.35,.20,.42)):
        for i in range(12):a0,a1=2*math.pi*i/12+.006,2*math.pi*(i+1)/12-.006;p=lambda a,q,h:c+v3(math.cos(a)*q,h,math.sin(a)*q);t=TUFF*M.rng.uniform(.80,.98);M.quad(p(a1,r,h0),p(a0,r,h0),p(a0,r,h1-.03),p(a1,r,h1-.03),'quader',t,teil=.8);M.quad(p(a1,r,h1-.03),p(a0,r,h1-.03),p(a0,r-.03,h1),p(a1,r-.03,h1),'quader',t*1.06);M.quad(p(a1,r-.03,h1),p(a0,r-.03,h1),p(a0,r-1.,h1),p(a1,r-1.,h1),'quader',t,teil=.8)
    M.dreh(c,[(1.5,.42),(1.5,.55),(.85,.72),(.62,.95),(.62,1.05),(.95,1.18)],12,'basalt',(.95,.95,.98),glatt=False,umf=6.);M.dreh(c,[(.0,1.12),(.7,1.13),(1.35,1.30),(1.82,1.62),(1.98,1.92),(2.02,1.95),(2.02,2.02),(1.92,2.02),(1.72,1.74),(1.2,1.50),(0,1.42)],40,'kupfer',(1.0,.62,.42),extra=BLANK)
    for i in range(6):a=2*math.pi*i/6;d=v3(math.cos(a),0,math.sin(a));q=np.cross(UP,d);g=F(c+d*1.60+UP*1.58,q,UP);flammenform=flamme(0,-.17,.33);M.flaeche(F(c+d*1.80+UP*1.62-q*0,q,ein(UP*.75+d*.45)),flammenform,'kupfer',MESS,raster=9,w=.05,extra=BLANK)
    return [x,y+1.80,z]
def scheite(M,x,y,z,r,n,saat=3,kohle=False):  # aufgeschichtete Holzscheite
    q=np.random.default_rng(saat)
    for i in range(n):a=q.uniform(0,6.28);b=v3(x+math.cos(a)*r,y+.04,z+math.sin(a)*r);t=v3(x+math.cos(a+2.6)*r*.22,y+r*q.uniform(.45,.75),z+math.sin(a+2.6)*r*.22);rr=q.uniform(.05,.085);M.rohr([b,t],rr,'rinde',(.16,.14,.14) if kohle else (1.,.92,.85),n=7);d=ein(t-b);M.dreh(t-d*.005,[(rr,0),(0,.012)],7,'balken',(.12,.11,.11) if kohle else (1.6,1.35,1.),achse=d)
def brunnen(M,x,z,y):
    c=v3(x,y,z);n=8;M.dreh(c,[(2.35,-.4),(2.35,.14),(2.2,.18)],n,'quader',TUFF*.86,glatt=False,umf=15,deckel=True);M.dreh(c,[(1.85,.16),(1.85,.30),(1.72,.36),(1.72,.86),(1.88,.90),(1.90,1.02),(1.52,1.02),(1.52,.40)],n,'quader',TUFF,glatt=False,umf=12);M.add([c+v3(0,.42,0)]+[c+v3(math.cos(a)*1.55,.42,math.sin(a)*1.55) for a in np.linspace(0,2*math.pi,24,endpoint=False)],(0,1,0),[(0,0)]+[(math.cos(a)*1.5,math.sin(a)*1.5) for a in np.linspace(0,2*math.pi,24,endpoint=False)],sum([[0,(i+1)%24+1,i+1] for i in range(24)],[]),'kiesel',(.55,.56,.52))
    M.dreh(c,[(.42,.4),(.42,.62),(.30,.70),(.28,1.75),(.36,1.82),(.42,1.95),(.30,2.02)],8,'basalt',(.95,.95,.98),glatt=False,umf=2.4);M.dreh(c+UP*2.0,[(.16,0),(.30,.10),(.34,.28),(.20,.42),(.12,.46)],16,'kupfer',(1.0,.62,.42),extra=BLANK);[platte(M,F(c+UP*2.42,v3(math.cos(a),0,math.sin(a)),UP),flamme(0,-.02,.52),-.02,.02,'kupfer',MESS,extra=BLANK) for a in (.4,1.97)]
    aus=[]
    for i in range(4):a=math.pi/4+i*math.pi/2;d=v3(math.cos(a),0,math.sin(a));M.dreh(c+d*.26+UP*1.45,[(.13,0),(.13,.05),(.07,.09)],12,'kupfer',MESS,achse=d,extra=BLANK);M.rohr([c+d*.30+UP*1.45,c+d*.52+UP*1.50,c+d*.66+UP*1.44,c+d*.68+UP*1.38],.036,'kupfer',MESS,n=8,extra=BLANK);aus.append((c+d*.69+UP*1.36,d))
    return c,aus
def scheibe(M,c,r,layer,ton,extra=0,n=24):M.add([c]+[c+v3(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]+[(math.cos(a)*r,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),layer,ton,extra=extra)
def schauwaage(M,x,z,y,g):                    # grosse Balkenwaage (feste Teile); liefert Rahmen am Lager des Balkens
    f=rahmen(x,y,z,g);M.kasten(f,-1.35,1.35,-.3,.22,-.62,.62,'basalt',(.92,.92,.95),fase=.04,ohne='v',teil=.9);M.kasten(f,-1.45,1.45,.22,.34,-.72,.72,'quader',TUFF,fase=.03,teil=.9);M.dreh(f.p(0,.34,0),[(.34,0),(.34,.10),(.20,.18),(.13,.40),(.11,2.35),(.17,2.45),(.17,2.56),(.09,2.62),(.09,2.95)],18,'kupfer',(1.0,.62,.42),extra=BLANK);M.dreh(f.p(0,3.42,0),[(0,0),(.05,.0),(.085,.08),(.05,.16),(.02,.24),(0,.30)],12,'kupfer',MESS,extra=BLANK)
    for s in (-1,1):M.kasten(f,-.075,.075,2.90,3.44,s*.115-.02,s*.115+.02,'kupfer',MESS,extra=BLANK)
    sk=F(f.p(0,2.18,.16),f.u,UP);platte(M,sk,Polygon([(math.sin(a)*.62,-math.cos(a)*.62+.10) for a in np.linspace(-.62,.62,13)]+[(math.sin(a)*.46,-math.cos(a)*.46+.10) for a in np.linspace(.62,-.62,13)]),0,.02,'putz',(1.4,1.32,1.1));[M.balken(sk.p(math.sin(a)*.50,-math.cos(a)*.50+.10,.024),sk.p(math.sin(a)*(.60),-math.cos(a)*(.60)+.10,.024),.014,.008,hoch=sk.w,layer='eisen',tint=SCHWARZ,fase=0) for a in np.linspace(-.5,.5,9)];return F(f.p(0,3.2,0),f.u,UP)
def waagbalken(M):                              # beweglicher Balken der Schauwaage, Lager im Ursprung, laengs der z-Achse
    g=F(v3(0,0,0),v3(0,0,1),UP);L=1.72;p=Polygon([(-L-.06,-.03),(-L-.06,.04),(-.35,.13),(0,.17),(.35,.13),(L+.06,.04),(L+.06,-.03),(.35,-.10),(0,-.14),(-.35,-.10)]);platte(M,g,p,-.05,.05,'kupfer',MESS,extra=BLANK);M.dreh(g.p(0,0,-.17),[(0,0),(.05,.0),(.05,.34),(0,.34)],10,'eisen',(.8,.8,.85),achse=g.w,extra=BLANK);M.rohr([g.p(0,-.1,.08),g.p(0,-1.02,.09),g.p(0,-1.42,.09)],[.02,.012,.004],'eisen',SCHWARZ,n=6)
def waagschale(M):                              # Schale mit Aufhaengung; der Haken liegt im Ursprung (Balkenende, 1,72 m vom Lager)
    e=v3(0,0,0);c=e-UP*1.55;M.rohr([e+UP*.03,e-UP*.18],.018,'eisen',(.7,.7,.72),n=6,extra=BLANK);[M.rohr([e-UP*.18,c+v3(math.cos(t)*.58,.05,math.sin(t)*.58)],.010,'kupfer',MESS,n=5,extra=BLANK) for t in np.arange(3)*2*math.pi/3+.5];M.dreh(c,[(0,-.05),(.30,-.045),(.52,.0),(.62,.06),(.62,.085),(.58,.08),(.48,.03),(0,-.02)],28,'kupfer',(1.0,.62,.42),extra=BLANK)
def kerze(M,p,r,h,an=True,ton=(1.35,1.22,.95)):M.dreh(p,[(r,0),(r,h-.02),(r*.9,h),(r*.35,h-.012),(0,h-.02)],14,'putz',ton);M.rohr([np.asarray(p)+UP*(h-.02),np.asarray(p)+UP*(h+.035)],.006,'eisen',SCHWARZ,n=4)
def plakat(M,f,u,v,s=1.,saat=1):                # Dr. Phlogos Aushang
    q=np.random.default_rng(saat);k=q.uniform(-.05,.05);g=F(f.p(u,v,.012),f.u*math.cos(k)+f.v*math.sin(k),-f.u*math.sin(k)+f.v*math.cos(k));b,h=.62*s,.86*s;pa=(1.12,.98,.68);M.kasten(g,-b/2,b/2,-h/2,h/2,0,.010,'putz',pa,ohne='w');M.flaeche(g,Box(-b/2+.03,-h/2+.03,b/2-.03,h/2-.03).difference(Box(-b/2+.045,-h/2+.045,b/2-.045,h/2-.045)),'putz',(.50,.10,.05),raster=9,w=.012)
    schrift(M,g,'PHLOGISTON',0,h*.375,.045*s,'putz',(.45,.07,.03),w=.011,d=.003,weit=.05);schrift(M,g,'ENTWEICHT!',0,h*.300,.045*s,'putz',(.45,.07,.03),w=.011,d=.003,weit=.05);M.flaeche(g,flamme(0,-.24*s,.36*s),'putz',(.85,.22,.05),raster=9,w=.013);M.flaeche(g,flamme(0,-.21*s,.36*s,.55),'putz',(1.2,.62,.12),raster=9,w=.015)
    for a in (-.9,-.3,.35,.95):o=np.array((math.sin(a)*.21,math.cos(a)*.24-.06))*s;M.flaeche(g,LineString([(o[0]*.8,o[1]*.8),(o[0]*1.2,o[1]*1.2)]).buffer(.010*s),'putz',(.14,.10,.08),raster=9,w=.013)
    schrift(M,g,'Dr. Phlogo',0,-h*.385,.050*s,'putz',(.12,.09,.07),w=.011,d=.003,font='LiberationSerif-BoldItalic')
def litfass(M,x,y,z):                        # Anschlagsaeule
    M.dreh((x,y,z),[(.72,-.2),(.72,.22),(.62,.30),(.60,2.35),(.72,2.42),(.78,2.55),(.74,2.62)],24,'putz_alt',(.92,.86,.76),umf=3.9);M.dreh((x,y+2.58,z),[(.86,0),(.80,.12),(.50,.52),(.12,.74),(.10,.86),(.16,.96),(0,1.08)],24,'kupfer',(1,1,1))
