"""Metric glass and body stations. All lengths in metres, measured back from the front bumper."""
from types import SimpleNamespace
from design import P,Path,json
from saloon import assemble
import numpy as np

def config(k,v):
    f=P['series']
    amb='ambulance' in k
    estate=k.startswith('s')
    opened=k.startswith('a')
    coupe=k.startswith('c') or opened
    body='cabriolet' if opened else 'coupe' if coupe else 'estate' if estate else 'saloon'
    section=json.loads(Path(__file__).with_name(body+'.json').read_text())
    length,W,H=[x/1000 for x in section['mm']]
    m=v.get('dimensions',{})
    year=int(next(t.split()[1] for t in v['script'] if t.startswith('$AVAILABLE ')))
    facelift=f==124 and k[5:6]=='e'
    wide=k in ('w124_500e','w124_e500','w124_e60amg')
    late=(year>=1982 or coupe or '280' in k or '230e' in k or '230ce' in k or '230te' in k) if f==123 else (year>=1989 or coupe or facelift)
    extra=.63 if k.startswith('v') else 0.
    L=length+extra
    # The side photo controls axle and pillar placement. The Lab spine controls
    # fore/aft curvature. Keep the side headers inset from the bowed glass.
    A,wb,B,C,U,V,base,tail={
      (123,'saloon'):(.738,2.795,1.396,3.852,1.915,3.295,.951,.965),
      (123,'estate'):(.750,2.795,1.395,4.577,1.906,4.108,.958,.964),
      (123,'coupe'):(.717,2.710,1.367,3.697,1.897,3.179,.937,.947),
      (124,'saloon'):(.744,2.800,1.422,3.946,2.046,3.326,.925,1.002),
      (124,'estate'):(.749,2.800,1.445,4.583,2.061,4.085,.930,1.006),
      (124,'coupe'):(.738,2.715,1.452,3.821,2.068,3.156,.912,.981),
      (124,'cabriolet'):(.738,2.715,1.452,3.821,2.068,3.156,.912,.981)}[f,body]
    z=np.array(section['spine'])/1000
    s=np.linspace(0,length,len(z))
    def extent(h):
        x=s[z>=h]
        return float(x[0]),float(x[-1])
    def merge(a,b,limit=.087):
        return a+.65*max(-limit,min(limit,b-a))
    x1,x2=extent(1.18)
    r1,r2=extent(H-.073)
    U=merge(U,r1+.098)
    B=merge(B,x1+.118-(U-x1-.118)*(1.18-base)/(H-.059-1.18),.067)
    if not opened:
        V=merge(V,r2-.096)
        if not estate:C=merge(C,x2-.128+(x2-.128-V)*(1.18-tail)/(H-.056-1.18))
    C+=extra;V+=extra
    Z=A+wb+extra
    if amb:C=L-.188;V=L-(.368 if 'binz' in k else .318);tail=base+.025
    lamps=[tuple(map(float,s.split()[1:4])) for s in v['script'] if s.startswith('$SIREN_POINT')]
    if amb:H=lamps[0][1]-.092
    r=.332 if f==123 else .323
    if wide:W=1.796;H=1.410
    track=([.744,.723] if not estate else [.744,.727]) if f==123 else [.750,.739] if wide else [.749,.733]
    exhaust=next(tuple(map(float,t.split()[-3:])) for t in v['script'] if t.startswith('$PARTICLE_MOVEMENT '))
    return SimpleNamespace(k=k,f=f,L=L,W=W,H=H,A=A,Z=Z,B=B,C=C,U=U,V=V,late=late,rad=r,facelift=facelift,wide=wide,
        base=base,tail=tail,extra=extra,track=track,tyre=.225 if wide else .195 if f==124 else .185,
        coupe=coupe,opened=opened,amb=amb,estate=estate,beacons=lamps,exhaust=exhaust,form=section)
def base_shape(k,v,level):
    return assemble(config(k,v),level=='lod1')

def fittings_ini(k,v):
    return []

def construct(k, v, level):
    from refit import refit
    return refit(k, level, base_shape(k, v, level))
