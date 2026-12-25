import math
import numpy as np
from math import sin,cos,pi,sqrt
A=np.array;lin=np.linspace;interp=np.interp
from collections import defaultdict
import types
R=dict(left=(5,5,657,196),right=(5,823,657,196),bonnet=(5,210,226,211),roof=(240,210,205,211),boot=(454,210,208,211),
 nose=(5,430,324,91),tail=(338,430,324,91),wind=(5,530,324,101),rear=(338,530,324,101),sideL=(5,640,324,74),sideR=(338,640,324,74),
 frontbar=(5,723,324,29),rearbar=(338,723,324,29),chrome=(5,761,325,18),black=(339,761,167,18),blue=(515,761,66,18),mirror=(590,761,72,18),
 sill=(5,788,324,26),cowl=(338,788,205,26),handle=(552,788,110,26),
 hub=(672,5,176,176),alloy=(857,5,162,162),grille=(672,190,215,112),star=(896,176,74,74),silver=(979,176,40,74),plate=(896,259,123,43),
 lamps=(672,311,169,81),square=(850,311,169,81),lampL=(672,401,169,60),lampR=(850,401,169,60),
 tread=(672,470,68,216),underside=(749,470,124,108),well=(882,470,137,108),
 stripe=(749,587,270,28),badge=(749,624,270,132),guard=(672,695,68,61),extraL=(672,765,347,122),extraR=(672,896,347,123))
def uv(n,u,v):
 if n=="right":v=1-v
 x,y,w,h=R[n];return ((x+u*w)/1024,(y+v*h)/1024)
def unit(x):return x/np.maximum(1e-15,np.linalg.norm(x,axis=-1,keepdims=True))
def patch(n,us,vs,xyz,aim,coord=lambda u,v:(u,v),smooth=True):
 q=A([[xyz(u,v) for u in us]for v in vs],float);z=A([[uv(n,*coord(u,v))for u in us]for v in vs],float)
 h,w=q.shape[:2];ii=np.arange(h*w).reshape(h,w);f=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],axis=2).reshape(-1,4)[:,[[0,1,2],[0,2,3]]].reshape(-1,3)
 q=q.reshape(-1,3);z=z.reshape(-1,2);p=q[f];N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);ok=np.linalg.norm(N,axis=1)>1e-9
 f=f[ok];N=unit(N[ok])
 if not len(f):return
 a=aim(q[f].mean(1)) if callable(aim) else A(aim);flip=(a*N).sum(1)<0;f[flip]=f[flip,::-1];N[flip]*=-1
 g=np.zeros_like(q)
 for j in range(3):np.add.at(g,f[:,j],N)
 for i,j in [(ii[:,0],ii[:,-1]),(ii[0],ii[-1])]:
  if np.max(abs(q[i]-q[j]))<1e-6:g[i]=g[j]=g[i]+g[j]
 g=unit(g)[f];g=np.where(((g*N[:,None]).sum(2,keepdims=True)>.55)&smooth,g,N[:,None])
 blocks[obj].append((q[f],z[f],g,n))
S=[0.,1.]
def pipe(n,path,r,axis=(0,1,0),k=4,w=None):
 p=A(path);d=np.diff(p,axis=0);t=unit(np.vstack([d[0],unit(d[:-1])+unit(d[1:]),d[-1]]))
 b=unit(np.cross(t,axis));c=unit(np.cross(b,t));l=np.r_[0,np.linalg.norm(d,axis=1).cumsum()];l/=l[-1]
 def surf(i,a):return p[i]+c[i]*r*cos(a)+b[i]*(w or r)*sin(a)
 patch(n,range(len(p)),lin(0,2*pi,k+1),surf,lambda x:x-p[((x[:,None]-p)**2).sum(2).argmin(1)],lambda i,a:(l[i],a/(2*pi)))
def flat(n,q,aim,uvfn=lambda u,v:(u,v)):
 patch(n,S,S,lambda u,v:q[int(2*v+u)],aim,uvfn)
R.update(badge=(749,624,270,132),extraL=(672,765,347,122),extraR=(672,896,347,123))
def init(model,faraway):
 global blocks,far,p,obj
 p=model;far=faraway;blocks=defaultdict(list);obj='body'
def group(o):
 global obj
 obj=o
def seq(n,m,a=0,b=1):return lin(a,b,m if far else n)
def box(n,pos,ext,face=None,tx=None):
 center=A(pos,float);h=A(ext)*.5
 for i in range(3):
  for sign in (-1,1):
   a,b=[j for j in range(3) if i!=j]
   if i==1:a,b=b,a
   e=np.eye(3)[i]*sign
   def f(u,v):
    q=e.copy();q[a]=(2*u-1)*(-sign if i==2 else sign);q[b]=1-2*v
    return center+q*h
   patch((face or {}).get((i,sign),n),S,S,f,e,tx or (lambda u,v:(u,v)))
