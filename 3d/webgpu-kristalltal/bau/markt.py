# Rund um den Markt: Salinenturm, Salzlabor, Salzamt, Ionenschmiede, Siedehaus, Waagehaus, Gitterwerk, Salzladen, Ionengitter, Marktstand, Schlitten
from dinge import *
import anlagen as an
from anlagen import sack,bank_,marktstand,laterne
W_=PUTZE['weiss'];HO=BRAUN*1.05;BB=(1.65,1.50,1.36);NA,CL=(.36,.17,.82),(.10,.56,.21)      # dunkler Blockbau; Ionen: Natrium violett und klein, Chlorid gruen und gross
MG,OX,CA=(1.05,1.10,1.20),(1.25,.10,.07),(1.20,.62,.10)
BRETT=(.105,.052,.032);SCHRIFT=(1.25,.92,.42)                                                # Schriftbretter: dunkles Holz, matt goldene Buchstaben
def ion(M,p,r,ton,n=16):M.dreh(np.asarray(p,float)-UP*r,[(r*math.sin(t),r*(1-math.cos(t))) for t in np.linspace(0,math.pi,n//2+2)],n,'putz',ton,extra=IONE)
def holzschild(M,f,text,u,v,b,h,gr=.56,ton=BRETT):schild(M,f,text,u,v,b,h,ton,SCHRIFT,gr=gr);M.trocken or leiste(M,f.p(u-b/2,v+h/2,.03),f.p(u+b/2,v+h/2,.03),.09,.06,quer=f.w,seg=.8)
def pult(M,f,h=.95,b=1.2,t=.6,ton=(.62,.42,.30)):M.kasten(f,-b/2,b/2,0,h-.05,-t/2,t/2,'planken',ton,fase=.012,ohne='v',teil=.9);M.kasten(f,-b/2-.05,b/2+.05,h-.05,h,-t/2-.05,t/2+.05,'planken',np.array(ton)*1.35,fase=.01,teil=1.)
def raum(M,B,a0,a1,d0,d1,v0,v1,boden_,wand,decke,lo=None,balken=(),ho=BRAUN*1.3,vorn=True):     # Innenraum: Boden, vier Waende, Decke mit Balken (w von -d0 vorn bis -d1 hinten); lo = Oeffnungen in der Vorderwand
    M.trocken=1.;(l,t)=boden_;M.quad(B.p(a0,v0+.004,-d0),B.p(a1,v0+.004,-d0),B.p(a1,v0+.004,-d1),B.p(a0,v0+.004,-d1),l,t,teil=1.);l,t=wand;M.flaeche(B,Box(a0,v0,a1,v1),l,t,raster=.9,w=-d1);[M.flaeche(f,Box(0,v0,d1-d0,v1),l,t,raster=.9) for f in (F(B.p(a0,0,-d0),-B.w,UP),F(B.p(a1,0,-d1),B.w,UP))];l_,t_=decke;M.quad(B.p(a0,v1,-d1),B.p(a1,v1,-d1),B.p(a1,v1,-d0),B.p(a0,v1,-d0),l_,t_,teil=1.4)
    if vorn:p=Box(a0,v0,a1,v1);M.flaeche(B,p.difference(lo) if lo is not None else p,l,np.array(t)*.95,raster=1.,w=-d0,rueck=True)
    [M.balken(B.p(a0,v1-.10,-w),B.p(a1,v1-.10,-w),.20,.22,tint=ho) for w in balken]
def blatt(M,q,aussen,innen,d=.025,teil=.9):q=[np.asarray(p,float) for p in q];n=ein(np.cross(q[1]-q[0],q[3]-q[0]))*d;M.quad(*q,*aussen,teil=teil);M.quad(q[1]-n,q[0]-n,q[3]-n,q[2]-n,*innen,teil=teil)   # duenne Platte: aussen und innen im Abstand d (nie zwei Flaechen genau aufeinander)
# ---------- Salinenturm ----------
def eckhaut(M,c,R,layer,ton,extra=0,oben=True,n=9):             # Haut mit quadratischem, gerundetem Querschnitt: R = [(halbe Breite, Hoehe, Rundung 0..1)]
    G=[]
    for r,y,k in R:
        P=[]
        for s in range(4):
            for i in range(n):
                t=(i/n)*2-1;a=math.pi/4*t;q=v3(r,0,r*math.tan(a));l=math.hypot(q[0],q[2]);q=q*(1-k+k*r/l);w=s*math.pi/2;P.append(c+v3(q[0]*math.cos(w)-q[2]*math.sin(w),y,q[0]*math.sin(w)+q[2]*math.cos(w)))
        G.append(P+[P[0]])
    G=np.array(G);m=len(G[0]);U=np.zeros((len(G),m,2));l=0
    for i in range(len(G)):
        l+=0 if not i else np.linalg.norm(G[i][m//8]-G[i-1][m//8]);U[i,:,1]=-l;U[i,:,0]=np.linspace(0,8*R[0][0],m)
    du,dv=np.gradient(G,axis=0),np.gradient(G,axis=1);nn=np.cross(du,dv);nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9);z=G-c-np.array([0,1,0])*(G[...,1:2]-c[1])
    um=(nn*(z+UP*.0)).sum()<0;nn=-nn if um else nn
    if not oben:nn=-nn;um=not um
    I=[]
    for i in range(len(G)-1):
        for j in range(m-1):q=i*m+j;I+=[q,q+1,q+m,q+1,q+m+1,q+m] if um else [q,q+m,q+1,q+1,q+m,q+m+1]
    M.add(G.reshape(-1,3),nn.reshape(-1,3),U.reshape(-1,2),I,layer,ton,extra)
def salinenturm(M,B,b=13.,t=13.):                              # 30 m hoch: unten Putz und Eckquader, darueber dunkles Holz mit Uhr, offene Glockenstube, geschweiftes Schneedach mit Salzkristall
    S,N_,R=seiten(B,b,t);A=((B,b),(N_,t),(S,t),(R,b));mi=B.p(b/2,0,-t/2);M.off=(1.,2.);sh=8.6;e1=4.4
    # Sockel und Putzgeschosse
    pu=bogen(b/2,-.02,2.7,3.6,.55,12);fe=[(2.6,1.35,1.35,1.9,.22),(10.4,1.35,1.35,1.9,.22),(2.6,5.35,1.3,1.75,None),(10.4,5.35,1.3,1.75,None)];lo=[bogen(*f,8) for f in fe];M.flaeche(B,Box(0,-.6,b,sh).difference(unary_union(lo+[pu])),'putz_alt',W_,raster=1.0,off=M.off);M.leibung(B,pu,0,-.5,'putz_alt',W_)
    for f,p in zip(fe,lo):M.leibung(B,p,0,-.3,'putz_alt',W_);gewaende(M,B,*f,ton=STEIN,schluss=bool(f[4]));fenster(M,B,*f,spr=(3,4),laden=GRUENL,licht=20)
    tor(M,B,b/2,-.02,2.7,3.6,.55,(.36,.10,.045),.42,licht=30,sprosse=(1.1,.8,.5));gewaende(M,B,b/2,-.02,2.7,3.6,.55,br=.36,vor=.10,ton=STEIN,schluss=True);M.kasten(B,b/2-2.1,b/2+2.1,-.3,.03,-.1,1.1,'quader',STEIN*.84,fase=.03,ohne='vw',teil=.9)
    for f,w in A[1:]:o=[dict(u=w*x,v=v,b=1.2,h=1.8,s=s) for x in (.22,.5,.78) for v,s in ((1.35,.2),(5.35,None))];mauer_wand(M,f,w,-.6,sh,o,'putz_alt',W_,raster=1.4);[fenster(M,f,q['u'],q['v'],q['b'],q['h'],q['s'],spr=(3,4),laden=GRUENL) for q in o if f is not R or 1]
    for f,w in A:
        ecken(M,f,w,.5,sh-.05,fein=f is B);x=0
        for a,c in ((-.05,b/2-1.75),(b/2+1.75,w+.05)) if f is B else ((-.05,w+.05),):M.kasten(f,a,c,-.7,.62-.012*(f in (S,N_)),-.05,.13,'bruch',(.82,.80,.78),fase=.03 if f is B else 0,ohne='wv',teil=1.4)
        M.kasten(f,-.07,w+.07,e1-.0,e1+.20-.012*(f in (S,N_)),-.05,.10,'quader',STEIN,fase=.015,ohne='w',teil=2.)
    for s in (-1,1):M.dreh(B.p(b/2+s*2.05,0,.36),[(.24,0),(.24,.18),(.17,.26),(.15,2.95),(.19,3.05),(.23,3.18),(.23,3.26)],14,'quader',STEIN)
    q=B.ab(b/2,0,0);M.kasten(q,-2.42,2.42,3.26,3.62,-.02,.62,'quader',STEIN,fase=.03,ohne='w',teil=1.2)
    M.trocken or schneeplatte(M,q.p(-2.46,3.62,.66),q.u,-q.w,4.92,.68,.24,(1,1,1,0),.6,.8);holzschild(M,B,'GLÜCK AUF',b/2,6.25,4.9,.86,.50)
    # Holzgeschoss mit Vorsprung
    k=.45;C=B.ab(-k,0,k);w_=b+2*k;T_=t+2*k;hs_,ht=sh+.02,17.2;AA=((C,w_),)+tuple(zip(seiten(C,w_,T_),(T_,T_,w_)));M.quad(C.p(0,sh,-T_),C.p(w_,sh,-T_),C.p(w_,sh,0),C.p(0,sh,0),'planken',(.5,.40,.34))
    for f,w in AA:
        n=14
        for i in range(n+1):x=.12+(w-.24)*i/n;M.balken(f.p(x,sh-.16,-k-.2),f.p(x,sh-.16,.10),.17,.24,tint=HO)
        fe=[(w/2+s*1.35,10.0,1.05,1.45) for s in (-1,1)] if f is C else [(w*x,10.0,1.05,1.45) for x in (.2,.5,.8)]+[(w*x,13.7,.95,1.3) for x in (.35,.65)];lo=[bogen(*q) for q in fe];M.flaeche(f,Box(0,hs_,w,ht).difference(unary_union(lo)),'blockholz',BB,raster=1.3,off=(M.rng.random()*2,0));[fenster(M,f,*q,tiefe=.05,spr=(2,3),licht=12 if f is C else None) for q in fe]
        Y=[sh+.12,9.55,13.0,ht-.12];X=[.12,w*.25,w*.75,w-.12] if f is C else [.12,w*.36,w*.64,w-.12];bk=lambda p,q,s=.24,t=.16:M.balken(f.p(*p,.02),f.p(*q,.02),s,t,hoch=f.w,tint=HO*.92,fase=.012,ohne='w')
        [bk((-.02,y),(w+.02,y),.28,.20) for y in Y];[bk((x,Y[0]),(x,ht)) for x in X]
        for x0,x1,s in ((X[0],X[1],1),(X[2],X[3],-1)):
            for y0,y1,r in ((9.7,12.9,s),(13.1,ht-.2,-s)):bk((x0+.1,y0) if r>0 else (x1-.1,y0),(x1-.1,y1) if r>0 else (x0+.1,y1),.20,.13)
    uf=C.ab(w_/2,14.55,.12);r=1.62;M.dreh(uf.p(0,0,-.10),[(r*1.14,0),(r*1.14,.16),(r*1.05,.24),(r*1.0,.14),(0,.14)],44,'kupfer',GOLDTON,achse=uf.w,extra=BLANK);M.flaeche(uf,kreis(0,0,r,44),'putz',(.66,.58,.42),raster=9,w=.05,extra=5)
    for i in range(12):a=i*math.pi/6;d=np.array((math.sin(a),math.cos(a)));l=.20 if i%3==0 else .12;M.balken(uf.p(*(d*r*(.93-l)),.056),uf.p(*(d*r*.93),.056),r*(.075 if i%3==0 else .045),.014,hoch=uf.w,layer='eisen',tint=SCHWARZ,fase=0,ohne='w')
    # Glockenstube: Boden, Gelaender mit Schnee, Pfosten, Glockenstuhl
    g=.62;D=B.ab(-k-g,0,k+g);w2=w_+2*g;t2=T_+2*g;M.kasten(D,0,w2,ht,ht+.20,-t2,0,'planken_grau',(.95,.85,.76),fase=0,teil=2.)
    for ks,(f,w) in enumerate(((D,w2),)+tuple(zip(seiten(D,w2,t2),(t2,t2,w2)))):      # jede Seite baut nur ihren linken Eckpfosten, sonst stehen dort zwei genau ineinander
        o_=.014*(ks in (1,2));M.kasten(f,-.03+o_,w+.03-o_,ht-.14-o_,ht+.24-o_,-.10,.05,'balken',HO,teil=2.);n=12
        for i in range(n+1):x=.12+(w-.24)*i/n;M.balken(f.p(x,ht-.9,-g+.02),f.p(x,ht-.1,-.15),.13,.15,tint=HO)
        for x in np.linspace(.14,w-.14,7)[:-1]:M.balken(f.p(x,ht+.2,-.14),f.p(x,ht+1.25,-.14),.13,.13,tint=HO)
        M.balken(f.p(0,ht+1.28,-.14),f.p(w,ht+1.28,-.14),.17,.12,tint=HO*1.1);M.balken(f.p(0,ht+.42,-.14),f.p(w,ht+.42,-.14),.08,.10,tint=HO);leiste(M,f.p(.05,ht+1.34,-.14),f.p(w-.05,ht+1.34,-.14),.20,.13,quer=f.w,seg=.7)
        for i in range(int(w/.17)):x=.2+i*.17;M.kasten(f,x-.055,x+.055,ht+.46,ht+1.20,-.165,-.135,'planken',np.array((.62,.50,.42))*M.rng.uniform(.8,1.15),ohne='vV')
        for x in (.62,w*.34,w*.66,w-.62):x>w-.7 or M.balken(f.p(x,ht+.2,-.62),f.p(x,ht+3.7,-.62),.26,.26,tint=HO);[M.balken(f.p(x,ht+2.7,-.62),f.p(x+s*.8,ht+3.6,-.62),.13,.13,tint=HO) for s in (-1,1) if .7<x+s*.8<w-.7]
        M.balken(f.p(.4,ht+3.72,-.62),f.p(w-.4,ht+3.72,-.62),.30,.28,tint=HO)
    gk=mi+UP*(ht+3.0);[M.balken(gk+v3(s*1.2,-2.8,0),gk+v3(s*1.0,.1,0),.22,.22,tint=HO*1.2) for s in (-1,1)];M.balken(gk+v3(-1.4,.1,0),gk+v3(1.4,.1,0),.26,.28,tint=HO*1.2)
    # Dach: geschweift, dicke Schneehaube, Eiszapfen rundum
    y0=ht+3.55;hw=w_/2+1.75;pr=[(0,.0),(.10,.40),(.22,1.02),(.36,1.98),(.52,3.42),(.68,5.22),(.84,7.15),(1.,8.95)];R_=[(hw*(1-u)+.42*u,h) for u,h in pr];ri=lambda d,o:[(r+o,h+d) for r,h in R_]
    eckhaut(M,mi+UP*y0,[(r-(.03 if i else 0),h-.02*(i>0),.16+.10*i) for i,(r,h) in enumerate(R_)],'planken',(.62,.50,.42),oben=False);n=10;[eckhaut(M,mi+UP*y0,[(hw+.01,-.10,.05),(hw+.05,-.10,.05),(hw+.05,.16,.05),(hw-.02,.16,.05)],'balken',HO)]
    for s in range(4):
        w=s*math.pi/2;d=v3(math.cos(w),0,math.sin(w));q=v3(-math.sin(w),0,math.cos(w))
        hr=lambda r_:float(np.interp(-r_,[-z[0] for z in R_],[z[1] for z in R_]))-.10
        for i in range(-n+1,n):                                 # Sparren folgen der Schweifung, an den Ecken kuerzer
            x=i/n*hw*.96;K_=[r for r in np.linspace(hw-.06,hw*.52,5) if r>abs(x)+.12]
            for r0,r1 in zip(K_,K_[1:]):M.balken(mi+d*r0+q*x+UP*(y0+hr(r0)-.03),mi+d*r1+q*x+UP*(y0+hr(r1)-.03),.11,.13,tint=HO,fase=0,ohne='V')
    dk=.42;eckhaut(M,mi+UP*(y0+.10),[(hw+.02,-.02,.05),(hw+.12,.12,.07),(hw+.12,.26,.09),(hw+.02,.42,.11),(hw-.20,.52,.13)]+[(r-.0+.06,h+dk+.02,.16+.10*i) for i,(r,h) in enumerate(R_) if 0<i<7]+[(.60,8.95+dk*.7,.9)],'schnee',(1,1,1),n=12)
    for s in range(4):w=s*math.pi/2;d=v3(math.cos(w),0,math.sin(w));q=v3(-math.sin(w),0,math.cos(w));ZAPFEN.append((mi+d*(hw+.07)-q*hw+UP*(y0+.04),mi+d*(hw+.07)+q*hw+UP*(y0+.04),1.15,1.5))
    sp=mi+UP*(y0+9.1);M.dreh(sp,[(.62,-.2),(.66,.05),(.44,.25),(.30,.55),(.26,.95),(.40,1.05),(.40,1.13),(0,1.14)],8,'kupfer',(1.05,.52,.32),glatt=False);kr=1.02;c=sp+UP*(1.05+kr*math.sqrt(3)*.93);e=ein(v3(1,1,1));R3=np.array([[2,-1,-1],[0,1.7320508,-1.7320508],[1.41421356,1.41421356,1.41421356]]);R3=R3/np.linalg.norm(R3,axis=1,keepdims=True);ax=[R3[0]*0+np.array((R3[0][i],R3[2][i],R3[1][i])) for i in range(3)]
    salzwuerfel(M,F(c,ax[0],ax[1]),kr,kr,kr,(1.36,1.22,1.24),.05)
    return dict(uhr=uf.p(0,0,.075),glocke=gk+UP*-.05,spitze=c+UP*(kr*1.75),tuer=(B,b/2),kristall=c,lampen=[mi+UP*(ht+3.0)+v3(x,0,z) for x,z in ((-4,4),(4,4),(-4,-4),(4,-4))])
# ---------- kleine Dinge fuer Innenraeume und Werkstaetten ----------
def haengelampe(M,p,l=.6,ton=(.10,.17,.15)):                   # Blechschirm an einer Stange, Licht darunter; liefert den Lichtpunkt
    p=np.asarray(p,float);M.rohr([p,p-UP*l],.012,'eisen',EIS,n=5);M.dreh(p-UP*(l+.16),[(.27,0),(.29,.0),(.20,.09),(.06,.16),(.03,.18)],14,'stahl_neu',ton);M.dreh(p-UP*(l+.165),[(.05,.15),(.19,.08),(.28,.0)],14,'putz',(1.25,1.2,1.1));M.dreh(p-UP*(l+.17),[(.0,-.05),(.06,-.03),(.075,.02),(.03,.08)],8,'putz',(1.2,1.0,.7),extra=LAMPE);return p-UP*(l+.35)
def regal(M,f,u0,u1,v0,v1,t=.30,n=3,ton=(.62,.44,.32)):        # Wandregal, f = Wand; liefert die Hoehen der Bretter
    ton=np.array(ton);M.kasten(f,u0,u1,v0,v1,0,.025,'planken',ton*.7,ohne='w');V=[v0+(v1-v0)*i/n for i in range(n+1)];[M.kasten(f,u0-.03,u1+.03,v,v+.035,0,t,'planken',ton*1.15,fase=.006,ohne='w') for v in V];[M.kasten(f,u-.02,u+.02,v0,v1,0,t-.02,'planken',ton*.9,ohne='w') for u in (u0,u1)];return [v+.035 for v in V]
def salzglas(M,p,r=.07,h=.17,ton=(1.25,1.24,1.22),deckel=(.95,.72,.48)):   # Glas voll Salz mit Korken und Schleife
    p=np.asarray(p,float);M.dreh(p,[(0,0),(r,.004),(r,h*.78),(r*.62,h*.92),(r*.62,h)],10,'putz',ton,extra=LACK);M.dreh(p+UP*h,[(r*.6,0),(r*.66,.035),(0,.036)],8,'planken',deckel)
def salzstock(M,p,r=.15,h=.40,ton=(1.26,1.25,1.23)):M.dreh(p,[(0,0),(r,0),(r*.98,.03),(r*.70,h*.94),(r*.55,h),(0,h)],10,'schnee',ton)                                                   # Salzfuder: kegeliger Block, wie er aus der Form kommt
def plusminus(M,f,z,s,ton=(1.6,1.58,1.5)):                     # Ladung als Zeichen: f = Rahmen, z = Text wie 2+ oder −
    schrift(M,f,z,0,0,s,'putz',ton,w=0,d=.012,font='LiberationSans-Bold')
def gitter(M,c,n=3,a=.5,rk=.13,ra=.21,tk=NA,ta=CL,stab=.02,f=None,k=12,nur=None):   # Steinsalz-Gitter aus n x n x n Ionen, in allen drei Richtungen abwechselnd; nur = eine einzelne Schicht
    f=f or F((0,0,0),(1,0,0),UP);h=(n-1)/2;P=lambda i,j,l:np.asarray(c,float)+f.u*(i-h)*a+f.v*(j-h)*a+f.w*(l-h)*a
    for i in range(n):
        for j in range(n):
            for l in range(n):
                if nur is not None and j!=nur:continue
                an=(i+j+l)%2==0;ion(M,P(i,j,l),ra if an else rk,ta if an else tk,k+(4 if an else 0))
                if stab:[M.rohr([P(i,j,l),P(i+d,j+e,l+g)],stab,'eisen',(.72,.72,.74),n=5) for d,e,g in ((1,0,0),(0,1,0),(0,0,1)) if max(i+d,j+e,l+g)<n and (nur is None or e==0)]
def amboss(M,f):                                               # Ambos auf Holzklotz, Horn nach +u; Bahn bei v=.86
    M.dreh(f.o,[(.33,0),(.31,.5),(.30,.52),(0,.52)],14,'rinde',(.62,.52,.44));M.dreh(f.p(0,.5,0),[(.29,0),(.29,.024),(0,.024)],14,'planken',(1.25,1.0,.75));e=(.40,.40,.42);M.kasten(f,-.26,.26,.52,.60,-.15,.15,'eisen',e,fase=.02);M.kasten(f,-.15,.15,.60,.72,-.09,.09,'eisen',e);M.kasten(f,-.34,.30,.72,.86,-.115,.115,'eisen',(.62,.62,.64),fase=.012);M.dreh(f.p(.29,.80,0),[(.06,0),(.055,.10),(.035,.24),(.012,.36),(0,.38)],10,'eisen',(.6,.6,.62),achse=f.u)
def blasebalg(M,f):                                            # lederner Blasebalg auf einem Gestell, Duese nach +u
    p=lambda s:Polygon([(-.62*s,0),(-.50*s,-.30*s),(-.05*s,-.38*s),(.45*s,-.16*s),(.62*s,-.05*s),(.62*s,.05*s),(.45*s,.16*s),(-.05*s,.38*s),(-.50*s,.30*s)]);n=9
    for i in range(n+1):
        t=i/n;q=F(f.p(0,.62+.42*t,0)+f.u*(-.05*t),f.u*math.cos(.16*t)-UP*math.sin(.16*t)*-1,f.w*-1);br=i in (0,n);platte(M,q,p(1. if br else (.96 if i%2 else .84)),-.024,.024,'planken' if br else 'putz',(1.0,.74,.52) if br else np.array(LEDER)*(1.15 if i%2 else .8),raster=9)
    M.dreh(f.p(.60,.66,0),[(.07,0),(.045,.30),(.03,.55)],8,'eisen',(.42,.40,.40),achse=ein(f.u-UP*.12));M.rohr([f.p(-.60,1.06,0),f.p(-1.0,1.16,0)],.028,'planken',(1.1,.85,.6),n=6);[M.balken(f.p(u,0,w),f.p(u,.62,w*.8),.08,.08,tint=(.8,.64,.5)) for u in (-.42,.30) for w in (-.26,.26)]
def esse(M,E,oben,glut=None):                                  # gemauerte Esse mit Rauchfang, E = Mitte Rueckseite Boden, w nach vorn; glut = eigenes Netz fuer die gluehenden Kohlen
    M.kasten(E,-1.35,1.35,0,.82,0,1.55,'bruch',(.80,.78,.76),fase=.03,ohne='w',teil=.9);M.kasten(E,-1.43,1.43,.82,.94,0,1.65,'quader',STEIN*.70,fase=.03,ohne='w');haufen(M,*E.p(0,.93,.75),.55,.22,'bruch',(.16,.15,.15),9)
    r=np.random.default_rng(4);K=[(r.uniform(-.42,.42),r.uniform(-.36,.36)) for _ in range(34)]
    for i,(x,z) in enumerate(K):
        h=.94+.22*max(0,1-math.hypot(x,z)/.52)+.03;q=zufallsrahmen(r,E.p(x,h,.75+z),UP,1.2);s=r.uniform(.045,.085);(M if glut is None else glut).kasten(q,-s,s,-s*.7,s*.7,-s*.8,s*.8,'putz',(.95,.34+.10*(i%3),.10),fase=.012,extra=GLUT) if math.hypot(x,z)<.34 else M.kasten(q,-s,s,-s*.7,s*.7,-s*.8,s*.8,'bruch',(.17,.16,.16),fase=.012)
    un=[E.p(a,1.98,w) for a,w in ((-1.3,.0),(1.3,.0),(1.3,1.5),(-1.3,1.5))];ob=[E.p(a,3.5,w) for a,w in ((-.45,.0),(.45,.0),(.45,.65),(-.45,.65))]
    for k in (1,2,3):j=(k+1)%4;blatt(M,[un[j],un[k],ob[k],ob[j]],('kupfer',(.62,.52,.46)),('eisen',(.20,.18,.18)))
    [M.balken(un[a],un[b],.09,.09,layer='eisen',tint=(.30,.28,.28),fase=0) for a,b in ((1,2),(2,3),(3,0))];M.kasten(E,-.45,.45,3.5,oben,0,.65,'kupfer',(.62,.52,.46),ohne='vVw')
# ---------- Salzlabor ----------
def erlenmeyer(M,q,s=1.):                                      # Zeichen: Kolben mit Kristall
    M.flaeche(q,Polygon([(x*s,y*s) for x,y in ((-.17,-.18),(.17,-.18),(.045,.06),(.045,.20),(.065,.22),(-.065,.22),(-.045,.20),(-.045,.06))]),'putz',(1.5,1.48,1.4),raster=9,w=.018);M.flaeche(q,Polygon([(x*s,y*s) for x,y in ((-.135,-.155),(.135,-.155),(.082,-.05),(-.082,-.05))]),'putz',(.95,.40,.48),raster=9,w=.021);M.flaeche(q,Polygon([(x*s,y*s) for x,y in ((-.045,-.13),(.035,-.13),(.035,-.06),(-.045,-.06))]),'putz',(1.6,1.55,1.5),raster=9,w=.023)
def salzlabor(M,B,b=16.,t=13.):
    ni=((2.55,.78,2.7,2.05),(13.45,.78,2.7,2.05));K=hs.haus(M,B,b,t,eg=3.75,og=2.95,gi=5.0,first='u',unten='putz',uton=W_,oben='blockholz',giebel='bretter',holz=HO,laden=BLAUL,tuer_ton=BLAUL,gauben=(3,0),schlote=2,tuer_u=.5,fenster_eg=(5.35/16,10.65/16),nischen=ni,licht=250)
    holzschild(M,B.ab(0,0,.02),'SALZLABOR',b/2,4.10,5.2,.64,.56,tuple(np.array(BLAUL)*.55));q=ausleger(M,B,10.05,3.55,.85);rundschild(M,q,.36,BLAUL,lambda g:erlenmeyer(M,g,1.15))
    for i,(u,v,nb,nh) in enumerate(ni):                        # Schaufenster: grosse Kristalle, Lupe, Glaeser
        M.trocken=1.;f=nische(M,B,u,v,nb,nh,ton=(.09,.15,.24),holz=BLAUL,spr=4);r=M.rng;kristallgruppe(M,f.p(-.45+.9*i,0,-.02),UP,.40,7,ROSA if i else KLAR,.5);kristallgruppe(M,f.p(.62-1.24*i,0,.02),UP,.20,6,KLAR if i else ROTB,.5);[salzglas(M,f.p(-1.0+.24*j+(.9 if not i else 0),0,.12),.055+.01*(j%2),.18+.05*(j%3),(CL if j%3==0 else (1.3,1.28,1.25) if j%3==1 else (.12,.42,.95))) for j in range(4)];M.trocken=0.
    return dict(tuer=K['tu'],lampen=[B.p(b/2+s*1.75,2.75,.0) for s in (-1,1)],K=K)
def salzamt(M,B,b=13.,t=12.):
    K=hs.haus(M,B,b,t,eg=3.7,og=2.95,gi=5.0,first='w',unten='putz_alt',uton=PUTZE['creme'],oben='putz_alt',farbe=PUTZE['creme'],giebel='bretter',holz=HO,laden=GRUENL,tuer_u=.5,schlote=1,gauben=(1,1),fenst=False);[fenster(M,B.ab(0,0,.0),b/2+x,7.35,.95,1.35,tiefe=.03,spr=(2,2),bank=None,laden=GRUENL) for x in (-2.35,2.35)];holzschild(M,B.ab(0,0,.02),'SALZAMT',b/2,4.06,4.2,.62,.56);M.kasten(B,-.04,b+.04,3.62,3.78,-.05,.08,'quader',STEIN,fase=.015,ohne='w',teil=2.)
    q=B.ab(b/2,8.9,.05);w=Polygon([(-.55,.62),(.55,.62),(.55,-.10),(.42,-.42),(0,-.78),(-.42,-.42),(-.55,-.10)]);platte(M,q,w.buffer(.06),0,.05,'kupfer',GOLDTON,extra=BLANK,rueck=False);platte(M,q,w,.05,.07,'lack',(.36,.055,.04),rueck=False);k=F(q.p(0,.0,.16),q.u+q.v*.0,q.v);salzwuerfel(M,F(k.o,ein(q.u*.86+q.w*.5),UP),.24,.24,.24,(1.4,1.34,1.3))
    return dict(tuer=K['tu'],lampen=[B.p(b/2+s*1.7,2.7,0) for s in (-1,1)])
# ---------- Ionenschmiede ----------
def ionenschmiede(M,glut,B,b=15.,t=14.):
    of=(7.5,-.6,5.8,4.45,.85);K=hs.haus(M,B,b,t,eg=4.35,og=2.75,gi=5.0,first='w',unten='bruch',uton=(1.0,.98,.96),oben='blockholz',giebel='bretter',holz=HO,laden=(.10,.065,.16),licht=250,offen=[of],fenster_eg=(2.35/15,12.65/15),schlote=0);bogenring(M,B,7.5,0,5.8,3.85,.85,'quader',STEIN,breite=.42,vor=.06);holzschild(M,B.ab(0,0,.02),'IONENSCHMIEDE',7.5,4.72,6.4,.66,.56,(.075,.035,.11))
    a0,a1,d=.45,b-.45,7.4;raum(M,B,a0,a1,.40,d,.02,4.25,('quader',(.60,.57,.55)),('bruch',(.70,.66,.64)),('planken',(.46,.37,.32)),lo=bogen(*of,12),balken=(1.7,3.7,5.7))
    esse(M,B.ab(7.5,0,-d),4.25,glut);blasebalg(M,F(B.p(4.75,0,-d+.95),B.u,UP));A=B.ab(7.7,0,-4.0);amboss(M,A);[ion(M,A.p(x,.86+r,0),r,c,16) for x,r,c in ((-.14,.105,NA),(.12,.175,CL))]                         # auf dem Ambos: ein Ionenpaar
    # Regale mit Ionen: links Kationen (violett bis silbern), rechts Anionen
    for f,L,tx in ((F(B.p(a0,0,-.40),-B.w,UP),((('Na⁺',NA,.12),('K⁺',(.80,.28,1.2),.16),('Li⁺',(1.1,.25,.55),.09)),(('Mg²⁺',(1.2,1.22,1.28),.10),('Ca²⁺',(1.2,.62,.10),.13),('Al³⁺',(.85,.90,1.0),.08))),'KATIONEN +'),(F(B.p(a1,0,-d),B.w,UP),((('Cl⁻',CL,.18),('Br⁻',(.62,.20,.08),.19),('F⁻',(.55,1.1,.35),.14)),(('O²⁻',OX,.14),('S²⁻',(1.35,1.10,.10),.18),('I⁻',(.30,.12,.42),.21))),'ANIONEN −')):
        m=3.5;V=regal(M,f,m-1.55,m+1.55,1.05,2.75,.50,2);schrift(M,f,tx,m,3.05,.24,'putz',SCHRIFT,w=.0,d=.02,font='LiberationSans-Bold')
        for v,R in zip(V,L):
            for i,(n,c,r) in enumerate(R):u=m-1.02+i*1.02;M.dreh(f.p(u,v,.27),[(r*.62,0),(r*.68,.03),(r*.55,.035)],14,'eisen',EIS);ion(M,f.p(u,v+r*.93+.02,.27),r*1.12,c,16);ionenschild(M,f,u,v-.12,n)
    M.trocken=1.;tafel_hoch(M,B.ab(0,0,-d),11.75,2.25,2.7,1.25,(('Na',''),(' → ',''),('Na','+'),(' + ',''),('e','−')),(('Cl',''),(' + ',''),('e','−'),(' → ',''),('Cl','−')))
    fass(M,*B.p(2.2,.02,-6.4),20,1.,(.62,.44,.30));[M.rohr([B.p(9.4+i*.14,.95,-d+1.2),B.p(9.45+i*.14,1.6,-d+.05)],.013,'eisen',(.45,.42,.42),n=5) for i in range(4)];M.dreh(B.p(9.6,.02,-d+1.15),[(.0,0),(.26,0),(.30,.62),(.26,.62),(.22,.5),(0,.5)],14,'eisen',(.40,.38,.38));L=[haengelampe(M,B.p(u,4.2,w),.55) for u,w in ((3.4,-3.2),(11.6,-3.2))];M.trocken=0.
    return dict(lampen=[B.p(7.5+s*3.9,3.0,0) for s in (-1,1)],innen=L,esse=B.p(7.5,1.12,-d+.75),amboss=A.p(0,.95,0),K=K)
def ionenschild(M,f,u,v,n,h=.115,b=.40,farbe=(.07,.06,.05)):   # Kaertchen mit Formel, hochgestellte Ladung klein
    M.kasten(f,u-b/2,u+b/2,v-.09,v+.09,.485,.50,'putz',(1.45,1.40,1.28),ohne='w');formel(M,f,u,v,n,h,farbe,.50)
HOCH=dict(zip('⁺⁻²³⁴','+−234'));TIEF=dict(zip('₂₃₄','234'))
def formel(M,f,u,v,n,h=.12,farbe=(.07,.06,.05),w=0.,d=.004,font='LiberationSans-Bold',extra=0):   # Schrift mit hoch- und tiefgestellten Zeichen, Mitte bei (u,v)
    T=[(HOCH.get(c,TIEF.get(c,c)),.62 if c in HOCH or c in TIEF else 1.,.50 if c in HOCH else -.20 if c in TIEF else 0) for c in n];B_=[(breite(c,font)+.07)*s if c!=' ' else .30 for c,s,_ in T];x=u-sum(B_)*h/2
    for (c,s,y),b in zip(T,B_):
        if c!=' ':schrift(M,f,c,x+b*h/2,v+y*h,h*s,'putz',farbe,w=w,d=d,font=font,extra=extra)
        x+=b*h
def tafel_hoch(M,f,u,v,b,h,*zeilen):                           # Schiefertafel; Zeilen als Text oder als Liste (Zeichen, Ladung)
    M.kasten(f,u-b/2-.05,u+b/2+.05,v-h/2-.05,v+h/2+.05,0,.035,'planken',(.95,.70,.48),fase=.01,ohne='w');M.flaeche(f,Box(u-b/2,v-h/2,u+b/2,v+h/2),'putz',(.045,.075,.065),raster=1.,w=.038);n=len(zeilen);r={'+':'⁺','−':'⁻','2+':'²⁺','2−':'²⁻','':''}
    for i,z in enumerate(zeilen):t=z if isinstance(z,str) else ''.join(a+r[c] for a,c in z);br=sum((breite(HOCH.get(c,TIEF.get(c,c)),'LiberationSans-Bold')+.07)*(.62 if c in HOCH or c in TIEF else 1) if c!=' ' else .3 for c in t);formel(M,f,u,v+h/2-h*(i+.5)/n,t,min(h/n*.42,(b-.25)/br),(1.45,1.43,1.36),.038)
# ---------- Siedehaus ----------
def siedehaus(M,T,B,b=17.,t=20.):                              # T(name) liefert Netze fuer Teile, die wechseln
    of=(8.5,-.6,7.4,4.55,None);warm=lambda s,x:1-1.25*math.exp(-(((s-7.4)/3.6)**2+((x-6.4)/2.5)**2)**2)
    K=hs.haus(M,B,b,t,eg=4.9,og=0,ng=0,gi=6.7,first='w',unten='bruch',uton=(1.02,1.0,.98),giebel='bretter',holz=HO,offen=[of],fenster_eg=(2.35/17,14.65/17),schlote=0,laden=None,dach_=dict(maske=warm,ras=.62,eis=1.35),fenst=False)
    [M.balken(B.p(8.5+s*3.62,-.1,.06),B.p(8.5+s*3.62,4.0,.06),.34,.34,tint=HO) for s in (-1,1)];M.balken(B.p(4.3,4.02,.08),B.p(12.7,4.02,.08),.42,.36,tint=HO);[M.balken(B.p(8.5+s*3.5,2.9,.12),B.p(8.5+s*2.4,3.9,.12),.20,.18,hoch=B.w,tint=HO) for s in (-1,1)];leiste(M,B.p(4.35,4.24,.17),B.p(12.65,4.24,.17),.20,.12,quer=B.w)
    C=K['C'];tr=K['tr'];G=C.ab(0,0,.04);[fenster(M,G,b/2+x,tr+1.35,1.05,1.45,tiefe=.02,spr=(2,3),bank=None,laden=(.10,.07,.055),licht=20) for x in (-1.25,1.25)];[M.balken(C.p(b/2+s*x,tr+.2,.03),C.p(b/2+s*x,tr+6.7*(1-x/8.5)-.25,.03),.20,.14,hoch=C.w,tint=HO,ohne='w') for s in (-1,1) for x in (2.7,5.2)];M.balken(C.p(4.3,tr+3.3,.05),C.p(b-4.3,tr+3.3,.05),.24,.16,hoch=C.w,tint=HO,ohne='w');[M.kasten(C,b/2+s*.75-.5,b/2+s*.75+.5,tr+3.6,tr+4.7,.0,.03,'planken',(.42,.34,.29),ohne='w') for s in (-1,1)]
    holzschild(M,C.ab(0,0,.03),'SIEDEHAUS',8.5,tr+.62,6.6,.90,.56)
    # Dampfhaube auf dem First: Lamellen, durch die der Dampf abzieht
    fy=tr+6.7;H=F(C.p(b/2,fy-.55,-3.6),-C.w,UP);l=7.6;[(M.kasten(F(H.p(0,0,s*.95),H.u*s,UP),*(sorted((0,s*l))),-.4,.34,-.10,0,'planken',(.62,.50,.42)),[M.balken(H.p(x,-.4,s*.95),H.p(x,1.62,s*.95),.16,.16,tint=HO) for x in np.linspace(.08,l-.08,6)],[M.kasten(F(H.p(0,.46+i*.22,s*.92),H.u*s,ein(UP*.8+H.w*s*-.6)),*(sorted((0,s*l))),-.12,.12,-.012,.012,'planken',np.array((.70,.56,.47))*(.9+.05*(i%3))) for i in range(5)]) for s in (-1,1)]
    for x,s in ((0,-1),(l,1)):M.kasten(F(H.p(x,0,-.95*s),H.w*s,UP),0,1.9,-.4,1.62,-.05,0,'planken',(.62,.50,.42))
    satteldach(M,H.p(0,1.62,-.95),H.u,H.w,l,1.9,.72,'schindel',(1,.96,.92),ue=.38,og=(.35,.35),holz=HO,dick=.07,schnee=.24,ras=.7,eis=.8)
    # innen
    a0,a1,d=.45,b-.45,11.2;raum(M,B,a0,a1,.40,d,.02,4.72,('quader',(.70,.67,.64)),('bruch',(.82,.79,.77)),('planken',(.44,.35,.30)),lo=Box(of[0]-3.7,-1,of[0]+3.7,3.95),balken=(1.9,4.0,6.1,8.2,10.2),ho=BRAUN*1.1)
    P=B.ab(8.5,0,-5.9);pb,pt_=3.0,2.0;M.kasten(P,-pb-.22,pb+.22,0,.74,-pt_-.22,pt_+.22,'ziegel',(.86,.74,.70),fase=.025,ohne='v',teil=.8);[M.flaeche(P.ab(x,0,pt_+.225),bogen(0,.12,.86,.44,.20,8),'putz',(.02,.018,.016),raster=9) for x in (-1.75,0,1.75)];[bogenring(M,P.ab(x,0,pt_+.22),0,.12,.86,.44,.20,'quader',STEIN*.7,breite=.13,vor=.012) for x in (-1.75,0,1.75)]
    for x in (-1.75,0,1.75):
        for i in range(9):r=M.rng;s=r.uniform(.035,.065);q=zufallsrahmen(r,P.p(x+r.uniform(-.32,.32),.15+r.uniform(0,.07),pt_+.26+r.uniform(0,.05)),UP,1.);(T('nach_k4') if (i%3 or x) else M).kasten(q,-s*1.6,s*1.6,-s*.6,s*.6,-s*.7,s*.7,'putz',(.95,.36+.09*(i%3),.10),fase=.01,extra=GLUT)
    RO=(.44,.34,.30)                                            # Pfanne aus genieteten Eisenblechen
    for f,w in ((P.ab(-pb,0,pt_),2*pb),(F(P.p(pb,0,pt_),-P.w,UP),2*pt_),(F(P.p(pb,0,-pt_),-P.u,UP),2*pb),(F(P.p(-pb,0,-pt_),P.w,UP),2*pt_)):
        e_=.012*(w==2*pt_);M.kasten(f,-.04+e_,w+.04-e_,.74,1.14,-.04,.04,'rost',RO,teil=1.2);M.kasten(f,-.06,w+.06,1.12,1.17-e_,-.07,.07,'eisen',(.42,.38,.36),teil=1.4);[M.dreh(f.p(.2+i*(w-.4)/round(w/.42),.92,.04),[(.022,0),(.016,.012),(0,.014)],6,'eisen',(.45,.40,.38),achse=f.w) for i in range(round(w/.42)+1)]
        n=round(w/.34)
        for i in range(n):r=M.rng;kr=r.uniform(.05,.11);M.dreh(f.p(w*(i+r.uniform(.2,.8))/n,1.0+r.uniform(-.02,.03),-.06-kr*.4),[(kr*1.3,-.05),(kr,.03),(kr*.5,.07),(0,.08)],7,'schnee',(1.22,1.21,1.19))    # Salzkruste am Rand
    M.trocken=1.;M.quad(P.p(-pb,.78,pt_),P.p(pb,.78,pt_),P.p(pb,.78,-pt_),P.p(-pb,.78,-pt_),'schnee',(.92,.92,.93),teil=.6);S_=T('sole_pfanne');S_.quad(P.p(-pb+.03,1.03,pt_-.03),P.p(pb-.03,1.03,pt_-.03),P.p(pb-.03,1.03,-pt_+.03),P.p(-pb+.03,1.03,-pt_+.03),'schnee',(.42,.47,.49),teil=.5,extra=WASSER)
    # Brodenfang aus Brettern: fuehrt den Dampf nach oben
    un=[P.p(a*(pb+.35),2.85,w*(pt_+.35)) for a,w in ((-1,-1),(1,-1),(1,1),(-1,1))];ob=[P.p(a*1.5,4.72,w*1.0) for a,w in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4):j=(k+1)%4;blatt(M,[un[j],un[k],ob[k],ob[j]],('planken',(.70,.56,.47)),('planken',(.40,.33,.29)));M.balken(un[k],un[j],.14,.14,tint=HO*1.1);[M.balken(un[k],ob[k],.12,.12,tint=HO*1.1)]
    [M.rohr([un[k],un[k]+UP*1.85],.014,'eisen',EIS,n=5) for k in range(4)]
    # Salzfuder auf Trockengestellen, Rechen, Saecke, Bottiche, Holzform
    R=B.ab(0,0,-d);V=regal(M,R,1.1,6.2,.55,2.75,.52,3)+[];V2=regal(M,R,10.8,15.9,.55,2.75,.52,3)
    for V_,u0 in ((V,1.1),(V2,10.8)):[salzstock(M,R.p(u0+.32+i*.40+M.rng.uniform(-.02,.02),v,.27+M.rng.uniform(-.03,.03)),.145,.42+.02*(i%3)) for v in V_[:3] for i in range(12) if M.rng.random()<.93]
    tr_=B.ab(3.0,0,-7.6);M.kasten(tr_,-1.15,1.15,.35,.42,-.62,.62,'planken',(1.0,.78,.60));[M.kasten(tr_,*q,'planken',(1.05,.82,.62),fase=.01) for q in ((-1.18,1.18,.35,.86,.58,.64),(-1.18,1.18,.35,.86,-.64,-.58),(-1.18,-1.12,.35,.86,-.6,.6),(1.12,1.18,.35,.86,-.6,.6))];[M.balken(tr_.p(x,0,z),tr_.p(x,.36,z),.10,.10,tint=HO*1.4) for x in (-1,1) for z in (-.5,.5)];haufen(M,*tr_.p(0,.60,0),.78,.52,'schnee',(1.2,1.19,1.17),5,flach=1.5,kiste=(tr_,1.11,.57))
    for x,z,n in ((14.6,-3.0,4),(13.9,-3.5,3)):
        for i in range(n):sack(M,*B.p(x+M.rng.uniform(-.08,.08),.02+.25*i,z+M.rng.uniform(-.06,.06)),M.rng.uniform(-.3,.3)+1.57,.86,.52,.28,(1.12,1.0,.80))
    [(M.rohr([B.p(x,.05,-10.6),B.p(x+.12,2.9,-11.05)],.022,'planken',(1.35,1.05,.75),n=6),M.balken(B.p(x-.34,.10,-10.6),B.p(x+.34,.10,-10.6),.05,.14,layer='planken',tint=(1.2,.95,.7),fase=0)) for x in (7.3,8.3,9.2)]
    [bottich(M,B.p(x,.02,z),r_,h_,f_) for x,z,r_,h_,f_ in ((13.6,-7.4,.62,.80,1),(14.9,-8.3,.46,.62,0))]
    L=[haengelampe(M,B.p(u,4.6,w),.75) for u,w in ((2.6,-4.2),(14.4,-5.4),(8.5,-10.2))];M.trocken=0.
    return dict(lampen=[B.p(8.5+s*4.55,3.1,0) for s in (-1,1)],innen=L,pfanne=P.p(0,1.05,0),feuer=[P.p(x,.32,pt_+.3) for x in (-1.75,0,1.75)],first=H.p(l/2,1.6,0),B=B,K=K,P=P)
def bottich(M,p,r=.6,h=.8,voll=1):                             # Holzbottich mit Eisenreifen, voll Salz oder leer
    p=np.asarray(p,float);n=round(r*2*math.pi/.13)
    for i in range(n):a=2*math.pi*(i+.5)/n;q=F(p+v3(math.cos(a)*r,0,math.sin(a)*r),(-math.sin(a),0,math.cos(a)),UP);M.kasten(q,-math.pi*r/n+.004,math.pi*r/n-.004,0,h*(1+.0*(i%3)),-.02,.02,'planken',np.array((1.05,.80,.58))*M.rng.uniform(.85,1.1),teil=1.)
    [M.dreh(p+UP*y,[(r+.022,0),(r+.03,.0),(r+.03,.05),(r+.022,.05)],20,'eisen',(.5,.46,.44)) for y in (h*.16,h*.76)];M.dreh(p,[(0,.06),(r-.02,.06)][::-1],n,'planken',(.5,.38,.3)) if not voll else haufen(M,p[0],p[1]+h*.74,p[2],r-.03,.26,'schnee',(1.2,1.19,1.17),3)
# ---------- Waagehaus: grosse Balkenwaage unter dem vorspringenden Giebel ----------
def waagehaus(M,B,b=12.,t=11.):                                # Drehpunkt der Waage in K['waage']; Balken und Schalen sind eigene bewegliche Teile
    K=hs.haus(M,B,b,t,eg=3.55,og=3.35,gi=4.4,first='w',unten='putz',uton=PUTZE['weiss'],oben='planken',giebel='bretter',holz=HO,laden=GRUENL,tuer_u=.5,fenster_eg=(.17,.83),og1=2.5,schlote=1,fenst=False,vor=0);C=K['C'];tr=K['tr'];z=2.05
    hs.giebelwand(M,C,b,tr,4.4,0,'bretter',PUTZE['weiss'],HO,1,fenst=False)                                                   # mit og1 laesst haus() den vorderen Giebel weg
    for s in (-1,1):                                            # Streben und Pfetten tragen das Vordach
        x=b/2+s*(b/2-.35);M.balken(B.p(x,tr-.30,-.2),B.p(x,tr-.30,2.35),.26,.28,tint=HO);M.balken(B.p(x,tr-2.5,.05),B.p(x,tr-.45,1.9),.22,.22,tint=HO)
    M.balken(B.p(.2,tr-.02,z),B.p(b-.2,tr-.02,z),.30,.34,tint=HO);[M.balken(B.p(b/2+s*2.2,tr+.1,z),B.p(b/2+s*.12,tr+3.0,z),.20,.18,hoch=B.w,tint=HO) for s in (-1,1)];M.balken(B.p(b/2,tr,z),B.p(b/2,tr+4.0,z),.24,.22,hoch=B.w,tint=HO)
    holzschild(M,B.ab(0,0,z+.17),'WAAGEHAUS',b/2,tr+.55,5.0,.70,.56);M.rohr([B.p(b/2,tr-.18,z),B.p(b/2,tr-1.02,z)],.045,'eisen',EIS,n=8);M.dreh(B.p(b/2,tr-1.12,z-.11),[(0,0),(.17,0),(.17,.22),(0,.22)],18,'kupfer',MESS,achse=B.w,extra=BLANK)
    return dict(tuer=K['tu'],waage=B.p(b/2,tr-1.12,z),lampen=[B.p(b/2+s*1.8,2.75,0) for s in (-1,1)],K=K)
def waagebalken(M,l=2.45):                                     # Ursprung = Drehpunkt; laengs z (Nord-Sued), Zeiger nach unten
    f=F((0,0,0),(0,0,1),UP);p=Polygon([(-l,.0),(-l*.5,.05),(-.25,.20),(.25,.20),(l*.5,.05),(l,.0),(l,-.07),(l*.5,-.05),(.22,-.10),(-.22,-.10),(-l*.5,-.05),(-l,-.07)][::-1]);platte(M,f,p.buffer(.028,join_style=2),-.05,.05,'kupfer',(1.0,.70,.30),extra=BLANK);platte(M,f,p.buffer(-.012,join_style=2),.05,.056,'putz',(.42,.06,.05),rueck=False,extra=LACK);platte(M,f,p.buffer(-.012,join_style=2),-.056,-.05,'putz',(.42,.06,.05),extra=LACK)
    for s in (-1,1):M.dreh((0,-.03,s*l),[(.0,-.06),(.075,-.06),(.075,.06),(0,.06)],12,'kupfer',MESS,achse=(1,0,0),extra=BLANK)
    M.kasten(f,-.022,.022,-.92,-.08,-.075,-.055,'eisen',(.75,.10,.06));M.dreh((0,.26,0),[(.0,-.07),(.08,-.03),(.09,.03),(.04,.10),(0,.14)],12,'kupfer',GOLDTON,extra=BLANK)
def waagschale(M,tief=2.75,r=.70):                             # Ursprung = Aufhaengung; Schale haengt an drei Ketten
    [M.rohr([(0,-.03,0),(0,-.28,0)],.018,'kupfer',MESS,n=5,extra=BLANK)];M.dreh((0,-.36,0),[(0,0),(.07,.03),(.05,.09),(0,.10)],10,'kupfer',MESS,extra=BLANK)
    for i in range(3):a=i*2*math.pi/3+.5;M.rohr([(0,-.32,0),(math.cos(a)*r*.96,-tief+.10,math.sin(a)*r*.96)],.016,'kupfer',MESS,n=5,extra=BLANK)
    M.dreh((0,-tief,0),[(0,-.02),(r*.55,.0),(r*.9,.05),(r,.13),(r*1.03,.13),(r*.93,.03),(r*.56,-.03),(0,-.05)][::-1],28,'kupfer',(.92,.62,.30),extra=BLANK);M.dreh((0,-tief,0),[(r*.975,.118),(r*.9,.064),(r*.55,.014),(0,-.005)],28,'kupfer',(.75,.50,.26),extra=BLANK)
def block(M,c,s,ton,text,layer='putz',extra=LACK,h=None):      # Wuerfel mit Formel auf zwei Seiten
    c=np.asarray(c,float);h=h or s;q=F(c,(0,0,1),UP);M.kasten(q,-s,s,0,2*h,-s,s,layer,ton,fase=.03,extra=extra,teil=.8)
    for g in (F(c,(0,0,1),UP),F(c,(0,0,-1),UP)):formel(M,g,0,h,text,s*.72,(1.5,1.48,1.4) if sum(ton)<2.2 else (.08,.07,.07),s+.002,.012)
# ---------- Gitterwerk ----------
def gitterwerk(M,B,b=14.,t=13.):
    of=(7.,-.6,5.6,4.35,.8);K=hs.haus(M,B,b,t,eg=4.25,og=2.75,gi=4.8,first='w',unten='putz',uton=PUTZE['rosa'],oben='blockholz',giebel='bretter',holz=HO,laden=GRUENL,licht=250,offen=[of],fenster_eg=(2.15/14,11.85/14),schlote=1);bogenring(M,B,7.,0,5.6,3.75,.8,'quader',STEIN,breite=.38,vor=.06);holzschild(M,B.ab(0,0,.02),'GITTERWERK',7.,4.62,5.6,.66,.56,(.05,.13,.10))
    a0,a1,d=.45,b-.45,7.6;raum(M,B,a0,a1,.40,d,.02,4.15,('planken',(1.05,.80,.60)),('putz',(1.12,1.04,.92)),('planken',(.62,.50,.42)),lo=bogen(*of,12),balken=(1.8,3.8,5.8))
    for f,l in ((B.ab(0,0,-d),(a0,a1)),(F(B.p(a0,0,-.4),-B.w,UP),(0,d-.4)),(F(B.p(a1,0,-d),B.w,UP),(0,d-.4))):M.kasten(f,*l,.02,1.0,0,.03,'planken',(.72,.52,.38),ohne='wvuU',teil=1.2);M.kasten(f,*l,1.0,1.06,0,.06,'planken',(.95,.68,.48),fase=.01,ohne='wuU',teil=1.6)
    T_=B.ab(7.,0,-4.3);M.kasten(T_,-1.5,1.5,.70,.78,-.75,.75,'planken',(1.15,.88,.64),fase=.015,teil=1.);[M.balken(T_.p(x,0,z),T_.p(x,.72,z),.13,.13,tint=(.95,.76,.6)) for x in (-1.3,1.3) for z in (-.6,.6)]    # Werktisch mit dem Gitter, aus dem spaeter Leiti springt
    g=F(T_.p(0,1.36,0),ein(B.u*.92+B.w*.39),UP);gitter(M,g.o,3,.42,.085,.135,stab=.014,f=g);M.kasten(F(T_.p(0,.78,0),g.u,UP),-.55,.55,0,.05,-.55,.55,'planken',(.5,.36,.28),fase=.01);[M.rohr([T_.p(x,.80,.45),T_.p(x+.10,.80,.62)],.014,'eisen',(.6,.6,.62),n=6) for x in (-1.2,-1.1,1.1)]
    for x,n,c,r in ((-1.15,7,NA,.055),(1.10,6,CL,.085)):kiste(M,*T_.p(x,.78,-.35),math.degrees(math.atan2(B.u[0],B.u[2])),.52,.40,.16,('putz',(.3,.25,.2)));[ion(M,T_.p(x-.17+.17*(i%3),.92+.03*(i//6),-.45+.17*(i//3%2)),r,c,10) for i in range(n)]
    # zwei Sockel: links schwebt das Kochsalz-Gitter zum Drehen (betrieb.js setzt es hierher), rechts steht MgO
    for x,tk,ta,rk,ra,a,n in ((3.0,NA,CL,.10,.18,.30,'NaCl'),(11.0,MG,OX,.085,.155,.27,'MgO')):
        S_=B.ab(x,0,-2.6);M.kasten(S_,-.62,.62,0,.80,-.62,.62,'planken',(.70,.50,.36),fase=.02,ohne='v',teil=1.);M.kasten(S_,-.68,.68,.80,.86,-.68,.68,'planken',(1.0,.74,.52),fase=.012);x<7 or gitter(M,S_.p(0,.88+a+ra,0),3,a,rk,ra,tk,ta,stab=0,f=F(S_.o,ein(B.u*.9-B.w*.43),UP));M.kasten(S_,-.30,.30,.42,.70,.62,.64,'putz',(1.5,1.46,1.36));formel(M,S_,0,.56,n,.15,(.07,.06,.05),.64)
    W_1=B.ab(0,0,-d);V=regal(M,W_1,1.0,4.3,1.35,3.05,.36,3,(.72,.54,.40))
    for i,v in enumerate(V[:3]):
        for j in range(5):c,r=((NA,.075),(CL,.12),(MG,.07),(OX,.11),(CA,.085))[(i+j)%5];kiste(M,*W_1.p(1.38+j*.64,v,.18),math.degrees(math.atan2(B.u[0],B.u[2])),.50,.28,.14,('putz',(.3,.25,.2)));[ion(M,W_1.p(1.24+j*.64+.14*k,v+.12,.17),r,c,8) for k in range(3)]
    tafel_hoch(M,W_1,10.2,2.30,3.6,1.45,'Na⁺ + Cl⁻ → NaCl','Mg²⁺ + O²⁻ → MgO','Ca²⁺ + 2 Cl⁻ → CaCl₂');tafel_hoch(M,W_1,7.,2.45,1.7,.62,'+ und − = 0');L=[haengelampe(M,B.p(u,4.1,w),.6) for u,w in ((3.6,-3.6),(10.4,-3.6))];M.trocken=0.
    return dict(lampen=[B.p(7.+s*3.75,3.0,0) for s in (-1,1)],innen=L,tisch=T_.p(0,1.36,0),modell=B.p(3.,1.70,-2.6),K=K)
# ---------- Salzladen ----------
def salzladen(M,B,b=11.,t=10.):
    tb=(5.5,-.6,2.5,3.45,.45);fe=[(2.05,.85,2.5,2.0,.25),(8.95,.85,2.5,2.0,.25)];TK=np.array(GRUENL)
    K=hs.haus(M,B,b,t,eg=3.75,og=2.7,gi=4.4,first='w',unten='putz',uton=PUTZE['ocker'],oben='blockholz',giebel='bretter',holz=HO,laden=GRUENL,offen=[tb,*fe],schlote=1);[gewaende(M,B,*f,ton=STEIN,schluss=True) for f in fe];gewaende(M,B,5.5,0,2.5,2.85,.45,br=.18,ton=STEIN,schluss=True)
    for f in fe:                                                # Fensterrahmen ohne Scheibe
        u,v,w_,h_,s_=f;p=bogen(*f,10);i_=bogen(u,v+.06,w_-.14,h_-.13,s_,10);M.flaeche(B,p.difference(i_),'lack',TK,raster=1.2,w=-.12);M.flaeche(B,p.difference(i_),'lack',TK,raster=1.2,w=-.18,rueck=True);M.leibung(B,i_,-.12,-.18,'lack',TK*.8,teil=.8);[M.kasten(B,u+x-.024,u+x+.024,v+.06,v+h_-.14,-.18,-.12,'lack',TK,ohne='vV') for x in (-.42,.42)];M.kasten(B,u-w_/2,u+w_/2,v-.10,v+.014,-.02,.15,'lack',TK,fase=.012,ohne='w')
    [M.kasten(F(B.p(5.5+s*1.24,0,-.42),-B.w,UP),0,1.05,.06,2.42,-.03,.03,'lack',TK,fase=.01) for s in (-1,1)];M.kasten(B,3.9,7.1,-.35,.03,-.40,.5,'quader',STEIN*.86,fase=.025,ohne='v',teil=1.);holzschild(M,B.ab(0,0,.02),'SALZLADEN',5.5,4.08,4.8,.64,.56,tuple(TK*.8))
    a0,a1,d=.40,b-.40,8.7;v0=.03;raum(M,B,a0,a1,.40,d,v0,3.60,('planken',(1.35,1.02,.76)),('putz',(1.28,1.16,.96)),('planken',(.80,.64,.52)),lo=unary_union([bogen(*o,10) for o in [tb,*fe]]),balken=(1.9,3.7,5.5,7.3))
    for f,l in ((B.ab(0,0,-d),(a0,a1)),(F(B.p(a0,0,-.4),-B.w,UP),(0,d-.4)),(F(B.p(a1,0,-d),B.w,UP),(0,d-.4))):M.kasten(f,*l,v0,1.0,0,.03,'planken',(.72,.52,.38),ohne='wvuU',teil=1.2);M.kasten(f,*l,1.0,1.06,0,.06,'planken',(.95,.68,.48),fase=.01,ohne='wuU',teil=1.6)
    r=M.rng;I=lambda u,w,g=0:au_rahmen(B,u,v0,w,g);aus={}
    # Mineralwasser: Kisten mit gruenen Flaschen, auf dem Tisch eine Flasche mit grossem Etikett
    Q=I(8.6,-3.3);M.kasten(Q,-.75,.75,0,.80,-.38,.38,'planken',(.82,.60,.44),fase=.015,ohne='v',teil=1.);M.kasten(Q,-.82,.82,.80,.86,-.45,.45,'planken',(1.1,.82,.58),fase=.012)
    fl=lambda p,s=1.,c=(.10,.52,.38):(M.dreh(p,[(0,0),(.040*s,0),(.042*s,.01),(.042*s,.19*s),(.016*s,.25*s),(.015*s,.31*s)],12,'putz',c,extra=LACK),M.dreh(np.asarray(p)+UP*.305*s,[(.019*s,0),(.019*s,.025*s),(0,.026*s)],8,'eisen',(.9,.9,.95)),M.dreh(np.asarray(p)+UP*.065*s,[(.0432*s,0),(.0432*s,.09*s)],12,'putz',(1.5,1.52,1.55)))
    [fl(Q.p(-.60+.13*(i%4),.86,-.28+.13*(i//4))) for i in range(12)];fl(Q.p(.28,.86,.05),1.7);e=Q.ab(-.22,.86,.33);M.kasten(F(e.p(0,0,0),e.u,ein(UP-e.w*.35)),-.27,.27,0,.30,-.004,.004,'putz',(1.5,1.52,1.55));q=F(e.p(0,0,0),e.u,ein(UP-e.w*.35));[formel(M,q,0,.245-.075*i,t_,.034,(.05,.12,.35),.004,.0008) for i,t_ in enumerate(('Mineralwasser','Ca²⁺  120 mg/l','Mg²⁺   30 mg/l','Na⁺   10 mg/l'))];aus['etikett']=Q.p(.05,1.05,.15)
    # Salzkristalle unter der Lupe
    Q=I(2.4,-3.3);M.kasten(Q,-.75,.75,0,.80,-.38,.38,'planken',(.82,.60,.44),fase=.015,ohne='v',teil=1.);M.kasten(Q,-.82,.82,.80,.86,-.45,.45,'planken',(1.1,.82,.58),fase=.012);M.dreh(Q.p(0,.86,.02),[(0,.0),(.24,.0),(.26,.012),(.25,.02),(0,.014)],24,'putz',(.06,.08,.16),extra=LACK)
    for i in range(16):s_=r.uniform(.018,.040);a=r.uniform(0,6.28);l=.19*math.sqrt(r.random());salzwuerfel(M,F(Q.p(math.cos(a)*l,.874+s_,.02+math.sin(a)*l),(math.cos(a*3),0,math.sin(a*3)),UP),s_,s_,s_,(1.36,1.34,1.34),.006)
    o=Q.p(0,1.13,.10);ax=ein(UP*.86+Q.w*.5);M.dreh(o-ax*.012,[(.150,0),(.172,0),(.172,.024),(.150,.024),(.150,0)],26,'kupfer',MESS,achse=ax,extra=BLANK,glatt=False);M.rohr([o+Q.u*.165,Q.p(.34,1.08,-.02),Q.p(.40,.88,-.08)],.012,'kupfer',MESS,n=6,extra=BLANK);M.dreh(Q.p(.40,.86,-.08),[(.08,0),(.08,.02),(.02,.03)],14,'kupfer',MESS,extra=BLANK);aus['kristall']=Q.p(0,.98,.02)
    # Kochecke mit Herd: eiserner Ofen, Pfanne mit Salz
    Q=I(2.2,-7.55);M.kasten(Q,-.80,.80,.08,.84,-.42,.42,'ziegel',(.95,.84,.80),fase=.02,teil=.8);M.kasten(Q,-.86,.86,.84,.90,-.48,.48,'eisen',(.24,.23,.23),fase=.01);M.kasten(Q,-.30,.30,.24,.60,.42,.45,'eisen',(.20,.19,.19),fase=.01);M.kasten(Q,-.22,.22,.30,.38,.45,.455,'putz',(.95,.40,.10),extra=GLUT,ohne='w');M.dreh(Q.p(.05,.90,.02),[(0,-.012),(.235,-.012),(.285,.06),(.27,.06),(.22,0),(0,0)],22,'eisen',(.16,.16,.17));M.dreh(Q.p(.05,.90,.02),[(0,.036),(.12,.030),(.235,.014)][::-1],18,'schnee',(1.25,1.24,1.22));M.rohr([Q.p(.31,.95,.08),Q.p(.72,1.01,.24)],.017,'eisen',(.16,.16,.17),n=7);M.dreh(Q.p(-.5,.9,-.1),[(0,0),(.15,0),(.16,.16),(.17,.17),(.15,.17),(.14,.02),(0,.015)],18,'kupfer',(1.05,.46,.24),extra=BLANK);M.dreh(Q.p(-.55,.84,-.30),[(.09,0),(.09,2.7)],12,'eisen',(.25,.24,.24));aus['schmelz']=Q.p(.05,1.02,.05)
    # Ladentisch mit Waage, Regale voller Salzglaeser, Kraeuterbueschel
    Q=I(7.2,-6.3);M.kasten(Q,-1.9,1.9,0,.98,-.30,.30,'planken',(.78,.52,.36),fase=.015,ohne='v',teil=1.);M.kasten(Q,-2.0,2.0,.98,1.03,-.38,.38,'planken',(1.05,.74,.50),fase=.012,teil=1.2);[M.kasten(Q,x-.40,x+.40,.18,.84,.30,.315,'planken',(.62,.40,.28),fase=.008,ohne='w') for x in (-1.38,-.46,.46,1.38)];[salzglas(M,Q.p(-1.6+.2*i,1.03,-.12),.07,.18,(ROSA,(1.3,1.28,1.25),(.75,1.02,.62))[i%3]) for i in range(5)];haufen(M,*Q.p(.35,1.03,0),.20,.13,'schnee',(1.2,1.19,1.17),7);M.dreh(Q.p(1.2,1.03,0),[(.13,0),(.13,.02),(.015,.04),(.012,.36),(0,.38)],14,'kupfer',MESS,extra=BLANK);M.rohr([Q.p(.98,1.36,0),Q.p(1.42,1.36,0)],.008,'kupfer',MESS,n=6,extra=BLANK);[M.dreh(Q.p(x,1.12,0),[(0,0),(.07,.004),(.085,.02),(.075,.016),(0,.008)],14,'kupfer',MESS,extra=BLANK) for x in (.98,1.42)];[M.rohr([Q.p(x,1.36,0),Q.p(x+e,1.13,0)],.0025,'kupfer',MESS,n=3) for x in (.98,1.42) for e in (-.07,.07)]
    W_2=B.ab(0,0,-d);V=regal(M,W_2,5.1,9.9,1.30,3.0,.30,3,(.78,.58,.42))
    for i,v in enumerate(V[:3]):
        for j in range(17):
            u=5.35+j*.27
            if (i*7+j)%9==0:kristallgruppe(M,W_2.p(u,v,.16),UP,.09,4,(ROSA,HELLROSA)[j%2],.4,.012);continue
            salzglas(M,W_2.p(u,v,.16),r.uniform(.055,.075),r.uniform(.15,.23),((1.3,1.28,1.25),ROSA,(.78,1.02,.62),(1.3,1.28,1.25),(1.15,1.0,.70),(.70,.68,.66))[(i*5+j)%6])
    f=F(B.p(a1,0,-d),B.w,UP);[(M.rohr([f.p(u,2.75,.10),f.p(u,2.55,.12)],.005,'putz',(.7,.6,.4),n=3),[M.dreh(f.p(u+e*.05,2.12+abs(e)*.03,.12),[(0,0),(.05,.10),(.03,.38),(.008,.46)],6,'wald',(.62,.95,.42)) for e in (-1,0,1)]) for u in (5.6,6.1,6.6)];M.rohr([f.p(5.3,2.76,.10),f.p(6.9,2.76,.10)],.018,'planken',(1.1,.85,.6),n=6)
    for x,z,k in ((9.7,-1.5,3),(9.2,-1.2,2)):[sack(M,*B.p(x,v0+.24*i,z),1.6+r.uniform(-.3,.3),.74,.46,.26,(1.12,1.0,.80)) for i in range(k)]
    kr=B.p(1.15,v0,-1.35);kristallgruppe(M,kr,UP,.42,6,ROSA,.5);L=[haengelampe(M,B.p(u,3.5,w),.40) for u,w in ((5.5,-2.6),(3.0,-6.0),(8.0,-5.4))];M.trocken=0.
    return dict(lampen=[B.p(5.5+s*1.72,2.9,0) for s in (-1,1)],innen=L,K=K,**aus)
def gasthof(M,B,b=12.,t=11.):
    K=hs.haus(M,B,b,t,eg=3.2,og=2.65,ng=2,gi=4.0,first='w',unten='putz',uton=PUTZE['blau'],oben='blockholz',giebel='bretter',holz=HO,laden=ROT,lauben=(.06,.94),gauben=(1,1),tuer_u=.5,schlote=2);C=K['C'];hs.laube(M,C,b*.16,b*.84,3.2+2.65+.02,holz=K['holz']);[hs.kasten_gruen(M,C.ab(0,0,1.02),x,3.2+.62+2.65*j,1.05) for j in (0,1) for x in ((1.7,4.0,8.0,10.3) if not j else (3.2,6.0,8.8))]
    q=ausleger(M,B,8.9,2.95,.85);platte(M,q,Box(-.42,-.30,.42,.30),-.02,.02,'lack',BRETT);beidseits(M,q,lambda g:(schrift(M,g,'GASTHOF',0,.13,.115,'putz',SCHRIFT,w=.02,d=.006),schrift(M,g,'SALZSTOCK',0,-.09,.105,'putz',SCHRIFT,w=.02,d=.006)));return dict(tuer=K['tu'],lampen=[B.p(b/2-1.6,2.7,0)],K=K)
# ---------- Marktplatz ----------
def sockel(M,c,r=2.9):                                          # runder Sockel: zwei Stufen mit dicken Schneepolstern, Kupferfuss; liefert die Hoehe des Fusses
    c=np.asarray(c,float);M.dreh(c,[(r,-.3),(r,.30),(r-.04,.34),(r-.75,.34),(r-.75,.66),(r-.79,.70),(0,.70)],48,'quader',STEIN*.92,umf=2*math.pi*r)
    for ri,ra,y in ((r-.78,r+.02,.33),(.62,r-.75,.69)):            # Schnee liegt auf den Stufen, vorn (Sueden) etwas weggetreten
        n=64;G=[]
        for q,h in ((0,-.03),(.02,.09),(.10,.15),(.5,.17),(.88,.14),(.97,.08),(1.03,-.05)):
            G.append([])
            for i in range(n+1):a=2*math.pi*i/n;w=.82+.18*math.sin(3*a+ri)+.10*math.sin(7*a+2);tr_=1-.62*math.exp(-((math.sin(a)-1)/.16)**2) if math.sin(a)>0 else 1;rr=ri+(ra-ri)*q;G[-1].append(c+v3(math.cos(a)*rr,y+h*w*tr_,math.sin(a)*rr))
        gitterhaut(M,G,'schnee')
    M.dreh(c+UP*.70,[(.60,0),(.60,.06),(.46,.12),(.30,.22),(.22,.42),(.20,.70),(.30,.84),(.46,.90),(.46,.96),(.40,.985),(0,.985)],28,'kupfer',(1.0,.62,.40),extra=BLANK);return 1.68
def ionenpaar(M,a=.74):                                        # erstes Paar: Natrium-Ion und Chlorid-Ion beruehren sich, beide mit Ladungszeichen
    rk,ra=a*.36,a*.64;ion(M,(-a/2,.0,0),rk,NA,22);ion(M,(a/2,.0,0),ra,CL,26);[plusminus(M,F((x,0,s*(r_-.004)),(s,0,0),UP),z,r_*.9) for x,r_,z in ((-a/2,rk,'+'),(a/2,ra,'−')) for s in (-1,1)]
def marktgitter(M,j,a=.74):gitter(M,(0,0,0),3,a,a*.36,a*.605,stab=0,k=16,nur=j)            # eine Schicht des grossen Gitters: gegensaetzliche Ionen beruehren sich fast
def wundersalz(M,x,y,z,g):                                     # Salvatores Stand; das Schild haengt stadt.py daran (vorher, nachher)
    def waren(M,f):
        r=M.rng;M.trocken=1.
        for i in range(4):
            for j in range(2):p=f.p(.32+i*.36,.88,-.14-.34*j);M.dreh(p,[(0,0),(.10,.0),(.125,.06),(.115,.15),(.05,.19),(.075,.24),(0,.235)],9,'putz_alt',((1.35,1.28,1.12),(1.30,.62,.55))[(i+j)%2]);M.dreh(p+UP*.178,[(.056,0),(.060,.012),(.056,.024)],9,'putz',(.75,.06,.05))
        kristallgruppe(M,f.p(2.05,.88,-.30),UP,.26,6,ROSA,.5,.02);M.kasten(f,.05,.42,.90,1.12,.10,.125,'putz',(1.5,1.4,.9));schrift(M,f,'5 TALER',.235,1.01,.062,'putz',(.45,.04,.03),w=.125,d=.003,font='LiberationSans-Bold');M.trocken=0.
    f=marktstand(M,x,y,z,g,(1.35,.44,.08),waren);b,t=2.6,1.5
    schneeplatte(M,f.p(-.16,2.14,.58),f.u,ein(UP*.52-f.w*2.1),b*1.12,2.16,.17,(1,1,1,1),.42,.8);sack(M,*f.p(-.42,0,-.4),1.5,.8,.5,.3,(1.12,1.0,.8));sack(M,*f.p(-.45,.27,-.42),1.7,.72,.46,.27,(1.12,1.0,.8));kiste(M,*f.p(b+.42,0,-.30),g,.62,.5,.36,('salzfels',(1.3,.66,.60),SALZ));return f
def standschild(M,f,text,ton=(.36,.05,.04)):q=f.ab(1.3,2.98,.10);[M.balken(f.p(u,2.2,.0),f.p(u,3.2,.06),.06,.06) for u in (.12,2.48)];holzschild(M,q,text,0,0,2.75,.50,.40,ton)
def schlitten(M,x,y,z,g,seed=3,voll=True):                                # Hornschlitten mit rosa Salzwuerfeln
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),UP);h=np.array((.95,.72,.52))
    for s in (-1,1):
        w=s*.42;M.rohr([f.p(-1.05,.05,w),f.p(-.4,.04,w),f.p(.6,.04,w),f.p(.95,.10,w),f.p(1.22,.30,w),f.p(1.36,.62,w*.96),f.p(1.34,.95,w*.90)],[.032,.034,.034,.034,.032,.028,.022],'planken',h,n=7);[M.balken(f.p(u,.05,w),f.p(u,.36,w),.06,.06,tint=h*.9) for u in (-.8,0,.7)];M.balken(f.p(-1.0,.38,w),f.p(1.0,.38,w),.07,.06,tint=h)
    [M.kasten(f,u-.09,u+.09,.40,.43,-.52,.52,'planken',h*1.05*M.rng.uniform(.88,1.08),fase=.006) for u in np.arange(-.9,.95,.2)];r=np.random.default_rng(seed)
    for u,v,w,s,k in ((-.52,.43,-.22,.23,0),(-.05,.43,.20,.21,1),(-.48,.43,.27,.18,2),(.42,.43,-.12,.25,0),(-.02,.43,-.26,.17,1),(.45,.43,.32,.15,2),(-.24,.86,-.02,.19,0),(.26,.90,.02,.14,1)) if voll else ():salzwuerfel(M,F(f.p(u,v+s,w),ein(f.u+f.w*r.uniform(-.5,.5)),UP),s,s,s,np.array((ROSA,HELLROSA,(1.36,.78,.70))[k])*r.uniform(.92,1.08),.02)
    M.rohr([f.p(1.30,.60,-.38),f.p(1.75,.30,-.10),f.p(2.1,.06,.2),f.p(2.3,.02,.05)],.012,'putz',(.75,.62,.42),n=5)
