# Sucht in der gebauten Stadt sichtbare Flaechen, die genau aufeinanderliegen. Sie flimmern im Spiel, sobald sich die Kamera bewegt.
# Im Arbeitsordner nach "neu.sh ... stadt":   ./bl/bin/python bau/pruefung/deckung.py        (Env: ZEILEN = wie viele Ursachen, sonst 60)
# Fuer das Labor:  ./bl/bin/python bau/pruefung/deckung.py labor
# Lief davor bau/pruefung/herkunft.py, steht bei jeder Ursache die Zeile im Bauprogramm.
import numpy as np,json,re,sys,os,time,shapely
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import packen as pk
t0=time.time()
def zeitraum(n):                                     # wann ein Teil zu sehen ist: (0 Kapitel, Truhe -1-n; von; bis)
    m=re.match(r'(vor|nach)_([kt])(\d+)',n)
    if not m:return (0,0,99)
    q=int(m[3]);return ((0,0,q) if m[1]=='vor' else (0,q,99)) if m[2]=='k' else (-1-q,0,1) if m[1]=='vor' else (-1-q,1,2)
S=json.load(open(os.path.join(os.path.dirname(pk.__file__),'schichten.json')))['schichten'];P=[];U=[];F=[];L=[];X=[];T=[];namen=[];H=[];o=0;HK=np.load('welt_roh/herkunft.npz') if os.path.exists('welt_roh/herkunft.npz') else {}
RAUM=sys.argv[1:]==['labor']
for f in ('labor',) if RAUM else ('stadt','scan'):
    for name,V,_,I in pk.lies('../labor_roh/labor' if RAUM else f):
        if name=='schein':continue                   # Lichtscheine werden nur aufaddiert, sie verdecken nichts
        p=V[:,:3].astype(float);mi=p.min(0);s=max((p.max(0)-mi).max(),1e-6)
        P.append(mi+np.round((p-mi)/s*65535)/65535*s);U.append(V[:,6:8]);F.append(V[:,8:11]);L.append(V[:,13]);X.append(V[:,14]);T.append(np.c_[I+o,np.full(len(I),len(namen))]);o+=len(V);namen.append(('scan ' if f=='scan' else '')+name)   # gerundet wie in packen.mjs
        h=HK['t_'+name] if f=='stadt' and 't_'+name in HK else [];H.append(h if len(h)==len(I) else np.full(len(I),-1))
P,U,F,L,X,T,H=(np.concatenate(v) for v in (P,U,F,L,X,T,H));teil=T[:,3].astype(int);T=T[:,:3].astype(np.int64);a,b,c=(P[T[:,i]] for i in range(3));n=np.cross(b-a,c-a);l=np.linalg.norm(n,axis=1);g=l>4e-4
T,teil,H,a,b,c,n,l=(v[g] for v in (T,teil,H,a,b,c,n,l));n/=l[:,None];d=(n*a).sum(1);print(len(T),'Dreiecke');zeit=np.array([zeitraum(x.replace('scan ','')) for x in namen])[teil]
def zugleich(a,b):return ((a[:,0]!=b[:,0])|(np.maximum(a[:,1],b[:,1])<np.minimum(a[:,2],b[:,2])))
def wert(A,t,p):                                    # Wert an der Stelle p im Dreieck t
    x,y,z=a[t],b[t],c[t];v0,v1,v2=y-x,z-x,p-x;q=lambda s,r:(s*r).sum(1);D=q(v0,v0)*q(v1,v1)-q(v0,v1)**2;v=((q(v1,v1)*q(v2,v0)-q(v0,v1)*q(v2,v1))/D)[:,None];w=((q(v0,v0)*q(v2,v1)-q(v0,v1)*q(v2,v0))/D)[:,None];return A[T[t,0]]*(1-v-w)+A[T[t,1]]*v+A[T[t,2]]*w
