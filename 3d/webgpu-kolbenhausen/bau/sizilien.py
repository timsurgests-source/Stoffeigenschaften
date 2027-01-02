# Haeuser wie auf Sizilien: bunter Putz, Sockel und Ecksteine aus Lavastein, Klapplaeden mit Lamellen, Eisenbalkone auf Steinkonsolen, flache Daecher aus Rundziegeln
from wahrzeichen import *
import anlagen as an
KALK_=np.array((1.72,1.72,1.72));LAVA_=np.array((.30,.35,.50));TERRA=np.array((1.34,.56,.30));EISENT=(.16,.17,.19)
PUTZ=dict(ocker=(1.24,.80,.27),rosa=(1.30,.80,.64),rot=(.92,.27,.16),apri=(1.40,.84,.43),creme=(1.46,1.26,.92),weiss=(1.62,1.56,1.46),blau=(.84,1.10,1.34),salbei=(.90,1.04,.72),gelb=(1.50,1.12,.46),terra=(1.16,.52,.30))
LADEN=dict(tuerkis=(.10,.80,.82),gruen=(.13,.46,.27),blau=(.13,.40,.95),braun=(.42,.22,.13),rot=(.78,.14,.09),weiss=(1.7,1.68,1.6),salbei=(.45,.72,.55))
TUEREN=[]                                                # Haustueren (x, z): kulisse.py stellt nichts davor
PFLANZEN=[]                                              # Blumenkaesten, Kuebel, Kletterpflanzen: baeume.py setzt dort Blaetter und Blueten hinein
def pflanze(art,p,w=(0,0,1),b=1.,t=.3,h=.5,**k):PFLANZEN.append(dict(art=art,p=[round(float(v),3) for v in p],w=[round(float(v),3) for v in w],b=round(float(b),2),t=round(float(t),2),h=round(float(h),2),saat=len(PFLANZEN),**k))
# ---------- Profile entlang eines Grundrisses ----------
def versetzt(P,w,zu=True):                               # Grundriss [(u,w)...] um w nach aussen versetzt (aussen = links der Laufrichtung), Ecken auf Gehrung
    P=[np.array(p,float) for p in P];n=len(P);A=[]
    for i,p in enumerate(P):
        d=[]
        if zu or i>0:d.append(ein(p-P[i-1]))
        if zu or i<n-1:d.append(ein(P[(i+1)%n]-p))
        m=[np.array((-q[1],q[0])) for q in d];A.append(p+(m[0]+m[-1])/(1+float(m[0]@m[-1]))*w)
    return A
def gesims(M,B,P,prof,layer='quader',ton=KALK_,zu=True,teil=1.6,extra=0):    # Profil [(vor,hoch)...] von unten nach oben, laeuft um den Grundriss P (im Rahmen B: u und w)
    A=[versetzt(P,w,zu) for w,_ in prof];n=len(P);l=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(prof,prof[1:])])]
    for i in range(n if zu else n-1):
        k=(i+1)%n;L=math.dist(P[i],P[k]);o=M.rng.random()*3
        for j in range(len(prof)-1):
            a,b,c,d=A[j][i],A[j][k],A[j+1][k],A[j+1][i];y0,y1=prof[j][1],prof[j+1][1];M.quad(B.p(a[0],y0,a[1]),B.p(b[0],y0,b[1]),B.p(c[0],y1,c[1]),B.p(d[0],y1,d[1]),layer,ton,uv=[(o,-l[j]),(o+L,-l[j]),(o+L,-l[j+1]),(o,-l[j+1])],teil=teil,extra=extra)
