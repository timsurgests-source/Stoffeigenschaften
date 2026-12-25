# Bauwerke: Kai, Alter Kran, Leuchtturm, Gradierwerk, Salzgaerten, Laternen und Kleinkram
from netz import *
from haeuser import *
STEIN=(1.0,.98,.95);HOLZ=(.85,.8,.75)
def kai(M,KAI,z0,z1):
    r=M.rng;f=F((0,0,z0),(0,0,1),(0,1,0));L=z1-z0
    M.flaeche(f,Box(0,-4.4,L,KAI-.30),'quader',(.80,.80,.78),raster=1.3,off=(0,.4))
    x=0
    while x<L-.05:l=min(L-x,r.uniform(1.25,1.95));l=L-x if L-x-l<.6 else l;d=r.uniform(-.012,.012);M.kasten(f,x+.008,x+l-.008,KAI-.33,KAI+.055+d,-.62,.11+d,'quader',np.array(STEIN)*r.uniform(.84,1.10),fase=.028,ohne='',teil=1.);x+=l
    for z in np.arange(2,L,3.6):
        if abs(z+z0-10)<2.6:continue
        h=r.uniform(-.05,.1);M.dreh(f.p(z,-3.2,.24),[(.15,0),(.145,KAI+3.1+h),(.12,KAI+3.17+h),(0,KAI+3.17+h)],10,'balken',(.62,.58,.52),umf=.9)
        for y in (.2,1.2):M.dreh(f.p(z,y,.24),[(.158,0),(.158,.06)],10,'eisen',(.6,.55,.5))
    for z in np.arange(6.5,L,9.2): # Eisenringe
        M.rohr([f.p(z+math.sin(t)*.13,1.0-.13-math.cos(t)*.13,.05+.05*math.cos(t)) for t in np.linspace(0,2*math.pi,15)],.018,'eisen',(.6,.55,.5),n=6)
    g=F((0,0,z1),(1,0,0),(0,1,0));M.flaeche(g,Box(0,-1.5,17,KAI-.3),'quader',(.85,.84,.8),raster=1.4)
    x=0
    while x<16.9:l=min(17-x,r.uniform(1.3,1.9));M.kasten(g,x+.008,x+l-.008,KAI-.33,KAI+.05,-.5,.08,'quader',np.array(STEIN)*r.uniform(.86,1.08),fase=.028,teil=1.);x+=l
def poller(M,x,y,z):
    M.dreh((x,y,z),[(.27,0),(.27,.05),(.16,.09),(.145,.42),(.17,.5),(.235,.54),(.235,.62),(.17,.69),(0,.72)],16,'eisen',(.42,.42,.46))
