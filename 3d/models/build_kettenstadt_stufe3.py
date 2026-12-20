"""Blender 4.3: blender -b -t 2 -P build_kettenstadt_stufe3.py -- ./out methanius
IDs: methanius butanix polymeron ethanolix kettenor klimator fotosynthor karbonaut. Die GLBs enthalten die Animationen."""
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
red='e8412c';blue='2d6cdf'
def methanius():
    # Four rotating plasma turbines, each normal to one C-H axis.
    for s in (-1,1):
        sweep('167799',[(s*82,191,91,74),(s*248,229,24,94),(s*382,304,-33,45),(s*417,394,-84,2)],4,.59,grad('11204e','03d5ea'))
        sweep(cyan,[(s*140,210,151,3),(s*253,231,124,13),(s*388,328,-21,2)],6)
    band('254061',(0,-131,0),X*236,Z*236,24,4)
    band(cyan,(0,-129,0),X*258,Z*258,7,6)
    ball('8291aa',(0,0,0),269,4,shade=grad('62718b','e9edf4'))
    face(91,40,253,.32,'31769b',(-53,270,59),None,.82)
    for i in range(4):
        t=tau*i/3
        v=Y if i==3 else V((sqrt(8)*sin(t),-1,sqrt(8)*cos(t)))/3
        p=rot(.36)@v*491
        tube('495570',[(0,0,0),p],31,3,14)
        part('Hydrogen'+str(i),'Float',p)
        n=p.normalized();u=n.cross(Z).normalized();v=n.cross(u)
        band('28416b',p,u*122,v*122,24,4)
        band('00f4ff',p,u*146,v*146,6,6)
        for j in range(3):
            d=u*cos(j*tau/3)+v*sin(j*tau/3)
            sweep('6180cd',[(*(p+d*118),28),(*(p+d*177-n*35),34),(*(p+d*217-n*102),2)],4,.65,grad('193475','83faff'),n)
        ball(white,p,116,3,shade=grad('bddbf2','ffffff'))
        part('Float')
def butanix():
    softbox('ffc857',(0,-43,0),(265,284,194),74,3,power=.38,n=32)
    softbox('ffed9a',(0,181,0),(249,23,194),17,3)
    softbox('4b516b',(0,274,0),(123,59,114),27,4)
    for i in [-1,0,1]:softbox('1c233b',(i*57,277,113),(13,27,5),4,7)
    band('f2801b',(0,332,0),X*68,Z*66,13,3)
    face(93,20,196,.08,'a84b28',(-87,201,60),(169,-74,189,.16,'ff956a'),.88)
    arms('e99c2a',233,-105);boots('a65020',111)
    flame(343,101)
    # Twin brass jet stacks and individually animated plumes.
    for s in [-1,1]:
        x=s*324
        softbox('95441c',(x,24,-65),(99,219,99),44,4,power=.72)
        for y in [-127,118,214]:
            band(gold,(x,y,-65),X*102,Z*102,19,4)
        for j in range(3):
            softbox('ffed80',(x,16-45*j,39),(52,9,10),7,6)
        part('Jet'+str(s),'Float',(x,218,-65))
        for j in range(2):
            sweep(gold,[(x,220,-65+64*j,55-27*j),(x+s*48,291,-64+66*j,87-45*j),(x+s*32,376-34*j,-65+58*j,48-28*j),(x+s*111,515-91*j,-65+41*j,2)],6,.8,grad('ff962a','e9291a') if not j else grad('fffb9a','ffca10'))
        part('Float')
        sweep('b4431c',[(0,-250,196,26),(s*151,-190,194,21),(s*248,-155,140,11)],4)
    softbox('722929',(0,-245,203),(47,47,19),9,4,rot(0,0,.785))
    softbox('ffda4a',(0,-245,223),(29,29,9),9,6,rot(0,0,.785))
