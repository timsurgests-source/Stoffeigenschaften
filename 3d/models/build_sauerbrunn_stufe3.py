"""Blender 4.3: blender -b -t 2 -P build_sauerbrunn_stufe3.py -- ./out protonix
IDs: protonix indigora neutralis oxonior hydroxor titrator rotkohlix neutralos. Die GLBs enthalten die Animationen."""
import bpy, sys, os, struct, json, random
from math import *
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.')
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(67)
def rgb(c):
    if type(c)==str: c=int(c,16)
    if type(c)==int: return V((c>>16,(c>>8)&255,c&255))
    return V(c)
def tint(c,m):return rgb(c)*m
def mix(a,b,t):return rgb(a).lerp(rgb(b),min(1,max(0,t)))
def unit(x):return V(x).normalized()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
bone={}
def part(name,parent='Root',pivot=(0,0,0)):
    global cur
    if name not in bone:bone[name]=dict(parent=parent,pivot=V(pivot),v=[],faces=[],color=[],kind=[])
    cur=bone[name]
part('Root',None)
def grid(rows,c,k=0,reverse=False,closed=False,paint=None):
    v=cur['v'];start=len(v);n=len(rows[0]);m=len(rows)
    for j,row in enumerate(rows):
        for i,p in enumerate(row):
            a=start+j*n+i
            v.append(V(p))
            if paint: col=paint(rgb(c),V(p),i*tau/n,j/max(1,m-1),j)
            else: col=rgb(c)
            cur['kind'].append(k);cur['color'].append(col)
            if closed or j<m-1:
                b=start+j*n+(i+1)%n;d=start+((j+1)%m)*n+i;e=start+((j+1)%m)*n+(i+1)%n
                cur['faces'].append((a,d,e,b) if reverse else (a,b,e,d))
def powS(x,p):return copysign(abs(x)**p,x)
def rot(rx=0,ry=0,rz=0):return Euler((rx,ry,rz),'XYZ').to_matrix()
def loft(c,lines,n=20,k=0,power=1,fn=None,paint=None,cap=True):
    # station = height, half-width, depth, centre x, centre z
    rows=[]
    for j,s in enumerate(lines):
        y,w,d,x,z=(list(s)+[0,0])[:5]
        row=[]
        for i in range(n):
            a=tau*i/n
            p=V((x+w*powS(sin(a),power),y,z+d*powS(cos(a),power)))
            row.append(fn(p,a,j) if fn else p)
        rows.append(row)
    grid(rows,c,k,lines[0][0]>lines[-1][0],paint=paint)
    if cap:
        b=len(cur['v'])-len(rows)*n;e=len(cur['v'])-n
        bot=tuple(range(b+n-1,b-1,-1));top=tuple(range(e,e+n))
        # increasing theta around Y gives upward facing normal
        cur['faces'].extend((bot,top) if lines[-1][0]>lines[0][0] else (bot[::-1],top[::-1]))
def oval(c,p,r,k=0,n=12,m=7,R=None,paint=None):
    if isinstance(r,(int,float)):r=(r,r,r)
    w,h,d=r
    loft(c,[(sin(a)*h,cos(a)*w,cos(a)*d) for a in ((i/m-.5)*3.11 for i in range(m+1))],n,k,fn=lambda q,a,j:(R@q if R else q)+V(p),paint=paint)
def softbox(c,p,r,b=5,k=0,R=None,power=.3,n=16):
    x,y,z=r;b=min(b,x*.96,y*.94,z*.96)
    rings=[(-y,x-b,z-b),(-y+b*.36,x-b*.22,z-b*.22),(-y+b,x,z),(y-b,x,z),(y-b*.36,x-b*.22,z-b*.22),(y,x-b,z-b)]
    loft(c,rings,n,k,power,lambda q,a,j:(R@q if R else q)+V(p),lambda col,p,a,t,j:col*(1.09 if j==4 else .92 if j==1 else 1))
def spline(path,sub=3):
    if sub==1:return [V(p) for p in path]
    pts=[V(path[0])]+list(map(V,path))+[V(path[-1])]
    def at(a,b,c,d,t):return b+(.5*t)*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
    return [at(*pts[j:j+4],i/sub) for j in range(len(path)-1) for i in range(sub)]+[pts[-1]]
