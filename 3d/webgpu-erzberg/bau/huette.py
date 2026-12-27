# Huettenwerk und Verkehr: Hochofen, Winderhitzer, Giesshalle, Schraegaufzug, Erzbunker, Bruecken, Erzbahn, Hammerwerk, Feuerwehr, Wertstoffhof, Schrottplatz, Weide, Stollen
from zeche import *
import orte as ot,anlagen as an
OFENF=np.array((.44,.52,.66));GELB=(.95,.62,.08);STAUB=np.array((.62,.78,1.02))
def ringband(M,c,r,y,h=.16,d=.07,n=36,ton=(.42,.36,.34),layer='eisen'):M.dreh(np.asarray(c,float)+UP*y,[(r-.02,0),(r+d,0),(r+d,h),(r-.02,h)],n,layer,ton,glatt=False,umf=2*math.pi*r)
def rundbuehne(M,c,y,r0,r1,ton=(.42,.42,.44),gel=GELB,n=28,offen=None):                # runde Buehne mit Gelaender; offen = (von, bis) Winkel ohne Gelaender
    c=np.asarray(c,float);M.dreh(c+UP*y,[(r0,-.10),(r1,-.10),(r1,.0),(r0,.0)],n,'planken_grau',ton,glatt=False,umf=2*math.pi*r1);M.dreh(c+UP*y,[(r1,-.24),(r1+.05,-.24),(r1+.05,.10),(r1,.10)],n,'stahl',GRAUST,glatt=False);P=[c+UP*y+v3(math.cos(t)*(r1-.02),0,math.sin(t)*(r1-.02)) for t in np.linspace(0,2*math.pi,n+1)]
    for i in range(n):
        t=2*math.pi*(i+.5)/n
        if offen and offen[0]<t<offen[1]:continue
        for v in (1.05,.55):M.rohr([P[i]+UP*v,P[i+1]+UP*v],.022,'stahl',gel,n=4)
        M.rohr([P[i],P[i]+UP*1.05],.02,'stahl',gel,n=4)
def flansch(M,p,d,r,b=.10,ton=(.40,.36,.34)):M.dreh(np.asarray(p,float)-ein(np.asarray(d,float))*b/2,[(r,0),(r+.10,0),(r+.10,b),(r,b)],18,'eisen',ton,achse=ein(np.asarray(d,float)),glatt=False)
def dickrohr(M,P,r,ton=STAUB,layer='rost',n=16,fl=True):
    M.rohr(P,r,layer,ton,n=n)
    if fl:[flansch(M,p,np.asarray(q)-np.asarray(p),r) for p,q in zip(P,P[1:])];flansch(M,P[-1],np.asarray(P[-1])-np.asarray(P[-2]),r)
def hochofen(M,x,z,y):                                                                # Ofen mit Saeulen, Heisswindring, Buehnen, Gicht; liefert Orte: abstich, gicht, rauch
    c=v3(x,y,z);D=lambda p,n=36,l='rost',t=OFENF,u=26.,**k:M.dreh(c,p,n,l,t,umf=u,**k)
    D([(6.7,-.9),(6.7,1.25),(6.45,1.45),(0,1.45)],36,'bruch',(.78,.75,.75),40.);D([(4.0,1.45),(4.0,5.7),(3.6,5.9)],36,'rost',OFENF*.80,25.);[ringband(M,c,4.0,v,.24,.10) for v in (1.7,2.9,4.1,5.3)];D([(3.5,5.8),(3.55,6.4),(4.5,10.0),(4.6,10.5)]);D([(4.6,10.5),(4.55,11.2),(3.95,16.4),(3.35,21.4),(2.95,24.6),(3.25,24.7),(3.25,25.1),(2.3,25.1)]);[ringband(M,c,r,v,.14,.07) for r,v in ((3.85,7.5),(4.25,9.),(4.42,12.2),(4.21,14.0),(3.80,17.6),(3.55,19.6),(3.12,23.2))]
    for i in range(24):                                                               # Kuehlkaesten
        t=2*math.pi*(i+.5)/24;d=v3(math.cos(t),0,math.sin(t));[M.kasten(F(c+d*r+UP*v,(d[2],0,-d[0]),ein(UP-d*.12)),-.16,.16,-.18,.18,-.05,.07,'eisen',(.34,.30,.29),ohne='w') for r,v in ((4.30,13.1),(4.05,15.2),(3.68,18.6),(3.44,20.5))]
    for i in range(8):                                                                # Tragsaeulen
        t=2*math.pi*(i+.5)/8;d=v3(math.cos(t),0,math.sin(t));M.dreh(c+d*5.35+UP*1.45,[(.55,0),(.55,.22),(.34,.34),(.32,8.2),(.50,8.45),(.50,8.6)],14,'stahl',GRAUST)
    D([(4.7,10.05),(5.8,10.05),(5.8,10.55),(4.7,10.55)],32,'stahl',GRAUST,30.,glatt=False)
    RW=[c+v3(math.cos(t)*6.15,8.1,math.sin(t)*6.15) for t in np.linspace(0,2*math.pi,41)];M.rohr(RW,.62,'rost',STAUB,n=14)       # Heisswindring
    for i in range(12):
        t=2*math.pi*(i+.25)/12;d=v3(math.cos(t),0,math.sin(t));M.rohr([c+d*6.05+UP*7.6,c+d*5.6+UP*6.6,c+d*4.75+UP*5.15,c+d*4.0+UP*4.95],[.24,.20,.17,.13],'eisen',(.46,.40,.38),n=10);M.dreh(c+d*4.05+UP*4.95,[(.0,0),(.30,0),(.30,.10),(0,.10)],12,'eisen',(.30,.28,.28),achse=d);ball(M,c+d*5.62+UP*6.62,.25,(.36,.32,.31),10,0,'eisen')
    for v,r0,r1 in ((10.6,4.4,7.1),(16.0,3.9,5.7),(21.2,3.3,5.0),(25.2,2.2,4.9)):rundbuehne(M,c,v,r0,r1);[stab(M,c+v3(math.cos(t)*r0,v-1.5,math.sin(t)*r0),c+v3(math.cos(t)*(r1-.1),v-.12,math.sin(t)*(r1-.1)),.14,.14,GRAUST) for t in np.arange(8)*math.pi/4+.3]
    # Gicht: Doppelverschluss, darueber das Gasrohr
    D([(2.3,25.1),(2.3,26.4),(1.15,27.4),(1.15,28.0),(2.5,29.1),(2.6,29.3)],28,'rost',OFENF*.9,15.);D([(2.6,29.3),(2.45,29.3),(1.2,28.3),(0,28.2)],28,'eisen',(.30,.25,.24),15.);O=[]
    for t in (math.pi*.25,math.pi*.75,math.pi*1.25,math.pi*1.75):d=v3(math.cos(t),0,math.sin(t));q=c+d*2.75+UP*24.3;w=c+v3(d[0]*3.15,29.6,d[2]*3.15);k=c+v3(0,33.6,d[2]*1.2);M.rohr([q,c+d*3.15+UP*26.2,w,(w+k)/2+UP*.4,k],.52,'rost',STAUB,n=14);O.append(k)
    top=c+UP*34.6;M.rohr([O[2],top],.70,'rost',STAUB,n=14);M.rohr([O[0],top],.70,'rost',STAUB,n=14);M.dreh(top-UP*.6,[(.85,0),(.95,.3),(.95,1.0),(.5,1.5),(.42,2.8),(.52,2.85),(.52,3.0),(0,3.0)],18,'rost',STAUB)
    f=F(c,(1,0,0),UP)
    for sx in (-1,1):                                                                 # Geruest ueber der Gicht
        for sz in (-1,1):profil(M,f.p(sx*3.6,25.2,sz*3.6),f.p(sx*3.6,36.2,sz*3.6),.26,.30,hoch=(1,0,0),ton=GRAUST)
        [stab(M,f.p(sx*3.6,a,-3.6),f.p(sx*3.6,b,3.6),.12,.10,GRAUST) for a,b in ((25.6,30.8),(30.8,25.6),(31.,36.),(36.,31.))]
    for v in (30.9,36.2):[profil(M,f.p(-3.75,v,s*3.615),f.p(3.75,v,s*3.615),.24,.30,ton=GRAUST) for s in (-1,1)];[profil(M,f.p(s*3.615,v,-3.75),f.p(s*3.615,v,3.75),.24,.32,ton=GRAUST) for s in (-1,1)]
    satteldach(M,f.p(-4.1,36.4,-4.1),v3(1,0,0),v3(0,0,1),8.2,8.2,1.5,'blech',(.60,.56,.52),ue=.3,og=(.3,.3),holz=np.array(GRAUST)*1.2,sparren=(0,0),dick=.05,raster=1.8);[leuchtkugel(M,f.p(a,b,3.62),.11,(1.5,1.05,.5),8) for a,b in ((-3.6,30.2),(3.6,30.2))]
    # Treppenturm an der Suedseite
    t0,t1=c+v3(-1.7,0,6.9),c+v3(1.9,0,9.3);[profil(M,(a,y-.3,b),(a,y+25.4,b),.20,.22,hoch=(1,0,0),ton=GRAUST) for a in (t0[0],t1[0]) for b in (t0[2],t1[2])];v=0.;k=0
    while v<25.:
        w=min(25.2,v+2.65);a,b=(t0[0]+.7,t1[0]-.7) if k%2==0 else (t1[0]-.7,t0[0]+.7);z_=t0[2]+.55 if k%2==0 else t1[2]-.55;e,g=v3(a,y+v,z_),v3(b,y+w,z_);[M.balken(e+v3(0,0,s*.48),g+v3(0,0,s*.48),.06,.24,layer='stahl',tint=GRAUST,fase=0) for s in (-1,1)];n=11
        for i in range(n):q=e+(g-e)*(i+.5)/n;M.kasten(F(q,(1,0,0),UP),-.13,.13,-.02,.02,-.46,.46,'planken_grau',(.5,.5,.52))
        gelaender(M,[e+v3(0,0,.5 if k%2 else -.5),g+v3(0,0,.5 if k%2 else -.5)],ton=GELB,pf=1.3,knie=False);M.kasten(F(v3(b,y+w,t0[2]),(1,0,0),UP),-.7,.7,-.11,-.03,0,t1[2]-t0[2],'planken_grau',(.45,.45,.47));v=w;k+=1
    [M.kasten(F(v3(t0[0]+1.8,y+v,t0[2]-(1.4 if v<12 else 2.6)),(1,0,0),UP),-.6,.6,-.095,-.015,0,1.6 if v<12 else 2.7,'planken_grau',(.45,.45,.47)) for v in (10.6,16.0,21.2,25.2)]
    # Abstichloch nach Westen
    A=F(c+v3(-4.0,0,0),(0,0,1),UP);M.kasten(A,-.75,.75,1.45,3.3,-.2,.42,'eisen',(.36,.31,.30),fase=.05,ohne='w');M.dreh(A.p(0,2.35,.42),[(0,0),(.26,.0),(.36,.05),(.36,.10),(0,.02)],18,'halde',(.55,.45,.40),achse=A.w);M.dreh(A.p(0,2.35,.44),[(0,0),(.16,.01),(0,.02)],12,'putz',(1.6,.42,.05),achse=A.w,extra=LEUCHT)
    return dict(abstich=A.p(0,2.3,.55),gicht=c+UP*29.4,gas=c+UP*37.6,oben=top)