def polymeron():
    loft('60b9ea',[(-326,247,189),(-293,289,207),(-236,287,206),(152,234,184),(197,221,176),(254,133,126),(298,130,124)],36,3,power=.48,paint=grad('3378ca','d8f6ff'))
    face(93,60,194,.08,'1e639e',(-36,202,59),None,.78)
    arms('359de2',229,-73);boots('2769b6',119)
    pts=[(-87,-226,211),(0,-94,211),(87,-226,211)]
    for i,p in enumerate(pts):
        tube(white,[p,pts[(i+1)%3]],9,6)
        pearl(white,p,9,6)
    softbox(white,(0,-174,216),(8,28,5),4,6)
    tube(white,[(-17,-165,215),(0,-147,215)],7,6)
    # Interlocking polymer chains form a pair of articulated arches.
    for s in (-1,1):
        part('Chain'+str(s),'Float',(s*214,84,-58))
        for j,(x,y,a) in enumerate([(236,86,.88),(339,174,.54),(462,202,0),(576,157,-.78),(604,38,-1.69),(546,-73,-2.36)]):
            u=V((s*cos(a),sin(a),0))
            v=V((-s*sin(a),cos(a),0))
            if j%2:v=.42*v+.91*Z
            band(['1758af','3ae6ec','ff694d'][j%3],(s*x,y,-58),u*107,v*60,21,3,22)
        glint((s*467,265,-35),35)
        part('Float')
    part('Cap','Float',(0,314,0))
    softbox(red,(0,333,0),(151,64,151),19,3,power=1,n=36)
    for j in range(24):
        a=tau*j/24
        softbox('ff6c54',(150*sin(a),332,150*cos(a)),(6,39,5),4,3,rot(0,a))
def ethanolix():
    # Simplified carbon skeleton with explicit hydroxyl group.
    ball('f2b87a',(0,0,0),235,3,shade=grad('c57843','fff4d8'))
    face(83,18,221,.32,'9b4726',(-73,228,48),None,.73)
    # Curling amber surf and clear droplets, separate from the C-C-O-H skeleton.
    for s in [-1,1]:
        part('Surf'+str(s),'Float',(s*92,-170,-75))
        sweep('20b4d6',[(s*73,-165,-97,50),(s*240,-245,-75,78),(s*432,-193,-60,113),(s*552,-32,-53,73),(s*525,129,-55,2)],3,.74,grad('124595','64ffff'))
        sweep('71f4ff',[(s*222,-244,-5,4),(s*404,-174,47,23),(s*530,-39,28,12),(s*548,48,-16,2)],6)
        for x,y,r in [(600,120,40),(626,225,22),(466,-310,29)]:
            pearl('5fdaf2',(s*x,y,0),r,3)
            bead(white,(s*x-r*.4,y+r*.48,r*.76),r*.21)
        part('Float')
    band('e38a2c',(0,214,1),X*120,Z*120,15,4)
    sweep(gold,[(0,214,0,50),(-27,317,0,85),(16,395,0,55),(36,516,0,2)],3,.8,grad('dc6614','ffef79'))
    glint((-37,361,67),28)
    p=V((-310,118,0));q=V((290,114,0))
    tube('7c86a5',[p,(0,0,0),q],29,3,12,1)
    part('Methyl','Float',p);ball(ink,p,194,4,shade=grad('252741','7c839b'))
    part('Oxygen','Float',q);ball(red,q,145,3,shade=grad('ba2632','ff9682'))
    u=q+V((43,215,0))
    tube('a8bed6',[q,u],23,3)
    part('HydroxylH','Oxygen',u);ball(white,u,85,3,shade=grad('b8d7e9','ffffff'))
    part('Float')
    for s in [-1,1]:
        part('Foot'+str(s),'Float',(s*95,-209,0))
        pearl('ac5c36',(s*95,-234,28),(68,53,85),3)
        part('Float')
    for s in [-1,1]:
        part('Gleam'+str(s),'Float',(-360,191,168) if s<0 else (254,178,129))
        glint((-360,191,168) if s<0 else (254,178,129),30)
