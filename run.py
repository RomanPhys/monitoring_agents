"""Run from the project root, e.g. python run.py replay. Refit overwrites output files."""
import subprocess,sys,pathlib
def run(*a):subprocess.run([sys.executable,*a],check=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'replay'
if mode not in ['replay','refit','fresh']:raise SystemExit('Expected replay, refit or fresh')
for name in ['results','cache']:pathlib.Path(name).mkdir(exist_ok=True)
if mode=='fresh':
 run('get_sources.py')
 for tag in ['drift','telecom']:run('prepare.py',tag)
 for tag,names in [('safety',['mini','bge']),('process',['mini','bge']),('telecom',['mini']),('drift',['mini','bge','qwen','pythia'])]:
  run('embed.py',tag,*names)
 run('evidence.py');run('make_review.py')
if mode in ('fresh','refit'):
 run('v3/repeat.py')
 for tag in ('process','unseen','safety'):run('fit.py',tag,'forest','mini','bge')
 run('fit.py','drift','forest','age','zero','clock','mini','bge','qwen','pythia')
 run('fit.py','telecom','forest','opp','age','clock','multi','mini')
 run('future.py')
for k in ['replay','paired','paired_extra','locked','late','phase','contrast','validate','validate_metrics']:run(k+'.py')
if mode=='fresh':
 run('toolclock.py');run('distinct.py')
