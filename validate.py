"""Independent checks for exact extrema, budget conservation, no menus using future rows, nonlinear metrics."""
from replay import *
import itertools,json
def check_bounds():
 rng=np.random.default_rng(180)
 for _ in range(120):
  n=5;K=rng.integers(1,7)
  sz=rng.integers(1,4,K)
  possible=[];good=[]
  for m in sz:
   arr=rng.choice(n,m,replace=False)
   is_hit=rng.random(m)<.67
   possible.append(np.where(is_hit,arr,-1));good.append(arr[is_hit])
  scores=[len(set(x)-{-1}) for x in itertools.product(*possible)]
  assert extremes(good,sz,n)[:2]==(min(scores),max(scores))
def check(ds):
 d,s=read(ds);ts=d.stamp.to_numpy();ix=np.lexsort((ts,d.fold.values));n=len(d)
 assert d.groupby('cluster').fold.nunique().max()==1
 assert (d.groupby('uid').stamp.diff().dropna()>0).all()
 mm=list(menus(d));seen={};prev=None;f=d.fold.values;u=d.uid.values
 for j,i in enumerate(ix,1):
  if prev!=f[i]:seen={};prev=f[i]
  seen[u[i]]=i
  if j%100==0:
   tm,rows=mm[j//100-1]
   assert tm==ts[i] and set(rows)=={r for r in seen.values() if tm-ts[r]<=10}
 inv=np.argsort(ix);ww=decide(d[['uid','t','tie','stamp']],mm,s);cc=carry(d[['t','stamp','fold']],s)
 bound5=bound(d,mm,5)
 for how,items in [('fixed',ww),('carry',cc)]:
  for name,v in items.items():
   a=np.array([i for i,_ in v]);times=np.array([now for _,now in v]);rank=inv[a]
   if how=='fixed':
    assert all(a[j] in mm[j][1] and times[j]==mm[j][0] for j in range(len(v)))
   else:
    assert np.all(np.diff(rank)>0)
    assert np.all(rank+1 >= np.arange(1,len(a)+1)*100)
   # Independent event lookup via marked rows only.
   first=d.loc[d.t.eq(d.event)].set_index('uid')
   g=d.iloc[a].copy();lead=g.uid.map(first.stamp).to_numpy()-times
   caught=g[g.uid.map(first.t).sub(g.t).between(1,10)&(lead>=5)].uid.nunique()
   assert caught==metrics(d,v,5)['hits']
   if how=='fixed':assert bound5['low']<=caught<=bound5['high']
 assert [(i,tm) for tm,r in mm for i in r[:1]]==cc['immediate']
 # Same transcript up to an arrival must give the same deterministic decisions.
 q=d.iloc[ix[:n//2]].reset_index(drop=True);ss={k:v[ix[:n//2]] for k,v in s.items()}
 m2=list(menus(q));w2=decide(q[['uid','t','tie','stamp']],m2,ss);c2=carry(q[['t','stamp','fold']],ss)
 for a,b in [(ww,w2),(cc,c2)]:
  for key in b:assert a[key][:len(b[key])]==[(ix[i],ts) for i,ts in b[key]]
 print(ds,n,len(mm),len(ww),len(cc),'OK',flush=True)
def main():
 check_bounds();print('120 exhaustive optimality tests passed')
 check('drift');check('telecom')
 if Path('v3/results/repeat.csv').exists():
  pd.testing.assert_frame_equal(pd.read_csv('v3/archived.csv'),pd.read_csv('v3/results/repeat.csv'))
 print('Checks passed.')
if __name__=='__main__':main()
