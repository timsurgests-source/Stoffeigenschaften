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
# ---------- Backsteinhalle ----------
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
        M.kasten(f,-.05,w+.05,-.7,.9-.012*(i<2),-.05,.17,'bruch',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5) if an else None
    x=0
    for o in sorted(front,key=lambda o:o['u']):
        if o['v']<.9:M.kasten(B,x-.05 if x==0 else x,o['u']-o['b']/2-.16,-.7,.9,-.05,.17,'bruch',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5);x=o['u']+o['b']/2+.16
    M.kasten(B,x-(.05 if x==0 else 0),b+.05,-.7,.9,-.05,.17,'bruch',(.80,.80,.82),fase=.03,ohne='wv',teil=1.5)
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
# ---------- Apotheke (Front nach Osten) ----------
def flasche(M,p,r,h,c):M.dreh(p,[(0,0),(r,.0),(r*1.04,h*.08),(r,h*.58),(r*.36,h*.76),(r*.34,h*.92),(r*.48,h*.94),(r*.48,h),(0,h)],12,'putz',c,extra=LACK)
# ---------- Mauern, Treppen, Gelaender ----------
def balustrade(M,a,b,y,h=.95,pf=2.4,eisen=True):        # Pfeiler aus Tuff mit eisernem Gelaender
    A,C=v3(a[0],y,a[1]),v3(b[0],y,b[1]);L=np.linalg.norm(C-A);f=F(A,C-A,UP);n=max(1,round(L/pf))
    for i in range(n+1):
        u=L*i/n
        if M.neu(f.p(u,0),.3):M.kasten(f,u-.19,u+.19,0,h+.05,-.19,.19,'bruch',(.95,.95,.97),fase=.02,ohne='v',teil=.7);M.kasten(f,u-.25,u+.25,h+.05,h+.19,-.25,.25,'quader',TUFF,fase=.03)
        if i<n:
            u1=L*(i+1)/n;k=round((u1-u-.4)/.17)
            for v,r in ((.12,.018),(h-.02,.028)):M.rohr([f.p(u+.17,v,0),f.p(u1-.17,v,0)],r,'eisen',EIS,n=6)
            for j in range(k):x=u+.25+(u1-u-.5)*(j+.5)/k;M.rohr([f.p(x,.12,0),f.p(x,h-.02,0)],.0105,'eisen',EIS,n=4)

# ---------- Gaspruefstelle, Gasometer ----------
def ventilrad(M,f,u,v,w,r=.16,c=ROTL):      # Handrad (Achse f.w)
    o=f.p(u,v,w);M.rohr([o+f.u*math.cos(t)*r+f.v*math.sin(t)*r for t in np.linspace(0,2*math.pi,19)],.018,'stahl',c,n=6);[M.rohr([o,o+f.u*math.cos(t)*r+f.v*math.sin(t)*r],.012,'stahl',c,n=5) for t in np.arange(4)*math.pi/2+.4];M.rohr([o-f.w*.16,o+f.w*.02],.022,'eisen',EIS,n=6)
# ---------- Wasserwerk, Staumauer, Bruecke, Muehle ----------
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
# ---------- Stadttor ----------
# ---------- Marktplatz ----------
def brunnen(M,x,z,y):
    c=v3(x,y,z);n=8;M.dreh(c,[(2.35,-.4),(2.35,.14),(2.2,.18)],n,'quader',TUFF*.86,glatt=False,umf=15,deckel=True);M.dreh(c,[(1.85,.16),(1.85,.30),(1.72,.36),(1.72,.86),(1.88,.90),(1.90,1.02),(1.52,1.02),(1.52,.40)],n,'quader',TUFF,glatt=False,umf=12);M.add([c+v3(0,.42,0)]+[c+v3(math.cos(a)*1.55,.42,math.sin(a)*1.55) for a in np.linspace(0,2*math.pi,24,endpoint=False)],(0,1,0),[(0,0)]+[(math.cos(a)*1.5,math.sin(a)*1.5) for a in np.linspace(0,2*math.pi,24,endpoint=False)],sum([[0,(i+1)%24+1,i+1] for i in range(24)],[]),'kiesel',(.55,.56,.52))
    M.dreh(c,[(.42,.4),(.42,.62),(.30,.70),(.28,1.75),(.36,1.82),(.42,1.95),(.30,2.02)],8,'bruch',(.95,.95,.98),glatt=False,umf=2.4);M.dreh(c+UP*2.0,[(.16,0),(.30,.10),(.34,.28),(.20,.42),(.12,.46)],16,'kupfer',(1.0,.62,.42),extra=BLANK)
    aus=[]
    for i in range(4):a=math.pi/4+i*math.pi/2;d=v3(math.cos(a),0,math.sin(a));M.dreh(c+d*.26+UP*1.45,[(.13,0),(.13,.05),(.07,.09)],12,'kupfer',MESS,achse=d,extra=BLANK);M.rohr([c+d*.30+UP*1.45,c+d*.52+UP*1.50,c+d*.66+UP*1.44,c+d*.68+UP*1.38],.036,'kupfer',MESS,n=8,extra=BLANK);aus.append((c+d*.69+UP*1.36,d))
    return c,aus
def scheibe(M,c,r,layer,ton,extra=0,n=24):M.add([c]+[c+v3(math.cos(a)*r,0,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]+[(math.cos(a)*r,math.sin(a)*r) for a in np.linspace(0,2*math.pi,n,endpoint=False)],sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),layer,ton,extra=extra)
def litfass(M,x,y,z):                        # Anschlagsaeule
    M.dreh((x,y,z),[(.72,-.2),(.72,.22),(.62,.30),(.60,2.35),(.72,2.42),(.78,2.55),(.74,2.62)],24,'putz_alt',(.92,.86,.76),umf=3.9);M.dreh((x,y+2.58,z),[(.86,0),(.80,.12),(.50,.52),(.12,.74),(.10,.86),(.16,.96),(0,1.08)],24,'kupfer',(1,1,1))