def winderhitzer(M,x,z,y,r=3.,h=19.,ab=(-1,0,0),bu=0.):           # bu = Buehne etwas hoeher, damit sich die Buehnen der Nachbarn nicht in einer Ebene schneiden
    c=v3(x,y,z);M.dreh(c,[(r+.55,-.7),(r+.55,.55),(r+.35,.75),(0,.75)],30,'bruch',(.80,.77,.77),umf=22.);M.dreh(c,[(r,.7),(r,h-r*.9)]+[(r*math.cos(t),h-r*.9+r*.9*math.sin(t)) for t in np.linspace(.12,1.42,8)],36,'rost',STAUB,umf=19.)
    [ringband(M,c,r,v,.12,.06) for v in np.arange(2.6,h-r,2.4)];rundbuehne(M,c,h-r*1.0+bu,r,r+1.15,n=26);[stab(M,c+v3(math.cos(t)*r,h-r-1.3,math.sin(t)*r),c+v3(math.cos(t)*(r+1.05),h-r-.12,math.sin(t)*(r+1.05)),.12,.12,GRAUST) for t in np.arange(8)*math.pi/4]
    k=c+UP*(h-.02);M.dreh(k,[(.55,-.35),(.5,.1),(.5,.8),(.62,.85),(.62,1.0),(0,1.0)],14,'eisen',(.42,.37,.35));a=ein(np.array(ab,float));s=np.cross(UP,a)
    for v,q in ((1.9,.72),(5.0,.50)):M.dreh(c+a*(r-.1)+UP*v,[(0,0),(q,0),(q,.22),(q*.92,.30),(0,.34)],18,'eisen',(.46,.40,.38),achse=a);[M.dreh(c+a*(r+.18)+UP*v+(s*math.cos(t)+UP*math.sin(t))*q*.9,[(0,0),(.04,0),(.03,.05),(0,.05)],6,'eisen',(.3,.28,.28),achse=a) for t in np.arange(10)*math.pi/5]
    d=ein(a+s*1.4);leiter(M,c+d*(r+.02)+UP*.8,c+d*(r+.02)+UP*(h-r+.1),d);return c+UP*(h+1.)
def staubsack(M,x,z,y):
    c=v3(x,y,z);M.dreh(c,[(.35,3.2),(.5,3.6),(2.5,7.2),(2.55,13.2),(1.1,15.8),(.95,16.9)],28,'rost',STAUB,umf=16.);[ringband(M,c,r,v,.14,.07,28) for r,v in ((2.52,7.4),(2.53,10.2),(2.54,13.0))];M.dreh(c,[(.35,2.2),(.38,3.3)],14,'eisen',(.4,.36,.34))
    for t in (.8,2.36,3.94,5.5):d=v3(math.cos(t),0,math.sin(t));profil(M,c+d*2.75-UP*.4,c+d*2.75+UP*8.,.28,.32,hoch=d,ton=GRAUST);M.kasten(F(c+d*2.75,(1,0,0),UP),-.5,.5,-.6,.3,-.5,.5,'quader',STEIN*.7,fase=.03,ohne='v')
    return c+UP*16.9
def schraegaufzug(M,a,b,y0):                                                          # Gitterbahn vom Erzbunker zur Gicht, a und b = Mitte der Schienen unten/oben
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);n=ein(np.cross(v3(1,0,0),d));n=n if n[1]>0 else -n;m=n*.95;gitter(M,a-m,b-m,2.3,1.5,hoch=n,n=16,ton=GRAUST,ecke=.18,st=.10);L=np.linalg.norm(b-a)
    [M.balken(a+v3(s*.62,0,0)-n*.10,b+v3(s*.62,0,0)-n*.10,.08,.12,hoch=n,layer='eisen',tint=(.60,.55,.52),fase=0) for s in (-1,1)];k=int(L/1.5)
    for i in range(k+1):q=a+d*L*i/k-n*.17;M.balken(q-v3(1.05,0,0),q+v3(1.05,0,0),.14,.10,hoch=n,layer='stahl',tint=GRAUST,fase=0,ohne='uU')
    for t,br in ((.36,2.0),(.70,2.3)):
        p=a+(b-a)*t-n*1.8;[gitter(M,p+v3(s*1.15,0,0),v3(p[0]+s*(1.15+br*.5),y0,p[2]+.3),.55,.55,hoch=(0,0,1),ton=GRAUST,ecke=.11,st=.06) for s in (-1,1)];[M.kasten(F(v3(p[0]+s*(1.15+br*.5),y0,p[2]+.3),(1,0,0),UP),-.7,.7,-.8,.25,-.7,.7,'quader',STEIN*.7,fase=.04,ohne='v') for s in (-1,1)]
        h=p[1]-y0
        for v0,v1 in ((.12,.50),(.50,.90)):x0,x1=1.15+br*.5*(1-v0),1.15+br*.5*(1-v1);kreuz(M,(p[0]-x0,y0+h*v0,p[2]+.15),(p[0]+x0,y0+h*v0,p[2]+.15),(p[0]+x1,y0+h*v1,p[2]+.05),(p[0]-x1,y0+h*v1,p[2]+.05),.16,GRAUST);stab(M,(p[0]-x1,y0+h*v1,p[2]+.05),(p[0]+x1,y0+h*v1,p[2]+.05),.18,.18,GRAUST)
    [M.rohr([a+v3(s*.28,0,0)+n*.12,b+v3(s*.28,0,0)+n*.12],.022,'eisen',(.25,.25,.26),n=4) for s in (-1,1)];return d,n
def kuebel(M):                                                                       # Kippkuebel des Aufzugs, Ursprung auf den Schienen, faehrt laengs +z bergauf
    f=F((0,0,0),(0,0,1),UP);c=np.array((.50,.16,.09));un=[(-.75,.34,-.48),(.70,.34,-.48),(.70,.34,.48),(-.75,.34,.48)];ob=[(-.85,1.35,-.62),(1.05,1.35,-.62),(1.05,1.35,.62),(-.85,1.35,.62)]
    for i in range(4):j=(i+1)%4;q=[f.p(*un[j]),f.p(*un[i]),f.p(*ob[i]),f.p(*ob[j])];M.quad(*q,'stahl',c,teil=.7);M.quad(q[1],q[0],q[3],q[2],'stahl',c*.6,teil=.7);M.rohr([f.p(*ob[i]),f.p(*ob[j])],.035,'eisen',EIS,n=5)
    M.quad(f.p(*un[3]),f.p(*un[2]),f.p(*un[1]),f.p(*un[0]),'stahl',c*.6);[M.dreh(f.p(u,.18,s*.62-.06*s),[(0,0),(.18,0),(.18,.08),(.22,.08),(.22,.12),(0,.12)],14,'eisen',(.45,.42,.4),achse=f.w*s) for u in (-.5,.5) for s in (-1,1)];haufen(M,.0,1.12,.05,.62,.42,'halde',(.75,.62,.60),5)
def innenwand(M,f,W,v0,v1,lo=(),ton=(.62,.56,.54),d=.26,giebel=None,teil=1.6,spr=None):   # Rueckseite einer Backsteinwand mit Durchblicken
    p=Polygon([(0,v0),(W,v0),(W,v1)]+([(W/2,v1+giebel)] if giebel else [])+[(0,v1)]);l=unary_union(list(lo)) if lo else None;M.flaeche(f,p.difference(l) if l is not None else p,'ziegel',ton,raster=teil,w=-d,rueck=True)
    for q in lo:
        q=q.intersection(p);x0,y0,x1,y1=q.bounds
        if y0<=v0+.02:M.leibung(f,q,-d,0,'ziegel',np.array(ton)*.9,offen=[lambda m,e:m[1]<v0+.03],teil=2.);continue
        M.leibung(f,q,-d,-.13,'ziegel',np.array(ton)*.9,teil=2.);n,m=max(2,round((x1-x0)/.62)),max(2,round((y1-y0)/.70));[M.kasten(f,x-.025,x+.025,y0,y1,-.17,-.13,'stahl',(.12,.13,.13),ohne='WvV') for x in [x0+(x1-x0)*i/n for i in range(1,n)]];[M.kasten(f,x0,x1,y-.025,y+.025,-.17,-.13,'stahl',(.12,.13,.13),ohne='WuU') for y in [y0+(y1-y0)*i/m for i in range(1,m)]]
