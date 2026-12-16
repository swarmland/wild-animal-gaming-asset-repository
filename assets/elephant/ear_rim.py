"""Turn the curled upper cap toward the skull without changing the joints."""
from pathlib import Path
import json
import subprocess
import numpy as np
from crown_uv import read, fade


def reshape(v):
    x,y,z = v.T
    high = fade(2.94,3.11,y)
    cap = high*fade(.86,.49,abs(z))*fade(1.49,1.17,x)
    # Draw the end of the rolled lip forward and down toward the temple.
    return v + np.column_stack([.082*cap, -.037*cap, -.074*np.sign(z)*cap])


def roll(data):
    out = bytearray(data)
    v,uv,f = read(out)
    end = 20+int.from_bytes(data[12:16],'little')
    g = json.loads(data[20:end])
    p = g['meshes'][0]['primitives'][0]
    def vec(i):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and 'byteStride' not in b
        offset = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(out,'<f4',3*a['count'],offset).reshape(-1,3)
    u,w = (uv*[1536,1024]).T
    normal = vec(p['attributes']['NORMAL'])
    for lo,hi in [(1007,1198),(1355,1535)]:
        ids = np.flatnonzero((u>lo)&(u<hi)&(w>127)&(w<491))
        n = {1184:32,550:22,182:14}[len(ids)]
        rings = ids.reshape(-1,n)
        # Both sides of each cross section travel together. The light
        # transmission lookup uses the distance between paired vertices.
        base = v[ids].astype(float)
        center = (base + v[rings[:,(-np.arange(n))%n].ravel()])*.5
        target = base + (reshape(center)-center)
        faces = f[np.isin(f,ids).all(1)].astype(int)-ids.min()
        assert np.array_equal(ids,np.arange(ids.min(),ids.max()+1))
        def area_normals(points):
            a,b,c = points[faces].transpose(1,0,2)
            cross = np.cross(b-a,c-a)
            total = np.zeros_like(points)
            for column in faces.T:
                np.add.at(total,column,cross)
            return total/np.linalg.norm(total,axis=1,keepdims=True)
        # Rotate the original shading normals with the local tangent plane.
        a,b = area_normals(base),area_normals(target)
        axis = np.cross(a,b)
        cos = (a*b).sum(1,keepdims=True)
        assert cos.min()>.3
        def rotate(d):
            cross = np.cross(axis,d)
            return d+cross+np.cross(axis,cross)/(1+cos)
        normal[ids] = rotate(normal[ids])
        for morph in p['targets']:
            assert not vec(morph['POSITION'])[ids].any()
            dn = vec(morph['NORMAL'])
            dn[ids] = rotate(dn[ids])
        v[ids] = target
    return bytes(out)


if __name__=='__main__':
    import sys
    for path in sorted(Path(__file__).parent.glob('elephant-lod?.glb')):
        old = subprocess.check_output(['git','show','bcbd5d7:assets/elephant/'+path.name],cwd=path.resolve().parent)
        new = roll(old)
        if path.name=='elephant-lod2.glb':
            from fit_pinna import refit
            new = refit(new,path.with_name('elephant-lod0.glb').read_bytes())
        if sys.argv[1:]==['--write']:
            assert path.read_bytes() in (old,new)
            path.write_bytes(new)
        assert path.read_bytes()==new
        print(path.name,'verified upper ear edit')
