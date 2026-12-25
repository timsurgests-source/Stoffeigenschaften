# Hochhaeuser: Erdgeschoss mit Laeden, Obergeschosse in fuenf Bauarten (ziegel, deko, glas, kacheln, beton), Dach mit Technik und Elementschild. Dazu einfache Nachbarbloecke mit gerechneter Fassade
from neon import *
import plan as pl
EG=4.4;OG=3.2                                     # Hoehe von Erdgeschoss und Obergeschoss
DUNKELB=(.055,.057,.066);STAHLB=(.40,.42,.46)
def abgestuft(q):return q['h']>48 and int(q['n'][1:])%4>0        # Nachbarblock mit zurueckgesetztem oberen Teil
def wandhoehe(q):                                 # Oberkante der Aussenwand ueber dem Boden
    if q['typ']=='hochhaus':return EG+max(1,int((q['h']-EG-1.)//OG))*OG
    if q['typ']!='block':return q['h']
    n=max(3,int((q['h']-EG)//OG));return EG+(int(n*.62) if abgestuft(q) else n)*OG
def seitenfrei(q,alle):                           # je Seite (vorn, rechts, links, hinten) verdeckte Stuecke [(von, bis, Hoehe)] durch angebaute Nachbarn; u wie im Rahmen der Seite
    x0,x1,z0,z1=pl.rechteck(q);g=q['g'];aus=[[],[],[],[]]
    for n in alle:
        if n is q:continue
        a0,a1,c0,c1=pl.rechteck(n)
        for wand_,nah,(p0,p1),(k0,k1) in (('z1',abs(c0-z1)<.7,(x0,x1),(a0,a1)),('z0',abs(c1-z0)<.7,(x0,x1),(a0,a1)),('x1',abs(a0-x1)<.7,(z0,z1),(c0,c1)),('x0',abs(a1-x0)<.7,(z0,z1),(c0,c1))):
            u0,u1=max(p0,k0),min(p1,k1)
            if not nah or u1-u0<.4:continue
            i={90:dict(z1=0,x1=1,x0=2,z0=3),270:dict(z0=0,x0=1,x1=2,z1=3),180:dict(x1=0,z0=1,z1=2,x0=3),0:dict(x0=0,z1=1,z0=2,x1=3)}[g][wand_]
            # Laufrichtung von u auf dieser Seite
            v={'z1':1,'z0':-1,'x1':-1,'x0':1}[wand_];l=p1-p0;a,e=(u0-p0,u1-p0) if v>0 else (p1-u1,p1-u0);aus[i].append((a,e,wandhoehe(n)))
    return aus
def seite(B,b,t,i):                               # Rahmen und Breite der vier Seiten: vorn, rechts, links, hinten (von aussen gesehen, u nach rechts)
    return ((B,b),(F(B.p(b,0,0),-B.w,B.v),t),(F(B.p(0,0,-t),B.w,B.v),t),(F(B.p(b,0,-t),-B.u,B.v),b))[i]
def ecke(i,l,w0,w1,S=(0,1,2,3),sonst=0.):          # Anfang und Ende eines Balkens rund ums Haus: vorn und hinten laeuft er ueber die Ecke, die Seiten stossen dazwischen (nie zwei Flaechen genau aufeinander, das flimmert). S = Seiten mit Balken
    a,e=[(w1 if i in (0,3) else w0) if k in S else sonst for k in {0:(2,1),1:(0,3),2:(3,0),3:(1,2)}[i]];return -a,l+e
def zu(v,u0,u1,y):return any(a-.05<u1 and e+.05>u0 and y<h for a,e,h in v)
def zimmerfenster(M,f,u0,u1,v0,v1,w,boden_,mitte=None,licht_=None,rw=3.2):      # Fensterglas; dahinter rechnet das Spiel ein Zimmer von rw Metern Breite, dessen Boden bei boden_ liegt
    m=(u0+u1)/2 if mitte is None else mitte;r=M.rng;z=(int(r.integers(12,250)) if licht_ is None else licht_)/128.;x=lambda u:u-m+rw/2
    M.add([f.p(u0,v0,w),f.p(u1,v0,w),f.p(u1,v1,w),f.p(u0,v1,w)],f.w,[(x(u0),v0-boden_),(x(u1),v0-boden_),(x(u1),v1-boden_),(x(u0),v1-boden_)],[0,1,2,0,2,3],'putz',(z,r.random()*2,r.random()*2),GLAS)
def rahmen_(M,f,u0,u1,v0,v1,w,farbe,br=.055,d=.05,spr=(1,1),layer='lack',riegel=None):     # Fensterrahmen mit Sprossen
    k=dict(ohne='w');M.kasten(f,u0,u1,v0,v0+br,w-.02,w+d,layer,farbe,**k);M.kasten(f,u0,u1,v1-br,v1,w-.02,w+d,layer,farbe,**k);M.kasten(f,u0,u0+br,v0+br,v1-br,w-.02,w+d,layer,farbe,ohne='wvV');M.kasten(f,u1-br,u1,v0+br,v1-br,w-.02,w+d,layer,farbe,ohne='wvV')
    for i in range(1,spr[0]):u=u0+(u1-u0)*i/spr[0];M.kasten(f,u-br*.42,u+br*.42,v0+br,v1-br,w-.01,w+d*.7,layer,farbe,ohne='wvV')
    for i in range(1,spr[1]):v=v0+(v1-v0)*i/spr[1] if riegel is None else riegel;M.kasten(f,u0+br,u1-br,v-br*.42,v+br*.42,w-.01,w+d*.8,layer,farbe,ohne='wuU')
def loch(M,f,u0,u1,v0,v1,tief,layer,tint,unten=None):      # Leibung eines Fensters
    a,b=(u0,v0),(u1,v1);t=np.asarray(tint)*.92
    M.quad(f.p(u0,v0,0),f.p(u0,v0,-tief),f.p(u0,v1,-tief),f.p(u0,v1,0),layer,t);M.quad(f.p(u1,v0,-tief),f.p(u1,v0,0),f.p(u1,v1,0),f.p(u1,v1,-tief),layer,t);M.quad(f.p(u0,v1,-tief),f.p(u1,v1,-tief),f.p(u1,v1,0),f.p(u0,v1,0),layer,t*.9);M.quad(f.p(u0,v0,0),f.p(u1,v0,0),f.p(u1,v0,-tief),f.p(u0,v0,-tief),unten or layer,t)
def wandnetz(M,f,b,v0,v1,oe,layer,tint,zu_=(),raster=1.25,w=0.):       # Wand mit Fensterloechern, ohne die Stuecke hinter Nachbarhaeusern
    p=Box(0,v0,b,v1);weg=[Box(a-.01,v0-1,e+.01,h) for a,e,h in zu_ if h>v0]+oe
    if weg:p=p.difference(unary_union(weg))
    M.flaeche(f,p,layer,tint,raster=raster,w=w,off=M.off)
def achsen(b,rand,ab):n=max(1,round((b-2*rand)/ab));return [rand+(b-2*rand)*(i+.5)/n for i in range(n)],(b-2*rand)/n
# ---------- Kleinteile an der Fassade ----------
def klima(M,f,u,v,s=1.):                          # Klimageraet auf Konsolen
    b,h,t=.80*s,.56*s,.30*s;M.kasten(f,u-b/2,u+b/2,v,v+h,.06,.06+t,'lack',(.62,.62,.58),fase=.018,ohne='w');M.dreh(f.p(u-.12*s,v+h/2,.062+t),[(.225*s,0),(.225*s,.012)],16,'lack',(.10,.10,.11),achse=f.w,deckel=True)
    for i in range(5):M.kasten(f,u-.34*s,u+.10*s,v+h*(.18+.16*i)-.006,v+h*(.18+.16*i)+.006,.07+t,.085+t,'lack',(.50,.50,.48),ohne='w')
    for x in (-.3,.3):M.kasten(f,u+x*s-.015,u+x*s+.015,v-.05,v,0,.06+t,'eisen',(.6,.6,.64),ohne='w');M.rohr([f.p(u+x*s,v-.32,.01),f.p(u+x*s,v-.03,t)],.012,'eisen',(.6,.6,.64),n=4)
    M.rohr([f.p(u+b/2-.05,v+.10,.05),f.p(u+b/2+.10,v+.02,.03),f.p(u+b/2+.10,v-1.6,.03)],.014,'putz',(.5,.5,.5),n=4)
def feuerleiter(M,f,u0,u1,v0,n,og=OG):            # Zickzacktreppe aus Eisen mit Podesten
    e=(.34,.33,.36);T=1.05
    for i in range(n):
        v=v0+i*og;M.kasten(f,u0,u1,v-.03,v,.02,T,'riffel',(.6,.6,.64));[M.kasten(f,u0,u1,v-.11,v-.03,w,w+.04,'eisen',e,ohne='') for w in (.04,T-.04)]
        for w0,w1,a,c in ((T,T,u0,u1),):
            M.rohr([f.p(a,v+1.0,w0),f.p(c,v+1.0,w1)],.020,'eisen',e,n=5);M.rohr([f.p(a,v+.52,w0),f.p(c,v+.52,w1)],.010,'eisen',e,n=4);[M.rohr([f.p(x,v,T),f.p(x,v+1.0,T)],.011,'eisen',e,n=4) for x in np.linspace(a,c,max(3,round((c-a)/.55)))]
        for x in (u0,u1):M.rohr([f.p(x,v+1.0,.02),f.p(x,v+1.0,T)],.018,'eisen',e,n=4);M.rohr([f.p(x,v+.52,.02),f.p(x,v+.52,T)],.010,'eisen',e,n=4)
        if i<n-1:
            a,c=(u0+.35,u1-.55) if i%2 else (u1-.35,u0+.55)
            for w in (.34,.86):M.balken(f.p(a,v,w),f.p(c,v+og,w),.03,.13,layer='eisen',tint=e,fase=0)
            k=11;[M.kasten(f,a+(c-a)*(j+.5)/k-.11,a+(c-a)*(j+.5)/k+.11,v+og*(j+.5)/k-.012,v+og*(j+.5)/k+.012,.34,.86,'riffel',(.6,.6,.64)) for j in range(k)]
    M.balken(f.p(u0+.35,v0-2.3,.5),f.p(u0+.35,v0,.5),.03,.05,layer='eisen',tint=e,fase=0);M.balken(f.p(u0+.80,v0-2.3,.5),f.p(u0+.80,v0,.5),.03,.05,layer='eisen',tint=e,fase=0);[M.rohr([f.p(u0+.35,v0-2.2+.3*j,.5),f.p(u0+.80,v0-2.2+.3*j,.5)],.012,'eisen',e,n=4) for j in range(8)]
def fallrohr(M,f,u,v0,v1):M.rohr([f.p(u,v0,.08),f.p(u,v1,.08)],.045,'eisen',(.55,.56,.62),n=6);[M.kasten(f,u-.07,u+.07,v,v+.04,0,.13,'eisen',(.5,.5,.55),ohne='w') for v in np.arange(v0+1,v1,OG)]
def wassertank(M,p,s=1.):                         # Holztank auf Stahlbeinen
    o=np.asarray(p,float);r,h=1.35*s,2.5*s
    for a in (.785,2.356,3.927,5.498):q=o+v3(math.cos(a)*r*.86,0,math.sin(a)*r*.86);M.kasten(F(q,(1,0,0),(0,1,0)),-.06,.06,-.1,1.7*s,-.06,.06,'eisen',(.42,.40,.42))
    for a in range(4):b_=.785+a*1.5708;q=[o+v3(math.cos(t)*r*.86,y*s,math.sin(t)*r*.86) for t,y in ((b_,.15),(b_+1.5708,1.6))];M.rohr(q,.02,'eisen',(.42,.40,.42),n=4)
    k=o+v3(0,1.7*s,0);M.dreh(k,[(0,0),(r*1.06,0),(r*1.06,.10),(r,.12),(r*.97,h)],20,'planken',(1.1,.95,.85),umf=8.5*s);M.dreh(k+v3(0,h,0),[(r*1.08,-.04),(r*.55,.55*s),(0,.95*s)],20,'riffel',(.7,.66,.66),umf=8);[M.dreh(k+v3(0,h*v,0),[(r*1.005,-.025),(r*1.03,-.025),(r*1.03,.025),(r*1.0,.025)],20,'eisen',(.40,.38,.40)) for v in (.12,.34,.56,.78,.95)]
def antenne(M,p,h=6.,rot=True):
    o=np.asarray(p,float);M.rohr([o,o+v3(0,h,0)],[.05,.02],'eisen',(.5,.5,.55),n=5);[M.rohr([o+v3(-l,h*v,0),o+v3(l,h*v,0)],.012,'eisen',(.5,.5,.55),n=4) for v,l in ((.62,.7),(.72,.55),(.82,.4))]
    if rot:
        with gruppe(M,0,1.):kugel(M,o+v3(0,h+.06,0),.085,(1.0,.03,.02),extra=LEUCHT,n=6);licht(M,o+v3(0,h+.06,0),.02,(1.,.03,.02),reich=3.,schein=1.1,weich=0)
def lueftung(M,p,s=1.):f=F(p,(1,0,0),(0,1,0));M.kasten(f,-.8*s,.8*s,0,1.1*s,-.6*s,.6*s,'wellblech',(1.1,1.1,1.1),fase=.03,ohne='v');M.dreh(f.p(0,1.1*s,0),[(.46*s,0),(.46*s,.18*s),(.42*s,.18*s)],16,'lack',(.3,.3,.32));M.dreh(f.p(0,1.12*s,0),[(.42*s,.04),(0,.05)],16,'lack',(.04,.04,.045))
def dachkachel(M,f,Z,s=2.6,h=1.0,g=5):               # Schild mit dem Elementsymbol auf einem Stahlgestell; leuchtet im Finale in der Reihenfolge der Ordnungszahlen
    with gruppe(M,g,Z/128):
        M.kasten(f,-s/2-.08,s/2+.08,h,h+s+.16,-.22,-.02,'lack',(.05,.05,.06),fase=.03);elementkachel(M,f,0,h+s/2+.08,s,Z,w=.0);farbe=el.FARBE[el.familie(Z)];schein(M,f,[[(-s/2,h+.08),(s/2,h+.08),(s/2,h+s+.08),(-s/2,h+s+.08),(-s/2,h+.08)]],farbe,.03,.5,breit=1.3);licht(M,f.p(0,h+s/2,.8),1.1,farbe,reich=22.,richt=f.w,schein=0,weich=.04)
        for u in (-s*.36,s*.36):M.kasten(f,u-.05,u+.05,-.1,h,-.17,-.07,'eisen',(.45,.44,.48));M.balken(f.p(u,h+s*.7,-.2),f.p(u,0,-1.5),.06,.06,layer='eisen',tint=(.45,.44,.48),fase=0)
# ---------- Laeden im Erdgeschoss ----------
def laden(M,f,u0,u1,h,art,farbe,name=None,schrift_=None,tuer=None,seed=.5,hell=1.,layer='lack',tief=.34,felder=None,neonh=.66,stil='roehre',licht_=1.):
    # Schaufensterfront mit Tuer; dahinter rechnet das Spiel einen Laden (art: 0 bunt, 1 Bar/Cafe, 2 Buecher/Papier, 3 Technik, 4 Kleider, 5 Werkstatt)
    fa=np.asarray(farbe,float);b=u1-u0;kb=h-1.22;alt=M.f;n=felder or max(1,round(b/2.3));tw=1.7;t0=None if tuer is None else u0+b*tuer;M.f=seed
    def glas(a,c,v0,v1,w):M.add([f.p(a,v0,w),f.p(c,v0,w),f.p(c,v1,w),f.p(a,v1,w)],f.w,[(a-u0,v0),(c-u0,v0),(c-u0,v1),(a-u0,v1)],[0,1,2,0,2,3],'putz',(min(2.,b/16.),art/8.+.02,hell),LADEN)
    M.kasten(f,u0,u1,kb,h-.05,-tief,.12,layer,fa,fase=.02,ohne='w',teil=1.6);M.kasten(f,u0-.05,u1+.05,h-.12,h,-.1,.20,layer,fa*.8,fase=.02,ohne='w',teil=2.)
    teile=[(u0,u1)] if t0 is None else [(u0,t0-tw/2),(t0+tw/2,u1)]
    for a,c in teile:
        if c-a<.5:continue
        k=max(1,round((c-a)/(b/n)));M.kasten(f,a,c,-.1,.42,-tief,.02,layer,fa*.8,fase=.012,ohne='wv',teil=1.4)
        for i in range(k):
            x0,x1=a+(c-a)*i/k,a+(c-a)*(i+1)/k;glas(x0+.04,x1-.04,.47,kb+.03,-.16);M.kasten(f,x0-.05,x0+.05,.42,kb,-.24,.0,layer,fa,ohne='wvV')
            M.kasten(f,x0+.05,x1-.05,2.62,2.68,-.20,-.08,layer,fa,ohne='wuU')
        M.kasten(f,c-.05,c+.05,.42,kb,-.24,.0,layer,fa,ohne='wvV');M.kasten(f,a,c,.42,.48,-.24,.03,layer,fa*1.1,ohne='w')
    if t0 is not None:                            # Tuer etwas zurueckgesetzt
        a,c=t0-tw/2,t0+tw/2;g=f.ab(0,0,-.55);n0,n1=a-.012,c+.012;M.quad(f.p(n0,0,-.60),f.p(n1,0,-.60),f.p(n1,kb,-.60),f.p(n0,kb,-.60),'putz',(.01,.01,.01),extra=DUNKEL);M.quad(f.p(n0,.004,0),f.p(n1,.004,0),f.p(n1,.004,-.6),f.p(n0,.004,-.6),'granit',(1.2,1.2,1.2));[M.quad(*q,layer,fa*.8) for q in ((f.p(n0,0,0),f.p(n0,0,-.6),f.p(n0,kb,-.6),f.p(n0,kb,0)),(f.p(n1,0,-.6),f.p(n1,0,0),f.p(n1,kb,0),f.p(n1,kb,-.6)),(f.p(n0,kb+.012,-.6),f.p(n1,kb+.012,-.6),f.p(n1,kb+.012,0),f.p(n0,kb+.012,0)))]
        for s in (0,1):x0=a+s*tw/2;x1=x0+tw/2;glas(x0+.10,x1-.10,.30,2.28,-.57);rahmen_(M,g,x0+.004,x1-.004,.02,2.38,0,fa*1.05,br=.10,d=.045,layer=layer);M.kasten(g,x0+.10,x1-.10,.10,.30,-.02,.03,layer,fa*.9,ohne='w');M.rohr([g.p(x1-.17 if s==0 else x0+.17,.95,.10),g.p(x1-.17 if s==0 else x0+.17,1.45,.10)],.018,'eisen',(1.9,1.8,1.7),n=6,extra=BLANK)
        glas(a,c,2.43,kb+.01,-.57);M.kasten(g,a,c,2.38,2.44,-.02,.05,layer,fa,ohne='w')
    m=max(1,round(b/2.6));[licht(M,f.p(u0+b*(i+.5)/m,1.9,.35),.34*hell*licht_*(b/m)/2.6,WARM if art!=3 else (.8,.85,1.),reich=13.,richt=f.w*.86-f.v*.5,schein=0,weich=.10) for i in range(m)];M.f=alt
    if name:
        s=schrift_ or {};fa_=s.get('farbe',NEON);v=(kb+h-.12)/2;hh=min(neonh,.80,(b-.6)/max(textbreite(name),.1))
        if stil=='roehre':neonschrift(M,f,name,(u0+u1)/2,v,hh,fa_,w=.24,hinten=.135,licht_=s.get('licht',1.))
        else:blockschrift(M,f,name,(u0+u1)/2,v,hh*1.02,fa_,w=.13,d=.10,doppelt=False,innen=.06,licht_=s.get('licht',1.))
def rolltor(M,f,u0,u1,h,ton=(.8,.8,.82)):
    M.kasten(f,u0,u1,h-.42,h,-.3,.10,'lack',(.12,.12,.13),fase=.02,ohne='w');n=round((h-.42)/.11)
    for i in range(n):v=i*(h-.42)/n;M.quad(f.p(u0+.06,v,-.12),f.p(u1-.06,v,-.12),f.p(u1-.06,v+(h-.42)/n*.6,-.085),f.p(u0+.06,v+(h-.42)/n*.6,-.085),'wellblech',ton);M.quad(f.p(u0+.06,v+(h-.42)/n*.6,-.085),f.p(u1-.06,v+(h-.42)/n*.6,-.085),f.p(u1-.06,v+(h-.42)/n,-.12),f.p(u0+.06,v+(h-.42)/n,-.12),'wellblech',np.asarray(ton)*.8)
    for u in (u0,u1-.08):M.kasten(f,u,u+.08,0,h-.42,-.2,.03,'eisen',(.5,.5,.55),ohne='wv')
def haustuer(M,f,u,h=2.5,b=1.15,farbe=(.10,.16,.15),zahl_=None):
    M.kasten(f,u-b/2-.16,u+b/2+.16,0,h+.55,-.02,.05,'quader',(.9,.9,.9),fase=.015,ohne='w');M.quad(f.p(u-b/2,0,.052),f.p(u+b/2,0,.052),f.p(u+b/2,h,.052),f.p(u-b/2,h,.052),'lack',np.asarray(farbe)*.9);rahmen_(M,f.ab(0,0,.05),u-b/2,u+b/2,.02,h,0,farbe,br=.11,d=.03);zimmerfenster(M,f,u-b/2+.16,u+b/2-.16,1.15,h-.16,.062,0,licht_=16);M.kasten(f,u-b/2+.18,u+b/2-.18,.22,.95,.05,.075,'lack',np.asarray(farbe)*1.2,fase=.012,ohne='w');M.rohr([f.p(u+b/2-.17,1.0,.10),f.p(u+b/2-.17,1.26,.10)],.014,'eisen',(1.9,1.6,.9),n=6,extra=BLANK)
    M.dreh(f.p(u,h+.28,.05),[(.16,0),(.16,.05),(.11,.09),(0,.10)],12,'putz',(1.0,.72,.42),achse=f.w,extra=LAMPE);licht(M,f.p(u,h+.20,.45),.20,WARM,reich=9.,richt=f.w*.5-f.v,schein=.55)
def vordach(M,f,u0,u1,v,aus=1.5,farbe=DUNKELB,roehre_=None,licht_=True):        # flaches Vordach mit Leuchtroehre an der Kante
    M.kasten(f,u0,u1,v,v+.22,0,aus,'lack',farbe,fase=.025,ohne='w',teil=1.4);n=max(1,round((u1-u0)/1.5))
    for i in range(n):
        u=u0+(u1-u0)*(i+.5)/n;M.dreh(f.p(u,v+.001,aus*.55),[(.0,-.004),(.09,-.004),(.10,.0)][::-1],12,'putz',(1.,.82,.6),extra=LAMPE,achse=(0,1,0))
        if licht_:licht(M,f.p(u,v-.12,aus*.55),.24,WARM,reich=9.,richt=(0,-1,0),schein=0)
    if roehre_:z=[(u0-.03,v+.11),(u1+.03,v+.11)];roehre(M,f,z,aus+.03,.018,roehre_,enden=False);[roehre(M,F(f.p(u,0,0),f.w,f.v),[(.05,v+.11),(aus+.02,v+.11)],0,.018,roehre_,enden=False) for u in (u0-.03,u1+.03)];roehrenlicht(M,f,[z],aus,roehre_,.05)
def ausleger(M,f,text,u,v0,h,farbe,rahmenfarbe,b=None,aus=.35,grund=(.020,.018,.028),kopf=None,licht_=1.,doppelt=True):     # senkrechtes Schild quer zur Hauswand, beidseitig; f = Wand, u = Stelle, v0 = Unterkante, h = Buchstabenhoehe
    n=len(text);H=n*h*1.22+h*.55;b=b or h*1.55;L=F(f.p(u,v0,aus+b/2),f.w,f.v)
    M.kasten(L,-b/2,b/2,0,H,-.17,.17,'lack',grund,fase=.03,teil=1.4)
    for v in (H*.12,H*.5,H*.88):M.kasten(L,-b/2-aus,-b/2,v-.05,v+.05,-.05,.05,'eisen',(.4,.4,.44));M.rohr([L.p(-b/2-aus,v+.9,0),L.p(-b/2+.1,v+.05,0)],.018,'eisen',(.4,.4,.44),n=4)
    for s in (1,-1):
        q=F(L.p(0,0,.17*s),L.u*s,L.v);blockschrift(M,q,text,0,H/2,h,farbe,w=.0,d=.07,senkrecht=True,doppelt=doppelt,licht_=licht_*.9);rahmenrohr(M,q,-b/2+.09,b/2-.09,.09,H-.09,rahmenfarbe,w=.055,r=.026,ecke=.12,licht_=.5*licht_);rahmenrohr(M,q,-b/2+.17,b/2-.17,.17,H-.17,rahmenfarbe,w=.04,r=.013,ecke=.10,licht_=0,schein_=0)
    return H
# ---------- Obergeschosse ----------
STIL=dict(
 ziegel=dict(wand=('ziegel',(1.35,1.2,1.15)),fenster=(1.35,1.85,.85),ab=2.5,tief=.24,rahmen=(.09,.085,.08),spr=(1,2)),
 ziegelrot=dict(wand=('ziegel2',(.95,.9,.9)),fenster=(1.45,1.9,.8),ab=2.6,tief=.24,rahmen=(.55,.53,.48),spr=(2,2)),
 deko=dict(wand=('beton',(1.05,.98,.88)),fenster=(1.5,2.1,.65),ab=2.7,tief=.42,rahmen=(.10,.10,.11),spr=(2,1)),
 kacheln=dict(wand=('kacheln',(.80,.86,.86)),fenster=(2.0,1.65,.95),ab=3.1,tief=.20,rahmen=(.35,.36,.38),spr=(2,1)),
 gruen=dict(wand=('staebe',(1.1,1.1,1.1)),fenster=(1.7,1.75,.9),ab=2.8,tief=.22,rahmen=(.08,.085,.09),spr=(2,1)),
 streifen=dict(wand=('streifen',(1.2,1.1,1.05)),fenster=(1.9,1.7,.95),ab=2.9,tief=.26,rahmen=(.09,.09,.10),spr=(3,1)),
 beton=dict(wand=('beton',(.78,.80,.86)),fenster=(2.1,1.75,.9),ab=2.9,tief=.34,rahmen=(.08,.08,.09),spr=(2,1)),
 mosaik=dict(wand=('mosaik',(.9,.9,.95)),fenster=(1.6,1.8,.85),ab=2.7,tief=.22,rahmen=(.45,.44,.42),spr=(2,1)),
 glas=dict(wand=('lack',(.10,.11,.13)),fenster=None,ab=1.55,tief=.12,rahmen=(.16,.17,.19),spr=(1,1)))
def obergeschosse(M,f,b,y0,n,stil,verdeckt,vorne=True,klimas=.10,balkon=(),extra_=None,mitte=None):
    s=STIL[stil];layer,tint=s['wand'];tint=np.asarray(tint);r=M.rng;y1=y0+n*OG
    if any(a<.3 and e>b-.3 and h>=y1-.2 for a,e,h in verdeckt):return
    if stil=='glas':return glasfassade(M,f,b,y0,n,verdeckt)
    fb,fh,bz=s['fenster'];X,ab=achsen(b,.75,s['ab']);fb=min(fb,ab-.55);oe=[];grob=not vorne
    for i in range(n):
        y=y0+i*OG
        for k,u in enumerate(X):
            u0,u1,v0,v1=u-fb/2,u+fb/2,y+bz,y+bz+fh
            if zu(verdeckt,u0-.3,u1+.3,v0):continue
            oe.append(Box(u0,v0,u1,v1));loch(M,f,u0,u1,v0,v1,s['tief'],layer,tint,'quader' if stil in('ziegel','ziegelrot') else None);zimmerfenster(M,f,u0+.03,u1-.03,v0+.03,v1-.03,-s['tief']+.02,y,mitte=u,rw=max(ab,3.));rahmen_(M,f,u0,u1,v0,v1,-s['tief']+.02,s['rahmen'],spr=s['spr'] if not grob else (1,1),br=.055)
            if stil in('ziegel','ziegelrot'):M.kasten(f,u0-.10,u1+.10,v0-.13,v0+.012,-.05,.07,'quader',(.95,.93,.9),fase=.01,ohne='w');M.kasten(f,u0-.14,u1+.14,v1-.012,v1+.24,-.03,.035,'quader',(.95,.93,.9),fase=.01,ohne='w')
            elif stil in('kacheln','gruen','mosaik','streifen'):M.kasten(f,u0-.03,u1+.03,v0-.05,v0+.012,-.1,.06,'lack',s['rahmen'],ohne='w')
            if r.random()<klimas and not zu(verdeckt,u0-.3,u1+.6,v0-1):klima(M,f,u+r.uniform(-.2,.2),v0-.72,.9)
    if stil=='deko':                              # Lisenen und geriffelte Bruestungen
        for k in range(len(X)+1):
            u=.75+ab*k
            if not zu(verdeckt,u-.35,u+.35,y0+1):M.kasten(f,u-.26,u+.26,y0-.02,y1+.35,-.05,.30,layer,tint*1.06,fase=.05,ohne='w',teil=1.6);M.kasten(f,u-.10,u+.10,y0-.02,y1+.8,.28,.40,layer,tint*1.12,fase=.03,ohne='w',teil=1.6)
        for i in range(n):
            for u in X:
                if not zu(verdeckt,u-ab/2,u+ab/2,y0+i*OG):[M.kasten(f,u+x-.05,u+x+.05,y0+i*OG-.30,y0+i*OG+bz-.08,-.02,.07,layer,tint*.95,ohne='wV') for x in np.linspace(-fb/2+.1,fb/2-.1,6)]
    if stil in('kacheln','beton','streifen'):     # Baender je Geschoss
        for i in range(n+1):
            y=y0+i*OG;frei_=[(0,b)]
            for a,e,h in verdeckt:
                if h>y+.1:frei_=[(p,q) for p0,q0 in frei_ for p,q in ((p0,min(q0,a)),(max(p0,e),q0)) if q-p>.1]
            for a,e in frei_:M.kasten(f,a,e,y-.10,y+.10,-.02,.10 if stil!='beton' else .22,'beton' if stil=='beton' else 'lack',(tint*1.1 if stil=='beton' else np.array(s['rahmen'])*1.2),fase=.02,ohne='w',teil=1.8)
    wandnetz(M,f,b,y0,y1,oe,layer,tint,verdeckt,raster=1.25 if vorne else 1.7)
    for i,a in balkon:                            # Balkone: Geschoss, Fensterachse
        if a<len(X):balkon_(M,f,X[a],y0+i*OG+bz-.12,fb+.9)
def balkon_(M,f,u,v,b,t=.95):
    M.kasten(f,u-b/2,u+b/2,v-.16,v,0,t,'beton',(.9,.9,.92),fase=.02,ohne='w');e=(.30,.30,.33)
    for a,c in (((u-b/2+.04,t-.05),(u+b/2-.04,t-.05)),((u-b/2+.04,.02),(u-b/2+.04,t-.05)),((u+b/2-.04,.02),(u+b/2-.04,t-.05))):
        M.rohr([f.p(a[0],v+.95,a[1]),f.p(c[0],v+.95,c[1])],.020,'eisen',e,n=5);l=math.hypot(c[0]-a[0],c[1]-a[1]);[M.rohr([f.p(a[0]+(c[0]-a[0])*q,v,a[1]+(c[1]-a[1])*q),f.p(a[0]+(c[0]-a[0])*q,v+.95,a[1]+(c[1]-a[1])*q)],.009,'eisen',e,n=3) for q in np.linspace(0,1,max(2,round(l/.16)))]
    if M.rng.random()<.6:
        for x in (-.3,.15):p=f.p(u+x*b,v,t*.62);M.dreh(p,[(.0,0),(.13,0),(.17,.26),(.15,.26)],10,'putz',(.75,.32,.18));busch(M,p+v3(0,.26,0),.26)
def busch(M,p,r,farbe=(.55,.95,.35),n=16):         # kleine Topfpflanze aus Blaettern
    q=M.rng
    for _ in range(n):a,h,l=q.uniform(0,6.28),q.uniform(.25,1.1),r*q.uniform(.7,1.2);d=v3(math.cos(a),h,math.sin(a));d/=np.linalg.norm(d);s=v3(-math.sin(a),0,math.cos(a))*l*.16;m=p+d*l*.55+v3(0,.02,0);e=p+d*l-v3(0,l*.12,0);k=np.asarray(farbe)*q.uniform(.7,1.2);M.add([p,m+s,e,m-s],ein(np.cross(s,d)*(1 if np.cross(s,d)[1]>0 else -1)),[(0,0),(.05,.1),(0,.2),(-.05,.1)],[0,1,2,0,2,3,0,2,1,0,3,2],'wiese',k)
def glasfassade(M,f,b,y0,n,verdeckt,ab=1.55):     # Vorhangfassade: Scheiben von Boden bis Decke, schmale Pfosten, dunkle Baender vor den Decken
    r=M.rng;X=np.linspace(0,b,max(2,round(b/ab))+1);e=(.13,.14,.16);rw=3.1
    for i in range(n):
        y=y0+i*OG
        for a,c in zip(X,X[1:]):
            if zu(verdeckt,a+.1,c-.1,y+.5):continue
            k=int(a//rw);zimmerfenster(M,f,a+.03,c-.03,y+.42,y+OG-.02,-.02,y,mitte=(k+.5)*rw,licht_=int((hash((k,i,round(b*7)))%239)+12));M.quad(f.p(a,y-.02,.0),f.p(c,y-.02,.0),f.p(c,y+.42,.0),f.p(a,y+.42,.0),'lack',(.075,.085,.10),extra=LACK)
        if not zu(verdeckt,.2,b-.2,y+.5):M.kasten(f,0,b,y+.38,y+.44,-.02,.05,'lack',e,ohne='w',teil=2.5);M.kasten(f,0,b,y-.05,y+.01,-.02,.05,'lack',e,ohne='w',teil=2.5)
    for u in X:
        if not zu(verdeckt,u-.1,u+.1,y0+1):M.kasten(f,u-.03,u+.03,y0-.05,y0+n*OG,-.02,.13,'lack',e,ohne='wv',teil=3.2)
        else:
            h=max([h for a,c,h in verdeckt if a-.1<u<c+.1]+[y0]);h<y0+n*OG and M.kasten(f,u-.03,u+.03,h,y0+n*OG,-.02,.13,'lack',e,ohne='wv',teil=3.2)
# ---------- Das ganze Haus ----------
def hochhaus(M,B,b,t,q,verdeckt=((),(),(),()),stil='ziegel',Z=1,laeden=None,schild=None,krone=None,sockel=('granit',(1.25,1.25,1.3)),eg=EG,tank=False,leiter=None,balkone=(),mitte=None,klimas=.10,seitenladen=None):
    H=q['h'];n=max(1,int((H-eg-1.0)//OG));y1=eg+n*OG;layer,tint=STIL[stil]['wand'];M.off=tuple(M.rng.random(2)*5);dz=.012*(Z%5)      # Gesimse benachbarter Haeuser liegen nie genau gleich hoch
    BS=[i for i in (1,2,3) if i not in (seitenladen or {}) and not zu(verdeckt[i],0,(b,t,t,b)[i],1.)]
    for i in range(4):
        f,l=seite(B,b,t,i);v=verdeckt[i]
        if i and not (i in (1,2) and seitenladen and i in seitenladen):       # geschlossene Erdgeschosswand
            wandnetz(M,f,l,-.15,eg,[],sockel[0],sockel[1],v,raster=1.25)
            if i in BS:M.kasten(f,*ecke(i,l,-.02,.12,BS,.05),eg-.32+dz,eg-.05,-.02,.12,'quader',(.9,.9,.92),fase=.02,ohne='w',teil=2.)
            wandschmuck(M,f,l,v)
        obergeschosse(M,f,l,eg,n,stil,v,vorne=i<3,klimas=klimas if i else klimas*.5,balkon=balkone if i==0 else ())
    # Dach: Flaeche, Bruestung, Technik
    M.quad(B.p(0,y1+.02,0),B.p(b,y1+.02,0),B.p(b,y1+.02,-t),B.p(0,y1+.02,-t),'beton',(.55,.56,.6),teil=2.2)
    for i in range(4):
        f,l=seite(B,b,t,i);M.kasten(f,*ecke(i,l,-.24,.05 if stil!='glas' else .14),y1-.05,y1+.95+dz,-.24,.05 if stil!='glas' else .14,'quader' if stil in('ziegel','ziegelrot','deko') else 'beton',(.85,.84,.86) if stil!='glas' else (.4,.42,.46),fase=.03,teil=2.);stil in('ziegel','ziegelrot') and M.kasten(f,*ecke(i,l,-.1,.22),y1+.35+dz,y1+.62+dz,-.1,.22,'quader',(.95,.93,.92),fase=.03,ohne='w',teil=2.)
    r=M.rng;hx=b*r.uniform(.30,.62);M.kasten(B,hx-1.5,hx+1.5,y1,y1+2.6,-t*.72-1.4,-t*.72+1.4,*(('ziegel',(1.1,1.,1.)) if stil[:6]=='ziegel' else ('beton',(.7,.7,.74))),fase=.02,ohne='v',teil=1.4);M.kasten(B,hx-1.7,hx+1.7,y1+2.6,y1+2.78,-t*.72-1.6,-t*.72+1.6,'beton',(.6,.6,.64),fase=.02,teil=2.);lueftung(M,B.p(b*.16+.6,y1,-t*.55),.9);r.random()<.6 and lueftung(M,B.p(b*.84-.4,y1,-t*.40),.7)
    if tank:wassertank(M,B.p(b*(.74 if hx<b*.5 else .24),y1,-t*.60),1.1)
    antenne(M,B.p(hx+.6,y1+2.7,-t*.72),4.5+r.uniform(0,3.5))
    dk=B.ab(b*(.5 if mitte is None else mitte),y1+.0,-.95);dachkachel(M,dk,Z,min(3.0,b*.24),1.15)
    if leiter is not None:i,u0,u1=leiter;f,l=seite(B,b,t,i);feuerleiter(M,f.ab(0,0,0),u0,u1,eg+OG+.1,n-1)
    # Laeden vorn (und auf Wunsch an einer Seite)
    FS=(0,*(seitenladen or {}))
    def front(f,l,L,i):
        u=.012                                    # Pfeiler enden kurz vor der Seitenwand
        for a,c,*_ in L:
            if a-u>.05:M.kasten(f,u,a,-.15,eg-.06,-.36,.06,sockel[0],sockel[1],fase=.02,ohne='wv',teil=1.25)
            u=c
        if l-u>.05:M.kasten(f,u,l-.012,-.15,eg-.06,-.36,.06,sockel[0],sockel[1],fase=.02,ohne='wv',teil=1.25)
        M.kasten(f,*ecke(i,l,-.3,.16,FS,.04),eg-.10+dz,eg+.12+dz,-.3,.16,'quader' if stil!='glas' else 'lack',(.9,.9,.92) if stil!='glas' else (.13,.14,.16),fase=.02,ohne='w',teil=2.)
        for a,c,w in L:
            if w is None:continue
            art=w.pop('typ','laden')
            if art=='laden':laden(M,f,a,c,eg-.10,**w)
            elif art=='tuer':M.kasten(f,a,c,-.15,eg-.06,-.36,.0,sockel[0],np.asarray(sockel[1])*.95,ohne='wv',teil=1.2);haustuer(M,f,(a+c)/2,**w)
            elif art=='tor':M.kasten(f,a,c,3.2,eg-.06,-.36,.0,sockel[0],sockel[1],ohne='w',teil=1.2);rolltor(M,f,a,c,3.2,**w)
            elif art=='wand':
                M.kasten(f,a,c,-.15,eg-.06,-.36,.0,sockel[0],sockel[1],ohne='wv',teil=1.2)
                for p in w.get('bilder',()):plakat(M,f,*[p[0]+a,p[1]+a,*p[2:4]],p[4],w=.02,leucht=p[5] if len(p)>5 else 0.)
    front(B,b,[[a,c,None if w is None else dict(w)] for a,c,w in (laeden or [[.4,b-.4,dict(art=0,farbe=DUNKELB)]])],0)
    for i,L in (seitenladen or {}).items():f,l=seite(B,b,t,i);front(f,l,[[a,c,None if w is None else dict(w)] for a,c,w in L],i)
    if krone:                                     # Leuchtroehren an den Dachkanten
        for i in range(3):
            f,l=seite(B,b,t,i)
            if not zu(verdeckt[i],0,l,y1):roehre(M,f,[(-.02,y1+.72),(l+.02,y1+.72)],.17 if stil!='glas' else .2,.032,krone,enden=False);schein(M,f,[[(0,y1+.72),(l,y1+.72)]],krone,.09 if stil!='glas' else .17,.7,breit=1.2);roehrenlicht(M,f,[[(0,y1+.72),(l,y1+.72)]],.2,krone,.05,ab=4.)
    return y1
# ---------- Nachbarbloecke: wenige Flaechen, Fenster rechnet das Spiel ----------
FARBEN_N=(NEON,ARGON,XENON,HELIUM,GRUEN,ROSA,TUERKIS,GELB)
NAMEN_N=('BAR','WASCHSALON','IMBISS','BLUMEN','OPTIK','MUSIK','REPARATUR','SPÄTKAUF','NUDELN','RADIO','UHREN','PIZZA','KEBAB','DRUCKEREI','TEE','BÜCHER','SCHUHE','ANTIK','FOTO','EIS','SPIELE','SUSHI','TANZ','TAXI')
PLAKATE=('kino','helium','magnesia','sauerstoff','carbon','lithium','games','gold')
def wandschmuck(M,f,l,verdeckt=(),dicht=1.):      # geschlossene Seitenwand im Erdgeschoss beleben: Plakate im Leuchtkasten, Rolltor, Gitterfenster, Stahltuer, Schaltschrank, Rohre, kleiner Neonhinweis
    r=M.rng;weg=sorted((max(0,a),min(l,e)) for a,e,h in verdeckt if h>2.5);frei_=[];u=0
    for a,e in weg:
        if a-u>2.6:frei_.append((u,a))
        u=max(u,e)
    if l-u>2.6:frei_.append((u,l))
    folge=[int(k) for k in r.permutation(6)];nr=0;bi=int(r.integers(8))
    for a,e in frei_:
        u=a+.7
        while True:
            k=folge[nr%6];b=(2.7,3.2,1.9,1.7,1.5,1.3)[k];nr+=1
            if u+b>e-.5:break
            if r.random()>dicht:u+=b+1.2;continue
            m=u+b/2
            if k==0:
                for i in (0,1):plakat(M,f,u+.05+i*1.32,u+1.27+i*1.32,.85,.85+1.22*1.46,PLAKATE[(bi+i)%8],w=.02,leucht=.75 if i==0 else 0.)
                bi+=3
            elif k==1:rolltor(M,f.ab(0,0,.13),u,u+b,3.1);licht(M,f.p(m,3.1,.7),.30,(1.,.72,.42),reich=10.,richt=f.w*.3-f.v,schein=.4);M.dreh(f.p(m,3.35,.02),[(.09,0),(.13,.04),(.10,.12),(0,.14)],10,'putz',(1.,.72,.42),achse=f.w,extra=LAMPE)
            elif k==2:
                M.kasten(f,u-.10,u+b+.10,1.45,1.55,-.02,.16,'quader',(.9,.9,.9),fase=.012,ohne='w');zimmerfenster(M,f,u,u+b,1.55,2.85,.012,0.);rahmen_(M,f,u-.04,u+b+.04,1.55,2.89,.02,(.09,.09,.10),br=.07,d=.04);[M.rohr([f.p(u+b*(i+.5)/9,1.55,.13),f.p(u+b*(i+.5)/9,2.87,.13)],.011,'eisen',(.55,.55,.6),n=4) for i in range(9)];[M.rohr([f.p(u-.03,y,.13),f.p(u+b+.03,y,.13)],.013,'eisen',(.55,.55,.6),n=4) for y in (1.8,2.6)]
            elif k==3:haustuer(M,f,m,2.35,1.05,[(.10,.12,.14),(.16,.07,.05),(.06,.12,.10)][int(r.integers(3))])
            elif k==4:
                M.kasten(f,u,u+.62,.0,1.45,.0,.34,'lack',(.36,.39,.38),fase=.02,ohne='wv');M.kasten(f,u+.72,u+1.30,.35,1.15,.0,.22,'lack',(.40,.41,.38),fase=.02,ohne='w');[M.rohr([f.p(u+x,h0,.10),f.p(u+x,EG-.1,.10)],.030,'eisen',(.7,.7,.74),n=6) for x,h0 in ((.16,1.45),(.30,1.45),(1.0,1.15))];[M.kasten(f,u+.08,u+.54,.95+i*.07,.98+i*.07,.34,.352,'lack',(.15,.16,.16),ohne='w') for i in range(4)];M.quad(f.p(u+.18,.45,.352),f.p(u+.44,.45,.352),f.p(u+.31,.70,.352),f.p(u+.31,.70,.352),'putz',(1.6,1.0,.05))
            else:
                fa=(ROSA,TUERKIS,NATRIUM,GRUEN)[int(r.integers(4))];t=('BAR','LICHT','GAS','TAXI','WC')[int(r.integers(5))];h=.34;M.kasten(f,m-.62,m+.62,2.15,2.75,.02,.10,'lack',(.03,.03,.038),fase=.015,ohne='w');neonschrift(M,f,t,m,2.45,h,fa,w=.15,r=.013,hinten=.105,licht_=1.);[M.rohr([f.p(m-.5+i*.5,0,.09),f.p(m-.5+i*.5,1.2+i*.3,.09),f.p(m-.5+i*.5,1.3+i*.3,.0)],.045,'eisen',(.6,.6,.64),n=7) for i in range(2)]
            u+=b+r.uniform(.8,2.4)/dicht
def nachbar(M,B,b,t,q,verdeckt,Z,nr,nah=True):
    r=M.rng;H=q['h'];n=max(3,int((H-EG)//OG));y1=EG+n*OG;w_=('beton','ziegel','rippen','ziegel2','kacheln','streifen','mosaik','staebe')[int(r.integers(8))];cw,fb,fh=((2.6,.52,.56),(3.0,.62,.52),(2.2,.60,.58),(1.8,.80,.74),(3.4,.70,.50))[int(r.integers(5))];stufe=abgestuft(q)
    def fass(f,l,a,e,v):                          # Fassadenflaeche: uv in Metern, Farbe traegt Fensterraster
        nx=max(1,round(l/cw));c=l/nx;p=Box(0,a,l,e);weg=[Box(x0,a-1,x1,h) for x0,x1,h in v if h>a];p=p.difference(unary_union(weg)) if weg else p
        if p.is_empty:return
        k=len(M.P);M.flaeche(f,p,w_,((c-1.6)/2.4*2,fb*2,fh*2),raster=2.6,extra=FASSADE);
        if len(M.P)>k:M.UV[-1]=np.stack([(M.P[-1]-f.o)@f.u,(M.P[-1]-f.o)@f.v-EG],1)
    ym=EG+int(n*.62)*OG if stufe else y1;LS=(b,t,t,b);da=[i for i in range(4) if not any(a<.3 and e>LS[i]-.3 and h>=ym-.2 for a,e,h in verdeckt[i])];S1,S2=([i for i in da if not zu(verdeckt[i],.3,LS[i]-.3,y)] for y in (ym-1,EG+1))      # freie Seiten; Seiten mit Dachkante, mit Gesims
    for i in range(4):
        f,l=seite(B,b,t,i);v=verdeckt[i]
        if i not in da:continue
        fass(f,l,EG,ym,v)
        if i:
            wandnetz(M,f,l,-.15,EG,[],'beton',(.6,.6,.64),v,raster=2.6)
            if nah:wandschmuck(M,f,l,v,.5)
        if i in S1:M.kasten(f,*ecke(i,l,-.25,.12,S1,.05),ym-.1,ym+.7,-.25,.12,'beton',(.7,.7,.74),ohne='w',teil=3.)
        if i in S2:M.kasten(f,*ecke(i,l,-.1,.18,S2,.05),EG-.25,EG+.05,-.1,.18,'beton',(.7,.7,.74),ohne='w',teil=3.)
    M.quad(B.p(0,ym,0),B.p(b,ym,0),B.p(b,ym,-t),B.p(0,ym,-t),'beton',(.5,.5,.54),teil=5.)
    if stufe:
        k=1.8;C=B.ab(k,0,-k)
        for i in range(4):f,l=seite(C,b-2*k,t-2*k,i);fass(f,l,ym,y1,());M.kasten(f,*ecke(i,l,-.25,.12),y1-.1,y1+.7,-.25,.12,'beton',(.7,.7,.74),ohne='w',teil=3.)
        M.quad(C.p(0,y1,0),C.p(b-2*k,y1,0),C.p(b-2*k,y1,-t+2*k),C.p(0,y1,-t+2*k),'beton',(.5,.5,.54),teil=5.)
    M.kasten(B,b*.35,b*.35+3,y1,y1+2.6,-t*.6-1.5,-t*.6+1.5,'beton',(.6,.6,.64),ohne='v',teil=2.6);antenne(M,B.p(b*.35+.8,y1+2.6,-t*.6),r.uniform(4,9))
    if r.random()<.4 and w_[:6]=='ziegel':wassertank(M,B.p(b*.72,y1,-t*.5),1.1)
    dachkachel(M,B.ab(b*.5,y1,-.9 if not stufe else -2.7),Z,3.2,1.1)
    if nah:                                       # Erdgeschoss mit zwei Laeden
        k=b/2;namen=[NAMEN_N[(nr*2+i)%len(NAMEN_N)] for i in (0,1)]
        for i in (0,1):laden(M,B,i*k+.35,(i+1)*k-.35,EG-.1,int(r.integers(6)),[(.10,.07,.06),(.05,.09,.10),(.07,.06,.10),(.11,.10,.08)][int(r.integers(4))],namen[i],dict(farbe=FARBEN_N[(nr*3+i*5)%8],licht=.8),tuer=.5,seed=r.random(),felder=2,neonh=.72)
        for a,c in ((.012,.35),(k-.35,k+.35),(b-.35,b-.012)):M.kasten(B,a,c,-.15,EG-.05,-.4,.06,'beton',(.7,.7,.74),ohne='wv',teil=1.6)
    else:wandnetz(M,B,b,-.15,EG,[],'beton',(.6,.6,.64),verdeckt[0],raster=2.6)
