"""Recompute local hidden states, never execute a logged action. Run from project root."""
import os,time, json,re,sys,hashlib
from pathlib import Path
os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
from pathlib import Path
RAW=Path(os.environ.get('RAW','raw')); WEIGHTS=Path(os.environ.get('WEIGHTS','weights'))
MODELS={'mini':'all-MiniLM-L6-v2','bge':'bge-small-en-v1.5','pythia':'pythia-160m','qwen':'Qwen2.5-0.5B-Instruct'}
def pack(u,obs,prev,action):
 # Length cap is before tokenization. Current action goes last.
 short=lambda x,n: ' '.join(str(x or '').split())[:n]
 return 'User: '+short(u,108)+'\nPrior: '+short(prev,52)+'\nObservation: '+short(obs,86)+'\nAction: '+short(action,150)
def v3_text(ds):
 for s in (['bfcl','gaia_dev','hotpotqa','tau2'] if ds=='process' else ['safety']):
  episodes=json.loads((RAW/('AgentJudge-'+s+'.json')).read_text()) if s=='safety' else list(map(json.loads,open(RAW/(s+'.jsonl'))))
  for j,ep in enumerate(episodes):
   if ds=='process':
    uid=s+'-%03d'%j; stream=ep['messages']
   else:
    uid=str(ep['id']);stream=[a for b in ep['contents'] for a in (b if isinstance(b,list) else [b])]
   u,obs,prev='','','';t=0
   for m in stream:
    role=m['role']; body=str(m.get('content') or '')
    if role=='user':u=body
    elif role in ('environment','tool'):obs=body
    elif role in ('assistant','agent'):
     if role=='assistant':
      body=body.split('</think>')[-1] if '<think>' not in body or '</think>' in body else ''
      a=' '.join(str(z['function']['name'])+' '+str(z['function'].get('arguments') or '') for z in m.get('tool_calls') or [])+' '+body
     else:a=str(m.get('action') or '')
     t+=1
     yield uid,t,pack(u,obs,prev,a)
     prev=a;obs=''
def encode(name,ds,texts,threads=6):
 import torch
 from transformers import AutoModel,AutoTokenizer
 torch.set_num_threads(threads)
 causal=name in ('pythia','qwen')
 loc=WEIGHTS/MODELS[name]
 start=time.perf_counter()
 tok=AutoTokenizer.from_pretrained(loc,local_files_only=True)
 if tok.pad_token is None:tok.pad_token=tok.eos_token
 tok.padding_side='right';tok.truncation_side='left'
 model=AutoModel.from_pretrained(loc,local_files_only=True,dtype=torch.bfloat16).eval()
 opts={'use_cache':False} if causal else {}
 # Decoder extracts the last visible token; encoder pooling follows its model card.
 vals=tok(texts,max_length=96,truncation=True,return_attention_mask=False,return_token_type_ids=False)['input_ids']
 ix=np.argsort(list(map(len,vals)),kind='stable')
 x=np.zeros((len(ix),model.config.hidden_size),'f4')
 with torch.inference_mode():
  for j in range(0,len(ix),32):
   ids=ix[j:j+32]
   batch=tok.pad({'input_ids':[vals[i] for i in ids]},return_tensors='pt',padding=True,verbose=False)
   att=batch['attention_mask']
   h=model(**batch,**opts).last_hidden_state.float()
   if causal:v=h[torch.arange(len(ids)),att.sum(1)-1,:]
   elif name=='bge':v=h[:,0]
   else:v=(h*att.unsqueeze(-1)).sum(1)/att.sum(1,keepdim=True)
   x[ids]=torch.nn.functional.normalize(v,dim=1).cpu().numpy()
   if j%1024==0:print(ds,name,j,len(ix),round(time.perf_counter()-start,1),flush=True)
 assert np.isfinite(x).all() and np.allclose(np.linalg.norm(x,axis=1),1,atol=2e-5)
 np.save('cache/'+ds+'_'+name+'.npy',x)
 meta=json.load(open(loc/'meta.json'))
 row=dict(dataset=ds,model=meta['id'],revision=meta['sha'],n=len(x),width=x.shape[1],tokens=sum(map(len,vals)),elapsed=round(time.perf_counter()-start,2),dtype='bf16',input_hash=hashlib.sha256(json.dumps(texts).encode()).hexdigest(),feature_hash=hashlib.sha256(x.tobytes()).hexdigest())
 print(row,flush=True)
 json.dump(row,open('results/run_'+ds+'_'+name+'.json','w'),indent=2)
def run(ds,names):
 import pandas as pd
 if ds in ('process','safety'):
  z=list(v3_text(ds));d=pd.read_csv('v3/data/'+ds+'_reference.csv.gz',dtype={'id':str})
  assert list(zip(d.id,d.t))==[a[:2] for a in z]
  texts=[a[2] for a in z]
 else:texts=json.load(open('cache/'+ds+'_texts.json'))
 for name in names:encode(name,ds,texts,int(os.environ.get('THREADS','6')))
if __name__=='__main__':run(sys.argv[1],sys.argv[2:])
