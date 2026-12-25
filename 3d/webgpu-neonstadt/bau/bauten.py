# Farben und Kleinteile fuer Haeuser: Kreis, gestreifte Markise
# Jede Funktion bekommt den Frontrahmen B (Ursprung unten links, u nach rechts, v hoch, w nach vorn), Breite b, Tiefe t
from haeuser import *
from ausbau import LEUCHT,LACK,BLANK,FARBE,rahmen,platte,schrift,haut
STROM,STROMGLAS,KOLBEN=LEUCHT,LAMPE,GEFAESS
STEIN=(1.12,1.08,1.02);EIS=(.42,.44,.50);GOLD=(1.0,.66,.24);KUPFER=(1.0,.50,.28);STAHL=(.62,.64,.68)
A_=lambda *a:np.array(a,float)
def kreis(u,v,r,n=32,a0=0.):return Polygon([(u+r*math.cos(a0+2*math.pi*i/n),v+r*math.sin(a0+2*math.pi*i/n)) for i in range(n)])
def markise(M,f,u0,u1,v,aus=1.35,fall=.72,farben=((1.5,.16,.10),(1.7,1.62,1.5)),streifen=.42,w=.12):   # gestreiftes Tuch mit Zackenrand
    n=max(3,round((u1-u0)/streifen));k=4;sa=lambda q:-.05*math.sin(math.pi*q)
    for i in range(n):
        a,c=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n;t=np.array(farben[i%2])
        for q in range(k):
            p0,p1=q/k,(q+1)/k;H=lambda s:v-fall*s+sa(s);P=[f.p(a,H(p1),w+aus*p1),f.p(c,H(p1),w+aus*p1),f.p(c,H(p0),w+aus*p0),f.p(a,H(p0),w+aus*p0)];M.quad(*P,'putz',t*.62);M.quad(*P[::-1],'putz',t*.40)
        y=v-fall;P=[f.p(a,y-.22,w+aus),f.p((a+c)/2,y-.30,w+aus),f.p(c,y-.22,w+aus),f.p(c,y,w+aus),f.p(a,y,w+aus)];U=[(0,0)]*5;M.add(P,f.w,U,[0,1,2,0,2,3,0,3,4],'putz',t*.62);M.add(P,-f.w,U,[0,2,1,0,3,2,0,4,3],'putz',t*.40)
    for u in (u0+.05,u1-.05):M.rohr([f.p(u,v-fall-.02,w+aus-.02),f.p(u,v-fall-.10,w)],.018,'eisen',EIS,n=5);q=[f.p(u,v-fall-.2,w),f.p(u,v-fall-.0,w+aus),f.p(u,v-fall+.02,w+aus),f.p(u,v,w)];q=q if u<(u0+u1)/2 else q[::-1];M.quad(*q,'putz',np.array(farben[0])*.5);M.quad(*q[::-1],'putz',np.array(farben[0])*.34)
