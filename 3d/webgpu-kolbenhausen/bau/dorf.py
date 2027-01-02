# Dorfplatz von Kolbenhausen: Sockel des Grossen Kolbens, Labor mit Kupferkuppel, Kupferrohre, Brunnen, gekachelte Treppe zur Arena, Karls Auslage, begehbares Zuhause
from sizilien import *
from kleines import *
from plan import *
BLAUS=(.055,.17,.56);GOLD_=(1.15,.80,.30);PAT=np.array((.95,1.95,1.95));KUP=(1.05,.50,.29)
def dreheck(M,c,prof,n,layer,ton,g=0.,extra=0,deckel=False):M.dreh(c,prof,n,layer,ton,glatt=False,von=math.radians(g),bis=math.radians(g)+2*math.pi,extra=extra,deckel=deckel)
# ---------- Grosser Kolben ----------
GK=dict(y=1.62,h=7.55,profil=[(0,0),(2.86,0),(3.05,.05),(3.16,.17),(3.17,.34),(3.08,.62),(2.60,1.72),(2.08,2.92),(1.56,4.10),(1.16,5.0),(.98,5.45),(.90,5.85),(.875,6.30),(.875,6.95),(.90,7.15),(1.0,7.30),(1.06,7.38),(1.07,7.47),(1.0,7.55),(.90,7.53),(.86,7.42)])   # Glas: Halbmesser und Hoehe ueber dem goldenen Ring
def kolbenradius(h):P=GK['profil'][4:14];return float(np.interp(h,[p[1] for p in P],[p[0] for p in P]))
def kolbensockel(M,c):                                   # zwei Stufen, Trommel aus Lavastein mit acht Kachelbildern, goldener Ring
    c=np.asarray(c,float);M.dreh(c,[(4.22,-.3),(4.22,.15),(4.17,.19),(3.86,.19),(3.86,.34),(3.81,.38),(3.5,.38)],64,'quader',KALK_*.86,glatt=False,umf=27);n=8;R=3.44
    M.dreh(c,[(3.5,.36),(3.5,.50),(3.40,.58),(3.30,.60)],48,'quader',LAVA_*1.25,umf=22);M.dreh(c,[(3.28,.55),(3.28,1.36)],48,'quader',LAVA_*1.1,umf=21);M.dreh(c,[(3.28,1.30),(3.40,1.34),(3.52,1.42),(3.52,1.53),(3.46,1.57),(2.2,1.57)],64,'quader',KALK_*.95,umf=22)
    for i in range(n):
        a=2*math.pi*(i+.5)/n;d=v3(math.cos(a),0,math.sin(a));f=F(c+d*3.245,np.cross(UP,d),UP);b=1.06;M.kasten(f,-b-.08,b+.08,.62,1.31,-.3,.055,'quader',KALK_*.80,fase=.015,ohne='w');M.flaeche(f,Box(-b,.68,b,1.25),'kacheln',(1,1,1),raster=.6,w=.060,off=(.6,0.))
        a=2*math.pi*i/n;d=v3(math.cos(a),0,math.sin(a));f=F(c+d*3.27,np.cross(UP,d),UP);M.kasten(f,-.13,.13,.60,1.32,-.2,.09,'quader',KALK_*.95,fase=.02,ohne='w');M.dreh(f.p(0,.97,.09),[(.085,0),(.085,.02),(.05,.035),(.045,.05),(0,.065)],12,'kupfer',MESS,achse=f.w,extra=BLANK)
    M.dreh(c,[(2.95,1.56),(3.24,1.56),(3.34,1.60),(3.36,1.68),(3.30,1.75),(3.20,1.77),(3.12,1.72)],64,'kupfer',GOLD_,extra=BLANK,umf=20)
def kolbenskala(M,c):                                    # weisse Striche und Zahlen auf dem Glas: so viele der 42 Dinge sind geschafft. Nach vorn und nach hinten
    c=np.asarray(c,float)+UP*GK['y'];H0,H1=.34,5.55;aus=[]
    for s in (1,-1):
        for i in range(0,43):
            if i==0 or i%5 and i!=42:continue
            h=H0+(H1-H0)*i/42;r=kolbenradius(h)+.012;gross=i%10==0 or i==42;w=.34 if gross else .22;a0=math.pi/2*s+.30;da=w/r;P=[]
            for hh in (h-.018,h+.018):
                r=kolbenradius(hh)+.014;P+=[c+v3(math.cos(a0-da*k/6)*r,hh,math.sin(a0-da*k/6)*r) for k in range(7)]
            nn=[ein(v3(math.cos(a0-da*k/6),.35,math.sin(a0-da*k/6))) for k in range(7)]*2;I=sum([[k,k+1,k+8,k,k+8,k+7] for k in range(6)],[]);q=np.array(I).reshape(-1,3);P_=np.array(P);fn=np.cross(P_[q[:,1]]-P_[q[:,0]],P_[q[:,2]]-P_[q[:,0]]);q=q if (fn*np.array(nn)[q[:,0]]).sum()>0 else q[:,::-1];M.add(P,nn,[(0,0)]*14,q,'putz',(1.7,1.7,1.7),extra=LACK)
            if gross and i!=40:
                a=a0-da-.44/kolbenradius(h);r=kolbenradius(h);d=v3(math.cos(a),0,math.sin(a));dr=(kolbenradius(h+.1)-kolbenradius(h-.1))/.2;v=ein(UP+d*dr);f=F(c+d*(r+.045)+UP*h,np.cross(UP,d),v);schrift(M,f,str(i),0,0,.25,'putz',(1.7,1.7,1.7),w=-.02,d=.004,font='LiberationSans-Bold',extra=LACK)
    return aus
# ---------- Labor ----------
LAB=dict(tr=7.0,mitte=(6.1,12.9),turm=(16.0,-2.95,3.18),kuppel=8.62,kr=3.20)
def turmfenster(M,f,b,h,ton,la=None,licht=None):         # Fenster vor einer runden Wand: Einfassung, Rahmen und Scheibe stehen leicht vor
    M.kasten(f,-b/2-.16,b/2+.16,-.02,h+.16,-.2,.07,'quader',ton,ohne='w');M.flaeche(f,Box(-b/2,.08,b/2,h),'putz',(.02,.02,.02),raster=9,w=.071);fenster(M,f.ab(0,0,.13),0,.08,b,h-.08,None,tiefe=.052,spr=(2,4),bank=None,licht=licht);M.kasten(f,-b/2-.24,b/2+.24,-.14,-.02,-.2,.17,'quader',ton,fase=.02,ohne='w');M.kasten(f,-b/2-.24,b/2+.24,h+.16,h+.27,-.2,.16,'quader',ton,fase=.02,ohne='w')
