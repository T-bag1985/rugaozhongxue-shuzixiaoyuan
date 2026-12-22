from su import *
import pickle, csv, math, collections
from pathlib import Path
nodes,colors,tex,scenes,roots=pickle.load(open('geo.bin','rb'))
def items(o,f):
 n=S();call(f.replace('Get','GetNum'),o,B(n))
 if not n.value:return []
 a=(R*n.value)();call(f,o,n,a,B(n));return [R(v) for v in a[:n.value]]
def getname(o,f):
 s=new('StringCreate');call(f+'GetName',o,B(s));a=C.create_string_buffer(4096);n=S()
 call('StringGetUTF8',s,S(4096),a,B(n));call('StringRelease',B(s));return a.value.decode()
m=R();call('ModelCreateFromFile',B(m),b'rugo.skp')
v=items(m,'ModelGetScenes');assert len(v)==len(scenes)==79
for s,(k,p,q,f) in zip(v,scenes):
 assert getname(s,'Scene')==k
 c=new('SceneGetCamera',s)
 a,b,u=P(),P(),P()
 call('CameraGetOrientation',c,a,b,u)
 assert max(abs(x/K-y) for x,y in zip(a,p))<1e-5
 # compare directions regardless of SU's target distance
 d=norm1=math.dist(p,q);norm2=math.dist(a,b)
 assert max(abs((j-i)/norm1-(t-s)/norm2) for i,j,s,t in zip(p,q,a,b))<1e-6
res=[];dev=[]
for x in items(m,'ModelGetComponentDefinitions'):
 k=getname(x,'ComponentDefinition');e=new('ComponentDefinitionGetEntities',x)
 nf=S();call('EntitiesGetNumFaces',e,B(nf))
 ins=items(e,'EntitiesGetInstances');base_ins=nodes[k][1]
 assert len(ins)==len(base_ins),(k,len(ins),len(base_ins))
 def observed(o):
  key=getname(new('ComponentInstanceGetDefinition',o),'ComponentDefinition')
  mat=(D*16)();call('ComponentInstanceGetTransform',o,B(mat))
  return (key,*(round(v,5) for v in [mat[0],mat[1],mat[4],mat[5],mat[10],mat[12]/K,mat[13]/K,mat[14]/K]))
 def expected(l):
  key,p,r,(u,v,w),label=l;c=math.cos(r);s=math.sin(r)
  return (key,*(round(q,5) for q in (c*u,s*u,-s*v,c*v,w,*p)))
 A=sorted(map(observed,ins));Z=sorted(map(expected,base_ins))
 common=collections.Counter(A) & collections.Counter(Z)
 missing=list((collections.Counter(Z)-common).elements())
 for i in (collections.Counter(A)-common).elements():
  err,j=min((max(abs(a-b) for a,b in zip(i[1:],j[1:])),j) for j in missing if i[0]==j[0])
  dev.append((err,k,i[0],max(abs(a-b) for a,b in zip(i[6:],j[6:]))))
  missing.remove(j)
 assert not missing
 res.append([k,len(ins),len(nodes[k][0]),nf.value])
call('ModelRelease',B(m))
print('unrounded deltas',len(dev),sorted(dev,reverse=True)[:5],max((x[-1] for x in dev),default=0.))
assert max((x[-1] for x in dev),default=0.)<.00002 and max((x[0] for x in dev),default=0.)<.0015
print('Checked',len(v),'cameras',len(res),'definitions',sum(z[1] for z in res),'transforms')
print('differences',[(k,f,b) for k,h,f,b in res if f!=b][:40])
with open('总模组件回读.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['组件定义','直接子实例数','提交面数','SU合并后面数']);w.writerows(res)