RECHT=lambda b,t,x=0.:[(-x,x),(b+x,x),(b+x,-t-x),(-x,-t-x)]          # Grundriss eines Hauses
GURT=[(0,0),(.05,.0),(.075,.04),(.075,.12),(.03,.165),(0,.17)]
KRANZ=[(0,0),(.045,.01),(.06,.09),(.15,.19),(.20,.20),(.20,.27),(.26,.31),(.27,.38),(0,.38)]
# ---------- Dach ----------
def rundziegel(M,f,x0,x1,y=0.,innen=.30,vor=.08,ton=(1,1,1),r=.092,abst=.205):   # Reihe halbrunder Ziegel an der Traufe: f.u laengs, f.v den Hang hinauf, f.w aus dem Dach heraus
    q=M.rng;n=max(1,round((x1-x0)/abst));a=(x1-x0)/n;m=6;P=[];N=[];U=[];I=[];T=[];k=0;w=np.linspace(0,math.pi,m)
    for i in range(n):
        x=x0+a*(i+.5);R=r*(1+.05*(i%2))*q.uniform(.96,1.04);e=vor+q.uniform(-.015,.02);t=np.array(ton)*q.uniform(.72,1.25)*np.array((1,q.uniform(.9,1.08),q.uniform(.85,1.1)));o=q.random(2)*4
        for yy in (y-e,y+innen):
            for s in w:P.append(f.p(x-math.cos(s)*R,yy,math.sin(s)*R));N.append(-f.u*math.cos(s)+f.w*math.sin(s));U.append((o[0]+s*R,o[1]-yy));T.append(t)
        for j in range(m-1):a_=k+j;I+=[a_,a_+1,a_+m+1,a_,a_+m+1,a_+m]
        c=k+2*m
        for s in w:P.append(f.p(x-math.cos(s)*R,y-e,math.sin(s)*R));N.append(-f.v);U.append((o[0]+math.cos(s)*R,o[1]+math.sin(s)*R));T.append(t*.9)
        for s in w:P.append(f.p(x-math.cos(s)*(R-.02),y-e,math.sin(s)*(R-.02)));N.append(-f.v);U.append((o[0]+math.cos(s)*R,o[1]+math.sin(s)*R));T.append(t*.8)
        for j in range(m-1):a_=c+j;I+=[a_,a_+m,a_+m+1,a_,a_+m+1,a_+1]
        k+=4*m
    I=np.array(I).reshape(-1,3);P=np.array(P);N=np.array(N);fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);um=(fn*N[I[:,0]]).sum(1)<0;I[um]=I[um][:,::-1];M.add(P,N,U,I,'dachziegel',np.array(T))
def ziegeldach(M,C,b,t,tr,neig=.36,ue=.40,walm=(1,1),ton=(1,1,1),seiten_='FLRH',laengs=None):   # flaches Walmdach oder Satteldach ueber dem Rechteck b x t; liefert Firsthoehe und Dachrahmen
    laengs=b>=t if laengs is None else laengs;L,Q=(b,t) if laengs else (t,b);gi=Q/2*neig;a,c=(C.u,-C.w) if laengs else (-C.w,C.u);co=1/math.hypot(1,neig);si=neig*co
    walm=tuple(w*min(1.,1.) for w in walm);fl=satteldach(M,C.p(0,tr,0),a,c,L,Q,gi,'dachziegel',ton,ue=ue,og=(.34,.34),walm=walm,holz=HOLZ*1.1,sparren=(0,0),dick=.10,raster=1.3)
    for s,(o,u,w,W) in dict(F=(C.p(0,tr,0),C.u,C.w,b),R=(C.p(b,tr,0),-C.w,C.u,t),H=(C.p(b,tr,-t),-C.u,-C.w,b),L=(C.p(0,tr,-t),C.w,-C.u,t)).items():
        trauf=(s in 'FH')==laengs or walm[0]>=1
        if s not in seiten_ or not trauf:continue
        x=ue*co if walm[0]>=1 else .34;f=F(o+w*ue*co-UP*(ue*si-.10*co+.005),u,ein(UP*neig-w));rundziegel(M,f,-x,W+x,ton=ton);M.kasten(F(f.p(0,-.02,-.10),u,UP),-x,W+x,-.03,.09,-.20,.02,'putz_alt',(.95,.86,.76),ohne='w',teil=3.)
    return dict(first=tr+gi,fl=fl,gi=gi,laengs=laengs)