def tube(c,path,r=3,k=0,n=7,sub=2,side=None,thin=1,loop=False,paint=None):
    # Optional fourth coordinate controls width along the spline.
    v=spline(path,sub);rows=[];u=V(side) if side else None
    for i,p in enumerate(v):
        t=(v[(i+1)%len(v) if loop else min(len(v)-1,i+1)].xyz-v[i-1 if loop or i else 0].xyz).normalized()
        if u is None or abs(t.dot(u))>.999:u=X if abs(t.x)<.8 else Y
        u=(u-t.dot(u)*t).normalized();b=u.cross(t)
        thick=p[3] if len(p)>3 else r
        rows.append([p.xyz+thick*(u*sin(a*tau/n)+b*(thin*cos(a*tau/n))) for a in range(n)])
    grid(rows,c,k,closed=loop,paint=paint)
    if not loop and r>1:
        end=len(cur['v']);start=end-len(rows)*n
        cur['faces'].extend([tuple(range(start+n-1,start-1,-1)),tuple(range(end-n,end))])
species=sys.argv[sys.argv.index('--')+2]
part('Float')
white='f1fdff'; ink='111537'
def ball(c,p,r,k=0,A=None,shade=None):
    oval(c,p,r,k,32,20,A,shade)
def grad(low,high):
    return lambda c,p,a,t,j:mix(low,high,t)
def sweep(c,pts,k=0,thin=1,shade=None,side=Z):
    tube(c,pts,1,k,10,4,side,thin,paint=shade)
def eyes(parent,x,y,z,angle,iris,size=1):
    for s in [-1,1]:
        O=V((s*x,y,z));A=rot(0,s*angle,-s*.075)
        part('Eye'+str(s),parent,O)
        def lens(c,x,y,z,w,h,d,k=7):
            oval(c,O+A@V((x,y,z))*size,(w*size,h*size,d*size),k,18,12,A)
        lens('131334',0,4,0,74,95,31)
        lens('f4fcff',0,-2,6,69,89,29)
        lens('162148',-7*s,1,16,61,85,27)
        lens(iris,-7*s,-10,23,56,71,24)
        lens('091331',-8*s,15,32,48,62,21)
        lens('ffffff',-8*s-19,44,52,19,22,6,6)
        lens('c4ffff',-8*s+22,-28,46,9,10,5,6)
    part(parent)
def smile(y,z,w=70):
    sweep('401a3c',[(-w,y+20,z-6,3),(-w*.54,y-4,z,8),(0,y-11,z,9),(w*.54,y-4,z,8),(w,y+20,z-6,3)],7)
def pearl(c,p,r,k=0,M=None):
    oval(c,p,r,k,14,9,M)
def band(c,p,u,v,r,k=0,n=36):
    tube(c,[V(p)+u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)],r,k,8,1,None,1,True)
def bead(c,p,r,k=6):oval(c,p,r,k,8,5)
def cheeks(x,y,z,a,c='ff93a1'):
    for s in (-1,1):
        pearl(c,(x*s,y,z),(46,21,13),7,rot(0,a*s))
        for j in (-1,1):
            bead('fff5eb',(s*(x+j*12),y+5,z+13-j*12*sin(a)),5)
def glint(p,r):
    for a in [0,pi/2]:
        oval('ffffff',p,(r*.18,r,r*.18),6,6,6,rot(0,0,a))
def limb(s,c,x,y,z,r,tag='Arm'):
    part(tag+str(s),'Float',(s*x,y,z))
    tube(c,[(s*x,y,z,r*.72),(s*(x+47),y-44,z+28,r),(s*(x+71),y-86,z+54,r*.8)],1,0,12,3,Z)
    pearl(c,(s*(x+71),y-86,z+54),(r*.85,r*.9,r*.83))
    part('Float')
def foot(s,c,x,y,z,w=82):
    part('Foot'+str(s),'Float',(s*x,y,z))
    oval(c,(s*x,-351,z),(w,60,w*1.35),3,18,10,rot(0,s*.17))
    part('Float')