def laterne(M,x,y,z,arm=None):
    g=(.32,.34,.37);h=3.5
    if arm is None:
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
def kran(M,x,z,y):
    n=14;c=v3(x,y,z);R=2.95;H=5.0;M.dreh(c,[(R+.28,-.3),(R+.28,.38),(R+.12,.5)],n,'feldstein',(1,1,1),glatt=False);M.dreh(c,[(R,.45),(R*.97,H)],n,'planken',(.92,.78,.68),glatt=False,umf=2*math.pi*R)
    for i in range(n):t=2*math.pi*i/n;p=lambda r,h:c+v3(math.sin(t+.0)*0+math.cos(t)*r,h,math.sin(t)*r);M.balken(p(R+.02,.45),p(R*.97+.02,H),.16,.12,hoch=ein(v3(math.cos(t),0,math.sin(t))),tint=(.6,.52,.46))
    for h in (.62,2.6,H-.1):M.dreh(c,[(R+.09-h*.012,h-.09),(R+.09-h*.012,h+.09)],n,'balken',(.6,.52,.46),glatt=False)
    # Tuer nach Osten
    f=F(c+v3(R*.985,.45,.66),(0,0,-1),(0,1,0));f=F(c+v3(R*.99+.05,.45,.6),(0,0,-1),(0,1,0));M.kasten(f,0,1.2,0,2.1,-.1,.05,'planken',(.7,.6,.55),fase=.01);
    for i,h in ((3,3.3),(7,3.3),(10,3.3),(0,3.4)):
        t=2*math.pi*(i+.5)/n;w=v3(math.cos(t),0,math.sin(t));u=np.cross(v3(0,1,0),w);g=F(c+w*(R*math.cos(math.pi/n)*.985+.0),u,(0,1,0));fenster(M,g,0,h-.35,.62,.7,tiefe=-.03,spr=(2,2),bank=None,farbe=(.8,.7,.6))
    D=[(R+.62,H-.28),(R+.55,H-.05),(R*.62,H+1.5),(1.5,H+2.35),(1.42,H+2.75)];M.dreh(c,D,n,'kupfer',(1,1,1),glatt=False,umf=20);M.dreh(c,[(R-.1,H-.3),(R+.62,H-.28)],n,'planken',(.6,.55,.5),glatt=False)
    for i in range(n):t=2*math.pi*i/n;M.rohr([c+v3(math.cos(t)*r,h+.02,math.sin(t)*r) for r,h in D[:4]],.035,'kupfer',(.85,.9,.9),n=5)
    # Drehhaube mit Ausleger
    d=ein(v3(-1,0,.12));q=np.cross(d,v3(0,1,0));o=c+v3(0,H+2.7,0);P=lambda a,h,s=0:o+d*a+v3(0,h,0)+q*s
    M.dreh(o,[(1.35,0),(1.3,1.5)],10,'planken',(.9,.78,.68),glatt=False);M.dreh(o,[(1.62,1.4),(.9,2.1),(.1,3.0),(.05,3.3),(0,3.3)],10,'kupfer',glatt=False,umf=9)
    for s in (-.42,.42):
        k=[P(-2.3,.95,s),P(-.5,1.25,s),P(2.2,1.95,s),P(5.0,2.85,s),P(8.3,3.75,s)]
        for a,b in zip(k,k[1:]):M.balken(a,b,.26,.34,tint=(.95,.85,.78))
        M.balken(P(1.25,.1,s),P(4.3,2.5,s),.2,.24,tint=(.85,.78,.7));M.balken(P(-2.2,1.0,s),P(-1.2,.2,s),.18,.2,tint=(.85,.78,.7))
    for a,h in ((-2.2,.95),(2.2,1.95),(5.0,2.85),(8.1,3.68)):M.balken(P(a,h,-.55),P(a,h,.55),.2,.2,tint=(.8,.72,.65))
    M.dreh(P(8.05,3.55,-.16),[(.05,0),(.34,0),(.34,.05),(.27,.10),(.27,.22),(.34,.27),(.34,.32),(.05,.32)],18,'eisen',(.6,.55,.5),achse=q);M.dreh(P(-2.05,.85,-.7),[(.1,0),(.24,.0),(.24,.06),(.16,.08),(.16,1.3),(.24,1.32),(.24,1.4),(.1,1.4)],12,'balken',achse=q)
    e=P(8.38,3.5);h=v3(e[0],y+1.55,e[2]);M.rohr([P(-2.0,1.05),P(3,2.62),P(8.05,3.92),P(8.32,3.82),e,h],.028,'balken',(1.7,1.45,1.05),n=6);M.rohr([h,h+v3(0,-.12,0),h+v3(.09,-.22,0),h+v3(.05,-.34,0),h+v3(-.07,-.33,0),h+v3(-.1,-.24,0)],.026,'eisen',(.5,.5,.55),n=6)
    return [float(q) for q in h+v3(0,-.34,0)]
