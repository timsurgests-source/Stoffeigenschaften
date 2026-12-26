# Rund um den Markt: Stahlbau (Gitterstaebe, Backstein zwischen Stahl), Foerderturm, Schachthalle, Maschinenhaus, Zechenhaus, Huettenlabor, Probierstube, Goldschmiede, Modell-Werkstatt, Museum
from wahrzeichen import *
import haeuser as hs,ausbau as au
STAHL=(.150,.225,.195);ROTST=(.44,.075,.050);GRAUST=(.23,.235,.24);SCHW=(.10,.10,.105);GOLDTON=(1.10,.74,.22)
BACK=(.98,.90,.88);STEIN=np.array((1.16,1.08,.96));PUTZE=dict(ocker=(1.24,.98,.58),creme=(1.26,1.16,.94),salbei=(.88,.98,.78),rosa=(1.18,.84,.68),rot=(1.02,.46,.33),weiss=(1.36,1.31,1.18),grau=(.98,.98,.94),blau=(.72,.86,.94))
GRUENL=(.13,.25,.18);BRAUN=np.array((.40,.30,.24));SCHIEF=(1.05,1.05,1.06);PATINA=(1.12,1.20,1.14)
# ---------- Stahlbau ----------
def stab(M,a,b,br=.10,ho=None,ton=STAHL,hoch=UP,layer='lack',ohne='vV'):M.balken(a,b,br,ho or br*.6,hoch=hoch,layer=layer,tint=ton,fase=0,ohne=ohne)
def profil(M,a,b,br,ho,hoch=UP,ton=STAHL,layer='lack',d=.05):           # Doppel-T-Traeger: hoch = Richtung des Stegs
    a,b=np.asarray(a,float),np.asarray(b,float);h=np.asarray(hoch,float);e=ein(b-a);h=ein(h-e*(h@e));[M.balken(a+h*s*(ho/2-d/2),b+h*s*(ho/2-d/2),br,d,hoch=h,layer=layer,tint=ton,fase=0) for s in (-1,1)];M.balken(a,b,d,ho-2*d,hoch=h,layer=layer,tint=np.asarray(ton)*.9,fase=0,ohne='vVwW')
def gitter(M,a,b,br,ho,hoch=UP,n=None,ton=STAHL,ecke=.13,st=.07,layer='lack',enden=True):   # Gitterstab: vier Eckprofile, auf jeder Seite Zickzack und Querstaebe
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;h=np.asarray(hoch,float);x=ein(np.cross(d,h));y=np.cross(x,d);E=[x*sx*br/2+y*sy*ho/2 for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))];n=n or max(2,round(L/max(br,ho)))
    for e in E:M.balken(a+e,b+e,ecke,ecke,hoch=y,layer=layer,tint=ton,fase=0,ohne='' if enden else 'vV')
    for k in range(4):
        p,q=E[k],E[(k+1)%4];nn=ein(p+q)
        for i in range(n+1):
            o=a+d*L*i/n
            if i in (0,n) or i%2==0:M.balken(o+p,o+q,st,st*.5,hoch=nn,layer=layer,tint=ton,fase=0,ohne='vV')
            if i<n:u=a+d*L*(i+1)/n;M.balken(o+(p if i%2 else q),u+(q if i%2 else p),st,st*.5,hoch=nn,layer=layer,tint=np.asarray(ton)*.95,fase=0,ohne='vV')
def kreuz(M,a,b,c,d,br=.10,ton=STAHL,hoch=(0,0,1)):stab(M,a,c,br,ton=ton,hoch=hoch);stab(M,b,d,br*.96,br*.5,ton=ton,hoch=hoch)   # Auskreuzung im Feld a b c d
def gelaender(M,P,h=1.05,ton=(.75,.52,.10),pf=1.6,layer='lack',knie=True,zu=False):  # Rohrgelaender entlang von Punkten
    P=[np.asarray(p,float) for p in P];P=P+[P[0]] if zu else P
    for k,(a,b) in enumerate(zip(P,P[1:])):
        L=np.linalg.norm(b-a);n=max(1,round(L/pf))
        for v in ((h,h*.52) if knie else (h,)):M.rohr([a+UP*v,b+UP*v],.024,layer,ton,n=5)
        for i in range(n+(k==len(P)-2 and not zu)):q=a+(b-a)*i/n;M.rohr([q,q+UP*h],.022,layer,ton,n=5)
def buehne(M,f,u0,u1,w0,w1,v=0.,ton=(.42,.42,.44),dick=.08,gel=None,seiten_='uUwW'):   # Gitterrost-Buehne mit Randtraeger und Gelaender
    M.kasten(f,u0,u1,v-dick,v,w0,w1,'planken_grau',ton,teil=1.6);[M.kasten(f,*r,'lack',STAHL) for r in ((u0-.04,u1+.04,v-.26,v-.01,w0-.05,w0),(u0-.04,u1+.04,v-.26,v-.01,w1,w1+.05))];[M.kasten(f,a,b,v-.262,v-.012,w0,w1,'lack',STAHL) for a,b in ((u0-.05,u0),(u1,u1+.05))]
    if gel is not None:
        S={'w':((u0,w0),(u1,w0)),'W':((u0,w1),(u1,w1)),'u':((u0,w0),(u0,w1)),'U':((u1,w0),(u1,w1))}
        for s in seiten_:a,b=S[s];gelaender(M,[f.p(a[0],v,a[1]),f.p(b[0],v,b[1])],ton=gel)
def leiter(M,a,b,vor,ton=(.40,.40,.42),korb=True):       # Steigleiter von a nach b, vor = Richtung weg von der Wand
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);v=ein(np.asarray(vor,float));x=ein(np.cross(d,v));L=np.linalg.norm(b-a);[M.balken(a+x*s*.22+v*.18,b+x*s*.22+v*.18,.05,.03,hoch=v,layer='eisen',tint=ton,fase=0) for s in (-1,1)]
    for i in range(int(L/.36)):q=a+d*(.2+i*.36)+v*.18;M.rohr([q-x*.22,q+x*.22],.013,'eisen',ton,n=4)
    for i in range(int(L/2.6)+1):q=a+d*min(L-.1,.4+i*2.6);[M.rohr([q+x*s*.22,q+x*s*.22+v*.18],.014,'eisen',ton,n=4) for s in (-1,1)]
    if korb:
        for i in range(max(0,int((L-2.4)/1.1))):q=a+d*(2.4+i*1.1)+v*.18;M.rohr([q+x*math.cos(t)*.34*-1+v*math.sin(t)*.62+x*(.22-.34)*-0 for t in np.linspace(0,math.pi,8)],.014,'eisen',ton,n=4)
        [M.rohr([a+d*2.4+v*.18+x*math.cos(t)*.34+v*math.sin(t)*.62,b+v*.18+x*math.cos(t)*.34+v*math.sin(t)*.62],.012,'eisen',ton,n=4) for t in (.7,math.pi/2,math.pi-.7)]
def eisenfach(M,f,W,v0,v1,nu,nv,fen=(),aus=(),ton=BACK,st=ROTST,br=.17,vor=.05,giebel=None,raster=1.25,licht=None,schraeg=(),fr=(.16,.18,.18),spr=None,sockel=True):
    # Backstein zwischen Stahlprofilen. Felder: Spalte i, Reihen j0..j1. fen = Fenster, aus = offen lassen (Tore), schraeg = Felder mit Strebe. giebel = Hoehe des Dreiecks ueber v1
    X=[W*i/nu for i in range(nu+1)];Y=[v0+(v1-v0)*j/nv for j in range(nv+1)];w=Polygon([(0,v0-.6),(W,v0-.6),(W,v1)]+([(W/2,v1+giebel)] if giebel else [])+[(0,v1)]);H=lambda u:v1+(giebel*(1-abs(u-W/2)/(W/2)) if giebel else 0)
    fe=[(Box(X[i]+br/2+.04,Y[j0]+br/2+.04,X[i+k]-br/2-.04,Y[j1+1]-br/2-.04),i,j0,j1) for i,j0,j1,k in [(*q,1)[:4] if len(q)==3 else q for q in fen]];of=[Box(X[i],Y[j0]-(.7 if j0==0 else 0),X[i+k],Y[j1+1]) for i,j0,j1,k in [(*q,1)[:4] if len(q)==3 else q for q in aus]];lo=unary_union([q[0] for q in fe]+of) if fe or of else None
    M.flaeche(f,w.difference(lo) if lo is not None else w,'ziegel',ton,raster=raster,off=M.off);k=lambda *a,**q:M.kasten(f,*a,'lack',st,ohne='w',**q);zu=lambda x,y:any(q.buffer(-.05).contains(__import__('shapely').geometry.Point(x,y)) for q in of+[q[0] for q in fe])
    for i,x in enumerate(X):                       # Stuetzen; in Toren und breiten Fenstern unterbrochen
        a=min(max(x,br/2),W-br/2);y=v0-.5
        for j in range(nv):
            if not zu(x,(Y[j]+Y[j+1])/2):k(a-br/2,a+br/2,Y[j] if j else v0-.5,Y[j+1],0,vor)
        if giebel and 0<i<nu:k(a-br/2,a+br/2,v1,H(x)-.12,0,vor)
    for j,y in enumerate(Y):
        if j==0:continue
        for i in range(nu):
            if not zu((X[i]+X[i+1])/2,y-.02) or any(abs(q.bounds[3]-y)<.01 and q.bounds[0]<=X[i]+.01 and q.bounds[2]>=X[i+1]-.01 for q in of):k(X[i],X[i+1],min(y,v1)-br/2-(br/2 if j==nv else 0),y+br/2-(br/2 if j==nv else 0),0,vor*.8)
    if giebel:
        for y in np.arange(v1+(v1-v0)/nv,v1+giebel-.5,(v1-v0)/nv):h=W/2*(1-(y-v1)/giebel);k(W/2-h,W/2+h,y-br/2,y+br/2,0,vor*.8)
        for s in (-1,1):M.balken(f.p(W/2+s*W/2,v1-.05,vor/2),f.p(W/2,v1+giebel-.05,vor/2),.24,vor*1.3,hoch=f.w,layer='lack',tint=st,fase=0,ohne='w')
    for i,j,r in schraeg:a,b=(X[i],Y[j]),(X[i+1],Y[j+1]);a,b=(a,b) if r>0 else ((X[i+1],Y[j]),(X[i],Y[j+1]));M.balken(f.p(*a,vor*.35),f.p(*b,vor*.35),br*.8,vor*.6,hoch=f.w,layer='lack',tint=st,fase=0,ohne='wvV')
    for q,i,j0,j1 in fe:
        x0,y0,x1,y1=q.bounds;s=spr or (max(2,round((x1-x0)/.62)),max(2,round((y1-y0)/.70)));fenster(M,f,(x0+x1)/2,y0,x1-x0,y1-y0,None,tiefe=.10,farbe=fr,spr=s,bank=None,licht=licht,rahm=.05);M.leibung(f,q,0,-.10,'lack',np.asarray(st)*.8,teil=9)
    if sockel:
        x=0
        for a,b in sorted((q.bounds[0],q.bounds[2]) for q in of if q.bounds[1]<v0)+[(W,W)]:
            if a-x>.1:M.kasten(f,x-(.05 if x==0 else 0),a+(.05 if a==W else 0),v0-.7,v0+.45,-.05,.11,'bruch',(.82,.82,.84),fase=.02,ohne='wv',teil=1.5)
            x=b
