"""Specificity diagnostic conditional on the same upcoming act, question, actor and lead."""
from replay import *
def matched(d,s):
 tt=d[d.opp==d.t].set_index('uid').stamp
 lag=d.uid.map(tt)-d.stamp
 samples=[];results=[]
 for cutoff in ('5steps','5sec','1step','10sec'):
  if cutoff.endswith('steps') or cutoff.endswith('step'):
   ix=np.where(d.opp-d.t==int(cutoff[0]))[0]
  else:
   mask=(lag>=int(cutoff[:-3]))&(d.opp>d.t)
   ix=d[mask].groupby('uid',sort=False).tail(1).index.to_numpy()
  pairs=[]
  for (task,actor),df in d.loc[ix].groupby(['cluster','actor']):
   a=df[df.event>0].index.values;b=df[df.event==0].index.values
   if len(a)*len(b)==0:continue
   for pos in a:
    for neg in b:pairs.append((task,actor,pos,neg))
  pair=pd.DataFrame(pairs,columns=['task','actor','pos','neg'])
  for name in ['forest_any','forest_half','opp_any','age_any','clock_5','mini_any']:
   if name not in s:continue
   diff=s[name][pair.pos]-s[name][pair.neg];pair[name]=(diff>0)+.5*(diff==0)
  new=pair.groupby(['task','actor']).mean(numeric_only=True).drop(columns=['pos','neg']).reset_index()
  g=new.groupby('task').mean(numeric_only=True);g['forest_minus_opp']=g.forest_any-g.opp_any
  z=np.random.default_rng(1281).integers(len(g),size=(10000,len(g)))
  for name in g:
   arr=g[name].values
   lo,hi=np.quantile(arr[z].mean(1),[.025,.975])
   results.append(dict(cutoff=cutoff,score=name,questions=len(g),strata=len(new),pairs=len(pair),mean=arr.mean(),low=lo,high=hi))
  pair['cutoff']=cutoff;samples.append(pair)
 pd.concat(samples).to_csv(OUT/'matched_pairs.csv',index=False)
 pd.DataFrame(results).to_csv(OUT/'matched.csv',index=False)
if __name__=='__main__':matched(*read('telecom'))