def kamin(M,p,h=.8,b=.54,t=.42,ton=(1.4,1.25,1.),g=0.):    # verputzter Kamin mit Ziegelhaube
    hs_=SCHLOTE;hs_.append([round(float(v),2) for v in (*(np.asarray(p,float)+np.array([0,h+.45,0])),b)]);f=rahmen(*p,g);M.kasten(f,-b/2,b/2,-1.3,h,-t/2,t/2,'putz_alt',ton,teil=1.);M.kasten(f,-b/2-.06,b/2+.06,h,h+.08,-t/2-.06,t/2+.06,'quader',KALK_*.8,fase=.02)
    for x in (-b/2+.06,b/2-.06):M.kasten(f,x-.05,x+.05,h+.08,h+.30,-t/2+.02,t/2-.02,'putz_alt',ton,ohne='v')
    for s in (-1,1):q=F(f.p(-b/2-.10,h+.30,s*(t/2+.10)),f.u,ein(UP*.5-f.w*s));M.flaeche(q if q.w[1]>0 else F(f.p(b/2+.10,h+.30,s*(t/2+.10)),-f.u,q.v),Box(0,0,b+.20,math.hypot(t/2+.10,(t/2+.10)*.5)),'dachziegel',(1,1,1),raster=9,off=tuple(M.rng.random(2)*3),w=.02);M.flaeche(q if q.w[1]>0 else F(f.p(b/2+.10,h+.30,s*(t/2+.10)),-f.u,q.v),Box(0,0,b+.20,math.hypot(t/2+.10,(t/2+.10)*.5)),'putz_alt',(.6,.5,.42),raster=9,rueck=True)
    M.rohr([f.p(x,h+.32+(t/2+.10)*.5,0) for x in (-b/2-.12,0,b/2+.12)],.07,'dachziegel',(1,.95,.9),n=7)
# ---------- Fenster, Laeden, Balkone ----------
def lamellen(M,f,u0,u1,v0,v1,w0,w1,ton,st=.072):          # schraege Brettchen: vorn tief, hinten hoch
    n=max(2,round((v1-v0)/st));st=(v1-v0)/n;P=[];U=[];I=[];nn=ein(f.w*st*1.05+f.v*(w1-w0))
    for i in range(n):
        y=v0+st*i;k=len(P);P+=[f.p(u0,y+.004,w1),f.p(u1,y+.004,w1),f.p(u1,y+st*1.05,w0),f.p(u0,y+st*1.05,w0)];U+=[(0,-y),(u1-u0,-y),(u1-u0,-y-st),(0,-y-st)];I+=[k,k+1,k+2,k,k+2,k+3]
    M.add(P,nn,U,I,'lack',ton)
def laeden(M,f,u,v0,b,h,ton,zu=False,vor=.014,fein=True):   # zwei Klapplaeden; offen liegen sie neben dem Fenster an der Wand. fein=False: wenige breite Lamellen (Seiten, Rueckseiten)
    ton=np.array(ton,float)*M.rng.uniform(.9,1.08);bl=b/2
    for s in (-1,1):
        c=u+s*(b/4 if zu else b/2+b/4+.04);a0,a1=c-bl/2+.006,c+bl/2-.006;r=.055;y1=v0+h;m=v0+h*.46
        if not fein:M.kasten(f,a0,a1,v0,y1,0,vor+.030,'lack',ton,ohne='w');lamellen(M,f,a0+r,a1-r,v0+.09,y1-.08,vor+.034,vor+.050,ton*.9,st=.15);continue
        M.kasten(f,a0,a1,v0,y1,vor-.012,vor+.006,'lack',ton*.30,ohne='w')
        for x0,x1 in ((a0,a0+r),(a1-r,a1)):M.kasten(f,x0,x1,v0,y1,vor,vor+.046,'lack',ton,ohne='w')
        for p,q in ((v0,v0+.10),(m,m+.075),(y1-.075,y1)):M.kasten(f,a0+r,a1-r,p,q,vor,vor+.042,'lack',ton*.96,ohne='wuU')
        lamellen(M,f,a0+r,a1-r,v0+.10,m,vor+.008,vor+.036,ton);lamellen(M,f,a0+r,a1-r,m+.075,y1-.075,vor+.008,vor+.036,ton)
        if not zu:[M.kasten(f,min(u+s*(b/2+.0),a0 if s>0 else a1),max(u+s*(b/2+.0),a0 if s>0 else a1),v0+h*k-.02,v0+h*k+.02,.0,vor+.03,'eisen',EISENT,ohne='w') for k in (.15,.85)]