gold='ffb41b';cyan='68ecff';pink='ff8e93';rust='aa4926'
def face(x,y,z,angle,iris,mouth,blush,size=.97):
    eyes('Float',x,y,z,angle,iris,size)
    if mouth:smile(*mouth)
    if blush:cheeks(*blush)
def arms(c,x,y,z=4,r=57):
    for s in (-1,1):limb(s,c,x,y,z,r)
def boots(c,x,z=45,w=80):
    for s in (-1,1):foot(s,c,x,-272,z,w)
def flame(y,r):
    part('Flame','Float',(0,y,0))
    for j in [0,1]:
        pts=[(x*r*(1-.45*j),y+h*r*(1-.35*j),j*r*.63,w*r*(1-.56*j)) for x,h,w in [(0,-.31,.45),(-.12,.42,1),(.12,1.1,.69),(.19,1.62,.39),(-.27,2.52,.012)]]
        sweep(gold,pts,6,.86,grad('ff7822','ee1a21') if not j else grad('fff7ad','ffb009'))
    part('Float')
def streak(x,y,z,r):
    oval(white,(x,y,z),(r*.44,r,r*.18),6,14,9,rot(-.39,-.56,-.63))
red='d32b45';blue='1a55bd'
def charge(p,positive=True):
    p=V(p);part('Charge','Float',p)
    oval(white,p,(105,105,25),6,30,12)
    c=red if positive else blue
    band(c,p,X*103,Y*103,10,3)
    softbox(c,p+Z*28,(65,15,7),6,7)
    if positive:softbox(c,p+Z*28,(15,65,7),6,7)
    part('Float')
def protonix():
    ball(red,(0,0,0),299,3,shade=grad('cf1a32','ffbba4'))
    face(102,10,282,.3,'a34d1d',(-94,291,67),(180,-77,230,.58,'ffd1bc'),.91)
    streak(-121,169,216,49)
    charge((0,390,21))
    for s in [-1,1]:
        part('Shine'+str(s),'Float',(s*178,335,0))
        glint((s*178,335,0),42);glint((s*227,292,0),18)
def indigora():
    colors=['583798','2b66bf','37b5c9','5ab64d','e3d33a','ff882c','e34338']
    def spectrum(c,p,a,t,j):
        f=min(5,int(t*6))
        return mix(colors[f],colors[f+1],6*t-f)
    loft(cyan,[(-363,15,12),(-351,133,109),(-328,210,177),(-285,275,239),(-213,322,284),(-125,348,316),(-50,346,322),(52,316,291),(149,259,227),(245,183,165),(334,111,102),(410,52,43),(490,3,3)],40,3,paint=spectrum)
    face(110,-34,305,.32,'185293',(-138,322,62),None,.89)
    streak(-109,178,188,57)
    for s in [-1,1]:
        part('Drop'+str(s),'Float',(s*319,172,0))
        c=red if s<0 else blue
        pearl(c,(s*319,172,0),(41,59,39),4,rot(0,0,-s*.44))
        bead(white,(s*319-8,193,34),10)
        pearl(c,(s*273,263,0),20,4)
def neutralis():
    ball('8fc848',(0,0,0),287,3,shade=grad('459c39','edffab'))
    face(100,10,274,.34,'237454',(-98,278,60),(173,-69,221,.61,pink),.85)
    boots('34835c',119)
    for s in [-1,1]:pearl('34835c',(s*110,-276,15),(60,74,65),3)
    tube('aa6623',[(0,253,0),(0,495,0)],20,4)
    part('Beam','Float',(0,464,0))
    softbox(gold,(0,464,0),(397,19,21),11,4)
    pearl('ffdc4c',(0,464,0),46,4)
    for s in [-1,1]:
        x=s*382
        part('Pan'+str(s),'Beam',(x,464,0))
        for sign in [-1,1]:tube('f9d56a',[(x,464,0),(x+sign*91,310,0)],9,3)
        oval(gold,(x,305,0),(113,27,105),4,24,9)
        pearl(red if s<0 else blue,(x,352,0),39,3)
def hydrogen(i,p):
    tube('96b0d1',[(0,0,0),p],28,3,16)
    part('Hydrogen'+str(i),'Float',p)
    ball(white,p,121,3,shade=grad('b9d1e8','ffffff'))
    part('Float')
