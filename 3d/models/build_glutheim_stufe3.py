"""Blender 4.3: blender -b -t 2 -P build_glutheim_stufe3.py -- ./out glimmaron
IDs: glimmaron oxidon knallaron kalkaron luftikon brandor kugelion oxygenix. Independent build based on the Glutheim models."""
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
def sparks(color):
    for s in (-1,1):
        part('Spark'+str(s),'Float',(s*330,244,20))
        for x,y,r in [(330,244,20),(294,314,12),(379,273,8)]:
            pearl(color,(s*x,y,20),(r*.72,r*1.5,r*.8),6,rot(0,0,-s*.4))
        part('Float')
def glimmi():
    loft(rust,[(-328,255,208),(-303,352,275),(-180,377,315),(14,353,316),(147,306,268),(235,207,171),(269,102,92),(275,1,1)],32,paint=grad('b01f19','ffb843'))
    face(125,12,299,.33,gold,(-107,324,62),(214,-84,263,.49,gold))
    boots('592235',141);arms('bd4523',334,-124)
    for s in (-1,1):
        sweep('ffdb49',[(s*199,213,122,5),(s*170,158,228,13),(s*229,143,199,9),(s*220,93,233,2)],6)
        sweep(gold,[(s*136,-304,258,8),(s*98,-230,288,11),(s*152,-193,289,3)],6)
    flame(266,150);sparks('ffb122')
def oxi():
    loft('677394',[(-329,298,222),(-257,365,286),(66,388,295),(231,268,237),(276,191,173)],12,power=.47,paint=grad('191931','546486'))
    for s in (-1,1):
        softbox('262746',(s*127,108,301),(84,17,14),10,7,rot(0,0,s*.26))
        for j in range(3):bead('c0e0fc',(s*(238+j*21),-123+24*j,280-j*5),11-j*2)
        part('Plate'+str(s),'Float',(s*317,-78,0))
        softbox('53658c',(s*368,-99,57),(92,138,130),38,3,rot(0,.1,s*.31),.48,8)
        softbox('9fbad7',(s*385,-62,61),(92,20,131),14,3,rot(0,.1,s*.31),.48,8)
        part('Float')
    face(122,-5,294,.1,cyan,(-132,304,58),None,.88)
    loft('b1c6e4',[(79,1,1,0,292),(198,123,37,0,260),(270,177,36,0,179)],8,3)
    boots('343955',162)
def knalli():
    ball(cyan,(0,20,0),(322,373,322),4,shade=grad('163fba','d9faff'))
    face(114,34,303,.35,'2363cb',None,(190,-69,252,.6,pink))
    pearl(ink,(0,-115,303),(48,42,16),7);pearl(pink,(0,-132,316),(26,14,6),7)
    streak(-144,225,230,60)
    part('Knot','Float',(0,-326,0))
    loft('315bd2',[(-423,79,63),(-370,28,21),(-316,57,51)])
    band(gold,(0,-360,0),X*54,Z*49,15)
    sweep(gold,[(0,-397,0,8),(29,-476,0,10),(-23,-540,10,6),(0,-581,7,3)])
    part('Star','Float',(158,422,18))
    for j in range(4):pearl('ffdd27',(158,422,18),(20,105 if j%2==0 else 58,20),6,rot(0,0,j*pi/4))
    glint((158,422,41),47)
def kalki():
    loft(white,[(-330,219,219),(-309,271,271),(-245,286,286),(44,286,286),(62,289,289),(75,286,286),(304,286,286)],40,3,paint=lambda c,p,a,t,j:rgb(['a4c6df','d0dbe4','fffdef','fdfbed','e4ffff','9bdefb','defeff'][j]))
    band('70bce7',(0,309,0),X*291,Z*291,37,3)
    oval('7cc8eb',(0,312,0),(270,13,270),3,36)
    face(105,12,271,.37,'306999',(-99,294,61),(178,-84,227,.68,pink),.85)
    arms('8ec9e9',271,-95);boots('73a9d8',121)
    for s in [-1,1]:
        part('Bubble'+str(s),'Float',(134*s,335,0))
        for x,y,r in [(134,473,41),(67,571 if s==1 else 528,24),(225,526,15)]:
            pearl('a6eafa',(s*x,y,0),r,4);bead(white,(s*x-r*.32,y+r*.42,r*.84),r*.21)
def lufti():
    ball(white,(0,3,0),(339,263,266),shade=grad('65baff','ffffff'))
    for x,y,r in [(-307,-9,151),(292,12,178),(-147,147,167),(96,182,196)]:
        ball(white,(x,y,-34),(r,r,r),shade=grad('94caeb','ffffff'))
    face(114,11,255,.28,'2675ae',(-86,257,65),(189,-58,219,.45,pink),.89)
    for s in [-1,1]:
        part('Wind'+str(s),'Float',(s*265,-150,22))
        sweep('7ce2ff',[(s*51,-309,6,2),(s*276,-250,34,14),(s*433,-160,53,18),(s*410,-96,83,14),(s*370,-131,90,3)],6)
