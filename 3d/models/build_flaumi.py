"""Blender 4.3: blender -b -P models/build_flaumi.py -- models"""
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
species='flaumi'
part('Float')
white='f1fdff'; ink='111537'
def ball(c,p,r,k=0,A=None,shade=None):
    oval(c,p,r,k,32,20,A,shade)
def grad(low,high):
    return lambda c,p,a,t,j:mix(low,high,t)
def sweep(c,pts,k=0,thin=1,shade=None,side=Z):
    tube(c,pts,1,k,20,5,side,thin,paint=shade)
def eyes(parent,x,y,z,angle,iris,size=1):
    for s in [-1,1]:
        O=V((s*x,y,z));A=rot(0,s*angle,-s*.075)
        part('Eye'+str(s),parent,O)
        def lens(c,x,y,z,w,h,d,k=7):
            oval(c,O+A@V((x,y,z))*size,(w*size,h*size,d*size),k,26,16,A)
        lens('131334',0,4,0,74,95,31)
        lens('f4fcff',0,-2,6,69,89,29)
        lens('162148',-7*s,1,16,61,85,27)
        lens(iris,-7*s,-10,23,56,71,24)
        lens('091331',-8*s,15,32,48,62,21)
        lens('ffffff',-8*s-19,44,52,19,22,6,6)
        lens('c4ffff',-8*s+22,-28,46,9,10,5,6)
    part(parent)
# Soft rose fleece, apricot face, suspended lamb with curled horns.
rose='ffb7d2';cream='fff1da';peach='ffc699'
def puff(p,r):
    oval(rose,p,r,0,20,12,None,grad('da78aa','ffe5ef'))
ball(rose,(0,-30,-70),(346,302,358),0,None,grad('cf77ad','ffe6f4'))
for j in range(10):
    a=j*tau/10
    puff((sin(a)*251,cos(a)*218,-135),160+20*cos(3*a))
    puff((sin(a)*171,cos(a)*151,-302),118+14*sin(4*a))
part('Tail','Float',(0,0,-353))
puff((0,47,-430),94)
puff((18,122,-475),58)
part('Head','Float',(0,68,124))
ball(peach,(0,65,215),(301,249,214),0,None,grad('ffab84','fff3d4'))
for s in [-1,1]:
    puff((s*265,80,113),134)
    puff((s*220,-83,111),121)
    puff((s*178,229,157),122)
    # Tapered amber curl at each temple.
    horn=[]
    for j in range(31):
        a=j*.17
        r=125-2.85*j
        horn.append((s*(279-r*cos(a)),215+r*sin(a),144+j*3,59-j*1.48))
    sweep('ffb840',horn,2,.92,lambda c,p,a,t,j:mix('d7632a','ffdc70',.45+.32*cos(a)+.21*cos(t*36)))
    ball('ffdb79',horn[-1][:3],15,2)
    part('Ear'+str(s),'Head',(s*277,95,147))
    for k in range(2):
        pts=[(s*x,y,z+31*k,r*(1-.45*k)) for x,y,z,r in [(260,98,148,34),(342,57,195,53),(412,24,189,39),(457,43,177,1)]]
        sweep('ec7989' if k else cream,pts,0,1.21)
    part('Head')
    ball('ff7b82',(s*193,12,371),(49,20,11),7,rot(0,s*.54,0))
    for i in [-1,1]:
        ball('ffecce',(s*189+13*i,15,383-i*8*s),5,6)
    sweep('9e5266',[(s*75,171,397,2),(s*120,191,385,10),(s*172,178,363,2)],7)
puff((6,276,90),151)
puff((-85,284,229),101)
puff((71,305,231),110)
puff((-1,245,323),83)
sweep(rose,[(-49,319,140,68),(-90,406,142,66),(-52,482,139,46),(27,502,131,22),(52,475,131,2)],0,1,grad(rose,'ffe1ec'))
eyes('Head',126,81,400,.32,'9762ec',.88)
ball('fff1da',(0,1,416),(99,64,43))
ball('6b324d',(0,31,461),(26,16,11),7)
for s in [-1,1]:
    sweep('632349',[(0,20,461,5),(s*11,0,461,5),(s*34,-4,458,5),(s*52,10,453,2)],7)
    part('Wing'+str(s),'Float',(s*277,2,-109))
    for i in range(4):
        x=743-i*56;y=375-i*144
        sweep(white,[(s*262,-68,-116,45),(s*454,(y-187)*.4,-142,70),(s*(x-64),y-92,-142,51),(s*x,y,-125,1)],1,1.3,grad('aa9adf','fffefa'))
    for i in range(3):
        sweep(white,[(s*289,-43,-70,43),(s*412,49-i*69,-65,56),(s*(572-i*33),141-i*117,-77,1)],1,1.27,grad('ffb9cf','fffef6'))
    part('Foot'+str(s),'Float',(s*134,-210,41))
    puff((s*144,-246,60),98)
    ball(peach,(s*154,-314,91),(63,94,67))
    ball('6b3862',(s*157,-371,119),(70,58,77),2,rot(-.39,0,s*.2))
part('Float')
sweep('20899c',[(-183,-112,205,27),(0,-166,274,31),(183,-112,205,27)],0)
ball('ffc143',(0,-225,301),(61,63,59),3)
ball('693843',(0,-241,357),12,7)
sweep('854335',[(0,-245,358,5),(0,-271,344,4)],7)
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

modes=['Hover','Flap','Twirl']
def pose(i,mode):
    t=i*tau/16
    f=modes.index(mode)
    spin=t-sin(t) if f==2 else 0
    q={'Float':(.08*sin(t),spin+.11*sin(t),.046*cos(t)),
       'Head':(.08*cos(t),.14*sin(t),-.12*cos(t)),
       'Tail':(.19*sin(t),.35*cos(t),0)}
    for s in [-1,1]:
        wave=.17*sin(t) if f==0 else .59*sin(t*2)
        q['Wing'+str(s)]=(.15*cos(t),s*.13*cos(t),s*(wave+.11))
        q['Ear'+str(s)]=(.09*sin(t),0,s*.13*cos(2*t))
        q['Foot'+str(s)]=(.28*sin(t)*s,0,s*(.14*cos(t)+.31*f/2))
    return q,(.028*sin(t),(.057+.035*f)*(1-cos(t)),0)
doc['animations']=[]
for mode in modes:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration=[3.2,1.38,1.8][modes.index(mode)]
    frameTimes=accessor([(duration*i/16,) for i in range(17)],'SCALAR',limits=True)
    poses=[pose(i%16,mode) for i in range(17)]
    for n in poses[0][0]:
        quats=[]
        for f,shift in poses:
            q=Euler(f[n],'XYZ').to_quaternion()
            quats.append((q.x,q.y,q.z,q.w))
        track(n,'rotation',frameTimes,quats,'VEC4')
    track('Float','translation',frameTimes,[V(shift)+bone['Float']['offset']*.001 for f,shift in poses],'VEC3')
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)