def oxonior():
    ball(red,(0,0,0),252,3,shade=grad('cb2132','ffad91'))
    face(85,10,241,.3,'853040',(-78,244,54),(146,-67,197,.56,'ffd5b5'),.75)
    for i in range(3):
        t=tau*i/3
        hydrogen(i,V((sin(t)*432,cos(t)*432,-133)))
    charge((343,264,38))
def hydroxor():
    ball(blue,(0,0,0),298,3,shade=grad('2055c5','a5dfff'))
    face(102,14,282,.31,'253f89',(-94,291,67),None,.9)
    streak(-110,160,230,51)
    hydrogen(0,V((340,315,0)))
    charge((-278,286,41),False)
def titrator():
    loft('ffcb24',[(-246,139,139),(-225,174,174),(383,174,174),(413,166,166)],32,3,paint=grad('ebac0a','fffbb4'))
    band('ffefb6',(0,405,0),X*178,Z*178,15,3)
    oval('ab7024',(0,406,0),(161,11,161),3,32)
    for i in range(12):
        softbox('51411f',(-127 if i%3 else -111,347-i*43,125),(21 if i%3 else 41,6,6),4,7,rot(0,-.78))
    face(65,97,163,.38,'88621f',(9,181,41),None,.61)
    softbox('495c85',(0,-245,0),(226,39,55),19,3)
    loft('95cce6',[(-411,16,16),(-323,33,33),(-263,63,63)],16,4)
    part('Tap','Float',(0,-245,62))
    pearl('97badf',(0,-245,62),48,4)
    softbox('245d9c',(0,-245,109),(98,21,17),13,3)
    part('Bead','Float',(0,-431,0))
    loft(cyan,[(-468,1,1),(-452,29,29),(-429,33,33),(-388,1,1)],16,4)
def rotkohlix():
    ball('b255bb',(0,3,0),(304,317,284),3,shade=grad('772775','eaacea'))
    face(109,28,270,.33,'752a92',(-76,283,58),(175,-70,229,.52,pink),.89)
    boots('612661',124)
    for s in [-1,1]:
        part('Leaf'+str(s),'Float',(s*144,-251,17))
        ball('954393',(s*228,-16,-36),(165,287,214),3,rot(0,0,-s*.34),grad('531976','cf79cb'))
        sweep('e3a9ed',[(s*134,-283,80,7),(s*251,-100,177,13),(s*294,87,169,8),(s*290,202,129,3)],3)
        for j in [0,1]:
            sweep('d894e0',[(s*(246+39*j),-114+150*j,180,7),(s*335,-69+145*j,140,9),(s*373,-34+137*j,70,2)],3)
        part('Sprout'+str(s),'Float',(0,281,0))
        pearl('72ca51',(s*89,323,0),(126,47,63),3,rot(0,0,s*.47))
    part('Float')
    for s in [-1,1]:
        sweep('f0b5fd',[(0,-276,147,8),(s*62,-205,212,9),(s*157,-157,198,3)],3)
def neutralos():
    ball('29c996',(0,0,0),314,4,shade=grad('119d80','dcfff3'))
    face(109,48,294,.32,'176c72',(-64,315,59),None,.88)
    for s in [-1,1]:
        softbox(ink,(s*113,145,265),(66,14,9),9,7,rot(0,s*.33,s*.27))
        part('Fin'+str(s),'Float',(s*190,175,-28))
        sweep(red if s<0 else blue,[(s*140,153,-41,53),(s*264,256,-60,84),(s*323,365,-43,49),(s*306,508,-5,2)],3,.71,grad('b71343','ff916c') if s<0 else grad('26409a','5dddff'))
    part('Float')
    pearl('125860',(0,-182,285),(79,79,21),3)
    band(gold,(0,-182,298),X*77,Y*77,10,4)
    for p,q in [((-35,-144,316),(34,-144,316)),((34,-144,316),(-8,-224,317))]:tube(white,[p,q],11,6,10,1)
    part('Aura','Float')
    band('8bffde',(0,0,-78),X*416,Y*416,7,6)
    for s in [-1,1]:
        glint((s*416,0,-78),47)
        pearl(gold,(0,s*416,-78),19,6)
