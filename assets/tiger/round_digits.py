"""Rebuild the upper toe profiles and their loaded shading in place."""
import json
import numpy as np


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def profile_normals(x):
    # Tangents along the rings and bisectors along the curved profile.
    around = np.roll(x,-1,axis=1) - np.roll(x,1,axis=1)
    side = unit(np.diff(x,axis=0))
    up = np.empty_like(x)
    up[1:-1] = side[:-1] + side[1:]
    up[0] = side[0]
    up[-1] = side[-1]
    n = unit(np.cross(up,around))
    n[-1] = unit(.25*n[-1] + [0.,.75,0.])
    return n


def shape(data,lod):
    end = 20 + int.from_bytes(data[12:16],'little')
    doc = json.loads(data[20:end])
    mesh = doc['meshes'][0]
    p = mesh['primitives'][0]
    def array(key,width):
        i = p['attributes'][key] if isinstance(key,str) else key
        a = doc['accessors'][i]
        view = doc['bufferViews'][a['bufferView']]
        offset = end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
        dtype = {5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
        return np.frombuffer(data,dtype,a['count']*width,offset).reshape(-1,width)
    pos = array('POSITION',3)
    normal = array('NORMAL',3)
    color = array('COLOR_0',4)
    joint = array('JOINTS_0',4)
    names = [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    n = [11,8,5][lod]
    theta = np.arange(n)*(2*np.pi/n)
    c,s = np.cos(theta),np.sin(theta)
    for limb in ['fore','hind']:
        scale = 1. if limb=='fore' else .97
        for sign in [-1,1]:
            bone = names.index(f'{limb}{sign}foot')
            ids = np.flatnonzero((joint[:,0]==bone)&(pos[:,1]<.115))
            groups = np.split(ids,np.where(np.diff(ids)>1)[0]+1)
            digits, = [g for g in groups if len(g)==20*n]
            tag = 'Load'+limb.title()+('Near' if sign<0 else 'Far')
            target = p['targets'][mesh['extras']['targetNames'].index(tag)]
            dp = array(target['POSITION'],3)
            dn = array(target['NORMAL'],3)
            for k,r in enumerate(digits.reshape(4,5,n)):
                x = pos[r].astype(float)
                assert np.allclose(x[:,0,1],x[:,:,1].mean(1))
                assert (x[1,0,0] > x[1,2,0]) and x[1,1,2]>x[1,0,2]
                # Set the front and back of each arc separately. A higher
                # crown rounds into the wrist without moving the sole.
                outer = k in (0,3)
                front = np.array([0.,-3.6,1.3,5.6,2.5])
                back = np.array([0.,0.,0.,0.,0.])
                shift = back[:,None]+(front-back)[:,None]*(1.+c)*.5
                x[:,:,0] += shift*scale*.001
                rise = np.array([0.,1.,1.8,2.3,0.])
                x[:,:,1] += rise[:,None]*scale*.001*(.88 if outer else 1.)*(.8+.2*c)
                x[:,:,2] += np.array([0.,-.8,.5,1.4,.3])[:,None]*s*scale*.001
                pos[r[1:]] = x[1:]
                rest = profile_normals(x)
                load = profile_normals(x+dp[r])
                # Blend the toe normal into the sloping dorsal surface.
                root = np.array([0.,0.,.10,.56,.88])[:,None,None]
                dorsal = unit(np.broadcast_to([.41,.91,0.],rest.shape))
                rest = unit(rest*(1.-root)+dorsal*root)
                load = unit(load*(1.-root)+dorsal*root)
                normal[r[1:]] = rest[1:]
                dn[r[1:]] = (load-rest)[1:]
                # Darken the short fur in the grooves between adjacent toes.
                inside = ((k>0)&(s*sign>0))|((k<3)&(s*sign<0))
                fade = np.array([0.,.21,.21,.06,0.])[:,None]
                tint = 1.-fade*(.18+.82*inside*s*s)
                base = color[r,:3].astype(float)
                blend = np.array([0.,0.,.05,.55,.85])[:,None,None]
                color[r,:3] = np.rint(((1.-blend)*base+blend*222.)*tint[:,:,None])
