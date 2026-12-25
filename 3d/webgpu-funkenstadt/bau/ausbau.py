# Ausbau zum vollstaendigen Spiel: Schriftzuege, Labor-Schild, Suppenkueche, Brunnen, Bus, Haltestelle, Schautafeln, Sandburg, Haufen, Wimpel, Anker
import cv2
from PIL import Image,ImageDraw,ImageFont
from haeuser import *
LEUCHT,LACK,BLANK=5,6,7                         # Sonderwerte: Leuchtfarbe, Autolack, blankes Metall (Farbe = Toenung)
SPAN,KORN=8,10                                  # Gemische: mit Eisenspaenen, mit Sandkoernern gesprenkelt
FARBE=dict(petrol=(.075,.21,.235),creme=(.80,.70,.50),rot=(.55,.055,.035),gelb=(.80,.50,.05),chrom=(.80,.80,.80),kupfer=(.92,.50,.30),messing=(.85,.62,.28),schwarz=(.022,.023,.026))
def rahmen(x,y,z,g):return F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0))   # g=0: Front schaut nach Westen, 90: nach Sueden
def haut(M,G,layer,tint=(1,1,1),extra=0,uvs=1.,mitte=None,rueck=0,_um=False):    # glatte Flaeche aus einem Punktgitter [Reihe][Punkt]; mitte = Punkt auf der Innenseite; rueck: Innenseite dazu (Helligkeit)
    G=np.asarray(G,float);a,b=G.shape[:2];du=np.gradient(G,axis=0);dv=np.gradient(G,axis=1);n=np.cross(du,dv);n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9);um=mitte is not None and (n*(G-np.asarray(mitte,float))).sum()<0;um=um!=_um;n=-n if um else n
    lu=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G[:,b//2],axis=0),axis=1))]);lv=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G[a//2],axis=0),axis=1))])
    U=np.stack(np.meshgrid(lv,lu),-1)*uvs;I=[]
    for i in range(a-1):
        for j in range(b-1):q=i*b+j;I+=[q,q+b,q+1,q+1,q+b,q+b+1] if not um else [q,q+1,q+b,q+1,q+b+1,q+b]
    M.add(G.reshape(-1,3),n.reshape(-1,3),U.reshape(-1,2),I,layer,tint,extra)
    if rueck:haut(M,G,layer,np.asarray(tint)*rueck,extra,uvs,mitte,0,True)
_GL={}
def glyphe(c,font):
    if (c,font) in _GL:return _GL[c,font]
    fo=ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/{font}.ttf',480);cap=fo.getbbox('H');s=1/(cap[3]-cap[1]);b=fo.getlength(c);im=Image.new('L',(int(b)+200,900));ImageDraw.Draw(im).text((100,100),c,255,font=fo)
    K,H_=cv2.findContours((np.array(im)>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);pt=lambda k:[((x-100)*s,(100+cap[3]-y)*s) for x,y in k[:,0]];L=[]
    for i,k in enumerate(K):
        if H_[0][i][3]<0 and len(k)>8:
            lo=[];j=H_[0][i][2]
            while j>=0:lo+=[pt(K[j])] if len(K[j])>8 else [];j=H_[0][j][0]
            L.append(Polygon(pt(k),lo).simplify(.006).buffer(0))
    _GL[c,font]=(L,b*s);return _GL[c,font]
def schrift(M,f,text,u,v,h,layer='putz',tint=(1,1,1),w=0.,d=.02,extra=0,font='LiberationSerif-Bold',weit=.06): # Buchstaben als Koerper, Mitte bei (u,v), Hoehe der Grossbuchstaben h
    from shapely.affinity import affine_transform as af
    br=sum(glyphe(c,font)[1]+weit for c in text)-weit;x=u-br*h/2
    for c in text:
        L,b=glyphe(c,font)
        for p in L:
            for q in (p.geoms if hasattr(p,'geoms') else [p]):
                q=af(q,(h,0,0,h,x,v-h/2));M.flaeche(f,q,layer,tint,raster=99,w=w+d,extra=extra)
                if d>.004:
                    M.leibung(f,Polygon(q.exterior),w+d,w,layer,np.asarray(tint)*.75,aussen=True,teil=99)
                    for r in q.interiors:M.leibung(f,Polygon(r),w+d,w,layer,np.asarray(tint)*.6,teil=99)
        x+=(b+weit)*h
def platte(M,f,p,w0,w1,layer,tint=(1,1,1),extra=0,rueck=True,raster=99): # Umriss mit Dicke, auf Wunsch mit Rueckseite
    M.flaeche(f,p,layer,tint,raster=raster,w=w1,extra=extra);M.leibung(f,Polygon(p.exterior),w1,w0,layer,np.asarray(tint)*.8,aussen=True,teil=99)
    for r in p.interiors:M.leibung(f,Polygon(r),w1,w0,layer,np.asarray(tint)*.7,teil=99)
    if rueck:M.flaeche(f,p,layer,tint,raster=raster,w=w0,extra=extra,rueck=True)
def kolben(u,v,s=1.):                          # Umriss eines Erlenmeyerkolbens (Fuss bei v)
    h=[(.36,0),(.42,.03),(.43,.09),(.13,.66),(.13,.90),(.17,.92),(.17,.97)];p=[(x,y) for x,y in h]+[(-x,y) for x,y in h[::-1]];return Polygon([(u+x*s,v+y*s) for x,y in p])
# ---------- Trennlabor: Schriftbrett ueber dem Tor, Ausleger mit leuchtendem Kolben ----------
def laborschild(M,f,b):
    p=Box(b/2-1.62,3.98,b/2+1.62,4.66);M.kasten(f,b/2-1.70,b/2+1.70,3.90,4.74,.0,.05,'lack',(.18,.34,.36),fase=.012,ohne='w',teil=1.2);platte(M,f,p.buffer(.05).difference(p.buffer(.012)),.05,.075,'kupfer',FARBE['messing'],extra=BLANK,rueck=False);schrift(M,f,'TRENNLABOR',b/2,4.32,.275,'putz',FARBE['messing'],w=.05,d=.028,extra=BLANK,weit=.08)
    for s in (-1.4,1.4):M.kasten(f,b/2+s-.03,b/2+s+.03,3.72,3.92,0,.12,'eisen',(.35,.36,.4),ohne='w')
    # Ausleger: Ebene quer zur Hauswand, damit man ihn vom Kai aus schon von weitem sieht
    e=(.30,.31,.35);o=f.p(b/2-2.55,3.35,0);g=F(o,f.w,f.v);M.rohr([g.p(0,1.30),g.p(.5,1.38),g.p(1.18,1.34),g.p(1.30,1.22)],.026,'eisen',e,n=7);M.rohr([g.p(0,.55),g.p(.10,.98),g.p(.44,1.31)],.02,'eisen',e,n=6);M.dreh(g.p(0,1.30),[(.10,0),(.10,.03),(.05,.05)],10,'eisen',e,achse=f.w);M.dreh(g.p(0,.55),[(.08,0),(.08,.03),(.04,.05)],10,'eisen',e,achse=f.w)
    for x in (.50,1.12):M.rohr([g.p(x,1.36),g.p(x,1.16)],.010,'eisen',e,n=5)
    c=(.81,.66);k=Polygon([(c[0]+.52*math.cos(t),c[1]+.52*math.sin(t)) for t in np.linspace(0,2*math.pi,40,endpoint=False)]);i=k.buffer(-.045);platte(M,g,k.difference(i),-.045,.045,'eisen',FARBE['messing'],extra=BLANK);platte(M,g,i,-.012,.012,'lack',(.12,.22,.24))
    K=kolben(c[0],c[1]-.40,.80);fl=K.buffer(-.028).intersection(Box(-9,-9,9,c[1]-.06))
    for s in (1,-1):
        q=g if s>0 else F(g.p(2*c[0],0,0),-g.u,g.v);M.flaeche(q,K.difference(K.buffer(-.022)),'putz',(.95,.95,.9),raster=99,w=.018);M.flaeche(q,fl,'putz',(.16,.95,.50),raster=99,w=.022,extra=LEUCHT)
        for x,y,r in ((.75,.42,.035),(.90,.50,.026),(.83,.62,.020)):M.flaeche(q,Polygon([(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(0,6.2832,10,endpoint=False)]),'putz',(.75,1.35,.95),raster=99,w=.026,extra=LEUCHT)
# ---------- Suppenkueche ----------
def herd(M,x,y,z,g):
    f=rahmen(x,y,z,g);b,t,h=1.30,1.10,.66;f=f.ab(-b/2,0,t/2);ob=[bogen(b*q,.10,.42,.40,.16,8) for q in (.28,.72)];v=Box(0,0,b,h)
    for p in ob:v=v.difference(p)
    M.flaeche(f,v,'ziegel',(1.02,.95,.92),raster=.4)
    for p in ob:M.leibung(f,p,0,-.30,'ziegel',(.6,.45,.4),teil=.4);x0,y0,x1,y1=p.bounds;M.quad(f.p(x0,y0,-.14),f.p(x1,y0,-.14),f.p(x1,y1,-.14),f.p(x0,y1,-.14),'putz',(1,1,1),uv=[(x0*2.2,0),(x1*2.2,0),(x1*2.2,-1),(x0*2.2,-1)],extra=FEUER);bogenring(M,f,(x0+x1)/2,y0,x1-x0,y1-y0,.16,'ziegel2',(1.05,1,1),breite=.10,vor=.012)
    for a,c,d in ((F(f.p(b,0,0),-f.w,f.v),t,0),(F(f.p(0,0,-t),f.w,f.v),t,0),(F(f.p(b,0,-t),-f.u,f.v),b,0)):M.flaeche(a,Box(0,0,c,h),'ziegel',(1,.95,.92),raster=.45)
    M.kasten(f,-.05,b+.05,h,h+.07,-t-.05,.05,'quader',(1.0,.97,.92),fase=.015,teil=.5);M.kasten(f,-.04,b+.04,-.1,.07,-t-.04,.04,'feldstein',(1,1,1),fase=.015,ohne='v')
    c=f.p(b/2,h+.07,-t/2);ku=FARBE['kupfer'];M.dreh(c,[(.0,.0),(.24,.01),(.40,.08),(.49,.22),(.50,.36),(.46,.48),(.435,.52),(.47,.545),(.475,.57),(.44,.575),(.42,.52),(.42,.44)],30,'kupfer',ku,extra=BLANK)
    for s in (-1,1):M.rohr([c+f.u*s*(.47+.10*math.sin(a))+f.w*.14*math.cos(a)+v3(0,.46+.03*math.sin(a),0) for a in np.linspace(0,math.pi,9)],.016,'eisen',(.35,.36,.4),n=6)
    return c
def suppe(M,c,farbe=(.36,.16,.045)):          # Suppe im Kessel mit Gemuese und Kelle
    r=np.random.default_rng(5);n=26;M.add([c+v3(0,.462,0)]+[c+v3(math.cos(a)*.425,.46,math.sin(a)*.425) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]*(n+1),sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),'putz',farbe,extra=LACK)
    for i in range(15):a,q=r.uniform(0,6.28),.37*math.sqrt(r.random());s=r.uniform(.018,.032);M.kasten(F(c+v3(math.cos(a)*q,.462,math.sin(a)*q),(math.cos(a*3),0,math.sin(a*3)),(0,1,0)),-s,s,-.01,r.uniform(.006,.018),-s,s,'putz',[(1.05,.36,.05),(.30,.55,.10),(1.1,.85,.35)][i%3],fase=.004,ohne='v')
def kelle(M,c):M.dreh(c+v3(.12,.45,.1),[(0,0),(.05,.01),(.07,.05),(.066,.05),(.045,.018),(0,.01)],12,'eisen',FARBE['chrom'],extra=BLANK);M.rohr([c+v3(.18,.49,.1),c+v3(.24,.66,.12),c+v3(.36,1.02,.17),c+v3(.40,1.05,.19)],.011,'eisen',FARBE['chrom'],n=6)
def tisch(M,f,b,t,h,tint=(1,.95,.88)):
    M.kasten(f,-b/2,b/2,h-.05,h,-t/2,t/2,'planken',tint,fase=.008,quer=False,teil=.7)
    for u in (-b/2+.08,b/2-.08):
        for w in (-t/2+.08,t/2-.08):M.balken(f.p(u,-.02,w),f.p(u,h-.05,w),.07,.07,tint=(.9,.82,.75))
    for w in (-t/2+.08,t/2-.08):M.balken(f.p(-b/2+.08,h-.14,w),f.p(b/2-.08,h-.14,w),.04,.10,tint=(.9,.82,.75))
def schale(M,p,r=.10,farbe=(.95,.9,.8),inhalt=None):
    M.dreh(p,[(0,.0),(r*.45,.0),(r*.5,.012),(r*.9,.045),(r,.075),(r*.94,.077),(r*.84,.050),(r*.4,.022),(0,.018)],16,'putz',farbe,extra=LACK)
    if inhalt:n=14;M.add([p+v3(0,.056,0)]+[p+v3(math.cos(a)*r*.86,.055,math.sin(a)*r*.86) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]*(n+1),sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),'putz',inhalt,extra=LACK)
def aufsteller(M,x,y,z,g,text,h=.13,b=1.0,farbe=(.18,.34,.36)):   # Klapptafel
    f=rahmen(x,y,z,g);k=.18
    for s in (1,-1):
        q=F(f.p(-b/2*s,0,.30*s),f.u*s,ein(f.v*1.0-f.w*s*k));M.kasten(q,0,b,.12,1.05,-.03,0,'lack',farbe,fase=.008);M.kasten(q,.04,b-.04,.20,.98,0,.012,'putz',(.10,.12,.12),ohne='w')
        for u in (.03,b-.03):M.balken(q.p(u,0,-.01),q.p(u,1.10,-.01),.05,.045,tint=(.95,.85,.75))
        for i,t_ in enumerate(text):schrift(M,q,t_,b/2,.78-i*.24,h,'putz',(1.5,1.45,1.3),w=.012,d=.003)
# ---------- Brunnen ----------
def brunnen(M,x,y,z,g):
    c=v3(x,y,z);f=rahmen(x,y,z,g);n=16;M.dreh(c,[(1.06,-.4),(1.06,.02),(.98,.06),(.96,.78)],n,'feldstein',(1.02,1.0,.96),glatt=False,umf=6.4);M.dreh(c,[(.72,.80),(.72,-.75)],n,'feldstein',(.62,.60,.56),glatt=False,umf=4.6)
    for i in range(n):
        a0,a1=2*math.pi*i/n+.015,2*math.pi*(i+1)/n-.015;p=lambda a,r,h:c+v3(math.cos(a)*r,h,math.sin(a)*r);h0,h1=.76,.90+M.rng.uniform(-.01,.012);t=np.array((1.04,1.0,.94))*M.rng.uniform(.88,1.08)
        M.quad(p(a1,1.05,h0),p(a0,1.05,h0),p(a0,1.05,h1),p(a1,1.05,h1),'quader',t);M.quad(p(a0,.68,h0),p(a1,.68,h0),p(a1,.68,h1),p(a0,.68,h1),'quader',t);M.quad(p(a1,1.05,h1),p(a0,1.05,h1),p(a0,.68,h1),p(a1,.68,h1),'quader',t);M.quad(p(a0,1.05,h0),p(a1,1.05,h0),p(a1,.96,h0),p(a0,.96,h0),'quader',t*.7)
        for a,s in ((a0,1),(a1,-1)):q=[p(a,.68,h0),p(a,1.05,h0),p(a,1.05,h1),p(a,.68,h1)];M.quad(*(q if s<0 else q[::-1]),'quader',t*.6)
    H=2.28;ho=(.92,.80,.70)
    for s in (-1,1):M.balken(f.p(s*.88,.80,0),f.p(s*.88,H,0),.15,.15,tint=ho);M.balken(f.p(s*.88,H-.50,0),f.p(s*.88,H-.04,.52),.08,.09,tint=ho);M.balken(f.p(s*.88,H-.50,0),f.p(s*.88,H-.04,-.52),.08,.09,tint=ho);M.balken(f.p(s*.88,H,-.80),f.p(s*.88,H,.80),.12,.12,tint=ho)
    M.balken(f.p(-1.0,H+.02,0),f.p(1.0,H+.02,0),.10,.12,tint=ho)
    for s in (1,-1):            # Satteldach mit Pfannen
        a=ein(f.v*.62-f.w*s*.80);q=F(f.p(-1.22*s,H-.06,s*.98),f.u*s,a);M.flaeche(q,Box(0,0,2.44,1.23),'pfannen',(1.15,.95,.85),raster=.6,off=(.3,.2));M.flaeche(q,Box(0,0,2.44,1.23),'planken',(.6,.52,.46),raster=1.3,w=-.05,rueck=True)
        for u in (0,2.44):M.balken(q.p(u,0,-.03),q.p(u,1.22,-.03),.05,.09,hoch=q.w,tint=(.85,.75,.66))
        M.balken(q.p(0,0,-.03),q.p(2.44,0,-.03),.05,.07,hoch=q.w,tint=(.85,.75,.66))
    M.rohr([f.p(-1.24,H+.71,0),f.p(1.24,H+.71,0)],.07,'pfannen',(1.1,.92,.82),n=8)
    for s in (-1,1):p=Polygon([(-.80,H),(.80,H),(0,H+.62)]);q=F(f.p(s*.90,0,0),f.w*s*-1,f.v);M.flaeche(q,p,'planken',(.95,.85,.75),raster=.8,w=.02);M.flaeche(q,p,'planken',(.6,.5,.45),raster=1.5,w=-.02,rueck=True)
    # Welle mit Kurbel und Seil
    ax=f.u;M.dreh(f.p(-.80,1.52,0),[(.05,0),(.075,.02),(.075,1.58),(.05,1.60)],12,'balken',(1.05,.95,.85),achse=ax);M.rohr([f.p(.80,1.52,0),f.p(1.06,1.52,0),f.p(1.06,1.26,.10),f.p(1.24,1.26,.10)],.020,'eisen',(.35,.36,.40),n=7);M.dreh(f.p(1.10,1.26,.10),[(.0,0),(.028,.0),(.028,.16),(0,.16)],8,'balken',achse=ax)
    M.rohr([f.p(-.24+i/60*.44,1.52+math.sin(i*.9)*.093,math.cos(i*.9)*.093) for i in range(61)],.016,'balken',(1.6,1.4,1.05),n=5);M.rohr([f.p(.20,1.52,.095),f.p(.20,1.30,.115),f.p(.12,1.18,.62),f.p(.06,1.21,.78)],.015,'balken',(1.6,1.4,1.05),n=5)
def brunnenwasser(M,x,y,z,tint,extra=WASSER):n=20;c=v3(x,y+.62,z);M.add([c]+[c+v3(math.cos(a)*.73,0,math.sin(a)*.73) for a in np.linspace(0,2*math.pi,n,endpoint=False)],(0,1,0),[(0,0)]*(n+1),sum([[0,(i+1)%n+1,i+1] for i in range(n)],[]),'putz',tint,extra=extra)
# ---------- Bus der Linie 7 (Haubenbus) ----------
def bus(M,f):                                  # f: u nach vorn, v hoch, w nach rechts; Ursprung hinten auf dem Boden
    pe,cr,ch,sw=(FARBE[k] for k in ('petrol','creme','chrom','schwarz'));W=1.08;BO,GU,DA=.52,1.40,2.62;P=lambda u,v,w:f.p(u,v,w)
    st=[(.92-.92*math.sin(a),W-.40*(1-math.cos(a)),DA-.50*(1-math.cos(a))) for a in np.linspace(1.5,0,9)]+[(u,W,DA) for u in np.linspace(1.3,4.6,8)]+[(4.68+.46*math.sin(a),W-.26*(1-math.cos(a)),DA-.24*(1-math.cos(a))) for a in np.linspace(.0,1.5,8)]
    se=lambda W_,D_,n=23,e=4.6:[(-W_*math.copysign(abs(math.cos(t))**(2/e),math.cos(t)),GU+(D_-GU)*abs(math.sin(t))**(2/e)) for t in np.linspace(0,math.pi,n)]
    MI=P(2.8,1.3,0);haut(M,[[P(u,v,w) for w,v in se(W_,D_)] for u,W_,D_ in st],'putz',cr,LACK,mitte=MI)
    for s in (-1,1):haut(M,[[P(u,v,s*W_*k) for v,k in ((GU,1),(1.1,1.012),(.8,1.0),(BO,.975))] for u,W_,_ in st],'putz',pe,LACK,mitte=MI)
    for (u,W_,D_),um in ((st[0],1),(st[-1],0)):
        o=[(w,v) for w,v in se(W_,D_)];un=[(-W_,GU),(-W_*.975,BO),(W_*.975,BO),(W_,GU)];q=F(P(u,0,0),f.w*(1 if um else -1),f.v);sg=1 if um else -1
        M.flaeche(q,Polygon([(w*sg,v) for w,v in o]).buffer(0),'putz',cr,raster=9,extra=LACK);M.flaeche(q,Polygon([(w*sg,v) for w,v in un]).buffer(0),'putz',pe,raster=9,extra=LACK)
    zier=lambda a,b,w,h=.034,t=.014:M.kasten(F(P(0,0,0),f.u,f.v),a,b,GU-h/2,GU+h/2,min(w,w+t*math.copysign(1,w)),max(w,w+t*math.copysign(1,w)),'eisen',ch,extra=BLANK)
    def scheibe(q,p,r=.05,t_=.016):           # Glas mit Zierrahmen auf einer Flaeche
        p=p.buffer(-r).buffer(r,quad_segs=3);M.flaeche(q,p,'putz',(.9,1.,M.rng.random()*2),raster=9,w=.006,extra=GLAS+8);platte(M,q,p.buffer(.022,quad_segs=3).difference(p.buffer(-.004,quad_segs=3)),0,t_,'eisen',ch,extra=BLANK,rueck=False)
    for s in (-1,1):
        zier(.95,4.66,s*W);q=F(P(0,GU+.06,s*(W+.002)),f.u*s,f.v);L=[(.96,1.60),(1.68,2.32),(2.40,3.04),(3.12,3.76)]+([(3.92,4.60)] if s<0 else [])
        for a,b in L:scheibe(q,Box(*((a,.02,b,.66) if s>0 else (-b,.02,-a,.66))))
        M.kasten(F(P(0,0,0),f.u,f.v),1.9,5.34,.36,.42,*((.92,1.20) if s>0 else (-1.20,-.92)),'eisen',(.22,.22,.24),fase=.01)
    # Tuer rechts vorn: zwei Fluegel mit hohen Scheiben
    q=F(P(0,0,W+.012),f.u,f.v);M.kasten(q,3.88,4.62,.60,2.12,-.01,.001,'putz',cr,extra=LACK,ohne='w')
    for a,b in ((3.92,4.23),(4.27,4.58)):scheibe(q,Box(a,1.02,b,2.05),.04,.012);M.kasten(q,a,b,.66,.94,.006,.012,'putz',pe,extra=LACK,ohne='w')
    M.rohr([P(4.25,1.0,W+.05),P(4.25,1.34,W+.05)],.012,'eisen',ch,n=6)
    u=st[-1][0]+.004;q=F(P(u,0,0),-f.w,f.v)
    for a,b in ((-.71,-.03),(.03,.71)):scheibe(q,Box(a,1.52,b,2.08),.07)
    M.kasten(q,-.62,.62,2.14,2.38,-.02,.05,'putz',sw,fase=.012,extra=LACK,ohne='w');M.flaeche(q,Box(-.57,2.175,.57,2.345),'putz',(1.0,.80,.42),raster=9,w=.052,extra=LEUCHT);schrift(M,q,'LINIE 7',0,2.26,.105,'putz',(.03,.03,.03),w=.052,d=.004,font='LiberationSans-Bold',weit=.10)
    q=F(P(st[0][0]-.004,0,0),f.w,f.v);scheibe(q,Box(-.46,1.55,.46,1.92),.08)
    for s in (-1,1):M.dreh(P(.10,1.12,s*.52),[(0,.05),(.05,.045),(.06,0)][::-1],12,'putz',(1.3,.10,.05),achse=-f.u,extra=LEUCHT)
    # Haube, Kuehlergrill
    hs_=[(5.05,.60,1.42),(5.35,.585,1.40),(5.7,.55,1.37),(6.05,.505,1.33),(6.35,.465,1.29),(6.52,.45,1.265)];hq=lambda W_,D_,n=17,e=3.2:[(-W_*math.copysign(abs(math.cos(t))**(2/e),math.cos(t)),.62+(D_-.62)*abs(math.sin(t))**(2/e)) for t in np.linspace(0,math.pi,n)]
    haut(M,[[P(u,v,w) for w,v in hq(W_,D_)] for u,W_,D_ in hs_],'putz',pe,LACK,mitte=P(5.8,.8,0));u,W_,D_=hs_[-1];q=F(P(u,0,0),-f.w,f.v);p=Polygon(hq(W_,D_));platte(M,q,p.buffer(.012).difference(p.buffer(-.055)),-.02,.05,'eisen',ch,extra=BLANK,rueck=False);M.flaeche(q,p,'putz',sw,raster=9,w=.002,extra=LACK)
    for i in range(-5,6):x=i*.066;h_=max(v for w,v in hq(W_-.05,D_-.05) if abs(w)>=abs(x)-.03);M.rohr([q.p(x,.66,.03),q.p(x,h_-.01,.03)],.011,'eisen',ch,n=5)
    M.dreh(P(6.58,1.30,0),[(.0,0),(.03,.0),(.022,.03),(.03,.06),(.0,.09)],10,'eisen',ch,extra=BLANK)
    for s in (-1,1):
        for i in range(6):M.kasten(F(P(5.45+i*.10,1.0,s*(.572-i*.012)),f.u*s,f.v),-.02*s if s>0 else -.03,.03 if s>0 else .02,-.13,.13,0,.012,'putz',np.array(pe)*.7,extra=LACK,ohne='w')
        # Kotfluegel vorn und hinten
        haut(M,[[P(5.95+math.cos(a)*(R+d),.43+math.sin(a)*(R+d),s*w) for w,d in ((.42,.00),(.58,.03),(.76,.035),(.93,.02),(1.05,-.03),(1.10,-.11))] for a,R in zip(np.linspace(-.12,math.pi*.98,17),np.linspace(.56,.60,17))],'putz',pe,LACK,mitte=P(5.95,.43,s*.7))
        haut(M,[[P(1.35+math.cos(a)*(R+d),.43+math.sin(a)*(R+d),s*w) for w,d in ((1.04,.04),(1.12,.04),(1.19,.01),(1.22,-.08))] for a,R in zip(np.linspace(-.05,math.pi*1.02,17),np.full(17,.56))],'putz',pe,LACK,mitte=P(1.35,.43,s*1.0))
        q=F(P(1.35,.43,s*(W*1.012+.004)),f.u*s,f.v);M.flaeche(q,Polygon([(.53*math.cos(t),max(.12,.53*math.sin(t))) for t in np.linspace(0,math.pi,18)]+[(-.53,.09),(.53,.09)]).buffer(0),'putz',sw,raster=9,w=.008)
        for u in (1.35,5.95):
            o=P(u,.43,s*(.90 if u<3 else .84));ax=f.w*s;M.dreh(o,[(.0,-.02),(.36,-.02),(.42,.0),(.435,.04),(.435,.16),(.42,.20),(.36,.215),(.27,.20),(.262,.17)],26,'putz',sw,achse=ax);M.dreh(o,[(.265,.165),(.25,.15),(.20,.135),(.13,.17),(.125,.19),(.10,.215),(.0,.225)],22,'putz',cr,achse=ax,extra=LACK);M.dreh(o,[(.10,.214),(.09,.235),(.05,.25),(0,.255)],14,'eisen',ch,achse=ax,extra=BLANK)
        o=P(6.36,1.02,s*.74);M.dreh(o,[(.0,-.24),(.06,-.22),(.12,-.13),(.152,.0),(.158,.03),(.145,.04)],18,'eisen',ch,achse=f.u,extra=BLANK);M.dreh(o,[(.146,.03),(.11,.052),(.06,.064),(0,.068)],16,'putz',(1.2,1.1,.85),achse=f.u,extra=LAMPE);M.rohr([P(6.28,.96,s*.74),P(6.24,.78,s*.74)],.022,'eisen',ch,n=6)
        M.rohr([P(4.98,1.70,s*.86),P(5.10,1.76,s*1.18)],.010,'eisen',ch,n=5);M.dreh(P(5.12,1.74,s*1.20),[(0,-.015),(.075,-.01),(.08,.01),(.0,.012)],12,'eisen',ch,achse=-f.u,extra=BLANK)
    M.rohr([P(6.42,.55,-1.12),P(6.70,.55,-1.0),P(6.78,.55,-.6),P(6.80,.55,0),P(6.78,.55,.6),P(6.70,.55,1.0),P(6.42,.55,1.12)],.045,'eisen',(.9,.9,.92),n=8);M.rohr([P(.02,.55,-.95),P(-.10,.55,-.6),P(-.12,.55,.6),P(.02,.55,.95)],.045,'eisen',(.9,.9,.92),n=8)
    # Dachgepaeck
    for s in (-1,1):M.rohr([P(1.0,DA+.12,s*.62),P(3.9,DA+.12,s*.62)],.014,'eisen',ch,n=5)
    for u in (1.0,1.97,2.93,3.9):M.rohr([P(u,DA-.04,-.62),P(u,DA+.12,-.62)],.012,'eisen',ch,n=5);M.rohr([P(u,DA-.04,.62),P(u,DA+.12,.62)],.012,'eisen',ch,n=5);M.balken(P(u,DA+.02,-.66),P(u,DA+.02,.66),.05,.04,tint=(1,.9,.8))
    for u,w,b,t,h,c in ((1.45,-.2,.72,.46,.26,(.95,.55,.30)),(2.35,.15,.86,.52,.30,(.55,.30,.20)),(1.5,.35,.5,.36,.2,(.35,.45,.45))):
        q=F(P(u-b/2,DA+.05,w-t/2),f.u,f.v);M.kasten(q,0,b,0,h,0,t,'lack',c,fase=.02,ohne='v')
        for x in (.18,.78):M.kasten(q,b*x,b*x+.045,-.0,h+.008,-.008,t+.008,'balken',(.6,.5,.42),ohne='v')
def haltestelle(M,x,y,z,g):
    f=rahmen(x,y,z,g);e=(.36,.37,.40);M.dreh((x,y,z),[(.19,0),(.17,.05),(.06,.09),(.036,.14),(.034,2.72),(.05,2.74),(.0,2.80)],12,'eisen',e);k=lambda r,n=36:Polygon([(r*math.cos(t),2.36+r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)])
    for s in (1,-1):
        q=f if s>0 else F(f.o,-f.u,f.v);gr=(.02,.22,.09);M.flaeche(q,k(.29),'putz',FARBE['gelb'],raster=9,w=.05,extra=LACK);M.flaeche(q,k(.32).difference(k(.265)),'putz',gr,raster=9,w=.053,extra=LACK);schrift(M,q,'H',0,2.36,.27,'putz',gr,w=.052,d=.004,font='LiberationSans-Bold')
        M.flaeche(q,Box(-.36,1.66,.36,1.94),'putz',FARBE['gelb'],raster=9,w=.045,extra=LACK);schrift(M,q,'LINIE 7',0,1.80,.125,'putz',(.03,.03,.03),w=.045,d=.004,font='LiberationSans-Bold')
    M.leibung(f,k(.32),.053,-.053,'eisen',e,aussen=True,teil=9);M.leibung(f,Box(-.36,1.66,.36,1.94),.045,-.045,'eisen',e,aussen=True,teil=9)
# ---------- Schautafeln am Weg des Salzes ----------
def sinnbild(art):
    kr=lambda x,y,r,n=20:Polygon([(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]);L=[]
    if art=='sonne':L=[kr(0,.04,.11)]+[Polygon([(math.cos(a-.10)*.15,.04+math.sin(a-.10)*.15),(math.cos(a)*.235,.04+math.sin(a)*.235),(math.cos(a+.10)*.15,.04+math.sin(a+.10)*.15)]) for a in np.arange(8)*math.pi/4]
    elif art=='wind':
        for y,l,r in ((.12,.20,.055),(.0,.27,.065),(-.12,.14,.05)):
            t=np.linspace(-math.pi/2,math.pi*.75,14);L.append(LineString([(-.24,y)]+[(l-.08+r*math.cos(a),y+r+r*math.sin(a)) for a in t]).buffer(.016,quad_segs=2))
    else:L=[Polygon([(0,.25),(.05,.13),(.12,.06),(.15,-.05),(.11,-.15),(0,-.20),(-.11,-.15),(-.15,-.05),(-.11,.04),(-.05,.02),(-.045,.13)]).difference(Polygon([(0,.02),(.05,-.06),(.04,-.13),(-.04,-.13),(-.05,-.06)]))]
    return L
def schautafel(M,x,y,z,g,titel,art):
    from shapely.affinity import translate
    f=rahmen(x,y,z,g);b=1.50;ho=(.95,.82,.70)
    for s in (-1,1):M.balken(f.p(s*b/2,-.3,0),f.p(s*b/2,2.12,0),.11,.11,tint=ho);M.dreh(f.p(s*b/2,-.05,0),[(.17,0),(.14,.10),(.06,.14)],9,'feldstein',(1,1,1))
    M.kasten(f,-b/2+.04,b/2-.04,.86,1.92,-.03,.03,'planken',(.85,.72,.62),fase=.006,teil=.8)
    for v in (.84,1.90):M.balken(f.p(-b/2,v,.02),f.p(b/2,v,.02),.06,.08,tint=ho)
    p=Box(-.60,.95,.60,1.82);platte(M,f,p.buffer(-.03).buffer(.03),.03,.042,'putz',(1.28,1.20,.98),rueck=False,raster=.5);schrift(M,f,titel,0,1.70,.105 if len(titel)<10 else .088,'putz',(.16,.11,.07),w=.042,d=.003,weit=.09);M.flaeche(f,Box(-.50,1.605,.50,1.612),'putz',(.45,.30,.16),raster=9,w=.044)
    for q in sinnbild(art):M.flaeche(f,translate(q,0,1.29),'putz',(.62,.26,.07),raster=9,w=.045)
    for q in (-.5,.5):
        for i in range(4):M.flaeche(f,Box(q-.085,1.42-i*.075,q+.085-(.05 if i%2 else 0),1.432-i*.075),'putz',(.55,.45,.34),raster=9,w=.044)
    for s in (1,-1):a=ein(f.v*.45-f.w*s*.9);q=F(f.p(-(b/2+.16)*s,2.06,s*.34),f.u*s,a);M.kasten(q,0,b+.32,0,.40,-.03,0,'planken_grau',(.95,.88,.80),fase=.004,quer=False)
# ---------- Haufen, Sandburg, Kleinkram ----------
def haufen(M,x,y,z,r,h,layer='erde',tint=(1,1,1),saat=1,misch=None,flach=1.25,extra=0):   # misch: zweite Farbe in Flecken
    q=np.random.default_rng(saat);n,rings=28,9;P=[];U=[];I=[];TT=[];ph=q.random(8)*6.28
    for j in range(rings+1):
        t=j/rings
        for i in range(n):a=2*math.pi*i/n;w=1+.10*math.sin(2*a+ph[0])+.06*math.sin(5*a+ph[1])+.03*math.sin(9*a+ph[3]);rr=r*(1-t)*w;hh=h*(1-(1-t)**flach)-(.05 if j==0 else 0)+.03*h*math.sin(4*a+ph[2]+j*1.3)*(1-t);P.append((x+math.cos(a)*rr,y+hh,z+math.sin(a)*rr));U.append((math.cos(a)*rr,math.sin(a)*rr));TT.append(np.asarray(misch if misch is not None and math.sin(a*3+ph[4]+j*1.9)+math.sin(a*7+ph[5]-j*2.7)>.25 else tint)*q.uniform(.92,1.06))
    for j in range(rings):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;I+=[a,a+n,b,b,a+n,b+n]
    P=np.array(P);t=np.array(I).reshape(-1,3);fn=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);nn=np.zeros_like(P)
    for k in range(3):np.add.at(nn,t[:,k],fn)
    M.add(P,nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9),U,I,layer,TT,extra)
