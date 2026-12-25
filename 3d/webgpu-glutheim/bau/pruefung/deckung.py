# Sucht in der fertig gebauten Stadt sichtbare Flaechen, die (fast) genau aufeinanderliegen. Sie flimmern im Spiel, sobald sich die Kamera bewegt.
# Im Arbeitsordner nach "neu.sh ... stadt":   ./bl/bin/python bau/pruefung/deckung.py [Abstand in m, sonst .0025]
import numpy as np,json,sys,os,shapely
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import packen as pk
TOL=float(sys.argv[1]) if len(sys.argv)>1 else .0025;S=json.load(open('bau/schichten.json'))['schichten'];P=[];N=[];U=[];F=[];L=[];X=[];T=[];namen=[];o=0
for f in ('stadt','scan'):
    b=open(f'welt_roh/{f}.roh','rb').read();q=0
    for k in json.load(open(f'welt_roh/{f}.json')):
        V=np.frombuffer(b,np.float32,k['nv']*16,q).reshape(-1,16);q+=k['nv']*64;I=np.frombuffer(b,np.uint32,k['ni'],q).reshape(-1,3);q+=k['ni']*4
        P.append(V[:,:3]);U.append(V[:,6:8]);F.append(V[:,8:11]);L.append(V[:,13]);X.append(V[:,14]);T.append(np.c_[I+o,np.full(len(I),len(namen))]);o+=len(V);namen.append(f[:2]+':'+k['name'])
