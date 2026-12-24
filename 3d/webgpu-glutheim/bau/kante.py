# Misst, wie weit die gesetzten Klippen (welt_roh/scan) ueber die Kante der Landzunge hinausragen -> bau/kante.json
# gelaende.py fuehrt Wiese und Boden damit bis an die Felskante. Nur noetig, wenn die Klippen in stadt.py anders gesetzt werden.
import numpy as np,json,os,sys
from scipy.ndimage import minimum_filter1d,gaussian_filter1d
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);from plan import *;import packen as pk
b=open('welt_roh/scan.roh','rb').read();o=0
for k in json.load(open('welt_roh/scan.json')):
    n=k['nv'];V=np.frombuffer(b,np.float32,n*16,o).reshape(n,16);o+=n*64;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4
    if k['name']=='klippen':s=pk.szene([(V[:,:3].copy(),I.copy())])
g=np.arange(-64,14,.25);X,Z=np.meshgrid(g,np.arange(-131,-44,.25));q,a=entlang(X,Z)          # q = Meter entlang der Kante, a = Abstand nach aussen
p=np.stack([X,np.full_like(X,60),Z],-1).reshape(-1,3).astype(np.float32);r=s.run(p,np.broadcast_to(np.array([0,-1,0],np.float32),p.shape).copy(),output=True);y=np.where(r['primID']<0,-9,60-r['tfar']).reshape(X.shape)
S=np.arange(0,118.1,.5);w,h,i_=[],[],[]
for m in S:
    n=(abs(q-m)<.4)&(a>-4)&(a<7)&(y>0);oben=np.percentile(y[n],92) if n.sum()>4 else 0;c=n&(y>oben-.8);w.append(a[c].max() if n.sum()>4 else -9);h.append(oben);i_.append(a[c].min() if n.sum()>4 else 0)
w,h=np.array(w),np.array(h);ohne=w<-8;w=minimum_filter1d(np.where(ohne,-3,w),5);w=np.minimum(gaussian_filter1d(w,1.5),w+.15);w[ohne]=-9;i_=gaussian_filter1d(minimum_filter1d(np.array(i_),3),1.)
json.dump(dict(s=S.tolist(),weit=np.round(w,2).tolist(),hoch=np.round(h,2).tolist(),nah=np.round(i_,2).tolist()),open(D+'/kante.json','w'),separators=(',',':'))
print('ohne Fels bis',S[ohne].max() if ohne.any() else None,'weit',w[~ohne].min(),w[~ohne].max());print(' '.join(f'{int(m)}:{j:.1f}..{x:.1f}/{z:.1f}' for m,j,x,z in list(zip(S,i_,w,h))[::8]))
