"""Test the bind-space nail coordinate fit against the actual loft vertices."""
from pathlib import Path
import numpy as np
from crown_uv import read


def arch(points):
    x,y,z = points.T
    fore = x>0
    origin = np.where(fore,.97,-1.21)+.046-.105*y
    angle = np.arctan2((abs(z)-.50)/.95,x-origin)
    theta = np.where(fore,np.where(abs(angle)<.615,.31,.92),
                     np.where(abs(angle)<.37,0.,.74))*np.where(angle<0,-1,1)
    lateral = (angle-theta)/(.252-.026*abs(theta))
    height = y-.080+.0035*abs(theta)
    b = (height-.003*lateral*np.sin(3*theta))/(.049-.0035*abs(theta))
    a = (lateral-.045*b*theta)/np.maximum(.72,1-.09*b)
    b = (height-.003*a*np.sin(3*theta))/(.049-.0035*abs(theta))
    return np.sqrt(abs(a)**2.5+abs(b)**np.where(b>0,2.56,3.51))


for lod,(rings,n,lip) in enumerate([(7,22,4),(5,16,3),(4,10,2)]):
    path = Path(__file__).with_name(f'elephant-lod{lod}.glb')
    v,uv,faces = read(path.read_bytes())
    u,w = (uv*[1536,1024]).T
    nails = v[(u>1065)&(u<1276)&(w<99)].astype(float)
    radii = arch(nails).reshape(14,rings,n)
    error = abs(radii[:,lip]-1)
    print(path.name,'inner ring max',radii[:,0].max(),'lip error median/max',
          np.median(error),error.max())
    assert radii[:,0].max()<.55 and error.max()<.15