P,U,F,L,X,T=(np.concatenate(v) for v in (P,U,F,L,X,T));P=P.astype(np.float64);teil=T[:,3].astype(int);T=T[:,:3].astype(np.int64)
a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];n=np.cross(b-a,c-a);l=np.linalg.norm(n,axis=1);g=l>2e-4;T,teil,a,b,c,n,l=(v[g] for v in (T,teil,a,b,c,n,l));n/=l[:,None];d=(n*a).sum(1);fl=l/2;print(len(T),'Dreiecke')
# eigene Koordinaten in jeder Ebene, gleiche Ebenen liegen im selben Feld uebereinander
G=np.array([[.6667,.1667,.1667],[.1667,.6667,.1667],[.1667,.1667,.6667],[.3333,.3333,.3334]]);paare={}
for schub in (0.,.5):
    k=np.c_[np.floor(n/.02+.37+schub),np.floor(d/.05+schub)].astype(np.int64);_,e=np.unique(k,axis=0,return_inverse=True);e=e.ravel();m=np.floor(n/.02+.37+schub)*.02+.0026;m/=np.linalg.norm(m,axis=1,keepdims=True)
    h=np.where(np.abs(m[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);u=np.cross(h,m);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(m,u);zwei=lambda p:np.stack([(p*u).sum(1)+e%2000*600.,(p*v).sum(1)+e//2000*600.],1)
    A,B,C=zwei(a),zwei(b),zwei(c);baum=shapely.STRtree(shapely.polygons(np.stack([A,B,C,A],1)))
    for w in G:
        i,j=baum.query(shapely.points(A*w[0]+B*w[1]+C*w[2]),predicate='within');p=a[i]*w[0]+b[i]*w[1]+c[i]*w[2];ab=(p*n[j]).sum(1)-d[j];ok=(i!=j)&(np.abs(ab)<TOL)&((n[i]*n[j]).sum(1)>.999)
        for x,y,z,s in zip(i[ok],j[ok],p[ok],ab[ok]):paare.setdefault((min(x,y),max(x,y)),(z,s,min(fl[x],fl[y])))
i,j=np.array(list(paare)).T;p=np.array([v[0] for v in paare.values()]);ab=np.array([v[1] for v in paare.values()]);gr=np.array([v[2] for v in paare.values()])
def wert(A,t,p):                                    # Wert an der Stelle p im Dreieck t
    x,y,z=a[t],b[t],c[t];v0,v1,v2=y-x,z-x,p-x;q=lambda s,r:(s*r).sum(1);D=q(v0,v0)*q(v1,v1)-q(v0,v1)**2;v=(q(v1,v1)*q(v2,v0)-q(v0,v1)*q(v2,v1))/D;w=(q(v0,v0)*q(v2,v1)-q(v0,v1)*q(v2,v0))/D;A=A if A.ndim>1 else A[:,None];return A[T[t,0]]*(1-v-w)[:,None]+A[T[t,1]]*v[:,None]+A[T[t,2]]*w[:,None]
anders=(L[T[i,0]]!=L[T[j,0]])|(X[T[i,0]]!=X[T[j,0]])|(np.abs(wert(F,i,p)-wert(F,j,p)).max(1)>.04)|(np.abs(wert(U,i,p)-wert(U,j,p)).max(1)>.01)     # gleiche Oberflaeche an gleicher Stelle: Flimmern unsichtbar
t0=[s[:2]+s[2:].split('_')[0] for s in namen];zeit=lambda s:s[3:6] if s[3:6] in ('vor',) else ('nach' if s[3:7]=='nach' else '');zi=np.array([{'vor':1,'nach':2}.get(zeit(s),0) for s in namen]);wechsel=(zi[teil[i]]+zi[teil[j]]==3)      # vor/nach einem Kapitel: nie gleichzeitig sichtbar
g=anders&~wechsel;i,j,p,ab,gr=(v[g] for v in (i,j,p,ab,gr));h=np.load('welt_roh/h.npy');m=np.linspace(0,h.shape[0]-1,513).round().astype(int);GX,GZ=np.meshgrid(np.linspace(-128,128,513),np.linspace(-128,128,513));q=np.arange(513*512).reshape(512,513)[:,:-1].ravel()
s=pk.szene([(P,T),(np.stack([GX,h[np.ix_(m,m)],GZ],-1).reshape(-1,3),np.concatenate([np.c_[q,q+513,q+1],np.c_[q+1,q+513,q+514]]))]);K=48;r=pk.richt(n[i],K).astype(np.float32).reshape(-1,3);t=s.run(np.repeat((p+n[i]*.012).astype(np.float32),K,0),r,query='DISTANCE').reshape(-1,K);t=np.where(t<0,1e9,t);sicht=(t>25).mean(1)          # Anteil der Strahlen, die ins Freie kommen (Innenseiten der Haeuser: keine)
g=sicht>.03;i,j,p,ab,gr,sicht=(v[g] for v in (i,j,p,ab,gr,sicht));print(len(i),'sichtbare Paare, zusammen',round(float(gr.sum()),2),'m2')
# benachbarte Funde zusammenfassen
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components;from scipy.spatial import cKDTree
if len(p):
    q=cKDTree(p).query_pairs(.7,output_type='ndarray');q=q[(teil[i[q[:,0]]]==teil[i[q[:,1]]])] if len(q) else q.reshape(0,2);_,e=connected_components(coo_matrix((np.ones(len(q)),(q[:,0],q[:,1])),(len(p),len(p))),directed=False);R=[]
    for x in range(e.max()+1):
        m=np.where(e==x)[0];k=m[gr[m].argmax()];o=lambda t:S[int(L[T[t,0]])]['name']+('' if X[T[t,0]]==0 else '*%d'%X[T[t,0]]);R.append((float(gr[m].sum()),len(m),p[m].mean(0),n[i[k]],o(i[k]),o(j[k]),namen[teil[i[k]]],namen[teil[j[k]]],float(np.median(np.abs(ab[m]))),float(sicht[m].mean())))
    R.sort(key=lambda r:-r[0])
    for r in R[:int(os.environ.get('ZEILEN','70'))]:print('%6.3f m2 %3dx  %7.2f %6.2f %7.2f  n %5.2f %5.2f %5.2f  %s | %s  (%s, %s)  Abstand %.1f mm  Sicht %.2f'%(r[0],r[1],*r[2],*r[3],r[4],r[5],r[6],r[7],r[8]*1000,r[9]))
    hoch=lambda r:r[3][1]>.7 and r[2][1]>h[int((r[2][2]+128)/256*(h.shape[0]-1)),int((r[2][0]+128)/256*(h.shape[0]-1))]+2.3;print(len(R),'Stellen, davon',sum(map(hoch,R)),'nur von oben zu sehen')
    from collections import defaultdict;D=defaultdict(list)                                        # gleiche Ursache: gleiche Teile, Oberflaechen, Richtung
    for r in R:D[(r[6],r[7],*sorted(r[4:6]),'oben' if r[3][1]>.7 else 'unten' if r[3][1]<-.7 else 'seite' if abs(r[3][1])<.1 else 'schraeg','(nur von oben)' if hoch(r) else '')].append(r)
    for k,v in sorted(D.items(),key=lambda e:-sum(r[0] for r in e[1]))[:60]:print('%7.2f m2 in %3d Stellen'%(sum(r[0] for r in v),len(v)),*k,'z.B.',*['(%.1f %.1f %.1f)'%tuple(r[2]) for r in v[:3]])