def tube(n,a,b,r,k=8,caps=None):
 a=A(a);b=A(b);t=unit(b-a);u=unit(np.cross(t,np.eye(3)[abs(t).argmin()]));v=np.cross(t,u)
 ring=lambda w:r*(u*cos(w)+v*sin(w))
 angles=lin(0,pi*2,k+1)
 patch(n,angles,S,lambda w,s:a+s*(b-a)+ring(w),lambda x:x-a-((x-a)*t).sum(1,keepdims=True)*t,lambda w,s:(s,w/(2*pi)))
 if caps:
  for pt,z in [(a,-t),(b,t)]:patch(caps,angles,S,lambda w,s:pt+ring(w)*s,z,lambda w,s:(.5+.48*s*cos(w),.5+.48*s*sin(w)))
def dome(n,x,y,s,w,h,dr=1,flip=1,style='plain',slope=0,bow=.018):
 def loc(u,v):
  z=(u if flip>0 else 1-u) if style in ('round','plain','grill') else u;yy=v
  if style=='round':
   z=(2*z-1)*sqrt(max(0,1-.5*(2*v-1)**2))*.5+.5;yy=(2*v-1)*sqrt(max(0,1-.5*(2*u-1)**2))*.5+.5
  if style=='ford':z*=1-.238*(1-v)**2;yy=v+(.32-.28*v)*u**3
  if style=='tail':z=1-(1-z)*(.24+.76*v**.58);yy=v+.27*(1-v)*(1-u)
  if style=='led':z=z*(1-.14*v);yy=.18*(1-u)+.82*v
  if style=='grill':z=.5+(z-.5)*(1-.17*v**1.45)
  if style=='plain':z=.5+(z-.5)*(1-.09*(2*v-1)**6)
  xi=x+(z-.5)*w*(flip if style not in ('round','plain','grill')else 1)
  return xi,y+(.5-yy)*h,s+dr*(slope*(abs(xi)-abs(x))-bow*sin(u*pi)*sin(v*pi))
 us=seq(9,4);vs=seq(6,3)
 patch(n,us,vs,loc,(0,0,-dr),lambda u,v:((u if flip>0 else 1-u),v)if style in ('round','plain','grill')else(u,v))
 rim=[loc(u,0)for u in us]+[loc(1,v)for v in vs[1:]]+[loc(u,1) for u in us[::-1][1:]]+[loc(0,v) for v in vs[::-1][1:]]
 patch('chrome'if n=='grille'else'black',range(len(rim)),S,lambda i,t:A(rim[i])+[0,0,dr*t*(.052+abs(slope)*w*.62)],lambda q:(q-[x,y,s])*[1,1,0],lambda i,t:(i/(len(rim)-1),t))
def wheel(d,a,r,track,width,face='hub',wheelidx=None,axle=0):
 group(wheelidx or ('tire3Shape' if axle else 'tire1Shape' if d==1 else 'tire2Shape'))
 def tire(t,rat,x):return d*(track+x*width),r+r*rat*sin(t),a+r*rat*cos(t)
 angles=seq(25,13,0,2*pi)
 profile=[(0,.49),(.26,.47),(.46,.37),(.61,.48),(.656,.45),(.76,.48),(.92,.46),(1,.35)] if not far else [(0,.48),(.83,.46),(1,.35)]
 patch(face,angles,range(len(profile)),lambda t,i:tire(t,*profile[i]),(d,0,0),lambda t,i:(.5+d*.498*profile[i][0]*cos(t),.5-.498*profile[i][0]*sin(t)))
 patch('tread',angles,S,lambda t,u:tire(t,1,.35-.70*u),lambda x:(x-[0,r,a])*[0,1,1],lambda t,u:(u,t/(2*pi)))
 patch('well',angles,S,lambda t,u:tire(t,u,-.35),(-d,0,0),lambda t,u:(.5+.47*u*cos(t),.5-.47*u*sin(t)))
 group('body')
def export(path,mat,L):
 items=[]
 for name in blocks:
  x,u,n=[np.concatenate(c)[:,::-1].copy()for c in list(zip(*blocks[name]))[:3]]
  x[:,:,2]=L/2-x[:,:,2];n[:,:,2]*=-1
  items.append((name,x,u,n,0))
 return {label:[(x,u,n)] for label,x,u,n,_ in items}