def schlaegel(M,f,u,v,s=1.,ton=GOLDTON,w=.03,d=.05,extra=BLANK,layer='kupfer'):  # Schlaegel und Eisen, das Zeichen der Bergleute
    from shapely.affinity import rotate,translate
    st_=Box(-.045,-.62,.045,.44);sl=Polygon([(-.27,.40),(.27,.40),(.30,.52),(.27,.66),(-.27,.66),(-.30,.52)]);ei=Polygon([(-.40,.50),(-.05,.63),(.26,.64),(.26,.42),(-.05,.41)])
    for q,a,z in ((st_,45,0),(sl,45,.4),(st_,-45,.55),(ei,-45,.95)):p=rotate(q,a,origin=(0,0));p=Polygon([(u+x*s,v+(y-.02)*s) for x,y in p.exterior.coords]);platte(M,f,p,w+z*d,w+z*d+d,layer,ton,extra=extra,rueck=False)
def leuchtkugel(M,p,r,c,n=12):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,8)],n,'putz',c,extra=LEUCHT)
def ball(M,p,r,c,n=14,extra=LACK,layer='putz'):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,n//2+2)],n,layer,c,extra=extra)
# ---------- Foerderturm ----------
R_SCHEIBE=2.5
def seilscheibe(M,r=R_SCHEIBE,ton=(.50,.065,.040)):      # Seilscheibe, Achse = z, Mitte im Ursprung
    A=v3(0,0,1);M.dreh((0,0,0),[(r-.20,-.10),(r+.05,-.15),(r+.05,-.10),(r-.07,-.03),(r-.07,.03),(r+.05,.10),(r+.05,.15),(r-.20,.10),(r-.20,-.10)],44,'lack',ton,achse=A,glatt=False,umf=16)
    for i in range(10):a=2*math.pi*i/10;d=v3(math.cos(a),math.sin(a),0);[M.balken(d*.26+A*s*.24,d*(r-.16)+A*s*.075,.085,.05,hoch=A,layer='lack',tint=ton,fase=0,ohne='vV') for s in (-1,1)]
    M.dreh(-A*.32,[(0,0),(.30,0),(.34,.05),(.34,.59),(.30,.64),(0,.64)],16,'eisen',(.42,.40,.40),achse=A);M.dreh(-A*.95,[(0,0),(.11,0),(.11,1.9),(0,1.9)],12,'eisen',(.62,.62,.64),achse=A)
def tangente(W,C,r):                                      # Punkt auf dem Kreis (Mitte C), an dem ein Seil von W oben anliegt (in der x-y-Ebene)
    d=np.array(W)-np.array(C);L=np.hypot(*d);a=math.atan2(d[1],d[0])+math.acos(r/L);return C[0]+r*math.cos(a),C[1]+r*math.sin(a),a
def foerderturm(M,T_,y0,winde):                           # T_ = (x,z,Hoehe), winde = (x,y,z) der Seiltrommel; liefert Orte der beiden Seilscheiben und der Spitze
    x,z,_=T_;g=STAHL;X=(x-1.9,x+2.5);Z=(z-2.,z+2.);yA,yB=y0+23.6,y0+29.2;C=[(x+1.2,yA,z-.45),(x+3.0,yB,z+.45)];top=yB+.2;H=[y0-.4,y0+4.4,y0+9.,y0+13.4,y0+17.8,y0+22.,y0+25.6,top]
    for a in X:
        for b in Z:profil(M,(a,H[0],b),(a,top,b),.34,.40,hoch=(1,0,0),ton=g);M.kasten(F((a,y0,b),(1,0,0),UP),-.5,.5,-.6,.5,-.5,.5,'quader',STEIN*.8,fase=.04,ohne='v')
    for i,h in enumerate(H[1:]):                          # Querriegel und Auskreuzungen auf allen vier Seiten
        for b in Z:profil(M,(X[0],h,b),(X[1],h,b),.20,.28,ton=g);u=H[i];kreuz(M,(X[0],u,b),(X[1],u,b),(X[1],h,b),(X[0],h,b),.13,g,(0,0,1))
        for a in X:profil(M,(a,h-.03,Z[0]),(a,h-.03,Z[1]),.20,.26,ton=g);u=H[i];kreuz(M,(a,u,Z[0]),(a,u,Z[1]),(a,h,Z[1]),(a,h,Z[0]),.12,g,(1,0,0))
    # Strebe zum Maschinenhaus: zwei schraege Gitterbeine
    fuss=[(x+12.3,y0+1.6,z+s*4.7) for s in (-1,1)];kopf=[(x+3.1,yB-1.6,z+s*2.05) for s in (-1,1)];P=lambda s,t:np.array(kopf[s])*(1-t)+np.array(fuss[s])*t;q=ein(np.cross(np.array(fuss[0])-np.array(kopf[0]),(0,0,1)))
    for s in (0,1):gitter(M,kopf[s],fuss[s],.95,.85,hoch=q,n=26,ton=g,ecke=.17,st=.085);M.kasten(F((fuss[s][0]+.1,0,fuss[s][2]),(1,0,0),UP),-1.15,1.15,y0-1.,y0+1.5,-1.05,1.05,'quader',STEIN*.78,fase=.06,ohne='v',teil=1.);M.kasten(F((fuss[s][0]+.1,0,fuss[s][2]),(1,0,0),UP),-.8,.8,y0+1.5,y0+1.66,-.75,.75,'eisen',(.4,.4,.42),fase=.03)
    ts=(.14,.31,.50,.70);[gitter(M,P(0,t),P(1,t),.5,.55,hoch=q,ton=g,ecke=.10,st=.06) for t in ts];[kreuz(M,P(0,a),P(1,a),P(1,b),P(0,b),.17,g,tuple(q)) for a,b in zip(ts,ts[1:])]
    [stab(M,P(s,.14),(X[1],H[4]+1.,Z[s]),.20,.20,g) for s in (0,1)]
    # Seilscheibenbuehnen: Traeger mit Lagern, Roste, gelbe Gelaender
    f=F((0,0,z),(1,0,0),UP)
    for (cx,cy,cz),u0,u1 in ((C[0],X[0]-.5,X[1]+2.2),(C[1],X[0]-.5,X[1]+2.4)):
        for s in (-1,1):profil(M,(u0,cy-.30,cz+s*.80),(u1,cy-.30,cz+s*.80),.22,.40,ton=g);M.kasten(F((cx,cy,cz+s*.80),(1,0,0),UP),-.30,.30,-.10,.17,-.16,.16,'eisen',(.35,.33,.33),fase=.03)
        for w0,w1,s in ((-3.05,-1.45,'wuU'),(1.45,3.05,'WuU')):buehne(M,f,u0,u1,w0,w1,cy-.52,gel=(.78,.55,.12),seiten_=s)
        for a in (u0+.1,u1-.1):profil(M,(a,cy-.62,z-3.0),(a,cy-.62,z+3.0),.18,.24,ton=g)
        [stab(M,(u1-.2,cy-.8,z+s*2.9),(X[1],cy-3.0,z+s*2.),.14,.14,g) for s in (-1,1)];[stab(M,(u0+.2,cy-.8,z+s*2.9),(X[0],cy-2.4,z+s*2.),.12,.12,g) for s in (-1,1)]
    # Dach aus Wellblech ueber der oberen Scheibe
    yD=yB+3.25;u0,u1=C[1][0]-3.3,C[1][0]+3.3;[profil(M,(a,yB-.4,z+s*1.75),(a,yD,z+s*1.75),.18,.20,hoch=(1,0,0),ton=g) for a in (u0+.35,u1-.35) for s in (-1,1)];[stab(M,(a,yB+.2,z+s*1.75),(b,yD-.1,z+s*1.75),.09,.06,g,(0,0,1)) for s in (-1,1) for a,b in ((u0+.35,u1-.35),(u1-.35,u0+.35))];[profil(M,(u0,yD,z+s*1.75),(u1,yD,z+s*1.75),.16,.22,ton=g) for s in (-1,1)]
    satteldach(M,v3(u0,yD+.05,z-1.95),v3(1,0,0),v3(0,0,1),u1-u0,3.9,1.15,'blech',(.62,.66,.64),ue=.30,og=(.35,.35),holz=np.array(STAHL)*1.4,sparren=(0,0),dick=.05,raster=1.5);M.balken((u0-1.5,yD-.05,z),(u1+.6,yD-.05,z),.22,.26,layer='lack',tint=(.78,.55,.12),fase=0);M.rohr([(u0-1.1,yD-.2,z),(u0-1.1,yD-1.5,z)],.02,'eisen',EIS,n=5);M.dreh((u0-1.1,yD-1.9,z),[(.0,0),(.09,.04),(.12,.18),(.06,.36),(0,.4)],8,'lack',(.78,.55,.12))
    sp=v3(C[1][0],yD+1.25,z);M.dreh(sp,[(.16,-.1),(.13,.1),(.045,.2),(.035,3.4),(0,3.45)],8,'eisen',(.7,.7,.72));ball(M,sp+UP*3.5,.09,GOLDTON,10,BLANK,'kupfer')
    leiter(M,(X[0]-.22,y0+7.2,z+.8),(X[0]-.22,yB-.5,z+.8),(-1,0,0))
    # Seile: vom Maschinenhaus ueber die Scheiben in den Schacht
    for (cx,cy,cz),dy in zip(C,(-.5,.5)):
        a,b,w=tangente((winde[0],winde[1]+dy),(cx,cy),R_SCHEIBE-.03);r=R_SCHEIBE-.03;M.rohr([(winde[0],winde[1]+dy,cz)]+[(cx+math.cos(t)*r,cy+math.sin(t)*r,cz) for t in np.linspace(w,math.pi,12)]+[(cx-r,y0+3.,cz)],.030,'eisen',(.24,.24,.25),n=5)
    for e in ((X[1],yA+3.2,Z[1]),(X[0],y0+20.,Z[1])):M.dreh(v3(*e)+v3(0,.0,.35),[(0,0),(.12,.02),(.15,.14),(.05,.22)],10,'eisen',EIS);leuchtkugel(M,v3(*e)+v3(0,-.03,.35),.085,(1.4,1.05,.6),8)
    return dict(scheiben=[[round(float(v),3) for v in c] for c in C],spitze=[round(float(v),3) for v in sp+UP*3.5],fahne=[round(float(v),3) for v in sp+UP*3.1])