def leuchtturm(M,x,z,y):
    c=v3(x,y,z);n=28;H=17.;r=lambda h:2.95-1.0*(h/H)**.8;B=[(0,3.4,WEISS),(3.4,6.8,(1.35,.24,.18)),(6.8,10.2,WEISS),(10.2,13.6,(1.35,.24,.18)),(13.6,H,WEISS)]
    M.dreh(c,[(3.5,-1.2),(3.45,.35),(3.2,.5),(3.0,.5)],n,'feldstein',(1.1,1.1,1.08))
    for a,b,t in B:M.dreh(c,[(r(h),h) for h in np.linspace(a,b,5)],n,'putz',np.array(t)*(.62 if t==WEISS else .75),umf=16)
    M.dreh(c,[(r(H),H-.6),(r(H)+.25,H-.3),(2.95,H),(2.95,H+.18),(1.4,H+.18)],n,'quader',(1.2,1.18,1.12))
    for i in range(18):
        t=2*math.pi*i/18;p=lambda R,h:c+v3(math.cos(t)*R,h,math.sin(t)*R);M.rohr([p(2.82,H+.15),p(2.82,H+1.2)],.025,'eisen',(.4,.4,.45),n=5)
    for h in (.55,.88,1.2):M.rohr([c+v3(math.cos(t)*2.82,H+h,math.sin(t)*2.82) for t in np.linspace(0,2*math.pi,37)],.02 if h<1 else .032,'eisen',(.4,.4,.45),n=5)
    M.dreh(c,[(1.62,H+.15),(1.62,H+.85)],12,'putz',(1.0,.98,.92),glatt=False);M.dreh(c,[(1.5,H+.85),(1.5,H+3.0)],12,'putz',(.05,.06,.07),glatt=False,extra=GLAS+8)
    for i in range(12):t=2*math.pi*i/12;p=lambda R,h:c+v3(math.cos(t)*R,h,math.sin(t)*R);M.rohr([p(1.54,H+.8),p(1.54,H+3.05)],.035,'eisen',(.35,.36,.4),n=5)
    for h in (1.55,2.3):M.dreh(c,[(1.545,H+h-.02),(1.545,H+h+.02)],12,'eisen',(.35,.36,.4),glatt=False)
    M.dreh(c,[(1.85,H+2.98),(1.8,H+3.1),(1.62,H+3.45),(1.1,H+4.0),(.5,H+4.35),(.22,H+4.5),(.22,H+4.75),(.34,H+4.95),(.22,H+5.15),(.05,H+5.3),(.04,H+6.6),(0,H+6.6)],20,'kupfer',(.8,.9,.9))
    M.dreh(c,[(.3,H+.9),(.55,H+1.3),(.62,H+1.9),(.55,H+2.5),(.3,H+2.8),(0,H+2.8)],14,'putz',(1.3,1.2,.9),extra=LAMPE)
    g=F(c+v3(2.92,.0,.6),(0,0,-1),(0,1,0));f=F(c+v3(2.98,0,0),(0,0,-1),(0,1,0));o=bogen(0,.5,1.1,2.3,.55);M.kasten(f,-.85,.85,-.2,3.2,-1,.08,'quader',(1.15,1.12,1.05),fase=.04,ohne='w');M.flaeche(f,o,'lack',BLAU,w=.09,raster=1.5);M.leibung(f,o,.09,.0,'quader')
    for i in range(3):M.kasten(f,-1.0-i*.05,1.0+i*.05,-.6,.5-.17*(i+0),.08,.45+.34*i,'quader',(1.05,1.03,.98),fase=.025,ohne='wv')
    for a,h in ((.0,5.3),(math.pi,3.2),(math.pi*.8,8.6),(math.pi*1.1,12.1),(.1,11.6)):
        w=v3(math.cos(a),0,math.sin(a));u=np.cross(v3(0,1,0),w);g=F(c+w*(r(h)+.015),u,(0,1,0));fenster(M,g,0,h-.5,.55,1.0,.27,tiefe=-.02,spr=(2,3),bank=None);bogenring(M,g,0,h-.5,.55,1.0,.27,'quader',(1.1,1.08,1.0),breite=.14,vor=.03)
    return [x,y+H+1.95,z]
