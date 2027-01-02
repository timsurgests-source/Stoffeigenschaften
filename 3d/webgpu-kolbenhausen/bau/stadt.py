# Ganze Welt aus dem Lageplan (plan.py): Dorf, Labor, Arena, Mine, Zitronenhain, Kalkterrassen, Huette, Steg, Laternen, Kleinkram -> welt_roh/stadt|scan, fertig/stadt.json
# Aufruf im Arbeitsordner. SCHNELL=1 laesst die eingerechneten Schatten weg (nur zum Ansehen)
import numpy as np,json,os,sys,time,math,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from umland import *;import haeuser as hs,sizilien as sz,anlagen as an,ausbau as au,orte as ot,packen as pk
from multiprocessing import Pool
t0=time.time();h=np.load('welt_roh/h.npy');hb=np.load('welt_roh/h_bild.npy');SCHNELL=bool(os.environ.get('SCHNELL'));HB=json.load(open('welt_roh/hausboden.json'))   # h = begehbarer Boden, hb = gezeichneter Boden (ueber dem Stollen liegt der Berg)
def boden(x,z,h=h):
    u,v=np.clip((x+128)*4,0,1023.99),np.clip((z+128)*4,0,1023.99);i,j=int(u),int(v);a,b=u-i,v-j;return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
Y=Y_PLATZ;T={};LAMPEN=[];INFO={'fund':{}};H_={q['n']:q for q in HAEUSER};ru=lambda p:[round(float(v),3) for v in p];fu=[1]
def teil(n,seed):T[n]=Netz();T[n].rng=np.random.default_rng(seed);return T[n]
def lampe(M,*a,st=1.,**k):p=an.laterne(M,*a,**k);LAMPEN.append([*p,st]);return p
def licht(L,st):LAMPEN.extend([*ru(p),st] for p in L)                 # Lampen, die schon in ihrem Haus haengen
def front(n):q=H_[n];a=math.radians(q['g']);u=v3(math.sin(a),0,math.cos(a));return F(v3(q['fx'],HB.get(n,q['y']),q['fz'])-u*q['b']/2,u,UP),q['b'],q['t']
def wandlampe(M,f,u,v=2.75,st=.7):return lampe(M,*f.p(u,v,.02),arm=tuple(f.w),st=st)
def mast(M,*orte,st=1.):[lampe(M,x,boden(x,z),z,st=st) for x,z in orte]
tuer_=lambda f,u,v=0.:[*ru(f.p(u,v,0)),*ru(f.w)[::2]]                 # Tuer auf dem Boden: Ort, Richtung nach aussen (x,z)
TUER=INFO['tueren']={};FUND=INFO['fund']
def imhaus(x,z,r=0.):                                                 # steht der Punkt in einem Haus (r = Abstand)?
    for q in HAEUSER:
        a=math.radians(q['g']);u=(math.sin(a),math.cos(a));w=(-u[1],u[0]);dx,dz=x-q['fx'],z-q['fz'];p,k=dx*u[0]+dz*u[1],dx*w[0]+dz*w[1]
        if abs(p)<q['b']/2+r and -q['t']-r<k<r:return True
    return False
def haus_(M,n,seed,lampen=(.5,),lv=2.85,toepfe=True,pfl=('oleander','blumen'),**k):   # Haus nach Lageplan mit Wandlaternen und Toepfen neben der Tuer
    f,b,t=front(n);M.rng=np.random.default_rng(seed);K=casa(M,f,b,t,**k);[wandlampe(M,f,b*u,lv) for u in lampen]
    if toepfe and K['tuer']:
        for s in (-1,1):p=f.p(K['tuer']+s*1.28,0,.46);topf(M,p[0],boden(p[0],p[2]),p[2],.27,.46,art=pfl[s>0],ph=1.15 if pfl[s>0]=='oleander' else .42)
    return f,K
def leine_oben(M,a,b,saat=1):                                         # Waesche quer ueber der Gasse, von Haus zu Haus
    a,b=np.array(a,float),np.array(b,float);q=np.random.default_rng(saat);L=np.linalg.norm(b-a);d=ein((b-a)*v3(1,0,1));s_=lambda t:a*(1-t)+b*t-UP*4*.22*t*(1-t);M.rohr([s_(t) for t in np.linspace(0,1,9)],.010,'putz',(1.2,1.1,.9),n=4);u=.7;k=int(q.integers(6));F_=((1.6,1.56,1.48),(.14,.36,.75),(1.1,.16,.10),(1.5,1.30,.85),(.45,.75,.85),(1.15,.62,.14))
    while u<L-1.3:
        art=int(q.integers(3));w=(.62,.95,.46)[art];c=s_((u+w/2)/L);f=F(c,d+np.cross(d,UP)*q.uniform(-.06,.06),ein(UP+np.cross(d,UP)*q.uniform(-.14,.14)));p=(Polygon([(-.20,0),(-.10,-.03),(.10,-.03),(.20,0),(.44,-.20),(.36,-.32),(.22,-.22),(.23,-.72),(-.23,-.72),(-.22,-.22),(-.36,-.32),(-.44,-.20)]),Box(-.47,-.95,.47,0),Polygon([(-.20,0),(.20,0),(.24,-.92),(.06,-.94),(0,-.30),(-.06,-.94),(-.24,-.92)]))[art];p=p if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1]);t=np.array(F_[k%6]);M.flaeche(f,p,'putz',t,raster=9);M.flaeche(f,p,'putz',t*.8,raster=9,rueck=True);u+=w+q.uniform(.15,.4);k+=1
def ladenschild(M,f,u,v,b,text,ton,gold=(1.6,1.5,1.3)):M.kasten(f,u-b/2,u+b/2,v-.24,v+.24,.03,.12,'lack',ton,fase=.02,ohne='w');schrift(M,f,text,u,v,min(.26,(b-.3)/breite(text,weit=.12)),'putz',gold,w=.12,d=.02,weit=.12)
# ---------- Dorfplatz: Grosser Kolben, Labor mit Kuppel und Kupferrohr, Brunnen ----------
M=teil('labor',1);f,b,t=front('labor');LB=f;q=labor(M,f,b,t);licht(q['lampen'],1.1);INFO['schlot']=ru(q['schlot']);TUER['d_lab']=tuer_(f.ab(0,0,.62),9.5);INFO['kuppel']=ru(f.p(LAB['turm'][0],LAB['kuppel'],LAB['turm'][1]));[wandlampe(M,R_,u,2.9,.8) for R_,u in ((seiten(f,b,t)[2],8.3),(seiten(f,b,t)[2],10.7))]
for u,v,w_,hh,fa in ((-.2,0.,5.6,6.4,0),):pflanze('bougainvillea',f.p(.9,0,.18),f.w,2.2,.55,6.9,farbe=0)
for u in (.45,5.55):p=f.p(u,0,.55);topf(M,p[0],Y,p[2],.33,.55,art='oleander',ph=1.3,farbe=1)
M=teil('kolben',2);kolbensockel(M,(0,Y,0));kolbenskala(M,(0,Y,0));K,i0,i1,h_,d_=schwanenhals(M,LB.p(5.25,7.35,-2.1),(0,Y,0));INFO['rohr']=[ru(p) for p in K];INFO['rohrglas']=[i0,i1];INFO['kolben']=dict(y=Y+GK['y'],profil=GK['profil'])
for q_ in (5.6,11.9):p=h_(q_);stuetze(M,p[0],p[2],Y,p[1]-Y,d_)
M=teil('platz',3);INFO['brunnen']=[ru(p) for p in brunnen(M,BRUNNEN[0],BRUNNEN[1],Y)]
for r,y in ((1.80,.72),(1.04,1.765),(.53,2.435)):scheibe(M,v3(BRUNNEN[0],Y+y,BRUNNEN[1]),r,'quader',(.45,1.15,1.25),WASSER,24)
for w0 in (1,-1):                                                     # Treppe zur Arena mit Kachelstufen, Wangen und Steinkugeln
    x=ARENA['x']+w0*4.22;wangenmauer(M,[(x,10.,-18.3),(x,11.5,-23.3),(x,11.5,-27.3),(x,13.,-31.9)],.62,.5,unten=3.4);[pfeiler(M,x,y,z,.68,1.02) for y,z in ((10.,-18.05),(11.5,-23.3),(11.5,-27.3),(13.,-32.1))]
