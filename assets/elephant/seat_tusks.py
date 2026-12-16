"""Seat the rear lip of each socket closer to the cheek in bind space."""
from pathlib import Path
import json
import subprocess
import numpy as np
from crown_uv import read, fade


def normal(data):
    end = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:end])
    a = doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes']['NORMAL']]
    b = doc['bufferViews'][a['bufferView']]
    start = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(data,'<f4',3*a['count'],start).reshape(-1,3)


def shape(points):
    x,y,z = points.T
    # Axis follows the descending root. Fade out before the exposed shaft.
    along = .56*(x-1.86)-.828*(y-1.9)
    rear = fade(.073,-.115,.828*(x-1.86)+.56*(y-1.9))
    blend = fade(-.31,-.159,along)*fade(-.018,-.153,along)
    outside = fade(.29,.425,abs(z))
    return points + blend[:,None]*np.stack([.039*rear,.031*rear,
              -.038*outside*np.sign(z)],axis=1)


def seat(data):
    output = bytearray(data)
    v,uv,_ = read(output)
    n = normal(output)
    u,w = (uv*[1536,1024]).T
    mask = (u>260)&(u<630)&(w>12)&(w<116)
    p = v[mask].astype(float)
    changed = shape(p)
    ids = np.flatnonzero(mask)[(p!=changed).any(1)]
    p = v[ids].astype(float)
    v[ids] = shape(p)
    # Transform smooth normals by the inverse transpose of the local map.
    jac = np.stack([(shape(p+d)-shape(p-d))/.00002 for d in np.eye(3)*.00001],axis=1)
    assert np.linalg.det(jac).min()>.20
    unit = np.linalg.solve(jac,n[ids,:,None])[:,:,0]
    n[ids] = unit/np.linalg.norm(unit,axis=1,keepdims=True)
    return bytes(output)


def previous_socket(path):
    return subprocess.check_output(['git','show','46356ed:assets/elephant/'+path.name],
                                   cwd=path.resolve().parent)


if __name__ == '__main__':
    import sys
    for path in sorted(Path(__file__).parent.glob('elephant-lod?.glb')):
        old = previous_socket(path)
        from tail_swing import swing
        new = swing(seat(old))
        a,uv,f = read(old)
        b,_,_ = read(new)
        changed = (a!=b).any(1)
        _,first,ids = np.unique(a,axis=0,return_index=True,return_inverse=True)
        assert np.array_equal(b,b[first[ids.ravel()]])
        u,w = (uv*[1536,1024]).T
        assert np.all((u[changed]>260)&(u[changed]<359)&(w[changed]<116))
        shaft = (u>350)&(u<630)&(w>12)&(w<116)
        assert np.linalg.norm(b[shaft]-a[shaft],axis=1).max()<.0025
        assert np.allclose(np.linalg.norm(normal(new),axis=1),1.,atol=.0001)
        tri = f[changed[f].any(1)]
        def area(v):
            x,y,z = v[tri].transpose(1,0,2)
            return np.cross(y-x,z-x)
        before,after = area(a),area(b)
        ratio = np.linalg.norm(after,axis=1)/np.linalg.norm(before,axis=1)
        print(path.name,changed.sum(),'area ratios',ratio.min(),ratio.max(),
              'min normal dot',np.min((before*after).sum(1)/np.linalg.norm(before,axis=1)/np.linalg.norm(after,axis=1)))
        assert ((before*after).sum(1)>0).all()
        from shape_lobes import sculpt
        new = sculpt(new)
        if sys.argv[1:]==['--write']:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert path.read_bytes()==new
