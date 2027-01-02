# Baeume, Straeucher und Blumen: Aeste wachsen zu Zielpunkten in der Krone (Space Colonization), Zweigbilder (zweige.py) sitzen mit dem Fuss am Ast und zeigen nach aussen.
# Aufrufe: baeume.py (Netze + Standorte)   baeume.py probe (Uebersicht bl2.jpg)   baeume.py bilder (ferne Baeume als flache Tafeln)
# Ergebnis: welt_roh/baum (Netze je Art und Stufe) + fertig/baum.json (Standorte)
import numpy as np,json,math,sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
from netz import Netz,ein,v3
import packen as pk
KA,KH=4,4                                         # Kacheln in der Bildtafel (Spalten, Zeilen)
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
def duennen(P,d,rng):                               # Poisson-Auswahl
    o=rng.permutation(len(P));k=[]
    for i in o:
        if not k or np.linalg.norm(np.array(k)-P[i],axis=1).min()>d:k.append(P[i])
    return np.array(k)
def holzteil(M,h,schwank,L,rng):d=M.daten();P=d['P'];d['A']=np.clip(sicht(P+d['N']*.05,d['N'],L,rng)*1.1,.1,1);d['Z']=np.clip(P[:,1]/h,0,1)**1.5*schwank;d['X']=np.zeros(len(P));d['L']=np.zeros(len(P));return d
def karten(M,rng,F,L,kr,gr,kacheln,ton,hoehe,streu=.10,doppelt=True,schwank=1.,hell=(1.15,.16,.22),breit=1.,sig=.55,knick=0.):   # Zweigbilder: F = Liste (Fuss, Richtung). Fuss am Ast, Spitze zeigt nach aussen; zwei Tafeln ueber Kreuz
    P,N,U,T,X,Z,I=[],[],[],[],[],[],[];n=0;Lc=np.array([c for c,_ in L]);Lr=np.array([r for _,r in L]);e=.004
    for c,d in F:
        j=int(np.argmin((((c-Lc)/Lr)**2).sum(1)));s=gr*rng.uniform(.78,1.24);kc=int(rng.choice(kacheln));f=1+rng.normal()*streu;tt=np.clip(np.array(ton)*f*np.array([1+rng.normal()*.05,1,1+rng.normal()*.05]),0,2);ph=int(rng.integers(256));r0=ein(np.cross(d,ein(rng.normal(size=3))))
        for q in range(2 if doppelt else 1):
            r=r0 if q==0 else np.cross(d,r0);ku,kv=kc%KA,kc//KA;sp=rng.random()<.5
            for x,y in ((-1,0),(1,0),(1,1),(-1,1)):
                p=c-d*.07*s+r*x*s*.5*breit+d*y*s-v3(0,knick*y*s,0);P.append(p);N.append(ein(ein((p-Lc[j])/Lr[j])*.58+ein(p-kr)*.42+v3(0,.14,0)));uu=(x*(-1 if sp else 1)*.5*(1-2*e)+.5);U.append(((ku+uu)/KA,(kv+1-e-y*(1-2*e))/KH));T.append(tt);X.append(ph);Z.append(np.clip(p[1]/max(hoehe,1e-3),0,1)*schwank)
            I+=[n,n+1,n+2,n,n+2,n+3];n+=4
    P,N=np.array(P),np.array(N);A=np.clip(sicht(P+N*.10,N,L,rng,sig=sig)*hell[0]+hell[1],hell[2],1);return dict(P=P,N=N,UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(n),Z=np.array(Z),A=A,I=np.array(I))
def krone(seed,st,L,H,kacheln,ton,gr,dd,stamm,rinde,lay=0,hoch=.25,fall=0.,wild=.45,trop=(0,.12,0),unruhe=.22,duenn=.022,dk=.42,fuss=1.5,breit=1.,flach=1.,schwank=1.,sig=.55,hell=(1.15,.16,.22),menge=170):
    # st = Stamm, L = Laubballen (Mitte, Radien); hoch/fall = wie stark die Zweige nach oben/unten zeigen; drei Stufen: nah, mittel, fern
    rng=np.random.default_rng(seed);kr=np.mean([c for c,_ in L],0)-v3(0,.5,0);A=np.concatenate([c+kugel(rng,menge)*(rng.random((menge,1))**(1/2.6))*r for c,r in L]);n=len(st);P,E=wachse(rng,st,A,D=.27,dk=dk,trop=trop,unruhe=unruhe);r,k=dicken(P,E,stamm=stamm);ri=np.array([ein(P[i]-P[E[i]]) if E[i]>=0 else v3(0,1,0) for i in range(len(P))])
    sp=[i for i in range(len(P)) if r[i]<duenn and i>=n];aus={};Lc=np.array([c for c,_ in L]);Lr=np.array([q for _,q in L])
    def richtung(i):
        c=P[i];j=int(np.argmin((((c-Lc)/Lr)**2).sum(1)));o=ein(ein((c-Lc[j])/Lr[j])*.55+ein((c-kr)*v3(1,flach,1))*.45+ri[i]*.55+v3(0,hoch-fall,0)+rng.normal(size=3)*wild);return o
    for s,(q,g,mr,sei) in enumerate(((1.,1.,.024,9),(1.75,1.42,.055,6),(2.7,1.95,.09,4))):
        M=Netz();M.rng=np.random.default_rng(seed+s);holz(M,P,E,r,k,mr,lay,rinde,sei,fuss);aus[f'h{s}']=holzteil(M,H,.5*schwank,L,rng);W=[]
        for i in rng.permutation(sp):
            if not W or np.linalg.norm(P[W]-P[i],axis=1).min()>dd*q:W.append(int(i))
        aus[f'l{s}']=karten(M,rng,[(P[i],richtung(i)) for i in W],L,kr,gr*g,kacheln,ton,H,schwank=schwank,breit=breit,sig=sig,hell=hell)
    return aus,H
