# Kleiner Bausatz: Netze aus Waenden mit Oeffnungen, Kaesten, Balken, Drehkoerpern. UV in Metern, je Punkt Schicht + Farbton
import numpy as np,math,json,os
from shapely.geometry import Polygon,box as Box,LineString
from shapely.prepared import prep
import mapbox_earcut as ec
_S=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'schichten.json')))['schichten']
ID={s['name']:i for i,s in enumerate(_S)};METER=[s['meter'] for s in _S]
GLAS,LAMPE,WASSER=1,2,4        # Sonderwerte (extra)
STAHL=dict(stahl=15,stahl_neu=16)   # gestrichener Stahl in jeder Farbe (stadt.js): stahl mit Rostflecken aus der Schicht rost, stahl_neu frisch lackiert
v3=lambda *a:np.array(a,float)
def ein(v):v=np.asarray(v,float);return v/max(1e-9,math.sqrt(v.dot(v)))
def kr3(a,b):a0,a1,a2=a;b0,b1,b2=b;return np.array((a1*b2-a2*b1,a2*b0-a0*b2,a0*b1-a1*b0),float)   # Kreuzprodukt zweier einzelner Vektoren (np.cross ist dafuer sehr langsam)
class F:                                # Rahmen: Ursprung + Achsen u (rechts), v (hoch), w (nach aussen)
    def __init__(s,o,u,v,w=None):s.o=np.array(o,float);s.u=ein(np.array(u,float));s.v=ein(np.array(v,float));s.w=kr3(s.u,s.v) if w is None else ein(np.array(w,float))
    def p(s,u,v,w=0):return s.o+s.u*u+s.v*v+s.w*w
    def ab(s,u,v,w=0):return F(s.p(u,v,w),s.u,s.v,s.w)
    def dreh(s,g):c,n=math.cos(math.radians(g)),math.sin(math.radians(g));return F(s.o,s.u*c+s.w*-n if 0 else s.u*c-s.w*n,s.v)
