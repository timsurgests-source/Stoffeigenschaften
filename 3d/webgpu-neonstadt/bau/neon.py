# Leuchtroehren, Schilder, farbige Lampen, Bilderbogen fuer Plakate und Elementkacheln
import cv2
from PIL import Image,ImageDraw,ImageFont
from bauten import *
from dinge import kugel
import elemente as el
# Farben der Gase und Flammen (linear); jede Lichtfarbe der Stadt gehoert zu einem echten Element
NEON=(1.0,.13,.025);HELIUM=(1.0,.42,.36);ARGON=(.36,.10,1.0);XENON=(.16,.46,1.0);KRYPTON=(.52,.80,1.0);NATRIUM=(1.0,.46,.04);LITHIUM=(1.0,.045,.10);KALIUM=(.52,.16,1.0);QUECK=(.55,.86,1.0);WARM=(1.0,.60,.28);WEISS=(1.0,.88,.74);GRUEN=(.10,1.0,.30);ROSA=(1.0,.10,.52);TUERKIS=(.04,.85,.80);GELB=(1.0,.70,.06);KALT=(.72,.88,1.0)
INFO=dict(rauch=[],flammen=[],scans=dict(g=[],k=[]));ALLTAG={};SCANS={}   # was das Spiel ausser den Netzen braucht: Dampf, Flammen, gescannte Gegenstaende, Orte der Alltagsfunde
LAMPEN=[];SCHEIN=[]                              # alle Lampen (fuer farblicht in packen.py und den Lichtschein im Spiel); weicher Schein hinter Schildern
def licht(M,p,st,farbe,reich=16.,richt=None,schein=1.,weich=.08,frei=.42,g=None,weit=0.):   # schein = Groesse des Lichtflecks (0 = keiner); weit = Meter, um die der Strahler gleichmaessiger leuchtet; Gruppe und Takt vom Netz
    LAMPEN.append(dict(p=[round(float(v),3) for v in p],st=float(st),f=[float(v) for v in farbe],g=M.g if g is None else g,t=round(float(M.f),3),reich=float(reich),richt=None if richt is None else [float(v) for v in ein(np.asarray(richt,float))],schein=float(schein),weich=weich,frei=frei,weit=float(weit)))
class gruppe:                                    # with gruppe(M,2,.3): alles darin Leuchtende gehoert zu Kapitel 2
    def __init__(s,M,g,f=0.):s.M,s.g,s.f=M,g,f
    def __enter__(s):s.a=(s.M.g,s.M.f);s.M.g,s.M.f=s.g,s.f;return s.M
    def __exit__(s,*_):s.M.g,s.M.f=s.a
