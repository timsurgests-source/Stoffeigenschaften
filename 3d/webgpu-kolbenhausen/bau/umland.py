# Umland von Kolbenhausen: Arena im Hang, alte Mine, Zitronenterrassen mit Presse, Kalkterrassen, Huette im Schnee, Steg, Bachbruecke, Gelaender an der Lava, Wetterstation, Blitzwiese
from dorf import *
import haeuser as hs
LAVAW=np.array((1.,1.,1.));BRONZE=np.array((.62,.40,.20));MALACHIT=(.22,.95,.52)
# ---------- kleine Helfer ----------
def brocken(M,c,r,saat=1,layer='basalt',ton=(1,1,1),flach=.82,n=16,rau=.16,extra=0):   # Felsblock: verbeulte Kugel mit ein paar glatten Bruchflaechen
    q=np.random.default_rng(saat);c=np.asarray(c,float);T_=np.linspace(0,math.pi,n//2+1);A=np.linspace(0,2*math.pi,n+1);eb=[(ein(q.normal(size=3)),q.uniform(.72,.95)) for _ in range(9)];k=q.uniform(1.2,3.,(5,3))*q.choice([-1,1],(5,3));ph=q.random(5)*6.28;G=[]
    for t in T_:
        z=[]
        for a in A:
            d=v3(math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a));R=1+rau*sum(math.sin(float(d@kk)*1.6+f) for kk,f in zip(k,ph))/2.2
            for e,h in eb:s=float(d@e);R=min(R,h/s) if s>.3 else R
            z.append(c+d*v3(1,flach,1)*R*r)
        G.append(z)
    au.haut(M,G,layer,ton,extra,mitte=c)
def treppe(M,a,b,hb,st=.155,layer='quader',ton=None,vorn=None,ueber=.03):  # Stufen von a=(x,z,y) hinauf nach b, halbe Breite hb
    a,b=np.array(a,float),np.array(b,float);d=b[:2]-a[:2];L=math.hypot(*d);d/=L;n=max(1,round((b[2]-a[2])/st));h=(b[2]-a[2])/n;t=L/n;u=v3(d[1],0,-d[0])*-1;w=v3(-d[0],0,-d[1]);ton=LAVA_*1.35 if ton is None else np.array(ton);f0=F((a[0],a[2],a[1]),np.cross(UP,w),UP)
    for i in range(n):
        f=f0.ab(0,h*i,-t*i);M.kasten(f,-hb,hb,-.25,h-.05,-t-.01,0,vorn or layer,(1,1,1) if vorn else ton*M.rng.uniform(.84,.98),ohne='vwV');M.kasten(f,-hb-.02,hb+.02,h-.05,h,-t-.02,ueber,layer,ton*M.rng.uniform(.94,1.08),fase=.012,ohne='vw',teil=1.3)
def trockenmauer(M,P,unten,oben,d=.55,ton=(1,1,1),layer='bruch',deckel=True,stufe=1.6):   # Mauer aus losen Steinen entlang von Punkten (x,z): links der Laufrichtung liegt der Berg. unten/oben = Hoehe als Funktion von (x,z)
    Q=[]
    for a,b in zip(P,P[1:]):n=max(1,round(math.dist(a,b)/stufe));Q+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    Q.append(tuple(P[-1]));s=0.;q=M.rng;ton=np.array(ton)
    for a,b in zip(Q,Q[1:]):
        L=math.dist(a,b);ya,yb=unten(*a)-.35,unten(*b)-.35;oa,ob=oben(*a),oben(*b);y0=min(ya,yb);f=F((a[0],0,a[1]),(b[0]-a[0],0,b[1]-a[1]),UP);M.off=(s,0.);M.flaeche(f,Polygon([(0,ya),(L,yb),(L,ob),(0,oa)]),layer,ton,raster=1.0,off=(s,0.));g=F((b[0]-f.w[0]*d,0,b[1]-f.w[2]*d),-f.u,UP);M.flaeche(g,Polygon([(0,ob-.7),(L,oa-.7),(L,oa),(0,ob)]),layer,ton*.95,raster=2.,off=(s,1.))
        if deckel:                                       # obenauf grosse flache Steine, leicht schief
            n=max(1,round(L/.55))
            for i in range(n):x0,x1=L*i/n+.01,L*(i+1)/n-.01;y=oa+(ob-oa)*(i+.5)/n;k=F(f.p((x0+x1)/2,y,-d/2),f.u+UP*q.normal()*.05,UP+f.w*q.normal()*.05);M.kasten(k,-(x1-x0)/2,(x1-x0)/2,-.04,q.uniform(.07,.14),-d/2-q.uniform(.02,.08),d/2+q.uniform(.02,.08),'basalt' if layer=='lavastein' else 'bruch',ton*q.uniform(.85,1.2),fase=.03,ohne='v',teil=1.)
        s+=L
def pigna(M,p,h=.52,ton=(.10,.55,.30)):                  # Pinienzapfen aus glasierter Keramik, auf Sizilien ein Gluecksbringer
    p=np.asarray(p,float);M.dreh(p,[(h*.24,0),(h*.24,h*.05),(h*.12,h*.09),(h*.12,h*.15)],12,'putz',KALK_*.9);q=[(0,h*.14)]
    for i in range(7):t=(i+.5)/7;r=h*.33*math.sin(math.pi*(t*.80+.16))**.8;y=h*(.16+t*.80);q+=[(r,y-h*.02),(r*.80,y+h*.055)]
    M.dreh(p,q+[(0,h*1.0)],12,'putz',ton,extra=LACK,glatt=False)
def feuerschale(M,x,y,z,h=1.15,r=.56):                   # Sockel mit Bronzeschale; die Flammen macht src/feuer.js
    o=v3(x,y,z);f=F(o,(1,0,0),UP);M.kasten(f,-.42,.42,-.3,.14,-.42,.42,'quader',LAVA_*1.3,fase=.03,ohne='v');M.dreh(o,[(.30,.14),(.33,.20),(.26,.28),(.22,h*.55),(.25,h*.86),(.34,h*.92),(.34,h)],14,'quader',KALK_*.95);M.dreh(o+UP*h,[(.12,0),(.20,.05),(r*.82,.20),(r,.34),(r*1.05,.36),(r*1.05,.40),(r*.94,.38),(r*.70,.26),(0,.20)],20,'kupfer',BRONZE*1.6,extra=BLANK)
    for k in range(9):a=k*2.4;d=r*.60*math.sqrt((k+.5)/9);M.balken(o+v3(math.cos(a)*d-.15,h+.30+.04*(k%3),math.sin(a)*d),o+v3(math.cos(a)*d+.15,h+.34+.05*(k%2),math.sin(a)*d+.10),.06,.06,layer='balken',tint=(.5,.42,.36),fase=0)
    return [round(float(v),3) for v in (x,y+h+.34,z)]
def fahnenmast(M,p,h,ton=(1.5,1.48,1.4)):                # Mast mit Goldkugel
    p=np.asarray(p,float);M.rohr([p,p+UP*h*.6,p+UP*h],[.055,.045,.032],'lack',ton,n=7);ball_(M,p+UP*(h+.07),.085,GOLD_)
def fahne(M,p,h,lang=1.7,hoch=.95,ton=(.80,.12,.08),ton2=(1.5,1.45,1.3),wind=(1,0,.35)):   # wehende Fahne mit Schwalbenschwanz, von beiden Seiten sichtbar
    p=np.asarray(p,float)+UP*(h-.08);d=ein(np.array(wind,float));s=np.cross(UP,d);n=10;G=[]
    for i in range(n+1):t=i/n;w=s*math.sin(t*5.2)*.16*t**.7*lang+UP*(-.16*t*t*lang);G.append([p+d*lang*t*(1 if j in (0,4) else 1-.16*(1-abs(j-2)/2)*(i==n))+w-UP*hoch*(j/4) for j in range(5)])
    for rk in (0,1):
        for i in range(n):
            for j in range(4):q=[G[i][j+1],G[i+1][j+1],G[i+1][j],G[i][j]];M.quad(*(q[::-1] if rk else q),'putz',np.array(ton if j in (0,3) else ton2)*(1. if not rk else .9),extra=0)
