from math import *
import random as rnd,os,sys,pickle
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
rnd.seed(1902)
rand=rnd.uniform;choice=rnd.choice
nodes={};roots=[];tex={};scenes=[]
colors=dict(白墙='edece5',铝板='fafaf5',窗框='343e47',玻璃='395368',天光='668091',缝='60656a',天窗='89b9c5',廊板='505b67',檐口='b4b7b8',橙='bc6144',锈红='a64833',亮橙='d98156',蓝瓦='6dbae0',地砖='a9adb0',浅石='cdccc4',深石='8c908e',沥青='696e72',草坪='77945a',草地='8fa76c',池水='426e68',河水='35575c',砖='736d69',乌木='372425',漆木='50302b',瓦='373c43',瓦垄='50535a',脊='65686a',金='e6b760',黑='222427',墨='322e30',茶='603e30',橡木='b98553',枫木='d7aa70',木皮='855536',铜='ba8657',奶='eee0c5',暖灯='ffdf96',灯芯='ffefca',红='ad3037',银='c6c8c6',灰岩='96958c',苔='57673a',覆土='6e6346',读桌='955c35',大理石='494445',纸='f7efd8',树干='645142',灰砖='847f78',栏杆='373a40',叶='55763d',竹='71974e',碧='398459',室内玻璃='6494a452',清玻璃='b1dce338')
def part(k,root=False):
 global active
 active=k
 if root and k not in roots:roots.append(k)
 nodes.setdefault(k,([],[]))
def inst(key,x=0,y=0,z=0,a=0,sc=1,label=''):
 if isinstance(sc,(int,float)):sc=(sc,sc,sc)
 nodes[active][1].append((key,(x,y,z),radians(a),sc,label))
def face(m,*vs,uv=None):
 vs=list(dict.fromkeys(tuple(round(q,6) for q in p) for p in vs))
 if len(vs)>=3:nodes[active][0].append((m,vs,uv))
def split(m,a,b,c,d):
 face(m,a,b,c);face(m,a,c,d)
def loft(m,A,B,caps=True,tri=False):
 if caps:face(m,*A[::-1]);face(m,*B)
 for i in range(len(A)):
  (split if tri else face)(m,A[i-1],A[i],B[i],B[i-1])
def prism(m,p,z,h):
 if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))<0:p=p[::-1]
 loft(m,[(x,y,z) for x,y in p],[(x,y,z+h) for x,y in p])
def box(m,x,y,z,w,d,h):
 if min(w,d,h)<=0:raise ValueError((m,x,y,z,w,d,h))
 prism(m,[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)],z,h)
def slab(m,x,y,z,w,d):
 face(m,(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z))
def ring(x,y,z,r,n=12,s=1,a=0):
 return [(x+cos(t*tau/n+a)*r,y+sin(t*tau/n+a)*r*s,z) for t in range(n)]
def cyl(m,x,y,z,r,h,n=12,r2=None):
 loft(m,ring(x,y,z,r,n),ring(x,y,z+h,r2 if r2!=None else r,n))
def cross(a,b):
 x,y,z=a;u,v,w=b;return (y*w-z*v,z*u-x*w,x*v-y*u)
def norm(a):
 l=hypot(*a);return tuple(x/l for x in a)
def beam(m,a,b,r,n=6,t=None):
 d=norm([y-x for x,y in zip(a,b)])
 u=norm(cross(d,(0,0,1) if abs(d[2])<.999 else (1,0,0)));v=cross(d,u)
 def rr(p,s):
  return [tuple(p[j]+s*(u[j]*cos((i+.5)*tau/n)+v[j]*sin((i+.5)*tau/n)) for j in range(3)) for i in range(n)]
 loft(m,rr(a,r),rr(b,t if t else r))
def strip(m,A,B,w,h):
 x,y,z=A;a,b,c=B;dx,dy=norm([a-x,b-y]);u=-dy*w/2;v=dx*w/2
 p=[(x-u,y-v,z),(a-u,b-v,c),(a+u,b+v,c),(x+u,y+v,z)]
 loft(m,p,[(i,j,k+h) for i,j,k in p])
def plaque(key,source,crop,x,y,z,w,h,rot=0):
 # coordinates relative to the original image, from the top left
 tex[key]=source+'.jpg'; x1,y1,x2,y2=crop
 dx=cos(radians(rot))*w/2;dy=sin(radians(rot))*w/2
 face(key,(x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx,y+dy,z+h),(x-dx,y-dy,z+h),uv=[x1,1-y2,x2,1-y2,x2,1-y1,x1,1-y1])
def scene(name,eye,look,fov):scenes.append((name,eye,look,fov))
def rock(m,x,y,z,w,d,h,n=7):
 a=rand(0,1)
 def rr(p,r):
  return [(x+w*r*rand(.38,.59)*cos(i*tau/n+a+p*.13),y+d*r*rand(.38,.59)*sin(i*tau/n+a+p*.13),z+p*h) for i in range(n)]
 A=rr(0,.8);B=rr(rand(.33,.64),1.17);T=rr(1,.61)
 loft(m,A,B,False,True);loft(m,B,T,False,True);face(m,*T);face(m,*A[::-1])
def tree(x,y,h,z=0,k=None):
 inst(k or choice(trees),x,y,z,rand(0,360),h)
trees=['香樟','银杏','榉树','朴树','桂树']
for k,pal in zip(trees,['425f36 597a42 658748','ce8c28 e8b83f f0ce61','a16c37 b6843c d0a34e','576d32 718846 829751','345c45 477653 699356']):
 part(k)
 beam('树干',(0,0,0),(.01,0,.69),.019,8,.008)
 cyl('浅石',0,0,0,.020,.13,8)
 for i in range(11):
  t=i*2.4;r=rand(.125,.246)*(1-i/21);x,y=r*cos(t),r*sin(t);z=rand(.43,.56)+i*.042
  beam('树干',(0,0,z*.55),(x,y,z),.010,5,.003)
  for j in range(4):
   rock(choice(pal.split()),x+rand(-.07,.07),y+rand(-.07,.07),z+rand(-.09,.03),rand(.11,.21),rand(.11,.21),rand(.13,.26),6)
for i in range(5):
 part('石'+str(i));rock(['灰岩','aaa79e','787a76','b4afa4','8a877f'][i],0,0,0,1,1,1,8)
part('杜鹃')
for i in range(6):rock(choice(['375633','446b3e','597837','658543']),rand(-.27,.27),rand(-.23,.23),0,.58,.54,rand(.37,.62),5)
def shrub(x,y,z=0,w=1,h=1):inst('杜鹃',x,y,z,rand(0,360),(w,w,h))
part('庭院灯')
cyl('窗框',0,0,0,.068,2.6);cyl('灯芯',0,0,2.6,.21,.1);cyl('窗框',0,0,2.7,.255,.08,12,.16)
part('穿孔板 1×1')
box('橙',0,0,0,1,.04,1)
for u in (-.48,.48):box('亮橙',u,-.024,0,.02,.015,1)
for v in (.015,.985):box('锈红',0,-.024,v,.99,.018,.015)
for j in range(2):
 for i in range(2):
  plaque('陶红孔板','133',(.751,.574,.838,.709),-.229+i*.458,-.0215,.031+.47*j,.458,.47)
for u in [-.23,0,.23]:box('橙',u,-.025,.03,.011,.012,.94)
box('橙',0,-.025,.491,.935,.012,.015)
def panel(x,y,z,w,h,a=0):inst('穿孔板 1×1',x,y,z,a,(w,1,h))