def giesshalle(M,B,b=20.,t=18.,tr=8.4,gi=4.2,abst=None):                                # Giesshalle, nach Westen offen; abst = Ort des Abstichlochs. Liefert Rinne (Punkte) und Lampen
    M.off=(.2,.9);S,N_,R=seiten(B,b,t);st=ROTST;P=.17;X=lambda i,n,W:W*i/n;br=.17;Y=[0,2.8,5.6,8.4]
    fe=[(0,1,2),(1,1,2),(6,1,2),(7,1,2),(2,2,2),(3,2,2),(4,2,2),(5,2,2)];eisenfach(M,B,b,0,tr,8,3,fen=fe,aus=[(2,0,1,4)],giebel=gi,st=st,schraeg=[(0,0,1),(1,0,-1),(6,0,1),(7,0,-1)])
    loch=lambda n,W,q:[Box(W*i/n+br/2+.04,Y[j0]+br/2+.04,W*(i+1)/n-br/2-.04,Y[j1+1]-br/2-.04) for i,j0,j1 in q];innenwand(M,B,b,0,tr,loch(8,b,fe)+[Box(b*2/8,-.0,b*6/8,Y[2])],giebel=gi)
    q=[(i,1,2) for i in range(6)];[(eisenfach(M,f,t,0,tr,6,3,fen=q,st=st,schraeg=[(0,0,1),(5,0,-1)]),innenwand(M,f,t,0,tr,loch(6,t,q))) for f in (N_,S)]
    eisenfach(M,R,b,0,tr,8,3,fen=[(0,1,2),(1,1,2),(6,1,2),(7,1,2)],aus=[(2,0,2,4)],giebel=gi,st=st);innenwand(M,R,b,0,tr,loch(8,b,[(0,1,2),(1,1,2),(6,1,2),(7,1,2)])+[Box(b*2/8,0,b*6/8,Y[3])],giebel=gi)
    [(M.balken(B.p(u,.0,.10),B.p(u,Y[2],.10),.34,.30,hoch=B.w,layer='stahl',tint=st,fase=.01),M.balken(B.p(u,Y[2]-1.2,.10),B.p(u+s*1.2,Y[2]-.05,.10),.20,.18,hoch=B.w,layer='stahl',tint=st,fase=0)) for u,s in ((b*2/8,1),(b*6/8,-1))];profil(M,B.p(b*2/8-.2,Y[2]+.0,.10),B.p(b*6/8+.2,Y[2]+.0,.10),.30,.46,ton=st)
    # Dach mit Luefteraufsatz und Bindern
    fl=satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'blech',(.52,.47,.44),ue=.5,og=(.5,.5),holz=np.array(ROTST)*1.2,sparren=(0,0),dick=.06,raster=2.);w=3.4;y=tr+gi-w*gi/b+.02
    for s in (-1,1):
        f=F(B.p(b/2+s*w/2,y,-1.6 if s>0 else -t+1.6),-B.w if s>0 else B.w,UP);k=t-3.2
        for i in range(7):M.balken(f.p(k*i/6,-.2,0),f.p(k*i/6,1.5,0),.14,.14,layer='stahl',tint=st,fase=0)
        for v in (.15,.42,.69,.96):M.kasten(F(f.p(0,v,.0),f.u,ein(UP-f.w*.55)),0,k,0,.30,-.01,.01,'blech',(.50,.45,.42),teil=2.)
    satteldach(M,B.p(b/2-w/2,y+1.45,-1.6),-B.w,B.u,t-3.2,w,.75,'blech',(.52,.47,.44),ue=.45,og=(.35,.35),holz=np.array(ROTST)*1.2,sparren=(0,0),dick=.05,raster=2.)
    for i in range(1,6):
        w_=-t*i/6;K=lambda u,v:B.p(u,v,w_);h=lambda u:tr+gi*(1-abs(u-b/2)/(b/2))-.18;profil(M,K(.2,tr-.1),K(b-.2,tr-.1),.18,.24,ton=GRAUST);[M.balken(K(x0,h(x0)),K(b/2,h(b/2)),.16,.18,layer='stahl',tint=GRAUST,fase=0) for x0 in (.2,b-.2)];Q=[2.6,5.1,7.6,10.,12.4,14.9,17.4];[stab(M,K(u,tr),K(u,h(u)),.09,.09,GRAUST) for u in Q];[stab(M,K(u,tr),K(v,h(v)),.08,.07,GRAUST) for u,v in ((2.6,5.1),(5.1,7.6),(7.6,10.),(12.4,10.),(14.9,12.4),(17.4,14.9))]
    # Laufkran
    [profil(M,B.p(u,6.35,-.4),B.p(u,6.35,-t+.4),.26,.40,ton=GRAUST) for u in (.55,b-.55)];kz=-6.2;[profil(M,B.p(.55,6.85,kz+s*.55),B.p(b-.55,6.85,kz+s*.55),.24,.55,ton=GELB) for s in (-1,1)];kx=5.4;M.kasten(B,kx-.8,kx+.8,7.14,7.55,kz-.8,kz+.8,'stahl',GRAUST,fase=.03);M.dreh(B.p(kx-.45,7.75,kz),[(0,0),(.28,0),(.28,.9),(0,.9)],14,'eisen',(.35,.33,.33),achse=B.u);[M.rohr([B.p(kx+s*.10,7.6,kz),B.p(kx+s*.10,4.3,kz)],.016,'eisen',(.25,.25,.26),n=4) for s in (-1,1)];M.kasten(B,kx-.24,kx+.24,3.85,4.35,kz-.10,kz+.10,'stahl',GELB,fase=.04);M.rohr([B.p(kx,3.85,kz),B.p(kx,3.6,kz),B.p(kx+.14,3.45,kz),B.p(kx+.14,3.3,kz),B.p(kx,3.2,kz),B.p(kx-.12,3.3,kz)],.04,'eisen',(.4,.38,.38),n=7)
    pf=B.p(kx,1.05,kz);M.dreh(pf,[(0,0),(.80,0),(.86,.06),(1.02,1.75),(1.10,1.80),(1.10,1.92),(.96,1.92),(.92,1.70),(.78,.16),(0,.14)],26,'rost',(.55,.42,.38),umf=6.);[M.dreh(pf+UP*1.15+B.u*s*.96,[(0,0),(.12,0),(.12,.26),(.18,.27),(.18,.33),(0,.33)],12,'eisen',(.4,.36,.35),achse=B.u*s) for s in (-1,1)];M.rohr([pf+UP*1.15-B.u*1.18,pf+UP*2.6-B.u*1.18,pf+UP*2.86,pf+UP*2.6+B.u*1.18,pf+UP*1.15+B.u*1.18],.07,'eisen',(.36,.33,.33),n=8);[M.kasten(F(pf-UP*1.07,B.u,UP),x-.12,x+.12,0,1.07,-.8,.8,'eisen',(.34,.31,.30),fase=.02) for x in (-.55,.55)]   # Giesspfanne auf einem Bock
    # Boden, Abstichrinne und Masselbett
    M.quad(B.p(.15,.03,-.05),B.p(b-.15,.03,-.05),B.p(b-.15,.03,-t+.15),B.p(.15,.03,-t+.15),'halde',(.62,.56,.56),teil=1.);ab=np.asarray(abst,float);y0=B.o[1];sa=(.56,.44,.34);m0=b/2;W=lambda x:-(x-B.o[0]);rn=[(ab[0]-.15,ab[1]-y0-.10),(81.6,1.15),(80.2,.62),(77.,.34),(73.,.30),(69.,.26),(65.8,.22)];L_=[]
    for (x0,v0),(x1,v1) in zip(rn,rn[1:]):
        for s in (-1,1):M.balken(B.p(m0+s*.42,v0-.02,W(x0)),B.p(m0+s*.42,v1-.02,W(x1)),.34,.46,layer='halde',tint=sa,fase=.05)
        M.quad(B.p(m0-.27,v0-.14,W(x0)),B.p(m0-.27,v1-.14,W(x1)),B.p(m0+.27,v1-.14,W(x1)),B.p(m0+.27,v0-.14,W(x0)),'halde',(.35,.30,.30),teil=1.);x0>79 and M.kasten(F(B.p(m0,0,W(x0)),B.u,UP),-.6,.6,0,v0-.2,-.2,.2,'ziegel',(.6,.5,.48))
    for i,x in enumerate((77.4,74.2,71.0,67.8)):                                     # Seitenrinnen mit Masselformen
        for s in (-1,1):
            u=lambda q:m0+s*q;[M.balken(B.p(u(.62),.14,W(x)+e*.20),B.p(u(7.6 if (s<0 and x>70) or s>0 else 4.6),.14,W(x)+e*.20),.14,.26,layer='halde',tint=sa,fase=.03) for e in (-1,1)]
            for k in range(9):q=1.35+k*.68;(q<(7.4 if (s<0 and x>70) or s>0 else 4.4)) and [M.kasten(B,u(q)-.10,u(q)+.10,.03,.24,min(W(x)+e*.30,W(x)+e*1.32),max(W(x)+e*.30,W(x)+e*1.32),'halde',sa,fase=.03,ohne='v') for e in (-1,1)]
    return dict(rinne=[[round(float(q),3) for q in B.p(m0,v+.03,W(x))] for x,v in rn],mitte=m0,formen=[[round(float(q),3) for q in B.p(m0,.10,W(x))] for x in (77.4,74.2,71.0,67.8)],lampen=[B.p(u,5.9,w) for u in (3.,b-3.) for w in (-3.,-9.,-15.)],pfanne=[round(float(q),3) for q in pf+UP*1.6])
def leitungen(M,o,sack,hitzer,kamin,y):                                                # Gichtgas: Ofen -> Staubsack -> Winderhitzer; Heisswind: Winderhitzer -> Ofen; Rauch -> Kamin
    top=np.asarray(o['oben'],float);s=np.asarray(sack,float);M.rohr([top-UP*.4,top+v3(2.2,.2,-1.6),top+v3(4.6,-2.2,-3.4),s+v3(0,3.2,0)*1.,s-UP*.2],.92,'rost',STAUB,n=16);flansch(M,s+UP*.4,UP,.92);[flansch(M,(top+v3(4.6,-2.2,-3.4))*(1-t)+(s+UP*3.2)*t,s+UP*3.2-top-v3(4.6,-2.2,-3.4),.92) for t in (.2,.45,.7,.92)]
    xs=np.mean([h[0] for h in hitzer]);zs=[h[2] for h in hitzer];a=v3(s[0]+2.4,y+11.6,s[2]);x1=xs+4.6;dickrohr(M,[a,v3(x1-.8,y+11.6,s[2]),v3(x1,y+11.4,s[2]+.8),v3(x1,y+11.4,zs[-1]+2.6)],.62,np.array(STAUB)*.92);[M.rohr([v3(x1,y+11.4,z),v3(xs+2.9,y+11.4,z)],.34,'rost',STAUB,n=12) for z in zs];[profil(M,(x1,y-.4,z),(x1,y+10.8,z),.24,.28,hoch=(1,0,0),ton=GRAUST) for z in (zs[0]-7,(zs[0]+zs[1])/2,(zs[1]+zs[2])/2,zs[2]+2.)]
    x0=xs-4.4;dickrohr(M,[v3(x0,y+8.3,zs[-1]+1.6),v3(x0,y+8.3,zs[0]-2.4),v3(x0-.6,y+8.25,zs[0]-3.6),v3(o['mitte'][0]+4.2,y+8.1,o['mitte'][2]+4.2)],.74);[(dickrohr(M,[v3(xs-2.9,y+8.3,z),v3(x0,y+8.3,z)],.50),ventilrad(M,F(v3(x0+.75,y+8.3,z+.55),(1,0,0),UP),0,0,.0,.32)) for z in zs];[profil(M,(x0,y-.4,z),(x0,y+7.5,z),.24,.28,hoch=(1,0,0),ton=GRAUST) for z in (zs[0]-1.8,(zs[0]+zs[1])/2,(zs[1]+zs[2])/2,zs[2]+2.)]
    k=np.asarray(kamin,float);dickrohr(M,[v3(xs+2.8,y+1.6,z_:=zs[1]),v3(k[0]-1.6,y+1.6,z_)],.70,(.50,.42,.40),'bruch',14)
def erzbunker(M,B,b=14.,t=9.,yh=10.5):                                                 # Bunkerhaus: der Zug faehrt unter das Vordach und kippt in die Taschen vor der Mauer
    M.off=(.3,.3);tr,gi=6.4,2.8;S,N_,R=seiten(B,b,t);st=ROTST;eisenfach(M,B,b,0,tr,7,3,fen=[(0,1,1),(1,1,1),(5,1,1),(6,1,1),(1,2,2),(2,2,2),(4,2,2),(5,2,2)],aus=[(3,0,1)],giebel=None,st=st,schraeg=[(0,0,1),(6,0,-1)]);u0,u1=b*3/7,b*4/7;M.flaeche(B,Box(u0,-.3,u1,tr*2/3),'planken',(.40,.48,.44),raster=1.2,w=-.12);[M.balken(B.p(u0+.1,v,-.09),B.p(u1-.1,v,-.09),.14,.05,hoch=B.w,layer='stahl',tint=st,fase=0) for v in (.4,2.1,3.9)]
    for f in (N_,S):eisenfach(M,f,t,0,tr,4,3,fen=[(1,1,2),(2,1,2)],giebel=gi,st=st,schraeg=[(0,0,1),(3,0,-1)])
    eisenfach(M,R,b,0,tr,7,3,fen=[],st=st);satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'blech',(.55,.50,.47),ue=.4,og=(.4,.4),holz=np.array(ROTST)*1.2,sparren=(0,0),dick=.06,raster=2.);schild(M,B.ab(0,0,.08),'ERZBUNKER',b/2,5.5,5.2,.70,(.055,.13,.105),GOLDTON)
    for u in (.4,b/3,b*2/3,b-.4):profil(M,B.p(u,-2.2,6.9),B.p(u,5.0,6.9),.26,.30,hoch=tuple(B.w),ton=GRAUST);profil(M,B.p(u,6.0,0),B.p(u,5.0,7.6),.18,.28,ton=GRAUST);stab(M,B.p(u,3.4,6.9),B.p(u,5.25,5.2),.12,.12,GRAUST)
    profil(M,B.p(-.4,4.9,6.9),B.p(b+.4,4.9,6.9),.22,.30,ton=GRAUST);f=F(B.p(b+.5,5.0,7.7),-B.u,ein(B.w*-7.7+UP*1.12)) if 0 else None;e=B.p(-.5,5.02,7.8);vv=ein(-B.w*7.8+UP*1.12);L=math.hypot(7.8,1.12);g=hs.flaechig(M,e,B.u,vv,[(0,0),(b+1.,0),(b+1.,L),(0,L)],'blech',(.55,.50,.47),raster=2.,w=.10);M.flaeche(g,Polygon([(0,0),(g.sg*(b+1.),0),(g.sg*(b+1.),L),(0,L)]).buffer(0),'blech',(.40,.37,.35),raster=2.,w=-.06,rueck=True)
    # Erztaschen in der Mauer: Trichter mit Schurren
    y0=B.o[1];zM=8.2;K=B.ab(0,0,zM);dy=yh-y0;M.kasten(K,-7.,b+6.,dy-.6,.10,-.8,0,'bruch',(.80,.77,.76),ohne='vw',teil=1.6) if 0 else None
    for i in range(4):
        u=1.75+i*3.5;q=B.ab(u,0,0);un=[q.p(a,-1.5,w) for a,w in ((-.45,7.2),(.45,7.2),(.45,8.2),(-.45,8.2))];ob=[q.p(a,.35,w) for a,w in ((-1.5,5.6),(1.5,5.6),(1.5,8.5),(-1.5,8.5))]
        for k in range(4):j=(k+1)%4;z=[un[k],un[j],ob[j],ob[k]];M.quad(*z,'eisen',(.46,.40,.38),teil=1.);M.quad(z[1],z[0],z[3],z[2],'eisen',(.36,.31,.30),teil=1.);M.balken(ob[k],ob[j],.16,.16,layer='stahl',tint=GRAUST,fase=0)
        haufen(M,*q.p(0,-.75,7.1),1.25,.85,'halde',((.80,.62,.58),(.85,.60,.55),(.34,.33,.34),(1.55,1.62,1.62))[i],i+3,flach=1.);M.kasten(q,-.5,.5,-1.62,-1.42,7.1,8.35,'eisen',(.35,.32,.31),fase=.02);[stab(M,q.p(a,-2.2,w),q.p(a,.3,w),.16,.16,GRAUST) for a in (-1.5,1.5) for w in (5.7,8.45)]
    return [B.p(u,4.3,6.6) for u in (2.,b-2.)]