# ---------- Schrift aus einem Strich, wie gebogene Glasroehren ----------
def _b(cx,cy,rx,ry,a,e,n=9):return [(cx+rx*math.cos(math.radians(t)),cy+ry*math.sin(math.radians(t))) for t in np.linspace(a,e,n)]
_O=_b(.35,.5,.35,.5,90,450,21);_C=_b(.36,.5,.36,.5,40,320,16)
STRICH={'A':(.72,[[(0,0),(.36,1),(.72,0)],[(.13,.36),(.59,.36)]]),'B':(.62,[[(0,.52),(.34,.52)]+_b(.36,.26,.26,.26,90,-90)+[(0,0),(0,1),(.32,1)]+_b(.33,.76,.23,.24,90,-90)+[(.2,.52)]]),'C':(.66,[_C]),'D':(.68,[[(0,0),(0,1),(.26,1)]+_b(.28,.5,.40,.5,90,-90,13)+[(0,0)]]),
 'E':(.56,[[(.56,1),(0,1),(0,0),(.56,0)],[(0,.52),(.46,.52)]]),'F':(.54,[[(.54,1),(0,1),(0,0)],[(0,.52),(.44,.52)]]),'G':(.72,[_C+[(.68,.18),(.68,.46),(.42,.46)]]),'H':(.66,[[(0,0),(0,1)],[(.66,0),(.66,1)],[(0,.5),(.66,.5)]]),'I':(.0,[[(0,0),(0,1)]]),'J':(.46,[[(.46,1),(.46,.24)]+_b(.23,.24,.23,.24,0,-170)]),
 'K':(.62,[[(0,0),(0,1)],[(.6,1),(0,.42)],[(.2,.60),(.62,0)]]),'L':(.52,[[(0,1),(0,0),(.52,0)]]),'M':(.82,[[(0,0),(0,1),(.41,.30),(.82,1),(.82,0)]]),'N':(.66,[[(0,0),(0,1),(.66,0),(.66,1)]]),'O':(.70,[_O]),'P':(.60,[[(0,0),(0,1),(.32,1)]+_b(.33,.73,.27,.27,90,-90)+[(0,.46)]]),
 'Q':(.72,[_O,[(.46,.24),(.72,-.04)]]),'R':(.62,[[(0,0),(0,1),(.32,1)]+_b(.33,.74,.26,.26,90,-90)+[(0,.48)],[(.30,.48),(.62,0)]]),'S':(.60,[_b(.31,.75,.28,.25,35,270,12)+_b(.30,.25,.29,.25,90,-145,12)]),'T':(.64,[[(0,1),(.64,1)],[(.32,1),(.32,0)]]),'U':(.64,[[(0,1),(0,.32)]+_b(.32,.32,.32,.32,180,360,11)+[(.64,1)]]),
 'V':(.70,[[(0,1),(.35,0),(.70,1)]]),'W':(1.0,[[(0,1),(.25,0),(.5,.78),(.75,0),(1.0,1)]]),'X':(.64,[[(0,0),(.64,1)],[(0,1),(.64,0)]]),'Y':(.66,[[(0,1),(.33,.46),(.66,1)],[(.33,.46),(.33,0)]]),'Z':(.60,[[(0,1),(.60,1),(0,0),(.60,0)]]),
 '0':(.58,[_b(.29,.5,.29,.5,90,450,19)]),'1':(.24,[[(0,.78),(.24,1),(.24,0)]]),'2':(.56,[_b(.28,.72,.27,.28,160,-35,10)+[(0,0),(.56,0)]]),'3':(.56,[_b(.27,.76,.25,.24,150,-80,10)+_b(.27,.26,.28,.26,85,-150,11)]),'4':(.60,[[(.44,0),(.44,1),(0,.30),(.60,.30)]]),'5':(.56,[[(.50,1),(.06,1),(.03,.56)]+_b(.27,.31,.28,.31,120,-145,12)]),
 '6':(.56,[[(.44,1),(.10,.50)]+_b(.28,.29,.28,.29,150,510,17)]),'7':(.54,[[(0,1),(.54,1),(.18,0)]]),'8':(.56,[_b(.28,.75,.23,.24,-90,270,13)+_b(.28,.25,.28,.26,90,-270,15)]),'9':(.56,[_b(.28,.71,.28,.29,-30,330,17)+[(.42,.36),(.12,0)]]),
 '-':(.34,[[(0,.48),(.34,.48)]]),'.':(.05,[[(0,0),(.05,.0),(.05,.05)]]),'&':(.72,[[(.72,0),(.16,.70)]+_b(.30,.80,.18,.20,200,-40,9)+[(.08,.36)]+_b(.24,.22,.24,.22,150,350,9)+[(.66,.42)]]),'!':(.0,[[(0,.30),(0,1)],[(0,0),(0,.08)]]),"'":(.05,[[(.05,1),(0,.80)]]),' ':(.34,[]),'+':(.44,[[(0,.48),(.44,.48)],[(.22,.26),(.22,.70)]])}
for u_,g_ in (('Ä','A'),('Ö','O'),('Ü','U')):b_=STRICH[g_][0];STRICH[u_]=(b_,STRICH[g_][1]+[[(b_/2-.15,1.16),(b_/2-.11,1.24)],[(b_/2+.11,1.16),(b_/2+.15,1.24)]])
STRICH['É']=(STRICH['E'][0],STRICH['E'][1]+[[(.22,1.14),(.42,1.30)]])
def rund(p,q=.075):                              # Ecken der Roehre abrunden: Glas laesst sich nur biegen
    if len(p)<3:return p
    o=[p[0]];p=[np.array(v,float) for v in p]
    for a,b,c in zip(p,p[1:],p[2:]):
        la,lc=np.linalg.norm(a-b),np.linalg.norm(c-b)
        if la<1e-6 or lc<1e-6:continue
        w=(a-b)@(c-b)/la/lc
        if w<-.90:o.append(tuple(b));continue
        k=min(q,la*.45,lc*.45);x,y=b+(a-b)/la*k,b+(c-b)/lc*k
        for t in (0,.35,.65,1):o.append(tuple(x*(1-t)**2+b*2*t*(1-t)+y*t*t))
    return o+[tuple(p[-1])]
def textbreite(t,weit=.26):return sum(STRICH[c][0]+weit for c in t)-weit
def zuege(t,u,v,h,weit=.26,schraeg=0.):          # Strichzuege eines Textes, Mitte bei (u,v), Buchstabenhoehe h
    x=-textbreite(t,weit)/2;L=[]
    for c in t:
        b,z=STRICH[c];L+=[[(u+(x+a+(e-.5)*schraeg)*h,v+(e-.5)*h) for a,e in rund(q)] for q in z];x+=b+weit
    return L
