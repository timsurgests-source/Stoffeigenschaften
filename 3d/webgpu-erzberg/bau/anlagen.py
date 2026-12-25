# Kleine Bauwerke: Laternen, Baenke, Saecke, Seile, Marktstaende, Karren, Windrad, Trockenmauer
from netz import *
from haeuser import *
SEIL=(.74,.60,.40)
SITZE=[]                                                    # Spitzen und Firste: Sitzplaetze fuer Dohlen
def laterne(M,x,y,z,arm=None,h=3.5):   # arm = Richtung der Wandlaterne; h unter 1 = kurzer Fuss auf einem Pfeiler
    g=(.32,.34,.37)
    if arm is None and h<1:M.dreh((x,y,z),[(.17,0),(.17,.05),(.06,.12),(.045,h-.12),(.11,h-.04),(.13,h)],10,'eisen',g);o=v3(x,y+h,z)
    elif arm is None:
        M.dreh((x,y,z),[(.24,0),(.24,.12),(.17,.2),(.13,.55),(.16,.6),(.075,.72),(.055,1.6),(.075,1.66),(.05,1.75),(.042,h-.35),(.07,h-.3),(.05,h-.22),(.11,h-.05),(.13,h)],12,'eisen',g)
        for s in (-1,1):M.rohr([(x,y+h-.55,z+s*.03),(x,y+h-.5,z+s*.42)],.022,'eisen',g,n=6)
        o=v3(x,y+h,z)
    else:
        w=np.array(arm,float);b=v3(x,y,z);M.rohr([b,b+w*.35+v3(0,.18,0),b+w*.75+v3(0,.16,0),b+w*.85+v3(0,.02,0)],.02,'eisen',g,n=6);M.dreh(b,[(.09,0),(.09,.03)],8,'eisen',g,achse=w);o=b+w*.85+v3(0,-.66,0)
    # sechseckiger Laternenkopf
    n=6;r0,r1,H=.15,.235,.46;pt=lambda r,k,yy:o+v3(math.cos(k*math.pi/3)*r,yy,math.sin(k*math.pi/3)*r)
    for k in range(n):
        a,b,c,d=pt(r0,k+1,.03),pt(r0,k,.03),pt(r1,k,H),pt(r1,k+1,H);M.quad(a,b,c,d,'putz',(1.2,1.05,.8),extra=LAMPE);M.rohr([pt(r0+.008,k,.0),pt(r1+.008,k,H+.01)],.013,'eisen',g,n=4)
        M.quad(pt(r1+.04,k+1,H),pt(r1+.04,k,H),pt(.07,k,H+.2),pt(.07,k+1,H+.2),'kupfer',(.55,.6,.6))
    M.dreh(o,[(.13,-.02),(.17,.0),(.17,.03),(.0,.03)],6,'eisen',g);M.dreh(o+v3(0,H+.19,0),[(.075,0),(.085,.05),(.03,.1),(.045,.16),(0,.22)],8,'eisen',g)
    return [round(float(q),3) for q in o+v3(0,.24,0)]
def windpumpe(M,x,y,z):
    h=5.2;t=(.9,.85,.78)
    for a in range(4):t_=math.pi/4+a*math.pi/2;M.balken((x+math.cos(t_)*1.25,y-.2,z+math.sin(t_)*1.25),(x+math.cos(t_)*.32,y+h,z+math.sin(t_)*.32),.16,.16,tint=t)
    for hh in (1.2,2.8,4.3):
        q=1.25-(1.25-.32)*hh/h;p=[(x+math.cos(math.pi/4+a*math.pi/2)*q,y+hh,z+math.sin(math.pi/4+a*math.pi/2)*q) for a in range(5)]
        for a,b in zip(p,p[1:]):M.balken(a,b,.09,.1,tint=t)
    M.kasten(F((x-.42,y+h,z-.42),(0,0,1),(0,1,0)),0,.84,0,.72,-1.5,.35,'planken',(.95,.88,.8),fase=.02);M.balken((x-.4,y+h+.36,z),(x-1.15,y+h+.36,z),.12,.12,tint=t);g=F((x+1.0,y+h+.1,z-.02),(1,0,0),(0,1,0));M.kasten(g,0,1.5,0,.61,-.02,.02,'lack',ROT)
    return [x-1.0,y+h+.36,z]
