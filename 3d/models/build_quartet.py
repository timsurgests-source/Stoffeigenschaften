"""Blender 4.3: blender -b -P models/build_quartet.py -- models frosti (or voltaro, zitrolli, laugo)"""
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
def smile(y,z,w=70):
    sweep('401a3c',[(-w,y+20,z-6,3),(-w*.54,y-4,z,8),(0,y-11,z,9),(w*.54,y-4,z,8),(w,y+20,z-6,3)],7)
def fox():
    snow='d2f6ff';ice='65ceff'
    ball(ice,(0,-131,-70),(231,205,391),0,None,grad('5099e9',snow))
    for s in [-1,1]:
        for f in [-1,1]:
            x=s*(146 if f<0 else 115);z=164 if f>0 else -290
            part(('Front' if f>0 else 'Back')+str(s),'Float',(x,-130,z))
            sweep(ice,[(x,-106,z,88),(x,-218,z-18,94 if f<0 else 71),(x,-360,z-12,54),(x,-437,z,58)],0,1.08,grad(snow,'378ed7'))
            ball(white,(x,-447,z+31),(78,59,101))
            for j in [-1,1]:ball(snow,(x+j*29,-457,z+92),(35,40,47))
    part('Tail','Float',(0,-128,-330))
    sweep(ice,[(0,-156,-326,67),(-127,-128,-506,115),(-352,2,-535,161),(-497,216,-470,145),(-516,405,-367,88),(-451,541,-275,2)],0,.91,lambda c,p,a,t,j:mix('3371cc','a1efff',t*1.6) if t<.59+.07*cos(6*a) else rgb(white),Y)
    part('Head','Float',(0,99,215))
    ball(snow,(0,139,220),(328,271,275),0,None,grad('5fb6eb',snow))
    for s in [-1,1]:
        sweep(white,[(s*75,6,354,77),(s*198,35,327,100),(s*313,55,257,64),(s*396,124,206,1)],0,.75)
        sweep(white,[(s*145,-39,300,65),(s*222,-58,257,69),(s*319,-37,198,2)])
        part('Ear'+str(s),'Head',(s*205,295,187))
        for inner in [False,True]:
            d=55 if inner else 0
            crest=[(s*192,273,197+d,98),(s*215,371,190+d,111),(s*268,528,168+d,68),(s*299,652,143+d,1)]
            if inner:crest=[(x,y-28-(y-273)*.13,z,r*.72) for x,y,z,r in crest]
            tube(ice,crest,1,7,8,4,Z,1.24,paint=lambda c,p,a,t,j:mix('562eba' if inner else '4aa9eb','28eaff' if inner else 'f2ffff',t)*(.9+.13*cos(a*3)))
        part('Head')
    eyes('Head',137,150,470,.35,'19caf5',.96)
    ball(white,(0,56,451),(135,85,111))
    ball(ink,(0,93,556),(41,27,22),3)
    for s in [-1,1]:
        sweep(ink,[(0,57,562,5),(s*29,40,560,5),(s*61,60,551,2)],7)
        ball('ff9db7',(s*214,66,417),(39,15,12),7,rot(0,.64*s,0))
    for j in range(3):
        ball('189edc',(0,291,451),(9,45,8),7,rot(0,0,j*pi/3))
    for s in [-1,1]:
        sweep(white,[(s*126,-102,244,77),(s*85,-173,305,68),(0,-285,316,1)])
    ball('26b6ea',(0,-130,370),(42,51,32),3)
