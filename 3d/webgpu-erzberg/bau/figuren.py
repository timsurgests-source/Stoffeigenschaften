# Verschattung der Figuren in Ruhehaltung einrechnen und alles in ein Netz packen (danach packen.mjs). Aufruf: figuren.py [ziel=figuren] name …
import numpy as np,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packen as pk
from multiprocessing import Pool
def fig(n):
    k=json.load(open(f'fig_roh/{n}.json'));b=open(f'fig_roh/{n}.bin','rb').read();V=np.frombuffer(b,np.float32,k['nv']*14).reshape(-1,14);I=np.frombuffer(b,np.uint32,k['ni'],k['nv']*56).reshape(-1,3);K=k['knoten'];o=np.zeros((len(K),3))
    for i,q in enumerate(K):
        j=i
        while j>=0:o[i]+=K[j]['t'];j=K[j]['e']
    g=V[:,10].astype(int);P=V[:,:3]+o[g];N=V[:,3:6]/np.maximum(np.linalg.norm(V[:,3:6],axis=1,keepdims=True),1e-6);lo,hi=P.min(0),P.max(0);H=hi[1]-lo[1]
    bo=np.array([[-9,lo[1],-9],[9,lo[1],-9],[9,lo[1],9],[-9,lo[1],9]],np.float32);zu=np.array([not q['n'].startswith('Schwinge') for q in K])[g];s=pk.szene([(P,I[zu[I[:,0]]]),(bo,np.array([[0,2,1],[0,3,2]]))]);A,gut=pk.himmelsicht(s,P.astype(np.float32),N.astype(np.float32),K=72,weit=H*.55,rueck=.75);A=pk.fuellen(I,A,gut,.45,12);A=np.clip(A*1.12,.12,1)
    kh={'haut':1} if k.get('haut') else {}    # durchgehende Haut: Punkte in Ruhelage der ganzen Figur statt je Knochen, zweiter Knochen und sein Anteil in UV
    return n,dict(name=n,P=P if kh else V[:,:3],N=N,UV=V[:,12:14],T=np.clip(V[:,6:9],0,1)*2,A=A,L=V[:,11],X=V[:,9],I=I,info=dict(hoehe=round(float(H),4),fuss=round(float(lo[1]),4))),dict(**kh,knoten=K,clips=k['clips'],hoehe=round(float(H),4),fuss=round(float(lo[1]),4),breit=round(float(max(hi[0]-lo[0],hi[2]-lo[2])),3))
if __name__=='__main__':
    Z=next((a[5:] for a in sys.argv[1:] if a.startswith('ziel=')),'figuren');L=[n+e for n in sys.argv[1:] if '=' not in n for e in ('','_1')]
    with Pool(4) as p:E=p.map(fig,L)
    pk.schreib('welt_roh/'+Z,[e[1] for e in E]);json.dump({e[0]:e[2] for e in E if e[0][-2:]!='_1'},open(f'fertig/{Z}.json','w'),separators=(',',':'));print(os.path.getsize(f'fertig/{Z}.json')//1024,'KB')
