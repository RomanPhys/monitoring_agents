"""Log times are observed; no speaker latency or compute cost is inferred from them."""
from prepare import *
from replay import *
r=[]
for file in sorted(RAW.glob('*_telecom_*4trials.json')):
 for sess in json.loads(file.read_text())['simulations']:
  messages=sess['messages'];i=0
  for j,m in enumerate(messages[1:],1):
   if m['role']!='assistant':continue
   i+=1
   for x in m.get('tool_calls') or []:
    res=next((q for q in messages[j+1:] if q['role']=='tool' and x['id'] in (q.get('id'),q.get('tool_call_id'))),None)
    r.append(dict(uid=sess['id'],t=i,tool=x['name'],start=clock(m['timestamp']),end=clock(res['timestamp']) if res else np.nan))
a=pd.DataFrame(r);a['dt']=a.end-a.start
print(len(a),a.dt.isna().sum(),a.dt.lt(0).sum())
print(a.dt.describe())
d,s=read('telecom');lab=pd.read_csv(OUT/'labels.csv').set_index('uid')
sel=a[(a.tool=='refuel_data')&(a.t==a.uid.map(lab.top))].drop_duplicates('uid')
print(len(sel),sel.dt.describe(),flush=True)
assert len(sel)==526
a.to_csv(OUT/'tool_times.csv.gz',index=False)
assert np.allclose(sel.start,sel.uid.map(d[d.opp==d.t].set_index('uid').stamp),atol=1.e-5,rtol=0)
d['ok']=d.uid.map(lab.success);d['finish']=d.uid.map(sel.set_index('uid').end)
print(d[d.t==d.event].groupby('ok').uid.size())
out=[]
for k in ['attempt','success','success_completion']:
 a1=d.copy()
 if k!='attempt':a1.loc[a1.ok!=1,['event','when']]=[0,-1]
 if k=='success_completion':a1.loc[a1.event>0,'when']=a1.finish[a1.event>0]
 for policy,items in [('fixed',decide(d[['uid','t','tie','stamp']],list(menus(d)),s)),('carry',carry(d[['t','stamp','fold']],s))]:
  for key in ['immediate','latest','forest_any','forest_half','clock_5','mini_any','opp_any']:
   if key not in items:continue
   hist=items[key]
   for sec in [0,2,5,10,20,30,60]:
    out.append(dict(goal=k,rule=policy,name=key,sec=sec,**metrics(a1,hist,sec)))
pd.DataFrame(out).to_csv(OUT/'tool_delay.csv',index=False)
