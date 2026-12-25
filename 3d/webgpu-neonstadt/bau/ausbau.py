# Glatte Flaechen, Schriftzuege, Platten, Bus der Linie 7 und Haltestelle
import cv2
from PIL import Image,ImageDraw,ImageFont
from haeuser import *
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
# ---------- Bus der Linie 7 (Haubenbus) ----------
def bus(M,f):                                  # f: u nach vorn, v hoch, w nach rechts; Ursprung hinten auf dem Boden
    pe,cr,ch,sw=(FARBE[k] for k in ('petrol','creme','chrom','schwarz'));W=1.08;BO,GU,DA=.52,1.40,2.62;P=lambda u,v,w:f.p(u,v,w)
    st=[(.92-.92*math.sin(a),W-.40*(1-math.cos(a)),DA-.50*(1-math.cos(a))) for a in np.linspace(1.5,0,9)]+[(u,W,DA) for u in np.linspace(1.3,4.6,8)]+[(4.68+.46*math.sin(a),W-.26*(1-math.cos(a)),DA-.24*(1-math.cos(a))) for a in np.linspace(.0,1.5,8)]
    se=lambda W_,D_,n=23,e=4.6:[(-W_*math.copysign(abs(math.cos(t))**(2/e),math.cos(t)),GU+(D_-GU)*abs(math.sin(t))**(2/e)) for t in np.linspace(0,math.pi,n)]
    M.quad(P(.05,.50,-1.02),P(5.1,.50,-1.02),P(5.1,.50,1.02),P(.05,.50,1.02),'lack',(.03,.03,.035))              # Unterseite, im nassen Boden zu sehen
    MI=P(2.8,1.3,0);haut(M,[[P(u,v,w) for w,v in se(W_,D_)] for u,W_,D_ in st],'putz',cr,LACK,mitte=MI)
    for s in (-1,1):haut(M,[[P(u,v,s*W_*k) for v,k in ((GU,1),(1.1,1.012),(.8,1.0),(BO,.975))] for u,W_,_ in st],'putz',pe,LACK,mitte=MI)
    for (u,W_,D_),um in ((st[0],1),(st[-1],0)):
        o=[(w,v) for w,v in se(W_,D_)];un=[(-W_,GU),(-W_*.975,BO),(W_*.975,BO),(W_,GU)];q=F(P(u,0,0),f.w*(1 if um else -1),f.v);sg=1 if um else -1
        M.flaeche(q,Polygon([(w*sg,v) for w,v in o]).buffer(0),'putz',cr,raster=9,extra=LACK);M.flaeche(q,Polygon([(w*sg,v) for w,v in un]).buffer(0),'putz',pe,raster=9,extra=LACK)
    zier=lambda a,b,w,h=.034,t=.014:M.kasten(F(P(0,0,0),f.u,f.v),a,b,GU-h/2,GU+h/2,min(w,w+t*math.copysign(1,w)),max(w,w+t*math.copysign(1,w)),'eisen',ch,extra=BLANK)
    def scheibe(q,p,r=.05,t_=.016):           # Glas mit Zierrahmen auf einer Flaeche
        p=p.buffer(-r).buffer(r,quad_segs=3);M.flaeche(q,p,'putz',(.9,1.,M.rng.random()*2),raster=9,w=.006,extra=DUNKEL);platte(M,q,p.buffer(.022,quad_segs=3).difference(p.buffer(-.004,quad_segs=3)),0,t_,'eisen',ch,extra=BLANK,rueck=False)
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
