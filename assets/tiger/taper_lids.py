"""Reproduce the tiger lid taper in place after the cheek edit."""
import json
import numpy as np


def taper(data, lod):
    end = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:end])
    p = doc['meshes'][0]['primitives'][0]

    def array(key, size=3, dtype='<f4'):
        a = doc['accessors'][key]
        view = doc['bufferViews'][a['bufferView']]
        offset = end + 8 + view.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(data, dtype, a['count']*size, offset).reshape(-1,size)

    attrs = p['attributes']
    pos = array(attrs['POSITION'])
    blink = array(p['targets'][0]['POSITION'])
    faces = array(p['indices'], 1, '<u2').reshape(-1,3)
    u,w = array(attrs['TEXCOORD_0'], 2).T * 2048
    lid = (u>24)&(u<196)&(w>=138)&(w<168)
    lid &= np.arange(len(pos))<=np.flatnonzero(lid)[[828,540,468][lod]-1]
    hairs = np.flatnonzero((u<16)&(w>139)&(w<160)).reshape(-1,7)
    row = np.zeros(len(pos),int)
    row[lid] = np.arange(lid.sum())%9
    radius = abs(abs(pos[:,2])-.084)/.021
    outer = abs(pos[:,2])>.084
    # Keep the corneal opening and crease anchored. Ease the free edge
    # back toward the socket and bury the short extension beyond each corner.
    t = np.clip((radius-.69)/.245,0,1)
    falloff = t*t*(3-2*t)*lid
    shape = np.array([0,.09,.36,-.22,-1.35,-1.35,0,0,0])[row]
    offset = shape*falloff*(radius<1.)*np.where(outer,1.,.68)
    offset -= lid*(radius>1.)*(radius<1.32)*np.array([0,0,.28,1.6,2.85,2.85,.4,0,0])[row]
    offset *= .001
    shell = faces[lid[faces].all(1)]
    panel = shell[(row[shell]<=4).all(1)&(np.ptp(row[shell],axis=1)==1)]
    # Transfer the triangle's displacement to the entire hair without
    # changing the blink trajectory or bending the root.
    for top in (True,False):
        triangles = panel[(blink[panel,1].mean(1)<0)==top]
        yz = pos[triangles,1:].astype(float)
        inv = np.linalg.inv(yz[:,1:]-yz[:,:1])
        for strand in hairs[(blink[hairs[:,0],1]<0)==top]:
            root = pos[strand[:3],1:].astype(float).mean(0)
            uv = np.einsum('ni,nij->nj',root-yz[:,0],inv)
            bary = np.c_[1-uv.sum(1),uv]
            k = bary.min(1).argmax()
            assert bary[k].min()>-.001
            offset[strand] = offset[triangles[k]]@bary[k]

    def areas(vertices, tri):
        a,b,c = vertices[tri].astype(float).transpose(1,0,2)
        return np.cross(b-a,c-a)

    def normals(vertices):
        n = areas(vertices,shell)
        n /= np.linalg.norm(n,axis=1)[:,None]
        result = np.zeros_like(vertices)
        for i in range(3):
            np.add.at(result,shell[:,i],n)
        return result/np.maximum(1e-9,np.linalg.norm(result,axis=1)[:,None])

    before = pos.copy()
    pos[:,0] += offset
    mask = lid & (row<=4) & (radius>.55)
    n = array(attrs['NORMAL'])
    dn = array(p['targets'][0]['NORMAL'])
    n[mask] = normals(pos)[mask]
    dn[mask] = normals(pos+blink)[mask]-n[mask]
    ratios = []
    for amount in np.linspace(0,1,101):
        old = areas(before+amount*blink,panel)
        new = areas(pos+amount*blink,panel)
        ratios.append((old*new).sum(1)/(old*old).sum(1))
    print(lod,len(panel),'lid triangles, projected area range',np.min(ratios),np.max(ratios))
    assert len(panel)==[704,448,384][lod] and np.min(ratios)>.4 and np.max(ratios)<1.6
