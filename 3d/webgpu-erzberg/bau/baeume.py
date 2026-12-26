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
def linde(seed,H=9.6,br=3.3,kb=2.3,ton=(1,1,1),lay=0,kacheln=(0,1,2)):
    rng=np.random.default_rng(seed);m=v3(rng.normal()*.25,kb+(H-kb)*.5,rng.normal()*.25);R=np.array([br,(H-kb)*.5,br*rng.uniform(.88,1.05)]);L=[]
    d=[v for v in kugel(rng,60)];gew=[]
    for v in d:
        if v[1]<-.62:continue
        if all(np.dot(v,g)<.70 for g in gew):gew.append(v)
    for v in gew[:15]:r=rng.uniform(1.05,1.55)*br/3.3;L.append((m+v*(R-r*.72),np.array([r*1.08,r*.86,r*1.08])))
    L.append((m+v3(0,R[1]*.1,0),R*.55));A=np.concatenate([c+kugel(rng,170)*(rng.random((170,1))**(1/2.6))*r for c,r in L[:-1]]+[m+kugel(rng,130)*(rng.random((130,1))**.4)*R*.6])
    n=int((kb+.7)/.3);nei=rng.normal(size=2)*.10;st=[v3(math.sin(i*.45+seed)*.05*i/n+nei[0]*i/n,i*.3,math.cos(i*.52+seed)*.05*i/n+nei[1]*i/n) for i in range(n+1)];P,E=wachse(rng,st,A,D=.28,dk=.42,trop=(0,.12,0));r,k=dicken(P,E,stamm=.21*H/9.6)
    sp=np.array([P[i] for i in range(len(P)) if r[i]<.022 and i>n]);aus={}
    for s,(dd,gr,mr,sei) in enumerate(((.40,1.50,.026,9),(.78,2.35,.075,6))):
        M=Netz();M.rng=np.random.default_rng(seed+s);holz(M,P,E,r,k,mr,lay,(1.05,1.0,.95),sei);aus[f'h{s}']=holzteil(M,H,.55,L,rng);aus[f'l{s}']=laub(M,rng,duennen(sp,dd,rng),L,m,gr,kacheln,ton,hoehe=H,doppelt=True)
    return aus,H
