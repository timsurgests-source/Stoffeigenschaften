"""Reward models. Blender 4.3:
blender -b -t 3 --python-exit-code 1 -P build_belohnungen.py -- ./out kristallo
Repeat with atomion. Same pivot, animation and material conventions as build_quartet.py.
"""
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
def facet(vertices,colors,finish=5):
    """Split vertices at each facet to preserve crisp edges and highlights."""
    j=len(cur['v'])
    cur['faces'].append(tuple(range(j,j+len(vertices))))
    for p,c in zip(vertices,colors):
        cur['v'].append(V(p));cur['color'].append(rgb(c));cur['kind'].append(finish)

def gem(center,r,h,palette,angle=0,n=6):
    C=V(center);M=rot(0,0,angle)
    def pt(i,w,y):
        a=tau*i/n
        return C+M@V((w*r*sin(a),h*y,w*r*cos(a)))
    for i in range(n):
        low,mid,high=palette
        f=.78+.22*cos(tau*i/n+.48)
        a,b=pt(i,.91,-.24),pt(i+1,.91,-.24)
        c,d=pt(i,1,.18),pt(i+1,1,.18)
        facet([pt(i,0,-.5),b,a],[mid,low,mid])
        facet([a,b,d,c],[tint(low,f),mid,tint(high,f),high])
        facet([c,d,pt(i,0,.5)],[mid,tint(mid,f),high],6)

def star(c,p,r):
    for a,l in [(0,r),(pi/2,r*.74)]:
        oval(c,p,(r*.18,l,r*.18),6,6,6,rot(0,0,a))
    oval('ffffff',p,r*.23,6,7,5)

def line(c,path,r=5,k=6):
    tube(c,path,r,k,7,2)
def ellipse(p,u,v,c,r,k=4,n=48):
    tube(c,[V(p)+u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)],r,k,8,1,Z,1,True)

amethyst=('5828b2','a859fb','fff4ff')
cyan=('195bbb','25deef','e9ffff')
sun=('cc5313','ffb000','fffba4')
# The gem body is a six-sided prism with an asymmetric double termination.
def kristallo():
    def pt(i,w,y):
        a=i*tau/6
        return V((w*sin(a),y,w*.91*cos(a)))
    for i in range(6):
        a,b=pt(i,349,-269),pt(i+1,349,-269)
        c,d=pt(i,386,173),pt(i+1,386,173)
        c.y-=61*cos(i*tau/3)
        d.y-=61*cos((i+1)*tau/3)
        bot,top=V((0,-444,0)),V((0,501,0))
        mid='43d4e4' if i%2 else '249ac8'
        facet([bot,b,a],['bcafff','2549bc','7b4cd0'])
        facet([a,b,d,c],['2f9ec6',mid,'96ffff' if i%2 else '57e7f8','baffff'],7)
        facet([c,d,top],[mid,'efffff','c9fdff'],7)
        line('97fbff',[a,c],4)
        line('e0ffff',[c,d],5)
        line('a68cff',[bot,a],4)
        line('e2ffff',[c,top],4)
        line('aaffff',[a,b],5)
    eyes('Float',122,-46,267,.49,'7737d0',.98)
    for s in (-1,1):
        oval('ff86bb',(s*221,-130,224),(47,20,13),7,14,8,rot(0,s*.49))
        for j in range(3):oval('ffedf9',(s*(198+j*20),-125+j*2,246-j*10),6,6,8,4)
        line('262a63',[(0,-156,335),(s*37,-149,321),(s*65,-129,304)],9,7)
        line('c483ff',[(s*45,-230,318),(s*130,-215,265),(s*234,-171,210)],7)
        # Detached splinters have independent pivots so the greeting fans outward.
        for j in range(2):
            pivot=(s*(429+49*j),-76+262*j,18-97*j)
            part('Shard'+str(s)+'_'+str(j),'Float',pivot)
            gem(pivot,82-j*33,290-j*123,amethyst if not j else cyan,-s*(.24+.34*j))
            line('e3c9ff',[(pivot[0]-s*16,pivot[1]-22,pivot[2]+(74-j*30)),(pivot[0]+s*4,pivot[1]+35,pivot[2]+(74-j*30))],4)
        part('Float')
    gem((0,186,307),61,163,amethyst)
    star('fffaff',(-151,202,261),46)
    star('e4d3ff',(176,-215,242),28)

# Two foreshortened orbits, each in its own inclined plane around the core.
def orbit(s,a):
    return rot(0,0,s*.49)@V((696*cos(a),301*sin(a),-sqrt(696**2-301**2)*sin(a)))

