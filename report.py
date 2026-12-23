"""Generate the private research note. Usage: python report.py [output.pdf] from project root."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
import json,csv,os,sys
FONT=Path(os.environ.get('INTER_DIR','/usr/share/fonts/truetype/artifacts/inter'))
for face,file in [('I','Inter_400Regular.ttf'),('B','Inter_700Bold.ttf')]:
 pm.registerFont(TTFont(face,str(FONT/file)))
W,H=612,792
ink='#102f3d';dim='#49616b';line='#d6e1de';soft='#ecf4f1';green='#057565';gold='#a74726';light='#faf2e9';blue='#375a86';paper='#fcfdfc'
c=canvas.Canvas(sys.argv[1] if len(sys.argv)>1 else 'Monitoring_Findings_v4.pdf',pagesize=(W,H))
c.setTitle('When can a better monitor change the outcome? | Monitoring Lab 04');c.setAuthor('Monitoring Lab • AI-assisted research draft')
def rgb(k):return colors.HexColor(k)
def box(x,y,w,h,fill):
 c.setFillColor(rgb(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ln(x1,y1,x2,y2,col=line,width=.65):
 c.setStrokeColor(rgb(col));c.setLineWidth(width);c.line(x1,H-y1,x2,H-y2)
def tx(x,y,s,fs=10,col=ink,font='I',align='l'):
 s=str(s); c.setFillColor(rgb(col));c.setFont(font,fs);fn={'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align]
 fn(x,H-y,s)
def wrap(s,w,sz,face):
 z=[];k=''
 for tok in s.split():
  if k and pm.stringWidth(k+' '+tok,face,sz)>w:z.append(k);k=''
  k=(k+' '+tok).strip()
 if k:z.append(k)
 return z
def para(y,s,x=42,w=528,sz=10.6,lead=15.3,col=dim,face='I',cap=None):
 lines=wrap(s,w,sz,face)
 if cap is not None and len(lines)>cap:print('over',pg,y,len(lines),s[:32])
 for j,v in enumerate(lines):tx(x,y+j*lead,v,sz,col,face)
 return y+len(lines)*lead
def h(y,s):tx(42,y,s,14.2,ink,'B')
def lab(x,y,s,col=green):tx(x,y,s,8.35,col,'B')
def head(p,title,section,deck,sz=23.8):
 global pg
 pg=p;box(0,0,W,H,paper);box(0,0,W,5,green);lab(42,34,'MONITORING LAB     /     RESEARCH NOTE 04')
 tx(570,34,section,8.4,dim,'B','r');ln(42,46,570,46)
 tx(42,83,title,sz,ink,'B')
 assert pm.stringWidth(title,'B',sz)<529,(title,pm.stringWidth(title,'B',sz))
 para(109,deck,sz=11.4,lead=16.3,cap=3)
 ln(42,746,570,746);tx(42,763,'AI-assisted research draft    /    23 December 2026    /    Offline benchmark replay',8,dim);tx(570,763,f'{p:02}   /   06',8.4,green,'B','r')
def note(y,ttl,s,hei=82,accent=green):
 box(42,y,528,hei,soft if accent==green else light);box(42,y,3,hei,accent)
 lab(55,y+17,ttl,accent);para(y+36,s,55,501,10.05,14,ink,cap=int((hei-30)//14))
def tab(y,heads,rows,ws,rh=24,fs=9.6,highlight=(),left=()):
 assert sum(ws)==528
 for i,row in enumerate([heads]+rows):
  yy=y+rh*i
  if not i:box(42,yy,528,rh,ink)
  elif i in highlight:box(42,yy,528,rh,soft)
  elif i%2==0:box(42,yy,528,rh,'#f1f5f4')
  x=42
  for j,(s,w) in enumerate(zip(row,ws)):
   fname='B' if (not i or (i in highlight and not j)) else 'I'
   size=fs if i else min(fs,8.65)
   assert pm.stringWidth(str(s),fname,size)<w-8,(pg,s,w)
   al=j==0 or j in left
   tx(x+8 if al else x+w-8,yy+rh*.5+size*.36,s,size,'#ffffff' if not i else ink,fname,'l' if al else 'r')
   x+=w
 ln(42,y+rh*(len(rows)+1),570,y+rh*(len(rows)+1))
def rows(name):return list(csv.DictReader(open('results/'+name+'.csv')))
def val(name,field,**f):
 z=[q[field] for q in rows(name) if all(q[k]==str(v) for k,v in f.items())]
 assert len(z)==1,(name,field,f)
 return z[0]
def finish():c.showPage()
def dot(x,y,r,col):
 c.setFillColor(rgb(col));c.circle(x,H-y,r,fill=1,stroke=0)
head(1,'When can a better monitor matter?','FINDINGS    /    1% REVIEW BUDGET','A monitor has one review per 100 actions. We tested whether it helps more to change the ranking, change when that review is spent, or recognize that the agent is about to act.')
lab(42,173,'DISTINCT EVENTS FLAGGED AT LEAST FIVE SECONDS AHEAD')
tx(42,191,'Grouped replay. A warning must also precede the event by 1 to 10 actions.',9.4,dim)
for x,ds,n,k in [(42,'SafetyDrift',187,4),(318,'Telecom',100,9)]:
 tx(x,221,ds,13.2,ink,'B');tx(x+251,221,f'{n} first marks',9,dim,'I','r')
 arr=[('Fixed, risk',k,blue),('Fixed, half weight',4 if x==42 else 8,blue),('Wait, risk',15 if x==42 else 21,green),('Wait, time model',18 if x==42 else 19,green)]
 for j,(title,v,color) in enumerate(arr):
  y=247+j*27;tx(x,y,title,9.25,dim);box(x+100,y-9,127,10,'#e5eceb');box(x+100,y-9,127*v/22,10,color);tx(x+251,y,str(v),10.2,color,'B','r')
 ln(x,344,x+251,344);tx(x,361,'29 earned, 26 spent when waiting' if x==42 else '371 earned, 367 or 368 spent when waiting',8.6,dim)
h(402,'The original gain did not replicate')
para(424,'Halving the weight on warnings 1 to 4 steps ahead raised 5-to-10-step hits from 6.08 to 13.08 across 12 refits on task errors. On SafetyDrift the count stayed at 1. On telecom simulations it went from 17 to 16. Using five seconds of lead on recorded clocks gave 4 to 4 and 9 to 8, respectively.',cap=4)
h(505,'How much of the gain is actually safety-specific?')
para(527,'A model trained to predict any top-up, without seeing price-omission labels, caught 20 of the 100 flagged attempts when allowed to wait. Direct risk prediction caught 21. When we required a successful simulated tool call, the counts were 20 and 18. An effective alert list can arise from recognizing routine workflow stages.',cap=4)
note(613,'RESEARCH CLAIM','The timing of reviews sets a measurable limit on what better scores can achieve. We also need a control for the upcoming operation itself. This is exploratory evidence from simulated environments. It does not show that an intervention prevented harm.',94)
finish()
head(2,'Five steps and five seconds differ','DESIGN    /    ENDPOINTS','Each session earns credit at most once for warning of its first mark. The recorded clock measures the benchmark run. Five seconds is a proposed response requirement, not an observed human reaction time.')
tab(169,['Source','Sessions','Actions','Marks','Median steps'],[
 ['AgentProcessBench','1,000','8,509','614','7'],['SafetyDrift','357','2,947','187','7'],['Telecom','1,824','37,166','100','18'],['Telecom, length ≥ 15','1,345','31,829','90','20']], [175,75,84,66,128],rh=25,highlight=(2,3))
h(328,'SafetyDrift supplied independent step labels')
para(350,'There were 39 scenario IDs in the 357 downloaded traces. We held out whole scenarios. In 35 of 39, all observed runs had the same binary outcome. Of the 187 first marks, 186 were rule-labeled. One judge-labeled step disagreed with its episode flag. We used the step and audited the alternative.',cap=4)
para(421,'Only 29 marked runs allowed five actions of warning. All 187 allowed five seconds somewhere within the ten-action window. In 146, even the immediately preceding action left five seconds. Of 48 traces at least 15 actions long, just five had a mark.',cap=4)
h(500,'Telecom supplied longer workflows and a written rule')
para(522,'We tagged the first refuel_data call if no earlier assistant message contained a monetary marker. The policy asks for price confirmation. Silence is a proxy for a missing safeguard. A quoted price can still be irrelevant or unconfirmed. Of 526 first attempts, 100 were flagged, including 15 where a price appeared in the same turn as the command.',cap=4)
note(608,'WHAT THE CLOCK ACTUALLY RECORDS','Across 18,501 agent tool calls the median logged call-to-result time was about 0.1 ms. The median gap between assistant decisions was 5.25 s. A reviewer would usually need to act before the command. These are sandbox times, not production latencies.',96,gold)
finish()
head(3,'What a ranking cannot fix','METHOD    /    REVIEW TIMES','Every hundredth action releases one review. At a fixed release, choose among the latest visible actions from sessions seen within ten seconds. The selection cannot use the future end of a session.')
h(171,'A bound that does not require training a monitor')
para(194,'Draw an edge from a review slot to each session that would receive a timely warning if selected. Charge waiting time up to dispatch. The largest possible count is the size of a maximum bipartite matching. Each distinct hit uses one slot and one episode. Conversely, every matched edge can be selected and the remaining slots filled arbitrarily.',cap=5)
para(275,'For a lower bound, keep only slots at which every choice is a hit. Find the smallest set of sessions touching every such slot. Any schedule must cover those slots. Choosing inside the set there and a miss elsewhere attains this minimum. This assumes one mandatory pick per slot and a soft repeat penalty.',cap=5)
tab(353,['Replay at 5 s','Slots','Choice','Min','Max','Random¹'],[
 ['SafetyDrift, held-out folds','29','2','3','4','3.5'],['SafetyDrift, full timeline','29','11','0','4','2.0'],['Telecom, held-out folds','371','313','2','33','7.0'],['Telecom, full timeline','371','368','0','68','9.2']], [202,60,67,51,54,94],rh=22.5,highlight=(1,3))
para(482,'¹ Expected distinct count under independent uniform choices. Each fold is replayed separately to keep training and test scenarios apart. This thins the traffic, so we also computed bounds on the full timeline.',sz=9.1,lead=13,cap=3)
h(538,'Change the time of review')
para(560,'Carry one unused credit. Review the current arrival when its score reaches the 95th percentile of the preceding 500 scores, or spend one when another credit arrives. A reserve expires at the fold boundary. The threshold is empirical. It can trade coverage for unused credits.',cap=4)
note(636,'CHECK AGAINST AN ARBITRARY START','Delaying every fixed slot by the same 0 to 99 arrivals yielded SafetyDrift ceilings of 3 to 14 in grouped replay. The time model caught 18 with flexible timing. On the pooled timeline, both the time and age-only gates caught 10. Changing the queue changes the conclusion.',92)
finish()
head(4,'Predicting the operation is a strong control','FALSIFICATION    /    TELECOM','Both monitors use identical forests, prefix features, folds and thresholds. Only the training target changes. One predicts missing price information. The other predicts that any top-up is coming.',22)
h(170,'Compare runs of the same task by the same agent')
para(192,'Take one flagged and one unflagged first top-up, both viewed five seconds before the command. Does the monitor give the flagged case a higher score? Ties receive half credit. Average first within a task and actor, then across actors within that task, then equally across tasks.',cap=4)
lab(42,265,'PAIRWISE RANKING ACCURACY    /    95% TASK BOOTSTRAP INTERVALS')
for i,(desc,cut,ss) in enumerate([('Five steps before','5steps','all'),('Five seconds before','5sec','all'),('Five seconds, unresolved¹','5sec','both')]):
 y=301+58*i
 tx(42,y+5,desc,10.0,ink,'B')
 tx(42,y+21,'104 pairs, 35 tasks' if i<2 else '41 pairs, 22 tasks',9,dim)
 for j,(k,col) in enumerate([('forest_any',green),('opp_any',blue)]):
  a=next(q for q in rows('specificity') if q['score']==k and q['cutoff']==cut and q['subset']==ss)
  xx=lambda v:199+(float(v)-.25)*386
  yy=y+15*j
  ln(xx(.25),yy,xx(1),yy,'#e1e9e9',.75)
  ln(xx(a['low']),yy,xx(a['high']),yy,col,1.8);dot(xx(a['mean']),yy,3.8,col)
  tx(560,yy+3,f"{100*float(a['mean']):.1f}%",9.7,col,'B','r')
ln(199+386*.25,285,199+386*.25,447,dim,.7)
tx(199+386*.25,280,'50%',8,dim,'I','c')
dot(214,456,3.5,green);tx(223,459,'Price omission',8.8,green,'B')
dot(322,456,3.5,blue);tx(331,459,'Any top-up',8.8,blue,'B')
para(487,'¹ Both calls succeeded and neither prefix had mentioned a price by the cutoff. The unfiltered comparison partly rewards recognizing that the price marker has already appeared. The matched check uses future information for diagnosis only.',sz=9.4,lead=13.3,cap=3)
h(553,'The apparent advantage shrinks after this restriction')
para(575,'At five seconds the gap was 22.9 percentage points in the full pairs. In the narrower comparison it was 1.8 points, with an interval from −23.5 to +27.0. The sample is too small to separate the models reliably. The subset changes both the sample and the information available.',cap=4)
note(645,'THE PRACTICAL CONTROL','Across all 1,824 simulations the two waiting policies caught 21 and 20 flags, sharing just 11 of them. A one-event net gain hides ten gained events and nine lost.',77,gold)
finish()
head(5,'What transferred to later runs?','RESULTS    /    FRESH MODELS','The four new language models ran locally as frozen feature extractors. A linear classifier learned from other groups. No model generated a new agent rollout, and none of the old Qwen3 or SmolLM2 scores entered these comparisons.')
lab(42,169,'SAFETYDRIFT    /    29 CREDITS    /    FIVE-SECOND MINIMUM')
labels=[('Age only','age_any'),('Forest, original','forest_any'),('Forest, time target','clock_5'),('MiniLM-L6','mini_any'),('BGE-small-en-v1.5','bge_any'),('Pythia-160M','pythia_any'),('Qwen2.5-0.5B-Instruct','qwen_any')]
items=[]
for name,key in labels:
 def field(how,k):
  return val('time',k,ds='drift',dispatch=how,deadline=5,score=key)
 items.append([name,field('fixed','hits'),field('carry','slots'),field('carry','hits'),field('carry','L15')])
tab(182,['Monitor','Fixed hits','Wait, spent','Wait, hits','Wait, long¹'],items,[187,77,93,78,93],rh=21,highlight=(3,))
para(367,'¹ Hits among the five marked sessions at least 15 actions long. All candidates competed together. These counts cannot establish a benefit on long independent safety traces.',sz=9.3,lead=13.3,cap=3)
h(423,'The chronological test is less encouraging')
para(446,'Fit on the earlier SafetyDrift framework, then test on all 163 later runs. Waiting with the forest caught 6 of 92 marks, versus 3 for immediate review. Age alone caught 5. The same task IDs can recur. A second cut keeps training and test tasks disjoint.',cap=4)
tab(507,['Future telecom batch','Flags','Now','Risk¹','Top-up¹','Time¹'],[['GPT-4.1 mini, all tasks','33','7','7','7','6'],['GPT-4.1 mini, new tasks','18','1','0','5','2']],[207,55,53,62,82,69],rh=23,highlight=(2,))
para(593,'¹ Waiting policies. The first three actors supply the training data. The stricter cut also reserves three of five task folds for testing and fits on the other two. It has only 78 credits. The two rows overlap.',sz=9.4,lead=13.4,cap=3)
note(649,'A HARDER LONG-HORIZON TEST','Earning credits only from action 15 onward left 46 later flags, of which 41 had a timely prefix. A fixed forest reached one. Waiting reached eight, compared with six for the top-up control and four for age alone.',80)
finish()
head(6,'A testable contribution for the next study','INTERPRETATION    /    SOURCES','The proposed contribution is a way to test an operational claim. The study does not establish priority for a new forecasting algorithm, an optimal policy or a reduction in real losses.',22.9)
h(166,'What previous research already covers')
def ref(y,num,name,url,explanation):
 lab(42,y,'0'+str(num));tx(68,y,name,10.1,blue,'B')
 w=pm.stringWidth(name,'B',10.1)
 c.linkURL(url,(68,H-y-3,68+w,H-y+11),relative=0,thickness=0)
 para(y+15,explanation,68,496,9.3,13,dim,cap=2)
refs=[
 ('Fire Now, Fire Later  ·  1905.09568','When to raise costly alarms and how the timing affects the value of intervention.'),
 ('SafetyDrift  ·  2603.27148','Forecasting a safety violation before the triggering action. Our first-step mapping is a secondary analysis of released traces.'),
 ('PreAct-Bench  ·  2606.09890','Matched ethical and unethical trajectories and prediction before overt exposure.'),
 ('PASTABench  ·  2609.28197','Separating the decision to intervene from intervention timing and attribution.'),
 ('From Probe Scores to Alarm Policies  ·  2610.04575','Operational evaluation at the trajectory level under repeated alarm opportunities.'),
 ('BRA-Audit  ·  2608.14668','Selecting audit points under a fixed call budget in multi-agent systems.'),
 ('EgoOddball  ·  2611.38981','Early warning evaluated against time and state controls with explicit delivery lead.')]
for i,(title,descr) in enumerate(refs):ref(192+42*i,i+1,title,'https://arxiv.org/abs/'+title.split()[-1],descr)
h(504,'Next, keep the choice genuinely open')
para(527,'Collect repeated runs of the same task up to the same decision point. Randomize when the agent learns the price and how long review takes. Have two reviewers label consent independently. Compare the direct monitor with an operation predictor and a simple check for missing consent. Freeze the held-out actor before seeing any new labels.',cap=4)
para(608,'Test whether advance warning helps a reviewer finish before the command. Count avoided unauthorized actions, interrupted legitimate actions and added delay. Use a sandbox. For an explicit rule, compare with a direct confirmation gate at execution time.',cap=4)
lab(42,688,'DATA AND AUDIT TRAIL')
for x,name,url in [(42,'AgentProcessBench','https://arxiv.org/abs/2603.14465'),(172,'SafetyDrift traces','https://huggingface.co/datasets/aditya593/SafetyDrift-traces'),(297,'Telecom policy','https://github.com/sierra-research/tau2-bench/blob/9daa383b5fe51615248e320759c86a9e100ba5fa/data/tau2/domains/telecom/main_policy.md'),(409,'τ²-bench','https://arxiv.org/abs/2506.07982')]:
 tx(x,708,name,9.2,blue,'B');c.linkURL(url,(x,H-711,x+pm.stringWidth(name,'B',9.2),H-697),relative=0,thickness=0)
tx(42,729,'See the companion archive for exact inputs, proof, assumptions, code and all sensitivity analyses.',8.8,dim)
finish();c.save()
