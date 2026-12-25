# Schnelle Vorschau ohne Grafikkarte: Strahlen durch die gebauten Netze, mit Oberflaechenbildern, Sonne, Schatten und Himmelslicht.
#   from vorschau import bild ;  bild({'name':netz.daten(),...}, kamera, ziel, fov, 'datei.png', boden=True)
import sys,os,numpy as np,cv2,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import packen as pk
from netz import METER,ID
NAMEN=list(ID);MITTEL=dict(wiese=(.060,.078,.022),kiesel=(.21,.19,.165),ziegel=(.235,.105,.066),putz_alt=(.52,.50,.45),putz=(.60,.58,.53),balken=(.105,.080,.058),planken=(.105,.066,.044),planken_grau=(.155,.140,.120),lack=(.42,.42,.42),quader=(.255,.215,.150),eisen=(.085,.058,.043),kupfer=(.20,.30,.27))
_t={}
def tex(l):
    if l not in _t:
        f=f'roh_tex/{l:02d}_a.png'
        if os.path.exists(f):i=cv2.imread(f,cv2.IMREAD_UNCHANGED)[...,2::-1];i=cv2.resize(i,(512,512),interpolation=cv2.INTER_AREA)/255.;_t[l]=np.where(i<=.04045,i/12.92,((i+.055)/1.055)**2.4).astype(np.float32)
        else:_t[l]=np.broadcast_to(np.array(MITTEL.get(NAMEN[l],(.4,.4,.4)),np.float32),(4,4,3))
    return _t[l]
def bodennetz():
    h=np.load('welt_roh/h.npy');s=h[::2,::2];n=len(s);g=np.linspace(-128,128,n);X,Z=np.meshgrid(g,g);P=np.stack([X,s,Z],-1).reshape(-1,3);a=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel();return P,np.stack([a,a+n,a+1,a+1,a+n,a+n+1],1).reshape(-1,3)
def bild(teile,kam,ziel,fov=52,datei='vorschau.png',B=1000,H=600,boden=False,sonne=(139,14.),saettigung=1.,himmel=16):
    D=[d for d in teile.values()];P=[d['P'] for d in D];I=[];n=0;att={k:np.concatenate([d[k] for d in D]) for k in ('UV','L','T','X','N')}
    for d in D:I.append(np.asarray(d['I']).reshape(-1,3)+n);n+=len(d['P'])
    P=np.concatenate(P).astype(np.float32);I=np.concatenate(I);nt=len(I)
    if boden:
        bp,bi=bodennetz();m=[cv2.imread(f'welt_roh/misch{k}.png')[...,::-1] for k in range(3)];PB=np.concatenate([P,bp.astype(np.float32)]);IB=np.concatenate([I,bi+n])
    else:PB,IB=P,I
    s=pk.szene([(PB,IB)]);k,z=np.array(kam,float),np.array(ziel,float);w=z-k;w/=np.linalg.norm(w);u=np.cross(w,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,w);f=math.tan(math.radians(fov)/2);x,y=np.meshgrid((np.arange(B)+.5)/B*2-1,1-(np.arange(H)+.5)/H*2);d=(w+u*(x[...,None]*f*B/H)+v*(y[...,None]*f)).reshape(-1,3);d/=np.linalg.norm(d,axis=1,keepdims=True);d=d.astype(np.float32);o=np.broadcast_to(k.astype(np.float32),d.shape).copy()
    r=s.run(o,d,output=True);p=r['primID'];hit=p>=0;c=np.tile(np.array([.55,.62,.75],np.float32),(len(d),1));c=c*(1.15-.6*np.clip(d[:,1:2],0,1))
    q=np.where(hit)[0];t=r['tfar'][q];pos=o[q]+d[q]*t[:,None];tri=IB[p[q]];ab=np.stack([1-r['u'][q]-r['v'][q],r['u'][q],r['v'][q]],1).astype(np.float32);ng=r['Ng'][q];ng=ng/np.maximum(np.linalg.norm(ng,axis=1,keepdims=True),1e-9);vorn=(ng*d[q]).sum(1)<0
    N=ng.copy();alb=np.zeros((len(q),3),np.float32);leucht=np.zeros(len(q),bool);ha=p[q]<nt;j=np.where(ha)[0]
    if len(j):
        tr=tri[j];b=ab[j];ip=lambda a:(a[tr]*b[...,None]).sum(1) if a.ndim>1 else a[tr[:,0]];uv=ip(att['UV']);L=att['L'][tr[:,0]].astype(int);T=ip(att['T']);X=att['X'][tr[:,0]];nn=ip(att['N']);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);N[j]=nn;a=np.zeros((len(j),3),np.float32)
        for l in np.unique(L):g=L==l;im=tex(l);h_=im.shape[0];m_=METER[l];a[g]=im[((uv[g,1]/m_)%1*h_).astype(int)%h_,((uv[g,0]/m_)%1*h_).astype(int)%h_]
        a*=T;a[X==1]=np.array([.9,.62,.28])*np.clip(T[X==1][:,:1],.1,2)*.8;a[X==9]=.05;a[X==4]=(.10,.20,.22);a[X==3]=(2.,.7,.1);a[X==2]=(2.,1.5,.8);a[X==5]=T[X==5]*1.2;a[X==6]=T[X==6];a[X==7]=T[X==7]*.6;alb[j]=a;leucht[j]=np.isin(X,(1,2,3,5))
    if boden:
        j=np.where(~ha)[0];X,Z=pos[j,0],pos[j,2];ix=np.clip(((X+128)*4).astype(int),0,1023);iz=np.clip(((Z+128)*4).astype(int),0,1023);a=np.zeros((len(j),3),np.float32);su=np.zeros(len(j))
        for l in range(8):g=m[l//3][iz,ix,l%3]/255.;im=tex(l);h_=im.shape[0];a+=im[((Z/METER[l])%1*h_).astype(int)%h_,((X/METER[l])%1*h_).astype(int)%h_]*g[:,None];su+=g
        alb[j]=a/np.maximum(su,.05)[:,None]
    N=np.where((N*d[q]).sum(1,keepdims=True)>0,-N,N);az,he=map(math.radians,sonne);S=np.array([math.cos(az)*math.cos(he),math.sin(he),math.sin(az)*math.cos(he)],np.float32);h0=(pos+N*.02).astype(np.float32);sch=s.run(h0,np.broadcast_to(S,h0.shape).copy(),query='DISTANCE');so=np.where((sch<0)|(sch>400),1.,0.)*np.clip(N@S,0,1)
    ao=np.ones(len(q));
    if himmel:ao,_=pk.himmelsicht(s,pos,N,K=himmel)
    li=np.outer(so,[3.2,2.1,1.25])+np.outer(ao*(.65+.35*N[:,1]),[.85,.95,1.25]);e=alb*li;e=np.where(leucht[:,None],alb,e);ro=~vorn&(p[q]<nt);e[ro]=e[ro]*.6+np.array([.25,0,.25])*(saettigung<0);ne=1-np.exp(-t/900);e=e*(1-ne[:,None])+np.array([.62,.60,.66])*ne[:,None];c[q]=e
    c=c*1.15;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=np.clip(c,0,1)**(1/2.2);im=(c.reshape(H,B,3)[...,::-1]*255).astype(np.uint8);cv2.imwrite(datei,im);return im
