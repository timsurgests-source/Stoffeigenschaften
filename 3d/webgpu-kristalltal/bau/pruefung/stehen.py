# Sucht Gegenstaende, die ineinander stecken (Bank im Blumenkasten, Fass in der Laterne ...), auf Wegen oder im Gleis stehen oder in der Luft schweben.
# Aufruf im Arbeitsordner:  SCHNELL=1 ./bl/bin/python bau/pruefung/stehen.py   (etwa 1 min; ZEILEN=80 mehr zeigen, NUR=bank_ nur Paare mit diesem Namen, AUS=laterne,haus Namen weglassen, BEI='x,z,r' was steht an einem Ort)
import sys,os,time,json,types,functools,numpy as np
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,B)
import netz,packen as pk,anlagen,ausbau,orte,haeuser,dinge,schnee,markt,saline,berg,dorf,wahrzeichen
t0=time.time();NAMEN=[];offen=[None];alt=netz.Netz.add
def neues(n):NAMEN.append(n);return len(NAMEN)-1
def merke(M,i):K=M.__dict__.setdefault('K',[]);K+=[i]*(len(M.I)-len(K))              # Nummer des Gegenstands je Stueck im Netz
def huelle(f):
    @functools.wraps(f)
    def g(*a,**k):
        if offen[0] is not None or not any(isinstance(q,netz.Netz) for q in a):return f(*a,**k)
        i=offen[0]=neues(f.__name__)
        try:return f(*a,**k)
        finally:
            offen[0]=None
            for M in a:
                if isinstance(M,netz.Netz):merke(M,i)
    return g
for m in (anlagen,ausbau,orte,haeuser,dinge,schnee,markt,saline,berg,dorf,wahrzeichen):
    for k,f in list(vars(m).items()):
        if isinstance(f,types.FunctionType) and f.__module__ not in('netz','packen','shapely') and not hasattr(f,'__wrapped__'):setattr(m,k,huelle(f))
ZEILE={}
def add(s,P,N,UV,I,*a,**k):
    alt(s,P,N,UV,I,*a,**k)
    if offen[0] is None:
        f=sys._getframe(1)
        while f and os.path.basename(f.f_code.co_filename)!='stadt.py':f=f.f_back
        z=f.f_lineno if f else 0;merke(s,ZEILE[z] if z in ZEILE else ZEILE.setdefault(z,neues('stadt.py:%d'%z)))
netz.Netz.add=add
q=open(B+'/stadt.py').read();g={'__name__':'stadt','__file__':B+'/stadt.py'};exec(compile(q[:q.index('\nD={k:m.daten()')],B+'/stadt.py','exec'),g)
O=[]                                                                                       # (Name, Teil, Punkte je Dreieck)
for k,m in g['T'].items():
    if k in g['FREI'] or k=='brunnenwasser':continue
    if not hasattr(m,'K'):continue
    merke(m,neues('fertig'));d=m.daten();H=np.repeat(m.K,[len(np.asarray(I).reshape(-1,3)) for I in m.I]);D=np.asarray(d['P'],float)[np.asarray(d['I']).reshape(-1,3)]
    for i in np.unique(H):O.append((NAMEN[i],k,D[H==i]))
for k,s in g['S'].items():
    n=0
    for P,I,L in zip(s['P'],s['I'],s['L']):O.append(('scan'+str(int(L[0])),k,np.asarray(P)[np.asarray(I).reshape(-1,3)-n]));n+=len(P)
b=json.load(open(os.path.join(B,'../assets/baum.json')));w=np.linspace(0,2*np.pi,9)
for o in b['orte']:
    a=b['arten'][o[0]];r,h=(.14*o[4],3.) if o[0]<6 else (.30*o[4],.5)
    if a in('bluete','farn'):continue
    D=[];c=[np.array([o[1]+r*np.cos(q),o[2],o[3]+r*np.sin(q)]) for q in w]
    for p,q in zip(c,c[1:]):u=np.array([0,h,0]);D+=[(p,q,q+u),(p,q+u,p+u)]
    O.append((a,'wald',np.array(D)))
print(len(O),'Gegenstaende, %.0f s'%(time.time()-t0),flush=True)
lo=np.array([o[2].min((0,1)) for o in O]);hi=np.array([o[2].max((0,1)) for o in O]);SZ={}
for q in os.environ.get('BEI','').split():                                                  # BEI='x,z,r x,z,r': was steht dort (Name, von, bis)?
    x,z,r=map(float,q.split(','));print('--- bei',q)
    for i in np.nonzero((lo[:,0]<x+r)&(hi[:,0]>x-r)&(lo[:,2]<z+r)&(hi[:,2]>z-r))[0]:print('  %-14s %-12s'%O[i][:2],*('%7.2f'%v for v in lo[i]),' bis',*('%7.2f'%v for v in hi[i]))
