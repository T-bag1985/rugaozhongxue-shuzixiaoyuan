from su import *
def many(o,f):
 p=(R*20000)();n=S();call(f,o,S(len(p)),p,B(n));return [R(i) for i in p[:n.value]]
def name(o,f):
 s=new('StringCreate');call(f+'GetName',o,B(s));t=C.create_string_buffer(4096);n=S()
 call('StringGetUTF8',s,S(4096),t,B(n));call('StringRelease',B(s));return t.value.decode()
def verify(fn):
 a=R();call('ModelCreateFromFile',B(a),fn.encode())
 print(fn)
 e=new('ModelGetEntities',a)
 inst=many(e,'EntitiesGetInstances');print('roots',len(inst))
 allns=[]
 for k in inst:
  l=new('DrawingElementGetLayer',k);x=name(l,'Layer')
  assert name(k,'ComponentInstance')==x
  allns.append(x)
 print(allns)
 for s in many(a,'ModelGetScenes'):
  c=new('SceneGetCamera',s)
  p,l,u=P(),P(),P();call('CameraGetOrientation',c,p,l,u)
  f=D();v=C.c_bool();call('CameraGetPerspective',c,B(v))
  if v.value:
   call('CameraGetPerspectiveFrustumFOV',c,B(f))
   assert 16<f.value<90
  else:
   call('CameraGetOrthographicFrustumHeight',c,B(f));assert 15<f.value/K<500
  print(name(s,'Scene'),[round(v/K,2) for v in p],f.value)
 tf=0;details={}
 for d in many(a,'ModelGetComponentDefinitions'):
  ent=new('ComponentDefinitionGetEntities',d)
  nf=S();call('EntitiesGetNumFaces',ent,B(nf))
  if not nf.value:continue
  faces=many(ent,'EntitiesGetFaces');tf+=len(faces)
  for f in faces:
   m=R();t=R()
   if api.SUFaceGetFrontMaterial(f,B(m))==0 and api.SUMaterialGetTexture(m,B(t))==0:
    mn=name(m,'Material')
    if mn in details:details[mn][0]+=1;continue
    h=new('FaceGetUVHelper',f,1,0,R());qs=[]
    for v in many(f,'FaceGetVertices'):
     p=P();q=P();call('VertexGetPosition',v,p);call('UVHelperGetFrontUVQ',h,p,q);qs.append([round(q[i]/q[2],4) for i in range(2)])
    details[mn]=[1,qs]
    call('UVHelperRelease',B(h))
 print(tf,details)
 ro=new('ModelGetRenderingOptions',a)
 for key in ['EdgeDisplayMode','RenderMode','Texture']:
  t=new('TypedValueCreate');v=C.c_int()
  if not api.SURenderingOptionsGetValue(ro,key.encode(),B(t)):
   if not api.SUTypedValueGetInt32(t,B(v)):print(key,v.value)
   elif not api.SUTypedValueGetBool(t,B(v)):print(key,v.value)
  call('TypedValueRelease',B(t))
 call('ModelRelease',B(a))
for fn in ['rugo.skp','class.skp','park.skp','bar.skp','south.skp','north.skp','field.skp']:verify(fn)
