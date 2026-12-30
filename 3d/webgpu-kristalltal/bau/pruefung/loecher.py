# Sucht Loecher in Stollen und Hallen: Strahlen aus Augenhoehe in alle Richtungen. Was nicht auf einer Vorderseite im Berg endet
# und nicht durch ein Portal hinausgeht, sieht in den Himmel.      Im Arbeitsordner: ./bl/bin/python bau/pruefung/loecher.py [Strahlen je Stelle]
# STADT=1 davor: ueberall in der Stadt nach Flaechen suchen, die man von ihrer unsichtbaren Rueckseite sieht (dort sieht man hindurch); vorher herkunft.py laufen lassen
import sys,os,json,gzip,numpy as np,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import packen as pk;from plan import *
t0=time.time();DRIN=('stollen_o','stollen_u','bergwerk','kaverne','rutsche','soleleitung');K=json.load(open('welt_roh/stadt.json'));b=open('welt_roh/stadt.roh','rb').read();o=0;P=[];I=[];T_=[];n=0
for i,k in enumerate(K):
    nv,ni=k['nv'],k['ni'];V=np.frombuffer(b,np.float32,nv*16,o).reshape(nv,16)[:,:3];o+=nv*64;J=np.frombuffer(b,np.uint32,ni,o).reshape(-1,3);o+=ni*4;P.append(V);I.append(J.astype(np.int64)+n);T_.append(np.full(len(J),i));n+=nv
