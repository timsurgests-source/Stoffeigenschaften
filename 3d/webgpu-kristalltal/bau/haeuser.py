# Bausteine fuer Haeuser: Fenster, Tueren, Waende, verschneite Daecher, Gauben, Schornsteine und der allgemeine Haustyp haus()
from netz import *
from schnee import schneesattel,schneeplatte,leiste,UP,ZAPFEN
from shapely.ops import unary_union
from scipy.spatial import Voronoi
WEISS=(1.75,1.72,1.62);GRUEN=(.34,.55,.42);BLAU=(.30,.48,.68);ROT=(.85,.26,.20);DUNKEL=(.55,.5,.46)
TUFF=np.array((1.04,1.02,.99));HOLZ=np.array((.50,.41,.35));CREME=(1.12,1.0,.80);SAND=(1.16,.90,.58);GRAU=(.92,.92,.88);SOCKEL=np.array((.86,.85,.84));KAESTEN=[]                       # Blumenkaesten: baeume.py steckt Tannengruen mit roten Beeren hinein
def seiten(B,b,t):                     # Rahmen fuer Sued-, Nord-, Rueckseite zum Frontrahmen B
    return F(B.p(b,0,0),-B.w,B.v),F(B.p(0,0,-t),B.w,B.v),F(B.p(b,0,-t),-B.u,B.v)
def fenster(M,f,u,v0,b,h,stich=None,tiefe=.17,farbe=WEISS,spr=(2,3),bank='quader',laden=None,licht=None,rahm=.065):
    o=bogen(u,v0,b,h,stich);i=o.buffer(-rahm,join_style=2);k=int(M.rng.integers(20,245)) if licht is None else licht
    ring=o.difference(i);M.flaeche(f,ring,'lack',farbe,raster=3,w=-tiefe+.045);M.leibung(f,i,-tiefe+.045,-tiefe,'lack',np.array(farbe)*.8,teil=9)
    M.flaeche(f,i,'putz',(k/128.,M.rng.random()*2,M.rng.random()*2),raster=3,w=-tiefe,extra=GLAS)
    x0,y0,x1,y1=i.bounds
    for n in range(1,spr[0]):x=x0+(x1-x0)*n/spr[0];M.kasten(f,x-.024,x+.024,y0,(y1 if not stich else y1-.02),-tiefe,-tiefe+.05,'lack',farbe,ohne='wvV',quer=True)
    for n in range(1,spr[1]):y=y0+(h-2*rahm if not stich else h-stich-rahm)*n/spr[1]*(1 if not stich else 1.12);M.kasten(f,x0,x1,y-.017,y+.017,-tiefe,-tiefe+.038,'lack',farbe,ohne='wuU')
    if bank:M.kasten(f,u-b/2-.09,u+b/2+.09,v0-.10,v0+.012,-tiefe,.075,bank,(.95,.93,.9),fase=.012,ohne='w');M.trocken or leiste(M,f.p(u-b/2-.07,v0+.012,-.03),f.p(u+b/2+.07,v0+.012,-.03),.20,M.rng.uniform(.05,.09),quer=f.w,seg=.6)
    if laden is not None:
        for sg in (-1,1):
            c=u+sg*(b/2+b*.25+.03);M.kasten(f,c-b*.25,c+b*.25,v0+.02,v0+h-(stich or 0)*.6,.012,.05,'lack',laden,fase=.006,ohne='w')
            for q in (.2,.8):M.kasten(f,c-b*.23,c+b*.23,v0+h*q-.045,v0+h*q+.045,.05,.068,'lack',np.array(laden)*.85,ohne='w')
def bogenring(M,f,u,v0,b,h,stich,layer,tint,breite=.24,vor=.022): # stehende Ziegel ueber der Oeffnung
    r=(b*b/4+stich*stich)/(2*stich);k=v0+h-r;w=math.asin(min(1,b/2/r));w=w if stich<=b/2+1e-6 else math.pi-w;n=max(5,round(2*w*r/.28))
    P=[];U=[];I=[]
    for i in range(n+1):
        t=-w+2*w*i/n
        for q,rr in enumerate((r,r+breite)):P.append(f.p(u+math.sin(t)*rr,k+math.cos(t)*rr,vor));U.append((q*breite,t*(r+breite/2)))
        if i<n:a=2*i;I+=[a,a+2,a+3,a,a+3,a+1]
    M.add(P,f.w,U,I,layer,tint)
    for i in range(n):
        t0,t1=-w+2*w*i/n,-w+2*w*(i+1)/n;R=r+breite;q=lambda t,ww,R=R:f.p(u+math.sin(t)*R,k+math.cos(t)*R,ww);M.quad(q(t0,vor),q(t1,vor),q(t1,0),q(t0,0),layer,tint)
