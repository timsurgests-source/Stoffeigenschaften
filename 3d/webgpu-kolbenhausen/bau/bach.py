# Was fliesst: der Bach als Band aus Querschnitten (Lage, Stroemungsrichtung, Tempo, Schaum), sein Wasserfall und die Lava (Strom am Kartenrand und Teich) -> fertig/bach.bin + bach.json
# je Punkt 10 Zahlen: x y z | Richtung x z | quer (m) laengs (m) | Tempo Schaum | halbe Breite     (bei der Lava statt Schaum: 0 am Rand bis 1 in der Mitte)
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
    T=np.gradient(q[:,:2],axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);ge=np.convolve(np.pad(-np.gradient(q[:,2],s),4,'edge'),np.ones(9)/9,'valid');v=np.clip(.62+ge*15-(q[:,3]-4.4)*.08,.25,2.6);o=sum(len(x) for x in V)
    for j,u in enumerate(np.linspace(-1.5,1.5,K)):
        w=u*q[:,3];e=np.stack([q[:,0]-T[:,1]*w,q[:,2],q[:,1]+T[:,0]*w,T[:,0],T[:,1],w,s,v,np.clip(ss(.035,.10,ge)*.8+schaum(q,s),0,1),q[:,3]],1);V.append(e)
    N=len(s)
    for j in range(K-1):
        a=o+j*N+np.arange(N-1);b=a+N;I.append(np.stack([a,b,a+1,a+1,b,b+1],1).ravel())
    return s[-1]
band(BACH_OBEN,lambda q,s:ss(3.,.3,s[-1]-s)*.7+.10,schritt=.5,K=9)
nb=sum(len(x) for x in V)
band(BACH,lambda q,s:ss(5,.4,s)*.85+.06,schritt=.5,K=9)
V=np.concatenate(V);I=np.concatenate(I)
# Wasserfall: drei versetzte Schleier, frei fallend von der Kante in das Becken
F=[];J=[];oben,unten=BACH_OBEN[-1],BACH[0];rng=np.random.default_rng(4)
for k,(br,ver,fak) in enumerate(((1.75,0.,1.),(1.25,.16,.9),(.8,.34,.8))):
    nx,ny=33,26;o=sum(len(x) for x in F);tt=np.linspace(0,1,ny);uu=np.linspace(-1,1,nx);mx=(0,-.35,.5)[k];wo=np.cumsum(rng.normal(0,.06,nx));wo-=np.linspace(wo[0],wo[-1],nx)
    for j,t in enumerate(tt):
        z=FALLKANTE-.15+ver+ss(0,.10,t)*.25+(1.25+ver*.3)*t**.62+wo*t*.9*fak;y=oben[2]-.03-(oben[2]-unten[2]+.25)*t**1.75;x=(oben[0]*(1-t)+unten[0]*t)+mx+uu*br*(1+.14*t);F.append(np.stack([x,np.full(nx,y),z,uu,np.full(nx,t),np.full(nx,float(k))],1))
    for j in range(ny-1):
        a=o+j*nx+np.arange(nx-1);J.append(np.stack([a,a+nx,a+1,a+1,a+nx,a+nx+1],1).ravel())
# Lava: der Strom vom Krater bis zum Teich, in den er muendet. Ausserhalb der Karte liegt er auf dem fernen Berg (Hoehen aus bau/fern.py)
L=[];M=[];q=np.array(kurve(LAVA['strom'],14));l=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))];n=int(l[-1]/1.1)+1;s_=np.linspace(0,l[-1],n);q=np.stack([np.interp(s_,l,q[:,k]) for k in range(4)],1);T=np.gradient(q[:,:2],axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);K=11
fern=np.load('welt_roh/fern_y.npy') if os.path.exists('welt_roh/fern_y.npy') else None
if fern is not None:
    from scipy.ndimage import map_coordinates as mk,gaussian_filter1d as gl
    h=np.max([mk(fern,[(q[:,1]+T[:,0]*u*q[:,3]+2048)/2,(q[:,0]-T[:,1]*u*q[:,3]+2048)/2],order=1) for u in (-.8,0,.8)],0);weit=ss(-128,-140,q[:,1]);q[:,2]=q[:,2]*(1-weit)+(gl(h,2)+.35+np.clip((-q[:,1]-130)/300,0,1)*.9)*weit;q[:,3]*=1+weit*.75
for u in np.linspace(-1,1,K):w=u*(q[:,3]*1.0+.55);L.append(np.stack([q[:,0]-T[:,1]*w,q[:,2],q[:,1]+T[:,0]*w,T[:,0],T[:,1],w,s_-l[-1],np.clip(.34+np.gradient(-q[:,2],s_)*1.5,.3,1.5),np.full(n,1-abs(u)),q[:,3]],1))
for j in range(K-1):a=j*n+np.arange(n-1);b=a+n;M.append(np.stack([a,b,a+1,a+1,b,b+1],1).ravel())
tx,tz,ta,tb,ty=LAVA['teich'];ex,ez=q[-1,0],q[-1,1];o=sum(len(x) for x in L);ri=np.r_[0,np.linspace(.12,1.13,11)];nw=48;w=np.arange(nw)/nw*2*np.pi
for r in ri:
    x,z=tx+np.cos(w)*ta*r,tz+np.sin(w)*tb*r;dx,dz=x-ex,z-ez;d=np.hypot(dx,dz)+1e-6;L.append(np.stack([x,np.full(nw,ty)+.5*ss(3.5,.0,d)*(1-r)*0,z,dx/d,dz/d,np.arctan2(dx,dz)*6.,d,.05+.24*ss(6,0,d),np.full(nw,np.clip((1.10-r)*2.2,0,1)),np.full(nw,5.)],1))
for j in range(len(ri)-1):
    for i in range(nw):a=o+j*nw+i;b=o+j*nw+(i+1)%nw;c=a+nw;d=b+nw;M.append(np.array([a,b,c,b,d,c]))
L=np.concatenate(L);M=np.concatenate(M)
F=np.concatenate(F);J=np.concatenate(J)
open('fertig/bach.bin.gz','wb').write(gzip.compress(V.astype(np.float32).tobytes()+F.astype(np.float32).tobytes()+L.astype(np.float32).tobytes()+I.astype(np.uint16).tobytes()+J.astype(np.uint16).tobytes()+M.astype(np.uint16).tobytes(),9))
json.dump(dict(band=[len(V),len(I)],fall=[len(F),len(J)],lava=[len(L),len(M)],becken=[unten[0],unten[2],unten[1]+1.2]),open('fertig/bach.json','w'));assert len(V)<65536;print('Bach',len(V),'Punkte',len(I)//3,'Dreiecke, Wasserfall',len(F),'Lava',len(L),os.path.getsize('fertig/bach.bin.gz')//1024,'KB, Tempo',V[:,7].min().round(2),V[:,7].max().round(2))