def kiefer(seed,H=8.6,wind=1.0,ton=(1,1,1),lay=1,kacheln=(4,5,6)):
    rng=np.random.default_rng(seed);n=int(H*.86/.3);lee=v3(1,0,rng.normal()*.35);krumm=rng.uniform(.10,.20)*wind;st=[]
    for i in range(n+1):t=i/n;st.append(lee*(krumm*H*t*t+math.sin(t*5+seed)*.10)+v3(math.sin(t*7.3+seed*2)*.07,i*.3,math.cos(t*6.1+seed)*.12))
    st=np.array(st);L=[];kz=int(rng.integers(8,11))
    for q in range(kz):
        t=.50+.50*(q/(kz-1))**.85;b=st[int(t*n)];a=q*2.4+rng.random();aus_=(1.75*(1.12-t)+.55)*rng.uniform(.8,1.15);w=v3(math.cos(a),0,math.sin(a));w=w*(1+.38*wind*w[0]);c=b+w*aus_+v3(0,rng.uniform(.1,.45),0);r=rng.uniform(.95,1.45);L.append((c,np.array([r*1.15,r*.48,r*1.05])))
    L.append((st[-1]+v3(.1,.2,0),np.array([1.35,.62,1.3])));A=np.concatenate([c+kugel(rng,170)*(rng.random((170,1))**(1/2.6))*r*np.array([1,.8,1]) for c,r in L]);P,E=wachse(rng,list(st),A,D=.26,di=2.4,dk=.36,trop=(0,.05,0),unruhe=.30);r,k=dicken(P,E,stamm=.19*H/8.6)
    sp=np.array([P[i] for i in range(len(P)) if r[i]<.022 and i>n]);aus={};kr=np.mean([c for c,_ in L],0)-v3(0,.8,0)
    for s,(dd,gr,mr,sei) in enumerate(((.36,1.30,.024,8),(.66,1.95,.07,6))):
        M=Netz();M.rng=np.random.default_rng(seed+s);holz(M,P,E,r,k,mr,lay,(1.0,.95,.9),sei,1.35);aus[f'h{s}']=holzteil(M,H,.5,L,rng);aus[f'l{s}']=laub(M,rng,duennen(sp,dd,rng),L,kr,gr,kacheln,ton,flach=.42,hoehe=H,schwank=.8)
    return aus,H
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
def farn(seed,r=.62,ton=(1.,1.,1.),kc=2):             # Farnbueschel: drei bis fuenf gekreuzte Bilder
    rng=np.random.default_rng(seed);aus={};e=.004;ku,kv=kc%KA,kc//KA
    for s,k in enumerate((5,2)):
        P,N,U,T,X,Z,A,I=[],[],[],[],[],[],[],[];n=0
        for i in range(k):
            az=i*3.14159/k+rng.random()*.4;q=v3(math.cos(az),0,math.sin(az));w=v3(-q[2],0,q[0]);g=r*rng.uniform(.85,1.15);nei=rng.normal()*.18;m=w*rng.normal()*.08
            for x,y in ((-1,0),(1,0),(1,1),(-1,1)):P.append(q*x*g+v3(0,(y*2*.93-.30)*g,0)+w*nei*y*g+m);N.append(ein(v3(0,1,0)+q*x*.5+w*.3));U.append(((ku+.5+x*.5*(1-2*e))/KA,(kv+1-e-y*(1-2*e))/KH));T.append(np.array(ton)*(1+rng.normal()*.08));X.append(i*47);Z.append(y*.55);A.append(.45+.55*y)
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
# Goldene Birken, goldene Laerchen, dunkle Fichten, Herbststraeucher, Herbstastern, rostbrauner Farn
ARTEN=dict(birke0=lambda:birke(11),birke1=lambda:birke(23,9.6,1.9,2.0,staemme=2,ton=(1.04,.94,.9)),birke2=lambda:birke(37,13.2,2.5,3.4,ton=(.97,1.05,1.)),laerche0=lambda:fichte(19,13.6,2.6,1.1,(.82,.74,.80),kacheln=(4,),dicht=1.35),fichte0=lambda:fichte(7,12.4,3.0,.35,(.60,.66,.72)),fichte1=lambda:fichte(31,16.5,3.3,2.4,(.54,.60,.66)),
 busch0=lambda:busch(3,1.0,1.35,(1,1,1)),busch1=lambda:busch(9,1.1,1.1,(1.35,.72,.60)),bluete=lambda:busch(15,.62,.72,(.92,.86,.95),kacheln=(7,),gr=.95,dd=.26),farn=lambda:farn(5,ton=(1.,1.,1.)))