def rotor(M):                           # Fluegelrad der Pumpe, Achse = x, im Ursprung
    for k in range(8):
        a=2*math.pi*k/8;d=v3(0,math.cos(a),math.sin(a));q=v3(0,-math.sin(a),math.cos(a));M.balken(d*.05,d*2.15,.05,.06,hoch=(1,0,0),tint=(.8,.75,.7));n=ein(q+v3(.45,0,0))
        p=[d*.7+n*.03,d*2.1+n*.03,d*2.1+n*.52,d*.7+n*.34]
        for z in (p,p[::-1]):M.quad(*z,'lack',WEISS)
    M.dreh((-.12,0,0),[(0,0),(.13,.02),(.13,.2),(0,.26)],10,'eisen',(.5,.5,.55),achse=(1,0,0))
def bank_(M,x,y,z,g):
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0))
    for s in (-.8,.8):M.kasten(f,s-.05,s+.05,0,.42,-.42,0,'eisen',(.4,.42,.45),fase=.01);M.balken(f.p(s,.4,-.40),f.p(s,.92,-.52),.06,.05,layer='eisen',tint=(.4,.42,.45))
    for w in (-.06,-.2,-.34):M.balken(f.p(-1,.44,w),f.p(1,.44,w),.12,.04,tint=(1.1,1,.9))
    for h,w in ((.62,-.46),(.8,-.50)):M.balken(f.p(-1,h,w),f.p(1,h,w),.04,.12,tint=(1.1,1,.9))
def sack(M,x,y,z,g,l=.78,b=.46,h=.26,ton=(1.,.84,.60)):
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
    M.add(P,nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9),U,t.ravel(),'putz_alt',ton)
def tauwerk(M,x,y,z,r=.36,w=4):
    p=[];
    for i in range(int(w*22)):t=i/22*2*math.pi;k=i/(w*22);p.append((x+math.cos(t)*(r-.05*math.sin(k*9)),y+.03+k*w*.055,z+math.sin(t)*(r-.05*math.sin(k*9))))
    M.rohr(p,.028,'putz',SEIL,n=6)
def marktstand(M,x,y,z,g,farbe,waren=None):   # waren(M,f): eigene Auslage statt der Koerbe
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));b,t=2.6,1.5
    for u in (0,b):
        for w,h in ((0,2.25),(-t,2.6)):M.balken(f.p(u,0,w),f.p(u,h,w),.08,.08)
    M.kasten(f,-.05,b+.05,.82,.88,-t+.35,.12,'planken_grau',(1.1,1.05,1),fase=.008,quer=True);M.kasten(f,0,b,.1,.82,-.02,.02,'planken_grau',(.9,.85,.8));n=10
    for i in range(n):
        a,c=b*1.12*i/n-.06*b,b*1.12*(i+1)/n-.06*b;t_=farbe if i%2 else (1.55,1.5,1.4);sa=lambda q:-.06*math.sin(math.pi*q)
        for q in range(4):
            p0,p1=q/4,(q+1)/4;H=lambda k:2.68-.55*k+sa(k);W=lambda k:-t-.1+(t+.65)*k;P=[f.p(a,H(p1),W(p1)),f.p(c,H(p1),W(p1)),f.p(c,H(p0),W(p0)),f.p(a,H(p0),W(p0))];M.quad(*P,'putz',np.array(t_)*.8);M.quad(*P[::-1],'putz',np.array(t_)*.5)
        P=[f.p(a,1.9,.55),f.p((a+c)/2,1.84,.55),f.p(c,1.9,.55),f.p(c,2.13,.55),f.p(a,2.13,.55)];M.add(P,f.w,[(0,0)]*5,[0,1,2,0,2,3,0,3,4],'putz',np.array(t_)*.8);M.add(P,-f.w,[(0,0)]*5,[0,2,1,0,3,2,0,4,3],'putz',np.array(t_)*.5)
    if waren:waren(M,f);return f
    for i in range(7):c=f.p(.25+i*.35,.88,-.25);M.dreh(c,[(.13,0),(.155,.12),(.14,.13),(0,.10+.10)],10,'putz_alt' if i%2 else 'balken',(1.1,.95,.75))