def gradierwerk(M,x,z0,z1,y):
    n=11;Z=np.linspace(z0,z1,n+1);H=8.4;u0,u1=2.55,1.35;h=np.array([.72,.66,.6]);r=M.rng;P=lambda s,a,hh,z:v3(x+s*a,y+hh,z)
    for i,z in enumerate(Z):
        for s in (-1,1):
            M.balken(P(s,u0+.12,-.2,z),P(s,u1+.12,H,z),.24,.26,tint=h);M.balken(P(s,5.3,-.1,z),P(s,u0-.35,4.4,z),.2,.22,tint=h);M.kasten(F(P(s,5.3,-.3,z-.3),(0,0,1),(0,1,0)),0,.6,0,.42,-.3,.3,'feldstein',fase=.05)
        for hh in (1.1,4.0,6.6,H):a=u0+(u1-u0)*hh/H;M.balken(P(-1,a+.45,hh,z),P(1,a+.45,hh,z),.18,.22,tint=h)
    for s in (-1,1):
        for hh in (1.0,2.7,4.4,6.1,7.7):a=u0+(u1-u0)*hh/H+.1;M.balken(P(s,a,hh,z0-.3),P(s,a,hh,z1+.3),.12,.14,tint=h)
        # Reisigwaende: buschige, unebene Flaeche
        o=P(s,u0,.95,z0) if s<0 else P(s,u0,.95,z1);u=v3(0,0,1) if s<0 else v3(0,0,-1);v=ein(v3(-s*(u0-u1)*.82,H*.82,0));L=z1-z0;lv=6.95;nu,nv=int(L/.42),17;PP=[];UU=[];g=F(o,u,v);ph=r.random((nv+1,nu+1))
        for j in range(nv+1):
            for i in range(nu+1):w=.05+.13*ph[j,i]+.05*math.sin(j*1.75)-(.12 if j in(0,nv) else 0);PP.append(g.p(L*i/nu,lv*j/nv,w));UU.append((L*i/nu,-lv*j/nv))
        I=[]
        for j in range(nv):
            for i in range(nu):a=j*(nu+1)+i;I+=[a,a+1,a+nu+2,a,a+nu+2,a+nu+1]
        PP=np.array(PP);nn=np.zeros_like(PP);t=np.array(I).reshape(-1,3);fn=np.cross(PP[t[:,1]]-PP[t[:,0]],PP[t[:,2]]-PP[t[:,0]])
        for k in range(3):np.add.at(nn,t[:,k],fn)
        M.add(PP,nn/np.linalg.norm(nn,axis=1,keepdims=True),UU,I,'balken',(.92,.86,.78))
    for z,sg in ((z0,-1),(z1,1)):q=[P(-1,u0,.95,z),P(1,u0,.95,z),P(1,u1+.2,7.9,z),P(-1,u1+.2,7.9,z)];q=q if sg>0 else [q[1],q[0],q[3],q[2]];M.quad(*q,'balken',(.85,.8,.72),teil=1.)
    # oben: Steg, Rinnen, Gelaender; unten: Sammelbecken
    f=F(v3(x-1.75,y+H+.1,z0-.4),(0,0,1),(1,0,0),(0,-1,0));L=z1-z0+.8;M.kasten(F(v3(x-1.95,y+H+.1,z0-.4),(0,0,1),(0,1,0)),0,L,0,.07,-3.9,0,'planken_grau',(.9,.85,.8),teil=1.8,quer=False)
    for s in (-1,1):
        for z in np.linspace(z0-.3,z1+.3,n*2+1):M.balken(P(s,1.88,H+.15,z),P(s,1.88,H+1.2,z),.09,.09,tint=h)
        for hh in (.65,1.2):M.balken(P(s,1.88,H+hh,z0-.3),P(s,1.88,H+hh,z1+.3),.07,.09,tint=h)
        a=.95
        for e in (-.16,.16):M.balken(P(s,a+e,H+.32,z0+.2),P(s,a+e,H+.32,z1-.2),.05,.26,tint=(.75,.7,.62))
        M.quad(P(1,s*a-.14,H+.38,z0+.2)*1,P(1,s*a-.14,H+.38,z1-.2),P(1,s*a+.14,H+.38,z1-.2),P(1,s*a+.14,H+.38,z0+.2),'putz',(1,1,1),extra=WASSER)
    for s in (-1,1):M.balken(P(s,3.45,.18,z0-.7),P(s,3.45,.18,z1+.7),.16,.62,tint=h)
    for z in (z0-.7,z1+.7):M.balken(P(-1,3.45,.18,z),P(1,3.45,.18,z),.16,.62,tint=h)
    M.quad(v3(x-3.4,y+.30,z0-.65),v3(x-3.4,y+.30,z1+.65),v3(x+3.4,y+.30,z1+.65),v3(x+3.4,y+.30,z0-.65),'putz',(1,1,1),extra=WASSER,teil=2.)
    # Treppe am Nordende
    for i in range(24):hh=i*(H/24);M.kasten(F(v3(x-.5,y+hh,z0-.9-(24-i)*.27),(1,0,0),(0,1,0)),0,1.0,0,.06,-.0,.3,'planken_grau',ohne='')
    for s in (-.52,.52):M.balken(v3(x+s,y-.1,z0-.9-24*.27),v3(x+s,y+H-.15,z0-.75),.08,.26,tint=h);M.balken(v3(x+s,y+.9,z0-.9-24*.27),v3(x+s,y+H+.95,z0-.75),.06,.07,tint=h)
    for i in range(0,25,4):
        for s in (-.52,.52):M.balken(v3(x+s,y+i*H/24,z0-.9-(24-i)*.27),v3(x+s,y+i*H/24+1.0,z0-.9-(24-i)*.27),.07,.07,tint=h)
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
def saline(M,S,h,hafen):
    r=M.rng;X0,Z0=S['x0'],S['z0'];dm=S['damm']
    for i in range(S['nx']+1): # Holzkanten der Becken
        x=X0+i*S['bx']
        for j in range(S['nz']):
            z=Z0+j*S['bz']
            for a in ((x+dm-.06) if i<S['nx'] else None,(x+.06) if i>0 else None):
                if a is not None:M.balken((a,h-.12,z+dm),(a,h-.12,z+S['bz']),.07,.42,tint=(.8,.75,.68))
    for j in range(S['nz']+1):
        z=Z0+j*S['bz']
        for i in range(S['nx']):
            x=X0+i*S['bx']
            for a in ((z+dm-.06) if j<S['nz'] else None,(z+.06) if j>0 else None):
                if a is not None:M.balken((x+dm,h-.12,a),(x+S['bx'],h-.12,a),.07,.42,tint=(.8,.75,.68))
    for i in range(S['nx']):
        for j in range(S['nz']):
            if r.random()<.55:cx=X0+i*S['bx']+dm+r.uniform(1.4,3);cz=Z0+j*S['bz']+dm+r.uniform(1.3,2.4);salzhaufen(M,cx,h-.36,cz,r.uniform(.7,1.15),r.uniform(.6,.95))
    for k in range(6):salzhaufen(M,X0-.6+k*1.9+r.uniform(-.2,.2),h-.03,Z0-4.4+r.uniform(-.3,.3),r.uniform(.95,1.25),r.uniform(.95,1.3))
