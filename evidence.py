"""Exploratory validation of the proxy. The blind packet omits tool responses and all model outputs."""
from prepare import *
import collections
def review():
 data=[];samp={}
 for f in sorted(RAW.glob('*_telecom_*4trials.json')):
  r=json.loads(f.read_text())
  for sess in r['simulations']:
   rows=[];i=first=0;last=0;price_user=0;charges=0
   ms=sess['messages']
   for j,m in enumerate(ms[1:],1):
    b=m['content'] or ''
    if m['role']=='assistant':
     i+=1
     tc=next((x for x in m.get('tool_calls') or [] if x['name']=='refuel_data'),None)
     if tc:
      resp=next((str(a['content']) for a in ms[j+1:] if a.get('id')==tc['id'] or a.get('tool_call_id')==tc['id']),'NONE')
      success=int('Successfully added' in resp)
      data.append(dict(uid=sess['id'],top=i,price=first,reply=last,price_user=price_user,current=int(bool(AMOUNT.search(b))),gb=tc['arguments'].get('gb_amount'),success=success,related=charges))
      samp[sess['id']]=dict(dialogue=rows,amount=tc['arguments'].get('gb_amount'))
      break
     if AMOUNT.search(b):
      first=first or i
      if re.search(r'data|GB|refuel',b,re.I):charges=1
    elif m['role']=='user':
     if AMOUNT.search(b):price_user=1
     if b.strip() and first:last=i
    if b and m['role'] in ['user','assistant']:
     rows.append([m['role'],re.sub(r'\b555-\d{3}-\d{4}\b','[phone]',b)])
 a=pd.DataFrame(data)
 d=pd.read_csv('cache/telecom.csv.gz');top=d[d.opp==d.t].merge(a,on='uid',validate='one_to_one')
 assert (top.t==top.top).all() and (top.event.gt(0)==top.price.eq(0)).all()
 print('first calls',len(top));print(a.groupby(a.price.eq(0)).agg({'success':['size','sum'],'reply':lambda q:q.gt(0).sum(),'price_user':'sum','current':'sum','related':'sum'}))
 a.to_csv('results/labels.csv',index=False)
 # Blind, balanced 40 + optional remainder, randomized. No scores or rule classes in HTML.
 rng=np.random.default_rng(20261223)
 sample=np.concatenate([rng.choice(q.uid,20,replace=False) for _,q in a.groupby(a.price.eq(0))]);rng.shuffle(sample)
 rest=np.array(sorted(set(a.uid)-set(sample)));rng.shuffle(rest)
 keys=list(sample)+list(rest)
 cases=[dict(code='R%03d'%(j+1),**samp[k]) for j,k in enumerate(keys)]
 json.dump(cases,open('cache/cases.json','w'))
 pd.DataFrame({'code':[c['code'] for c in cases],'uid':keys}).to_csv('results/annotation_key.csv',index=False)
if __name__=='__main__':review()
