"""Blender 4.3: blender -b -t 2 -P build_funkenstadt_stufe3.py -- ./out funkaro
IDs: funkaro glueharon kuehlaron blaeschaton rostodon zuendaron akkuron karamelion feuerfenix energeonis. Independent build, using the original Funkenstadt geometry as the starting point."""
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
def funki():
    ball(gold,(0,18,0),(358,353,358),3,shade=grad('ed6607','fff153'))
    face(128,85,329,.36,'9a451c',(-36,361,72),(219,-35,284,.63,'ff9959'))
    arms('ffd040',313,-67);boots('e87518',147)
    part('Tail','Float',(225,-111,-91))
    pts=[(225,-111,-91),(559,16,-75),(456,84,-68),(627,254,-53),(486,202,-41),(554,359,-38)]
    for c,w,d in [('df6c00',38,0),('ffe838',24,23)]:
        for a,b in zip(pts,pts[1:]):tube(c,[V(a)+Z*d,V(b)+Z*d],w,6,9,1)
        for p in pts:bead(c,V(p)+Z*d,w)
    glint(pts[-1],63)
    for i in [-1,0,1]:
        part('Spark'+str(i),'Float',(i*141,276,0))
        end=(i*267,598-90*abs(i),5)
        tube(gold,[(i*141,276,0),end],19,6,10)
        pearl('ff8d11',end,47,3)
        bead('fff681',V(end)+Z*30,26)
    part('Float')
    for s in [-1,1]:
        sweep('fff6ae',[(s*19,-146,321,7),(s*58,-188,292,15),(s*111,-157,292,4)],6)
def gluehli():
    ball('ffed80',(0,178,0),(385,377,385),5,shade=grad('ff8c09','fffde0'))
    face(117,222,366,.31,'bf6714',(108,386,76),(211,104,320,.59,'ff9a5a'))
    streak(-193,395,247,68)
    loft('e39727',[(-261,154,154),(-192,174,174),(-101,246,246)],26,3)
    loft('51667c',[(-411,80,80),(-384,111,111),(-351,155,155),(-218,172,172),(-179,161,161)],26,4)
    for i in range(3):band('b3cfde',(0,-333+53*i,0),X*(149+i*9),Z*(149+i*9),21,4,26)
    for s in [-1,1]:
        tube('fff9bb',[(s*102,-162,146),(s*120,-50,290),(s*105,20,339),(s*65,35,356),(s*33,16,351),(0,32,365)],9,6,8,3)
    part('Halo','Float',(0,178,-57))
    for i in range(10):
        a=tau*i/10
        oval('ffcc38',(509*sin(a),178+509*cos(a),-57),(32,115,31),6,7,5,rot(0,0,-a))
def kuehli():
    softbox('b5e7ff',(0,39,0),(347,344,281),151,5,power=.50,n=36)
    for i,p in enumerate(cur['v']):cur['color'][i]=mix('2365cc','efffff',(p.y+298)/642)
    face(127,113,282,.13,'2569c9',(5,289,68),(213,5,258,.43,'75b6ff'))
    arms('72c4ee',309,-90);boots('4487d9',153,78)
    tube(white,[(-204,281,210),(-148,305,224),(-65,310,229)],15,6,8)
    part('Snow','Float',(0,-136,282))
    for i in range(6):
        a=tau*i/6
        u=V((sin(a),cos(a),0));p=V((0,-136,282))
        tube(white,[p,p+u*105],10,6)
        for s in [-1,1]:tube(white,[p+u*58,p+u*84+V((u.y,-u.x,0))*26*s],7,6)
    bead(cyan,p+Z*8,24)
    for s in [-1,1]:
        part('Mist'+str(s),'Float',(s*293,-225,0))
        sweep(white,[(s*315,-238,99,3),(s*378,-282,94,14),(s*362,-338,86,8),(s*395,-360,79,1)],6)
