# Netze als Rohdatei ablegen (fuer packen.mjs) und Verschattung + Laternenlicht je Punkt berechnen
import numpy as np,json,math
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
rng=np.random.default_rng(3)
def szene(netze):
    s=rs.EmbreeScene();P=[];I=[];n=0
    for p,i in netze:P.append(np.asarray(p,np.float32));I.append(np.asarray(i,np.int32).reshape(-1,3)+n);n+=len(p)
    TriangleMesh(s,np.concatenate(P),np.concatenate(I));return s
def richt(n,K):                                   # cos-verteilte Richtungen um n
    m=len(n);u=(np.arange(K)[None]+rng.random((m,K)))/K;v=(np.arange(K)[None]*.618034+rng.random((m,1))+rng.random((m,K))*.15)%1
    r=np.sqrt(u);p=2*np.pi*v;x,y,z=r*np.cos(p),r*np.sin(p),np.sqrt(1-u);t=np.where(np.abs(n[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);a=np.cross(t,n);a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(n,a)
    return x[...,None]*a[:,None]+y[...,None]*b[:,None]+z[...,None]*n[:,None]
def himmelsicht(s,P,N,K=48,weit=11.,rueck=.55,stueck=60000):
    # liefert Sichtbarkeit des Himmels und Anteil brauchbarer Strahlen (Punkte, die in einem Balken stecken, treffen gleich eine Rueckseite)
    aus=np.ones(len(P),np.float32);gut=np.ones(len(P),np.float32)
    for a in range(0,len(P),stueck):
        p,n=P[a:a+stueck],N[a:a+stueck];d=richt(n,K).astype(np.float32).reshape(-1,3);o=np.repeat((p+n*.012).astype(np.float32),K,0);r=s.run(o,d,output=True);t=np.where(r['primID']<0,1e9,r['tfar']).reshape(len(p),K)
        ok=~((np.einsum('ij,ij->i',r['Ng'],d).reshape(len(p),K)>0)&(t<.45));w=np.where(t>400,1.,rueck*np.clip(t/weit,0,1)**.8);k=ok.sum(1);aus[a:a+stueck]=(w*ok).sum(1)/np.maximum(k,1);gut[a:a+stueck]=k/K
    return aus,gut
def fuellen(I,A,gut,grenze=.5,mal=8):              # unbrauchbare Punkte aus den Nachbarn im Netz fuellen
    A=A.copy();ok=gut>=grenze;t=np.asarray(I).reshape(-1,3)
    for _ in range(mal):
        if ok.all():break
        S=np.zeros(len(A));k=np.zeros(len(A))
        for i,j in ((0,1),(1,2),(2,0),(1,0),(2,1),(0,2)):g=ok[t[:,j]];np.add.at(S,t[g,i],A[t[g,j]]);np.add.at(k,t[g,i],1)
        n=~ok&(k>0);A[n]=S[n]/k[n];ok|=n
    return A
EMAX=3.                                           # groesste Beleuchtungsstaerke in den 8-Bit-Werten (wurzelkodiert), auch in src/licht.js
def farblicht(s,P,N,L,A=None):                    # farbiges Licht je Punkt: (Punkte, 6 Gruppen, RGB). Lampe = dict(p, st, f = Farbe, g = Gruppe, reich, richt = Abstrahlrichtung oder None, weich = Anteil Streulicht). Einheit: 1 = 1 m vor einer Lampe der Staerke 1
    E=np.zeros((len(P),6,3),np.float32)
    if not len(P):return E
    lo,hi=P.min(0),P.max(0)
    for l in L:
        p=np.asarray(l['p'],np.float32);R=l['reich'];st=l['st'];d=np.maximum(0,np.maximum(lo-p,p-hi))
        if (d*d).sum()>R*R:continue
        v=p-P;d2=(v*v).sum(1);m=np.where(d2<R*R)[0]
        if not len(m):continue
        d=np.sqrt(d2[m])+1e-4;r=v[m]/d[:,None];c=(r*N[m]).sum(1);ab=np.clip(1-(d/R)**4,0,1);w=np.ones(len(m),np.float32)
        if l['richt'] is not None:w=np.clip(-(r@np.asarray(l['richt'],np.float32))*1.15+.02,0,1)
        e=st*w*np.clip(c,0,1)/(d2[m]+max(l.get('weit',0)**2,min(max(st,.30),2.5)))*ab;k=np.where(e>2e-5)[0]
        if len(k):
            t=s.run((P[m[k]]+N[m[k]]*.02+r[k]*.01).astype(np.float32),r[k].astype(np.float32),query='DISTANCE');t=np.where(t<0,1e9,t);e[k]*=t>d[k]-l['frei']
        we=st*l['weich']*(.35+.65*w)/(d2[m]+4.)*ab*(A[m] if A is not None else 1.);E[m,l['g']]+=(e+we)[:,None]*np.asarray(l['f'],np.float32)
    return E
def bodenbild():                                  # Bodenlicht (bau/stadt.py) x Schatten der Baeume (bau/baeume.py) -> himmel.webp (Sicht zum Himmel) und licht0..5.webp (farbiges Licht je Kapitel)
    import cv2,os
    if not os.path.exists('welt_roh/bodenlicht.npz'):return
    q=np.load('welt_roh/bodenlicht.npz');b='welt_roh/baumschatten.npy';gr=lambda x:cv2.resize(x,(1024,1024),interpolation=cv2.INTER_LINEAR);sA=gr(q['sA'])*(np.load(b) if os.path.exists(b) else 1);os.makedirs('fertig/gelaende',exist_ok=True);art=[cv2.IMWRITE_WEBP_QUALITY,88]
    cv2.imwrite('fertig/gelaende/himmel.webp',(np.clip(sA,0,1)*255).astype(np.uint8),art)
    for g in range(6):cv2.imwrite(f'fertig/gelaende/licht{g}.webp',(np.sqrt(np.clip(gr(q['sL'][g])/EMAX,0,1))*255+.5).astype(np.uint8)[...,::-1],art)
def innen(P,I,grenze=.16,N=None):                 # Messpunkte etwas zur Flaechenmitte ziehen (gegen schwarze Ecken); mit N nie hinter die eigene Flaeche (Beulen in Felswaenden)
    t=I.reshape(-1,3);c=P[t].mean(1);S=np.zeros_like(P);k=np.zeros(len(P))
    for j in range(3):np.add.at(S,t[:,j],c);np.add.at(k,t[:,j],1)
    d=S/np.maximum(k,1)[:,None]-P
    if N is not None:d-=np.minimum(0,(d*N).sum(1,keepdims=True))*N
    l=np.linalg.norm(d,axis=1,keepdims=True);return P+d*np.minimum(.22,grenze/np.maximum(l,1e-6))
def schreib(pfad,teile):                          # teile: Liste aus dict(name,P,N,UV,T,A,E,L,X,I); Stadtteile haben statt E und Z: G = Lichtgruppe, F = freier Wert, LI = farbiges Licht (Punkte, 6, 3)
    kopf=[];roh=[]
    for t in teile:
        n=len(t['P']);z=lambda k,v:np.broadcast_to(np.asarray(t.get(k,v),np.float32),(n,) if np.ndim(t.get(k,v))<2 else np.shape(t[k])).astype(np.float32);li=t.get('LI')
        a=np.concatenate([t['P'],t['N'],t['UV'],t['T'],z('A',1.)[:,None],z('G' if li is not None else 'E',0.)[:,None],z('L',0.)[:,None],z('X',0.)[:,None],z('F' if li is not None else 'Z',0.)[:,None]],1).astype(np.float32);i=np.asarray(t['I'],np.uint32).ravel()
        kopf.append(dict(name=t['name'],nv=n,ni=len(i),**({'licht':1} if li is not None else {}),**t.get('info',{})));roh.append(a.tobytes())
        if li is not None:roh.append((np.sqrt(np.clip(li/EMAX,0,1))*255+.5).astype(np.uint8).reshape(n,18).tobytes()+bytes((-n*18)%4))
        roh.append(i.tobytes())
    json.dump(kopf,open(pfad+'.json','w'));open(pfad+'.roh','wb').write(b''.join(roh))
    print(pfad,'Teile',len(teile),'Punkte',sum(k['nv'] for k in kopf),'Dreiecke',sum(k['ni'] for k in kopf)//3)
def lies(name):                                   # Rohdatei wieder lesen: [(Name, Punkte x 16, Licht (n,6,3) oder None, Dreiecke)]
    r=open(f'welt_roh/{name}.roh','rb').read();o=0;T=[]
    for k in json.load(open(f'welt_roh/{name}.json')):
        n=k['nv'];a=np.frombuffer(r,np.float32,n*16,o).reshape(n,16);o+=n*64;li=None
        if k.get('licht'):li=(np.frombuffer(r,np.uint8,n*18,o).reshape(n,6,3)/255.)**2*EMAX;o+=n*18+(-n*18)%4
        i=np.frombuffer(r,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;T.append((k['name'],a,li,i))
    return T