builders=(protonix,indigora,neutralis,oxonior,hydroxor,titrator,rotkohlix,neutralos)
{f.__name__:f for f in builders}[species]()
# Developed forms. The coloured charge discs are kept separate from the
# molecular bonds. Decorative elements animate around their own pivots.
part('Float')
if species=='protonix':
    part('Sun','Float',(0,0,-94))
    for j in range(14):
        a=tau*j/14
        r=424+68*(j%2)
        d=X*sin(a)+Y*cos(a)
        u=X*cos(a)-Y*sin(a)
        sweep(gold,[(*p,w) for p,w in [(d*209-Z*94,73),(d*324-Z*89,76),(d*(r-62)+u*30-Z*76,43),(d*r+u*5-Z*58,2)]],4,.63,grad('be2044','ffcf3c'))
    band('ffe491',(0,0,-22),X*307,Y*307,14,6,56)
    part('Charge')
    band(gold,(0,390,18),X*119,Y*119,11,4)
if species=='oxonior':
    # Three matching gold halos follow the hydrogen atoms.
    for i in range(3):
        t=tau*i/3
        d=X*sin(t)+Y*cos(t)
        u=X*cos(t)-Y*sin(t)
        q=d*432-Z*133
        part('Hydrogen'+str(i))
        band(gold,q,u*141,d*141,12,4)
        band('fffabc',q-u*4,u*163,d*163,4,6)
        for j in [-1,1]:
            pearl('ff784f',q+d*75+u*(141*j),18,4)
        glint(q+d*155,37)
    part('Float')
    band('ffb55e',(0,0,-178),X*322,Y*322,11,4,48)
    band('fff3ab',(0,0,-178),X*302,Y*302,4,6,48)
if species=='neutralis':
    part('Beam')
    pearl('165242',(0,464,38),(46,46,22),4)
    for y in [453,475]:softbox(white,(0,y,63),(26,5,4),2,6)
    part('Float')
    band(gold,(0,248,0),X*159,Z*159,15,4)
    band('266343',(0,278,0),X*104,Z*104,19,3)
    pearl('11887a',(0,-201,202),(59,68,31),4)
    band(gold,(0,-201,213),X*60,Y*67,11,4)
    glint((-12,-182,234),22)
if species=='titrator':
    part('Float')
    for y in [368,391,-159,-197]:
        band('8a4319',(0,y,0),X*180,Z*180,16,4)
        band('ffd779',(0,y+6,0),X*193,Z*193,6,4)
    part('Tap')
    band('234a6e',(0,-245,114),X*110,Y*110,16,4)
    for i in range(6):
        a=i*pi/3
        q=V((0,-245,114))
        d=X*cos(a)+Y*sin(a)
        tube('234a6e',[q,q+d*109],11,4,8,1)
        pearl('ee9039',q+d*110,21,4)
    pearl('50ebef',(0,-245,125),(37,37,18),4)
    part('Float')
    band('ffa025',(0,-321,0),X*34,Z*34,8,4)
if species=='hydroxor':
    part('Charge')
    band('49c8ff',(-278,286,40),X*119,Y*119,11,4)
    part('Hydrogen0')
    band(cyan,(340,315,0),X*144,Y*144,11,6)
    glint((441,420,0),42)
if species=='rotkohlix':
    part('Float')
    for j in range(7):
        a=tau*j/7
        d=V((sin(a),cos(a),0))
        c=['a63b80','d83f6f','6724ab','3555c2'][min(j,7-j)]
        oval(c,d*344-Z*121,(151,166,76),3,18,12,rot(0,0,-a),grad('691476',c))
    band('b1ef78',(0,299,0),X*135,Z*117,17,3)
if species=='neutralos':
    part('Aura')
    band(gold,(0,0,-78),X*452,Y*452,9,4,64)
    for j in range(12):
        a=tau*j/12
        q=X*(452*sin(a))+Y*(452*cos(a))-Z*78
        pearl('a3ffe2',q,(17,38,19),6,rot(0,0,-a))
    part('Float')
    loft('046c66',[(192,39,26,0,244),(238,70,37,0,215),(317,36,26,0,158),(452,2,2,0,115)],6,4,paint=grad('026459','a0ffe9'))
    pearl(gold,(0,236,255),(23,29,12),4)