# ---------- Roehren ----------
def roehre(M,f,zug,w,r,farbe,enden=True,n=6,hell=1.):     # eine Leuchtroehre in der Schildebene f, w = Abstand von der Wand
    p=[f.p(u,v,w) for u,v in zug];zu=np.linalg.norm(p[0]-p[-1])<1e-3
    if enden and not zu:p=[f.p(*zug[0],w*.25)]+p+[f.p(*zug[-1],w*.25)]
    M.rohr(p,r,'putz',np.asarray(farbe)*hell,n=n,extra=ROEHRE)
def strichlaenge(L):return sum(math.hypot(b[0]-a[0],b[1]-a[1]) for z in L for a,b in zip(z,z[1:]))
def roehrenlicht(M,f,L,w,farbe,st=.075,vor=.8,ab=1.7,weich=.14):    # Licht vor einem Schild: Punktlampen entlang der laengeren Seite, Staerke nach Roehrenlaenge
    P=[((a[0]+b[0])/2,(a[1]+b[1])/2,math.hypot(b[0]-a[0],b[1]-a[1])) for z in L for a,b in zip(z,z[1:])]
    if not P:return
    A=np.array(P);k=0 if np.ptp(A[:,0])>=np.ptp(A[:,1]) else 1;lo,hi=A[:,k].min(),A[:,k].max();n=max(1,round((hi-lo)/ab));i=np.clip(((A[:,k]-lo)/max(hi-lo,1e-6)*n).astype(int),0,n-1)
    for j in range(n):
        q=A[i==j]
        if len(q):g=q[:,2].sum();m=(q[:,:2]*q[:,2:]).sum(0)/g;licht(M,f.p(*m,w+vor),st*g,farbe,reich=17.,richt=f.w,schein=0,weich=weich)
def schein(M,f,L,farbe,w=.02,staerke=1.,rand=.55,breit=1.):SCHEIN.append(dict(f=f,L=[[tuple(map(float,q)) for q in z] for z in L],farbe=tuple(float(v)*staerke for v in farbe),w=w,rand=rand*breit,s=breit,g=M.g,t=M.f))
def neonschrift(M,f,text,u,v,h,farbe,w=.10,r=None,weit=.26,schraeg=0.,licht_=1.,schein_=1.,hinten=.02):      # einfache Roehrenschrift mit Halo und Licht; Rueckgabe Breite
    L=zuege(text,u,v,h,weit,schraeg);r=r or max(.011,min(.030,h*.030))
    for z in L:roehre(M,f,z,w,r,farbe)
    if schein_:schein(M,f,L,farbe,hinten,schein_,breit=max(.45,min(1.4,h/.55)))
    if licht_:roehrenlicht(M,f,L,w,farbe,.075*licht_)
    return textbreite(text,weit)*h
def umrisse(text,h,font='Inter-Black',weit=.10):       # Umrisse fetter Buchstaben als Polygone, Ursprung unten links
    from shapely.affinity import affine_transform as af
    x=0;R=[]
    for c in text:
        G,b=blockglyphe(c,font)
        R.append([af(p,(h,0,0,h,x*h,0)) for p in G]);x+=b+weit
    return R,(x-weit)*h
