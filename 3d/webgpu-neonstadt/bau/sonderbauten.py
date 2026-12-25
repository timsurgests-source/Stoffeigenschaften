# Die neun besonderen Haeuser: Elementarium (mit Tafel und Turm), Elementlabor, Archiv, Leuchtwerk, Elektroladen (begehbar), Atomschmiede, Kernlabor, Rohstoffamt, Saline
# Jede Funktion bekommt den Frontrahmen B (Ursprung unten links, u nach rechts, v hoch, w nach vorn), Breite b, Tiefe t, den Plan q, verdeckte Stuecke v und teil() fuer eigene Bauteile
from hochhaus import *
from ausbau import kolben,haut,glyphe
import werke
ORDNUNG=dict(elementarium=1,archiv=2,leuchtwerk=10,saline=17,elementlabor=19,atomschmiede=26,elektroladen=29,rohstoffamt=60,kernlabor=88,turm=92)
rauch=lambda p,*a:INFO['rauch'].append([*[round(float(c),2) for c in p],*a])       # Dampf: Steighoehe, r unten, r oben, Dauer, Ton (0 Rauch, 1 Dampf), Dichte, Gruppe, Schwaden
MESSING=(1.1,.72,.30)
def scheibe(M,f,u0,u1,v0,v1,w,art,hell=1.,seed=.5,von=None,bis=None,boden_=0.):   # Glas, dahinter rechnet das Spiel einen Laden von "von" bis "bis"
    a=u0 if von is None else von;e=u1 if bis is None else bis;alt=M.f;M.f=seed
    M.add([f.p(u0,v0,w),f.p(u1,v0,w),f.p(u1,v1,w),f.p(u0,v1,w)],f.w,[(u0-a,v0-boden_),(u1-a,v0-boden_),(u1-a,v1-boden_),(u0-a,v1-boden_)],[0,1,2,0,2,3],'putz',(min(2.,(e-a)/16.),art/8.+.02,hell),LADEN);M.f=alt
def attika(M,B,b,t,y,layer='quader',tint=(.85,.84,.86),h=.95,vor=.05,seiten=(0,1,2,3)):
    for i in seiten:f,l=seite(B,b,t,i);M.kasten(f,*ecke(i,l,-.24,vor,seiten),y-.05,y+h,-.24,vor,layer,tint,fase=.03,teil=2.4)
def flachdach(M,B,b,t,y,tint=(.55,.56,.6)):M.quad(B.p(0,y,0),B.p(b,y,0),B.p(b,y,-t),B.p(0,y,-t),'beton',tint,teil=2.6)
def ringlinie(o,x,z,r,n=28,von=0.,bis=2*math.pi):return [np.asarray(o,float)+x*(r*math.cos(a))+z*(r*math.sin(a)) for a in np.linspace(von,bis,n+1)]
def ringroehre(M,o,r,dick,farbe,x=v3(1,0,0),z=v3(0,0,1),n=28,extra=ROEHRE):M.rohr(ringlinie(o,x,z,r,n),dick,'putz',farbe,n=6,extra=extra)
def kipp(f,grad):c,s=math.cos(math.radians(grad)),math.sin(math.radians(grad));return F(f.o,f.u*c+f.v*s,f.v*c-f.u*s)     # Rahmen in der Wandebene drehen
def bildschirm(M,f,u0,u1,v0,v1,programm,farbe=(1,1,1),w=.03,g=None,rand=.05,tief=.06):       # Bildschirm mit Rahmen; programm 0 Testbild, 1 Text, 2 Kurve, 3 Leuchtschirm, 4 Zaehlwerk
    M.kasten(f,u0-rand,u1+rand,v0-rand,v1+rand,w-tief-.01,w-.004,'lack',(.05,.05,.055),fase=.008,ohne='w')
    with gruppe(M,M.g if g is None else g,programm/8):M.add([f.p(u0,v0,w),f.p(u1,v0,w),f.p(u1,v1,w),f.p(u0,v1,w)],f.w,[(0,0),(1,0),(1,1),(0,1)],[0,1,2,0,2,3],'putz',farbe,SCHIRM)
def glasroehre(M,a,b,r,farbe,sockel=.22,n=14,metall=(.55,.56,.60)):         # dicke Entladungsroehre voll Leuchtgas mit Metallsockeln an beiden Enden
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);L=np.linalg.norm(b-a);M.dreh(a,[(r,sockel*.6),(r,L-sockel*.6)],n,'putz',farbe,achse=d,extra=GEFAESS)
    for o,e in ((a,d),(b,-d)):M.dreh(o,[(0,0),(r*1.25,0),(r*1.25,sockel*.7),(r*1.05,sockel),(r*.9,sockel)],n,'lack',metall,achse=e,extra=BLANK)
# ---------- Elementarium: Tafel, drei hohe Eingaenge, Lamellen aus Beton, dahinter der Turm mit Argonroehren ----------
def elementarium(M,B,b,t,q,v,teil):
    H=26.;m=b/2;be=('beton',(.80,.81,.86));M.off=(0,0);TU=[(m-5.2,3.7),(m,3.7),(m+5.2,3.7)];a0,a1=m-7.05,m+7.05
    wandnetz(M,B,b,-.15,4.3,[Box(c-w/2,-.2,c+w/2,3.95) for c,w in TU],'granit',(1.1,1.06,1.04),(),raster=1.3);wandnetz(M,B,b,4.3,H,[],*be,(),raster=2.)
    M.kasten(B,3.7,b-3.7,4.10,4.44,-.05,.95,'beton',(.95,.95,1.0),fase=.04,ohne='w',teil=2.)
    for i,(c,w) in enumerate(TU):
        u0,u1=c-w/2,c+w/2;loch(M,B,u0,u1,-.05,3.95,.62,'lack',(.24,.16,.09));scheibe(M,B,u0+.05,u1-.05,.05,3.9,-.56,7,1.45,.31,a0,a1);g=B.ab(0,0,-.56)
        for k in range(5):x=u0+w*k/4;M.kasten(g,x-.045,x+.045,.0,3.95,-.02,.09,'lack',MESSING,ohne='wvV',extra=BLANK)
        for y in (.04,2.62,3.88):M.kasten(g,u0,u1,y-.05,y+.05,-.02,.08,'lack',MESSING,ohne='wuU',extra=BLANK)
        for x in (-.16,.16):M.rohr([g.p(c+x,.85,.14),g.p(c+x,1.75,.14)],.022,'eisen',(1.9,1.6,.9),n=6,extra=BLANK)
        M.kasten(B,u0,u1,-.1,.03,-.62,.10,'granit',(1.3,1.3,1.3),fase=.01,ohne='wv');licht(M,B.p(c,2.0,.55),.85,WARM,reich=16.,richt=B.w*.86-B.v*.4,schein=0,weich=.10)
    for c in (-7.8,-2.6,2.6,7.8):leiste(M,B,(m+c,.45),(m+c,3.8),KALT,w=.11,r=.036,st=.05)
    for c in (-9.5,9.5):                          # Bronzereliefs: Kern und Elektronenbahnen neben den Eingaengen
        M.kasten(B,m+c-1.0,m+c+1.0,.9,3.4,-.02,.07,'lack',(.36,.24,.13),fase=.03,ohne='w');kugel(M,B.p(m+c,2.15,.10),.16,MESSING,'lack',BLANK,8)
        for a in (0,60,120):M.rohr([B.p(m+c+.78*math.cos(x)*math.cos(math.radians(a))-.28*math.sin(x)*math.sin(math.radians(a)),2.15+.78*math.cos(x)*math.sin(math.radians(a))+.28*math.sin(x)*math.cos(math.radians(a)),.10) for x in np.linspace(0,2*math.pi,25)],.025,'lack',MESSING,n=5,extra=BLANK)
    for s in (0,1):
        for k in range(8):u=(.24+k*.46) if s==0 else b-.24-k*.46;M.kasten(B,u-.10,u+.10,-.1,H+.45,-.05,.55,'beton',(.62,.63,.68),fase=.02,ohne='wv',teil=3.4)
    for i in (1,2):                               # Seiten: Lamellen und hohe Fensterschlitze
        f,l=seite(B,b,t,i);X=[l*(k+.5)/5 for k in range(5)];oe=[]
        for x in X:
            for j in range(6):
                y=2.0+j*3.4;oe.append(Box(x-.7,y,x+.7,y+2.7));loch(M,f,x-.7,x+.7,y,y+2.7,.3,*be);zimmerfenster(M,f,x-.67,x+.67,y+.03,y+2.67,-.28,y-.4,mitte=x);rahmen_(M,f,x-.7,x+.7,y,y+2.7,-.28,(.10,.10,.11),spr=(2,1))
            for d in (-1.05,1.05):M.kasten(f,x+d-.12,x+d+.12,-.1,H+.3,-.05,.42,'beton',(.62,.63,.68),fase=.02,ohne='wv',teil=3.4)
        wandnetz(M,f,l,-.15,H,oe,*be,(),raster=2.)
    f,l=seite(B,b,t,3);wandnetz(M,f,l,-.15,EG,[],'granit',(1.1,1.1,1.1),(),raster=2.);obergeschosse(M,f,l,EG,6,'beton',(),vorne=False,klimas=.2);wandnetz(M,f,l,EG+6*OG,H,[],*be,(),raster=2.4)
    for u0,u1 in ((8,12.4),(27.6,32)):rolltor(M,f.ab(0,0,.13),u0,u1,3.6)
    M.kasten(f,6,34,3.75,3.95,0,2.6,'beton',(.7,.7,.74),fase=.03,ohne='w',teil=2.4);[licht(M,f.p(u,3.5,1.2),.5,KALT,reich=12.,richt=(0,-1,0),schein=.6) for u in (10,20,30)]
    flachdach(M,B,b,t,H);attika(M,B,b,t,H,'beton',(.70,.71,.76),1.2,.14);[lueftung(M,B.p(u,H,-w),1.1) for u,w in ((5,6),(6,14),(34,7),(35,15))]
    titel(teil('vor_k3',7),teil('nach_k3',8),B.ab(m,0,0));tafel(teil('tafel',5),B.ab(m,0,0));spruchband(teil('vor_k3'),B.ab(m,0,0));turm(teil('turm',9),B.ab(m-8,0,-8));gondel(M,teil('gondel',12),teil('gondelseil',13),teil('vor_k5',14),B.ab(m,0,0),H)
def titel(V,N,f,text='PERIODENSYSTEM DER ELEMENTE',h=1.02,y=22.95):         # am Anfang sind viele Buchstaben kaputt, nach Kapitel 3 leuchten alle
    kaputt=dict(zip((0,3,4,8,11,13,17,20,24),(0,0,.95,0,0,.95,0,0,0)))
    with gruppe(N,3):neonschrift(N,f,text,0,y,h,WARM,w=.16,r=.034,licht_=0)
    x=-textbreite(text)/2;nr=0
    for c in text:
        b=STRICH[c][0]
        if c!=' ':
            k=kaputt.get(nr);L=zuege(c,(x+b/2)*h,y,h);nr+=1
            with gruppe(V,0 if k is not None else 3,k or 0.):
                for z in L:roehre(V,f,z,.16,.034,WARM)
                if k is not None:schein(V,f,L,WARM,.02,.8,breit=1.1);roehrenlicht(V,f,L,.16,WARM,.05,vor=1.4)
        x+=b+.26