# ---------- Arena ----------
def arena(M,boden):
    """Halbrund im Hang: neun Sitzreihen, Treppengassen, oben ein Ring aus Bogen, unten die Buehne mit Mosaik. Liefert Orte fuer Schalen und Fahnen"""
    A=ARENA;Y=A['y'];c=v3(A['x'],Y,A['z']);R0,tr,hub,n=11.2,.867,A['hub'],A['reihen'];NO=-math.pi/2;W=math.radians(112);q=M.rng;aus=dict(schalen=[],fahnen=[]);ri=lambda a:v3(math.sin(a),0,-math.cos(a))      # a = Winkel von Norden nach Osten
    for i in range(n):
        r0=R0+tr*i;y0,y1=hub*i,hub*(i+1);k=14;t=KALK_*np.array((.80,.78,.74))*q.uniform(.94,1.04)
        for j in range(k):
            a0=NO-W+2*W*j/k;a1=NO-W+2*W*(j+1)/k;M.dreh(c,[(r0+tr+.02,y1),(r0-.04,y1),(r0-.06,y1-.03),(r0-.05,y1-.09),(r0+.07,y1-.13)],5,'quader',t*q.uniform(.90,1.07),von=a0,bis=a1,glatt=False,umf=(r0+.3)*2*math.pi)
            if i in (0,3,6):M.dreh(c,[(r0+.07,y1-.13),(r0+.07,y0)],5,'kacheln',(1,1,1),von=a0,bis=a1,glatt=False,uvs=1.)
            else:M.dreh(c,[(r0+.07,y1-.13),(r0+.05,y0)],5,'quader',t*q.uniform(.80,.92),von=a0,bis=a1,glatt=False)
        for a in (-92,-55,-18,18,55,92):
            a=math.radians(a);d=ri(a);f=F(c+d*r0+UP*y0,np.cross(UP,-d),UP);M.kasten(f,-.58,.58,-.02,hub/2,0,tr/2,'quader',LAVA_*q.uniform(1.25,1.5),fase=.012,ohne='vw')
    yo=hub*n;RA=20.45;M.dreh(c,[(21.4,-1.6),(21.4,yo),(R0+tr*n,yo)],56,'lavastein',(1,1,1),von=NO-W,bis=NO+W,glatt=False);M.dreh(c,[(21.42,yo+.008),(R0+tr*n,yo+.008)],56,'pflaster',(1.1,1.08,1.05),von=NO-W,bis=NO+W,glatt=False)
    # Ring aus Rundbogen
    nb=21;da=2*W/nb;b=2*RA*math.tan(da/2);H=4.15;d2=.40;bo=bogen(0,0,2.35,3.25,1.175,16);wand=Box(-b/2,0,b/2,H)
    for j in range(nb):
        a=-W+da*(j+.5);d=ri(a);f=F(c+d*RA+UP*yo,np.cross(UP,-d),UP);t=np.array(PUTZ['ocker'])*q.uniform(.90,1.0)
        for s,g in ((1,f.ab(0,0,d2)),(-1,F(f.p(0,0,-d2),-f.u,UP))):M.flaeche(g,wand.difference(bo),'putz_alt',t,raster=1.5,off=(j*1.7,0));gewaende(M,g,0,0,2.35,3.25,1.175,br=.26,vor=.05,ton=KALK_*.96,schluss=True)
        M.leibung(f.ab(0,0,d2),bo,0,-2*d2,'quader',KALK_*.85,offen=[lambda m,d:m[1]<.02])
    for j in range(nb+1):                                # Pfeiler aus Lavastein mit Kapitell und Keramikzapfen
        a=-W+da*j;d=ri(a);f=F(c+d*RA/math.cos(da/2)+UP*yo,np.cross(UP,-d),UP);M.kasten(f,-.44,.44,-.02,.42,-.62,.62,'quader',KALK_*.85,fase=.03,ohne='v');M.kasten(f,-.36,.36,.42,H-.42,-.54,.54,'lavastein',(1,1,1),fase=.02,ohne='vV',teil=1.1);M.kasten(f,-.44,.44,H-.42,H-.02,-.62,.62,'quader',KALK_*.92,fase=.04)
        if j in (0,nb):M.kasten(f,-.60,.60,H-.06,H+.62,-.80,.80,'quader',KALK_*.92,fase=.05)
        if j%4==1:aus['fahnen'].append(f.p(0,H+.55,0))
        else:pigna(M,f.p(0,H+.52,0),.62,((.08,.50,.28),(.10,.28,.78),(1.2,.72,.10))[j%3])
    k=1/math.cos(da/2);R=RA*k;M.dreh(c+UP*(yo+H-.02),[(R+.46,0),(R+.50,.10),(R+.66,.26),(R+.66,.40),(R+.50,.54),(R-.50,.54),(R-.66,.40),(R-.66,.26),(R-.50,.10),(R-.46,0)],nb,'quader',KALK_*.95,von=NO-W,bis=NO+W,glatt=False)
    # Endmauern der Raenge, in Stufen
    for s in (-1,1):
        d=ri(s*W);f=F(c,d,UP);p=[(R0-.5,-1.3),(21.5,-1.3),(21.5,yo+.95),(R0+tr*n-.2,yo+.95)]
        for i in range(n-1,-1,-1):p+=[(R0+tr*i-.2,hub*(i+1)+.95)]+([(R0+tr*i-.2,hub*i+.95)] if i else [(R0+tr*i-.2,.95),(R0-.5,.95)])
        P=Polygon(p);P=P if P.exterior.is_ccw else Polygon(list(P.exterior.coords)[::-1]);w0,w1=(0,.55) if s>0 else (-.55,0);platte(M,f,P,w0,w1,'lavastein',(1,1,1),raster=1.5);pf=f.p(R0-.5,0,(w0+w1)/2);pfeiler(M,pf[0],Y,pf[2],.72,1.55)
        for i in range(n+1):x0=R0+tr*i-.28;x1=(R0+tr*(i+1)-.16) if i<n else 21.6;y=(hub*(i+1) if i<n else yo)+.95;M.kasten(f,x0 if i else R0-.55,x1,y,y+.11,w0-.07,w1+.07,'quader',KALK_*.88,fase=.02)
    # Buehne: Steinkreis mit Strahlen und Kachelbild in der Mitte
    o=c+UP*.03;M.dreh(o,[(10.62,-.25),(10.62,.035),(10.55,.05),(9.75,.05)],72,'quader',LAVA_*1.45,glatt=False)
    for j in range(24):a=2*math.pi*j/24;M.dreh(o,[(9.77,.045),(3.3,.045)],3,'quader',(KALK_*.74 if j%2 else LAVA_*1.9)*q.uniform(.95,1.05),von=a,bis=a+math.pi/12)
    M.dreh(o,[(3.34,.05),(2.9,.05)],48,'quader',KALK_*.9);M.dreh(o,[(2.92,.045),(2.55,.045)],48,'putz',(.06,.20,.62),extra=LACK);M.dreh(o,[(2.57,.046),(0,.046)],48,'kacheln',(1,1,1));g=F(o+UP*.052,(1,0,0),(0,0,-1));E=[(-1.05,-1.15),(1.05,-1.15),(.30,.25),(.30,1.0),(.42,1.14),(-.42,1.14),(-.30,1.0),(-.30,.25)];M.flaeche(g,Polygon(E).buffer(.14,join_style=1),'putz',(1.6,1.55,1.4),raster=9,extra=LACK);M.flaeche(g,Polygon(E),'putz',(.07,.24,.70),raster=9,w=.004,extra=LACK);M.flaeche(g,Polygon([(-.90,-1.05),(.90,-1.05),(.42,-.15),(-.42,-.15)]),'kupfer',GOLD_,raster=9,w=.008,extra=BLANK)
    for a in (-112,-74,-37,37,74,112):d=ri(math.radians(a));p=c+d*10.98 if abs(a)<100 else c+d*9.6;aus['schalen'].append(feuerschale(M,p[0],Y+.03,p[2]) if abs(a)>100 else feuerschale(M,p[0]-d[0]*.45,Y+.05,p[2]-d[2]*.45))
    return aus
TORB=5.0;TORH=5.1
def arenator(M,boden):                                   # Stadttor: zwei Tuerme aus Lavastein und gelbem Putz, dazwischen der Bogen mit Schriftzug
    A=ARENA;Y=A['y'];f=F((A['x'],Y,A['tor']),(1,0,0),UP);aus=dict(fahnen=[],schalen=[]);pz=np.array(PUTZ['ocker']);th=8.3;q=M.rng
    for s in (-1,1):
        B=f.ab(s*5.15-1.85,0,.55);b=t=3.7;S,N_,R=seiten(B,b,t);M.off=(s*1.3,.4)
        for g in (B,S,N_,R):
            lo=[bogen(b/2,4.7,.95,1.95,.475,10)] if g is not (N_ if s>0 else S) or 1 else [];M.flaeche(g,Box(0,2.3,b,th).difference(lo[0]),'putz_alt',pz,raster=1.3,off=M.off);M.leibung(g,lo[0],0,-.3,'putz_alt',pz*.85);M.flaeche(g,lo[0],'putz',(.045,.04,.04),raster=9,w=-.3);gewaende(M,g,b/2,4.7,.95,1.95,.475,br=.16,ton=KALK_,schluss=True);platte(M,g,Box(-.10,-.8,b+.10,2.3),-.1,.10,'lavastein',(1,1,1),raster=1.3,rueck=False);ecken(M,g,b,2.45,th-.55,ton=LAVA_)
        P=RECHT(b,t);gesims(M,B.ab(0,2.28,0),P,[(.10,0),(.17,.02),(.17,.13),(.02,.20),(0,.20)],ton=KALK_*.95);gesims(M,B.ab(0,th-.38,0),P,KRANZ);M.kasten(B,-.20,b+.20,th,th+.12,-t-.20,.20,'quader',KALK_*.9)
        for g in (B,S,N_,R):                             # Zinnen
            for i in range(4):u=-.18+(b+.36-.66)*i/3;M.kasten(g,u,u+.66,th+.12,th+.95,-.30,.18,'lavastein',(1,1,1),fase=.015,ohne='v',teil=1.);M.kasten(g,u-.05,u+.71,th+.95,th+1.05,-.35,.23,'quader',KALK_*.9,fase=.02)
        aus['fahnen'].append(B.p(b/2,th+.12,-t/2));aus['schalen'].append(feuerschale(M,f.p(s*4.15,0,1.35)[0],Y,f.p(0,0,1.35)[2],1.0,.46))
    bo=bogen(0,-.3,TORB,TORH+.3,TORB/2,20);W=Box(-3.35,-.6,3.35,7.1)
    for g in (f,F(f.p(0,0,-1.9),-f.u,UP)):M.flaeche(g,W.difference(bo),'putz_alt',pz,raster=1.1);gewaende(M,g,0,0,TORB,TORH,TORB/2,br=.42,vor=.10,ton=KALK_,schluss=True)
    M.leibung(f,bo,0,-1.9,'quader',KALK_*.85,offen=[lambda m,d:m[1]<-.2]);gesims(M,f.ab(0,6.95,0),[(-3.35,0),(3.35,0)],KRANZ,zu=False);gesims(M,f.ab(0,6.95,-1.9),[(3.35,0),(-3.35,0)][::1],KRANZ,zu=False) if 0 else M.kasten(f,-3.35,3.35,6.95,7.33,-2.1,-1.9,'quader',KALK_*.9);M.kasten(f,-3.35,3.35,7.30,7.45,-1.95,.05,'quader',KALK_*.9)
    gi=Polygon([(-3.1,7.45),(3.1,7.45),(1.7,8.25),(.95,8.35),(.8,9.05)]+[(.8*math.cos(t),9.05+.62*math.sin(t)) for t in np.linspace(.2,math.pi-.2,9)]+[(-.8,9.05),(-.95,8.35),(-1.7,8.25)]);platte(M,f,gi,-.55,-.10,'putz_alt',pz,raster=1.2);platte(M,f,gi.difference(gi.buffer(-.13)),-.10,-.02,'quader',KALK_,rueck=False)
    e=f.ab(0,8.62,-.10);M.dreh(e.o,[(.60,0),(.60,.06),(.52,.10),(.50,.05)],28,'quader',KALK_,achse=e.w);M.flaeche(e,kreis(0,0,.50),'putz',BLAUS,raster=9,w=.03,extra=LACK);platte(M,e,Polygon([(-.27,-.28),(.27,-.28),(.08,.06),(.08,.25),(.11,.30),(-.11,.30),(-.08,.25),(-.08,.06)]),.03,.075,'kupfer',GOLD_,extra=BLANK,rueck=False)
    M.kasten(f,-2.35,2.35,5.83,6.63,.02,.16,'lack',(.13,.40,1.15),fase=.03,ohne='w');p=Box(-2.28,5.90,2.28,6.56);platte(M,f,p.difference(p.buffer(-.05,join_style=2)),.16,.18,'kupfer',GOLD_,extra=BLANK,rueck=False);schrift(M,f,'ARENA',0,6.23,.42,'kupfer',GOLD_,w=.16,d=.05,weit=.26,extra=BLANK)
    M.kasten(f,-3.35,3.35,-.3,.03,-2.0,.35,'quader',LAVA_*1.4,fase=.02,ohne='v',teil=1.3);aus['lampen']=[]
    # Mauern vom Tor bis zu den Raengen
    for s in (-1,1):
        e=(A['x']+s*21.0*math.sin(math.radians(112)),A['z']-21.0*math.cos(math.radians(112)));a=(A['x']+s*6.95,A['tor']-2.2);k=6;L=[(a[0]+(e[0]-a[0])*i/k,a[1]+(e[1]-a[1])*i/k) for i in range(k+1)];wangenmauer(M,[(x,max(boden(x,z),Y-.6),z) for x,z in L],2.5,.5);[pfeiler(M,x,max(boden(x,z),Y-.6),z,.76,2.95) for x,z in L[2:-1:2]]
    return aus