MASSE=dict(birke0=(6.6,5.9),birke1=(5.8,4.9),birke2=(7.6,6.8),laerche0=(7.5,6.8),fichte0=(6.9,6.2),fichte1=(8.8,8.2),busch0=(1.6,.7),busch1=(1.6,.7),bluete=(1.1,.4),farn=(1.,.4))   # Umkugel: Halbmesser, Hoehe der Mitte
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
        c=np.where(ho[:,None],np.array(rinde[0]),a_[y,x,:3])*mi(T);C[z]=c[ok];K[z]=1;n=np.where(ho[ok][:,None],n,n+(r_*nn[:,:1]+h_*nn[:,1:2])*.5);Na[z]=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9);AO[z]=mi(A[:,None])[ok][:,0]*np.where(ho[ok],.6,n_[y,x,2][ok]*.6+.4);b=~ok;O[offen[b]]+=D[offen[b]]*(q['tfar'][tr][b]+.004)[:,None];offen=offen[b]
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
if __name__=='__main__':
    t0=time.time();B=alle();T=[]
    for n in ARTEN:
        a,H=B[n]
        for k in sorted(a):T.append(dict(name=f'{n}_{k}',info=dict(h=H),**a[k]))
        print(n,{k:len(a[k]['I'])//(3 if a[k]['I'].ndim==1 else 1) for k in sorted(a)},end=' | ')
    print();pk.schreib('welt_roh/baum',T);print(round(time.time()-t0,1),'s')
# --- Standorte: einzelne Birken stehen in plan.BIRKEN (der Boden legt dort Laub aus), Wald in plan.WALD
def standorte():
    import cv2,gzip,plan as p
    h=np.load('welt_roh/h_bild.npy').astype(np.float32);boden=lambda x,z,g=(h.shape[0]-1)/256:float(cv2.remap(h,np.float32([[(x+128)*g]]),np.float32([[(z+128)*g]]),cv2.INTER_LINEAR)[0,0])
    lies=lambda f:cv2.imread(f'welt_roh/{f}.png').astype(np.float32)/255;m0,m1,m2,gr=lies('misch0'),lies('misch1'),lies('misch2'),lies('gras');px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)])
    wiese,halde,wald,fels,erde=m0[...,1],m0[...,0],m1[...,2],m1[...,1],m1[...,0];ab=lambda m:cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)/4
    platz=np.load('welt_roh/platz.npy').copy();ufer=cv2.resize(np.load('welt_roh/ufer.npy').astype(np.float32),(1024,1024));berg=cv2.resize(np.load('welt_roh/berg.npy').astype(np.float32),(1024,1024));frei=ab(platz)
    # Strassen, Wege und Gleise frei halten (aus dem Plan, die Bodenmischung zeigt auch natuerliche Erde)
    gx=(np.arange(1024)+.5)/4-128;GX,GZ=np.meshgrid(gx,gx);W_=np.zeros((1024,1024),np.uint8);q8=lambda P:np.round((np.array([(a[0],a[1]) for a in P])+128)*4*8).astype(np.int32)
    for w in p.WEGE:cv2.polylines(W_,[q8(w['p'] if isinstance(w,dict) and 'p' in w else w['k'])],False,1,max(1,int((w['b']*2)*4)),cv2.LINE_8,3)
    cv2.polylines(W_,[q8(p.BAHN)],False,1,int(3.4*4),cv2.LINE_8,3)
    for a in (p.MARKT,p.TERRASSE,p.HUETTENHOF,p.SCHROTTPLATZ):cv2.rectangle(W_,(px(a[0]),px(a[2])),(px(a[1]),px(a[3])),1,-1)
    strasse=ab(W_==0);hs=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_AREA);gz_,gx_=np.gradient(hs,.25);steil=cv2.GaussianBlur(np.hypot(gx_,gz_),(0,0),2.)
    dach=cv2.resize(np.frombuffer(gzip.decompress(open('fertig/karte.gz','rb').read()),np.uint8)[2*1024*1024:].reshape(512,512),(1024,1024),interpolation=cv2.INTER_NEAREST);haus=ab(dach<8);info=json.load(open('fertig/stadt.json'))
    rng=np.random.default_rng(5);O=[]
    def setz(a,x,z,s=1.,dreh=None,tief=.06):O.append([a,round(x,2),round(boden(x,z)-tief,3),round(z,2),round(s,3),round(float(rng.random()*6.283 if dreh is None else dreh),3)])
    BAUM=('birk','laer','fich');nah=lambda x,z,d,arten=BAUM:any((o[1]-x)**2+(o[3]-z)**2<d*d and o[0][:4] in arten for o in O);birke_=lambda:'birke%d'%rng.choice(3,p=(.42,.30,.28))
    def offen(x,z,r=0.):                             # freie Blicke: Hochgras, Tueren, Weide, Stollen, Kessel, Portal
        if any(math.hypot(x-a,z-b)<c+1.2+r for k in p.HOCHGRAS for a,b,c in p.HOCHGRAS[k]):return False
        if p.WEIDE[0]-r<x<p.WEIDE[1]+r and p.WEIDE[2]-r<z<p.WEIDE[3]+r:return False
        if -62-r<x<-44+r and -80<z<-50 or cv2.pointPolygonTest(np.float32(p.KESSEL),(float(x),float(z)),True)>-1.5-r:return False
        return all(math.hypot(x-(t[0]+t[3]*3.),z-(t[2]+t[4]*3.))>3.4+r for t in info['tueren'].values())
    # Birken an Strassen, Plaetzen und in Gaerten (von Hand)
    for i,(x,z,g) in enumerate(p.BIRKEN):
        d=(an(frei,x,z),an(haus,x,z),an(strasse,x,z),an(ufer,x,z))
        if d[0]<.35 or d[1]<.6 or d[3]<.3:print('Birke',i,(x,z),'steht schlecht: frei %.1f Haus %.1f Weg %.1f Ufer %.1f'%d)
        setz('birke1' if d[1]<2.4 or i%4==1 else 'birke2' if i%5==2 and d[1]>4 else 'birke0',x,z,g*(.72 if d[1]<2.4 else .88))
    # Wald: Fichten, dazwischen goldene Laerchen und Birken; am Rand junge Baeume. Unter dem Berg mehr Laerchen
    for nr,(um,dichte) in enumerate(p.WALD):
        U=np.array(um,float);ct=np.float32(U);fl=cv2.contourArea(ct);ziel=int(fl/100*dichte);k=0
        for _ in range(ziel*30):
            x,z=rng.uniform(U[:,0].min(),U[:,0].max()),rng.uniform(U[:,1].min(),U[:,1].max());rand=cv2.pointPolygonTest(ct,(float(x),float(z)),True)
            if rand<-2.5 or abs(x)>127 or abs(z)>127 or an(wald,x,z)<.22 or an(steil,x,z)>.95 or an(ufer,x,z)<1.5 or an(strasse,x,z)<1.6 or (max(abs(x),abs(z))<119 and an(frei,x,z)<1.) or an(haus,x,z)<3 or not offen(x,z,1.5):continue
            jung=rand<3.5 and rng.random()<.40
            if nah(x,z,1.8 if jung else 2.4+1.6*rng.random()):continue
            r=rng.random();b_=.50 if rand<5 else .16;l_=.34 if nr==4 else .17
            if jung:setz('fichte0' if r<.45 else birke_() if r<.85 else 'laerche0',x,z,rng.uniform(.28,.60))
            elif r<b_:setz(birke_(),x,z,rng.uniform(.78,1.12))
            elif r<b_+l_:setz('laerche0',x,z,rng.uniform(.80,1.15))
            else:setz('fichte%d'%(an(strasse,x,z)<5 or rng.random()<(.42 if rand<7 else .70)),x,z,rng.uniform(.74,1.10))
            k+=1
            if k>=ziel:break
        print('Wald',nr,k,'von',ziel)
    # Pionierbirken und kleine Laerchen auf den Stufen des Bergs und am Hang ueber der Bahn
    k=0
    for _ in range(9000):
        x,z=rng.uniform(-126,126),rng.uniform(-127,-52);r=rng.random();s=rng.uniform(.20,.62)
        if (an(berg,x,z)<.5 and an(wiese,x,z)+an(erde,x,z)*.5<.5) or an(steil,x,z)>.55 or an(ufer,x,z)<1.6 or an(strasse,x,z)<2.2 or an(frei,x,z)<.9 or an(haus,x,z)<3 or not offen(x,z,1.) or nah(x,z,3.4+3*rng.random()) or math.sin(x*.11+1.3)*math.sin(z*.13)+.4*math.sin(x*.31+z*.23)<-.1:continue
        setz(birke_() if r<.66 else 'laerche0' if r<.88 else 'fichte0',x,z,s);k+=1
        if k>=95:break
    print('Pioniere',k)
    # Farn im Wald, Straeucher an Raendern und Haeusern, Herbstastern an Hauswaenden und auf der Halde
    def streu(a,n,ab_,x0,x1,z0,z1,ok,s0,s1,tief=.05,arten=None):
        k=0
        for _ in range(n*60):
            x,z=rng.uniform(x0,x1),rng.uniform(z0,z1)
            if an(frei,x,z)<.35 or an(ufer,x,z)<.5 or an(steil,x,z)>.9 or not ok(x,z) or nah(x,z,ab_,arten or (a[:4],)):continue
            setz(a,x,z,rng.uniform(s0,s1),tief=tief);k+=1
            if k>=n:break
        print(a,k,'von',n);return k
    TP=np.array([(o[1],o[3]) for o in O if o[0][:4] in BAUM]);bei=lambda x,z:float(np.sqrt(((TP-(x,z))**2).sum(1).min()))
    streu('farn',230,.9,-124,124,-124,126,lambda x,z:an(wald,x,z)>.45 and an(strasse,x,z)>.35 and .5<bei(x,z)<3.2,.75,1.35,.03)
    for a,mal,s in (('busch0',84,(.55,1.2)),('busch1',62,(.5,1.1))):streu(a,mal,1.9,-118,118,-112,112,lambda x,z:an(strasse,x,z)>.9 and an(wiese,x,z)>.35 and offen(x,z,.3) and (an(haus,x,z)<2.6 or 1.2<bei(x,z)<3.4) and rng.random()<.6,*s,tief=.10,arten=('busc','blue'))
    streu('bluete',70,1.3,-100,100,-66,84,lambda x,z:an(strasse,x,z)>.35 and .5<an(haus,x,z)<1.9 and an(wiese,x,z)>.30 and offen(x,z,.2),.6,1.05,.08,('blue','busc'))
    for i,(x,y,z,g) in enumerate(json.load(open('welt_roh/kaesten.json'))):          # Pflanzkaesten: Astern, dazwischen kleine rote Straeucher
        for d in (-.27,.27):setz('bluete' if (i+(d>0))%3 else 'busch1',x+(d if g==90 else 0),z+(d if g==0 else 0),.50 if (i+(d>0))%3 else .27,tief=-.33)
    L=info['lampen'];aus=[]
    for o in O:
        d=sorted(((l[0]-o[1])**2+(l[1]-o[2]-2.)**2+(l[2]-o[3])**2,l) for l in L)[0];aus.append(o+([*d[1][:3],d[1][3] if len(d[1])>3 else 1.] if d[0]<15*15 else [0,0,0,0]))
    # weicher Schatten unter Kronen fuer den Boden; Staemme fuer die Laufkarte
    S=np.ones((1024,1024),np.float32);KR=dict(birk=2.5,laer=2.4,fich=2.7,farn=.55)
    for o in O:
        r=KR.get(o[0][:4],.95)*o[4];x,z=o[1],o[3];a,b=np.clip([int((x-r*2+128)*4),int((x+r*2+128)*4)+1],0,1024);c,d=np.clip([int((z-r*2+128)*4),int((z+r*2+128)*4)+1],0,1024);X,Z=np.meshgrid(gx[a:b],gx[c:d]);dd=((X-x)**2+(Z-z)**2)/r**2;S[c:d,a:b]*=1-((.46 if o[0][:4]=='fich' else .28)*np.exp(-dd*.9)+(.35*np.exp(-dd*22) if o[0][:4] in BAUM else 0))
    np.save('welt_roh/baumschatten.npy',np.maximum(S,.30));json.dump([[o[1],o[3],round({'birk':.17,'laer':.20,'fich':.24}[o[0][:4]]*o[4]+.04,2)] for o in O if o[0][:4] in BAUM]+[[o[1],o[3],round(.42*o[4],2)] for o in O if o[0][:4]=='busc' and o[4]>.8],open('welt_roh/staemme.json','w'));return aus,(np.minimum(frei,haus)>.6)
