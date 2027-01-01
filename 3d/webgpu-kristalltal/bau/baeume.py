# Baeume und Straeucher: Aeste wachsen zu Zielpunkten in der Krone (Space Colonization), Zweigbilder (zweige.py) sitzen an den Spitzen.
# Ergebnis: welt_roh/baum (Netze je Art und Stufe) + fertig/baum.json (Standorte)
import numpy as np,json,math,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
from netz import Netz,ein,v3
import packen as pk
KA,KH=4,2                                         # Kacheln in der Bildtafel (Spalten, Zeilen)
def kugel(rng,n):v=rng.normal(size=(n,3));return v/np.linalg.norm(v,axis=1,keepdims=True)
def wachse(rng,stamm,A,D=.30,di=2.6,dk=.62,trop=(0,.10,0),mal=160,unruhe=.22):
    P=[np.array(p,float) for p in stamm];E=[i-1 for i in range(len(stamm))];A=A.copy();trop=np.array(trop)
    for it in range(mal):
        if len(A)<3:break
        Q=np.array(P);d,i=cKDTree(Q).query(A);m=d<(di if it>6 else 99)
        if not m.any():break
        R=np.zeros_like(Q);np.add.at(R,i[m],(A[m]-Q[i[m]])/d[m][:,None]);akt=np.unique(i[m]);neu=[]
        for a in akt:
            if a<len(stamm)*.45:continue
            r=ein(ein(R[a])+trop+rng.normal(size=3)*unruhe);n=Q[a]+r*D
            if min((np.linalg.norm(n-q) for q in neu),default=9)<D*.4 or np.linalg.norm(Q-n,axis=1).min()<D*.45:continue
            neu.append(n);P.append(n);E.append(int(a))
        if not neu:break
        d,_=cKDTree(np.array(neu)).query(A);A=A[d>dk]
    return np.array(P),np.array(E)
def dicken(P,E,spitze=.011,n=2.35,stamm=None):
    k=[[] for _ in P]
    for i,e in enumerate(E):
        if e>=0:k[e].append(i)
    r=np.zeros(len(P))
    for i in range(len(P)-1,-1,-1):r[i]=max(spitze,sum(r[c]**n for c in k[i])**(1/n))
    if stamm:r*=np.where(r>.02,(stamm/r[0])**np.clip(np.log(r/.02)/np.log(max(r[0],.021)/.02),0,1),1)
    return r,k
def holz(M,P,E,r,k,min_r,lay,ton,seiten=9,fuss=1.55):
    h0=P[0][1];starts=[0]
    while starts:
        i=starts.pop();kette=[E[i]] if E[i]>=0 else [];kette.append(i)
        while k[i]:
            c=sorted(k[i],key=lambda q:-r[q]);starts+=[q for q in c[1:] if r[q]>=min_r];i=c[0]
            if r[i]<min_r*.6:break
            kette.append(i)
        if len(kette)<2:continue
        pk_=[P[j] for j in kette];rr=[min(r[j],r[kette[1]]*1.02) if q==0 and E[kette[1]]>=0 else r[j] for q,j in enumerate(kette)]
        if E[kette[0]]<0:rr=[a*(1+(fuss-1)*math.exp(-(p[1]-h0)*2.6)) for a,p in zip(rr,pk_)]
        # Punkte ausduennen: nur wo sich Richtung oder Dicke aendert
        keep=[0]
        for q in range(1,len(pk_)-1):
            a,b=pk_[keep[-1]],pk_[q];
            if np.linalg.norm(b-a)>(.45 if rr[q]>.05 else .8) or (rr[keep[-1]]-rr[q])/rr[keep[-1]]>.22:keep.append(q)
        keep.append(len(pk_)-1);R=rr[0];n=seiten if R>.13 else max(5,seiten-3) if R>.06 else 4 if R>.028 else 3
        M.rohr([pk_[q] for q in keep],[rr[q] for q in keep],lay,ton(R) if callable(ton) else ton,n=n)
def sicht(V,N,L,rng,sig=.55,K=28):                 # Himmelslicht in der Krone: Weg durch die Laubballen (Ellipsoide) daempft
    d=kugel(rng,K);d[:,1]=np.abs(d[:,1])*.9+.1;d/=np.linalg.norm(d,axis=1,keepdims=True);w=np.zeros(len(V))
    for s in d:
        t=np.zeros(len(V))
        for c,r in L:
            o=(V-c)/r;q=s/r;a=q@q;b=o@q;cc=(o*o).sum(1)-1;D=b*b-a*cc;m=D>0;x=np.sqrt(np.where(m,D,0));t0=np.maximum((-b-x)/a,0);t1=np.maximum((-b+x)/a,0);t+=np.where(m,t1-t0,0)
        w+=np.exp(-sig*t)
    return w/K
