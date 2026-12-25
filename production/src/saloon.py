"""Retopology from metric Automotive-Lab sections. Y up, S measured from the front bumper."""
from shape import *
from functools import lru_cache
def sat(x):return max(0.,min(1.,x))
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def sym(a):return [-v for v in a[:0:-1]]+a
def assemble(p,far):
 init(p,far)
 f,L,T,B,C,U,V,r=p.f,p.L,p.W/2,p.B,p.C,p.U,p.V,p.rad
 fn,rr=.119,L-.123
 classic=f==123
 ax=[p.A,p.Z];base=.224 if classic else .197 if p.wide else .213
 data=p.form
 # Clamp the effects of camera pitch and mirrors. De-stretch longer cars at
 # the door section, keeping the same front and rear pressings.
 @lru_cache(None)
 def sample(key,t,row=None):
  q=data[key] if row is None else data[key][row]
  x=sat(t)*(len(q)-1);i=min(int(x),len(q)-2)
  return .001*mix(q[i],q[i+1],x-i)
 def pos(s):return (s-min(max(s-2.49,0.),p.extra))/(L-p.extra)
 def bound(x,a):return max(-a,min(a,x))
 @lru_cache(None)
 def belt(s):
  if s<B:
   a=(s-fn)/(B-fn)
   start=.847 if classic else .806
   h=mix(start,p.base,sat(a)**.64)
   z=sample('spine',.046+.209*a)
   guide=mix(sample('spine',.046),sample('spine',.255),a)
   return h+(.64*bound(z-guide,.028)-.016*(1-a)**7)*max(0,1-a**5)
  if s>C:
   t=sat((s-C)/(rr-C))
   if p.amb or p.estate:return p.tail-.009*t
   h=mix(p.tail,.906 if classic else .954,t**1.5)
   z=sample('spine',.824+.127*t)
   return h+.48*bound(z-mix(sample('spine',.824),sample('spine',.951),t),.028)-.01*t**6
  return mix(p.base,p.tail,(s-B)/(C-B))
 @lru_cache(None)
 def widths(s):
  t=pos(s)
  return [bound(sample('widths',t,i)-sample('widths',.5,i),.034) for i in range(3)]
 def tip(s):
  return max(0,1-(s-fn)/.48)**2,max(0,1-(rr-s)/.48)**2
 def station(s,t):
  a,b=tip(s)
  return s+(.065*a-.069*b)*abs(t)**4
 @lru_cache(None)
 def width(s,y):
  t=pos(s);a,b=tip(s)
  lo,mid,hi=widths(s)
  x=mix(lo,mid,sat((y-.40)/.28)) if y<.68 else mix(mid,hi,sat((y-.68)/.17))
  u=sat((belt(s)-y)/(belt(s)-base))
  flare=sum((.035 if p.wide else .012)*smooth(1-abs(s-g)/.533) for g in ax)
  return T-.015-.038*a-.041*b-.018*(2*t-1)**2+.32*x+flare-.074*u**3-.044*(1-u)**6+.008*smooth((y-.698)*48)
 def height(s,t):
  v=abs(t)
  leading=smooth((B-s)/(B-fn))
  brow=leading**2*smooth((v-.68)/.14)*(1-smooth((v-.87)/.13))
  center=(.058 if classic else .054)*smooth((B-s)/1.18)
  cut=(.014 if classic else .008)*smooth((B-s)/.49)
  return belt(s)+.017*(1-v*v)+center*(1-smooth((v-.40)/.445))-cut*smooth((v-.665)/.095)*(1-smooth((v-.76)/.105))+(.019 if classic else .009)*brow-.038*v**9
 def deck(s,t):
  return t*width(s,height(s,1)),height(s,t),station(s,t)
 span=r+.053
 def opening(s):
  for j,g in enumerate(ax):
   t=abs(s-g)/span
   if t<1:
    roundness=2.25 if j==0 else 2.52
    peak=2*r+(.061 if j==0 else .036)
    return base+(peak-base)*(1-t**roundness)**.52
  # Rising front valance and taper below the rear bumper.
  return base+(.059*smooth((fn+.49-s)/.49)+.066*smooth((s-rr+.83)/.83) if classic else .038*smooth((s-rr+.7)/.7))
 arcs=[[g+span*sin(t) for t in seq(20,10,-pi/2,pi/2)] for g in ax]
 intervals=[(fn,ax[0]-span),(ax[0]+span,ax[1]-span),(ax[1]+span,rr)]
 ss=sorted(set([B+.014]+doors(p)+[ax[1]-.103]+sum(arcs,[])+list(lin(fn,ax[0]-span,5 if not far else 3))+list(lin(ax[0]+span,ax[1]-span,13 if not far else 5))+list(lin(ax[1]+span,rr,9 if not far else 5))+[B,C]))
 ss=[v for i,v in enumerate(ss) if i==0 or v-ss[i-1]>.00005]
 def flank(d,s,h,off=0):return d*(width(s,h)+off),h,station(s,1)
 def wall(d,s,v):return flank(d,s,mix(opening(s),height(s,1),v))
 def side_uv(d,s,v):
  # Isolate the continuous painted area. Service cars retain the centre lettering.
  if p.amb or p.beacons:
   u=interp(s,[0,B+.014,doors(p)[0],ax[1]-.103,L],[0,.302,.523,.743,1])
  else:u=.018+.255*s/L
  q=.90-.62*(wall(d,s,v)[1]-base)/.876
  return (u if d>0 else 1-u,q)
 for d in (-1,1):
  nm='left' if d>0 else 'right'
  patch(nm,ss,[0,.48,.87,1] if far else [0,.08,.26,.52,.715,.739,.79,.926,1],lambda s,v:wall(d,s,v),(d,0,0),
        lambda s,v:side_uv(d,s,v))
  for g,arc in zip(ax,arcs):
   patch('well',arc,S,lambda s,u:(d*mix(width(s,opening(s)),.53,u),opening(s),station(s,1)),lambda q:([0,r,g]-q)*[0,1,1],lambda s,u:((s-g)*.49/span+.5,u))
   patch('well',arc,S,lambda s,u:(d*.53,mix(base,opening(s),u),station(s,1)),(d,0,0),lambda s,u:((s-g)*.49/span+.5,u))
   if not far:
    pipe('roof',[flank(d,s,opening(s),.001)for s in arc],.012,(1,0,0),5,.008)
  if not far:
   # Vinyl strip and sill. The 1989-on side panels follow the arch openings.
   trim=.557 if p.beacons else .738 if classic else .604
   if not classic and p.late and not p.amb:
    for a,b in intervals:
     u=list(lin(a,b,21))
     def lower(s,t):
      return flank(d,s,mix(base+.031,.603,t),.006+.014*sin(pi*t))
     patch(nm,u,[0,.075,.39,.89,1],lower,(d,0,0),lambda s,t:(.018+.247*s/L,.902-.185*t))
     pipe('sill',[lower(s,.023) for s in u],.025,k=5,w=.012)
     pipe('black',[lower(s,1) for s in u],.013,k=5,w=.013)
     pipe('chrome',[lower(s,.985) for s in u],.005,k=4,w=.017)
   else:
    for a,b in intervals if not classic or p.beacons else [(fn+.065,rr-.047)]:
     path=[flank(d,s,trim,.003) for s in lin(a,b,34)]
     pipe('black',path,.023 if classic else .033,k=6,w=.013)
     if classic:pipe('chrome',[(x+d*.011,y+.013,s)for x,y,s in path],.006,k=4)
   pipe('sill',[flank(d,s,base+.027,.008) for s in lin(ax[0]+span,ax[1]-span,12)],.026,k=6,w=.016)
   for edge in [B+.014]+doors(p)+([] if p.coupe else [ax[1]-.141]):
    a=base+.023
    if opening(edge)>a:a=opening(edge)+.006
    pipe('black',[flank(d,edge+.014*sin(pi*u),mix(a,height(edge,1)-.003,u),.015 if p.late and not classic and a+.7*u<.603 else .002) for u in lin(0,1,11)],.004,(1,0,0),4)
   for edge in doors(p)+([] if p.coupe else [ax[1]-.141]):
    s=edge-.162;y=belt(s)-.126
    pipe('black',[flank(d,s+i,y,.006) for i in [-.091,.091]],.018,k=6,w=.009)
    pipe('handle',[flank(d,s+i,y+.005,z) for i,z in [(-.086,.01),(-.068,.036),(.058,.036),(.081,.012)]],.015,k=7,w=.014)
    tube('chrome',flank(d,s+.094,y,.005),flank(d,s+.094,y,.03),.018,9,'silver')
 box('underside',(0,base+.035,L/2),(1.08,.07,L-.30))
 for a,b in intervals:
  patch('underside',lin(a,b,6),[-1,0,1],lambda s,t:(t*width(s,opening(s)),opening(s),station(s,t)),(0,-1,0),lambda s,t:(s/L,.5+.49*t))
 across=sym([0,.68,.87,.96,1] if far else [0,.28,.46,.58,.68,.73,.765,.807,.85,.901,.944,.977,.994,1])
 for name,a,b in [('bonnet',fn,B),('roof',B,C),('boot',C,rr)]:
  pts=sorted(set([a,b]+[s for s in ss if a+.0001<s<b-.0001]))
  if name=='roof':
   # Preserve the shoulder reveals beneath the side glazing.
   for d in (-1,1):
    patch(name,pts,[d*t for t in across if t>=.68],deck,(0,1,0),lambda s,t:(s/L,.5+.49*t))
  elif name!='roof':
   patch(name,pts,across,deck,(0,1,0),lambda s,t:((s-a)/(b-a),.5+.49*t))
   if not far:
    for d in (-1,1):
     pipe('black',[deck(s,d*((.745+.031*(s-fn)/(B-fn)) if name=='bonnet' else .812)) for s in pts],.0036,k=4)
 for s,d in [(fn,1),(rr,-1)]:
  def wallend(t,u):
   h=mix(opening(s),height(s,t),u)
   return t*width(s,h),h,station(s,t)
  patch('nose' if d==1 else 'tail',across,[0,.4,.78,1],wallend,(0,0,-d),lambda t,u:(.5+d*.492*t,1-u))
 cabin(p,far,deck,belt,flank,sample)
 fittings(p,far,fn,rr,flank,deck)
 for j,g in enumerate(ax):
  for d in (1,-1):wheel(d,g,r,p.track[j],p.tyre,('alloy' if '280' in p.k or 'turbo' in p.k else 'hub') if classic else ('hub' if p.facelift or p.wide else 'alloy'),axle=j)
 return export(None,None,L)
