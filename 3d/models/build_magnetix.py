"""Blender 4.3 | blender -b -P models/build_magnetix.py -- models"""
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
part('Float')
steel='b2cfe6'; dark='182c51'; brass='ffac3a'; cyan='39ebff'
# The yoke sweeps around the back of the central capsule.
for s,col in [(-1,'ee243f'),(1,'1467eb')]:
    path=[(s*324*sin(a),42-337*cos(a),-67) for a in [i*pi/32 for i in range(17)]]
    path += [(s*324,182,-67),(s*324,286,-67),(s*324,418,-67)]
    tube(col,path,103,3,36,2,Z,1.04)
    def collar(y,h,r,c,k):
        softbox(c,(s*324,y,-67),(r,h,r),min(11,h*.65),k,power=.72,n=36)
    collar(410,13,105,dark,2)
    collar(431,10,106,brass,3)
    collar(498,58,107,steel,4)
    collar(556,7,93,'effaff',3)
    # Raised pole lettering
    letter=[(-30,-41),(-30,40),(30,-40),(30,41)] if s<0 else [(29,28),(14,41),(-19,38),(-31,20),(-20,5),(21,-6),(30,-24),(13,-40),(-16,-39),(-31,-28)]
    pts=[(s*324+x,326+y,48) for x,y in letter]
    if s<0:
        for a,b in zip(pts,pts[1:]):tube('ffffff',[a,b],10,6,12,1,Z)
    else:tube('ffffff',pts,10,6,12,4,Z)
    for p in pts:oval('ffffff',p,10,6)

# Enamel shell and curved visor
oval(steel,(0,0,49),(398,334,309),3,64,40)
oval(dark,(0,12,108),(386,297,276),3,64,36)
tube(brass,[(329*sin(i*tau/112),12+242*cos(i*tau/112),260) for i in range(112)],10,3,12,1,Z,1,True)
oval('122044',(0,12,168),(350,258,257),7,72,48,paint=lambda c,p,a,t,j:mix('05122f','25507b',abs(t-.47)*1.7))
for s in [-1,1]:
    part('Eye'+str(s),'Float',(s*141,38,401))
    A=rot(-.11,s*.32,-s*.095)
    def lens(c,x,y,z,w,h,d,k=7):
        oval(c,V((s*141,38,401))+A@V((x,y,z)),(w,h,d),k,30,18,A)
    lens('07739e',0,0,0,75,105,19)
    lens(cyan,0,0,4,70,100,21,6)
    lens('07204a',0,8,14,57,79,20)
    lens('eaffff',-18,44,32,21,25,7,6)
    lens('81faff',19,-24,33,10,11,5,6)
    part('Face','Float')
    for i in range(3):
        x=s*(181+27*i)
        tube('ff876b',[(x-5,-96,410-.00115*x*x),(x+6,-69,410-.00115*x*x)],7,6,10,1,Z)
    part('Foot'+str(s),'Float',(s*136,-273,65))
    oval(dark,(s*143,-323,69),(90,88,118),3,28,16)
    oval(steel,(s*150,-366,90),(102,71,143),3,32,18,rot(-.14,s*.18,0))
    oval('2167ae',(s*150,-391,92),(96,53,134),3,32,14)
    oval(cyan,(s*150,-420,96),(76,27,105),6,24,12)
    part('Hub'+str(s),'Float')
    oval(brass,(s*391,3,38),(46,103,103),3,32,18)
    oval(dark,(s*412,3,38),(37,85,85),2,28,16)
    oval(cyan,(s*438,3,38),(14,56,56),6,24,14)
part('Face','Float')
tube('89ffff',[(x,-102+.0062*x*x,413+.00035*x*x) for x in range(-78,79,6)],10,6,14,2,Z)
# Freely moving hex nuts, including the bore and chamfered rims.
for i in range(6):
    part('Nut'+str(i),'Float',((1 if i%2 else -1)*565,90+i*40,90))
    p=cur['pivot'];rows=[]
    for r,z in [(43,-20),(50,-13),(50,13),(43,20),(26,20),(21,15),(21,-15),(26,-20)]:
        row=[]
        for j in range(36):
            a=tau*j/36
            radius=r if r<30 else r*cos(pi/6)/cos(a%(pi/3)-pi/6)
            row.append(p+V((sin(a)*radius,cos(a)*radius,z)))
        rows.append(row)
    grid(rows,steel,4,reverse=True,closed=True,paint=lambda c,p,a,t,j:rgb([dark,steel,'7995be','e4f6ff','edfcff',dark,'35496c',steel][j]))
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

def pose(i,mode):
    t=i*tau/16
    f=1 if mode=='Idle' else 2 if mode=='Attract' else 3
    joints={'Float':(.047*sin(t),.13*sin(t),.04*f*cos(t))}
    for s in [-1,1]:
        joints['Foot'+str(s)]=(.16*f*sin(t)*s,0,s*.14*sin(t))
    for j in range(6):
        joints['Nut'+str(j)]=(.53*cos(t+j),.68*sin(t-j),.9*sin(t+j))
    return joints,(.012*sin(t),.023*f*(1-cos(t)),0)
doc['animations']=[]
for mode in ['Idle','Attract','Pulse']:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration={'Idle':2.8,'Attract':1.6,'Pulse':1.15}[mode]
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
(out/'magnetix.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/'magnetix.blend').resolve()),compress=True)