def laub(M,rng,C,L,kr,gr,kacheln,ton,streu=.10,doppelt=True,flach=0.,hoehe=1.,rollen=True,schwank=1.):
    # C: Mittelpunkte der Bueschel, L: Laubballen (Mitte, Radien), kr: Kronenmitte
    P,N,U,T,X,Z,I=[],[],[],[],[],[],[];n=0;Lc=np.array([c for c,_ in L]);Lr=np.array([r for _,r in L])
    for c in C:
        j=int(np.argmin((((c-Lc)/Lr)**2).sum(1)));o=ein(ein((c-Lc[j])/Lr[j])*.65+ein(c-kr)*.35+v3(0,.12,0));s=gr*rng.uniform(.82,1.22);kc=int(rng.choice(kacheln));f=1+rng.normal()*streu;tt=np.array(ton)*f*np.array([1+rng.normal()*.05,1,1+rng.normal()*.05]);ph=int(rng.integers(256));a=ein(o*(1-flach)+v3(0,flach,0)+rng.normal(size=3)*.42)
        for q in range(2 if doppelt else 1):
            nn=a if q==0 else ein(np.cross(a,ein(rng.normal(size=3)))+a*.25);r=ein(np.cross(v3(0,1,0) if abs(nn[1])<.95 else v3(1,0,0),nn));h=np.cross(nn,r);w=rng.random()*6.283 if rollen else rng.normal()*.35;r,h=math.cos(w)*r+math.sin(w)*h,math.cos(w)*h-math.sin(w)*r;ku,kv=kc%KA,kc//KA;sp=rng.random()<.5
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=c+(r*x+h*y)*s*.5;P.append(p);jn=ein(ein((p-Lc[j])/Lr[j])*.62+ein(p-kr)*.38+v3(0,.14,0));N.append(jn);e=.004;uu=(x*(-1 if sp else 1)*.5*(1-2*e)+.5);U.append(((ku+uu)/KA,(kv+.5-y*.5*(1-2*e))/KH));T.append(tt);X.append(ph);Z.append(np.clip(p[1]/max(hoehe,1e-3),0,1)*schwank)
            I+=[n,n+1,n+2,n,n+2,n+3];n+=4
    P,N=np.array(P),np.array(N);A=sicht(P+N*.10,N,L,rng);A=np.clip(A*1.15+.16,.22,1);return dict(P=P,N=N,UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(n),Z=np.array(Z),A=A,I=np.array(I))
def duennen(P,d,rng):                               # Poisson-Auswahl
    o=rng.permutation(len(P));k=[]
    for i in o:
        if not k or np.linalg.norm(np.array(k)-P[i],axis=1).min()>d:k.append(P[i])
    return np.array(k)
def holzteil(M,h,schwank,L,rng):d=M.daten();P=d['P'];d['A']=np.clip(sicht(P+d['N']*.05,d['N'],L,rng)*1.1,.1,1);d['Z']=np.clip(P[:,1]/h,0,1)**1.5*schwank;d['X']=np.zeros(len(P));d['L']=np.zeros(len(P));return d
def busch(seed,r=1.0,h=1.25,ton=(1,1,1),kacheln=(3,),gr=1.05,dd=.36):
    rng=np.random.default_rng(seed);L=[(v3(0,h*.30,0),np.array([r*.8,h*.62,r*.8]))]
    for i in range(6):a=i*1.05+rng.random()*.6;q=rng.uniform(.38,.55);L.append((v3(math.cos(a)*r*.55,h*rng.uniform(.28,.62),math.sin(a)*r*.55),np.array([q*r,q*h*.85,q*r])))
    C=np.concatenate([c+kugel(rng,60)*np.sqrt(rng.random((60,1)))*b*.82 for c,b in L]);C=C[C[:,1]>.10];aus={}
    for s,(d_,g_) in enumerate(((dd,gr),(dd*1.7,gr*1.45))):M=Netz();aus[f'l{s}']=laub(M,rng,duennen(C,d_,rng),L,v3(0,h*.15,0),g_*r,kacheln,ton,hoehe=h*2.2,schwank=.6)
    return aus,h
def fichte(seed,H=13.,R=2.9,kb=.45,ton=(.62,.68,.78),lay=1,kacheln=(5,6),dicht=1.):   # Fichte: Quirle aus ganzen Aesten (Kacheln 5 und 6), jeder Ast als geknicktes, haengendes Dach
    rng=np.random.default_rng(seed);b=rng.normal(size=2)*.10;ach=lambda y:np.array([b[0]*math.sin(y*.42+seed),0,b[1]*math.sin(y*.36+seed*2)])*min(1,y/2);aus={};e=.004
    for s,(dy,je,rei,sei) in enumerate(((.36,5,3,8),(.70,5,2,5),(1.30,4,2,3))):   # nah, mittel, fern (ferne Fassung auch fuer den fernen Schatten)
        M=Netz();M.rng=np.random.default_rng(seed+s);n=(9,4,2)[s];hh=[H*i/n for i in range(n+1)];M.rohr([ach(y)+v3(0,y-.15,0) for y in hh],[max(.012,(.013*H+.03)*(1-y/H)**.9*(1.45 if y==0 else 1)) for y in hh],lay,(.82,.80,.80),n=sei)
        P,N,U,T,X,Z,A,I=[],[],[],[],[],[],[],[];nn=0;huelle=lambda y:R*(np.clip(1-(y-kb)/(H-kb),0,1)**.80)+.25
        def karte(fuss,az,l,w,p0,p1,falt,kc,f):
            nonlocal nn
            ra=v3(math.cos(az),0,math.sin(az));q=v3(-math.sin(az),0,math.cos(az));ku,kv=kc%KA,kc//KA;sp=1 if rng.random()<.5 else -1;p=np.array(fuss,float);ph=int(rng.integers(256));tt=np.array(ton)*f*np.array([1+rng.normal()*.06,1,1+rng.normal()*.05])
            for j in range(rei):
                t=j/(rei-1)
                if j:g=p0+(p1-p0)*(t-.5/(rei-1));p=p+(ra*math.cos(g)+v3(0,math.sin(g),0))*l/(rei-1)
                for x in (-1,0,1):
                    v=p+q*x*w*.5-v3(0,abs(x)*falt*w*.5,0);P.append(v);a=ach(max(0,v[1]));r=np.array([v[0]-a[0],0,v[2]-a[2]]);rr=np.linalg.norm(r);N.append(ein(r/max(rr,.05)*.80+v3(0,.52,0)+q*x*.18));U.append(((ku+.5+x*sp*.5*(1-2*e))/KA,(kv+1-e-t*(1-2*e))/KH));T.append(tt);X.append(ph);Z.append(np.clip(v[1]/H,0,1)*.8);A.append(np.clip(.16+.84*min(1,rr/huelle(v[1]))**1.25,0,1)*(.70+.30*np.clip(v[1]/H,0,1)))
            for j in range(rei-1):
                for c in (0,1):o=nn+j*3+c;I.extend([o,o+1,o+4,o,o+4,o+3])
            nn+=rei*3
        y=kb;az=rng.random()*6.283
        while y<H*.955:
            t=(y-kb)/(H-kb)
            for i in range(je if t<.8 else max(3,je-1)):
                yy=y+rng.uniform(-.5,.5)*dy;tt=np.clip((yy-kb)/(H-kb),0,1);l=(R*(1-tt)**.80*(.80+.20*min(1,tt/.07))+.30)*rng.uniform(.80,1.16);p0=math.radians(-6+50*tt**1.4+rng.normal()*5);p1=p0-math.radians(34-22*tt+rng.normal()*5);karte(ach(yy)+v3(0,yy,0),az+i*6.283/je+rng.normal()*.16,l,(l+.25)*(1.02,1.30,1.70)[s],p0,p1,(.62,.74,.74)[s],int(rng.choice(kacheln)),1+rng.normal()*.09)
            az+=2.39996;y+=dy*dicht*(1 if s<2 else 1.06-.62*t)
        for i in (0,1):karte(ach(H)+v3(0,H-1.15,0),az+i*1.571,1.25,.62,1.52,1.56,.0,int(kacheln[i%len(kacheln)]),1.05)
        aus[f'l{s}']=dict(P=np.array(P),N=np.array(N),UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(nn),Z=np.array(Z),A=np.clip(A,.12,1),I=np.array(I));d=M.daten();Q=d['P'];rel=np.clip((Q[:,1]-kb)/(H-kb),0,1);d['A']=np.where(Q[:,1]<kb+.3,.75,.42+.3*rel);d['Z']=np.clip(Q[:,1]/H,0,1)**1.5*.5;d['X']=np.zeros(len(Q));d['L']=np.zeros(len(Q));aus[f'h{s}']=d
    return aus,H
