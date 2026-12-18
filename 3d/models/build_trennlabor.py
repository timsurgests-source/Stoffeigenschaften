"""Blender 4.3: blender -b --python-exit-code 1 -P build_trennlabor.py -- ./out"""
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
def hoop(c,p,u,v,w=2,k=0,n=24,m=6):
    tube(c,[V(p)+V(u)*cos(t*tau/n)+V(v)*sin(t*tau/n) for t in range(n)],w,k,m,1,loop=True)
def band(c,x,z,y,w,d,h,k=0,power=.9,n=16,slant=0):
    e=min(2.4,h*.18)
    loft(c,[(y-h/2,w-e,d-e,x,z),(y-h/2+e,w,d,x,z),(y+h/2-e,w,d,x,z),(y+h/2,w-e,d-e,x,z)],n,k,power,lambda p,a,j:p+Y*(slant*sin(a)))
# Walls 8 x 5.4 m, origin at the pad centre, entrance faces +Z.
# Place at LAB.x, labY, LAB.z with scale 1. Keep the existing separate still.
role='trennlabor'
blue='143650';teal='13717b';sea='2a9fa0';copper='d96a2b';gold='f9b743'
ivory='ffeac1';white='fffae5';glass='41bad9';brick='964129';slate='567887'
def box(c,x,y,z,w,h,d,k=0,a=None):
    # Flat faces keep the wall edges and enamel frames crisp.
    v=cur['v'];M=a if a else rot()
    for u,b,n in [(X,Y,Z),(Y,Z,X),(Z,X,Y)]:
        for s in (-1,1):
            start=len(v)
            for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                q=u*i+b*j+n*s
                v.append(V((x,y,z))+M@V((w*q.x,h*q.y,d*q.z))*.5)
                cur['color'].append(rgb(c));cur['kind'].append(k)
            cur['faces'].append(tuple(range(start,start+4))[::s])
def bar(c,p,q,w,d=None,k=0):
    v=V(q)-V(p)
    box(c,*((V(p)+V(q))*.5),w,v.length+w*.28,d or w,k,Y.rotation_difference(v).to_matrix())
def disc(c,x,y,z,r,h,k=0):
    tube(c,[(x,y,z-h/2),(x,y,z+h/2)],r,k,28,1,X)
def arch(c,x,y,z,r,w):
    tube(c,[(x+r*cos(a*pi/24),y+r*sin(a*pi/24),z) for a in range(25)],w,3,8,1,Z)
part('Maison','Root')
box(slate,0,90,0,8240,370,5610)
box(ivory,0,1540,0,8000,2590,5400)
for y,h,c in [(315,94,blue),(470,195,teal),(599,59,sea),(2670,160,blue),(2784,61,gold)]:
    box(c,0,y,0,8110,h,5500)
for s in [-1,1]:
    for t in [-1,1]:
        box(teal,s*3910,1510,t*2650,242,2410,210)
        box(gold,s*3910,694,t*2650,268,69,235,4)
        box(blue,s*3910,2495,t*2650,286,186,247)
    for x in [-2620,2620]:
        box(blue,x,1540,s*2730,1750,1450,90)
        box(sea,x,1540,s*2783,1640,1340,50)
        box(glass,x,1540,s*2810,1480,1200,32,5)
        for j in [-1,0,1]:
            box(white,x+j*419,1580,s*2835,38,1160,42)
            bar('a1f1fc',(x+j*419-145,1150,s*2831),(x+j*419-31,1420,s*2831),26,14,6)
        for y in [1350,1840]:box(white,x,y,s*2840,1480,47,44)
        box(teal,x,827,s*2785,1870,103,248)
        box(gold,x,890,s*2840,1840,25,142)
        box(copper,x,2330,s*2874,1890,100,490,3,rot(.37*s))
        for t in [-1,1]:box(blue,x+788*t,2197,s*2779,92,198,130)
    for z in [-1150,1150]:
        for dx,r,c in [(3999,667,blue),(4061,570,gold),(4115,495,teal),(4164,432,glass)]:
            tube(c,[(s*dx,1610,z),(s*(dx+70),1610,z)],r,5 if c==glass else 0,24,1,Y)
        box(white,s*4239,1610,z,46,850,42)
        box(white,s*4239,1610,z,46,42,850)
    # Main pitched roof and standing seams
    a=.69
    box(brick,0,3850,s*1540,8500,202,4090,0,rot(s*a))
    box(copper,0,3962,s*1540,8460,86,4060,3,rot(s*a))
    for j in range(-7,8):
        box('f29044',j*581,4019,s*1540,47,56,4075,3,rot(s*a))
    box(teal,0,2588,s*3120,8590,126,126)
    for x in (-4030,4030):
        bar(blue,(x,2760,s*2660),(x,4888,0),122)