def gelaender_bauch(M,f,u0,u1,t,v=0.,h=.98,ton=EISENT,bauch=.14,abst=.125,seiten_=(1,1),n=4):   # Balkongitter mit Bauch: vorn bei w=t, an den Seiten bis zur Wand
    form=[(0.,.05),(bauch*.75,.20),(bauch,.38),(bauch*.45,.62),(0.,.90)];T_=np.array(ton)
    Z=[(f.p(u0,v,t),f.p(u1,v,t),f.w)]+([(f.p(u0,v,.02),f.p(u0,v,t),-f.u)] if seiten_[0] else [])+([(f.p(u1,v,t),f.p(u1,v,.02),f.u)] if seiten_[1] else [])
    for a,b,w in Z:
        L=np.linalg.norm(b-a);k=max(2,round(L/abst));d=(b-a)/L
        for i in range(1,k):p=a+d*L*i/k;M.rohr([p+w*x+UP*y*h for x,y in form],.0085,'eisen',T_,n=3)
        for y,r in ((.05,.014),(.90,.012)):M.balken(a+UP*y*h,b+UP*y*h,2*r,2*r,hoch=w,layer='eisen',tint=T_,fase=0)
        M.balken(a+UP*h,b+UP*h,.046,.022,layer='eisen',tint=T_*1.25,fase=0)
        for i in range(k):p=a+d*L*(i+.5)/k+UP*h*.95;M.rohr([p+d*math.cos(s)*.038+UP*math.sin(s)*.038 for s in np.linspace(0,2*math.pi,7)],.006,'eisen',T_,n=3) if i%2==0 and w is f.w else None
    for p in [f.p(u0,v,t),f.p(u1,v,t)]:M.dreh(p,[(.022,0),(.022,h),(.034,h+.01),(.040,h+.045),(.024,h+.08),(0,h+.09)],7,'eisen',T_)
def konsole(M,f,u,v,t,br=.17,h=.46,ton=KALK_):           # Steinkonsole, geschwungen; oben bei v, steht t vor
    p=[(0,0),(t,0),(t,-.09)]+[(t*(1-.10-.72*s)+.05*math.sin(s*math.pi*2),-.11-(h-.11)*s**.8) for s in np.linspace(.05,1,7)]+[(0,-h)];g=F(f.p(u-br/2,v,0),f.w,f.v);P=Polygon(p).buffer(0);P=P if P.exterior.is_ccw else Polygon(list(P.exterior.coords)[::-1])
    platte(M,g,P,-br,0,'quader',ton,raster=9)
def balkon(M,f,u0,u1,v,t=.86,ton=KALK_,eisen=EISENT,blumen=True,konsolen=None):   # Platte aus Stein auf Konsolen, Eisengitter mit Bauch, Blumenkaesten am Gitter
    M.kasten(f,u0,u1,v-.11,v,-.04,t,'quader',ton,fase=.03,ohne='w',teil=1.4);M.kasten(f,u0+.06,u1-.06,v-.17,v-.11,0,t-.07,'quader',ton*.92,ohne='wV',teil=1.4);n=konsolen or max(2,round((u1-u0)/1.25))
    for i in range(n):konsole(M,f,u0+.24+(u1-u0-.48)*i/(n-1),v-.17,t-.14,ton=ton)
    gelaender_bauch(M,f,u0+.06,u1-.06,t-.08,v,ton=eisen)
    if blumen:
        k=max(1,round((u1-u0-.5)/1.15));b=(u1-u0-.36)/k
        for i in range(k):
            a=u0+.18+b*i;M.kasten(f,a+.05,a+b-.05,v+.52,v+.70,t+.05,t+.24,'putz',TERRA*M.rng.uniform(.85,1.1),fase=.012);pflanze('geranie',f.p(a+b/2,v+.70,t+.15),f.w,b-.12,.22,.34,farbe=int(M.rng.integers(4)))