def schachthalle(M,B,b=12.,t=10.,tr=6.6,gi=3.0):          # Halle unter dem Foerderturm (Front nach Sueden)
    M.off=(.4,1.1);S,N_,R=seiten(B,b,t);st=STAHL;to=(.62,.60,.60)
    eisenfach(M,B,b,0,tr,6,3,fen=[(0,1,1),(5,1,1)],aus=[(2,0,1,2)],giebel=gi,st=st,schraeg=[(0,0,1),(5,0,-1),(0,2,1),(5,2,-1)]);eisenfach(M,N_,t,0,tr,5,3,fen=[(1,1,1),(3,1,1)],st=st,schraeg=[(0,0,1),(4,0,-1)]);eisenfach(M,S,t,0,tr,5,3,fen=[(1,1,1),(2,1,1),(3,1,1)],st=st,schraeg=[(0,0,1),(4,0,-1)]);eisenfach(M,R,b,0,tr,6,3,fen=[(1,1,1),(4,1,1)],giebel=gi,st=st)
    # Tor in den Schacht: innen dunkel, Gleis, Foerderkorb mit Lampe
    u0,u1,h=b*2/6,b*4/6,tr*2/3;I=B.ab(0,0,0);[M.flaeche(F(B.p(u,0,0) if s>0 else B.p(u,0,-3.4),-B.w*s,UP),Box(0,-.4,3.4,h),'ziegel',(.42,.38,.38),raster=1.2) for u,s in ((u0,1),(u1,-1))];M.quad(B.p(u0,h,-3.4),B.p(u1,h,-3.4),B.p(u1,h,0),B.p(u0,h,0),'planken',(.32,.28,.26),teil=1.4);M.flaeche(B,Box(u0,-.4,u1,h),'ziegel',(.30,.28,.28),raster=1.,w=-3.4);M.quad(B.p(u0,.015,0),B.p(u1,.015,0),B.p(u1,.015,-3.4),B.p(u0,.015,-3.4),'planken_grau',(.55,.52,.50),teil=1.)
    K=B.ab(b/2,0,-3.3);[M.kasten(K,s*1.15-.09,s*1.15+.09,0,3.4,-.05,.14,'lack',(.60,.42,.10)) for s in (-1,1)];M.kasten(K,-1.24,1.24,3.4,3.62,-.05,.14,'lack',(.60,.42,.10));M.flaeche(K,Box(-1.06,0,1.06,3.4),'eisen',(.10,.10,.11),raster=1.,w=.02);[M.rohr([K.p(-1.06+i*.303,.05,.09),K.p(-1.06+i*.303,2.1,.09)],.018,'eisen',(.5,.5,.52),n=5) for i in range(1,7)];M.rohr([K.p(-1.06,2.1,.09),K.p(1.06,2.1,.09)],.025,'eisen',(.5,.5,.52),n=5);M.rohr([K.p(-1.06,1.1,.09),K.p(1.06,1.1,.09)],.022,'eisen',(.5,.5,.52),n=5)
    [M.balken(B.p(b/2+s*.38,.06,1.9),B.p(b/2+s*.38,.06,-3.2),.06,.09,layer='eisen',tint=(.55,.5,.48),fase=0) for s in (-1,1)]
    for s in (-1,1):                                      # Schiebetore, offen zur Seite geschoben
        a=u0-1.75 if s<0 else u1+.10;M.kasten(B,a,a+1.65,.06,h-.1,.10,.17,'planken',(.42,.50,.44),fase=.01,ohne='w',teil=1.2);[M.balken(B.p(a+.05,v,.19),B.p(a+1.60,v,.19),.14,.05,hoch=B.w,layer='lack',tint=st,fase=0) for v in (.4,h*.52,h-.45)];[M.rohr([B.p(a+c,h-.1,.14),B.p(a+c,h+.12,.14)],.03,'eisen',EIS,n=5) for c in (.3,1.35)]
    M.balken(B.p(u0-1.9,h+.13,.16),B.p(u1+1.9,h+.13,.16),.10,.07,hoch=B.w,layer='eisen',tint=EIS,fase=0);satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'schiefer',SCHIEF,ue=.45,og=(.4,.35),holz=BRAUN,dick=.09)
    s=B.ab(b/2,tr+.34,.10);M.kasten(s,-3.15,3.15,-.48,.48,-.02,.07,'lack',(.055,.13,.105),fase=.015,ohne='w');schrift(M,s,'GL\u00dcCK AUF',0,0,.56,'kupfer',GOLDTON,w=.07,d=.05,extra=BLANK,weit=.12);schlaegel(M,B,b/2,tr+1.78,.92,w=.07)
    for c in (.10,.90):M.rohr([B.p(b*c,tr*.72,.05),B.p(b*c,tr*.72+.25,.35),B.p(b*c,tr*.72+.18,.62)],.02,'eisen',EIS,n=5)
    return [B.p(b/2,h-.55,-1.6),B.p(b*.10,tr*.72+.05,.62),B.p(b*.90,tr*.72+.05,.62)]
def maschinenhaus(M,B,b=9.,t=10.,tr=6.2,gi=2.7):          # Maschinenhaus mit der Seiltrommel (Front nach Westen, zum Turm)
    M.off=(1.7,.3);S,N_,R=seiten(B,b,t);st=STAHL;eisenfach(M,B,b,0,tr,5,3,fen=[(0,1,2),(4,1,2),(1,2,2),(3,2,2)],aus=[(2,1,2)],giebel=gi,st=st,schraeg=[(0,0,1),(4,0,-1)])
    x0,x1,y0,y1=b*2/5,b*3/5,tr/3,tr;[M.flaeche(F(B.p(u,0,0) if s>0 else B.p(u,0,-2.),-B.w*s,UP),Box(0,y0,2.,y1),'ziegel',(.3,.27,.27),raster=1.2) for u,s in ((x0,1),(x1,-1))];M.flaeche(B,Box(x0,y0,x1,y1),'putz',(.05,.05,.055),raster=2,w=-1.6)
    for f,w,q in ((N_,t,[(1,1,2),(2,1,2),(3,1,2)]),(S,t,[(1,1,2),(3,1,2)])):eisenfach(M,f,w,0,tr,5,3,fen=q,st=st,schraeg=[(0,0,1),(4,0,-1)])
    eisenfach(M,R,b,0,tr,4,3,fen=[(1,1,2),(2,1,2)],giebel=gi,st=st);satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'schiefer',SCHIEF,ue=.45,og=(.4,.4),holz=BRAUN,dick=.09)
    q=F(S.p(2.0*0+7.6,0,0),S.u,UP);tuer(M,q,0,.02,1.15,2.3,.0+.01,tiefe=-.06,layer='lack',tint=GRUENL,zwei=False,beschlag=False);schornstein(M,B.p(b*.5,tr+gi-.1,-t*.72),1.3,b=.7,t=.7);return B.p(b/2,tr-.95,-1.2)
def trommel(M,r=1.25,l=1.2):                              # Seiltrommel, Achse = z, im Ursprung
    A=v3(0,0,1);M.dreh(-A*l/2,[(0,0),(r+.18,0),(r+.18,.08),(r,.09),(r,l-.09),(r+.18,l-.08),(r+.18,l),(0,l)],28,'eisen',(.30,.30,.32),achse=A,glatt=False);[M.balken(-A*(l/2+.03)+v3(math.cos(a),math.sin(a),0)*.2,-A*(l/2+.03)+v3(math.cos(a),math.sin(a),0)*r,.12,.05,hoch=A,layer='lack',tint=ROTST,fase=0) for a in np.arange(6)*math.pi/3]
# ---------- Zechenhaus ----------
def gesims(M,f,W,v,h,vor,ton=STEIN,a=0.,b=0.,teil=2.):M.kasten(f,-vor-a if a is not None else 0,W+vor+b if b is not None else W,v-h,v,-.05,vor,'quader',ton,fase=.02,ohne='w',teil=teil)
def giebeldach(M,q,b,h,gh,ta,layer,ton,og=.05,ue=.12,w=.10,holz=BRAUN):   # Satteldach eines Quergiebels, laeuft hinten ins Hauptdach (Neigung ta)
    sl=math.hypot(b/2,gh);d2=(h+gh)/ta
    for r in (-1,1):
        vv=ein(UP*gh-q.u*r*b/2);e=q.p(b/2+r*b/2,h,og);hu=h-ue*gh/sl;pt=[(0,-ue),(og+hu/ta,-ue),(og+d2,sl),(0,sl)];g=flaechig(M,e,-q.w,vv,pt,layer,ton,raster=1.,w=w);M.flaeche(g,Polygon([(g.sg*x,y) for x,y in pt]),'planken',(.5,.43,.38),raster=2.2,w=-w,rueck=True)
    for x,r in ((0,0),(b,1)):P=[q.p(x,-.4,0),q.p(x,h,0),q.p(x,h,-h/ta)];P=P if r==0 else P[::-1];M.add(P,ein(np.cross(P[1]-P[0],P[2]-P[0])),[(0,0),(0,-h),(h/ta,-h)] if r==0 else [(h/ta,-h),(0,-h),(0,0)],[0,1,2],layer,ton)   # Wangen
    M.rohr([q.p(b/2,h+gh+.12,og-d*(og+d2)/12) for d in range(13)],[.115+.012*(i%2) for i in range(13)],layer,np.array(ton)*.92,n=7)
def zwiebel(M,c,r,h,n=16,ton=PATINA,layer='kupfer',spitze_=True):   # Zwiebelhaube aus Kupfer mit goldener Kugel
    M.dreh(c,[(0,-.10),(r*1.08,-.10),(r*1.10,0),(r*.98,h*.05),(r*.92,h*.12),(r*1.04,h*.24),(r*1.02,h*.36),(r*.78,h*.50),(r*.42,h*.62),(r*.17,h*.74),(r*.10,h*.88),(r*.06,h)],n,layer,ton,umf=2*math.pi*r)
    if spitze_:ball(M,c+UP*(h+.14),.15,GOLDTON,12,BLANK,'kupfer');M.dreh(c+UP*(h+.26),[(.03,0),(.022,.9),(0,.95)],6,'kupfer',GOLDTON,extra=BLANK)