def kettenor():
    pts=[V((j*284-426,102*(-1)**j,0)) for j in range(4)]
    for j,p in enumerate(pts):
        if j: tube('aab6cb',[pts[j-1],p],42,4,12,1)
        if j==2:part('Tail','Float',p)
        ball('56627a',p,190 if j==0 else 149,4,shade=grad('32314a','a0a9b5'))
    part('Float')
    # A segmented carbon dragon with copper dorsal sails.
    for j,p in enumerate(pts):
        part('Tail' if j>=2 else 'Float')
        h=165 if j==0 else 126
        sweep(gold,[(*(p+Y*h),56),(*(p+Y*(h+78)+X*31),68),(*(p+Y*(h+177)+X*128),2)],4,.75,grad('c33e22','ffd245'))
        if j:
            band('c66e32',p,Y*150,Z*150,17,4)
            band('ffde68',p,Y*167,Z*167,6,6)
        part('Claw'+str(j),'Tail' if j>=2 else 'Float',p-Y*99)
        sweep(ink,[(*(p-Y*89),63),(*(p-Y*194+X*37),52),(*(p-Y*233-X*25),37)],4)
        for k in range(3):
            pearl('ffaf30',p-Y*241-X*42+Z*(k-1)*38,(48,30,24),4)
    part('Tail')
    sweep('2c394f',[(470,-118,0,79),(633,-89,0,61),(685,61,0,34),(655,170,0,3)],4)
    pearl('ff7847',(666,135,0),(58,88,48),6,rot(0,0,.21))
    part('Float')
    for s in (-1,1):
        sweep(gold,[(-464,180,s*89,56),(-509,257,s*111,47),(-613,332,s*142,3)],4,.86,grad('c46519','ffe498'))
    # Place the face on the first carbon.
    part('Head','Float',pts[0])
    for s in [-1,1]:
        x=-426+s*65
        pearl(white,(x,130,176),(48,62,20),6)
        pearl(ink,(x,129,195),(36,52,10),7)
        bead(white,(x-10,149,205),11)
        pearl(pink,(-426+111*s,70,152),(27,13,8),7)
    sweep(white,[(-477,56,177,4),(-426,33,183,8),(-375,56,177,4)],6)
def klimator():
    ball(cyan,(0,0,0),312,3,shade=grad('1678ba','bbf4ff'))
    face(103,14,297,.32,'115da1',(-84,308,59),None,.87)
    for x,y,w,h in [(-161,176,81,56),(-64,216,105,47),(79,193,78,56),(157,167,47,37),(-112,-197,76,45),(104,-200,109,66),(186,-134,58,39)]:
        z=sqrt(312**2-x*x-y*y)
        oval('4ab759',(x,y,z),(w,h,19),0,18,10,rot(-asin(y/312),atan2(x,z),.31))
    # A cold and a warm front meet above the globe.
    for s in (-1,1):
        part('Front'+str(s),'Float',(0,342,-68))
        for x,y,r in [(25,392,92),(134,437,103),(241,392,84),(309,359,51)]:
            oval('5060a0' if s<0 else 'ffb561',(s*x,y,-77),(r*1.25,r,r),3,18,11,paint=grad('27336c','92b7ff') if s<0 else grad('ec5429','fff392'))
        if s<0:
            for j in range(3):
                x=-333-102*j;y=215-81*j
                for a in range(3):
                    d=V((cos(pi*a/3),sin(pi*a/3),0))*52
                    tube(white,[V((x,y,4))-d,V((x,y,4))+d],9,6)
        else:
            for j in range(2):
                x=440+j*97
                tube(gold,[(x,312-59*j,34,27),(x-34,187-59*j,34,22),(x+18,202-59*j,34,22),(x-21,85-59*j,34,2)],2,6,8,1)
        part('Float')
    part('Meter','Float',(342,65,57))
    softbox(white,(342,202,57),(45,179,35),31,6)
    pearl(white,(342,49,57),65,6)
    pearl(red,(342,49,90),46,7)
    softbox('b5dded',(342,208,92),(16,134,6),5,7)
    softbox(red,(342,104,101),(13,56,8),6,7)
    part('Column','Meter',(342,68,101))
    softbox(red,(342,144,101),(13,84,8),6,7)
    part('Float')
    for s in [-1,1]:
        part('Cloud'+str(s),'Float',(s*235,-165,151))
        for x,y,r in [(214,-183,42),(271,-158,65),(332,-189,41)]:
            pearl(white,(s*x,y,151),r,3)