for s in [-1,1]:
    tag=str(s)
    part('Float')
    def plumes(points,lo,hi,k=4,thin=.64):
        sweep(hi,[(s*x,y,z,w) for x,y,z,w in points],k,thin,grad(lo,hi))
    if species=='protonix':
        plumes([(0,-247,175,18),(157,-183,191,26),(255,-126,105,4)],'cb4317','fff3ac')
        plumes([(46,143,224,6),(108,164,232,20),(173,211,149,2)],'ac2d21','ffcd55')
    if species=='indigora':
        part('Fan'+tag,'Float',(s*220,-199,-97))
        for j in range(5):
            x=[245,448,543,551,441][j]
            y=[438,328,116,-138,-331][j]
            c=['fb5244','ff9735','ffdf48','54dab9','5c67d6'][j]
            plumes([(125,-210,-182,44),(x*.74,-130+y*.49,-131,108-j*6),(x,y,-83,9)],'582083',c,3,.43)
            pearl(c,(s*x,y,-83),21,4)
            glint((s*x,y,-59),15)
        part('Float')
        plumes([(0,-299,229,14),(177,-249,213,19),(283,-163,176,3)],'ad94ff','ffeead')
    if species=='neutralis':
        part('Cape'+tag,'Float',(s*190,50,-89))
        for j in range(3):
            plumes([(139,132,-48,66),(293+j*29,62-j*55,-70,89),(349+j*26,-78-j*85,-45,72),(515-j*103,-116-j*92,-29,2)],'085946','87dd66',3)
        part('Float')
        plumes([(0,-201,197,18),(157,-146,205,20),(253,-47,112,11),(274,21,45,2)],'b86b16','ffda59')
        pearl('ffcb32',(s*268,-11,48),(61,75,60),4)
        part('Pan'+tag)
        band('ffeaa0',(s*382,311,0),X*114,Z*104,8,4)
        pearl('f7b037',(s*382,270,0),(18,32,18),4)
    if species=='oxonior':
        plumes([(46,107,208,3),(114,147,178,17),(160,199,127,3)],'b52320','ffbe44')
        plumes([(0,-210,155,15),(121,-151,174,25),(206,-108,114,3)],'b73715','ffe984')
    if species=='hydroxor':
        part('Frost'+tag,'Float',(s*196,-111,-32))
        for j in range(3):
            x=535-112*j
            y=62-199*j
            tube(cyan,[(s*163,-84,-60,61),(s*(x*.74),y*.49-41,-31,79),(s*x,y,-30,2)],1,4,6,1,Z,.88,paint=grad('1364bb','ceffff'))
            glint((s*x,y,-20),25)
        part('Float')
        plumes([(0,-270,141,25),(172,-182,188,23),(256,-135,107,3)],'3d7bcc','dfffff')
        for j in range(2):
            plumes([(50,227,141-j*40,32),(95+j*66,325,63-j*57,62),(68+j*90,490-j*74,7-j*31,2)],'134aad','a2f5ff')
    if species=='titrator':
        part('Valve'+tag,'Float',(s*184,213,-45))
        tube('a65821',[(s*134,223,-41),(s*310,231,-44),(s*365,98,-42),(s*310,-79,-27),(s*164,-105,-26)],29,4,12,6)
        for j in range(3):
            plumes([(308,142-j*78,-49,39),(417,177-j*102,-44,55),(522-j*31,299-j*152,-27,2)],'206e9d','95f8ff')
        pearl('16517d',(s*355,117,6),(83,83,36),4)
        band('ffcb68',(s*355,117,23),X*82,Y*82,13,4)
        pearl('55eaff',(s*355,117,30),(57,57,32),6)
        glint((s*355-9,131,62),31)
    if species=='rotkohlix':
        part('Leaf'+tag)
        for j in range(3):
            x=431+69*j
            y=285-j*184
            plumes([(173,-249,-106,42),(365,-70-j*59,-71,112),(x,y,-53,3)],'3c1a68',['ff82b4','ba76ff','4eeac9'][j],3,.57)
            plumes([(242,-221,-11,6),(393,-56-j*49,-2,11),(x,y,-42,2)],'f69de3','ffe4ed')
        part('Sprout'+tag)
        plumes([(0,283,3,33),(62,357,16,57),(38,482,18,2)],'116f4c','bde946',3)
        part('Float')
        plumes([(0,-284,169,18),(141,-218,202,36),(233,-129,212,1)],'361565','fa95d8',3)
    if species=='neutralos':
        part('Fin'+tag)
        for j in range(3):
            plumes([(192,136-j*71,-66,46),(354,172-j*106,-54,84-j*6),(433,227-j*124,-45,64-j*8),(522+j*20,341-j*193,-13,1)],'9c1841' if s<0 else '194486','ffae80' if s<0 else '84eaff')
        part('Float')
        plumes([(117,-201,207,19),(269,-126,157,25),(407,-190,108,18),(476,-294,74,3)],'d8871e','ffed9c')
        plumes([(20,194,225,17),(122,228,185,26),(207,208,133,2)],'13715d','a2fff5')