def zechenhaus(M,B,b=20.,t=14.,licht=None):
    M.off=(.8,2.2);S,N_,R=seiten(B,b,t);eg,og,gi=4.3,3.6,5.0;tr=eg+og;fa=PUTZE['ocker'];q0,q1=7.1,12.9;mi=b/2;AX=[1.55,3.75,5.95,14.05,16.25,18.45];oe=[dict(u=u,v=1.25,b=1.15,h=2.05,s=.28) for u in AX];oo=[dict(u=u,v=eg+.85,b=1.05,h=1.85,s=0) for u in AX]
    for u0,u1 in ((0,q0),(q1,b)):                         # Fluegel links und rechts vom Mittelbau
        k=[dict(o,u=o['u']) for o in oe+oo if u0<o['u']<u1];lo=[bogen(o['u'],o['v'],o['b'],o['h'],o.get('s') or None,8) for o in k];M.flaeche(B,Box(u0,-.6,u1,tr).difference(unary_union(lo)),'putz',fa,raster=1.15,off=M.off)
        for o,p in zip(k,lo):M.leibung(B,p,0,-.30,'putz',np.array(fa)*.9);gewaende(M,B,o['u'],o['v'],o['b'],o['h'],o.get('s') or None,ton=STEIN,schluss=bool(o.get('s')));fenster(M,B,o['u'],o['v'],o['b'],o['h'],o.get('s') or None,spr=(2,3),licht=licht)
        M.kasten(B,u0-(.06 if u0==0 else 0),u1+(.06 if u1==b else 0),-.7,.62,-.05,.12,'bruch',(.95,.95,.97),fase=.03,ohne='wv',teil=1.4);M.kasten(B,u0-(.08 if u0==0 else 0),u1+(.08 if u1==b else 0),eg-.02,eg+.24,-.05,.12,'quader',STEIN,fase=.02,ohne='w',teil=2.);M.kasten(B,u0-(.2 if u0==0 else 0),u1+(.2 if u1==b else 0),tr-.34,tr-.01,-.05,.22,'quader',STEIN,fase=.03,ohne='w',teil=2.)
    for f,w,e in ((N_,t,.008),(S,t,.008),(R,b,.0)):
        n=round(w/2.6);k=[dict(u=w*(i+.5)/n,v=v,b=1.05,h=1.85,s=s) for i in range(n) for v,s in ((1.25,.28),(eg+.85,0))];lo=[bogen(o['u'],o['v'],o['b'],o['h'],o['s'] or None,8) for o in k];M.flaeche(f,Box(0,-.6,w,tr).difference(unary_union(lo)),'putz',fa,raster=1.4,off=M.off)
        for o,p in zip(k,lo):M.leibung(f,p,0,-.30,'putz',np.array(fa)*.9);f is R or gewaende(M,f,o['u'],o['v'],o['b'],o['h'],o['s'] or None,ton=STEIN);fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'] or None,spr=(2,3))
        M.kasten(f,-.05,w+.05,-.7,.62-e,-.05,.11,'bruch',(.95,.95,.97),fase=.02,ohne='wv',teil=1.5);M.kasten(f,-.07,w+.07,eg-.02+e,eg+.24-e,-.05,.11,'quader',STEIN,ohne='w',teil=2.5);M.kasten(f,-.19,w+.19,tr-.34+e,tr-.01-e,-.05,.21,'quader',STEIN,ohne='w',teil=2.5)
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):ecken(M,f,w,.62,tr-.36,fein=f is B)
    # Mittelbau mit geschweiftem Giebel, Portal, Uhr
    q=q1-q0;C=B.ab(q0,0,.42);L=[(0,tr+.30),(.0,tr+.62),(.62,tr+.62),(.70,tr+1.15),(.98,tr+1.62),(1.22,tr+2.10),(1.26,tr+2.62),(1.72,tr+2.62),(1.86,tr+3.10),(2.22,tr+3.48),(2.62,tr+3.66)];um=[(0,-.6),(q,-.6)]+[(q-x,y) for x,y in L]+[(x,y) for x,y in L[::-1]];p=Polygon(um)
    tb=bogen(q/2,.02,1.9,3.15,.95,12);fe=[(q/2-1.75,eg+.85,.95,1.85),(q/2,eg+.85,1.05,1.85),(q/2+1.75,eg+.85,.95,1.85)];fl=[bogen(*a) for a in fe];M.flaeche(C,p.difference(unary_union([tb]+fl)),'putz',np.array(PUTZE['creme'])*1.02,raster=1.05,off=M.off);M.leibung(C,p,0,-.62,'putz',PUTZE['creme'],aussen=True,offen=[lambda m,d:m[1]<0],teil=1.6);M.flaeche(C,Polygon([(q-x,y) for x,y in um if y>tr-1.]+[(0,tr-.6),(q,tr-.6)]).buffer(0),'putz',PUTZE['creme'],raster=2,w=-.62,rueck=True) if 0 else M.flaeche(C,p.intersection(Box(-1,tr-.6,q+1,99)),'putz',PUTZE['creme'],raster=2,w=-.62,rueck=True)
    for r in (0,1):                                       # Abdeckung des Giebels aus hellem Stein
        P_=[(q-x if r else x,y) for x,y in L]
        for i,(a,c) in enumerate(zip(P_,P_[1:])):
            d=np.array(c)-np.array(a);l=np.hypot(*d)
            if l>.02:e=d/l;n_=C.u*(-e[1] if not r else e[1])+C.v*(e[0] if not r else -e[0]);M.balken(C.p(*(np.array(a)-e*.05),-.30),C.p(*(np.array(c)+e*.05),-.30),.80+.01*(i%2),.12,hoch=n_,layer='quader',tint=STEIN*1.02,fase=.015)
    M.kasten(C,q/2-.42,q/2+.42,tr+3.62,tr+3.80,-.72,.12,'quader',STEIN,fase=.03);ball(M,C.p(q/2,tr+4.06,-.3),.27,GOLDTON,16,BLANK,'kupfer')
    [M.kasten(C,a,c,-.7,.62,-.05,.12,'bruch',(.95,.95,.97),fase=.03,ohne='wv',teil=1.) for a,c in ((-.06,q/2-1.35),(q/2+1.35,q+.06))];M.kasten(C,-.10,q+.10,eg+.0,eg+.26,-.05,.14,'quader',STEIN,fase=.02,ohne='w',teil=2.);M.kasten(C,-.24,q+.24,tr-.05,tr+.32,-.05,.26,'quader',STEIN,fase=.03,ohne='w',teil=2.)
    for a,pq in zip(fe,fl):M.leibung(C,pq,0,-.3,'putz',PUTZE['creme']);gewaende(M,C,*a,ton=STEIN);fenster(M,C,*a,spr=(2,3),licht=licht)
    tuer(M,C,q/2,.02,1.9,3.15,.95,tiefe=.34,layer='lack',tint=GRUENL,rahmen='quader');M.leibung(C,tb,0,-.34,'putz',PUTZE['creme']);bogenring(M,C,q/2,.02,1.9,3.15,.95,'quader',STEIN,breite=.30,vor=.07)
    for s in (-1,1):x=q/2+s*1.30;M.dreh(C.p(x,.0,.30),[(.27,0),(.27,.22),(.21,.30),(.185,.36),(.165,2.95),(.20,3.02),(.25,3.16),(.25,3.24)],14,'quader',STEIN*1.03);M.kasten(C,x-.30,x+.30,3.22,3.36,-.02,.60,'quader',STEIN,fase=.02,ohne='w')
    M.kasten(C,q/2-1.72,q/2+1.72,3.36,3.70,-.02,.62,'quader',STEIN,fase=.03,ohne='w',teil=1.2);schrift(M,C,'ZECHENHAUS',q/2,3.53,.20,'kupfer',GOLDTON,w=.62,d=.02,extra=BLANK,weit=.14);M.kasten(C,q/2-1.55,q/2+1.55,-.3,.02,.0,1.0,'quader',STEIN*.84,fase=.03,ohne='vw',teil=.9)
    u_=C.ab(q/2,tr+1.62,.05);zifferblatt_(M,u_,.88);schild(M,C.ab(0,0,.0),'GL\u00dcCK AUF',q/2,eg+3.02+.02,3.5,.50,(.055,.13,.105),GOLDTON,gr=.58);schlaegel(M,C,q/2,tr+3.02,.44,w=.02,d=.03)
    fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'schiefer',SCHIEF,walm=(1.,1.),og=(.55,.55),ue=.65,holz=BRAUN);ta=gi/(t/2);sl=math.hypot(t/2,gi);giebeldach(M,F(C.p(.62,tr+.3,-.62),C.u,UP),q-1.24,1.9,1.35,ta,'schiefer',SCHIEF);[gaube(M,fl[0],s,sl*.20,b=1.25,h=1.15,gh=.6,ton=SCHIEF,farbe=PUTZE['creme'],holz=BRAUN*1.6) for s in (3.75,16.25)];[schornstein(M,fl[1].p(fl[1].sg*s,sl*.70,-.1),2.4,tint=BACK) for s in (6.4,13.8)]
    # Dachreiter mit der Schichtglocke
    c=B.p(b/2,tr+gi,-t/2);r=1.0;M.dreh(c-UP*1.5,[(r*1.18,0),(r*1.18,1.95),(r*1.30,2.0),(r*1.30,2.12)],8,'planken',(.62,.52,.44),glatt=False,umf=7.);M.dreh(c+UP*.62,[(r*1.30,0),(0,.02)],8,'kupfer',PATINA)
    for i in range(8):a=math.pi/4*i+math.pi/8;d=v3(math.cos(a),0,math.sin(a));M.balken(c+d*r*.98+UP*.6,c+d*r*.98+UP*2.35,.15,.15,hoch=d,tint=(1.35,1.28,1.15),layer='lack',fase=.01)
    M.dreh(c+UP*2.30,[(r*1.24,0),(r*1.24,.16)],8,'lack',(1.35,1.28,1.15),glatt=False);zwiebel(M,c+UP*2.46,r*1.12,2.6,16);M.balken(c+UP*2.2-B.u*.9,c+UP*2.2+B.u*.9,.14,.16,tint=BRAUN)
    return dict(C=C,uhr=u_,glocke=c+UP*2.12,first=c+UP*6.2,tuer=C.p(q/2,0,0))
def zifferblatt_(M,f,r):                                  # Uhr ohne Zeiger (die drehen sich im Spiel)
    M.dreh(f.p(0,0,-.05),[(r*1.16,0),(r*1.16,.10),(r*1.04,.16),(r*1.0,.10),(0,.10)],36,'kupfer',GOLDTON,achse=f.w,extra=BLANK);M.flaeche(f,kreis(0,0,r),'putz',(1.50,1.44,1.26),raster=9,w=.058)
    for i in range(12):
        a=i*math.pi/6;d=np.array((math.sin(a),math.cos(a)));l=.20 if i%3==0 else .12;M.balken(f.p(*(d*r*(.93-l)),.062),f.p(*(d*r*.93),.062),r*(.075 if i%3==0 else .05),.012,hoch=f.w,layer='eisen',tint=SCHWARZ,fase=0,ohne='w')
def zeiger(M,l,br):                                       # Uhrzeiger, zeigt nach oben, dreht um die z-Achse
    f=F((0,0,0),(1,0,0),UP);platte(M,f,Polygon([(-br/2,-l*.16),(br/2,-l*.16),(br*.75,l*.55),(0,l),(-br*.75,l*.55)]),-.008,.008,'eisen',SCHWARZ);M.dreh((0,0,-.01),[(0,0),(br*.9,0),(br*.9,.03),(0,.034)],10,'eisen',SCHWARZ,achse=(0,0,1))
def glocke_(M,r=.40):M.dreh((0,-r*1.75,0),[(r*1.0,0),(r*.97,r*.10),(r*.74,r*.50),(r*.62,r*1.15),(r*.46,r*1.50),(r*.12,r*1.66),(0,r*1.68)],18,'kupfer',(.78,.58,.28),extra=BLANK);M.dreh((0,-r*1.95,0),[(0,0),(.05,.02),(.06,.10),(.02,.16),(.015,.6)],8,'eisen',EIS)
# ---------- Markthaeuser ----------
def nische(M,f,u,v,b,h,s=.22,tief=.62,ton=(.30,.06,.06),holz=GRUENL,spr=3):     # tiefes Schaufenster ohne Glas: man sieht die Ware wirklich; liefert Rahmen auf dem Boden der Auslage, Mitte vorn
    o=bogen(u,v,b,h,s,10);M.leibung(f,o,-.29,-tief,'putz',np.array(ton)*1.1,teil=.6);M.flaeche(f,o,'putz',ton,raster=.6,w=-tief);M.kasten(f,u-b/2-.12,u+b/2+.12,v-.10,v-.0,-.30,.16,'lack',holz,fase=.012,ohne='w',teil=1.2);M.quad(f.p(u-b/2,v+.004,-.05),f.p(u+b/2,v+.004,-.05),f.p(u+b/2,v+.004,-tief),f.p(u-b/2,v+.004,-tief),'putz',(.62,.58,.50),teil=.5)
    r=o.difference(bogen(u,v,b-.14,h-.07,max(.05,s-.03),10));M.flaeche(f,r,'lack',holz,raster=1.2,w=-.10);M.leibung(f,bogen(u,v,b-.14,h-.07,max(.05,s-.03),10),-.10,-.16,'lack',np.array(holz)*.8,teil=.8)
    for i in range(1,spr):x=u-b/2+b*i/spr;M.kasten(f,x-.022,x+.022,v,v+h-s*.35,-.15,-.10,'lack',holz,ohne='wvV')
    M.kasten(f,u-b/2,u+b/2,v+h*.68-.02,v+h*.68+.02,-.15,-.10,'lack',holz,ohne='wuU');return f.ab(u,v+.004,-.33)