def karte(O,frei):
    import cv2;h=cv2.resize(np.load('welt_roh/h.npy'),(1024,1024)).astype(np.float32);sch=np.clip(.72+cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.5,.35,1.1);m0,m1,m2=(cv2.imread(f'welt_roh/misch{i}.png').astype(np.float32)/255 for i in range(3));F=dict(p=(m0[...,2],(150,150,160)),w=(m0[...,1],(90,170,120)),a=(m0[...,0],(95,95,100)),f=(m1[...,2],(60,110,80)),s=(m1[...,1],(120,125,130)),g=(m1[...,0],(140,190,210)),pl=(m2[...,1],(185,190,195)))
    m=(sum(a[...,None]*np.array(f,np.float32) for a,f in F.values())*sch[...,None]).clip(0,255).astype(np.uint8);m[~frei]=(m[~frei]*.45).astype(np.uint8);q=lambda v:int((v+128)*4)
    FA=dict(birke0=(40,215,250),birke1=(30,185,255),birke2=(70,235,240),laerche0=(20,130,240),fichte0=(60,120,30),fichte1=(35,85,20),busch0=(70,150,190),busch1=(60,90,200),bluete=(220,90,230),farn=(60,120,190));RA=dict(birk=2.3,laer=2.3,fich=2.4,farn=.5)
    for o in O:cv2.circle(m,(q(o[1]),q(o[3])),max(2,int(RA.get(o[0][:4],1)*o[4]*4)),FA[o[0]],-1 if o[0][:4] in ('farn','busc','blue') else 2)
    cv2.imwrite('baumkarte.png',m)
