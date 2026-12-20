"""Read the saved model via SketchUp's C API. Sample three walk lines and test for obstructions."""
from su import *
import numpy as np,csv
def many(o,f):
 n=S()
 call(f.replace('Get','GetNum'),o,B(n))
 if not n.value:return []
 items=(R*n.value)()
 call(f,o,n,items,B(n))
 return [R(v) for v in items[:n.value]]
def getname(k):
 s=new('StringCreate');call('ComponentInstanceGetName',k,B(s));t=C.create_string_buffer(1024);n=S()
 call('StringGetUTF8',s,S(1024),t,B(n));call('StringRelease',B(s));return t.value.decode()
mod=R();call('ModelCreateFromFile',B(mod),b'rugo.skp')
rows=[];cache={}
def collect(c,mt,tag):
 tf=(D*16)();call('ComponentInstanceGetTransform',c,B(tf))
 m=mt@np.array(tf).reshape(4,4).T
 d=new('ComponentInstanceGetDefinition',c)
 if d.value not in cache:
  ent=new('ComponentDefinitionGetEntities',d)
  children=many(ent,'EntitiesGetInstances')
  faces=[]
  for f in many(ent,'EntitiesGetFaces'):
   pts=[]
   for v in many(f,'FaceGetVertices'):
    p=P();call('VertexGetPosition',v,p);pts.append([*p,1])
   if pts:faces.append(np.array(pts))
  cache[d.value]=(faces,children)
 faces,children=cache[d.value]
 for p in faces:
  v=(p@m[:3].T)/K;a=v.min(0);b=v.max(0)
  if a[0]>2.61 or b[0]<-2.61 or b[1]<-11 or a[1]>53 or a[2]>11:continue
  rows.append((tag,a,b,v))
 for k in children:collect(k,m,tag)
for ins in many(new('ModelGetEntities',mod),'EntitiesGetInstances'):
 name=getname(ins)
 if name[:2] in ['01','02','03','04','07','10','18']:collect(ins,np.eye(4),name)
call('ModelRelease',B(mod))
def inside(x,y,v):
 a=v[:,:2];b=np.roll(a,1,axis=0)
 if abs(np.ptp(a[:,0])*np.ptp(a[:,1])-.5*abs((a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()))<.0000001:return True
 return sum(((q>y)!=(t>y)) and (x<(s-r)*(y-q)/(t-q)+r) for (r,q),(s,t) in zip(a,b))%2
def test(x):
 rects=[(tag,a,b,v) for tag,a,b,v in rows if a[0]-1e-7<=x<=b[0]+1e-7]
 step=.30*39.6/46.8*1.05
 levels=[];clear=[];obs=[];gaps=[]
 for y in np.arange(-9.981,51.63,.02):
  offset=max(-y,y-41.58,0);z=max(0,3.9-.15*int(offset/step))
  if z and offset>26*step:z=0
  deck=False;room=100
  for tag,a,b,v in rects:
   if a[1]-1e-6<=y<=b[1]+1e-6:
    if b[2]-a[2]<.00001 and abs(a[2]-z)<.04 and inside(x,y,v):deck=True
    if a[2]>z+.2:room=min(room,a[2]-z)
    if b[2]>z+.2 and a[2]<z+2.2:obs.append([x,y,z,tag,a,b])
  if not deck:gaps.append([x,y,z])
  if room<99:clear.append(room)
  levels.append((x,y,z,room if room<99 else '',int(deck)))
 for tag,a,b,v in rects:
  if b[1]-a[1]>=.02 or not -9.98<a[1]<51.63:continue
  offset=max(-a[1],a[1]-41.58,0)
  z=max(0,3.9-.15*int(offset/step))
  if b[2]>z+.201 and a[2]<z+2.2:obs.append([x,a[1],z,tag,a,b])
 n=sum(abs(i[2]-j[2])>.01 for i,j in zip(levels,levels[1:]))
 print('X',x,'samples',len(levels),'rises and falls',n,'gap',len(gaps),gaps[:2],'hits',len(obs),obs[:2],'clear',min(clear))
 assert not gaps and not obs and n==52
 return levels
with open('通行抽检.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['横坐标m','进程坐标Y米','预期踏面标高m','上方构件净高m（空白为未检出）','读回支承面通过'])
 for x in [-2.5,0,2.5]:
  for r in test(x):w.writerow([round(c,4) if c!='' else '' for c in r])
