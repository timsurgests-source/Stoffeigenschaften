# Kleinkram: Salzhaufen, Saecke
from netz import *
from haeuser import *
STEIN=(1.0,.98,.95)
def salzhaufen(M,x,y,z,r,h):
    q=M.rng;n=22;P=[];N=[];U=[];I=[];rings=7;ph=q.random(6)*6.28
    for j in range(rings+1):
        t=j/rings
        for i in range(n):a=2*math.pi*i/n;w=1+.10*math.sin(2*a+ph[0])+.06*math.sin(5*a+ph[1]);rr=r*(1-t)*w;hh=h*(1-(1-t)**1.25)*(1 if t<1 else .97)-(.05 if j==0 else 0);P.append((x+math.cos(a)*rr,y+hh+.03*math.sin(3*a+ph[2]+j),z+math.sin(a)*rr));U.append((math.cos(a)*rr,math.sin(a)*rr))
    for j in range(rings):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;I+=[a,a+n,b,b,a+n,b+n]
    P=np.array(P);t=np.array(I).reshape(-1,3);fn=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);nn=np.zeros_like(P)
    for k in range(3):np.add.at(nn,t[:,k],fn)
    M.add(P,nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9),U,I,'putz',(1.12,1.12,1.13))
def sack(M,x,y,z,g,l=.78,b=.46,h=.26):
    r=M.rng;n,m=12,7;c,s=math.cos(g),math.sin(g);P=[];U=[];I=[];ph=r.random(4)*6
    for j in range(m+1):
        t=math.pi*j/m
        for i in range(n):
            a=2*math.pi*i/n;q=lambda v,e:math.copysign(abs(v)**e,v);X=q(math.cos(t),.55)*l/2*(-1);R=max(.10,abs(math.sin(t))**.5);Y=q(math.sin(a),.72)*h/2*R*(1.06 if math.sin(a)<0 else 1);Z=q(math.cos(a),.72)*b/2*R;k=1+.05*math.sin(3*a+ph[0]+2*t)
            P.append((x+(X*c-Z*k*s),y+h/2+max(-h/2,Y*k),z+(X*s+Z*k*c)));U.append((i/n*1.2,X))
    for j in range(m):
        for i in range(n):a=j*n+i;b_=j*n+(i+1)%n;I+=[a,b_,a+n,b_,b_+n,a+n]
    P=np.array(P);t=np.array(I).reshape(-1,3);fn=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]);mi=P.mean(0)
    if (fn*(P[t[:,0]]-mi)).sum()<0:t=t[:,::-1];fn=-fn
    nn=np.zeros_like(P)
    for k in range(3):np.add.at(nn,t[:,k],fn)
    M.add(P,nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9),U,t.ravel(),'putz',(1.25,1.0,.70))