def sz(i):
    if i not in SZ:D=O[i][2].astype(np.float32);SZ[i]=pk.szene([(D.reshape(-1,3),np.arange(len(D)*3))])
    return SZ[i]
def treffer(i,j,l,h_):                                                                      # Kanten von i, die durch Flaechen von j gehen
    D=O[i][2];ok=((D.min(1)<=h_)&(D.max(1)>=l)).all(1);D=D[ok]
    if not len(D):return np.zeros((0,3))
    a=np.concatenate([D[:,0],D[:,1],D[:,2]]);e=np.concatenate([D[:,1],D[:,2],D[:,0]])-a;n=np.linalg.norm(e,axis=1);ok=n>1e-4;a,e,n=a[ok],e[ok],n[ok]
    if not len(a):return np.zeros((0,3))
    d=e/n[:,None];r=sz(j).run(a.astype(np.float32),d.astype(np.float32),output=True);t=np.where(r['primID']<0,1e9,r['tfar']);k=t<n;return a[k]+d[k]*t[k,None]
def abstand(P,x,z):                                                                        # zu einem Linienzug (x,z,..)
    d=1e9
    for a,b in zip(P,P[1:]):v=np.array([b[0]-a[0],b[1]-a[1]]);w=np.array([x-a[0],z-a[1]]);l=v@v;t=np.clip(w@v/l,0,1) if l>1e-9 else 0;d=min(d,float(np.linalg.norm(w-v*t)))
    return d
K_=lambda w:g['kurve'](w['p'],8)
for i,o in enumerate(O):                                                                   # kleine Gegenstaende und Baeume auf Wegen und im Gleis
    m=(lo[i]+hi[i])/2;b_=(hi[i]-lo[i]);
    if max(b_[0],b_[2])>4.5 or b_[1]<.25 or lo[i][1]-g['boden'](m[0],m[2])>1.7:continue
    e=min((abstand(K_(w),m[0],m[2])-w['b'],w['b']) for w in g['WEGE']);q=abstand(g['BAHN'],m[0],m[2])
    if e[0]<-.35:print('AUF DEM WEG  %-14s (%s) bei %.1f %.1f, %.1f m vom Rand (halbe Breite %.1f)'%(o[0],o[1],m[0],m[2],-e[0],e[1]))
    if q<1.6 and hi[i][1]>17.3 and lo[i][1]<19.5:print('AM GLEIS     %-14s (%s) bei %.1f %.1f, %.1f m von der Mitte'%(o[0],o[1],m[0],m[2],q))
def linie(P,L):                                                                            # Abstand vieler Punkte (x,z) zu einem Linienzug und Hoehe der Linie dort
    a,b=L[:-1],L[1:];v=b-a;d=np.full(len(P),1e9);y=np.zeros(len(P))
    for A,V in zip(a,v):
        l=V[:2]@V[:2]
        if l<1e-9:continue
        t=np.clip((P-A[:2])@V[:2]/l,0,1);q=np.hypot(P[:,0]-A[0]-V[0]*t,P[:,1]-A[1]-V[1]*t);k=q<d;d[k]=q[k];y[k]=A[2]+V[2]*t[k]
    return d,y
def punkte(D):return np.concatenate([D.reshape(-1,3),D.mean(1),(D[:,0]+D[:,1])/2,(D[:,1]+D[:,2])/2,(D[:,2]+D[:,0])/2])
bahn=np.array([(x,z,y) for x,z,y in g['BAHN']],float);lk=np.concatenate(g['T']['wagen_leer'].P);wa=np.concatenate(g['T']['wagen'].P);br=max(np.abs(q[:,0 if np.ptp(q[:,0])<np.ptp(q[:,2]) else 2]).max() for q in (lk,wa));ho=max(lk[:,1].max(),wa[:,1].max())
print('Lore: halbe Breite %.2f, Hoehe %.2f'%(br,ho));wege=[(np.array([(a[0],a[1],a[2] if len(a)>2 else 0) for a in K_(w)],float),w['b']) for w in g['WEGE']]
for i,(n,k,D) in enumerate(O):
    P=punkte(D)
    if (hi[i][0]>bahn[:,0].min()-2 and lo[i][0]<bahn[:,0].max()+2 and lo[i][2]<-30) and n not in('erzgleis','uebergang','schweissnaht'):
        d,y=linie(P[:,[0,2]],bahn);h_=P[:,1]-y;m=(d<br+.12)&(h_>.32)&(h_<ho+.1)
        if m.sum()>2:q=P[m].mean(0);print('IM WEG DER LOREN  %-14s (%s) bei %.1f %.1f, bis %.2f m an die Mitte, Hoehe ueber Gleis %.1f bis %.1f'%(n,k,q[0],q[2],d[m].min(),h_[m].min(),h_[m].max()))
    if k in('wald',) or n[:4]=='scan' or n in('haus','laterne','wimpel','erzgleis','telegraf') or max(hi[i]-lo[i])<4.5:continue
    for L,b_ in wege:                                                                      # lange Dinge (Zaeune, Mauern, Leinen) quer ueber einem Weg
        if hi[i][0]<L[:,0].min()-b_ or lo[i][0]>L[:,0].max()+b_ or hi[i][2]<L[:,1].min()-b_ or lo[i][2]>L[:,1].max()+b_:continue
        d,_=linie(P[:,[0,2]],L);m=np.nonzero(d<b_-.35)[0]
        if len(m):
            h_=np.array([g['boden'](x,z) for x,z in P[m][:4000,[0,2]]]);q=P[m][:4000];z=(q[:,1]-h_>.3)&(q[:,1]-h_<1.7)
            if z.sum()>2:r=q[z].mean(0);print('QUER UEBER DEM WEG  %-14s (%s) bei %.1f %.1f, bis %.1f m an die Mitte (halbe Breite %.1f)'%(n,k,r[0],r[2],d[m][:4000][z].min(),b_))