def brandi():
    loft('af5935',[(-315,249,249),(-290,300,300),(236,300,300),(260,282,282)],32,paint=grad('421e18','be7440'))
    oval('ffc078',(0,259,0),(284,12,284),0,36)
    for r in [111,181,244]:band('af6734',(0,268,0),X*r,Z*r,6)
    for j in range(18):
        a=j*tau/18
        if cos(a)>.74:continue
        sweep('76392b',[(sin(a+d)*299,y,cos(a+d)*299,r) for d,y,r in [(0,-288,4),(.05,-108,13),(-.02,47,9),(0,227,4)]])
    face(104,14,283,.35,'ad4b29',(-92,307,64),(181,-77,239,.67,'ff936a'))
    arms('a05a2e',282,-105);boots('713627',125);flame(268,178)
def kugeli():
    ball('ff533e',(0,0,0),(292,292,292),4,shade=grad('940923','ff6358'))
    face(101,14,276,.35,'b51d44',(-94,282,63),(175,-77,222,.67,'ffb6bc'),.88)
    streak(-130,181,194,44)
    for s in [-1,1]:
        part('Link'+str(s),'Float')
        p=V((s*389,302,0))
        tube('5e79a7',[(0,0,0),p],28,3,16)
        ball(white,p,(149,149,149),3,shade=grad('a0c9e6','ffffff'))
        for x in [-34,34]:softbox('25355a',p+V((x,0,144)),(11,54,9),6,7)
        softbox('25355a',p+Z*147,(37,11,9),6,7)
def oxygenia():
    ball(cyan,(0,0,0),(289,303,255),3,shade=grad('2323aa','e1ffff'))
    face(105,22,241,.3,'4923ac',(-73,254,64),(175,-54,203,.58,gold),.88)
    for s in [-1,1]:
        part('Wing'+str(s),'Float',(s*209,-112,-69))
        for j in range(3):
            sweep(cyan,[(s*118,-226,-88,37),(s*(308+j*17),-104-j*38,-60+j*38,95-j*10),(s*(470+j*24),83-j*97,-67+j*32,71-j*9),(s*(643+j*30),402-j*173,-37+j*39,2)],3,.64,grad('4231b1',['74ecff','b1efff','ffffff'][j]))
        glint((s*382,45,41),39)
    part('Crest','Float',(0,220,0))
    sweep(cyan,[(0,172,0,109),(-30,301,-10,132),(31,427,-15,76),(22,681,-40,2)],3,.74,grad('4783ea','dcffff'))
    band(gold,(0,394,0),X*216,Z*172,12,6)
    glint((0,374,183),57)
    part('Float')
    sweep(white,[(0,-376,0,4),(0,-240,177,75),(0,-149,225,2)],6,.38)
builders=(glimmi,oxi,knalli,kalki,lufti,brandi,kugeli,oxygenia)
evolved=species
evo_ids="glimmaron oxidon knallaron kalkaron luftikon brandor kugelion oxygenix".split()
species=builders[evo_ids.index(evolved)].__name__
{f.__name__:f for f in builders}[species]()
part('Float')
def shard(base,tip,w,low,high,k=3,n=6):
    p=V(base);d=V(tip)-p
    A=Y.rotation_difference(d.normalized()).to_matrix()
    loft(low,[(0,w*.45,w*.35),(.31,w,w*.69),(.64,w*.68,w*.56),(1,1,1)],n,k,fn=lambda q,a,j:p+A@V((q.x,q.y*d.length,q.z)),paint=grad(low,high))
if species=='glimmi':
    for s in [-1,1]:
        part('Torch'+str(s),'Float',(s*216,155,0))
        for j in [0,1]:
            sweep(gold,[(s*195,123,74*j,64-24*j),(s*281,242,74*j,98-59*j),(s*244,351-42*j,74*j,61-37*j),(s*335,491-126*j,74*j,2)],6,.78,grad('ff4312','ffbd12') if not j else grad('fffdae','ff8e15'))
        part('Float')
        softbox('7d2232',(s*120,127,263),(80,15,12),9,7,rot(0,s*.38,s*.24))
        for j in range(2):
            shard((s*295,-83-j*97,24),(s*489,68-j*142,3),88,'51162a','b53422')
        sweep('ffb317',[(0,-250,291,5),(s*94,-169,306,16),(s*170,-177,278,4)],6)