# ---------- Bruecken ----------
def fachwerkbruecke(M,a,b,y,br,wl,ton=(.60,.070,.045)):                                  # obere Bruecke: Gittertraeger, frisch rot gestrichen; Norden Gleis, Sueden Fussweg
    A,C=v3(a[0],y,a[1]),v3(b[0],y,b[1]);d=ein(C-A);A=A-d*.9;C=C+d*.9;L=np.linalg.norm(C-A);f=F(A,d,UP);W=br/2
    for s in (-1,1):
        q=f.ab(0,0,s*W);H=1.95;n=8;[profil(M,q.p(0,v,0),q.p(L,v,0),.34,h_,ton=ton) for v,h_ in ((-.55,.30),(H,.26))]
        for i in range(n+1):x=L*i/n;profil(M,q.p(x,-.5,0),q.p(x,H,0),.20,.20,hoch=tuple(f.w),ton=ton);i<n and kreuz(M,q.p(x,-.4,.02),q.p(x+L/n,-.4,.02),q.p(x+L/n,H-.1,.02),q.p(x,H-.1,.02),.13,ton,tuple(f.w))
        for i in range(n+1):[M.dreh(q.p(L*i/n+e*.0,v,s*.11),[(0,0),(.05,0),(.035,.035),(0,.04)],6,'stahl',np.array(ton)*.9,achse=f.w*s) for v in (-.5,-.3,1.7,1.88) for e in (0,)]
        [M.rohr([q.p(0,v,-s*.16),q.p(L,v,-s*.16)],.028,'stahl',(.30,.31,.32),n=5) for v in (1.08,.55)]
    for i in range(9):profil(M,f.p(L*i/8,-.62,-W),f.p(L*i/8,-.62,W),.20,.34,ton=ton)
    M.kasten(f,0,L,-.42,-.02,-.15,W-.12,'planken_grau',(1.0,.92,.84),fase=0,quer=True,teil=1.4);M.kasten(f,0,L,-.44,-.10,-W+.12,-.15,'planken_grau',(.72,.66,.60),quer=True,teil=1.4);[M.rohr([f.p(0,v,-.10),f.p(L,v,-.10)],.024,'stahl',(.30,.31,.32),n=5) for v in (1.05,.55)];[M.rohr([f.p(L*i/7,-.02,-.10),f.p(L*i/7,1.05,-.10)],.022,'stahl',(.30,.31,.32),n=5) for i in range(8)]
    aus=[]
    for x,sg in ((0,-1),(L,1)):                            # Widerlager
        q=F(f.p(x,0,0),f.w*-sg,UP);M.kasten(q,-W-.5,W+.5,wl-y-1.8,-.70,-2.2,.55,'bruch',(.90,.88,.88),fase=.05,ohne='vw',teil=1.4);M.kasten(q,-W-.6,W+.6,-.72,-.44,-2.2,.65,'quader',STEIN*.86,fase=.03,ohne='w',teil=1.6)
        for s in (-1,1):M.kasten(q,s*(W+.32)-.36,s*(W+.32)+.34,-.5,2.15,-.42,.36,'bruch',(.96,.94,.94),fase=.03,ohne='v',teil=1.);M.kasten(q,s*(W+.32)-.44,s*(W+.32)+.44,2.15,2.33,-.52,.46,'quader',STEIN,fase=.04);aus.append(q.p(s*(W+.32),2.33,-.03))
    return aus
def rostbruecke(M,a,b,y,br,wl):                                                        # untere Bruecke: eiserner Bogen, stark verrostet
    A,C=v3(a[0],y,a[1]),v3(b[0],y,b[1]);d=ein(C-A);A=A-d*.7;C=C+d*.7;L=np.linalg.norm(C-A);f=F(A,d,UP);W=br/2;RO=np.array((.62,.43,.33));RD=np.array((.42,.285,.215));bo=lambda x,h0,h1:h0+(h1-h0)*(1-(2*x/L-1)**2);n=14
    for s in (-1,-.33,.33,1):
        q=f.ab(0,0,s*(W-.12));P=[q.p(L*i/n,bo(L*i/n,-2.35,-.62),0) for i in range(n+1)];[M.balken(u,v,.30 if abs(s)==1 else .22,.34,hoch=ein(np.cross(f.w,v-u))*(1 if np.cross(f.w,v-u)[1]>0 else -1),layer='rost',tint=RO if abs(s)==1 else RD,fase=0) for u,v in zip(P,P[1:])]
        if abs(s)==1:
            [profil(M,q.p(L*i/n,bo(L*i/n,-2.35,-.62)+.1,0),q.p(L*i/n,-.34,0),.14,.14,hoch=tuple(f.w),ton=RD,layer='rost') for i in range(1,n) if bo(L*i/n,-2.35,-.62)<-.75];profil(M,q.p(0,-.24,0),q.p(L,-.24,0),.32,.40,ton=RO,layer='rost')
            g=q.ab(0,0,.02*s);[M.balken(g.p(0,v,0),g.p(L,v,0),.12,h_,layer='rost',tint=RO,fase=0) for v,h_ in ((.16,.10),(1.10,.12))];m=round(L/.62)     # Gelaender aus Ringen und Staeben
            for i in range(m):
                x0,x1=L*i/m,L*(i+1)/m;M.balken(g.p(x0,.1,0),g.p(x0,1.1,0),.07,.07,hoch=f.w,layer='rost',tint=RD,fase=0);c=g.p((x0+x1)/2,.63,0);r_=.265;M.rohr([c+f.u*math.cos(t)*r_+UP*math.sin(t)*r_ for t in np.linspace(0,2*math.pi,13)],.020,'rost',RO,n=4);[M.rohr([c+UP*e*r_,c+UP*e*.44],.016,'rost',RD,n=4) for e in (-1,1)]
    [profil(M,f.p(L*i/n,-.40,-W+.1),f.p(L*i/n,-.40,W-.1),.16,.26,ton=RD,layer='rost') for i in range(0,n+1,2)];[stab(M,f.p(L*i/n,bo(L*i/n,-2.35,-.62),-W+.2),f.p(L*(i+2)/n,bo(L*(i+2)/n,-2.35,-.62),W-.2),.10,.08,RD,layer='rost') for i in range(0,n-1,2)]
    M.kasten(f,-.3,L+.3,-.12,.02,-W+.14,W-.14,'pflaster',(1,1,1),teil=1.2);aus=[]
    for x,sg in ((0,-1),(L,1)):
        q=F(f.p(x,0,0),f.w*-sg,UP);M.kasten(q,-W-.5,W+.5,wl-y-1.8,-.30,-2.4,.40,'bruch',(.92,.90,.88),fase=.05,ohne='vw',teil=1.4)
        for s in (-1,1):M.kasten(q,s*(W+.05)-.38,s*(W+.05)+.38,-.4,1.35,-.46,.34,'bruch',(.96,.94,.92),fase=.03,ohne='v',teil=1.);M.kasten(q,s*(W+.05)-.48,s*(W+.05)+.48,1.35,1.53,-.56,.44,'quader',STEIN,fase=.04);aus.append(q.p(s*(W+.05),1.53,-.06))
    return aus
# ---------- Erzbahn ----------
SPUR=.38                                                                             # halbe Spurweite
def erzgleis(M,P,schwellen=True,von=0.,bis=1e9,schotter=True):                          # Gleis entlang von (x,z,y); von/bis = Ausschnitt in Metern; Oberkante Schiene 14 cm ueber der Linie
    P=[v3(a,c,b) for a,b,c in P];x=0
    for a,b in zip(P,P[1:]):
        L=np.linalg.norm(b-a);s0,s1=max(0,von-x),min(L,bis-x);x+=L
        if s1<=s0:continue
        d=(b-a)/L;q=ein(np.cross(d,UP));u,v=a+d*(s0-.003),a+d*(s1+.003)
        for s in (-1,1):M.balken(u+q*s*SPUR+UP*.115,v+q*s*SPUR+UP*.115,.055,.05,layer='eisen',tint=(.95,.92,.90),fase=0);M.balken(u+q*s*SPUR+UP*.065,v+q*s*SPUR+UP*.065,.022,.06,layer='eisen',tint=(.5,.42,.38),fase=0,ohne='vV');M.balken(u+q*s*SPUR+UP*.030,v+q*s*SPUR+UP*.030,.11,.02,layer='eisen',tint=(.5,.42,.38),fase=0,ohne='vV')
        if schwellen:
            n=max(1,round((s1-s0)/.68))
            for i in range(n):c=a+d*(s0+(s1-s0)*(i+.5)/n)-UP*.035;M.balken(c-q*.70,c+q*.70,.18,.11,tint=np.array((.80,.70,.62))*M.rng.uniform(.8,1.15),fase=0,ohne='v')
