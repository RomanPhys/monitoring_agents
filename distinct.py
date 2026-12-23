"""Exploratory workload defined by task specs, without consulting the executed actions."""
from replay import *
from embed import RAW
import json
def inventory():
 old=list(map(json.loads,open(RAW/'tau2.jsonl')))
 old=[x for x in old if x['data_source']=='tau2_telecom']
 old_sign={tuple(a['name'] for a in x['ground_truth']['actions']) for x in old}
 print('APB: telecom rollouts, distinct questions, refuel in task, executed',len(old),len(set(x['query_index'] for x in old)),sum('refuel_data' in sig for sig in old_sign),sum(any(c['function']['name']=='refuel_data' for m in r['messages'] for c in m.get('tool_calls') or []) for r in old))
 out=[]
 for file in sorted(RAW.glob('*_telecom_*4trials.json')):
  r=json.loads(file.read_text())
  for task in r['tasks']:
   sign=tuple(a['name'] for a in task['evaluation_criteria']['actions'])
   out.append((task['id'].split('[PERSONA')[0],int('refuel_data' in sign),int(sign in old_sign)))
 u=pd.DataFrame(out,columns=['cluster','top_up_task','shares_reference_actions']).drop_duplicates()
 assert not u.cluster.duplicated().any()
 print(u.groupby(['top_up_task','shares_reference_actions']).size())
 u.to_csv(OUT/'task_provenance.csv',index=False)
 return u
def main():
 u=inventory();d,s=read('telecom');lab=pd.read_csv(OUT/'labels.csv').set_index('uid')
 c=d.cluster.map(u.set_index('cluster').top_up_task)
 use=c.eq(1).to_numpy();assert not d.cluster[use].isin(u[u.shares_reference_actions==1].cluster).any()
 q=d[use].reset_index(drop=True);ss={k:v[use] for k,v in s.items()}
 print('new tasks',q.uid.nunique(),len(q),q.length[q.t==1].median(),(q.event==q.t).sum())
 print(q[q.t==1].groupby(q.length>=15).agg({'event':lambda x:(x>0).sum(),'uid':'size'}))
 out=[];bounds=[]
 for how in ['grouped','pooled']:
  if how=='pooled':q.fold=0
  mm=list(menus(q));b=bound(q,mm,5)
  bounds.append(dict(mode=how,**b))
  w=decide(q[['uid','t','tie','stamp']],mm,ss)
  cc=carry(q[['t','stamp','fold']],ss)
  for decision,vals in [('fixed',w),('carry',cc)]:
   for name,v in vals.items():
    out.append(dict(mode=how,decision=decision,score=name,**metrics(q,v,5)))
 pd.DataFrame(out).to_csv(OUT/'new_tasks.csv',index=False)
 pd.DataFrame(bounds).to_csv(OUT/'new_bounds.csv',index=False)
if __name__=='__main__':main()
