"""Surface construction, wheel housings, interior, glazing and trim."""
from shape import *
def assemble(p,far):
 init(p,far)
 L,T,B,C,A,Z,r=p.L,p.W/2,p.B,p.C,p.A,p.Z,p.rad
 vintage=p.f in (114,115,116,123);modern=not vintage
 longtop=p.wagon or p.amb;g=ute=False
 f=.124 if vintage else .113;e=L-.103
 floor0=.195 if p.sport else .221
 def h(s):
  return interp(s,[f,A,B,Z,e],[p.nose,p.cowl-.047,p.cowl,p.deck+.027,p.deck])
 def width(s,y):
  taper=max(0,1-min(s-f,e-s)/(.499 if vintage else .713))
  lip=.035 if p.sport else .012
  flare=lip*max(0,1-(min(abs(s-A),abs(s-Z))/.59)**2)
  return T-(.077 if vintage else .099)*taper*taper+flare+interp(y,[floor0,.32,.48,.63,.81,1.14],[-.085,-.041,-.016,0,-.014,-.061])
 def crown(s,t):
  bead=.008*math.exp(-((abs(t)-.747)/.047)**2)
  return h(s)+(.045 if vintage else .051)*(1-t*t)-bead
 def uvside(d,s,y):return (s/L if d==1 else 1-s/L,1-min(.985,y/(1.045*p.roof)))
 span=1.184*r
 def bottom(s):
  q=min(abs(s-A),abs(s-Z))/span
  return floor0+(2*r+.058-floor0)*sqrt(max(0,1-q*q))
 arcs=[[a-span*cos(t) for t in seq(11,7,0,pi)] for a in [A,Z]]
 ss=sorted(set([f,f+.112,B,p.M,C,e-.113,e]+arcs[0]+arcs[1]))
 for d,n in [(1,'left'),(-1,'right')]:
  def side(s,t):
   y=bottom(s)*(1-t)+h(s)*t
   return d*width(s,y),y,s
  patch(n,ss,[0,.57,.91,1] if far else [0,.06,.17,.34,.50,.69,.85,.946,1],side,(d,0,0),lambda s,t:uvside(d,s,side(s,t)[1]))
  for a,arc in zip([A,Z],arcs):
   patch('well',arc,S,lambda s,t:(d*(width(s,bottom(s))*(1-t)+.507*t),bottom(s),s),lambda q:([0,r,a]-q)*[0,1,1],lambda s,t:((s-a)/span*.5+.5,t))
   patch('well',arc,S,lambda s,t:(d*.507,floor0*(1-t)+bottom(s)*t,s),(d,0,0),lambda s,t:((s-a)/span*.5+.5,t))
   if not far:pipe('chrome' if vintage else 'frontbar',[(d*(width(s,bottom(s))+.004),bottom(s),s) for s in arc],.017 if p.sport else .008,(d,0,0),4)
  if not far:
   for y,nm,th in [(.284,'sill' if vintage else 'frontbar',.023 if p.sport else .014),(.744 if vintage else .576,'chrome' if vintage else 'black',.013)]:
    u,v=(f+.08,e-.08) if vintage and y>.7 else (A+span,Z-span)
    pipe(nm,[(d*(width(s,y)+.009),y,s) for s in lin(u,v,12)],th,(0,1,0),4,.016)
   if p.f in (126,140) or (p.f in (124,201) and p.late):
    patch('sill' if not p.late else 'frontbar',lin(A+span,Z-span,7),S,lambda s,t:(d*(.006+width(s,.315+t*.205)),.315+t*.205,s),(d,0,0),lambda s,t:((s-A)/L,t))
 box('underside',(0,floor0+.032,(f+e)/2),(1.03,.07,e-f))
 for u,v in [(f,A-span),(A+span,Z-span),(Z+span,e)]:
  patch('underside',[u,v],S,lambda s,t:((2*t-1)*width(s,floor0),floor0,s),(0,-1,0),lambda s,t:((s-u)/(v-u),t))
 for nm,u,v in [('bonnet',f,B),('boot',C,e)]:
  pts=sorted(set([u,v]+[s for s in ss if u<s<v]+([] if far else list(lin(u,v,8)))))
  def surf(s,t):return t*width(s,h(s)),crown(s,t),s
  patch(nm,pts,[-1,-.73,0,.73,1] if far else [-1,-.94,-.8,-.747,-.708,-.52,-.3,0,.3,.52,.708,.747,.8,.94,1],surf,(0,1,0),lambda s,t:((s-u)/(v-u),.5+.498*t))
  if not far and nm=='bonnet':
   for d in [-1,1]:pipe('black',[surf(s,d*.747) for s in lin(u,v,10)],.0028)
 for d,s,n in [(1,f,'nose'),(-1,e,'tail')]:
  def endpanel(t,v):
   y=floor0+(crown(s,t)-floor0)*v
   return t*width(s,y),y,s
  patch(n,seq(13,7,-1,1),seq(7,3),endpanel,(0,0,-d),lambda t,v:(.5+.497*d*t,1-v))
 group('glass')
 rake=p.rake;rake2=p.fall;roofheight=p.roof-.091
 def border(v):return T-.089-p.tuck*v+.018*sin(pi*v)
 def end(v,d):return B+rake*v if d==1 else C-rake2*v
 def fy(s,v):return h(s)*(1-v)+roofheight*v+.018*sin(pi*v)
 def screen(d,u,v):
  s=end(v,d);return border(v)*u,fy(s,v)+(.044+.013*v)*(1-u*u),s-d*(1-u*u)*((.018 if g else .12)-(.004 if g else .065)*v)
 for d,face in [(1,'wind'),(-1,'rear')]:
  if p.opened and d<0:continue
  patch(face,seq(11,5,-1,1),seq(6,3),lambda u,v:screen(d,u,v),(0,.39,-d),lambda u,v:(.5+.499*d*u,1-v))
  if p.opened:
   patch(face,seq(11,5,-1,1),seq(6,3),lambda u,v:np.array(screen(d,u,v))+[0,0,.004],(0,-.39,d),lambda u,v:(.5-.499*u,1-v))
  if not far:
   for v in S:pipe('black'if modern or g else'chrome',[screen(d,u,v)for u in lin(-1,1,12)],.01)
   if d==1:
    for j in [-.45,.44]:pipe('black',[np.array(screen(1,j+u,.11+.06*u))+[0,.007,-.011]for u in lin(-.402,.402,9)],.007)
  if d==1 or not longtop:
   def cowl(u,t):
    x,y,z=screen(d,u,0);s=B if d==1 else C
    return x,crown(s,x/T)*(1-t)+y*t,s-d*.134*(1-t)+(z-s)*t
   patch('cowl' if d==1 else 'boot',seq(10,5,-1,1),S,cowl,(0,1,0),lambda u,t:((u+1)/2,t))
 if not p.opened:
  def roof(u,v):
   x,y,z=(1-v)*np.array(screen(1,u,1))+v*np.array(screen(-1,u,1))
   return (x,y+((.017+.018*u*u) if g else (.033+.029*u*u))*sin(pi*v),z)
  patch('roof',seq(9,5,-1,1),seq(8,4),roof,(0,1,0),lambda u,t:(t,.5+.498*u))
 else:
  for sign,face in [(1,'left'),(-1,'right')]:
   patch('extraR',seq(9,4,B,C),S,lambda s,t:(sign*(border(0)-.014*t),h(s)*(1-t)+.57*t,s),(-sign,0,0),lambda s,t:((s-B)/(C-B),t))
  box('black',(0,.573,(C+B)/2),(1.39,.044,C-B))
  for s in ([p.M-.18] if p.coupe and C-B<1.56 else [p.M-.18,C-.24]):
   for d in (-1,1):
    box('extraR',(d*.344,.735,s-.16),(.607,.18,.426))
    box('extraR',(d*.344,.922,s),(.605,.485,.115))
    if not far:box('extraR',(d*.344,1.17,s+.023),(.295,.13,.11))
  box('extraR',(0,1.055,C-.036),(1.444,.144,.28))
  if not far:
   box('extraL',(0,.893,B+.093),(1.44,.186,.168))
   pipe('black',[(.35+.178*cos(t),1.012+.148*sin(t),B+.333+.066*sin(t))for t in lin(0,2*pi,23)],.012,(0,0,1))
   tube('chrome',(.35,.844,B),(.35,1.012,B+.333),.027)
 for d,n in [(1,'left'),(-1,'right')]:
  def edge(s,t):return d*(border(0)*(1-t)+t*width(s,h(s))),h(s)+.01*sin(pi*t),s
  patch(n,seq(10,4,B,C),S,edge,(0,1,0),lambda s,t:uvside(d,s,h(s)+.048*t))
  def frame(u,v):
   s=end(v,1)*(1-u)+end(v,-1)*u
   return d*border(v),fy(s,v),s
  a=.05 if not ute else .086;b=.92 if longtop else .88 if not ute else .859
  for x,y in [(0,a),(b,1)]:
   if p.opened and x!=0:continue
   patch(n,seq(4,2,x,y),seq(7,3),frame,(d,0,0),lambda u,v:uvside(d,frame(u,v)[2],frame(u,v)[1]))
  if not p.opened:
   if p.amb:
    patch('sideL' if d==1 else 'sideR',seq(6,3),seq(6,3),lambda u,v:frame(a+(.359-a)*u,v),(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
    patch('extraL' if d==1 else 'extraR',seq(9,4),seq(6,3),lambda u,v:frame(.359+(b-.359)*u,v),(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
   else:patch('sideL'if d==1 else 'sideR',seq(11,5),seq(6,3),lambda u,v:frame(a+(b-a)*u,v),(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
   patch('roof',seq(11,4),S,lambda t,v:(d*border(1),roofheight+(.035 if g else .062)*v*sin(t*pi),end(1,1)*(1-t)+t*end(1,-1)),(d,0,0),lambda t,v:(t,.5+d*(.497-.024*v)))
   for u in ([.359] if p.amb else [] if ute else [.496,.765] if longtop else [.435,.625] if p.stretch>.35 else [.535] if not p.coupe else []):
    def post(v):
     return np.array(frame(u,v))+[d*.009,0,0]
    patch('black'if modern or g else 'chrome',S,seq(6,2),lambda t,v:post(v)+[0,0,(t-.5)*.075],(d,0,0))
   if not far:
    for u in [0,a,b,1]:pipe('black' if modern else'chrome',[frame(u,v)for v in lin(0,1,6)],.008,(1,0,0))
    for v in S:pipe('chrome' if not p.sport else 'black',[frame(u,v)for u in lin(0,1,13)],.012,(1,0,0))
    if p.wagon:pipe('silver',[(d*(border(1)-.047),roofheight+.03+.079*sin(t*pi)**.42,end(1,1)+.075+t*(end(1,-1)-end(1,1)-.15))for t in lin(0,1,14)],.018)
  if not far:
   for s in ([p.M-.176]if ute or p.coupe else [p.M-.161,p.E-.139]):
    y=h(s)-.126
    patch('handle',lin(0,1,6),S,lambda u,v:(d*(width(s,y)+.006+.028*sin(pi*u)),y+.035*v,s+.14*u),(d,0,0))
   x=T+.019;y=h(B)+.101;s=B+.278
   tube('black',(d*(T-.132),y-.08,s-.089),(d*x,y,s),.021,6)
   def mirror(u,v):return d*(x+.179*(u-.5)*(1-.15*(2*v-1)**4)),y+.113*(v-.5),s-.059*u
   patch('mirror',lin(0,1,6),lin(0,1,5),mirror,(0,0,1))
   patch('frontbar',lin(0,1,6),lin(0,1,5),lambda u,v:np.array(mirror(u,v))-[0,0,.011+.079*sin(pi*u)*sin(pi*v)],(0,0,-1))
   pipe('black',[mirror(u,v)for u,v in [(0,0),(1,0),(1,1),(0,1),(0,0)]],.009,(0,0,1))

 group('body')
 trim(p,far,T,f,e,width)
 for axle,a in enumerate([A,Z]):
  for d in (1,-1):wheel(d,a,r,p.track[axle],p.tyre,'alloy' if p.sport or p.late and modern else 'hub',axle=axle)
 return export(None,None,L)
def trim(p,far,T,f,e,width):
 vintage=p.f in (114,115,116,123);sec=p.coupe and p.f in (126,140)
 lx,ly,lz=p.lamps[0];bx,by,bz=p.lamps[1];rx,ry,rz=p.lamps[2];tx,ty,tz=p.lamps[3]
 gy=p.nose+.022-p.gh*.49
 dome('grille',0,gy,f-.057,p.gw,p.gh,style='plain' if vintage else 'grill',bow=.022)
 if not far:
  for y in lin(gy-p.gh*.4,gy+p.gh*.4,5 if vintage else 4):
   pipe('silver',[(u*p.gw,y,f-.058-.023*(1-4*u*u))for u in lin(-.465,.465,7)],.006)
  if sec:
   dome('star',0,gy,.025,.134,.134,style='round',bow=.006)
  else:
   y=gy+p.gh/2
   tube('chrome',(0,y-.022,.074),(0,y+.036,.074),.006,6)
   pipe('chrome',[(.033*cos(t),y+.06+.033*sin(t),.074) for t in lin(0,2*pi,17)],.003,(0,0,1))
   for a in lin(0,2*pi,4)[:3]:tube('chrome',(0,y+.06,.074),(.032*sin(a),y+.06+.032*cos(a),.074),.003,4)
 for d in (-1,1):
  if p.f==210:
   for offset,wide,tall in [(-.169,.171,.162),(.055,.240,.216)]:
    dome('lamps',d*(lx+offset),ly+offset*.19,min(lz+.008,f-.028),wide,tall,1,d,'round',.084)
   dome('guard',d*bx,by-.072,f-.026,.058,.053,1,d,'round')
  elif p.f in (114,115):
   dome('lamps',d*lx,ly+.014,lz+.007,.223,.362,1,d,'plain')
   dome('guard',d*lx,ly+.157,lz-.004,.177,.055,1,d)
   if not far:dome('square',d*(lx-.211),ly-.082,lz+.009,.142,.122,1,d,'round')
  else:
   w=(bx-p.gw*.5+.034)
   dome('square' if p.late else 'lamps',d*(bx+.026-w*.5),ly,lz+.009,w,.21 if vintage else .187,1,d,'plain',.073)
   if not far:
    dome('guard' if not p.late else 'lamps',d*bx,by,bz-.033,.077,.175,1,d,'plain',.43)
  dome('lampL' if d==1 else 'lampR',d*(rx+.03),ry,rz-.003,.399,.157 if vintage else .203,-1,d,'tail' if p.f in (202,210) else 'plain',-.061)
  if not far:
   for y in lin(ry-.057,ry+.057,4):
    pipe('black',[(d*(rx+w),y,rz+.015+.044*w) for w in lin(-.138,.206,5)],.003)
 for d in [1,-1]:
  y=.407 if vintage else .382
  z=.082 if d==1 else p.L-.082
  w=T-.081
  turns=[(-T+.034,.305),(-w,.087),(-w+.067,.030),(-w+.158,.008),(0,0),(w-.158,.008),(w-.067,.030),(w,.087),(T-.034,.305)]
  def rail(n,y,z,h,b):
   pipe(n,[(x,y,z+d*t) for x,t in turns],h,(0,1,0),4 if far else 8,b)
  rail('chrome' if vintage else ('sill' if p.f==126 and not p.late else 'frontbar'),y,z,.066 if vintage else .125,.081)
  if not far:
   rail('black' if vintage or not p.late else 'chrome',y+.013,z-d*.068,.021,.015)
   if p.f==116 or (p.f==114 and not p.late):rail('chrome',y+.111,z+d*.029,.026,.042)
   if not vintage:
    rail('frontbar',.255,z+.04*d,.048,.078)
    if d==1:
     box('black',(0,.302,.01),(.82,.079,.022))
     for i in [-1,1]:box('lamps',(i*.56,.309,.015),(.16,.065,.034))
  box('plate',(0,.402 if d==1 else ry,.001 if d==1 else e+.022),(.502,.112,.012))
 if not far:
  box('badge',(.41,p.deck-.084,e+.005),(.163,.046,.014))
  x,y,z=p.exhaust
  for dx in ([-.035,.035] if p.sport else [0]):
   tube('silver',(x+dx,y,e-.385),(x+dx,y,p.L/2-z),.032,10,'black')
 if p.f==201 and p.sport:
  high=.263 if p.k.endswith('evolutionii') else .142 if 'evolution' in p.k else .081
  for d in (-1,1):box('boot',(d*.521,p.deck+high*.5+.016,e-.149),(.056,high+.026,.147))
  box('boot',(0,p.deck+high+.026,e-.127),(1.432,.045,.206))
 for x,y,z in p.beacons:
  s=p.L/2-z
  tube('black',(x,p.roof-.145,s),(x,y-.045,s),.081,6 if far else 12,'black')
  tube('blue',(x,y-.05,s),(x,y+.052,s),.073,6 if far else 12,'blue')
 if p.beacons:
  x,y,z=p.beacons[0]
  box('silver',(0,y-.077,p.L/2-z),(2*abs(x)+.09,.039,.129))
  if not far:box('black',(0,y-.023,p.L/2-z),(.445,.073,.103))