def torfluegel(M,offen):                                 # zwei schwere Holzfluegel mit Eisenbaendern; offen stehen sie nach innen
    A=ARENA;b=TORB/2;hr=TORH-TORB/2
    for s in (-1,1):
        o=v3(A['x']+s*(b-.02),A['y']+.05,A['tor']-.95);a=math.radians(82) if offen else 0;u=v3(-s*math.cos(a),0,-math.sin(a));f=F(o,u,UP);P=Polygon([(0,0),(b-.03,0),(b-.03,TORH-.04)]+[(b-b*math.cos(t)*.985,hr+b*.985*math.sin(t)) for t in np.linspace(math.pi/2-.02,0,9)]);P=P if P.exterior.is_ccw else Polygon(list(P.exterior.coords)[::-1]);platte(M,f,P,-.07,.07,'planken',(.78,.48,.33),raster=.9)
        for v in (.35,1.55,2.75):M.kasten(f,.02,b-.12,v,v+.13,-.085,.085,'eisen',EISENT,fase=.008);[M.dreh(f.p(x,v+.065,w),[(.04,0),(.03,.02),(0,.03)],6,'eisen',(.3,.3,.33),achse=f.w*np.sign(w)) for x in np.linspace(.25,b-.3,5) for w in (-.085,.085)]
        for w in (-.09,.09):M.rohr([f.p(b-.35,1.25+.13*math.cos(t),w*1.25+0*.1)+f.u*.13*math.sin(t) for t in np.linspace(0,2*math.pi,13)],.018,'eisen',(.34,.34,.36),n=6)
        if not offen and s>0:M.kasten(F(v3(A['x'],A['y']+.05,A['tor']-.95),(1,0,0),UP),-1.1,1.1,1.95,2.17,.085,.20,'planken',(.62,.38,.26),fase=.02)
def goldkolben(M,x,y,z):                                 # Denkmal nach dem Sieg: goldener Kolben auf einem Sockel mit Kacheln
    o=v3(x,y,z);f=F(o,(1,0,0),UP);M.kasten(f,-.82,.82,-.4,.16,-.82,.82,'quader',LAVA_*1.4,fase=.03,ohne='v');M.kasten(f,-.56,.56,.16,1.12,-.56,.56,'quader',KALK_*.9,fase=.02,ohne='v')
    for g in (f.ab(0,0,.56),*[F(o+w*.56,np.cross(UP,w),UP) for w in (v3(1,0,0),v3(-1,0,0),v3(0,0,-1))]):M.flaeche(g,Box(-.45,.30,.45,.90),'kacheln',(1,1,1),raster=9,w=.012)
    M.kasten(f,-.66,.66,1.12,1.26,-.66,.66,'quader',KALK_,fase=.03);M.kasten(f.ab(0,0,.66),-.42,.42,1.135,1.245,0,.012,'kupfer',MESS,extra=BLANK);schrift(M,f.ab(0,0,.66),'GOLDENER KOLBEN',0,1.19,.050,'putz',(.05,.04,.03),w=.012,d=.002,font='LiberationSans-Bold')
    k=.155;M.dreh(o+UP*1.26,[(.50,0),(.50,.05),(.42,.08)],30,'kupfer',GOLD_,extra=BLANK);M.dreh(o+UP*1.33,[(r*k,h*k) for r,h in GK['profil'][:-2]]+[(0,GK['profil'][-2][1]*k)],30,'kupfer',GOLD_,extra=BLANK)
# ---------- Alte Mine ----------
def tunnelpunkt(L,z):P=sorted(L,key=lambda p:-p[1]);x=float(np.interp(-z,[-p[1] for p in P],[p[0] for p in P]));x2=float(np.interp(-(z-.3),[-p[1] for p in P],[p[0] for p in P]));return v3(x,STOLLEN['y'],z),ein(v3(x2-x,0,-.3))
def mundloch(M):                                         # Portal aus Lavastein mit Holzrahmen
    S=STOLLEN;c=v3(21.,S['y'],S['mund']+.15);f=F(c,(1,0,0),UP);r,hw=1.95,1.38;b0=3.7;ho=4.75;tief=1.5;ln=[(-r,-.05),(-r,hw)]+[(-r*math.cos(t),hw+r*math.sin(t)) for t in np.linspace(0,math.pi,16)[1:-1]]+[(r,hw),(r,-.05)];loch=Polygon(ln)
    W=Polygon([(-b0,-.8),(b0,-.8),(b0,ho-.9),(b0-1.1,ho-.9),(b0-1.1,ho-.3),(-b0+1.1,ho-.3),(-b0+1.1,ho-.9),(-b0,ho-.9)]);M.flaeche(f,W.difference(loch),'lavastein',(1,1,1),raster=1.2);M.leibung(f,W,0,-tief,'lavastein',(.9,.9,.9),aussen=True,teil=1.4);M.flaeche(F(f.p(0,0,-tief),-f.u,UP),Polygon([(-x,y) for x,y in W.exterior.coords][::-1]).difference(loch.buffer(.35)),'lavastein',(.85,.85,.85),raster=1.8)
    for a,b,y in ((-b0-.08,-b0+1.1,ho-.9),(b0-1.1,b0+.08,ho-.9),(-b0+1.0,b0-1.0,ho-.3)):M.kasten(f,a,b,y,y+.18,-tief,.12,'quader',KALK_*.8,fase=.03,ohne='w',teil=1.6)
    for i in range(13):                                  # Bogensteine, abwechselnd hell und dunkel wie in Catania
        a,b=math.pi*i/13+.012,math.pi*(i+1)/13-.012;R0,R1=r-.01,r+(.60 if i==6 else .46);v=.14 if i==6 else .08;P=lambda R,t,w:f.p(-R*math.cos(t),hw+R*math.sin(t),w);to=(KALK_*.9 if i%2==0 else LAVA_*1.6)*M.rng.uniform(.9,1.05);M.quad(P(R0,a,v),P(R0,b,v),P(R1,b,v),P(R1,a,v),'quader',to);M.quad(P(R1,a,v),P(R1,b,v),P(R1,b,0),P(R1,a,0),'quader',to*.8);M.quad(P(R0,b,v),P(R0,a,v),P(R0,a,-.35),P(R0,b,-.35),'quader',to*.8);[M.quad(*(z if s>0 else z[::-1]),'quader',to*.7) for t,s in ((a,1),(b,-1)) for z in [[P(R0,t,0),P(R0,t,v),P(R1,t,v),P(R1,t,0)]]]
    [M.kasten(f,s*(r+.23)-.24,s*(r+.23)+.24,hw*i/3+.01,hw*(i+1)/3-.01,-.32,.08,'quader',(KALK_*.9 if i%2==0 else LAVA_*1.6)*M.rng.uniform(.9,1.05),fase=.02) for s in (-1,1) for i in range(3)];schild(M,f.ab(0,0,.03),'ALTE MINE',0,ho-.02+.38,3.0,.46,(.20,.13,.08),GOLD_);[M.balken(f.p(s*1.3,ho-.2,-.1),f.p(s*1.3,ho+.55,-.05),.10,.10,tint=(.8,.6,.45)) for s in (-1,1)]
    return [an.laterne(M,*f.p(s*(r+1.05),2.7,.02),arm=tuple(f.w)) for s in (-1,1)]
def stollen(M):                                          # Gang mit Tuerstoecken, hinten eine Kammer mit Malachit. Liefert Lampen
    S=STOLLEN;L=stollenlinie();q=np.random.default_rng(3);St=lambda a,b,s:[tunnelpunkt(L,z) for z in np.linspace(a,b,max(2,int(round(abs(b-a)/s))+1))];aus=[];z0=S['mund']+.1;z1=-114.6;kx,kz,ka,kb,kh=S['kammer'];hw=1.38
    gewoelbe(M,St(z0,z0-1.5,.5),1.95,hw,'lavastein',(.95,.95,.95));gewoelbe(M,St(z0-1.4,z1,.45),2.15,hw,'basalt',(1.25,1.18,1.12),.15,5)
    B=St(z0+.3,z1+.1,.6);G=[[c+ein(np.cross(d,UP))*x+UP*(.015+y) for x,y in ((-2.4,.05),(-1.2,0),(0,0),(1.2,0),(2.4,.05))] for c,d in B];au.haut(M,G,'weg',(.72,.68,.66),mitte=G[0][2]-UP*50)
    zs=np.arange(z0-2.0,z1+.3,-1.7)
    for i,z in enumerate(zs):
        c,d=tunnelpunkt(L,z);s=ein(np.cross(d,UP));ho=lambda:np.array((.95,.74,.58))*q.uniform(.85,1.15);[M.rohr([c+s*e*1.86-UP*.05,c+s*e*1.62+UP*2.66],.105,'balken',ho(),n=8) for e in (-1,1)];M.rohr([c-s*1.84+UP*2.77,c+s*1.84+UP*2.77],.12,'balken',ho(),n=8)
        if i<len(zs)-1:
            c2,_=tunnelpunkt(L,zs[i+1]);[M.balken(c+s*x+UP*2.91,c2+s*x+UP*2.91,.30,.035,layer='planken',tint=np.array((.85,.68,.55))*q.uniform(.75,1.2),fase=0) for x in (-1.2,-.6,0,.6,1.2)]
        if i%2==0:aus.append(grubenlampe(M,c+s*.55+UP*2.66))
    # Kammer: Kuppel aus Fels, Oeffnung nach Sueden zum Gang
    n,m=34,13;R1=glattes_rauschen(q,m,n,4)*.10+glattes_rauschen(q,m,n,2)*.06;P=np.zeros((m,n+1,3))
    for i in range(m):
        t=i/(m-1);v=min(1.,t*1.12);rr=math.sqrt(max(0,1-max(0,(v-.30)/.70)**2.2));y=-.1+kh*v
        for j in range(n+1):a=2*math.pi*j/n;k=rr*(1+(R1[i,j%n] if i<m-1 else 0))*(1+.07*math.sin(3*a+.6));P[i,j]=(kx+ka*1.03*k*math.cos(a),S['y']+y+(R1[i,j%n]*.5 if 0<i<m-1 else 0),kz+kb*1.03*k*math.sin(a))
    I=[];T_=[]
    for i in range(m-1):
        for j in range(n):
            e=P[i:i+2,j:j+2].reshape(-1,3).mean(0)
            if e[2]>kz+1.2 and abs(e[0]-20.7)<2.0 and e[1]<S['y']+3.1:continue
            a=i*(n+1)+j;I+=[a,a+1,a+n+1,a+1,a+n+2,a+n+1]
    V=P.reshape(-1,3);I=np.array(I).reshape(-1,3);mi=v3(kx,S['y']+1.6,kz);fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);um=(fn*(mi-V[I[:,0]])).sum(1)<0;I[um]=I[um][:,::-1];N=np.zeros_like(V);fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);[np.add.at(N,I[:,k],fn) for k in range(3)];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);uv=np.stack([np.arctan2(V[:,2]-kz,V[:,0]-kx)*4.,V[:,1]],1);M.add(V,N,uv,I,'basalt',(1.30,1.22,1.15))
    M.dreh(v3(kx,S['y']+.02,kz),[(ka*1.05,0),(0,0)],28,'weg',(.70,.67,.66))
    for a,y,l,nei in ((-2.5,1.1,1.5,.5),(-1.9,1.9,1.3,-.35),(-1.1,1.2,1.7,.3),(-.35,1.7,1.4,-.5),(.25,.9,1.2,.4),(3.3,1.0,1.3,.35)):   # Malachitadern
        H=[]
        for t in np.linspace(0,1,10):
            aa=a+(t-.5)*l/ka*1.1;yy=y+nei*(t-.5)*2;br=.05+.15*math.sin(math.pi*t)*(1+.35*math.sin(t*11+a));z=[]
            for e in (-1,0,1):y_=yy+e*br;v=(y_+.1)/kh;rr=math.sqrt(max(.02,1-max(0,(v-.30)/.70)**2.2))*.945*(1+.07*math.sin(3*aa+.6))-(.0 if e else .02);z.append(v3(kx+ka*rr*math.cos(aa),S['y']+y_,kz+kb*rr*math.sin(aa)))
            H.append(z)
        au.haut(M,H,'kupfer',MALACHIT,ERZ,mitte=mi*v3(1,0,1)*-1+np.mean([h[1] for h in H],0)*2)
    for i,(a,r_,s) in enumerate(((-2.2,3.1,.42),(-1.4,3.2,.55),(-.7,3.3,.38),(.0,3.5,.46),(2.9,3.4,.40))):p=v3(kx+r_*math.cos(a)*1.05,S['y']+s*.35,kz+r_*.9*math.sin(a));brocken(M,p,s,30+i,'kupfer',np.array(MALACHIT)*q.uniform(.7,1.2),.8,10,.2,ERZ);brocken(M,p+v3(.5,-.1,.3),s*.6,50+i,'basalt',(1.2,1.15,1.1),.8,10)
    aus.append(grubenlampe(M,v3(kx,S['y']+kh-.25,kz)));aus.append(grubenlampe(M,v3(kx-2.2,S['y']+kh*.80,kz-.6)));return aus
