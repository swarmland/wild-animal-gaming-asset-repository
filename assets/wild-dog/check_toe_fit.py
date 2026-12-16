from check_hock import Leg,low,high
from toe_fit import components, directions, fit
import numpy as np
import subprocess

original=subprocess.check_output(['git','show','cf081fc:assets/wild-dog/'+low.name],cwd=low.parent)
ref=Leg(high.read_bytes())
old=Leg(original)
new=Leg(fit(Leg(bytearray(original)),ref))
dirs=directions(4096)
stats=[]
for a,b in zip(components(old),components(ref)):
    goal=(ref.v[np.unique(b)]@dirs).max(0)
    err=[np.abs((m.v[np.unique(a)]@dirs).max(0)-goal)*1000 for m in (old,new)]
    stats.append([e.mean() for e in err])
    assert err[1].mean()<err[0].mean()
print('mean outline error mm',np.mean(stats,0))
ids=np.flatnonzero((old.v!=new.v).any(1))
print(len(ids),np.linalg.norm(old.v-new.v,axis=1).max()*1000)
faces=old.faces[np.isin(old.faces,ids).any(1)]
def cross(m):
    a,b,c=m.v[faces].transpose(1,0,2)
    return np.cross(b-a,c-a)
a,b=cross(old),cross(new)
print('min dot',((a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1)).min())
assert ((a*b).sum(1)>0).all()
assert len(ids)==160
assert np.mean(stats,0)[1]<.85
assert np.array_equal(new.v[old.v[:,1]<.006],old.v[old.v[:,1]<.006])
from round_hock import before_round
current=Leg(before_round(low,low.read_bytes()))
for out,actual in [(new.v,current.v),(new.n,current.n)]:
    assert np.allclose(out,actual,rtol=0,atol=2e-6)
    out[:]=actual
assert new.data==current.data
