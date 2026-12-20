"""Blender 4.3: blender -b -t 2 -P build_neonstadt_stufe3.py -- ./out natriax
IDs: natriax kalidor bromion chlorax neonix argonaut helion periodor. Die GLBs enthalten die Animationen."""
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
def natriax():
    loft(white,[(-319,238,206),(-291,350,264),(-152,376,311),(43,352,306),(164,278,239),(236,162,150),(254,1,1)],32,4,paint=grad('8595b0','ffffff'))
    face(121,1,293,.32,'286f9f',(-112,317,64),(211,-84,260,.56,'ffbd87'))
    arms('b2c7dc',324,-96);boots('687f9b',138)
    for y in [0,33]:
        sweep(white,[(-243,85+y,201,3),(-142,117+y,234,10),(0,140+y,255-y*.64,11),(140,156+y,204-y*.74,8),(184,161+y,175-y*.75,2)],6)
    for s in [-1,1]:
        part('Gleam'+str(s),'Float',(s*276,182,89))
        glint((s*276,182,89),52)
        glint((s*337,123,101),20)
        part('Float')
def kalidor():
    softbox('c3cbe3',(0,-34,0),(329,290,258),119,4,power=.46,n=32)
    face(118,-13,258,.09,'843fd7',(-129,267,66),(204,-101,248,.19,'d39aff'))
    arms('afa0dc',311,-96);boots('784bb7',131)
    softbox(white,(0,112,257),(219,11,7),6,6)
    part('Flame','Float',(0,243,0))
    for j in [0,1]:
        sweep('a03dff',[(x*(1-.64*j),237+y*(1-.39*j),j*90,w*(1-.55*j)) for x,y,w in [(0,-9,63),(0,69,117),(14,157,86),(25,218,49),(-17,308,2)]],6,.84,grad('6931d4','deabff') if not j else grad('ffcfff','ffffff'))
    sparks('c985ff')
def bromion():
    loft(rust,[(-347,20,20),(-330,175,155),(-278,274,236),(-185,339,298),(-78,351,328),(31,328,301),(135,269,246),(266,163,147),(382,67,61),(482,3,3)],40,4,paint=grad('751524','f58539'))
    face(115,-65,307,.33,'ff9c12',(-176,310,64),(208,-158,242,.6,'ff966f'))
    streak(-146,120,225,74)
    for s in [-1,1]:
        part('Drop'+str(s),'Float',(s*349,122,1))
        for x,y,r in [(366,126,49),(323,227,22)]:
            pearl('cb4928',(s*x,y,0),(r,r*1.25,r),4)
            bead('ffd8bd',(s*x-r*.3,y+r*.54,r*.85),r*.19)
def brows(x,y,z):
    for s in [-1,1]:softbox('32244d',(s*x,y,z),(65,14,9),9,7,rot(0,.27*s,.21*s))
def chlorax():
    ball('bdde44',(0,-22,0),(317,249,258),shade=grad('7ba72e','f3ffac'))
    for x,y,r in [(-136,131,164),(103,155,178)]:
        ball('cced52',(x,y,-20),(r,r,r),shade=grad('90ba2f','efffa4'))
    face(109,-27,247,.28,'75a31a',(-132,239,64),None,.87)
    brows(111,67,232)
    for s in [-1,1]:
        part('Cloud'+str(s),'Float',(s*283,-83,-34))
        for x,y,r in [(308,-97,163),(306,49,114),(475,114,37),(407,185,18)]:
            ball('cee74a',(x*s,y,-34),(r,r,r),shade=grad('8cb430','e9fa8d'))
        part('Float')
def neonix():
    loft('ff6b34',[(-369,163,163),(-321,220,220),(181,220,220),(262,205,205),(340,148,148),(383,78,78),(395,1,1)],36,6,paint=grad('fa321b','ffce98'))
    loft('364470',[(-421,253,253),(-402,279,279),(-329,279,279),(-308,242,242)],32,4)
    band('ff6a30',(0,-371,0),X*277,Z*277,9,6)
    face(85,30,207,.4,'9d2048',(-81,218,53),None,.73)
    softbox('ffeadb',(-172,21,139),(13,224,8),7,6,rot(0,-.8))
    for s in [-1,1]:
        part('Ray'+str(s),'Float',(s*265,55,0))
        for j in [-1,0,1]:
            softbox('ffad53' if j else 'ff5531',(s*(323-abs(j)*23),55+j*145,0),(51,14,14),10,6,rot(0,0,s*j*.53))
    part('Pulse','Float',(0,-240,0))
    band('fff495',(0,-240,0),X*237,Z*237,11,6)
def argonaut():
    ball('ad89ff',(0,0,0),(329,329,329),4,shade=grad('6333d9','eadbff'))
    face(106,-11,317,.3,'38c8e8',(-113,315,60),None,.84)
    brows(108,83,304)
    band('f3d9ff',(0,0,192),X*269,Y*269,10,6)
    part('Orbit','Float')
    band('ac83ff',(0,0,0),X*417,Y*417,7,6)
    for i in range(8):
        t=tau*i/8;p=(X*cos(t)+Y*sin(t))*417
        pearl('a1ecff',p,27,6);glint(p+Z*27,18)