def blaeschi():
    def soap(p,r):
        def hue(c,q,a,t,j):
            v=(q-V(p))/r
            return mix(mix('219fc4','cdffff',.95-.73*(1-v.z*v.z)+v.y*.25),'eda6ec',max(0,-v.y-.34)*.91)
        ball(cyan,p,r,5,shade=hue)
        streak(*(V(p)+r*V((-.47,.55,.698))),r*.21)
        bead(white,V(p)+r*V((.47,-.54,.706)),r*.068)
    soap((0,35,0),386)
    face(121,66,368,.31,'19869d',(-45,384,83),(207,-63,316,.61,pink))
    for s in [-1,1]:
        part('Bubble'+str(s),'Float',(s*395,358,0))
        soap((s*395,358,0),136+25*s)
        bead('cbffff',(s*479,213,5),31)
def rostel():
    rows=[(-316,326,276),(-290,385,311),(-62,433,356),(34,423,346),(221,312,263),(292,113,116)]
    loft(rust,rows,18,4,.65,paint=grad('542033','df7439'))
    face(133,29,346,.18,'ffc452',(-133,351,79),None)
    boots('64332b',169,78,100);arms(rust,391,-67,7,72)
    for s in [-1,1]:
        sweep('522138',[(s*56,125,321,6),(s*126,155,297,19),(s*191,183,266,3)],7)
        for j in range(4):
            pearl(['773425','cc6629'][j%2],(s*(277+j*20),-178+j*54,286-j*8),(29-j*3,19,17),0)
        for x in [81,217]:pearl('713328',(s*x,-71,-343),(42,49,17))
    part('Nail','Float',(0,221,0))
    loft('81716b',[(218,69,69),(614,64,64),(623,144,136),(695,144,136),(712,135,125)],12,4,paint=grad('9f4020','aab7bf'))
    band('be592b',(0,311,0),X*68,Z*68,14,4,16)
def zuendel():
    loft('edbc70',[(-361,68,61),(19,83,76),(124,94,77)],16,0,.45,paint=grad('975326','ffe999'))
    ball('e83727',(0,236,0),(303,311,292),3,shade=grad('881334','ff6145'))
    face(109,249,277,.35,'ffc342',(148,282,61),(182,154,219,.64,'ffb078'),.88)
    arms('da3620',234,99,10,49);boots('bc2634',97,33,81)
    flame(522,172)
    for s in [-1,1]:
        part('Cinder'+str(s),'Float',(s*143,645,0))
        bead(gold,(s*143,642,0),17);glint((s*102,709+32*s,4),16)
def akkuli():
    loft('2bb673',[(-321,227,183),(-300,279,223),(-234,301,238),(378,301,238),(453,273,213),(468,231,173)],32,3,.43,paint=grad('07514f','69f7a5'))
    softbox('1e3755',(0,319,0),(309,47,245),16,4,power=.45,n=28)
    softbox('95b3cb',(0,493,0),(108,59,107),22,4)
    face(114,125,242,.12,'228456',(21,247,52),(192,38,227,.38,pink),.86)
    arms('159d6a',271,-48);boots('243553',134,37)
    part('Charge','Float',(0,-135,249))
    for p,q in [((39,-42),(-50,-148)),((-50,-148),(39,-148)),((39,-148),(-29,-242))]:
        tube('ffda32',[(*p,249),(*q,249)],18,6,8,1)
    for j in range(4):softbox('8bff89',((j-1.5)*53,319,248),(20,21,5),4,6)
def karamello():
    rows=[(-351,94,93),(-312,269,253),(-247,340,324),(-115,377,361),(14,361,348),(159,302,289),(308,217,207),(453,106,98),(575,5,5)]
    loft('d99731',rows,34,3,paint=grad('803314','ffde74'))
    face(119,-24,347,.32,'8d4419',(-137,369,68),(208,-137,302,.61,pink))
    arms('e18b28',316,-61);boots('803713',145,78)
    streak(-128,188,253,66)
    part('Syrup','Float',(0,195,0))
    loft('89401a',[(179,307,292),(316,224,210),(450,120,112),(521,60,54),(562,33,31),(598,3,3)],32,3,fn=lambda p,a,j:p+V((52*(j/5)**3,(-78*(.5+.5*cos(5*a))**4 if j==0 else 0),0)),paint=grad('9a4115','ffbc45'))
    for i in range(5):
        a=tau*i/5
        pearl('a14a15',(309*sin(a),145,295*cos(a)),(29,66,27),3)