def minenhof(M,boden):                                   # Gleis, Halden aus Malachit und Eisenerz, Schuppen, Werkzeug
    y=STOLLEN['y'];P=[(20.3,-113.6,y),(20.7,-109.,y),(20.7,-104.,y),(19.,-99.4,y),(14.6,-95.6,y),(13.,-90.,y),(13.,-86.6,y)];erzgleis(M,[(a,b,max(boden(a,b),y-.1)+.01) for a,b,_ in kurve(P,4)]);f=F((13.,y+.15,-86.1),(0,0,1),UP);M.balken((12.3,y+.55,-85.9),(13.7,y+.55,-85.9),.26,.26,tint=(.9,.7,.55));[M.balken((x,y-.3,-85.9),(x,y+.7,-85.9),.2,.2,tint=(.8,.6,.48)) for x in (12.5,13.5)]
    au.haufen(M,32.2,boden(32.2,-97.8),-97.8,2.3,1.35,'basalt',(.95,1.0,.92),3,misch=(.40,1.55,.85),extra=ERZ);au.haufen(M,4.2,boden(4.2,-87.6),-87.6,2.5,1.5,'eisen',(2.0,1.35,1.10),4,misch=(1.3,1.2,1.25),extra=ERZ);tafel_frei(M,33.4,boden(33.4,-95.0),-95.0,120,('KUPFERERZ','(MALACHIT)'),1.4,(.05,.34,.20));tafel_frei(M,7.4,boden(7.4,-85.8),-85.8,70,('EISENERZ',),1.3,(.42,.16,.08))
    q=np.random.default_rng(5)
    for i in range(34):
        a=q.uniform(0,6.28);x,z=((32.2,-97.8),(4.2,-87.6))[i%2];d=q.uniform(2.3,3.6);X,Z_=x+math.cos(a)*d,z+math.sin(a)*d;s=q.uniform(.07,.20);brocken(M,(X,boden(X,Z_)+s*.3,Z_),s,i,'kupfer' if i%2==0 else 'eisen',np.array(MALACHIT)*q.uniform(.5,1.1) if i%2==0 else np.array((2.,1.3,1.1))*q.uniform(.7,1.1),.8,8,.2,ERZ)
    # Schuppen fuer Helme und Lampen
    g=rahmen(36.4,boden(36.4,-87.6)-.02,-87.6,0);b,t=4.2,3.;H=(1.0,.76,.58);[M.balken(g.p(u,-.3,w),g.p(u,2.5+(.55 if w>-1 else 0),w),.16,.16,tint=H) for u in (-b/2,b/2) for w in (0,-t)];[M.balken(g.p(-b/2-.2,2.5+(.55 if w>-1 else 0),w),g.p(b/2+.2,2.5+(.55 if w>-1 else 0),w),.14,.18,tint=H) for w in (0,-t)]
    for i in range(round(b/.24)):u=-b/2+.24*i;M.kasten(g,u,u+.225,0,2.45,-t-.05,-t,'planken',np.array((1.1,.86,.66))*q.uniform(.75,1.15),ohne='vV')
    for s in (-1,1):
        for i in range(round(t/.24)):w=-t+.24*i;M.kasten(F(g.p(s*b/2,0,w),g.w,UP),0,.225,0,2.45+.16*i*.24/.3*.0,-.025,.025,'planken',np.array((1.1,.86,.66))*q.uniform(.75,1.15),ohne='vV')
    o=g.p(-b/2-.35,3.15,.45);n=g.w*-1;k=F(o,g.u,ein(-g.w*(t+.9)-UP*.62));M.flaeche(k if k.w[1]>0 else F(g.p(b/2+.35,3.15,.45),-g.u,k.v),Box(0,0,b+.7,t+1.1),'planken_grau',(1.1,1.0,.92),raster=1.4);M.flaeche(k if k.w[1]<0 else F(g.p(b/2+.35,3.11,.45),-g.u,k.v),Box(0,0,b+.7,t+1.1),'planken',(.8,.62,.5),raster=1.4)
    tb=F(g.p(0,0,-t+.45),g.u,UP);tisch(M,tb,3.0,.7,.85,(1.1,.9,.72))
    for i in range(4):p=tb.p(-1.1+.55*i,.85,.05);M.dreh(p,[(.17,0),(.17,.02),(.125,.03),(.125,.07),(.09,.13),(0,.15)],14,'lack',((1.2,.72,.05),(.85,.10,.07),(1.2,.72,.05),(1.6,1.55,1.45))[i],extra=LACK);M.dreh(p+v3(-.13,.07,0),[(.03,0),(.03,.03),(0,.035)],8,'putz',(1.4,1.2,.8),achse=(-1,.2,0),extra=LACK)
    for i,(u,v) in enumerate(((-1.5,1.5),(-.9,1.6),(.2,1.55),(1.2,1.5))):pp=g.p(u,v,-t+.06);M.rohr([pp-UP*.55,pp+UP*.35],.018,'planken',(1.4,1.0,.7),n=6);M.rohr([pp+UP*.30-g.u*.26-UP*.10,pp+UP*.36,pp+UP*.30+g.u*.26-UP*.10],[.008,.022,.008],'eisen',(.5,.5,.55),n=6)
    return g
# ---------- Zitronenhain ----------
def hain(M,boden,LUECKEN=((2.,1.95),)):                  # fuenf Trockenmauern mit Treppen dazwischen
    H=[w for w in WEGE if w['n'] in ('hain','hainrund')]
    for w in H:
        for a,b in zip(w['p'],w['p'][1:]):
            if b[2]-a[2]>.5:treppe(M,(a[0],a[1],a[2]),(b[0],b[1],b[2]),w['b']-.1,.15);d=np.array((b[0]-a[0],b[1]-a[1]));d/=math.hypot(*d);o=np.array((-d[1],d[0]))*(w['b']+.12);[wangenmauer(M,[(a[0]+s*o[0]-d[0]*.1,a[2],a[1]+s*o[1]-d[1]*.1),(b[0]+s*o[0]+d[0]*.1,b[2],b[1]+s*o[1]+d[1]*.1)],.34,.36,'bruch',(1,1,1),KALK_*.7) for s in (-1,1)]
    for i,L in enumerate(MAUERLINIE):
        frei=lambda x,z:all(strecke_([(p[0],p[1]) for p in w['p']],x,z)>w['b']+.30 for w in H);T_=[]
        for a,b in zip(L,L[1:]):
            n=max(1,round(math.dist(a,b)/.4));T_+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
        T_.append(L[-1]);lauf=[]
        for p in T_+[None]:
            if p and frei(*p):lauf.append(p);continue
            if len(lauf)>3:trockenmauer(M,lauf[::4]+([lauf[-1]] if (len(lauf)-1)%4 else []),lambda x,z:min(boden(x-.9,z),STUFEN[i]),lambda x,z:min(STUFEN[i+1],boden(x+1.6,z)+.1)+.22,ton=np.array((1.12,1.08,1.0))*(1+.05*(i%2)))
            lauf=[]
def strecke_(p,x,z):
    d=1e9
    for a,b in zip(p,p[1:]):ax,az,bx,bz=a[0],a[1],b[0],b[1];l=(bx-ax)**2+(bz-az)**2;t=max(0,min(1,((x-ax)*(bx-ax)+(z-az)*(bz-az))/l)) if l>1e-9 else 0;d=min(d,math.hypot(x-ax-(bx-ax)*t,z-az-(bz-az)*t))
    return d
def zitronenkiste(M,x,y,z,g,saat=1,voll=1.):            # Kiste mit Zitronen
    q=np.random.default_rng(saat);f=rahmen(x,y,z,g);b,t,h=.62,.42,.28;[M.kasten(f,-b/2,b/2,v,v+.075,s*t/2-.012*(s>0),s*t/2+.012*(s<0),'planken',np.array((1.5,1.15,.8))*q.uniform(.85,1.1)) for v in (.02,.11,.20) for s in (-1,1)];[M.kasten(f,s*b/2-.014*(s>0),s*b/2+.014*(s<0),v,v+.075,-t/2,t/2,'planken',np.array((1.5,1.15,.8))*q.uniform(.85,1.1)) for v in (.02,.11,.20) for s in (-1,1)];M.kasten(f,-b/2,b/2,.0,.02,-t/2,t/2,'planken',(1.2,.9,.65))
    for i in range(7):
        for j in range(5):
            if q.random()<voll:kugel(M,f.p(-b/2+.05+i*.087+q.normal()*.006,h-.04+q.uniform(-.01,.035),-t/2+.05+j*.08+q.normal()*.006),.046,'putz',np.array((1.5,1.12,.07))*q.uniform(.85,1.08),n=7,extra=LACK,flach=.9)