# Assemble Blender meshes, smooth shared edges and bake short-range occlusion.
def B(p):return V((p.x,-p.z,p.y))*.001
def G(p):return V((p.x,p.z,-p.y))
def lin(x):return (x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4)
def linear(c):return tuple(lin(max(0,min(1,x/255))) for x in c)
def meshobject(name,vs,fs):
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    me.update()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.calc_loop_triangles()
    return me
points=[];faces=[]
for n,g in bone.items():
    i=len(points); points.extend(g['v']);faces.extend([tuple(i+j for j in face) for face in g['faces']])
print(len(points),'vertices',len(faces),'polygons')
tree=BVHTree.FromPolygons(points,faces)
rays=[]
quick=os.getenv('FAST')
for i in range(0 if quick else 22):
    t=(i+.45)/22;a=2.399963*i
    rays.append(V((sqrt(1-t)*cos(a),sqrt(1-t)*sin(a),sqrt(t))))
mat=bpy.data.materials.new('Kristallbucht')
mat.use_nodes=True
node=mat.node_tree.nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment'
mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for name,g in bone.items():
    pivot=g['pivot']
    if g['v']:
        me=meshobject(name,[B(p-pivot) for p in g['v']],g['faces'])
        me.materials.append(mat)
        att=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
        normals=[G(v.normal) for v in me.vertices]
        cols=[]
        for i,(p,c,n,k) in enumerate(zip(g['v'],g['color'],normals,g['kind'])):
            if n.length<.2:n=Y;normals[i]=n
            shade=0
            if rays and k not in (6,7):
                q=Z.rotation_difference(n)
                origin=p+n*1.1
                for d in rays:
                    hit=tree.ray_cast(origin,q@d,105)[3]
                    if hit!=None:shade+=(1-hit/105)**1.35
                shade/=len(rays)
            col=c.lerp(V((c.x*.51,c.y*.41,c.z*.58)),min(.94,shade*1.34))
            if k==1:col=c.lerp(col,.55)
            cols.append(linear(col));att.data[i].color=(*cols[-1],1)
        g.update(normals=normals,cols=cols,tri=[a for f in me.loop_triangles for a in f.vertices])
    else: me=None
    obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj)
    obj.parent=bone[g['parent']]['obj'] if g['parent'] else None
    g['offset']=pivot-bone[g['parent']]['pivot'] if obj.parent else pivot
    obj.location=B(g['offset']);g['obj']=obj