def helion():
    ball('ffc3de',(0,52,0),(326,382,326),4,shade=grad('ef70aa','fff5fb'))
    face(109,49,310,.31,'972674',(-84,313,65),(189,-57,251,.63,'ff7eac'))
    streak(-154,265,231,66)
    part('String','Float',(0,-303,0))
    loft('d84786',[(-392,77,66),(-344,23,23),(-303,61,55)])
    band('f8b532',(0,-341,0),X*46,Z*46,13,4)
    sweep('ffb0dd',[(0,-375,0,8),(-40,-456,0,8),(14,-555,0,8),(5,-626,0,6)])
    for s in [-1,1]:
        pearl('bf4280',(s*58,-344,24),(57,33,23),3,rot(0,0,s*.48))
    pearl(gold,(0,-344,52),27,4)
def periodor():
    ball('9053db',(0,0,0),(302,352,274),3,shade=grad('5024a5','ecd8ff'))
    face(107,83,252,.31,'4b399c',(-15,281,55),(180,0,224,.55,'ffb8dc'),.88)
    for i,c in enumerate(['ff8669','bdef74','bc9eff','ffffff','ffcd36']):
        x=[-94,0,94,-47,47][i];y=-122 if i<3 else -206
        z=round(274*sqrt(1-(x/302)**2-(y/352)**2))
        part('Tile'+str(i),'Float',(x,y,z))
        softbox(c,(x,y,z),(38,34,16),9,6,rot(y/440,x/340))
    for s in [-1,1]:
        part('Wing'+str(s),'Float',(s*230,-115,-43))
        for j,c in enumerate(['86eaff','b997ff','fb90cf','ffce61']):
            x=596-j*39
            sweep(c,[(s*135,-243,-85,42),(s*313,-135-j*37,-41+j*37,93-j*9),(s*(x-90),64-j*91,-18+j*32,73-j*9),(s*x,303-j*144,-30+j*42,1)],3,.64,grad('6430b2',c))
        glint((s*426,37,77),43)
    part('Crest','Float',(0,284,0))
    loft('9867e8',[(244,136,137),(361,125,124),(445,81,79),(574,1,1)],16,4,paint=grad('9952e4','f9e9ff'))
    band('ffce51',(0,388,0),X*198,Z*187,11,6)
    glint((0,406,199),57)
builders=(natriax,kalidor,bromion,chlorax,neonix,argonaut,helion,periodor)
{f.__name__:f for f in builders}[species]()
# Developed forms. The extra geometry follows the original rig.
part('Float')
navy='213258'
for s in [-1,1]:
    part('Float')
    if species=='natriax':
        # Fluted headpiece, sodium-yellow jets and articulated gauntlets.
        sweep(navy,[(0,164,218,36),(s*190,184,147,42),(s*307,152,42,50),(s*368,248,0,9)],4)
        sweep(gold,[(0,175,252,11),(s*180,195,181,13),(s*305,170,84,16),(s*371,252,5,2)],6)
        part('Gleam'+str(s))
        sweep(gold,[(s*181,193,51,48),(s*243,296,16,63),(s*204,436,11,2)],6,.64,grad('ff8a10','fff789'))
        part('Arm'+str(s))
        softbox(navy,(s*400,-187,51),(103,93,106),41,4)
        softbox(gold,(s*404,-174,153),(72,20,10),8,6)
    if species=='kalidor':
        part('Arm'+str(s))
        softbox('492c84',(s*403,-175,54),(98,123,107),43,4,rot(0,0,s*.22))
        for j in [-1,1]:softbox('dc99ff',(s*(403-j*12),-175+j*46,157),(74,10,9),6,6,rot(0,0,s*.22))
        part('Float')
        sweep('623dbd',[(s*40,175,174,55),(s*212,182,133,83),(s*351,340,37,48),(s*369,450,0,1)],4,.75,grad('422679','dfaaff'))
        softbox(gold,(s*159,161,222),(129,16,16),9,4,rot(0,s*.21,s*.15))
    if species=='bromion':
        part('Drop'+str(s))
        sweep(rust,[(s*227,-254,-14,66),(s*456,-168,-44,93),(s*513,73,-46,53),(s*452,280,-35,31),(s*488,378,-20,1)],4,.86,grad('681533','ff823b'))
        pearl('fff2c6',(s*481,-84,30),(19,55,14),6,rot(0,0,-s*.3))
        part('Float')
        sweep('581039',[(s*40,89,255,9),(s*181,102,192,42),(s*301,211,97,5)],4)
        sweep('ffa622',[(s*97,222,141,25),(s*196,312,84,42),(s*187,440,20,1)],6)
    if species=='chlorax':
        part('Cloud'+str(s))
        for j in range(3):
            x=353+62*j;y=4-82*j
            sweep('548c47',[(s*302,y,-69,59),(s*(x+102),y+25,-76,62),(s*(x+203),y+103,-90,2)],3,.64,grad('22604e','caf548'))
        part('Float')
        sweep('39624b',[(s*80,168,75,54),(s*216,262,36,68),(s*268,422,-12,1)],3,.78,grad('37654d','daff56'))
        pearl('eeff82',(s*327,310,1),30,6)
    if species=='neonix':
        part('Ray'+str(s))
        for j in (-1,1):
            sweep('ff7534',[(s*235,48+j*50,-38,17),(s*443,65+j*238,-34,22),(s*504,55+j*31,-35,10)],6)
        pearl('ffedbc',(s*506,55,-35),34,6)
        part('Float')
        sweep(navy,[(s*115,-336,66,55),(s*269,-249,20,52),(s*330,-77,0,2)],4)
    if species=='argonaut':
        sweep(navy,[(0,-250,195,48),(s*185,-218,166,57),(s*307,-32,102,61),(s*358,160,1,5)],4)
        pearl(cyan,(s*299,-81,167),32,6)
        sweep('604299',[(0,238,172,46),(s*233,251,93,65),(s*384,407,0,2)],4,.8,grad('513184','a8f3ff'))
    if species=='helion':
        part('Fin'+str(s),'Float',(s*237,45,-25))
        for j in range(3):
            sweep(white,[(s*205,51-j*50,-66,53),(s*393,111-j*107,-41,78),(s*(560-j*42),295-j*172,-21,2)],3,.56,grad('ef7db6','fffbfe'))
        part('Float')
        sweep(gold,[(0,-245,192,14),(s*163,-202,198,20),(s*301,-62,61,14)],4)
    if species=='periodor':
        part('Wing'+str(s))
        for j,c in enumerate([cyan,'d892ff','ff9fc6',gold]):
            softbox(c,(s*(638-42*j),384-149*j,-26+42*j),(38,38,25),11,6,rot(0,0,.785))
        part('Float')
        sweep(gold,[(0,202,214,21),(s*154,249,159,35),(s*251,423,44,2)],4)
        sweep('522583',[(s*85,-236,43,56),(s*194,-362,31,74),(s*289,-455,33,1)],3,.72,grad('9c6bee','341279'))