def gondel(D,M,S,V,f,H):                          # Gondel der Fensterputzer vor der Spalte der Edelgase. Sie steht unten; nach dem Finale zieht das Spiel sie hoch (src/gondel.js) und streckt dabei die Seile. D = Haus mit den Auslegern auf dem Dach
    X,Wv,L,T=14.45,1.56,1.28,.40;g=f.ab(X,.0,Wv);GE=(1.05,.56,.05);AL=(.60,.63,.68);RO=(.60,.07,.04);DU=(.05,.05,.06);oben=H+2.35;kopf=2.02
    M.kasten(g,-L,L,.08,.135,-T,T,'riffel',(.62,.64,.68),fase=.008,teil=.7)
    for w0,w1 in ((T-.025,T),(-T,-T+.025)):M.kasten(g,-L,L,.135,.30,w0,w1,'lack',GE,fase=.006,extra=LACK)
    for u0,u1 in ((-L,-L+.025),(L-.025,L)):M.kasten(g,u0,u1,.135,.30,-T+.026,T-.026,'lack',GE,fase=.006,extra=LACK)
    for w,h in ((T-.02,(.62,1.10)),(-T+.02,(.56,.92))):
        for v in h:M.rohr([g.p(-L,v,w),g.p(L,v,w)],.019,'lack',AL,n=7,extra=BLANK)
        for u in (-L+.02,-L/3,L/3,L-.02):M.rohr([g.p(u,.13,w),g.p(u,h[1],w)],.017,'lack',AL,n=6,extra=BLANK)
    for s in (-1,1):
        u=s*(L+.055);M.kasten(g,u-.035,u+.035,.06,kopf,-.045,.045,'lack',GE,fase=.008,extra=LACK)                                             # Buegel mit Winde
        for v in (.60,1.02):M.kasten(g,u-.022,u+.022,v-.022,v+.022,-T+.02,T-.02,'lack',AL,ohne='',extra=BLANK)
        M.kasten(g,u-.10,u+.10,1.10,1.46,.050,.27,'lack',RO,fase=.02,extra=LACK);M.dreh(g.p(u+s*.101,1.28,.16),[(.075,0),(.075,.03),(0,.03)],14,'lack',DU,achse=g.u*s,extra=LACK);M.dreh(g.p(u,kopf-.05,0),[(.0,0),(.05,0),(.05,.07),(.022,.10),(0,.10)],12,'lack',AL,extra=BLANK)
        for w in (-T+.09,T-.09):
            c=g.p(s*(L-.16),.050,w);M.dreh(c-g.w*.022,[(0,0),(.050,0),(.050,.044),(0,.044)],14,'lack',DU,achse=g.w,extra=LACK)                  # Rollen
        M.rohr([g.p(s*.86,.70,-T+.02),g.p(s*.86,.70,-T-.09)],.014,'lack',AL,n=6,extra=BLANK);M.dreh(g.p(s*.86-.05,.70,-T-.12),[(0,0),(.055,0),(.055,.10),(0,.10)],12,'lack',DU,achse=g.u,extra=LACK)   # Abstandsrolle zur Wand
        with gruppe(M,5,2/128):M.kasten(g,u-.06,u+.06,1.72,1.82,-.13,-.055,'lack',DU,fase=.01,extra=LACK);M.kasten(g,u-.048,u+.048,1.732,1.808,-.143,-.131,'putz',WARM,ohne='w',extra=LAMPE)
        S.rohr([g.p(u,kopf+.04,0),g.p(u,oben-.02,0)],.016,'lack',(.36,.37,.40),n=5,extra=LACK)
        a=f.p(X+u,H-.05,-1.3);k=f.p(X+u,H+2.35,-1.3);D.rohr([a,k],.075,'lack',GE,n=8,extra=LACK);D.rohr([k-f.w*.12,f.p(X+u,oben,Wv+.14)],.062,'lack',GE,n=8,extra=LACK);D.rohr([f.p(X+u,H+1.25,-1.27),f.p(X+u,oben-.05,-.15)],.045,'lack',GE,n=7,extra=LACK)   # Ausleger auf dem Dach
        D.kasten(f,X+u-.30,X+u+.30,H+.0,H+.34,-1.95,-1.05,'beton',(.7,.7,.72),fase=.03,ohne='v');D.dreh(f.p(X+u-.03,oben-.02,Wv),[(0,0),(.10,0),(.085,.03),(.10,.06),(0,.06)],14,'lack',DU,achse=f.u,extra=LACK)
    M.kasten(g,-1.08,1.08,.34,.80,T+.004,T+.030,'lack',(.15,.07,.30),fase=.008,extra=LACK);schrift(M,g,'EDELGAS-PFLEGE',0,.625,.132,'putz',(1.7,1.62,1.75),w=T+.030,d=.010,font='LiberationSans-Bold',weit=.10);schrift(M,g,'Glanz für Helium bis Oganesson',0,.440,.068,'putz',(1.35,1.15,1.70),w=T+.030,d=.008,font='LiberationSans-Bold',weit=.09)
    e=g.p(-.84,.137,.12);M.dreh(e,[(0,.0),(.105,.0),(.135,.25),(.142,.26),(.128,.26),(.118,.20)],16,'lack',(.05,.22,.60),extra=LACK);M.dreh(e+g.v*.20,[(0,0),(.118,0)],16,'putz',(.80,.88,1.0),extra=LACK);M.kasten(g.ab(-.80,.137+.205,.15).dreh(24),-.06,.06,.0,.05,-.04,.04,'putz',(1.5,1.1,.12),fase=.012)   # Eimer mit Schwamm
    M.rohr([g.p(.92,.14,.14),g.p(1.10,1.34,.27)],.012,'planken',(1.4,1.1,.8),n=6);M.kasten(g.ab(1.10,1.34,.27),-.14,.14,-.012,.03,-.014,.014,'lack',DU,fase=.004,extra=LACK)                                 # Abzieher
    M.dreh(g.p(.70,.137,.20),[(0,0),(.042,0),(.042,.13),(.018,.17),(.018,.21),(0,.21)],12,'lack',(.55,.16,.80),extra=LACK)
    q=kipp(g.ab(.42,1.12,T+.02),-4.);[V.rohr([q.p(x,-.07,.02),q.p(x,.012,.0),q.p(x,-.05,-.03)],.006,'eisen',(1,1,1),n=4) for x in (-.22,.22)];V.kasten(q,-.31,.31,-.29,-.05,.024,.042,'putz',(1.6,1.55,1.4),fase=.006);schrift(V,q,'AUSSER',0,-.12,.062,'putz',(.75,.05,.03),w=.042,d=.005,font='LiberationSans-Bold',weit=.10);schrift(V,q,'BETRIEB',0,-.22,.062,'putz',(.75,.05,.03),w=.042,d=.005,font='LiberationSans-Bold',weit=.10)
    o=g.p(0,.135,0);INFO['gondel']=dict(x=round(float(o[0]),3),z=round(float(o[2]),3),y=round(float(o[1]),3),kopf=round(pl.BODEN+kopf+.04,3),oben=round(pl.BODEN+oben-.02,3))
TA=dict(c=1.70,y0=4.5,y1=21.5,b=32.);TA['oben']=TA['y1']-.47               # Tafel: Kachelmass, Unter- und Oberkante ueber dem Boden, Breite
def tafelplatz(Z):s,z=el.platz(Z);return (s-9.5)*TA['c'],TA['oben']-((z-.5) if z<8 else z-1.05)*TA['c']
def tafel(M,f):                                   # nur Traeger, Rahmen und Fassungen; die 118 Kacheln setzt das Spiel (src/tafel.js), dort haengt sie anfangs schief
    y0,y1,c,b=TA['y0'],TA['y1'],TA['c'],TA['b']/2;M.kasten(f,-b,b,y0,y1,.10,.42,'lack',(.040,.042,.052),fase=.05,teil=2.2)
    for u0,u1,v0,v1 in ((-b-.22,b+.22,y0-.22,y0+.06),(-b-.22,b+.22,y1-.06,y1+.22),(-b-.22,-b+.06,y0,y1),(b-.06,b+.22,y0,y1)):M.kasten(f,u0,u1,v0,v1,.02,.66,'lack',(.30,.31,.34),fase=.03,teil=2.2,extra=LACK)
    for Z in range(1,119):u,v=tafelplatz(Z);s=c/2-.05;M.kasten(f,u-s,u+s,v-s,v+s,.41,.45,'lack',(.085,.088,.10),fase=.0,ohne='w')
    for u0,Z in (((3-9.5)*c,57),((3-9.5)*c,89)):v=tafelplatz(Z)[1];M.kasten(f,u0-c*.98,u0-c*.62,v-.05,v+.05,.42,.46,'lack',(.25,.25,.28),ohne='w')
    with gruppe(M,3):
        rahmenrohr(M,f,-b+.0,b-.0,y0+.0,y1-.0,WEISS,w=.72,r=.055,ecke=.35,licht_=0,schein_=0);rahmenrohr(M,f,-b-.13,b+.13,y0-.13,y1+.13,KALT,w=.72,r=.035,ecke=.4,licht_=0,schein_=0)
        for u in np.linspace(-b,b,8):[licht(M,f.p(u,y,3.),.34,WEISS,reich=26.,richt=f.w*-.5+f.v*s,schein=0,weich=.5) for y,s in ((y0-1.2,-.8),(y1+1.2,.8))]
        schein(M,f,[[(-b,y0),(b,y0),(b,y1),(-b,y1),(-b,y0)]],WEISS,.70,.55,rand=.9,breit=1.6);schein(M,f,[[(-b,y0),(b,y0),(b,y1),(-b,y1),(-b,y0)]],WEISS,.018,1.,rand=1.6,breit=2.6)
    fa=[('alk',3),('erd',3),('ueb',3),('ueb',3),('ueb',3),('ueb',3),('met',3),('nm',3),('hal',3),('edel',3)]                 # farbiges Licht der ganzen Tafel auf dem Platz
    for i,(k,g) in enumerate(fa):
        for y,s in ((8.,.62),(15.,.75)):licht(M,f.p(-14.4+i*3.2,y,1.4),2.6*s,np.array(el.FARBE[k])*.75+.12,reich=46.,richt=f.w,schein=0,weich=.05,g=g)
    for u,k,g in ((-14.4,'alk',1),(12.8,'hal',2),(14.4,'edel',2)):licht(M,f.p(u,11.,1.4),1.5,el.FARBE[k],reich=34.,richt=f.w,schein=0,weich=.05,g=g)
    for s in (-1,1):M.rohr([f.p(s*(b-1.2),y1+.2,.3),f.p(s*(b-1.2),y1+4.2,.12)],.045,'eisen',(.6,.6,.64),n=6)
    INFO['tafel']=dict(x=0.,y=pl.BODEN+(y0+y1)/2,z=pl.TAFEL['z']+.46,c=c,platz=[[round(v,3) for v in tafelplatz(Z)] for Z in range(1,119)],mitte=(y0+y1)/2,spalte=[0 if el.platz(Z)[1]>8 else el.platz(Z)[0] for Z in range(1,119)],farbe=[list(el.FARBE[el.familie(Z)]) for Z in range(1,119)])
def spruchband(M,f):                              # Laken des Barons quer ueber der Tafel
    q=kipp(f.ab(2.5,9.3,1.0),-5.);b,h=17.,2.5;n=24;P=lambda i,j:q.p(-b/2+b*i/n,h*(j/3-.5)-.22*math.sin(math.pi*i/n),.07*math.sin(i*1.1+j*.7)+.05*math.sin(i*.43))
    for i in range(n):
        for j in range(3):M.quad(P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1),'putz',(1.28,1.22,1.08))
    schrift(M,q.ab(0,.20,.10),'ES GIBT KEINE ORDNUNG!',0,-.05,.86,'putz',(1.0,.05,.03),w=.02,d=.012,font='LiberationSans-Bold',weit=.08);schrift(M,q.ab(0,-.05,.10),'BARON WIRRWARR',4.6,-1.02,.30,'putz',(.05,.05,.06),w=.03,d=.01,font='LiberationSans-Bold')
    for s in (-1,1):
        for y in (-1,1):M.rohr([q.p(s*b/2,y*h*.46,.02),q.p(s*(b/2+1.6),y*h*.46+.8,-.35)],.022,'planken',(1.5,1.3,1.0),n=4)
    for u in (-6,0,6):licht(M,q.p(u,-1.9,1.6),.55,WEISS,reich=9.,richt=q.v*.8-q.w*.6,schein=0,weich=.2)
