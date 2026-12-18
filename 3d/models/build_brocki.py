"""Blender 4.3 | blender -b -P models/build_brocki.py -- models"""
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
umber='643735'; clay='b66741'; sand='e49558'; light='ffbf77'; teal='32ffed'
def stone(c,p,size,angle=0,k=0):
    x,y,z=size
    seed=rng.random()*tau
    def cut(q,a,j):
        q.x*=1+.04*cos(3*a+seed)
        q.z*=1+.047*sin(4*a+seed)
        q.y+=.045*y*cos(3*a+seed)
        return rot(0,0,angle)@q+V(p)
    loft(c,[(y*t,x*r,z*r) for t,r in [(-1,.58),(-.78,.86),(-.32,1),(.48,.96),(.85,.76),(1,.49)]],10,k,.65,cut,
         lambda c,p,a,t,j:c*(.79+.26*t+.075*sin(5*a+seed)))
def gem(p,r,h,b,tilt=0):
    A=rot(tilt,.25,b)
    def tip(a,y,w):return V(p)+A@V((r*w*sin(a),h*y,r*w*cos(a)))
    for i in range(6):
        a=i*pi/3
        color=['1accea','0883c4','51fff3','1682d2','006dba','43ecfa'][i]
        for j,(y,w,Y,W) in enumerate([(0,.64,.19,1),(.19,1,.73,.88),(.73,.88,1,.01)]):
            start=len(cur['v'])
            for ang,t,d in [(a,y,w),(a+pi/3,y,w),(a+pi/3,Y,W),(a,Y,W)]:
                cur['v'].append(tip(ang,t,d));cur['kind'].append(6)
                cur['color'].append(mix('17318b',color,t*1.52) if j<2 else mix(color,'efffff',.35 if t<1 else .94))
            cur['faces'].append(tuple(range(start,start+4)))
stone(umber,(0,18,-34),(371,345,298))
stone(clay,(0,-179,26),(313,154,274))
stone(sand,(0,56,70),(345,252,268))
for s in [-1,1]:
    stone(clay,(298*s,95,-38),(109,190,204),-.33*s)
    stone('8a4741',(282*s,-100,-33),(106,127,185),.36*s)
    stone('9b5433',(s*190,270,24),(127,105,182),-.45*s)
    stone(sand,(s*255,-124,152),(89,92,139),.49*s)
    gem((s*245,233,-63),52,196,-.86*s)
    stone(clay,(s*156,10,-247),(163,224,91),-.24*s)
stone('ce7640',(0,301,-20),(167,90,189),.1)
gem((-35,292,-35),109,439,.15,-.06)
gem((88,298,-16),84,311,-.43,.04)
gem((-138,278,66),62,236,.68,.22)
gem((7,283,88),56,171,-.16,.5)
stone(umber,(0,260,197),(108,73,71))
gem((0,197,269),39,131,0,.26)
for s in [-1,1]:
    part('Eye'+str(s),'Float',(s*139,52,323))
    A=rot(0,s*.14,0)
    def lens(c,x,y,z,w,h,d,k=7):
        oval(c,V((s*139,52,322))+A@V((x,y,z)),(w,h,d),k,26,16,A)
    lens('492537',0,0,0,78,100,35)
    lens('ffedc5',0,-2,7,72,93,33)
    lens('09263a',-s*7,0,18,63,89,29)
    lens('22dcc9',-s*7,-16,26,57,71,26)
    lens('09152c',-s*7,13,34,51,69,25)
    lens('ffffff',-s*7-22,46,57,20,22,6,6)
    lens('bfffff',-s*7+27,-29,52,10,11,5,6)
    part('Mask','Float')
    tube('572b30',[(s*57,146,325,7),(s*117,178,320,18),(s*188,204,290,20),(s*234,192,259,3)],1,7,12,4,Y)
    for x,y,z in [(212,-49,312),(235,-32,303),(243,-60,301)]:
        oval('a95337',(s*x,y,z),(8,7,7),7)
    part('Foot'+str(s),'Float',(s*151,-250,32))
    stone(umber,(s*153,-320,48),(114,102,125))
    stone(clay,(s*163,-398,76),(143,98,165),s*.09)
    for i in range(3):stone(sand,(s*(91+70*i),-438,234-19*abs(i-1)),(39,50,53))
    part('Fist'+str(s),'Float',(s*589,-51,69))
    stone(umber,(s*589,-51,69),(148,149,152),-.16*s)
    stone('a35b3f',(s*607,-23,76),(139,143,142),-.22*s)
    for i in range(3):
        stone(sand,(s*(508+i*78),-17+13*i,179),(52,82,61),-.13*s)
    stone(clay,(s*500,-96,194),(65,59,59),.31*s)
    gem((s*610,78,41),45,126,-.49*s)
    gem((s*669,44,55),29,92,-.98*s)
part('Mask','Float')
tube('492034',[(-81,-54,337,5),(-47,-86,343,9),(0,-99,342,10),(47,-86,343,9),(81,-54,337,5)],1,7,12,5,Z)
gem((0,-314,294),44,149,0,.08)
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
    f=1 if mode=='Idle' else 2 if mode=='Guard' else 3
    jump=max(0,sin(t))**2 if f==3 else 0
    joints={'Float':(.047*sin(t),.11*sin(t),.038*cos(t))}
    for s in [-1,1]:
        joints['Foot'+str(s)]=(.23*jump*s,0,s*.08*sin(t))
        joints['Fist'+str(s)]=(.15*cos(t),-.19*s,s*(.16*sin(t)+.38*jump))
    return joints,(.012*sin(t),.014*(1-cos(t))+.216*jump,0)
doc['animations']=[]
for mode in ['Idle','Guard','Jump']:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration={'Idle':2.8,'Guard':1.6,'Jump':1.15}[mode]
    frameTimes=accessor([(duration*i/16,) for i in range(17)],'SCALAR',limits=True)
    poses=[pose(i%16,mode) for i in range(17)]
    for n in poses[0][0]:
        quats=[]
        for f,shift in poses:
            q=Euler(f[n],'XYZ').to_quaternion()
            quats.append((q.x,q.y,q.z,q.w))
        track(n,'rotation',frameTimes,quats,'VEC4')
    track('Float','translation',frameTimes,[V(shift)+bone['Float']['offset']*.001 for f,shift in poses],'VEC3')
    for s in [-1,1]:
        name='Fist'+str(s)
        frames=[]
        for i in range(17):
            t=i*tau/16; guard=(1-cos(t))/2 if mode=='Guard' else 0; jump=max(0,sin(t))**2 if mode=='Jump' else 0
            frames.append(bone[name]['offset']*.001+V((-.14*s*guard,.045*sin(t)*s+.24*guard+.14*jump,.31*guard)))
        track(name,'translation',frameTimes,frames,'VEC3')
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/'brocki.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/'brocki.blend').resolve()),compress=True)