def labor(M,B,b=19.,t=14.):
    """gelber Putzbau: links Fluegel mit Walmdach, in der Mitte Giebel mit grossem Bogenfenster und blauer Tuer, rechts runder Turm (die Kuppel mit dem Fernrohr dreht sich und ist ein eigenes Teil)"""
    M.off=(1.3,2.1);ab=len(M.P);pz=np.array(PUTZ['ocker'])*1.02;la=LADEN['tuerkis'];ra=KALK_;tr=LAB['tr'];eg=3.7;a,c=LAB['mitte'];vor=.62;aus={};S,N_,R=seiten(B,b,t);tu,tw,tR=LAB['turm'];LI=127
    W=lambda f,w,oe,**k:wandfeld(M,f,w,oe,pz,ra,la,(.12,.40,1.15),**k)
    fe=lambda u,v,b_=1.1,h=1.65,**k:dict(u=u,v=v,b=b_,h=h,art='f',**k)
    # linker Fluegel
    W(B,Box(0,-.6,a,eg),[fe(1.55,1.05,licht=LI),fe(4.3,1.05,licht=LI)]);W(B,Box(0,eg,a,tr),[fe(1.55,eg+.85),fe(4.3,eg+.85)]);W(N_,Box(0,-.6,t,eg),[fe(t*(i+.5)/4,1.05,licht=LI) for i in range(4)],raster=1.2);W(N_,Box(0,eg,t,tr),[fe(t*(i+.5)/4,eg+.85) for i in range(4)],raster=1.2)
    # Rueckseite und Ostseite (dort fuehrt der Weg zur Mine vorbei)
    W(R,Box(0,-.6,b,eg),[fe(2.2,1.05,licht=LI),fe(5.0,1.05,licht=LI),dict(u=9.5,v=.18,b=1.3,h=2.5,s=.5,art='t'),fe(13.6,1.05,licht=LI),fe(16.6,1.05,licht=LI)],raster=1.2,fein=False);W(R,Box(0,eg,b,tr),[fe(x,eg+.85) for x in (2.2,5.0,9.5,13.6,16.6)],raster=1.2,fein=False)
    so=t+tw-.2;W(S,Box(t-so,-.6,t,eg),[fe(t-so+2.4,1.05,licht=LI),fe(t-so+6.6,1.05,licht=LI)],raster=1.2);W(S,Box(t-so,eg,t,tr),[fe(t-so+2.4,eg+.85),fe(t-so+6.6,eg+.85)],raster=1.2)
    # Mittelbau mit Giebel
    C=B.ab(0,0,vor);m=(a+c)/2;br=c-a;th=8.15;gi=1.95;o=[dict(u=m,v=.36,b=2.05,h=2.95,s=1.02,art='t'),dict(u=m,v=4.55,b=3.7,h=3.35,s=1.85,art='g',n=16,spr=(6,3),licht=LI)]
    W(C,Polygon([(a,-.6),(c,-.6),(c,th),(a,th)]),o,raster=.95)
    for f,l in ((F(C.p(a,0,0),-B.w,UP) if 0 else F(C.p(a,0,-vor-4.),B.w,UP),0),(F(C.p(c,0,0),-B.w,UP),1)):M.flaeche(f,Box(0,-.6,vor+4.,th),'putz_alt',pz,raster=1.5,off=M.off)
    gesims(M,C.ab(0,th-.40,0),[(a,-vor-4.),(a,0),(c,0),(c,-vor-4.)][::1],KRANZ,ton=ra,zu=False);g=Polygon([(a,th),(c,th),(m,th+gi)]);M.flaeche(C,g,'putz_alt',pz,raster=1.,off=M.off,w=-.10)
    em=C.ab(m,th+.78,-.10);M.dreh(em.o,[(.56,0),(.56,.05),(.49,.08),(.47,.04)],28,'quader',ra,achse=em.w);M.flaeche(em,kreis(0,0,.47),'putz',BLAUS,raster=9,w=.03,extra=LACK);M.flaeche(em,Polygon([(-.25,-.27),(.25,-.27),(.07,.06),(.07,.24),(.10,.28),(-.10,.28),(-.07,.24),(-.07,.06)]),'putz',(1.6,1.6,1.55),raster=9,w=.045,extra=LACK);M.flaeche(em,Polygon([(-.215,-.24),(.215,-.24),(.115,-.07),(-.115,-.07)]),'putz',(.12,1.3,1.3),raster=9,w=.05,extra=LACK)
    fl=satteldach(M,C.p(a,th,0),-B.w,B.u,t+vor-2.2,br,gi,'dachziegel',ue=.38,og=(.34,.1),walm=(0,0),sparren=(0,0),dick=.11,raster=1.2)
    for f in fl:
        sl=math.hypot(br/2,gi);rundziegel(M,F(f.p(0,-.38,0),f.u,f.v),*sorted((f.sg*-.34,f.sg*(t+vor-2.2))),ton=(1,1,1));x=f.sg*-.17;M.kasten(f,x-.17,x+.17,-.40,sl,-.16,-.02,'quader',ra,ohne='V',teil=1.6)
    # Schild LABOR, Stufen, Laternen
    M.kasten(C,m-2.05,m+2.05,3.66,4.34,.02,.14,'lack',(.13,.40,1.25),fase=.025,ohne='w');p=Box(m-1.99,3.72,m+1.99,4.28);platte(M,C,p.difference(p.buffer(-.045,join_style=2)),.14,.155,'kupfer',GOLD_,extra=BLANK,rueck=False);schrift(M,C,'LABOR',m,4.0,.36,'putz',(1.7,1.65,1.5),w=.14,d=.03,weit=.22)
    [M.kasten(C,m-1.55-.32*i,m+1.55+.32*i,-.4,.35-.115*i,.0,.42+.34*i,'quader',ra*.92,fase=.02,ohne='wv',teil=1.5) for i in range(3)]
    for s in (-1,1):aus.setdefault('lampen',[]).append(an.laterne(M,*C.p(m+s*1.72,2.85,.02),arm=tuple(C.w)))
    # Turm
    c0=B.p(tu,0,tw);M.dreh(c0,[(tR,-.6),(tR,eg),(tR,tr+1.0)],52,'putz_alt',pz,umf=2*math.pi*tR);M.dreh(c0,[(tR+.01,-.7),(tR+.07,-.7),(tR+.07,.80),(tR,.80)],52,'lavastein',(1,1,1),glatt=False);M.dreh(c0,[(tR,.78),(tR+.11,.79),(tR+.11,.88),(tR,.90)],52,'quader',LAVA_*1.2)
    for y,pr in ((eg-.08,GURT),(tr+.62,KRANZ)):M.dreh(c0+UP*y,[(tR+w_,h) for w_,h in pr],52,'quader',ra)
    k=LAB['kuppel'];M.dreh(c0,[(tR+.25,tr+.98),(tR-.10,tr+1.02),(tR-.10,k-.16),(tR+.12,k-.10),(tR+.14,k),(tR-.35,k+.02)],52,'quader',ra*.95)
    for y0,h_ in ((1.05,1.65),(eg+.85,1.75)):
        for g in (-58,-18,22,62,104):
            g_=math.radians(g);d=C.w*math.cos(g_)+C.u*math.sin(g_);f=F(c0+d*(tR-.02)+UP*y0,np.cross(UP,d),UP)
            if f.o[0]>B.p(c+.55,0,0)[0] or d@B.w<-.2:turmfenster(M,f,.92,h_,ra,licht=LI if y0<2 else None)
    # Gesimse, Ecksteine, Sockel, Daecher
    P=[(c-.3,-t),(0,-t),(0,0),(a,0)];P=[(b,-t+so),(b,-t),(0,-t),(0,0),(a,0)][::1]
    for v,pr in ((eg-.08,GURT),(tr-.37,KRANZ)):gesims(M,B.ab(0,v,0),P[::1] if 0 else [(0,0),(a,0)],pr,ton=ra,zu=False);gesims(M,B.ab(0,v,0),[(b,-tw*0-t+so),(b,-t),(0,-t),(0,0)],pr,ton=ra,zu=False)
    for f,x0,x1,l_ in ((B,-.055,a,[]),(N_,-.055,t+.055,[]),(R,-.055,b+.055,[bogen(9.5,-1,1.64,3.7)]),(S,t-so,t+.055,[]),(C,a-.055,c+.055,[bogen(m,-1,2.4,4.4)])):
        p=Box(x0,-.7,x1,.80);p=p.difference(unary_union(l_)) if l_ else p
        for g in (p.geoms if hasattr(p,'geoms') else [p]):platte(M,f,g,0,.055,'lavastein',(1,1,1),rueck=False,raster=1.3);q=g.bounds;M.kasten(f,q[0],q[2],.80,.87,0,.085,'quader',LAVA_*1.2,fase=.015,ohne='w',teil=2.)
    for f,w,li,re in ((B,a,1,0),(N_,t,1,1),(R,b,1,1),(C.ab(a,0,0),br,1,1)):ecken(M,f,w,.88,(th if f.o[0]!=B.o[0] and f is not R and f is not N_ and f is not B else tr)-.42,li,re,ton=LAVA_)
    for bb,s in ((a+.6,'FLH'),):ziegeldach(M,B,bb,t,tr,.36,walm=(1,1),seiten_=s)
    D=F(B.p(c-.6,0,tw-1.2),B.u,UP);ziegeldach(M,D,b-c+.6,t+tw-1.2,tr,.34,walm=(1,1),seiten_='RH')
    verwittern(M,ab,B.o[1],tr,5)
    # Kupferschornstein mit Haube: daraus pufft nach dem ersten Versuch bunter Dampf
    q=B.p(3.0,0,-5.4);M.dreh(q,[(.62,tr+.4),(.62,tr+1.0),(.50,tr+1.15),(.47,tr+3.55),(.60,tr+3.62),(.66,tr+3.75),(.66,tr+4.0),(.56,tr+4.05),(.50,tr+3.9),(0,tr+3.7)],24,'kupfer',KUP,extra=BLANK);[M.dreh(q,[(.495,tr+y),(.55,tr+y+.03),(.55,tr+y+.10),(.485,tr+y+.13)],24,'kupfer',MESS,extra=BLANK) for y in (1.5,2.5)];aus['schlot']=q+UP*(tr+4.1)
    # Steigrohre an der Wand und das Rohr zum Grossen Kolben: kommt aus dem Labor, steigt auf und biegt sich wie ein Schwanenhals in den Hals des Kolbens
    return aus