def markise(M,f,u0,u1,v,tief=1.25,fall=.42,farben=((.85,.10,.07),(1.55,1.5,1.4)),n=None,stange=True):   # gestreiftes Sonnendach mit Zackenrand
    n=n or max(4,round((u1-u0)/.24));b=(u1-u0)/n
    for i in range(n):
        a,c=u0+b*i,u0+b*(i+1);t=np.array(farben[i%2])*M.rng.uniform(.95,1.05);k=3
        for j in range(k):
            H=lambda s:v-fall*s-.05*math.sin(math.pi*s);W=lambda s:.03+tief*s;p=[f.p(a,H((j+1)/k),W((j+1)/k)),f.p(c,H((j+1)/k),W((j+1)/k)),f.p(c,H(j/k),W(j/k)),f.p(a,H(j/k),W(j/k))];M.quad(*p,'putz',t*.92);M.quad(*p[::-1],'putz',t*.55)
        y=v-fall;q=[f.p(a,y-.17,.03+tief),f.p((a+c)/2,y-.235,.03+tief),f.p(c,y-.17,.03+tief),f.p(c,y,.03+tief),f.p(a,y,.03+tief)];M.add(q,f.w,[(0,0)]*5,[0,1,2,0,2,3,0,3,4],'putz',t*.92);M.add(q,-f.w,[(0,0)]*5,[0,2,1,0,3,2,0,4,3],'putz',t*.55)
    if stange:
        M.rohr([f.p(u0,v-fall,.03+tief),f.p(u1,v-fall,.03+tief)],.016,'eisen',EISENT,n=5)
        for u in (u0+.05,u1-.05):M.rohr([f.p(u,v-fall-.75,.02),f.p(u,v-fall,.03+tief)],.014,'eisen',EISENT,n=5);M.dreh(f.p(u,v-fall-.75,0),[(.05,0),(.05,.02)],8,'eisen',EISENT,achse=f.w)
def topf(M,x,y,z,r=.26,h=.44,ton=TERRA,art='blumen',farbe=None,ph=None,ring=True):   # Terrakottatopf mit Wulst; art = was darin waechst
    t=np.array(ton)*M.rng.uniform(.82,1.12);o=v3(x,y,z);M.dreh(o,[(0,0),(r*.66,0),(r*.70,.03),(r*.93,h*.72),(r*.95,h*.80),(r*1.10,h*.82),(r*1.13,h*.90),(r*1.10,h),(r*.95,h),(r*.92,h*.93)],14,'putz',t)
    if ring:M.dreh(o,[(r*.845,h*.44),(r*.875,h*.465),(r*.86,h*.50)],14,'putz',t*.92)
    M.dreh(o+UP*h*.92,[(r*.95,0),(0,.02)],10,'weg',(.40,.34,.30));pflanze(art,o+UP*h*.95,(0,0,1),r*2.1,r*2.1,ph or r*1.9,farbe=int(M.rng.integers(5)) if farbe is None else farbe)
def kasten_blumen(M,f,u,v,b,art='geranie',farbe=None):   # Tonkasten vor einem Fenster
    M.kasten(f,u-b/2,u+b/2,v,v+.18,.05,.25,'putz',TERRA*M.rng.uniform(.85,1.1),fase=.012);[M.kasten(f,u+s*b*.32-.02,u+s*b*.32+.02,v-.05,v,.0,.24,'eisen',EISENT) for s in (-1,1)];pflanze(art,f.p(u,v+.18,.15),f.w,b,.22,.34,farbe=int(M.rng.integers(4)) if farbe is None else farbe)