def barren(M,f,u,v,w,l=.24,b=.09,h=.05,ton=(1.25,1.27,1.32),g=0.):                  # Metallbarren (trapezfoermig)
    q=F(f.p(u,v,w),f.u*math.cos(g)+f.w*math.sin(g),f.v);P=[q.p(x*l/2*k,y,z*b/2*k) for y,k in ((0,1),(h,.80)) for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a_,b_,c_,d_ in ((3,2,6,7),(2,1,5,6),(1,0,4,5),(0,3,7,4),(7,6,5,4)):M.quad(P[a_],P[b_],P[c_],P[d_],'putz',ton,extra=BLANK)
def tiegel(M,p,r=.10,h=.16,ton=(.95,.86,.72),inhalt=None):                          # Schmelztiegel aus Ton
    M.dreh(p,[(0,0),(r*.55,0),(r*.62,.01),(r,h),(r*.88,h),(r*.52,h*.22),(0,h*.2)],16,'putz_alt',ton);inhalt is not None and scheibe(M,np.asarray(p,float)+UP*h*.72,r*.82,'putz',inhalt[0],extra=inhalt[1],n=16)
def haenger(M,q,poly,layer,ton,d=.05,extra=0):platte(M,q,poly,-d/2,d/2,layer,ton,extra=extra)   # frei haengendes Zeichen, von beiden Seiten gleich
def tiegelzeichen(M,q,s=1.,glut=True):                                            # Tiegel mit Zange als Zunftschild
    haenger(M,q,Polygon([(-.16*s,-.34*s),(.16*s,-.34*s),(.27*s,.06*s),(-.27*s,.06*s)]),'eisen',(.50,.42,.38),.10*s);haenger(M,q,Polygon([(-.31*s,.05*s),(.31*s,.05*s),(.31*s,.12*s),(-.31*s,.12*s)]),'eisen',(.62,.52,.46),.13*s)
    glut and haenger(M,q,Polygon([(-.24*s,.12*s),(.24*s,.12*s),(.18*s,.20*s),(.05*s,.17*s),(-.04*s,.25*s),(-.13*s,.16*s),(-.20*s,.19*s)]),'putz',(1.6,.55,.08),.07*s,extra=LEUCHT)
def ringzeichen(M,q,s=1.):                                                         # goldener Ring mit Stein
    haenger(M,q,kreis(0,-.10*s,.27*s,36).difference(kreis(0,-.10*s,.20*s,36)),'kupfer',GOLDTON,.07*s,extra=BLANK);haenger(M,q,Polygon([(-.10*s,.17*s),(.10*s,.17*s),(.15*s,.27*s),(.09*s,.36*s),(-.09*s,.36*s),(-.15*s,.27*s)]),'putz',(.10,.55,1.25),.09*s,extra=LACK)
def treppengiebel(M,C,b,tr,gi,ton,n=4,d=.38,kopf=STEIN,licht=None,fen=True):          # Stufengiebel vor dem Dach
    st=b/2/(n+.5);dh=(gi+.55)/n;L=[(0,tr-.25),(0,tr+.62)]
    for i in range(n):L+=[(st*(i+1),L[-1][1]),(st*(i+1),L[-1][1]+dh)] if i<n-1 else [(st*(i+1),L[-1][1]),(st*(i+1),L[-1][1]+dh*.55)]
    p=Polygon(L+[(b-x,y) for x,y in L[::-1]]);q=C.ab(0,0,.04);fe=[(b/2,tr+.95,1.05,1.75,.5)]+[(b/2+s*1.75,tr+.85,.75,1.3,.35) for s in (-1,1)] if fen else [];lo=[bogen(*f) for f in fe]
    M.flaeche(q,p.difference(unary_union(lo)) if lo else p,'putz',ton,raster=1.1);M.flaeche(q,p,'putz',np.array(ton)*.9,raster=2,w=-d,rueck=True);M.leibung(q,p,0,-d,'putz',ton,aussen=True,offen=[lambda m,d_:m[1]<tr-.2],teil=1.6)
    for f,o in zip(fe,lo):M.leibung(q,o,0,-.24,'putz',ton);gewaende(M,q,*f,ton=kopf);fenster(M,q,*f,spr=(2,3) if f[2]>1 else (2,2),licht=licht)
    for s in (0,1):
        y=tr+.62
        for i in range(n):a=st*i;c=st*(i+1);a,c=(a,c) if not s else (b-c,b-a);M.kasten(q,a-.07,c+.07,y,y+.11,-d-.06,.08,'quader',kopf,fase=.02);y+=dh if i<n-1 else dh*.55
    M.kasten(q,st*n-.07,b-st*n+.07,y,y+.11,-d-.06,.08,'quader',kopf,fase=.02);ball(M,q.p(b/2,y+.33,-d/2),.20,kopf*.95,12,0,'quader');M.kasten(q,-.05,b+.05,tr-.30,tr-.06,0,.13,'quader',kopf,fase=.02,ohne='w',teil=2.);return q.p(b/2,y+.55,-d/2)
def huettenlabor(M,B,b=18.,t=13.):
    fr=[dict(u=2.35,v=1.55,b=1.55,h=3.7,s=.775),dict(u=5.05,v=1.55,b=1.55,h=3.7,s=.775),dict(u=9.,v=.04,b=3.3,h=4.5,s=1.65,art='tor',ton=(.07,.30,.30)),dict(u=12.95,v=1.55,b=1.55,h=3.7,s=.775),dict(u=15.65,v=1.55,b=1.55,h=3.7,s=.775)];tr,gi=6.5,4.5
    K=halle(M,B,b,t,tr,gi,fr,seite_=(1,1,1),ton=(1.02,.94,.90),dachton=SCHIEF,rund=dict(u=9.,v=8.15,b=1.5,h=1.5,s=.75),laterne_=(2.6,9.2,3.2,1.5),n=4,fb=1.4,fh=3.6,fv=1.6,licht=252);fenster(M,B,9.,8.15,1.5,1.5,.75,spr=(3,3),farbe=(.30,.33,.33),rahm=.05,licht=252);gewaende(M,B,9.,8.15,1.5,1.5,.75,ton=STEIN);schild(M,B.ab(0,0,.15),'H\u00dcTTENLABOR',9.,6.55,7.0,.86,(.045,.16,.16),GOLDTON,gr=.58)
    for s in (-1,1):q=ausleger(M,B.ab(0,0,.13),9.+s*2.35,4.55,.9);tiegelzeichen(M,q,.92)
    rundschlot(M,B.p(b-2.6,-.3,-t+2.2),21.,1.15,.78);[M.rohr([B.p(u,tr+1.0,-6.-u*.08),B.p(u,tr+3.4,-6.-u*.08)],.17,'blech',(.75,.78,.78),n=10) or M.dreh(B.p(u,tr+3.4,-6.-u*.08),[(.17,0),(.30,.10),(.30,.16),(.05,.34),(0,.34)],10,'blech',(.75,.78,.78)) for u in (4.2,5.4)]
    M.kasten(B,7.1,10.9,-.25,.03,0,1.1,'quader',STEIN*.8,fase=.03,ohne='vw',teil=1.);return K
def probierstube(M,B,b=12.,t=11.):
    fa=PUTZE['salbei'];K=hs.haus(M,B,b,t,eg=3.7,og=3.0,ng=1,gi=4.7,first='u',unten='putz',uton=fa,oben='putz',farbe=fa,giebel='bretter',holz=BRAUN,dachton=SCHIEF,laden=GRUENL,tuer_ton=GRUENL,frei=(1,1,1),gauben=(2,1),schlote=2,tuer_u=.5,fenster_eg=(),nischen=((2.7,.95,2.7,1.95),(9.3,.95,2.7,1.95)),vor=0)
    schild(M,B.ab(0,0,.02),'PROBIERSTUBE',6.,3.42,4.9,.56,(.055,.13,.10),GOLDTON);q=ausleger(M,B,7.55,3.0,.95);tiegelzeichen(M,q,.95);vordach(M,B,6.,2.98,b=1.9,tief=.8,layer='kupfer',ton=PATINA,holz=BRAUN)
    A=nische(M,B,2.7,.95,2.7,1.95,ton=(.10,.17,.15));D=nische(M,B,9.3,.95,2.7,1.95,ton=(.10,.17,.15))      # links Erze und Tiegel, rechts die Auslage, in der spaeter Silber liegt
    for i,(c,ex) in enumerate((((.10,.10,.11),0),((.14,.42,.34),0),((.62,.24,.11),0),((.55,.55,.60),BLANK),((.95,.74,.20),BLANK))):   # Erzstuecke auf kleinen Sockeln
        x=-1.05+i*.52;M.kasten(A,x-.17,x+.17,0,.12+.05*(i%2),-.17,.17,'planken',(.62,.42,.30),fase=.01);[ball(M,A.p(x+dx,.19+.05*(i%2)+dy,dz),r_,c,7,ex,'halde' if not ex else 'putz') for dx,dy,dz,r_ in ((-.04,0,0,.085),(.06,-.01,.03,.065),(.0,.07,-.02,.06))]
    for i,x in enumerate((-.95,-.5,-.05)):tiegel(M,D.p(x,0,-.02+.08*(i%2)),.12-.012*i,.18-.02*i,(1.0,.88,.70));return K,A,D
def goldschmiede(M,B,b=11.6,t=11.):
    fa=PUTZE['rosa'];K=hs.haus(M,B,b,t,eg=3.7,og=3.0,ng=1,gi=5.2,first='w',unten='putz',uton=fa,oben='putz',farbe=fa,giebel='bretter',holz=BRAUN,dachton=SCHIEF,laden=(.30,.05,.06),tuer_ton=(.30,.05,.06),frei=(1,1,1),schlote=2,tuer_u=.5,laden_eg=1,fenster_eg=(.215,.785),vor=0,licht=252,og1=-.30)
    f=treppengiebel(M,K['C'],b,K['tr'],5.2,fa,licht=252);schild(M,B.ab(0,0,.02),'GOLDSCHMIEDE',5.8,3.42,5.0,.56,(.24,.035,.045),GOLDTON);q=ausleger(M,B,7.45,3.0,1.05);ringzeichen(M,q,1.15);vordach(M,B,5.8,2.98,b=1.9,tief=.8,layer='kupfer',ton=PATINA,holz=BRAUN);return K,f
def wetterhahn(M):                                                                # goldener Hahn, dreht um die Hochachse (Ursprung = Fuss der Stange)
    M.rohr([(0,0,0),(0,1.05,0)],.022,'eisen',(.5,.5,.52),n=6);[M.balken((-.42*a,.42,-.42*b),(.42*a,.42,.42*b),.03,.03,layer='eisen',tint=(.5,.5,.52),fase=0) for a,b in ((1,0),(0,1))];[M.dreh(v3(x,.42,z)-UP*.05,[(.0,0),(.05,.05),(0,.1)],8,'putz',(1.50,.92,.15),extra=LACK) for x,z in ((.42,0),(-.42,0),(0,.42),(0,-.42))]
    q=F((0,1.05,0),(1,0,0),UP);p=Polygon([(-.05,0),(.10,.02),(.20,.10),(.27,.24),(.33,.40),(.43,.44),(.35,.50),(.36,.58),(.30,.55),(.28,.64),(.22,.57),(.15,.62),(.15,.52),(.10,.38),(-.02,.28),(-.14,.30),(-.18,.44),(-.14,.62),(-.26,.70),(-.42,.62),(-.52,.44),(-.50,.24),(-.42,.36),(-.38,.18),(-.28,.10),(-.14,.04)]);platte(M,q,p,-.022,.022,'putz',(1.50,.92,.15),extra=LACK);[ball(M,q.p(.27,.50,s*.024),.018,(.05,.04,.04),6) for s in (-1,1)]
def modellwerk(M,B,b=14.,t=12.):
    fa=PUTZE['blau'];TK=(.07,.27,.30);K=hs.haus(M,B,b,t,eg=4.2,og=2.9,ng=1,gi=5.0,first='w',unten='ziegel',uton=(1.02,.92,.86),oben='planken',farbe=fa,giebel='bretter',holz=BRAUN,dachart='schindel',dachton=(1.02,.98,.94),laden=TK,tuer_ton=TK,frei=(1,1,1),schlote=1,tuer_u=.155,laden_eg=1,fenster_eg=(),nischen=((7.6,.95,3.4,2.3),),vor=1)
    A=nische(M,B,7.6,.95,3.4,2.3,ton=(.60,.55,.44),holz=TK,spr=4);u=11.9;M.kasten(B,u-1.35,u+1.35,.0,3.1,.0,.06,'lack',np.array(TK)*.8,fase=.02,ohne='w');[M.kasten(B,u+s*.66-.60,u+s*.66+.60,.08,3.0,.06,.10,'planken',(.62,.80,.80),fase=.012,ohne='w',teil=1.) for s in (-1,1)];[M.balken(B.p(u+s*.66-.55,v,.115),B.p(u+s*.66+.55,v,.115),.13,.03,hoch=B.w,layer='lack',tint=TK,fase=0) for s in (-1,1) for v in (.4,1.6,2.7)]
    schild(M,B.ab(0,0,.02),'MODELL-WERKSTATT',7.6,3.72,6.4,.60,TK,GOLDTON,gr=.54)
    # Kugelmodelle in der Auslage: Kupferoxid und Kohlenstoff werden zu Kupfer und Kohlenstoffdioxid
    KU,SA,KO=(1.0,.42,.20),(1.25,.10,.06),(.06,.06,.065);k=lambda x,y,z,r,c:ball(M,A.p(x,y,z),r,c,14,LACK)
    [(k(-1.32+i*.30,.13+.0,.02-j*.26,.13,KU),k(-1.17+i*.30,.10,.15-j*.26,.10,SA)) for i in range(2) for j in range(2)];k(-.32,.11,.0,.11,KO);M.rohr([A.p(-.10,.14,0),A.p(.16,.14,0)],.012,'eisen',(.3,.3,.32),n=6);M.dreh(A.p(.13,.14,0),[(.05,0),(0,.11)],8,'eisen',(.3,.3,.32),achse=A.u)
    [k(.42+i*.265,.13,.02-j*.26,.13,KU) for i in range(2) for j in range(2)];k(1.22,.12,0,.11,KO);k(1.05,.12,.0,.10,SA);k(1.39,.12,.0,.10,SA)
    q=ausleger(M,K['C'],2.9,4.0,1.25)                                               # Zunftzeichen: ein Teilchen aus drei Kugeln
    [ball(M,q.p(x,y,0),r_,c,16,LACK) for x,y,r_,c in ((0,.0,.20,KO),(-.30,-.02,.17,SA),(.30,-.02,.17,SA))];M.rohr([q.p(-.19,.40,0),q.p(0,.18,0),q.p(.21,.40,0)],.010,'eisen',EIS,n=4);return K
def gasthaus(M,B,b=12.,t=11.):
    fa=PUTZE['weiss'];K=hs.haus(M,B,b,t,eg=3.4,og=2.9,ng=1,gi=5.0,first='w',unten='bruch',uton=(1.1,1.06,1.0),oben='putz',farbe=fa,giebel='bretter',holz=BRAUN,dachart='schindel',dachton=(1.0,.96,.92),laden=(.38,.05,.04),frei=(1,1,1),schlote=2,tuer_u=.5,lauben=(.10,.90),vor=0)
    schild(M,K['C'].ab(0,0,.02),'GASTHAUS GL\u00dcCK AUF',6.,3.14,6.6,.44,(.055,.13,.10),GOLDTON) if 0 else schild(M,B.ab(0,0,.02),'GASTHAUS',6.,2.95,2.9,.42,(.055,.13,.10),GOLDTON);q=ausleger(M,B,3.9,3.0,1.1)
    def krug(z):M.flaeche(z,Box(-.13,-.20,.11,.16),'putz',(1.25,.72,.14),raster=9,w=.016);M.flaeche(z,kreis(.13,-.02,.10).difference(kreis(.13,-.02,.06)),'putz',(1.25,1.2,1.1),raster=9,w=.016);M.flaeche(z,unary_union([kreis(x,.17,.065) for x in (-.10,-.02,.06)]),'putz',(1.5,1.46,1.36),raster=9,w=.018)
    rundschild(M,q,.40,(.055,.13,.10),krug);return K
def museum(M,B,b=24.,t=16.):
    M.off=(.3,1.6);S,N_,R=seiten(B,b,t);so,tr,gi=1.05,8.2,3.6;ST=STEIN*np.array((.96,.98,1.0));q0,q1=7.2,16.8;AX=[1.9,4.9,19.1,22.1]
    M.kasten(B,-.25,b+.25,-.9,so,-t-.25,.25,'bruch',(.98,.97,.96),fase=.04,ohne='v',teil=1.6);M.kasten(B,-.32,b+.32,so-.16,so+.04,-t-.32,.32,'quader',ST*.98,fase=.03,ohne='v',teil=2.)
    oe=[dict(u=u,v=so+.9,b=1.5,h=3.9,s=.75) for u in AX]+[dict(u=12.,v=so+.04,b=2.1,h=4.3,s=1.05)]+[dict(u=u,v=so+.9,b=1.2,h=3.5,s=.6) for u in (9.,15.)];lo=[bogen(o['u'],o['v'],o['b'],o['h'],o['s'],12) for o in oe]
    M.flaeche(B,Box(0,so,b,tr).difference(unary_union(lo)),'quader',ST,raster=1.1)
    for o,p in zip(oe,lo):
        M.leibung(B,p,0,-.36,'quader',ST*.9);gewaende(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],br=.20,vor=.06,ton=ST*1.06,schluss=True)
        if o['u']!=12.:fenster(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],tiefe=.24,spr=(3,5),farbe=(.20,.24,.22),rahm=.05)
    tuer(M,B,12.,so+.04,2.1,4.3,1.05,tiefe=.36,layer='kupfer',tint=(.62,.40,.24),rahmen='quader')
    for f,w,n in ((N_,t,4),(S,t,4),(R,b,6)):
        q=[dict(u=w*(i+.5)/n,v=so+.9,b=1.5,h=3.9,s=.75) for i in range(n)];mauer_wand(M,f,w,so,tr,q,'quader',ST,raster=1.3);[fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(3,5),farbe=(.20,.24,.22),rahm=.05) for o in q]
        [M.kasten(f,x-.32,x+.32,so,tr-.9,0,.14-.01*(f is R),'quader',ST*1.04,fase=.02,ohne='wv',teil=1.6) for x in [w*i/n for i in range(1,n)]]
    for x in (.36,3.4,6.7,17.3,20.6,b-.36):M.kasten(B,x-.32,x+.32,so,tr-.9,0,.16,'quader',ST*1.04,fase=.02,ohne='wv',teil=1.6);M.kasten(B,x-.40,x+.40,tr-1.16,tr-.9,0,.22,'quader',ST*1.08,fase=.02,ohne='wv')
    for i,(f,w) in enumerate(((B,b),(N_,t),(S,t),(R,b))):e=.006*(i in(1,2));M.kasten(f,-.16,w+.16,tr-.90+e,tr-.55-e,-.05,.16,'quader',ST*1.02,fase=.02,ohne='w',teil=2.);M.kasten(f,-.52,w+.52,tr-.22+e,tr-e,-.05,.52,'quader',ST*1.05,fase=.04,ohne='w',teil=2.);[M.kasten(f,x-.09,x+.09,tr-.42,tr-.22,0,.34,'quader',ST*1.03,ohne='wV') for x in np.arange(.3,w,.62)] if i<3 else None
    # Vorhalle: vier Saeulen, Giebel, Treppe
    P=B.ab(q0,0,3.0);W=q1-q0;[(M.dreh(P.p(x,so+.04,-.55),[(.52,0),(.52,.14),(.44,.20),(.46,.30),(.40,.38)],20,'quader',ST),M.dreh(P.p(x,so+.42,-.55),[(.40,0),(.395,1.8),(.36,3.6),(.335,5.05)],20,'quader',ST*1.04,umf=2.4),M.dreh(P.p(x,so+5.44,-.55),[(.36,0),(.38,.06),(.36,.12),(.52,.34),(.52,.36)],20,'quader',ST),M.kasten(P,x-.56,x+.56,so+5.78,so+5.98,-1.11,.01,'quader',ST,fase=.02)) for x in (.8,3.48,W-3.48,W-.8)]
    M.kasten(P,-.25,W+.25,-.9,so+.04,-3.0,.35,'quader',ST*.92,fase=.03,ohne='vw',teil=1.6);y=so+5.98;M.kasten(P,-.05,W+.05,y,tr-.55,-3.,-.05,'quader',ST*1.02,fase=.02,ohne='w',teil=1.6);M.kasten(P,-.42,W+.42,tr-.22,tr+.0,-3.,.32,'quader',ST*1.05,fase=.03,ohne='w',teil=2.);M.kasten(P,-.0,W+.0,tr-.55,tr-.22,-3.,-.10,'quader',ST*.98,ohne='w',teil=2.)
    schrift(M,P,'BERGBAUMUSEUM',W/2,(y+tr-.55)/2+.0,.50,'kupfer',GOLDTON,w=-.05,d=.05,extra=BLANK,weit=.14);gg=2.25;M.flaeche(P,Polygon([(-.2,tr),(W+.2,tr),(W/2,tr+gg)]),'quader',ST*.98,raster=1.1,w=-.12);schlaegel(M,P,W/2,tr+.80,.78,w=-.10,d=.05)
    ta=gg/(W/2+.42);sl=math.hypot(W/2+.42,gg)
    for r in (-1,1):e=P.p(W/2+r*(W/2+.42),tr,.34);vv=ein(UP*gg-P.u*r*(W/2+.42));M.balken(e-P.w*.17+UP*.06,P.p(W/2,tr+gg+.06,.17),.36,.20,hoch=np.cross(vv,P.w)*r,layer='quader',tint=ST*1.06,fase=.02);d2=3.36+gg/(gi/(t/2));f=hs.flaechig(M,e,-P.w,vv,[(0,0),(3.4,0),(d2+.2,sl),(0,sl)],'kupfer',PATINA,raster=1.2,w=.16);M.flaeche(f,Polygon([(0,0),(f.sg*3.4,0),(f.sg*3.4,sl),(0,sl)]).buffer(0),'quader',ST*.9,raster=1.6,w=-.02,rueck=True);[M.balken(f.p(f.sg*(d2+.2)*0+f.sg*x,.05,.19),f.p(f.sg*x,sl-.02,.19),.05,.06,hoch=f.w,layer='kupfer',tint=np.array(PATINA)*.92,fase=0,ohne='w') for x in np.arange(.4,3.4,.62)]
    for i in range(6):M.kasten(P,.4-i*.0,W-.4,-.9,so+.04-(i+1)*.175,.35+i*.36,.35+(i+1)*.36,'quader',ST*(.90+.02*(i%2)),fase=.02,ohne='vw',teil=1.6)
    for s in (0,1):x=-.10 if s==0 else W-.50;M.kasten(P,x,x+.60,-.9,so+.10,.35,2.55,'quader',ST*.95,fase=.03,ohne='vw',teil=1.)
    # Kupferdach mit Stehfalzen, Laternenkuppel
    fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'kupfer',PATINA,walm=(1.,1.),og=(.5,.5),ue=.60,holz=BRAUN,sparren=(0,0),raster=1.4);sl=math.hypot(t/2,gi);tq=gi/(t/2)
    for f in fl:
        for x in np.arange(-.3,b+.4,.70):
            v1=min(sl,max(0,(min(x,b-x)+.0)*2/t*sl));v1>-.4 and M.balken(f.p(f.sg*x,-.58,.03),f.p(f.sg*x,v1-.03,.03),.045,.06,hoch=f.w,layer='kupfer',tint=np.array(PATINA)*.94,fase=0,ohne='wvV')
    for s in (0,1):                                       # Falze auf den beiden Walmseiten
        e=fl[0].p(fl[0].sg*(-.488 if s==0 else b+.488),-.60);e2=fl[1].p(fl[1].sg*(-.488 if s==0 else b+.488),-.60);sp=B.p(t/2 if s==0 else b-t/2,tr+gi+.16,-t/2);m_=(e+e2)/2;hl=np.linalg.norm(sp-m_);L_=np.linalg.norm(e2-e);u_=(e2-e)/L_;v_=(sp-m_)/hl;no=ein(np.cross(u_,v_));no=no if no[1]>0 else -no
        for x in np.arange(-L_/2+.35,L_/2,.70):g_=hl*(1-abs(x)/(L_/2));g_>.4 and M.balken(m_+u_*x+no*.03,m_+u_*x+v_*(g_-.05)+no*.03,.045,.06,hoch=no,layer='kupfer',tint=np.array(PATINA)*.94,fase=0,ohne='wvV')
    c=B.p(b/2,tr+gi-.9,-t/2);r=2.9;M.dreh(c,[(r*1.06,0),(r*1.06,.5),(r,.5),(r,.62)],24,'quader',ST,umf=19.);n=12
    for i in range(n):a=2*math.pi*(i+.5)/n;d=v3(math.cos(a),0,math.sin(a));q=F(c+d*r*.95+UP*.6,(d[2],0,-d[0]),UP);M.kasten(q,-.17,.17,0,2.1,-.15,.12,'quader',ST*1.05,ohne='wvV');a2=2*math.pi*i/n;d2=v3(math.cos(a2),0,math.sin(a2));g=F(c+d2*r*.90+UP*.6,(d2[2],0,-d2[0]),UP);M.flaeche(g,Box(-.62,0,.62,2.1),'putz',(1.3,M.rng.random()*2,M.rng.random()*2),raster=9,extra=GLAS);[M.kasten(g,x-.02,x+.02,0,2.1,0,.03,'lack',(.2,.24,.22),ohne='wvV') for x in (-.2,.2)];M.kasten(g,-.6,.6,1.02,1.07,0,.03,'lack',(.2,.24,.22),ohne='wuU')
    M.dreh(c+UP*2.62,[(r*1.0,0),(r*1.10,.08),(r*1.12,.22),(r*1.06,.26)]+[(r*1.02*math.cos(w),.28+r*.86*math.sin(w)) for w in np.linspace(0,1.36,10)],28,'kupfer',PATINA,umf=19.);[M.rohr([c+UP*(2.92+r*.86*math.sin(w))+v3(math.cos(a),0,math.sin(a))*r*1.03*math.cos(w) for w in np.linspace(.02,1.34,7)],.035,'kupfer',np.array(PATINA)*.9,n=5) for a in np.arange(n)*2*math.pi/n];kz=c+UP*(2.86+r*.86);M.dreh(kz,[(.62,-.1),(.62,.10),(.46,.16),(.46,.85),(.60,.90),(.56,1.0),(.36,1.32),(.10,1.55),(.05,1.7)],12,'kupfer',PATINA);ball(M,kz+UP*1.84,.18,GOLDTON,12,BLANK,'kupfer');M.dreh(kz+UP*2.0,[(.03,0),(.02,.7),(0,.72)],6,'kupfer',GOLDTON,extra=BLANK)
    return P,kz+UP*2.6
