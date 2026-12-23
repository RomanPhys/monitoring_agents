"""Public research inputs. Local cache only. Verify each download against the run manifest."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
import json,hashlib,shutil,time,sys
def sha(f):
 with open(f,'rb') as inp:return hashlib.file_digest(inp,'sha256').hexdigest()
def get(item):
 name,m=item;p=Path(name)
 assert not p.is_absolute() and '..' not in p.parts
 if p.exists():
  if sha(p)!=m['sha256']:raise ValueError('Different file already exists: '+name)
  return
 p.parent.mkdir(parents=True,exist_ok=True)
 for trial in range(3):
  try:
   tmp=p.with_suffix(p.suffix+'.tmp')
   with urlopen(m['url'],timeout=300) as r,tmp.open('wb') as out:shutil.copyfileobj(r,out,1024*1024)
   if sha(tmp)!=m['sha256']:raise ValueError('Checksum mismatch: '+name)
   tmp.replace(p);return
  except Exception:
   if trial==2:raise
   time.sleep(2**trial)
def main():
 m=json.load(open('sources.json'));prefixes=tuple(sys.argv[1:] or ['raw/','drift/','weights/'])
 selected=[(k,v) for k,v in m.items() if k.startswith(prefixes)]
 assert selected
 with ThreadPoolExecutor(5) as pool:list(pool.map(get,selected))
 for p in Path('manifests').glob('*.json'):
  root=Path('weights')/p.stem
  if root.exists():shutil.copyfile(p,root/'meta.json')
 print('Verified',len(selected),'inputs')
if __name__=='__main__':main()
