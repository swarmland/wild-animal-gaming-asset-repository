"""Verify the elephant crown UVs and the localized change in hide detail."""
from pathlib import Path
from crown_uv import before_crown, read, replace_color
import subprocess
import numpy as np


def pixels(data):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i','pipe:0',
        '-pix_fmt','rgb24','-f','rawvideo','-'],input=replace_color(data))
    return np.frombuffer(raw,'u1').reshape(1024,1536,3)


for path in sorted(Path(__file__).parent.glob('elephant-lod?.glb')):
    new = path.read_bytes()
    old = before_crown(path,new)
    v,a,f = read(old)
    _,b,_ = read(new)
    changed = (a!=b).any(1)
    _,idx,counts = np.unique(v,axis=0,return_inverse=True,return_counts=True)
    assert (counts[idx.ravel()[changed]]==1).all()
    assert np.isfinite(b).all() and b.min()>=0 and b.max()<=1
    x,y,z = v.T
    assert ((x[changed]>1.38)&(y[changed]>2.1)&(abs(z[changed])<.49)).all()
    tri = f[changed[f].any(1)]
    def edges(uv):
        corner = uv[tri]*[1536,1024]
        return corner[:,1:]-corner[:,:1]
    change = np.linalg.solve(edges(a),edges(b))
    scales = np.linalg.svd(change,compute_uv=False)
    assert np.linalg.det(change).min()>.6
    assert scales.min()>.62 and scales.max()<1.39
    u,w = (a*[1536,1024]).T
    # Sample paired left and right vertices of the formerly mirrored chart.
    crown = (u>890)&(u<1108)&(w>610)&(w<710)&(y>2.8)
    pairs = []
    for i in np.flatnonzero(crown&(z>0)):
        j = np.flatnonzero(crown&(z<0)&(abs(u-u[i])<.001)&(abs(w-w[i])<.001))
        if len(j)==1:
            pairs.append((i,j[0]))
    left,right = np.array(pairs).T
    shift = np.linalg.norm((b[left]-b[right])*[1536,1024],axis=1)
    assert np.median(shift)>3
    print(path.name,changed.sum(),'UVs, scale range',scales.min(),scales.max(),
          len(left),'pairs, median separation in texels',np.median(shift))
    prev,now = pixels(old),pixels(new)
    rows,cols = np.where((prev!=now).any(2))
    assert rows.min()>670 and rows.max()<=708 and cols.min()>=302 and cols.max()<=464
    def detail(image):
        return np.abs(np.diff(image[671:685,338:428].astype(float),axis=0)).mean()
    print(len(rows),'texels, mean absolute RGB step between rows',detail(prev),detail(now))
    assert detail(prev)<1 and 2<detail(now)<6
