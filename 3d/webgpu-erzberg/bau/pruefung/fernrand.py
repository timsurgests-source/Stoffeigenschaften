# Kartenrand: ragt das ferne Land irgendwo durch den Boden der Karte, und wie gross sind die Stufen an der Grenze?  Aufruf im Arbeitsordner: ./bl/bin/python bau/pruefung/fernrand.py
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import numpy as np,packen as pk,cv2
lies=lambda n:(np.load(f'welt_roh/{n}_v.npy')[:,:3].astype(np.float32),np.load(f'welt_roh/{n}_i.npy').reshape(-1,3))
h=np.load('welt_roh/h_bild.npy').astype(np.float32);s=pk.szene([lies('fern'),lies('rand')])
def fern(x,z):                                    # Hoehe des fernen Landes am Punkt, -1000 = dort ist keins
    o=np.stack([x,np.full_like(x,400.),z],-1).reshape(-1,3).astype(np.float32);r=s.run(o,np.broadcast_to(np.array([0,-1,0],np.float32),o.shape).copy(),output=True);return np.where(r['primID']<0,-1e3,400-r['tfar']).reshape(x.shape)
nah=lambda x,z:cv2.remap(h,np.clip((x+128)*4,0,1024).astype(np.float32),np.clip((z+128)*4,0,1024).astype(np.float32),cv2.INTER_LINEAR)
g=(np.arange(512)+.5)/2-128;X,Z=np.meshgrid(g,g);d=fern(X,Z)-nah(X,Z);print('ragt durch den Boden: %.0f m2'%((d>.02).sum()/4))
t=np.linspace(-127.9,127.9,1024)[None];r=128.02
for n,(x,z) in dict(Osten=(t*0+r,t),Westen=(t*0-r,t),Sueden=(t,t*0+r),Norden=(t,t*0-r)).items():
    e=fern(x,z)-nah(x,z);k=np.abs(e).argmax();print('%s: Stufe im Mittel %.2f m, groesste %.2f m bei %.0f'%(n,np.abs(e).mean(),e.ravel()[k],t[0,k]))
