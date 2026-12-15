"""Check the lower trunk UV cut in the three exported elephant meshes."""
from pathlib import Path
import json
import subprocess
import numpy as np

for path in sorted(Path(__file__).parent.glob("elephant-lod?.glb")):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    g = json.loads(data[20:end])
    attrs = g["meshes"][0]["primitives"][0]["attributes"]

    def buffer(index):
        view = g["bufferViews"][index]
        start = end + 8 + view.get("byteOffset", 0)
        return data[start:start+view["byteLength"]]

    def attribute(name):
        acc = g["accessors"][attrs[name]]
        dtype = {5121:"u1", 5126:"<f4"}[acc["componentType"]]
        return np.frombuffer(buffer(acc["bufferView"]), dtype).reshape(acc["count"], -1)

    uv = attribute("TEXCOORD_0").astype(float)
    x,y = (uv*[1536,1024]).T
    def column(u):
        ids = np.flatnonzero((abs(x-u)<.001)&(y>=599.9)&(y<951))
        return ids[np.argsort(y[ids])]
    a,b = column(1378),column(1522)
    print(path.name, len(a),len(b),"seam vertices")
    assert len(a) == len(b) == [73,41,17][int(path.stem[-1])]
    for key in ("POSITION","NORMAL","WEIGHTS_0","JOINTS_0","COLOR_0"):
        arr = attribute(key)
        assert np.array_equal(arr[a],arr[b]), key
    assert np.array_equal(y[a], y[b])
    for index,img in enumerate(g["images"]):
        raw = subprocess.check_output(["ffmpeg","-v","error","-i","pipe:0",
            "-pix_fmt","rgb24","-f","rawvideo","-"], input=buffer(img["bufferView"]))
        pixels = np.frombuffer(raw,"u1").reshape(1024,-1,3)
        width = pixels.shape[1]
        left = round(1378*width/1536)
        right = left+144*width//1536
        assert np.array_equal(pixels[599:952,left-4:left+4],pixels[599:952,right-4:right+4])
        if index==0:
            # Fraction of vertical brightness variation shared across the circumference.
            patch = pixels[640:927,1378:1522].mean(2)
            patch -= patch.mean(axis=0)
            ratio = patch.mean(axis=1).std()/patch.std()
            print("Row / total deviation", round(ratio,4), "total", round(patch.std(),2))

            assert 14 < patch.std() < 20 and ratio < .38