def stamm_(seed,H,krumm=.10,lehn=(0,0),wirr=1.):return [v3(lehn[0]*(y/H)**1.3*H+math.sin(y*1.9*wirr+seed)*krumm*min(1,y*1.2),y,lehn[1]*(y/H)**1.3*H+math.cos(y*2.3*wirr+seed*2)*krumm*min(1,y*1.2)) for y in np.arange(0,H+.01,.27)]
def pinie(seed,H=10.4,R=4.1,lehn=(.05,.02)):        # Schirmpinie: hoher Stamm, oben faechern sich die Aeste zu einem flachen Schirm auf
    rng=np.random.default_rng(seed);st=stamm_(seed,H*.60,.07,lehn,.5);o=st[-1]*v3(1,0,1);L=[(o+v3(0,H*.90,0),np.array([R*.40,.72,R*.40]))]
    for ring,(m,q) in enumerate(((5,.42),(9,.78))):
        for i in range(m):a=i*6.283/m+rng.random()*.5+ring;d=R*q*rng.uniform(.90,1.08);L.append((o+v3(math.cos(a)*d,H*(.905-.125*q**2.2)+rng.normal()*.10,math.sin(a)*d),np.array([R*.30,rng.uniform(.52,.70),R*.30])))
    return krone(seed,st,L,H,(0,),(.92,1.0,.86),1.45,.50,.235*H/10.4,lambda r:(1.06,.98,.92) if r>.05 else (.86,.78,.72),1,hoch=.72,wild=.34,trop=(0,.26,0),unruhe=.18,duenn=.020,dk=.46,fuss=1.35,flach=.5,schwank=.8,sig=.62,hell=(1.2,.14,.20),menge=150)
def zypresse(seed,H=11.,R=.92):                     # Zypresse: schlanke Saeule aus aufrechten Trieben
    rng=np.random.default_rng(seed);aus={};form=lambda t:np.clip((t+.045)/.20,0,1)**.55*np.clip((1-t)/.80,0,1)**.62;kr=v3(0,H*.4,0);ach=lambda y:v3(math.sin(y*.55+seed)*.05,0,math.cos(y*.47+seed*2)*.05)*min(1,y/2);L=[(v3(0,H*t,0),np.array([R*form(t)*.92+.1,H*.13,R*form(t)*.92+.1])) for t in (.10,.26,.42,.58,.74,.89)]
    for s,(je,dy,g,sei) in enumerate(((7,.46,1.25,7),(5,.80,1.75,5),(3,1.35,2.45,3))):
        M=Netz();M.rng=rng;M.rohr([ach(y)+v3(0,y-.1,0) for y in (0,.3,.8,H*.4,H*.8)],[.15,.105,.095,.06,.02],1,(.74,.76,.78),n=sei);h=holzteil(M,H,.4,L,rng);P,N,U,T,X,Z,A,I=[],[],[],[],[],[],[],[];n=0;y=.10;az=0.;e=.004
        while y<H*.965:
            t=y/H;m=max(2,round(je*(.45+.55*form(t))))
            for i in range(m):
                a=az+i*6.283/m+rng.normal()*.25;r=v3(math.cos(a),0,math.sin(a));q=v3(-r[2],0,r[0]);rr=R*form(t)*rng.uniform(.30,.62);l=min(g*rng.uniform(.85,1.2),(H-y)*1.06+.25);w=l*.5*rng.uniform(.62,.80)*(1-.35*t);d=ein(v3(0,1,0)+r*(.16*(1-t)+.02)+q*rng.normal()*.06);b=ein(q*rng.uniform(.75,1.)+r*rng.uniform(-.65,.65));f=1+rng.normal()*.10;tt=np.array((1.0,1.0,1.0))*f;ph=int(rng.integers(256));sp=rng.random()<.5
                for x,v in ((-1,0),(1,0),(1,1),(-1,1)):
                    p=ach(y)+v3(0,y,0)+r*rr+b*x*w*(1-.25*v)+d*v*l;P.append(p);zu=(p-ach(y))*v3(1,0,1);N.append(ein(ein(zu+1e-6)*.9+v3(0,.28,0)));U.append(((1+.5+x*(-1 if sp else 1)*.5*(1-2*e))/KA,(0+1-e-v*(1-2*e))/KH));T.append(tt);X.append(ph);Z.append(np.clip(p[1]/H,0,1)**1.6*.75);A.append(np.clip((.30+.70*min(1,np.linalg.norm(zu)/max(R*form(min(.99,p[1]/H)),.12))**1.3)*(.72+.28*t),.2,1))
                I+=[n,n+1,n+2,n,n+2,n+3];n+=4
            y+=dy*rng.uniform(.85,1.1);az+=1.1
        aus[f'l{s}']=dict(P=np.array(P),N=np.array(N),UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(n),Z=np.array(Z),A=np.array(A),I=np.array(I));aus[f'h{s}']=h
    return aus,H
def rundum(rng,m,c,R,h,r,q=.95,ab=-.45):            # Laubballen auf einer Halbkugel
    L=[]
    for v in kugel(rng,80):
        if v[1]<ab or any(np.dot(v,ein(g-c))>.72 for g,_ in L):continue
        L.append((c+v*np.array([R-r*.7,h-r*.6,R-r*.7]),np.array([r*1.06,r*.86,r*1.06])*rng.uniform(.85,1.15)))
        if len(L)>=m:break
    L.append((c,np.array([R*.55,h*.55,R*.55])));return L