def presse(M,B,b=9.,t=7.):                               # Steinhaus mit grossem Tor: Zitronenpresse, Faesser mit Essig. Liefert Lampen
    S,N_,R=seiten(B,b,t);tr=3.5;wd=.5;T_=(1.22,1.16,1.05);K=KALK_*.86;aus=[];to=dict(u=3.1,v=0.,b=3.1,h=2.95,s=1.55);f1=dict(u=7.0,v=1.1,b=1.,h=1.3,s=.14)
    lo=[bogen(3.1,-.5,3.1,3.45,1.55,16),bogen(7.,1.1,1.,1.3,.14)];M.flaeche(B,Box(0,-.6,b,tr).difference(unary_union(lo)),'bruch',T_,raster=1.1);[M.leibung(B,p,0,-wd,'bruch',T_) for p in lo];gewaende(M,B,3.1,0,3.1,2.95,1.55,br=.26,vor=.06,ton=K,schluss=True);gewaende(M,B,7.,1.1,1.,1.3,.14,br=.13,ton=K);fenster(M,B,7.,1.1,1.,1.3,.14,bank=None);laeden(M,B,7.,1.1,1.,1.3,LADEN['gruen'])
    for f,w in ((S,t),(N_,t),(R,b)):o=[dict(u=w*.5,v=1.1,b=1.,h=1.3,s=.14)];p=bogen(w*.5,1.1,1.,1.3,.14);M.flaeche(f,Box(0,-.6,w,tr).difference(p),'bruch',T_,raster=1.3);M.leibung(f,p,0,-.26,'bruch',T_);gewaende(M,f,w*.5,1.1,1.,1.3,.14,br=.13,ton=K);fenster(M,f,w*.5,1.1,1.,1.3,.14,bank=None);laeden(M,f,w*.5,1.1,1.,1.3,LADEN['gruen'],fein=False)
    for f,w in ((B,b),(S,t),(N_,t),(R,b)):ecken(M,f,w,-.2,tr-.1,ton=K*.95)
    D=ziegeldach(M,B,b,t,tr,.40,walm=(0,0));[M.flaeche(f,Polygon([(0,tr),(t,tr),(t/2,tr+D['gi'])]),'bruch',T_,raster=1.3) for f in (S,N_)];kamin(M,B.p(b*.8,tr+D['gi']*.75,-t*.35),.8,ton=(1.3,1.2,1.05))
    # innen: dunkler Raum mit Presse
    a0,a1,d=wd,b-3.4,5.4;[M.flaeche(f,p,'putz_alt',(1.15,1.05,.9),raster=1.5) for f,p in ((B.ab(0,0,-d),Box(a0,0,a1,3.2)),(F(B.p(a0,0,-wd),-B.w,UP),Box(0,0,d-wd,3.2)),(F(B.p(a1,0,-d),B.w,UP),Box(0,0,d-wd,3.2)))];M.quad(B.p(a0,.03,.0),B.p(a1,.03,.0),B.p(a1,.03,-d),B.p(a0,.03,-d),'pflaster',(1.2,1.15,1.1));M.quad(B.p(a0,3.2,-d),B.p(a1,3.2,-d),B.p(a1,3.2,-wd),B.p(a0,3.2,-wd),'planken',(1.2,.95,.75));M.flaeche(B,Box(a0,0,a1,3.2).difference(lo[0]),'putz_alt',(1.1,1.,.86),raster=2,w=-wd,rueck=True)
    c=B.p(3.1,.03,-3.3);H=(1.0,.70,.48);M.dreh(c,[(.95,0),(.95,.34),(.85,.34),(.82,.24),(0,.24)],22,'quader',K);M.kasten(F(c+B.w*.9,B.w,UP),0,.35,.10,.18,-.09,.09,'quader',K*.9,fase=.01);ot.dauben(M,c+UP*.34,[(.56,0),(.58,.45),(.56,.9)],22,np.array(H)*1.2,innen=.05);[ot.reifen(M,c+UP*.34,.585,y,.585,y+.05) for y in (.12,.62)]
    for s in (-1,1):M.kasten(F(c,B.u,UP),s*1.05-.13,s*1.05+.13,0,2.55,-.13,.13,'balken',(1.25,.95,.75),fase=.02)
    M.kasten(F(c,B.u,UP),-1.35,1.35,2.25,2.60,-.17,.17,'balken',(1.25,.95,.75),fase=.02);M.dreh(c,[(.07,1.2),(.07,2.9)],10,'balken',(1.5,1.1,.85));[M.dreh(c+UP*y,[(.07,0),(.10,.03),(.07,.06)],10,'balken',(1.3,1.,.75)) for y in np.arange(1.35,2.25,.085)];M.dreh(c,[(0,1.24),(.50,1.24),(.50,1.34),(.1,1.38)],20,'planken',H);M.balken(c+UP*2.78-B.u*.95,c+UP*2.78+B.u*.95,.08,.08,tint=(1.5,1.1,.85));aus.append(c+UP*2.95+B.w*.8);M.dreh(aus[-1]-UP*.1,[(0,0),(.07,.03),(.07,.16),(0,.2)],10,'putz',(1.5,1.15,.66),extra=LAMPE);M.rohr([aus[-1]+UP*.1,aus[-1]+UP*.5],.01,'eisen',EISENT,n=4)
    for i,(u,w) in enumerate(((1.0,-4.9),(1.7,-5.0),(4.9,-4.9),(5.2,-4.2))):p=B.p(u,.03,w);ot.fass(M,*p,i*40.,1.05)
    for i,(u,w,g) in enumerate(((5.1,.55,0),(5.75,.50,8),(5.4,.52,-4))):p=B.p(u,(.0 if i<2 else .30),w);zitronenkiste(M,p[0],p[1],p[2],90-i*6,i)
    schild(M,B.ab(0,0,.02),'ZITRONENPRESSE',3.1,3.28,2.6,.28,(.10,.34,.20),(1.5,1.4,1.1),gr=.44) if 0 else schild(M,B.ab(0,0,.02),'PRESSE',7.,2.86,1.6,.34,(.10,.30,.18),(1.6,1.5,1.2));return aus
# ---------- Kalkterrassen ----------
def kalkbecken(M,boden):                                 # Kalkterrassen wie in Pamukkale: Becken mit geschwungenen Raendern, Stufe ueber Stufe, davor haengt Kalk in Falten herab wie ein Vorhang. Liefert je Becken Umriss und Wasserhoehe
    K=KALK;q=np.random.default_rng(11);aus=[]
    def rand_(xb,xf,z0,z1,vor,bogen_=None):              # Umriss eines Beckens: hinten, Seite, Boegen nach vorn, Seite, hinten; alle 15 cm ein Punkt
        br=z1-z0;n=max(1,round(br/q.uniform(1.6,2.5)));c=np.cumsum(q.uniform(.7,1.3,n));c=np.concatenate([[0],c/c[-1]])*br+z0;L=[(xb,z0),(xf-.25,z0)]
        for k in range(n):
            a,b=c[k],c[k+1];g=q.uniform(.68,1.)
            for w in np.linspace(.06 if k==0 else .12,.94 if k==n-1 else .88,9):
                t=math.sin(math.pi*w);L.append((xf+vor*((.30 if 0<k<n or n>1 else .1)+.70*g*t**.75)*min(1,(w if k==0 else 1)*4,((1-w) if k==n-1 else 1)*4),(a+b)/2-(b-a)/2*math.cos(math.pi*w)))
        L=np.array(L+[(xf-.25,z1),(xb,z1)]);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]);m=max(8,round(l[-1]/.15));t=np.linspace(0,l[-1],m+1);P=np.stack([np.interp(t,l,L[:,0]),np.interp(t,l,L[:,1])],1)
        for _ in range(3):P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
        return P,t
    def vorhang(P,t,y,yu):                               # Haut aus dem Umriss: duenner Rand, darunter der Faltenwurf, unten auslaufend
        d=np.gradient(P,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6);n=np.stack([d[:,1],-d[:,0]],1);ph=q.random(4)*6.28;H=y-yu;X=t+.16*np.sin(t*2.3+ph[0]);falte=np.abs(np.sin(X*math.pi/.66+ph[1]))**.62;fein=q.random(len(t));fein=.5*fein+.25*(np.roll(fein,1)+np.roll(fein,-1));gross=.5+.5*np.sin(t*.95+ph[3]);ocker=np.clip(np.sin(t*1.7+ph[0]*2)+.6*np.sin(t*4.1+ph[1])-.25,0,1)
        pr=[(-.30,-.5,0),(-.17,-.07,0),(-.08,.040,0),(.01,.052,0),(.075,.015,.05)];f_=(.09,.24,.42,.60,.80,1.);R=[];T_=[];hoch=.022*np.sin(t*2.9+ph[2])
        for a,e,k in pr:R.append(np.stack([P[:,0]+n[:,0]*a,y+e+hoch*(a>-.15),P[:,1]+n[:,1]*a],1));T_.append(np.full(len(t),1.03))
        for f in f_:
            a=.055+.34*H*f**1.75*(.65+.6*gross)+(falte-.62)*(.07+.17*f)*min(1,f*6)+(fein-.5)*(.02+.05*f)+.07*math.exp(-((f-.46)/.07)**2)*np.clip(np.sin(t*.8+ph[1])*2,0,1);R.append(np.stack([P[:,0]+n[:,0]*a,y-f*H+hoch*(1-f),P[:,1]+n[:,1]*a],1));T_.append((.62+.42*falte)*(.90+.14*fein)*(1.02-.12*f))
        G=np.stack(R,1);T_=np.stack(T_,1);a,b=G.shape[:2];N=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9);um=(N[:,-3]*np.stack([n[:,0],0*t,n[:,1]],1)).sum()<0;N=-N if um else N
        fv=np.concatenate([np.zeros(len(pr)),f_]);o=(ocker[:,None]*np.sin(np.clip(fv,0,1)*math.pi*.8)[None]*.55)[...,None];C=T_[...,None]*(np.array((1.05,1.035,1.0))*(1-o)+np.array((1.06,.90,.66))*o);V_=np.concatenate([[-.5,-.2,-.08,0,.06],.1+np.array(f_)*H]);U=np.stack([np.repeat(t[:,None],b,1),np.repeat(V_[None],a,0)],-1);I=[]
        for i in range(a-1):
            for j in range(b-1):k=i*b+j;I+=[k,k+b,k+1,k+1,k+b,k+b+1] if not um else [k,k+1,k+b,k+1,k+b+1,k+b]
        M.add(G.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),I,'sinter',C.reshape(-1,3));return [(float(x),float(z)) for x,z in P-n*.12]
    for i,(ys,a,b_) in enumerate(K['becken']):
        xb=K['x0']-b_-.45;xf=K['x0']-a-.55;frei=(1.10,.80,.70,1.65,1.45,1.5)[i];yu=min(K['becken'][i-1][0] if i and i!=3 else ys-.8,ys-.5)-.25;rand=K['b']-(0,1.5,3.,0,1.2,3.4)[i];z=K['z']-rand+1.4*q.random();G=[z]
        while z<K['z']+rand-2.:z+=q.choice((q.uniform(2.2,3.4),q.uniform(4.,6.),q.uniform(6.,8.5)));G.append(z)
        for z0,z1 in zip(G,G[1:]):
            y=ys+q.uniform(-.10,.10);br=z1-z0;v_=q.uniform(-.12,.16);P,t=rand_(xb,xf+v_,z0-.05,z1+.05,frei,0);aus.append(dict(y=round(y-.012,3),rand=vorhang(P,t,y,yu),hinten=xb))
            for _ in range(int(br>3)+int(br>5.5)):       # kleine Becken, die wie Balkone im Vorhang haengen
                r_=q.uniform(.45,.90);zm=q.uniform(z0+r_+.3,z1-r_-.3);y2=y-q.uniform(.28,.50);x2=float(np.interp(zm,P[2:-2,1],P[2:-2,0]))-.05;P2,t2=rand_(x2-.5,x2,zm-r_,zm+r_,r_*.72,0);aus.append(dict(y=round(y2-.012,3),rand=vorhang(P2,t2,y2,yu),hinten=x2-.4))
    return aus
