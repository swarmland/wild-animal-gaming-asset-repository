"""Distribute some of the tiger's knee flexion over the hock during recovery."""
from pathlib import Path
import json
import subprocess
import numpy as np


class Leg:
    def __init__(self, data):
        self.data = data
        end = 20 + int.from_bytes(data[12:16],'little')
        doc = json.loads(data[20:end])
        prim = doc['meshes'][0]['primitives'][0]

        def read(key):
            idx = prim['attributes'][key] if isinstance(key,str) else key
            a = doc['accessors'][idx]
            b = doc['bufferViews'][a['bufferView']]
            start = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
            kind = {5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
            return np.frombuffer(data,kind,offset=start,count=b['byteLength']//np.dtype(kind).itemsize).reshape(a['count'],-1)

        self.names = [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
        self.n = read('NORMAL')
        self.v = read('POSITION')
        self.uv = read('TEXCOORD_0')
        self.j = read('JOINTS_0')
        self.w = read('WEIGHTS_0')
        self.faces = read(prim['indices']).reshape(-1,3)
        self.shapes = [read(t['POSITION']) for t in prim['targets']]


def fold(data, gain=.145):
    leg = Leg(data)
    x,y,z = leg.v.T
    for name in ['hind1','hind-1']:
        lower = leg.names.index(name+'lower')
        upper = leg.names.index(name)
        shin = (leg.w*(leg.j==lower)).sum(1)
        thigh = (leg.w*(leg.j==upper)).sum(1)
        # The lowest rings include the compression morph. Keep them fixed.
        # Use the same curve on both copies of the stripe seam.
        u = np.clip((y-.125)/.173,0.,1.)
        target = gain*u*u*(3.-2.*u)
        take = np.maximum(0.,target-thigh)
        ids = np.flatnonzero((x<-.30)&(y<.411)&(shin>.55)&(take>0.))
        high = leg.j[ids]==upper
        slots = np.where(high.any(1),high.argmax(1),leg.w[ids].argmin(1))
        assert np.all(leg.w[ids,slots]==thigh[ids])
        leg.j[ids,slots] = upper
        leg.w[ids,slots] += take[ids]
        leg.w[ids,(leg.j[ids]==lower).argmax(1)] -= take[ids]
        # The coarse shin borrows torso motion one ring earlier. Reduce
        # this pull to match the bend of the two denser silhouettes.
        if len(leg.v)<6000:
            ring = np.flatnonzero((shin>.55)&(y>.34)&(y<.39))
            assert len(ring)==15 and (leg.j[ring,:3]==[lower,upper,leg.names.index('body')]).all()
            leg.w[ring,2] *= .08
            leg.w[ring,1] = .17
            leg.w[ring,0] = .83-leg.w[ring,2]
    # Leave both ends fixed and give the lower shaft more texture space.
    # Both copies of the UV cut receive the same vertical correction.
    u,v = leg.uv.T*2048
    wrap = (u>=50)&(u<=700)&(v>560)&(v<860)
    leg.uv[wrap,1] += np.interp(v[wrap],[560,635,710,785,860],[0,-4,-3,-6,0])/2048
    return data


def original(path):
    return subprocess.check_output(['git','show','d8a2a80:assets/tiger/'+path.name],cwd=path.resolve().parent)
