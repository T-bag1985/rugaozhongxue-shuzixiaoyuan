import bpy,os,pickle,sys,math,mathutils
from math import radians,pi
from mathutils import Matrix as M,Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)))
nodes,colors,tex,views,roots=pickle.load(open('geo.bin','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=5;scene.cycles.max_bounces=3;scene.cycles.use_denoising=True
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('天光');scene.world.use_nodes=True
sky=scene.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.75,.85,1,1);sky.inputs[1].default_value=.86
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=.52
def light(t,loc,energy,size,color):
 d=bpy.data.lights.new(t,t);o=bpy.data.objects.new(t,d);scene.collection.objects.link(o);o.location=loc;d.energy=energy;d.color=color
 if t=='SUN':d.angle=size;o.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
 else:d.shape='DISK';d.size=size
 return o
sun=light('SUN',(-.54,-.57,1),3,.18,(1,.905,.746))
mat={};meshes={}
def material(k):
 if k in mat:return mat[k]
 m=bpy.data.materials.new(k);mat[k]=m;m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 if k in tex:
  n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(os.path.abspath(tex[k]),check_existing=True);nt.links.new(n.outputs[0],p.inputs['Base Color'])
 else:
  rgb=bytes.fromhex(colors.get(k,k));rgba=[(v/255)**2.2 for v in rgb[:3]]+[1]
  p.inputs['Base Color'].default_value=rgba
  if len(rgb)>3:p.inputs['Alpha'].default_value=rgb[3]/255
  if k in ['玻璃','天窗','银','大理石','铜']:p.inputs['Roughness'].default_value=.21
  if k in ['池水','河水']:p.inputs['Roughness'].default_value=.52
  if k in ['暖灯','灯芯']:
   p.inputs['Emission Color'].default_value=rgba;p.inputs['Emission Strength'].default_value=3.3
 return m
def geom(k):
 if k in meshes:return meshes[k]
 g,ins=nodes[k];mesh=bpy.data.meshes.new(k);meshes[k]=mesh
 points={};idx={};faces=[];mi=[]
 for c,v,uv in g:
  faces.append([points.setdefault(p,len(points)) for p in v]);mi.append(idx.setdefault(c,len(idx)))
 mesh.from_pydata(list(points),[],faces)
 for t in idx:mesh.materials.append(material(t))
 mesh.polygons.foreach_set('material_index',mi)
 if any(uv for c,v,uv in g):
  uvmap=mesh.uv_layers.new()
  for p,(_,_,uv) in zip(mesh.polygons,g):
   if uv:
    for j,l in enumerate(p.loop_indices):uvmap.data[l].uv=uv[j*2:j*2+2]
 mesh.update();return mesh
def put(k,mt):
 g,ins=nodes[k]
 if g:
  obj=bpy.data.objects.new(k,geom(k));scene.collection.objects.link(obj);obj.matrix_world=mt
 for kk,pos,rot,scale,tag in ins:put(kk,mt@M.Translation(pos)@M.Rotation(rot,4,'Z')@M.Diagonal((*scale,1)))
args=sys.argv[sys.argv.index('--')+1:];w=int(args[0]);ids=list(map(int,args[1:]))
indoor=min(ids)>=11 and max(ids)<=14
for k in roots:
 if (indoor and k[:2] in ['08','09']) or not indoor:put(k,M.Identity(4))
if indoor:
 lights=[((46.6,76.7,3.35),108,3),((45.85,72.4,3.64),130,3),((43.34,74.35,3.66),74,2),((47.2,70.5,3.5),51,2),((36,76,9.7),1000,9)]
 for pos,e,s in lights:light('AREA',(pos[0]+6.0,pos[1]-3.5,pos[2]),e,s,(1,.79,.585))
 scene.view_settings.exposure=.05
 scene.cycles.samples=8
camera=bpy.data.cameras.new('Camera');camera.sensor_fit='VERTICAL';cam=bpy.data.objects.new('Camera',camera);scene.collection.objects.link(cam);scene.camera=cam
scene.render.resolution_x=w;scene.render.resolution_y=int(w*.625)
camera.clip_start=.02;camera.clip_end=1400
for i in ids:
 name,eye,look,fov=views[i-1]
 scene.render.resolution_y=int(w*(.5625 if i>=41 else .625))
 cam.location=eye;cam.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 camera.type='ORTHO' if eye[:2]==look[:2] else 'PERSP';camera.ortho_scale=fov
 camera.lens=camera.sensor_height/(2*math.tan(radians(fov)*.5))
 if not indoor:
  sun.rotation_euler=Vector((.42,-.39,1) if i in [3,4,5,6,26,27,28] else (-.54,-.57,1)).to_track_quat('Z','Y').to_euler()
  scene.view_settings.exposure=1.1 if i in [3,4,5,6,26,27,28] else .18
 if i in (21,22,23,29,31):
  sun.rotation_euler=Vector((-.37,.65,1)).to_track_quat('Z','Y').to_euler()
 if 41<=i<=46:sun.rotation_euler=Vector((.64,-.56,1)).to_track_quat('Z','Y').to_euler()
 if i in (26,27,28):scene.view_settings.exposure=.84
 if i>46:
  north=i in (51,52,56,57,58,65,66)
  sun.rotation_euler=Vector((.47,.85,1.13) if north else (-.83,-.31,1.05)).to_track_quat('Z','Y').to_euler()
  scene.view_settings.exposure=.22
  scene.cycles.samples=6 if w>900 else 3
 scene.render.filepath=os.path.abspath('v%02d.jpg'%i)
 bpy.ops.render.render(write_still=True)