def windpumpe(M,x,y,z):
    h=5.2;t=(.9,.85,.78)
    for a in range(4):t_=math.pi/4+a*math.pi/2;M.balken((x+math.cos(t_)*1.25,y-.2,z+math.sin(t_)*1.25),(x+math.cos(t_)*.32,y+h,z+math.sin(t_)*.32),.16,.16,tint=t)
    for hh in (1.2,2.8,4.3):
        q=1.25-(1.25-.32)*hh/h;p=[(x+math.cos(math.pi/4+a*math.pi/2)*q,y+hh,z+math.sin(math.pi/4+a*math.pi/2)*q) for a in range(5)]
        for a,b in zip(p,p[1:]):M.balken(a,b,.09,.1,tint=t)
    M.kasten(F((x-.42,y+h,z-.42),(0,0,1),(0,1,0)),0,.84,0,.72,-1.5,.35,'planken',(.95,.88,.8),fase=.02);M.balken((x-.4,y+h+.36,z),(x-1.15,y+h+.36,z),.12,.12,tint=t);g=F((x+1.0,y+h+.1,z-.02),(1,0,0),(0,1,0));M.kasten(g,0,1.5,0,.62,-.02,.02,'lack',ROT)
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
def tauwerk(M,x,y,z,r=.36,w=4):
    p=[];
    for i in range(int(w*22)):t=i/22*2*math.pi;k=i/(w*22);p.append((x+math.cos(t)*(r-.05*math.sin(k*9)),y+.03+k*w*.055,z+math.sin(t)*(r-.05*math.sin(k*9))))
    M.rohr(p,.028,'balken',(1.75,1.5,1.1),n=6)