_BG={}
def blockglyphe(c,font='Inter-Black'):
    if (c,font) in _BG:return _BG[c,font]
    pf=f'/usr/share/fonts/opentype/inter/{font}.otf' if font.startswith('Inter') else f'/usr/share/fonts/truetype/liberation/{font}.ttf';fo=ImageFont.truetype(pf,480);cap=fo.getbbox('H');s=1/(cap[3]-cap[1]);b=fo.getlength(c);im=Image.new('L',(int(b)+200,900));ImageDraw.Draw(im).text((100,100),c,255,font=fo)
    K,H_=cv2.findContours((np.array(im)>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);pt=lambda k:[((x-100)*s,(100+cap[3]-y)*s) for x,y in k[:,0]];L=[]
    for i,k in enumerate(K):
        if H_[0][i][3]<0 and len(k)>8:
            lo=[];j=H_[0][i][2]
            while j>=0:lo+=[pt(K[j])] if len(K[j])>8 else [];j=H_[0][j][0]
            L.append(Polygon(pt(k),lo).simplify(.008).buffer(0))
    _BG[c,font]=(L,b*s-.06);return _BG[c,font]
def ringe(p):
    aus=[]
    for g in (p.geoms if hasattr(p,'geoms') else [p]):
        if g.is_empty or g.geom_type!='Polygon':continue
        aus+=[list(g.exterior.coords)]+[list(q.coords) for q in g.interiors]
    return aus
def blockschrift(M,f,text,u,v,h,farbe,w=.03,d=.16,innen=.075,r=None,weit=.12,senkrecht=False,koerper=(.030,.030,.036),doppelt=True,font='Inter-Black',licht_=1.,schein_=1.,schritt=1.22):
    # grosse Buchstaben: dunkler Blechkoerper mit Umrissroehren vorn (auf Wunsch doppelte Linie); Mitte bei (u,v); senkrecht = untereinander
    from shapely.affinity import translate as tr
    R,br=umrisse(text,h,font,weit);r=r or max(.014,h*.020);Z=[]
    for i,ps in enumerate(R):
        if senkrecht:
            b=unary_union(ps).bounds;ps=[tr(p,u-(b[0]+b[2])/2,v+(len(text)-1)/2*h*schritt-i*h*schritt-h/2) for p in ps]
        else:ps=[tr(p,u-br/2,v-h/2) for p in ps]
        for p in ps:
            for q in (p.geoms if hasattr(p,'geoms') else [p]):M.flaeche(f,q,'lack',koerper,raster=99,w=w+d);M.leibung(f,Polygon(q.exterior),w+d,w,'lack',np.asarray(koerper)*1.4,aussen=True,teil=99);[M.leibung(f,Polygon(k),w+d,w,'lack',np.asarray(koerper)*1.2,teil=99) for k in q.interiors]
            for k,l in ((innen,Z),)+(((innen+.105,Z),) if doppelt else ()):
                for z in ringe(p.buffer(-k*h).simplify(.006*h)):
                    if strichlaenge([z])>.12*h:l.append(z)
    for z in Z:roehre(M,f,z,w+d+r*1.3,r,farbe,enden=False)
    if schein_:schein(M,f,Z,farbe,w-.012,schein_,breit=max(.7,min(2.2,h/.9)));schein(M,f,Z,farbe,w+d+.004,schein_*.55,rand=.12,breit=.5)
    if licht_:roehrenlicht(M,f,Z,w+d,farbe,.045*licht_,vor=.9,ab=1.9)
    return br
def rahmenrohr(M,f,u0,u1,v0,v1,farbe,w=.06,r=.020,ecke=.10,schein_=1.,licht_=1.,st=.06,enden=False):    # Leuchtroehre als Rechteck mit runden Ecken
    z=rund([((u0+u1)/2,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0),((u0+u1)/2,v0)],ecke);roehre(M,f,z,w,r,farbe,enden=False)
    if schein_:schein(M,f,[z],farbe,.02,schein_,breit=.8)
    if licht_:
        for a,b in (((u0,v0),(u0,v1)),((u1,v0),(u1,v1)),((u0,v0),(u1,v0)),((u0,v1),(u1,v1))):roehrenlicht(M,f,[[a,b]],w,farbe,st*licht_,ab=2.6)
def leiste(M,f,a,b,farbe,w=.05,r=.022,schein_=.8,st=.06,ab=2.4,licht_=1.):               # gerade Leuchtroehre von a nach b auf der Wand
    roehre(M,f,[a,b],w,r,farbe)
    if schein_:schein(M,f,[[a,b]],farbe,.015,schein_,breit=.8)
    if licht_:roehrenlicht(M,f,[[a,b]],w,farbe,st*licht_,ab=ab)
def pfeil(u,v,s,g=0):c,n=math.cos(math.radians(g)),math.sin(math.radians(g));return [[(u+(x*c-y*n)*s,v+(x*n+y*c)*s) for x,y in z] for z in ([(-.5,0),(.5,0)],[(.18,.26),(.5,0),(.18,-.26)])]
# ---------- Bilderbogen ----------
KACHEL=12                                         # Bogen 0: 12 x 12 Elementkacheln (R Symbol und Zahl, G Rahmen, B weicher Schein); Bogen 1: Plakate (Raster 8 x 8)
def bildflaeche(M,f,u0,u1,v0,v1,feld,bogen,tint=(1,1,1),art=LBILD,w=0.):                    # Rechteck aus einem Bogen; feld = (x0,y0,x1,y1) in 0..1; uv x 64, damit die Rundung beim Packen fein genug ist
    x0,y0,x1,y1=[v*64 for v in feld];M.add([f.p(u0,v0,w),f.p(u1,v0,w),f.p(u1,v1,w),f.p(u0,v1,w)],f.w,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)],[0,1,2,0,2,3],bogen,tint,art)
