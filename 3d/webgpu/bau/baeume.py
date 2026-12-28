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
        M.rohr([pk_[q] for q in keep],[rr[q] for q in keep],lay,ton,n=n)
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
ARTEN=dict(linde0=lambda:linde(11,10.2,3.5,2.5,(1,1,1)),linde1=lambda:linde(23,8.6,2.9,2.1,(1.12,1.04,.8)),linde2=lambda:linde(37,11.6,3.7,2.9,(.86,.92,.9)),kiefer0=lambda:kiefer(5,8.4,1.),kiefer1=lambda:kiefer(17,10.2,.6),busch0=lambda:busch(3,1.0,1.35,(1,1,1)),busch1=lambda:busch(9,1.1,1.1,(1.15,1.1,.8),kacheln=(0,1)),bluete=lambda:busch(15,.62,.72,(1,1,1),kacheln=(7,),gr=.95,dd=.26))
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
    with Pool(4) as p:e={(n,k):b for n,k,b in p.imap_unordered(_probe,[(n,k) for n in ARTEN for k in (0,1)],chunksize=1)}
    cv2.imwrite('bl2.png',(np.vstack([np.hstack([e[n,k] for n in l]) for l in (list(ARTEN)[:4],list(ARTEN)[4:]) for k in (0,1)])[...,::-1]*255).astype(np.uint8))