def bird():
    gold='ffb41b';navy='242451'
    ball(navy,(0,-116,-50),(265,256,281))
    ball('fff3c1',(0,-119,99),(214,230,184))
    part('Head','Float',(0,131,49))
    ball(gold,(0,143,69),(319,257,277),0,None,grad('fa7820','ffed41'))
    for s in [-1,1]:
        sweep(navy,[(s*78,164,309,73),(s*180,161,263,112),(s*268,184,190,80),(s*371,266,79,1)],0,.91)
        ball('ff6c29',(s*213,43,243),(55,37,29),7,rot(0,s*.71,0))
    eyes('Head',141,155,343,.47,'36ebf3',.9)
    for y,c in [(41,'c74b18'),(82,'ff9412')]:
        sweep(c,[(0,y,306,81),(0,y,395,59),(0,y-22,477,2)],0,.64,None,X)
    for i in range(3):
        x=(i-1)*85
        sweep(gold,[(x,311,42,61),(x,434-38*abs(i-1),-26,65),(x*1.5,558-89*abs(i-1),-182,2)],0,.85,grad('ff8d0d','fff357'))
    for s in [-1,1]:
        part('Wing'+str(s),'Float',(s*218,-24,-39))
        for j in range(4):
            y=313-144*j; x=748-55*j
            sweep(navy,[(s*196,-68,-37,62),(s*412,y*.34-65,-90,97),(s*(x-90),y-82,-130,59),(s*x,y,-187,1)],0,1.32,lambda c,p,a,t,n:rgb('28ecff' if .57<t<.7 else navy))
            sweep(gold,[(s*212,-66,-1,50),(s*340,y*.31-27,12,76),(s*(x-190),y-99,-19,1)],0,1,grad('ed6408','fff33c'))
        part('Float')
        for q in range(3):ball('f58a20',(s*(85+q*39),-344,61+21*(q%2)),(31,45,72))
    for i in [-1,0,1]:
        sweep(navy,[(0,-182,-184,69),(i*81,-264,-378,73),(i*164,-318,-650,3)],0,.72,grad(navy,gold),Y)
    for a,b in [((39,-14),(-41,-130)),((-41,-130),(35,-115)),((35,-115),(-43,-231))]:
        tube('f69203',[(a[0],a[1],280),(b[0],b[1],280)],15,6,10,1,Z)
def lemon():
    gold='ffdb16'; green='59bf35'
    ball(gold,(0,0,0),(409,349,346),0,None,grad('ff8a0d','fff94a'))
    for s in [-1,1]:
        ball(gold,(s*375,-9,0),(96,92,98))
        part('Leaf'+str(s),'Float',(s*69,287,-19))
        h=710 if s<0 else 597
        sweep(green,[(s*45,268,-20,33),(s*109,387,1,112),(s*216,h-130,0,107),(s*279,h,-35,2)],0,1.5,grad('07765a','b3ed32'))
        sweep('dfff6a',[(s*63,313,53,7),(s*114,401,114,10),(s*212,h-131,111,8),(s*262,h-47,10,1)],7)
        part('Arm'+str(s),'Float',(s*321,-119,113))
        sweep(gold,[(s*315,-121,108,49),(s*435,-136,145,67),(s*541,-53,194,41),(s*543,-23,196,2)])
        part('Foot'+str(s),'Float',(s*149,-282,9))
        ball('248f52',(s*159,-353,48),(113,96,152),0,rot(-.22,s*.15,0),grad('0e724a','b1dc2b'))
        part('Float')
        ball('ff9229',(s*238,-39,276),(60,31,16),7,rot(0,s*.58,0))
        for i in range(3):ball('ffe89c',(s*(213+20*i),-33-10*(i%2),306-13*i),6,6)
    eyes('Float',150,62,315,.31,'5bd332')
    ball('632840',(0,-73,341),(69,49,17),7)
    ball('ff6682',(0,-95,354),(48,23,9),7)
    for s in [-1,1]:
        ball('fff7cf',(s*17,-47,360),(17,19,7),7)
    for i in range(5):ball('fffdf5',(112+45*cos(i*tau/5),299+45*sin(i*tau/5),177),(29,44,21),0,rot(0,0,i*tau/5-pi/2))
    ball('ff9215',(112,299,207),29)