def lok(M):                                                                          # kleine Dampflok, faehrt nach +x, Ursprung Mitte auf Schienenoberkante; Schornstein bei (1.05,2.3,0)
    g=np.array((.045,.20,.12));ro=(.60,.05,.03);f=F((0,0,0),(1,0,0),UP);K=lambda *a,**k:M.kasten(f,*a,**k);K(-1.55,1.62,.42,.62,-.50,.50,'stahl_neu',ro,fase=.02);K(-1.70,-1.55,.30,.66,-.62,.62,'stahl_neu',ro,fase=.02);K(1.62,1.77,.30,.66,-.62,.62,'stahl_neu',ro,fase=.02)
    [M.dreh(f.p(s*1.72+.05*s,.46,w),[(0,0),(.05,0),(.05,.09),(.11,.10),(.11,.13),(0,.14)],12,'eisen',(.4,.38,.38),achse=f.u*s) for s in (-1,1) for w in (-.38,.38)]
    for u in (-.72,.10,.92):
        for s in (-1,1):M.dreh(f.p(u,.33,s*.33),[(0,0),(.36,0),(.36,.03),(.33,.03),(.33,.10),(.28,.10),(.28,.06),(0,.06)],20,'stahl_neu',ro,achse=f.w*s);M.dreh(f.p(u,.33,s*.32),[(.33,.0),(.365,.0),(.365,.035),(.335,.035),(.335,.11),(.33,.11)],20,'eisen',(.75,.72,.70),achse=f.w*s,glatt=False)
    for s in (-1,1):M.balken(f.p(-.72,.24,s*.47),f.p(.92,.24,s*.47),.05,.08,hoch=UP,layer='eisen',tint=(.8,.78,.76),fase=0);M.balken(f.p(.92,.24,s*.50),f.p(1.35,.42,s*.50),.04,.06,layer='eisen',tint=(.8,.78,.76),fase=0);K(1.18,1.60,.34,.62,s*.52-.13,s*.52+.13,'stahl_neu',(.06,.06,.065),fase=.03)
    b=f.p(-.62,1.22,0);M.dreh(b,[(0,0),(.44,0),(.44,1.62),(.46,1.64),(.46,1.98),(.40,2.02),(0,2.03)],24,'stahl_neu',g,achse=f.u,umf=2.8);[M.dreh(b+f.u*x,[(.44,0),(.455,0),(.455,.05),(.44,.05)],24,'kupfer',MESS,achse=f.u,extra=BLANK) for x in (.30,.95,1.55)];M.dreh(b+f.u*2.03,[(0,0),(.34,0),(.32,.03),(.08,.05),(0,.06)],20,'stahl_neu',(.07,.07,.075),achse=f.u);M.kasten(f,-.55,1.35,.62,.86,-.26,.26,'stahl_neu',(.07,.07,.075))
    M.dreh(f.p(1.05,1.60,0),[(.16,0),(.13,.08),(.13,.48),(.20,.62),(.21,.70),(.15,.70),(.10,.5)],18,'stahl_neu',(.06,.06,.065));M.dreh(f.p(1.05,2.18,0),[(.202,0),(.222,.02),(.222,.10),(.20,.12)],18,'kupfer',(1.05,.46,.24),extra=BLANK);M.dreh(f.p(.42,1.60,0),[(.20,0),(.17,.05),(.17,.18),(.12,.27),(0,.30)],18,'kupfer',MESS,extra=BLANK);M.dreh(f.p(-.02,1.62,0),[(.13,0),(.13,.16),(.08,.22),(0,.23)],14,'stahl_neu',g)
    for s in (-1,1):K(-.30,.95,.72,1.12,s*.55-.13,s*.55+.13,'stahl_neu',g,fase=.03);M.flaeche(F(f.p(.32 if s>0 else .32,.92,s*.683),f.u*s,UP),Box(-.55,-.13,.55,.13).difference(Box(-.53,-.11,.53,.11)),'kupfer',GOLDTON,raster=9,extra=BLANK);schrift(M,F(f.p(.32,.92,s*.683),f.u*s,UP),'EISENHILDE',0,0,.13,'kupfer',GOLDTON,w=0,d=.012,extra=BLANK,weit=.08)
    # Fuehrerhaus
    K(-1.55,-.62,.62,.70,-.62,.62,'planken',(.7,.6,.5));dg=g*.95
    for s in (-1,1):q=F(f.p(-1.10,0,s*.60),f.u*s,UP);p=Box(-.45,.66,.45,2.12);w_=Box(-.26,1.32,.26,1.86).buffer(.03);M.flaeche(q,p.difference(w_),'stahl_neu',dg,raster=2,w=.02);M.flaeche(q,p.difference(w_),'stahl_neu',dg*.7,raster=2,w=-.02,rueck=True);M.leibung(q,w_,.02,-.02,'kupfer',MESS)
    for u,s in ((-.64,1),(-1.55,-1)):q=F(f.p(u,0,0),-f.w*s if 0 else f.w*-s,UP);p=Box(-.60,.66 if s>0 else 1.05-.39,.60,2.12);w_=unary_union([kreis(x,1.72,.15,18) for x in (-.36,.36)]) if s>0 else Box(-.40,1.30,.40,1.90);M.flaeche(q,p.difference(w_),'stahl_neu',dg,raster=2,w=.02);M.flaeche(q,p.difference(w_),'stahl_neu',dg*.7,raster=2,w=-.02,rueck=True);[M.leibung(q,z,.02,-.02,'kupfer',MESS) for z in (w_.geoms if hasattr(w_,'geoms') else [w_])]
    B=[v3(x,2.10+.16*math.cos(t*1.25),.74*math.sin(t*1.25)/math.sin(1.25)) for x in (-1.74,-.44) for t in np.linspace(-1,1,9)];B=[B[:9],B[9:]];au.haut(M,B,'stahl_neu',(.08,.08,.085),mitte=v3(-1.1,1.5,0));au.haut(M,[[p-UP*.03 for p in r] for r in B],'stahl_neu',(.35,.33,.30),mitte=v3(-1.1,4,0))
    for s in (-1,1):c=f.p(s*1.72+(-.02 if s>0 else .02),1.02 if s>0 else .98,0);M.dreh(c,[(.0,0),(.12,0),(.14,.04),(.14,.16),(.10,.17)],14,'kupfer',MESS,achse=f.u*s,extra=BLANK);M.dreh(c+f.u*s*.155,[(.11,0),(0,.02)],14,'putz',(1.6,1.35,.9),achse=f.u*s,extra=LEUCHT);M.balken(f.p(s*1.68,.62,0),f.p(s*1.68,.92,0),.05,.05,layer='eisen',tint=EIS)
    haufen(M,-1.35,.98,0,.30,.26,'halde',(.30,.29,.30),7,flach=1.);K(-1.53,-1.15,.70,1.05,-.50,.50,'stahl_neu',dg,fase=.01)
def erzwagen(M,voll=True):                                                           # Kippwagen, Ursprung Mitte auf Schienenoberkante, laengs x
    f=F((0,0,0),(1,0,0),UP);c=np.array((.33,.12,.075));[M.kasten(f,-.98,.98,.40,.52,s*.36-.05,s*.36+.05,'eisen',(.36,.33,.32)) for s in (-1,1)];[M.kasten(f,s*.98-.05,s*.98+.05,.34,.56,-.50,.50,'eisen',(.36,.33,.32),fase=.01) for s in (-1,1)];[M.dreh(f.p(s*1.03,.46,0),[(0,0),(.05,0),(.05,.08),(.12,.09),(.12,.12),(0,.13)],12,'eisen',(.4,.38,.38),achse=f.u*s) for s in (-1,1)]
    for u in (-.55,.55):[M.dreh(f.p(u,.24,s*.33),[(0,0),(.26,0),(.26,.03),(.235,.035),(.235,.09),(.19,.09),(.17,.05),(0,.06)],16,'eisen',(.52,.48,.46),achse=f.w*s) for s in (-1,1)];M.rohr([f.p(u,.24,-.34),f.p(u,.24,.34)],.04,'eisen',EIS,n=6)
    pr=[(-.70,1.30),(-.62,.92),(-.28,.60),(.28,.60),(.62,.92),(.70,1.30)]
    for (a,b),(d,e) in zip(pr,pr[1:]):M.quad(f.p(.92,b,a),f.p(-.92,b,a),f.p(-.92,e,d),f.p(.92,e,d),'stahl',c,teil=.9) if 0 else M.quad(f.p(-.92,b,a),f.p(.92,b,a),f.p(.92,e,d),f.p(-.92,e,d),'stahl',c*.55,teil=.9);M.quad(f.p(.92,b,a),f.p(-.92,b,a),f.p(-.92,e,d),f.p(.92,e,d),'stahl',c,teil=.9)
    for s in (-1,1):q=F(f.p(s*.92,0,0),f.w*-s,UP);p=Polygon([(z*-s,y) for z,y in pr]);p=p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]);M.flaeche(q,p,'stahl',c,raster=1.5,w=.012);M.flaeche(q,p,'stahl',c*.55,raster=1.5,w=-.012,rueck=True);[M.balken(f.p(s*.95,.52,z),f.p(s*.95,1.22,z*1.9),.06,.05,hoch=f.u,layer='eisen',tint=EIS,fase=0) for z in (-.30,.30)]
    [M.rohr([f.p(-.95,1.30,s*.70),f.p(.95,1.30,s*.70)],.028,'eisen',EIS,n=5) for s in (-1,1)]
    if voll:
        r=np.random.default_rng(int(voll)+4);X=np.linspace(-.90,.90,9);Z=np.linspace(-.66,.66,7);H=np.array([[1.16+.26*(1-(z/.66)**2)*(1-(x/.9)**4)+r.uniform(-.05,.05) for z in Z] for x in X]);H[:,[0,-1]]=1.18;H[[0,-1]]=1.18;au.haut(M,[[f.p(x,H[i,j],z) for j,z in enumerate(Z)] for i,x in enumerate(X)],'halde',(.82,.60,.56),mitte=f.p(0,.6,0))
        for _ in range(16):x,z=r.uniform(-.75,.75),r.uniform(-.5,.5);s=r.uniform(.07,.15);a=r.uniform(0,3);M.kasten(F(f.p(x,1.22+.22*(1-(z/.66)**2)*(1-(x/.9)**4),z),(math.cos(a),.25,math.sin(a)),(.1,1,.2)),-s,s,-s*.6,s*.6,-s*.8,s*.8,'fels',np.array((.95,.72,.66))*r.uniform(.8,1.3),fase=.02)
def stossluecke(M,x,y,z,s):                                                           # Gleisende mit Bremsbock (s = Richtung der Luecke)
    f=F((x,y,z),(s,0,0),UP);[M.balken(f.p(-.55,.10,e*SPUR),f.p(.25,.85,e*SPUR),.10,.10,layer='stahl',tint=(.75,.09,.05),fase=0) for e in (-1,1)];M.kasten(f,.18,.34,.70,.98,-.72,.72,'balken',(1.35,1.2,1.05),fase=.02);[M.kasten(f,.342,.350,.72,.96,-.66+i*.44,-.44+i*.44,'putz',(1.0,.10,.05),ohne='w') for i in range(3)]