# ---------- begehbarer Schmuckladen ----------
def vitrine(M,f,b=1.0,t=.6,h=.92,g=.34,holz=(.36,.20,.13),tuch=(.30,.03,.05)):           # Schaukasten auf Holzsockel, Ursprung Mitte Boden; liefert Rahmen auf dem Tuch
    M.kasten(f,-b/2+.04,b/2-.04,0,.08,-t/2+.04,t/2-.04,'planken',np.array(holz)*.6);M.kasten(f,-b/2,b/2,.08,h,-t/2,t/2,'planken',np.array(holz)*2.2,fase=.012,ohne='v',teil=1.);M.kasten(f,-b/2-.03,b/2+.03,h-.05,h,-t/2-.03,t/2+.03,'planken',np.array(holz)*2.8,fase=.010)
    [M.kasten(f,x-b*.20,x+b*.20,.20,h-.14,t/2,t/2+.012,'planken',np.array(holz)*1.7,fase=.006,ohne='w') for x in (-b/4,b/4)];M.kasten(f,-b/2+.03,b/2-.03,h,h+.03,-t/2+.03,t/2-.03,'putz',tuch,fase=.006,ohne='v')
    K=[(x*(b/2-.01),z*(t/2-.01)) for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))]                 # Messingkanten der Glashaube (Glas ist nur angedeutet)
    for (x,z),(x2,z2) in zip(K,K[1:]+K[:1]):M.rohr([f.p(x,h,z),f.p(x,h+g,z)],.009,'kupfer',MESS,n=5,extra=BLANK);M.rohr([f.p(x,h+g,z),f.p(x2,h+g,z2)],.009,'kupfer',MESS,n=5,extra=BLANK)
    return f.ab(0,h+.03,0)