for i,(n,k,D) in enumerate(O):                                                             # schwebt etwas in der Luft?
    b_=hi[i]-lo[i]
    if max(b_)>9 or k=='wald':continue
    P=D.reshape(-1,3);u=P[P[:,1]<lo[i][1]+.06];l=lo[i][1]-max(g['boden'](x,z) for x,z in u[:60,[0,2]])
    if l<.10:continue
    n_=((lo<hi[i]+.06)&(hi>lo[i]-.06)).all(1);n_[i]=False
    if not n_.any():m=(lo[i]+hi[i])/2;print('SCHWEBT  %-14s (%s) bei %.1f %.1f, %.2f m ueber dem Boden'%(n,k,m[0],m[2],l))
# Stecken Leute oder Stoffmon in etwas? LEUTE=leute.json: Liste [Name,[x,y,z],Figur?] aus dem laufenden Spiel. So entsteht sie:
#   Q='&ohne=wasser,baum,gras,pfuetzen' S=.2 L_=3000 node bau/pruefung/stueck.js 390 300 6 'dinge|0|return JSON.stringify(spiel.dinge.map(d=>[d.id,[d.pos.x,d.pos.y,d.pos.z],d.f?1:0]))' | grep ^dinge | sed 's/^dinge //' > leute.json
if os.environ.get('LEUTE'):
    for n,p_,fig in json.load(open(os.environ['LEUTE'])):
        if not fig:continue
        p_=np.array(p_);a_=np.linspace(0,2*np.pi,16,endpoint=False);v=np.stack([np.cos(a_),np.zeros(16),np.sin(a_)],1)   # Strahlen aus der Koerpermitte nach aussen, in fuenf Hoehen
        for i in np.nonzero(((lo<p_+[.5,1.6,.5])&(hi>p_-[.5,-.12,.5])).all(1))[0]:
            if O[i][1]=='wald' or O[i][1][:4]=='vor_':continue
            o_=np.concatenate([np.tile(p_+[0,q,0],(16,1)) for q in (.2,.5,.8,1.1,1.4)]).astype(np.float32);r=sz(i).run(o_,np.tile(v,(5,1)).astype(np.float32),output=True);t=np.where(r['primID']<0,9,r['tfar'])
            if t.min()<.30:print('FIGUR STECKT  %-10s in %-14s (%s), %.2f m von der Koerpermitte'%(n,O[i][0],O[i][1],t.min()))
E=[];nur=os.environ.get('NUR');aus=[x for x in os.environ.get('AUS','').split(',') if x]
gross=(hi-lo)
for i in range(len(O)):
    if any(x in O[i][0] for x in aus):continue
    l=np.maximum(lo[i],lo[i+1:]);h_=np.minimum(hi[i],hi[i+1:])
    for j in np.nonzero(((h_-l)>.02).all(1))[0]:
        k=i+1+int(j)
        if any(x in O[k][0] for x in aus) or nur and nur not in O[i][0]+O[k][0]:continue
        a,c=O[i],O[k]
        if a[1]!=c[1] and a[1][:3] in('vor','nac') and c[1][:3] in('vor','nac'):continue     # nie gleichzeitig da
        P=np.concatenate([treffer(i,k,l[j],h_[j]),treffer(k,i,l[j],h_[j])])
        if len(P)<3:continue
        m=P.max(0)-P.min(0);E.append((float(sorted(m)[1]),a,c,P.mean(0),m,len(P)))
E.sort(key=lambda e:-e[0]);print(len(E),'Paare beruehren sich, %.0f s'%(time.time()-t0))
for s,a,c,p,m,n in E[:int(os.environ.get('ZEILEN',60))]:print('%.2f  %-14s (%s)  +  %-14s (%s)   bei %6.1f %5.1f %6.1f   Ausdehnung %.2f x %.2f x %.2f   %d'%(s,a[0],a[1],c[0],c[1],*p,*m,n))
