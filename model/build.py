from base import *
for f in ('school','garden','land','cafe','kit','site','south','north','life','sports','details','westgate','facades','fences','tribune','newviews','refit','views'):
 exec(open(f+'.py',encoding='utf-8-sig').read(),globals())
data=nodes,colors,tex,scenes,roots
print(len(nodes),sum(len(g) for g,c in nodes.values()),len(roots),flush=True)
pickle.dump(data,open('geo.bin','wb'))
if 'geo' not in sys.argv:
 import su
 su.write(data,'rugo.skp')
 if 'all' in sys.argv:
  for n,ids,vs in [
   ('class',[1,2,3,4],[2,3,4,5,6,26,27,28,32]),
   ('park',[5,6,7,25,29],[10,7,8,9,30,31,53,54,55,69,70,71,72,79]),
   ('bar',[8,9],[11,12,13,14]),
   ('south',[11,14,21,22,24,29,30],[47,48,49,50,19,20,21,22,29,33,36,64,68,73]),
   ('north',[8,9,10,12,13,16,18,19,20,23,26,27,31],[51,52,56,57,58,65,66,23,24,25,34,35,38,39,74,75]),
   ('field',[15,28,16],[59,60,61,62,63,74,76,77,78])]:
   su.write((nodes,colors,tex,[scenes[i-1] for i in vs if i<=len(scenes)],[r for r in roots if int(r[:2]) in ids]),n+'.skp')
