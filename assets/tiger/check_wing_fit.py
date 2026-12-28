"""Sample projected nasal outline from both sides over the upper nostril rim."""
from stalk_pitch import finish
from hock_flex import Leg, Path, np, subprocess


def outline(mesh, angle, rise):
    # Local camera axes in the head frame. Intersect each projected triangle
    # edge with half-millimeter scan lines, then take the outer envelope.
    u,v=(mesh.uv*2048).T
    chart=(abs(u-768)<155)&(abs(v-1380)<150)
    eye=np.array([np.cos(angle),rise,np.sin(angle)])
    eye/=np.linalg.norm(eye)
    right=np.array([np.sin(angle),0,-np.cos(angle)])*np.sign(angle)
    up=np.cross(eye,right)*np.sign(angle)
    points=(mesh.v-[1.157,.97,0])*1000
    y=-points@up
    x=points@right
    faces=mesh.faces[chart[mesh.faces].all(1)]
    a=faces.ravel()
    b=np.roll(faces,1,axis=1).ravel()
    for row in np.arange(-13,-1.99,.5):
        cuts=(y[a]<row)!=(y[b]<row)
        i,j=a[cuts],b[cuts]
        yield np.max(x[i]+(row-y[i])*(x[j]-x[i])/(y[j]-y[i]))


for level in range(3):
    path=Path(__file__).with_name(f'tiger-lod{level}.glb')
    original=subprocess.check_output(['git','show','15b4c25:assets/tiger/'+path.name],cwd=path.parent)
    current=path.read_bytes()
    if level==2:
        assert finish(original,level)==current
        continue
    results=[]
    for data in (original,current):
        mesh=Leg(data)
        values=[]
        for angle in np.r_[-np.linspace(1.04,1.18,8),np.linspace(1.04,1.18,8)]:
            x=np.array(list(outline(mesh,angle,-.166)))
            values.append(max(np.maximum.accumulate(x)-x))
        results.append(values)
    before,after=np.array(results)
    print(level,'peak inward step in mm',before.max(),after.max(),'mean',before.mean(),after.mean())
    assert after.max()<before.max() and after.mean()<before.mean()