kacheltreppe(M,ARENA['x'],3.98,-18.8,10.,-23.2,11.5);kacheltreppe(M,ARENA['x'],3.98,-27.4,11.5,-31.8,13.)
for x,z,g in ((6.1,6.3,315),(-5.2,-6.4,135),(6.2,-6.2,45),(-20.9,1.4,180),(20.9,1.8,0) if 0 else (17.2,20.9,90),(-4.6,10.9,225)):an.bank_(M,x,boden(x,z),z,g)
S_=an.marktstand(M,STAND[0]-.35,Y,STAND[1]-1.3,180,(.16,.52,.20),karls_waren);INFO['stand']=ru(S_.p(1.3,0,0))
for x,z,g,v in ((-14.9,12.6,20,'apfel'),(-14.7,6.6,70,'apfel')):ot.korb(M,x,Y,z,g,1.25,v)
for i,(x,z,g) in enumerate(((-15.6,13.2,8),(-16.3,13.1,95),(-15.9,13.15,40))):zitronenkiste(M,x,Y+(.30 if i==2 else 0),z,g,i+3)
korbflasche(M,-15.0,Y,5.9,.26);korbflasche(M,-15.65,Y,5.7,.22,(.55,.42,.05))
# ---------- Haeuser am Platz ----------
M=teil('haus_west',4);f,b,t=front('zuhause');M.rng=np.random.default_rng(11);q=zuhause(M,f,b,t);TUER['d_home']=tuer_(f,6.);INFO['regal']=q['regal'];INFO['spiegel']=q['spiegel'];licht(q['lampen'],.62);[wandlampe(M,f,u,2.9,.7) for u in (4.55,)];[topf(M,*f.p(u,0,.5),.29,.5,art='oleander',ph=1.2,farbe=2) for u in (4.1,7.9)];pflanze('bougainvillea',f.p(11.75,0,.18),f.w,1.5,.5,5.6,farbe=1)
f,K=haus_(M,'kueche',12,(.5,),putz='creme',laden='gruen',achsen=(.17,.5,.83),balkone=((0,0),(2,2)),kaesten=(),tuerton=(.14,.40,.24),unten=(0,2),toepfe=False);FK=f
for u in (1.87,9.13):wf=bogen(u,.55,2.2,2.2,.3);gewaende(M,f,u,.55,2.2,2.2,.3,br=.14,ton=KALK_);M.flaeche(f,wf,'putz',(.03,.03,.03),raster=9,w=.004);fenster(M,f.ab(0,0,.05),u,.55,2.2,2.2,.3,tiefe=.03,spr=(4,2),bank=None);M.kasten(f,u-1.3,u+1.3,.43,.55,0,.2,'quader',KALK_,fase=.02,ohne='w');markise(M,f,u-1.45,u+1.45,3.02,1.3,.45,((.14,.50,.22),(1.55,1.5,1.4)))
ladenschild(M,f,5.5,3.32-.05,2.9,'KARLS K\u00dcCHE',(.10,.32,.18))
for x,z,g in ((-18.9,18.0,0),(-18.6,10.9,90) if 0 else (-17.6,15.4,40)):pass
M=teil('haus_nord',5);f,K=haus_(M,'s1',13,(.33,.67),putz='apri',laden='gruen',balkone=((1,1),),kaesten=(0,2));pflanze('wein',f.p(.25,0,.15),f.w,1.2,.4,4.6)
M=teil('haus_sued',6);f,K=haus_(M,'s2',14,(.34,.66),putz='ocker',laden='blau',balkone=((0,0),(2,2)),achsen=(.16,.5,.84),kaesten=(),tuerton=(.13,.40,.95));pflanze('bougainvillea',f.p(.3,0,.18),f.w,1.6,.5,5.9,farbe=0)
f,K=haus_(M,'s3',15,(.34,.66),putz='rot',laden='tuerkis',balkone=((0,2),),achsen=(.16,.5,.84),kaesten=(0,2),tuerton=(.10,.50,.55))
M=teil('haus_ost',7);f,K=haus_(M,'e1',16,(.5,),putz='salbei',laden='weiss',achsen=(.17,.5,.83),balkone=((1,1),),unten=(0,2),toepfe=False,tuerton=(1.5,1.46,1.36));FE=f     # Eisdiele
for u in (2.04,9.96):wf=bogen(u,.55,2.3,2.2,.3);gewaende(M,f,u,.55,2.3,2.2,.3,br=.14,ton=KALK_);M.flaeche(f,wf,'putz',(.03,.03,.03),raster=9,w=.004);fenster(M,f.ab(0,0,.05),u,.55,2.3,2.2,.3,tiefe=.03,spr=(4,2),bank=None);M.kasten(f,u-1.35,u+1.35,.43,.55,0,.2,'quader',KALK_,fase=.02,ohne='w');markise(M,f,u-1.5,u+1.5,3.02,1.3,.45)
ladenschild(M,f,6.,3.27,2.3,'EISDIELE',(.85,.12,.10))
f,K=haus_(M,'e2',17,(.38,.62),putz='terra',laden='gruen',balkone=((1,1),),kaesten=(0,2),achsen=(.13,.5,.87),unten=(),tuerton=(.16,.46,.26));pflanze('wein',f.p(12.7,0,.15),f.w,1.3,.4,5.0)
for i,(u,v) in enumerate(((3.6,2.55),(4.25,2.05),(3.55,1.55),(4.3,1.25),(8.7,2.55),(9.35,2.05),(8.75,1.5),(9.45,1.2))):c=f.p(u,v,.03);r=.24-.03*(i%3);M.dreh(c,[(0,.03),(r*.6,.03),(r*.95,.07),(r,.09),(r*.97,.10),(r*.6,.055),(0,.05)],22,'kacheln' if i%2 else 'putz',(1,1,1) if i%2 else ((1.5,1.2,.25),(.10,.36,.85),(.14,.55,.35),(1.6,1.5,1.3))[i//2],achse=f.w,extra=0 if i%2 else LACK)
# Tische vor der Eisdiele, Sonnenschirme
def caferunde(M,x,z,farbe,saat):
    y=boden(x,z);o=v3(x,y,z);M.dreh(o,[(.26,0),(.24,.03),(.04,.06),(.035,.68),(.10,.70),(.40,.71),(.40,.74),(0,.74)],20,'eisen',(.9,.9,.92));M.rohr([o+UP*.74,o+UP*2.45],.022,'planken',(1.5,1.2,.9),n=7);n=8
    for i in range(n):
        a,c=2*math.pi*i/n,2*math.pi*(i+1)/n;P=[o+UP*2.55,o+v3(math.cos(a)*1.25,2.12,math.sin(a)*1.25),o+v3(math.cos(c)*1.25,2.12,math.sin(c)*1.25)];t=np.array(farbe if i%2 else (1.55,1.5,1.4));N=ein(np.cross(P[2]-P[0],P[1]-P[0]));N=N if N[1]>0 else -N;M.add(P,N,[(0,0)]*3,[0,2,1],'putz',t*.92);M.add(P,-N,[(0,0)]*3,[0,1,2],'putz',t*.5);d=UP*.16;Q=[P[1],P[2],P[2]-d,P[1]-d];w=ein(v3(math.cos((a+c)/2),0,math.sin((a+c)/2)));M.add(Q,w,[(0,0)]*4,[0,1,2,0,2,3],'putz',t*.9);M.add(Q,-w,[(0,0)]*4,[0,2,1,0,3,2],'putz',t*.5)
    for k in range(3):
        a=saat+k*2.1;s=o+v3(math.cos(a)*.78,0,math.sin(a)*.78);g=F(s,(-math.sin(a),0,math.cos(a)),UP);[M.rohr([g.p(x_,0,z_),g.p(x_*.85,.45,z_*.85)],.012,'eisen',(.9,.9,.92),n=5) for x_ in (-.17,.17) for z_ in (-.17,.17)];M.dreh(s+UP*.45,[(.20,0),(.20,.025),(0,.03)],14,'planken',(1.3,1.0,.75));so=1 if (g.p(0,0,.2)-o)@(g.p(0,0,.2)-o)>(g.p(0,0,-.2)-o)@(g.p(0,0,-.2)-o) else -1;M.rohr([g.p(-.17,.45,.17*so),g.p(-.16,.82,.22*so),g.p(0,.90,.23*so),g.p(.16,.82,.22*so),g.p(.17,.45,.17*so)],.012,'eisen',(.9,.9,.92),n=5)
for i,(x,z,fa) in enumerate(((18.7,-12.2,(.85,.12,.08)),(18.3,-5.0,(.10,.45,.60)))):caferunde(M,x,z,fa,i)
caferunde(M,-18.3,17.0,(.14,.50,.22),1.2)
# ---------- Gassen: zum See, zu den Zitronen, Dorfstrasse ----------
M=teil('gasse_west',8);f,K=haus_(M,'w2',18,(.34,),putz='rosa',laden='tuerkis',balkone=((1,1),),kaesten=(0,2),pfl=('blumen','oleander'));W2=f;f,K=haus_(M,'w3',19,(.66,),putz='blau',laden='weiss',balkone=((0,0),),kaesten=(1,2),pfl=('oleander','blumen'));pflanze('bougainvillea',f.p(10.7,0,.18),f.w,1.4,.45,5.4,farbe=0);leine_oben(M,(-38.2,9+5.5,1.9),(-38.0,9+5.3,8.3),2);leine_oben(M,(-44.0,9+4.9,8.3),(-44.1,9+5.2,1.9),5)
M=teil('gasse_ost',9);f,K=haus_(M,'e3',20,(.66,),putz='creme',laden='blau',balkone=((0,0),),kaesten=(1,2),pfl=('blumen','oleander'),tuerton=(.13,.40,.95));f,K=haus_(M,'e4',21,(.34,),putz='rosa',laden='gruen',balkone=((1,1),),kaesten=(0,2));pflanze('wein',f.p(.3,0,.15),f.w,1.2,.4,4.8);leine_oben(M,(38.4,10.2+5.4,-1.5),(38.3,10.2+5.2,5.3),7)
M=teil('dorfstrasse',10);f,K=haus_(M,'n1',22,(.5,),putz='gelb',laden='gruen',balkone=((1,1),),kaesten=(0,2),pfl=('oleander','blumen'));f,K=haus_(M,'n2',23,(.66,),putz='weiss',laden='blau',balkone=((0,0),),kaesten=(1,2),tuerton=(.13,.40,.95));pflanze('bougainvillea',f.p(10.7,0,.18),f.w,1.5,.5,5.6,farbe=0);N2=f
f,b,t=front('oma');OM=f;f,K=haus_(M,'oma',24,(.34,.66),putz=(1.42,.98,.86),laden='gruen',balkone=((1,1),),kaesten=(0,2),pfl=('blumen','oleander'),tuerton=(.16,.46,.26));TUER['d_oma']=tuer_(f,K['tuer']);M.kasten(f.ab(K['tuer'],3.02,.03),-.62,.62,-.16,.16,0,.03,'putz',(1.6,1.55,1.4),fase=.008);schrift(M,f.ab(K['tuer'],3.02,.03),'OMA HILDE',0,0,.15,'putz',(.10,.34,.20),w=.03,d=.006);pflanze('rose' if 0 else 'bougainvillea',f.p(11.6,0,.18),f.w,1.6,.5,5.2,farbe=2)
# ---------- Omas Garten ----------
M=teil('garten',11);g0,g1,g2,g3=GARTEN;ot.zaun(M,[(g1,g2),(g0,g2),(g0,g3),(-25.6,g3)],boden,ton=(1.5,1.35,1.1));ot.zaun(M,[(-22.2,g3),(g1,g3),(g1,52.6)],boden,ton=(1.5,1.35,1.1));ot.zaun(M,[(g1,g2),(g1,39.6)],boden,ton=(1.5,1.35,1.1))
beet(M,-32.4,-28.6,46.6,53.6,boden,1,0);beet(M,-32.6,-28.8,42.2,45.2,boden,2,0)
for i,(x0,z0,art) in enumerate(((-26.6,37.6,'tomate'),(-23.4,37.6,'blumen'),(-20.2,37.6,'lavendel'))):          # Hochbeete aus Brettern
    y=boden(x0+1.1,z0+.7);g=F((x0,y,z0+1.4),(1,0,0),UP);[M.kasten(g,a,c,-.2,.42,d,e,'planken',(1.25,1.0,.76),fase=.01) for a,c,d,e in ((0,2.4,-.05,0),(0,2.4,-1.4,-1.35),(0,.05,-1.4,0),(2.35,2.4,-1.4,0))];M.kasten(g,.05,2.35,.3,.36,-1.35,-.05,'weg',(.45,.38,.34),ohne='v');pflanze(art,g.p(1.2,.36,-.7),(0,0,1),2.2,1.2,1.2 if art=='tomate' else .5,farbe=i)
def huehnerstall(M,x,y,z,g):
    f=rahmen(x,y,z,g);b,t=2.0,1.5;q=M.rng;H=(1.35,.42,.28)
    [M.kasten(f,a-.05,a+.05,-.2,.62,c-.05,c+.05,'balken',(1.1,.9,.72)) for a in (-.9,.9) for c in (-.1,-1.4)]
    for s,w in (('v',0),('h',-t)):[M.kasten(f,-b/2+.2*i,-b/2+.2*i+.19,.6,1.62,w-.03,w+.0,'planken',np.array(H)*q.uniform(.85,1.1)) for i in range(10) if not(s=='v' and i in (4,5))]
    for s in (-1,1):P=Polygon([(-t,.6),(0,.6),(0,1.62),(-t/2,2.25),(-t,1.62)]);k=F(f.p(s*b/2,0,0),f.w,UP);platte(M,k,P,-.02,.02,'planken',np.array(H),raster=.7)
    M.flaeche(f,Box(-.2,.6,.2,1.35),'putz',(.02,.02,.02),raster=9,w=-.06);M.kasten(f,-.2,.2,1.35,1.62,-.03,0,'planken',H);M.kasten(F(f.p(0,.62,0),f.u,ein(-f.w*1.0+UP*.58)),-.17,.17,-1.12,0,-.015,.015,'planken',(1.2,.9,.66));[M.kasten(F(f.p(0,.62,0),f.u,ein(-f.w*1.0+UP*.58)),-.17,.17,-1.05+.2*i,-1.02+.2*i,.0,.04,'planken',(1.,.75,.55)) for i in range(5)]
    for s in (-1,1):k=F(f.p(0,2.28,-t/2),f.u*s,ein(f.w*-s*(t/2+.25)*1.+UP*.0+f.w*s*0-UP*-.0) if 0 else ein(UP*.63-f.w*s*(t/2)*1.));l=math.hypot(.63,t/2)+.25;M.kasten(k,-b/2-.15,b/2+.15,-l,0,-.0,.045,'planken_grau',(1.1,1.,.9),fase=.008)
    return f
huehnerstall(M,-31.2,boden(-31.2,39.6),39.6,140);waescheleine(M,(-22.6,48.4),(-22.4,54.2),boden,3);an.bank_(M,-18.4,boden(-18.4,49.6),49.6,0);ot.eimer(M,-27.6,boden(-27.6,47.2),47.2);an.karre(M,-26.6,boden(-26.6,51.6),51.6,70);[kuerbis(M,x,boden(x,z),z,r_,i) for i,(x,z,r_) in enumerate(((-28.0,45.4,.22),(-27.6,45.9,.16),(-28.2,46.2,.19)))]
# Laube mit Wein am Gartentor
for x in (-25.2,-22.6):
    for z in (56.0,57.6):M.balken((x,boden(x,z)-.2,z),(x,boden(x,z)+2.35,z),.11,.11,tint=(1.3,1.05,.8))
yl=boden(-23.9,56.8)+2.35;[M.balken((x,yl,55.7),(x,yl,57.9),.09,.12,tint=(1.3,1.05,.8)) for x in (-25.2,-22.6)];[M.balken((-25.6,yl+.10,z),(-22.2,yl+.10,z),.07,.09,tint=(1.3,1.05,.8)) for z in np.linspace(55.8,57.8,5)];pflanze('laube',(-23.9,yl+.14,56.8),(0,0,1),3.2,2.0,.5)
# ---------- Arena ----------
M=teil('arena',12);q=arena(M,boden);q2=arenator(M,boden);INFO['schalen']=q['schalen']+q2['schalen'];INFO['fahnen']=[ru(p) for p in q['fahnen']+q2['fahnen']];[fahnenmast(M,p,3.2) for p in q['fahnen']+q2['fahnen']];TUER['d_arena']=[ARENA['x'],ARENA['y'],ARENA['tor'],0.,1.];f=F((ARENA['x'],ARENA['y'],ARENA['tor']),(1,0,0),UP);[lampe(M,*f.p(s*2.95,3.1,.02),arm=(0,0,1),st=1.) for s in (-1,1)]
# ---------- Laborhof und Stuetzmauern ----------
M=teil('mauern',13);HO=lambda x,z:Y
trockenmauer(M,[(.3,-21.),(.3,-33.7),(8.,-34.0),(16.,-34.0),(22.9,-33.4),(23.5,-29.),(23.6,-23.)][::-1],HO,lambda x,z:max(boden(x-1.3 if x<1 else x,z-1.5 if z<-33 else z) if x<22 else boden(x+1.2,z),Y+.35)+.25,.6,layer='lavastein')
trockenmauer(M,[(-27.9,-20.),(-27.8,-29.2),(-20.,-29.9),(-14.6,-29.3)][::-1],HO,lambda x,z:max(boden(x-1.4 if z>-28.5 else x,z-1.3 if z<-28.5 else z),Y+.35)+.25,.6,layer='lavastein')
for x,z in ((3.2,-32.6),(19.6,-32.4),(-26.4,-28.4),(21.9,-24.6)):topf(M,x,Y,z,.38,.62,art='oleander',ph=1.5)
an.bank_(M,8.4,Y,-32.9,90);[ot.fass(M,x,Y,z,g,.9) for x,z,g in ((14.4,-32.9,10),(15.3,-33.0,60))]
# ---------- Alte Mine ----------
M=teil('mine',14);licht(mundloch(M),.9);SH=minenhof(M,boden);INFO['kran']=ru(kranbahn(M,5.6,-96.6,STOLLEN['y'],7.));INFO['erzhaufen']=[4.2,round(boden(4.2,-87.6),2),-87.6];INFO['erzwagen']=[13.75,STOLLEN['y'],-94.2]
M=teil('stollen',15);licht(stollen(M),.75);INFO['stollen']=[ru((x,STOLLEN['y'],z)) for x,z in stollenlinie()]
# ---------- Zitronenhain ----------
M=teil('hain',16);hain(M,boden)
M=teil('presse',17);f,b,t=front('presse');M.rng=np.random.default_rng(25);licht(presse(M,f,b,t),.8);wandlampe(M,f,5.55,2.6,.8);ot.fass(M,*f.p(8.3,0,.55),20,.95);[zitronenkiste(M,*ru((x,boden(x,z)+y,z)),g,i+9) for i,(x,z,y,g) in enumerate(((66.4,-3.2,0,20),(67.2,-3.0,0,100),(88.4,4.4,0,30),(95.2,-.4,0,80),(101.8,5.2,0,10)))]
# ---------- Kalkterrassen, Steg, Bachbruecke ----------
M=teil('kalk',18);KB=kalkbecken(M,boden);KW=teil('kalkwasser',19);kalkwasser(KW,KB)
M=teil('ufer',20);licht(steg(M,boden),.9);INFO['boot']=[-67.6,Y_SEE+.02,7.35,0.];bachbruecke(M,boden)
# ---------- Huette ----------
M=teil('huette',21);f,b,t=front('huette');M.rng=np.random.default_rng(26);licht(huette(M,f,b,t),.9);hs.SCHLOTE.insert(0,[*ru(f.p(7.6,7.1,-5.6)),.95]);TUER['d_huette']=tuer_(f,3.)
# ---------- Vulkanfeld ----------
M=teil('vulkan',22);INFO['lavazaun']=[ru(p) for p in lavagelaender(M,boden)];vulkanlager(M,64.8,boden(64.8,-54.6),-54.6,110);INFO['flammen']=[feuerschale(M,x,boden(x,z),z,.9,.5) for x,z in ((72.6,-63.4),(85.6,-72.0),(74.8,-82.6))]
# ---------- Wetterstation, Blitzwiese ----------
M=teil('wiese',23);a,c=wetterstation(M,14.2,boden(14.2,99.),99.);INFO['windrad']=ru(a);INFO['windfahne']=ru(c);blitzbaum(M,-45.,boden(-45.,109.),109.);BM=[blitzfaenger(M,x,boden(x,z),z) for x,z in ((-51.,98.),(-43.,113.),(-31.,111.),(-26.6,100.))]
# ---------- Haltestelle ----------
M=teil('halt',24);hx,hz=HALTESTELLE;au.haltestelle(M,hx,boden(hx,hz),hz,0);RD_=[(a,b) for a,b,_ in linienzug(WEGE[1],10)];BW=[(BUS['x'],BUS['z'])]
for a,b in zip(RD_,RD_[1:]):                                          # Weg des Busses: aus der Haltebucht auf die rechte Spur der Landstrasse nach Osten
    if a[0]>BUS['x']+6 and a[0]<127:d=np.array((b[0]-a[0],b[1]-a[1]));d/=math.hypot(*d);k=1.65;BW.append((a[0]-d[1]*k,a[1]+d[0]*k))
INFO['busweg']=[ru((x,boden(x,z),z)) for x,z in BW]
def wartehaus(M,x,y,z):                                               # kleines gemauertes Wartehaeuschen mit Ziegeldach, offen zur Strasse
    f=F((x-1.7,y,z),(-1,0,0),UP);f=F((x+1.7,y,z),(-1,0,0),UP);b,t,hh=3.4,1.7,2.35;S,N_,R=seiten(f,b,t);pz=np.array(PUTZ['gelb'])
    for g,w in ((S,t),(N_,t),(R,b)):o=bogen(w/2,1.15,.7,.75,.35,8) if g is not R else None;p=Box(0,-.5,w,hh);M.flaeche(g,p.difference(o) if o is not None else p,'putz_alt',pz,raster=1.1);k=F(g.p(w,0,-.24),-g.u,UP);M.flaeche(k,Box(.24,0,w-.24,hh).difference(o) if o is not None else Box(.24,0,w-.24,hh),'putz_alt',pz*.95,raster=1.2);o is not None and (M.leibung(g,o,0,-.24,'quader',KALK_*.9),);platte(M,g,Box(-.05,-.6,w+.05,.55),0,.05,'lavastein',(1,1,1),raster=1.2,rueck=False)
    for u in (.12,b-.12):M.kasten(f,u-.12,u+.12,-.3,hh,-.24,.0,'quader',KALK_*.9,fase=.015)
    M.kasten(f,0,b,hh-.22,hh,-.24,.0,'quader',KALK_*.9,fase=.02);ziegeldach(M,f,b,t,hh,.42,ue=.25,walm=(0,0));[M.flaeche(g,Polygon([(0,hh),(t,hh),(t/2,hh+t/2*.42)]),'putz_alt',pz,raster=1.) for g in (S,N_)];M.kasten(f,.3,b-.3,.40,.47,-t+.26,-t+.70,'planken',(1.3,1.,.75),fase=.015);[M.kasten(f,u-.06,u+.06,0,.40,-t+.30,-t+.64,'quader',KALK_*.8) for u in (.6,b-.6)]
    p=F(f.p(b/2,0,-t+.245),f.u,UP);M.kasten(p,-.75,.75,1.05,1.85,0,.015,'putz',(1.55,1.5,1.36));schrift(M,p,'FAHRPLAN',0,1.72,.09,'putz',(.10,.20,.50),w=.015,d=.002,font='LiberationSans-Bold');[schrift(M,p,s,0,1.53-.13*i,.065,'putz',(.08,.08,.08),w=.015,d=.002,font='LiberationSans-Bold') for i,s in enumerate(('Linie 1: Salzhafen','Abfahrt nach dem','Arena-Orden'))]
wartehaus(M,10.4,boden(10.4,77.4),77.4);topf(M,8.2,boden(8.2,76.2),76.2,.30,.5,art='blumen')
# ---------- Feldsteinmauern an der Landstrasse ----------
M=teil('feldmauern',25)
RD=linienzug(WEGE[1],10)
def strassenrand(x0,x1,s):
    P=[]
    for a,b in zip(RD,RD[1:]):
        if x0<=a[0]<=x1:d=np.array((b[0]-a[0],b[1]-a[1]));d/=math.hypot(*d);P.append((a[0]-d[1]*s*4.3,a[1]+d[0]*s*4.3))
    Q=[P[0]];[Q.append(p) for p in P if math.dist(p,Q[-1])>2.4];return Q
for x0,x1,s in ((-112,-78,1),(-74,-47,1),(-16,-1,1) if 0 else (-19,-3,1),(30,62,1),(68,112,1),(-104,-66,-1),(-40,-28,-1),(44,80,-1)):an.mauer(M,[(x,boden(x,z),z) for x,z in strassenrand(x0,x1,s)],.72,.44) if 0 else trockenmauer(M,strassenrand(x0,x1,s),boden,lambda x,z:boden(x,z)+.72,.46)
# ---------- Schilder ----------
M=teil('schilder',26);x,z=3.6,18.;wegweiser(M,x,boden(x,z),z,'KOLBENHAUSEN','ARENA \u00b7 ALTE MINE',(('SCHNEEFELD',-37,-30.6),('SEE',-57,5),('VULKAN',28,-41),('ZITRONENHAIN',55,4.6)))
for x,z,g,t_,zz in ((20.2,-70.,90,'ALTE MINE',('Vorsicht: Im Ger\u00f6ll','wohnen Stoffmon!')),(55.,4.6,0,'ZITRONENHAIN',('Hier wachsen saure','Fr\u00fcchte.')),(-37.,-30.6,160,'SCHNEEFELD',('So kalt, dass','Wasser gefriert.')),(28.,-41.,55,'ZUM VULKAN',('Hei\u00df, hei\u00dfer,','am hei\u00dfesten!'))):gebietstafel(M,rahmen(x,boden(x,z),z,g),t_,zz)
# ---------- Laternen: erst die gesetzten, dann entlang aller Wege abwechselnd links und rechts ----------
M=teil('laternen',27);L1=[(-4.6,-10.4),(7.6,-11.6),(8.4,7.6),(-10.6,-5.),(-15.6,-14.8),(18.6,-16.6),(-6.2,16.6),(6.4,20.6),(-19.6,20.4),(19.8,4.6),(19.9,-1.6),(-20.2,8.2),(-20.2,2.2),(-13.6,-29.0) if 0 else (-13.4,-32.9),(-3.,-34.9),(13.,-79.),(30.,-80.6),(-57.6,8.6),(-7.4,76.2),(20.4,77.2),(-60.,-88.),(69.,-3.4)]
frei_=lambda x,z:True;L1=[p for p in L1 if not imhaus(p[0],p[1],.3)];mast(M,*L1,st=1.1);LP=list(L1)+[(l[0],l[2]) for l in LAMPEN];fl_=np.load('welt_roh/bach.npy')
for p in WEGE:
    P=[(a,c) for a,c,_ in linienzug(p,8)];s=0.;seite=1;ziel=7. if p['art']==0 else 10.
    for a,b in zip(P,P[1:]):
        l=math.dist(a,b);s+=l
        if s<ziel or l<1e-6:continue
        d=((b[0]-a[0])/l,(b[1]-a[1])/l);o=p['b']+.42;x,z=b[0]-d[1]*o*seite,b[1]+d[0]*o*seite
        if max(abs(x),abs(z))>112 or imhaus(x,z,.75) or boden(x,z)<Y_SEE+.35 or min(math.dist((x,z),q) for q in LP)<8.6 or any(strecke_([(u,w) for u,w,_ in q['p']],x,z)<q['b']+.25 for q in WEGE) or abs(boden(x,z)-boden(*b))>.45 or any(math.dist((x,z),(u,w))<1.3 for u,w,*_ in BAEUME+ZITRONEN) or DORFPLATZ[0]<x<DORFPLATZ[1] and DORFPLATZ[2]<z<DORFPLATZ[3] or -30<x<14 and -74<z<-37 or x<-110 and -12<z<30:continue
        mast(M,(x,z));LP.append((x,z));s=0.;seite=-seite;ziel=14. if p['art']==0 else 19.
# ---------- Kleinkram ----------
M=teil('klein',28);rk=np.random.default_rng(41)
for n,us in (('e3',(1.2,9.6)),('e4',(1.3,)),('w2',(9.7,)),('n1',(1.0,9.9)),('n2',(9.4,)),('s3',(1.1,10.9)),('s2',(3.9,))):
    f,b,t=front(n)
    for u in us:p=f.p(u,0,.5);topf(M,p[0],boden(p[0],p[2]),p[2],rk.uniform(.22,.34),rk.uniform(.38,.56),art=('blumen','oleander','lavendel')[int(rk.integers(3))])
for x,z in ((-4.9,-17.2),(-11.3,-17.2),(2.,-17.0) if 0 else (20.9,-17.4),(13.5,18.9) if 0 else (6.4,19.2),(-6.5,19.3),(20.9,19.2),(-20.9,-16.9)):topf(M,x,boden(x,z),z,.40,.62,art='zitrone',ph=1.7)
for x,z,g in ((-47.,8.6,270),(-54.,2.2,90),(31.4,5.0,270),(47.4,-.8,90),(-3.6,30.4,180),(3.5,58.4,0),(-3.6,62.6,180),(-25.,-27.6,90),(58.2,5.0,90) if 0 else (71.4,4.6,90),(87.9,6.,180),(101.6,-3.,0),(-56.,21.4,180),(-59.8,41.4,150),(-95.,50.4,270) if 0 else (-94.,45.8,90),(-114.2,23.,0),(-62.6,-22.4,160),(-38.,-36.8,90),(-20.,79.2,90) if 0 else (-34.2,92.4,0),(56.,89.8,270),(18.6,-64.,20) if 0 else (23.6,-64.6,0),(75.,-60.6,60)):an.bank_(M,x,boden(x,z),z,g)
for x,z,g in ((-48.6,10.,90),(40.,62.,20)):pass
ot.picknicktisch(M,59.4,boden(59.4,96.6),96.6,20);ot.picknicktisch(M,-59.6,boden(-59.6,35.2),35.2,70);an.karre(M,61.6,boden(61.6,-9.4),-9.4,200);an.karre(M,33.2,boden(33.2,-83.),-83.,30)
an.sack(M,-17.4,boden(-17.4,11.6),11.6,.3);an.sack(M,-17.6,boden(-17.6,12.4),12.4,1.2);ot.lore(M,34.6,boden(34.6,-101.),-101.,60) if 0 else None
# ---------- Was sich im Spiel aendert: vor_<name> bis dahin, nach_<name> danach ----------
torfluegel(teil('vor_arena',30),False);torfluegel(teil('nach_arena',31),True)
M=teil('nach_fest',32);goldkolben(M,-2.3,boden(-2.3,-33.9),-33.9)
for a,b,d in (((-21.8,15.9,-1.),(-3.9,14.6,-10.4),.9),((21.8,16.,-5.),(4.9,14.6,-10.4),.9),((-21.6,15.8,10.),(-8.6,16.2,19.8),.8),((21.6,15.9,8.),(10.,16.2,19.8),.8),((-7.4,16.,20.2),(7.4,16.,20.2),1.1),((-5.2,15.2,40.),(4.8,15.4,38.),.9),((-5.2,15.2,50.),(4.8,15.2,51.),.9),((-4.,13.5,-10.4),(4.,13.5,-10.4),.5),((-21.9,15.6,4.),(-21.9,15.6,4.1),0) if 0 else ((-12.9,18.6,-34.4),(-3.1,18.6,-34.4),.6)):au.wimpel(M,a,b,d)
def seerosen(M):                                                      # nach Tropfi: Seerosen am Ufer
    q=np.random.default_rng(12)
    for cx,cz,n in ((-66.,13.6,15),(-67.4,21.6,13),(-64.6,-4.6,12),(-72.,31.,10)):
        for i in range(n):
            a=q.uniform(0,6.28);d=q.uniform(.2,3.2);x,z=cx+math.cos(a)*d,cz+math.sin(a)*d
            if boden(x,z)>Y_SEE-.18:continue
            r=q.uniform(.20,.44);b0=q.uniform(0,6.28);m=15;y=Y_SEE+.022+.004*(i%4);P=[(x,y,z)]+[(x+math.cos(b0+.22+(6.28-.44)*k/m)*r,y+.012*math.sin(k*2.),z+math.sin(b0+.22+(6.28-.44)*k/m)*r) for k in range(m+1)];M.add(P,(0,1,0),[(0,0)]*(m+2),sum([[0,k+2,k+1] for k in range(m)],[]),'wiese',np.array((.95,1.5,1.2))*q.uniform(.8,1.2))
            if i%3==0:
                fa=((1.55,.80,1.0),(1.6,1.5,1.4),(1.5,1.2,.35))[int(q.integers(3))];c=v3(x+r*.5,y+.02,z)
                for ring,(nn,l,ne) in enumerate(((8,.15,.45),(7,.12,.9),(5,.08,1.25))):
                    for k in range(nn):a=2*math.pi*(k+.5*ring)/nn;u=v3(math.cos(a),0,math.sin(a));s=np.cross(UP,u);t_=c+u*math.cos(ne)*l+UP*math.sin(ne)*l;mi=c+u*math.cos(ne)*l*.5+UP*(math.sin(ne)*l*.42);P=[c,mi+s*.030,t_,mi-s*.030];N=ein(np.cross(P[1]-P[0],P[2]-P[0]));[M.add(P,N*e,[(0,0)]*4,[0,1,2,0,2,3] if e>0 else [0,2,1,0,3,2],'putz',np.array(fa)*(1. if ring else .9)) for e in (1,-1)]
                M.dreh(c,[(.022,.02),(.02,.05),(0,.055)],7,'putz',(1.5,1.0,.15))
seerosen(teil('nach_tropfi',33))
M=teil('vor_brocki',34);brocken(M,(21.0,STOLLEN['y']+1.35,-104.5),1.85,7,'basalt',(1.2,1.12,1.06),.86,26,.14);[brocken(M,(21.+a,STOLLEN['y']+.2,-103.2+c),s,40+i,'basalt',(1.15,1.08,1.02),.8,10) for i,(a,c,s) in enumerate(((-1.7,.2,.42),(1.6,.5,.36),(-.5,1.0,.28),(.9,1.2,.22)))]
M=teil('nach_brocki',35);brocken(M,(26.9,STOLLEN['y']+1.35,-103.9),1.85,7,'basalt',(1.2,1.12,1.06),.86,26,.14);[brocken(M,(26.9+a,STOLLEN['y']+.2,-102.4+c),s,40+i,'basalt',(1.15,1.08,1.02),.8,10) for i,(a,c,s) in enumerate(((-1.7,.2,.42),(1.6,.5,.36),(-.5,.9,.28)))]
M=teil('nach_voltaro',36);INFO['kette']=[ru(p) for p in lampenkette(M,BM)]
for k_,voll in (('vor_magnetix',False),('nach_magnetix',True)):        # Erzwagen unter dem Kran: erst leer, nach Magnetix voll Eisenerz
    M=teil(k_,38+voll);d_=ein(v3(14.6-13.,0,-95.6+90.));o_=v3(13.75,STOLLEN['y']+.15,-94.2);erzwagen(M,F(o_,d_,UP),voll)
def eisblumen(M):                                                     # nach Frosti: Kristalle aus Eis um die Huette und am Bach
    q=np.random.default_rng(21)
    for cx,cz,n,R_ in ((-60.,-90.4,7,2.),(-73.6,-94.,6,1.8),(-50.,-88.6,7,2.2),(-64.6,-82.,5,1.5),(-55.,-97.,6,2.)):
        for i in range(n):
            a=q.uniform(0,6.28);d=R_*math.sqrt(q.random());x,z=cx+math.cos(a)*d,cz+math.sin(a)*d;y=boden(x,z);k=int(q.integers(4,7));hh=q.uniform(.45,1.25)*(1.2-d/R_*.6)
            for j in range(k):b_=2*math.pi*j/k+q.random();ne=q.uniform(.15,.62) if j else .05;ax=ein(v3(math.cos(b_)*math.sin(ne),math.cos(ne),math.sin(b_)*math.sin(ne)));l=hh*(1 if j==0 else q.uniform(.45,.8));r=l*.105+.02;M.dreh(v3(x,y-.05,z),[(r*.8,0),(r,l*.72),(0,l)],6,'putz',np.array((.75,1.35,1.65))*q.uniform(.85,1.1),achse=ax,extra=LACK,glatt=False)
eisblumen(teil('nach_frosti',37))
# ---------- bewegte Einzelteile (im Ursprung gebaut) ----------
kuppel(teil('kuppel',40));kranarm(teil('kranarm',41),8.6);magnet(teil('magnet',42));last(teil('last',43));windrad(teil('windrad',44));windfahne(teil('windfahne',45));boot(teil('boot',46));ot.truhe(teil('truhe_unten',47));ot.truhe(teil('truhe_deckel',48),'oben')
def drachen(M):                                                       # Papierdrachen fuer die Blumenwiese, Schwanz nach -y
    F_=((.90,.12,.08),(1.45,.95,.12),(.10,.42,.85),(.14,.55,.28));E=[(0,.75),(.52,.18),(0,-.75),(-.52,.18)];f=F((0,0,0),(1,0,0),UP)
    for i in range(4):P=Polygon([(0,.18),E[i],E[(i+1)%4]]);P=P if P.exterior.is_ccw else Polygon(list(P.exterior.coords)[::-1]);[M.flaeche(f,P,'putz',np.array(F_[i])*(1. if not r else .85),raster=9,rueck=bool(r)) for r in (0,1)]
    M.rohr([(0,.75,.005),(0,-.75,.005)],.010,'planken',(1.4,1.1,.8),n=4);M.rohr([(-.52,.18,.005),(.52,.18,.005)],.010,'planken',(1.4,1.1,.8),n=4);S=[(.10*math.sin(t*4),-.75-1.7*t,.05*math.sin(t*6)) for t in np.linspace(0,1,12)];M.rohr(S,.008,'putz',(1.3,1.2,1.),n=3)
    for i in range(2,12,2):c=np.array(S[i]);[M.add([c,c+v3(s*.13,.05,0),c+v3(s*.13,-.05,0)],(0,0,r),[(0,0)]*3,[0,1,2] if (s>0)!=(r>0) else [0,2,1],'putz',F_[(i//2)%4]) for s in (-1,1) for r in (-1,1)]
drachen(teil('drachen',49))
def ballon(M):                                                        # Heissluftballon: Huelle mit bunten Bahnen, Korb; Ursprung = Korbboden
    n=16;prof=[(.55,2.6),(.95,3.3),(1.75,4.6),(2.25,5.9),(2.35,6.9),(2.05,8.0),(1.35,8.8),(.5,9.2),(0,9.28)]
    for i in range(n):M.dreh((0,0,0),prof,2,'putz',((.90,.14,.10),(1.55,1.45,1.25),(1.45,.85,.12),(.10,.42,.80))[i%4],von=2*math.pi*i/n,bis=2*math.pi*(i+1)/n,extra=0)
    M.dreh((0,0,0),[(.54,2.62),(0,2.9)],n,'putz',(.30,.12,.08));ot.dauben(M,v3(0,0,0),[(.48,0),(.52,.4),(.56,.86)],18,(1.2,.80,.45),innen=.04);M.dreh((0,0,0),[(.50,.84),(.60,.86),(.60,.94),(.50,.95)],18,'planken',(.9,.5,.3));[M.rohr([(math.cos(a)*.54,.9,math.sin(a)*.54),(math.cos(a)*.56,2.62,math.sin(a)*.56)],.014,'putz',(1.1,.95,.7),n=4) for a in np.arange(8)*math.pi/4]
ballon(teil('ballon',50))
M=teil('bus',51);f=F((-3.4,0,0),(1,0,0),UP);f=F(f.o,f.u,UP);au.bus(M,f);M=teil('busschmuck',52);[au.wimpel(M,(-2.3,2.55,s*1.13),(1.6,2.55,s*1.13),.22,.42,laternen=False) for s in (-1,1)];[pflanze('blumen',(3.5,1.5,0),(1,0,0),1.,.3,.4,farbe=0)] if 0 else None
FREI=('kuppel','kranarm','magnet','last','windrad','windfahne','boot','truhe_unten','truhe_deckel','drachen','ballon','bus','busschmuck')
# ---------- gescannte Modelle (scan_roh/, Texturen in scan_tex.py): S = Teile fuer scan.netz ----------
S={}
if os.path.exists('scan_roh') and not os.environ.get('OHNE_SCAN'):
    from kulisse import kulisse;kulisse(S,boden,h,T,FREI)
json.dump(sz.PFLANZEN,open('welt_roh/pflanzen.json','w'))
D={k:m.daten() for k,m in T.items()};wechsel=lambda k:next((w for w in k.replace('s:','').split(':') if w[:4] in('vor_','nach')),'')
for k,q in S.items():D['s:'+k]=dict(P=np.concatenate(q['P']).astype(np.float32),N=np.concatenate(q['N']).astype(np.float32),UV=np.concatenate(q['UV']).astype(np.float32),T=np.concatenate(q['T']).astype(np.float32),L=np.concatenate(q['L']),X=np.concatenate(q['X']),Z=np.concatenate(q['Z']),I=np.concatenate(q['I']))
print('gebaut',round(time.time()-t0,1),'s; Dreiecke',{k:len(d['I']) for k,d in D.items()},'gesamt',sum(len(d['I']) for d in D.values()),'Laternen',len(LAMPEN))
def bodennetz():
    s=hb[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1))[~np.load('welt_roh/loch.npy')[1:-1:2,1:-1:2]];I=np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3);return P,I   # ohne die Oeffnung am Mundloch
FEST=[(d['P'],d['I']) for k,d in D.items() if k not in FREI and not wechsel(k) and k!='kalkwasser']+[bodennetz()]
def rechne(a):                                    # Himmelslicht und Laternenlicht fuer ein Stueck
    k,P,N=a;w=wechsel(k[0])
    if w not in rechne.s:rechne.s[w]=pk.szene(FEST+([(d['P'],d['I']) for n,d in D.items() if wechsel(n)==w] if w else []))
    s=rechne.s[w];return k,*pk.himmelsicht(s,P,N,K=40),pk.lampenlicht(s,P,N,LAMPEN)
rechne.s={}
if __name__=='__main__':
    la_=cv2.resize(np.clip(1.05-np.clip(np.load('welt_roh/lava.npy').astype(np.float32),0,99)/11,0,1)**2,(1024,1024),interpolation=cv2.INTER_AREA)      # Schein der Lava auf dem Boden
    schatten=(np.dstack([la_,np.zeros((1024,1024)),np.ones((1024,1024))])*255).astype(np.uint8)
    if not SCHNELL:
        auf=[]
        for k,d in D.items():
            if k in FREI:continue
            P=pk.innen(d['P'],d['I'],N=d['N']);n=len(P)
            for a in range(0,n,9000):auf.append(((k,a),P[a:a+9000],d['N'][a:a+9000]))
        g=(np.arange(1024)+.5)/4-128;X,Z=np.meshgrid(g,g);Hh=cv2.remap(hb.astype(np.float32),((X+128)*4).astype(np.float32),((Z+128)*4).astype(np.float32),cv2.INTER_LINEAR)   # Boden: 0,25-m-Raster in der Naehe von Bauten
        nah=np.zeros((1024,1024),np.uint8)
        for k,d in D.items():
            if k not in FREI and not wechsel(k):p=d['P'];nah[np.clip(((p[:,2]+128)*4).astype(int),0,1023),np.clip(((p[:,0]+128)*4).astype(int),0,1023)]=1
        nah=cv2.dilate(nah,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
        for l in LAMPEN:nah|=(X-l[0])**2+(Z-l[2])**2<196
        zi,xi=np.where(nah);gz,gx=np.gradient(Hh,.25);bn=np.stack([-gx[zi,xi],np.ones(len(zi)),-gz[zi,xi]],1);bn/=np.linalg.norm(bn,axis=1,keepdims=True);bp=np.stack([X[zi,xi],Hh[zi,xi]+.03,Z[zi,xi]],1)
        for a in range(0,len(bp),20000):auf.append((('boden',a),bp[a:a+20000],bn[a:a+20000]))
        with Pool(4) as p:erg=dict((k,(a,g_,e)) for k,a,g_,e in p.imap_unordered(rechne,auf,chunksize=1))
        ao=np.ones(len(bp),np.float32);la=np.zeros(len(bp),np.float32)
        for (k,a),(x,g_,e) in erg.items():
            if k=='boden':ao[a:a+len(x)]=x;la[a:a+len(x)]=e
            else:d=D[k];d.setdefault('A',np.ones(len(d['P']),np.float32))[a:a+len(x)]=x;d.setdefault('E',np.zeros(len(d['P']),np.float32))[a:a+len(x)]=e;d.setdefault('G',np.ones(len(d['P']),np.float32))[a:a+len(x)]=g_
        for k,d in D.items():
            if 'G' in d:d['A']=pk.fuellen(d['I'],d['A'],d.pop('G'))
        sA=np.ones((1024,1024),np.float32);sL=np.zeros((1024,1024),np.float32);sA[zi,xi]=ao;sL[zi,xi]=la;sA=cv2.GaussianBlur(sA,(3,3),.7)
        if os.path.exists('welt_roh/baumschatten.npy'):sA*=np.load('welt_roh/baumschatten.npy')
        schatten=(np.dstack([la_,np.sqrt(np.clip(sL,0,1)),np.clip(sA,0,1)])*255).astype(np.uint8)
    os.makedirs('fertig/gelaende',exist_ok=True);cv2.imwrite('fertig/gelaende/schatten.webp',schatten,[cv2.IMWRITE_WEBP_QUALITY,88])
    pk.schreib('welt_roh/stadt',[dict(name=k,**d) for k,d in D.items() if k[:2]!='s:']);pk.schreib('welt_roh/scan',[dict(name=k[2:],**d) for k,d in D.items() if k[:2]=='s:'])
    json.dump(dict(sitze=[ru(q) for q in an.SITZE],schlote=hs.SCHLOTE,lampen=[ru(l) for l in LAMPEN],**INFO),open('fertig/stadt.json','w'));print('fertig',round(time.time()-t0,1),'s','(ohne Schatten)' if SCHNELL else '')