if __name__=='__main__':
    t0=time.time();B=alle();T=[]
    for n in ARTEN:
        a,H=B[n]
        for k in sorted(a):T.append(dict(name=f'{n}_{k}',info=dict(h=H),**a[k]))
        print(n,{k:len(a[k]['I'])//(3 if a[k]['I'].ndim==1 else 1) for k in sorted(a)},end=' | ')
    print();pk.schreib('welt_roh/baum',T);print(round(time.time()-t0,1),'s')
# --- Standorte
def standorte():
    import cv2,plan as p
    h=np.load('welt_roh/h.npy');n=h.shape[0]-1;boden=lambda x,z:float(cv2.remap(h.astype(np.float32),np.float32([[(x+128)*n/256]]),np.float32([[(z+128)*n/256]]),cv2.INTER_LINEAR)[0,0]);g=cv2.imread('welt_roh/gras.png');gs=g.shape[0];gras=lambda x,z:g[int(np.clip((z+128)/256*gs,0,gs-1)),int(np.clip((x+128)/256*gs,0,gs-1))]/255.
    rng=np.random.default_rng(4);O=[];frei=np.ones((512,512),np.uint8);q=lambda v:int((v+128)*2)
    def sperr(x0,x1,z0,z1,r=2.):cv2.rectangle(frei,(q(x0-r),q(z0-r)),(q(x1+r),q(z1+r)),0,-1)
    for b in p.HAEUSER:sperr(b['x']-1.,b['x']+b['t'],b['z0'],b['z1'],1.)
    for b in p.HINTEN:r=max(b['b'],b['t'])/2;sperr(b['cx']-r,b['cx']+r,b['cz']-r,b['cz']+r,.8)
    s=p.SIEDEREI;sperr(s['x0'],s['x1'],s['z0'],s['z1']);sperr(p.KIRCHE['front']-7,p.KIRCHE['front']+33,p.KIRCHE['z']-6.5,p.KIRCHE['z']+6.5,1.);s=p.GRADIER;sperr(s['x']-7,s['x']+6,s['z0'],s['z1']);s=p.SALINE;sperr(s['x0']-3,s['x0']+s['nx']*s['bx']+3,s['z0']-3,s['z0']+s['nz']*s['bz']+3);cv2.circle(frei,(q(p.LEUCHTTURM['x']),q(p.LEUCHTTURM['z'])),18,0,-1)
    for w,b in p.WEGE:cv2.polylines(frei,[np.int32([[q(x),q(z)] for x,z in w])],False,0,int(2*(b+1.0)*2))
    def setz(a,x,z,s=1.,dreh=None,tief=.06):O.append([a,round(x,2),round(boden(x,z)-tief,3),round(z,2),round(s,3),round(float(rng.random()*6.283 if dreh is None else dreh),3)])
    def nah(x,z,d,arten):return any((o[1]-x)**2+(o[3]-z)**2<d*d and o[0][:4] in arten for o in O)
    # von Hand: Stadtbaeume
    for a,x,z,s in (('linde2',12.6,36.4,1.0),('linde0',33.4,-27.5,.86),('linde1',34.6,4.2,.88),('linde1',35.2,17.5,.82),('linde0',55.4,-3.2,1.0),('linde2',57.8,8.5,.95),('linde0',59.2,24.6,1.05),('linde1',55.2,36.4,1.0),('linde2',63.0,-13.4,.92),('linde0',74.5,-13.0,1.0),('linde1',86.4,-13.6,.95),('linde0',61.2,-38.8,.95),('linde2',72.8,-39.2,1.0),('linde1',85.0,-38.6,1.05),('linde2',41.6,47.8,.95),('linde0',46.2,56.6,1.0),('linde1',17.2,-52.6,.9),('linde2',27.6,-50.4,1.05),('linde0',38.4,-47.6,.95),('linde1',56.4,-52.4,1.0),('linde0',14.6,48.8,.85)):setz(a,x,z,s)
    # Kiefern auf der Landzunge und in den Duenen (vom Westwind nach Osten geneigt)
    for x,z,s,k in ((-3.5,-83.6,1.0,0),(4.5,-79.5,.85,1),(1.0,-90.5,1.1,0),(-9.5,-99.0,.9,0),(-15.0,-108.5,.8,0),(9.5,-88.0,1.05,1),(14.0,-73.5,.95,0),(-20.5,-84.5,.62,0),(18.5,-83.0,1.1,1),(-3.0,-108.0,1.0,1),(22.,-66.,1.0,0),(-38.,-108.,.6,0),
        (17.5,74.0,.8,0),(23.0,80.5,.95,1),(14.0,86.0,.72,0),(25.5,92.0,1.05,0),(18.5,99.5,.9,1),(27.0,104.5,1.0,0),(12.5,107.0,.7,0),(22.5,113.5,1.0,1),(8.5,96.0,.55,0)):setz(f'kiefer{k}',x,z,s,dreh=rng.normal()*.5)
    # Waldstuecke am Hang: dichter nach Osten und Norden
    f=lambda x,z:math.sin(x*.071+1.3)*math.sin(z*.063+.4)+.6*math.sin(x*.027-z*.041);k=0
    for _ in range(9000):
        x,z=rng.uniform(-10,126),rng.uniform(-126,126);ost=np.clip((x-98)/22,0,1)*(1-np.clip((z-40)/20,0,1)*.6);nord=np.clip((-z-66)/30,0,1)*np.clip((x-16)/12,0,1);w=max(ost,nord)*1.05+f(x,z)*.42-.12
        if x<96 and z>-58:continue
        if rng.random()>w or gras(x,z)[2]<.45 or not frei[q(z)%512,q(x)%512] or boden(x,z)<3 or nah(x,z,3.6+2.0*rng.random(),('lind','kief')):continue
        r=rng.random();setz('kiefer%d'%(r*20%2) if r<(.55 if z<-60 else .30) else 'linde%d'%(r*30%3),x,z,rng.uniform(.72,1.18));k+=1
        if k>=120:break
    # Straeucher: an Mauern, Haeusern, Waldraendern, Duenen
    for x,z,s,a in ((18.6,42.4,.9,'busch0'),(30.6,41.6,1.0,'busch0'),(31.4,30.2,.8,'bluete'),(33.0,-14.6,.9,'busch0'),(30.8,-24.2,.8,'bluete'),(40.6,-25.4,.9,'busch0'),(39.2,5.4,1.1,'busch0'),(39.0,8.6,1.3,'bluete'),(41.4,-8.6,1.2,'bluete'),(38.8,20.8,1.2,'busch0'),(38.4,35.0,1.1,'busch0'),(40.6,38.0,1.4,'bluete'),(55.6,-16.4,1.1,'busch0'),(55.4,-35.8,1.1,'busch0'),(15.6,45.6,1.1,'bluete'),(20.6,48.6,1.0,'busch0'),(39.6,49.4,1.0,'busch0'),(39.4,60.6,1.1,'busch1'),(51.6,-3.4,1.2,'bluete'),(51.2,2.2,1.1,'busch0'),(52.6,-27.,.9,'busch0')):
        if frei[q(z),q(x)] or 1:setz(a,x,z,s,tief=.10)
    k=0
    for _ in range(6000):
        x,z=rng.uniform(-46,124),rng.uniform(-122,122);gr=gras(x,z)
        if not frei[q(z),q(x)] or max(gr[2],gr[1])<.3 or boden(x,z)<2.4:continue
        rand=min((math.hypot(o[1]-x,o[3]-z) for o in O if o[0][:4] in ('lind','kief')),default=99);duene=x<32 and z>60 or z<-70 and x<16
        if rng.random()>(.85 if 1.4<rand<4.5 else .10 if duene else .035) or nah(x,z,2.0,('busc','blue')):continue
        setz('busch%d'%(rng.random()<.35),x,z,rng.uniform(.7,1.45)*(.85 if duene else 1),tief=.12);k+=1
        if k>=170:break
    L=json.load(open('fertig/stadt.json'))['lampen'];aus=[]
    for o in O:
        d=sorted(((l[0]-o[1])**2+(l[1]-o[2]-2.)**2+(l[2]-o[3])**2,l) for l in L)[0];aus.append(o+([*d[1][:3],d[1][3] if len(d[1])>3 else 1.] if d[0]<15*15 else [0,0,0,0]))
    # weicher Schatten unter Kronen fuer den Boden
    S=np.ones((1024,1024),np.float32);gx=(np.arange(1024)+.5)/4-128
    for o in O:
        r=(3.3 if o[0][:4]=='lind' else 2.4 if o[0][:4]=='kief' else .95)*o[4];x,z=o[1],o[3];a,b=np.clip([int((x-r*2+128)*4),int((x+r*2+128)*4)+1],0,1024);c,d=np.clip([int((z-r*2+128)*4),int((z+r*2+128)*4)+1],0,1024);X,Z=np.meshgrid(gx[a:b],gx[c:d]);dd=((X-x)**2+(Z-z)**2)/r**2;S[c:d,a:b]*=1-(.42*np.exp(-dd*.9)+(.35*np.exp(-dd*22) if o[0][:4] in ('lind','kief') else 0))
    np.save('welt_roh/baumschatten.npy',S);return aus,frei
def karte(O,frei):
    import cv2,plan as p;m=np.full((1024,1024,3),235,np.uint8);h=cv2.resize(np.load('welt_roh/h.npy'),(1024,1024));m[h<0]=(230,190,140);m[(h>=0)&(cv2.resize(frei,(1024,1024),interpolation=0)==0)]=(190,190,200);q=lambda v:int((v+128)*4)
    for o in O:cv2.circle(m,(q(o[1]),q(o[3])),int((3.3 if o[0][:4]=='lind' else 2.4 if o[0][:4]=='kief' else 1)*o[4]*4),{'l':(60,170,60),'k':(60,100,30),'b':(120,190,160)}[o[0][0]] if o[0]!='bluete' else (200,90,220),-1 if o[0][0]!='k' else 3)
    cv2.imwrite('bl2.png',m)
if __name__=='__main__':
    O,frei=standorte();json.dump(dict(arten=list(ARTEN),orte=[[list(ARTEN).index(o[0]),*o[1:]] for o in O]),open('fertig/baum.json','w'),separators=(',',':'));karte(O,frei);from collections import Counter;print(Counter(o[0] for o in O))
# --- Bilder: Rinde und ferne Baeume (flache Tafeln)
def rinde():
    import cv2
    for i,(d,n_,f) in enumerate((('tree_small_02/textures/tree_small_02_branch','diff',(1.15,1.05,.95)),('pine_tree_01/textures/pine_tree_01_bark','diff',(2.3,1.75,1.35)))):
        from zweige import lin,srgb
        a=lin(cv2.imread(f'ph/{d}_diff_1k.jpg')[...,::-1]/255.)*np.array(f);r=cv2.imread(f'ph/{d}_arm_1k.jpg')[...,1]/255.;n=cv2.imread(f'ph/{d}_nor_gl_1k.jpg')[...,::-1]/255.
        k=lambda x:cv2.resize(x.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA);a,r,n=k(a),k(r),k(n);cv2.imwrite(f'roh_tex/rinde{i}_a.png',(np.dstack([srgb(a)[...,::-1],r]).clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(f'roh_tex/rinde{i}_n.png',(np.dstack([n[...,0]]*3+[n[...,1]]).clip(0,1)*255+.5).astype(np.uint8))
def _fern(x):
    from zweige import srgb
    i,(n,w)=x;a,H=ARTEN[n]();t=[a['l0'],dict(a['h0'],holz=1)];g=H*1.08;C,N,A,m=bild(t,w,512,g,g,0.,tafel=TF,ss=2,rinde=((.13,.10,.075),(0,0,0)));return i,srgb(C).clip(0,1),N,A,m,H
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='bilder':
    import cv2;from zweige import ablegen;rinde();TF=tafel()
    X=list(enumerate([('linde0',(0,.05,1)),('linde1',(0,.05,1)),('linde2',(0,.05,1)),('linde0',(1,.05,.2)),('kiefer0',(0,.05,1)),('kiefer1',(0,.05,1)),('kiefer0',(.7,.05,-.7)),('kiefer1',(-1,.05,.3))]))
    with Pool(4) as p:B=sorted(p.imap_unordered(_fern,X),key=lambda b:b[0])
    ablegen([b[:5] for b in B],'roh_tex/fern');z=cv2.imread('roh_tex/zweig_n.png');cv2.imwrite('roh_tex/zweig_n2.png',cv2.resize(z,(1024,512),interpolation=cv2.INTER_AREA))
    J=[dict(ein='roh_tex/zweig_a.png',aus='ktx/baum/zweig_a.ktx2',art='farbe',q=190),dict(ein='roh_tex/zweig_n2.png',aus='ktx/baum/zweig_n.ktx2',art='daten',q=170),dict(ein='roh_tex/fern_a.png',aus='ktx/baum/fern512_a.ktx2',art='farbe',q=200),dict(ein='roh_tex/fern_n.png',aus='ktx/baum/fern512_n.ktx2',art='daten',q=150)]
    for i in (0,1):J+=[dict(ein=f'roh_tex/rinde{i}_a.png',aus=f'ktx/baum/rinde{i}_a.ktx2',art='farbe',q=140),dict(ein=f'roh_tex/rinde{i}_n.png',aus=f'ktx/baum/rinde{i}_n.ktx2',art='normal',q=140)]
    json.dump(J,open('auftrag_baum.json','w'))