def farn(seed,r=.62,ton=(1.,1.,1.),kc=2,karten=(5,2)):   # Halme, kahler Strauch: gekreuzte Bilder, die am Boden stehen
    rng=np.random.default_rng(seed);aus={};e=.004;ku,kv=kc%KA,kc//KA
    for s,k in enumerate(karten):
        P,N,U,T,X,Z,A,I=[],[],[],[],[],[],[],[];n=0
        for i in range(k):
            az=i*3.14159/k+rng.random()*.4;q=v3(math.cos(az),0,math.sin(az));w=v3(-q[2],0,q[0]);g=r*rng.uniform(.85,1.15);nei=rng.normal()*.18;m=w*rng.normal()*.08
            for x,y in ((-1,0),(1,0),(1,1),(-1,1)):P.append(q*x*g+v3(0,(y*1.92-.05)*g,0)+w*nei*y*g+m);N.append(ein(v3(0,1,0)+q*x*.5+w*.3));U.append(((ku+.5+x*.5*(1-2*e))/KA,(kv+1-e-y*(1-2*e))/KH));T.append(np.array(ton)*(1+rng.normal()*.08));X.append(i*47);Z.append(y*.55);A.append(.45+.55*y)
            I+=[n,n+1,n+2,n,n+2,n+3];n+=4
        aus[f'l{s}']=dict(P=np.array(P),N=np.array(N),UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(n),Z=np.array(Z),A=np.array(A),I=np.array(I))
    return aus,.8
def haenge(M,rng,C,L,kr,gr,kacheln,ton,hoehe,y0,streu=.12,doppelt=True):   # Zweigbuendel: Oberkante am Ast; unten in der Krone haengen sie, zur Spitze hin stehen sie schraeg nach aussen und oben. Unten schwingt es staerker
    P,N,U,T,X,Z,I=[],[],[],[],[],[],[];n=0;Lc=np.array([c for c,_ in L]);Lr=np.array([r for _,r in L]);e=.004
    for c,am in C:
        j=int(np.argmin((((c-Lc)/Lr)**2).sum(1)));aus_=(c-am)*v3(1,0,1);aus_=ein(aus_+rng.normal(size=3)*v3(.12,0,.12)+1e-6);t=np.clip((c[1]-y0)/(hoehe-y0),0,1);s=gr*rng.uniform(.68,1.28)*(1-.38*t**2);th=math.radians(8+22*t+112*t**4)+rng.normal()*.22;d=ein(v3(0,-math.cos(th),0)+aus_*math.sin(th));s=min(s,max(.45,(c[1]-1.7)*1.02)) if d[1]<0 else s
        kc=int(rng.choice(kacheln));f=1+rng.normal()*streu;tt=np.array(ton)*f*np.array([1+rng.normal()*.05,1+rng.normal()*.04,1]);ph=int(rng.integers(256));r0=ein(np.cross(d,ein(rng.normal(size=3))))
        for q in range(2 if doppelt else 1):
            r=r0 if q==0 else np.cross(d,r0);ku,kv=kc%KA,kc//KA;sp=rng.random()<.5
            for x,y in ((-1,0),(1,0),(1,1),(-1,1)):
                p=c-d*.06*s+r*x*s*.40+d*(1-y)*s;P.append(p);N.append(ein(ein((p-Lc[j])/Lr[j])*.45+ein((p-am)*v3(1,.35,1)+v3(0,.05,0))*.45+v3(0,.24,0)));uu=(x*(-1 if sp else 1)*.5*(1-2*e)+.5);U.append(((ku+uu)/KA,(kv+1-e-y*(1-2*e))/KH));T.append(tt);X.append(ph);Z.append(np.clip(p[1]/hoehe,0,1)*.62+(1-y)*.30)
            I+=[n,n+1,n+2,n,n+2,n+3];n+=4
    P,N=np.array(P),np.array(N);A=sicht(P+N*.10,N,L,rng,sig=.36);A=np.clip(A*1.15+.22,.30,1);return dict(P=P,N=N,UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(n),Z=np.array(Z),A=A,I=np.array(I))
