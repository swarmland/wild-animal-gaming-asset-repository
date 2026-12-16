"""Fit the coarse outer edges to LOD0 and rotate their normals."""
from pathlib import Path
import json
import subprocess
import numpy as np
from crown_uv import read, fade

def angle(x):
 d=np.diff(x,axis=0)
 d=d/np.linalg.norm(d,axis=1,keepdims=True)
 return np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)))

def fit(coarse, fine, amount):
    # Keep the ear attachment and tips fixed. Fit interior rim vertices
    # by projecting dense samples onto the current polygon each iteration.
    t=np.arange(10)/10
    sample=(fine[:-1,None]*(1-t[:,None])+fine[1:,None]*t[:,None]).reshape(-1,3)
    x=coarse.copy()
    eye=np.eye(len(x))
    for _ in range(16):
        d=np.diff(x,axis=0)
        delta=sample[:,None]-x[:-1]
        u=np.clip((delta*d).sum(2)/(d*d).sum(1),0,1)
        idx=np.linalg.norm(delta-u[:,:,None]*d,axis=2).argmin(1)
        weight=u[np.arange(len(u)),idx,None]
        a=eye[idx]*(1-weight)+eye[idx+1]*weight
        lengths=np.linalg.norm(d,axis=1)
        lap=np.diff(np.diff(eye,axis=0)/lengths[:,None],axis=0)*.24
        b=np.vstack([a,eye*2.4,lap*amount*np.array([.1,.1,.1,.33,1.,.63,.33,.12,.2,.1,.1])[:,None]])
        y=np.vstack([sample,coarse*2.4,np.zeros((len(lap),3))])
        x[1:-1]=np.linalg.lstsq(b[:,1:-1],y-b[:,[0,-1]]@x[[0,-1]],rcond=None)[0]
    return x
def error(x,fine):
    d=np.diff(x,axis=0)
    delta=fine[:,None]-x[:-1]
    u=np.clip((delta*d).sum(2)/(d*d).sum(1),0,1)
    return np.linalg.norm(delta-u[:,:,None]*d,axis=2).min(1)*1000

def refit(data,reference):
    high,atlas,_ = read(reference)
    hu,hw = (atlas*[1536,1024]).T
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
        fine_ids=np.flatnonzero((hu>lo)&(hu<hi)&(hw>127)&(hw<491)).reshape(-1,32)
        fine=high[fine_ids[:,16]].astype(float)
        coarse=v[rings[:,7]].astype(float)
        result=fit(coarse,fine,1.5)
        # Fade the displacement inward around the cross-section. Both
        # faces receive identical offsets to preserve ear thickness.
        assert n==14
        amount=fade(1.,6.8,np.minimum(np.arange(n),n-np.arange(n)))
        delta=(result-coarse)[:,None,:]*amount[None,:,None]
        target=base+delta.reshape(-1,3)
        samples=(fine[:-1,None]+np.arange(10)[None,:,None]*.1*np.diff(fine,axis=0)[:,None]).reshape(-1,3)
        def metrics(points):
            mm=error(points,samples)
            return np.array([angle(points).max(),np.mean(mm**2)**.5,mm.max()])
        print(lo,'peak angle, RMS and peak distance in mm',metrics(coarse).round(2),metrics(result).round(2))
        assert np.all(metrics(result)<metrics(coarse))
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
    folder=Path(__file__).resolve().parent
    path=folder/'elephant-lod2.glb'
    old=subprocess.check_output(['git','show','eaf8f41:assets/elephant/'+path.name],cwd=folder)
    new=refit(old,(folder/'elephant-lod0.glb').read_bytes())
    if sys.argv[1:]==['--write']:
        assert path.read_bytes() in (old,new)
        path.write_bytes(new)
    assert path.read_bytes()==new
