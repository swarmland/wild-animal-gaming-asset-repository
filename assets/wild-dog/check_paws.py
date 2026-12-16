"""Verify paw geometry and clearance using sample_throat.gd output."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys, json
import numpy as np
directory = Path(sys.argv[sys.argv.index('--') + 1])
for path in sorted(Path(__file__).parent.glob('wild-dog-lod?.glb')):
    d = path.read_bytes()
    end = 20 + int.from_bytes(d[12:16], 'little')
    g = json.loads(d[20:end])

    def arr(i, k):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        return np.frombuffer(d, {5121: 'u1', 5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'] * k, end + 8 + b.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    p = g['meshes'][0]['primitives'][0]
    v = arr(p['attributes']['POSITION'], 3)
    uv = arr(p['attributes']['TEXCOORD_0'], 2)
    f = arr(p['indices'], 1).reshape(-1, 3)
    j = arr(p['attributes']['JOINTS_0'], 4)
    w = arr(p['attributes']['WEIGHTS_0'], 4)
    names = [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]

    lod = int(path.stem[-1])
    x, y = (uv*2048).T
    toe = (x>1010)&(x<1110)&(y>330)&(y<440)&(v[:,1]<.06)
    toe |= (x<448)&(y>734)&(y<960)&(v[:,1]<.005)
    claw = (x>1135)&(x<1210)&(y>330)&(y<410)&(v[:,1]<.06)
    # Atlas splits duplicate vertices, and the index buffer interleaves toes.
    import types
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from toe_fit import components
    model=types.SimpleNamespace(v=v,uv=uv,j=j,faces=f)
    digits=components(model)
    nails=components(model,True)
    assert len(digits)==len(nails)==16
    assert all(len(t)==[78,54,36][lod] for t in digits)
    assert all(len(t)==[32,26,8][lod] for t in nails)
    palm = f[~(toe|claw)[f].any(1)&(v[f,1].max(1)<.12)]
    def tree(tris):
        return BVHTree.FromPolygons(v.tolist(), tris.tolist(), all_triangles=True)
    base = tree(palm)
    ids = np.unique(v,axis=0,return_inverse=True)[1].flatten()
    paws = [names.index(n) for n in ('fore-1foot','fore1foot','hind-1foot','hind1foot')]
    # The two new morphs act in foot space. Keep contact vertices rigid.
    assert np.all(w[toe|claw,0]==1)
    assert g['meshes'][0]['extras']['targetNames'][-2:]==['LoadDiagonal1','LoadDiagonal2']
    delta=np.stack([arr(t['POSITION'],3) for t in p['targets']])
    assert not delta[:-2,toe|claw].any() and not delta[:,v[:,1]<=.006].any()
    counts = {k:0 for k in paws}
    for i,(digit,nail) in enumerate(zip(digits,nails)):
        bones = np.unique(j[np.concatenate([digit,nail]),0])
        assert len(bones)==1
        counts[bones[0]]+=1
        pad, tip = tree(digit), tree(nail)
        assert pad.overlap(base), ('floating toe',i)
        assert pad.overlap(tip), ('floating claw',i)
        assert not base.overlap(tip), ('claw intersects palm',i)
        for shell,tris in [(pad,digit),(tip,nail)]:
            assert not any(a<b and not set(ids[tris[a]]).intersection(ids[tris[b]]) for a,b in shell.overlap(shell))
    assert set(counts.values())=={4}
    import hashlib
    with (directory/(path.stem+'.paws')).open('rb') as stream:
        assert stream.readline().strip().decode()==hashlib.sha256(d).hexdigest()
        samples=np.fromfile(stream,'<f4').reshape(800,-1)
        poses=samples[:,len(delta):].reshape(800,len(names),4,3)
        loads=samples[:,len(delta)-2:len(delta)]
    assert np.allclose(loads[400:],.44)
    assert np.allclose(loads[:400,0],np.roll(loads[:400,1],200),atol=.00001)
    assert loads[:400,0].argmax() in range(86,91)
    assert loads[:400,0].max()>.999 and loads[180:400,0].max()<.0001
    for foot in paws:
        band=(j[:,0]==foot)&(v[:,1]<.06)
        diagonal=int(names[foot] in ['fore1foot','hind-1foot'])
        assert not delta[-1-diagonal,band].any()
        change=delta[-2+diagonal,band]
        spread=np.ptp((v[band]+change)[:,2])-np.ptp(v[band,2])
        print(names[foot],'spread and compression mm',spread*1000,-change[:,1].min()*1000)
        assert .002<spread<.009 and .0027<-change[:,1].min()<.004
    selected = f[(v[f,1]<.12).all(1)]
    def cross(pos):
        a,b,c=pos[selected].transpose(1,0,2)
        return np.cross(b-a,c-a)
    rest=cross(v)
    for load in np.linspace(0,1,21):
        posed=v+load*(delta[-2]+delta[-1])
        assert ((cross(posed)*rest).sum(1)>.54*(rest**2).sum(1)).all()
        def loaded(tris):
            return BVHTree.FromPolygons(posed.tolist(),tris.tolist(),all_triangles=True)
        main=loaded(palm)
        for digit,nail in zip(digits,nails):
            pad,tip=loaded(digit),loaded(nail)
            assert pad.overlap(main) and pad.overlap(tip) and not main.overlap(tip)
            for shell,tris in [(pad,digit),(tip,nail)]:
                assert not any(a<b and not set(ids[tris[a]]).intersection(ids[tris[b]]) for a,b in shell.overlap(shell))
    def points(mask):
        matrices=poses[:,j[mask,0]]
        pos=v[mask]+np.einsum('ti,ijk->tjk',loads,delta[-2:,mask])
        return np.einsum('tij,tijk->tik',pos,matrices[:,:,:3,:])+matrices[:,:,3,:]
    tips = points(claw)
    assert np.isfinite(tips).all()
    clearance=tips[:,:,1].min()
    low=(v[:,1]<.06)&(w[:,0]==1)
    bounds=[points(low&(j[:,0]==k))[:,:,0] for k in paws]
    gap=min((bounds[i].min(1)-bounds[i+2].max(1)).min() for i in [0,1])
    print(path.name, '16 attached claws, min floor clearance mm',clearance*1000,'same-side gap mm',gap*1000)
    assert clearance>.002 and gap>.005
    for foot in paws:
        sole=points(low&(j[:,0]==foot))[:,:,1].min(1)
        assert sole.min()>=0 and sole[400:].max()<.002
    for k,nail in enumerate(nails):
        points_at_tip=v[np.unique(nail)]
        # A visible end must project beyond the front of the digit.
        assert points_at_tip[:,0].max()-v[digits[k],0].max()>.006
