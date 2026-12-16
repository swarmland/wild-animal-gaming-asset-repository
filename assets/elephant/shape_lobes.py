"""Shape the two gripping lobes without moving the floor of either passage."""
from pathlib import Path
import json
import subprocess
import numpy as np


def sculpt(data):
    out = bytearray(data)
    end = 20+int.from_bytes(data[12:16],'little')
    g = json.loads(data[20:end])
    mesh = g['meshes'][0]
    p = mesh['primitives'][0]
    def vec(i):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'byteStride' not in b
        offset = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(out,'<f4',3*a['count'],offset).reshape(-1,3)
    v = vec(p['attributes']['POSITION'])
    n = vec(p['attributes']['NORMAL'])
    ids = np.flatnonzero((v[:,0]>2.19)&(v[:,1]<.319))
    x,y,z = v[ids].astype(float).T
    # Fade to the shaft before the next joint. Keep a broad saddle in
    # the middle, between the two longer ends of the nasal rim.
    t = np.clip((.319-y)/.094,0,1)
    fade = t*t*(3-2*t)
    u = (x-2.403)/.086
    u = np.sign(u)*np.clip((abs(u)-.38)/.62,0.,1.)
    r = z/.075
    amplitude = np.where(u>0,.026,.015)
    lift = amplitude*u**2*(3-2*abs(u))*np.exp(-r*r)
    offset = -fade*lift
    dx = -fade*6*amplitude*u*(1-abs(u))*np.exp(-r*r)/(.086*.62)
    dy = 1+lift*6*t*(1-t)/.094
    dz = -2*r*offset/.075
    v[ids,1] += offset
    # Inverse transpose of the displacement Jacobian, including Probe.
    def transform(normal):
        a,b,c = normal.astype(float).T
        q = b/dy
        result = np.column_stack([a-q*dx,q,c-q*dz])
        return result/np.maximum(np.linalg.norm(result,axis=1,keepdims=True),1.e-12)
    rest = n[ids].copy()
    n[ids] = transform(rest)
    for target in p['targets']:
        dn = vec(target['NORMAL'])
        mask = dn[ids].any(1)
        dn[ids[mask]] = (transform(rest+dn[ids])-n[ids])[mask]
    assert np.allclose(np.linalg.norm(n[ids],axis=1),1.,atol=.0001)
    # Replay the subsequent ear edit for the cumulative GLB checks.
    from ear_rim import roll
    return roll(out)


if __name__=='__main__':
    import sys
    for path in sorted(Path(__file__).parent.glob('elephant-lod?.glb')):
        old = subprocess.check_output(['git','show','68d5553:assets/elephant/'+path.name],cwd=path.resolve().parent)
        new = sculpt(old)
        if sys.argv[1:]==['--write']:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert path.read_bytes()==new
        print(path.name,'verified lobe edit')
