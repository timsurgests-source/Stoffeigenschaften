# Kachelbare Textur "Schwarzdorn-Reisig" fuer das Gradierwerk: in Blender gebaute Zweige, von vorn aufgenommen
import bpy,random,math,os,sys
Z=os.path.abspath(os.environ.get('ZIEL','roh_tex'));random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('PROBEN','24'));s.cycles.use_denoising=False
s.render.resolution_x=s.render.resolution_y=1024;s.view_settings.view_transform='Raw'
cu=bpy.data.curves.new('z','CURVE');cu.dimensions='3D';cu.bevel_depth=.0045;cu.bevel_resolution=0;cu.resolution_u=2
def zweig(x,y,z,w,l,r,t):
    n=6;p=[(x,y,z)]
    for i in range(n):
        w+=random.gauss(0,.16);z+=random.gauss(0,.006);x+=math.cos(w)*l/n;y+=math.sin(w)*l/n;p.append((x,y,z))
        if t<2 and random.random()<.75:kinder.append((x,y,z,w+random.choice((-1,1))*random.uniform(.5,1.2),l*random.uniform(.18,.45),r*.55,t+1))
    linien.append((p,r))
linien=[];kinder=[]
for i in range(300):
    zz=random.random();kinder.append((random.random(),random.random(),zz*.13,random.gauss(-.12,.42)+(math.pi if random.random()<.5 else 0),random.uniform(.35,.8),random.uniform(.6,1.5),0))
while kinder:zweig(*kinder.pop())
for p,r in linien:
    xs=[q[0] for q in p];ys=[q[1] for q in p]
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            if max(xs)+dx<-.03 or min(xs)+dx>1.03 or max(ys)+dy<-.03 or min(ys)+dy>1.03:continue
            sp=cu.splines.new('POLY');sp.points.add(len(p)-1)
            for i,(a,b,c) in enumerate(p):sp.points[i].co=(a+dx,b+dy,c,1);sp.points[i].radius=r*(1-.55*i/len(p))
o=bpy.data.objects.new('z',cu);s.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=1.2,location=(.5,.5,-.03));gr=bpy.context.object
def mat(n,f):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');nt.links.new(em.outputs[0],out.inputs[0]);f(nt,em);return m
def farbe(nt,em):
    g=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Position'],sx.inputs[0])
    ra=nt.nodes.new('ShaderNodeValToRGB');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.03;mr.inputs[2].default_value=.15;nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],ra.inputs[0])
    e=ra.color_ramp.elements;e[0].color=(.004,.003,.002,1);e[0].position=.12;e[1].color=(.25,.20,.145,1);e[1].position=1;x=e.new(.55);x.color=(.085,.062,.042,1)
    no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=60;mu=nt.nodes.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=.7
    nt.links.new(ra.outputs[0],mu.inputs[6]);nt.links.new(no.outputs[0],mu.inputs[7]);ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.05;ao.samples=16;nt.links.new(mu.outputs[2],ao.inputs[0]);nt.links.new(ao.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.7
def normal(nt,em):
    g=nt.nodes.new('ShaderNodeNewGeometry');v=nt.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.5,.5,.5);v.inputs[2].default_value=(.5,.5,.5);nt.links.new(g.outputs['Normal'],v.inputs[0]);nt.links.new(v.outputs[0],em.inputs[0])
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));cam.data.type='ORTHO';cam.data.ortho_scale=1;cam.location=(.5,.5,2);s.collection.objects.link(cam);s.camera=cam
s.render.image_settings.file_format='PNG'
for n,f in (('c',farbe),('no',normal)):
    m=mat(n,f);cu.materials.clear();cu.materials.append(m);gr.data.materials.clear();gr.data.materials.append(m);s.render.filepath=f'{Z}/dornen_{n}.png';bpy.ops.render.render(write_still=True)
import numpy as np,cv2
c=cv2.imread(f'{Z}/dornen_c.png')[...,:3].astype(np.float32)/255;n=cv2.imread(f'{Z}/dornen_no.png')[...,:3]
c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
cv2.imwrite(f'{Z}/23_a.png',(np.dstack([c,np.full(c.shape[:2],.85)])*255+.5).clip(0,255).astype(np.uint8));cv2.imwrite(f'{Z}/23_n.png',np.dstack([n[...,2]]*3+[n[...,1]]))
print('Zweige',len(linien))
