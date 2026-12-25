"""HAL passenger construction. All dimensions are in metres."""
from types import SimpleNamespace
from design import P
from saloon import assemble
# Body width, scuttle, tail glass foot (short saloon), screen runs,
# roof inset, nose, cowl and deck heights, grille width and height.
series={
 114:(1.772,1.41,3.55,.45,.48,.141,.846,.927,.890,.582,.410),
 115:(1.772,1.41,3.55,.45,.48,.141,.846,.927,.890,.582,.410),
 116:(1.870,1.57,3.79,.53,.62,.136,.839,.944,.899,.696,.391),
 123:(1.786,1.44,3.68,.51,.56,.142,.852,.933,.915,.604,.364),
 124:(1.740,1.38,3.79,.637,.735,.164,.786,.901,.973,.623,.298),
 126:(1.820,1.55,3.91,.585,.705,.155,.795,.919,.926,.661,.330),
 140:(1.886,1.49,4.01,.66,.751,.152,.859,.982,1.011,.714,.355),
 201:(1.678,1.32,3.51,.577,.623,.161,.787,.883,.963,.585,.321),
 202:(1.720,1.30,3.60,.601,.684,.160,.779,.902,.954,.59,.302),
 210:(1.799,1.42,3.89,.693,.759,.165,.811,.934,.993,.655,.323)}
def construct(k,v,level):
 f=P['series'];W,B,C,rake,fall,tuck,nose,cowl,deck,gw,gh=series[f]
 m=v['dimensions'];L=m['length'];H=m['height'];A,Z=[L/2-z for z in m['axle_z']]
 year=int(next(t.split()[1] for t in v['script'] if t.startswith('$AVAILABLE ')))
 amb='ambulance' in k;pol='police' in k;wagon=k.startswith('s');coupe=k.startswith(('a','c'))
 stretch=(.63 if amb or f in (114,115) else .10 if f==116 else .14) if amb or k.startswith('v') else 0
 if coupe:
  B+=.041;C-=.121;rake+=.036;fall+=.069;tuck+=.013
  if f in (126,140):gw+=.133;gh-=.062
 C=L-(.154 if amb else .21) if wagon or amb else C+stretch
 mirrors=[tuple(map(float,s.split()[1:4])) for s in v['script'] if s.startswith('$SIREN_POINT')]
 def points(name):
  return [(abs(float(x)),float(y),L/2-float(z)) for t in v['script'] if t.startswith('$'+name+' ') for x,y,z in [t.split()[1:4]]]
 lamps=[points('LIGHT_FORWARD')[0],points('LIGHT_BLINKER')[0],points('LIGHT_BACKWARD')[0],points('LIGHT_BLINKER')[-1]]
 exhaust=next((list(map(float,t.split()[-3:])) for t in v['script'] if t.startswith('$PARTICLE_MOVEMENT ')),[.43,.24,.05-L/2])
 roof=(mirrors[0][1]-.13 if pol else H-.142 if amb else H-.068 if wagon else H)
 sport=any(x in k for x in ['amg','_16','e500','500e','6_9'])
 late=year>={114:1973,115:1973,116:1976,123:1982,124:1993,126:1985,140:1994,201:1988,202:1997,210:1999}[f]
 p=SimpleNamespace(k=k,f=f,L=L,W=W,H=H,A=A,Z=Z,rad=m['wheel_radius'],track=m['track_half'],tyre=m['tyre_width'],
  B=B,C=C,M=B+(1.26 if coupe else .976),E=Z+.035,wagon=wagon,coupe=coupe,opened=k.startswith('a'),stretch=stretch,
  tuck=tuck,rake=rake,fall=.123 if amb else .265 if wagon else fall,nose=nose,cowl=cowl,deck=deck,roof=roof,
  gw=gw,gh=gh,lamps=lamps,exhaust=exhaust,beacons=mirrors,sport=sport,late=late,amb=amb)
 return assemble(p,level=='lod1')
def fittings_ini(k,v):return []