# One continuous triangular prism, closed at both gables.
for s in (-1,1):
    for x in (3980*s,4000*s):
        start=len(cur['v'])
        for z,y in ((-2700,2695),(0,5130),(2700,2695)):
            cur['v'].append(V((x,y,z)))
            cur['color'].append(rgb(ivory))
            cur['kind'].append(0)
        cur['faces'].append(tuple(range(start,start+3))[::s])
    bar(teal,(4026*s,2774,0),(4026*s,4910,0),94)
    for t in (-1,1):
        bar(teal,(4040*s,2750,t*2650),(4040*s,4960,0),174)
        bar(teal,(4035*s,2770,t*1380),(4035*s,3880,0),93)
    for x,r,c in [(4078,456,blue),(4141,363,gold),(4200,306,glass)]:
        tube(c,[(s*x,3640,0),(s*(x+79),3640,0)],r,3,24,1,Y)
    box(white,s*4288,3640,0,45,598,42)
    box(white,s*4288,3640,0,45,42,598)
tube(brick,[(-4350,5291,0),(4350,5291,0)],148,3,12,1,Y)
# Glazed lantern tower with a copper cap and brass lightning finial
part('Laterne','Root')
for y,r,h,c in [(5100,934,477,teal),(5370,989,117,blue),(5482,910,103,gold),(5900,760,810,glass),(6333,891,119,teal),(6426,973,73,gold)]:
    band(c,0,0,y,r,r,h,5 if c==glass else 3,n=24)
for j in range(12):
    a=j*pi/6
    box(white,774*sin(a),5897,774*cos(a),69,791,69)
loft(copper,[(6461,1060,1060),(6620,935,935),(6870,693,693),(7100,316,316),(7220,71,71)],24,3)
for j in range(8):
    a=j*pi/4
    tube('ffbb60',[(sin(a)*r,y,cos(a)*r) for r,y in [(1060,6461),(935,6620),(693,6870),(316,7100),(71,7220)]],24,4,7,2)
oval(gold,(0,7242,0),117,4,14,9)
# Entry, steps, enamel sign and round gable above the door
part('Portal','Root')
for j in range(3):
    box(slate,0,j*85+38,3080-j*121,2430-j*136,92,894-j*219)
    box('cee1cc',0,j*85+88,3080-j*121,2458-j*136,22,894-j*219)
box(blue,0,1450,2781,2150,2400,285)
for s in (-1,1):
    box(teal,s*431,1320,2950,847,2150,117)
    box(sea,s*436,725,3015,682,570,65)
    box(gold,s*436,1124,3018,688,46,53)
    box(glass,s*436,1750,3012,685,1081,41,5)
    box(ivory,s*436,1750,3040,44,1064,39)
    box(ivory,s*436,1750,3040,681,41,39)
    box(gold,s*114,1216,3070,39,308,59,4)
    for y in [1080,1350]:box(gold,s*114,y,3045,48,42,97,4)
    box(white,s*987,1460,2960,178,2338,237)
    for y in [384,2371]:box(teal,s*987,y,2960,231,142,276)
    box(blue,s*1327,2040,2830,71,75,325)
    band(gold,s*1327,2970,1780,120,120,343,6,n=8)
    for y in [1584,1975]:band(blue,s*1327,2970,y,159,159,63,n=8)
    for j in range(4):box(blue,s*1327+92*(-1)**j,1780,2970+92*(-1)**(j//2),24,365,24)
box(teal,0,3100,2770,2380,1045,960)
disc(teal,0,3530,2733,1180,1030)
arch(brick,0,3530,3260,1210,136)
arch(gold,0,3530,3360,1200,40)
disc(blue,0,3650,3280,759,100)
disc('155666',0,3650,3337,669,44)
hoop(gold,(0,3650,3368),X*711,Y*711,39,4,40)
for s in (-1,1):
    tube(white,[(s*122,4092,3406),(s*122,3750,3406),(s*356,3380,3406),(s*309,3280,3406),(0,3280,3406)],40,6,9,1)
    oval('abfaff',(s*116,3450,3398),(158,83,19),6)
box(white,0,4092,3406,399,71,78,6)
for x,y,r,c in [(-62,3575,44,'51cafa'),(64,3656,54,'ffc626'),(-28,3810,41,'ff644d')]:oval(c,(x,y,3423),r,6)
box(gold,0,2643,3310,2810,572,184,4)
box(blue,0,2643,3415,2716,487,51)
font={'T':'06 26 46/26 20','R':'00 06 36 45 44 33 03/23 40','E':'46 06 00 40/03 33','N':'00 06 40 46','L':'06 00 40','A':'00 16 36 40/13 33','B':'00 06 36 45 44 33 03/33 42 41 30 00','O':'10 01 05 16 36 45 41 30 10'}
for i,c in enumerate('TRENNLABOR'):
    for path in font[c].split('/'):
        pts=[((i-4.5)*253+(int(q[0])-2)*39,2643+(int(q[1])-3)*48,3456) for q in path.split()]
        for p,q in zip(pts,pts[1:]):bar(white,p,q,38,36,6)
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

doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(role+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
