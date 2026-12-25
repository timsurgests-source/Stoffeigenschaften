# Schnelle Vorschau ohne Browser: Strahlen auf die Netze, Farbe = Mittelwert der Schicht x Toenung, Himmelslicht + Lampen.  schau.bild(ziel,[Netz...],[(Auge,Ziel,Winkel)...])
import numpy as np,cv2,os,math
import packen as pk
from netz import ID
C=dict(pflaster=(.15,.147,.148),wiese=(.06,.078,.022),platten=(.205,.197,.185),asphalt=(.062,.063,.068),strasse=(.135,.124,.118),weg=(.17,.135,.085),kies=(.33,.30,.255),erde=(.085,.058,.036),ziegel=(.215,.09,.054),ziegel2=(.175,.068,.036),putz_alt=(.52,.50,.45),putz=(.60,.58,.53),pfannen=(.235,.105,.062),schiefer=(.08,.088,.102),wellblech=(.30,.31,.31),balken=(.105,.08,.058),planken=(.105,.066,.044),planken_grau=(.155,.14,.12),lack=(.42,.42,.42),quader=(.255,.215,.15),feldstein=(.175,.168,.155),eisen=(.085,.058,.043),kupfer=(.22,.28,.13),riffel=(.15,.152,.158))
F_=np.full((64,3),.5)
for k,i in ID.items():F_[i]=C.get(k,(.5,.5,.5))
def szene(netze,boden=None):
    D=[n.daten() if hasattr(n,'daten') else n for n in netze];P=[];I=[];q={k:[] for k in 'NTLX'};o=0
    if boden is not None:g=80;D.append(dict(P=np.array([[-g,boden,-g],[g,boden,-g],[g,boden,g],[-g,boden,g]],np.float32),N=np.tile([0,1,0],(4,1)),T=np.ones((4,3)),L=np.full(4,ID['platten']),X=np.zeros(4),I=np.array([0,2,1,0,3,2])))
    for d in D:
        P.append(d['P']);I.append(np.asarray(d['I']).reshape(-1,3)+o);o+=len(d['P'])
        for k in q:q[k].append(np.asarray(d[k]))
    P=np.concatenate(P);I=np.concatenate(I);q={k:np.concatenate(v) for k,v in q.items()};return dict(P=P,I=I,s=pk.szene([(P,I)]),**q)
def rechne(S,auge,ziel,w=50,B=900,H=600,K=20,sonne=(-.55,.6,.58),st=1.0,nacht=0.,lampen=()):
    a=np.array(auge,float);v=np.array(ziel,float)-a;v/=np.linalg.norm(v);r=np.cross(v,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,v);t=math.tan(math.radians(w)/2);X,Y=np.meshgrid((np.arange(B)+.5)/B*2-1,1-(np.arange(H)+.5)/H*2);d=(v+X[...,None]*r*t*B/H+Y[...,None]*u*t).reshape(-1,3);d/=np.linalg.norm(d,axis=1,keepdims=True);o=np.broadcast_to(a,d.shape)
    q=S['s'].run(o.astype(np.float32),d.astype(np.float32),output=True);tr=q['primID']>=0;bild=np.zeros((B*H,3));h=np.clip(d[:,1:2],0,1);bild[:]=np.array([.62,.50,.55])*(1-h)**4+np.array([.20,.27,.46])*(1-(1-h)**4)
    f=S['I'][q['primID'][tr]];uu,vv=q['u'][tr][:,None],q['v'][tr][:,None];mi=lambda A:A[f[:,0]]*(1-uu-vv)+A[f[:,1]]*uu+A[f[:,2]]*vv
    p=o[tr]+d[tr]*q['tfar'][tr][:,None];n=mi(S['N'].astype(float));n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;ng=q['Ng'][tr];rueck=(ng*d[tr]).sum(1)>0;x=S['X'][f[:,0]];c=F_[S['L'][f[:,0]].astype(int)]*mi(S['T'].astype(float))
    c[x==1]=(.05,.06,.08);ao,_=pk.himmelsicht(S['s'],p,n,K=K);s=np.array(sonne);s=s/np.linalg.norm(s);cs=np.clip(n@s,0,1);sch=S['s'].run((p+n*.02).astype(np.float32),np.broadcast_to(s,p.shape).astype(np.float32).copy(),query='OCCLUDED');sch=np.asarray(sch);sch=(sch<0) if sch.dtype!=bool else ~sch
    L=(ao[:,None]*np.array([.9,1.1,1.5])*1.5+(cs*sch)[:,None]*np.array([4.2,3.3,2.3])*st)
    if len(lampen):L=L*(1-nacht)+pk.lampenlicht(S['s'],p,n,lampen)[:,None]*np.array([30,17,7.])*nacht*1.2+L*nacht*.10
    c=c*L;leu=np.isin(x,(2,3,5,11,12));c[leu]=np.clip(mi(S['T'].astype(float))[leu]*1.2+.15,0,3);c[(x==1)]+=np.array([.75,.45,.18])*.8;c[rueck]=(1.2,0,1.2);bild[tr]=c;b=bild.reshape(H,B,3);b=b/(1+b*.45);return (np.clip(b,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1]
def bild(ziel,netze,ansichten,boden=None,spalten=2,**k):
    S=szene(netze,boden);L=[rechne(S,*a,**k) for a in ansichten];leer=np.zeros_like(L[0]);L+=[leer]*(-len(L)%spalten);cv2.imwrite(ziel,np.vstack([np.hstack(L[i:i+spalten]) for i in range(0,len(L),spalten)]),[cv2.IMWRITE_JPEG_QUALITY,88]);print(ziel,'Dreiecke',len(S['I']))
