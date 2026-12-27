# Wasser des Bergbachs: Band aus Querschnitten (Lage, Stroemungsrichtung, Tempo, Schaum) und Wasserfall -> fertig/bach.bin + bach.json
# je Punkt 10 Zahlen: x y z | Richtung x z | quer (m) laengs (m) | Tempo Schaum | halbe Breite
import numpy as np,json,os,sys,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan import *
os.makedirs('fertig',exist_ok=True)
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def glatt(p,k):
    P=np.array(p,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);aus=[]
    for i in range(1,len(P)-2):
        for t in np.arange(k)/k:aus.append(.5*((2*P[i])+(P[i+1]-P[i-1])*t+(2*P[i-1]-5*P[i]+4*P[i+1]-P[i+2])*t*t+(3*P[i]-P[i-1]-3*P[i+1]+P[i+2])*t**3))
    return np.array(aus+[P[-2]])
V=[];I=[]
def band(p,schaum,schritt=.7,K=13,ende=None):
    q=glatt(p,40);l=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))];n=int(l[-1]/schritt)+1;s=np.linspace(0,l[-1],n);q=np.stack([np.interp(s,l,q[:,k]) for k in range(4)],1)
    T=np.gradient(q[:,:2],axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);ge=np.convolve(np.pad(-np.gradient(q[:,2],s),4,'edge'),np.ones(9)/9,'valid');v=np.clip(.35+ge*17-(q[:,3]-2.3)*.10,.12,2.3);o=sum(len(x) for x in V)
    for j,u in enumerate(np.linspace(-1.5,1.5,K)):
        w=u*q[:,3];e=np.stack([q[:,0]-T[:,1]*w,q[:,2],q[:,1]+T[:,0]*w,T[:,0],T[:,1],w,s,v,np.clip(ss(.035,.10,ge)*.8+schaum(q,s),0,1),q[:,3]],1);V.append(e)
    N=len(s)
    for j in range(K-1):
        a=o+j*N+np.arange(N-1);b=a+N;I.append(np.stack([a,b,a+1,a+1,b,b+1],1).ravel())
    return s[-1]
band(BACH_FERN['oben']+BACH_OBEN,lambda q,s:ss(3.5,.5,s[-1]-s)*.7)
nb=sum(len(x) for x in V)
band(BACH+BACH_FERN['unten'],lambda q,s:ss(11,1.5,s)*.95+np.exp(-((q[:,1]-24)/3.2)**2)*.75)
V=np.concatenate(V);I=np.concatenate(I)
# Wasserfall: drei versetzte Schleier, frei fallend von der Krone in das Becken
F=[];J=[];oben,unten=BACH_OBEN[-1],BACH[0];rng=np.random.default_rng(4)
for k,(br,ver,fak) in enumerate(((3.45,0.,1.),(2.5,.22,.9),(1.5,.46,.8))):
    nx,ny=41,26;o=sum(len(x) for x in F);tt=np.linspace(0,1,ny);uu=np.linspace(-1,1,nx);mx=(0,-.7,1.1)[k];wo=np.cumsum(rng.normal(0,.08,nx));wo-=np.linspace(wo[0],wo[-1],nx)
    for j,t in enumerate(tt):
        z=-70.15+ver+ss(0,.10,t)*.25+(1.65+ver*.3)*t**.62+wo*t*.9*fak;y=oben[2]-.03-(oben[2]-unten[2]+.25)*t**1.75;x=(oben[0]*(1-t)+unten[0]*t)+mx+uu*br*(1+.10*t);F.append(np.stack([x,np.full(nx,y),z,uu,np.full(nx,t),np.full(nx,float(k))],1))
    for j in range(ny-1):
        a=o+j*nx+np.arange(nx-1);J.append(np.stack([a,a+nx,a+1,a+1,a+nx,a+nx+1],1).ravel())
F=np.concatenate(F);J=np.concatenate(J)
open('fertig/bach.bin.gz','wb').write(gzip.compress(V.astype(np.float32).tobytes()+F.astype(np.float32).tobytes()+I.astype(np.uint16).tobytes()+J.astype(np.uint16).tobytes(),9))
json.dump(dict(band=[len(V),len(I)],fall=[len(F),len(J)],becken=[unten[0],unten[2],unten[1]+1.2]),open('fertig/bach.json','w'));print('Bach',len(V),'Punkte',len(I)//3,'Dreiecke, Wasserfall',len(F),os.path.getsize('fertig/bach.bin.gz')//1024,'KB, Tempo',V[:,7].min().round(2),V[:,7].max().round(2))