# ---------- Hammerwerk ----------
def hammerwerk(M,B,b=12.,t=10.,wasser=7.3):                                            # Schmiede mit Schwanzhammer, vorn ein breites offenes Tor. Liefert Ort des Hammerlagers, der Esse, Lampen
    M.off=(.9,1.3);S,N_,R=seiten(B,b,t);tr,gi=4.6,4.4;ho=BRAUN*1.1;wd=.42;a0,a1=3.1,8.9;tb=bogen(6.,-.6,5.8,4.55,1.1,12);oe=[dict(u=1.55,v=1.2,b=1.2,h=1.7,s=.25),dict(u=10.45,v=1.2,b=1.2,h=1.7,s=.25)]
    lo=[bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8) for o in oe];M.flaeche(B,Box(0,-.6,b,tr).difference(unary_union(lo+[tb])),'bruch',(1.02,.98,.94),raster=1.1);M.leibung(B,tb,0,-wd,'bruch',(.9,.87,.84),teil=1.1);bogenring(M,B,6.,-.0,5.8,3.95,1.1,'quader',STEIN,breite=.42,vor=.05);[(M.leibung(B,p,0,-.3,'bruch',(.9,.87,.84)),gewaende(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],ton=STEIN),fenster(M,B,o['u'],o['v'],o['b'],o['h'],o['s'],spr=(3,4),farbe=(.2,.22,.22))) for o,p in zip(oe,lo)]
    for f,w in ((N_,t),(S,t),(R,b)):mauer_wand(M,f,w,-3.4 if f is R else -1.6,tr,[dict(u=w*x,v=1.2,b=1.2,h=1.7,s=.25) for x in ((.25,.75) if f is not R else (.18,.82))],'bruch',(1.02,.98,.94),raster=1.4);[fenster(M,f,w*x,1.2,1.2,1.7,.25,spr=(3,4),farbe=(.2,.22,.22)) for x in ((.25,.75) if f is not R else (.18,.82))]
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):ecken(M,f,w,.1,tr-.05,fein=f is B)
    for f in (B,R):giebelwand(M,f,b,tr,gi,.25,'bretter',PUTZE['creme'],ho,1)
    fl=satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'schindel',(1.0,.96,.92),og=(.55,.45),walm=(.25,.25),holz=ho);schornstein(M,fl[1].p(fl[1].sg*6.6,4.4,-.1),3.0,b=1.0,t=1.0,tint=BACK);schild(M,B.ab(0,0,.02),'HAMMERWERK',6.,4.28+.02,4.4,.50,(.26,.10,.05),GOLDTON)
    # innen: Boden, Waende, Balkendecke
    M.quad(B.p(wd,.02,0),B.p(b-wd,.02,0),B.p(b-wd,.02,-t+wd),B.p(wd,.02,-t+wd),'platten',(.92,.86,.82),teil=1.2);iw=(.60,.55,.52);M.flaeche(B,Box(wd,0,b-wd,tr),'bruch',iw,raster=1.2,w=-t+wd);[M.flaeche(f,Box(0,0,t-2*wd,tr),'bruch',iw,raster=1.2) for f in (F(B.p(wd,0,-wd),-B.w,UP),F(B.p(b-wd,0,-t+wd),B.w,UP))];M.flaeche(B,Box(wd,0,b-wd,tr).difference(unary_union([tb]+[bogen(o['u'],o['v'],o['b'],o['h'],o['s'],8) for o in oe])),'bruch',iw,raster=1.2,w=-wd,rueck=True);M.quad(B.p(wd,tr-.02,-t+wd),B.p(b-wd,tr-.02,-t+wd),B.p(b-wd,tr-.02,-wd),B.p(wd,tr-.02,-wd),'planken',(.46,.38,.33),teil=1.4);[M.balken(B.p(wd,tr-.18,-w),B.p(b-wd,tr-.18,-w),.26,.30,tint=ho*1.2) for w in (1.6,3.8,6.,8.2)]
    # Hammergeruest: Lager bei (5.4,1.5,-5), Hammerstiel laengs w, Kopf vorn ueber dem Amboss; der bewegte Teil heisst hammer
    H=B.ab(5.6,0,-5.6);[M.kasten(H,s*.62-.16,s*.62+.16,0,2.5,-.20,.20,'balken',(.95,.82,.72),fase=.02) for s in (-1,1)];M.kasten(H,-.95,.95,2.5,2.80,-.18,.18,'balken',(.95,.82,.72),fase=.02);[M.balken(H.p(s*.62,.1,-1.3),H.p(s*.62,2.1,-.1),.20,.22,tint=(.9,.78,.68)) for s in (-1,1)];M.kasten(H,-.42,.42,0,.62,1.95,2.75,'eisen',(.34,.32,.32),fase=.05);M.kasten(H,-.60,.60,0,.30,1.80,2.90,'quader',STEIN*.7,fase=.04);M.kasten(H,-.26,.26,.62,.76,2.08,2.62,'eisen',(.55,.52,.50),fase=.02)
    M.kasten(H,-.07,.07,.765,.82,2.05,2.95,'putz',(.98,.46,.15),fase=.01,extra=GLUT)                                                                      # gluehendes Werkstueck
    M.dreh(H.p(1.35,1.15,-2.4),[(0,0),(.24,0),(.24,3.4),(0,3.4)],14,'balken',(.85,.72,.62),achse=B.w*-1) if 0 else M.rohr([H.p(-.2,1.3,-2.2),B.p(5.6-.2+0,1.3,-t-.4)],.17,'balken',(.85,.72,.62),n=12)
    # Esse mit Haube, Loeschtrog, Werkbank, Zangen
    E=B.ab(9.5,0,-t+wd+.9);M.kasten(E,-1.3,1.3,0,.82,-.9,.75,'ziegel',(.78,.68,.66),fase=.03,ohne='w',teil=.9);M.kasten(E,-1.4,1.4,.82,.95,-.9,.85,'quader',STEIN*.75,fase=.03,ohne='w');haufen(M,*E.p(0,.94,0),.52,.20,'halde',(.30,.28,.28),9);[ball(M,E.p(x,1.06+.03*(i%2),z),.075,(.95,.40+.06*(i%3),.13),6,GLUT) for i,(x,z) in enumerate(((0,0),(.12,.08),(-.13,.05),(.05,-.12),(-.05,.14),(.2,-.04),(-.2,-.06)))]
    un=[E.p(a,1.95,w) for a,w in ((-1.25,-.9),(1.25,-.9),(1.25,.7),(-1.25,.7))];ob=[E.p(a,3.6,w) for a,w in ((-.45,-.9),(.45,-.9),(.45,-.25),(-.45,-.25))]
    for k in (1,2,3):j=(k+1)%4;q=[un[j],un[k],ob[k],ob[j]];M.quad(*q,'eisen',(.36,.33,.32),teil=1.);M.quad(q[1],q[0],q[3],q[2],'eisen',(.20,.18,.18),teil=1.);M.balken(un[k],un[j],.08,.08,layer='eisen',tint=(.30,.28,.28),fase=0) if k!=3 else None
    M.kasten(E,-.45,.45,3.6,tr,-.9,-.25,'eisen',(.36,.33,.32),ohne='vVw');T_=B.ab(1.35,0,-6.4);M.kasten(T_,-.7,.7,.78,.90,-1.5,1.5,'planken',(1.05,.86,.70),fase=.015);[M.balken(T_.p(a,0,c),T_.p(a,.8,c),.11,.11,tint=(.8,.66,.55)) for a in (-.6,.6) for c in (-1.35,1.35)];[M.kasten(T_,-.45+.2*(i%2),-.05+.2*(i%2),.90,.90+h_,-1.2+i*.5,-1.0+i*.5,'eisen',(.45,.42,.41),fase=.01) for i,h_ in enumerate((.08,.05,.10,.06,.05))]
    W_=F(B.p(wd,0,-wd),-B.w,UP);M.kasten(W_,3.6,7.4,1.72,1.84,0,.05,'planken',(1.0,.8,.65),ohne='w')
    for i in range(9):u=3.8+i*.42;M.rohr([W_.p(u,1.78,.05),W_.p(u,1.78,.11)],.012,'eisen',EIS,n=4);[M.rohr([W_.p(u,1.78,.09),W_.p(u+e*.03,1.40,.09),W_.p(u+e*.05,1.05,.09)],.011,'eisen',(.45,.42,.42),n=4) for e in (-1,1)];M.rohr([W_.p(u,1.80,.09),W_.p(u,1.98,.09)],.014,'eisen',(.45,.42,.42),n=4)
    ot.fass(M,*B.p(10.7,0.02,-2.2),20,1.,(.62,.42,.26));haufen(M,*B.p(2.0,.02,-9.0+.4),.8,.5,'halde',(.32,.31,.32),4)
    return dict(lager=H.p(0,1.42,0),esse=E.p(0,1.08,0),lampen=[B.p(3.2,3.7,-3.),B.p(9.2,3.7,-4.)],funke=H.p(0,.84,2.35))
def hammer_(M):                                                                      # Hammer: Lager im Ursprung, Stiel laengs +z (vorn) und -z (Schwanz)
    f=F((0,0,0),(1,0,0),UP);M.balken((0,0,-1.55),(0,0,2.25),.24,.28,tint=(1.0,.85,.72));[M.kasten(f,-.14,.14,-.16,.16,z-.05,z+.05,'eisen',(.35,.33,.33)) for z in (-1.5,-.9,.5,1.5)];M.dreh((-.55,0,0),[(0,0),(.09,0),(.09,1.1),(0,1.1)],12,'eisen',(.5,.47,.46),achse=(1,0,0));M.kasten(f,-.22,.22,-.62,.30,2.06,2.62,'eisen',(.36,.34,.34),fase=.04);M.kasten(f,-.18,.18,-.68,-.62,2.12,2.56,'eisen',(.62,.60,.58))
# ---------- Werkfeuerwehr ----------
def werkfeuerwehr(M,B,b=12.,t=10.):                                                     # zwei Tore, eines offen: darin steht das Loeschfahrzeug
    M.off=(1.1,.2);S,N_,R=seiten(B,b,t);tr,gi=5.0,3.4;ro=np.array((.50,.045,.028));wd=.32;W=PUTZE['creme'];tb=[bogen(u,-.6,3.7,4.35+.0,.7,12) for u in (2.75,7.25)];oe=[bogen(10.75,1.1,1.1,2.4,.3,8)]
    M.flaeche(B,Box(0,-.6,b,tr).difference(unary_union(tb+oe)),'ziegel',(1.02,.92,.88),raster=1.1);M.leibung(B,tb[0],0,-wd,'ziegel',(.9,.8,.78),teil=1.);[bogenring(M,B,u,.0,3.7,3.75,.7,'quader',STEIN,breite=.30,vor=.05) for u in (2.75,7.25)];M.leibung(B,oe[0],0,-.3,'ziegel',(.9,.8,.78));gewaende(M,B,10.75,1.1,1.1,2.4,.3,ton=STEIN);fenster(M,B,10.75,1.1,1.1,2.4,.3,spr=(2,4))
    M.leibung(B,tb[1],0,-wd,'ziegel',(.9,.8,.78),teil=1.);tor(M,B,7.25,.03,3.7,3.72,.7,ro);[M.kasten(F(B.p(2.75+s*1.85,0,.02),B.w,UP) if 0 else F(B.p(2.75+s*1.88,0,0),B.w,UP),.05,1.72,.08,3.5,-.03,.03,'stahl',ro,fase=.012) for s in (-1,1)];[M.kasten(F(B.p(2.75+s*1.88,0,0),B.w,UP),.25,1.52,1.9,3.2,-.036,.036,'putz',(.9,.5,.8),ohne='') if 0 else [M.balken(F(B.p(2.75+s*1.88,0,0),B.w,UP).p(.12,v,0),F(B.p(2.75+s*1.88,0,0),B.w,UP).p(1.65,v,0),.12,.09,hoch=B.u,layer='stahl',tint=ro*.8,fase=0) for v in (.4,1.7,3.1)] for s in (-1,1)]
    for f,w in ((N_,t),(S,t),(R,b)):mauer_wand(M,f,w,-.6,tr,[dict(u=w*x,v=1.3,b=1.2,h=2.2,s=.3) for x in (.2,.5,.8)],'ziegel',(1.02,.92,.88),raster=1.4);[fenster(M,f,w*x,1.3,1.2,2.2,.3,spr=(3,4)) for x in (.2,.5,.8)]
    for f,w in ((B,b),(N_,t),(S,t),(R,b)):ecken(M,f,w,.36,tr-.4,fein=f is B);M.kasten(f,-.10,w+.10,tr-.38,tr-.05-.006*(f is N_ or f is S),-.04,.14,'quader',STEIN,fase=.02,ohne='w',teil=2.)
    for f,g_ in ((N_,(-.05,t+.05)),(S,(-.05,t+.05)),(R,(-.05,b+.05))):M.kasten(f,*g_,-.7,.42,-.05,.09,'bruch',(.85,.84,.84),fase=.02,ohne='wv',teil=1.5)
    [M.kasten(B,a,c,-.7,.42,-.05,.09,'bruch',(.85,.84,.84),fase=.02,ohne='wv',teil=1.5) for a,c in ((-.05,.86),(4.64,5.36),(9.14,b+.05))]
    for f in (B,R):giebelwand(M,f,b,tr,gi,0,'stein',W,BRAUN,1)
    fl=satteldach(M,B.p(0,tr,0),-B.w,B.u,t,b,gi,'schiefer',SCHIEF,holz=BRAUN);schild(M,B.ab(0,0,.03),'WERKFEUERWEHR',6.,4.62-.24+.0,5.2,.46,(.42,.035,.022),(1.45,1.35,1.1)) if 0 else schild(M,B.ab(0,0,.03),'WERKFEUERWEHR',6.,tr+.42,6.0,.62,(.42,.035,.022),(1.45,1.35,1.1))
    c=B.p(b/2,tr+gi-.35,-3.2);M.kasten(F(c,B.u,UP),-.75,.75,0,1.9,-.75,.75,'planken',(1.4,1.34,1.2),fase=.03,ohne='v',teil=1.);[M.flaeche(F(c+d*.76,np.cross(UP,d),UP),Box(-.42,.75,.42,1.6),'planken',(.30,.24,.20),raster=1) for d in (B.w,-B.w,B.u,-B.u)];q=F(c+UP*1.9,B.u,UP);P=[q.p(x,0,z) for x,z in ((-1.,1.),(1.,1.),(1.,-1.),(-1.,-1.))];sp=q.p(0,1.5,0);M.quad(P[3],P[2],P[1],P[0],'planken',(.6,.5,.42));[M.add([P[i],P[(i+1)%4],sp],ein(np.cross(P[(i+1)%4]-P[i],sp-P[i])),[(0,0),(2,0),(1,-1.8)],[0,1,2],'kupfer',PATINA) for i in range(4)];M.dreh(sp-UP*.05,[(.06,0),(.03,.7),(0,.72)],8,'kupfer',GOLDTON,extra=BLANK)      # Dachreiter mit Sirene
    M.quad(B.p(wd,.02,0),B.p(b-wd,.02,0),B.p(b-wd,.02,-t+wd),B.p(wd,.02,-t+wd),'platten',(1.2,1.15,1.1),teil=1.3);iw=(1.1,1.05,.95);M.flaeche(B,Box(.4,0,5.3,tr),'putz',iw,raster=1.2,w=-t+wd);[M.flaeche(f,Box(0,0,t-wd,tr),'putz',iw,raster=1.3) for f in (F(B.p(.4,0,0),-B.w,UP),F(B.p(5.3,0,-t+wd),B.w,UP))];M.quad(B.p(.4,tr-.05,-t+wd),B.p(5.3,tr-.05,-t+wd),B.p(5.3,tr-.05,-.1),B.p(.4,tr-.05,-.1),'planken',(.7,.6,.5),teil=1.5)
    return B.p(2.75,3.9,-4.)