def turm(M,T):                                    # 16 x 14 m; unten violette Argonroehren, darueber blaue, oben weiss
    b,t=16.,14.;y=26.;be=('beton',(.72,.72,.80));M.off=(1.,2.)
    def block(T,b,t,y,n,farbe,felder,r,st):
        for i in range(4):
            f,l=seite(T,b,t,i);obergeschosse(M,f,l,y,n,'beton',(),vorne=False,klimas=0);y1=y+n*OG;k=felder if i in (0,3) else max(2,felder-1)
            for j in range(k+1):leiste(M,f,(l*j/k,y+.1),(l*j/k,y1+.55),farbe,w=.34,r=r,st=st if i<3 else 0,ab=5.,licht_=1. if i<3 else 0,schein_=0);schein(M,f,[[(l*j/k,y+.1),(l*j/k,y1+.55)]],farbe,.26,.75,rand=.8,breit=1.5)
            roehre(M,f,[(-.3,y1+.62),(l+.3,y1+.62)],.36,r,farbe,enden=False);schein(M,f,[[(-.2,y1+.62),(l+.2,y1+.62)]],farbe,.16,.75,rand=.8,breit=1.5)
        flachdach(M,T,b,t,y+n*OG);attika(M,T,b,t,y+n*OG,'beton',(.62,.62,.70),1.0,.12);return y+n*OG
    y=block(T,b,t,y,5,ARGON,4,.075,.075);T2=T.ab(2.2,0,-2.);y=block(T2,b-4.4,t-4.,y,4,(.05,.34,1.0),4,.070,.07);T3=T.ab(4.6,0,-4.2);b3,t3=b-9.2,t-8.4
    for i in range(4):
        f,l=seite(T3,b3,t3,i);wandnetz(M,f,l,y,y+4.6,[],'kacheln',(1.1,1.1,1.15),(),raster=2.);[leiste(M,f,(u,y+.2),(u,y+4.8),KALT,w=.14,r=.06,schein_=.8,st=.08,ab=3.) for u in (.0,l/2,l)];roehre(M,f,[(-.1,y+4.85),(l+.1,y+4.85)],.14,.06,KALT,enden=False)
    flachdach(M,T3,b3,t3,y+4.6);attika(M,T3,b3,t3,y+4.6,'beton',(.7,.7,.75),.5,.05);o=T3.p(b3/2,y+4.6,-t3/2);M.dreh(o,[(1.5,0),(1.5,.5),(.9,1.4),(.5,3.4),(.22,5.),(.10,11.),(.05,16.)],16,'lack',(.9,.92,.95),extra=BLANK)
    for k in (1.8,3.2,4.8,6.6):ringroehre(M,o+v3(0,k,0),{1.8:1.35,3.2:1.0,4.8:.75,6.6:.55}[k],.05,KALT,n=20)
    with gruppe(M,0,1.):kugel(M,o+v3(0,16.1,0),.22,(1.,.03,.02),extra=LEUCHT,n=8);licht(M,o+v3(0,16.1,0),.03,(1.,.03,.02),reich=3.,schein=2.2,weich=0)
    licht(M,o+v3(0,3.,0),2.,KALT,reich=14.,schein=0)
    for s,Z in ((T.ab(8,42.1,-.9),ORDNUNG['turm']),(T.ab(-7,26.2,3.),ORDNUNG['elementarium'])):dachkachel(M,s,Z,2.6,1.2)
def seitenfront(M,f,fenster,art,farbe,bild,bu,tuer=None,seed=.5):      # Erdgeschoss einer Seitenwand: flache Kastenfenster mit Laden dahinter, Leuchtroehre darueber, Plakat, Hintertuer
    for i,(a,e) in enumerate(fenster):
        M.kasten(f,a-.10,e+.10,.78,3.32,-.02,.10,'lack',(.06,.065,.075),fase=.015,ohne='w',teil=1.6);scheibe(M,f,a,e,.88,3.22,.103,art,1.15,seed+i*.13);k=max(2,round((e-a)/1.3));[M.kasten(f,a+(e-a)*j/k-.03,a+(e-a)*j/k+.03,.88,3.22,.10,.16,'lack',(.06,.065,.075),ohne='wvV') for j in range(k+1)];M.kasten(f,a,e,2.60,2.66,.10,.15,'lack',(.06,.065,.075),ohne='wuU');M.kasten(f,a-.14,e+.14,.70,.80,-.02,.22,'quader',(.95,.93,.9),fase=.012,ohne='w')
        leiste(M,f,(a,3.52),(e,3.52),farbe,w=.10,r=.022,st=.06);licht(M,f.p((a+e)/2,2.,.7),.42,WARM if art!=6 else (.8,.92,1.),reich=12.,richt=f.w*.86-f.v*.45,schein=0)
    plakat(M,f,bu[0],bu[1],.75,.75+(bu[1]-bu[0])*1.42,bild,w=.02,leucht=.8);licht(M,f.p((bu[0]+bu[1])/2,2.,.7),.22,(.9,.9,1.),reich=8.,richt=f.w*.86-f.v*.45,schein=0)
    if tuer:haustuer(M,f,tuer,2.4,1.1,(.07,.10,.12))
# ---------- Elementlabor: weisse Kacheln, Kolben aus Leuchtroehren auf dem Dach, Riesenroehre mit Xenon an der Ecke ----------
def elementlabor(M,B,b,t,q,v,teil):
    eg=4.8;n=3;y1=eg+n*OG;M.off=(.2,.6)
    for i in range(4):
        f,l=seite(B,b,t,i)
        if i:wandnetz(M,f,l,-.15,eg,[],'kacheln',(.70,.80,.80),v[i],raster=1.6);M.kasten(f,-.04,l+.04,-.1,.6,-.02,.06,'granit',(1.2,1.2,1.2),fase=.02,ohne='wv',teil=2.)
        obergeschosse(M,f,l,eg,n,'kacheln',v[i],vorne=i<3,klimas=.05)
        if i==1:seitenfront(M,f,[(.9,4.9),(5.7,9.7)],6,XENON,'sauerstoff',(10.5,12.2),None,.52)
        elif i:wandschmuck(M,f,l,v[i])
    M.kasten(B,-.03,.45,-.1,eg-.05,-.36,.10,'kacheln',(.70,.80,.80),fase=.02,ohne='wv',teil=1.4);M.kasten(B,b-.45,b+.03,-.1,eg-.05,-.36,.10,'kacheln',(.70,.80,.80),fase=.02,ohne='wv',teil=1.4)
    laden(M,B,.45,b-.45,eg-.05,art=6,farbe=(.34,.40,.42),name='ELEMENTLABOR',schrift_=dict(farbe=XENON,licht=1.5),tuer=.5,seed=.47,hell=1.35,neonh=.80,stil='block',felder=6)
    flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,'lack',(.44,.48,.50),.8);[roehre(M,seite(B,b,t,i)[0],[(-.02,y1+.62),(seite(B,b,t,i)[1]+.02,y1+.62)],.13,.030,XENON,enden=False) for i in (0,1,2)];schein(M,B,[[(0,y1+.62),(b,y1+.62)]],XENON,.07,.7,breit=1.2);roehrenlicht(M,B,[[(0,y1+.62),(b,y1+.62)]],.2,XENON,.05,ab=4.)
    # Kolben auf dem Dach, 5,4 m hoch, mit Fluessigkeit und Blasen
    k=B.ab(b/2,y1+1.0,-1.0);s=5.4;p=list(kolben(0,0,s).exterior.coords);roehre(M,k,rund(p[:-1]+[p[0]],.35)+[p[0]],0,.062,XENON,enden=False);innen=[(-.33*s,.24*s),(-.12*s,.20*s),(.10*s,.27*s),(.32*s,.23*s)];roehre(M,k,rund(innen,.4),.0,.05,TUERKIS,enden=False);schein(M,k,[p],XENON,-.06,.8,rand=1.,breit=1.6)
    for x,y,r in ((-.16,.12,.045),(.05,.10,.06),(.20,.14,.035),(-.02,.36,.05),(.05,.52,.035),(-.03,.68,.045),(.03,1.08,.05),(-.04,1.24,.035)):z=[(x*s+r*s*math.cos(a),y*s+r*s*math.sin(a)) for a in np.linspace(0,6.283,15)];roehre(M,k,z,0,.036,TUERKIS,enden=False)
    roehrenlicht(M,k,[p],0,XENON,.10,ab=2.)
    for u in (-1.6,1.6):M.balken(k.p(u,-1.0,-.12),k.p(u*.30,s*.92,-.12),.09,.09,layer='eisen',tint=(.4,.4,.44),fase=0);M.balken(k.p(u*.8,s*.42,-.14),k.p(u,-1.0,-2.6),.07,.07,layer='eisen',tint=(.4,.4,.44),fase=0)
    M.balken(k.p(-2.3,-.05,-.12),k.p(2.3,-.05,-.12),.10,.10,layer='eisen',tint=(.4,.4,.44),fase=0)
    for u in (b-.0,):                             # Riesenroehre voll Xenon an der Ecke zum Platz
        a=B.p(u-.75,1.1,.62);e=B.p(u-.75,y1-.4,.62);glasroehre(M,a,e,.30,XENON,.5);[M.kasten(B,u-1.15,u-.35,y,y+.14,-.02,.98,'lack',(.5,.52,.55),fase=.02,extra=BLANK) for y in (1.25,5.0,9.2,13.4)];[licht(M,B.p(u-.75,y,1.3),.55,XENON,reich=15.,richt=B.w,schein=0) for y in (2.6,6.,10.)]
        schein(M,B,[[(u-.75,1.6),(u-.75,y1-.9)]],XENON,.03,.7,rand=.9,breit=1.7)
    for i,(u,h) in enumerate(((3.2,2.6),(4.4,3.2),(5.6,2.6))):M.dreh(B.p(u,y1,-t+2.5),[(.28,0),(.28,h),(.34,h),(.34,h+.12),(.0,h+.35)],14,'lack',(.8,.82,.84),extra=BLANK);rauch(B.p(u,y1+h+.3,-t+2.5),5.,.35,1.5,7.,.8,.35,'immer',5)
    lueftung(M,B.p(12.5,y1,-t+3.),1.1);antenne(M,B.p(15.4,y1,-t+2.),4.);dachkachel(M,B.ab(b-2.6,y1,-1.2),ORDNUNG['elementlabor'],2.4,1.1)
# ---------- Archiv: die Obergeschosse sind riesige Buchruecken ----------
def buchruecken(M,f,u,b,v0,v1,farbe,text,vor=.62,hinten=True):
    n=9;q=[(-b/2*math.copysign(abs(math.cos(a))**.72,math.cos(a)),vor*math.sin(a)**.62 if a%math.pi>1e-6 else 0.) for a in np.linspace(0,math.pi,n)];V=np.linspace(v0,v1,7);haut(M,[[f.p(u+x,y,w) for x,w in q] for y in V],'putz',farbe,LACK,mitte=f.p(u,(v0+v1)/2,-.5))
    for y in (v0+.55,v0+.95,v1-1.55,v1-.6):M.rohr([f.p(u+x*1.01,y,w+.012) for x,w in q],.055,'lack',GOLD,n=5,extra=BLANK)
    M.flaeche(F(f.p(u,v1,0),f.u,-f.w),Polygon([(x,-w) for x,w in q]).buffer(0),'putz',np.asarray(farbe)*.8,raster=9)
    h=min(.62*b,(v1-v0-3.4)/max(1,sum(glyphe(c,'LiberationSans-Bold')[1]+.10 for c in text)));g=F(f.p(u,(v0+v1)/2-.3,vor+.004),f.v,-f.u);schrift(M,g,text,0,0,h,'lack',GOLD,w=.0,d=.025,extra=BLANK,font='LiberationSans-Bold',weit=.10)
    if hinten:M.kasten(f,u-b/2+.06,u+b/2-.06,v1-3.4,v1-.12,-1.5,.0,'planken',(3.4,3.0,2.4),ohne='Wv',quer=True,teil=2.);M.kasten(f,u-b/2,u+b/2,v1-3.4,v1,-1.56,-1.50,'putz',farbe,ohne='v')
