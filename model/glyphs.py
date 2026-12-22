"""Optional offline preparation for extruded, separately editable characters."""
import numpy as np, json, mapbox_earcut as ear
from pathlib import Path
def contains(r,j):
 x,y=j
 return sum((b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a for (a,b),(c,d) in zip(r,r[1:]+r[:1]))%2
def area(r):return .5*sum(x*v-y*u for (x,y),(u,v) in zip(r,r[1:]+r[:1]))
out={}
for key,g in json.loads(Path('glyphs.json').read_text(encoding='utf-8-sig')).items():
 rings=[]
 for a,b,c in g:
  if c&7==0:r=[];rings.append(r)
  pt=(round((a-512)/1024,5),round((650-b)/1024,5))
  if not r or pt!=r[-1]:r.append(pt)
  if c&128 and r[0]==r[-1]:r.pop()
 rings.sort(key=lambda p:-abs(area(p)))
 groups=[];parent=[]
 for i,r in enumerate(rings):
  inside=[k for k in range(i) if contains(rings[k],r[0])]
  if len(inside)%2==0:
   parent.append(len(groups));groups.append([r if area(r)>0 else r[::-1]])
  else:
   parent.append(None);groups[parent[inside[-1]]].append(r if area(r)<0 else r[::-1])
 parts=[]
 for rings in groups:
  xy=np.array(sum(rings,[]),dtype='f8')
  ids=np.cumsum([len(r) for r in rings]).astype('u4')
  tri=ear.triangulate_float64(xy,ids).reshape(-1,3)
  target=sum(area(r) for r in rings)
  assert abs(sum(abs(area(xy[t].tolist())) for t in tri)-target)<1e-6,(key,target)
  parts.append([rings,tri.tolist()])
 out[key]=parts
 print(key,round(min(p[1] for g,t in parts for r in g for p in r),3),round(max(p[1] for g,t in parts for r in g for p in r),3))
Path('signs.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