def fotosynthor():
    loft('53b64f',[(-380,4,3),(-262,175,95),(-141,258,147),(28,303,167),(168,273,143),(302,171,94),(459,2,2)],36,3,paint=grad('147440','c2fc81'))
    face(101,43,161,.18,'266b33',(-62,169,61),(171,-44,132,.34,pink),.85)
    for s in [-1,1]:
        for y in [-196,174]:
            sweep('b1eb75',[(0,y,150,9),(s*95,y+42,129,10),(s*177,y+66,89,4)],6)
        part('Leaf'+str(s),'Float',(s*191,-178,0))
        pearl('3caa66',(s*294,-123,-17),(74,185,51),3,rot(0,0,-s*.91))
        tube('aeed73',[(s*199,-189,25),(s*398,-42,21)],7,6)
    part('Float')
    for a,b in [(-346,-108),(148,413)]:
        sweep('a3eb70',[(0,a,55 if a<0 else 154,5),(0,(a+b)/2,126,11),(0,b,155 if b<0 else 41,4)],6)
    # Two tiers of green solar collectors open as butterfly wings.
    for s in [-1,1]:
        part('Leaf'+str(s))
        for j in range(2):
            p=[(s*196,-154,-79,38),(s*391,55-183*j,-87,119-11*j),(s*538,201-254*j,-71,96-13*j),(s*634,394-340*j,-53,2)]
            sweep('2da757',p,3,.44,grad('09724c','b5f848' if not j else '36efbb'))
            sweep('dbff8c',[(x,y,z+1.01*r,r*.08) for x,y,z,r in p],6)
            pearl('ffdf4f',(s*471,134-221*j,41),(46,66,21),6,rot(0,0,-s*.59))
        part('Float')
        sweep('248242',[(s*60,289,0,24),(s*98,446,0,14),(s*173,499,0,5)],3)
        pearl(gold,(s*173,499,0),29,6)
    part('Sun','Float',(294,314,-44))
    pearl(gold,(294,314,-44),76,6)
    for j in range(8):
        t=tau*j/8
        pearl('ffed71',(294+116*cos(t),314+116*sin(t),-44),(24,9,10),6,rot(0,0,t))
