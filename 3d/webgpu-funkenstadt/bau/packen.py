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
def lampenlicht(s,P,N,L,reich=15.):                # Beleuchtungsstaerke durch Laternen (Schatten gerechnet), Einheit: 1 = 1 m unter der Lampe
    E=np.zeros(len(P),np.float32)
    for l in L:
        l=np.asarray(l[:4],np.float32) if len(l)>3 else np.array([*l,1.],np.float32);v=l[:3]-P;d2=(v*v).sum(1);c=(v*N).sum(1)/np.sqrt(d2+1e-6);m=np.where((d2<reich*reich)&(c>0))[0]
        if not len(m):continue
        d=np.sqrt(d2[m]);r=v[m]/d[:,None];t=s.run((P[m]+N[m]*.02+r*.01).astype(np.float32),r.astype(np.float32),query='DISTANCE');t=np.where(t<0,1e9,t);frei=t>d-.42
        E[m]+=l[3]*frei*c[m]/(d2[m]+min(max(l[3],.35),2.5))*np.clip(1-(d/reich)**4,0,1)
    return E
def bodenbild():                                  # Bodenlicht (bau/stadt.py) x Schatten der Baeume (bau/baeume.py) -> schatten.webp: R Himmel, G Gaslicht, B Strom (Wurzel)
    import cv2,os
    if not os.path.exists('welt_roh/bodenlicht.npz'):return
    q=np.load('welt_roh/bodenlicht.npz');sA,sL=q['sA'],q['sL'];b='welt_roh/baumschatten.npy';sA=sA*(np.load(b) if os.path.exists(b) else 1);w=lambda a:np.sqrt(np.clip(a,0,1));os.makedirs('fertig/gelaende',exist_ok=True)
    cv2.imwrite('fertig/gelaende/schatten.webp',(np.dstack([w(sL[1]),w(sL[0]),np.clip(sA,0,1)])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
def innen(P,I,grenze=.16):                        # Messpunkte etwas zur Flaechenmitte ziehen (gegen schwarze Ecken)
    t=I.reshape(-1,3);c=P[t].mean(1);S=np.zeros_like(P);k=np.zeros(len(P))
    for j in range(3):np.add.at(S,t[:,j],c);np.add.at(k,t[:,j],1)
    d=S/np.maximum(k,1)[:,None]-P;l=np.linalg.norm(d,axis=1,keepdims=True);return P+d*np.minimum(.22,grenze/np.maximum(l,1e-6))
def schreib(pfad,teile):                          # teile: Liste aus dict(name,P,N,UV,T,A,E,L,X,I)
    kopf=[];roh=[]
    for t in teile:
        n=len(t['P']);z=lambda k,v:np.broadcast_to(np.asarray(t.get(k,v),np.float32),(n,) if np.ndim(t.get(k,v))<2 else np.shape(t[k])).astype(np.float32)
        a=np.concatenate([t['P'],t['N'],t['UV'],t['T'],z('A',1.)[:,None],z('E',0.)[:,None],z('L',0.)[:,None],z('X',0.)[:,None],z('Z',0.)[:,None]],1).astype(np.float32);i=np.asarray(t['I'],np.uint32).ravel()
        kopf.append(dict(name=t['name'],nv=n,ni=len(i),**t.get('info',{})));roh+=[a.tobytes(),i.tobytes()]
    json.dump(kopf,open(pfad+'.json','w'));open(pfad+'.roh','wb').write(b''.join(roh))
    print(pfad,'Teile',len(teile),'Punkte',sum(k['nv'] for k in kopf),'Dreiecke',sum(k['ni'] for k in kopf)//3)