def doors(p):
 if p.coupe:return [p.B+1.338]
 if p.extra>.3:return [p.B+.988,p.B+1.626] if not p.amb else [p.B+.988]
 return [p.B+1.037]

def cabin(p,far,deck,belt,flank,sample):
 B,C,U,V,H,T=p.B,p.C,p.U,p.V,p.H,p.W/2
 wagon=p.estate or p.amb
 amb=p.amb
 # True roof width is constrained by the drip rail in the end views.
 # Lab silhouettes include perspective taper, which otherwise narrows the roof.
 g0=T-(.091 if amb else .103 if p.f==123 else .118)
 g1=T-(.184 if amb else .244 if p.f==123 else .256)
 glassTop=1.424 if amb else H-(.112 if p.estate else .054 if p.opened else .071)
 def wid(v):
  raw=sample('greenhouse',mix(p.base,glassTop,v)/H)
  x=mix(g0,g1,v)+.014*sin(pi*v)
  return x+.46*max(-.065,min(.043,raw-x+.020))*sin(pi*v)
 def upper(t):
  if amb or p.opened:return glassTop-.012*(2*t-1)**4
  a,b=U/(p.L-p.extra),(V-p.extra)/(p.L-p.extra)
  m=sample('spine',mix(a,b,t))-p.form['mm'][2]*.001
  return glassTop+.43*max(-.065,min(m,0.))-.008*(2*t-1)**4
 def coord(t,v):
  a=mix(B,U,v)-.016*sin(v*pi)
  z=mix(C,V,v)+.027*sin(v*pi)
  return mix(a,z,t)
 def frame(d,t,v):
  s=coord(t,v)
  h=mix(belt(s)+.005,upper(t),v)
  return np.array([d*wid(v),h,s])
 def screen(d,u,v):
  x,h,s=frame(1,0 if d>0 else 1,v)
  q=(1-u*u)
  return np.array([x*u,h+(.022+.027*v)*q**.83,s-d*(.124 if d>0 else .041 if wagon else .145)*(1-.30*v)*q**.83])
 angles=seq(16,8,-1,1)
 levels=seq(8,4)
 group('glass')
 for d in (1,-1):
  if d<0 and p.opened:continue
  patch('wind' if d>0 else 'rear',angles,levels,lambda u,v:screen(d,u,v),(0,.5,-d),lambda u,v:(.5+.493*d*u,1-v))
  for v in S:
   pipe('chrome',[screen(d,u,v) for u in angles],.014 if v==0 else .018,k=4 if far else 6)
  for side in [-1,1]:
   pipe('chrome',[screen(d,side,t) for t in levels],.024,(1,0,0),4 if far else 7,.019)
  def apron(u,v):
   a=deck(B if d>0 else C,u*g0/(T-.04))
   b=screen(d,u,0)
   return [b[0],mix(a[1]-.006,b[1],v),mix(a[2]-(.065 if wagon and d<0 else .155)*d,b[2],v)]
  patch('cowl' if d>0 else 'boot',angles,S,apron,(0,1,0),lambda u,v:(.5+.49*u,v))
  if p.opened:
   patch('wind',angles,levels,lambda u,v:screen(d,u,v),(0,-.5,d),lambda u,v:(.5+.493*d*u,1-v))
  if p.estate and d<0 and not far:
   pipe('black',[screen(-1,u,.12+.093*u)+[0,.002,.014] for u in lin(-.43,.61,11)],.010,k=5)
   pipe('black',[screen(-1,u,.027+.137*u)+[0,.006,.019] for u in lin(.0,.47,7)],.009,k=4)
  if amb and d<0 and not far:
   pipe('chrome',[screen(d,0,v) for v in levels],.015,(1,0,0),5)
   pipe('black',[(0,y,p.L-.128) for y in [.434,.957]],.007,(1,0,0),4)
  if not far and d>0:
   for j in (-.43,.43):
    pipe('black',[screen(d,j+t,.079+.048*t)+[0,.008,-.008] for t in lin(-.37,.37,8)],.007,k=4)
 if p.opened:
  interior(p,far,g0)
  return
 group('body')
 # Each roof row has the same boundary vertices as the upper glass.
 def lid(t,u):
  a,b=screen(1,u,1),screen(-1,u,1)
  if amb:
   rise=(H-glassTop-.061)*min(1.,(max(0,t)/.129)**.55)*min(1.,((1.-t)/.079)**.58)
   top=mix(a[1],b[1],t)+rise*(1-.16*u**8)+.023*(1-u**4)*sin(t*pi)
   return (g1-.087*rise)*u,top,mix(a[2],b[2],t)
  h=upper(t)
  arch=1-u*u
  w=sin(t*pi)
  drop=sample('crown',g1*abs(u)/T)-sample('crown',0.)
  correction=max(-.031,min(.012,drop+.025*u*u))
  middle=mix(mix(a[1],b[1],t),H,w**.67)
  top=h+(.049*arch**.83)*(1-w**.67)+(middle-h)*w**.67*(1-.36*u*u-.64*u**8)+.32*correction*arch*w
  return g1*u,top,mix(a[2],b[2],t)
 rows=([0,.012,.038,.075,.105,.129,.20,.38,.64,.822,.921,.95,.981,1.] if amb else list(seq(18,8)))
 panel=sym([0,.53,.87,1] if far else [0,.24,.48,.69,.83,.91,.964,.987,1])
 patch('roof',rows,panel,lid,(0,1,0),lambda t,u:(t,.5+.49*u))
 for d in [-1,1]:
  if amb:
   patch('roof',rows,S,lambda t,v:(mix(d*g1,lid(t,d)[0],v),mix(upper(t),lid(t,d)[1],v),coord(t,1)),(d,0,0),lambda t,v:(t,v))
  if not far:
   pipe('chrome',[lid(t,d) for t in rows],.009,(1,0,0),5,.01)
  if p.estate:
   for t in [.19,.54,.945]:
    a=lid(t,d*.82);tube('black',a,np.array(a)+[0,.062,0],.021,7)
   pipe('chrome',[(x,y+.061,s) for x,y,s in (lid(t,d*.82) for t in lin(.19,.945,14))],.017,k=6)
  # Widen the C pillars at the belt, retain quarterlights and a pillarless coupe.
  def pillar(v):
   if wagon:return mix(.037,.047,v)
   if p.coupe:return mix(.142,.107,v)
   return mix(.123 if p.f==123 else .104,.109,v)
  def end(v):return 1-pillar(v)
  def start(v):return .013+.013*v
  def side(u,v):return frame(d,mix(start(v),end(v),u),v)
  for a,b in [(lambda v:0,start),(end,lambda v:1)]:
   patch('roof',seq(4,2),levels,lambda u,v:frame(d,mix(a(v),b(v),u),v),(d,0,0),lambda u,v:(u,v))
  group('glass')
  if amb:
   cuts=[(0,.35),(.35,1)]
  else:cuts=[(0,1)]
  for start0,end0 in cuts:
   glass=('extraL' if d>0 else 'extraR') if amb and start0 else ('sideL' if d>0 else 'sideR')
   patch(glass,seq(14,5),levels,lambda u,v:side(mix(start0,end0,u),v),(d,0,0),lambda u,v:(u if d>0 else 1-u,1-v))
  group('body')
  for v in S:
   path=[frame(d,t,v) for t in seq(17,7)]
   pipe('chrome',path,.012 if v else .017,(0,1,0),5,.015)
   def lip(t,u):
    a=frame(d,t,0)
    return [a[0]+d*.016*u,a[1]-.05*u,a[2]]
   if not v:patch('roof',seq(16,5),S,lip,(d,.1,0),lambda t,u:(t,u))
  # Maintain vertical pillars as the roof tapers.
  for which in (start,end):
   pipe('chrome',[frame(d,which(v),v) for v in levels],.012,(1,0,0),5)
  def locate(s,v):
   a=coord(0,v);b=coord(1,v)
   return frame(d,(s-a)/(b-a),v)
  pillars=[]
  if not p.coupe:
   pillars=[(s,.038) for s in doors(p)]
  elif not far:pillars=[(doors(p)[0],.008)]
  if wagon:pillars.append((p.Z-.124,.054))
  if not wagon and not p.coupe:pillars.append((V-.171,.014))
  for s,size in pillars:
   def bar(u,v):
    q=locate(s+u*size+(-.176*v if wagon and size>.05 else -.057*v if s>p.Z-.85 else .016*v),v)
    return q+[d*.006,0,0]
   patch('black' if size>.025 else 'chrome',[-1,1],levels,bar,(d,0,0),lambda u,v:(.5+.47*u,v))
   if not far:
    for u in ([-1,1] if size>.025 else [0]):
     pipe('chrome',[bar(u,v) for v in levels],.008,(1,0,0),4)
  if not far and p.f==123 and not wagon and not p.coupe:
   for i in range(3):
    pipe('black',[frame(d,end(v)+.023+i*.012,v)+[d*.004,0,0] for v in [.238,.515]],.004,(1,0,0),4)
 if not far and amb:
  pipe('chrome',[lid(.13,u) for u in angles],.008,k=4)
