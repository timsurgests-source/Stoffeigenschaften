# Farben und stehende Ziegel ueber Oeffnungen
from netz import *
from shapely.ops import unary_union
WEISS=(1.75,1.72,1.62);GRUEN=(.34,.55,.42);BLAU=(.30,.48,.68)
def bogenring(M,f,u,v0,b,h,stich,layer,tint,breite=.24,vor=.022): # stehende Ziegel ueber der Oeffnung
    r=(b*b/4+stich*stich)/(2*stich);k=v0+h-r;w=math.asin(min(1,b/2/r));w=w if stich<=b/2+1e-6 else math.pi-w;n=max(5,round(2*w*r/.28))
    P=[];U=[];I=[]
    for i in range(n+1):
        t=-w+2*w*i/n
        for q,rr in enumerate((r,r+breite)):P.append(f.p(u+math.sin(t)*rr,k+math.cos(t)*rr,vor));U.append((q*breite,t*(r+breite/2)))
        if i<n:a=2*i;I+=[a,a+2,a+3,a,a+3,a+1]
    M.add(P,f.w,U,I,layer,tint)
    for i in range(n):
        t0,t1=-w+2*w*i/n,-w+2*w*(i+1)/n;R=r+breite;q=lambda t,ww,R=R:f.p(u+math.sin(t)*R,k+math.cos(t)*R,ww);M.quad(q(t0,vor),q(t1,vor),q(t1,0),q(t0,0),layer,tint)
