# Fuer jeden Foto-Ort, Alltagsfund und jede Truhe den besten freien Kamera-Standpunkt suchen (Strahlen gegen die fertige Stadt) -> "blick" in fertig/orte.json. Nach karte.py aufrufen
import numpy as np,json,os,sys,gzip,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import packen as pk,orte
def roh(f):
    K=json.load(open(f'welt_roh/{f}.json'));b=open(f'welt_roh/{f}.roh','rb').read();o=0
    for k in K:n=k['nv'];V=np.frombuffer(b,np.float32,n*16,o).reshape(n,16);o+=n*64;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;yield k['name'],V[:,:3],I
def kiste(x,z,y0,y1,r):
    P=np.array([[x+a*r,y,z+b*r] for y in (y0,y1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],np.float32);return P,np.array([[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[4,5,6],[4,6,7],[0,2,1],[0,3,2]])
h=np.load('welt_roh/h.npy');boden=lambda x,z:h[np.clip(((np.asarray(z)+128)*4).round().astype(int),0,1024),np.clip(((np.asarray(x)+128)*4).round().astype(int),0,1024)]
O=json.load(open('fertig/orte.json'));B=json.load(open('fertig/baum.json'));s4=h[::2,::2];n=len(s4);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel()
N=[(P,I) for f in ('stadt','scan') for k,P,I in roh(f) if k not in ('zug','kraftwerk','strom') and not k.startswith('nach_t')]+[(np.stack([X,s4,Z],-1).reshape(-1,3),np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3))]
N+=[kiste(o[1],o[3],o[2]-.2,o[2]+2.4*o[4],.28*o[4]) for o in B['orte']]+[kiste(o[1],o[3],o[2]+2.6*o[4],o[2]+6.*o[4],1.7*o[4]) for o in B['orte']]+[kiste(x,z,boden(x,z),boden(x,z)+1.75,.3) for x,z,_ in O['leute'].values()]
S=pk.szene(N);v=np.frombuffer(gzip.open('fertig/karte.gz').read()[:1<<20],np.uint8).reshape(1024,1024);frei=lambda x,z:v[np.clip(((z+128)*4).astype(int),0,1023),np.clip(((x+128)*4).astype(int),0,1023)]>0
def strahl(o,d):r=S.run(o.astype(np.float32),d.astype(np.float32),output=True);return np.where(r['primID']<0,1e3,r['tfar'])
RI=np.array([(x,y,z) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if x or y or z],float);RI/=np.linalg.norm(RI,axis=1,keepdims=True)
def suche(m,D,E,fleck=.28,seite=None,sw=.55):
    m=np.array(m,float);C=np.array([(m[0]+d*math.sin(w),m[1]+e,m[2]+d*math.cos(w),d,e) for w in np.radians(np.arange(0,360,10)) for d in D for e in E]);p=C[:,:3];C=C[(p[:,1]>boden(p[:,0],p[:,2])+.7)];p=C[:,:3];k=len(p)
    innen=strahl(np.repeat(p,len(RI),0),np.tile(RI,(k,1))).reshape(k,-1).min(1)
    b=m-p;l=np.linalg.norm(b,axis=1);b/=l[:,None];r=np.cross(b,[0,1,0]);r/=np.linalg.norm(r,axis=1,keepdims=True);u=np.cross(r,b)
    q=[(x,y) for x in (-1,0,1) for y in (-1,0,1)];Q=np.stack([m+r*x*fleck+u*y*fleck-p for x,y in q],1);ql=np.linalg.norm(Q,axis=2);t=strahl(np.repeat(p,9,0),(Q/ql[...,None]).reshape(-1,3)).reshape(k,9);sicht=(t>ql-.45).mean(1)
    f=math.tan(math.radians(23));G=[(x,y) for x in np.linspace(-1.35,1.35,9) for y in np.linspace(-1,1,7)];R=np.stack([b+r*x*f+u*y*f for x,y in G],1);R/=np.linalg.norm(R,axis=2,keepdims=True);w=strahl(np.repeat(p,len(G),0),R.reshape(-1,3)).reshape(k,-1)
    vorn=(w<l[:,None]*.62).mean(1);ganz=(w<.9).mean(1);tief=np.minimum(w,26).mean(1)/26;steil=np.abs(np.arctan2(C[:,4],C[:,3])-.17)
    wert=2.6*sicht-2.4*vorn-3*ganz+.7*tief+.15*frei(p[:,0],p[:,2])-.55*steil-.05*np.abs(C[:,3]-np.median(D))-9*(innen<.32)
    if seite is not None:wert=wert+sw*(-(C[:,0]-m[0])*math.cos(math.radians(seite))+(C[:,2]-m[2])*math.sin(math.radians(seite)))/C[:,3]
    i=int(wert.argmax());return [round(float(x),2) for x in p[i]],round(float(wert[i]),2),round(float(sicht[i]),2)
if __name__=='__main__':
    A={};schlecht=[]
    for i,(x,hh,z,r) in O['foto'].items():
        if i in orte.STAND:(x0,h0,z0),(x1,h1,z1)=orte.STAND[i];y=float(boden(x0,z0));A[i]=([x0,round(y+h0,2),z0,x1,round(y+h1,2),z1],9,1)
        elif i in orte.ZIEL:A[i]=suche(orte.ZIEL[i],(15,17,19,21),(-8,-7,-6),1.6,orte.SEITE.get(i));A[i][0].extend(orte.ZIEL[i])
        else:A[i]=suche((x,float(boden(x,z))+hh,z),(2.1,2.6,3.1,3.7),(.05,.3,.6,.95,1.3),.28,orte.SEITE.get(i))
    for i,(x,y,z) in O['alltag'].items():A['a_'+i]=suche((x,y,z),(.85,1.05,1.3,1.6),(.15,.35,.6,.9),.10)
    for i,(x,z,g) in O['truhen'].items():A['c'+i]=suche((x,float(boden(x,z))+.45,z),(2.,2.4,2.9),(.7,1.,1.3),.3,g,2.2)          # Truhen von vorn
    for i,(p,w,s) in A.items():
        if s<.75 or w<1.6:schlecht.append((i,w,s))
    O['blick']={i:q[0] for i,q in A.items()};json.dump(O,open('fertig/orte.json','w'));print('Standpunkte',len(A),'schwach:',schlecht)