def haustuer(M,f,u,v0,b,h,s,ton,tiefe=.26,oberlicht=True):    # zweifluegelige Holztuer mit Fuellungen, im Bogen ein Oberlicht; blaue und gruene Tueren sind gestrichen
    TUEREN.append((float(f.p(u,v0,0)[0]),float(f.p(u,v0,0)[2])));ton=np.array(ton,float);HL='lack' if max(ton[1],ton[2])>ton[0] else 'planken';o=bogen(u,v0,b,h,s,12);k=v0+h-s-.02 if s and oberlicht else 99;M.flaeche(f,o.intersection(Box(u-b,v0,u+b,k)) if k<99 else o,HL,ton,raster=1.4,w=-tiefe)
    if k<99:
        g=o.intersection(Box(u-b,k+.07,u+b,99)).buffer(-.055);M.flaeche(f,o.intersection(Box(u-b,k,u+b,99)).difference(g),'lack',ton*.8,raster=9,w=-tiefe+.02);M.flaeche(f,g,'putz',(int(M.rng.integers(60,245))/128.,.2,.4),raster=9,w=-tiefe,extra=GLAS);M.kasten(f,u-b/2,u+b/2,k-.02,k+.08,-tiefe,-tiefe+.07,'lack',ton*.85,ohne='w')
        for a in (-.6,0,.6):M.kasten(F(f.p(u,k+.07,-tiefe),f.u*math.cos(a)+f.v*-math.sin(a),f.v*math.cos(a)+f.u*math.sin(a)),-.018,.018,0,(s if s else .3)*.92-.06,0,.03,'eisen',EISENT,ohne='w')
    T_=min(k,v0+h);M.kasten(f,u-.03,u+.03,v0,T_-.02,-tiefe,-tiefe+.06,HL,ton*.7,ohne='w')
    for l,r in ((u-b/2+.05,u-.05),(u+.05,u+b/2-.05)):
        for y0,y1 in ((v0+.12,v0+(T_-v0)*.36),(v0+(T_-v0)*.42,T_-.14)):M.kasten(f,l+.05,r-.05,y0,y1,-tiefe,-tiefe+.030,HL,ton*1.12,fase=.014,ohne='w');[M.kasten(f,a,c,d,e,-tiefe,-tiefe+.045,HL,ton*.82,ohne='w') for a,c,d,e in ((l+.02,l+.05,y0-.03,y1+.03),(r-.05,r-.02,y0-.03,y1+.03),(l+.05,r-.05,y0-.03,y0),(l+.05,r-.05,y1,y1+.03))]
    M.dreh(f.p(u+.14,v0+1.05,-tiefe),[(.045,0),(.045,.02),(.02,.035),(.02,.06),(.045,.075),(.05,.10),(0,.12)],10,'kupfer',MESS,achse=f.w,extra=BLANK);M.kasten(f,u-b/2-.20,u+b/2+.20,v0-.18,v0+.01,-tiefe,.36,'quader',LAVA_*1.5,fase=.025,ohne='w')
def verwittern(M,ab,y0,hoehe,saat=1):                    # Putz ab Teil Nr. ab: unten ausgeblichen und feucht, oben satter, grosse weiche Flecken
    q=np.random.default_rng(saat);a=q.uniform(.5,1.1,(4,3));ph=q.random(4)*6.28
    for i in range(ab,len(M.P)):
        if M.L[i][0]!=ID['putz_alt']:continue
        P=M.P[i];n=sum(np.sin(P@k+f) for k,f in zip(a,ph))/4;h=np.clip((P[:,1]-y0)/hoehe,0,1);f=1+.10*n-.10*np.clip(1-h*5,0,1);T_=np.array(M.T[i],float)*f[:,None];m=np.clip(1-h*4.5,0,1)*.30+np.clip(n-.35,0,1)*.35;g=T_.mean(1,keepdims=True);M.T[i]=np.clip(T_*(1-m[:,None])+(g*np.array((1.06,1.0,.90)))*m[:,None],0,2)
def hausnummer(M,f,u,v,nr):                              # Kachel mit Nummer
    M.kasten(f,u-.13,u+.13,v-.13,v+.13,0,.02,'putz',(1.7,1.68,1.6),extra=LACK,ohne='w');p=Box(u-.12,v-.12,u+.12,v+.12);M.flaeche(f,p.difference(p.buffer(-.018)),'putz',(.06,.18,.62),raster=9,w=.022,extra=LACK);schrift(M,f,str(nr),u,v,.13,'putz',(.06,.18,.62),w=.021,d=.002,extra=LACK)