def archiv(M,B,b,t,q,v,teil):
    n=3;y1=EG+n*OG;M.off=(.3,.2)
    for i in range(1,4):f,l=seite(B,b,t,i);wandnetz(M,f,l,-.15,EG,[],'quader',(.85,.80,.74),v[i],raster=1.6);obergeschosse(M,f,l,EG,n,'ziegel',v[i],vorne=i<3)
    for i in (1,3):wandschmuck(M,*seite(B,b,t,i),v[i])
    seitenfront(M,seite(B,b,t,2)[0],[(3.1,6.9),(7.7,11.5)],2,HELIUM,'gold',(.7,2.2),None,.29)
    wandnetz(M,B,b,EG,y1,[],'ziegel',(.6,.5,.5),(),raster=3.,w=-.2);flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,seiten=(1,2,3))
    for u in (-.03,b-.5):M.kasten(B,u,u+.53,-.1,EG-.05,-.36,.14,'quader',(.95,.90,.84),fase=.03,ohne='wv',teil=1.4)
    laden(M,B,.5,b-.5,EG-.02,art=2,farbe=(.15,.085,.045),name='ARCHIV',schrift_=dict(farbe=HELIUM,licht=1.6),tuer=.5,seed=.36,hell=1.3,neonh=.80,felder=5)
    M.kasten(B,-.1,b+.1,EG-.06,EG+.30,-.3,.86,'quader',(1.0,.95,.88),fase=.05,ohne='w',teil=2.)
    BU=[(1.75,'ELEMENTE',(.42,.035,.03),17.2),(2.0,'METALLE',(.03,.075,.24),18.3),(1.6,'GASE',(.03,.20,.13),16.4),(1.95,'KRISTALLE',(.30,.045,.22),17.7),(2.15,'VERSUCHE',(.55,.20,.03),18.8),(1.7,'SALZE',(.05,.20,.26),16.8),(1.95,'ATOME',(.18,.06,.34),18.0),(1.75,'LICHT',(.46,.09,.03),17.3)];x=(b-sum(q[0] for q in BU)-.22*(len(BU)-1))/2
    for i,(br,tx,fa,h) in enumerate(BU):
        buchruecken(M,B,x+br/2,br,EG+.30,h,np.array(fa)*1.5,tx);x+=br
        if i<len(BU)-1:roehre(M,B,[(x+.11,EG+.5),(x+.11,min(h,BU[i+1][3])-1.)],.30,.030,HELIUM);schein(M,B,[[(x+.11,EG+.5),(x+.11,min(h,BU[i+1][3])-1.)]],HELIUM,.10,.8,rand=.5,breit=1.);roehrenlicht(M,B,[[(x+.11,EG+.5),(x+.11,15.)]],.75,HELIUM,.045,ab=4.)
        x+=.22
    # Ausleger: aufgeschlagenes Buch aus Heliumroehren
    L=F(B.p(b-.9,5.7,2.3),B.w,B.v);M.kasten(L,-1.15,1.15,-.85,.85,-.10,.10,'lack',(.03,.028,.035),fase=.03);[M.rohr([L.p(-2.2,y,0),L.p(-1.1,y,0)],.035,'eisen',(.4,.4,.44),n=5) for y in (-.5,.5)]
    for s in (1,-1):
        g=F(L.p(0,0,.10*s),L.u*s,L.v);se=lambda k:[(k*(.06+.88*x),-.42+.16*math.sin(x*3.0)) for x in np.linspace(0,1,8)];ob=lambda k:[(k*(.06+.88*x),.42+.16*math.sin(x*3.0)) for x in np.linspace(0,1,8)]
        Z=[se(k)+ob(k)[::-1]+[se(k)[0]] for k in (-1,1)]
        for z in Z:roehre(M,g,z,.05,.020,HELIUM,enden=False)
        for k in (-1,1):
            for y in (-.14,.08):roehre(M,g,[(k*(.20+.6*x),y+.10*math.sin(x*3.)) for x in np.linspace(0,1,5)],.05,.013,GELB,enden=False)
        schein(M,g,Z,HELIUM,.012,.9);roehrenlicht(M,g,Z,.05,HELIUM,.06)
    lueftung(M,B.p(4,y1,-t+3),1.);antenne(M,B.p(13.5,y1,-t+2.5),4.5);dachkachel(M,B.ab(4.2,y1+3.,-3.2),ORDNUNG['archiv'],2.4,1.6)
# ---------- Leuchtwerk: Ziegelfabrik voller Leuchtroehren; nach Kapitel 2 leuchten die fuenf Boegen der Edelgase auf dem Dach ----------
GASE=(('He',2,HELIUM),('Ne',10,NEON),('Ar',18,ARGON),('Kr',36,KRYPTON),('Xe',54,XENON))
def leuchtwerk(M,B,b,t,q,v,teil):
    y1=13.2;zi=('ziegel2',(.80,.74,.74));M.off=(.4,.1);SF=[(.8,7.0),(11.0,17.2)];FE=[(3.0,4.2),(9.,4.2),(15.,4.2)]
    oe=[Box(a,.45,c,3.7) for a,c in SF]+[Box(7.6,-.2,10.4,3.4)]+[Box(u-w/2,7.0,u+w/2,12.0) for u,w in FE];wandnetz(M,B,b,-.15,y1,oe,*zi,(),raster=1.3)
    for i in range(1,4):f,l=seite(B,b,t,i);obergeschosse(M,f,l,EG,2,'ziegelrot',v[i],vorne=i<3);wandnetz(M,f,l,-.15,EG,[],*zi,v[i],raster=1.7);seitenfront(M,f,[(5.4,9.2),(10.2,14.0)],5,NEON,'helium',(3.2,4.9),1.6,.74) if i==2 else wandschmuck(M,f,l,v[i]);wandnetz(M,f,l,EG+2*OG,y1,[],*zi,v[i],raster=1.7)
    for a,c in SF:                                # Schauraum: hinter dem Glas stehen fertige Roehren
        T=1.5;g=B.ab(0,0,-.10);M.quad(g.p(a,.45,0),g.p(c,.45,0),g.p(c,.45,-T),g.p(a,.45,-T),'lack',(.10,.10,.11));M.quad(g.p(a,.45,-T),g.p(c,.45,-T),g.p(c,3.7,-T),g.p(a,3.7,-T),'lack',(.12,.10,.13),teil=1.);M.quad(g.p(a,.45,0),g.p(a,.45,-T),g.p(a,3.7,-T),g.p(a,3.7,0),'lack',(.12,.10,.13));M.quad(g.p(c,.45,-T),g.p(c,.45,0),g.p(c,3.7,0),g.p(c,3.7,-T),'lack',(.12,.10,.13));M.quad(g.p(a,3.7,-T),g.p(c,3.7,-T),g.p(c,3.7,0),g.p(a,3.7,0),'lack',(.12,.10,.13))
        fa=[HELIUM,NEON,ARGON,XENON,NEON,GRUEN,HELIUM,XENON,ARGON,NEON,GELB,ROSA];k=11
        for i in range(k):
            u=a+(c-a)*(i+.7)/(k+.4);h=3.15-.28*(i%3);w=-.5-.42*(i%2);glasroehre(M,g.p(u,.50,w),g.p(u,h,w),.050,fa[(i+(5 if a>5 else 0))%12],.16,8)
        licht(M,B.p((a+c)/2,1.9,.5),.85,(1.,.32,.34),reich=14.,richt=B.w*.9-B.v*.4,schein=0,weich=.12);M.kasten(B,a-.12,c+.12,.33,.462,-.15,.10,'quader',(.9,.88,.85),fase=.015,ohne='w');M.kasten(B,a-.12,c+.12,3.688,3.95,-.12,.06,'quader',(.9,.88,.85),fase=.015,ohne='w')
        for i in range(4):x=a+(c-a)*i/3;M.kasten(B,x-.04,x+.04,.45,3.7,-.14,-.04,'lack',(.08,.08,.085),ohne='vV')
        M.kasten(B,a,c,2.75,2.82,-.13,-.05,'lack',(.08,.08,.085),ohne='uU')
    loch(M,B,7.6,10.4,-.1,3.4,.5,*zi);scheibe(M,B,7.65,10.35,.05,3.35,-.46,5,1.25,.66);rahmen_(M,B,7.6,9.,.02,3.4,-.46,(.10,.055,.045),br=.13,spr=(1,2),riegel=1.1);rahmen_(M,B,9.,10.4,.02,3.4,-.46,(.10,.055,.045),br=.13,spr=(1,2),riegel=1.1);licht(M,B.p(9.,2.,.6),.5,WARM,reich=12.,richt=B.w*.86-B.v*.5,schein=0)
    M.kasten(B,.2,b-.2,4.35,6.35,-.02,.16,'lack',(.055,.045,.05),fase=.03,ohne='w',teil=2.);blockschrift(M,B,'LEUCHTWERK',b/2,5.35,1.18,NEON,w=.17,d=.16,innen=.075,licht_=1.2);rahmenrohr(M,B,.45,b-.45,4.55,6.15,HELIUM,w=.21,r=.022,ecke=.2,licht_=.4,schein_=.6)
    for u,w in FE:                                # Fabrikfenster mit vielen kleinen Scheiben
        u0,u1=u-w/2,u+w/2;loch(M,B,u0,u1,7.,12.,.34,*zi)
        for y,k in ((7.,0),(9.5,1)):
            for s in (0,1):a=u0+s*w/2;zimmerfenster(M,B,a+.03,a+w/2-.03,y+.03,y+2.47,-.30,y-.2,licht_=int(30+40*((s+k+int(u))%3)))
        rahmen_(M,B,u0,u1,7.,12.,-.30,(.09,.09,.10),br=.07,spr=(6,6));M.kasten(B,u0-.14,u1+.14,6.86,7.012,-.05,.10,'quader',(.95,.93,.9),fase=.015,ohne='w');M.kasten(B,u0-.16,u1+.16,11.988,12.3,-.03,.05,'quader',(.95,.93,.9),fase=.015,ohne='w')
    for u in (.35,6.,12.,17.65):M.kasten(B,u-.30,u+.30,6.4,y1+.5,-.05,.20,*zi,fase=.03,ohne='wv',teil=1.6)
    flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,'quader',(.85,.82,.80),1.0,.10)
    R=teil('leuchtdach',31);R.off=(0,0)
    for i,(sy,Z,fa) in enumerate(GASE):           # fuenf grosse Boegen aus Leuchtroehren mit dem Elementschild
        u=2.2+i*3.4;h=(4.2,5.8,7.4,5.8,4.2)[i];g=B.ab(u,y1+.9,-1.3);z=[(-1.0,0)]+[(-1.0,h-1.0)]+[(math.cos(a)*1.0,h-1.0+math.sin(a)) for a in np.linspace(math.pi,0,13)[1:-1]]+[(1.0,h-1.0),(1.0,0)]
        with gruppe(R,2):
            for d,r in ((1.,.115),(.62,.075)):R.rohr([g.p(x*d,y if y<=h-1.0 else h-1.0+(y-h+1.0)*d,0) for x,y in z],r,'putz',fa,n=9,extra=ROEHRE)
            schein(R,g,[z],fa,-.25,.9,rand=1.1,breit=1.9);[licht(R,g.p(0,y,1.2),1.3,fa,reich=30.,richt=B.w,schein=0,weich=.05) for y in (h*.35,h*.75)]
            R.kasten(g,-.78,.78,.42,1.98,.16,.30,'lack',(.05,.05,.06),fase=.03);elementkachel(R,g,0,1.20,1.40,Z,w=.304)
        for s in (-1,-.62,.62,1):R.dreh(g.p(s,-1.0,0),[(.17 if abs(s)==1 else .12,0),(.17 if abs(s)==1 else .12,1.05),(.09,1.15)],10,'lack',(.10,.10,.11),extra=LACK)
        R.balken(g.p(0,-1.0,-.35),g.p(0,h-.4,-.35),.10,.10,layer='eisen',tint=(.42,.42,.46),fase=0);R.balken(g.p(0,h-1.2,-.4),g.p(0,-1.0,-3.2),.08,.08,layer='eisen',tint=(.42,.42,.46),fase=0)
    werke.fabrikschlot(M,*B.p(b-2.6,y1-1.,-t+3.),9.,.75,False);rauch(B.p(b-2.6,y1+8.2,-t+3.),9.,.6,3.,11.,.25,.30,'immer',6);lueftung(M,B.p(4.,y1,-t+3.),1.2);dachkachel(M,B.ab(3.,y1,-5.4),ORDNUNG['leuchtwerk'],2.4,1.4)
# ---------- Elektroladen zum Hineingehen: vorn Handys, Lampen, Fernseher; hinten die Schreibwarenecke ----------
def regal(M,f,b,h,t,faecher,tint=(.30,.31,.34),layer='lack'):
    for u in (-b/2,b/2-.035):M.kasten(f,u,u+.035,0,h,0,t,layer,tint,ohne='wv')
    for y in faecher:M.kasten(f,-b/2+.035,b/2-.035,y-.03,y,0,t,layer,np.asarray(tint)*1.15,ohne='wuU')
    M.quad(f.p(-b/2,0,.006),f.p(b/2,0,.006),f.p(b/2,h,.006),f.p(-b/2,h,.006),layer,np.asarray(tint)*.8)
def handy(M,f,farbe,an_=True):                    # liegt in der Ebene f (u quer, v laengs, w = oben)
    M.kasten(f,-.037,.037,-.076,.076,0,.009,'lack',farbe,fase=.003,extra=LACK)
    if an_:
        with gruppe(M,0,1/8):M.add([f.p(-.032,-.069,.0095),f.p(.032,-.069,.0095),f.p(.032,.069,.0095),f.p(-.032,.069,.0095)],f.w,[(0,0),(1,0),(1,1),(0,1)],[0,1,2,0,2,3],'putz',(.7,.9,1.1),SCHIRM)
def gluehbirne(M,o,s=1.,an_=True):                # klassische Birne mit Schraubsockel, o = Unterkante des Sockels
    o=np.asarray(o,float);M.dreh(o,[(0,0),(.007*s,.002*s),(.013*s,.008*s),(.0135*s,.030*s)],12,'lack',(1.3,1.0,.5),extra=BLANK);M.dreh(o,[(.0135*s,.030*s),(.016*s,.040*s),(.030*s,.066*s),(.0305*s,.082*s),(.022*s,.102*s),(0,.112*s)],14,'putz',(1.,.62,.26),extra=LAMPE if an_ else LACK)