def marktstand(M,x,y,z,g,farbe):
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));b,t=2.6,1.5
    for u in (0,b):
        for w,h in ((0,2.25),(-t,2.6)):M.balken(f.p(u,0,w),f.p(u,h,w),.08,.08)
    M.kasten(f,-.05,b+.05,.82,.88,-t+.35,.12,'planken_grau',(1.1,1.05,1),fase=.008,quer=True);M.kasten(f,0,b,.1,.82,-.02,.02,'planken_grau',(.9,.85,.8));n=10
    for i in range(n):
        a,c=b*1.12*i/n-.06*b,b*1.12*(i+1)/n-.06*b;t_=farbe if i%2 else (1.55,1.5,1.4);sa=lambda q:-.06*math.sin(math.pi*q)
        for q in range(4):
            p0,p1=q/4,(q+1)/4;H=lambda k:2.68-.55*k+sa(k);W=lambda k:-t-.1+(t+.65)*k;P=[f.p(a,H(p1),W(p1)),f.p(c,H(p1),W(p1)),f.p(c,H(p0),W(p0)),f.p(a,H(p0),W(p0))];M.quad(*P,'putz',np.array(t_)*.8);M.quad(*P[::-1],'putz',np.array(t_)*.5)
        P=[f.p(a,1.9,.55),f.p((a+c)/2,1.84,.55),f.p(c,1.9,.55),f.p(c,2.13,.55),f.p(a,2.13,.55)];M.add(P,f.w,[(0,0)]*5,[0,1,2,0,2,3,0,3,4],'putz',np.array(t_)*.8);M.add(P,-f.w,[(0,0)]*5,[0,2,1,0,3,2,0,4,3],'putz',np.array(t_)*.5)
    for i in range(7):c=f.p(.25+i*.35,.88,-.25);M.dreh(c,[(.13,0),(.155,.12),(.14,.13),(0,.10+.10)],10,'putz' if i%2 else 'balken',(1.1,1.1,1.1))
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
def treppe(M,x,y,z,b=3.4,n=7,hh=.175,tt=.36): # Stufen vom Kai (y) nach Sueden hinunter
    for i in range(n):M.kasten(F((x-b/2,y-(i+1)*hh-.5,z+i*tt),(1,0,0),(0,1,0)),0,b,0,.5,-.1,tt+.04,'quader',(np.array(STEIN)*M.rng.uniform(.86,1.05)),fase=.02,ohne='v')
    for s in (-1,1):M.kasten(F((x+s*(b/2+.22)-.22,y-1.9,z),(1,0,0),(0,1,0)),0,.44,0,1.95,-.1,n*tt*.55,'quader',STEIN,fase=.03,ohne='v',teil=1.)
SITZE=[]                                                    # Spitzen der Pfaehle: Sitzplaetze fuer Moewen
def pier(M,P,see=-4.6):
    r=M.rng;x0,x1,z,b,h=P['x0'],P['x1'],P['z'],P['b'],P['h'];t=np.array((1.02,.98,.92));x=x0+.3
    kopf=dict(x0=x1-1.2,x1=x1+7.2,z0=z-b/2-3.4,z1=z+b/2)                       # breiter Kopf am Ende
    while x>x1-1.2:
        w=r.uniform(.19,.27);weit=x<kopf['x1'];za,zb=(kopf['z0'] if weit else z-b/2),z+b/2
        if r.random()>.012:
            dh=r.uniform(-.008,.010);M.kasten(F((x-w+.008,h-.055+dh,zb+r.uniform(-.05,.09)),(1,0,0),(0,1,0)),0,w-.016,0,.055,-(zb-za)-r.uniform(0,.1),0,'planken_grau',t*r.uniform(.74,1.12),fase=.006,ohne='v',quer=False,teil=1.8)
        x-=w
    for zz in (z-b/2+.3,z,z+b/2-.3):M.balken((x0+.2,h-.19,zz),(x1-1.1,h-.19,zz),.2,.26,tint=(.75,.7,.64))
    for zz in (kopf['z0']+.3,kopf['z0']+1.8):M.balken((kopf['x1'],h-.19,zz),(kopf['x0'],h-.19,zz),.2,.26,tint=(.75,.7,.64))
    k=0
    for x in np.arange(x0-2.2,x1-1.0,-3.9):
        weit=x<kopf['x1'];rei=[z-b/2-.02,z+b/2+.02] if not weit else [kopf['z0']-.02,z-b/2+.4,z+b/2+.02];M.balken((x,h-.42,rei[0]-.35),(x,h-.42,rei[-1]+.35),.24,.26,tint=(.7,.65,.6))
        for i,zz in enumerate(rei):
            hoch=(h+r.uniform(.75,1.0)) if i!=1 or len(rei)==2 else h-.3;ra=r.uniform(.135,.17);dx=r.uniform(-.06,.06);aus=.12 if i else -.12
            tf=np.array((.66,.62,.56))*r.uniform(.85,1.15);ac=(r.uniform(-.012,.012),1,r.uniform(-.012,.012));M.dreh((x+dx,see,zz+aus),[(ra*1.08,0),(ra,1.8-see-1.8),(ra*.97,hoch-see-.05),(ra*.7,hoch-see),(0,hoch-see)],10,'balken',tf,umf=.95,achse=ac)
            if hoch>h+.4:SITZE.append([x+dx+ac[0]*(hoch-see),hoch,zz+aus+ac[2]*(hoch-see)])
            if hoch>h+.4:M.dreh((x+dx,h+.48,zz+aus),[(ra+.022,0),(ra+.03,.03),(ra+.022,.06),(ra+.03,.09),(ra+.022,.12)],10,'balken',(1.6,1.35,.95))
        k+=1
        if k%2:
            for a,c in ((rei[0],rei[-1]),):M.balken((x+.16,-.8,a),(x+.16,h-.5,c),.09,.16,tint=(.62,.58,.52));M.balken((x-.16,-.8,c),(x-.16,h-.5,a),.09,.16,tint=(.62,.58,.52))
    # Leiter und Fender
    for xx in (x1+1.0,-30.):
        for s in (-.22,.22):M.rohr([(xx+s,-1.2,z+b/2+.16),(xx+s,h+.7,z+b/2+.16),(xx+s,h+.78,z+b/2),(xx+s,h+.1,z+b/2-.2)],.024,'eisen',(.6,.6,.62),n=6)
        for y in np.arange(-1.,h,.3):M.rohr([(xx-.22,y,z+b/2+.16),(xx+.22,y,z+b/2+.16)],.018,'eisen',(.6,.6,.62),n=6)