if __name__=='__main__':
    O,frei=standorte();json.dump(dict(arten=list(ARTEN),masse=[MASSE[a] for a in ARTEN],orte=[[list(ARTEN).index(o[0]),*o[1:]] for o in O]),open('fertig/baum.json','w'),separators=(',',':'));karte(O,frei);from collections import Counter;print(Counter(o[0] for o in O))
# --- Bilder: Rinde und ferne Baeume (flache Tafeln)
def rinde():                                         # rinde0 = weisse Birkenrinde (Schicht 23 aus schichten.py); rinde1 (Nadelbaeume) kommt aus dem Salzhafen
    import cv2
    for t in 'an':cv2.imwrite(f'roh_tex/rinde0_{t}.png',cv2.resize(cv2.imread(f'roh_tex/23_{t}.png',-1),(512,512),interpolation=cv2.INTER_AREA))
def _fern(x):
    from zweige import srgb
    i,(n,w)=x;a,H=ARTEN[n]();t=[a['l0'],dict(a['h0'],holz=1)];g=H*1.08;C,N,A,m=bild(t,w,256,g,g,0.,tafel=TF,ss=3,rinde=((.40,.39,.37) if n[:4]=='birk' else (.13,.10,.075),(0,0,0)));return i,srgb(C).clip(0,1),N,A,m,H
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='bilder':
    import cv2;from zweige import ablegen;TF=tafel()
    rinde()
    X=list(enumerate([('birke0',(0,.05,1)),('fichte1',(0,.05,1)),('laerche0',(1,.05,.2)),('birke1',(0,.05,1)),('fichte0',(.7,.05,-.7)),('birke2',(0,.05,1)),('laerche0',(-.6,.05,-.8)),('birke0',(-1,.05,.3))]))
    with Pool(4) as p:B=sorted(p.imap_unordered(_fern,X),key=lambda b:b[0])
    ablegen([b[:5] for b in B],'roh_tex/fern');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,512),interpolation=cv2.INTER_AREA))
    J=[dict(ein='roh_tex/zweig_a.png',aus='ktx/baum/zweig_a.ktx2',art='farbe',q=190),dict(ein='roh_tex/zweig_n2.png',aus='ktx/baum/zweig_n.ktx2',art='daten',q=170),dict(ein='roh_tex/fern_a.png',aus='ktx/baum/fern_a.ktx2',art='farbe',q=170),dict(ein='roh_tex/fern_n.png',aus='ktx/baum/fern_n.ktx2',art='daten',q=150)]
    for i in (0,):J+=[dict(ein=f'roh_tex/rinde{i}_a.png',aus=f'ktx/baum/rinde{i}_a.ktx2',art='farbe',q=140),dict(ein=f'roh_tex/rinde{i}_n.png',aus=f'ktx/baum/rinde{i}_n.ktx2',art='normal',q=140)]
    json.dump(J,open('auftrag_baum.json','w'))
