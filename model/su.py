# SketchUp 2022 C API bridge. All model coordinates in metres.
import os,sys,ctypes as C, math, time
from pathlib import Path
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
R=C.c_void_p;D=C.c_double;S=C.c_size_t;B=C.byref;P=D*3
K=1000/25.4
lib=Path(os.environ.get('SU_HOME','C:/Program Files/SketchUp/SketchUp 2022'))
dll_dir=os.add_dll_directory(str(lib))
api=C.CDLL(str(lib/'SketchUpAPI.dll'))
api.SUInitialize()
class MI(C.Structure):
 _fields_=[('n',S),('uv',D*8),('idx',S*4),('mat',R)]
def call(f,*args):
 r=getattr(api,'SU'+f)(*args)
 if r:raise RuntimeError(f,r)
def new(f,*args):
 a=R();call(f,*args,B(a));return a
def setter(f,a,name):call(f,a,name.encode('utf8'))
def typed(where,kind,v):
 t=new('TypedValueCreate')
 call('TypedValueSet'+kind,t,v)
 err=getattr(api,'SU'+where[0]+'SetValue')(where[1],where[2].encode(),t)
 call('TypedValueRelease',B(t))
 if err:print('setting',where[2],err)
def cam(eye,look,fov,a=None):
 a=a or new('CameraCreate'); up=P(0,0,1) if eye[:2]!=look[:2] else P(0,1,0)
 call('CameraSetOrientation',a,P(*(p*K for p in eye)),P(*(p*K for p in look)),up)
 call('CameraSetPerspective',a,1)
 call('CameraSetFOVIsHeight',a,1)
 if eye[:2]==look[:2]:
  call('CameraSetPerspective',a,0)
  call('CameraSetOrthographicFrustumHeight',a,D(fov*K))
 else:call('CameraSetPerspectiveFrustumFOV',a,D(fov))
 return a
