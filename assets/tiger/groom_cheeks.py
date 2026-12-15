"""Reproduce the cheek edit on a bytearray of the tiger after the Stalk edit."""
import json
import numpy as np


def groom(data, lod):
    end = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:end])
    mesh = doc['meshes'][0]
    prim = mesh['primitives'][0]

    def array(idx, width=3, dtype='<f4'):
        a = doc['accessors'][idx]
        view = doc['bufferViews'][a['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(data, dtype, a['count']*width, offset).reshape(-1, width)

    attrs = prim['attributes']
    pos = array(attrs['POSITION'])
    normals = array(attrs['NORMAL'])
    u, w = array(attrs['TEXCOORD_0'], 2).T * 2048
    x, y, z = pos.T
    cheek = (w>1055)&(w<2017)&(u>=26)&(u<=1510)&(x>.7)&(y<1.18)&(abs(z)>.09)
    same = (abs(np.diff(normals,axis=0)).sum(1)<1e-6)
    roots = np.where(same[:-2]&same[1:-1]&same[2:]&cheek[:-3])[0]
    assert len(roots) == [700, 200, 0][lod]
    if not len(roots):
        return roots
    assert np.diff(roots).min() >= 4
    bases = roots[:,None]+np.arange(3)
    tips = roots+3
    center = pos[bases].mean(1)
    axis = pos[tips]-center
    assert (axis[:,1]<0).all()
    # Leave the base embedded, taper the cross-section and rake the tips back.
    width = np.linalg.norm(pos[roots]-center,axis=1)*.56
    axis[:,0] += .77*axis[:,1]
    axis *= [.44,.39,.54]
    # A tangential base can invert as the tip sways. Set the base plane
    # perpendicular to the new shaft with outward winding on all four faces.
    direction = axis/np.linalg.norm(axis,axis=1)[:,None]
    across = np.cross(direction, [0.,0.,1.])
    across /= np.linalg.norm(across,axis=1)[:,None]
    up = np.cross(direction,across)
    for i in range(3):
        angle = 2*np.pi*i/3
        pos[roots+i] = center+width[:,None]*(np.cos(angle)*across+np.sin(angle)*up)
    pos[tips] = center+axis
    for name, target in zip(mesh['extras']['targetNames'], prim['targets']):
        if name.startswith(('Turn','Bob')):
            delta = array(target['POSITION'])
            force = np.array([0.,0.,1.]) if name.startswith('Turn') else np.array([0.,1.,0.])
            tangent = force-direction*(direction@force)[:,None]
            sign = -1 if name.endswith('Negative') else 1
            delta[tips] = sign*.145*np.linalg.norm(axis,axis=1)[:,None]*tangent
            assert np.linalg.norm(delta[tips],axis=1).max() < .006
    ids = roots[:,None]+np.arange(4)
    color = array(attrs['COLOR_0'],4,'u1')
    color[ids,:3] = np.maximum(color[ids,:3], np.array([170,174,181],dtype='u1'))
    print(lod,len(roots),'tufts, maximum mm',1000*np.linalg.norm(axis,axis=1).max())
    return roots