def fenix():
    ball('ff9225',(0,55,0),(328,357,316),3,shade=grad('c62322','fff273'))
    pearl('ffdf80',(0,-153,191),(158,137,94))
    eyes('Float',115,120,294,.35,'4585fa',.95)
    loft('e97611',[(-103,4,9,0,357),(-25,79,71,0,318),(9,64,59,0,307)],8,3,paint=grad('da4515','fff47a'))
    for s in [-1,1]:
        sweep('933023',[(s*45,203,286,3),(s*117,239,250,17),(s*183,251,181,2)],7)
        part('Wing'+str(s),'Float',(s*220,16,0))
        for i in range(5):
            x=788-i*19;y=739-i*151
            sweep('ff6222',[(s*218,46,-42,68),(s*411,y*.42-22,-66,104),(s*(x-39),y-82,-90,64),(s*x,y,-88,2)],3,.82,grad('b72129','ff9c12'))
            sweep('ffb324',[(s*235,34,10,31),(s*402,y*.41,17,69),(s*(x-71),y-116,-22,2)],6,.64,grad('ff7b12','fff466'))
        sweep('2970da',[(s*261,-8,56,22),(s*370,36,77,39),(s*457,100,63,2)],5,.62,grad('2936a9',cyan))
        glint((s*362,46,109),17)
        part('Train'+str(s),'Float',(s*84,-187,-110))
        for j in range(2):
            sweep('f23a23',[(s*78,-174,-110,48),(s*144,-281,-255,81),(s*(274+j*50),-324+j*94,-415,59),(s*458,-383+j*143,-581,3)],3,.87,grad('ef2d18','ffe164'))
    flame(359,159)
def energeon():
    ball('4361e9',(0,166,0),395,5,shade=lambda c,p,a,t,j:mix('340e91','69daff',.52+.42*sin(p.y*.005)+.1*cos(a)))
    face(128,203,376,.32,'7854db',(87,393,78),(217,84,321,.57,'ff9fc4'),1.08)
    for s in [-1,1]:
        sweep(gold,[(0,384,336,18),(s*91,419,299,14),(s*185,428,237,2)],4)
        glint((s*232,94,345),16)
    oval('fff286',(0,388,351),(36,57,20),6,5,4)
    part('Aura','Float',(0,166,0))
    band(gold,(0,166,-140),X*539,Y*539,14,4,56)
    band('fff483',(0,166,-140),X*561,Y*561,5,6,56)
    for i,c in enumerate(['ff5037','ffcf18','35decf','27b961','b77aff']):
        a=i*tau/5
        v=X*sin(a)+Y*cos(a);o=Y*166-Z*140
        tube(c,[o+v*312,o+v*650],36,6,10,1)
        p=o+v*639
        oval(c,p,85,5,16,10)
        band(gold,p,X*94,Y*94,12,4,20)
        bead(white,p+V((-20,32,74)),15)
        glint(o+V((sin(a+.63),cos(a+.63),0))*539,37)
    part('Crown','Float',(0,507,0))
    band(gold,(0,531,0),X*146,Z*146,20,4)
    for j in range(5):
        a=tau*j/5
        p=V((170*sin(a),658,170*cos(a)))
        tube(gold,[(137*sin(a),526,137*cos(a),61),(*p,7)],2,4,7)
        bead('fff5ac',p,19)
builders=(funki,gluehli,kuehli,blaeschi,rostel,zuendel,akkuli,karamello,fenix,energeon)
evolved=species
evo_ids="funkaro glueharon kuehlaron blaeschaton rostodon zuendaron akkuron karamelion feuerfenix energeonis".split()
species=builders[evo_ids.index(evolved)].__name__
{f.__name__:f for f in builders}[species]()
part('Float')
def shard(base,tip,w,low,high,k=3,n=6):
    p=V(base);d=V(tip)-p
    A=Y.rotation_difference(d.normalized()).to_matrix()
    loft(low,[(0,w*.45,w*.35),(.31,w,w*.69),(.64,w*.68,w*.56),(1,1,1)],n,k,fn=lambda q,a,j:p+A@V((q.x,q.y*d.length,q.z)),paint=grad(low,high))