def steinchen(M,x,y,z,r,n,saat=2,g=(.03,.075),boden=None):  # einzelne Kiesel
    q=np.random.default_rng(saat)
    for i in range(n):
        a,d,s=q.uniform(0,6.28),r*math.sqrt(q.random()),q.uniform(*g);px,pz=x+math.cos(a)*d,z+math.sin(a)*d;py=(boden(px,pz) if boden else y);M.dreh((px,py-s*.25,pz),[(0,0),(s*.8,s*.12),(s,s*.45),(s*.75,s*.85),(.0,s)],7,'kies',np.array((1,.95,.88))*q.uniform(.55,1.25),umf=.2)
def sandburg(M,x,y,z,g,s=1.,voll=True):
    f=rahmen(x,y,z,g);t=np.array((.86,.76,.60));tu=lambda u,w,r,h,c=True:(M.dreh(f.p(u,-.03,w),[(r*1.16,0),(r*1.02,.05),(r*.94,h),(r*1.08,h+.015*s),(r*1.08,h+.07*s),(r*.80,h+.07*s),(r*.78,h+.03*s),(0,h+.03*s)],14,'erde',t),[M.kasten(F(f.p(u,0,w),f.u*math.cos(a)+f.w*math.sin(a),f.v),r*.82,r*1.08,h+.03,h+.12*s,-.026*s,.026*s,'erde',t*1.04,ohne='v') for a in np.arange(7)*2*math.pi/7])
    haufen(M,x,y-.02,z,1.25*s if voll else .8*s,.16*s,'erde',t*.95,7,flach=2.4);b=.62*s
    if voll:
        for u,w in ((-b,-b),(b,-b),(b,b),(-b,b)):tu(u,w,.17*s,.62*s)
        for a,c in (((-b,-b),(b,-b)),((b,-b),(b,b)),((-b,b),(-b,-b)),((b,b),(-b,b))):
            A,B2=f.p(a[0],0,a[1]),f.p(c[0],0,c[1]);d=ein(B2-A);L=np.linalg.norm(B2-A);q=F(A,d,f.v);M.kasten(q,.1,L-.1,0,.38*s,-.07*s,.07*s,'erde',t,fase=.012,teil=.3)
            for i in range(5):M.kasten(q,.2*s+i*(L-.4*s)/4-.045,.2*s+i*(L-.4*s)/4+.045,.37*s,.46*s,-.07*s,.07*s,'erde',t*1.04,ohne='v')
        tu(0,0,.27*s,.98*s);M.dreh(f.p(0,1.0*s,0),[(.24*s,0),(.02,.38*s),(0,.38*s)],14,'erde',t*1.08);M.rohr([f.p(0,1.3*s,0),f.p(0,1.92*s,0)],.009,'balken',(1.2,1.1,1),n=5);w_=F(f.p(0,1.86*s,0),f.u,f.v)
        for r_ in (False,True):M.flaeche(w_,Polygon([(0,0),(.34*s,-.10*s),(0,-.20*s)]),'putz',(1.1,.10,.07),raster=9,w=0,rueck=r_)
        M.flaeche(F(f.p(0,0,b+.072*s),f.u,f.v),bogen(0,0,.22*s,.28*s,.11*s),'erde',t*.35,raster=9,w=.002)
        for u,w in ((-b,-b),(b,b)):M.dreh(f.p(u,.68*s,w),[(.15*s,0),(.012,.25*s),(0,.25*s)],12,'erde',t*1.08)
    else:tu(-.1,.05,.20*s,.38*s);tu(.38,-.25,.13*s,.2*s)