def kalkwasser(M,B):                                     # Wasserspiegel der Becken; die Farbe macht der Shader (nach Laugo tuerkis)
    for i,k in enumerate(B):
        P=[];I=[]
        for x,z in k['rand']:P+=[(x,k['y'],z),(k['hinten'],k['y'],z)]
        for j in range(len(k['rand'])-1):a=2*j;I+=[a,a+1,a+3,a,a+3,a+2]
        P=np.array(P);I=np.array(I).reshape(-1,3);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);I[fn[:,1]<0]=I[fn[:,1]<0][:,::-1];M.add(P,(0,1,0),[(p[0],p[2]) for p in P],I,'sinter',(.30,.95,.95),extra=WASSER)
# ---------- Huette im Schnee ----------
def huette(M,B,b=10.,t=8.):                              # Blockhaus auf Steinsockel, dicker Schnee auf dem Dach, Eiszapfen. Liefert Lampen
    S,N_,R=seiten(B,b,t);so=.95;tr=3.45;gi=2.7;H=np.array((.95,.62,.42));q=M.rng;lad=(.72,.10,.07);aus=[];tu=dict(u=3.0,v=.16,b=1.25,h=2.25);fe=dict(u=7.0,v=1.25,b=1.35,h=1.15)
    for f,w,oe in ((B,b,[tu,fe]),(S,t,[dict(u=2.4,v=1.25,b=1.1,h=1.15),dict(u=5.6,v=1.25,b=1.1,h=1.15)]),(N_,t,[dict(u=4.,v=1.25,b=1.1,h=1.15)]),(R,b,[dict(u=5.,v=1.25,b=1.1,h=1.15)])):
        lo=[Box(o['u']-o['b']/2,o['v'],o['u']+o['b']/2,o['v']+o['h']) for o in oe];platte(M,f,Box(-.08,-.9,w+.08,so).difference(unary_union([p.buffer(.09,join_style=2) for p in lo])),-.2,.10,'bruch',(1.,1.,1.02),raster=1.3,rueck=False);M.flaeche(f,Box(0,so,w,tr).difference(unary_union(lo)),'balken',H*.5,raster=3.,w=-.06)
        st=.25
        for i in range(round((tr-so)/st)):               # Rundhoelzer
            y=so+st*(i+.5);x=-.28 if i%2==0 else -.02;e=w+.28 if i%2==0 else w+.02;cu=[(x,e)]
            for p in lo:
                x0,y0,x1,y1=p.bounds
                if y0-.06<y<y1+.06:cu=[z for a,c in cu for z in ((a,min(c,x0-.05)),(max(a,x1+.05),c)) if z[1]-z[0]>.05]
            for a,c in cu:M.dreh(f.p(a,y,-.02),[(0,0),(st*.53,0),(st*.53,c-a),(0,c-a)],9,'balken',H*q.uniform(.8,1.15),achse=f.u)
        for o,p in zip(oe,lo):
            if o is tu:continue
            fenster(M,f.ab(0,0,-.02),o['u'],o['v'],o['b'],o['h'],None,tiefe=.10,spr=(2,2),bank=None);[M.kasten(f,a,c,d,e,-.10,.16,'planken',H*1.25,fase=.012,ohne='w') for a,c,d,e in ((o['u']-o['b']/2-.11,o['u']-o['b']/2,o['v']-.10,o['v']+o['h']+.1),(o['u']+o['b']/2,o['u']+o['b']/2+.11,o['v']-.10,o['v']+o['h']+.1),(o['u']-o['b']/2-.16,o['u']+o['b']/2+.16,o['v']-.14,o['v'],),(o['u']-o['b']/2-.16,o['u']+o['b']/2+.16,o['v']+o['h'],o['v']+o['h']+.12))]
            for s in (-1,1):
                u=o['u']+s*(o['b']/2+.13+.30);M.kasten(f,u-.29,u+.29,o['v']-.05,o['v']+o['h']+.05,.10,.15,'lack',lad,fase=.01,ohne='w');[M.kasten(f,u-.27,u+.27,o['v']+y,o['v']+y+.08,.15,.175,'lack',np.array(lad)*.8,ohne='w') for y in (.1,o['h']-.2)];M.flaeche(f,Polygon([(u+.085*math.sin(k)**3,o['v']+o['h']*.52+.075*math.cos(k)-.03*math.cos(2*k)-.012*math.cos(3*k)) for k in np.linspace(0,2*math.pi,20,endpoint=False)][::-1]),'putz',(.02,.02,.02),raster=9,w=.152)
            M.kasten(f,o['u']-o['b']/2-.1,o['u']+o['b']/2+.1,o['v'],o['v']+.07,.0,.17,'schnee',(1,1,1),fase=.03,ohne='vw')
    f=B;u=3.0;M.kasten(f,u-.62,u+.62,.16,2.41,-.14,-.08,'planken',(.90,.56,.36),ohne='w');[M.kasten(f,u-.62+.155*i+.006,u-.62+.155*(i+1)-.006,.18,2.39,-.08,-.055,'planken',np.array((1.05,.66,.42))*q.uniform(.85,1.1),ohne='w') for i in range(8)];[M.kasten(f,a,c,d,e,-.12,.16,'planken',H*1.25,fase=.012,ohne='w') for a,c,d,e in ((u-.76,u-.62,.16,2.5),(u+.62,u+.76,.16,2.5),(u-.84,u+.84,2.41,2.58))];[M.balken(f.p(u-.55,y,-.045),f.p(u+.55,y,-.045),.10,.02,hoch=f.w,layer='eisen',tint=EISENT,fase=0) for y in (.55,1.95)];M.rohr([f.p(u+.42,1.05,-.04),f.p(u+.42,1.05,.03),f.p(u+.42,1.25,.03),f.p(u+.42,1.25,-.04)],.014,'eisen',(.4,.4,.42),n=6);M.kasten(f,u-1.1,u+1.1,-.4,.14,0,1.2,'quader',LAVA_*1.5,fase=.03,ohne='vw')
    M.kasten(f.ab(u,1.62,-.05),-.34,.34,-.24,.24,0,.02,'planken',(1.7,1.4,1.0));[schrift(M,f.ab(u,1.62,-.05),t_,0,y,.055,'putz',(.10,.07,.05),w=.02,d=.002,font='LiberationSans-Bold') for t_,y in (('BERGH\u00dcTTE',.12),('bin gleich',.0),('zur\u00fcck!',-.11))]
    fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'planken_grau',(.8,.75,.7),ue=.75,og=(.65,.65),walm=(0,0),holz=H*.9,sparren=(1,1));[M.flaeche(g,Polygon([(0,tr),(t,tr),(t/2,tr+gi)]),'planken',H*1.3,raster=1.2) for g in (S,N_)]
    sl=math.hypot(t/2,gi)
    for g in fl:                                         # Schnee: dicke weiche Decke, an der Traufe wulstig
        sg=g.sg;n=26;G=[]
        for i in range(n+1):
            x=-.72+(b+1.44)*i/n;z=[];rb=min(1,min(x+.72,b+.72-x)/.35);ue=.80+.10*math.sin(x*1.9)+.06*math.sin(x*4.3+1)
            for s_,h_ in ((-ue-.02,-.12),(-ue-.07,.05),(-ue+.02,.22),(-ue+.25,.31),(.5,.33),(1.6,.31),(sl-.6,.32),(sl+.02,.30)):z.append(g.p(sg*x,s_,.02+h_*(rb**.5 if h_>0 else 1)*(1+.10*math.sin(x*2.1+s_*1.7))))
            G.append(z)
        au.haut(M,G,'schnee',(1.,1.,1.),mitte=B.p(b/2,0,-t/2))
        for i in range(int((b+1.2)/.16)):                # Eiszapfen
            if q.random()<.72:x=-.6+.16*i+q.uniform(-.05,.05);l=q.uniform(.08,.42);p=g.p(sg*x,-.80-.08*math.sin(x*1.9)*0,-.10);M.dreh(p-UP*l,[(0,0),(.020,l*.6),(.030,l)],5,'putz',(1.1,1.35,1.5),extra=LACK)
    for s in (0,1):                                      # Giebelseiten des Schnees
        x=-.72 if s==0 else b+.72;P=[B.p(x,tr-.80*gi/sl-.0,.80*(t/2)/sl)]
    k=B.p(7.6,tr+1.9,-5.6);M.kasten(rahmen(*k,90),-.38,.38,-1.6,1.9,-.38,.38,'bruch',(1,1,1),fase=.02,ohne='v',teil=1.);M.kasten(rahmen(*k,90),-.46,.46,1.9,2.02,-.46,.46,'quader',LAVA_*1.5);M.kasten(rahmen(*k,90),-.44,.44,2.02,2.20,-.44,.44,'schnee',(1,1,1),fase=.07,ohne='v');SCHLOTE.append([round(float(v),2) for v in (*(k+UP*2.3),.6)])
    hs.holzstapel(M,F(S.p(0,0,.10),S.u,UP),.5,4.6,1.05) if 0 else hs.holzstapel(M,F(B.p(0,0,.12),B.u,UP),7.9,9.8,1.0);aus.append(an.laterne(M,*B.p(4.3,2.35,.12),arm=tuple(B.w)))
    # Schlitten und Ski neben der Tuer
    for s in (-1,1):M.rohr([B.p(1.55+s*.06,.05,.42),B.p(1.50+s*.06,1.0,.30),B.p(1.45+s*.06,1.95,.16),B.p(1.44+s*.06,2.08,.20)],.022,'lack',(.12,.40,.85),n=5)
    for s in (-1,1):M.rohr([B.p(.55,.06,.9+s*.2),B.p(1.35,.06,.9+s*.2),B.p(1.55,.16,.9+s*.2),B.p(1.58,.30,.9+s*.2)] if 0 else [B.p(.30+s*.20,.10,.35),B.p(.30+s*.20,.95,.24),B.p(.30+s*.20,1.15,.34)],.016,'lack',(.80,.12,.08),n=6)
    [M.kasten(F(B.p(.30,.16+.10*i,.35-.012*i),B.u,ein(UP-B.w*.12)),-.24,.24,0,.07,-.012,.012,'planken',(1.6,1.2,.85)) for i in range(7)];return aus
# ---------- Wasser: Steg und Bruecke ----------
def steg(M,boden):                                       # Holzsteg mit Boot und Laterne. Liefert Lampen und Ort des Boots
    z,x0,x1,hb,y=STEG;q=M.rng;H=np.array((1.25,1.10,.95));L=x0-x1+1.6;n=round(L/.20)
    for i in range(n):x=x0+1.6-L*(i+.5)/n;M.kasten(F((x,y-.055,z+q.uniform(-.03,.03)),(1,0,0),UP),-.092,.092,0,.05,-hb,hb,'planken_grau',H*q.uniform(.80,1.15),ohne='v')
    for s in (-1,1):M.balken((x0+1.5,y-.14,z+s*(hb-.25)),(x1,y-.14,z+s*(hb-.25)),.12,.16,layer='balken',tint=(1.1,.95,.8),fase=0)
    for i in range(6):
        x=x0-.4-(x0-x1-.7)*i/5
        for s in (-1,1):hh=.62 if i in (1,3,5) else .02;M.dreh((x,min(boden(x,z+s*hb),y-1.)-.6,z+s*(hb+.02)),[(.10,0),(.10,y+hh-min(boden(x,z+s*hb),y-1.)+.6),(0,y+hh-min(boden(x,z+s*hb),y-1.)+.64)],9,'balken',np.array((1.2,1.,.85))*q.uniform(.85,1.1))
    for s in (-1,1):                                     # Seile von Pfosten zu Pfosten
        X=[x0-.4-(x0-x1-.7)*i/5 for i in (1,3,5)]
        for a,b in zip(X,X[1:]):M.rohr([(a+(b-a)*t,y+.52-.22*math.sin(math.pi*t),z+s*(hb+.02)) for t in np.linspace(0,1,7)],.018,'putz',(1.0,.82,.55),n=5)
    return [an.laterne(M,x1+.35,y-.02,z-hb+.12,h=2.5)]