def bleistift(M,a,b,r,farbe=(1.5,.75,.08)):       # sechseckig, mit Spitze und Radiergummi
    a,b=np.asarray(a,float),np.asarray(b,float);d=ein(b-a);L=np.linalg.norm(b-a);M.dreh(a,[(0,0),(r*.92,.0),(r*.92,L*.045)],6,'putz',(1.6,.45,.42),achse=d,glatt=False);M.dreh(a,[(r*1.02,L*.045),(r*1.02,L*.085)],6,'lack',(1.6,1.5,1.2),achse=d,extra=BLANK,glatt=False);M.dreh(a,[(r,L*.085),(r,L*.86)],6,'putz',farbe,achse=d,extra=LACK,glatt=False);M.dreh(a,[(r,L*.86),(r*.30,L*.965)],6,'planken',(2.6,2.0,1.35),achse=d,glatt=False);M.dreh(a,[(r*.30,L*.965),(0,L)],6,'putz',(.06,.06,.065),achse=d,glatt=False)
def fernseher(M,f,b,h,programm,farbe=(.16,.10,.06)):     # Roehrenfernseher auf Fuessen, Front in der Ebene f
    M.kasten(f,-b/2,b/2,.04,.04+h,-b*.62,0,'lack',farbe,fase=.025,extra=LACK);bildschirm(M,f,-b/2+.05,b/2-.17*b-.03,.09,h-.01,programm,(1.,1.,1.),w=.012,rand=.02,tief=.012)
    for y in (.72,.50):M.dreh(f.p(b/2-.085*b,.04+h*y,0),[(.030,0),(.026,.02),(0,.022)],10,'lack',(1.2,1.1,.9),achse=f.w,extra=BLANK)
    [M.kasten(f,b/2-.15*b,b/2-.03*b,.09+i*.03,.10+i*.03,0,.006,'lack',(.35,.30,.22),ohne='w') for i in range(4)];M.rohr([f.p(0,.04+h,-b*.3),f.p(-.20,.34+h,-b*.3)],.005,'eisen',(1.5,1.5,1.5),n=4,extra=BLANK);M.rohr([f.p(0,.04+h,-b*.3),f.p(.22,.30+h,-b*.3)],.005,'eisen',(1.5,1.5,1.5),n=4,extra=BLANK)
def elektroladen(M,B,b,t,q,v,teil):
    n=3;y1=EG+n*OG;M.off=(.1,.8);di=.35;h=3.45;tu=2.75;tw=1.7;fa=(.05,.10,.12)
    for i in range(4):f,l=seite(B,b,t,i);obergeschosse(M,f,l,EG,n,'gruen',v[i],vorne=i<3,balkon=((1,1),) if i==0 else ());i and wandnetz(M,f,l,-.15,EG,[Box(1.6,.75,8.4,2.95)] if i==1 else [],'granit',(1.2,1.2,1.25),v[i],raster=1.4);i>1 and wandschmuck(M,f,l,v[i])
    flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,'beton');lueftung(M,B.p(3.,y1,-6.5),.9);antenne(M,B.p(7.8,y1,-7.4),5.);dachkachel(M,B.ab(b/2,y1,-1.),ORDNUNG['elektroladen'],2.4,1.1)
    # Front: Schaufenster links und rechts der offenen Tuer
    M.kasten(B,.012,b-.012,h-.12,EG-.05,-di,.12,'lack',fa,fase=.02,teil=1.6);M.kasten(B,-.04,b+.04,EG-.12,EG+.10,-.1,.2,'quader',(.9,.9,.92),fase=.02,ohne='w',teil=2.);[M.kasten(B,u0,u1,-.1,h-.1,-di,.06,'granit',(1.2,1.2,1.25),fase=.02,ohne='v',teil=1.3) for u0,u1 in ((-.03,.4),(b-.4,b+.03))]
    for a,c in ((.4,tu-tw/2),(tu+tw/2,b-.4)):
        M.kasten(B,a,c,-.1,.55,-di,.04,'lack',np.array(fa)*.9,fase=.015,ohne='v',teil=1.3);k=max(1,round((c-a)/1.9))
        for i in range(k+1):x=a+(c-a)*i/k;M.kasten(B,x-.045,x+.045,.55,h-.12,-.20,-.05,'lack',fa,ohne='vV')
        M.kasten(B,a,c,2.6,2.67,-.18,-.07,'lack',fa)
    M.kasten(B,tu-tw/2,tu+tw/2,-.1,.028,-di-.1,.25,'granit',(1.3,1.3,1.3),fase=.008,ohne='v');[M.kasten(B,u-.05,u+.05,0,h-.12,-.26,.0,'lack',fa,ohne='vV') for u in (tu-tw/2,tu+tw/2)]
    g=F(B.p(tu-tw/2+.03,0,-.22),-B.w*.94+B.u*.34,B.v);rahmen_(M,g,0,.80,.03,2.5,0,(.06,.11,.13),br=.09,d=.05);rahmen_(M,F(g.p(.80,0,-.0),-g.u,g.v),.01,.79,.04,2.49,0,(.06,.11,.13),br=.09,d=.05);M.rohr([g.p(.70,.9,.09),g.p(.70,1.5,.09)],.018,'eisen',(1.9,1.8,1.6),n=6,extra=BLANK)
    neonschrift(M,B,'ELEKTRO',b/2-1.35,(h+EG)/2-.10,.62,NATRIUM,w=.24,hinten=.135,licht_=1.2);neonschrift(M,B,'+ PAPIER',b/2+2.75,(h+EG)/2-.10,.36,GRUEN,w=.24,hinten=.135)
    # Innenraum
    I0,I1,T0,T1=.3,b-.3,di,t-.35;bo=.03;wd=('putz',(.86,.80,.70));R=B.ab(I0,0,-T0);bi,ti=I1-I0,T1-T0
    M.quad(R.p(0,bo,0),R.p(bi,bo,0),R.p(bi,bo,-ti),R.p(0,bo,-ti),'platten',(1.9,1.75,1.6),teil=.8);M.quad(R.p(0,h,-ti),R.p(bi,h,-ti),R.p(bi,h,0),R.p(0,h,0),'putz',(1.1,1.08,1.02),teil=.9);M.flaeche(R.ab(0,0,-ti),Box(0,bo,bi,h),*wd,raster=.8);M.flaeche(F(R.p(bi,0,-ti),R.w,R.v),Box(0,bo,ti,h).difference(Box(t-T0-8.4,.75,t-T0-1.6,2.95)),*wd,raster=.8)
    M.flaeche(F(R.p(0,0,0),-R.w,R.v),Box(0,bo,ti,h),*wd,raster=.8);g=seite(B,b,t,1)[0];M.leibung(g,Box(1.6,.75,8.4,2.95),0,-(b-I1),'lack',fa);M.kasten(g,1.5,8.5,.66,.76,-.32,.10,'granit',(1.2,1.2,1.25),fase=.012);[M.kasten(g,x-.04,x+.04,.76,2.95,-.20,-.10,'lack',fa,ohne='vV') for x in (1.62,3.3,5.,6.7,8.38)];M.kasten(g,1.6,8.4,2.42,2.48,-.19,-.11,'lack',fa)
    for x0,x1,z in ((1.2,1.5,0),(4.2,4.5,0),(7.2,7.5,0)):
        for w in (-1.6,-4.4,-7.2):o=R.ab(0,0,w);M.kasten(o,x0,x1+.0,h-.09,h-.02,-.6,.6,'lack',(.8,.8,.8),ohne='V');M.quad(o.p(x0+.03,h-.092,-.57),o.p(x1-.03,h-.092,-.57),o.p(x1-.03,h-.092,.57),o.p(x0+.03,h-.092,.57),'putz',(.80,.86,.95),extra=LEUCHT);licht(M,o.p((x0+x1)/2,h-.35,0),.26,(1.,.90,.78),reich=9.,schein=0,frei=.25)
    # Seite mit Fenster zur Weststrasse (rechts vom Eingang gesehen): Fernsehwand gegenueber
    sr=F(R.p(bi,0,-ti),R.w,R.v);sl=F(R.p(0,0,0),-R.w,R.v);hi=R.ab(0,0,-ti);r=M.rng
    f=sl.ab(3.1,0,.02);regal(M,f,4.2,2.75,.52,(.42,1.12,1.86,2.72),(.20,.21,.23))
    for i,(u,y,w_,p) in enumerate(((-1.55,.42,.80,0),(-.55,.42,.72,2),(.42,.42,.80,1),(1.45,.42,.86,0),(-1.5,1.12,.86,1),(-.45,1.12,.80,0),(.55,1.12,.72,2),(1.5,1.12,.78,1),(-1.5,1.86,.72,2),(-.55,1.86,.80,1),(.5,1.86,.86,0),(1.52,1.86,.74,2))):fernseher(M,f.ab(u,y,.50),w_*.86,.50,p,((.16,.09,.05),(.05,.05,.055),(.42,.06,.04),(.55,.52,.46))[i%4])
    licht(M,f.p(0,1.5,1.1),.35,(.62,.78,1.),reich=7.,richt=f.w,schein=0)
    f=sl.ab(7.2,0,.02);regal(M,f,2.6,2.75,.42,(.42,.98,1.54,2.10,2.72),(.20,.21,.23))                              # Radios, Kassetten, Kabel
    for y in (.42,.98,1.54,2.10):
        for u in np.arange(-1.1,1.15,.44):
            c=((.55,.05,.03),(.05,.22,.30),(.60,.55,.42),(.06,.06,.065),(.45,.22,.03))[int(r.integers(5))];w_,h_=r.uniform(.26,.38),r.uniform(.18,.30);k=f.ab(u,y,.12);M.kasten(k,-w_/2,w_/2,0,h_,0,.24,'lack',c,fase=.012,extra=LACK);M.dreh(k.p(-w_*.22,h_*.5,.24),[(h_*.34,0),(h_*.30,.006),(0,.004)],12,'lack',(.10,.10,.10),achse=k.w);M.kasten(k,.03,w_/2-.03,h_*.55,h_*.8,.24,.246,'putz',(.9,.75,.4),ohne='w');M.dreh(k.p(w_*.25,h_*.28,.24),[(.022,0),(.018,.014),(0,.016)],8,'lack',(1.3,1.3,1.2),achse=k.w,extra=BLANK)
    # Tisch mit Handys und Akku (Alltagsfund handy), Tisch mit Gluehbirnen (gluehbirne)
    def tisch_(x,z,b_,t_,h_,farbe):f=rahmen(x,pl.BODEN+bo,z,180);M.kasten(f,-b_/2,b_/2,h_-.05,h_,-t_/2,t_/2,'lack',farbe,fase=.012,extra=LACK);M.kasten(f,-b_/2+.06,b_/2-.06,0,h_-.05,-t_/2+.06,t_/2-.06,'lack',np.asarray(farbe)*.45,ohne='vV');return f.ab(0,h_,0)
    f=tisch_(-29.,9.,1.7,.95,.92,(1.5,1.5,1.45))
    for i in range(5):
        for j in range(2):g=f.ab(-.66+i*.33,.0,-.22+j*.36);M.kasten(g,-.06,.06,0,.05,-.05,.05,'lack',(.12,.12,.13),fase=.004);k=F(g.p(0,.055,.0),g.u,ein(g.v*.55-g.w*.84));handy(M,k,((.05,.05,.055),(.55,.05,.05),(.75,.72,.66),(.05,.16,.40),(.40,.30,.08))[(i+j*2)%5])
    g=f.ab(0,0,.36);M.kasten(g,-.22,.22,0,.012,-.07,.07,'lack',(.35,.36,.38),fase=.002);handy(M,F(g.p(-.10,.012,0),g.u,-g.w),(.05,.05,.055),False);M.kasten(g,.05,.13,.012,.024,-.05,.05,'lack',(.10,.30,.62),fase=.003,extra=LACK);plakat(M,rahmen(-29.02,pl.BODEN+bo,9.,180).ab(0,.30,.40),-.28,.28,0,.50,'lithium',w=.02,leucht=.7);ALLTAG['handy']=g.p(.06,.03,0)
    f=tisch_(-29.,12.,1.7,.95,.92,(1.5,1.5,1.45))
    for i,(u,w,s) in enumerate(((-.62,-.2,1.5),(-.36,.1,1.2),(.36,.1,1.2),(.62,-.2,1.5),(-.12,-.30,1.),(.14,-.30,1.))):M.dreh(f.p(u,0,w),[(.05,0),(.05,.03),(.022,.05),(.022,.09)],12,'lack',(.12,.12,.13));gluehbirne(M,f.p(u,.08,w),s);licht(M,f.p(u,.30,w),.035,WARM,reich=3.,schein=.22)
    M.dreh(f.p(0,0,.16),[(.10,0),(.10,.04),(.05,.07),(.05,.12)],16,'lack',MESSING,extra=BLANK);gluehbirne(M,f.p(0,.11,.16),3.4);licht(M,f.p(0,.60,.16),.10,WARM,reich=5.,schein=.7);ALLTAG['gluehbirne']=f.p(0,.32,.16)
    for i in range(6):M.kasten(f,-.70+i*.10,-.62+i*.10,0,.10,.30,.38,'putz',((1.4,.9,.1),(1.3,.2,.1),(.2,.5,1.))[i%3],fase=.004)
    # Kasse links hinter dem Eingang
    f=rahmen(-30.2,pl.BODEN+bo,14.6,180);M.kasten(f,-.55,.55,0,.98,-1.3,.35,'lack',(.10,.17,.19),fase=.02,ohne='v');M.kasten(f,-.60,.60,.98,1.02,-1.35,.40,'lack',(1.2,1.15,1.05),fase=.01,extra=LACK);g=f.ab(-.12,1.02,-.45);M.kasten(g,-.22,.22,0,.12,-.22,.22,'lack',(.42,.40,.36),fase=.01,extra=LACK);k=F(g.p(0,.12,.05),g.u,ein(g.v+g.w*-.5));M.kasten(k,-.20,.20,0,.22,-.03,.03,'lack',(.42,.40,.36),fase=.01);bildschirm(M,k,-.12,.12,.12,.20,4,(.2,1.,.4),w=.045,rand=.01,tief=.003);[M.kasten(g,-.17+i*.08,-.11+i*.08,.12,.135,.08+j*.06,.12+j*.06,'putz',(1.6,1.5,1.3) if (i+j)%4 else (1.4,.2,.1)) for i in range(5) for j in range(2)]
    # Schreibwarenecke (bleistift): Regal an der Rueckwand, Tisch mit Bleistiften, Riesenbleistift an der Wand
    f=F(R.p(0,0,-ti),R.u,R.v).ab(2.3,0,.02);regal(M,f,3.9,2.45,.36,(.40,.88,1.36,1.84,2.42),(.62,.42,.25),'planken')
    for y in (.40,.88,1.36,1.84):
        u=-1.85
        while u<1.7:
            a_=r.random();w_=r.uniform(.028,.06) if a_<.55 else r.uniform(.14,.26);h_=r.uniform(.22,.33) if a_<.55 else r.uniform(.06,.18);c=((.62,.06,.04),(.05,.22,.42),(.70,.50,.06),(.06,.30,.14),(.75,.70,.60),(.35,.08,.30))[int(r.integers(6))];M.kasten(f,u,u+w_,y,y+h_,.06,.30,'putz',c,ohne='wv');u+=w_+r.uniform(.004,.03)
    bleistift(M,R.p(.6,2.72,-ti+.14),R.p(4.2,2.92,-ti+.14),.13);plakat(M,R.ab(0,0,-ti),5.0,6.5,1.05,2.95,'carbon',w=.012,leucht=.8)
    f=tisch_(-33.,15.,1.3,.8,.86,(1.0,.72,.45));M.dreh(f.p(-.35,0,0),[(.075,0),(.075,.16),(.068,.16),(.068,.02)],14,'lack',(.10,.35,.45),extra=LACK);[bleistift(M,f.p(-.35+math.cos(a)*.025,.26+.03*(i%3),math.sin(a)*.025),f.p(-.35+math.cos(a)*.055,.09+.24+.05*(i%3),math.sin(a)*.055),.0042,((1.5,.75,.08),(1.3,.10,.06),(.08,.35,.9),(.1,.6,.2))[i%4]) for i,a in enumerate(np.linspace(0,5.6,9))]
    for i in range(3):M.kasten(f.ab(.05+i*.02,.0,-.12),-.12,.12,i*.014,i*.014+.012,-.09,.09,'putz',((1.7,1.65,1.5),(.9,.12,.08),(.1,.3,.55))[i],fase=.002)
    bleistift(M,f.p(.12,.055,.16),f.p(.52,.012,.24),.012);g=F(f.p(.30,.012,-.05),f.u,-f.w);M.kasten(g,-.20,.20,-.14,.14,-.010,.0,'putz',(1.9,1.88,1.8));[M.rohr([g.p(-.15+.1*i,-.05+.03*math.sin(i*2.),.003),g.p(-.10+.1*i,.04,.003),g.p(-.06+.1*i,-.05,.003)],.0025,'putz',(.05,.05,.055),n=3) for i in range(3)];ALLTAG['bleistift']=f.p(.30,.05,.18)
    licht(M,rahmen(-33.,pl.BODEN+2.1,14.6,180).p(0,0,0),.22,WARM,reich=6.,schein=0,frei=.2)
