# Sucht Flaechen, die nach dem Runden beim Packen (16 Bit je Bauteil) fast aufeinander liegen (weniger als GRENZE m) und deshalb flimmern koennen; gleiche Oberflaeche und Farbe zaehlt nicht. Nach stadt.py im Arbeitsordner:  python bau/pruefung/flimmer.py [Grenze in m]
import numpy as np,json,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));import packen as pk
GR=float(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!="-g" else .0005;K=json.load(open('welt_roh/stadt.json'));b=open('welt_roh/stadt.roh','rb').read();o=0;N=[];TN=[];FA=[]
for k in K:n=k['nv'];V=np.frombuffer(b,np.float32,n*16,o).reshape(n,16);o+=n*64;I=np.frombuffer(b,np.uint32,k['ni'],o).reshape(-1,3);o+=k['ni']*4;q=V[:,:3].astype(float);lo=q.min(0);g=(q.max(0)-lo).max()/65535;N.append((np.round((q-lo)/g)*g+lo,I));TN.append(k['name']);FA.append(np.c_[V[I[:,0],13],V[I[:,0],8:11]])
P=np.concatenate([p[i] for p,i in N]);teil=np.concatenate([np.full(len(i),j) for j,(p,i) in enumerate(N)]);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);A=l/2;FA=np.concatenate(FA);n/=np.maximum(l,1e-12)[:,None]
S=pk.szene(N);H=.012;gleich=lambda a,b:(np.abs(FA[a]-FA[b])<(.5,.12,.12,.12)).all(-1);r=np.random.default_rng(1);F={}
for q in range(3):                                # drei zufaellige Messpunkte je Dreieck: von vorn darauf schauen, was liegt knapp davor?
    w=r.dirichlet((1,1,1),len(P));c=(P*w[...,None]).sum(1);m=np.where(A>2e-4)[0];t=S.run((c+n*H)[m].astype(np.float32),(-n)[m].astype(np.float32),output=True);i=np.where(t['primID']>=0,np.r_[0,np.cumsum([len(x[1]) for x in N])][t['geomID'].clip(0)]+t['primID'],-1)
    ab=H-t['tfar'];ok=(i>=0)&(i!=m)&(ab>-GR)&(ab<GR)&((n[i]*n[m]).sum(1)>.98)&~gleich(i,m)
    for a,d,z in zip(m[ok],ab[ok],i[ok]):F.setdefault(int(a),(float(d),int(z)))
NA='pflaster wiese platten asphalt strasse weg kies erde ziegel ziegel2 putz_alt putz pfannen schiefer wellblech balken planken planken_grau lack quader feldstein eisen kupfer riffel'.split()
if F:                                             # nur was man sehen kann: vom Messpunkt aus muss ein Teil der Blicke ins Freie gehen
    a=np.array(list(F));c=P[a].mean(1)+n[a]*.03;d=r.normal(size=(len(a),24,3));d/=np.linalg.norm(d,axis=2,keepdims=True);d*=np.sign((d*n[a][:,None]).sum(2))[...,None];t=S.run(np.repeat(c,24,0).astype(np.float32),d.reshape(-1,3).astype(np.float32),output=True)
    sicht=(np.where(t['primID']<0,1e3,t['tfar']).reshape(-1,24)>2.5).mean(1);F={int(x):F[int(x)] for x,q in zip(a,sicht) if q>.2}
E={}
art=lambda i:NA[int(FA[i,0])%24]+'('+' '.join(f'{v:.1f}' for v in FA[i,1:])+')'
for a,(d,z) in F.items():
    s=(TN[teil[a]],art(a),art(z),*(int(v)*2 for v in np.round(P[a].mean(0)/2)));e=E.setdefault(s,[0,0,9]);e[0]+=A[a];e[1]+=1;e[2]=min(e[2],d)
print('Dreiecke',len(P),'verdaechtig',len(F),'Flaeche',round(sum(A[a] for a in F),2),'m2')
for s,(f,k,d) in sorted(E.items(),key=lambda x:-x[1][0])[:40]:print(f'{f:7.2f} m2 {k:5d} Dreiecke, Abstand ab {d*1000:.1f} mm',s[0],s[1],'unter',s[2],'bei',s[3:])
if '-g' in sys.argv:                              # Uebersicht je Bauteil und Oberflaechenpaar mit genauer Lage der groessten Stelle
    G={}
    for a,(d,z) in F.items():q=(TN[teil[a]],NA[int(FA[a,0])%24],NA[int(FA[z,0])%24]);G.setdefault(q,[]).append((min(A[a],A[z]),a,z))
    for q,l in sorted(G.items(),key=lambda x:-sum(y[0] for y in x[1])):
        l.sort(reverse=True);print(f'{sum(y[0] for y in l):7.2f} m2 {len(l):4d}',*q,'|',' ; '.join(f"{np.round(P[z].mean(0),2)} n{np.round(n[z],1)}" for _,a,z in l[:3]))