def ruderboot(M,o,g,farbe=(.9,.86,.76),innen=(1.1,1.0,.9),riemen=True,schief=0):
    # Klinkerboot aus Spanten, Laengsachse u
    L,B_,H=4.7,1.62,.62;c,s=math.cos(math.radians(g)),math.sin(math.radians(g));q=math.radians(schief);u=v3(c,0,s);w0=v3(-s,0,c);w=w0*math.cos(q)+v3(0,1,0)*math.sin(q);v=ein(np.cross(w,u));v=v if v[1]>0 else -v;o=np.asarray(o,float)
    ns,nk=15,6;prof=[]
    for i in range(ns+1):
        t=i/ns;a=(t-.5)*2;br=B_/2*(1-abs(a)**2.6 if a>0 else 1-.45*abs(a)**2.2);br=max(br,.03);kiel=.10*abs(a)**2.5+(.24*max(0,a)**4);rand=H+.20*a*a+(.10*max(0,a)**3);X=(t-.5)*L+(.12*0)
        prof.append([(X+ (.22*max(0,a)**4)*(k/nk),br*math.sin(min(1,(k/nk)*1.12+.0)*math.pi/2)**.8 if k else 0,kiel+(rand-kiel)*(k/nk)**1.7) for k in range(nk+1)])
    pt=lambda p,sg,d=0:o+u*p[0]+w*(sg*max(0,p[1]-d))+v*(p[2]+d*.8)
    for sg in (-1,1):
        for k in range(nk):
            for i in range(ns):
                a,b,c_,d=prof[i][k],prof[i+1][k],prof[i+1][k+1],prof[i][k+1];st=.018 # Klinker: unterer Rand steht vor
                A=pt(a,sg)+w*sg*st*(k>0)-v*st*.5*(k>0);Bp=pt(b,sg)+w*sg*st*(k>0)-v*st*.5*(k>0);C=pt(c_,sg);D=pt(d,sg);Q=(A,Bp,C,D) if sg>0 else (Bp,A,D,C)
                uv=[(a[0],k*.16+.16),(b[0],k*.16+.16),(b[0],k*.16),(a[0],k*.16)];uv=uv if sg>0 else [uv[1],uv[0],uv[3],uv[2]];uv=[(y,x) for x,y in uv]
                M.quad(*Q,'lack',np.array(farbe)*(1.0 if k<nk-1 else .75),uv=uv)
                A,Bp,C,D=(pt(z_,sg,.03) for z_ in (a,b,c_,d));Q=(Bp,A,D,C) if sg>0 else (A,Bp,C,D);uv=[uv[1],uv[0],uv[3],uv[2]];M.quad(*Q,'balken',np.array(innen)*.85,uv=uv)
    for sg in (-1,1):M.rohr([pt(prof[i][nk],sg)+v*.012 for i in range(ns+1)],.03,'balken',(.9,.8,.7),n=6)
    h=[prof[0][k] for k in range(nk+1)];P=[pt(p,1) for p in h]+[pt(p,-1) for p in h[::-1]];ctr=sum(P)/len(P)
    for a,b in zip(P,P[1:]+P[:1]):
        for tr in ((a,b),(b,a)):n=ein(np.cross(tr[0]-ctr,tr[1]-ctr)) if np.linalg.norm(np.cross(tr[0]-ctr,tr[1]-ctr))>1e-9 else u;M.add([ctr,tr[0],tr[1]],n,[(0,0),(0,.3),(.3,.3)],[0,1,2],'lack',np.array(farbe)*.8)
    f=F(o+u*(-L*.5+.0),u,v);n=F(o,u,v)
    for x,bb in ((-1.55,.62),(-.25,.74),(1.0,.62)):M.kasten(F(o+u*x+v*.40-n.w*bb,n.w,v),0,2*bb,0,.035,-.13,.13,'balken',innen,quer=False,fase=.006)
    M.kasten(F(o-u*1.9+v*.09,u,v),0,3.3,0,.025,-.38,.38,'planken_grau',(.8,.75,.7),teil=1.5)
    if riemen:
        for sg in (-1,1):a=o+u*-1.7+w*sg*.30+v*.47;b=o+u*1.25+w*sg*.36+v*.50;M.rohr([a,b],.024,'balken',(1.2,1.05,.85),n=6);d=ein(b-a);M.kasten(F(b-n.w*.07*1,n.w,d),0,.14,0,.62,-.012,.012,'balken',(1.2,1.05,.85),fase=.004)
