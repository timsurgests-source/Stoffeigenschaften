# Schaum-Textur (kachelbar): Netz aus Zellwaenden in mehreren Groessen
import numpy as np,cv2,os
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as weich
S=512;r=np.random.default_rng(4);Y,X=np.mgrid[0:S,0:S]
def netz(n,warp,sd):
    q=np.random.default_rng(sd);p=q.random((n,2))*S;p=np.concatenate([p+[a*S,b*S] for a in (-1,0,1) for b in (-1,0,1)])
    w=[weich(q.standard_normal((S,S)),14,mode='wrap') for _ in (0,1)];w=[v/v.std()*warp for v in w]
    d,_=cKDTree(p).query(np.stack([X+w[0],Y+w[1]],-1),k=2);e=d[...,1]-d[...,0];return np.clip(1-e/(S/np.sqrt(n)*.42),0,1)
g=lambda s,sd:(lambda v:(v-v.min())/(v.max()-v.min()))(weich(np.random.default_rng(sd).standard_normal((S,S)),s,mode='wrap'))
a=netz(70,10,1)**1.4*.75+netz(420,6,2)**1.3*.55*g(26,3)+g(2.2,4)*.16;b=netz(260,7,5)**1.3*.8+netz(1600,3,6)*.4*g(18,7)+g(1.6,8)*.15
def norm(v):o=np.argsort(np.argsort(v.ravel())).reshape(S,S)/(S*S-1);return .55*o+.45*np.clip(v/np.percentile(v,99.5),0,1)
im=np.dstack([np.zeros((S,S)),norm(b),norm(a)]);cv2.imwrite(os.environ.get('AUS','fertig/schaum.webp'),(im*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