def olive(seed,H=5.0,R=2.35):rng=np.random.default_rng(seed);st=stamm_(seed,1.35,.10,(rng.normal()*.10,rng.normal()*.10),1.5);return krone(seed,st,rundum(rng,10,st[-1]+v3(0,(H-1.35)*.52,0),R,(H-1.35)*.52,.92),H,(2,),(1.14,1.14,1.08),1.12,.40,.27*H/5,lambda r:(.98,.96,.90),0,hoch=.10,fall=.18,wild=.55,trop=(0,.10,0),unruhe=.42,duenn=.020,dk=.40,fuss=1.75,sig=.38,hell=(1.15,.24,.30))
def mandel(seed,H=4.6,R=2.2):rng=np.random.default_rng(seed);st=stamm_(seed,1.20,.06,(rng.normal()*.08,rng.normal()*.08),1.2);return krone(seed,st,rundum(rng,10,st[-1]+v3(0,(H-1.2)*.50,0),R,(H-1.2)*.54,.86),H,(4,),(1.03,.98,.99),1.02,.34,.15*H/4.6,lambda r:(.62,.52,.48),0,hoch=.34,wild=.50,trop=(0,.16,0),unruhe=.34,duenn=.018,dk=.38,fuss=1.5,sig=.26,hell=(1.12,.34,.42))
def eiche(seed,H=7.4,R=3.2):rng=np.random.default_rng(seed);st=stamm_(seed,2.0,.08,(rng.normal()*.06,rng.normal()*.06),1.);return krone(seed,st,rundum(rng,14,st[-1]+v3(0,(H-2.)*.48,0),R,(H-2.)*.54,1.25),H,(3,),(1.05,1.05,.96),1.40,.44,.25*H/7.4,lambda r:(.80,.76,.72),0,hoch=.16,wild=.45,unruhe=.28,duenn=.022,fuss=1.6,sig=.62)
def zitrone(seed,H=3.2,R=1.42):rng=np.random.default_rng(seed);st=stamm_(seed,.80,.04,(rng.normal()*.05,rng.normal()*.05),1.);return krone(seed,st,rundum(rng,9,st[-1]+v3(0,(H-.8)*.50,0),R,(H-.8)*.55,.62),H,(5,),(.84,.80,.92),.74,.25,.085*H/3.2,lambda r:(.92,.90,.82),0,hoch=.12,fall=.08,wild=.50,unruhe=.30,duenn=.016,dk=.30,fuss=1.35,sig=.85,hell=(1.15,.20,.26))
def kiefer(seed,H=8.,wind=.8):                      # Bergkiefer, vom Wind gebogen, Krone in Etagen
    rng=np.random.default_rng(seed);n=int(H*.86/.3);lee=v3(1,0,rng.normal()*.35);krumm=rng.uniform(.10,.18)*wind;st=[]
    for i in range(n+1):t=i/n;st.append(lee*(krumm*H*t*t+math.sin(t*5+seed)*.10)+v3(math.sin(t*7.3+seed*2)*.07,i*.3,math.cos(t*6.1+seed)*.12))
    L=[];kz=int(rng.integers(9,12))
    for q in range(kz):t=.42+.58*(q/(kz-1))**.85;b=st[int(t*n)];a=q*2.4+rng.random();w=v3(math.cos(a),0,math.sin(a));w=w*(1+.38*wind*w[0]);r=rng.uniform(.9,1.3);L.append((b+w*(1.75*(1.10-t)+.45)*rng.uniform(.8,1.15)+v3(0,rng.uniform(.1,.45),0),np.array([r*1.15,r*.50,r*1.05])))
    L.append((st[-1]+v3(.1,.2,0),np.array([1.1,.62,1.1])));return krone(seed,st,L,H,(0,),(.74,.88,.84),1.25,.40,.19*H/8.,lambda r:(.92,.86,.82),1,hoch=.50,wild=.38,trop=(0,.07,0),unruhe=.28,duenn=.020,dk=.38,fuss=1.35,flach=.5,schwank=.8,sig=.60)
def strauch(seed,r,h,ton,kacheln,gr=1.0,dd=.36,m=7,hoch=.45,wild=.5,sig=.8):   # runder Busch ohne Stamm: Zweige stehen vom Boden und aus den Ballen nach aussen
    rng=np.random.default_rng(seed);L=[(v3(0,h*.30,0),np.array([r*.72,h*.55,r*.72]))]
    for i in range(m-1):a=i*6.283/(m-1)+rng.random()*.6;q=rng.uniform(.38,.52);L.append((v3(math.cos(a)*r*.52,h*rng.uniform(.26,.52),math.sin(a)*r*.52),np.array([q*r,q*h*.85,q*r])))
    C=np.concatenate([c+kugel(rng,60)*np.sqrt(rng.random((60,1)))*b*.70 for c,b in L]);C=C[C[:,1]>.03];aus={};kr=v3(0,-h*.15,0)
    for s,(d_,g_) in enumerate(((dd,gr),(dd*1.7,gr*1.45))):aus[f'l{s}']=karten(None,rng,[(c-v3(0,.10*h,0),ein(ein(c-kr)+v3(0,hoch,0)+rng.normal(size=3)*wild)) for c in duennen(C,d_*r,rng)],L,kr,g_*r,kacheln,ton,h*2.2,schwank=.6,sig=sig)
    return aus,h
def gesteck(seed,r,kc,n=(9,4),ton=(1,1,1),gross=1.,lang=0.,neig=.30,hoch=1.,tief=.0):   # Blumen: aufrechte Bilder mit dem Fuss im Boden. lang > 0: aufgereiht ueber diese Laenge (Blumenkasten, x-Richtung), sonst rund
    rng=np.random.default_rng(seed);aus={};e=.004;ku,kv=kc%KA,kc//KA
    for s,k in enumerate(n):
        P,N,U,T,X,Z,A,I=[],[],[],[],[],[],[],[];m=0
        for i in range(k):
            if lang:x0=(i+.5)/k*lang-lang/2;c=v3(x0+rng.normal()*.03,0,rng.normal()*.03+.02*(i%2*2-1));az=rng.normal()*.45 if i%3 else 1.2+rng.normal()*.3;nei=v3(0,0,1)*(neig*rng.uniform(.2,1.2))+v3(x0/lang*.25,0,0)
            else:w=i*2.39996;q=r*.55*math.sqrt((i+.3)/k);c=v3(math.cos(w)*q,0,math.sin(w)*q);az=i*3.14159*.618+rng.random()*.5;nei=v3(math.cos(w),0,math.sin(w))*neig*q/max(r*.55,.01)
            h=v3(math.cos(az),0,math.sin(az));g=(r*1.5 if not lang else gross)*rng.uniform(.85,1.15)*(1 if s==0 else 1.35);o=ein(v3(0,1,0)+nei)
            for x,y in ((-1,0),(1,0),(1,1),(-1,1)):p=c+h*x*g*.5+o*y*g*hoch-v3(0,tief,0);P.append(p);N.append(ein(v3(0,.75,0)+h*x*.35+nei*.8+(v3(0,0,.5) if lang else 0)));U.append(((ku+.5+x*(1 if i%2 else -1)*.5*(1-2*e))/KA,(kv+1-e-y*(1-2*e))/KH));T.append(np.array(ton)*(1+rng.normal()*.06));X.append((i*47)%256);Z.append(y*.5);A.append(.42+.58*y)
            I+=[m,m+1,m+2,m,m+2,m+3];m+=4
        aus[f'l{s}']=dict(P=np.array(P),N=np.array(N),UV=np.array(U),T=np.array(T),X=np.array(X),L=np.zeros(m),Z=np.array(Z),A=np.array(A),I=np.array(I))
    return aus,r