def sandkasten(M,x,y,z,g):                                                            # roter Kasten mit trockenem Sand fuer Metallbraende
    f=rahmen(x,y,z,g);r=(.55,.05,.03);M.kasten(f,-.75,.75,.06,.74,-.42,.42,'stahl',r,fase=.015,ohne='V');M.kasten(f,-.70,.70,.60,.62,-.37,.37,'halde',(1.7,1.75,1.5));[M.kasten(f,a,b_,.70,.76,c,d,'stahl',np.array(r)*.8,fase=.01) for a,b_,c,d in ((-.78,.78,-.45,-.37),(-.78,.78,.37,.45),(-.78,-.70,-.37,.37),(.70,.78,-.37,.37))];haufen(M,*f.p(.1,.60,0),.42,.14,'halde',(1.9,1.95,1.7),6,flach=1.);schrift(M,f,'SAND',0,.40,.24,'putz',(1.5,1.45,1.35),w=.42,d=.006,font='LiberationSans-Bold');q=F(f.p(-.62,.76,-.40),f.u,ein(UP-f.w*.28));M.kasten(q,0,1.45,0,.85,-.04,.0,'stahl',np.array(r)*.95,fase=.01);M.rohr([f.p(.35,.66,.05),f.p(.80,1.35,-.30)],.02,'planken',(1.5,1.2,.85),n=6);M.dreh(f.p(.35,.66,.05),[(0,-.16),(.12,-.10),(.13,.06),(.05,.12)],10,'eisen',(.5,.5,.52),achse=ein(f.p(.80,1.35,-.30)-f.p(.35,.66,.05)))
# ---------- Wertstoffhof ----------
def mulde(M,x,y,z,g,b,t,h,ton,text,fuell,seed=1):                                       # offener Container mit Aufschrift; fuell = Liste (Art) aus dosen, schrott, kupfer, glas, papier
    f=rahmen(x,y,z,g);c=np.array(ton);r=np.random.default_rng(seed);p=.08;M.kasten(f,-b/2+.015,b/2-.015,.12,.20,-t/2+.015,t/2-.015,'stahl',c*.7);W=[(F(f.p(-b/2,0,t/2),f.u,UP),b),(F(f.p(b/2,0,t/2),-f.w,UP),t),(F(f.p(b/2,0,-t/2),-f.u,UP),b),(F(f.p(-b/2,0,-t/2),f.w,UP),t)]
    for k_,(q,l) in enumerate(W):
        M.flaeche(q,Box(0,.12,l,h),'stahl',c,raster=1.5);M.flaeche(q,Box(0,.12,l,h),'stahl',c*.6,raster=2,w=-.05,rueck=True);n=round(l/.62);[M.kasten(q,l*i/n-.05,l*i/n+.05,.12,h-.08,0,.07,'stahl',c*.9,ohne='wvV') for i in range(n+1)];M.kasten(q,-.05,l+.05,h-.10,h+.02+.012*(k_%2),-.07,.09,'stahl',c*.85,fase=.012)
    schrift(M,W[0][0],text,b/2,h*.56,min(.36,1.05*b/max(1,au.breite(text))),'putz',(1.5,1.46,1.35),w=.075,d=.006,font='LiberationSans-Bold') if text else None
    y1=h-.32
    if fuell=='dosen':
        M.quad(f.p(-b/2+.05,y1-.25,t/2-.05),f.p(b/2-.05,y1-.25,t/2-.05),f.p(b/2-.05,y1-.25,-t/2+.05),f.p(-b/2+.05,y1-.25,-t/2+.05),'eisen',(.5,.5,.55))
        for i in range(26):                                                          # Ballen aus gepressten Dosen
            u,w=r.uniform(-b/2+.35,b/2-.35),r.uniform(-t/2+.3,t/2-.3);a=r.uniform(0,3.1);s=r.uniform(.17,.24);k=F(f.p(u,y1-.18+.42*r.random()*(1-(2*w/t)**2),w),(math.cos(a),r.uniform(-.2,.2),math.sin(a)),(.1,1,r.uniform(-.2,.2)));M.kasten(k,-s,s,-s*.7,s*.7,-s*.8,s*.8,'kupfer',np.array((1.05,1.07,1.12))*r.uniform(.75,1.05),fase=.025,extra=BLANK);[M.kasten(k,q_-.05,q_+.05,-s*.71,s*.71,-s*.81,s*.81,'putz',[(1.2,.10,.06),(.10,.30,1.0),(.12,.62,.20),(1.3,.9,.1)][int(r.integers(4))],extra=LACK) for q_ in (r.uniform(-s*.6,s*.6),)]
        for i in range(34):u,w=r.uniform(-b/2+.2,b/2-.2),r.uniform(-t/2+.2,t/2-.2);a=r.uniform(0,6.3);d=ein(v3(math.cos(a),r.uniform(-.3,.6),math.sin(a)));M.dreh(f.p(u,y1+.05+.28*r.random(),w),[(0,0),(.030,0),(.033,.01),(.033,.05),(.024,.06),(.033,.075),(.033,.105),(.028,.115),(0,.112)],8,'putz',[(1.2,.10,.06),(1.05,1.07,1.12),(.10,.30,1.0),(.12,.62,.20),(1.3,.9,.1)][int(r.integers(5))],achse=d,extra=LACK)
    elif fuell=='schrott':schrotthaufen(M,*f.p(0,y1-.5,0),min(b,t)*.50,.8,26,seed,b/t,(f,b/2-.16,t/2-.16))
    elif fuell=='kupfer':
        haufen(M,*f.p(0,y1-.25,0),t*.62,.35,'eisen',(.7,.42,.28),seed,kiste=(f,b/2-.06,t/2-.06))
        for i in range(24):u,w=r.uniform(-b*.36,b*.36),r.uniform(-t*.33,t*.33);a=r.uniform(0,6.3);d=v3(math.cos(a),r.uniform(-.1,.4),math.sin(a));c0=f.p(u,y1+.12*r.random(),w);(M.rohr([c0-d*.4,c0+d*.4],r.uniform(.02,.05),'kupfer',(1.05,.46,.24),n=8,extra=BLANK) if i%3 else M.rohr([c0+v3(math.cos(t_)*.16,.03*t_*.3,math.sin(t_)*.16)*1. for t_ in np.linspace(0,15,30)],.013,'kupfer',(1.05,.46,.24),n=5,extra=BLANK))
    elif fuell=='glas':
        M.quad(f.p(-b/2+.05,y1-.2,t/2-.05),f.p(b/2-.05,y1-.2,t/2-.05),f.p(b/2-.05,y1-.2,-t/2+.05),f.p(-b/2+.05,y1-.2,-t/2+.05),'putz',(.10,.18,.12))
        for i in range(34):a=r.uniform(0,6.3);flasche_(M,f.p(r.uniform(-b/2+.2,b/2-.2),y1-.12+.22*r.random(),r.uniform(-t/2+.2,t/2-.2)),ein(v3(math.cos(a),r.uniform(-.1,.7),math.sin(a))),[(.05,.35,.12),(.40,.16,.03),(.75,.85,.85)][int(r.integers(3))])
    else:[M.kasten(F(f.p(r.uniform(-b/2+.4,b/2-.4),y1-.25+.35*r.random(),r.uniform(-t/2+.35,t/2-.35)),(math.cos(a),r.uniform(-.2,.2),math.sin(a)),(.1,1,.1)),-.28,.28,-.03,.14,-.2,.2,'putz',np.array([(1.3,1.2,1.0),(.9,.65,.4),(1.4,1.38,1.3)][i%3])*r.uniform(.8,1.),fase=.01) for i,a in enumerate(r.uniform(0,6,22))]
def flasche_(M,p,d,c):M.dreh(p,[(0,0),(.038,.0),(.040,.02),(.040,.15),(.016,.21),(.015,.26),(.019,.265),(0,.27)],8,'putz',c,achse=d,extra=LACK)
def schrotthaufen(M,x,y,z,r0,h,n,saat=1,lang=1.,kiste=None):                            # Haufen aus altem Eisen: Rohre, Traeger, Bleche, Raeder, Toepfe, Federn; kiste = (Rahmen, halbe Breite, halbe Tiefe): nichts ragt durch die Wand
    q=np.random.default_rng(saat);haufen(M,x,y,z,r0*(1.25 if kiste else .96),h*.86,'halde',(.52,.44,.42),saat,flach=1.1,kiste=kiste)
    for i in range(n):
        a=q.uniform(0,2*math.pi);k=math.sqrt(q.random());R=r0*k;hh=h*(1-k**1.6)*.95;c=v3(x+math.cos(a)*R*lang,y+hh+.05,z+math.sin(a)*R);d=ein(v3(q.normal(),q.normal()*.45,q.normal()));e=ein(np.cross(d,(q.normal(),q.normal(),q.normal())));t=[(.62,.70,.82),(.50,.42,.40),(.75,.80,.90),(.42,.40,.40)][int(q.integers(4))];l='rost' if q.random()<.6 else 'eisen';s=q.uniform(.7,1.3);w=int(q.integers(9))
        if kiste:
            f,hb,ht=kiste;l_=s*(1.,1.,.9,.9,.72,.46,.34,.40,.42)[w]+.08;eu,ew=(abs(d@f.u)*l_+.06,abs(d@f.w)*l_+.06) if w<4 else (l_,l_);g=min(1,hb/eu,ht/ew);s*=g;c=f.p(np.clip(math.cos(a)*R*lang,eu*g-hb,hb-eu*g),0,np.clip(math.sin(a)*R,ew*g-ht,ht-ew*g))*(1,0,1)+UP*c[1]
        if w<2:M.rohr([c-d*s*1.0,c+d*s*1.0],q.uniform(.04,.10),l,t,n=8)
        elif w<4:profil(M,c-d*s*.9,c+d*s*.9,.16,.20,hoch=tuple(e),ton=t,layer=l,d=.03)
        elif w==4:M.kasten(F(c,d,np.cross(e,d)),-s*.6,s*.6,-s*.42,s*.42,-.012,.012,'blech' if q.random()<.5 else l,np.array(t)*1.1)
        elif w==5:M.dreh(c,[(.10,-.05),(s*.42,-.06),(s*.46,-.09),(s*.46,.09),(s*.42,.06),(.10,.05)],14,l,t,achse=e,glatt=False);[M.balken(c-np.cross(d,e)*0,c+(d*math.cos(b)+np.cross(e,d)*math.sin(b))*s*.4,.05,.04,hoch=e,layer=l,tint=t,fase=0) for b in np.arange(5)*2*math.pi/5]
        elif w==6:M.dreh(c,[(0,0),(.20*s,.0),(.22*s,.02),(.23*s,.30*s),(.21*s,.30*s),(.19*s,.03),(0,.02)],12,'stahl',[(.25,.35,.42),(.7,.68,.62),(.55,.10,.07)][int(q.integers(3))],achse=d)
        elif w==7:M.rohr([c+d*(j/22-.5)*s*.7+(e*math.cos(j*.9)+np.cross(d,e)*math.sin(j*.9))*.10 for j in range(22)],.016,l,t,n=5)
        else:M.kasten(F(c,d,np.cross(e,d)),-.3*s,.3*s,-.22*s,.22*s,-.25*s,.25*s,'stahl',[(.60,.62,.60),(.28,.36,.30),(.62,.55,.40)][int(q.integers(3))],fase=.03)
