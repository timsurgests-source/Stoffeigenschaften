# Die grosse Landform: gilt im Dorf (gelaende.py) und in der Ferne (fern.py) gleich, darum passt am Kartenrand alles zusammen.
# Lavafelder, Vulkan und Schneeberge im Norden, runde Berge im Osten und Westen, im Sueden faellt das Land zum Meer ab
import numpy as np
from scipy.ndimage import gaussian_filter1d
from plan import *
H=128.                                         # halbe Kartenbreite
def ss(a,b,v):t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
# Rauschen aus wenigen Sinuswellen. Feld = Raster (schnell) oder einzelne Punkte
class Feld:
    def __init__(s,x,z,raster=False):s.r=raster;s.ax,s.az=(np.asarray(x,float),np.asarray(z,float));s.x,s.z=np.meshgrid(s.ax,s.az) if raster else (s.ax,s.az)
    def w(s,w,k,n=14):                          # Wellenlaenge w, Nummer k
        q=np.random.default_rng(k);L=[]
        for i in range(n):a=q.random()*6.283;f=6.283/w*q.uniform(.6,2.2);L.append((np.cos(a)*f,np.sin(a)*f,q.random()*6.283,1/(.6+f*w/6.283)/3.2))
        A,B,C,D=np.array(L).T
        if s.r:u=np.outer(s.ax,A)+C;v=np.outer(s.az,B);return (np.cos(v)*D)@np.sin(u).T+(np.sin(v)*D)@np.cos(u).T
        return sum(np.sin(s.x*a+s.z*b+c)*d for a,b,c,d in L)
def kamm(f,w,k,n=3):                            # Gratrauschen: scharfe Bergruecken
    s=0;a=1.;g_=0
    for i in range(n):v=1.10-np.sqrt(f.w(w/2**i,k+i,9)**2*1.7+.045);s=s+np.clip(v,0,1)**1.2*a;g_+=a;a*=.36
    return s/g_
def kueste(x):return 330+46*np.sin(x/170+.5)+22*np.sin(x/61)+np.clip((np.abs(x-20)-330)/320,0,1.6)**2*230        # z der Uferlinie: eine weite Bucht zwischen zwei Landzungen
_q=np.arange(-2200,2201.);_y=gaussian_filter1d(np.interp(_q,[-2200,-900,-400,-135,-75,-20,40,75,100,128,200,262,302,324,330,360,520,2200],[60,40,20,14.6,12.6,10.2,9.4,8.9,8.,6.3,1.2,-5.,-10.6,-13.2,-14.,-16.,-24.,-26.]),9.)
_str=None
def strassen_fern(x,z):                         # die Landstrasse hinter der Karte: Abstand und Hoehe (nur in ihrer Naehe gerechnet). Ihre Hoehe folgt dem Land, geglaettet wie bei einer echten Strasse
    global _str
    if _str is None:
        _str=[]
        for L in STRASSE_FERN:
            L=np.array(kurve(L,10))[:,:2];l=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];y=landform(Feld(L[:,0],L[:,1]))[0];g=[np.average(y,weights=np.exp(-((l-a)/34)**2)) for a in l];y0=STRASSE_FERN[len(_str)][0][2];w=ss(0,70,l);_str.append(np.column_stack([L,y0*(1-w)+np.array(g)*w]))
    d=np.full(np.shape(x),1e4);y=np.zeros(np.shape(x))
    for L in _str:
        m=(x>L[:,0].min()-26)&(x<L[:,0].max()+26)&(z>L[:,1].min()-26)&(z<L[:,1].max()+26)
        if not np.any(m):continue
        u,v=x[m],z[m];e0=np.full(u.shape,1e4);h0=np.zeros(u.shape)
        for (ax,az,ay),(bx,bz,b_) in zip(L,L[1:]):vx,vz=bx-ax,bz-az;t=np.clip(((u-ax)*vx+(v-az)*vz)/(vx*vx+vz*vz),0,1);e=np.hypot(u-ax-t*vx,v-az-t*vz);n=e<e0;e0=np.where(n,e,e0);h0=np.where(n,mix(ay,b_,t),h0)
        d[m]=e0;y[m]=h0
    return d,y