def wandfeld(M,f,w,oe,putz_,rahm=KALK_,la=None,tt=(.50,.30,.19),raster=1.1,zu=0.,fein=True,licht=None):   # verputzte Wand w (Umriss) mit Oeffnungen dict(u,v,b,h,s,art): f Fenster, b Balkontuer, t Haustuer, g grosses Fenster ohne Laeden
    lo=[bogen(o['u'],o['v'],o['b'],o['h'],o.get('s'),o.get('n',10)) for o in oe];putz_=np.array(putz_);M.flaeche(f,w.difference(unary_union(lo)) if lo else w,'putz_alt',putz_,raster=raster,off=M.off)
    for o,p in zip(oe,lo):
        t=o['art']=='t';M.leibung(f,p,0,-.26,'putz_alt',putz_*.9);gewaende(M,f,o['u'],o['v'],o['b'],o['h'],o.get('s'),br=.15 if t else .20 if o['art']=='g' else .115,vor=.035 if o['art']!='g' else .06,ton=rahm,schluss=o['art'] in 'tg')
        if t:haustuer(M,f,o['u'],o['v'],o['b'],o['h'],o.get('s'),o.get('ton',tt));continue
        if la is not None and o['art']!='g' and M.rng.random()<zu:M.flaeche(f,p,'putz',(.05,.05,.05),raster=9,w=-.20);laeden(M,f.ab(0,0,-.10),o['u'],o['v'],o['b'],o['h'],la,zu=True,fein=fein)
        else:
            fenster(M,f,o['u'],o['v'],o['b'],o['h'],o.get('s'),tiefe=.20,spr=o.get('spr') or ((2,4) if o['art']=='b' else (2,3)),bank=None,licht=o.get('licht',licht))
            if la is not None and o['art']!='g':laeden(M,f,o['u'],o['v'],o['b'],o['h'],la,fein=fein)
        if o['art']!='b':M.kasten(f,o['u']-o['b']/2-.20,o['u']+o['b']/2+.20,o['v']-.115,o['v']-.005,-.18,.13,'quader',rahm,fase=.02 if fein else 0,ohne='w')