def karre(M,x,y,z,g):
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));t=(1.05,.95,.85)
    M.kasten(f,-.9,.9,.62,.68,-1.0,0,'planken_grau',t,quer=True)
    for w in (-1.0,0):M.kasten(f,-.9,.9,.68,1.0,w-.02,w+.02,'planken_grau',t,quer=True)
    M.kasten(f,-.92,-.88,.68,1.0,-1.0,0,'planken_grau',t)
    for w in (-.2,-.8):M.balken(f.p(-.9,.58,w),f.p(2.1,.52,w),.07,.08)
    for w in (-1.12,.12):
        c=f.p(-.05,.5,w);ax=f.w;M.dreh(c-ax*.035,[(.42,0),(.5,0),(.5,.07),(.42,.07),(.42,0)],20,'balken',(.8,.75,.7),achse=ax,glatt=False);M.dreh(c-ax*.04,[(.508,0),(.508,.08)],20,'eisen',(.6,.6,.6),achse=ax);M.dreh(c-ax*.07,[(0,0),(.07,0),(.07,.14),(0,.14)],8,'balken',achse=ax)
        for k in range(8):a=2*math.pi*k/8;d=f.u*math.cos(a)+f.v*math.sin(a);M.balken(c+d*.05,c+d*.44,.045,.045,hoch=ax,tint=(.85,.8,.75))
    for i in range(3):sack(M,*(f.p(-.55+i*.5,.68,-.5)),math.radians(90-g)+math.pi/2+.1*i)
def mauer(M,pkt,h=.85,d=.42):          # Feldsteinmauer entlang von Punkten, folgt dem Boden
    r=M.rng
    for a,b in zip(pkt,pkt[1:]):
        a=np.asarray(a,float);b=np.asarray(b,float);u=b-a;u[1]=0;L=np.linalg.norm(u);n=max(1,round(L/1.1));f=F(a,u,(0,1,0))
        for i in range(n):
            y0,y1=(a[1]+(b[1]-a[1])*(i+k)/n-a[1] for k in (0,1));u0,u1=L*i/n,L*(i+1)/n;hh=h*(1+.0*r.random());w=d/2
            q=lambda uu,vv,ww:f.p(uu,vv,ww);k0,k1=h+.05*math.sin(i*2.1),h+.05*math.sin((i+1)*2.1);o0,o1=y0+k0,y1+k1
            M.quad(q(u0,y0-.35,w),q(u1,y1-.35,w),q(u1,o1,w*.8),q(u0,o0,w*.8),'bruch',uv=[(u0,.35),(u1,.35),(u1,-k1),(u0,-k0)]);M.quad(q(u1,y1-.35,-w),q(u0,y0-.35,-w),q(u0,o0,-w*.8),q(u1,o1,-w*.8),'bruch',uv=[(-u1,.35),(-u0,.35),(-u0,-k0),(-u1,-k1)])
            M.quad(q(u0,o0,w*.8),q(u1,o1,w*.8),q(u1,o1,-w*.8),q(u0,o0,-w*.8),'bruch',(.95,1.02,.9),uv=[(u0,0),(u1,0),(u1,-d),(u0,-d)])