def birke(seed,H=11.5,br=2.2,kb=2.6,staemme=1,ton=(1.,1.,1.),kacheln=(0,1),stamm=.125):   # Birke: weisser, schlanker Stamm bis zur Spitze, steile duenne Aeste, lockere Krone aus haengenden goldenen Zweigen
    rng=np.random.default_rng(seed);teile=[];Lg=[];sp=[];rinde=lambda R:(1.42,1.38,1.30) if R>.040 else (.80,.72,.66) if R>.026 else (.34,.27,.24);form=lambda t:np.sin(np.pi*np.clip(t,0,1)**.62)**.75*(1-.25*t)
    for q in range(staemme):
        a0=q*3.3+rng.random();r0=v3(math.cos(a0),0,math.sin(a0));weg=r0*(0 if staemme==1 else .17);nei=r0*(rng.uniform(.0,.05) if staemme==1 else rng.uniform(.09,.15));Hq=H*(1-.13*q);b_=br*(1-.14*q);n=int(Hq*.95/.3);wo=lambda y:weg+nei*y+v3(math.sin(y*1.1+seed+q)*.06*min(1,y/3),y,math.cos(y*1.35+seed*2+q)*.06*min(1,y/3));st=[wo(i*.3) for i in range(n+1)]
        A=[]
        while len(A)<1000:
            t=rng.random()**.92;y=kb-.2+(Hq-kb+.3)*t;f=form(t)
            if rng.random()>f*.66+.34:continue
            w=rng.random()*6.283;rr=(rng.random()**.62)*b_*f*(1+.24*math.sin(w*3+t*9+seed)+.18*math.sin(w*2-t*14));A.append(wo(y)+v3(math.cos(w)*rr,0,math.sin(w)*rr))
        P,E=wachse(rng,st,np.array(A),D=.26,di=1.9,dk=.50,trop=(0,.34,0),unruhe=.24);r,k=dicken(P,E,spitze=.008);r=np.minimum(r*.62+.003,.036*H/11.5)
        for i in range(n+1):r[i]=max(.010,stamm*(H/11.5)*(1-.16*q)*(1-i/(n+1.))**.82)
        teile.append((P,E,r,k));Lg+=[(wo(kb+(Hq-kb)*t),np.array([b_*form(t)*.92+.25,(Hq-kb)*.20,b_*form(t)*.92+.25])) for t in (.12,.34,.56,.80)]
        z=[(P[i],wo(P[i][1])) for i in range(len(P)) if (r[i]<.0125 or (i<=n and i>n*.72)) and P[i][1]>kb-.3];sp+=z
    kr=np.mean([c for c,_ in Lg],0);aus={}
    def waehle(d):
        k=[]
        for i in rng.permutation(len(sp)):
            if not k or np.linalg.norm(np.array([a for a,_ in k])-sp[i][0],axis=1).min()>d*(1-(.5 if d<.9 else .66)*np.clip((sp[i][0][1]-kb)/(H-kb),0,1)**2):k.append(sp[i])
        return k
    for s,(dd,gr,mr,sei) in enumerate(((.40,1.02,.0095,9),(.70,1.55,.034,6),(1.0,2.0,.060,4))):
        M=Netz();M.rng=np.random.default_rng(seed+s)
        for P,E,r,k in teile:holz(M,P,E,r,k,mr,0,rinde,sei,1.45)
        aus[f'h{s}']=holzteil(M,H,.55,Lg,rng);aus[f'l{s}']=haenge(M,rng,waehle(dd),Lg,kr,gr,kacheln,ton,H,kb)
    return aus,H
# Verschneite Fichten, Birken mit Raureif, kahle Straeucher mit Reif, verschneite Latschen, Tannengruen mit Beeren (Blumenkaesten), trockene Halme
ARTEN=dict(birke0=lambda:birke(11,ton=(.50,.50,.51)),birke1=lambda:birke(23,9.6,1.9,2.0,staemme=2,ton=(.49,.50,.51)),birke2=lambda:birke(37,13.2,2.5,3.4,ton=(.50,.51,.52)),fichte0=lambda:fichte(7,12.4,3.0,.35,(.49,.50,.51)),fichte1=lambda:fichte(31,16.5,3.3,1.9,(.48,.49,.50)),fichte2=lambda:fichte(43,6.6,1.9,.10,(.50,.51,.52)),
 busch0=lambda:farn(5,1.0,(.48,.49,.50),3,(5,3)),busch1=lambda:busch(9,1.1,1.0,(.50,.50,.51),kacheln=(4,)),bluete=lambda:busch(15,.62,.72,(.50,.50,.50),kacheln=(7,),gr=.95,dd=.26),farn=lambda:farn(8,.46,(.52,.50,.48),2,(4,2)))
