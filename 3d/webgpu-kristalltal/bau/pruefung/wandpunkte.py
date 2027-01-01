# Sucht begehbare Standpunkte dicht vor Waenden, gleichmaessig ueber die Stadt verteilt, Blick zur naechsten Wand. So faellt auf, was von weitem gut aussieht, aus der Naehe aber nicht.
# Aufruf im Arbeitsordner nach dem Bau der Stadt:  ./bl/bin/python bau/pruefung/wandpunkte.py 30     Ausgabe je Zeile: x z blickrichtung (Grad: 0 Osten, 90 Sueden, 180 Westen, 270 Norden)
import sys,json,gzip,numpy as np
from scipy import ndimage as nd
frei=np.frombuffer(gzip.open('fertig/karte.gz').read()[:2097152],'<u2').reshape(1024,1024)>0      # Laufkarte: nur, wo man wirklich hinkommt
h=np.load('welt_roh/h.npy')[:1024,:1024];wand=np.zeros((1024,1024),bool);K=json.load(open('welt_roh/stadt.json'));b=open('welt_roh/stadt.roh','rb').read();o=0
for k in K:
    n=k['nv'];P=np.frombuffer(b,np.float32,n*16,o).reshape(n,16)[:,:3];o+=n*64;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4
    if k['name']=='laternen':continue
    c=np.concatenate([P[I].reshape(-1,3),P[I].mean(1)]);j,i=(np.clip(((c[:,q]+128)*4).astype(int),0,1023) for q in (2,0));y=c[:,1]-h[j,i];m=(y>1.2)&(y<3.2);wand[j[m],i[m]]=True
wand=nd.binary_opening(nd.binary_closing(wand,iterations=2),iterations=2);d,(ji,ii)=nd.distance_transform_edt(~wand,return_indices=True)
J,I=np.where(nd.binary_erosion(frei,iterations=2)&(d>14)&(d<22));ort=lambda q:(q+.5)/4-128;S=np.stack([ort(I),ort(J)],1);W=np.stack([ort(ii[J,I]),ort(ji[J,I])],1);r=W-S;w=np.degrees(np.arctan2(r[:,1],r[:,0]))%360
D=np.full(len(S),1e9);q=int(np.hypot(*(W-(0,-10)).T).argmin())
for _ in range(int(sys.argv[1])):print('%.1f %.1f %.0f'%(*S[q],w[q]));D=np.minimum(D,np.hypot(*(W-W[q]).T));q=int(D.argmax())