def ranke(seed,b,h,tief,kacheln,ton,gr=.95,dd=.40,form=None,ab=.0):   # Kletterpflanze an der Wand (Wand = Ebene z 0, Pflanze davor): Staemme, oben ausladend, Zweige haengen ueber
    rng=np.random.default_rng(seed);M=Netz();M.rng=rng;aus={};F=[];L=[]
    for i in range(3):M.rohr([v3((i-1)*.08+math.sin(t*5+i*2)*.10*t*4*b/2+(i-1)*t*b*.22,h*t*.92,.10+.06*math.sin(t*7+i)) for t in np.linspace(0,1,11)],np.linspace(.050,.014,11)*(1 if i==1 else .7),0,(.80,.72,.64),n=5)
    w=form or (lambda t:.34+.66*max(0,math.sin(min(1,max(0,(t-.10)/.78))*math.pi*.62))**1.2)
    for i in range(7):t=.16+.80*i/6;L.append((v3(0,h*t,tief*.45),np.array([b*.5*w(t)+.12,h*.13,tief*.75])))
    for _ in range(round(h*b*42)):
        t=rng.random()**.72;x=rng.uniform(-1,1)
        if t<ab or rng.random()>.35+.65*t:continue
        q=w(t)*(1-.12*math.sin(t*19+x*7+seed));F.append((v3(x*b*.5*q,h*t,tief*(.10+.62*rng.random()*(1-.55*x*x)*w(t))),ein(v3(x*.75,rng.uniform(-.55,.65)+.25*(t>.9),rng.uniform(.35,1.1))+rng.normal(size=3)*.25)))
    for s,(d_,g_) in enumerate(((dd,gr),(dd*1.7,gr*1.5))):
        W=[]
        for i in rng.permutation(len(F)):
            if not W or np.linalg.norm(np.array([F[j][0] for j in W])-F[i][0],axis=1).min()>d_:W.append(int(i))
        aus[f'l{s}']=karten(None,rng,[F[i] for i in W],L,v3(0,h*.5,-.6),g_,kacheln,ton,h*1.5,schwank=.35,sig=.9,hell=(1.15,.24,.34));aus[f'h{s}']=holzteil(M,h,.05,L,rng)
    return aus,h
def laube(seed,b=3.2,t=2.0):                        # Weinlaub auf einer Laube: liegt flach auf den Latten und haengt an den Seiten ueber
    rng=np.random.default_rng(seed);F=[];L=[(v3(x*b*.3,.12,z*t*.3),np.array([b*.26,.30,t*.30])) for x in (-1,0,1) for z in (-1,0,1)];aus={}
    for _ in range(520):
        x,z=rng.uniform(-.56,.56)*b,rng.uniform(-.58,.58)*t;r_=abs(x)>b*.47 or abs(z)>t*.47;F.append((v3(x,rng.uniform(.02,.16) if not r_ else rng.uniform(-.22,.10),z),ein(v3(x/b*1.5*(1+r_),-.55*r_*rng.random()+.18,z/t*1.5*(1+r_))+rng.normal(size=3)*v3(.6,.18,.6))))
    for s,(d_,g_) in enumerate(((.30,.80),(.55,1.20))):
        W=[]
        for i in rng.permutation(len(F)):
            if not W or np.linalg.norm(np.array([F[j][0] for j in W])-F[i][0],axis=1).min()>d_:W.append(int(i))
        aus[f'l{s}']=karten(None,rng,[F[i] for i in W],L,v3(0,-1.2,0),g_,(13,),(1.05,1.05,1.),3.,schwank=.3,sig=1.1,hell=(1.1,.3,.4))
    return aus,.6
