# Lose Bloecke aus der vereinfachten Takelage entfernen (ihre duennen Seile sind beim Vereinfachen verschwunden)
import numpy as np,json,sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
for n,naeh in (('gross_takel',.16),('mittel_takel',.22)):
    k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();V=np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8);I=np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3);P=V[:,:3]
    # Punkte auf den Kanten ergaenzen, damit lange Seile Nachbarn finden
    e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);l=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1);Q=[P];ur=[np.arange(len(P))]
    for t in np.linspace(.05,.95,19):m=l>.25;Q.append(P[e[m,0]]*(1-t)+P[e[m,1]]*t);ur.append(e[m,0])
    Q=np.concatenate(Q);ur=np.concatenate(ur);fest=np.concatenate([np.frombuffer(open(f'scan_roh/{n[:-5]}{t}.bin','rb').read(),np.float32,json.load(open(f'scan_roh/{n[:-5]}{t}.json'))['nv']*8).reshape(-1,8)[:,:3] for t in ('rumpf','segel')])
    r=cKDTree(Q).query_pairs(naeh,output_type='ndarray');a=np.concatenate([e,ur[r]]);_,L=cc(coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(len(P),len(P))),directed=False)
    f=np.bincount(L[I[:,0]]);z=np.argsort(-f);d=cKDTree(fest).query(Q)[0];nah=np.unique(L[ur[d<.35]]);ok=np.isin(L[I[:,0]],nah);print(n,'Gruppen',(f>0).sum(),'groesste',f[z[:6]],'am Rumpf/Segel',len(nah),'bleibt',ok.sum(),'von',len(I))
    J=I[ok];u,inv=np.unique(J,return_inverse=True);k['nv'],k['ni']=len(u),J.size;open(f'scan_roh/{n}.bin','wb').write(V[u].tobytes()+inv.astype(np.uint32).tobytes());json.dump(k,open(f'scan_roh/{n}.json','w'))