def tuer(M,f,u,v0,b,h,stich,tiefe=.32,layer='planken',tint=(1,1,1),zwei=True,rahmen='quader',beschlag=True):
    o=bogen(u,v0,b,h,stich,12);M.flaeche(f,o,layer,tint,raster=1.2,w=-tiefe)
    if zwei:M.kasten(f,u-.03,u+.03,v0,v0+h-.05,-tiefe,-tiefe+.05,layer,np.array(tint)*.7,ohne='w')
    if beschlag:
        for sg in ((-1,1) if zwei else (-1,)):
            for q in (.22,.68):M.kasten(f,min(u+sg*b*.47,u+sg*b*.08),max(u+sg*b*.47,u+sg*b*.08),v0+h*q-.035,v0+h*q+.035,-tiefe,-tiefe+.02,'eisen',(.55,.55,.6),ohne='w')
        M.dreh(f.p(u+(.12 if zwei else b*.36),v0+1.05,-tiefe),[(0.05,0),(.05,.03),(.02,.05)],8,'eisen',(.8,.75,.6),achse=f.w)
    M.kasten(f,u-b/2-.18,u+b/2+.18,v0-.16,v0+.012,-tiefe,.34,'quader',(.9,.9,.9),fase=.02,ohne='w')
def anker(M,f,u,v,g=.32):
    for a in (.9,-.9):d=np.array([math.cos(a),math.sin(a)])*g;M.balken(f.p(u-d[0],v-d[1],.025),f.p(u+d[0],v+d[1],.025),.045,.03,hoch=f.w,layer='eisen',tint=(.45,.45,.5),fase=0)
def dach(M,o,u,v,poly,layer,tint=(1,1,1),raster=1.2,off=None):
    f=F(o,u,v);x0,y0,_,_=poly.bounds;M.flaeche(f,poly,layer,tint,raster=raster,off=off if off is not None else tuple(M.rng.random(2)*3));return f
SCHLOTE=[]
def schornstein(M,p,h,b=.62,t=.62,layer='ziegel',tint=(.9,.85,.85)):
    SCHLOTE.append([round(float(v),2) for v in (*(np.asarray(p,float)+np.array([0,h+.4,0])),b)])
    f=F(p,(0,0,1),(0,1,0));M.kasten(f,-b/2,b/2,-1.4,h,-t/2,t/2,layer,tint,teil=1.);M.kasten(f,-b/2-.07,b/2+.07,h-.32,h-.14,-t/2-.07,t/2+.07,layer,tint,fase=.015);M.kasten(f,-b/2-.04,b/2+.04,h,h+.07,-t/2-.04,t/2+.04,'quader',(.7,.7,.7),fase=.015)
    for s in (-.15,.15):M.dreh(f.p(s,h+.06),[(.1,0),(.085,.34)],10,'ziegel',(1,.9,.85))

def gewaende(M,f,u,v0,b,h,stich=None,br=.15,vor=.04,ton=TUFF,schluss=False):   # Einfassung einer Oeffnung aus hellem Tuffstein
    p=bogen(u,v0,b,h,stich,8);a=bogen(u,v0,b+2*br,h+br,stich*(b+2*br)/b if stich else None,8);r=a.difference(p.union(Box(u-b/2,v0-1,u+b/2,v0+.01)));un=[lambda m,d:m[1]<v0+.005];o=tuple(M.rng.random(2)*3)
    M.flaeche(f,r,'quader',ton,raster=.6,w=vor,off=o);M.leibung(f,a,vor,0,'quader',ton,aussen=True,offen=un,teil=9);M.leibung(f,p,vor,0,'quader',ton,offen=un,teil=9)
    if schluss:k=v0+h;M.kasten(f,u-.13,u+.13,k-.04,k+br+.12,0,vor+.05,'quader',ton*1.05,fase=.015,ohne='w')
def mauer_wand(M,f,W,v0,v1,oe,layer='bruch',ton=(1,1,1),raster=1.1,tief=.30,einf=True): # Mauer mit Oeffnungen dict(u,v,b,h,s)
    lo=[bogen(o['u'],o['v'],o['b'],o['h'],o.get('s'),8) for o in oe];w=v0 if hasattr(v0,'geom_type') else Box(0,v0,W,v1)
    M.flaeche(f,w.difference(unary_union(lo)) if lo else w,layer,ton,raster=raster,off=M.off)
    for o,p in zip(oe,lo):
        M.leibung(f,p,0,-tief,layer,np.array(ton)*.9)
        if einf and o.get('einf',1):gewaende(M,f,o['u'],o['v'],o['b'],o['h'],o.get('s'),schluss=bool(o.get('s')) and o['b']>1.3)
def ecken(M,f,W,v0,v1,links=1,rechts=1,fein=True):   # Eckquader aus Tuff, abwechselnd lang und kurz. 1 = Stein geht um die freie Ecke und wird nur einmal gebaut, 2 = hier schliesst etwas an
    g=F(f.p(W,0,0),-f.w,f.v);y=v0;i=0;E=[(an,q,an==2 or M.neu(q.p(0,v0))) for an,q in ((links,f),(rechts,g)) if an]
    while y<v1-.12:
        h=min(.37,v1-y);l,k=(.52,.29) if i%2 else (.29,.52);t=TUFF*M.rng.uniform(.88,1.06)
        for an,q,neu in E:
            if not neu:M.rng.random(2);continue          # Zufallsfolge bleibt wie beim Bauen
            (a,b),(c,d),oh=((-.03,l),(-k,.03),'') if an==1 else ((.012,l),(-.02,.03),'w') if q is f else ((-.03,.02),(-k,-.012),'U');M.kasten(q,a,b,y+.007,y+h-.007,c,d,'quader',t,ohne=oh,fase=.012 if fein else 0)
        y+=h;i+=1