MASSE=dict(birke0=(6.6,5.9),birke1=(5.8,4.9),birke2=(7.6,6.8),fichte0=(6.9,6.2),fichte1=(8.8,8.2),fichte2=(3.9,3.3),busch0=(1.6,.8),busch1=(1.6,.7),bluete=(1.1,.4),farn=(.8,.4))   # Umkugel: Halbmesser, Hoehe der Mitte
def bild(teile,w,px,hoch,breit,y0,licht=None,tafel=None,ss=2,rinde=((.16,.12,.085),(.20,.13,.09))):  # senkrechte Ansicht eines Baums (Bildtafel mit Durchsicht): Farbe, Normale, Verschattung, Deckung
    import cv2;from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh;a_,n_=tafel;H,W_=a_.shape[:2]
    P=np.concatenate([t['P'] for t in teile]).astype(np.float32);I=[];o=0
    for t in teile:I.append(np.asarray(t['I']).reshape(-1,3)+o);o+=len(t['P'])
    I=np.concatenate(I).astype(np.int32);N,UV,A,T=(np.concatenate([t[k] for t in teile]) for k in ('N','UV','A','T'));hz=np.concatenate([np.full(len(t['P']),0 if 'holz' not in t else 1) for t in teile]);s=rs.EmbreeScene();TriangleMesh(s,P,I)
    w=ein(np.array(w,float));r_=ein(np.cross((0,1,0),w));h_=np.cross(w,r_);m=px*ss;X,Y=np.meshgrid(((np.arange(m)+.5)/m-.5)*breit,(1-(np.arange(m)+.5)/m)*hoch+y0);O=(X.ravel()[:,None]*r_+Y.ravel()[:,None]*h_+w*60).astype(np.float32);D=np.broadcast_to(-w,O.shape).astype(np.float32).copy()
    C=np.zeros((m*m,3));Na=np.zeros((m*m,3));AO=np.zeros(m*m);K=np.zeros(m*m);offen=np.arange(m*m)
    for _ in range(24):
        if not len(offen):break
        q=s.run(O[offen],D[offen],output=True);tr=q['primID']>=0;offen=offen[tr];f=I[q['primID'][tr]];u,v=q['u'][tr][:,None],q['v'][tr][:,None];mi=lambda B:B[f[:,0]]*(1-u-v)+B[f[:,1]]*u+B[f[:,2]]*v
        uv=mi(UV);ho=hz[f[:,0]]>0;x=np.clip((uv[:,0]*W_).astype(int),0,W_-1);y=np.clip((uv[:,1]*H).astype(int),0,H-1);al=np.where(ho,1.,a_[y,x,3]);ok=al>.45;z=offen[ok];n=mi(N)[ok];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;nn=n_[y,x][ok]*2-1
        ng=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]);ng*=np.sign(ng@w)[:,None];auf=np.clip((ng[:,1]/(np.linalg.norm(ng,axis=1)+1e-9)+.12)/.42,0,1);auf=np.where(ho|(uv[:,1]<.5),1.,auf*auf*(3-2*auf))[:,None];c=np.where(ho[:,None],np.array(rinde[0]),a_[y,x,:3]*auf+(1-auf)*np.array([.040,.062,.056]))*mi(T)*np.where(ho,1.,2.)[:,None];C[z]=c[ok];K[z]=1;n=np.where(ho[ok][:,None],n,n+(r_*nn[:,:1]+h_*nn[:,1:2])*.5);Na[z]=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9);AO[z]=mi(A[:,None])[ok][:,0]*np.where(ho[ok],.6,n_[y,x,2][ok]*.6+.4);b=~ok;O[offen[b]]+=D[offen[b]]*(q['tfar'][tr][b]+.004)[:,None];offen=offen[b]
    k=lambda a:cv2.resize(a.astype(np.float32),(px,px),interpolation=cv2.INTER_AREA);w_=k(K.reshape(m,m));t=np.maximum(w_,1e-4);C=k(C.reshape(m,m,3))/t[...,None];Nb=np.stack([Na@r_,Na@h_,Na@w],1);Nb=k(Nb.reshape(m,m,3))/t[...,None];return C,Nb,k(AO.reshape(m,m))/t,w_
def tafel():
    import cv2;from zweige import lin;a=cv2.imread('roh_tex/zweig_a.png',-1).astype(np.float32)/255;n=cv2.imread('roh_tex/zweig_n.png').astype(np.float32)/255;return np.dstack([lin(a[...,2::-1]),a[...,3]]),n[...,::-1]
def _probe(x):
    n,k=x;a,H=ARTEN[n]();t=[dict(a[f'l{k}'])]+([dict(a[f'h{k}'],holz=1)] if f'h{k}' in a else []);g=max(H*1.08,1.6 if H<2 else 0);w=v3(.35,.12,1);C,N,A,m=bild(t,w,420,g,g,-.1,tafel=TF);R=ein(np.cross((0,1,0),ein(w)));h=np.cross(ein(w),R);s=ein(v3(-.75,.62,.45));sl=np.array([s@R,s@h,s@ein(w)]);d=np.clip((N@sl)*.75+.25,0,1)[...,None]
    L=C*(d*np.array([4.2,3.3,2.1])*(.45+.55*A[...,None])+A[...,None]*np.array([.9,1.15,1.6]));L=L/(1+L*.35);return n,k,(np.clip(L,0,1)**(1/2.2)*m[...,None]+(1-m[...,None])*np.array([.62,.72,.86]))
def _mach(n):
    a,H=ARTEN[n]();return n,a,H
def alle():
    from multiprocessing import Pool
    with Pool(4) as p:return {n:(a,H) for n,a,H in p.imap_unordered(_mach,list(ARTEN),chunksize=1)}