if species=='oxi':
    part('Crest','Float',(0,236,0))
    shard((0,203,21),(0,548,-30),92,'41587d','e9ffff',4)
    for s in [-1,1]:
        shard((s*188,160,-15),(s*453,458,-66),99,'617794','ecfdff',4)
        part('Plate'+str(s))
        softbox('283858',(s*411,-59,6),(137,192,171),43,4,rot(0,0,s*.24),.4,8)
        for j in range(3):
            softbox('91a9cd',(s*(380+28*j),49-89*j,186),(117,26,23),18,4,rot(0,0,s*.28))
        part('Float')
        shard((s*211,-254,220),(s*301,-119,318),43,'6798cd','bdedff')
    oval(cyan,(0,196,295),(40,55,18),6,6,5)
if species=='knalli':
    for s in [-1,1]:
        part('Balloon'+str(s),'Float',(s*252,-128,-99))
        p=V((s*372,226,-76))
        sweep('87dfff',[(s*232,-143,-83,9),(s*358,-77,-66,10),(s*372,72,-76,9)])
        ball('238fc4',p,(145,176,145),4,shade=grad('4751ca','aeeaff'))
        streak(s*372-49,286,53,33)
        loft('446ab6',[(12,33,26,s*373,-76),(57,16,19,s*373,-76),(80,39,29,s*373,-76)])
        glint((s*508,55,-41),40)
    part('Float')
    for s in [-1,1]:
        pearl('fc5848',(s*59,-323,123),(71,48,42),3,rot(0,0,s*.29))
    pearl(gold,(0,-317,151),38,4)
if species=='kalki':
    part('Foam','Float',(0,322,0))
    for x,y,z,r in [(-211,338,0,86),(-102,379,0,96),(20,392,-12,136),(146,364,4,89),(234,334,2,68),(-132,341,156,72),(17,363,144,99),(144,345,157,72)]:
        ball(white,(x,y,z),r,3,shade=grad('93c6f3','ffffff'))
    part('Float')
    band('609ccb',(0,-244,0),X*286,Z*286,17,3)
    for s in [-1,1]:
        for j in range(4):
            x=s*(223+17*(j%2));z=sqrt(286**2-x*x)
            softbox('488cbd',(x,119+45*j,z),(30 if j%2 else 43,7,6),4,3,rot(0,s*.96))
        glint((s*152,-169,251),37)
if species=='lufti':
    for s in [-1,1]:
        part('Gale'+str(s),'Float',(s*298,15,-42))
        for j in range(3):
            sweep('77dbfd',[(s*221,-72-j*32,-67,55),(s*444,76-j*85,-67,79),(s*575,107-j*96,-37,41),(s*(708-47*j),225-j*140,0,2)],3,.64,grad('4b8cdc','f0ffff'))
            sweep(white,[(s*318,47-j*78,119,4),(s*446,99-j*88,59,18),(s*(625-j*46),167-j*132,33,2)],6)
        part('Float')
        sweep('3285c5',[(s*37,93,250,3),(s*100,118,226,14),(s*170,127,183,3)],7)
    part('Jet','Float',(0,-240,0))
    for j in range(3):
        band('b1f5ff',(0,-235-j*57,0),X*(227-j*58),Z*(174-j*46),14-j*2,6)
if species=='brandi':
    for s in [-1,1]:
        part('Log'+str(s),'Float',(s*251,-115,-56))
        p=V((s*409,223,-68));q=V((s*226,-145,-66))
        tube('753321',[q,p],84,3,16,1)
        oval('ffb864',p,(82,16,81),3,20,8,rot(.37,0,-s*.44))
        for j in range(2):
            sweep(gold,[(s*396,173,10*j-55,47),(s*442,290,44*j-55,76-j*41),(s*402,399-j*43,49*j-55,40-j*21),(s*478,508-97*j,46*j-55,2)],6,.71,grad('ff3814','ffce2d') if not j else grad('ffdd61','fff5cc'))
        part('Float')
        sweep('491c28',[(s*35,105,287,3),(s*96,131,284,16),(s*168,143,246,2)],7)
        sweep('ff7a18',[(s*118,-255,278,4),(s*162,-176,254,13),(s*199,-209,223,6)],6)
    for y in [-266,199]:
        band('432532',(0,y,0),X*302,Z*302,29,4)
        for j in range(10):
            t=tau*j/10
            pearl(gold,(324*sin(t),y,324*cos(t)),16,4)
if species=='kugeli':
    for s in [-1,1]:
        p=V((s*374,-295,0))
        part('Satellite'+str(s),'Float',p)
        ball(white,p,149,3,shade=grad('1b2034','717f8e') if s<0 else grad('be1533','ff8a70'))
        if s<0:
            tube(white,[p+V((46*cos(t),56*sin(t),146)) for t in [.71+i*(tau-1.42)/24 for i in range(25)]],12,6,9,1)
        else:band(white,p+Z*146,X*43,Y*54,12,6)
    part('Orbit','Float')
    band('ffcf51',(0,0,-196),X*465,Y*406,11,6)
    for s in [-1,1]:glint((s*465,0,-196),39)