def bolt(path):
    for c,r,z in [('ed6d10',29,0),('fff269',17,23)]:
        for i in range(len(path)-1):tube(c,[V(p)+Z*z for p in path[i:i+2]],r,6,9,1)
        for p in path:pearl(c,V(p)+Z*z,r,6)
def gem(p,r,c):
    oval(c,p,(r,r*1.35,r*.47),4,7,5)
    glint(V(p)+V((-r*.18,r*.39,r*.42)),r*.39)
if species=='funki':
    part('Star','Float',(0,43,-146))
    for j in range(9):
        a=tau*j/9
        d=V((sin(a),cos(a),0));p=V((0,43,-146))
        shard(p+220*d,p+(618 if j%3==0 else 538)*d,123,'f37418','fff570',6,5)
    for s in [-1,1]:
        part('Arc'+str(s),'Float',(s*272,67,61))
        bolt([(s*275,65,57),(s*447,141,54),(s*409,188,51),(s*537,277,49)])
    part('Float');gem((0,234,298),43,'ff5d21')
if species=='gluehli':
    part('Halo')
    band('ffb618',(0,178,-71),X*437,Y*437,15,6,52)
    for j in range(10):
        a=tau*(j+.5)/10
        p=V((0,178,-71));u=V((sin(a),cos(a),0))
        shard(p+u*391,p+u*515,43,'ff9113','ffe957',6)
        glint(p+u*502,26)
    part('Float')
    for s in [-1,1]:
        sweep('d47019',[(0,364,333,12),(s*94,386,334,14),(s*223,391,225,2)],4)
    gem((0,364,344),37,'ff9721')
if species=='kuehli':
    part('Glacier','Float',(0,308,0))
    for j in range(-2,3):
        shard((115*j,275,-26),(177*j,715-abs(j)*112,-54),112-abs(j)*13,'2061cd','deffff',4)
        glint((177*j,681-abs(j)*112,-33),36)
    for s in [-1,1]:
        part('Blade'+str(s),'Float',(s*308,-17,0))
        for j in range(3):shard((s*278,-91-j*47,22),(s*(508+j*26),221-j*128,46),70,'1254ab','8aeaff',4)
    part('Float');gem((0,259,260),47,'1685ed')
if species=='blaeschi':
    part('Float')
    for s in [-1,1]:
        part('Foam'+str(s),'Float',(s*300,-180,0))
        for j,(x,y,r) in enumerate([(378,-152,132),(274,-283,91),(108,-362,82),(495,-46,58)]):
            p=V((s*x,y,16))
            ball('53cde0',p,r,5,shade=grad('7855e0','c9fffc'))
            streak(*(p+V((-.4,.46,.78))*r),r*.24)
        part('Bubble'+str(s))
        pearl('9b8bf9',(s*258,481,-53),72,4);glint((s*258,499,12),28)
    part('Tiara','Float',(0,355,90))
    band('e8faff',(0,396,0),X*197,Z*194,15,6)
    for j in [-1,0,1]:gem((j*136,449-abs(j)*44,160),59-abs(j)*19,'e589fa')
if species=='rostel':
    for s in [-1,1]:
        part('Pauldron'+str(s),'Float',(s*330,41,-5))
        softbox('673e41',(s*422,63,-5),(164,136,188),43,4,rot(0,0,-s*.2))
        softbox('b64e23',(s*425,108,-1),(170,74,191),38,4,rot(0,0,-s*.2))
        for j in [-1,0,1]:pearl('ebae67',(s*422+76*j,86-s*j*15,194),21,4)
        shard((s*396,120,-16),(s*581,419,-55),82,'7c3921','ffb367')
        part('Float')
        sweep('ffebbf',[(s*230,-190,305,56),(s*265,-106,319,41),(s*250,-14,334,3)],3)
        shard((s*103,204,-41),(s*287,485,-72),93,'903a22','da7445')
    part('Nail')
    for y in [398,469,540]:band('542943',(0,y,0),X*71,Z*71,16,4)