def fichte(seed,H=13.,R=2.9,kb=.45,ton=(.62,.68,.78),lay=1,kacheln=(5,6),dicht=1.):   # Fichte: Quirle aus ganzen Aesten (Kacheln 5 und 6), jeder Ast als geknicktes, haengendes Dach
    rng=np.random.default_rng(seed);b=rng.normal(size=2)*.10;ach=lambda y:np.array([b[0]*math.sin(y*.42+seed),0,b[1]*math.sin(y*.36+seed*2)])*min(1,y/2);aus={};e=.004
    for s,(dy,je,rei,sei) in enumerate(((.36,5,3,8),(.70,5,2,5),(1.30,4,2,3))):   # nah, mittel, fern (ferne Fassung auch fuer den fernen Schatten)
        M=Netz();M.rng=np.random.default_rng(seed+s);n=(9,4,2)[s];hh=[H*i/n for i in range(n+1)];M.rohr([ach(y)+v3(0,y-.15,0) for y in hh],[max(.012,(.013*H+.03)*max(0,1-y/H)**.9*(1.45 if y==0 else 1)) for y in hh],lay,(.82,.80,.80),n=sei)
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
# Art: (Bauplan, Halbmesser und Hoehe der Umkugel, Halbmesser der Krone fuer den Bodenschatten, Staerke, Stamm fuer die Laufkarte)
ART=dict(
 pinie0=(lambda:pinie(5),6.4,6.6,3.9,.30,.26),pinie1=(lambda:pinie(18,8.6,3.3,(-.07,.05)),5.6,5.4,3.1,.30,.22),zypresse0=(lambda:zypresse(3),5.7,5.5,.95,.40,.45),zypresse1=(lambda:zypresse(9,8.6,.78),4.5,4.3,.80,.40,.40),
 olive0=(lambda:olive(7),3.6,2.9,2.2,.24,.34),olive1=(lambda:olive(22,4.2,2.0),3.1,2.5,1.9,.24,.30),mandel0=(lambda:mandel(4),3.5,2.7,2.0,.16,.18),mandel1=(lambda:mandel(31,5.3,2.5),3.9,3.1,2.3,.16,.20),
 eiche0=(lambda:eiche(6),5.1,4.3,3.0,.34,.30),kiefer0=(lambda:kiefer(17),5.0,4.9,2.5,.28,.22),fichte0=(lambda:fichte(7,11.4,2.9,.5,(.97,1.0,1.03),kacheln=(6,7)),6.4,5.7,2.6,.34,.24),fichte1=(lambda:fichte(31,7.4,2.2,.25,(.97,1.0,1.03),kacheln=(6,7)),4.5,3.7,2.0,.34,.20),
 zitrone0=(lambda:zitrone(8),2.3,1.9,1.35,.30,.14),zitrone1=(lambda:zitrone(26,2.8,1.25),2.1,1.7,1.2,.30,.13),
 busch0=(lambda:strauch(3,1.0,1.15,(1.12,1.12,1.02),(3,)),1.7,.7,.95,.28,.42),ginster=(lambda:strauch(9,.95,1.15,(.86,.82,.95),(15,),gr=1.25,dd=.42,hoch=.9,wild=.30),1.8,.8,.85,.22,.38),
 oleander=(lambda:strauch(12,.80,1.35,(1.02,1.02,1.),(14,),gr=1.25,dd=.42,hoch=1.0,wild=.28),1.8,.9,.80,.26,.34),lavendel=(lambda:gesteck(14,.42,12,(8,4),neig=.42),.9,.4,.36,.16,0),blumen=(lambda:gesteck(21,.34,11,(8,4),neig=.30,ton=(.80,.80,.78)),.8,.35,.28,.10,0),
 kasten=(lambda:gesteck(33,.5,10,(6,3),gross=.56,lang=1.,neig=.34,tief=.03),.9,.3,0,0,0),
 bougain0=(lambda:ranke(2,2.3,6.4,.62,(8,8,9),(1.,1.,1.)),4.0,3.4,0,0,0),bougain1=(lambda:ranke(11,1.7,5.4,.55,(8,9),(1.06,.72,.62)),3.4,2.9,0,0,0),wein=(lambda:ranke(17,1.5,4.8,.42,(13,),(1.02,1.05,.98),gr=.85),3.1,2.6,0,0,0),laube=(lambda:laube(5),2.3,.2,0,0,0))
