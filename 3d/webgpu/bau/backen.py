# Backt die Oberflaechen-Details des Original-Scans als Normalentextur auf das vereinfachte Netz: backen.py name quelle groesse
import bpy,sys,os,json,numpy as np,time
n,q,res=sys.argv[1],sys.argv[2],int(sys.argv[3]);t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=1;s.render.threads_mode='FIXED';s.render.threads=2
bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'ph/{q}/{q}.gltf'));hoch=[o for o in s.objects if o.type=='MESH']
k=json.load(open(f'scan_roh/{n}.json'));b=open(f'scan_roh/{n}.bin','rb').read();F=np.frombuffer(b,np.float32,k['nv']*8).reshape(-1,8);I=np.frombuffer(b,np.uint32,k['ni'],k['nv']*32).reshape(-1,3)
m=bpy.data.meshes.new('tief');m.from_pydata(np.stack([F[:,0],-F[:,2],F[:,1]],1).tolist(),[],I.tolist());u=m.uv_layers.new(name='uv');uv=F[I.ravel()][:,6:8].copy();uv[:,1]=1-uv[:,1];u.data.foreach_set('uv',uv.ravel().astype(np.float32))
m.normals_split_custom_set_from_vertices(np.stack([F[:,3],-F[:,5],F[:,4]],1).tolist());o=bpy.data.objects.new('tief',m);s.collection.objects.link(o)
im=bpy.data.images.new('n',res,res,float_buffer=False);im.colorspace_settings.name='Non-Color';ma=bpy.data.materials.new('t');ma.use_nodes=True;nd=ma.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;ma.node_tree.nodes.active=nd;m.materials.append(ma)
for x in hoch:x.select_set(True)
o.select_set(True);bpy.context.view_layer.objects.active=o
gr=max(a-b_ for a,b_ in zip(k['hi'],k['lo']));b_=s.render.bake;b_.use_selected_to_active=True;b_.cage_extrusion=gr*.008;b_.max_ray_distance=gr*.02;b_.margin=8;b_.normal_space='TANGENT'
bpy.ops.object.bake(type='NORMAL');im.filepath_raw=os.path.abspath(f'scan_roh/{n}_n.png');im.file_format='PNG';im.save();print(n,'gebacken',round(time.time()-t,1),'s')