def kuppel(M):                                           # Kupferkuppel mit Spalt und Fernrohr, Ursprung = Mitte auf Hoehe des Kranzes; dreht sich um die Hochachse. Fernrohr zeigt nach +z
    r=LAB['kr'];n=48;sp=.36;von=math.pi/2+sp/2*1.0;prof=[(r+.06,0),(r+.06,.20),(r,.24)]+[(r*math.cos(t),.24+r*math.sin(t)) for t in np.linspace(.0,math.pi/2*.985,15)]
    # dreh: Winkel t zaehlt von x nach z; der Spalt liegt bei +z und reicht ueber den Scheitel
    w=.72;tt=np.linspace(0,math.pi/2,13);P=[];N=[];I=[];U=[]
    M.dreh((0,0,0),prof[:3],n,'kupfer',PAT*.9);R=lambda p,a:v3(r*math.cos(p)*math.cos(a),.24+r*math.sin(p),r*math.cos(p)*math.sin(a));G=[]
    for i,p in enumerate(np.linspace(0,math.pi/2*.97,15)):
        b_=math.asin(min(.999,w/2/max(r*math.cos(p),.37)));G.append([R(p,a) for a in np.linspace(math.pi/2+b_,math.pi/2+2*math.pi-b_,49)])
    au.haut(M,G,'kupfer',PAT,mitte=(0,0,0));in_=[[v3(0,.2,0)+(x-v3(0,.2,0))*.975 for x in z] for z in G];au.haut(M,in_,'kupfer',(.25,.22,.20),mitte=(0,50,0)) if 0 else None
    M.dreh((0,.24,0),[(r*.93*math.cos(t),r*.93*math.sin(t)) for t in np.linspace(0,math.pi/2,10)],30,'putz',(.03,.035,.05))
    for a in np.linspace(math.pi/2+.30,math.pi/2+2*math.pi-.30,13):M.rohr([R(p,a)*v3(1.006,1,1.006) for p in np.linspace(0,math.pi/2*.93,11)],.036,'kupfer',GOLD_,n=5,extra=BLANK)
    for s in (-1,1):K=[v3(s*(w/2+.04),.24+math.sin(p)*(r+.05),math.cos(p)*(r+.05)) for p in np.linspace(0,math.pi/2*1.06,14)];[M.balken(x,y,.11,.13,hoch=ein(x+y),layer='kupfer',tint=MESS,fase=0) for x,y in zip(K,K[1:])]
    M.dreh((0,.24+r*.985,0),[(.42,-.06),(.40,.06),(.20,.16),(.10,.30),(.14,.42),(.10,.54),(.03,.62),(.02,1.15),(0,1.2)],16,'kupfer',GOLD_,extra=BLANK)
    d=ein(v3(0,math.sin(math.radians(38)),math.cos(math.radians(38))));o=v3(0,.95,.35);M.dreh(o,[(0,0),(.20,0),(.22,.05),(.22,.9),(.25,.92),(.25,1.0),(.27,1.02),(.27,2.9),(.30,2.92),(.30,3.02),(.33,3.04),(.33,4.55),(.37,4.58),(.37,4.80),(.33,4.82),(.31,4.70)],22,'kupfer',MESS,achse=d,extra=BLANK);M.dreh(o+d*1.05,[(.276,0),(.276,1.80)],22,'planken',(.62,.34,.22),achse=d);M.dreh(o+d*4.72,[(0,.04),(.20,.03),(.31,0)][::-1],22,'putz',(.05,.10,.20),achse=d,extra=LACK);M.rohr([o+d*1.2+v3(.30,.12,0),o+d*2.2+v3(.34,.12,0)],.045,'kupfer',MESS,n=8,extra=BLANK)