def jelly():
    violet='8d4ed8';mint='73ffdf'
    ball(violet,(0,115,0),(351,372,319),3,None,grad('6216ad','efa1ff'))
    for i in range(8):
        a=tau*(i+.5)/8
        u=sin(a);v=cos(a)
        part('Curl'+str(i),'Float',(u*173,-98,v*173))
        pts=[(u*r,y,v*r,w) for r,y,w in [(148,-56,99),(243,-191,103),(357,-296,86),(486,-255,58),(501,-167,38),(463,-139,6)]]
        sweep(violet,pts,3,1,grad('6932c8',mint),V((v,0,-u)))
        for r,y in [(410,-350),(471,-319)]:ball(mint,(u*r,y,v*r),24,7)
    eyes('Float',146,115,291,.39,'51f6cc')
    smile(8,307,61)
    for s in [-1,1]:
        ball('ff8dcc',(s*217,37,248),(47,20,11),7,rot(0,s*.65,0))
        for j in range(3):
            ball(mint,(s*(126+j*39),281+20*j,251-j*29),14-j*2,6)
    part('Foam','Float',(0,439,-18))
    for x,y,z,r in [(0,469,0,103),(-126,438,5,65),(113,440,-5,83),(62,547,-26,79),(-44,591,-3,44)]:
        ball('ccedff',(x,y,z),r,3,None,grad('6adbe9','fff7ff'))
        ball(white,(x-r*.37,y+r*.48,z+r*.8),r*.16,6)
    ball(white,(-91,374,207),(19,49,10),6,rot(-.73,-.26,-.53))
builders={'frosti':fox,'voltaro':bird,'zitrolli':lemon,'laugo':jelly}
builders[species]()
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

modes={'frosti':['Idle','Sniff','Leap'],'voltaro':['Idle','Fly','Charge'],'zitrolli':['Idle','Wave','Hop'],'laugo':['Idle','Swim','Bubble']}[species]
def pose(i,mode):
    t=i*tau/16;f=modes.index(mode)
    leap=max(0,sin(t))**2 if f==2 else 0
    q={'Float':(.03*sin(t),.11*sin(t),.033*cos(t))}
    lift=.009*(1-cos(t))
    if species=='frosti':
        q['Tail']=(.16*sin(t),.19*cos(t),-.11*sin(t))
        q['Head']=(.34*sin(t)**2 if f==1 else -.07*cos(t),.12*sin(t),.11*cos(t))
        for s in [-1,1]:
            q['Ear'+str(s)]=(.07*cos(t),0,s*(.09*sin(t)-.27*leap))
            for pre,d in [('Front',1),('Back',-1)]:q[pre+str(s)]=(-d*.7*leap,0,0)
        lift+=.209*leap
    if species=='voltaro':
        for s in [-1,1]:q['Wing'+str(s)]=(.14*cos(t),0,s*((.16 if not f else .53)*sin(t*(2 if f else 1))+.29*leap))
        q['Head']=(.06*sin(t),.16*sin(t),.12*cos(t))
        lift+=.054*(1-cos(t))
    if species=='zitrolli':
        for s in [-1,1]:
            q['Leaf'+str(s)]=(.16*cos(t),0,s*.12*sin(t))
            q['Arm'+str(s)]=(.23*cos(t),0,s*(.8+.43*sin(t*2) if f==1 and s==1 else .13*sin(t)+.54*leap))
            q['Foot'+str(s)]=(.5*leap*s,0,0)
        lift+=.215*leap
    if species=='laugo':
        q['Foam']=(.07*cos(t),.21*sin(t),.13*sin(t))
        for j in range(8):
            a=tau*(j+.5)/8;w=(.38 if f==1 else .16)*sin(t+j*pi/2)
            q['Curl'+str(j)]=(-w*cos(a),0,w*sin(a))
        lift+=.055*(1-cos(t))
    return q,(0,lift,0)
doc['animations']=[]
for mode in modes:
    clip=dict(name=mode,samplers=[],channels=[])
    def track(n,path,times,values,kind):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=nodes.index(n),path=path)))
        clip['samplers'].append(dict(input=times,output=accessor(values,kind),interpolation='LINEAR'))
    duration=[2.8,1.65,1.25][modes.index(mode)]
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