def atomion():
    def shell(c,p,a,t,j):
        c=mix('4a27b6','ac85ff',t)
        return mix(c,'ece1ff',.82*exp(-((p.x+155)**2+(p.y-192)**2+(p.z-252)**2)/40200))
    oval('6b4fd6',(0,0,0),(368,358,368),5,44,28,paint=shell)
    eyes('Float',129,34,336,.34,'8c58fb',1.09)
    smile(-94,362,69)
    for s in (-1,1):
        oval('ff8abb',(s*228,-59,286),(48,20,11),7,16,8,rot(0,s*.65))
        star('ffd876',(s*238,-59,299),16)
        for j in range(3):
            oval('ffd976',(s*(67+j*25),194+17*j,308-19*j),11-j*2,6,8,5)
        # Bright enamel filament on a gold setting.
        path=[orbit(s,tau*i/64) for i in range(64)]
        tube('eb8811',path,18,4,8,1,Z,1,True)
        tube('57f3ee',[p+17*Z for p in path],9,6,7,1,Z,1,True)
        p=orbit(s,0 if s==1 else pi)
        part('Electron'+str(s),'Float')
        oval('ffc023',p,76,4,20,12,paint=grad('f17813','ffea5f'))
        oval('fffbc8',p+V((-20,32,58)),17,6,9,6)
        ellipse(p,X*88,Y*88,'ffe376',4,6,28)
        part('Float')
    # A segmented solar halo and floating five-point coronet.
    ellipse((0,0,-390),X*461,Y*461,'ffb11a',8,6,64)
    for j in range(16):
        a=tau*(j+.5)/16
        p=V((461*sin(a),461*cos(a),-390))
        gem(p,14,57,sun,-a,4)
    part('Crown','Float',(0,408,0))
    ellipse((0,364,0),X*157,Z*157,'ffad19',22,4)
    ellipse((0,386,0),X*169,Z*169,'ffe258',10,6)
    for j in range(5):
        a=j*tau/5
        def radial(t,r,y):return V((sin(t)*r,y,cos(t)*r))
        l=radial(a-pi/5,165,384);r=radial(a+pi/5,165,384)
        peak=radial(a,215,547 if j==0 else 508);m=radial(a,178,385)
        facet([l,m,peak],['ffdf42','f58b0c','fffbad'],6)
        facet([m,r,peak],['bb5412','ffcd14','fff0a7'],4)
        facet([peak,r,l],['fffa91','cc6717','ffc900'])
        oval('fff282',peak,22,6,12,8)
        gem(radial(a,187,411),23,60,cyan if j else amethyst,-.18*sin(a),5)
    part('Float')
    gem((0,213,303),41,112,sun)

if species=='kristallo':kristallo()
elif species=='atomion':atomion()
else:raise ValueError(species)
# Paired particle clusters cost two draws per character.
for s in (-1,1):
    part('Lights'+str(s),'Float')
    for j in range(5):
        x,y,z=[(332,282,3),(230,372,31),(430,-293,18),(302,-352,24),(540,58,14)][j]
        if species=='atomion':x+=158;y*=1.11
        star('ffd864' if species=='atomion' else 'cd90ff',(s*x,y,z),[39,17,31,20,13][j])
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

modes=['Idle','Resonate','Prism'] if species=='kristallo' else ['Idle','Align','Supernova']
doc['animations']=[]
for modeIndex, mode in enumerate(modes):
    clip=dict(name=mode,samplers=[],channels=[])
    frames=40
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
    approach=modeIndex==1
    burst=modeIndex==2
    track('Float','translation',lambda t,b:(0,32*sin(t)+burst*108*b+approach*22*sin(2*t),approach*62*b))
    track('Float','rotation',lambda t,b:(.037*sin(t)+approach*.16*sin(2*t)*b,.12*sin(t)+burst*.37*sin(2*t)*b,.042*sin(t)+approach*.21*b))
    if species=='atomion':
        track('Crown','translation',lambda t,b:(0,16*sin(t)+burst*63*b,0))
        track('Crown','rotation',lambda t,b:(.09*sin(t),.19*sin(t)+burst*.72*b,0))
    for s in (-1,1):
        track('Lights'+str(s),'translation',lambda t,b:(s*(18*sin(t)+burst*69*b),s*49*sin(t)+burst*27*sin(3*t),36*cos(t)))
        track('Lights'+str(s),'rotation',lambda t,b:(.09*cos(t),.11*sin(t),.1*s*sin(t)+burst*s*.34*b))
        if species=='atomion':
            # A pure rotation also keeps the electron on its orbit when clips blend.
            axis=orbit(s,0).cross(orbit(s,pi/2)).normalized()
            def revolve(t,b):
                from mathutils import Quaternion
                return Quaternion(axis,t*(1+burst)+.22*approach*sin(t))
            track('Electron'+str(s),'rotation',revolve)
        else:
            for j in range(2):
                name='Shard'+str(s)+'_'+str(j)
                track(name,'translation',lambda t,b:(s*(19*sin(t+j)+burst*95*b),43*sin(t+s+j)+approach*63*b,39*cos(t+j)))
                track(name,'rotation',lambda t,b:(.12*sin(t),.35*sin(t+s),s*(.17*sin(t+j)+burst*.72*b)))
    doc['animations'].append(clip)
doc['buffers']=[dict(byteLength=len(data))]
while len(data)%4:data.append(0)
desc=json.dumps(doc,separators=(',',':')).encode()
desc+=b' '*(-len(desc)%4)
(out/(species+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(data)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(data),b'BIN\0')+data)
if not quick:bpy.ops.wm.save_as_mainfile(filepath=str((out/(species+'.blend')).resolve()),compress=True)