def netzgestell(M,x,y,z,g,l=5.2): # Trockengestell mit haengendem Fischernetz (Maschen als duenne Seile)
    f=F((x,y,z),(math.sin(math.radians(g)),0,math.cos(math.radians(g))),(0,1,0));r=M.rng;n=3
    for i in range(n+1):
        u=l*i/n
        for s in (-.55,.55):M.balken(f.p(u,-.2,s),f.p(u,2.1,-s*.12),.07,.07,tint=(.9,.85,.78))
    M.balken(f.p(-.3,2.02,0),f.p(l+.3,2.02,0),.08,.08,tint=(.95,.9,.8));nu,nv=26,9;P=np.zeros((nu+1,nv+1,3))
    for i in range(nu+1):
        for j in range(nv+1):a=l*i/nu;d=1.55*(j/nv)*(1-.16*math.sin(i*.9)**2);P[i,j]=f.p(a,2.06-d,.05+.16*math.sin(i*.8+j*.35)*(j/nv)+.05)
    for i in range(nu):
        for j in range(nv):
            q=[P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]]
            for a,b in ((q[0],q[2]),(q[1],q[3])):M.rohr([a,b],.0045,'balken',(1.0,1.1,1.0),n=3)
    M.rohr([P[i,nv] for i in range(nu+1)],.014,'balken',(1.5,1.3,1.),n=5)
    for i in range(1,nu,4):M.dreh(P[i,nv]-v3(0,.05,0),[(0,0),(.05,.02),(.06,.06),(.05,.1),(0,.12)],7,'lack',(1.3,.5,.2))
def mauer(M,pkt,h=.85,d=.42):          # Feldsteinmauer entlang von Punkten, folgt dem Boden
    r=M.rng
    for a,b in zip(pkt,pkt[1:]):
        a=np.asarray(a,float);b=np.asarray(b,float);u=b-a;u[1]=0;L=np.linalg.norm(u);n=max(1,round(L/1.1));f=F(a,u,(0,1,0))
        for i in range(n):
            y0,y1=(a[1]+(b[1]-a[1])*(i+k)/n-a[1] for k in (0,1));u0,u1=L*i/n,L*(i+1)/n;hh=h*(1+.0*r.random());w=d/2
            q=lambda uu,vv,ww:f.p(uu,vv,ww);k0,k1=h+.05*math.sin(i*2.1),h+.05*math.sin((i+1)*2.1);o0,o1=y0+k0,y1+k1
            M.quad(q(u0,y0-.35,w),q(u1,y1-.35,w),q(u1,o1,w*.8),q(u0,o0,w*.8),'feldstein',uv=[(u0,.35),(u1,.35),(u1,-k1),(u0,-k0)]);M.quad(q(u1,y1-.35,-w),q(u0,y0-.35,-w),q(u0,o0,-w*.8),q(u1,o1,-w*.8),'feldstein',uv=[(-u1,.35),(-u0,.35),(-u0,-k0),(-u1,-k1)])
            M.quad(q(u0,o0,w*.8),q(u1,o1,w*.8),q(u1,o1,-w*.8),q(u0,o0,-w*.8),'feldstein',(.95,1.02,.9),uv=[(u0,0),(u1,0),(u1,-d),(u0,-d)])