def kiste(M,x,y,z,g,b,t,h,inhalt=None,tint=(1.05,.95,.85)):  # offene Holzkiste, auf Wunsch gefuellt (Schicht, Farbe)
    f=rahmen(x,y,z,g).ab(-b/2,0,t/2);d=.022
    for i in range(2):v0,v1=h*i/2+.006,h*(i+1)/2-.006;M.kasten(f,0,b,v0,v1,-d,0,'planken',tint,fase=.004);M.kasten(f,0,b,v0,v1,-t,-t+d,'planken',tint,fase=.004);M.kasten(f,0,d,v0,v1,-t+d,-d,'planken',np.array(tint)*.92);M.kasten(f,b-d,b,v0,v1,-t+d,-d,'planken',np.array(tint)*.92)
    for u in (.03,b-.03):
        for w in (.012,-t-.012):M.kasten(f,u-.03,u+.03,0,h,w-.012,w+.012,'balken',(.9,.8,.7))
    M.kasten(f,0,b,.0,.02,-t,0,'planken',np.array(tint)*.6,ohne='v')
    if inhalt:c=f.p(b/2,h*.72,-t/2);n=9;G=[[f.p(d+(b-2*d)*i/n,h*.70+.10*h*math.sin(math.pi*i/n)*math.sin(math.pi*j/n)*2.2,-t+d+(t-2*d)*j/n) for j in range(n+1)] for i in range(n+1)];haut(M,G,inhalt[0],inhalt[1],inhalt[2] if len(inhalt)>2 else 0,mitte=f.p(b/2,-9,-t/2))