def elementkachel(M,f,u,v,s,Z,w=0.,farbe=None):k=Z-1;x,y=k%KACHEL,k//KACHEL;q=1/KACHEL;bildflaeche(M,f,u-s/2,u+s/2,v-s/2,v+s/2,(x*q,y*q,(x+1)*q,(y+1)*q),0,farbe or el.FARBE[el.familie(Z)],w=w)
def plakat(M,f,u0,u1,v0,v1,name,w=.012,leucht=0.,rand=True):                                # Plakat an der Wand oder (leucht > 0) im Leuchtkasten
    import plakate as pl
    x,y,b,h=pl.FELD[name];feld=(x/8+.002,y/8+.002,(x+b)/8-.002,(y+h)/8-.002)
    if leucht:
        M.kasten(f,u0-.06,u1+.06,v0-.06,v1+.06,w-.012,w+.10,'lack',(.05,.05,.058),fase=.012,ohne='w');bildflaeche(M,f,u0,u1,v0,v1,feld,1,np.ones(3)*leucht,LBILD,w+.103)
        licht(M,f.p((u0+u1)/2,(v0+v1)/2,w+.45),.16*leucht*(u1-u0)*(v1-v0),pl.TON.get(name,WEISS),reich=10.,richt=f.w,schein=0)
    else:
        if rand:M.kasten(f,u0-.03,u1+.03,v0-.03,v1+.03,w-.012,w,'lack',(.12,.12,.13),ohne='w')
        bildflaeche(M,f,u0,u1,v0,v1,feld,1,(1,1,1),BILD,w+.004)
def scheinbogen(M,ziel='roh_schild/schein.png',B=2048,H=1024):   # alle weichen Lichtscheine in ein Bild packen und als Flaechen vor die Waende legen (eigenes Netz, wird aufaddiert)
    from shapely.geometry import MultiLineString
    os.makedirs(os.path.dirname(ziel),exist_ok=True);L=[]
    for q in SCHEIN:
        A=np.array([p for z in q['L'] for p in z]);q['b']=(A[:,0].min()-q['rand'],A[:,1].min()-q['rand'],A[:,0].max()+q['rand'],A[:,1].max()+q['rand'])
    faktor=1.
    while True:                                   # so grob rastern, dass alles hineinpasst
        L=[]
        for q in SCHEIN:
            b=q['b'];w,h=b[2]-b[0],b[3]-b[1];px=min(26/max(.45,q['s'])*faktor,250/max(w,h));L.append((max(4,math.ceil(h*px)),max(4,math.ceil(w*px)),px,q))
        x=y=z=0;ok=True;ort=[]
        for h,w,px,q in sorted(L,key=lambda a:-a[0]):
            if x+w+2>B:x=0;y+=z+2;z=0
            if y+h+2>H:ok=False;break
            ort.append((x,y,w,h,px,q));x+=w+2;z=max(z,h)
        if ok:break
        faktor*=.92
    bild=np.zeros((H,B),np.float32)
    for x,y,w,h,px,q in ort:
        S=4;im=np.zeros((h*S,w*S),np.uint8);b=q['b']
        for zug in q['L']:cv2.polylines(im,[np.round(np.array([((u-b[0])*px*S,(b[3]-v)*px*S) for u,v in zug])*8).astype(np.int32)],False,255,max(1,round(.05*px*S*q['s'])),cv2.LINE_AA,3)
        a=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255;s=q['s'];g=lambda k:cv2.GaussianBlur(a,(0,0),max(.4,k*s*px),borderType=cv2.BORDER_CONSTANT)
        t=g(.055)*1.15+g(.13)*1.25+g(.27)*1.1;r=np.minimum(np.minimum(np.arange(w)+.5,w-np.arange(w)-.5)[None],np.minimum(np.arange(h)+.5,h-np.arange(h)-.5)[:,None])/(q['rand']*px*.55);bild[y:y+h,x:x+w]=np.clip(t,0,1)*np.clip(r,0,1)
        f=q['f'];M.g,M.f=q['g'],q['t'];x0,x1,y0,y1=x/B*64,(x+w)/B*64,y/H*64,(y+h)/H*64;M.add([f.p(b[0],b[1],q['w']),f.p(b[2],b[1],q['w']),f.p(b[2],b[3],q['w']),f.p(b[0],b[3],q['w'])],f.w,[(x0,y1),(x1,y1),(x1,y0),(x0,y0)],[0,1,2,0,2,3],0,q['farbe'],0)
    cv2.imwrite(ziel,(np.sqrt(bild)*255+.5).astype(np.uint8));print('Lichtscheine',len(ort),'Raster',round(faktor,2))