def wertstoffhof(M,B,b=18.,t=13.):                                                      # Halle aus Wellblech mit drei offenen Feldern
    M.off=(0,0);S,N_,R=seiten(B,b,t);tr,gi=5.6,2.1;st=(.55,.46,.10);wa=(.30,.52,.40);X=[0,5.,9.,13.,b]
    M.flaeche(B,Box(0,-.5,X[1],tr).difference(Box(1.3,.02,2.4,2.3)).difference(Box(3.,1.1,4.4,2.4)),'blech',np.array(wa)*1.5,raster=1.6);M.flaeche(B,Box(1.3,.02,2.4,2.3),'stahl',(.60,.50,.12),raster=1,w=-.06);fenster(M,B,3.7,1.1,1.4,1.3,None,tiefe=.06,spr=(2,2),bank=None);M.flaeche(B,Box(X[1],4.3,b,tr),'blech',np.array(wa)*1.5,raster=1.6)
    for f,w,o in ((N_,t,0),(S,t,1),(R,b,0)):M.flaeche(f,Polygon([(0,-.5),(w,-.5),(w,tr),(w/2,tr+(gi if w==t else 0)),(0,tr)]) if w==t else Box(0,-.5,w,tr),'blech',np.array(wa)*1.5,raster=1.6);M.flaeche(f,Polygon([(0,0),(w,0),(w,tr),(w/2,tr+(gi if w==t else 0)),(0,tr)]) if w==t else Box(0,0,w,tr),'blech',np.array(wa)*1.0,raster=2.,w=-.10,rueck=True)
    for x in X[1:]:profil(M,B.p(min(x,b-.14),-.5,-.12),B.p(min(x,b-.14),4.4,-.12),.24,.28,hoch=tuple(B.w),ton=st)
    profil(M,B.p(X[1],4.3,-.10),B.p(b,4.3,-.10),.24,.34,ton=st);[M.kasten(f,-.06,w+.06,-.6,.55,-.12,.10,'putz_alt',(.95,1.0,1.1),fase=.02,ohne='v',teil=1.6) for f,w in ((N_,t),(S,t),(R,b),(B,X[1]))];M.flaeche(F(B.p(X[1]+.04,0,0),-B.w,UP),Box(0,0,t,tr),'blech',np.array(wa)*1.,raster=2.);M.quad(B.p(0,.02,0),B.p(b,.02,0),B.p(b,.02,-t),B.p(0,.02,-t),'putz_alt',(.80,.84,.92),teil=1.6)
    fl=satteldach(M,B.p(0,tr,0),B.u,-B.w,b,t,gi,'blech',(.72,.74,.72),ue=.9,og=(.5,.5),holz=np.array(st)*1.,sparren=(0,0),dick=.05,raster=2.);[profil(M,B.p(x,tr-.1,-.2),B.p(x,tr+gi-.2,-t/2),.16,.24,ton=GRAUST) for x in X];[profil(M,B.p(x,tr-.1,-t+.2),B.p(x,tr+gi-.2,-t/2),.16,.24,ton=GRAUST) for x in X];[profil(M,B.p(x,tr-.12,-.2),B.p(x,tr-.12,-t+.2),.14,.22,ton=GRAUST) for x in X]
    schild(M,B.ab(0,0,.05),'WERTSTOFFHOF',11.5,4.98,7.2,.82,(.045,.20,.13),(1.45,1.38,1.1));z=B.ab(2.5,4.1,.05)                       # Zeichen: drei Pfeile im Kreis
    for k in range(3):
        a=k*2*math.pi/3+.35;P=[(math.sin(a+i*.13)*.62,math.cos(a+i*.13)*.62) for i in range(11)];M.flaeche(z,LineString(P).buffer(.12,cap_style=2),'putz',(1.45,1.38,1.1),raster=9,w=.012);e=a+11*.13;d=np.array((math.cos(e),-math.sin(e)));n=np.array((math.sin(e),math.cos(e)));m=n*.62;M.flaeche(z,Polygon([tuple(m-n*.28-d*.02),tuple(m+n*.28-d*.02),tuple(m+d*.36-n*.03)]).buffer(0),'putz',(1.45,1.38,1.1),raster=9,w=.012)
    for i,x in enumerate((6.9,10.9,15.2)):                                            # Boxen: gepresste Wuerfel nach Metall sortiert
        c,ex,l=(((1.05,1.07,1.12),BLANK,'kupfer'),((1.05,.46,.24),BLANK,'kupfer'),((.62,.70,.82),0,'rost'))[i];M.kasten(B,X[i+2]-.12-(.0 if i<2 else .3),X[i+2]+.12-(.0 if i<2 else .3),0,2.2,-t+.3,-3.2,'putz_alt',(.85,.88,.95),fase=.02,ohne='v',teil=1.6)
        for r_ in range(2):
            for k in range(3-r_):
                for m in range(2):s=.52;q=F(B.p(x-1.15+k*1.12+r_*.56+M.rng.uniform(-.05,.05),.02+r_*1.05,-t+1.4+m*1.15+M.rng.uniform(-.05,.05)),B.u*math.cos(.06*(k-1))+B.w*math.sin(.06*(k-1)),UP);M.kasten(q,-s,s,0,2*s,-s,s,l,np.array(c)*M.rng.uniform(.80,1.),fase=.05,extra=ex);[M.kasten(q,-s-.006,s+.006,v,v+.03,-s-.006,s+.006,'eisen',(.3,.28,.27),ohne='vV') for v in (.3,.7)]
    return [B.p(x,4.1,-.5) for x in (6.9,15.2)]
# ---------- Magnetkran ----------
def kranbahn(M,x,z,y,h=9.6):                                                           # drehbarer Magnetkran: fester Unterbau. Liefert Drehpunkt
    c=v3(x,y,z);M.kasten(F(c,(1,0,0),UP),-1.9,1.9,-.7,.50,-1.9,1.9,'quader',STEIN*.72,fase=.06,ohne='v',teil=1.2);E=[c+v3(sx*1.35,.5,sz*1.35) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))];O=[c+v3(sx*.85,h,sz*.85) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b in zip(E,O):M.balken(a,b,.24,.24,layer='stahl',tint=GELB,fase=0)
    for i in range(4):
        j=(i+1)%4;n=ein(np.cross(E[j]-E[i],UP))
        for k in range(4):a,b=k/4,(k+1)/4;P=lambda e,t_:E[e]*(1-t_)+O[e]*t_;kreuz(M,P(i,a),P(j,a),P(j,b),P(i,b),.10,GELB,tuple(n));stab(M,P(i,b),P(j,b),.12,.12,GELB)
    M.dreh(c+UP*h,[(0,0),(1.25,0),(1.25,.30),(1.1,.34),(0,.34)],26,'eisen',(.38,.36,.36));leiter(M,c+v3(-1.35,.6,0),c+v3(-.95,h-.1,0),(-1,0,0),korb=False);return c+UP*(h+.34)
def kranarm(M,l=11.5):                                                                # drehbarer Oberteil: Haus, Ausleger nach +x, Gegengewicht; Seilrolle bei (l-.3, 3.35, 0)
    f=F((0,0,0),(1,0,0),UP);K=lambda *a,**k:M.kasten(f,*a,**k);K(-2.6,1.5,0,.22,-1.2,1.2,'stahl',GRAUST,fase=.02);K(-2.6,-.4,.22,2.3,-1.1,1.1,'stahl',GELB,fase=.05,teil=1.2);K(-3.5,-2.6,.05,1.5,-1.1,1.1,'eisen',(.36,.34,.34),fase=.05);K(-.35,1.45,.22,.95,.05,1.1,'stahl',GELB,fase=.04);K(-2.65,1.55,2.3,2.38,-1.15,1.15,'stahl',GRAUST,fase=.02)
    for a,b in ((-.33,1.43),):[M.balken(f.p(u,.9,w),f.p(u,2.3,w),.08,.08,layer='stahl',tint=GRAUST,fase=0) for u in (a,b) for w in (.07,1.08)]
    M.flaeche(F(f.p(1.44,0,1.1),-f.w,UP),Box(.06,.95,1.0,2.28),'putz',(1.1,.7,.6),raster=9,w=.0,extra=GLAS);M.flaeche(F(f.p(-.35,0,1.1),f.u,UP),Box(.06,.95,1.74,2.28),'putz',(.9,.4,.6),raster=9,w=.0,extra=GLAS)
    gitter(M,(1.2,.9,-.45),(l,3.2,-.45),.85,.9,hoch=UP,n=11,ton=GELB,ecke=.11,st=.06);[M.dreh((l-.3,3.35,-.45+s*.0-.10),[(0,0),(.32,0),(.32,.03),(.26,.05),(.26,.15),(.32,.17),(.32,.20),(0,.20)],18,'eisen',(.42,.38,.38),achse=(0,0,1)) for s in (0,)];M.balken((-1.6,2.3,-.45),(-.6,4.6,-.45),.14,.14,layer='stahl',tint=GELB,fase=0);M.balken((.3,2.3,-.45),(-.6,4.6,-.45),.14,.14,layer='stahl',tint=GELB,fase=0);[M.rohr([(-.6,4.6,-.45+s*.2),(l-.6,3.75,-.45+s*.2)],.022,'eisen',(.25,.25,.26),n=4) for s in (-1,1)];M.rohr([(-.6,4.6,-.45),(-2.4,2.35,-.45)],.03,'eisen',(.25,.25,.26),n=4)
    n_=F(f.p(-1.5,1.3,1.1),f.u,UP);M.kasten(n_,-.90,.90,-.27,.27,-.02,.014,'stahl_neu',GELB,fase=.004);schrift(M,n_,'MAGDA',0,0,.35,'putz',(.08,.08,.08),w=.018,d=.004,font='LiberationSans-Bold')   # frisch lackiertes Feld, damit der Name lesbar bleibt
def magnet(M):                                                                       # Hubmagnet, Aufhaengung im Ursprung; Unterseite bei -1.35
    M.dreh((0,-1.35,0),[(0,0),(.86,0),(.92,.05),(.92,.34),(.80,.42),(.42,.46),(.40,.62),(0,.64)],26,'stahl',(.12,.12,.13));M.dreh((0,-1.36,0),[(0,-.02),(.40,-.02),(.40,0),(0,0)],20,'eisen',(.6,.58,.56));M.dreh((0,-1.30,0),[(.925,0),(.935,.0),(.935,.10),(.925,.10)],26,'stahl',GELB,glatt=False);[M.rohr([(math.cos(a)*.62,-.93,math.sin(a)*.62),(0,-.12,0)],.022,'eisen',(.45,.43,.42),n=5) for a in np.arange(3)*2*math.pi/3];M.dreh((0,-.16,0),[(0,0),(.09,.02),(.10,.12),(.05,.20),(0,.2)],12,'eisen',(.5,.46,.45));M.rohr([(.15,-.80,.0),(.35,-.4,.1),(.12,.0,.05)],.018,'stahl',(.06,.06,.06),n=5)
def last(M,saat=3):                                                                   # Eisenschrott, der am Magneten haengt (Oberkante im Ursprung)
    q=np.random.default_rng(saat)
    for i in range(26):a=q.uniform(0,6.3);r_=q.uniform(.0,.88);c=v3(math.cos(a)*r_,-.06-.46*q.random()*(1-.6*r_),math.sin(a)*r_);d=ein(v3(q.normal(),-.5*q.random()-.1,q.normal()));s=q.uniform(.55,1.0);t=np.array((.62,.70,.82))*q.uniform(.7,1.2);(M.rohr([c,c+d*s],q.uniform(.03,.06),'rost',t,n=7) if i%3==0 else profil(M,c-d*s*.4,c+d*s*.6,.12,.14,hoch=(0,1,.1),ton=t,layer='rost',d=.025) if i%3==1 else M.kasten(F(c,d,(.1,1,.3)),-s*.45,s*.45,-s*.3,s*.3,-.010,.010,'rost',t))
