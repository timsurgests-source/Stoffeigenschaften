"""Blender 4.3: blender -b -t 2 -P build_kristalltal.py -- ./out wuerfli
IDs: wuerfli solix streuli katio anio gitti leiti halitor. Die GLBs enthalten die Animationen."""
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
def cube(p,r,c=white,angle=0):
    softbox(c,p,(r,r,r),r*.12,3,rot(.21,.32,angle),.14,16)
def wuerfli():
    softbox('e5f1ff',(0,-6,0),(309,309,309),24,3,power=.13,n=32)
    face(113,28,312,0,'449bb8',(-91,319,73),(202,-74,311,.04,'ff9fc6'))
    arms('becce9',292,-89);boots('9eaecc',133)
    for s in [-1,1]:
        tube('bcb9ea',[(s*263,-265,309),(s*263,260,309),(s*193,260,309)],7,3)
        part('Shine'+str(s),'Float',(s*235,222,320))
        glint((s*235,222,320),48);glint((s*181,253,320),17)
        part('Float')
def solix():
    loft('63caff',[(-365,28,24),(-335,197,173),(-263,300,267),(-145,349,316),(-50,346,322),(52,316,291),(196,231,202),(332,121,112),(497,2,2)],36,4,paint=grad('2471cc','c7ffff'))
    face(110,-34,305,.32,'185293',(-138,322,63),(191,-129,268,.51,'ffa5b4'))
    streak(-123,172,198,66)
    for i,(x,y,z,r) in enumerate([(-135,-220,258,37),(107,-201,279,31),(0,-281,253,23)]):
        part('Salt'+str(i),'Float',(x,y,z))
        cube((x,y,z),r,white,i*.51)
    for s in [-1,1]:
        part('Splash'+str(s),'Float',(s*340,140,0))
        pearl('77dbff',(s*340,140,0),(41,59,39),4,rot(0,0,-s*.44))
        bead(white,(s*340-8,161,34),10)
        pearl('9feeff',(s*299,246,0),19,4)
def streuli():
    loft('e8f3fa',[(-325,243,243),(-304,287,287),(-259,295,295),(208,237,237),(222,219,219)],36,3,paint=grad('9fbace','ffffff'))
    loft('71849f',[(206,246,246),(235,256,256),(273,246,246),(340,175,175),(366,80,80),(370,1,1)],36,4,paint=grad('486384','dae6f4'))
    band('bdd2e2',(0,235,0),X*253,Z*253,12,4)
    for j in [-1,0,1]:
        oval(ink,(j*116,316,194-32*abs(j)),(24,22,17),7,14,8,rot(-.51,.5*j))
    face(101,-27,247,.35,'4874b5',(-137,288,65),(175,-110,216,.68,pink),.85)
    arms('94b1c9',249,-98);boots('5a7695',119)
    for j in [-2,-1,1,2]:
        p=(j*131,492-54*abs(j),0)
        part('Grain'+str(j),'Float',p);cube(p,31+abs(j)*4,'edfaff',j*.38)
def ion(positive):
    r=279 if positive else 345
    c='d82823' if positive else '23834b'
    ball(c,(0,0,0),(r,r,r),3,shade=grad('ec462f','ffe1bc') if positive else grad('4fa33d','edffc4'))
    face(.35*r,.012*r,.94*r,.34,c,(-r*.31,r*.964,r*.2),(.6*r,-.26*r,.76*r,.6,'ff8976' if positive else 'ffb3c2'),r/348)
    streak(-.43*r,.55*r,.72*r,.15*r)
    p=V((r*.81,r*.91,60))
    part('Charge','Float',p)
    oval(white,p,(108,108,32),6,32,14)
    band(c,p,X*106,Y*106,11,3)
    softbox(c,p+Z*34,(65,15,7),5,7)
    if positive:softbox(c,p+Z*34,(15,65,7),5,7)
    part('Float')
def katio():ion(True)
def anio():ion(False)
def gitti():
    # Finite 3 x 3 x 2 fragment, alternating signs on every axis.
    for layer in [0,1]:
        z=96-192*layer
        part('Plane'+str(layer),'Float',(0,0,z))
        for j in [-1,0,1]:
            for i in [-1,0,1]:
                p=V((i*202,j*202,z));pos=(i+j+layer)%2==0
                r=74 if pos else 99
                oval('ff8165' if pos else '9edc63',p,r,3,18,12)
                if layer==0 and (i or j):
                    softbox(white,p+Z*r,(35,8,5),4,6)
                    if pos:softbox(white,p+Z*r,(8,35,5),4,6)
                if i<1:tube('acc1dc',[p,p+202*X],12,3)
                if j<1:tube('acc1dc',[p,p+202*Y],12,3)
                if not layer:tube('acc1dc',[p,p-192*Z],12,3)
    part('Float')
    softbox('ebf9ff',(0,0,197),(158,98,32),31,3,power=.52)
    face(61,14,232,0,'4167a9',(-43,238,38),None,.52)
    boots('657696',116,0,72)