def karbonaut():
    loft('52596d',[(-203,303,303),(-179,356,356),(179,356,356),(203,303,303)],6,4,fn=lambda p,a,j:rot(pi/2)@p,paint=grad('232638','727e96'))
    face(108,20,209,0,'36cfb0',None,None,.83)
    sweep(white,[(-71,-69,210,4),(0,-104,211,9),(71,-69,210,4)],6)
    for s in [-1,1]:
        softbox(ink,(s*107,125,208),(62,14,8),8,7,rot(0,0,s*.27))
    # Orbital pilot suit, ceramic helmet and methane-blue boot jets.
    for s in (-1,1):
        softbox(white,(s*288,4,125),(57,122,89),38,4)
        softbox('0f4e74',(s*294,4,212),(33,86,15),14,4)
        for j in [-1,0,1]:softbox(cyan,(s*294,j*41,230),(22,7,6),4,6)
        part('Booster'+str(s),'Float',(s*212,-204,-128))
        softbox('f6e5c4',(s*235,-315,-125),(82,135,95),33,4)
        band('283058',(s*235,-435,-125),X*83,Z*90,22,4)
        sweep(cyan,[(s*235,-443,-125,56),(s*235,-499,-125,62),(s*235,-617,-125,2)],6,.91,grad('e6ffff','2770ef'))
        part('Float')
    sweep(white,[(-303,56,123,53),(-202,232,140,68),(0,293,151,81),(202,232,140,68),(303,56,123,53)],4,.88,grad('95b2dc','ffffff'))
    softbox(gold,(0,270,231),(44,44,12),11,4,rot(0,0,pi/4))
    glint((-12,286,246),26)
    part('Cycle','Float',(0,0,0))
    for j in range(12):
        t=tau*j/12
        def arc(u):return V((423*cos(u),423*sin(u),0))
        tube('40e194',[arc(t+.04*i) for i in range(10)],14,6,9,1)
        if j%3==0:
            end=arc(t+.395)
            for s in [-1,1]:tube('b5ff84',[end,arc(t+.23)*(1+.09*s)],13,6)
builders=(methanius,butanix,polymeron,ethanolix,kettenor,klimator,fotosynthor,karbonaut)
{f.__name__:f for f in builders}[species]()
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

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Tilt Spin','Flicker Blaze','Twist Pop','Sway Shine','Wiggle Flex','Drift Warm','Flutter Bloom','Rotate Cycle']))[species].split()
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
    track('Float','rotation',lambda t,b:(.04*sin(t),.09*sin(t)+a*.17*sin(t)+(h*t if species=='methanius' else 0),(.018+.07*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in [-1,1]:
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if 'Arm'+tag in bone:turn('Arm'+tag,lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*.85*b+h*.75*b)))
        if species=='ethanolix':turn('Gleam'+tag,lambda t,b:(0,0,s*(.18*sin(t)+h*t)))
        if species=='klimator':shift('Cloud'+tag,lambda t,b:(s*31*b,(14+55*a)*b,0))
        if species=='fotosynthor':turn('Leaf'+tag,lambda t,b:(.1*sin(t),0,s*(.1+.36*a+.58*h)*sin(2*t)))
        for node in ('Jet','Chain','Surf','Front','Booster'):
            if node+tag in bone:
                turn(node+tag,lambda t,b:(.09*sin(t),s*(.12+.32*a)*sin(t),s*(.035+.08*a+.18*h)*sin(2*t)))
    if species=='methanius':
        for j in range(4):
            axis=bone['Hydrogen'+str(j)]['pivot'].normalized()
            turn('Hydrogen'+str(j),lambda t,b:Matrix.Rotation(t*(2 if h else 1),3,axis).to_quaternion())
    if species=='kettenor':
        for j in range(4):
            turn('Claw'+str(j),lambda t,b:(0,0,(-1)**j*(.1+.48*a+.32*h)*sin(2*t)))
    if species=='butanix':turn('Flame',lambda t,b:(.08*sin(t),.1*sin(t),(.1+.19*a+.24*h)*sin(3*t)))
    if species=='polymeron':
        shift('Cap',lambda t,b:(0,(5+24*a+95*h)*b,0))
        turn('Cap',lambda t,b:(0,.16*sin(t)+a*.9*b+h*t,0))
    if species=='kettenor':turn('Tail',lambda t,b:(0,.22*sin(t),(.1+.25*a+.56*h)*sin(t)))
    if species=='klimator':shift('Column',lambda t,b:(0,(4+70*h)*b,0))
    if species=='fotosynthor':turn('Sun',lambda t,b:(0,0,.24*sin(t)+h*t))
    if species=='karbonaut':turn('Cycle',lambda t,b:(0,.12*sin(t),.14*sin(t)+a*.8*sin(t)+h*t))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)