def kissen(M,p,r=.12,ton=(.035,.05,.12)):M.dreh(p,[(0,0),(r*.92,.006),(r,.025),(r*.86,.05),(r*.35,.058),(0,.052)],18,'putz',ton)
def ring(M,p,r=.03,d=.004,ton=GOLDTON,stehend=True,ax=(0,0,1),stein=None):             # Fingerring; steht aufrecht im Kissen
    p=np.asarray(p,float);a=ein(np.array(ax,float));u=ein(np.cross(UP,a));w=UP if stehend else np.cross(a,u);P=[p+(u*math.cos(t)+w*math.sin(t))*r for t in np.linspace(0,2*math.pi,22)];M.rohr(P,d,'kupfer',ton,n=8,extra=BLANK);stein is not None and ball(M,p+w*(r+d*1.6),d*2.0,stein,8,LACK)
def loeffel(M,p,d,l=.17,ton=(1.2,1.22,1.27),extra=BLANK):                             # Loeffel, liegt von p aus in Richtung d
    p=np.asarray(p,float);d=ein(np.array(d,float));q=np.cross(UP,d);M.rohr([p+UP*.006,p+d*l*.35+UP*.012,p+d*l*.66+UP*.009],[.0055,.0035,.0042],'kupfer',ton,n=7,extra=extra);c=p+d*l*.83+UP*.004;R=[[c+(d*math.cos(t)*.030+q*math.sin(t)*.020)*k+UP*(.008*k*k) for t in np.linspace(0,2*math.pi,15)] for k in (.02,.5,.85,1.)];au.haut(M,R,'kupfer',ton,extra,mitte=c-UP*.1);au.haut(M,[[x-UP*.0025 for x in z] for z in R],'kupfer',ton,extra,mitte=c+UP*.1)
def topf(M,p,r=.13,h=.13,ton=(1.05,.46,.24)):                                         # Kupfertopf mit zwei Griffen und Deckel daneben
    p=np.asarray(p,float);M.dreh(p,[(0,0),(r*.96,0),(r,.012),(r,h),(r*1.05,h+.006),(r*.95,h),(r*.93,.02),(0,.016)],26,'kupfer',ton,extra=BLANK);[M.rohr([p+v3(s*r,h*.72,-.035),p+v3(s*(r+.045),h*.78,-.03),p+v3(s*(r+.045),h*.78,.03),p+v3(s*r,h*.72,.035)],.007,'kupfer',MESS,n=6,extra=BLANK) for s in (-1,1)]
def kabelrolle(M,p,r=.12,d=.10,ton=(1.05,.44,.22)):                                   # Rolle mit blankem Kupferdraht
    p=np.asarray(p,float)+UP*r;A=v3(1,0,0);[M.dreh(p+A*s*d/2-A*.006,[(0,0),(r,0),(r,.012),(0,.012)],20,'planken',(1.3,1.05,.8),achse=A) for s in (-1,1)];n=9
    for i in range(n):x=-d/2+.012+(d-.024)*(i+.5)/n;M.dreh(p+A*(x-.0055),[(r*.70,0),(r*.80,.003),(r*.80,.008),(r*.70,.011)],20,'kupfer',ton,achse=A,extra=BLANK)
    M.rohr([p+v3(d*.3,-r*.55,r*.55),p+v3(d*.35,-r*.80,r*1.3),p+v3(d*.6,-r*.93,r*1.9)],.005,'kupfer',ton,n=6,extra=BLANK)
