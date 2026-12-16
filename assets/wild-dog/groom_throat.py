"""Recline and taper the modeled throat hairs, retaining their skin attachment."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from check_hock import Leg


def groom(data, level):
    count = (550, 150, 0)[level]
    if not count:
        return data
    mesh = Leg(data)
    head = np.flatnonzero(np.isclose(mesh.uv*2048, [768,1056], atol=.002).all(1))[0]
    locks = np.arange(head-4*count,head).reshape(-1,4)
    bases, tips = locks[:,:3], locks[:,3]
    assert np.array_equal(mesh.faces[(mesh.faces>=locks.min()).all(1)&
                                     (mesh.faces<head).all(1)][::4],locks[:,[0,2,1]])
    centers = mesh.v[bases].mean(1)
    normal = mesh.n[bases[:,0]]
    shaft = mesh.v[tips]-centers
    depth = (shaft*normal).sum(1,keepdims=True)
    assert depth.min()>.007
    # The roots lie 2.6 mm inside the skin. Keep that portion, and
    # vary exposed length together in small groups along the neckline.
    wave = np.sin(158*centers[:,0:1]+63*centers[:,2:3])
    lift = .0026 + (depth-.0026)*(.34+.07*wave)
    rake = .68 + .08*wave
    # Five roots fold under a neighboring triangle during Trot or Listen.
    # Keep those shafts at their original reach to stay above the moving skin.
    if level==0:
        fold = [184,297,298,540,541]
        rake[fold] = 1.
        lift[fold] = depth[fold]
    mesh.v[tips] = centers + rake*(shaft-normal*depth) + normal*lift
    mesh.v[bases] = centers[:,None]+.72*(mesh.v[bases]-centers[:,None])
    for delta in mesh.morph:
        assert not delta[bases].any()
        delta[tips] *= lift/depth
    return data


def before_groom(path, data):
    original = subprocess.check_output(['git','show','a8362fd:assets/wild-dog/'+path.name],
                                       cwd=path.resolve().parent)
    from brush_rake import before_rake
    assert groom(bytearray(original),int(path.stem[-1]))==before_rake(path,data)
    return original


if __name__=='__main__':
    for path in sorted(Path(__file__).parent.glob('wild-dog-lod?.glb')):
        if sys.argv[1:]==['--write']:
            original = subprocess.check_output(['git','show','a8362fd:assets/wild-dog/'+path.name],
                                               cwd=path.resolve().parent)
            new = groom(bytearray(original),int(path.stem[-1]))
            from brush_rake import rake
            new=rake(new,int(path.stem[-1]))
            assert path.read_bytes() in (original,new)
            if new!=original:
                path.write_bytes(new)
        before_groom(path,path.read_bytes())
        print(path.name,'verified throat groom')