# ---------- Atomschmiede: dunkle Halle mit gluehendem Ring im Tor, zwei Spulentuerme, auf dem Dach die Stuetze fuer das grosse Atommodell ----------
SCHMIEDE=(1.0,.26,.03)
def atomschmiede(M,B,b,t,q,v,teil):
    y1=13.;m=b/2;wd=('rippen',(1.0,.96,1.0));M.off=(0,0);tb,th,tt=8.4,5.2,5.0;FE=[(2.9,2.0),(6.0,2.0),(m,2.0),(16.0,2.0),(19.1,2.0)]
    wandnetz(M,B,b,-.15,y1,[Box(m-tb/2,-.2,m+tb/2,th)]+[Box(u-w/2,8.5,u+w/2,12.) for u,w in FE],*wd,(),raster=1.6)
    for i in range(1,4):
        f,l=seite(B,b,t,i);X=[l*(k+.5)/4 for k in range(4)];wandnetz(M,f,l,-.15,y1,[Box(x-1.2,7.2,x+1.2,11.6) for x in X],*wd,v[i],raster=2.)
        for x in X:loch(M,f,x-1.2,x+1.2,7.2,11.6,.3,'lack',(.1,.1,.11));[zimmerfenster(M,f,x-1.17,x+1.17,y,y+2.2,-.28,y-.4,licht_=20+int(x*7)%60) for y in (7.2,9.4)];rahmen_(M,f,x-1.2,x+1.2,7.2,11.6,-.28,(.10,.10,.11),br=.07,spr=(3,4))
        M.kasten(f,-.05,l+.05,-.1,1.0,-.02,.10,'beton',(.62,.62,.66),fase=.03,ohne='wv',teil=2.2)
    for u0,u1 in ((-.05,m-tb/2-.5),(m+tb/2+.5,b+.05)):M.kasten(B,u0,u1,-.1,1.0,-.02,.12,'beton',(.62,.62,.66),fase=.03,ohne='wv',teil=2.2)
    for u,w in FE:
        loch(M,B,u-w/2,u+w/2,8.5,12.,.3,'lack',(.1,.09,.09));M.quad(B.p(u-w/2,8.5,-.26),B.p(u+w/2,8.5,-.26),B.p(u+w/2,12.,-.26),B.p(u-w/2,12.,-.26),'putz',np.array(SCHMIEDE)*.34,extra=LEUCHT,teil=1.);rahmen_(M,B,u-w/2,u+w/2,8.5,12.,-.24,(.08,.08,.085),br=.08,spr=(3,5));licht(M,B.p(u,10.2,.6),.42,SCHMIEDE,reich=12.,richt=B.w,schein=0)
    # Torrahmen aus Stahl, dahinter die Schmiede
    M.kasten(B,m-tb/2-.55,m-tb/2,-.1,th+.6,-.5,.35,'lack',(.30,.30,.33),fase=.04,ohne='v',teil=1.6,extra=LACK);M.kasten(B,m+tb/2,m+tb/2+.55,-.1,th+.6,-.5,.35,'lack',(.30,.30,.33),fase=.04,ohne='v',teil=1.6,extra=LACK);M.kasten(B,m-tb/2-.565,m+tb/2+.565,th,th+.75,-.515,.40,'lack',(.30,.30,.33),fase=.04,teil=1.6,extra=LACK)
    for i in range(14):x=m-tb/2-.4+i*(tb+.8)/13;M.kasten(B,x-.22,x+.12,th+.14,th+.30,.40,.412,'putz',(1.5,.95,.05) if i%2 else (.05,.05,.055),ohne='w')
    R=B.ab(m-tb/2,0,-.50);tt-=.48;dk=('lack',(.16,.16,.18));M.quad(R.p(0,.02,.6),R.p(tb,.02,.6),R.p(tb,.02,-tt),R.p(0,.02,-tt),'riffel',(1.3,1.3,1.4),teil=.9);M.quad(R.p(0,th,-tt),R.p(tb,th,-tt),R.p(tb,th,0),R.p(0,th,0),*dk,teil=1.);M.quad(R.p(0,0,-tt),R.p(tb,0,-tt),R.p(tb,th,-tt),R.p(0,th,-tt),*dk,teil=.9);M.quad(R.p(0,0,0),R.p(0,0,-tt),R.p(0,th,-tt),R.p(0,th,0),*dk,teil=.9);M.quad(R.p(tb,0,-tt),R.p(tb,0,0),R.p(tb,th,0),R.p(tb,th,-tt),*dk,teil=.9)
    c=R.p(tb/2,2.65,-2.5);x,z=B.u,B.v                  # stehender Ring aus gluehendem Plasma, gefasst von Kupferspulen
    M.rohr(ringlinie(c,x,z,1.75,40),.20,'putz',(1.,.36,.10),n=10,extra=GEFAESS)
    for a in np.linspace(0,2*math.pi,12,endpoint=False):o=c+x*(1.75*math.cos(a))+z*(1.75*math.sin(a));ta=-x*math.sin(a)+z*math.cos(a);M.dreh(o-ta*.13,[(.25,0),(.40,.0),(.40,.26),(.25,.26)],12,'lack',(1.15,.52,.24),achse=ta,extra=BLANK)
    for s in (-1,1):M.kasten(F(c+x*s*2.45,B.u,B.v),-.35,.35,-2.63,.9,-.5,.5,'lack',(.34,.35,.38),fase=.04,ohne='v',extra=LACK)
    kugel(M,c,.34,(1.,.62,.30),'putz',LAMPE,10);[licht(M,c+B.w*w,s,SCHMIEDE,reich=22.,richt=B.w,schein=0,weich=.10,frei=.2) for w,s in ((1.2,1.3),(3.6,2.0))];licht(M,c,.02,SCHMIEDE,schein=2.6,reich=3.)
    f=R.ab(tb/2-2.6,0,-.6);M.kasten(f,-.28,.28,0,.55,-.28,.28,'planken',(1.1,.9,.8),fase=.02,ohne='v');bauamboss(M,F(f.p(0,.55,0),B.u,B.v));M.kasten(f,-.20,.12,.985,1.05,-.07,.07,'putz',(1.,.30,.04),extra=LEUCHT)
    for u in (1.0,tb-1.0):M.dreh(R.p(u,0,.75),[(.09,0),(.03,.03),(.03,.92),(.05,.95),(0,1.0)],10,'lack',(1.4,.9,.05),extra=LACK)
    M.rohr([R.p(1.0+(tb-2.)*i/12,.90-.30*math.sin(math.pi*i/12),.75) for i in range(13)],.022,'eisen',(.8,.8,.85),n=5)
    M.kasten(B,m-7.2,m+7.2,6.35,8.05,-.02,.18,'lack',(.05,.045,.05),fase=.03,ohne='w',teil=2.2);blockschrift(M,B,'ATOMSCHMIEDE',m,7.2,1.05,(1.,.30,.03),w=.19,d=.16,innen=.075,licht_=1.4)
    for u in (1.7,b-1.7):                         # Spulentuerme
        o=B.p(u,y1,-1.9);M.dreh(o,[(1.15,0),(1.15,.35),(.62,.5),(.62,6.6),(.8,6.7)],16,'lack',(.24,.24,.27),umf=5);[M.dreh(o+v3(0,.9+k*.62,0),[(.62,0),(1.0,.04),(1.05,.17),(1.0,.30),(.62,.34)],18,'lack',(1.1,.48,.22),extra=BLANK) for k in range(9)]
        for k in range(8):ringroehre(M,o+v3(0,1.38+k*.62,0),.98,.042,SCHMIEDE,n=20)
        M.dreh(o+v3(0,6.7,0),[(.2,0),(.85,.25),(1.05,.8),(.85,1.35),(.2,1.6),(0,1.6)],18,'lack',(1.1,.52,.26),extra=BLANK);licht(M,o+v3(0,3.6,0)+B.w*1.6,1.4,SCHMIEDE,reich=20.,richt=B.w,schein=0)
    flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,'beton',(.55,.55,.60),1.0,.10);A=pl.ATOM;o=v3(A['x'],pl.BODEN+y1,A['z']);k=A['y']-1.5-pl.BODEN-y1      # Dreibein fuer das Atommodell (src/atom.js)
    for a in (.5,2.6,4.7):M.rohr([o+v3(math.cos(a)*3.6,0,math.sin(a)*3.6),o+v3(0,k*.78,0)],[.16,.10],'eisen',(.62,.62,.68),n=8);M.dreh(o+v3(math.cos(a)*3.6,0,math.sin(a)*3.6),[(.45,0),(.45,.2),(.2,.3)],10,'beton',(.7,.7,.74))
    M.dreh(o,[(.5,0),(.5,.3),(.17,.6),(.17,k-.4),(.5,k-.1),(.5,k)],14,'eisen',(.70,.70,.76));INFO['atom']=dict(A);dachkachel(M,B.ab(m+6.4,y1,-1.2),ORDNUNG['atomschmiede'],2.2,1.1);k=A['y']-A['r']-.35-pl.BODEN-y1-1.4;q=B.ab(m,y1,-1.55)      # Gestell fuer die Kachel mit dem Zeichen des Atoms
    for u in (-.9,.9):M.rohr([q.p(u,0,0),q.p(u,k+2.2,0)],.07,'eisen',(.6,.6,.66),n=6);M.rohr([q.p(u,0,-1.6),q.p(u,k+1.2,0)],.045,'eisen',(.6,.6,.66),n=5)