def write(data,path):
 nodes,colors,tex,scenes,roots=data
 m=new('ModelCreate');e=new('ModelGetEntities',m)
 setter('ModelSetName',m,'江苏省如皋中学 · 数字校园 V06 · 2026-12-22')
 setter('ModelSetDescription',m,'航拍与现场影像推定，未实测。尺寸和位置请复核。')
 rend=new('ModelGetRenderingOptions',m)
 for k,v in [('DrawGround',False),('DisplaySketchAxes',False),('DrawHorizon',False),('DrawSilhouettes',False),('DrawHidden',False)]:
  typed(('RenderingOptions',rend,k),'Bool',v)
 typed(('RenderingOptions',rend,'EdgeDisplayMode'),'Int32',0)
 typed(('RenderingOptions',rend,'FaceFrontColor'),'Color',(C.c_ubyte*4)(241,240,234,255))
 typed(('RenderingOptions',rend,'BackgroundColor'),'Color',(C.c_ubyte*4)(223,233,240,255))
 opts=new('ModelGetOptionsManager',m)
 unit=new('OptionsManagerGetOptionsProviderByName',opts,b'UnitsOptions')
 for k,v in [('LengthFormat',0),('LengthUnit',2),('LengthPrecision',0)]:typed(('OptionsProvider',unit,k),'Int32',v)
 mats={};defs={};layers={};nf=0
 def mat(key):
  if key not in mats:
   a=new('MaterialCreate');setter('MaterialSetName',a,key)
   if key in tex:
    fn=tex[key]; t=R();call('TextureCreateFromFile',B(t),str(BASE/fn).encode(),D(1),D(1))
    call('MaterialSetType',a,1);call('MaterialSetTexture',a,t)
   else:
    rgb=bytes.fromhex(colors.get(key,key))
    call('MaterialSetColor',a,(C.c_ubyte*4)(*rgb[:3],255))
    if len(rgb)>3:call('MaterialSetUseOpacity',a,1);call('MaterialSetOpacity',a,D(rgb[3]/255))
   call('ModelAddMaterials',m,S(1),B(a));mats[key]=MI(0,(D*8)(),(S*4)(),a)
  return mats[key]
 def instance(ents,ins,layer=None):
  key,pos,angle,sc,name=ins
  if key not in defs:define(key)
  a=new('ComponentDefinitionCreateInstance',defs[key])
  x,y,z=pos;u,v,w=sc;c=math.cos(angle);s=math.sin(angle)
  ar=(D*16)(c*u,s*u,0,0,-s*v,c*v,0,0,0,0,w,0,x*K,y*K,z*K,1)
  call('ComponentInstanceSetTransform',a,ar)
  if name:setter('ComponentInstanceSetName',a,name)
  call('EntitiesAddInstance',ents,a,None)
  if layer:
   if layer not in layers:
    l=new('LayerCreate');setter('LayerSetName',l,layer);call('ModelAddLayers',m,S(1),B(l));layers[layer]=l
   call('DrawingElementSetLayer',a,layers[layer])
 def define(key):
  nonlocal nf
  faces,children=nodes[key]
  a=new('ComponentDefinitionCreate');defs[key]=a;setter('ComponentDefinitionSetName',a,key)
  call('ModelAddComponentDefinitions',m,S(1),B(a))
  ents=new('ComponentDefinitionGetEntities',a)
  if faces:
   gi=new('GeometryInputCreate')
   pts={};ff=[]
   for k,vs,uv in faces:
    idx=[pts.setdefault(v,len(pts)) for v in vs];ff.append((k,idx,uv))
   vv=(D*(3*len(pts)))(*(p*K for v in pts for p in v))
   call('GeometryInputSetVertices',gi,S(len(pts)),vv)
   for k,idx,uv in ff:
    loop=new('LoopInputCreate');fi=S()
    for v in idx:call('LoopInputAddVertexIndex',loop,S(v))
    call('GeometryInputAddFace',gi,B(loop),B(fi))
    inf=mat(k)
    if uv:inf=MI(len(idx),(D*8)(*uv),(S*4)(*idx),inf.mat)
    call('GeometryInputFaceSetFrontMaterial',gi,fi,B(inf))
    if not uv:call('GeometryInputFaceSetBackMaterial',gi,fi,B(inf))
   call('EntitiesFill',ents,gi,1)
   call('GeometryInputRelease',B(gi));nf+=len(ff)
  for child in children: instance(ents,child)
 for key in roots:
  instance(e,(key,(0,0,0),0,(1,1,1),key),key)
  print(key,nf,len(defs),flush=True)
 for name,eye,look,fov in scenes:
  sc=new('SceneCreate');setter('SceneSetName',sc,name)
  call('SceneSetUseCamera',sc,1)

  i=C.c_int(-1);call('ModelAddScene',m,-1,sc,B(i))
  cam(eye,look,fov,a=new('SceneGetCamera',sc))
 cam(*scenes[0][1:],a=new('ModelGetCamera',m))
 print('saving',path,flush=True)
 call('ModelSaveToFile',m,str(path).encode());call('ModelRelease',B(m))
 check(path)
def check(path):
 a=R();call('ModelCreateFromFile',B(a),str(path).encode())
 for n in ['Scenes','ComponentDefinitions','Layers','Materials']:
  i=S();call('ModelGetNum'+n,a,B(i));print(n,i.value,end=' ')
 print()
 call('ModelRelease',B(a))
if __name__=='__main__':
 if len(sys.argv)>1:check(sys.argv[1])
 else:
  face=[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]
  write(({'试件':([('贴图',face,[0,0,1,0,1,1,0,1]),('ff0000',[(0,0,0),(0,1,0),(1,0,0)],None)],[])},{},{'贴图':'p8.jpg'},[('01 测试',(0,-3,1),(0,0,0),45)],['试件']),'sample.skp')