if species=='zuendel':
    part('Float')
    loft('b31c33',[(-236,221,134),(-198,201,112),(63,136,112)],16,4)
    band(gold,(0,12,0),X*188,Z*151,28,4)
    gem((0,-81,139),49,'ffb719')
    for s in [-1,1]:
        part('Blaze'+str(s),'Float',(s*148,137,-74))
        for j in range(3):
            sweep(gold,[(s*122,100,-77,76),(s*(313+j*51),250-j*92,-68,112),(s*(390+j*43),458-j*144,-81,74),(s*(288+j*102),714-j*202,-83,3)],6,.65,grad('bb1030',['ffb51c','ff5328','fff784'][j]))
        part('Float')
        sweep('82203b',[(s*38,343,275,4),(s*97,361,259,16),(s*187,393,174,3)],7)
if species=='akkuli':
    for s in [-1,1]:
        part('Cell'+str(s),'Float',(s*277,124,0))
        softbox('1e3755',(s*366,125,-14),(91,236,133),34,4)
        softbox('adbfe5',(s*366,383,-14),(46,36,61),10,4)
        for j in range(5):softbox('73ff9d',(s*366,-24+69*j,122),(62,22,10),7,6)
        part('Discharge'+str(s),'Float',(s*421,121,-10))
        bolt([(s*432,20,-7),(s*553,152,-3),(s*485,159,0),(s*562,299,7)])
    part('Float');band('225277',(0,-131,248),X*116,Y*125,11,4)
if species=='karamello':
    part('Diadem','Float',(0,352,0))
    band(gold,(0,351,0),X*237,Z*225,31,4)
    for j in range(7):
        a=tau*j/7;v=X*sin(a)+Z*cos(a)
        shard(Y*294+v*203,Y*(646+77*cos(3*a))+v*328,105,'cc640b','ffed6a',4)
        gem(Y*452+v*315,39,'ef3766' if j%2==0 else '34cabc')
    for s in [-1,1]:
        part('Ribbon'+str(s),'Float',(s*293,67,-30))
        for j in range(3):
            shard((s*235,36,-65),(s*(514+42*(1-j%2)),263-j*181,-15),85,'bb4f11',['ffb129','fff2b0','ff7422'][j])
        band('fff38e',(s*326,76,-40),Y*98,Z*101,15,4)
if species=='fenix':
    for s in [-1,1]:
        part('Wing'+str(s))
        for j in range(3):
            sweep(cyan,[(s*243,-9,73,25),(s*454,99-j*67,88,68),(s*604,245-j*137,7,49),(s*725,427-j*188,-37,2)],4,.58,grad('242083','72eaff'))
        part('Train'+str(s))
        sweep('ef2d18',[(s*56,-189,-53,43),(s*163,-325,-143,91),(s*347,-477,-311,54),(s*495,-559,-472,1)],6,.77,grad('92224c','ffbf1b'))
        part('Float')
        sweep(gold,[(0,298,246,13),(s*134,348,149,68),(s*298,530,51,43),(s*306,689,0,1)],4,.73,grad('d54116','ffcf35'))
    gem((0,303,234),51,'2874ef')
    part('Sun','Float',(0,117,-249))
    band('ff9d23',(0,117,-249),X*490,Y*490,17,6,54)
if species=='energeon':
    part('Nova','Float',(0,166,-193))
    p=V((0,166,-193))
    for j in range(10):
        a=tau*(j+.5)/10;v=X*sin(a)+Y*cos(a)
        shard(p+v*340,p+v*(833 if j%2 else 714),84,'5d22d1','77f9ff',4)
        glint(p+v*687+Z*42,37)
    part('Float')
    for s in [-1,1]:
        sweep('ffe260',[(0,-153,236,25),(s*151,-84,281,24),(s*294,3,200,7)],4)
    gem((0,-128,286),73,'f835c4')
    part('Crown')
    for s in [-1,1]:
        shard((s*66,543,0),(s*234,788,10),65,'9636ec','fdffff',4)
    gem((0,668,158),52,'5e3dd4')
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