from multiprocessing import Pool
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='probe':
    import cv2;TF=tafel()
    with Pool(4) as p:e={(n,k):b for n,k,b in p.imap_unordered(_probe,[(n,k) for n in ARTEN for k in (0,1,2) if k<2 or n[:4] in ('birk','laer','fich')],chunksize=1)}
    cv2.imwrite('bl2.png',(np.vstack([np.hstack([e[n,k] for n in l]) for l,q in ((list(ARTEN)[:6],3),(list(ARTEN)[6:]+list(ARTEN)[:2],2)) for k in range(q)])[...,::-1]*255).astype(np.uint8))
if __name__=='__main__' and 'bilder' not in sys.argv:
    t0=time.time();B=alle();T=[]
    for n in ARTEN:
        a,H=B[n]
        for k in sorted(a):T.append(dict(name=f'{n}_{k}',info=dict(h=H),**a[k]))
        print(n,{k:len(a[k]['I'])//(3 if a[k]['I'].ndim==1 else 1) for k in sorted(a)},end=' | ')
    print();pk.schreib('welt_roh/baum',T);print(round(time.time()-t0,1),'s')
# --- Standorte: einzelne Baeume stehen in plan.BAEUME, Wald in plan.WALD, dazu Fichten auf den Absaetzen des Salzbergs
def standorte():
    import cv2,gzip,plan as p
    h=np.load('welt_roh/h_bild.npy').astype(np.float32);boden=lambda x,z,g=(h.shape[0]-1)/256:float(cv2.remap(h,np.float32([[(x+128)*g]]),np.float32([[(z+128)*g]]),cv2.INTER_LINEAR)[0,0])
    lies=lambda f:cv2.imread(f'welt_roh/{f}.png').astype(np.float32)/255;m0,m1,m2=lies('misch0'),lies('misch1'),lies('misch2');px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)])
    eis,wald=m0[...,0],m1[...,2];ab=lambda m:cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)/4;kl=lambda n:cv2.resize(np.load(f'welt_roh/{n}.npy').astype(np.float32),(1024,1024))
    platz=np.load('welt_roh/platz.npy').copy();ufer,berg=kl('ufer'),kl('berg');frei=ab(platz)
    # Strassen, Wege und Gleise frei halten (aus dem Plan)
    gx=(np.arange(1024)+.5)/4-128;W_=np.zeros((1024,1024),np.uint8);q8=lambda P:np.round((np.array([(a[0],a[1]) for a in P])+128)*4*8).astype(np.int32)
    for w in p.WEGE:cv2.polylines(W_,[q8(p.kurve(w['p'],8))],False,1,max(1,int((w['b']*2)*4)),cv2.LINE_8,3)
    cv2.polylines(W_,[q8([a for a in p.BAHN if a[1]>p.MUND])],False,1,int(3.*4),cv2.LINE_8,3)
    for a in (p.MARKT,(p.GRADIERWERK[0]-3,p.GRADIERWERK[1]+3,p.GRADIERWERK[2]-3,p.GRADIERWERK[3]+3),(60.5,85,5.5,26.5),p.FELD,(5,29,-56,-49)):cv2.rectangle(W_,(px(a[0]),px(a[2])),(px(a[1]),px(a[3])),1,-1)
    strasse=ab(W_==0);hs=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_AREA);gz_,gx_=np.gradient(hs,.25);steil=cv2.GaussianBlur(np.hypot(gx_,gz_),(0,0),2.)
    dach=cv2.resize(np.frombuffer(gzip.decompress(open('fertig/karte.gz','rb').read()),np.uint8)[2*1024*1024:].reshape(512,512),(1024,1024),interpolation=cv2.INTER_NEAREST);haus=ab(dach<8);info=json.load(open('fertig/stadt.json'))
    rng=np.random.default_rng(5);O=[]
    def setz(a,x,z,s=1.,dreh=None,tief=.06):O.append([a,round(x,2),round(boden(x,z)-tief,3),round(z,2),round(s,3),round(float(rng.random()*6.283 if dreh is None else dreh),3)])
    BAUM=('birk','fich');nah=lambda x,z,d,arten=BAUM:any((o[1]-x)**2+(o[3]-z)**2<d*d and o[0][:4] in arten for o in O)
    def drin(x,z):                                   # im Grundriss eines Hauses: auch in den begehbaren Raeumen waechst nichts
        for q in p.HAEUSER:
            a=math.radians(q['g']);dx,dz=x-q['fx'],z-q['fz'];u,w=dx*math.sin(a)+dz*math.cos(a),-dx*math.cos(a)+dz*math.sin(a)
            if abs(u)<q['b']/2+.15 and -q['t']-.15<w<.15:return True
        return False
    def offen(x,z,r=0.):                             # freie Blicke: Tueren, Weide, Stollen, Eisbahn
        if p.WEIDE[0]-r<x<p.WEIDE[1]+r and p.WEIDE[2]-r<z<p.WEIDE[3]+r:return False
        if any(abs(x-a)<5+r and p.MUND-5<z<p.MUND+10 for a in (8,-46)):return False
        return all(math.hypot(x-(t[0]+t[3]*3.),z-(t[2]+t[4]*3.))>3.4+r for t in info['tueren'].values())
    # Der gepruefte Wald bleibt stehen (assets/baum.json): Eine kleine Aenderung an der Stadt soll nicht jeden Baum verschieben. NEU=1 wuerfelt ihn neu, danach alle Orte ansehen
    wald_=os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','assets','baum.json')
    if os.path.exists(wald_) and not os.environ.get('NEU'):
        w=json.load(open(wald_))
        for nr,x,_,z,s,dreh,*_ in w['orte']:
            a=w['arten'][nr]
            if a=='bluete':continue                                                       # Blumenkaesten folgen unten
            if an(frei,x,z)<.2 or drin(x,z):print(a,(x,z),'weicht, der Platz ist jetzt bebaut');continue
            setz(a,x,z,s,dreh,dict(farn=.03,busc=.10).get(a[:4],.06))
    else:
        for i,(x,z,g,art) in enumerate(p.BAEUME):    # von Hand gesetzt: 0 Fichte, 1 Birke
            d=(an(frei,x,z),an(haus,x,z),an(strasse,x,z),an(ufer,x,z))
            if d[0]<.35 or d[1]<.6 or d[2]<.2 or d[3]<.3:print('Baum',i,(x,z),'steht schlecht: frei %.1f Haus %.1f Weg %.1f Ufer %.1f'%d)
            setz(('fichte2' if g<.6 else 'fichte0' if g<1.05 else 'fichte1') if art==0 else 'birke1' if d[1]<2.4 or i%4==1 else 'birke2' if i%5==2 and d[1]>4 else 'birke0',x,z,g*(1.7 if art==0 and g<.6 else .9 if art==0 else .82))
        for nr,(um,dichte) in enumerate(p.WALD):     # Fichtenwald, am Rand junge Baeume und ein paar bereifte Birken
            U=np.array(um,float);ct=np.float32(U);fl=cv2.contourArea(ct);ziel=int(fl/100*dichte);k=0
            for _ in range(ziel*30):
                x,z=rng.uniform(U[:,0].min(),U[:,0].max()),rng.uniform(U[:,1].min(),U[:,1].max());rand=cv2.pointPolygonTest(ct,(float(x),float(z)),True)
                if rand<-2.5 or abs(x)>127 or abs(z)>127 or an(wald,x,z)<.2 or an(steil,x,z)>.95 or an(ufer,x,z)<1.5 or an(strasse,x,z)<1.6 or (max(abs(x),abs(z))<119 and an(frei,x,z)<1.) or an(haus,x,z)<3 or not offen(x,z,1.5):continue
                jung=rand<4 and rng.random()<.45
                if nah(x,z,1.7 if jung else 2.5+1.7*rng.random()):continue
                if jung:setz('fichte2',x,z,rng.uniform(.40,1.05))
                elif rng.random()<(.16 if rand<5 else .04):setz('birke%d'%rng.integers(3),x,z,rng.uniform(.75,1.05))
                else:setz('fichte%d'%(rng.random()<(.42 if rand<7 else .66)),x,z,rng.uniform(.72,1.12))
                k+=1
                if k>=ziel:break
            print('Wald',nr,k,'von',ziel)
        k=0                                          # Salzberg: Fichten auf den Absaetzen, in Gruppen
        for _ in range(12000):
            x,z=rng.uniform(-126,126),rng.uniform(-127,-50);s=rng.uniform(.34,.95)
            if an(berg,x,z)<1. or an(steil,x,z)>.62 or an(frei,x,z)<.9 or an(strasse,x,z)<1.6 or not offen(x,z,1.) or nah(x,z,2.6+2.6*rng.random()) or math.sin(x*.11+1.3)*math.sin(z*.13)+.4*math.sin(x*.31+z*.23)<-.18:continue
            setz('fichte2' if s<.5 else 'fichte%d'%(rng.random()<.3),x,z,s*(1.7 if s<.5 else 1.));k+=1
            if k>=130:break
        print('Fichten am Salzberg',k)
        def streu(a,n,ab_,x0,x1,z0,z1,ok,s0,s1,tief=.05,arten=None):
            k=0
            for _ in range(n*60):
                x,z=rng.uniform(x0,x1),rng.uniform(z0,z1)
                if an(frei,x,z)<.35 or an(ufer,x,z)<.5 or an(steil,x,z)>.8 or an(strasse,x,z)<.35 or not ok(x,z) or nah(x,z,ab_,arten or (a[:4],)):continue
                setz(a,x,z,rng.uniform(s0,s1),tief=tief);k+=1
                if k>=n:break
            print(a,k,'von',n);return k
        TP=np.array([(o[1],o[3]) for o in O if o[0][:4] in BAUM]);bei=lambda x,z:float(np.sqrt(((TP-(x,z))**2).sum(1).min()))
        for a,mal,s in (('busch0',96,(.55,1.15)),('busch1',84,(.45,1.0))):streu(a,mal,1.9,-122,122,-112,96,lambda x,z:an(strasse,x,z)>.9 and offen(x,z,.3) and (an(haus,x,z)<2.8 or 1.2<bei(x,z)<4.2) and not drin(x,z) and rng.random()<.6,*s,tief=.12,arten=('busc',))
        streu('farn',170,1.,-122,122,-110,96,lambda x,z:offen(x,z,.1) and (an(haus,x,z)<2.2 or an(ufer,x,z)<4 or bei(x,z)<2.6) and not drin(x,z),.7,1.35,.04)
    for i,(x,y,z,g) in enumerate(json.load(open('welt_roh/kaesten.json'))):          # Blumenkaesten: Tannengruen mit roten Beeren
        for d in (-.27,.27):O.append(['bluete',round(x+(d if g==90 else 0),2),round(y+.10,3),round(z+(d if g==0 else 0),2),round(float(rng.uniform(.40,.50)),3),round(float(rng.random()*6.283),3)])
    L=info['lampen'];aus=[]
    for o in O:
        d=sorted(((l[0]-o[1])**2+(l[1]-o[2]-2.)**2+(l[2]-o[3])**2,l) for l in L)[0];aus.append(o+([*d[1][:3],d[1][3] if len(d[1])>3 else 1.] if d[0]<15*15 else [0,0,0,0]))
    # weicher Schatten unter Kronen fuer den Boden; Staemme fuer die Laufkarte
    S=np.ones((1024,1024),np.float32);KR=dict(birk=2.3,fich=2.7,farn=.4)
    for o in O:
        r=KR.get(o[0][:4],.95)*o[4];x,z=o[1],o[3];a,b=np.clip([int((x-r*2+128)*4),int((x+r*2+128)*4)+1],0,1024);c,d=np.clip([int((z-r*2+128)*4),int((z+r*2+128)*4)+1],0,1024);X,Z=np.meshgrid(gx[a:b],gx[c:d]);dd=((X-x)**2+(Z-z)**2)/r**2;S[c:d,a:b]*=1-((.46 if o[0][:4]=='fich' else .16)*np.exp(-dd*.9)+(.35*np.exp(-dd*22) if o[0][:4] in BAUM else 0))
    np.save('welt_roh/baumschatten.npy',np.maximum(S,.30));json.dump([[o[1],o[3],round({'birk':.17,'fich':.24}[o[0][:4]]*o[4]+.04,2)] for o in O if o[0][:4] in BAUM]+[[o[1],o[3],round(.42*o[4],2)] for o in O if o[0][:4]=='busc' and o[4]>.8],open('welt_roh/staemme.json','w'));return aus,(np.minimum(frei,haus)>.6)
