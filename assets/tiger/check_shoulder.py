"""Measure directional stretch on the outer shoulders of these tightly packed GLBs."""
import json
from pathlib import Path
import numpy as np


def measure(path):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], 'little')
    doc = json.loads(data[20:end])

    def read(index, width):
        accessor = doc['accessors'][index]
        view = doc['bufferViews'][accessor['bufferView']]
        assert 'byteStride' not in view
        start = end + 8 + view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4'}[accessor['componentType']]
        return np.frombuffer(data, dtype, width * accessor['count'], start).reshape(-1, width)

    mesh = doc['meshes'][0]['primitives'][0]
    faces = read(mesh['indices'], 1).reshape(-1, 3)
    triangles = read(mesh['attributes']['POSITION'], 3)[faces]
    uv = read(mesh['attributes']['TEXCOORD_0'], 2)[faces]
    x, y, z = triangles.mean(axis=1).T
    u,w=(uv.mean(1)*2048).T
    region = (x > .17) & (x < .59) & (y > .345) & (y < .97) & (abs(z) > .115) & (((u < 1536) & (w < 500)) | ((u >= 1171) & (u <= 1514) & (w >= 527) & (w <= 671)))
    # Give each triangle a local plane with its first edge along the x axis.
    a, b = (triangles[region, 1:] - triangles[region, :1]).transpose(1, 0, 2)
    length = np.linalg.norm(a, axis=1)
    base = (a * b).sum(axis=1) / length
    height = np.linalg.norm(np.cross(a, b), axis=1) / length
    plane = np.stack([length, np.zeros_like(length), base, height], axis=1).reshape(-1, 2, 2)
    gradient = np.linalg.solve(plane, uv[region, 1:] - uv[region, :1])
    scales = np.linalg.svd(gradient, compute_uv=False)
    ratio = scales[:, 0] / scales[:, 1]
    return len(ratio), np.percentile(ratio, 95)


for lod, (count, limit) in enumerate([(721,4.53),(340,3.38),(128,5.43)]):
    file=Path(__file__).with_name(f'tiger-lod{lod}.glb')
    n, value=measure(file)
    print(file.name, n, 'shoulder triangles, P95 stretch', round(float(value), 3))
    assert n==count and value<=limit
