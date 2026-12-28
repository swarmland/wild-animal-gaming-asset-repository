"""Animate the soft tissue above four rigid tiger soles."""
import numpy as np

def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def targets(points,normals):
    for label,base,side in [('ForeNear',.82,1),('ForeFar',.82,-1),
                            ('HindNear',-1.03,1),('HindFar',-1.03,-1)]:
        def pad(p):
            x,y,z=p.T
            dx=x-.53*(base+.117)
            dz=z-.53*.29*side
            # Anchor the lowest 6 mm. Widen the pads below the wrist, with
            # more give in the digits and a smooth return to the lower leg.
            mask=ease((y-.006)/.021)*(1-ease((y-.058)/.078))
            mask*=1-ease((np.abs(dx)-.14)/.042)
            mask*=1-ease((np.abs(dz)-.094)/.04)
            toes=ease((dx+.04)/.13)
            return np.column_stack((dx*.038*mask,
                -(.0058+.002*toes)*mask*ease((y-.012)/.039),
                dz*(.062+.049*toes)*mask))
        delta=pad(points)
        jac=np.eye(3)+np.stack([(pad(points+e)-pad(points-e))/.0002
                               for e in np.eye(3)*.0001],axis=2)
        bent=np.linalg.solve(jac.transpose(0,2,1),normals[:,:,None])[:,:,0]
        bent/=np.linalg.norm(bent,axis=1)[:,None]
        yield 'Load'+label,delta,bent-normals

def curves(phase,rest):
    for i,offset in enumerate([0.,.5,.25,.75]):
        t=(phase+offset)%1.
        if rest:
            # Shift pressure between diagonally opposed pairs at rest.
            load=.53+(.085 if i in (0,3) else -.085)*np.sin(2*np.pi*phase)
        else:
            load=ease((t-.006)/.118)*(1-ease((t-.56)/.154))
            load*=.86+.14*np.sin(np.pi*t/.72)**2
        load[-1]=load[0]
        yield load
