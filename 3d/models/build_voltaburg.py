"""Blender 4.3: blender -b -t 2 -P build_voltaburg.py -- ./out donati
IDs: donati akzepti silbi galvi lysi batti elektroni redoxor. Die GLBs enthalten die Animationen."""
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
silver='c6daee'; copper='d77942'; blue='2667ed'
def stroke(c,pts,r,k=6):
    for a,b in zip(pts,pts[1:]): tube(c,[a,b],r,k,10,1)
    for p in pts:pearl(c,p,r,k)
def plus(p,w,c):
    for j in [0,1]:softbox(c,p,(w,w*.23,6),4,7,rot(0,0,j*pi/2))
def bolt(p,w):
    pts=[V(p)+V((x,y,0))*w for x,y in [(.21,1),(-.39,-.06),(.38,.09),(-.19,-1)]]
    stroke('ffb710',pts,w*.2);stroke('fff487',[q+Z*w*.12 for q in pts],w*.109)
def electron(i,p):
    part('Electron'+str(i),'Float',p)
    pearl(blue,p,58,3)
    softbox(white,V(p)+Z*57,(35,8,4),4,6)
    part('Float')
def donati():
    loft(silver,[(-320,244,198),(-280,325,258),(-95,350,301),(69,323,279),(187,252,205),(254,128,126),(273,1,1)],32,4,paint=grad('697c96','f4fcff'))
    face(111,1,278,.31,'387cc0',(-108,307,64),(195,-79,253,.55,'ffb381'))
    boots('586a89',137);limb(-1,'8ca1c2',315,-93,0,60)
    part('Palm','Float',(285,-71,0))
    sweep('849bbb',[(285,-71,0,46),(411,-16,33,45),(467,90,58,29)],3)
    pearl(silver,(465,94,58),(71,42,63),3,rot(0,0,.32))
    for j in range(2):electron(j,[(465,200,70),(345,323,67)][j])
def akzepti():
    ball(cyan,(0,-36,0),(315,311,315),3,shade=grad('3183d0','dcf8ff'))
    face(105,-19,301,.31,'1b5b96',(-121,309,62),(182,-99,253,.59,pink))
    streak(-117,153,219,57)
    for s in [-1,1]:
        part('Catch'+str(s),'Float',(s*276,-52,-12))
        sweep('235695',[(s*276,-52,-12,32),(s*424,101,0,31),(s*434,231,51,24)],3)
        pearl('54c9ff',(s*434,237,51),(56,48,57),3)
    electron(0,(-434,349,69))
    p=V((291,318,80))
    oval(white,p,(134,104,27),6,32,14)
    band('274887',p,X*134,Y*104,10,3)
    plus(p+V((54,0,30)),39,'1a4380')
    stroke('1a4380',[p+V((x,y,31)) for x,y in [(-85,29),(-69,50),(-39,50),(-24,36),(-25,13),(-84,-44),(-20,-44)]],10,7)
def silbi():
    loft(copper,[(-404,242,187),(-376,295,219),(-334,284,203),(-315,220,165)],32,4,paint=grad('984326','ffa765'))
    tube(silver,[(0,-336,0),(0,362,0)],37,4,14)
    for s in [-1,1]:
        for j in [0,1]:
            y=-262+j*244
            part('Branch'+str(s)+'x'+str(j),'Float',(0,y,0))
            stroke(silver,[(0,y,0),(s*269,y+147,-20),(s*342,y+285,-13)],23,4)
            for x,h in [(129,71),(236,130),(298,205)]:
                stroke('e6fdff',[(s*x,y+h,-20),(s*(x+16),y+h+109,-20)],14,4)
                stroke('accce3',[(s*x,y+h,-20),(s*(x+106),y+h+18,-8)],12,4)
            glint((s*342,y+285,-13),45)
    part('Float')
    ball(white,(0,57,125),(185,187,172),4,shade=grad('8ba9ca','ffffff'))
    face(64,68,288,.33,'558ca9',(3,296,44),None,.58)
    glint((0,364,0),58)