def boot(M):                                             # Ruderboot im Ursprung, Bug nach -x: weiss-blau gestreift mit gemaltem Auge, wie auf Sizilien
    L=3.9;n=20;Q=[];I_=[]
    for i in range(n+1):
        t=i/n;x=-L/2+L*t;b=.78*math.sin(math.pi*min(1,.06+t*.80+.10*t))**.62 if t<.99 else .50;b=.80*(1-(1-min(1,t*1.9))**2.2)*(1-.30*max(0,(t-.6)/.4)**2);b=max(b,.02);h=.56+.26*(1-t)**2.4+.08*t*t;k=-.20+.16*(1-t)**3;Q.append([v3(x-.14*(1-t)**3*f_,k+(h-k)*f_**1.3,s*b*min(1,f_*1.35)**.55) for s,f_ in [(-1,1),(-1,.86),(-1,.60),(-1,.30),(-1,.10),(1,0.),(1,.10),(1,.30),(1,.60),(1,.86),(1,1)]])
    fa=[(.10,.34,.90),(1.6,1.56,1.45),(1.6,1.56,1.45),(.80,.12,.08),(.80,.12,.08),(.80,.12,.08),(.80,.12,.08),(1.6,1.56,1.45),(1.6,1.56,1.45),(.10,.34,.90)]
    for j in range(10):
        g=[[z[j],z[j+1]] for z in Q];au.haut(M,g,'lack',fa[j],LACK,mitte=(0,.3,0));au.haut(M,[[p*v3(.965,1,.94)+UP*.02 for p in z] for z in g],'planken',(1.4,1.05,.75),mitte=v3(0,.3,0)*-1+v3(0,30,0)) if 0 else None
    inn=[[p*v3(.97,1,.93)+UP*(.03 if 0<k<10 else 0) for k,p in enumerate(z)] for z in Q];P=np.array(inn);nn=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9);vz=-1 if (nn*(P-np.array((0,.9,0)))).sum()>0 else 1;I=[]
    for i in range(n):
        for j in range(10):a=i*11+j;I+=[a,a+11,a+1,a+1,a+11,a+12]
    V=P.reshape(-1,3);I=np.array(I).reshape(-1,3);fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);um=(fn*(nn*vz).reshape(-1,3)[I[:,0]]).sum(1)<0;I[um]=I[um][:,::-1];M.add(V,(nn*vz).reshape(-1,3),np.stack([V[:,0],V[:,2]],1),I,'planken',(1.5,1.12,.78))
    for s in (0,10):M.rohr([z[s]+UP*.012 for z in Q],.032,'planken',(.95,.60,.38),n=6)
    z=Q[-1];c=np.mean(z,0);M.add([c]+z,(1,0,0),[(0,0)]*12,sum([[0,i,i+1] for i in range(1,11)],[]),'lack',(.10,.34,.90),extra=LACK);M.add([c]+z,(-1,0,0),[(0,0)]*12,sum([[0,i+1,i] for i in range(1,11)],[]),'planken',(1.4,1.05,.75))
    for x,w in ((-.75,.62),(.25,.70),(1.25,.66)):M.kasten(F((x,.34,0),(1,0,0),UP),-.13,.13,0,.035,-w,w,'planken',(1.5,1.1,.76),fase=.008)
    for s in (-1,1):M.rohr([(-.9,.50,s*.30),(.9,.46,s*.34)],.022,'planken',(1.5,1.15,.8),n=7);M.kasten(F((-1.15,.50,s*.29),(1,0,0),UP),-.28,.28,-.008,.008,-.07,.07,'planken',(1.5,1.15,.8))
    for s in (-1,1):o=Q[3][8 if s>0 else 2]*v3(1,1,1);d=ein(v3(-.35,.25,s));f=F(o+d*.02+UP*.10,np.cross(UP,d),UP);M.flaeche(f,kreis(0,0,.085,14,.05),'putz',(1.7,1.7,1.65),raster=9,extra=LACK,w=.012);M.flaeche(f,kreis(0,0,.040,12),'putz',(.04,.12,.5),raster=9,extra=LACK,w=.016)
def bachbruecke(M,boden):                                # kleine Steinbruecke mit Bogen
    K=BACHBRUECKE;L,hb,y=K['lang'],K['b'],K['y'];f=F((K['x']-L/2,y,K['z']),(1,0,0),UP);bu=lambda u:.62*math.sin(math.pi*min(1,max(0,u/L)))**1.3;w=4.1;ho=1.75;n=16
    bo=[(L/2-w/2*math.cos(t),-.16-ho+ho*math.sin(t)) for t in np.linspace(0,math.pi,n)];ob=[(u,bu(u)+.55) for u in np.linspace(0,L,15)]
    for s in (-1,1):g=f.ab(0,0,hb+.18) if s>0 else F(f.p(L,0,-hb-.18),-f.u,UP);P=Polygon([(-.3,-2.8),(bo[0][0],-2.8)]+bo+[(bo[-1][0],-2.8),(L+.3,-2.8),(L+.3,.55)]+ob[::-1]+[(-.3,.55)]);P=P.buffer(0);M.flaeche(g,P,'lavastein',(1,1,1),raster=1.1);i_=g.ab(0,0,-.34);Pi=Polygon([(0,-.15)]+[(u,bu(u)-.1) for u in np.linspace(0,L,15)]+[(L,-.15)]+ob[::-1]);M.flaeche(g,Pi.buffer(0),'lavastein',(1,1,1),raster=1.3,w=-.34,rueck=True)
    for a,b in zip(bo,bo[1:]):M.quad(f.p(a[0],a[1],hb+.18),f.p(a[0],a[1],-hb-.18),f.p(b[0],b[1],-hb-.18),f.p(b[0],b[1],hb+.18),'lavastein',(.8,.8,.8))
    for i in range(13):                                  # Bogensteine an beiden Seiten
        t0,t1=math.pi*i/13+.01,math.pi*(i+1)/13-.01;P=lambda R,t,w_:f.p(L/2-(w/2+R)*math.cos(t),-.16-ho+(ho+R)*math.sin(t),w_);to=(KALK_*.8 if i%2==0 else LAVA_*1.7);[M.quad(*(z if s>0 else z[::-1]),'quader',to) for s in (-1,1) for z in [[P(0,t0,s*(hb+.22)),P(0,t1,s*(hb+.22)),P(.36,t1,s*(hb+.22)),P(.36,t0,s*(hb+.22))]]]
    for a,b in zip(np.linspace(-.3,L+.3,16),np.linspace(-.3,L+.3,16)[1:]):
        M.quad(f.p(a,bu(a)+.0,hb),f.p(b,bu(b)+.0,hb),f.p(b,bu(b)+.0,-hb),f.p(a,bu(a)+.0,-hb),'pflaster',(1.1,1.08,1.05))
        for s in (-1,1):g=F(f.p(a,bu(a)+.55,s*(hb+.01)),f.p(b,bu(b)+.55,0)-f.p(a,bu(a)+.55,0),UP);l=math.dist((a,bu(a)),(b,bu(b)));M.kasten(g,0,l,0,.11,-.25,.25,'quader',KALK_*.82,fase=.02,ohne='uU')
# ---------- Vulkanfeld ----------
def lavagelaender(M,boden):                              # Gelaender mit Ketten auf der Wegseite von Lavateich und Lavastrom, Warnschilder. Liefert die Linie
    cx,cz,rx,rz,_=LAVA['teich'];P=[(cx+(rx+3.1)*math.cos(a),cz+(rz+3.1)*math.sin(a)) for a in np.linspace(math.radians(-6),math.radians(218),17)];Q=[np.array((x,boden(x,z),z)) for x,z in P]
    for i,p in enumerate(Q):M.kasten(F(p,(1,0,0),UP),-.16,.16,-.4,.12,-.16,.16,'quader',LAVA_*1.6,fase=.02,ohne='v');M.dreh(p,[(.055,.1),(.045,1.02),(.07,1.05),(.07,1.10),(0,1.16)],8,'eisen',(.20,.20,.22))
    for a,b in zip(Q,Q[1:]):
        for v,r in ((1.0,.026),(.55,.018)):M.rohr([a+(b-a)*t+UP*(v-(.10 if v<.9 else .02)*math.sin(math.pi*t)) for t in np.linspace(0,1,7)],r,'eisen',(.24,.23,.24) if v<.9 else (.95,.55,.06),n=5)
    for i in (4,9,13):p=Q[i];d=ein(p-v3(cx,p[1],cz));f=F(p+UP*.0+d*.12,np.cross(UP,d),UP);M.kasten(f,-.36,.36,.56,.98,0,.02,'lack',(1.3,.85,.05),fase=.006);schrift(M,f,'HEISS!',0,.85,.10,'putz',(.05,.04,.04),w=.02,d=.003,font='LiberationSans-Bold');schrift(M,f,'\u00fcber 1000 \u00b0C',0,.68,.065,'putz',(.05,.04,.04),w=.02,d=.003,font='LiberationSans-Bold')
    return [tuple(map(float,p)) for p in Q]