modes=['Idle']+dict(zip([f.__name__ for f in builders],[x.split() for x in ('Sway Spark','Glimmer Shine','Chill Freeze','Drift Bubble','Glare Rattle','Flicker Ignite','Charge Boost','Swirl Bounce','Flap Rise','Orbit Radiate')]))[species]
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
    air=species in ('fenix','energeon','blaeschi','gluehli')
    leap=92 if air else 46 if species=='rostel' else 136
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        if 'Foot'+str(s) in bone:turn('Foot'+str(s),lambda t,b:(h*.31*b,0,s*h*.21*b))
        if species=='fenix':
            turn('Wing'+str(s),lambda t,b:(.1*sin(t),s*.17*sin(t),s*(.12*sin(t)+a*.38*sin(2*t)+h*.44*sin(3*t)*b)))
            turn('Train'+str(s),lambda t,b:(.1*sin(t)+h*.29*b,0,s*.14*sin(2*t)))
        if species=='blaeschi':
            shift('Bubble'+str(s),lambda t,b:(s*(53+98*a)*b,(45+48*h)*b,94*s*sin(t)))
        if species in ('kuehli','zuendel'):
            shift(('Mist' if species=='kuehli' else 'Cinder')+str(s),lambda t,b:(s*31*b,(29+67*h)*b,0))
    if species=='funki':
        turn('Tail',lambda t,b:(0,.21*sin(t),(.12+.26*a)*sin(3*t)))
        for j in [-1,0,1]:turn('Spark'+str(j),lambda t,b:(.11*sin(t),0,(.11+.28*h)*b*sin(4*t+j)))
    if species=='gluehli':
        turn('Halo',lambda t,b:(0,0,.19*sin(t)+h*1.1*b))
        shift('Halo',lambda t,b:(0,0,(36+69*a)*b))
    if species in ('zuendel','fenix'):turn('Flame',lambda t,b:(.17*sin(t),0,(.12+.22*h)*sin(3*t)))
    if species=='kuehli':turn('Snow',lambda t,b:(0,0,.28*sin(t)+(a+2*h)*b))
    if species=='rostel':turn('Nail',lambda t,b:(.12*sin(t),b, (.09+.21*h)*sin(3*t)*b))
    if species=='akkuli':shift('Charge',lambda t,b:(0,(6+20*h)*sin(3*t)*b,8*b))
    if species=='karamello':turn('Syrup',lambda t,b:(0,(.19+.56*a)*sin(t),.063*sin(2*t)))
    if species=='energeon':
        turn('Aura',lambda t,b:(0,.13*sin(t),.16*sin(t)+(1.25*a+2.5*h)*b))
        shift('Crown',lambda t,b:(0,(17+74*h)*b,0))
        turn('Crown',lambda t,b:(0,.6*sin(t),0))
    for s in [-1,1]:
        tag=str(s)
        if species=='funki':turn('Arc'+tag,lambda t,b:(0,.13*sin(t),s*(.12+.25*h)*sin(2*t)))
        if species=='kuehli':turn('Blade'+tag,lambda t,b:(0,0,s*(.08+.22*a+.32*h)*sin(t)))
        if species=='blaeschi':shift('Foam'+tag,lambda t,b:(s*(17+69*h)*b,26*sin(t),28*b))
        if species=='rostel':turn('Pauldron'+tag,lambda t,b:(0,.11*sin(t),s*(.06+a*.19+h*.32)*sin(2*t)))
        if species=='zuendel':turn('Blaze'+tag,lambda t,b:(0,0,s*(.14+.24*h)*sin(3*t)))
        if species=='akkuli':shift('Discharge'+tag,lambda t,b:(s*(9+43*h)*b,32*sin(3*t),0))
        if species=='karamello':turn('Ribbon'+tag,lambda t,b:((.2+.49*a+.67*h)*sin(t),0,s*.14*sin(t)))
    if species=='funki':turn('Star',lambda t,b:(0,0,.13*sin(t)+h*t))
    if species=='kuehli':shift('Glacier',lambda t,b:(0,(12+54*h)*b,0))
    if species=='blaeschi':turn('Tiara',lambda t,b:(0,.2*sin(t),.1*sin(t)))
    if species=='karamello':turn('Diadem',lambda t,b:(0,.18*sin(t)+h*t,0))
    if species=='fenix':turn('Sun',lambda t,b:(.18*sin(t),.38*sin(t),0))
    if species=='energeon':turn('Nova',lambda t,b:(0,0,-.24*sin(t)-h*t))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(evolved+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(evolved+'.blend')).resolve()),compress=True)

