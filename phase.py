"""Sensitivity to the arbitrary first release and to thinning by cross-validation."""
from replay import *
def phases100(d,ds):
 # Each delay 0..99 is fixed for the full queue; no phase borrows a future credit.
 ids,t,e,f,tie=vec(d);stamp=d.stamp.values;ev=d.when.values
 order=np.lexsort((stamp,f));counter=0
 good=[[] for _ in range(100)];sizes=[[] for _ in range(100)];latest=[set() for _ in range(100)]
 from collections import OrderedDict
 menu=OrderedDict();prev=-1
 for counter,i in enumerate(order,1):
  now=stamp[i]
  if f[i]!=prev:menu=OrderedDict()
  prev=f[i];menu[ids[i]]=i;menu.move_to_end(ids[i])
  while stamp[next(iter(menu.values()))]<now-10:menu.popitem(last=False)
  if counter<100:continue
  phase=counter%100; sizes[phase].append(len(menu))
  ix=np.fromiter(menu.values(),int);ok=valid(e[ix]-t[ix],ev[ix]-now,5)
  good[phase].append(ids[ix[ok]])
  if ok[-1]:latest[phase].add(ids[i])
 ans=[]
 for j in range(100):
  mat=[];cols=[]
  for k,g in enumerate(good[j]):
   mat.extend([k]*len(g));cols.extend(g)
  a=csr_matrix((np.ones(len(mat),np.int8),(mat,cols)),shape=(len(good[j]),ids.max()+1))
  h=int((maximum_bipartite_matching(a,perm_type='column')>=0).sum())
  ans.append(dict(ds=ds,phase=j,n=len(good[j]),latest=len(latest[j]),high=h,choice=sum(m>1 for m in sizes[j])))
 assert ans[0]['high']==bound(d,list(menus(d)),5)['high']
 return ans
def inspect_carry(d,s,key,period=100):
 # Common 5 s evaluation; no outcome used to pick a time.
 ix=np.lexsort((d.stamp,d.fold));df=d.iloc[ix];v=s[key][ix];t=df.t.to_numpy()
 ids=pd.factorize(df.uid)[0];f=df.fold.values
 ok=valid(df.event.values-t,df.when.values-df.stamp.values,5)
 ret=[]
 for q in [.8,.9,.95,.975,.99]:
  thresholds=pd.Series(v).groupby(f).transform(lambda z:z.rolling(500,min_periods=1).quantile(q).shift(1)).to_numpy()
  for cool in [0,10]:
   prev=-1;last=np.full(ids.max()+1,-20);take=[]
   for j in range(len(ix)):
    if f[j]!=prev:bal=0
    prev=f[j];bal+=int((j+1)%period==0)
    if bal==2 or (bal and v[j]>=thresholds[j] and t[j]-last[ids[j]]>cool):
     take.append(j);bal-=1;last[ids[j]]=t[j]
   take=np.array(take)
   ret.append(dict(score=key,q=q,cooldown=cool,spent=len(take),hits=np.unique(ids[take[ok[take]]]).size))
 return ret
def more(ds,d,s):
 # Diagnostic changes in workload; do not treat scores derived on different folds as one trained ranker.
 dup=d.copy();dup.fold=0
 bounds=[];rows=[]
 for desc,x in [('fold',d),('global',dup)]:
  mm=list(menus(x))
  for col in [0,2,5,10,20]:
   bounds.append(dict(ds=ds,clock=desc,delay=col,**bound(x,mm,col)))
  keys=['age_any','forest_any','forest_half','clock_5','mini_any','zero_any','opp_any','bge_any','qwen_any','pythia_any']
  out=carry(x[['t','stamp','fold']],s)
  for k,v in out.items():
   r=metrics(x,v,5)
   rows.append(dict(ds=ds,clock=desc,score=k,**r))
 return bounds,rows
def main():
 P=[];B=[];S=[];C=[]
 for ds in ['drift','telecom']:
  d,s=read(ds)
  for tag in [ds,ds+'_global']:
   a=d.copy()
   if tag.endswith('global'):a['fold']=0
   ph=phases100(a,tag);P+=ph
   print(tag,pd.DataFrame(ph)[['latest','high']].agg(['min','median','max']).T,flush=True)
  for name in ['forest_any','clock_5','opp_any','age_any','mini_any']:
   if name in s:
    S.extend([dict(ds=ds,**v) for v in inspect_carry(d,s,name)])
  b,c=more(ds,d,s);B+=b;C+=c
 for data1,name in [(P,'phase'),(B,'full_clock_bounds'),(S,'thresholds'),(C,'full_clock_carry')]:pd.DataFrame(data1).to_csv(OUT/(name+'.csv'),index=False)
if __name__=='__main__':main()