class Netz:
    def __init__(s):s.P=[];s.N=[];s.UV=[];s.L=[];s.T=[];s.X=[];s.I=[];s.Z=[];s.n=0;s.rng=np.random.default_rng(1);s.off=(0.,0.);s.da=[];s.trocken=0.   # trocken = 1: hier bleibt kein Schnee liegen (Innenraeume, warme Dinge)
    def neu(s,p,r=.1):       # True, wenn hier noch keiner steht (Eckstein, Pfeiler): zwei gleiche Teile ineinander wuerden flimmern
        if any(math.hypot(p[0]-q[0],p[2]-q[2])<r and abs(p[1]-q[1])<1 for q in s.da):return False
        s.da.append(p);return True
    def add(s,P,N,UV,I,layer,tint=(1,1,1),extra=0):
        P=np.asarray(P,float);k=len(P);N=np.asarray(N,float);N=np.broadcast_to(N,(k,3)) if N.ndim==1 else N
        if not np.any(UV):a=ein(kr3((0,1,0) if abs(N[0][1])<.9 else (0,0,1),N[0]));UV=np.c_[P@a,-(P@kr3(N[0],a))]   # ohne Musterkoordinaten wuerfelt die Grafikkarte das Licht aus
        if isinstance(layer,str) and layer in STAHL:extra=STAHL[layer] if np.isscalar(extra) and not extra else extra;layer='rost';UV=np.asarray(UV,float)+((s.n*.6180339)%9,(s.n*.4142135)%9)   # jedes Teil an einer anderen Stelle des Musters
        s.P.append(P);s.N.append(N);s.UV.append(np.asarray(UV,float));s.L.append(np.full(k,ID[layer] if isinstance(layer,str) else layer));s.T.append(np.broadcast_to(np.asarray(tint,float),(k,3)));s.X.append(np.full(k,extra) if np.isscalar(extra) else extra);s.Z.append(np.full(k,float(s.trocken)));s.I.append(np.asarray(I).reshape(-1,3)+s.n);s.n+=k
    def quad(s,a,b,c,d,layer,tint=(1,1,1),uv=None,extra=0,teil=0,off=None): # a unten links, b unten rechts, c oben rechts, d oben links (von aussen)
        a,b,c,d=(q.tolist() if hasattr(q,'tolist') else [float(x) for x in q] for q in (a,b,c,d));ux,uy,uz=b[0]-a[0],b[1]-a[1],b[2]-a[2];vx,vy,vz=d[0]-a[0],d[1]-a[1],d[2]-a[2];nx,ny,nz=uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx;l=math.sqrt(nx*nx+ny*ny+nz*nz)
        if l<=1e-9:px,py,pz=c[0]-b[0],c[1]-b[1],c[2]-b[2];qx,qy,qz=-ux,-uy,-uz;nx,ny,nz=py*qz-pz*qy,pz*qx-px*qz,px*qy-py*qx;l=math.sqrt(nx*nx+ny*ny+nz*nz)
        if l<7e-10:return                      # Flaeche ohne Ausdehnung
        n=np.array((nx/l,ny/l,nz/l));lu=math.sqrt(ux*ux+uy*uy+uz*uz);lv=math.sqrt(vx*vx+vy*vy+vz*vz);ox,oy=s.off if off is None else off
        if uv is None:uv=[(ox,oy),(ox+lu,oy),(ox+lu,oy-lv),(ox,oy-lv)]
        if teil and max(lu,lv)>teil*1.3:
            nu,nv=max(1,round(lu/teil)),max(1,round(lv/teil));P=[];U=[];uv=np.array(uv,float);a,b,c,d=map(np.array,(a,b,c,d))
            for j in range(nv+1):
                for i in range(nu+1):
                    x,y=i/nu,j/nv;g=((1-x)*(1-y),x*(1-y),x*y,(1-x)*y);P.append(a*g[0]+b*g[1]+c*g[2]+d*g[3]);U.append(uv[0]*g[0]+uv[1]*g[1]+uv[2]*g[2]+uv[3]*g[3])
            I=[]
            for j in range(nv):
                for i in range(nu):q=j*(nu+1)+i;I+=[q,q+1,q+nu+2,q,q+nu+2,q+nu+1]
            s.add(P,n,U,I,layer,tint,extra)
        else:s.add([a,b,c,d],n,uv,[0,1,2,0,2,3],layer,tint,extra)
    def flaeche(s,f,poly,layer,tint=(1,1,1),raster=1.1,w=0,off=(0,0),extra=0,quer=False,rueck=False):
        # ebene Flaeche mit Loechern, in Rasterzellen zerlegt (gute Punktdichte fuer eingerechnete Schatten)
        if poly.is_empty:return
        x0,y0,x1,y1=poly.bounds;pp=prep(poly);idx={};P=[];U=[];I=[]
        def pk(x,y):
            k=(round(x*2000),round(y*2000))
            if k not in idx:idx[k]=len(P);P.append(f.p(x,y,w));U.append((off[0]+y,off[1]+x) if quer else (off[0]+x,off[1]-y))
            return idx[k]
        nx,ny=max(1,round((x1-x0)/raster)),max(1,round((y1-y0)/raster));gx=np.linspace(x0,x1,nx+1);gy=np.linspace(y0,y1,ny+1)
        for i in range(nx):
            for j in range(ny):
                z=Box(gx[i],gy[j],gx[i+1],gy[j+1])
                if pp.contains(z):tl=[z]
                elif pp.intersects(z):r=poly.intersection(z);tl=[g for g in (r.geoms if hasattr(r,'geoms') else [r]) if g.geom_type=='Polygon' and g.area>1e-5]
                else:continue
                for g in tl:
                    ri=[np.array(q.coords)[:-1] for q in [g.exterior,*g.interiors]];ve=np.concatenate(ri);en=np.cumsum([len(q) for q in ri]).astype(np.uint32)
                    t=ec.triangulate_float64(ve,en);
                    for a,b,c in t.reshape(-1,3):
                        A,B,C=ve[a],ve[b],ve[c];kr=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
                        if abs(kr)<1e-9:continue
                        q=[pk(*A),pk(*B),pk(*C)] if (kr>0)!=rueck else [pk(*A),pk(*C),pk(*B)]
                        if len(set(q))==3:I+=q
        if I:s.add(P,-f.w if rueck else f.w,U,I,layer,tint,extra)
    def leibung(s,f,poly,w0,w1,layer,tint=(1,1,1),aussen=False,offen=(),teil=1.2): # Seitenflaechen entlang der Umrisse (w0 vorn -> w1 hinten)
        for r in [poly.exterior,*poly.interiors]:
            c=np.array(r.coords);A=sum((c[i,0]*c[i+1,1]-c[i+1,0]*c[i,1]) for i in range(len(c)-1));c=c if A>0 else c[::-1];l=0
            for a,b in zip(c,c[1:]):
                L=math.hypot(*(b-a));
                if L<1e-6:continue
                m=(a+b)/2
                if any(k(m,b-a) for k in offen):l+=L;continue
                p=[f.p(*a,w0),f.p(*b,w0),f.p(*b,w1),f.p(*a,w1)]
                wa=abs(b[0]-a[0])>abs(b[1]-a[1]);d=abs(w1-w0)
                uv=[(a[0],0),(b[0],0),(b[0],d),(a[0],d)] if wa else [(0,-a[1]),(0,-b[1]),(d,-b[1]),(d,-a[1])]
                e=(b-a)/L;soll=(f.u*e[1]-f.v*e[0])*(1 if aussen else -1);n=kr3(p[1]-p[0],p[3]-p[0]) # Umlauf so, dass die Flaeche in die Oeffnung (bzw. nach aussen) zeigt
                q,uv=(p,uv) if n@soll>0 else (p[::-1],uv[::-1])
                s.quad(*q,layer,tint,uv=uv,teil=teil);l+=L
    def kasten(s,f,u0,u1,v0,v1,w0,w1,layer,tint=(1,1,1),fase=0,ohne='',quer=False,teil=0,extra=0):
        # ohne: u U v V w W = Seite weglassen (klein = min, gross = max)
        ox,oy=s.rng.random(2)*7;c=fase if fase>.0085 else 0   # winzige Kanten sieht man nicht, sie kosten aber das Vierfache
        def sei(P,ux,uy):
            P=[f.p(*q) for q in P];a=np.array(ux,float);b=np.array(uy,float);uv=[(ox+a[i],oy-b[i]) for i in range(4)] if not quer else [(ox+b[i],oy-a[i]) for i in range(4)]
            s.quad(*P,layer,tint,uv=uv,teil=teil,extra=extra)
        a0,a1,b0,b1,d0,d1=u0+c,u1-c,v0+c,v1-c,w0+c,w1-c
        if 'W' not in ohne:sei([(a0,b0,w1),(a1,b0,w1),(a1,b1,w1),(a0,b1,w1)],(a0,a1,a1,a0),(b0,b0,b1,b1))
        if 'w' not in ohne:sei([(a1,b0,w0),(a0,b0,w0),(a0,b1,w0),(a1,b1,w0)],(-a1,-a0,-a0,-a1),(b0,b0,b1,b1))
        if 'U' not in ohne:sei([(u1,b0,d1),(u1,b0,d0),(u1,b1,d0),(u1,b1,d1)],(-d1,-d0,-d0,-d1),(b0,b0,b1,b1))
        if 'u' not in ohne:sei([(u0,b0,d0),(u0,b0,d1),(u0,b1,d1),(u0,b1,d0)],(d0,d1,d1,d0),(b0,b0,b1,b1))
        if 'V' not in ohne:sei([(a0,v1,d1),(a1,v1,d1),(a1,v1,d0),(a0,v1,d0)],(a0,a1,a1,a0),(-d1,-d1,-d0,-d0))
        if 'v' not in ohne:sei([(a0,v0,d0),(a1,v0,d0),(a1,v0,d1),(a0,v0,d1)],(a0,a1,a1,a0),(d0,d0,d1,d1))
        if c:
            e=[]
            for vv,bb in ((v1,b1),(v0,b0)):
                for ww,dd in ((w1,d1),(w0,d0)):
                    if ('V' if vv==v1 else 'v') in ohne or ('W' if ww==w1 else 'w') in ohne:continue
                    q=[(a0,bb,ww),(a1,bb,ww),(a1,vv,dd),(a0,vv,dd)];e.append(q if (vv==v1)==(ww==w1) else q[::-1])
            for uu,aa in ((u1,a1),(u0,a0)):
                if ('U' if uu==u1 else 'u') in ohne:continue
                for ww,dd in ((w1,d1),(w0,d0)):
                    if ('W' if ww==w1 else 'w') in ohne:continue
                    q=[(aa,b0,ww),(uu,b0,dd),(uu,b1,dd),(aa,b1,ww)];e.append(q if (uu==u1)==(ww==w1) else q[::-1])
                for vv,bb in ((v1,b1),(v0,b0)):
                    if ('V' if vv==v1 else 'v') in ohne:continue
                    q=[(uu,bb,d1),(uu,bb,d0),(aa,vv,d0),(aa,vv,d1)];e.append(q if (uu==u1)==(vv==v1) else q[::-1])
            for q in e:s.quad(*[f.p(*x) for x in q],layer,np.asarray(tint)*1.06,extra=extra)
            if c>=.02:                             # Ecken schliessen, sonst schaut man durch kleine Loecher
                for uu,aa,su in ((u1,a1,1),(u0,a0,-1)):
                    for vv,bb,sv in ((v1,b1,1),(v0,b0,-1)):
                        for ww,dd,sw in ((w1,d1,1),(w0,d0,-1)):
                            if ('U' if su>0 else 'u') in ohne or ('V' if sv>0 else 'v') in ohne or ('W' if sw>0 else 'w') in ohne:continue
                            q=[f.p(uu,bb,dd),f.p(aa,vv,dd),f.p(aa,bb,ww)];q=q if su*sv*sw>0 else q[::-1];s.add(q,ein(f.u*su+f.v*sv+f.w*sw),[(0,0),(c,0),(0,c)],[0,1,2],layer,np.asarray(tint)*1.06,extra)
    def balken(s,a,b,br,ho,hoch=(0,1,0),layer='balken',tint=None,fase=.012,ohne=''): # Balken von a nach b, Maserung laengs
        a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);d/=max(L,1e-9);h=np.asarray(hoch,float)
        if abs(d@h)>.98:h=v3(1,0,0)
        x=ein(kr3(d,h));y=kr3(x,d);f=F(a,x,d,kr3(x,d));tt=(1,1,1) if tint is None else tint;t=np.asarray(tt)*(1+.16*(s.rng.random()-.5))
        s.kasten(f,-br/2,br/2,0,L,-ho/2,ho/2,layer,t,fase=min(fase,br*.2,ho*.2),ohne=ohne,teil=1.6)
    def dreh(s,o,prof,n,layer,tint=(1,1,1),achse=(0,1,0),von=0.,bis=2*math.pi,umf=None,extra=0,glatt=True,deckel=False,uvs=1.): # Drehkoerper, Profil [(r,h)...] von unten nach oben
        o=np.asarray(o,float);y=ein(np.asarray(achse,float));x=ein(kr3(y,v3(0,0,1)) if abs(y[2])<.9 else kr3(y,v3(1,0,0)));z=kr3(x,y);rm=max(p[0] for p in prof);U=2*math.pi*rm*uvs if umf is None else umf;P=[];N=[];UV=[];I=[];l=0;pr=np.array(prof,float);oy=s.rng.random()*3
        nn=[]
        for i in range(len(pr)):
            a=pr[max(0,i-1)];b=pr[min(len(pr)-1,i+1)];d=b-a;nn.append(ein(np.array([d[1],-d[0]])))
        m=n+1;reihen=[(i,nn[i]) for i in range(len(pr))] if glatt else sum([[(i,None),(i+1,None)] for i in range(len(pr)-1)],[])
        ls=[0]
        for i in range(1,len(pr)):ls.append(ls[-1]+math.hypot(*(pr[i]-pr[i-1])))
        for k,(i,q) in enumerate(reihen):
            if q is None:j=i if k%2==0 else i-1;d=pr[j+1]-pr[j];q=ein(np.array([d[1],-d[0]]))
            for j in range(m):
                t=von+(bis-von)*j/n;c=x*math.cos(t)+z*math.sin(t);P.append(o+c*pr[i][0]+y*pr[i][1]);N.append(ein(c*q[0]+y*q[1]));UV.append((U*j/n*(bis-von)/(2*math.pi),oy-ls[i]))
        for k in range(len(reihen)-1):
            if not glatt and k%2:continue
            for j in range(n):a=k*m+j;I+=[a,a+m,a+1,a+1,a+m,a+m+1]
        s.add(P,N,UV,I,layer,tint,extra)
        if deckel:
            r,h=prof[-1];c=o+y*h;q=[c+(x*math.cos(t)+z*math.sin(t))*r for t in np.linspace(von,bis,n,endpoint=False)];s.add(q+[c],y,[(p@x,p@z) for p in q]+[(c@x,c@z)],sum([[n,(i+1)%n,i] for i in range(n)],[]),layer,tint,extra)
    def rohr(s,pkt,r,layer,tint=(1,1,1),n=8,uvs=1.,extra=0):      # rundes Rohr/Seil entlang von Punkten
        pkt=[np.asarray(p,float) for p in pkt];P=[];N=[];UV=[];I=[];l=0;up=v3(0,1,0)
        for i,p in enumerate(pkt):
            d=ein(pkt[min(i+1,len(pkt)-1)]-pkt[max(i-1,0)]);x=kr3(d,up) if i==0 else xa-d*float(xa@d);x=ein(x if np.linalg.norm(x)>.05 else kr3(d,v3(1,0,0)) if abs(d[0])<.9 else kr3(d,up));xa=x;y=kr3(x,d);rr=r[i] if hasattr(r,'__len__') else r   # Querachse mitfuehren, sonst verdreht sich ein fast senkrechtes Rohr
            if i:l+=np.linalg.norm(p-pkt[i-1])
            for j in range(n+1):t=2*math.pi*j/n;c=x*math.cos(t)+y*math.sin(t);P.append(p+c*rr);N.append(c);UV.append((2*math.pi*rr*j/n*uvs,-l))
        for i in range(len(pkt)-1):
            for j in range(n):a=i*(n+1)+j;I+=[a,a+n+1,a+1,a+1,a+n+1,a+n+2]
        s.add(P,N,UV,I,layer,tint,extra)
    def daten(s):
        return dict(P=np.concatenate(s.P).astype(np.float32),N=np.concatenate(s.N).astype(np.float32),UV=np.concatenate(s.UV).astype(np.float32),L=np.concatenate(s.L).astype(np.uint8),T=np.concatenate(s.T).astype(np.float32),X=np.concatenate(s.X).astype(np.uint8),Z=np.concatenate(s.Z).astype(np.float32),I=np.concatenate(s.I).astype(np.uint32))
def bogen(u,v0,b,h,stich=None,n=8):    # Oeffnung mit Segment- oder Rundbogen: Mitte u, Unterkante v0, Breite b, Gesamthoehe h
    if not stich:return Polygon([(u-b/2,v0),(u+b/2,v0),(u+b/2,v0+h),(u-b/2,v0+h)])
    r=(b*b/4+stich*stich)/(2*stich);k=v0+h-r;w=math.asin(min(1,b/2/r));w=w if stich<=b/2+1e-6 else math.pi-w
    return Polygon([(u-b/2,v0),(u+b/2,v0)]+[(u+math.sin(t)*r,k+math.cos(t)*r) for t in np.linspace(w,-w,n+1)])