def vulkanlager(M,x,y,z,g):                              # Vitos Messplatz: Sonnensegel, Klapptisch mit Gesteinsproben, Messkoffer, Fernrohr auf Dreibein
    f=rahmen(x,y,z,g);H=(1.2,.95,.72)
    for u,w,h in ((-1.6,-1.3,2.1),(1.6,-1.3,2.1),(-1.6,1.2,2.6),(1.6,1.2,2.6)):M.rohr([f.p(u,-.2,w),f.p(u,h,w)],.030,'eisen',(.6,.6,.62),n=7);M.rohr([f.p(u,h,w),f.p(u*1.7,0,w*1.5)],.008,'putz',(1.,.85,.6),n=4)
    n=8;S_=[[f.p(-1.7+3.4*i/n,2.1+(.5)*(j/6)-.22*math.sin(math.pi*i/n)*math.sin(math.pi*j/6),-1.35+2.65*j/6) for i in range(n+1)] for j in range(7)]
    for rk in (0,1):
        for j in range(6):
            for i in range(n):q=[S_[j+1][i],S_[j+1][i+1],S_[j][i+1],S_[j][i]];M.quad(*(q[::-1] if rk else q),'putz',np.array((1.25,.55,.10) if (i//2)%2 else (1.55,1.45,1.25))*(.7 if rk else 1.))
    t=f.ab(0,0,-.35);tisch(M,t,1.9,.75,.78,H)
    for i in range(7):p=t.p(-.8+.23*i,.83,.16-.3*(i%2));brocken(M,p,.06+.02*(i%3),i+70,('basalt','kupfer','eisen','sinter')[i%4],((1,1,1),(.75,.66,.10),(2.1,.9,.6),(1,1,1))[i%4],.8,8,.2,ERZ if i%4==1 else 0)
    k=t.ab(.62,.78,.0);M.kasten(k,-.22,.22,0,.10,-.16,.16,'lack',(1.25,.75,.06),fase=.02);M.kasten(F(k.p(0,.10,-.16),k.u,ein(UP-k.w*.35)),-.22,.22,0,.30,-.03,.0,'lack',(1.25,.75,.06),fase=.01);M.flaeche(F(k.p(0,.10,-.16),k.u,ein(UP-k.w*.35)),Box(-.18,.05,.18,.26),'putz',(.10,.85,.45),raster=9,w=.004,extra=LEUCHT);M.rohr([k.p(.2,.06,.1),k.p(.5,-.3,.5),k.p(.7,-.76,1.2),k.p(1.5,-.77,2.0)],.010,'putz',(.05,.05,.05),n=4)
    d=f.p(1.5,0,2.3);[M.rohr([d+v3(math.cos(a)*.42,-.05,math.sin(a)*.42),d+UP*1.15],.022,'planken',H,n=6) for a in (0.,2.1,4.2)];ax=ein(v3(.5,.38,-.62));M.dreh(d+UP*1.28-ax*.42,[(0,0),(.035,0),(.04,.05),(.045,.35),(.06,.37),(.06,.80),(.07,.82),(.07,.90),(0,.90)],14,'kupfer',MESS,achse=ax,extra=BLANK)
# ---------- Wetterstation ----------
def wetterstation(M,x,y,z):                              # Aluminiummast, weisser Lamellenkasten, Regenmesser. Liefert Nabe des Windrads
    o=v3(x,y,z);AL=(1.25,1.28,1.32);f=F(o,(1,0,0),UP);M.kasten(f,-.5,.5,-.3,.10,-.5,.5,'quader',KALK_*.7,fase=.03,ohne='v');M.rohr([o+UP*.1,o+UP*3.4,o+UP*6.4],[.075,.065,.045],'eisen',AL,n=12,extra=BLANK)
    for a in np.arange(3)*2*math.pi/3+.5:e=o+v3(math.cos(a)*2.3,0,math.sin(a)*2.3);M.rohr([o+UP*4.6,e],.010,'eisen',(.7,.7,.72),n=4);M.kasten(F(e,(1,0,0),UP),-.10,.10,-.3,.12,-.10,.10,'quader',KALK_*.7)
    M.rohr([o+UP*5.6-v3(.75,0,0),o+UP*5.6+v3(.75,0,0)],.028,'eisen',AL,n=8,extra=BLANK);M.dreh(o+UP*6.4,[(.06,0),(.06,.05),(.02,.08),(.015,.9),(0,.92)],10,'eisen',AL,extra=BLANK)
    M.dreh(o+v3(-.75,5.6,0),[(.05,0),(.05,.10),(.02,.14),(.02,.28)],10,'eisen',AL,extra=BLANK)
    k=f.ab(1.9,0,.9);[M.balken(k.p(a,-.2,b),k.p(a*.8,1.05,b*.8),.06,.06,tint=(1.6,1.55,1.45),layer='lack') for a in (-.28,.28) for b in (-.28,.28)];M.kasten(k,-.34,.34,1.05,1.12,-.34,.34,'lack',(1.7,1.68,1.6));[M.kasten(k,a-.03,a+.03,1.12,1.72,b-.03,b+.03,'lack',(1.7,1.68,1.6)) for a in (-.30,.30) for b in (-.30,.30)]
    for g in (k.ab(0,0,.28),F(k.p(0,0,-.28),-k.u,UP),F(k.p(.28,0,0),-k.w,UP),F(k.p(-.28,0,0),k.w,UP)):M.flaeche(g,Box(-.28,1.12,.28,1.72),'putz',(.10,.10,.11),raster=9,w=-.03);lamellen(M,g,-.28,.28,1.13,1.71,-.01,.05,np.array((1.7,1.68,1.6)),st=.085)
    M.kasten(k,-.42,.42,1.72,1.78,-.42,.42,'lack',(1.7,1.68,1.6),fase=.01);M.kasten(k,-.40,.40,1.80,1.84,-.40,.40,'lack',(1.7,1.68,1.6),fase=.01)
    r=f.ab(-1.7,0,1.3);M.rohr([r.o-UP*.2,r.o+UP*1.0],.03,'eisen',AL,n=8,extra=BLANK);M.dreh(r.o+UP*1.0,[(.10,0),(.10,.34),(.13,.38),(.11,.38),(.02,.20),(0,.2)],16,'eisen',AL,extra=BLANK)
    return o+UP*6.45,o+v3(.75,5.62,0)
def windrad(M):                                          # Schalenkreuz, dreht sich um die Hochachse
    for a in np.arange(3)*2*math.pi/3:
        d=v3(math.cos(a),0,math.sin(a));s=np.cross(UP,d);M.rohr([(0,.20,0),d*.36+UP*.20],.010,'eisen',(1.2,1.22,1.26),n=5,extra=BLANK);M.dreh(d*.42+UP*.20,[(.085*math.sin(t),-.085*math.cos(t)) for t in np.linspace(0,math.pi/2,6)],12,'lack',(.85,.12,.08),achse=s);M.dreh(d*.42+UP*.20,[(.080*math.sin(t),-.080*math.cos(t)) for t in np.linspace(math.pi/2,0,6)],12,'lack',(.40,.06,.04),achse=s)
    M.dreh((0,0,0),[(.02,0),(.03,.10),(.045,.16),(.045,.24),(0,.28)],10,'eisen',(1.2,1.22,1.26),extra=BLANK)
def windfahne(M):                                        # Pfeil, zeigt nach +x
    M.rohr([(-.45,0,0),(.50,0,0)],.012,'eisen',(1.2,1.22,1.26),n=6,extra=BLANK);M.dreh((0,-.05,0),[(.03,0),(.03,.10),(0,.12)],8,'eisen',(1.2,1.22,1.26),extra=BLANK);f=F((0,0,0),(1,0,0),UP);platte(M,f,Polygon([(-.72,-.15),(-.38,-.03),(-.38,.03),(-.72,.15),(-.62,0)]),-.006,.006,'lack',(.85,.12,.08));platte(M,f,Polygon([(.48,-.07),(.68,0),(.48,.07)]),-.006,.006,'lack',(.85,.12,.08))
# ---------- Blitzwiese ----------
def blitzbaum(M,x,y,z,saat=4):                           # alte Eiche, vom Blitz gespalten: zwei Haelften, innen verkohlt, kahle Aeste
    q=np.random.default_rng(saat);o=v3(x,y,z)
    for s in (-1,1):
        P=[o+v3(s*.18,-.3,0),o+v3(s*.30,.9,.04*s),o+v3(s*.62,2.2,.10*s),o+v3(s*1.25,3.5,.05*s),o+v3(s*1.9,4.6,-.25*s)];K=np.array(kurve([tuple(p) for p in P],4));r=np.interp(np.linspace(0,1,len(K)),[0,.15,.6,1],[.62,.42,.27,.10]);G=[]
        for i,(p,rr) in enumerate(zip(K,r)):
            z_=[]
            for a in np.linspace(0,2*math.pi,13):d=v3(math.cos(a),0,math.sin(a));in_=max(0,-s*math.cos(a));w=1-in_*.62*(1 if i<len(K)*.62 else .2);z_.append(p+d*rr*w*(1+.13*math.sin(a*4+i*.5)+.05*q.normal()))
            G.append(z_)
        au.haut(M,G,'rinde',(1.5,1.4,1.35),mitte=None if 0 else np.mean(K,0));H=[[p+v3(-s*rr*(.40),0,0)+v3(-s*.012,0,e*rr*.72) for e in (-1,-.35,.35,1)] for p,rr in list(zip(K,r))[:int(len(K)*.62)]];P_=np.array(H);I=[];m=4
        for i in range(len(H)-1):
            for j in range(3):a=i*m+j;I+=[a,a+1,a+m,a+1,a+m+1,a+m]
        V=P_.reshape(-1,3);I=np.array(I).reshape(-1,3);fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]);um=(fn@v3(-s,0,0))<0;I[um]=I[um][:,::-1];M.add(V,(-s,.2,0),[(p[2],p[1]) for p in V],I,'balken',(.16,.14,.13))
        for k in range(7):
            t=.45+.55*k/6;p=K[int(t*(len(K)-1))];d=ein(v3(s*q.uniform(.1,1),q.uniform(.2,1.),q.normal()*1.1));l=q.uniform(.8,1.9)*(1.2-t*.5);e=p+d*l;m_=(p+e)/2+v3(q.normal()*.12,.10,q.normal()*.12);M.rohr([p,m_,e],[.085*(1.25-t),.05,.018],'rinde',(1.5,1.4,1.35),n=6)
            for j in range(3):a=m_+(e-m_)*j/2.5;d2=ein(d+v3(q.normal()*.7,.45,q.normal()*.7));M.rohr([a,a+d2*l*.28,a+d2*l*.5+UP*.10],[.028,.016,.006],'rinde',(1.6,1.5,1.4),n=4)
def blitzfaenger(M,x,y,z,h=5.2):                         # Mast mit Kupferstange und Isolatoren; zwischen den Masten haengt die Lampenkette
    o=v3(x,y,z);M.kasten(F(o,(1,0,0),UP),-.30,.30,-.3,.22,-.30,.30,'quader',LAVA_*1.5,fase=.03,ohne='v');M.dreh(o,[(.12,.2),(.09,h-.6),(.10,h-.55),(0,h-.5)],10,'balken',(1.5,1.15,.85))
    for k in range(3):M.dreh(o+UP*(h-.52+.13*k),[(.06,0),(.12,.03),(.12,.06),(.06,.10)],12,'putz',(.35,.95,.85),extra=LACK)
    M.rohr([o+UP*(h-.15),o+UP*(h+1.35)],.022,'kupfer',KUP,n=8,extra=BLANK);ball_(M,o+UP*(h+1.42),.10,KUP);M.rohr([o+UP*(h-.1),o+v3(.14,h*.5,0),o+v3(.13,.25,0),o+v3(.45,-.1,0)],.014,'kupfer',KUP,n=5,extra=BLANK);return o+UP*(h-.05)
def lampenkette(M,A,farben=((1.6,1.05,.35),(1.5,.5,.35),(.45,1.2,1.5),(.7,1.45,.5)),durch=.7,abst=.85):   # Kabel mit bunten Gluehbirnen von Mast zu Mast. Liefert Orte
    aus=[];k=0
    for a,b in zip(A,A[1:]):
        a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);p=lambda t:a+(b-a)*t-UP*durch*4*t*(1-t);M.rohr([p(t) for t in np.linspace(0,1,13)],.012,'putz',(.05,.05,.05),n=4);n=max(2,round(L/abst))
        for i in range(1,n):c=p(i/n);M.dreh(c-UP*.05,[(.025,0),(.025,.05)],6,'eisen',EISENT);M.dreh(c-UP*.17,[(0,0),(.045,.02),(.055,.06),(.03,.11),(.02,.125)],8,'putz',farben[k%4],extra=LEUCHT);aus.append(c-UP*.11);k+=1
    return aus