ARTEN={n:a[0] for n,a in ART.items()};MASSE={n:a[1:3] for n,a in ART.items()};BAUM=('pini','zypr','oliv','mand','eich','kief','fich','zitr')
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
    n,k=x;a,H=ARTEN[n]();t=[dict(a[f'l{k}'])]+([dict(a[f'h{k}'],holz=1)] if f'h{k}' in a else []);g=max(H*1.10,MASSE[n][0]*1.7 if n!='laube' else 4.4);w=v3(.35,.16,1);C,N,A,m=bild(t,w,360,g,g,-.1 if n!='laube' else -2.,tafel=TF);R=ein(np.cross((0,1,0),ein(w)));h=np.cross(ein(w),R);s=ein(v3(-.75,.62,.45));sl=np.array([s@R,s@h,s@ein(w)]);d=np.clip((N@sl)*.75+.25,0,1)[...,None]
    L=C*(d*np.array([4.2,3.3,2.1])*(.45+.55*A[...,None])+A[...,None]*np.array([.9,1.15,1.6]));L=L/(1+L*.35);return n,k,(np.clip(L,0,1)**(1/2.2)*m[...,None]+(1-m[...,None])*np.array([.62,.72,.86])),sum(np.asarray(q['I']).size//3 for q in t)
def _mach(n):
    a,H=ARTEN[n]();return n,a,H
def alle():
    from multiprocessing import Pool
    with Pool(4) as p:return {n:(a,H) for n,a,H in p.imap_unordered(_mach,list(ARTEN),chunksize=1)}
from multiprocessing import Pool
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='probe':
    import cv2;TF=tafel();l=[n for n in ARTEN if len(sys.argv)<3 or any(n.startswith(a) for a in sys.argv[2:])];st=(0,) if len(sys.argv)<3 else (0,1,2)
    with Pool(4) as p:e={(n,k):(b,z) for n,k,b,z in p.imap_unordered(_probe,[(n,k) for n in l for k in st if k<2 or n[:4] in BAUM],chunksize=1)}
    B=[]
    for (n,k) in [(n,k) for n in l for k in st if (n,k) in e]:b=(e[n,k][0][...,::-1]*255).astype(np.uint8).copy();cv2.putText(b,f'{n} {k}: {e[n,k][1]}',(6,18),0,.5,(0,0,0),1,cv2.LINE_AA);B.append(b)
    while len(B)%6:B.append(np.zeros_like(B[0]))
    cv2.imwrite('bl2.jpg',np.vstack([np.hstack(B[i:i+6]) for i in range(0,len(B),6)]),[1,88]);sys.exit()
if __name__=='__main__' and len(sys.argv)<2:
    t0=time.time();B=alle();T=[]
    for n in ARTEN:
        a,H=B[n]
        for k in sorted(a):T.append(dict(name=f'{n}_{k}',info=dict(h=H),**a[k]))
        print(n,{k:len(a[k]['I'])//(3 if a[k]['I'].ndim==1 else 1) for k in sorted(a)},end=' | ')
    print();pk.schreib('welt_roh/baum',T);print(round(time.time()-t0,1),'s')
# --- Standorte: Einzelbaeume (plan.BAEUME), Zitronenhain (plan.ZITRONEN), Wald (plan.WALD), Blumen und Toepfe der Stadt (welt_roh/pflanzen.json), dazu Macchia, Ginster und Blumen in der Landschaft
def standorte():
    import cv2,gzip,re,plan as p
    h=np.load('welt_roh/h_bild.npy').astype(np.float32);boden=lambda x,z,g=(h.shape[0]-1)/256:float(cv2.remap(h,np.float32([[(x+128)*g]]),np.float32([[(z+128)*g]]),cv2.INTER_LINEAR)[0,0])
    lies=lambda f:cv2.resize(cv2.imread(f'welt_roh/{f}.png'),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255;m0,m1,m2=lies('misch0'),lies('misch1'),lies('misch2');px=lambda v:int(np.clip((v+128)*4,0,1023));an=lambda A,x,z:float(A[px(z),px(x)])
    wiese,asche,wald,schnee=m0[...,1],m0[...,0],m1[...,2],m2[...,1];ab=lambda m:cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)/4;feld=lambda n:cv2.resize(np.load(f'welt_roh/{n}.npy').astype(np.float32),(1024,1024))
    platz=np.load('welt_roh/platz.npy').copy();ufer,lava=feld('ufer'),feld('lava');frei=ab(platz)
    gx=(np.arange(1024)+.5)/4-128;W_=np.zeros((1024,1024),np.uint8);q8=lambda P:np.round((np.array([(a[0],a[1]) for a in P])+128)*4*8).astype(np.int32)
    for w in p.WEGE:cv2.polylines(W_,[q8(p.kurve(w['p'],6) if not w.get('gerade') else w['p'])],False,1,max(1,int((w['b']*2)*4)),cv2.LINE_8,3)
    a=p.DORFPLATZ;cv2.rectangle(W_,(px(a[0]),px(a[2])),(px(a[1]),px(a[3])),1,-1);cv2.fillPoly(W_,[q8(p.MINE_BODEN)],1,cv2.LINE_8,3);cv2.circle(W_,(px(p.ARENA['x']),px(p.ARENA['z'])),int((p.ARENA['r']+1.2)*4),1,-1)
    weg=ab(W_==0);hs=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_AREA);gz_,gx_=np.gradient(hs,.25);steil=cv2.GaussianBlur(np.hypot(gx_,gz_),(0,0),2.)
    dach=cv2.resize(np.frombuffer(gzip.decompress(open('fertig/karte.gz','rb').read()),np.uint8)[2*1024*1024:].reshape(512,512),(1024,1024),interpolation=cv2.INTER_NEAREST);haus=ab(dach<8);info=json.load(open('fertig/stadt.json'))
    # Leute, Stoffmon, Legenden, Proben, Truhen und Schilder behalten freien Platz
    ort=open(os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','src','orte.js'),encoding='utf-8').read();STEHT=[(float(x),float(z),(3.4 if t[:2]=='sp' else 2.2)) for t,x,z in re.findall(r"\{((?:sp|id|n):'[^']+')[^{}]*?x:(-?[\d.]+),z:(-?[\d.]+)",ort)]
    rng=np.random.default_rng(11);O=[];R_=lambda a:ART[a][3]
    def setz(a,x,z,s=1.,dreh=None,tief=.06,y=None,farbe=0):O.append([a,round(x,2),round((boden(x,z) if y is None else y)-tief,3),round(z,2),round(s,3),round(float(rng.random()*6.283 if dreh is None else dreh),3),farbe])
    def offen(x,z,r=0.):
        if any(math.hypot(x-a,z-b)<c+r for a,b,c in STEHT):return False
        return all(math.hypot(x-(t[0]+t[3]*2.4),z-(t[2]+t[4]*2.4))>3.+r for t in info['tueren'].values())
    def nah(x,z,r,nur=None,mal=.64):return any((o[1]-x)**2+(o[3]-z)**2<((R_(o[0])*o[4]+r)*mal)**2 for o in O if nur is None or o[0][:4] in nur)
    KL={0:('pinie0','pinie0','pinie1'),1:('zypresse0','zypresse1'),2:('olive0','olive1'),3:('mandel0','mandel1'),4:('eiche0',),5:('kiefer0',),6:('fichte0','fichte1')}
    wald_=os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','assets','baum.json');alt=json.load(open(wald_)) if os.path.exists(wald_) else {}
    if alt.get('arten')==list(ARTEN) and not os.environ.get('NEU'):    # Der gepruefte Wald bleibt stehen: Eine kleine Aenderung an der Stadt soll nicht jeden Baum verschieben. NEU=1 wuerfelt ihn neu
        for nr,x,y,z,s,dreh,*r in alt['orte']:
            a=alt['arten'][nr]
            if r[5] if len(r)>5 else 0:continue                     # Toepfe, Kaesten und Ranken folgen unten
            if an(frei,x,z)<.2 and max(abs(x),abs(z))<119:print(a,(x,z),'weicht, der Platz ist jetzt bebaut');continue
            if a=='kiefer0' and an(schnee,x,z)>.55:a='fichte%d'%(int(abs(x)*7)%2);s*=.9                   # im tiefen Schnee stehen nur verschneite Fichten
            setz(a,x,z,s,dreh,y=y,tief=0)
    else:
        for i,(x,z,g,art) in enumerate(p.BAEUME):
            a=KL[art][i%len(KL[art])];d=(an(frei,x,z),an(haus,x,z),an(weg,x,z),an(ufer,x,z))
            if d[0]<.35 or d[1]<.5 or d[3]<.3 or d[2]<.2:print('Baum',i,a,(x,z),'steht schlecht: frei %.1f Haus %.1f Weg %.1f Ufer %.1f'%d)
            setz(a,x,z,g)
        for i,(x,z) in enumerate(p.ZITRONEN):
            if an(frei,x,z)<.3:print('Zitrone',i,(x,z),'steht schlecht %.1f'%an(frei,x,z))
            setz('zitrone%d'%(i%3==1),x,z,rng.uniform(.92,1.10))
        for nr,(um,dichte,mix) in enumerate(p.WALD):
            U=np.array(um,float);ct=np.float32(U);ziel=int(cv2.contourArea(ct)/100*dichte);k=0;A_=list(mix);W0=np.array([mix[a] for a in A_],float);W0/=W0.sum()
            for _ in range(ziel*40):
                if k>=ziel:break
                x,z=rng.uniform(U[:,0].min(),U[:,0].max()),rng.uniform(U[:,1].min(),U[:,1].max());rand=cv2.pointPolygonTest(ct,(float(x),float(z)),True)
                if rand<-1 or abs(x)>127 or abs(z)>127:continue
                art=A_[rng.choice(len(A_),p=W0)];a=KL[art][rng.integers(len(KL[art]))];s=rng.uniform(.74,1.10)*(rng.uniform(.5,.8) if rand<3 and rng.random()<.35 else 1);r=R_(a)*s
                if art==6 and an(schnee,x,z)<.35 or art==5 and an(schnee,x,z)>.55 or art!=6 and art!=5 and an(schnee,x,z)>.25:continue
                if an(steil,x,z)>(1.05 if art in (5,6) else .80) or an(ufer,x,z)<1.6 or an(lava,x,z)<7 or an(weg,x,z)<.8+r*.35 or (max(abs(x),abs(z))<119 and an(frei,x,z)<1.) or an(haus,x,z)<1.2+r*.7 or not offen(x,z,r*.55) or nah(x,z,r):continue
                setz(a,x,z,s);k+=1
            print('Wald',nr,k,'von',ziel,end=' | ')
        print()
        def streu(a,n,ab_,um,ok,s0,s1,tief=.05,nur=None):
            k=0;x0,x1,z0,z1=um
            for _ in range(n*70):
                if k>=n:break
                x,z=rng.uniform(x0,x1),rng.uniform(z0,z1)
                if an(ufer,x,z)<.6 or an(lava,x,z)<4 or an(steil,x,z)>.95 or (max(abs(x),abs(z))<119 and an(frei,x,z)<.45) or an(weg,x,z)<.55 or not ok(x,z) or not offen(x,z,.2) or any((o[1]-x)**2+(o[3]-z)**2<ab_**2 for o in O if nur is None or o[0][:4] in nur):continue
                setz(a,x,z,rng.uniform(s0,s1),tief=tief);k+=1
            print(a,k,'von',n,end=' | ')
        fl=lambda x,z:.5+.5*math.sin(x*.13+1.7*math.sin(z*.07))*math.sin(z*.11+1.3*math.sin(x*.09))     # Flecken: Gebuesch steht in Gruppen
        gruen=lambda x,z:an(schnee,x,z)<.05 and an(asche,x,z)<.35 and an(wiese,x,z)+an(wald,x,z)>.35
        streu('busch0',150,1.5,(-124,124,-70,124),lambda x,z:gruen(x,z) and (an(wald,x,z)>.25 or fl(x,z)>.62) and max(abs(x),abs(z))>24,.45,1.15,.10,('busc','gins','olea'))
        streu('ginster',46,1.7,(40,124,-100,-34),lambda x,z:an(asche,x,z)>.25 and fl(x*1.3,z*1.2)>.35,.55,1.15,.10,('busc','gins'))          # der Aetna-Ginster waechst als Erster auf der Asche
        streu('ginster',34,2.2,(-124,124,24,124),lambda x,z:gruen(x,z) and fl(x+40,z)>.60 and an(haus,x,z)>6,.50,1.0,.10,('busc','gins'))
        streu('oleander',16,3.,(-80,110,60,92),lambda x,z:gruen(x,z) and 1.2<an(weg,x,z)<3.2,.75,1.1,.06,('busc','gins','olea'))
        streu('lavendel',60,.75,(-34,122,-24,70),lambda x,z:gruen(x,z) and .6<an(weg,x,z)<1.8 and fl(x*1.7,z*1.7)>.55,.75,1.2,.03,('lave','blum','busc','gins'))
        for x,z,r in p.HOCHGRAS['blumen']:streu('blumen',46,.85,(x-r-3,x+r+3,z-r-3,z+r+3),lambda a,b:math.hypot(a-x,b-z)<r+2.5,.9,1.55,.03,('blum','busc'))
        streu('blumen',70,1.1,(-60,110,-40,110),lambda x,z:gruen(x,z) and (.7<an(weg,x,z)<2.4 or .5<an(haus,x,z)<1.7),.7,1.15,.03,('blum','lave','busc','gins'));print()
    # Toepfe, Blumenkaesten, Ranken (Ort und Groesse stehen in der Stadt fest)
    n0=len(O)
    for q in json.load(open('welt_roh/pflanzen.json')):
        (x,y,z),(wx,_,wz),b,t,hh,f=q['p'],q['w'],q['b'],q['t'],q['h'],int(q.get('farbe') or 0);dr=math.atan2(wx,wz);ux,uz=wz,-wx;a=q['art'];rnd=dict(dreh=q['saat']*2.399%6.283 if q.get('saat') is not None else None)
        if a=='geranie':setz('kasten',x,z,b,dr,0,y,f)
        elif a=='oleander':setz('oleander',x,z,hh/1.45,tief=.05,y=y,farbe=f,**rnd)
        elif a=='blumen':setz('blumen',x,z,max(b/.62,hh/.50),tief=.03,y=y,**rnd)
        elif a=='lavendel' and b<1:setz('lavendel',x,z,max(b/.80,hh/.66),tief=.03,y=y,**rnd)
        elif a=='lavendel':[setz('lavendel',x+ux*i*.55+wx*j*.55,z+uz*i*.55+wz*j*.55,.86,tief=.03,y=y) for i in (-1.5,-.5,.5,1.5) for j in (-.5,.5)]
        elif a=='zitrone':setz('zitrone%d'%(f%2),x,z,hh/2.9,tief=.04,y=y,**rnd)
        elif a=='bougainvillea':setz('bougain0',x,z,hh/6.5,dr,.02,y,f)
        elif a=='wein':setz('wein',x,z,hh/4.9,dr,.02,y)
        elif a=='laube':setz('laube',x,z,b/3.2,dr,0,y)
        elif a=='tomate':[setz('kasten',x+ux*i+wx*j,z+uz*i+wz*j,1.0,dr+rng.normal()*.1,.02,y) for i in (-.55,.55) for j in (-.36,.0,.36)]
        else:print('unbekannte Pflanze',a)
    topf=set(range(n0,len(O)))
    L=info['lampen'];aus=[]
    for i,o in enumerate(O):
        d=sorted(((l[0]-o[1])**2+(l[1]-o[2]-2.)**2+(l[2]-o[3])**2,l) for l in L)[0];aus.append(o[:6]+([*[round(v,2) for v in d[1][:3]],d[1][3] if len(d[1])>3 else 1.] if d[0]<15*15 else [0,0,0,0])+[o[6],int(i in topf)])
    # weicher Schatten unter Kronen fuer den Boden; Staemme fuer die Laufkarte
    S=np.ones((1024,1024),np.float32)
    for i,o in enumerate(O):
        r,st=ART[o[0]][3]*o[4],ART[o[0]][4]
        if r<=0:continue
        x,z=o[1],o[3];a,b=np.clip([int((x-r*2+128)*4),int((x+r*2+128)*4)+1],0,1024);c,d=np.clip([int((z-r*2+128)*4),int((z+r*2+128)*4)+1],0,1024);X,Z=np.meshgrid(gx[a:b],gx[c:d]);dd=((X-x)**2+(Z-z)**2)/r**2;S[c:d,a:b]*=1-(st*np.exp(-dd*.9)+(.35*np.exp(-((X-x)**2+(Z-z)**2)/.16) if o[0][:4] in BAUM else 0))
    np.save('welt_roh/baumschatten.npy',np.maximum(S,.30));json.dump([[o[1],o[3],round(ART[o[0]][5]*o[4]+.02,2)] for i,o in enumerate(O) if ART[o[0]][5] and i not in topf and (o[0][:4] in BAUM or o[4]>.62)],open('welt_roh/staemme.json','w'));return aus,(np.minimum(frei,haus)>.6)
def karte(O,frei):
    import cv2;h=cv2.resize(np.load('welt_roh/h.npy').astype(np.float32),(1024,1024));sch=np.clip(.72+cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*.5,.35,1.1);m=[cv2.resize(cv2.imread(f'welt_roh/misch{i}.png'),(1024,1024)).astype(np.float32)/255 for i in range(3)]
    F=((m[0][...,2],(150,150,160)),(m[0][...,1],(90,170,120)),(m[0][...,0],(70,70,75)),(m[1][...,2],(60,110,80)),(m[1][...,1],(120,125,130)),(m[1][...,0],(140,190,210)),(m[2][...,1],(240,240,240)));b=(sum(a[...,None]*np.array(f,np.float32) for a,f in F)*sch[...,None]).clip(0,255).astype(np.uint8);b[~frei]=(b[~frei]*.45).astype(np.uint8);b=cv2.resize(b,(1900,1900));q=lambda v:int((v+128)*1900/256)
    FA=dict(pini=(40,140,40),zypr=(20,80,10),oliv=(130,190,160),mand=(220,190,255),eich=(20,100,70),kief=(90,140,20),fich=(255,160,60),zitr=(0,230,255),busc=(50,130,110),gins=(0,255,255),olea=(190,110,255),lave=(255,90,140),blum=(80,80,255))
    for o in O:
        r=ART[o[0]][3]*o[4]
        if r>0:cv2.circle(b,(q(o[1]),q(o[3])),max(3,int(r*7.4)),FA.get(o[0][:4],(255,255,255)),2 if o[0][:4] in BAUM else -1,cv2.LINE_AA)
    cv2.imwrite('baumkarte.jpg',b)
if __name__=='__main__' and len(sys.argv)<2 or len(sys.argv)>1 and sys.argv[1]=='orte':
    O,frei=standorte();json.dump(dict(arten=list(ARTEN),masse=[MASSE[a] for a in ARTEN],orte=[[list(ARTEN).index(o[0]),*o[1:]] for o in O]),open('fertig/baum.json','w'),separators=(',',':'));karte(O,frei);from collections import Counter;print(Counter(o[0] for o in O))
# --- Bilder: ferne Baeume (flache Tafeln, 4 Spalten, 2 Zeilen): 0 1 Pinie, 2 Zypresse, 3 Steineiche, 4 Olive, 5 Bergkiefer, 6 7 verschneite Fichte
def _fern(x):
    from zweige import srgb
    i,(n,w)=x;a,H=ARTEN[n]();t=[a['l0'],dict(a['h0'],holz=1)];g=H*1.08;C,N,A,m=bild(t,w,512,g,g,0.,tafel=TF,ss=2);return i,srgb(C).clip(0,1),N,A,m,H
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='bilder':
    import cv2;from zweige import ablegen;TF=tafel()
    for t in 'an':cv2.imwrite(f'roh_tex/rinde1_{t}.png',cv2.resize(cv2.imread(f'roh_tex/23_{t}.png',-1),(512,512),interpolation=cv2.INTER_AREA))       # Nadelbaeume: Kiefernrinde; rinde0 (Laubbaeume) kommt aus dem Salzhafen
    X=list(enumerate([('pinie0',(0,.05,1)),('pinie1',(.8,.05,.6)),('zypresse0',(0,.05,1)),('eiche0',(0,.05,1)),('olive0',(.6,.05,-.8)),('kiefer0',(0,.05,1)),('fichte0',(0,.05,1)),('fichte1',(.7,.05,-.7))]))
    with Pool(4) as p:B=sorted(p.imap_unordered(_fern,X),key=lambda b:b[0])
    ablegen([b[:5] for b in B],'roh_tex/fern')
