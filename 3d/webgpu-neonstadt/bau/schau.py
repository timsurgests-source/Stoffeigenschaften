# Schnelle Vorschau ohne Browser: Strahlen auf das gebackene Netz (welt_roh/stadt oder welt_roh/probe), Mittelfarbe der Schicht x farbiges Licht. Rueckseiten sind grell rosa.
# Aufruf im Arbeitsordner: python bau/schau.py ziel.jpg stadt "Auge x,y,z,Ziel x,y,z,Winkel" ...     KAP=0..5 schaltet die Lichtgruppen, TAG=1 zeigt alles grau und hell
import numpy as np,cv2,os,sys,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import packen as pk
from netz import *
MITTEL=[(.082,.086,.098),(.06,.078,.022),(.15,.148,.15),(.05,.052,.058),(.19,.172,.15),(.33,.30,.255),(.74,.70,.71),(.085,.058,.036),(.088,.057,.045),(.225,.078,.045),(.30,.29,.28),(.60,.58,.53),(.105,.107,.119),(.11,.128,.118),(.30,.31,.31),(.15,.088,.066),(.105,.066,.044),(.33,.30,.26),(.42,.42,.42),(.30,.28,.254),(.694,.614,.624),(.084,.058,.043),(.60,.60,.58),(.149,.151,.157)]
def lies(name,ohne=()):
    kopf=json.load(open(f'welt_roh/{name}.json'));r=open(f'welt_roh/{name}.roh','rb').read();o=0;T=[]
    for k in kopf:
        n=k['nv'];a=np.frombuffer(r,np.float32,n*16,o).reshape(n,16);o+=n*64;li=None
        if k.get('licht'):li=(np.frombuffer(r,np.uint8,n*18,o).reshape(n,6,3)/255.)**2*pk.EMAX;o+=n*18+(-n*18)%4
        i=np.frombuffer(r,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4
        if k['name'] not in ohne:T.append((k['name'],a,li,i))
    return T
def bilde(T,ansichten,ziel,B=960,H=600,kap=5,tag=False,spalten=2,lampen=.46*30,bel=2.1):
    haupt=[t for t in T if t[0]!='schein'];S=[t for t in T if t[0]=='schein'];A=np.concatenate([t[1] for t in haupt]);L=np.concatenate([t[2] for t in haupt]);I=[];o=0
    for t in haupt:I.append(t[3]+o);o+=len(t[1])
    I=np.concatenate(I);sz=pk.szene([(A[:,:3],I)]);sb=pk.szene([(np.array([[-128,3,-128],[128,3,-128],[128,3,128],[-128,3,128]],np.float32),np.array([0,2,1,0,3,2]))]);F_=np.full((64,3),.5);F_[:len(MITTEL)]=MITTEL
    atl=[cv2.imread(f'roh_schild/{n}.png') for n in ('zeichen','plakate','schein')];bl=None
    if os.path.exists('welt_roh/bodenlicht.npz'):q=np.load('welt_roh/bodenlicht.npz');bl=(q['sL'][:kap+1].sum(0),q['sA'])
    g=np.arange(6)<=kap;aus=[]
    def schuss(O,D,tief=0):
        n=len(D);q=sz.run(O.astype(np.float32),D.astype(np.float32),output=True);tr=q['primID']>=0;z=np.where(tr,q['tfar'],1e9);h=np.clip(D[:,1:2],0,1);bild=np.array([.055,.035,.075])*(1-h)**5+np.array([.010,.012,.030])
        if tag:bild[:]=.35
        f=I[q['primID'][tr]];u,v=q['u'][tr][:,None],q['v'][tr][:,None];mi=lambda M:M[f[:,0]]*(1-u-v)+M[f[:,1]]*u+M[f[:,2]]*v;N=mi(A[:,3:6]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;rueck=(q['Ng'][tr]*D[tr]).sum(1)>0
        x=A[f[:,0],14].round().astype(int);la=A[f[:,0],13].round().astype(int);t=mi(A[:,8:11]);uv=mi(A[:,6:8]);ao=mi(A[:,11:12]);gr=A[f[:,0],12].round().astype(int);an=g[np.clip(gr,0,5)][:,None];E=(mi(L.reshape(len(L),18)).reshape(-1,6,3)*g[None,:,None]).sum(1);al=F_[np.where(np.isin(x,(BILD,LBILD)),0,la)]*t
        if tag:c=al*(ao*.9+.25*np.clip(N@np.array([.4,.7,.6]),0,1)[:,None])*1.6
        else:c=al*(E*lampen+ao*np.array([.020,.024,.045]))
        def set_(k,w):
            m=x==k
            if m.any():c[m]=w(m)
        s_=1. if not tag else .5
        set_(GLAS,lambda m:np.where((t[m][:,:1]<.85),np.array([.62,.36,.16])*(.5+t[m][:,1:2]*.4)*(.55+.45*np.sin(uv[m][:,:1]*4)**2),np.array([.012,.013,.02]))*s_);set_(DUNKEL,lambda m:np.full((m.sum(),3),.012));set_(LADEN,lambda m:np.array([.9,.62,.36])*t[m][:,2:3]*(.35+.65*np.clip(uv[m][:,1:2]/3,0,1))*(.6+.4*np.sin(uv[m][:,:1]*7)**2)*s_)
        for k in (ROEHRE,LEUCHT,LAMPE,FEUER,GEFAESS,SCHIRM):set_(k,lambda m:np.where(an[m],t[m]*2.2+.25*t[m].max(1,keepdims=True),.04))
        def fas(m):
            cw=1.6+t[m][:,0]*1.2;fb,fh=t[m][:,1]/2,t[m][:,2]/2;a,b=uv[m][:,0]/cw,uv[m][:,1]/3.2;i,j=np.floor(a),np.floor(b);h_=np.modf(np.abs(np.sin(i*12.9898+j*78.233+A[f[m,0],15]*37)*43758.5453))[0];dr=(np.abs(a-i-.5)<fb/2)&(np.abs(b-j-.5)<fh/2);w=F_[la[m]]*(E[m]*lampen+ao[m]*np.array([.020,.024,.045]));return np.where(dr[:,None],np.where((h_<.36)[:,None],np.array([.62,.36,.16])*(.4+h_[:,None]*2),.012),w)
        set_(FASSADE,fas)
        for k in (BILD,LBILD):
            m=x==k
            if m.any():
                w=uv[m]/64;b_=la[m];r=np.zeros((m.sum(),3))
                for j in (0,1):
                    z_=b_==j;P_=atl[j];p=P_[np.clip((w[z_][:,1]*len(P_)).astype(int),0,len(P_)-1),np.clip((w[z_][:,0]*len(P_)).astype(int),0,len(P_)-1)][:,::-1]/255.
                    r[z_]=(p**2.2 if j else (t[m][z_]*p[:,1:2]*.55+p[:,:1]*.9))
                c[m]=r*(1.3 if k==LBILD else (E[m]*lampen+.02))*(an[m] if k==LBILD else 1)
        c[rueck&~np.isin(x,(ROEHRE,))]=(1.6,0,1.6);bild[tr]=c
        if not tag:                                # nasser Boden mit einfacher Spiegelung
            q2=sb.run(O.astype(np.float32),D.astype(np.float32),output=True);zb=np.where(q2['primID']>=0,q2['tfar'],1e9);m=zb<z
            if m.any():
                p=O[m]+D[m]*zb[m][:,None];e=bl[0][np.clip(((p[:,2]+128)*len(bl[1])/256).astype(int),0,len(bl[1])-1),np.clip(((p[:,0]+128)*len(bl[1])/256).astype(int),0,len(bl[1])-1)] if bl else np.zeros((m.sum(),3));c=np.array([.06,.062,.07])*(e*lampen+.02)
                if tief<1:d=D[m]*np.array([1,-1,1]);fr=.05+.95*(1-np.clip(d[:,1],0,1))**5;c=c+schuss(p+d*.02,d,1)*(.25*fr+.12)[:,None]
                bild[m]=c;z=np.where(m,zb,z)
        else:q2=sb.run(O.astype(np.float32),D.astype(np.float32),output=True);zb=np.where(q2['primID']>=0,q2['tfar'],1e9);m=zb<z;bild[m]=.3;z=np.where(m,zb,z)
        if S and not tag:                          # Lichtscheine aufaddieren
            a,i=S[0][1],S[0][3];s2=schuss.s;O2,D2=O.astype(np.float32),D.astype(np.float32);q3=s2.run(O2,D2,output=True);m=(q3['primID']>=0)&(q3['tfar']<z+.06)
            if m.any():f=i[q3['primID'][m]];u,v=q3['u'][m][:,None],q3['v'][m][:,None];w=(a[f[:,0],6:8]*(1-u-v)+a[f[:,1],6:8]*u+a[f[:,2],6:8]*v)/64;P_=atl[2];p=(P_[np.clip((w[:,1]*P_.shape[0]).astype(int),0,P_.shape[0]-1),np.clip((w[:,0]*P_.shape[1]).astype(int),0,P_.shape[1]-1)][:,:1]/255.)**2;bild[m]+=p*a[f[:,0],8:11]*.55*g[a[f[:,0],12].round().astype(int)][:,None]
        return bild
    if S:schuss.s=pk.szene([(S[0][1][:,:3],S[0][3])])
    for w in ansichten:
        a,v=np.array(w[:3],float),np.array(w[3:6],float);v=v-a;v/=np.linalg.norm(v);r=np.cross(v,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,v);t=math.tan(math.radians(w[6])/2);X,Y=np.meshgrid((np.arange(B)+.5)/B*2-1,1-(np.arange(H)+.5)/H*2);D=(v+X[...,None]*r*t*B/H+Y[...,None]*u*t).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True)
        b=schuss(np.broadcast_to(a,D.shape).copy(),D).reshape(H,B,3)*(bel if not tag else 1.);b=b/(1+b*.55);aus.append((np.clip(b,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
    aus+=[np.zeros_like(aus[0])]*(-len(aus)%spalten);cv2.imwrite(ziel,np.vstack([np.hstack(aus[i:i+spalten]) for i in range(0,len(aus),spalten)]),[cv2.IMWRITE_JPEG_QUALITY,88]);print(ziel,'Dreiecke',len(I))
if __name__=='__main__':
    T=lies(sys.argv[2],set(os.environ.get('OHNE','').split(',')));V=[[float(v) for v in a.split(',')] for a in sys.argv[3:]];bilde(T,V,sys.argv[1],kap=int(os.environ.get('KAP','5')),tag=os.environ.get('TAG')=='1',spalten=min(2,len(V)),B=int(os.environ.get('B','960')),H=int(os.environ.get('H','600')))