def interior(p,far,g0):
 B,C=p.B,p.C
 group('body')
 for side in [-1,1]:
  box('black',(side*.63,.752,C-.347),(.278,.068,.847))
  box('extraL',(side*.481,.577,(B+C)/2),(.071,.355,C-B))
  def rail(t,u):
   return (side*(g0+u*.069),p.base+.012+t*.018-.025*u,B+t*(C-B))
  patch('roof',S,S,rail,(0,1,0))
 for d in [-1,1]:
  pipe('chrome',[(d*g0,p.base+.012,mix(B,C,u))for u in S],.02,k=5)
  box('extraL',(d*(g0-.021),.885,(B+C)/2),(.058,.205,C-B))
 box('black',(0,.510,(B+C)/2),(1.005,.19,C-B))
 box('extraL',(0,.821,B+.126),(1.56,.259,.36))
 for j,s in enumerate([B+.77,B+1.402]):
  for d in [-1,1]:
   w=.552 if j==0 else .528
   c=d*(.306 if j else .376)
   box('extraL',(c,.673,s),(w,.167,.482))
   def seat(u,v):
    return c+u*w*(.50-.07*v**3),.706+.385*v-.03*u**6,s+.144+.122*v+.052*u*u
   patch('extraL',seq(9,4,-1,1),seq(6,3),seat,(0,.2,-1),lambda u,v:(.5+.48*u,v))
   patch('extraR',seq(9,4,-1,1),S,lambda u,v:np.array(seat(u,v))+[0,0,.085],(0,.1,1),lambda u,v:(.5+.48*u,v))
   for u in [-1,1]:
    patch('extraL',S,S,lambda t,v:np.array(seat(u,v))+[0,0,.085*t],(u,0,0))
   patch('extraL',seq(9,4,-1,1),S,lambda u,t:np.array(seat(u,1))+[0,0,.085*t],(0,1,0),lambda u,t:(.5+.48*u,t))
   if not j:
    for off in (-.087,.087):tube('chrome',(c+off,1.06,s+.26),(c+off,1.19,s+.26),.014,6)
    tube('extraL',(c-.136,1.159,s+.26),(c+.136,1.159,s+.26),.074,12,'extraL')
   if not far:pipe('sill',[seat(u,1) for u in lin(-1,1,12)],.009,k=5)
 box('black',(0,.927,C-.225),(1.52,.121,.457))
 for z in [C-.349,C-.243,C-.136]:
  pipe('black',[(u*.751, .974-.034*u**6,z+.081*u*u) for u in seq(12,6,-1,1)],.055,k=6,w=.075)
 if not far:
  center=np.array([.389,.923,B+.418])
  def rim(t):return center+[.181*sin(t),.142*cos(t),-.106*cos(t)]
  pipe('black',[rim(t) for t in lin(0,2*pi,25)],.016,(0,.6,.8),6)
  for t in [1.57,4.71,pi]:tube('silver',center,rim(t),.01)
  tube('black',center,center+[0,-.14,-.195],.037,10,'chrome')

