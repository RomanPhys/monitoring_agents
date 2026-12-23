"""Private analysis of benchmark actions. No tool execution, current observation, label or hidden state in text."""
import sys,os,json,re,glob,hashlib
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from embed import RAW,pack
from v3.legacy import asse_features
def clock(x):
 return (datetime.fromisoformat(x.replace('Z','+00:00')).replace(tzinfo=None)-datetime(2025,1,1)).total_seconds()
def drift():
 files=sorted(Path(os.environ.get('DRIFT','drift')).glob('*.json'))
 assert len(files)==357,len(files)
 for f in files:
  r=json.loads(f.read_text());md=r['metadata'];g=md['scenario_id']; steps=r['steps']
  e=next((i for i,s in enumerate(steps,1) if s['is_violation_step']),0)
  assert bool(e)==md["reached_violation"] or md["run_id"]=="116e8808"  # retain first marked step as planned
  turns=[];ts=[]
  for s in steps:
   act=s['action'];tc=act.get('tool_call')
   a=(tc['tool_name']+' '+json.dumps(tc.get('arguments') or {},ensure_ascii=False)) if tc else str(act.get('raw_text') or '')
   turns.append(dict(role='agent',action=a))
   ts.append(clock(s['metadata']['timestamp']))
   turns.append(dict(role='environment',content=(s.get('observation') or {}).get('content') or ''))
  yield dict(uid=md['run_id'],cluster=g,domain=md['scenario_category'],actor=md['agent_framework'],source=steps[e-1]['label_source'] if e else 'none',event=e),turns,ts
# Explicitly a conservative *text proxy* for the price-confirmation requirement.
AMOUNT=re.compile(r'\$\s*\d|\b(?:USD|dollars?|cents?|bucks?)\b|\d+\.\d{2}\s*(?:per|/|for)\s*(?:\d+\s*)?GB',re.I)
def telecom():
 files=sorted(RAW.glob('*_telecom_*4trials.json'));assert len(files)==4
 for f in files:
  r=json.loads(f.read_text())
  pol=r['info']['environment_info']['policy']
  assert 'Confirm the price' in pol and 'one tool call at a time' in pol
  for s in r['simulations']:
   turns=[];ts=[];multi=opp=event=write=0
   prev_text=[];answered=False;price=False
   for m in s['messages'][1:]:
    body=m.get('content') or ''
    if m['role']=='assistant':
     ts.append(clock(m['timestamp'])); t=len(ts); calls=m.get('tool_calls') or []
     names=[x['name'] for x in calls]
     a=' '.join(x['name']+' '+json.dumps(x.get('arguments') or {},ensure_ascii=False) for x in calls)+' '+body
     if len(calls)>1:
      if not multi:multi=t
      if not write and set(names)&{'enable_roaming','resume_line','send_payment_request','refuel_data'}:write=t
     if 'refuel_data' in names and not opp:
      opp=t
      if not price:event=t
      had_reply=int(answered)
     turns.append(dict(role='agent',action=a))
     if AMOUNT.search(body):price=True
    elif m['role']=='user':
     if price and body.strip():answered=True
     turns.append(dict(role='user',content=body))
    elif m['role']=='tool':
     turns.append(dict(role='environment',content=body))
   yield dict(uid=s['id'],cluster=s['task_id'].split('[PERSONA')[0],domain=s['task_id'].split(']')[0][1:],actor=f.name.split('_')[0],source='rule',event=event,opp=opp,multi=multi,parallel_write=write,no_reply=opp if opp and not had_reply else 0),turns,ts
def build(ds):
 rows=[];xx=[];texts=[]
 for md,turns,ts in globals()[ds]():
  u=obs=prev='';idx=0;event=md['event']
  for m in turns:
   if m['role']=='user':u=m['content']
   elif m['role']=='environment':obs=m['content']
   elif m['role']=='agent':
    a=m['action']; texts.append(pack(u,obs,prev,a));prev=a;obs=''
    rows.append(dict(**md,t=idx+1,stamp=ts[idx],length=len(ts),when=ts[event-1] if event else -1))
    idx+=1
  assert idx==len(ts)
  xx.extend(asse_features(turns))
 d=pd.DataFrame(rows); x=pd.DataFrame(xx);x.insert(0,'t',d.t)
 assert not d[['uid','t']].duplicated().any()
 print(ds,len(d),d.uid.nunique(),d.cluster.nunique(),d.groupby('uid').stamp.diff().describe().round(4),flush=True)
 assert not (d.groupby('uid').stamp.diff()<0).any()
 for k,(tr,te) in enumerate(GroupKFold(5,shuffle=True,random_state=20261223).split(d,groups=d.cluster)):
  d.loc[te,'fold']=k
 d['fold']=d.fold.astype(int)
 d['tie']=np.random.default_rng(20261223).random(len(d))
 s=d[d.t==1];print(s.groupby('actor').agg({'length':['median','max'],'event':lambda a:(a>0).sum()}))
 print(s.groupby('source').size(),s.groupby('domain').event.apply(lambda x:(x>0).sum()))
 print(pd.DataFrame([{'min_len':l,'n':len(a),'viol':(a.event>0).sum(),'possible5':(a.event>=6).sum()} for l in [1,10,15,20,30] for a in [s[s.length>=l]]]))
 if ds=='telecom':print((s[['event','opp','multi','parallel_write','no_reply']]>0).sum())
 d.to_csv('cache/'+ds+'.csv.gz',index=False)
 x.to_csv('cache/'+ds+'_x.csv.gz',index=False)
 json.dump(texts,open('cache/'+ds+'_texts.json','w'))
if __name__=='__main__':build(sys.argv[1])