def galvi():
    for s in [-1,1]:
        softbox(silver if s<0 else copper,(s*178,-61,0),(166,260,187),44,4,power=.26)
        softbox('65769b' if s<0 else 'ab4b27',(s*178,182,0),(171,27,192),18,3)
        softbox(white,(s*178,116,188),(44,10,7),4,6)
        if s>0:softbox(white,(178,116,188),(10,44,7),4,6)
    boots('41466a',153)
    stroke('303559',[(-178,204,0),(-178,348,0),(178,348,0),(178,204,0)],17,3)
    softbox('e8faff',(0,-183,0),(46,42,170),14,3)
    face(167,-18,190,0,'4f668e',(-168,193,78),(259,-98,187,0,pink),.83)
    part('Flash','Float',(0,348,49));bolt((0,348,49),111)
def lysi():
    softbox('96d7fb',(0,-65,0),(296,248,184),62,3,power=.27)
    softbox('e5ffff',(0,170,0),(317,23,195),18,3)
    boots('5486b0',128)
    for s in [-1,1]:
        softbox('414360',(s*201,54,173),(36,298,23),16,3)
        softbox('ff674c' if s>0 else blue,(s*201,322,175),(44,55,26),10,3)
        softbox(white,(s*201,322,205),(26,6,5),3,6)
        if s>0:softbox(white,(201,322,205),(6,26,5),3,6)
    face(83,22,187,0,'2269a2',(-60,192,52),None,.72)
    for i,(x,y,r) in enumerate([(-124,-218,29),(-65,-154,17),(-25,-252,22),(99,-193,31),(134,-109,12)]):
        p=V((x,y,198));part('Bubble'+str(i),'Float',p)
        pearl('c5f9ff',p,r,4);bead(white,p+V((-.3*r,.4*r,.83*r)),r*.26)
def batti():
    loft(ink,[(-345,199,199),(-323,247,247),(299,247,247),(320,211,211)],32,3,paint=grad('20223a','535a70'))
    loft(silver,[(317,84,84),(384,84,84),(400,68,68)],24,4)
    loft('ffb700',[(101,253,253),(234,253,253)],36,3)
    plus((0,169,256),45,ink)
    band(silver,(0,-314,0),X*242,Z*242,11,4)
    eyes('Float',90,-52,232,.33,'64e3ff',.82)
    sweep(white,[(-66,-158,242,4),(0,-184,252,9),(66,-158,242,4)],6)
    for s in [-1,1]:
        part('Zap'+str(s),'Float',(s*331,99,0))
        bolt((s*331,99,0),77)
        part('Float')
    arms('3e4264',222,-150);boots('313655',111)
def elektroni():
    ball(blue,(0,0,0),(231,231,231),4,shade=grad('153bbb','b3eaff'))
    face(81,0,219,.33,'48c1ff',(-88,219,53),None,.72)
    streak(-99,131,166,36)
    for s in [-1,1]:
        part('Ring'+str(s),'Float')
        v=V((.86,s*.51,0))
        band('65d9ff',(0,0,-94),v*451,Z*87,9,6)
        glint(v*451-Z*94,33)
    part('Float')
    stroke('c7f7ff',[(x,y,10) for x,y in [(0,336),(-76,336),(-62,368),(-27,376),(0,356),(0,336),(-76,336),(-64,304),(-24,297),(-4,308)]],10)
    softbox('b9f4ff',(55,382,10),(33,9,7),5,6)