def wimpel(M,a,b,durchhang=.8,abstand=.62,laternen=True):   # Schnur mit bunten Wimpeln und Lampions
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(6,int(L/abstand));p=lambda t:a*(1-t)+b*t-v3(0,4*durchhang*t*(1-t),0);M.rohr([p(t) for t in np.linspace(0,1,max(9,n//2+3))],.011,'balken',(1.5,1.35,1.05),n=4);F_=((1.25,.13,.08),(1.45,1.38,1.2),(.10,.36,.72),(1.4,.88,.10),(.12,.50,.25))
    for i in range(1,n):
        t=i/n;c=p(t);d=ein(p(t+.01)-p(t-.01));f=F(c,d,ein(v3(0,1,0)-d*d[1]));r=M.rng
        if laternen and i%5==0:k=(i//5)%3;M.dreh(c-v3(0,.36,0),[(.0,0),(.06,.0),(.115,.06),(.135,.13),(.115,.20),(.06,.26),(0,.27)],12,'putz',((1.25,.32,.08),(1.3,.85,.18),(.35,.95,.40))[k],extra=LEUCHT);M.rohr([c,c-v3(0,.10,0)],.006,'balken',n=4);continue
        q=Polygon([(-.15,0),(.15,0),(r.uniform(-.03,.03),-.38)])
        for rk in (False,True):M.flaeche(f,q,'putz',np.array(F_[i%5])*.8,raster=9,w=0,rueck=rk)
def anker_gross(M,x,y,z,g,kipp=28,s=1.):            # alter Schiffsanker, halb im Sand
    k=math.radians(kipp);f=rahmen(x,y,z,g);hoch=ein(f.v*math.sin(k)+f.u*math.cos(k));t=(1.15,.78,.58);o=f.p(0,0,0)-hoch*.45*s;qu=np.cross(hoch,f.w);qu=qu if qu[1]>0 else -qu;P=lambda a,q=0:o+hoch*a*s+qu*q*s
    M.dreh(P(0),[(.0,0),(.085*s,0),(.065*s,1.0*s),(.05*s,2.2*s),(.0,2.2*s)],10,'eisen',t,achse=hoch);A=[P(.34-.34*math.cos(a)*1.0+0*a,.92*math.sin(a)) for a in np.linspace(-1.35,1.35,17)];M.rohr(A,[.035*s+.05*s*math.cos(i/16*math.pi-math.pi/2) for i in range(17)],'eisen',t,n=8)
    for s_ in (-1,1):e=P(.30,.86*s_);q=F(e,qu*s_*.45+hoch*.9,f.w);p=Polygon([(-.10,-.02),(.10,-.16),(.34,0),(.10,.16),(-.10,.02)]);platte(M,q,Polygon([(a*s,b*s) for a,b in p.exterior.coords]),-.018,.018,'eisen',t)
    M.rohr([P(2.32+.13*math.cos(a),0)+f.w*.13*s*math.sin(a) for a in np.linspace(0,2*math.pi,17)],.022*s,'eisen',t,n=6);q=f.w;M.balken(P(1.98)-q*.95*s,P(1.98)+q*.95*s,.13*s,.15*s,hoch=hoch,tint=(.9,.8,.7))
