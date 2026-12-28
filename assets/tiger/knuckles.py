"""Add volume above the footprint while preserving the load displacements."""
from stalk_pitch import finish
from hock_flex import Leg, Path, np, subprocess, json


def raise_pad(data):
    m = Leg(data)
    y = m.v[:,1].astype(float)
    ids = np.flatnonzero((y>.006)&(y<.102))
    assert all(m.names[i].endswith("foot") for i in np.unique(m.j[ids,0]))
    # A smooth arch with zero slope where it joins the sole and the wrist.
    angle = (y[ids]-.006)*np.pi/.096
    height = np.where(m.v[ids,0]>0,.013,.011)
    m.v[ids,1] += height*np.sin(angle)**2
    stretch = 1+height*np.pi/.096*np.sin(2*angle)

    def map_normal(v):
        n = v.astype(float)
        n[:,1] /= stretch
        return n/np.maximum(1.e-12,np.linalg.norm(n,axis=1,keepdims=True))

    # Carry the inverse transpose through loaded normals as well as rest.
    end = 20+int.from_bytes(data[12:16],"little")
    g = json.loads(data[20:end])
    rest = m.n[ids].copy()
    revised = map_normal(rest).astype('f4')
    for t in g["meshes"][0]["primitives"][0]["targets"]:
        a = g['accessors'][t['NORMAL']]
        b = g['bufferViews'][a['bufferView']]
        offset = end+8+b.get('byteOffset',0)+a.get('byteOffset',0)
        d = np.frombuffer(data,'<f4',3*a['count'],offset).reshape(-1,3)
        active = d[ids].any(1)
        d[ids[active]] = (map_normal(rest+d[ids])-revised)[active]
    m.n[ids] = revised
    return data


if __name__=='__main__':
    for level in range(3):
        p = Path(__file__).with_name(f'tiger-lod{level}.glb')
        old = subprocess.check_output(['git','show','6829e61:assets/tiger/'+p.name],cwd=p.resolve().parent)
        a,b = Leg(old),Leg(p.read_bytes())
        from round_naris import round_wing
        assert finish(round_wing(raise_pad(bytearray(old)),level),level)==b.data
        f = a.faces[(a.v[a.faces,1]<.102).any(1)]
        def areas(v):
            q,r,s = v[f].transpose(1,0,2)
            return np.cross(r-q,s-q)
        minimum = 1.
        for w in np.linspace(0,1,21):
            d = w*sum(a.shapes)
            before,after = areas(a.v+d),areas(b.v+d)
            minimum = min(minimum,((before*after).sum(1)/(before**2).sum(1)).min())
        assert minimum>.4
        assert np.array_equal(a.v[a.v[:,1]<=.006],b.v[a.v[:,1]<=.006])
        print(level, 'minimum projected area ratio',minimum,'peak rise mm',np.max(b.v-a.v)*1000)