def schmuckladen(M,B,b=10.,t=10.):                                                    # liefert Orte: gold, silber, kupfer, lampen
    fa=PUTZE['creme'];wd=.34;d=7.2;eg,og,gi=3.95,2.9,4.7;tr=eg+og;fv=.06;S,N_,R=seiten(B,b,t);M.off=(1.4,.6);TK=np.array((.05,.17,.20));aus={}
    # Front: breite offene Tuer, links und rechts ein Schaufenster zum Hineinsehen
    tuo=bogen(5.,-.6,2.5,3.35+.0,.45,12);fe=[(1.95,.85,2.5,2.0,.25),(8.05,.85,2.5,2.0,.25)];lo=[bogen(*f,10) for f in fe];M.flaeche(B,Box(0,-.6,b,eg).difference(unary_union(lo+[tuo])),'putz',fa,raster=.45);[M.leibung(B,p,0,-wd,'putz',np.array(fa)*.95) for p in lo+[tuo]];[gewaende(M,B,*f,ton=STEIN,schluss=True) for f in fe];gewaende(M,B,5.,-.0,2.5,2.75,.45,br=.18,ton=STEIN,schluss=True)
    for f,p in zip(fe,lo):                                # Fensterrahmen ohne Scheibe
        u,v,w_,h_,s_=f;i_=bogen(u,v+.06,w_-.14,h_-.13,s_,10);M.flaeche(B,p.difference(i_),'lack',TK,raster=1.2,w=-.12);M.flaeche(B,p.difference(i_),'lack',TK,raster=1.2,w=-.18,rueck=True);M.leibung(B,i_,-.12,-.18,'lack',TK*.8,teil=.8);[M.kasten(B,u+x-.024,u+x+.024,v+.06,v+h_-.14,-.18,-.12,'lack',TK,ohne='vV') for x in (-.42,.42)];M.kasten(B,u-w_/2,u+w_/2,v-.10,v+.0,-.02,.15,'lack',TK,fase=.012,ohne='w')
    [ (M.kasten(F(B.p(5.+s*1.24,0,-.28),-B.w,UP),-.0,1.05,fv+.02,2.42,-.03*(s<0)-.0,.03+.0*(s<0),'lack',TK,fase=.01),) for s in (-1,1)]         # Tuerfluegel stehen offen
    M.kasten(B,3.55,6.45,-.35,fv,-.34,.55,'quader',STEIN*.86,fase=.025,ohne='v',teil=1.)
    schild(M,B.ab(0,0,.02),'SCHMUCKLADEN',5.,3.50,4.8,.56,tuple(TK*.8),GOLDTON);q=ausleger(M,B,7.0,3.02,.9);ringzeichen(M,q,.8)
    # Seiten, Rueckseite, Obergeschoss, Dach
    for f,w in ((N_,t),(S,t),(R,b)):o=[dict(u=w*x,v=1.2,b=.95,h=1.25,s=.13) for x in ((.13,.87) if f is not R else (.2,.5,.8))] if f is not S else [];o=[q_ for q_ in o if f is R or (q_['u']>d+.6 if f is N_ else q_['u']<t-d-.6)];mauer_wand(M,f,w,-.6,eg,o,'putz',fa,raster=1.5);[fenster(M,f,q_['u'],q_['v'],q_['b'],q_['h'],q_['s'],spr=(2,2)) for q_ in o]
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):
        ecken(M,f,w,.36,tr-.05,fein=f is B);x=0
        for a,c in ((-.03,3.55),(6.45,w+.03)) if f is B else ((-.03,w+.03),):M.kasten(f,a,c,-.7,.36,-.05,.075,'bruch',(.95,.95,.97),fase=.02 if f is B else 0,ohne='wv',teil=1.5)
        n=max(2,round(w/2.4));q=[dict(u=w*(i+.5)/n,v=eg+.75,b=.95,h=1.4,s=.13) for i in range(n)];mauer_wand(M,f,w,eg,tr,q,'putz',fa,raster=1.2);[fenster(M,f,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(2,3),laden=(.05,.17,.20)) for o in q]
    M.kasten(B,-.05,b+.05,eg-.02,eg+.18,-.05,.11,'quader',STEIN,fase=.02,ohne='w',teil=2.);[giebelwand(M,f,t,tr,gi,.35,'bretter',fa,BRAUN,1) for f in (N_,S)];fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'schiefer',SCHIEF,og=(.48,.48),walm=(.35,.35),holz=BRAUN);[gaube(M,fl[0],x,1.4,farbe=fa,holz=BRAUN*1.4,ton=SCHIEF) for x in (2.9,7.1)];schornstein(M,fl[1].p(fl[1].sg*2.6,4.2,-.1),2.3,tint=BACK)
    # Innenraum
    a0,a1,de=wd,b-wd,3.62;wt=np.array((.60,.80,.72));M.quad(B.p(a0,fv+.004,-.02),B.p(a1,fv+.004,-.02),B.p(a1,fv+.004,-d),B.p(a0,fv+.004,-d),'planken',(1.45,1.08,.80),teil=1.);M.quad(B.p(a0,de,-d),B.p(a1,de,-d),B.p(a1,de,-wd),B.p(a0,de,-wd),'putz',(1.36,1.30,1.16),teil=1.2);M.flaeche(B,Box(a0,fv,a1,de),'putz',wt,raster=.9,w=-d);[M.flaeche(f,Box(0,fv,d-wd,de),'putz',wt,raster=.9) for f in (F(B.p(a0,0,-wd),-B.w,UP),F(B.p(a1,0,-d),B.w,UP))]
    M.flaeche(B,Box(a0,fv,a1,de).difference(unary_union(lo+[tuo])),'putz',wt,raster=1.,w=-wd,rueck=True)
    for f,l in ((B.ab(0,0,-d),(a0,a1)),(F(B.p(a0,0,-wd),-B.w,UP),(0,d-wd)),(F(B.p(a1,0,-d),B.w,UP),(0,d-wd))):M.kasten(f,*l,fv,1.02,0,.03,'planken',(.62,.42,.32),ohne='wvuU',teil=1.2);M.kasten(f,*l,1.02,1.08,0,.06,'planken',(.85,.58,.42),fase=.01,ohne='wuU',teil=1.6);M.kasten(f,*l,de-.10,de,0,.08,'planken',(.85,.58,.42),ohne='wuUV',teil=1.6)
    [M.balken(B.p(a0,de-.06,-w),B.p(a1,de-.06,-w),.16,.18,tint=BRAUN*1.6) for w in (1.9,3.7,5.5)]
    M.quad(B.p(2.2,fv+.010,-1.1),B.p(7.8,fv+.010,-1.1),B.p(7.8,fv+.010,-5.0),B.p(2.2,fv+.010,-5.0),'putz_alt',(.50,.075,.06),teil=1.);M.flaeche(F(B.p(0,fv+.014,0),B.u,-B.w,UP),Box(2.35,1.25,7.65,4.85).difference(Box(2.47,1.37,7.53,4.73)),'putz_alt',(1.1,.80,.36),raster=1.5)
    I=lambda u,w,g=0:au_rahmen(B,u,fv,w,g)
    # Goldring auf dem Kissen (rechts vom Eingang), Silberloeffel neben dem Eierbecher (links)
    V=vitrine(M,I(7.45,-2.9));kissen(M,V.p(0,0,0),.13);ring(M,V.p(0,.086,0),.036,.0052,ax=tuple(V.w));aufkleber(M,V,-.28,.16,.13,('alt','aber blank'));[ (kissen(M,V.p(x,0,z),.07,(.30,.03,.05)),ring(M,V.p(x,.066,z),.018,.003,ax=(.4,0,1),stein=c)) for x,z,c in ((.30,-.10,(.9,.04,.05)),(.32,.12,(.05,.5,.16)),(-.32,-.12,None))];aus['gold']=V.p(0,.10,0)
    V=vitrine(M,I(2.55,-2.9),tuch=(1.15,1.10,1.0));loeffel(M,V.p(-.20,0,.10),V.u*.98+V.w*-.15,.19,(.075,.068,.062),0);M.dreh(V.p(.16,0,-.04),[(0,0),(.034,0),(.030,.010),(.010,.022),(.012,.040),(.028,.058),(.030,.085),(.026,.085),(.022,.06),(0,.05)],18,'putz',(1.55,1.52,1.45),extra=LACK);M.dreh(V.p(.16,.048,-.04),[(0,0),(.018,.006),(.024,.024),(.021,.044),(.010,.058),(0,.061)],14,'putz',(1.35,1.0,.75));aufkleber(M,V,.36,.14,.13,('Silber,','noch nicht geputzt'));loeffel(M,V.p(-.22,0,-.14),V.u,.19);aus['silber']=V.p(-.05,.04,.08)
    # Ladentisch hinten mit Kasse und Waage, Uhren und Teller an der Wand
    T=I(5.,-5.55);M.kasten(T,-1.7,1.7,0,.98,-.30,.30,'planken',(.72,.46,.32),fase=.015,ohne='v',teil=1.);M.kasten(T,-1.8,1.8,.98,1.03,-.38,.38,'planken',(1.0,.66,.46),fase=.012,teil=1.2);[M.kasten(T,x-.36,x+.36,.18,.84,.30,.315,'planken',(.56,.36,.26),fase=.008,ohne='w') for x in (-1.24,-.42,.42,1.24)]
    K_=T.ab(-1.15,1.03,-.02);M.kasten(K_,-.20,.20,0,.20,-.18,.18,'kupfer',MESS,fase=.02,extra=BLANK);M.kasten(K_,-.17,.17,.20,.42,-.15,.02,'kupfer',MESS,fase=.04,extra=BLANK);[ball(M,K_.p(-.12+i*.06,.10+j*.05,.185),.014,(1.4,1.35,1.25),6,LACK) for i in range(5) for j in range(2)];s_=T.ab(.95,1.03,0);M.dreh(s_.o,[(.10,0),(.10,.02),(.015,.04),(.012,.34),(0,.36)],14,'kupfer',MESS,extra=BLANK);M.rohr([s_.p(-.17,.31,0),s_.p(0,.335,0),s_.p(.17,.31,0)],.006,'kupfer',MESS,n=6,extra=BLANK);[(M.rohr([s_.p(x,.31,0),s_.p(x+e,.11,0)],.002,'kupfer',MESS,n=3),) for x in (-.17,.17) for e in (-.05,.05)];[M.dreh(s_.p(x,.095,0),[(0,0),(.05,.004),(.062,.016),(.055,.014),(0,.006)],14,'kupfer',MESS,extra=BLANK) for x in (-.17,.17)]
    W_=B.ab(0,0,-d);z=W_.ab(5.,2.35,.02);zifferblatt_(M,z,.30);[M.kasten(z,-.010,.010,-.03,l,.068,.074,'eisen',SCHWARZ) for l in (.0,)];M.balken(z.p(0,0,.072),z.p(.12,.12,.072),.022,.006,hoch=z.w,layer='eisen',tint=SCHWARZ,fase=0);M.balken(z.p(0,0,.075),z.p(-.05,.24,.075),.016,.006,hoch=z.w,layer='eisen',tint=SCHWARZ,fase=0)
    for u in (3.0,7.0):                                   # Regale mit Bechern, Schalen, Ketten
        M.kasten(W_,u-.85,u+.85,1.45,2.75,0,.03,'planken',(.50,.34,.26),ohne='w');[M.kasten(W_,u-.88,u+.88,v,v+.035,0,.26,'planken',(.90,.62,.44),fase=.006,ohne='w') for v in (1.45,1.88,2.31,2.75)]
        for i,v in enumerate((1.485,1.915,2.345)):
            for j in range(4):
                p=W_.p(u-.62+j*.41,v,.14);k=(i*4+j+int(u))%5;to=((1.2,1.22,1.27),GOLDTON,(1.05,.46,.24),(1.2,1.22,1.27),MESS)[k]
                if k in(0,3):M.dreh(p,[(0,0),(.045,0),(.040,.012),(.010,.03),(.010,.09),(.045,.12),(.055,.20),(.050,.20),(.035,.12),(0,.11)],16,'kupfer',to,extra=BLANK)
                elif k==1:M.dreh(p,[(0,0),(.05,0),(.045,.02),(.09,.07),(.10,.09),(.09,.085),(0,.04)],18,'kupfer',to,extra=BLANK)
                elif k==2:M.dreh(p,[(0,0),(.05,.0),(.075,.05),(.07,.12),(.035,.18),(.03,.22),(.045,.24),(.04,.24),(0,.2)],16,'kupfer',to,extra=BLANK)
                else:M.dreh(p+W_.w*-.04,[(.0,0),(.11,.004),(.115,.012),(.06,.02),(0,.02)],20,'kupfer',to,achse=ein(W_.w+UP*.25),extra=BLANK) if 0 else M.dreh(p,[(0,0),(.055,0),(.055,.01),(.012,.02),(.012,.16),(.03,.17),(.02,.2),(0,.2)],14,'kupfer',to,extra=BLANK)
    # Haushaltsecke: Kupfertopf und Kabelrolle auf einem Tisch
    H=I(1.05,-5.9,-90);tisch(M,H,1.5,.75,.78,(1.2,.95,.75));p=H.p(-.32,.78,.02);topf(M,p,.15,.15);M.dreh(H.p(-.66,.785,-.18),[(0,0),(.150,0),(.155,.008),(.05,.04),(.012,.045),(.02,.065),(0,.07)],24,'kupfer',(1.05,.46,.24),extra=BLANK) if 0 else None;kabelrolle(M,H.p(.32,.78,-.02),.12,.12);loeffel(M,H.p(-.05,.78,.22),H.u*.6+H.w*.4,.20,(1.05,.46,.24));aufkleber(M,H.ab(0,.78,0),.02,-.22,.13,('Haushalt','aus Kupfer'));aus['kupfer']=H.p(-.05,.92,.02)
    [M.rohr([W_.p(1.45-.0+i*.26,2.30,.03),W_.p(1.45+i*.26,2.25,.07)],.008,'eisen',EIS,n=4) for i in range(0)];M.kasten(W_,.55,1.75,2.18,2.24,.0,.05,'planken',(.85,.58,.42),ohne='w')
    for i,r_ in enumerate((.13,.105,.085)):q=W_.p(.75+i*.36,2.05-r_,.05);M.dreh(q,[(0,0),(r_,.0),(r_,.035),(r_*.94,.035),(r_*.92,.006),(0,.006)],22,'kupfer',(1.05,.46,.24),achse=W_.w,extra=BLANK);M.rohr([q+UP*r_*.95+W_.w*.02,q+UP*(r_+.12)+W_.w*.02],.008,'eisen',EIS,n=5)
    # Spiegel, Bild und Lampen
    for f,u,h_ in ((F(B.p(a0,0,-wd),-B.w,UP),3.3,1.95),(F(B.p(a1,0,-d),B.w,UP),3.3,1.95)):platte(M,f.ab(0,0,.02),kreis(u,h_,.42,30,.56),0,.04,'kupfer',MESS,extra=BLANK,rueck=False);M.flaeche(f,kreis(u,h_,.37,30,.51),'putz',(.72,.78,.82),raster=9,w=.064,extra=BLANK)
    for u,w in ((5.,-3.0),(2.4,-5.0),(7.6,-5.0)):c=B.p(u,de-.72,w);M.rohr([B.p(u,de,w),c+UP*.18],.008,'kupfer',MESS,n=5,extra=BLANK);M.dreh(c,[(.04,.13),(.16,.0),(.18,0),(.17,.03),(.05,.17),(.0,.19)],18,'kupfer',MESS,extra=BLANK);leuchtkugel(M,c+UP*.045,.062,(1.5,1.15,.66));aus.setdefault('lampen',[]).append(c-UP*.02)
    return aus
def au_rahmen(B,u,v,w,g):c,s=math.cos(math.radians(g)),math.sin(math.radians(g));return F(B.p(u,v,w),B.u*c+B.w*s,UP)
def aufkleber(M,f,u,w,b,text):                                                       # kleines Kaertchen, das schraeg steht
    q=F(f.p(u,0,w),f.u,UP*.8-f.w*.6);M.kasten(q,-b/2,b/2,0,b*.62,-.003,.003,'putz',(1.5,1.44,1.28));[schrift(M,q,t_,0,b*(.42-.20*i),b*.105,'putz',(.08,.06,.05),w=.004,d=.0006,font='LiberationSans-Bold') for i,t_ in enumerate(text)]