if species=='oxygenia':
    for s in [-1,1]:
        part('Wing'+str(s))
        for j in range(2):
            sweep('47cdff',[(s*424,87-j*134,-29,66),(s*(548+j*38),260-j*149,-55,102),(s*(519+j*97),408-j*141,-26,69),(s*(625+j*93),614-j*182,-44,2)],6,.7,grad('2564ec','a3ffff'))
            sweep(white,[(s*462,167-j*135,41,14),(s*(552+j*63),286-j*168,33,34),(s*(544+j*92),434-j*158,29,2)],6)
        part('Float')
        sweep(gold,[(0,146,224,10),(s*116,164,188,15),(s*221,178,41,2)],4)
        part('Train'+str(s),'Float',(s*111,-194,-78))
        sweep(cyan,[(s*78,-144,-148,43),(s*181,-271,-88,68),(s*316,-326,-103,48),(s*473,-242,-89,2)],4,.72,grad('2936c8','60ffff'))
    part('Crest')
    for s in [-1,1]:shard((s*47,311,0),(s*186,544,10),66,'1d75d4','deffff',4)
    part('Float')
    oval('7b3cee',(0,166,224),(32,44,23),4,6,6)
    glint((0,182,251),19)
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

modes=['Idle']+['Stoke Ember','Brace Quake','Bob Pop','Swirl Foam','Glide Gust','Crackle Blaze','Swing Spin','Soar Aurora'][builders.index(next(f for f in builders if f.__name__==species))].split()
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
    air=species in ('knalli','lufti','kugeli','oxygenia')
    leap=84 if air else 52
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        if species=='glimmi':shift('Spark'+str(s),lambda t,b:(s*58*b,(32+83*a+134*h)*b,26*sin(t)))
        if species=='oxi':turn('Plate'+str(s),lambda t,b:(.24*b,0,s*(.09+a*.5+h*.78)*sin(2*t)))
        if species=='kalki':shift('Bubble'+str(s),lambda t,b:(s*(29+a*68)*sin(t),(14+h*41)*b,39*sin(t)))
        if species=='lufti':turn('Wind'+str(s),lambda t,b:(.4*sin(t),s*.25*sin(t),s*(.2+.22*a+.7*h)*b))
        if species=='kugeli':turn('Link'+str(s),lambda t,b:(.1*sin(t),.18*sin(t)+h*.21*b,s*(.05+.1*a)*sin(t)))
        if species=='oxygenia':turn('Wing'+str(s),lambda t,b:(.21*sin(t),s*.25*sin(t),s*(.08+.17*a+.25*h)*sin(2*t)))
    if 'Flame' in bone:
        turn('Flame',lambda t,b:(.11*sin(t),.25*sin(t),(.12+.26*a)*sin(3*t)))
        shift('Flame',lambda t,b:(0,(18+64*h)*b,0))
    if species=='oxygenia':turn('Crest',lambda t,b:(0,0,(.1+.2*a+.25*h)*sin(t)))
    if species=='knalli':
        turn('Star',lambda t,b:(0,0,.4*sin(t)+h*t))
        turn('Knot',lambda t,b:(0,0,(.24+.5*a)*sin(t)))
    for s in [-1,1]:
        tag=str(s)
        if species=='glimmi':turn('Torch'+tag,lambda t,b:(0,.16*sin(t),s*(.12+.18*a+.21*h)*sin(2*t)))
        if species=='knalli':turn('Balloon'+tag,lambda t,b:(.09*sin(t),0,-s*(.08+.14*a+.22*h)*b))
        if species=='lufti':turn('Gale'+tag,lambda t,b:(0,0,s*(.09+.13*a+.18*h)*sin(2*t)))
        if species=='brandi':turn('Log'+tag,lambda t,b:(.07*sin(t),0,-s*(.08+.16*a+.25*h)*b))
        if species=='kugeli':shift('Satellite'+tag,lambda t,b:(s*31*b,(23+48*h)*sin(t),s*(42+135*a)*sin(t)))
        if species=='oxygenia':turn('Train'+tag,lambda t,b:(.16*sin(t),s*.17*b,s*(.11+.28*h)*sin(2*t)))
    if species=='oxi':shift('Crest',lambda t,b:(0,(10+46*h)*b,0))
    if species=='kalki':shift('Foam',lambda t,b:(0,(11+22*a+34*h)*b,0))
    if species=='lufti':turn('Jet',lambda t,b:(.21*sin(t),t*h,.16*sin(t)))
    if species=='kugeli':turn('Orbit',lambda t,b:(0,0,.14*sin(t)+h*t))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(evolved+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(evolved+'.blend')).resolve()),compress=True)