# ---------- Haus ----------
NR=[0]
def casa(M,B,b,t,putz='ocker',laden='tuerkis',eg=3.45,og=3.15,ng=1,neig=.36,ecke=LAVA_,rahm=KALK_,achsen=None,tuer=None,balkone=(),unten=(),frei=(1,1,1),dachton=(1,1,1),walm=(1,1),tuerton=None,sockel=.80,kamine=1,kaesten=(),zu=.10,s_ton=(1,1,1),gurt=True,seiten_='FLRH',laengs=None,ersatz=None):
    """Haus mit bunter Putzfassade. achsen = Lage der Fensterachsen (Anteil der Breite), tuer = Nummer der Achse mit der Haustuer, balkone = [(erste, letzte Achse)], unten = Achsen ohne Fenster im Erdgeschoss (fuer Laden und Tore)"""
    q=M.rng;M.off=tuple(q.random(2)*4);ab=len(M.P);putz_=np.array(PUTZ[putz] if isinstance(putz,str) else putz,float)*q.uniform(.95,1.05);la=np.array(LADEN[laden] if isinstance(laden,str) else laden,float);S,N_,R=seiten(B,b,t);tr=eg+og*ng;ecke=np.array(ecke);rahm=np.array(rahm)
    if achsen is None:n=max(2,round(b/3.5));achsen=[(i+.5)/n for i in range(n)]
    X=[b*a for a in achsen];tuer=len(X)//2 if tuer is None else tuer;tt=np.array(tuerton if tuerton is not None else (.50,.30,.19),float);fb,fh,bh=1.06,1.55,2.35;tb,th=1.34,2.72;u_t=X[tuer] if tuer>=0 else None;K=dict(X=X,tuer=u_t,tr=tr,eg=eg)
    reihe=lambda f,W,v0,v1,oe,raster=1.1,fein=True:wandfeld(M,f,Box(0,v0,W,v1),oe,putz_,rahm,la,tt,raster,zu,fein)
    oe=[dict(u=x,v=1.02,b=fb,h=fh,art='f') for i,x in enumerate(X) if i!=tuer and i not in unten]
    if tuer>=0:oe.append(dict(u=u_t,v=.18,b=tb,h=th,s=tb/2,art='t'))
    if ersatz:oe=ersatz(oe)
    reihe(B,b,-.6,eg,oe)
    bt={i for a,c in balkone for i in range(a,c+1)}
    for g in range(ng):
        v0,v1=eg+og*g,eg+og*(g+1);reihe(B,b,v0,v1,[dict(u=x,v=v0+(.06 if i in bt else .92),b=fb,h=bh if i in bt else fh,art='b' if i in bt else 'f') for i,x in enumerate(X)])
        for a,c in balkone:balkon(M,B,X[a]-1.12,X[c]+1.12,v0+.05,ton=rahm)
    for f,w,a_ in ((N_,t,frei[0]),(S,t,frei[1]),(R,b,frei[2])):
        n=max(1,round(w/3.9));xs=[w*(i+.5)/n for i in range(n)] if a_ else []
        for g in range(ng+1):v0=-.6 if g==0 else eg+og*(g-1);v1=eg+og*g;reihe(f,w,v0,v1,[dict(u=x,v=(1.02 if g==0 else v0+.92),b=.96,h=1.45,art='f') for x in xs],1.3 if a_ else 2.4,False)
    P=RECHT(b,t)
    if gurt:gesims(M,B.ab(0,eg-.08,0),P,GURT,ton=rahm)
    gesims(M,B.ab(0,tr-.37,0),P,KRANZ,ton=rahm)
    # Sockel aus Lavastein, an der Tuer offen
    lo=[bogen(o['u'],-1,o['b']+.34,o['v']+o['h']+1) for o in oe if o['art']=='t']
    for f,w,l_ in ((B,b,lo),(N_,t,[]),(S,t,[]),(R,b,[])):
        p=Box(-.055,-.7,w+.055,sockel);p=p.difference(unary_union(l_)) if l_ else p
        for g in (p.geoms if hasattr(p,'geoms') else [p]):platte(M,f,g,0,.055,'lavastein',np.array(s_ton),rueck=False,raster=1.3);x0,_,x1,_=g.bounds;M.kasten(f,x0,x1,sockel,sockel+.07,0,.085,'quader',ecke if ecke.mean()<1 else LAVA_*1.2,fase=.015,ohne='w',teil=2.)
    rand=[1 if x else 2 for x in frei];l_,r_,h_=rand
    for (f,w,a_),(li,re) in zip(((B,b,1),(N_,t,frei[0]),(S,t,frei[1]),(R,b,frei[2])),((l_,r_),(h_,1),(1,h_),(r_,l_))):
        if a_:ecken(M,f,w,sockel+.08,tr-.38,li,re,fein=f is B,ton=ecke)
    D=ziegeldach(M,B,b,t,tr,neig,walm=walm,ton=dachton,seiten_=seiten_,laengs=laengs);K.update(D)
    for i in range(kamine):f=D['fl'][i%2];s=(b if D['laengs'] else t)*(.26+.45*i+q.uniform(-.04,.04));sl=math.hypot((t if D['laengs'] else b)/2,D['gi']);p=f.p(f.sg*s,sl*.55,0);kamin(M,p,.85,ton=putz_*.5+np.array((1.4,1.25,1.))*.5,g=float(q.choice((0,90))))
    for i in kaesten:kasten_blumen(M,B,X[i],1.02-.30,1.0) if i<len(X) and i!=tuer else None
    NR[0]+=1
    if tuer>=0:hausnummer(M,B,u_t+tb/2+.42,2.0,NR[0])
    verwittern(M,ab,B.o[1],tr,NR[0]+7);an.SITZE.append([round(float(v),2) for v in B.p(b/2,D['first']+.25,-t/2)]);return K