def ecken_rund(P,r,n=8):                                  # Linienzug mit runden Boegen an den Ecken (r = Abstand des Bogenanfangs von der Ecke)
    P=[np.asarray(p,float) for p in P];K=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):d,e=ein(a-b),ein(c-b);K+=[(b+d*r)*(1-t)**2+b*2*t*(1-t)+(b+e*r)*t*t for t in np.linspace(0,1,n)]
    return K+[P[-1]]
def schwanenhals(M,a,c,r=.17,glas=(6.4,9.6)):            # Kupferrohr vom Labordach (Punkt a unter der Dachhaut) hinauf, hinueber und in den Hals des Grossen Kolbens (Mitte c am Boden). Liefert Mittellinie und die Stelle mit dem Glasrohr (Abstand von der Kolbenmitte)
    a,c=np.asarray(a,float),np.asarray(c,float);m=c+UP*(GK['y']+GK['h']);d=ein((a-m)*v3(1,0,1));L=math.hypot(a[0]-m[0],a[2]-m[2]);y=m[1]+1.55;h_=lambda q:m+d*q+UP*(y-m[1]+.05*q)   # das Rohr faellt leicht zum Kolben hin
    K=ecken_rund([a,v3(a[0],h_(L)[1],a[2]),h_(glas[1])],1.1);i0=len(K)-1;K+=[h_(q) for q in np.linspace(glas[1],glas[0],5)[1:]];i1=len(K)-1;K+=ecken_rund([h_(glas[0]),h_(0),m-UP*.55],1.1)[1:];K=np.array(K)
    M.rohr(K[:i0+1],r,'kupfer',KUP,n=16,extra=BLANK);M.rohr(K[i1:],r,'kupfer',KUP,n=16,extra=BLANK)   # dazwischen ein Rohr aus Glas: dort sieht man die Fluessigkeit laufen (src/grosserkolben.js)
    fl=lambda p,t,b=.10:M.dreh(p-t*b/2,[(r,0),(r+.045,.008),(r+.045,b-.008),(r,b)],16,'kupfer',MESS,achse=t,extra=BLANK)
    for p,t in ((v3(a[0],a[1]+2.0,a[2]),UP),(h_(glas[1]),d),(h_(glas[0]),d),(h_(glas[1]+.30),d),(h_(glas[0]-.30),d),(h_((L+glas[1])/2),d),(h_(1.15),d),(v3(m[0],y-1.15,m[2]),UP)):fl(np.asarray(p,float),t)
    return K,i0,i1,h_,d
def stuetze(M,x,z,y,ho,d):                               # schlanker Eisenpfosten mit Schnoerkeln, traegt das Rohr
    o=v3(x,y,z);M.dreh(o,[(.26,0),(.26,.10),(.16,.16),(.12,.60),(.15,.66),(.085,.80),(.065,ho-.5),(.10,ho-.44),(.07,ho-.34),(.05,ho-.1)],10,'eisen',EISENT);d=ein(np.array(d,float));q=np.cross(UP,d)
    M.rohr([o+UP*(ho)+(q*math.cos(t)+UP*math.sin(t))*.19 for t in np.linspace(-math.pi*1.15,math.pi*.15,11)],.028,'eisen',EISENT,n=5)
    for s in (-1,1):M.rohr([o+UP*(ho-1.1)+d*s*.05]+[o+UP*(ho-.55+.28*math.sin(t))+d*s*(.45-.28*math.cos(t)) for t in np.linspace(-1.2,3.4,9)],.018,'eisen',EISENT,n=4)