def karte(O,frei):
    import cv2;h=cv2.resize(np.load('welt_roh/h.npy'),(1024,1024)).astype(np.float32);sch=np.clip(.72+cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.5,.35,1.1);m0,m1,m2=(cv2.imread(f'welt_roh/misch{i}.png').astype(np.float32)/255 for i in range(3));F=dict(p=(m0[...,2],(150,150,160)),w=(m0[...,1],(90,170,120)),a=(m0[...,0],(95,95,100)),f=(m1[...,2],(60,110,80)),s=(m1[...,1],(120,125,130)),g=(m1[...,0],(140,190,210)),pl=(m2[...,1],(185,190,195)))
    m=(sum(a[...,None]*np.array(f,np.float32) for a,f in F.values())*sch[...,None]).clip(0,255).astype(np.uint8);m[~frei]=(m[~frei]*.45).astype(np.uint8);q=lambda v:int((v+128)*4)
    FA=dict(birke0=(40,215,250),birke1=(30,185,255),birke2=(70,235,240),fichte0=(60,120,30),fichte1=(35,85,20),fichte2=(90,160,60),busch0=(70,150,190),busch1=(60,90,200),bluete=(60,60,230),farn=(60,120,190));RA=dict(birk=2.3,fich=2.4,farn=.5)
    for o in O:cv2.circle(m,(q(o[1]),q(o[3])),max(2,int(RA.get(o[0][:4],1)*o[4]*4)),FA[o[0]],-1 if o[0][:4] in ('farn','busc','blue') else 2)
    cv2.imwrite('baumkarte.png',m)
