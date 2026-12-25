"""Sample a binary Automotive-Lab vehicle.stl into metric body and canopy sections.
Usage: python sections.py lab-output-directory form.json
Requires numpy and scipy. Only needed to replace the saved section measurements.
"""
import hashlib, sys,json
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth, median_filter, maximum_filter1d
from pathlib import Path
def measure(folder):
    meta=json.loads((folder/'report.json').read_text())
    L,W,H=meta['dimensions_mm']
    path=folder/'vehicle.stl'
    q=np.memmap(path,offset=84,dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')],mode='r')['v'].reshape(-1,3)
    x,y,z=q.T
    y=abs(y)
    # Pair the two flanks. Project vertices onto 5 mm bins, closing gaps left
    # by triangulation, then use a median window to suppress local fittings.
    def envelope(u,v,ext,keep):
        a=np.zeros(int(ext/5)+2)
        np.maximum.at(a,np.rint(u[keep]/5).astype(int),v[keep])
        return smooth(median_filter(maximum_filter1d(a,3),7),2.5)
    def sample(a,at):
        return np.interp(np.array(at)/5,np.arange(len(a)),a).round(2).tolist()
    stations=np.linspace(0,L,121)
    keel=envelope(x,z,L,y<.21*W)
    roof=envelope(x,z,L,y<.40*W)
    shoulder=envelope(x,z,L,y>.446*W)
    widths=[envelope(x,y,L,abs(z-h)<32) for h in (410,680,850)]
    canopy=envelope(z,y,H,(x>L*.42)&(x<L*.63))
    cross=envelope(y,z,W/2,(x>L*.42)&(x<L*.63))
    return dict(stl_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),triangles=len(q)//3,
        mm=[L,W,H],spine=sample(keel,stations),envelope=sample(roof,stations),flank=sample(shoulder,stations),
        widths=[sample(row,stations) for row in widths],greenhouse=sample(canopy,np.linspace(0,H,101)),
        crown=sample(cross,np.linspace(0,W/2,51)))
if __name__=='__main__':
    result=measure(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,separators=(',',':'))+'\n')