def leiti():
    softbox('8cdcff',(0,-95,0),(298,230,182),55,3,power=.24)
    softbox('d6ffff',(0,123,0),(321,24,201),14,3)
    for s in [-1,1]:
        softbox('425273',(s*211,-45,178),(15,208,13),8,3)
        sweep('40415e',[(s*211,145,151,12),(s*196,214,119,12),(s*92,229,67,12),(s*63,238,32,12)])
        part('Bolt'+str(s),'Float',(s*332,152,0))
        pts=[(s*444,250,0),(s*353,206,0),(s*398,170,0),(s*305,109,0)]
        for a,b in zip(pts,pts[1:]):tube('ffba12',[a,b],15,6,9,1)
        part('Float')
    face(91,-53,187,0,'4770bd',(-143,190,57),(149,-135,180,.07,pink),.77)
    boots('516994',122)
    softbox('636883',(0,232,0),(77,60,74),23,4)
    ball(gold,(0,365,0),(143,143,143),6,shade=grad('ff8e0a','fff787'))
    streak(-57,427,112,39)
    part('Glow','Float',(0,365,0))
    for j in range(7):
        a=j*pi/6
        pearl('ffed74',(211*cos(a),365+211*sin(a),0),(36,12,12),6,rot(0,0,a))
def halitor():
    loft('fb95ba',[(-353,2,2),(-203,304,231),(193,304,231),(356,2,2)],16,4,power=.21,paint=grad('b34383','ffe4f2'))
    face(110,-21,235,.06,'6b329a',(-135,239,64),None,.9)
    for s in [-1,1]:
        softbox('452650',(s*112,83,238),(68,14,10),8,7,rot(0,0,s*.26))
        tube(white,[(0,124,235),(s*281,197,220)],9,6)
        for j in [-1,1]:cube((s*231,125*j,232),22,white,s*.39)
        part('Wing'+str(s),'Float',(s*239,-65,-41))
        for j in range(3):
            x=s*(538+j*19)
            loft(['f2a4d5','ffe1f5','b885ee'][j],[(-218-j*21,8,12,s*235,-80+j*64),(-56-j*54,123,65,s*372,-64+j*65),(63-j*85,82,45,s*433,-60+j*65),(325-j*196,1,1,x,-48+j*69)],6,4,paint=grad('a14898',['fff9ff','ffccdb','d7edff'][j]))
        glint((s*432,42,71),44)
        part('Float')
    part('Crown','Float',(0,326,0))
    for j in [-1,0,1]:
        cube((j*134,394-abs(j)*63,0),66-abs(j)*17,'ffd9ef',pi/4)
    glint((0,406,99),54)
builders=(wuerfli,solix,streuli,katio,anio,gitti,leiti,halitor)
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

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Tilt Sparkle','Drift Splash','Shake Scatter','Hover Attract','Sway Repel','Rock Align','Pulse Light','Glide Crown']))[species].split()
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
    air=species in ('solix','katio','anio','halitor')
    leap=96 if air else 68
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='wuerfli':
            shift('Shine'+tag,lambda t,b:(-s*(26+95*h)*b,22*b,0))
            turn('Shine'+tag,lambda t,b:(0,0,s*(.22*sin(t)+h*t)))
        if species=='solix':shift('Splash'+tag,lambda t,b:(s*(19+65*h)*b,(31+68*a+99*h)*b,44*b))
        if species=='leiti':shift('Bolt'+tag,lambda t,b:(s*(12+36*a+69*h)*b,18*sin(2*t),0))
        if species=='halitor':turn('Wing'+tag,lambda t,b:(.12*sin(t),s*.17*sin(t),s*(.12+.27*a+.29*h)*sin(2*t)))
    if species=='solix':
        for i in range(3):turn('Salt'+str(i),lambda t,b:(.28*sin(t),.11*sin(t),(.22+.46*a)*sin(t)+h*t))
    if species=='streuli':
        for i in [-2,-1,1,2]:
            shift('Grain'+str(i),lambda t,b:(i*(8+29*h)*b,(26+60*a+96*h)*b,23*sin(t)))
            turn('Grain'+str(i),lambda t,b:(.28*sin(t),.14*sin(t),i*(.18*sin(t)+h*t)))
    if species in ('katio','anio'):
        sign=1 if species=='katio' else -1
        shift('Charge',lambda t,b:(sign*(12+55*a+63*h)*b,(13+35*h)*b,18*sin(t)))
        turn('Charge',lambda t,b:(0,.13*sin(t),.075*sin(2*t)))
    if species=='gitti':
        for i in [0,1]:shift('Plane'+str(i),lambda t,b:(0,0,(1-2*i)*(4+8*a+14*h)*b))
    if species=='leiti':turn('Glow',lambda t,b:(0,0,(.07+.15*a+.24*h)*sin(2*t)))
    if species=='halitor':
        shift('Crown',lambda t,b:(0,(16+49*a+88*h)*b,0))
        turn('Crown',lambda t,b:(0,.16*sin(t)+h*t,0))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)

