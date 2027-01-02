# Bausteine fuer grosse Gebaeude: Schriftbretter, Ausleger, Tore, Zahnfries und die Backsteinhalle halle()
from haeuser import *
from ausbau import *
EIS=(.30,.31,.34);SCHWARZ=(.13,.125,.13);MESS=FARBE['messing'];KUPF=FARBE['kupfer'];ROTL=(.62,.075,.045)
kreis=lambda x,y,r,n=32,ry=None:Polygon([(x+r*math.cos(t),y+(ry or r)*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
def flamme(x,y,s=1.,k=1.):              # Umriss einer Flamme (Fuss bei y), k = Verkleinerung nach innen
    a=np.array([(0,0),(.20,.02),(.33,.14),(.36,.32),(.28,.52),(.20,.62),(.19,.78),(.24,.95),(.08,.84),(-.02,.68),(-.05,.86),(-.02,1.16),(-.20,.92),(-.31,.66),(-.27,.50),(-.36,.36),(-.34,.16),(-.20,.02)]);p=Polygon([(x+q[0]*s*k,y+(q[1]*k+.10*(1-k))*s) for q in a]);return p.buffer(.03*s).buffer(-.03*s,quad_segs=3)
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
# ---------- Apotheke (Front nach Osten) ----------
def flasche(M,p,r,h,c):M.dreh(p,[(0,0),(r,.0),(r*1.04,h*.08),(r,h*.58),(r*.36,h*.76),(r*.34,h*.92),(r*.48,h*.94),(r*.48,h),(0,h)],12,'putz',c,extra=LACK)

# ---------- Wasserwerk, Staumauer, Bruecke, Muehle ----------
def warnschild(M,f,u,v,zeichen,text=None,s=.62):   # gelbes Warndreieck
    p=Polygon([(u-s/2,v),(u+s/2,v),(u,v+s*.88)]).buffer(.03,quad_segs=3);platte(M,f,p,.0,.022,'putz',(.03,.03,.03),rueck=False);M.flaeche(f,p.buffer(-.045,join_style=2),'putz',FARBE['gelb'],raster=9,w=.026,extra=LACK);zeichen(M,f.ab(u,v+s*.10,.028))
    if text:M.kasten(f,u-s*.75,u+s*.75,v-.34,v-.08,.0,.02,'putz',FARBE['gelb'],extra=LACK,ohne='w');[schrift(M,f,z,u,v-.16-i*.10 if len(text)>1 else v-.21,.070,'putz',(.03,.03,.03),w=.02,d=.003,font='LiberationSans-Bold') for i,z in enumerate(text)]
def wegweiser(M,x,y,z,titel,geradeaus,ziele):  # Pfosten mit Ortstafel (zeigt nach Sueden) und Pfeilbrettern: (Text, Zielort x, z). Bretter hoechstens 35 Grad aus der Tafelebene gedreht, damit man sie von vorn lesen kann
    cr=(1.5,1.38,1.08);ho=(.80,.62,.48);M.dreh((x,y,z),[(.34,-.2),(.34,.10),(.24,.22),(.15,.27)],10,'bruch',(1,1,1));M.balken((x,y+.2,z),(x,y+3.02,z),.16,.16,tint=ho);M.dreh((x,y+3.0,z),[(.15,0),(.15,.05),(.05,.16),(.045,.20),(.0,.26)],10,'kupfer',KUPF)
    f=rahmen(x,y,z,90);M.kasten(f,-.98,.98,2.36,2.92,.09,.14,'planken',(.42,.24,.17),fase=.012);p=Box(-.94,2.40,.94,2.88);platte(M,f,p.difference(p.buffer(-.022,join_style=2)),.14,.15,'kupfer',MESS,extra=BLANK,rueck=False);schrift(M,f,titel,0,2.72,.17,'putz',MESS,w=.14,d=.014,extra=BLANK,weit=.14)
    q=min(.095,1.52/breite(geradeaus));br=breite(geradeaus)*q/2;schrift(M,f,geradeaus,.07,2.50,q,'putz',cr,w=.14,d=.006);M.flaeche(f,Polygon([(-br-.05,2.44),(-br-.02,2.44),(-br-.02,2.52),(-br+.03,2.52),(-br-.035,2.575),(-br-.10,2.52),(-br-.05,2.52)]),'putz',cr,raster=9,w=.146)
    hoch={1:2.16,-1:2.16}
    for t,zx,zz in ziele:
        a=math.atan2(zz-z,zx-x);s=1 if math.cos(a)>0 else -1;a=max(-.61,min(.61,math.atan2(zz-z,abs(zx-x))));d=v3(math.cos(a)*s,0,math.sin(a));v=hoch[s];hoch[s]-=.27;g=F(v3(x,y+v,z),d,UP);l=breite(t)*.095+.36;b_=Polygon([(.02,-.105),(l-.16,-.105),(l,0),(l-.16,.105),(.02,.105)]);w=.09 if s>0 else -.09
        platte(M,g,b_,w-.02,w+.02,'planken',(.42,.24,.17) if s>0 else (.24,.30,.22),raster=.6);schrift(M,F(g.o+g.w*(w+.02),g.u,UP),t,(l-.02)/2,0,.095,'putz',cr,w=0,d=.005);schrift(M,F(g.o+g.w*(w-.02),-g.u,UP),t,-(l-.02)/2,0,.095,'putz',cr,w=0,d=.005)
def gebietstafel(M,f,titel,zeile,b=1.95):      # Holztafel zwischen zwei Pfosten mit Warndreieck: hier leben wilde Stoffmon
    cr=(1.5,1.38,1.08);ho=(.80,.62,.48);[(M.balken(f.p(s*(b/2+.07),-.3,0),f.p(s*(b/2+.07),2.06,0),.13,.13,tint=ho),M.dreh(f.p(s*(b/2+.07),-.05,0),[(.20,0),(.16,.12),(.07,.17)],9,'bruch',(1,1,1))) for s in (-1,1)]
    M.kasten(f,-b/2,b/2,.98,1.86,-.03,.03,'planken',(.46,.33,.25),fase=.008,teil=.7);[M.balken(f.p(-b/2-.2,v,0),f.p(b/2+.2,v,0),.075,.09,tint=ho) for v in (.95,1.89)]
    warnschild(M,f.ab(0,0,.03),-b/2+.39,1.20,lambda M,q:(M.flaeche(q,Polygon([(-.030,.13),(.030,.13),(.042,.36),(-.042,.36)]),'putz',(.03,.03,.03),raster=9,w=.004),M.flaeche(q,kreis(0,.065,.038),'putz',(.03,.03,.03),raster=9,w=.004)),s=.52);u=.30
    schrift(M,f,titel,u,1.61,min(.165,1.18/breite(titel,weit=.10)),'putz',(1.75,1.32,.50),w=.03,d=.012,weit=.10);[schrift(M,f,t,u,1.36-i*.17,.088,'putz',cr,w=.03,d=.005) for i,t in enumerate(zeile)]
# ---------- Marktplatz ----------
def scheibe(M,c,r,layer,ton,extra=0,n=24):M.add([c]+[c+v3(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]+[(math.cos(a)*r,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),layer,ton,extra=extra)
