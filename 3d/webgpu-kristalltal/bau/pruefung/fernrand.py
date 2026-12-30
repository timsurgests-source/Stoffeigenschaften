# Kartenrand: ragt das ferne Land irgendwo durch den Boden der Karte, und wie gross sind die Stufen an der Grenze?  Aufruf im Arbeitsordner: ./bl/bin/python bau/pruefung/fernrand.py
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import numpy as np,packen as pk,cv2,json,gzip
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/gelaende/');b=gzip.open(A+'fern.bin.gz').read();nv,ni,rv,ri,y0,y1=json.load(open(A+'gelaende.json'))['fern']      # die fertigen Netze, so wie sie das Spiel laedt: Berge und Randstreifen
p=np.frombuffer(b,np.uint16,nv*3).reshape(3,-1).astype(np.float32);q=nv*6;F=np.stack([p[0]*2-2048,p[2]/65535*(y1-y0)+y0,p[1]*2-2048],1);FI=np.frombuffer(b,np.uint16,ni,q).reshape(-1,3);q+=ni*2
R=np.frombuffer(b[q:q+rv*12],np.float32).reshape(-1,3);RI=np.frombuffer(b,np.uint16,ri,q+rv*12).reshape(-1,3);h=np.load('welt_roh/h_bild.npy').astype(np.float32);s=pk.szene([(F,FI.astype(np.int64)),(R,RI.astype(np.int64))])
def fern(x,z):                                    # Hoehe des fernen Landes am Punkt, -1000 = dort ist keins
    o=np.stack([x,np.full_like(x,400.),z],-1).reshape(-1,3).astype(np.float32);r=s.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);return np.where(r['primID']<0,-1e3,400-r['tfar']).reshape(x.shape)
nah=lambda x,z:cv2.remap(h,np.clip((x+128)*4,0,1024).astype(np.float32),np.clip((z+128)*4,0,1024).astype(np.float32),cv2.INTER_LINEAR)
g=(np.arange(512)+.5)/2-128;X,Z=np.meshgrid(g,g);d=fern(X,Z)-nah(X,Z);print('ragt durch den Boden: %.0f m2'%((d>.02).sum()/4))
t=np.linspace(-127.9,127.9,1024)[None];r=128.02
for n,(x,z) in dict(Osten=(t*0+r,t),Westen=(t*0-r,t),Sueden=(t,t*0+r),Norden=(t,t*0-r)).items():
    e=fern(x,z)-nah(x,z);k=np.abs(e).argmax();print('%s: Stufe im Mittel %.2f m, groesste %.2f m bei %.0f'%(n,np.abs(e).mean(),e.ravel()[k],t[0,k]))
r=136.                                            # aussen: Randstreifen gegen Berge
fs=[pk.szene([n]) for n in ((F,FI.astype(np.int64)),(R,RI.astype(np.int64)))]
def hoch(sz,x,z):o=np.stack([x,np.full_like(x,900.),z],-1).reshape(-1,3).astype(np.float32);k=sz.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);return np.where(k['primID']<0,np.nan,900-k['tfar'])
t=np.linspace(-135.9,135.9,2719)
for n,(x,z) in dict(Osten=(t*0+1,t),Westen=(t*0-1,t),Sueden=(t,t*0+1),Norden=(t,t*0-1)).items():
    i=np.abs(x)==1;ax=np.where(i,x*(r-.01),x),np.where(i,z,z*(r-.01));bx=np.where(i,x*(r+.01),x),np.where(i,z,z*(r+.01));e=hoch(fs[0],*[v.astype(np.float32) for v in bx])-hoch(fs[1],*[v.astype(np.float32) for v in ax]);print('%s aussen: groesste Stufe %.2f m, ohne Berge dahinter %d %%'%(n,np.nanmax(np.abs(e)) if np.isfinite(e).any() else 0,np.isnan(e).mean()*100))