def vulkan_r(f):dx,dz=f.x-VULKAN[0],f.z-VULKAN[1];r=np.hypot(dx,dz);a=np.arctan2(dz,dx);return r/(1+.045*np.sin(3*a+1.1)+.030*np.sin(5*a+.4)),a
def vulkan_y(f):                                # Hoehe des Vulkans ueber dem Land: Krater, gleichmaessiger Kegel, unten auslaufend; Rinnen laufen vom Krater weg
    r,a=vulkan_r(f);ho,rk=VULKAN[2]-22,VULKAN[3];s=np.clip(r-rk,0,None);st,s1=.80,118.;re=ho-st*s1;y=np.where(s<s1,ho-st*s,re*np.exp(-np.clip(s-s1,0,None)*st/re))
    rin=sum(np.sin(a*k+p+np.sin(s/61+p)*.5)*g for k,p,g in ((9,.3,.5),(17,1.9,.34),(29,4.,.2),(43,2.2,.12)));y=y+rin*9.*ss(4,70,s)*ss(300,90,s)+ss(0,26,s)*ss(200,40,s)*f.w(38,41)*3.2
    y=y+(2.6*np.sin(a*2+.8)+2.2*np.sin(a*5+2.)+1.4*np.sin(a*11))*np.exp(-np.abs(r-rk)/13);y=np.where(r<rk,y-15*np.clip(1-(r/rk)**2,0,1)**.7,y);b=np.exp(-((np.angle(np.exp(1j*(a-np.radians(102))))/.34)**2));return y-b*9*ss(-16,0,r-rk)*ss(46,4,r-rk)        # Scharte, aus der die Lava laeuft
def massiv(f):                                  # Schneeberge: mehrere spitze Gipfel, dazwischen Grate
    p=5.;q=sum(np.maximum(h*np.exp(-np.hypot(f.x-x+22*f.w(190,51),f.z-z+22*f.w(190,52))/b),1e-3)**p for x,z,h,b in GIPFEL)**(1/p);k=kamm(f,330,21,4);return q*mix(1,.50+.86*k,ss(12,70,q))+ss(40,120,q)*9*f.w(70,31)
def landform(f):                                 # alles ausser der Strasse
    x,z=f.x,f.z;r=np.hypot(x,z);zk=z-(kueste(x)-330)*ss(90,330,z);y=np.interp(zk,_q,_y)+1.0*ss(36,130,x)*ss(150,60,z)-.9*ss(-40,-75,x)*ss(-45,-20,z)*ss(130,60,z)
    y=y+ss(150,420,r)*ss(-2,8,y)*(5.5*f.w(250,9)+2.2*f.w(90,10))
    for a,b,h_,bx,bz in HUEGEL:y=y+h_*np.exp(-((x-a)/bx)**2-((z-b)/bz)**2)*(1+.24*ss(150,420,r)*(f.w(210,int(a)%97+60)+.42*f.w(86,int(b)%89+160)))
    # Landzunge draussen im Meer, darauf der Salzhafen
    sx,sz=SALZHAFEN;t=np.clip((x-sx)/620,0,1);d=np.hypot(x-sx-t*620,z-sz+t*190);y=np.maximum(y,Y_MEER-12+ss(150,30,d+9*f.w(120,71))*(22+30*ss(.25,.9,t)))
    y=y+vulkan_y(f);m=massiv(f);return y+m*ss(0,16,m),m
def land(f):
    y,m=landform(f);d,ys=strassen_fern(f.x,f.z);ue=ss(0,20,np.maximum(np.abs(f.x),np.abs(f.z))-H+12);return mix(y,ys,ss(24,4.2,d)*ue),m