def suche(sn,sd):                                   # Dreiecke gleicher Ebene in ein gemeinsames Blatt legen und schneiden
    k=np.c_[np.floor(n/.02+.37+sn),np.floor(d/.05+sd)].astype(np.int64);_,e=np.unique(k,axis=0,return_inverse=True);e=e.ravel();m=k[:,:3]*.02-.0074-sn*.02+.01;m/=np.linalg.norm(m,axis=1,keepdims=True)
    h=np.where(np.abs(m[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);u=np.cross(h,m);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(m,u);ox,oy=e%2000*600.,e//2000*600.;zwei=lambda p:np.stack([(p*u).sum(1)+ox,(p*v).sum(1)+oy],1);A,B,C=zwei(a),zwei(b),zwei(c)
    V=shapely.polygons(np.stack([A,B,C,A],1));i,j=shapely.STRtree(V).query(V);g=(i<j)&zugleich(zeit[i],zeit[j]);i,j=i[g],j[g];g=np.abs((a[i]*n[j]).sum(1)-d[j])<.03;i,j=i[g],j[g];g=~(T[i][:,:,None]==T[j][:,None,:]).any((1,2));i,j=i[g],j[g]
    st=np.array_split(np.arange(len(i)),max(1,len(i)//40000))
    with ThreadPoolExecutor(4) as x:Z=np.concatenate(list(x.map(lambda s:shapely.intersection(V[i[s]],V[j[s]]),st)))
    fl=shapely.area(Z);g=fl>3e-4;i,j,Z,fl=i[g],j[g],Z[g],fl[g];q,z=shapely.get_coordinates(Z,return_index=True);q=q-np.c_[ox,oy][i[z]];t=lambda w:(d[w]-q[:,0]*(n[w]*u[w]).sum(1)-q[:,1]*(n[w]*v[w]).sum(1))/(n[w]*m[w]).sum(1);ti=t(i[z]);ab=ti-t(j[z])
    st=np.r_[0,np.where(np.diff(z))[0]+1] if len(z) else [0];lo,ho=(r.reduceat(ab,st) if len(z) else np.zeros(0) for r in (np.minimum,np.maximum));g=(lo<3e-4)&(ho>-3e-4)      # weniger als 0,3 mm Abstand oder gekreuzt
    y=shapely.get_coordinates(shapely.centroid(Z))-np.c_[ox,oy][i];ti=(d[i]-y[:,0]*(n[i]*u[i]).sum(1)-y[:,1]*(n[i]*v[i]).sum(1))/(n[i]*m[i]).sum(1);p=u[i]*y[:,:1]+v[i]*y[:,1:]+m[i]*ti[:,None];return i[g],j[g],p[g],fl[g]
R=[suche(*s) for s in ((0,0),(0,.5),(.5,0),(.5,.5))];i,j,p,fl=(np.concatenate([r[x] for r in R]) for x in range(4));_,g=np.unique(i*len(T)+j,return_index=True);i,j,p,fl=i[g],j[g],p[g],fl[g]
g=(L[T[i,0]]!=L[T[j,0]])|(X[T[i,0]]!=X[T[j,0]])|(np.abs(wert(F,i,p)-wert(F,j,p)).max(1)>.04)|(np.abs(wert(U,i,p)-wert(U,j,p)).max(1)>.01);i,j,p,fl=i[g],j[g],p[g],fl[g]                       # gleiches Muster an gleicher Stelle: Flimmern unsichtbar
h=np.zeros((3,3))-50 if RAUM else np.load('welt_roh/h.npy');m=np.linspace(0,h.shape[0]-1,513).round().astype(int);GX,GZ=np.meshgrid(np.linspace(-128,128,513),np.linspace(-128,128,513));q=np.arange(513*512).reshape(512,513)[:,:-1].ravel()
s=pk.szene([(P,T),(np.stack([GX,h[np.ix_(m,m)],GZ],-1).reshape(-1,3),np.concatenate([np.c_[q,q+513,q+1],np.c_[q+1,q+513,q+514]]))]);K=48;r=pk.richt(n[i],K).astype(np.float32).reshape(-1,3);t=s.run(np.repeat((p+n[i]*.012).astype(np.float32),K,0),r,query='DISTANCE').reshape(-1,K)
g=(np.where(t<0,1e9,t)>(.5 if RAUM else 25)).mean(1)>.03;i,j,p,fl=i[g],j[g],p[g],fl[g]                        # von aussen zu sehen: ein Teil der Strahlen kommt ins Freie
D=defaultdict(lambda:[0.,[]]);was=lambda t:S[int(L[T[t,0]])]['name']+('' if X[T[t,0]]==0 else '*%d'%X[T[t,0]])+' | '+(str(HK['orte'][H[t]]) if H[t]>=0 else namen[teil[t]])
if len(HK):HK=dict(orte=HK['orte'])
for q in range(len(i)):y=n[i[q]][1];e=D[tuple(sorted((was(i[q]),was(j[q]))))+('oben' if y>.7 else 'unten' if y<-.7 else 'seite',)];e[0]+=fl[q];e[1].append(p[q])
print('%d sichtbare Stellen, zusammen %.2f m2, %d Ursachen, %d s'%(len(i),fl.sum(),len(D),time.time()-t0))
for k,v in sorted(D.items(),key=lambda e:-e[1][0])[:int(os.environ.get('ZEILEN','60'))]:print('%.3f m2 %dx %s'%(v[0],len(v[1]),k[2]),*['(%.2f %.2f %.2f)'%tuple(x) for x in v[1][:2]]);print('     ',k[0]);print('     ',k[1])