# ---------- Treppe mit Majolika-Kacheln (wie in Caltagirone) ----------
def kacheltreppe(M,x,b,z0,y0,z1,y1,st=.155):             # Stufen von (z0,y0) nach Norden hinauf bis (z1,y1), halbe Breite b
    n=round((y1-y0)/st);h=(y1-y0)/n;t=(z0-z1)/n;q=M.rng
    for i in range(n):
        z=z0-t*i;y=y0+h*i;f=F((x-b,y,z),(1,0,0),UP);M.flaeche(f,Box(.0,0,2*b,h-.035),'kacheln',np.array((1,1,1))*q.uniform(.94,1.04),raster=1.2,off=(.15*(i%2)*2+.3*(i//3%3),(i%4)*.3+.15));M.kasten(F((x-b,y+h-.035,z),(1,0,0),UP),0,2*b,0,.035,-t-.02,.035,'quader',LAVA_*q.uniform(1.25,1.45),fase=.01,ohne='wv',teil=1.3)
def wangenmauer(M,P,hoch,d=.46,layer='lavastein',ton=(1,1,1),deck=KALK_*.9,unten=.5):  # Mauer entlang von Punkten (x,y,z) mit Deckplatten; hoch = Hoehe ueber den Punkten
    P=[np.asarray(p,float) for p in P]
    for a,b in zip(P,P[1:]):
        u=(b-a)*v3(1,0,1);L=np.linalg.norm(u);f=F(a,u,UP);dy=b[1]-a[1]
        for s,g in ((1,f),(-1,F(b*v3(1,0,1)+UP*a[1],-u,UP))):
            p=Polygon([(0,-unten),(L,min(0,dy)-unten),(L,dy+hoch),(0,hoch)]) if s>0 else Polygon([(0,min(0,dy)-unten),(L,-unten),(L,hoch),(0,dy+hoch)]);M.flaeche(F(g.o+g.w*d/2,g.u,g.v),p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]),layer,ton,raster=1.2,off=(a[0]+a[2],0))
        v=ein(b-a);l=np.linalg.norm(b-a);g=F(a+UP*hoch,v,ein(np.cross(f.w,v)));M.kasten(g,-.02,l+.02,-.01,.10,-d/2-.07,d/2+.07,'quader',deck,fase=.025,teil=1.2)
    for p,q in ((P[0],P[1]),(P[-1],P[-2])):f=F(p,np.cross(UP,ein((p-q)*v3(1,0,1))),UP);M.flaeche(f,Box(-d/2,-unten,d/2,hoch),layer,ton,raster=1.)
def pfeiler(M,x,y,z,b=.62,h=1.15,kugel_=True,layer='lavastein',ton=(1,1,1)):           # Pfeiler mit Deckplatte und Steinkugel
    f=F((x,y,z),(1,0,0),UP);M.kasten(f,-b/2,b/2,-.5,h,-b/2,b/2,layer,ton,fase=.02,ohne='v',teil=1.);M.kasten(f,-b/2-.07,b/2+.07,h,h+.13,-b/2-.07,b/2+.07,'quader',KALK_*.9,fase=.03)
    if kugel_:M.dreh(f.p(0,h+.13,0),[(.13,0),(.10,.05),(.09,.08)]+[(.20*math.sin(t),.27-.20*math.cos(t)) for t in np.linspace(.5,math.pi,8)],14,'quader',KALK_*.95)
# ---------- Brunnen ----------
def brunnen(M,x,z,y):                                    # achteckiges Becken mit Kacheln, zwei Schalen, oben ein Wassertropfen aus Kupfer
    c=v3(x,y,z);n=8;g=22.5;dreheck(M,c,[(2.5,-.3),(2.5,.13),(2.42,.17)],n,'quader',KALK_*.80,g,deckel=True);dreheck(M,c,[(2.14,.15),(2.14,.28),(2.02,.33),(2.02,.66),(2.12,.70),(2.22,.74),(2.22,.84),(1.78,.84),(1.78,.30)],n,'quader',KALK_*.92,g);R=2.02*math.cos(math.pi/8)
    for i in range(n):a=2*math.pi*(i+.5)/n+math.radians(g);d=v3(math.cos(a),0,math.sin(a));f=F(c+d*R,np.cross(UP,d),UP);M.flaeche(f,Box(-.60,.36,.60,.63),'kacheln',(1,1,1),raster=.6,w=.012,off=(0,.015));p=Box(-.64,.335,.64,.655);M.flaeche(f,p.difference(Box(-.60,.36,.60,.63)),'putz',BLAUS,raster=9,w=.014,extra=LACK)
    M.dreh(c,[(1.80,.34),(0,.30)],24,'kacheln',(.55,.85,.90));M.dreh(c,[(.52,.28),(.50,.55),(.30,.68),(.22,.95),(.25,1.20),(.20,1.35),(.34,1.46)],16,'quader',KALK_);M.dreh(c,[(.30,1.42),(.72,1.52),(1.04,1.66),(1.12,1.76),(1.10,1.80),(1.02,1.78),(.60,1.64),(0,1.60)],28,'quader',KALK_);M.dreh(c,[(.24,1.60),(.16,1.75),(.14,2.05),(.20,2.16),(.16,2.24)],14,'quader',KALK_);M.dreh(c,[(.14,2.20),(.38,2.28),(.56,2.38),(.60,2.44),(.56,2.46),(.34,2.38),(0,2.35)],22,'quader',KALK_)
    M.dreh(c+UP*2.38,[(0,0),(.13,.02),(.215,.12),(.235,.24),(.20,.37),(.13,.49),(.07,.60),(.03,.72),(0,.80)],20,'kupfer',(.55,1.5,1.6),extra=BLANK);return [c+UP*2.45,c+UP*1.80,c+UP*.72]
# ---------- Karls Auslage ----------
def karls_waren(M,f):                                    # Olivenoel, Tomaten, Zitronen, Auberginen, Knoblauch, Kraeuter
    q=np.random.default_rng(8);h=(1.25,.95,.62)
    for i in range(7):p=f.p(.16+i*.155,.88,-1.00+.05*(i%2));M.dreh(p,[(0,0),(.045,0),(.048,.02),(.048,.19),(.030,.235),(.017,.27),(.016,.33),(.021,.335),(.021,.36),(0,.362)],10,'putz',((.62,.55,.05),(.45,.52,.06),(.75,.60,.07))[i%3],extra=LACK);M.dreh(p+UP*.335,[(.020,0),(.020,.04),(0,.042)],8,'balken',(1.3,1.0,.7))
    for i,(t,r,fl,x) in enumerate((((.78,.06,.035),.045,.88,LACK),((1.5,1.15,.10),.042,1.25,0),((.10,.03,.13),.050,.8,LACK),((1.35,1.28,1.12),.036,.85,0),((.16,.42,.07),.048,.8,0))):
        u=.30+i*.50;M.kasten(f,u-.225,u+.225,.88,.895,-.60,-.10,'planken',h);[M.kasten(f,u-.225,u+.225,.895,.965,w,w+.014,'planken',np.array(h)*q.uniform(.9,1.1)) for w in (-.60,-.114)];[M.kasten(f,a,a+.014,.895,.965,-.586,-.114,'planken',np.array(h)*q.uniform(.9,1.1)) for a in (u-.225,u+.211)];nx,nz=int(.42/(2*r)),int(.47/(2*r))
        for a in range(nx):
            for b in range(nz):kugel(M,f.p(u+(a-(nx-1)/2)*.42/nx+q.normal()*.004,.895+r*fl+q.uniform(0,.03),-.35+(b-(nz-1)/2)*.47/nz+q.normal()*.004),r*q.uniform(.9,1.06),'putz',np.array(t)*q.uniform(.78,1.2),n=6,extra=x,flach=fl)
    ot.korb(M,*f.p(2.3,.88,-1.0),20,1.1,'brot')
    for k in range(3):                                   # Knoblauchzoepfe am Gestell
        u=.5+k*.8
        for j in range(7):kugel(M,f.p(u+.03*(-1)**j,1.98-j*.075,-.02),.036,'putz',(1.4,1.32,1.2),n=6)
def korbflasche(M,x,y,z,r=.24,ton=(.10,.62,.60)):        # grosse Glasflasche im Korb
    o=v3(x,y,z);M.dreh(o,[(0,0),(r*.9,0),(r*1.02,.05),(r*1.06,r*.9),(r*.98,r*1.15)],14,'putz',(.52,.34,.15));[M.rohr([o+v3(math.cos(t)*r*1.07,y_,math.sin(t)*r*1.07) for t in np.linspace(0,2*math.pi,13)],.014,'putz',(.42,.26,.11),n=4) for y_ in (r*.3,r*.65,r*1.1)];M.dreh(o,[(r*.97,r*1.12),(r*.90,r*1.5),(r*.55,r*1.95),(r*.22,r*2.2),(r*.19,r*2.6),(r*.27,r*2.64),(r*.27,r*2.74),(r*.17,r*2.76),(0,r*2.74)],16,'putz',ton,extra=LACK)
# ---------- Zuhause (zum Hineingehen) ----------
SAMMLUNG=('WASSER','KOCHSALZ','EISEN','WACHS','ZUCKER','SPEISE\u00d6L','KUPFER','SCHWEFEL','ALUMINIUM','ETHANOL','ESSIG','KALKWASSER')
def dreh_rahmen(B,u,v,w,g):c,s=math.cos(math.radians(g)),math.sin(math.radians(g));return F(B.p(u,v,w),B.u*c+B.w*s,UP)
def buecher(M,f,u0,u1,v,w,saat=1,h=.24):                 # Buchreihe auf einem Brett
    q=np.random.default_rng(saat);u=u0
    while u<u1-.03:
        d=q.uniform(.022,.055);a=h*q.uniform(.72,1.);t=((.62,.10,.07),(.07,.25,.50),(.10,.36,.22),(.85,.55,.12),(.42,.20,.40),(1.2,1.1,.85))[int(q.integers(6))];M.kasten(f,u,u+d-.003,v,v+a,w,w+.17*q.uniform(.85,1.),'putz',t,ohne='vw');u+=d
def zuhause(M,B,b=12.,t=10.):                             # liefert Orte: regal (12 Plaetze), spiegel, lampen
    pz=np.array(PUTZ['rosa']);la=LADEN['blau'];ra=KALK_;ab=len(M.P);wd=.34;d=7.0;eg,og=3.6,3.1;tr=eg+og;fv=.06;S,N_,R=seiten(B,b,t);M.off=(.7,1.9);aus={}
    tuo=bogen(6.,-.6,2.4,3.35,.75,14);fe=[(2.45,.95,1.9,1.75),(9.55,.95,1.9,1.75)];lo=[bogen(*f) for f in fe]
    M.flaeche(B,Box(0,-.6,b,eg).difference(unary_union(lo+[tuo])),'putz_alt',pz,raster=.6,off=M.off);[M.leibung(B,p,0,-wd,'putz_alt',pz*.95) for p in lo+[tuo]];[gewaende(M,B,*f,ton=ra) for f in fe];gewaende(M,B,6.,0.,2.4,2.75,.75,br=.18,ton=ra,schluss=True)
    for f,p in zip(fe,lo):                                # offene Fenster: nur der Rahmen, man sieht hinein
        u,v,w_,h_=f;i_=bogen(u,v+.06,w_-.13,h_-.12);[M.flaeche(B,p.difference(i_),'lack',WEISS,raster=1.2,w=w0,rueck=r) for w0,r in ((-.14,False),(-.20,True))];M.leibung(B,i_,-.14,-.20,'lack',np.array(WEISS)*.8,teil=.8);M.kasten(B,u-.024,u+.024,v+.06,v+h_-.06,-.20,-.14,'lack',WEISS,ohne='vV');M.kasten(B,u-w_/2,u+w_/2,v+h_*.66-.02,v+h_*.66+.02,-.195,-.145,'lack',WEISS,ohne='uU');laeden(M,B,u,v,w_,h_,la);M.kasten(B,u-w_/2-.2,u+w_/2+.2,v-.115,v-.005,-wd,.14,'quader',ra,fase=.02,ohne='w')
    for s in (-1,1):q=F(B.p(6.+s*1.21,0,-.30),-B.w,UP);M.kasten(q,0,1.10,fv+.02,2.05,-.03,.03,'lack',(.13,.40,.95),fase=.012);[M.kasten(q,.12,.98,y0,y1,-.042,.042,'lack',(.15,.46,1.05),fase=.01) for y0,y1 in ((.22,.95),(1.10,1.90))]      # Tuerfluegel stehen offen
    M.kasten(B,4.5,7.5,-.35,fv,-wd,.55,'quader',ra*.90,fase=.025,ohne='v',teil=1.)
    q=ausleger(M,B,8.05,3.05,.8);platte(M,q,Box(-.40,-.20,.40,.20),-.02,.02,'lack',(.13,.40,.95));beidseits(M,q,lambda g:schrift(M,g,'ZUHAUSE',0,0,.115,'putz',(1.6,1.5,1.3),w=.02,d=.006))
    fx=lambda x,v:dict(u=x,v=v,b=1.06,h=1.55,art='f');bt=dict(u=6.,v=eg+.06,b=1.5,h=2.35,art='b',spr=(3,4));W=lambda f,w,oe,**k:wandfeld(M,f,w,oe,pz,ra,la,**k)
    W(B,Box(0,eg,b,tr),[fx(2.45,eg+.90),bt,fx(9.55,eg+.90)]);balkon(M,B,4.55,7.45,eg+.05,ton=ra)
    for f,w in ((N_,t),(S,t),(R,b)):
        n=3 if w<11 else 3;xs=[w*(i+.5)/n for i in range(n)];zu_=(lambda x:x<d if f is N_ else x>t-d) if f is not R else (lambda x:False);W(f,Box(0,-.6,w,eg),[fx(x,1.02) for x in xs if not zu_(x)],raster=1.3,fein=False);W(f,Box(0,eg,w,tr),[fx(x,eg+.90) for x in xs],raster=1.3,fein=False)
    P=RECHT(b,t);gesims(M,B.ab(0,eg-.08,0),P,GURT,ton=ra);gesims(M,B.ab(0,tr-.37,0),P,KRANZ,ton=ra)
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):
        p=Box(-.055,-.7,w+.055,.80);p=p.difference(Box(4.62,-1,7.38,2)) if f is B else p
        for g in (p.geoms if hasattr(p,'geoms') else [p]):platte(M,f,g,0,.055,'lavastein',(1,1,1),rueck=False,raster=1.3);z=g.bounds;M.kasten(f,z[0],z[2],.80,.87,0,.085,'quader',LAVA_*1.2,fase=.015,ohne='w',teil=2.)
        ecken(M,f,w,.88,tr-.38,fein=f is B,ton=LAVA_)
    D=ziegeldach(M,B,b,t,tr,.36,ton=(1,1,1));kamin(M,D['fl'][1].p(D['fl'][1].sg*3.,2.9,0),.85,ton=(1.4,1.2,1.05));verwittern(M,ab,B.o[1],tr,77)
    # Innenraum: Boden aus Kacheln, helle Waende mit blauem Band, Balkendecke
    a0,a1,de=wd,b-wd,3.34;wt=np.array((1.34,1.24,1.04));M.quad(B.p(a0,fv+.004,-.02),B.p(a1,fv+.004,-.02),B.p(a1,fv+.004,-d),B.p(a0,fv+.004,-d),'kacheln',(1.06,.99,.90),uv=[(0,0),(a1-a0,0),(a1-a0,-d),(0,-d)],teil=1.);M.quad(B.p(a0,de,-d),B.p(a1,de,-d),B.p(a1,de,-wd),B.p(a0,de,-wd),'planken',(1.5,1.2,.95),teil=1.2)
    WN,WS,WB=F(B.p(a1,0,-d),B.w,UP) if 0 else F(B.p(a0,0,-wd),-B.w,UP),F(B.p(a1,0,-d),B.w,UP),B.ab(0,0,-d);lr=((WB,a0,a1),(WN,0,d-wd),(WS,0,d-wd))
    for f,x0,x1 in lr:M.flaeche(f,Box(x0,fv,x1,de),'putz',wt,raster=.9);M.kasten(f,x0,x1,fv,fv+.14,0,.025,'planken',(.62,.42,.32),ohne='wvuU',teil=1.2);M.flaeche(f,Box(x0,1.18,x1,1.25),'putz',(.10,.34,.72),raster=1.5,w=.003)
    M.flaeche(B,Box(a0,fv,a1,de).difference(unary_union(lo+[tuo])),'putz',wt,raster=1.,w=-wd,rueck=True);[M.balken(B.p(a0,de-.07,-w),B.p(a1,de-.07,-w),.18,.20,tint=(.95,.72,.56)) for w in (1.6,3.2,4.8,6.4)]
    H=(1.25,.92,.66);I=lambda u,w,g=0:dreh_rahmen(B,u,fv,w,g)
    # Regal mit der Stoffsammlung in der Mitte der Rueckwand: zwoelf Plaetze mit Namensschildern
    r0,r1=4.15,7.85;M.kasten(WB,r0-.06,r1+.06,fv,2.62,0,.03,'planken',(.62,.42,.30),ohne='w');[M.kasten(WB,x-.03,x+.03,fv,2.66,.0,.40,'planken',H,fase=.008,ohne='w') for x in (r0-.06,r1+.06)];M.kasten(WB,r0-.16,r1+.16,2.66,2.74,0,.46,'planken',H,fase=.012,ohne='w');hoch=(.98,1.50,2.02)
    for v in hoch:M.kasten(WB,r0-.03,r1+.03,v,v+.035,0,.38,'planken',H,fase=.006,ohne='wuU')
    M.kasten(WB,r0-.03,r1+.03,fv,.80,0,.40,'planken',(.90,.62,.44),ohne='wv');[M.kasten(WB,r0+.02+i*.927,r0+.90+i*.927,fv+.08,.74,.40,.42,'planken',H,fase=.01,ohne='w') for i in range(4)];M.kasten(WB,r0-.05,r1+.05,.80,.84,0,.44,'planken',H,fase=.008,ohne='w');[ball_(M,WB.p(r0+.46+i*.927,.44,.44),.022,MESS) for i in range(4)]
    R_=[]
    for i,n_ in enumerate(SAMMLUNG):
        v=hoch[2-i//4];u=r0+.46+(i%4)*.927;R_.append([round(float(x),3) for x in WB.p(u,v+.035,.20)]);M.kasten(WB,u-.27,u+.27,v-.085,v-.012,.38,.388,'putz',(1.5,1.42,1.2),ohne='w');schrift(M,WB,n_,u,v-.049,min(.040,.46/breite(n_,'LiberationSans-Bold')),'putz',(.08,.07,.07),w=.388,d=.001,font='LiberationSans-Bold')
    aus['regal']=R_;schild(M,WB.ab(0,0,.02),'MEINE STOFFSAMMLUNG',6.,2.98,2.9,.28,(.12,.36,1.0),(1.6,1.5,1.2),gr=.44)
    # Spiegel mit Goldrahmen (links), daneben Kleiderstange und Truhe
    f=WN if B.u[2]<0 else WN;mu=3.1;fo=f.ab(mu,fv,.0);p=Polygon([(-.55,.12),(.55,.12),(.55,1.75)]+[(.55*math.cos(t_),1.75+.55*math.sin(t_)) for t_ in np.linspace(.15,math.pi-.15,11)]+[(-.55,1.75)]);platte(M,fo,p.buffer(.11),.0,.05,'kupfer',GOLD_,extra=BLANK,rueck=False);M.flaeche(fo,p,'putz',(.80,.86,.90),raster=9,w=.053,extra=BLANK);aus['spiegel']=[*ru_(fo.p(0,1.1,.06)),*ru_(fo.w)[::2]]
    [M.kasten(fo,s*.45-.09,s*.45+.09,-.0,.10,0,.24,'planken',H,fase=.01) for s in (-1,1)];k=f.ab(4.75,fv,.0);[M.rohr([k.p(s*.62,0,.34),k.p(s*.62,1.72,.34)],.022,'planken',H,n=7) for s in (-1,1)];M.rohr([k.p(-.70,1.72,.34),k.p(.70,1.72,.34)],.022,'planken',H,n=7);[M.balken(k.p(s*.62,.03,.06),k.p(s*.62,.03,.62),.06,.05,layer='planken',tint=H) for s in (-1,1)]
    for i,t_ in enumerate(((1.6,1.58,1.5),(.14,.34,.70),(.85,.48,.10),(.16,.44,.28))):x=-.45+i*.29;g=F(k.p(x,1.70,.34),k.w,UP);q=Polygon([(-.06,-.05),(.06,-.05),(.24,-.13),(.30,-.62),(.20,-.64),(.17,-.30),(.20,-1.02),(-.20,-1.02),(-.17,-.30),(-.20,-.64),(-.30,-.62),(-.24,-.13)]);platte(M,g,q if q.exterior.is_ccw else Polygon(list(q.exterior.coords)[::-1]),-.035,.035,'putz',np.array(t_),raster=.5);M.rohr([g.p(0,-.05,0),g.p(0,.03,0)],.006,'eisen',EISENT,n=4)
    # Bett mit Flickendecke (rechts hinten), Nachttisch mit Lampe
    q=I(a1-1.05,-5.55,0);M.kasten(q,-.55,.55,.16,.36,-1.35,1.0,'planken',H,fase=.015);[M.kasten(q,-.60,.60,0,h_,w0,w0+.07,'planken',H,fase=.015) for h_,w0 in ((1.05,-1.42),(.62,1.0))];M.kasten(q,-.52,.52,.36,.56,-1.33,.98,'putz',(1.5,1.46,1.36),fase=.05);M.kasten(q,-.40,.40,.55,.70,-1.25,-.85,'putz',(1.6,1.56,1.48),fase=.06);fl=((.80,.16,.10),(.12,.36,.72),(1.3,.78,.16),(.16,.50,.32),(1.45,1.35,1.1))
    for i in range(5):
        for j in range(7):M.kasten(q,-.57+i*.228,-.57+(i+1)*.228,.545+.014*((i+j)%2),.585,-.72+j*.235,-.72+(j+1)*.235,'putz',np.array(fl[(i*2+j*3)%5])*M.rng.uniform(.85,1.1),ohne='vuUwW')
    for s in (-1,1):g=F(q.p(s*.575,0,-.72 if s>0 else .925),q.w*(1 if s>0 else -1)*-1 if 0 else (q.w*-s),UP);[M.quad(g.p(-j*.235*1.-.235,.30,.0) if 0 else q.p(s*.578,.30,-.72+(j+(s<0))*.235),q.p(s*.578,.30,-.72+(j+(s>0))*.235),q.p(s*.578,.58,-.72+(j+(s>0))*.235),q.p(s*.578,.58,-.72+(j+(s<0))*.235),'putz',np.array(fl[(j*3+(8 if s>0 else 0))%5])*.95) if s<0 else M.quad(q.p(s*.578,.30,-.72+(j+1)*.235),q.p(s*.578,.30,-.72+j*.235),q.p(s*.578,.58,-.72+j*.235),q.p(s*.578,.58,-.72+(j+1)*.235),'putz',np.array(fl[(j*3+8)%5])*.95) for j in range(7)]
    n=I(a1-2.05,-6.55,0);M.kasten(n,-.24,.24,0,.52,-.22,.22,'planken',H,fase=.012);M.dreh(n.p(0,.52,0),[(.07,0),(.07,.02),(.015,.04),(.015,.22)],12,'kupfer',MESS,extra=BLANK);M.dreh(n.p(0,.70,0),[(.14,0),(.08,.17)],14,'putz',(1.5,1.1,.62),extra=LAMPE);aus.setdefault('lampen',[]).append(n.p(0,.78,0))
    # Schreibtisch am rechten Fenster mit Mikroskop, Buechern und Forscherheft
    q=I(a1-.55,-2.35,-90);tisch(M,q,1.7,.72,.76,(1.3,1.0,.76));buecher(M,q,-.80,-.28,.76,-.34,3);M.kasten(q,.05,.40,.76,.785,-.12,.14,'putz',(.13,.38,.80),fase=.004);m_=q.ab(-.05,.76,-.16);M.kasten(m_,-.07,.07,0,.025,-.09,.07,'eisen',(.3,.3,.32),fase=.008);M.rohr([m_.p(0,.02,-.06),m_.p(0,.16,-.09),m_.p(0,.27,-.05)],.016,'eisen',(.3,.3,.32),n=8);M.dreh(m_.p(0,.13,.03),[(.014,0),(.02,.05),(.022,.18),(.027,.19),(.027,.23),(.018,.235)],12,'kupfer',MESS,achse=ein(UP*.92-m_.w*.38),extra=BLANK);M.kasten(m_,-.05,.05,.085,.095,-.04,.06,'eisen',(.25,.25,.27))
    gl=q.ab(.62,.76,-.14);M.dreh(gl.o,[(.09,0),(.08,.02),(.015,.035),(.015,.08)],14,'planken',(.9,.6,.4));M.dreh(gl.p(0,.08,0),[(.13*math.sin(t_),.13-.13*math.cos(t_)) for t_ in np.linspace(0,math.pi,10)],18,'putz',(.12,.42,.78),extra=LACK);s_=I(a1-1.45,-2.35,-90);[M.balken(s_.p(x,0,w),s_.p(x,.44,w),.045,.045,layer='planken',tint=H) for x in (-.18,.18) for w in (-.18,.18)];M.kasten(s_,-.22,.22,.44,.48,-.22,.22,'planken',H,fase=.01);[M.balken(s_.p(x,.46,.19),s_.p(x,.95,.24),.04,.04,layer='planken',tint=H) for x in (-.18,.18)];M.kasten(s_,-.20,.20,.72,.92,.20,.235,'planken',H,fase=.01)
    # Bilder: Periodensystem als buntes Raster, Landkarte von Kolbenhausen
    f=WS;z=f.ab(2.35,1.95,.012);M.kasten(z,-.78,.78,-.44,.46,0,.012,'putz',(1.5,1.46,1.34),ohne='w');fa=((.85,.25,.18),(1.25,.70,.14),(.95,.85,.25),(.20,.55,.35),(.15,.42,.75),(.45,.25,.55))
    for p_ in range(7):
        for g_ in range(18):
            if (p_==0 and 0<g_<17) or (p_ in (1,2) and 1<g_<12):continue
            M.flaeche(z,Box(-.72+g_*.08,.30-p_*.095,-.72+g_*.08+.070,.30-p_*.095+.083),'putz',np.array(fa[0 if g_<2 else 1 if g_<12 else 3 if g_<16 else 4 if g_<17 else 5])*1.05,raster=9,w=.014)
    schrift(M,z,'PERIODENSYSTEM',.02,.415,.045,'putz',(.08,.08,.09),w=.012,d=.001,font='LiberationSans-Bold')
    M.dreh(B.p(6.,fv+.008,-3.6),[(1.62,0),(1.60,.012),(0,.012)],36,'putz_alt',(.82,.16,.10));M.dreh(B.p(6.,fv+.012,-3.6),[(1.42,.0),(1.42,.010),(1.24,.010)],36,'putz_alt',(1.4,1.2,.8));M.dreh(B.p(6.,fv+.014,-3.6),[(.66,.0),(.66,.010),(.0,.010)],28,'putz_alt',(.12,.34,.66))
    for u,w in ((6.,-3.4),(2.9,-5.2),(9.2,-4.4)):c=B.p(u,de-.72,w);M.rohr([B.p(u,de,w),c+UP*.18],.008,'kupfer',MESS,n=5,extra=BLANK);M.dreh(c,[(.04,.13),(.20,.0),(.215,0),(.21,.03),(.05,.17),(.0,.19)],18,'lack',(.12,.40,.95),extra=LACK);M.dreh(c-UP*.02,[(0,0),(.055,.02),(.06,.06),(.03,.11)],12,'putz',(1.5,1.15,.66),extra=LAMPE);aus['lampen'].append(c-UP*.02)
    t2=I(2.3,-2.2,20);M.dreh(t2.o,[(.26,0),(.24,.04),(.05,.08),(.05,.70),(.18,.73),(.46,.74),(.46,.77),(0,.77)],22,'planken',H);M.dreh(t2.p(0,.77,0),[(.05,0),(.13,.04),(.16,.07),(.15,.07),(0,.03)],16,'putz',(.13,.38,.80),extra=LACK);[kugel(M,t2.p(math.cos(i*2.1)*.06,.86+.03*(i>2),math.sin(i*2.1)*.06),.042,'putz',(1.5,1.12,.08),n=8,extra=LACK,flach=1.2) for i in range(4)];pflanze('blumen',B.p(a0+.42,fv+.38,-6.5),(0,0,1),.5,.5,.55,farbe=2);M.dreh(B.p(a0+.42,fv,-6.5),[(0,0),(.17,0),(.23,.32),(.25,.33),(.25,.40),(.21,.40)],14,'putz',TERRA)
    return aus
def ball_(M,p,r,c,n=10,extra=BLANK,layer='kupfer'):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,n//2+2)],n,layer,c,extra=extra)