if __name__=='__main__' and 'bilder' not in sys.argv:
    O,frei=standorte();json.dump(dict(arten=list(ARTEN),masse=[MASSE[a] for a in ARTEN],orte=[[list(ARTEN).index(o[0]),*o[1:]] for o in O]),open('fertig/baum.json','w'),separators=(',',':'));karte(O,frei);from collections import Counter;print(Counter(o[0] for o in O))
# --- Bilder: Rinde und ferne Baeume (flache Tafeln)
def rinde():                                         # rinde0 = weisse Birkenrinde (Schicht 23 aus schichten.py); rinde1 (Nadelbaeume) kommt aus dem gemeinsamen Ordner
    import cv2
    for t in 'an':cv2.imwrite(f'roh_tex/rinde0_{t}.png',cv2.resize(cv2.imread(f'roh_tex/23_{t}.png',-1),(512,512),interpolation=cv2.INTER_AREA))
def _fern(x):
    from zweige import srgb
    i,(n,w)=x;a,H=ARTEN[n]();t=[a['l0'],dict(a['h0'],holz=1)];g=H*1.08;C,N,A,m=bild(t,w,512,g,g,0.,tafel=TF,ss=2,rinde=((.40,.39,.37) if n[:4]=='birk' else (.13,.10,.075),(0,0,0)));return i,srgb(C).clip(0,1),N,A,m,H
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='bilder':
    import cv2;from zweige import ablegen;TF=tafel()
    rinde()
    X=list(enumerate([('fichte0',(0,.05,1)),('fichte1',(0,.05,1)),('fichte0',(1,.05,.2)),('fichte1',(.7,.05,-.7)),('fichte2',(0,.05,1)),('fichte1',(-1,.05,.3)),('fichte0',(-.6,.05,-.8)),('birke0',(0,.05,1))]))
    with Pool(4) as p:B=sorted(p.imap_unordered(_fern,X),key=lambda b:b[0])
    ablegen([b[:5] for b in B],'roh_tex/fern');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,512),interpolation=cv2.INTER_AREA))
    J=[dict(ein='roh_tex/zweig_a.png',aus='ktx/baum/zweig_a.ktx2',art='farbe',q=190),dict(ein='roh_tex/zweig_n2.png',aus='ktx/baum/zweig_n.ktx2',art='daten',q=170),dict(ein='roh_tex/fern_a.png',aus='ktx/baum/fern_a.ktx2',art='farbe',q=200),dict(ein='roh_tex/fern_n.png',aus='ktx/baum/fern_n.ktx2',art='daten',q=150)]
    for i in (0,):J+=[dict(ein=f'roh_tex/rinde{i}_a.png',aus=f'ktx/baum/rinde{i}_a.ktx2',art='farbe',q=140),dict(ein=f'roh_tex/rinde{i}_n.png',aus=f'ktx/baum/rinde{i}_n.ktx2',art='normal',q=140)]
    json.dump(J,open('auftrag_baum.json','w'))
