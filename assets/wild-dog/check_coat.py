"""Measure directional stretch on the outer thighs of these tightly packed GLBs."""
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
    region = (x > -.54) & (x < -.30) & (y > .348) & (y < .64) & (abs(z) > .108)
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


for lod, (expected, limit) in enumerate([(254, 2.83), (119, 2.90), (46, 3.32)]):
    path = Path(__file__).with_name(f'wild-dog-lod{lod}.glb')
    count, p95 = measure(path)
    print(f'{path.name}  triangles {count}  P95 stretch {p95:.2f}')
    assert count == expected and p95 <= limit