part('Float')
if species in ('natriax','kalidor','argonaut','periodor'):
    y,z={'natriax':(201,253),'kalidor':(182,261),'argonaut':(245,227),'periodor':(234,231)}[species]
    softbox(gold,(0,y,z),(58,58,22),13,4,rot(0,0,.785))
    softbox(cyan if species!='kalidor' else 'ba55ff',(0,y,z+22),(38,38,19),9,6,rot(0,0,.785))
if species=='neonix':
    band(gold,(0,363,0),X*277,Z*277,15,6)
    band('ff5722',(0,421,0),X*183,Z*183,9,6)
if species=='helion':
    band(gold,(0,441,0),X*205,Z*205,18,4)
    pearl(gold,(0,-262,222),49,4)
    glint((0,-262,266),43)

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

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Shimmer Flash','Flicker Flare','Drift Splash','Billow Gust','Pulse Glow','Hover Orbit','Sway Rise','Glide Arrange']))[species].split()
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
    air=species not in ('natriax','kalidor','neonix')
    leap=115 if air else 79
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='helion':turn('Fin'+tag,lambda t,b:(.09*sin(t),s*.17*sin(t),s*(.14+.24*a+.43*h)*sin(2*t)))
        if species=='natriax':
            shift('Gleam'+tag,lambda t,b:(s*(19+65*h)*b,(31+68*a)*b,44*b))
            turn('Gleam'+tag,lambda t,b:(0,0,s*(.23*sin(t)+h*t)))
        if species=='kalidor':shift('Spark'+tag,lambda t,b:(s*(24+41*h)*b,(31+79*a+145*h)*b,17*sin(t)))
        if species=='bromion':shift('Drop'+tag,lambda t,b:(s*(23+81*h)*b,(28+95*a+105*h)*b,47*sin(t)))
        if species=='chlorax':shift('Cloud'+tag,lambda t,b:(s*(14+29*a+57*h)*b,23*s*sin(t),37*b))
        if species=='neonix':
            shift('Ray'+tag,lambda t,b:(s*(19+48*a+91*h)*b,0,0))
            turn('Ray'+tag,lambda t,b:(0,0,.2*sin(t)))
        if species=='periodor':turn('Wing'+tag,lambda t,b:(.12*sin(t),s*.17*sin(t),s*(.12+.27*a+.29*h)*sin(2*t)))
    if species=='kalidor':turn('Flame',lambda t,b:(0,.13*sin(t),(.08+.17*a+.23*h)*sin(3*t)))
    if species=='neonix':shift('Pulse',lambda t,b:(0,(28+34*a+58*h)*b,0))
    if species=='argonaut':turn('Orbit',lambda t,b:(.19*a*sin(t),.1*sin(t),.14*sin(t)+h*t))
    if species=='helion':turn('String',lambda t,b:(.18*sin(t),0,(.19+.44*a+.58*h)*sin(t)))
    if species=='periodor':
        turn('Crest',lambda t,b:(0,0,.12*sin(t)))
        for i in range(5):shift('Tile'+str(i),lambda t,b:(0,0,(7+23*a+67*h)*b*(1+.5*sin(t+i))))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)


