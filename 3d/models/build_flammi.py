"""Blender 4.3 | blender -b -P models/build_flammi.py -- models"""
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
# Flame envelope with a lighter scalloped core painted around the body.
part('Float')
part('Blaze','Float')
def flame(c,p,a,t,j):
    y=p.y
    h=180+116*cos(a*3+.4)+40*sin(7*a+.013*y)+32*sin(4*a-.01*y)
    edge=max(0,min(1,(y-h+18)/38))
    light=mix('ffe885','ffac15',(y+198)/520)
    hot=mix('ff920b','ef2036',(y-70)/510)
    color=mix(light,hot,edge)
    body=mix(mix(color,'ff9c0f',.33*(1-cos(a))),'fb3817',min(1,((p.x/426)**2+((y+47)/390)**2)**2)*.86)
    streak=max(0,cos(a+.58+.42*sin(y*.011)))**8
    wick=mix("d91134","ff8c09",.24+.3*cos(a*3+y*.006)+.45*streak)
    wick=mix(wick,"ffe145",streak*max(0,1-abs(y-456)/255))
    return mix(body,wick,(y-205)/150)
def plume(rows,n,paint):
    loft('ff5912',[(y,r,r*.945,x,z) for x,y,z,r in spline(rows,5)],n,6,paint=paint)
plume([(0,-441,0,2),(0,-430,0,100),(0,-391,0,216),(0,-329,0,304),(0,-247,0,367),(0,-145,0,409),(0,-34,0,420),(0,71,0,402),(0,178,0,357),(9,285,0,290),(49,395,-12,217),(110,489,-10,163),(97,585,0,123),(-28,681,15,79),(-100,776,24,36),(-77,872,16,1)],96,flame)
def tongues(c,p,a,t,j):
    return mix(mix('ffec47','ff6b09',t+.26*sin(a+1.6*t)),'e81a32',t**2)
for s in [-1,1]:
    plume([(s*202,-111,-17,60),(s*263,74,-22,134),(s*292,206,-37,125),(s*351,340,-53,86),(s*359,430,-48,42),(s*316,545+60*s,-51,1)],40,tongues)
    part('Arm'+str(s),'Float',(s*362,-88,0))
    plume([(s*397,-155,44,2),(s*448,-132,60,55),(s*502,-74,76,80),(s*524,-8,86,59),(s*513,55,78,33),(s*539,126,60,1)],28,tongues)
    part('Foot'+str(s),'Float',(s*142,-387,0))
    oval('971627',(s*158,-445,48),(94,83,135),7,28,16,rot(-.22,.19*s,.21*s),lambda c,p,a,t,j:mix('691532','ff5e13',t))
    part('Eye'+str(s),'Float',(s*187,18,350))
    A=rot(-.095,s*.494,-s*.10);O=V((s*187,18,354))
    def eye(c,x,y,z,w,h,d,k=7):
        oval(c,O+A@V((x,y,z)),(w,h,d),k,26,17,A)
    eye('481126',0,4,0,85,108,32)
    eye('e2faff',0,-3,3,81,101,33)
    eye('5c1724',-s*9,2,15,71,98,28)
    oval('0e58c0',O+A@V((-s*9,-3,22)),(67,92,25),7,32,20,A,lambda c,p,a,t,j:mix('ffae0a','61132e',min(1,t*1.6)))
    eye('280f28',-s*9,17,31,54,71,21)
    eye('ffffff',-s*9-25,53,52,22,25,8,6)
    eye('ffefad',-s*9+27,-41,46,9,10,5,6)
    part('Smile','Float')
    tube('751531',[(s*112,153,347,2),(s*151,184,312,9),(s*199,191,287,10),(s*245,179,262,2)],1,7,9,5,Y,.55)
    oval('ff6244',(s*252,-99,307),(65,25,16),7,22,11,rot(.21,s*.67,0))
    oval('ffdae0',(s*246,-94,325),(13,6,6),6,10,6)
# Mouth follows the rounded front of the flame surface.
def lip(c,w,top,bot,offset):
    rows=[]
    for j in range(11):
        row=[]
        for i in range(33):
            t=(i-16)/16;x=t*w;y=top(t)+(bot(t)-top(t))*j/10
            z=402+offset-.00124*x*x-.0011*(y+30)**2
            row.append(V((x,y,z)))
        rows.append(row+list(reversed([p-Z*6 for p in row])))
    grid(rows,c,7,reverse=True)
lip('351533',92,lambda t:-61+24*t*t,lambda t:-180+141*t*t,5)
lip('ff6387',54,lambda t:-109-12*t*t,lambda t:-171+49*t*t,8)
lip('ffa6a0',31,lambda t:-141-4*t*t,lambda t:-164+18*t*t,10)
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
    f=1 if mode=='Idle' else 2 if mode=='Flare' else 3
    a=.17*f*sin(t)
    joints={'Float':(.08*sin(t)+(.13 if f==2 else 0),.12*sin(t),.047*f*cos(t))}
    for s in [-1,1]:
        joints['Arm'+str(s)]=(.15*f*cos(t),0,s*(a+(.52 if f==3 else 0)))
        joints['Foot'+str(s)]=(.22*f*sin(t)*s,0,s*.14*sin(t))
    return joints,(.025*sin(t),.036*f*(1-cos(t)),0)
doc['animations']=[]
for mode in ['Idle','Flare','Leap']:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration={'Idle':2.8,'Flare':1.6,'Leap':1.15}[mode]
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
(out/'flammi.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/'flammi.blend').resolve()),compress=True)