def redoxor():
    loft(silver,[(-363,2,2),(-201,302,229),(190,302,229),(360,1,1)],24,4,power=.25,paint=lambda c,p,a,t,j:mix('7793b1','ebfbff',t) if p.x<0 else mix('b94e24','ffe1a8',t))
    tube(white,[(0,-194,231),(0,191,231)],5,6)
    face(108,43,233,0,'794c8c',(-57,245,54),None,.86)
    for s in [-1,1]:
        softbox(ink,(s*110,144,234),(66,14,9),9,7,rot(0,0,s*.27))
        part('Wing'+str(s),'Float',(s*238,-71,-55))
        for j in range(3):
            x=s*(538+j*19)
            loft(gold,[(-218-j*21,8,12,s*235,-80+j*64),(-56-j*54,123,65,s*372,-64+j*65),(63-j*85,82,45,s*433,-60+j*65),(325-j*196,1,1,x,-48+j*69)],6,4,paint=grad('bc5114',['fff69e','ffb227','ffe06b'][j]))
        glint((s*432,42,71),44)
    part('Float');bolt((0,-175,251),85)
    part('Arc','Float',(0,356,0))
    band('ffd938',(0,356,0),X*273,Z*211,9,6)
    pearl(blue,(0,356,211),54,3)
    softbox(white,(0,356,265),(33,8,5),4,6)
builders=(donati,akzepti,silbi,galvi,lysi,batti,elektroni,redoxor)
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

modes=['Idle']+dict(zip([f.__name__ for f in builders],['Offer Donate','Reach Accept','Shimmer Branch','Pulse Spark','Bubble Rise','Buzz Charge','Hover Orbit','Glide Transfer']))[species].split()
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
    air=species in ('akzepti','elektroni','redoxor')
    leap=88 if air else 56
    track('Float','translation',lambda t,b:(a*41*sin(t),b*(36 if air else 9)+h*leap*b*b,a*42*b))
    track('Float','rotation',lambda t,b:(.042*sin(t)+a*.14*b,.08*sin(t)+a*.32*sin(t),(.018+.08*h)*sin(2*t)))
    def turn(n,f):track(n,'rotation',f)
    def shift(n,f):track(n,'translation',f)
    for s in (-1,1):
        if 'Arm'+str(s) in bone:
            turn('Arm'+str(s),lambda t,b:(-.12*b,.1*s*sin(t),s*(.12*b+a*(.85+.22*sin(3*t))*b+h*.75*b)))
        tag=str(s)
        if 'Foot'+tag in bone:turn('Foot'+tag,lambda t,b:(.24*h*b+.16*a*s*sin(t),0,s*.1*h*b))
        if species=='akzepti':turn('Catch'+tag,lambda t,b:(0,0,s*(.05*sin(t)+.23*a*b+.42*h*b)))
        if species=='silbi':
            for j in [0,1]:turn('Branch'+tag+'x'+str(j),lambda t,b:(.06*sin(t),s*.09*sin(t),s*(.035*sin(t)+.09*a*b+.18*h*b)))
        if species=='batti':shift('Zap'+tag,lambda t,b:(s*(12+39*a+65*h)*b,31*sin(2*t),0))
        if species=='elektroni':turn('Ring'+tag,lambda t,b:(.08*sin(t),0,s*(.14*sin(t)+.38*a*sin(t)+h*t)))
        if species=='redoxor':turn('Wing'+tag,lambda t,b:(.12*sin(t),s*.17*sin(t),s*(.12+.27*a+.29*h)*sin(2*t)))
    if species=='donati':
        turn('Palm',lambda t,b:(0,0,.12*sin(t)+.21*a*b))
        for i in [0,1]:shift('Electron'+str(i),lambda t,b:((12+a*39+h*109)*b,(19+a*29+h*53)*b,0))
    if species=='akzepti':shift('Electron0',lambda t,b:((19+a*62+h*216)*b,-(12+129*h)*b,93*h*b))
    if species=='galvi':turn('Flash',lambda t,b:(0,0,(.08+.22*a+.36*h)*sin(3*t)))
    if species=='lysi':
        for i in range(5):shift('Bubble'+str(i),lambda t,b:(9*sin(t+i),b*(12+31*a+53*h),0))
    if species=='redoxor':turn('Arc',lambda t,b:(0,.23*sin(t)+a*.57*sin(t)+h*t,0))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)