def bauamboss(M,f,s=1.):                         # u laengs, Oberkante bei .42
    M.kasten(f,-.18,.18,0,.10,-.14,.14,'lack',(.30,.30,.32),fase=.02);M.kasten(f,-.10,.10,.10,.24,-.08,.08,'lack',(.30,.30,.32),ohne='vV');M.kasten(f,-.24,.22,.24,.42,-.10,.10,'lack',(.50,.50,.53),fase=.012,extra=BLANK);M.dreh(f.p(.22,.345,0),[(.075,0),(.055,.14),(.0,.30)],10,'lack',(.50,.50,.53),achse=f.u,extra=BLANK)
# ---------- Kernlabor: runde Halle mit Kuppel und gruenem Leuchtschirm, davor ein flacher Eingang ----------
def kernlabor(M,B,b,t,q,v,teil):
    h0=4.8;m=b/2;we=('kacheln',(.72,.76,.80));M.off=(0,0);r=7.2;w0=-r-.9
    for i in range(4):
        f,l=seite(B,b,t,i);X=[] if i==0 else [l*(k+.5)/4 for k in range(4)];wandnetz(M,f,l,-.15,h0,[Box(x-1.3,1.2,x+1.3,3.2) for x in X] or [Box(.8,.9,6.4,3.4),Box(m-2.0,-.2,m+2.0,3.5),Box(b-6.4,.9,b-.8,3.4)],*we,v[i],raster=1.6);M.kasten(f,*ecke(i,l,-.2,.16),h0-.35,h0+.35,-.2,.16,'lack',(.30,.33,.38),fase=.03,ohne='w',teil=2.2,extra=LACK)
        for x in X:loch(M,f,x-1.3,x+1.3,1.2,3.2,.25,'lack',(.1,.1,.11));zimmerfenster(M,f,x-1.27,x+1.27,1.23,3.17,-.23,.3);rahmen_(M,f,x-1.3,x+1.3,1.2,3.2,-.23,(.10,.11,.12),spr=(3,1))
    for u0,u1,s in ((.8,6.4,.21),(b-6.4,b-.8,.58)):loch(M,B,u0,u1,.9,3.4,.25,'lack',(.1,.1,.11));scheibe(M,B,u0+.03,u1-.03,.93,3.37,-.23,6,1.1,s);rahmen_(M,B,u0,u1,.9,3.4,-.23,(.10,.11,.12),spr=(4,1));licht(M,B.p((u0+u1)/2,1.9,.6),.45,(.7,1.,.86),reich=12.,richt=B.w*.86-B.v*.4,schein=0)
    loch(M,B,m-2.,m+2.,-.05,3.5,.8,'lack',(.12,.13,.15));scheibe(M,B,m-1.95,m+1.95,.05,3.45,-.76,6,1.3,.83);g=B.ab(0,0,-.76);[rahmen_(M,g,m-2.+k,m-1.+k,.02,3.5 if k in(0,3) else 2.5,0,(.16,.17,.19),br=.09) for k in range(4)];licht(M,B.p(m,2.2,.4),.6,(.75,1.,.9),reich=14.,richt=B.w*.86-B.v*.4,schein=0)
    vordach(M,B,m-3.2,m+3.2,3.62,1.9,(.16,.18,.21),GRUEN);neonschrift(M,B.ab(0,0,1.92),'KERNLABOR',m,4.55,.78,GRUEN,w=.06,hinten=.0,schein_=0,licht_=1.3);[M.rohr([B.p(m+x,3.84,1.95),B.p(m+x,4.95,1.95)],.018,'eisen',(.4,.4,.44),n=4) for x in np.linspace(-3.1,3.1,9)];schein(M,B.ab(0,0,1.92),zuege('KERNLABOR',m,4.55,.78),GRUEN,-.03,.9,breit=1.2)
    flachdach(M,B,b,t,h0);c=B.p(m,h0,w0);n=48
    M.dreh(c,[(r,0),(r,4.4)],n,'kacheln',(.80,.84,.90),umf=round(2*math.pi*r/1.6)*1.6)
    for a in np.linspace(0,2*math.pi,20,endpoint=False):
        d=v3(math.cos(a),0,math.sin(a))
        if d@B.w>.78:continue
        f=F(c+d*(r+.03),np.cross(v3(0,1,0),d),(0,1,0));M.quad(f.p(-.35,.9,0),f.p(.35,.9,0),f.p(.35,3.5,0),f.p(-.35,3.5,0),'putz',np.array(GRUEN)*.16,extra=LEUCHT);rahmen_(M,f,-.42,.42,.82,3.58,0,(.10,.11,.12),br=.08,spr=(1,3))
    M.dreh(c+v3(0,4.4,0),[(r-.05,0),(r+.45,0),(r+.45,.4),(r+.1,.55),(r,.6)],n,'lack',(.36,.40,.46),extra=LACK,umf=40);M.dreh(c+v3(0,5.0,0),[(r*math.cos(a),3.6*math.sin(a)) for a in np.linspace(0,1.5,12)],n,'riffel',(1.5,1.7,1.9),umf=28)
    for a in np.linspace(0,2*math.pi,12,endpoint=False):M.rohr([c+v3(math.cos(a)*(r+.03)*math.cos(e),5.0+3.66*math.sin(e),math.sin(a)*(r+.03)*math.cos(e)) for e in np.linspace(0,1.45,8)],.06,'lack',(.5,.55,.62),n=5,extra=BLANK)
    ringroehre(M,c+v3(0,4.62,0),r+.52,.05,XENON,n=56);ringroehre(M,c+v3(0,.32,0),r+.10,.04,GRUEN,n=56);[licht(M,c+v3(math.cos(a)*(r+1.4),4.4,math.sin(a)*(r+1.4)),.42,XENON,reich=14.,schein=0) for a in np.linspace(0,2*math.pi,10,endpoint=False)]
    # grosser runder Leuchtschirm ueber dem Eingang: blitzt nach Kapitel 4
    s=B.ab(m,h0+2.55,w0+r+.62);R=2.35;M.dreh(s.p(0,0,-1.7),[(R+.42,0),(R+.42,1.55),(R+.30,1.72),(R+.02,1.72),(R-.02,1.60)],36,'lack',(.30,.33,.38),achse=s.w,extra=LACK,umf=16)
    with gruppe(M,4,3/8):A_n=np.linspace(0,2*math.pi,40,endpoint=False);M.add([s.p(0,0,-.10)]+[s.p(R*math.cos(a),R*math.sin(a),-.10) for a in A_n],s.w,[(.5,.5)]+[(.5+.5*math.cos(a),.5+.5*math.sin(a)) for a in A_n],sum([[0,i+1,(i+1)%40+1] for i in range(40)],[]),'putz',(.16,1.,.34),SCHIRM);licht(M,s.p(0,0,1.),3.2,GRUEN,reich=34.,richt=s.w,schein=0,weich=.05);licht(M,s.p(0,0,.2),.03,GRUEN,schein=4.6,reich=3.)
    for a in np.linspace(0,2*math.pi,16,endpoint=False):M.dreh(s.p((R+.20)*math.cos(a),(R+.20)*math.sin(a),.02),[(.07,0),(.05,.05),(0,.06)],6,'eisen',(1.3,1.3,1.35),achse=s.w,extra=BLANK)
    # Atomkern auf der Kuppel: rote Protonen, blaue Neutronen
    o=c+v3(0,10.0,0);M.dreh(c+v3(0,8.5,0),[(.5,0),(.35,.4),(.2,.7)],14,'lack',(.5,.55,.6),extra=BLANK);g_=(1+5**.5)/2;P=[ein(v3(*p)) for p in ((0,1,g_),(0,-1,g_),(0,1,-g_),(0,-1,-g_),(1,g_,0),(-1,g_,0),(1,-g_,0),(-1,-g_,0),(g_,0,1),(g_,0,-1),(-g_,0,1),(-g_,0,-1))]
    for i,p in enumerate(P):kugel(M,o+p*.78,.50,((1.,.07,.04),(.05,.25,1.))[i%2]*np.array(.30),'putz',LEUCHT,10)
    licht(M,o,.05,(.8,.35,1.),schein=2.4,reich=4.);lueftung(M,B.p(2.4,h0,-t+2.6),1.);lueftung(M,B.p(b-2.4,h0,-t+2.6),1.);dachkachel(M,B.ab(2.6,h0+.3,-2.0),ORDNUNG['kernlabor'],2.2,1.0)
