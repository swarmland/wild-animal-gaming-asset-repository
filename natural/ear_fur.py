"""Short, tapered guard hairs rooted in the outer pinna triangles."""
import numpy as np

def groom(m):
    rng=np.random.default_rng(5123)
    for (lo,hi),_,_ in m.ear_strips:
        f=np.array([t for t in m.faces if min(t)>=lo and max(t)<hi])
        points=np.array(m.p)[f]
        tex=np.array(m.uv)[f]*[1536,1024]
        center=points.mean(axis=1)
        a,b,c=points.transpose(1,0,2)
        raw=np.cross(b-a,c-a)
        area=np.linalg.norm(raw,axis=1)
        normals=raw/area[:,None]
        # Favour the rounded lip and the outer top arc. Avoid seam crossings.
        angle=(tex[:,:,0].mean(1)-1384)*np.pi/136
        margin=np.abs(np.sin(angle))**16
        crown=np.clip((center[:,1]-1.028)/.030,0,1)
        weights=area*(margin+crown*.8+.006)*(center[:,1]>.939)*(np.ptp(tex[:,:,0],axis=1)<45)
        for i in rng.choice(len(f),[160,50][m.lod],p=weights/weights.sum()):
            bary=.105+.685*rng.dirichlet([1.,1.,1.])
            anchor=bary@points[i]
            normal=normals[i]
            pigment=bary@tex[i]
            side=np.sign(anchor[2])
            direction=np.array([-.32,1.,side*(.32-.82*crown[i])])+rng.normal(0,.18,3)
            tangent=direction-normal*(direction@normal)
            tangent/=np.linalg.norm(tangent)
            across=np.cross(normal,tangent)
            length=rng.uniform(.004,.011)*(1.-.29*crown[i])
            width=rng.uniform(.00032,.00076)*(1+.44*m.lod)
            tip=anchor+length*(tangent+normal*rng.uniform(.43,.86))
            w=np.zeros(len(m.bones))
            for vertex,part in zip(f[i],bary):
                np.add.at(w,m.j[vertex],part*np.array(m.w[vertex]))
            skin={m.bones[j]:w[j] for j in np.flatnonzero(w)}
            start=len(m.p)
            m.tufts.append((start,normal))
            for theta in np.arange(3)*2*np.pi/3:
                x,y=np.cos(theta),np.sin(theta)
                m.vertex(anchor-.00115*normal+width*(x*tangent+y*across),pigment+[x,y],skin)
            m.vertex(tip,pigment+[.28,-2.2],skin)
            for face in [(0,2,1),(0,1,3),(1,2,3),(2,0,3)]:
                m.faces.append(tuple(start+j for j in face))
