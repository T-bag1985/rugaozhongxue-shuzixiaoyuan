import numpy as np
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
np.set_printoptions(precision=2,suppress=True)
# Control names clockwise by plan, starting at south west. Pixel coordinates on 1600x900.
tracks={
 'school':(20,{69:[613,421,621,347,812,346,812,421],67:[846,701,730,692,757,475,861,484],77:[999,837,878,846,865,617,975,614],78:[1134,586,922,567,941,219,1117,227],70:[612,154,611,54,837,44,841,146]}),
 'library':(13,{69:[773,325,774,284,846,284,846,325],67:[704,524,640,518,652,439,716,444],77:[819,676,752,675,751,592,814,591],78:[853,299,748,294,761,175,863,180]}),
 'hall':(17,{69:[793,249,793,188,853,188,853,249],67:[594,488,494,482,506,415,606,423],77:[703,653,595,653,601,584,700,582],78:[675,247,502,237,525,139,688,149]}),
 'bldg':(18,{69:[676,245,674,218,780,218,781,245],67:[565,631,518,627,542,497,590,500],77:[698,804,646,806,652,667,700,666],78:[639,470,551,465,587,263,665,267]}),
 'red':(13,{69:[920,159,920,121,966,121,969,159],67:[471,338,397,333,413,284,482,289],77:[550,512,480,513,488,462,553,461]}),
 'dorm':(21,{69:[777,145,777,93,898,93,898,145],67:[421,490,315,483,353,347,451,354],77:[522,679,414,682,431,535,534,532],78:[397,267,210,257,271,44,430,55]}),
 'south':(21,{69:[746,646,751,612,1043,615,1044,648],67:[1133,562,1096,558,1093,310,1130,311],77:[1257,659,1225,662,1169,408,1202,406],70:[789,419,793,379,1103,371,1105,410],71:[797,377,801,333,1156,328,1158,372]}),
 'short':(20,{69:[739,819,743,781,924,770,925,820],67:[1312,577,1274,574,1254,420,1298,424],77:[1439,656,1403,658,1349,501,1396,501],70:[791,602,790,562,982,546,984,597],71:[796,586,793,539,1014,526,1016,586]}),
 'entrance':(13,{69:[780,750,782,685,835,685,835,750],67:[1229,546,1162,541,1161,493,1225,496],77:[1353,635,1284,635,1272,589,1340,586],70:[829,529,829,458,886,457,886,529],71:[839,503,840,420,903,420,903,503]}),
 'grass':(0,{69:[917,477,910,300,1057,299,1077,476],67:[902,410,663,389,685,253,909,271],77:[992,535,749,538,747,399,975,394],70:[960,197,0,0,0,0,1142,189],71:[998,132,0,0,0,0,1201,126]}),
 'courts':(0,{69:[905,238,904,199,994,199,998,238],67:[573,380,502,377,520,282,584,287],77:[653,544,588,545,594,450,656,448]}),
 'bridge':(0,{69:[678,601,681,562,734,562,732,602],67:[1043,651,997,647,998,593,1045,599],77:[1175,759,1128,764,1121,710,1166,707],70:[705,357,706,315,765,314,765,354],71:[705,310,706,257,771,257,771,303],78:[1440,484,1356,476,1338,402,1416,408]}),
 'center':(0,{69:[697,729,876,384,724,302],67:[1188,638,777,432,638,587],77:[1326,731,872,570,759,746],70:[741,501,911,79,0,0],71:[739,466,946,4,0,0],78:[0,0,958,172,750,409]}),
 'green':(0,{69:[736,536,736,466,821,466,821,536],67:[966,585,878,575,884,484,971,485],77:[1100,706,1002,708,993,609,1084,604],70:[765,280,764,196,855,193,855,277],71:[772,220,772,124,879,122,879,218],78:[1302,401,1157,391,1148,233,1282,238]}),
}
# x east y north. Angles measured from nadir, clockwise heading, image roll.
del tracks['green']
orig={69:[43,0,465,33,0,0],67:[63,22,438,30,94,0],77:[100,31,442,30,89,0],78:[-15,78,270,28,93,0],70:[25,-115,372,15,-1,0],71:[24,-112,342,9,0,0]}
cams=list(orig);cidx={c:j for j,c in enumerate(cams)}
keys=list(tracks)
def idx(key):return sum(2*(len(next(iter(tracks[k][1].values())))//2) for k in keys[:keys.index(key)])
cid=[];zs=[];uv=[];ids=[];names=[]
for k,(z,obs) in tracks.items():
 for c,pts in obs.items():
  for j,pt in enumerate(np.array(pts).reshape(-1,2)):
   if pt[0]:
    cid.append(cidx[c]);zs.append(z);uv.append(pt);ids.append(idx(k)//2+j);names.append((k,c,j))
cid,zs,uv,ids=map(np.array,(cid,zs,uv,ids))
def inv(p,xy,z):
 pars=p[:-1].reshape(-1,6)
 a,b,h,t,r,g=pars.T
 t,r,g=np.deg2rad((t,r,g))
 x,y=(np.array(xy)-[800,450]).T/np.array([[p[-1]],[-p[-1]]])
 x,y=x*np.cos(g)-y*np.sin(g),x*np.sin(g)+y*np.cos(g)
 d=(h-z)/(np.cos(t)-y*np.sin(t))
 X=x*d; Y=(y*np.cos(t)+np.sin(t))*d-h*np.tan(t)
 return np.array([a+X*np.cos(r)+Y*np.sin(r),b-X*np.sin(r)+Y*np.cos(r)]).T
def get(p,k):
 pts=inv(np.r_[p[:-1].reshape(-1,6)[cid].flatten(),p[-1]],uv,zs)
 return pts
def means(P):
 return np.array([np.bincount(ids,weights=col)/np.bincount(ids) for col in P.T]).T
def rows(m,k):i=idx(k)//2;return m[i:i+len(next(iter(tracks[k][1].values())))//2]
def loss(p):
 P=get(p,'');m=means(P);a=rows(m,'school');b=rows(m,'courts');l=rows(m,'center')
 res=[(P-m[ids]).flatten(),(a[0]+a[3])*3,[(b[2,0]+b[3,0]-b[0,0]-b[1,0]-98)*2,(b[1,1]+b[2,1]-b[0,1]-b[3,1]-56)*2],[(p[-1]-1130)/12],p[5:-1:6]/.09]
 for k in keys:
  if k=='center':continue
  a,b,c,d=rows(m,k)
  wt=2 if k in ['school','grass','courts','south'] else .84 if k not in ['green','bridge','short'] else .22
  res.append(np.array([a[0]-b[0],b[1]-c[1],c[0]-d[0],a[1]-d[1]])*wt)
 return np.concatenate(res)
def solve():
 p=np.r_[np.array(list(orig.values())).flatten(),1110.]
 for i in range(15):
  r=loss(p)
  J=np.array([(loss(p+q)-r)/.0001 for q in np.eye(len(p))*.0001]).T
  weights=1/(1+(r/4)**2) if i>4 else np.ones(len(r))
  p-=np.linalg.lstsq(J*weights[:,None],r*weights,rcond=None)[0]
 return p
p=solve()
def pt(c,xy,z=0):
 i=cidx[c]*6
 return inv(np.r_[p[i:i+6],p[-1]],np.array(xy).reshape(-1,2),z)
if __name__=='__main__':
 print('Cameras',p[:-1].reshape(-1,6),p[-1])
 P=get(p,'');m=means(P)
 for key in keys:
  a=rows(m,key);print(key,a.flatten(),np.ptp(a,axis=0))
 err=np.linalg.norm(P-m[ids],axis=1);print(np.median(err),np.percentile(err,90))
 print([(names[i],round(err[i],1)) for i in err.argsort()[-14:]])