# ---------- Rohstoffamt: gruene Kacheln, Stufendach mit Kristallen, Sammelbox fuer alte Handys ----------
def kristall(M,o,r,h,farbe,neig=(0,0),extra=LEUCHT,n=6):d=ein(v3(neig[0],1,neig[1]));M.dreh(o,[(r*.92,0),(r,h*.70),(0,h)],n,'salzfels',farbe,achse=d,extra=extra,glatt=False)
def rohstoffamt(M,B,b,t,q,v,teil):
    n=4;y1=EG+n*OG;m=b/2;M.off=(.5,.5);gr=('staebe',(1.1,1.2,1.1))
    for i in range(4):f,l=seite(B,b,t,i);i and (wandnetz(M,f,l,-.15,EG,[],'granit',(1.1,1.2,1.15),v[i],raster=1.7),wandschmuck(M,f,l,v[i]));obergeschosse(M,f,l,EG,n,'gruen',v[i],vorne=i<3)
    for u in (-.03,2.7,b-3.15,b-.42):M.kasten(B,u,u+.45,-.1,EG-.05,-.36,.16,'granit',(1.0,1.25,1.12),fase=.03,ohne='wv',teil=1.3)
    laden(M,B,3.15,b-3.15,EG-.02,art=2,farbe=(.05,.11,.08),name='ROHSTOFFAMT',schrift_=dict(farbe=GRUEN,licht=1.4),tuer=.5,seed=.72,hell=1.15,neonh=.74,felder=5)
    for u0,u1,p in ((.45,2.7,'magnesia'),(b-2.7,b-.45,'lithium')):M.kasten(B,u0,u1,-.15,EG-.05,-.36,.0,'granit',(1.1,1.2,1.15),ohne='wv',teil=1.3)
    plakat(M,B,.72,2.43,.75,3.0,'magnesia',w=.02,leucht=.9);bildschirm(M,B,b-2.55,b-.6,1.9,3.1,4,(.2,1.,.5),w=.08,g=0);bildschirm(M,B,b-2.55,b-.6,.65,1.75,2,(.3,1.,.6),w=.08,g=0);licht(M,B.p(b-1.6,1.8,.7),.3,GRUEN,reich=9.,richt=B.w,schein=0)
    M.kasten(B,-.05,b+.05,EG-.10,EG+.25,-.3,.34,'granit',(1.0,1.2,1.1),fase=.04,ohne='w',teil=2.2);flachdach(M,B,b,t,y1);attika(M,B,b,t,y1,'granit',(1.0,1.2,1.1),.9,.12);y=y1
    for k in (1,2):                               # zwei Stufen, Kanten mit gruenen Roehren
        T=B.ab(2.6*k,0,-2.1*k);bb,tt=b-5.2*k,t-4.2*k
        for i in range(4):f,l=seite(T,bb,tt,i);X,ab=achsen(l,.6,1.8);oe=[Box(x-.55,y+.55,x+.55,y+2.0) for x in X];wandnetz(M,f,l,y,y+2.6,oe,*gr,(),raster=1.8);[(loch(M,f,x-.55,x+.55,y+.55,y+2.0,.2,*gr),zimmerfenster(M,f,x-.52,x+.52,y+.58,y+1.97,-.18,y),rahmen_(M,f,x-.55,x+.55,y+.55,y+2.,-.18,(.08,.09,.09))) for x in X];roehre(M,f,[(-.05,y+2.72),(l+.05,y+2.72)],.14,.040,GRUEN,enden=False);schein(M,f,[[(0,y+2.72),(l,y+2.72)]],GRUEN,.05,.8,breit=1.3);i<3 and roehrenlicht(M,f,[[(0,y+2.72),(l,y+2.72)]],.2,GRUEN,.05,ab=4.)
        flachdach(M,T,bb,tt,y+2.6);attika(M,T,bb,tt,y+2.6,'granit',(1.0,1.2,1.1),.35,.08);y+=2.6
    o=B.p(m,y,-t/2+1.2)
    with gruppe(M,5):                             # Schaetze der Erde: fuenf leuchtende Kristalle, ab Kapitel 5
        for (du,dw,r,h,ne),fa in zip(((0,0,1.25,8.2,(0,0)),(-2.2,.2,.95,6.0,(-.16,.03)),(2.2,-.2,.95,6.4,(.14,.0)),(-.9,1.5,.72,4.2,(-.06,.10)),(1.3,1.5,.68,3.7,(.10,.12))),((.05,.95,.30),(.42,.10,1.),(.03,.62,.85),(1.,.45,.03),(1.,.07,.05))):kristall(M,o+B.u*du+B.w*dw,r,h,np.array(fa)*.55,(B.u*ne[0]+B.w*ne[1])[[0,2]]);licht(M,o+B.u*du*1.6+B.w*(dw*1.6+.6)+v3(0,h*.6,0),.9,fa,reich=20.,schein=0);licht(M,o+B.u*du+B.w*dw+v3(0,h*.5,0),.03,fa,schein=h*.75,reich=3.)
    f=B.ab(b-4.6,0,1.35);s=.55                    # Sammelbox
    M.kasten(f,-.62,.62,.06,1.72,-.38,.38,'lack',(.05,.42,.17),fase=.05,extra=LACK);M.kasten(f,-.52,.52,-.02,.08,-.30,.30,'lack',(.08,.08,.09));M.kasten(f,-.34,.34,1.44,1.53,.36,.40,'lack',(.02,.02,.02),fase=.01);M.kasten(f,-.40,.40,1.53,1.57,.36,.46,'eisen',(1.4,1.4,1.4),fase=.005,extra=BLANK)
    with gruppe(M,5):plakat(M,f,-.42,.42,.28,1.30,'handybox',w=.385,leucht=1.25);k=f.ab(0,1.72,0);rahmenrohr(M,k,-.24,.24,.10,.92,GRUEN,w=.0,r=.022,ecke=.10,licht_=1.5,schein_=.8);roehre(M,k,[(-.07,.18),(.07,.18)],0,.016,GRUEN,enden=False);rahmenrohr(M,f,-.60,.60,.12,1.66,GRUEN,w=.40,r=.014,ecke=.08,licht_=.8,schein_=.5)
    M.kasten(f,-.03,.03,1.70,1.84,-.03,.03,'eisen',(.5,.5,.5));dachkachel(M,B.ab(1.9,y1,-1.),ORDNUNG['rohstoffamt'],2.2,1.0);antenne(M,B.p(b-1.8,y1,-t+1.8),4.5)
# ---------- Saline: Siedehalle aus Ziegeln mit Dampf, Schornstein und Foerderband zum Salzberg ----------
def saline(M,B,b,t,q,v,teil):
    tr,fi=5.6,9.6;zi=('ziegel',(1.5,1.3,1.25));M.off=(.7,.3);FE=[(2.4,2.2),(5.7,2.2),(12.3,2.2),(15.6,2.2)];rund_=lambda u,w,y0,y1:bogen(u,y0,w,y1-y0,.45)
    oe=[rund_(u,w,1.0,4.1) for u,w in FE]+[Box(7.6,-.2,10.4,3.5)];M.flaeche(B,Box(0,-.15,b,tr).difference(unary_union(oe)),*zi,raster=1.2,off=M.off)
    for (u,w),p in zip(FE,oe):M.leibung(B,p,0,-.3,*zi);scheibe(M,B,u-w/2,u+w/2,1.0,4.2,-.28,5,1.0,.1+u/40);rahmen_(M,B,u-w/2,u+w/2,1.0,4.15,-.27,(.12,.14,.15),br=.06,spr=(4,5));haeuser_ring(M,B,u,w,1.0,4.1);licht(M,B.p(u,2.2,.5),.38,WARM,reich=12.,richt=B.w*.86-B.v*.4,schein=0)
    loch(M,B,7.6,10.4,-.1,3.5,.4,*zi);M.quad(B.p(7.6,-.1,-.39),B.p(10.4,-.1,-.39),B.p(10.4,3.5,-.39),B.p(7.6,3.5,-.39),'putz',(.01,.01,.01),extra=DUNKEL);[M.kasten(B.ab(0,0,-.32),7.62+k*1.38,8.96+k*1.38,.02,3.46,-.05,.05,'planken',(.55,.85,.95),fase=.01,ohne='w',teil=1.2) for k in (0,1)];[M.kasten(B.ab(0,0,-.27),7.62+k*1.38,8.96+k*1.38,y,y+.14,0,.03,'eisen',(.6,.6,.62),ohne='w') for k in (0,1) for y in (.6,2.6)];werke.wandlampe(M,B.p(9.,4.1,0),B.w,LAMPE,1.2);licht(M,B.p(9.,3.5,.9),.7,WARM,reich=14.,richt=B.w*.3-B.v,schein=.7)
    for i in (1,2,3):
        f,l=seite(B,b,t,i);gi=Polygon([(0,-.15),(l,-.15),(l,tr),(l/2,fi),(0,tr)]) if i<3 else Box(0,-.15,l,tr);X=[l*.27,l*.73] if i<3 else [2.4,6.6,11.4,15.6];oe=[rund_(x,2.0,1.1,4.0) for x in X]+([kreis(l/2,7.4,.75,20)] if i<3 else []);M.flaeche(f,gi.difference(unary_union(oe)),*zi,raster=1.5,off=M.off)
        for p in oe:M.leibung(f,p,0,-.28,*zi)
        for x in X:zimmerfenster(M,f,x-1.0,x+1.0,1.1,4.1,-.26,.6,licht_=40);rahmen_(M,f,x-1.,x+1.,1.1,4.05,-.25,(.12,.14,.15),br=.06,spr=(4,4))
        if i<3:M.quad(f.p(l/2-.8,6.6,-.24),f.p(l/2+.8,6.6,-.24),f.p(l/2+.8,8.2,-.24),f.p(l/2-.8,8.2,-.24),'putz',(.35,.24,.12),extra=LEUCHT);M.kasten(f,l/2-.03,l/2+.03,6.6,8.2,-.22,-.16,'lack',(.1,.1,.1));M.kasten(f,l/2-.8,l/2+.8,7.37,7.43,-.22,-.16,'lack',(.1,.1,.1))
    for s in (1,-1):                              # Satteldach aus Wellblech, First laengs, Luefterhaube darauf
        a,e=(B.p(-.4,tr-.18,.45),B.p(-.4,fi+.02,-t/2)) if s>0 else (B.p(b+.4,tr-.18,-t-.45),B.p(b+.4,fi+.02,-t/2));f=F(a,B.u*s,ein(e-a));L=np.linalg.norm(e-a);M.flaeche(f,Box(0,0,b+.8,L),'wellblech',(.85,.80,.78),raster=1.5,w=.05);M.kasten(f,0,b+.8,-.06,.05,-.10,.08,'eisen',(.5,.5,.52));M.flaeche(f,Box(0,0,b+.8,L),'planken',(.7,.6,.5),raster=3.,w=-.03,rueck=True)
    k=B.ab(4.,fi-.3,-t/2);M.kasten(k,0,10,0,1.1,-1.1,1.1,'planken',(.75,.68,.62),ohne='v',teil=2.);[M.kasten(k,-.05,10.05,.25+i*.22,.36+i*.22,-1.16,1.16,'planken',(.95,.85,.75),ohne='') for i in range(4)];M.kasten(k,-.3,10.3,1.1,1.25,-1.5,1.5,'wellblech',(.85,.80,.78),fase=.02)
    for u in (1.5,5.,8.5):rauch(k.p(u,1.3,0),8.,.9,3.2,9.,1.,.55,'immer',7);rauch(k.p(u+.8,1.3,0),11.,1.0,4.,9.,1.,.55,'k2',7)
    werke.fabrikschlot(M,*B.p(b-2.2,0,-t+2.4),17.,.85,False);rauch(B.p(b-2.2,17.2,-t+2.4),10.,.7,3.4,12.,.45,.35,'immer',6)
    # Schild auf der Traufe: gross und eiskalt weiss, leuchtet ab Kapitel 2; darunter ein kleines Emailschild
    f=B.ab(b/2,tr+.55,.25);[M.balken(f.p(x,-1.0,-.1),f.p(x,2.2,-.1),.08,.08,layer='eisen',tint=(.4,.4,.44),fase=0) for x in (-4.6,-1.6,1.6,4.6)];[M.balken(f.p(-5.,y,-.1),f.p(5.,y,-.1),.07,.07,layer='eisen',tint=(.4,.4,.44),fase=0) for y in (.05,2.0)]
    with gruppe(M,2):blockschrift(M,f,'SALINE',0,1.05,1.75,(.55,.88,1.),w=.0,d=.18,innen=.07,licht_=1.8)
    M.kasten(B,7.7,10.3,3.62,4.02,.0,.05,'lack',(1.5,1.48,1.4),fase=.01,ohne='w',extra=LACK);schrift(M,B,'SALINE',9.,3.82,.24,'putz',(.03,.08,.25),w=.05,d=.006,font='LiberationSans-Bold',weit=.12)
    # Foerderband zum Salzberg
    a=B.p(-.2,4.6,-6.);e=v3(-87.,pl.BODEN+14.6,-5.6);d=ein(e-a);f=F(a,ein(np.cross(d,v3(0,1,0))),d);L=np.linalg.norm(e-a);N=round(L/1.6)
    for s in (-1,1):
        for y in (0,-.9):M.balken(f.p(s*.62,0,0)+v3(0,y,0),f.p(s*.62,L,0)+v3(0,y,0),.09,.12,layer='eisen',tint=(.46,.50,.52),fase=0)
        for i in range(N):p0,p1=f.p(s*.62,L*i/N),f.p(s*.62,L*(i+1)/N);M.rohr([p0-v3(0,.9*(i%2),0),p1-v3(0,.9*((i+1)%2),0)],.035,'eisen',(.46,.50,.52),n=4)
    M.kasten(f,-.5,.5,0,L,.10,.16,'lack',(.05,.05,.055),teil=2.4);M.kasten(f,-.30,.30,.4,L,.155,.22,'salz',(1.,1.,1.),teil=1.6,extra=SALZ);M.kasten(f,-.8,.8,0,L,1.25,1.31,'wellblech',(.8,.78,.78),teil=2.4);[M.rohr([f.p(s*.7,L*i/6),f.p(s*.7,L*i/6,1.28)],.03,'eisen',(.46,.50,.52),n=4) for i in range(7) for s in (-1,1)]
    p=a+(e-a)*.42;[M.balken(v3(p[0]+x,pl.BODEN,p[2]+z),v3(p[0],p[1]-.9,p[2]+z*.5),.14,.14,layer='eisen',tint=(.46,.50,.52),fase=0) for x in (-1.2,1.2) for z in (-1.,1.)]
    for i in range(5):licht(M,a+(e-a)*(.1+.2*i)+v3(0,1.0,0),.18,WARM,reich=7.,schein=.45)
    dachkachel(M,F(B.p(b*.22,fi-1.2,-t/2+1.4),B.u,B.v),ORDNUNG['saline'],2.2,1.6)
def haeuser_ring(M,f,u,w,v0,v1):                  # Ziegelbogen und Bank um ein Fenster
    from haeuser import bogenring
    bogenring(M,f,u,v0,w,v1-v0,.45,'ziegel2',(.8,.72,.7));M.kasten(f,u-w/2-.12,u+w/2+.12,v0-.14,v0+.012,-.05,.09,'quader',(.95,.93,.9),fase=.012,ohne='w')
BAU=dict(elementarium=elementarium,elementlabor=elementlabor,archiv=archiv,leuchtwerk=leuchtwerk,elektroladen=elektroladen,atomschmiede=atomschmiede,kernlabor=kernlabor,rohstoffamt=rohstoffamt,saline=saline)
