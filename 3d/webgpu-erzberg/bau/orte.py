# Kleine Dinge fuer Markt, Hoefe und Gleise: Blumenkasten, Moebel, Picknicktisch, Gleis, Lore, Feuerwehrauto, Koerbe, Faesser, Eimer, Auslagen, Zaun, Truhe
from wahrzeichen import *
from shapely.geometry import Point
from anlagen import marktstand,sack,bank_
LEDER=(.34,.14,.08);LAUB=(.62,.95,.42)
kugel=lambda M,p,r,layer,ton,n=8,extra=0,flach=1.:M.dreh(np.asarray(p,float)-UP*r*flach,[(r*math.sin(t),r*flach*(1-math.cos(t))) for t in np.linspace(0,math.pi,max(4,n//2+1))],n,layer,ton,extra=extra)
def blumenkasten(M,f,u,v,b,ton=None):          # Kasten mit Geranien vor dem Fenster
    q=M.rng;M.kasten(f,u-b/2,u+b/2,v,v+.17,.04,.24,'planken',(.85,.70,.58),fase=.008,ohne='w');c=((1.5,.12,.08),(1.6,.35,.45),(1.5,1.4,1.3))[int(q.integers(3))] if ton is None else ton
    for i in range(round(b/.11)):kugel(M,f.p(u-b/2+.06+(b-.12)*i/max(1,round(b/.11)-1),v+.20+q.uniform(-.02,.05),.14+q.uniform(-.05,.06)),q.uniform(.06,.095),'wiese',np.array(LAUB)*q.uniform(.8,1.3),n=5)
    for i in range(round(b/.075)):kugel(M,f.p(u-b/2+.04+(b-.08)*q.random(),v+.25+q.uniform(-.05,.07),.15+q.uniform(-.09,.11)),q.uniform(.024,.040),'putz',c,n=4)
def knall(M,f):                                # Zeichen fuer Explosion
    M.flaeche(f,Polygon([((.075 if i%2 else .155)*math.cos(i*math.pi/9+.2),.115+(.075 if i%2 else .155)*math.sin(i*math.pi/9+.2)*.9) for i in range(18)]).buffer(0),'putz',(.03,.03,.03),raster=9,w=.003)
def moebel(M,f,u0,u1,v0,v1,t,ton,front=2,layer='lack',griff=True):   # Schrankkorpus an der Wand (f = Wandebene) mit Tueren
    M.kasten(f,u0,u1,v0,v1,0,t,layer,np.array(ton)*.9,fase=.010,ohne='w');b=(u1-u0)/front
    for i in range(front):
        a=u0+b*i;M.kasten(f,a+.02,a+b-.02,v0+.03,v1-.03,t,t+.018,layer,ton,fase=.006,ohne='w')
        if griff:x=a+b-.07 if i%2==0 else a+.07;M.rohr([f.p(x,(v0+v1)/2-.07,t+.018),f.p(x,(v0+v1)/2-.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.045),f.p(x,(v0+v1)/2+.07,t+.018)],.007,'eisen',FARBE['chrom'],n=5,extra=BLANK)
def picknicktisch(M,x,y,z,g,ton=(1.3,1.1,.88)):
    f=rahmen(x,y,z,g);t=np.array(ton);[M.kasten(f,-.95,.95,.72,.765,-.375+i*.152,-.235+i*.152,'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for i in range(5)]
    for s in (-1,1):[M.kasten(f,-.95,.95,.43,.47,min(s*a,s*(a+.135)),max(s*a,s*(a+.135)),'planken_grau',t*M.rng.uniform(.9,1.1),fase=.008) for a in (.60,.745)];q=F(f.p(s*.68,0,0),-f.w if s>0 else f.w,UP);[M.balken(q.p(e*.72,0,0),q.p(e*.24,.72,0),.09,.05,hoch=q.w,tint=t*.85) for e in (-1,1)];M.balken(q.p(-.84,.39,.05),q.p(.84,.39,.05),.05,.10,tint=t*.85)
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