def fachwand(M,f,W,v0,v1,farbe,holz,fe='auto',n=None,laden=None,kreuz=True,fein=True,spr=(2,3),grund='putz',licht=None):   # Fachwerkwand mit Fenstern in den Feldern fe
    n=n or max(3,round(W/1.2));X=[.09+(W-.18)*i/n for i in range(n+1)]
    if isinstance(fe,str):fe=[j for j in range(n) if (j%2==(n//2)%2 or n<5) and 0<j<n-1] or [n//2]
    br,vs=v0+.92,v1-.26;wo=[Box(X[j]+.08,br+.05,X[j+1]-.08,vs-.05) for j in fe];w=Box(0,v0,W,v1);M.flaeche(f,w.difference(unary_union(wo)) if wo else w,grund,farbe,raster=1.05,off=M.off)
    B=lambda p,q,s=.16,t=.13,oh='w':M.balken(f.p(p[0],p[1],0),f.p(q[0],q[1],0),s,t,hoch=f.w,tint=holz,fase=.010 if fein else 0,ohne=oh)
    B((-.01,v0+.1),(W+.01,v0+.1),.20,.17);B((-.01,v1-.09),(W+.01,v1-.09),.18,.15)
    for x in X:B((x,v0+.19),(x,v1-.17),oh='wvV')
    for j in range(n):
        a,b=X[j]+.08,X[j+1]-.08
        if j in fe:
            fenster(M,f,(a+b)/2,br+.05,b-a,vs-br-.10,tiefe=.02,spr=spr,bank=None,laden=laden,licht=licht);B((a,br),(b,br),.10,.24,'wvV');B((a,vs),(b,vs),.10,.15,'wvV')
            if kreuz:B((a,v0+.2),(b,br-.05),.10,.11,'wvV');B((b,v0+.2),(a,br-.05),.10,.10,'wvV')
        elif j in (0,n-1):s=1 if j==0 else -1;p,q=(a,b) if s>0 else (b,a);B((p,v1-.2),(q,v0+.22),.14,.115,'wvV')
        else:B((a,(v0+v1)/2),(b,(v0+v1)/2),.13,.12,'wvV')
def giebelwand(M,f,Q,tr,gi,walm=0,art='fach',farbe=CREME,holz=HOLZ,frei=1,fenst=True):   # Dreieck ueber der Traufe, mit Kruppelwalm oben gekappt
    hk=gi*(1-walm);x=hk/gi*Q/2;p=Polygon([(0,tr),(Q,tr),(Q-x,tr+hk),(x,tr+hk)]) if walm else Polygon([(0,tr),(Q,tr),(Q/2,tr+gi)]);H=lambda u:tr+min(hk,gi*(1-abs(u-Q/2)/(Q/2)))
    fl=[]
    if fenst and gi>2.6:fl=[(Q/2-.52,tr+.62,.82,1.15),(Q/2+.52,tr+.62,.82,1.15)] if Q>6 else [(Q/2,tr+.55,.8,1.05)]
    if fenst and hk>4.7:fl.append((Q/2,tr+2.75,.62,.8))
    fl=[a for a in fl if H(a[0]-a[2]/2)>a[1]+a[3]+.12 and H(a[0]+a[2]/2)>a[1]+a[3]+.12];lo=[bogen(*a) for a in fl]
    lay,t={'fach':('putz',np.array(farbe)),'bretter':('planken',np.array((.70,.58,.50))),'stein':('bruch',np.array((1.,1.,1.))),'ziegel':('ziegel',np.array((1.,.96,.94)))}[art]
    M.flaeche(f,p.difference(unary_union(lo)) if lo else p,lay,t,raster=1.05,off=M.off)
    for a,q in zip(fl,lo):
        fenster(M,f,*a,tiefe=.03 if art in('fach','bretter') else .18,spr=(2,2),bank=None if art in('fach','bretter') else 'quader')
        if art in('stein','ziegel'):M.leibung(f,q,0,-.3,lay,t*.9);gewaende(M,f,*a)
    if not frei or art in ('stein','ziegel'):return
    B=lambda p,q,s=.15,t=.13,oh='w':M.balken(f.p(p[0],p[1],0),f.p(q[0],q[1],0),s,t,hoch=f.w,tint=holz,ohne=oh);B((0,tr+.1),(Q,tr+.1),.2,.17)
    if art=='bretter':
        for a in fl:
            for s in (-1,1):B((a[0]+s*(a[2]/2+.05),a[1]-.06),(a[0]+s*(a[2]/2+.05),a[1]+a[3]+.06),.1,.09)
        return
    yk=[y for y in (tr+.50,tr+1.95,tr+3.4) if y<tr+hk-.35]
    for y in yk:q=(1-(y-tr)/gi)*Q/2;B((Q/2-q,y),(Q/2+q,y),.14,.14)
    if walm:B((x,tr+hk-.06),(Q-x,tr+hk-.06),.14,.15)
    n=max(3,round(Q/1.05))
    for i in range(1,n):
        u=Q*i/n
        if H(u)>tr+.6 and not any(a[0]-a[2]/2-.02<u<a[0]+a[2]/2+.02 for a in fl):B((u,tr+.19),(u,H(u)-.06),.12,.12,'wvV')
    for a in fl:
        for s in (-1,1):B((a[0]+s*(a[2]/2+.06),a[1]-.08),(a[0]+s*(a[2]/2+.06),min(a[1]+a[3]+.1,H(a[0]+s*(a[2]/2+.06)))),.12,.13,'wvV')
    for s in (-1,1):
        if Q>5:B((Q/2+s*Q*.43,tr+.2),(Q/2+s*Q*.24,H(Q/2+s*Q*.27)-.1),.12,.115,'wvV')
def flaechig(M,o,a,vv,pts,layer,ton,raster=1.1,off=None,w=0.,nur=False):     # Dachflaeche aus Punkten (laengs a, hangauf vv), Aussenseite zeigt immer nach oben; sg = Vorzeichen der u-Achse
    f=F(o,a,vv);sg=1
    if f.w[1]<0:f=F(o,-np.asarray(a,float),vv);sg=-1
    f.o=f.o+f.w*w;f.sg=sg;nur or M.flaeche(f,Polygon([(sg*x,y) for x,y in pts]).buffer(0),layer,ton,raster=raster,off=tuple(M.rng.random(2)*3) if off is None else off);return f      # nur = nur der Rahmen: unter einer geschlossenen Schneedecke sieht man keine Ziegel
def satteldach(M,o,a,c,L,Q,gi,layer='schiefer',ton=(1,1,1),ue=.55,og=(.45,.45),walm=(0,0),holz=HOLZ,sparren=(1,1),dick=.12,raster=1.1,first=True,schnee=.34,maske=None,ras=1.2,eis=1.):
    # o = Ecke auf Traufhoehe, a = Firstrichtung (Laenge L), c = quer dazu (Breite Q); walm = Anteil der Giebelhoehe, der abgewalmt ist (Anfang, Ende)
    o,a,c=(np.asarray(q,float) for q in (o,a,c));schnee=0 if M.trocken else schnee;raster,first=(raster,first) if not schnee or maske else (4.,False);schnee and schneesattel(M,o,a,c,L,Q,gi,ue,og,walm,dick,schnee,ras,maske=maske,eis=eis);sl=math.hypot(Q/2,gi);co,si=Q/2/sl,gi/sl;ta=gi/(Q/2);aus=[];ton=np.array(ton,float);og=tuple(ue*co if w>=1 else g for w,g in zip(walm,og));y0=[(gi*(1-w)-g*ta)/si if w else sl for w,g in zip(walm,og)];dk=[w*Q/2 if w else -g for w,g in zip(walm,og)]
    for s in (0,1):
        cc=c if s==0 else -c;e=o if s==0 else o+c*Q;vv=cc*co+UP*si;p=[(-og[0],-ue),(L+og[1],-ue),(L+og[1],y0[1]),(L-dk[1],sl),(dk[0],sl),(-og[0],y0[0])];p=[q for i,q in enumerate(p) if q!=p[i-1]]
        f=flaechig(M,e,a,vv,p,layer,ton,raster=raster,w=dick,nur=schnee and not maske);sg=f.sg;M.flaeche(f,Polygon([(sg*x,y) for x,y in p]).buffer(0),'planken',(.50,.43,.38),raster=2.4,w=-dick,rueck=True);K=lambda x0,x1,*r,**k:M.kasten(f,min(sg*x0,sg*x1),max(sg*x0,sg*x1),*r,**k)
        for x,y1,r in ((-og[0],y0[0],-1),(L+og[1],y0[1],1)):y1>-ue+.05 and K(x-r*.008*s,x+r*(.045+.012*s),-ue-.02,y1,-dick-.13,.035,'balken',holz*1.05,teil=2.5)
        K(-og[0],L+og[1],-ue-.035,-ue,-dick-.02,-.01,'balken',holz,ohne='V',quer=True)
        if sparren[s]:
            n=max(3,round((L+og[0]+og[1])/.85))
            for i in range(n+1):
                x=-og[0]+.08+(L+og[0]+og[1]-.16)*i/n
                if (walm[0]<1 or x>-og[0]+(ue+.3)*co) and (walm[1]<1 or x<L+og[1]-(ue+.3)*co):M.balken(f.p(sg*x,-ue+.03,-dick-.06),f.p(sg*x,.22,-dick-.06),.09,.13,hoch=f.w,tint=holz,fase=0,ohne='WV')
        aus.append(f)
    fi=lambda x,h=.05:o+c*Q/2+a*x+UP*(gi+dick/co*1.0+h);rn=max(4,round((L-dk[0]-dk[1])/.36))
    if first:M.rohr([fi(dk[0]+(L-dk[1]-dk[0])*i/rn,-.02) for i in range(rn+1)],[.125+.016*(i%2) for i in range(rn+1)],layer if layer!='schindel' else 'schindel',ton*.92,n=8)
    for k in (0,1):
        if not walm[k]:continue
        A=aus[0].p(aus[0].sg*(-og[0] if k==0 else L+og[1]),y0[k]);C=aus[1].p(aus[1].sg*(-og[0] if k==0 else L+og[1]),y0[k]);D=fi(dk[0] if k==0 else L-dk[1],-.05);u=ein(C-A);W=np.linalg.norm(C-A);mi=(A+C)/2;vv=ein(D-mi);hh=np.linalg.norm(D-mi)
        ex=.25 if y0[k]>-ue+.05 else 0;f=flaechig(M,mi,u,vv,[(-W/2,-ex),(W/2,-ex),(W/2,0),(0,hh),(-W/2,0)] if ex else [(-W/2,0),(W/2,0),(0,hh)],layer,ton,raster=.9,nur=schnee and not maske);M.flaeche(f,Polygon([(-W/2,-ex),(W/2,-ex),(0,hh)]),'planken',(.5,.43,.38),raster=2.4,w=-dick,rueck=True);M.kasten(f,-W/2,W/2,-ex-.04,-ex,-dick,-.01,'balken',holz,ohne='V',quer=True)
        for z in (A,C) if first else ():m=6;M.rohr([z-(D-z)*.004+UP*.03]+[z*(1-i/m)+D*i/m+UP*.03 for i in range(m+1)],[.004]+[.095+.014*(i%2) for i in range(m+1)],layer,ton*.92,n=7)
    return aus
def gaube(M,f,s,v,b=1.3,h=1.42,gh=.58,layer='schiefer',ton=(1,1,1),farbe=CREME,holz=HOLZ,licht=None):  # Giebelgaube auf der Dachflaeche f; s = Ort laengs, v = hangauf
    hz=math.hypot(f.v[0],f.v[2]);ta=f.v[1]/hz;d1,d2=h/ta,(h+gh)/ta;q=F(f.p(f.sg*s-b/2,v,0),f.u,UP);fe=Box(.17,.44,b-.17,h-.12);M.flaeche(q,Polygon([(0,-.1),(b,-.1),(b,h),(b/2,h+gh),(0,h)]).difference(fe),'putz',farbe,raster=1.,off=M.off);fenster(M,q,b/2,.44,b-.34,h-.56,tiefe=.03,spr=(2,2),bank=None,licht=licht)
    B=lambda x0,y0,x1,y1,d=.12:M.balken(q.p(x0,y0,0),q.p(x1,y1,0),.12,d,hoch=q.w,tint=holz,ohne='w');B(.05,-.05,.05,h);B(b-.05,-.05,b-.05,h);B(-.005,h-.02,b+.005,h-.02,.14);B(-.005,.38,b+.005,.38,.14)
    for x,r in ((0,0),(b,1)):P=[q.p(x,-.05,0),q.p(x,h,0),q.p(x,h,-d1),q.p(x,-.05,.05/ta)];P=[P[0],P[1],P[2]];P=P if r==0 else P[::-1];n=ein(np.cross(P[1]-P[0],P[2]-P[0]));M.add(P,n,[(0,0),(0,-h),(d1,-h)] if r==0 else [(d1,-h),(0,-h),(0,0)],[0,1,2],'schindel',(.95,.9,.86))
    sl=math.hypot(b/2,gh);og,ue=.20,.15
    for r in (-1,1):
        vv=ein(UP*gh-q.u*r*b/2);e=q.p(b/2+r*b/2,h,og);hu=h-ue*gh/sl;g=flaechig(M,e,-q.w,vv,[(0,-ue),(og+hu/ta,-ue),(og+d2,sl),(0,sl)],layer,ton,raster=.8,w=.06);M.flaeche(g,Polygon([(g.sg*x,y) for x,y in ((0,-ue),(og+hu/ta,-ue),(og+d2,sl),(0,sl))]),'planken',(.5,.43,.38),raster=2,w=-.06,rueck=True);x=(0,.035) if g.sg>0 else (-.035,0);M.kasten(g,x[0]-.02,x[1],-ue,sl,-.13,.025,'balken',holz*1.05);z=sorted((g.sg*(-.02),g.sg*(og+hu/ta)));M.kasten(g,*z,-ue-.03,-ue+.004,-.10,.004,'balken',holz,quer=True)
    M.trocken or schneesattel(M,q.p(0,h,0),-q.w,q.u,d2,b,gh,ue,(og,.0),(0,0),.07,.21,.5,9.,eis=.55)
def laube(M,f,u0,u1,v,tief=1.05,holz=HOLZ,ton=None,stuetz=0):      # Holzbalkon mit Bruestung aus Brettern; stuetz = Pfosten bis auf diese Hoehe hinunter
    L=u1-u0;ton=np.array((1.0,.86,.74)) if ton is None else np.array(ton);M.kasten(f,u0,u1,v-.06,v,.02,tief,'planken_grau',(.9,.82,.75),teil=1.4,quer=True)
    n=max(2,round(L/1.5))
    for i in range(n+1):
        u=u0+.07+(L-.14)*i/n;M.balken(f.p(u,v-.14,-.1),f.p(u,v-.14,tief+.1),.12,.16,tint=holz)
        if stuetz:M.balken(f.p(u,stuetz,tief-.06),f.p(u,v-.2,tief-.06),.14,.14,tint=holz) if i in (0,n) else None
        else:M.balken(f.p(u,v-.75,.02),f.p(u,v-.2,tief*.72),.10,.11,tint=holz)
        M.balken(f.p(u,v,tief-.06),f.p(u,v+1.0,tief-.06),.10,.10,tint=holz)
    M.balken(f.p(u0-.06,v+1.02,tief-.06),f.p(u1+.06,v+1.02,tief-.06),.12,.09,tint=holz*1.1);M.balken(f.p(u0,v+.12,tief-.06),f.p(u1,v+.12,tief-.06),.06,.09,tint=holz)
    M.trocken or leiste(M,f.p(u0-.05,v+1.065,tief-.06),f.p(u1+.05,v+1.065,tief-.06),.13,.09)
    k=round(L/.145)
    for i in range(k):a=u0+L*i/k;M.kasten(f,a+.012,a+L/k-.012,v+.10,v+.94,tief-.045,tief-.020,'planken',ton*M.rng.uniform(.88,1.08),ohne='vV')
    for u in (u0+.06,u1-.06):
        M.balken(f.p(u,v+1.02,.02),f.p(u,v+1.02,tief-.06),.10,.08,tint=holz*1.1);g=F(f.p(u,v,0),f.w,f.v)
        for i in range(max(3,round(tief/.15))):a=tief*i/max(3,round(tief/.15));M.kasten(g,a+.012,a+.135,.10,.94,-.012,.012,'planken',ton*M.rng.uniform(.88,1.08),ohne='vV')
def kasten_gruen(M,f,u,v,b=1.05,ton=(.80,.66,.54)):            # Kasten vor dem Fenster (oder am Balkon), v = Unterkante
    M.kasten(f,u-b/2,u+b/2,v,v+.17,.04,.24,'planken',ton,fase=.008,ohne='w');[KAESTEN.append([round(float(x),3) for x in f.p(u-b/2+b*(i+.5)/n,v+.15,.14)]+[round(math.degrees(math.atan2(f.w[0],f.w[2])),1)]) for n in (max(1,round(b/1.05)),) for i in range(n)]
def vordach(M,f,u,v,b=1.9,tief=.95,layer='schiefer',ton=(1,1,1),holz=HOLZ):  # kleines Pultdach ueber der Tuer
    vv=ein(UP*.42-f.w*tief);g=flaechig(M,f.p(u,v-.42,tief),f.u,vv,[(-b/2,-.08),(b/2,-.08),(b/2,math.hypot(tief,.42)),(-b/2,math.hypot(tief,.42))],layer,ton,raster=.8,w=.06);M.flaeche(g,Box(-b/2,-.08,b/2,math.hypot(tief,.42)),'planken',(.5,.43,.38),raster=2,w=-.06,rueck=True)
    for s in (-1,1):M.balken(f.p(u+s*(b/2-.12),v-1.05,.02),f.p(u+s*(b/2-.12),v-.50,tief-.1),.075,.10,tint=holz);M.balken(f.p(u+s*(b/2-.12),v-.48,0),f.p(u+s*(b/2-.12),v-.48,tief),.09,.10,tint=holz);M.balken(f.p(u+s*(b/2-.12),v-1.15,.03),f.p(u+s*(b/2-.12),v-.2,.03),.105,.105,tint=holz)
    M.kasten(g,-b/2-.03,b/2+.03,-.12,-.08,-.08,.0,'balken',holz,quer=True);M.trocken or (schneeplatte(M,f.p(u-b/2-.02,v-.42-.05+.05,tief+.09),f.u,vv,b+.04,math.hypot(tief,.42)+.10,.24,(1,1,1,0),.6,.8),ZAPFEN.append((f.p(u-b/2,v-.50,tief+.10),f.p(u+b/2,v-.50,tief+.10),.40,1.)))
def scheite(q,b,h,a):                                          # Querschnitte gespaltener Scheite, die ein Feld b x h dicht fuellen (Voronoi, am Rand gespiegelt)
    nx,ny=max(2,round(b/a)),max(2,round(h/a*1.08));P=np.array([((i+.5+(j%2-.5)*.45+q.uniform(-.30,.30))*b/nx,(j+.5+q.uniform(-.26,.26))*h/ny) for j in range(ny) for i in range(nx)])
    P=np.clip(P,(.03,.03),(b-.03,h-.03));V=Voronoi(np.concatenate([P,P*(-1,1),P*(1,-1),(2*b,0)+P*(-1,1),(0,2*h)+P*(1,-1)]));aus=[]
    for i in range(len(P)):
        e=V.vertices[V.regions[V.point_region[i]]];c=e.mean(0);e=e[np.argsort(np.arctan2(e[:,1]-c[1],e[:,0]-c[0]))];e=e[np.linalg.norm(e-np.roll(e,1,0),axis=1)>.022];d=e-c;l=np.linalg.norm(d,axis=1,keepdims=True)
        if len(e)>2:aus.append((c,c+d*np.maximum(.4,1-.007/l)))
    return aus
def scheit(M,f,c,e,w0,w1,ton,rinde):                           # ein Holz: vorn das Hirnholz (zum Kern hin dunkler), rundum Rinde oder Spaltflaeche
    n=len(e);q=M.rng;k=q.uniform(0,2*math.pi);d=(e-c)@np.array((math.cos(k),math.sin(k)));g=np.clip(.92+.30*d/max(abs(d).max(),.01),.6,1.2) if not rinde==2 else np.full(n,1.12);o=q.random(2)*3
    M.add([f.p(*c,w1)]+[f.p(*p,w1) for p in e],f.w,[o]+[o+(p-c)*.9 for p in e],[(0,i+1,(i+1)%n+1) for i in range(n)],'balken',np.array(ton)*np.r_[.92 if rinde<2 else .70,g][:,None])
    for i in range(n):M.quad(f.p(*e[(i+1)%n],w1),f.p(*e[i],w1),f.p(*e[i],w0),f.p(*e[(i+1)%n],w0),'balken',np.array((.62,.50,.42) if rinde else ton)*.5)
def holzstapel(M,f,u0,u1,h,tief=.42,r=.15,rund=False):         # Brennholz an der Wand: gespaltene Scheite; rund=True: Grubenholz
    q=M.rng;farbe=lambda:np.array((1.65,1.40,1.05))*q.uniform(.78,1.10)*(np.array((.84,.92,1.06)) if q.random()<.25 else 1)
    if rund:
        nx=round((u1-u0)/(2*r));y=r+.05;k=0
        while y<h:
            for i in range(nx-k%2):rr=r*q.uniform(.84,.985);c=np.array((u0+r*(1+k%2)+i*2*r,y));t=np.linspace(0,2*math.pi,9,endpoint=False)+q.random();scheit(M,f,c,c+rr*np.c_[np.cos(t),np.sin(t)]*q.uniform(.95,1.,(9,1)),.03,tief*q.uniform(.95,1.05),farbe(),2)
            y+=r*1.74;k+=1
    else:
        for c,e in scheite(q,u1-u0,h,r):scheit(M,f,c+(u0,.06),e+(u0,.06),.03,tief*q.uniform(.90,1.10),farbe(),int(q.random()<.4))
    for u in (u0-.06,u1+.06):M.balken(f.p(u,-.1,tief*.5),f.p(u,h+.18,tief*.5),.09,.09,tint=HOLZ*1.3)
    g=F(f.p(u0-.22,h+.12,tief+.22),f.u,ein(UP*.16-f.w*(tief+.24)));M.kasten(g,0,u1-u0+.44,0,tief+.28,-.03,.0,'schindel',(1,.95,.9))
def haus(M,B,b,t,eg=3.05,og=2.65,ng=1,gi=4.4,first='w',unten='bruch',uton=(1,1,1),oben='fach',giebel='fach',farbe=CREME,holz=None,dachart='schiefer',dachton=None,laden=None,frei=(1,1,1),kragen=.28,walm=(0,0),
         gauben=(0,0),schlote=1,tuer_u=.5,tuer_ton=None,laden_eg=0,lauben=None,vor=1,fenster_eg=None,licht=None,nischen=(),og1=None,offen=(),dach_=None,fenst=True):
    # B = Rahmen der Front; frei = (links, rechts, hinten) sichtbar; first w = Giebel zur Strasse, u = Traufe zur Strasse; laden_eg = grosse Ladenfenster; offen = Boegen ohne Glas (u, v0, b, h, stich) zum Hineingehen oder Hineinsehen, dann keine Tuer; dach_ = weitere Angaben fuer satteldach
    r=M.rng;M.off=tuple(r.random(2)*4);holz=HOLZ*r.uniform(.8,1.15) if holz is None else np.array(holz);laden=[GRUEN,ROT,BLAU,DUNKEL][int(r.integers(4))] if laden is None else laden;dachton=np.array((1,1,1))*r.uniform(.86,1.10) if dachton is None else np.array(dachton);uton=np.array(uton,float);farbe=np.array(farbe)
    S,N_,R=seiten(B,b,t);tu=b*tuer_u;oe=[dict(u=tu,v=.16,b=1.14,h=2.22,s=.16)];W=[]
    if offen and fenster_eg is None:W=[]
    elif fenster_eg is None:
        n=max(2,round(b/(3.1 if laden_eg else 2.35)));W=[b*(i+.5)/n for i in range(n)];W=[u for u in W if abs(u-tu)>(1.85 if laden_eg else 1.35)]
    else:W=[b*q for q in fenster_eg]
    fw,fh=(1.85,1.62) if laden_eg else (.98,1.32);oe+=[dict(u=u,v=.92,b=fw,h=fh,s=.14 if not laden_eg else .22) for u in W]+[dict(u=u,v=v,b=nb,h=nh,s=.22) for u,v,nb,nh in nischen]
    if offen:
        lo=[bogen(*o,12) for o in offen];fe=[(u,1.0,1.15,1.65,.2) for u in W]+[(u,v,nb,nh,.22) for u,v,nb,nh in nischen];lf=[bogen(*o,8) for o in fe];M.flaeche(B,Box(0,-.6,b,eg).difference(unary_union(lo+lf)),unten,uton,raster=.8,off=M.off);[M.leibung(B,p,0,-.40,unten,uton*.94) for p in lo]
        for o,p in zip(fe,lf):M.leibung(B,p,0,-.3,unten,uton*.9);gewaende(M,B,*o)
        for o in fe[:len(W)]:fenster(M,B,*o,spr=(3,4),laden=laden,licht=licht)
    else:
        mauer_wand(M,B,b,-.6,eg,oe,unten,uton);tuer(M,B,tu,.16,1.14,2.22,.16,tiefe=.24,layer='lack',tint=laden if tuer_ton is None else tuer_ton,zwei=False)
        for u in W:fenster(M,B,u,.92,fw,fh,.14 if not laden_eg else .22,spr=(4,2) if laden_eg else (2,3),laden=None if laden_eg else laden,licht=licht)
        if vor:vordach(M,B,tu,3.02 if eg>3 else 2.9,layer=dachart,ton=dachton,holz=holz)
    for f,w,an in ((N_,t,frei[0]),(S,t,frei[1]),(R,b,frei[2])):
        n=max(2,round(w/2.7));q=[dict(u=w*(i+.5)/n,v=.98,b=.9,h=1.2,s=.13) for i in range(n)] if an else [];mauer_wand(M,f,w,-.6,eg,q,unten,uton,raster=1.2 if an else 2.2)
        for o in q:fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,2),laden=laden if r.random()<.55 else None)
    l_,r_,h_=(1 if q else 2 for q in frei);rand=((l_,r_),(h_,1),(1,h_),(r_,l_))      # Ecken links und rechts an Front, linker Seite, rechter Seite, Rueckseite: 2 = Nachbar
    for (f,w,an),(li,re) in zip(((B,b,1),(N_,t,frei[0]),(S,t,frei[1]),(R,b,frei[2])),rand):
        if an:
            ecken(M,f,w,.36,eg-.05,li,re,fein=f is B);x0,x1=-.03 if li<2 else .012,w+.03 if re<2 else w-.012;gr=[x0]
            if f is B:
                for o in sorted(offen):gr+=[o[0]-o[2]/2-.012,o[0]+o[2]/2+.012] if o[1]<.36 else []
            gr.append(x1);[M.kasten(f,p,q,-.7,.36,-.05,.075,'bruch',SOCKEL*(1. if unten=='bruch' else .9),fase=.02 if f is B else 0,ohne='wv',teil=1.5) for p,q in zip(gr[::2],gr[1::2])]
    k=kragen if oben=='fach' else 0;C=B.ab(0,0,k);T=t+k;S,N_,R=seiten(C,b,T);tr=eg+og*ng
    if k:
        n=max(3,round(b/.95))
        for i in range(n+1):x=.09+(b-.18)*i/n;M.balken(C.p(x,eg-.10,-k-.25),C.p(x,eg-.10,.07),.15,.19,tint=holz);M.balken(C.p(x,eg-.58,-k+.02),C.p(x,eg-.18,-.05),.11,.11,tint=holz)
        M.quad(C.p(0,eg-.005,-k-.1),C.p(b,eg-.005,-k-.1),C.p(b,eg-.005,0),C.p(0,eg-.005,0),'planken',(.5,.43,.38))
    for g_ in range(ng):
        v0,v1=eg+og*g_,eg+og*(g_+1)
        for (f,w,an),(li,re) in zip(((C,b,1),(N_,T,frei[0]),(S,T,frei[1]),(R,b,frei[2])),rand):
            if oben=='fach':
                if an:fachwand(M,f,w,v0,v1,farbe,holz,laden=laden if f is C and r.random()<.7 else None,fein=f is C,kreuz=an and w<13,licht=licht if f is C else None)
                else:M.flaeche(f,Box(0,v0,w,v1),'putz',farbe,raster=2.2,off=M.off)
            else:
                ho=oben in ('planken','blockholz');n=max(2,round(w/2.35));q=[dict(u=w*(i+.5)/n,v=v0+.75,b=.92,h=1.35,s=.13) for i in range(n)] if an else [];mauer_wand(M,f,w,v0,v1,q,oben,farbe if oben in('putz','putz_alt') else ((1.75,1.60,1.45) if oben=='blockholz' else (1.,.86,.75)) if ho else uton,raster=1.1 if an else 2.2,einf=not ho)
                for o in q:fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,3),laden=laden if oben!='ziegel' else None)
                if an and not ho:ecken(M,f,w,v0,v1,li,re,fein=f is C)
                if an and ho:[M.balken(f.p(x,v0,.0),f.p(x,v1,.0),.2,.12,tint=holz) for x in (.08,w-.08)];[M.balken(f.p(o['u']+k*(o['b']/2+.06),o['v']-.06,.01),f.p(o['u']+k*(o['b']/2+.06),o['v']+o['h'],.01),.10,.09,tint=holz) for o in q for k in (-1,1)];M.balken(f.p(0,v1-.1,.0),f.p(w,v1-.1,.0),.22,.12,tint=holz)
    if first=='w':gw=((C,b,1),(R,b,frei[2]));a,c,L,Q=-C.w,C.u,T,b
    else:gw=((N_,T,frei[0]),(S,T,frei[1]));a,c,L,Q=C.u,-C.w,b,T
    for i,((f,w,an),wa) in enumerate(zip(gw,walm)):(og1 is None or i) and giebelwand(M,f,w,tr,gi,wa,giebel,farbe,holz,an,fenst=fenst)
    fl=satteldach(M,C.p(0,tr,0),a,c,L,Q,gi,dachart,dachton,og=tuple(og1 if og1 is not None and i==0 else .48 if an else .12 for i,(_,_,an) in enumerate(gw)),walm=walm,holz=holz,**(dach_ or {}));sl=math.hypot(Q/2,gi)
    for i,n in enumerate(gauben):
        for j in range(n):gaube(M,fl[i],L*(j+.5)/n+(.35 if first=='w' else 0),sl*.24,layer=dachart,ton=dachton,farbe=farbe,holz=holz)
    for i in range(schlote):
        f=fl[i%2 if gauben[i%2]==0 else 1-i%2];s=L*(.30+.42*i+r.uniform(-.04,.04)) if schlote>1 else L*r.choice((.28,.72));schornstein(M,f.p(f.sg*s,sl*.70,-.1),sl*.3*gi/sl+1.25)
    if lauben:laube(M,C,lauben[0]*b,lauben[1]*b,eg+.02,holz=holz)
    return dict(C=C,T=T,tr=tr,first=tr+gi,fl=fl,tu=tu,eg=eg,dachton=dachton,holz=holz,laden=laden)