P=np.concatenate(P);I=np.concatenate(I);T_=np.concatenate(T_);C=P[I];N=np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]);s=pk.szene([(P,I)]);NAME=[k['name'] for k in K]
if os.environ.get('STADT'):
    v=np.frombuffer(gzip.decompress(open('fertig/karte.gz','rb').read()),np.uint16,1<<20).reshape(1024,1024);h=np.load('welt_roh/h.npy');z_,x_=np.nonzero(v>0);r=np.random.default_rng(4);w=r.permutation(len(z_))[:int(os.environ.get('N','6000'))];R=int(sys.argv[1]) if len(sys.argv)>1 else 1200
    y=np.where(v[z_[w],x_[w]]>=1000,(v[z_[w],x_[w]].astype(float)-1000)/100,h[z_[w],x_[w]]+(v[z_[w],x_[w]]-1.)/100);O=np.repeat(np.stack([(x_[w]+.5)/4-128,y+r.uniform(.8,3.2,len(w)),(z_[w]+.5)/4-128],1),R,0).astype(np.float32);D=r.normal(size=O.shape).astype(np.float32);D/=np.linalg.norm(D,axis=1,keepdims=True)
    hb=np.load('welt_roh/h_bild.npy')[::2,::2];n_=len(hb);g=np.linspace(-128,128,n_);GX,GZ=np.meshgrid(g,g);a=(np.arange(n_-1)[:,None]*n_+np.arange(n_-1))[~np.load('welt_roh/loch.npy')[1:-1:2,1:-1:2]]                         # der gezeichnete Boden verdeckt mit
    s=pk.szene([(P,I),(np.stack([GX,hb,GZ],-1).reshape(-1,3),np.stack([a,a+n_,a+1,a+1,a+n_,a+n_+1],1).reshape(-1,3))]);q=s.run(O,D,output=True);p=q['primID'];g=(p>=0)&(p<len(I))&(q['tfar']<45)&(q['tfar']>.2);a=np.nonzero(g)[0];a=a[(N[p[a]]*D[a]).sum(1)>0]
    mi=np.round(C.mean(1)/.01).astype(np.int64);nr=np.sign(np.round(N[np.arange(len(N)),np.abs(N).argmax(1)],9)).astype(np.int64);doppelt=set(map(tuple,mi[nr>0]))&set(map(tuple,mi[nr<0]));a=a[[tuple(x) not in doppelt for x in mi[p[a]]]]             # Vorder- und Rueckseite am selben Ort: in Ordnung
    t=p[a];H=O[a]+D[a]*q['tfar'][a][:,None];sp=np.linalg.norm(N[t],axis=1)/2;print(len(O),'Strahlen,',len(a),'treffen zuerst eine Rueckseite, %.0f s'%(time.time()-t0))
    K_=np.load('welt_roh/herkunft.npz');M_=np.load('welt_roh/drin.npz');hk=np.concatenate([K_['t_'+k[:-2]][M_[k[:-2]]] if k[-2:]=='_i' else K_['t_'+k][~M_[k]] if k in M_ else K_['t_'+k] for k in NAME]);ur=K_['orte'][hk[t]]
    U_,inv,zahl=np.unique(ur,return_inverse=True,return_counts=True)
    for k in np.argsort(-zahl)[:int(os.environ.get('ZEILEN',40))]:
        m=np.nonzero(inv.ravel()==k)[0];e=m[len(m)//2];print('%6d %-90s bei'%(zahl[k],U_[k][:90]),H[e].round(2),'von',O[a[e]].round(2))
    sys.exit()
IN=np.load('welt_roh/innen.npy')[:1024,:1024];v=np.frombuffer(gzip.decompress(open('fertig/karte.gz','rb').read()),np.uint16,1<<20).reshape(1024,1024);h=np.load('welt_roh/h.npy');z_,x_=np.nonzero(IN&(v>0)&(v<1000))
PORTALE=[(S['p'][0][0],S['y'],MUND) for S in (OBEN,UNTEN)];r=np.random.default_rng(3);xx,zz=(x_+.5)/4-128,(z_+.5)/4-128;halle=np.zeros(len(z_),bool)
for q in (BERGWERK,KAVERNE):halle|=np.hypot((xx-q['x'])/q['a'],(zz-q['z'])/q['b'])<.93
w=np.concatenate([r.permutation(np.nonzero(m)[0])[:k] for m,k in ((halle,900),(~halle,900))]);X,Z,Y=xx[w],zz[w],h[z_[w],x_[w]]                       # je zur Haelfte in den Hallen und in den Gaengen
for c in PORTALE:X=np.r_[X,c[0]+r.uniform(-1.9,1.9,200)];Z=np.r_[Z,MUND+r.uniform(.2,9,200)];Y=np.r_[Y,np.full(200,c[1])]                             # und vor den Portalen: von dort hinein
R=int(sys.argv[1]) if len(sys.argv)>1 else 1400;O=np.repeat(np.stack([X,Y+r.uniform(.9,2.4,len(X)),Z],1),R,0).astype(np.float32);D=r.normal(size=O.shape).astype(np.float32);D/=np.linalg.norm(D,axis=1,keepdims=True)
o_=O.copy();offen=np.arange(len(O));ende=np.full(len(O),-1);weg=np.full((len(O),3),np.nan,np.float32)      # ende: Teil mit der getroffenen Vorderseite, -1 = nichts
for _ in range(24):
    if not len(offen):break
    q=s.run(o_[offen],D[offen],output=True);p=q['primID'];g=p>=0;t=np.where(g,q['tfar'],0);vorn=g&((N[np.maximum(p,0)]*D[offen]).sum(1)<0);ende[offen[vorn]]=T_[p[vorn]]
    hier=o_[offen]+D[offen]*t[:,None];h_=g&~vorn;neu=h_&np.isnan(weg[offen][:,0]);weg[offen[neu]]=hier[neu];o_[offen[h_]]=hier[h_]+D[offen[h_]]*1e-3;offen=offen[h_]
drin=np.isin(ende,[i for i,k in enumerate(NAME) if k in DRIN]);tor=np.zeros(len(O),bool)
vor=O[:,2]>MUND;rein=np.zeros(len(O),bool)
for c in PORTALE:                                              # (x, Boden, z) der beiden Portale, Oeffnung nach Sueden
    u=(c[2]-O[:,2])/np.where(abs(D[:,2])<1e-6,1e-6,D[:,2]);a=O+D*u[:,None];tor|=(u>0)&(abs(a[:,0]-c[0])<2.7)&(a[:,1]>c[1]-.4)&(a[:,1]<c[1]+4.2);rein|=(u>0)&(abs(a[:,0]-c[0])<1.9)&(a[:,1]>c[1]+.1)&(a[:,1]<c[1]+1.65+np.sqrt(np.maximum(0,3.6-(a[:,0]-c[0])**2)))
aus=np.nonzero(~drin&np.where(vor,rein&(ende<0),~tor))[0];print(len(O),'Strahlen,',len(aus),'gehen durch die Wand, %.0f s'%(time.time()-t0))
if len(aus):
    W=np.where(np.isnan(weg[aus]),O[aus]+D[aus]*6,weg[aus]);zelle=np.round(W/1.5).astype(int);_,inv,zahl=np.unique(zelle,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel()
    for k in np.argsort(-zahl)[:int(os.environ.get('ZEILEN',20))]:
        m=inv==k;i=aus[m][0];print('%4d Strahlen bei'%zahl[k],W[m].mean(0).round(2),' von',O[i].round(2),'nach',D[i].round(2),'->',NAME[ende[i]] if ende[i]>=0 else 'Himmel')