def points(p):
 wagon=p.estate or p.amb
 a=p.f==123
 return ((.552,.681 if a else .656,.075),(.794,.68 if a else .66,.129),
         (.732 if wagon else .588,.631 if wagon else .669 if a else .716,p.L-.090),
         (.766,.703 if wagon else .709 if a else .757,p.L-.118))
def fittings(p,far,fn,rr,flank,deck):
 group('body')
 f,L,T=p.f,p.L,p.W/2
 classic=f==123;wagon=p.estate or p.amb
 head,blink,back,turn=points(p)
 # Build bezelled units in the local X/Y plane. Lenses have real depth.
 def unit_lens(n,centre,w,h,d=1,power=2.,slope=.0,mapping=None,bez=.01,depth=.094,skew=0.):
  x,y,s=centre
  angles=lin(0,2*pi,13 if far else 25)
  def powercos(v):return math.copysign(abs(v)**(2./power),v)
  def lens(a,t):
   u=powercos(cos(a));v=powercos(sin(a))
   xx=x+t*w*.5*(u+v*skew*(1-u*(1 if x>0 else -1)))
   return xx,y+t*h*.5*v,s+d*(slope*(abs(xx)-abs(x))+.021*t*t)
  def tex(a,t):
   u=.5+.478*t*powercos(cos(a))*(1 if x>0 else -1)
   v=.5-.478*t*powercos(sin(a))
   return (u,v) if not mapping else mapping(u,v)
  patch(n,angles,[0,1] if far else [0,.77,1],lens,(0,0,-d),tex)
  edge=[lens(a,1.)for a in angles]
  patch('chrome',range(len(edge)),S,lambda i,t:np.array(edge[i])+[0,0,d*depth*t],lambda q:(q-[x,y,s])*[1,1,0],lambda i,t:(i/(len(edge)-1),t))
  if not far:pipe('chrome',edge,bez,(0,0,1),6,.012)
 def star(x,y,s,r):
  path=[(x+r*cos(a),y+r*sin(a),s)for a in lin(0,2*pi,23)]
  pipe('chrome',path,.004,(0,0,1),5,.0032)
  for a in [pi/2,pi*7/6,pi*11/6]:
   tube('silver',(x,y,s),(x+r*cos(a),y+r*sin(a),s),.004,5)
 gw=.703 if classic else .682 if p.facelift else .738
 gt=.922 if classic else .846 if p.facelift else .879
 gb=.468 if classic else .511 if p.facelift else .491
 gu=seq(15,7,-1,1);gv=seq(11,5)
 def grill(u,v):
  a=abs(u)
  return (.50*gw*u*(1-.039*(v**7+(1-v)**8)+(.043*v if not classic else 0)),mix(gb+.006*a**6,gt-.015*a**2-.025*a**12,v),.030+.036*a**1.48+(.031 if classic else .051)*v)
 patch('grille',gu,gv,grill,(0,0,-1),lambda u,v:(.5+.49*u,.99-.98*v))
 edge=[grill(u,0)for u in gu]+[grill(1,v)for v in gv[1:]]+[grill(u,1) for u in gu[-2::-1]]+[grill(-1,v)for v in gv[-2::-1]]
 patch('roof' if p.facelift else 'chrome',range(len(edge)),S,lambda i,t:np.array(edge[i])+[0,-.007*t,t*.097],lambda q:(q-[0,.690,.068])*[1,1,0],lambda i,v:(i/(len(edge)-1),v))
 pipe('chrome',edge,.010 if p.facelift else .017,(0,0,1),4 if far else 7,.015)
 if not far:
  for b in lin(.165,.835,5 if classic else 4):
   pipe('silver',[np.array(grill(u,b))+[0,0,-.003]for u in gu],.004,k=4)
  pipe('chrome',[grill(0,b)for b in gv],.006,(1,0,0),6)
  z=.198 if p.facelift else .093
  tube('chrome',(0,gt-.013,z),(0,gt+.044,z),.011,8,'silver')
  star(0,gt+.077,z,.039)
  star(0,.867 if wagon else .857 if classic else .872,L-.105,.054)
  pipe('chrome',[(x,.741 if wagon else .776 if classic else .812,L-.103+.008*(1-abs(x)/.317)) for x in [-.317,0,.317]],.011,k=5)
 for d in [1,-1]:
  front=d==1
  h=(.419 if front else .431) if classic else (.409 if front else .441)
  def rail(t,o=0):
   return (t*(T-.050+o),h,(.069+.048*t*t+.141*t**14-o) if front else L-(.067+.050*t*t+.135*t**14-o))
  def wrap(o):
   a=rail(-1,o);b=rail(1,o)
   return [(a[0],h,a[2]+d*.208),(a[0],h,a[2]+d*.061)]+[rail(t,o)for t in sym([0,.57,.81,.94,1] if far else [0,.2,.36,.56,.7,.79,.85,.902,.939,.971,1])]+[(b[0],h,b[2]+d*.061),(b[0],h,b[2]+d*.208)]
  if classic:
   # Rubber infill behind the projecting impact bar.
   path=wrap(.0)
   def infill(i,t):
    x,y,z=path[i]; v=abs(x)/T
    return x*(1-.087*t),y+.029-.008*t,z+d*t*.143*(1-v**6)
   patch('black',range(len(path)),S,infill,(0,1,0),lambda i,t:(i/len(path),t))
   for sign in [-1,1]:
    box('sill',(sign*(T-.086),h,rail(1)[2]+d*.182),(.079,.096,.047))
   pipe('chrome',wrap(0),.061,k=6 if far else 10,w=.060)
   pipe('black',wrap(.046),.034,k=6,w=.019)
   if not far:
    pipe('sill',[(x,y-.045,s) for x,y,s in wrap(.018)],.011,k=4,w=.026)
    if front:
     for y in [.299,.328]:
      pipe('black',[(t*.621,y,.108+.056*t*t)for t in lin(-1,1,13)],.010,k=4)
  else:
   # Box-section impact moulding, slim insert and lower lip, swept into the wings.
   course=[(0.,.063),(.029,.08),(.055,.069),(.062,.028),(.061,-.029),(.052,-.055),(.037,-.124),(.002,-.151),(-.073,-.151),(-.107,-.05),(-.114,.052),(0.,.063)]
   paths=[wrap(x) for x,y in course]
   for j in range(len(course)-1):
    def impact(i,t):
     n=j+int(t)
     x,y,s=paths[n][i]
     return x,y+course[n][1],s
    mat='chrome' if p.late and j==1 else 'black' if j in (2,3,4) else 'roof' if p.late else 'sill'
    dx=course[j+1][0]-course[j][0];dy=course[j+1][1]-course[j][1]
    patch(mat,range(len(paths[j])),S,impact,lambda q:np.stack([-dy*q[:,0],np.full(len(q),dx),dy*d*(1-(q[:,0]/T)**6)],axis=1),lambda i,t:(i/len(paths[j]),.22+.56*t))
   if front and not far:
    for y in [.279,.299,.319]:
     pipe('black',[(t*.661,y,.024+.041*t*t)for t in lin(-1,1,19)],.006,k=4)
    if p.wide:
     for sign in [-1,1]:unit_lens('square',(sign*.649,.324,.062),.162,.069,1,4,.13,None,.006,.057)
  ph=(.386 if classic else .422) if front else (.63 if wagon else .649 if classic else .697)
  z=.012 if front else L-.078
  box('black',(0,ph,z),(.505,.127,.021),{(2,-d):'plate'})
  if not front:
   box('sill',(0,ph,L-.112),(.529,.146,.054))
   if wagon:
    for side in (-1,1):
     pipe('black',[(side*.633,y,L-.096)for y in [.491,p.tail-.042]],.006,(1,0,0),4)
    box('handle',(0,.774,L-.104),(.258,.028,.047))
  def at(pt):return (d*pt[0],pt[1],pt[2])
  if not classic and not wagon:
   # Recessed number plate panel continues under the lamp corners.
   box('roof' if p.facelift else 'sill',(0,.706,L-.106),(.746,.209,.040))
  # Set the lenses into a recessed fascia rather than leaving a visible gap.
  def fascia(u,v):
   x=(.305+u*.506)
   y=(.491 if classic else .476)+v*(.348 if classic else .326)
   return d*x,y,.097+.064*u**3+.009*v
  patch('roof',seq(10,5),S,fascia,(0,0,-1),lambda u,v:(u,v))
  for v0 in S:
   patch('roof',seq(10,5),S,lambda u,t:np.array(fascia(u,v0))+[-d*.032*t,.024*t*(2*v0-1),.127*t],(0,2*v0-1,0))
  patch('roof',S,S,lambda t,v:np.array(fascia(1,v))+[d*.019*t,0,.093*t],(d,0,0))
  # The twin reflectors and the wraparound indicator are separate glass volumes.
  rectangular=not classic or p.late
  unit_lens('square' if rectangular else 'lamps',at(head),.376 if classic else .372,.236 if classic else .227,1,6,.108,
     (lambda u,v:(.04+.921*u,.089+.244*v)) if not classic else None if rectangular else lambda u,v:(.010+.856*u,.012+.977*v),.009,.087)
  n='square' if p.facelift else 'guard'
  unit_lens(n,at(blink),.099 if classic else .107,.225 if classic else .212,1,4.6,.627,(lambda u,v:(.058+.208*u,.035+.357*v)) if p.facelift else None,.006,.088)
  unit_lens('lampL' if d==1 else 'lampR',at(back),.166 if wagon else .485 if classic else .445,
    .292 if wagon else .185 if classic else .202,-1,5.6,.102,None,.007,.112,0 if wagon or classic else -.153*d)
  if not far:
   bx,by,bs=at(back)
   for dy in ([-.09,-.042,.014,.066] if wagon else [-.055,-.026,.008,.042,.064]):
    pipe('lampL' if d==1 else 'lampR',[(bx+d*((.067 if wagon else .192 if classic else .154)*t-(0 if wagon or classic else dy*.313)),by+dy,bs-.005-.018*t*t-.019*t)for t in [-1,0,1]],.004,k=4)
   # Door-mounted mirror with a shorter passenger side housing on series 124.
   s=p.B+.176;y=p.base+.083
   a=flank(d,s,p.base-.040,-.018);b=(d*(T+.043),y-.032,s-.028)
   tube('chrome' if classic else 'black',a,b,.024,9)
   x=d*(T+.059)
   w=.152 if classic else (.175 if d==1 else .142)
   hh=.108 if classic or d==1 else .125
   unit_lens('mirror',(x,y,s-.008),w,hh,-1,3.89,.19,None,.007,.050)
   unit_lens('silver' if classic else 'roof' if p.late else 'black',(x,y,s-.081),w+.007,hh+.006,1,3.89,-.19,None,.008,.05)
 for x,y,z in p.beacons:
  s=L/2-z
  foot=p.H-(.325 if p.amb and z<-.8 else .137 if p.amb else .118)
  if p.amb and z<-.8:
   tube('black',(x,foot,s-.15),(x,y-.066,s),.039,12,'black')
   foot=y-.113
  tube('black',(x,foot,s),(x,y-.060,s),.078,12,'black')
  tube('blue',(x,y-.059,s),(x,y+.033,s),.063,13,'blue')
  tube('chrome',(x,y-.067,s),(x,y-.052,s),.069,12)
 x,y,z=p.exhaust;s=L/2-z
 box('underside',(x,.258,s-.405),(.124,.072,.288))
 tube('silver',(x,y+.048,s-.562),(x,y,s),.031,9,'black')