# Portable glTF 2.0. Each part pivots locally, with no external textures.
doc={'asset':{'version':'2.0','generator':'Stoffmon / Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':[0]}],
     'nodes':[],'meshes':[],'bufferViews':[],'accessors':[],'materials':[{'name':'Kristallbucht','pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.71}}]}
data=bytearray()
def accessor(values,ty='VEC3',fmt='f',normalized=False,limits=False):
    while len(data)%4:data.append(0)
    pos=len(data);idx=len(doc['accessors'])
    for row in values:data.extend(struct.pack('<'+fmt*len(row),*row))
    doc['bufferViews'].append(dict(buffer=0,byteOffset=pos,byteLength=len(data)-pos))
    info=dict(bufferView=idx,count=len(values),componentType={'f':5126,'H':5123,'B':5121}[fmt],type=ty)
    if normalized:info['normalized']=True
    if limits:info.update(min=list(map(min,zip(*values))),max=list(map(max,zip(*values))))
    doc['accessors'].append(info);return idx
nodes=list(bone)
for name,g in bone.items():
    item={'name':name,'translation':list(g['offset']*.001)}
    children=[nodes.index(n) for n,v in bone.items() if v['parent']==name]
    if children:item['children']=children
    if g['v']:
        attrs=dict(POSITION=accessor([(p-g['pivot'])*.001 for p in g['v']],limits=True),
            NORMAL=accessor(g['normals']),
            COLOR_0=accessor([(*tuple(round(f*65535) for f in c),65535) for c in g['cols']],'VEC4','H',True),
            _FINISH=accessor([(k,0,0,0) for k in g['kind']],'VEC4','B'))
        ix=accessor([(i,) for i in g['tri']],'SCALAR','H')
        item['mesh']=len(doc['meshes'])
        doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=ix,material=0)]))
    doc['nodes'].append(item)

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Pulse Shine','Drift Spectrum','Weigh Balance','Hover Lift','Sway Charge','Turn Drip','Rustle Bloom','Glide Equilibrium']))[species].split()
doc['animations']=[]
for modeIndex, mode in enumerate(modes):
    clip=dict(name=mode,samplers=[],channels=[])
    frames=24
    duration=[3.6,2.1,1.8][modeIndex]
    frameTimes=accessor([(duration*i/frames,) for i in range(frames+1)],'SCALAR',limits=True)
    def track(name,path,fn):
        values=[]
        for i in range(frames+1):
            t=tau*(i%frames)/frames
            pose=fn(t,sin(t/2)**2)
            if path=='rotation':
                q=pose if hasattr(pose,'w') else Euler(pose,'XYZ').to_quaternion()
                values.append((q.x,q.y,q.z,q.w))
            else:
                values.append((V(pose)+bone[name]['offset'])*.001)
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(name),path=path)))
        clip['samplers'].append(dict(input=frameTimes,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    a=modeIndex==1
    h=modeIndex==2
    track('Float','translation',lambda t,b:(a*21*sin(t),b*(17+39*h),a*23*b))
    track('Float','rotation',lambda t,b:(.04*sin(t),.09*sin(t)+a*.17*sin(t),(.018+.07*h)*sin(2*t) if species not in ('titrator','neutralis') else 0))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    if 'Sun' in bone:turn('Sun',lambda t,b:(0,0,.06*sin(t)+.32*b*h))
    for s in [-1,1]:
        for label in ('Fan','Cape','Frost','Valve'):
            key=label+str(s)
            if key in bone:turn(key,lambda t,b:(0,s*(.05+.14*a)*sin(t),s*(.035+.13*h)*b))
    if 'Charge' in bone:shift('Charge',lambda t,b:(0,(12+37*a+68*h)*b,0))
    if species=='neutralis':
        def tilt(t,b):return (.038+.12*a+.17*h)*sin(t)*(1-b*h)
        turn('Beam',lambda t,b:(0,0,tilt(t,b)))
        for s in [-1,1]:turn('Pan'+str(s),lambda t,b:(0,0,-tilt(t,b)))
    if species=='titrator':
        turn('Tap',lambda t,b:(0,0,(.07+.98*a+1.48*h)*b))
        shift('Bead',lambda t,b:(0,-8*b-155*h*b**3,0))
    if species=='neutralos':turn('Aura',lambda t,b:(0,.18*sin(t),.18*sin(t)+h*t))
    for s in [-1,1]:
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='protonix':turn('Shine'+tag,lambda t,b:(0,0,s*(.18*sin(t)+h*t)))
        if species=='indigora':shift('Drop'+tag,lambda t,b:(s*(14+52*h)*b,(22+56*a+74*h)*b,0))
        if species=='rotkohlix':
            turn('Leaf'+tag,lambda t,b:(0,0,-s*(.035+.13*a+.31*h)*b))
            turn('Sprout'+tag,lambda t,b:(0,0,s*.18*sin(t)))
        if species=='neutralos':turn('Fin'+tag,lambda t,b:(0,0,s*(.06+.12*a+.21*h)*sin(t)))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)


