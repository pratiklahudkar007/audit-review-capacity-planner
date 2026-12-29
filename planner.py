"""Synthetic audit queue allocation, no real identities or risk estimates."""
import numpy as np
from scipy.optimize import linear_sum_assignment
from collections import Counter
SKILLS=('financial','privacy','model','procurement')
HORIZON=5
ANALYSTS=(
 ('A1',('financial','procurement')),('A2',('privacy',)),
 ('A3',('model','privacy')),('A4',('financial',)),
 ('A5',('procurement','model')),('A6',('financial','privacy','procurement')))
def make_cases(seed=271,n=144):
    rng=np.random.default_rng(seed)
    cases=[]
    for i in range(n):
        skill=SKILLS[int(rng.choice(4,p=[.34,.24,.17,.25]))]
        release=int(rng.integers(1,4))
        deadline=int(min(HORIZON,release+rng.integers(0,4)))
        value=int(rng.integers(5,101))
        # Prior involvement creates an independence restriction, with some unassigned.
        owner=ANALYSTS[int(rng.integers(0,len(ANALYSTS)))][0] if rng.random()<.65 else None
        cases.append(dict(case=f'F-{i+1:04}',skill=skill,release=release,deadline=deadline,value=value,excluded=owner))
    return cases

def make_slots(capacity=3,absence='none'):
    return [dict(slot=f'{a}-D{day}-{j+1}',analyst=a,skills=skills,day=day)
            for a,skills in ANALYSTS for day in range(1,HORIZON+1)
            if not (absence==a and day>=3)
            for j in range(capacity)]

def valid(c,s):
    return (c['release']<=s['day']<=c['deadline'] and c['skill'] in s['skills'] and c['excluded']!=s['analyst'])

def greedy(cases,slots):
    remaining=set(range(len(slots)))
    picked={}
    for c in sorted(cases,key=lambda x:(-x['value'],x['deadline'],x['case'])):
        feasible=[i for i in remaining if valid(c,slots[i])]
        if feasible:
            i=min(feasible,key=lambda i:(slots[i]['day'],len(slots[i]['skills']),slots[i]['slot']))
            picked[c['case']]=slots[i];remaining.remove(i)
    return picked

def optimize(cases,slots):
    # One row per case; one column per physical slot plus N unique dummy choices.
    # Integer lexicographic objective: maximize total value, then minimize day sum.
    n,m=len(cases),len(slots)
    if not n:return {}
    factor=HORIZON*n+1
    cost=np.zeros((n,m+n),dtype=np.int64)
    cost[:,:m]=10**9
    for i,c in enumerate(cases):
        for j,s in enumerate(slots):
            if valid(c,s):cost[i,j]=-c['value']*factor+s['day']
    row,col=linear_sum_assignment(cost)
    return {cases[i]['case']:slots[j] for i,j in zip(row,col) if j<m and cost[i,j]<0}

def reasons(c,slots,picked):
    pool=[s for s in slots if c['release']<=s['day']<=c['deadline']]
    if not pool:return 'No time window capacity'
    pool=[s for s in pool if c['skill'] in s['skills']]
    if not pool:return 'No specialist in window'
    pool=[s for s in pool if c['excluded']!=s['analyst']]
    if not pool:return 'Independence restriction'
    return 'Competing demand' if all(s['slot'] in picked for s in pool) else 'Not selected'

def summarize(cases,slots,assignment):
    occupied={s['slot'] for s in assignment.values()}
    rows=[]
    for c in cases:
        s=assignment.get(c['case'])
        rows.append(dict(**c,analyst=s['analyst'] if s else None,day=s['day'] if s else None,
                         slot=s['slot'] if s else None,reason='Scheduled' if s else reasons(c,slots,occupied)))
    n=len(assignment); total=sum(x['value'] for x in cases)
    return dict(scheduled=n,total_cases=len(cases),captured_value=sum(x['value'] for x in rows if x['slot']),
                total_value=total,slots=len(slots),utilization=n/len(slots) if slots else 0,
                avg_wait=float(np.mean([x['day']-x['release'] for x in rows if x['slot']])) if n else None,
                unscheduled_reasons=dict(Counter(x['reason'] for x in rows if not x['slot'])),
                workload=[dict(analyst=a,days=[sum(x['analyst']==a and x['day']==d for x in rows) for d in range(1,6)]) for a,_ in ANALYSTS],
                by_skill=[dict(skill=k,total=sum(x['skill']==k for x in rows),scheduled=sum(x['skill']==k and x['slot'] is not None for x in rows)) for k in SKILLS],
                rows=rows)

def evaluate(seed=271,n=144,capacity=3,absence='none'):
    cases=make_cases(seed,n);slots=make_slots(capacity,absence)
    return dict(seed=seed,capacity=capacity,absence=absence,methods={
        'greedy':summarize(cases,slots,greedy(cases,slots)),
        'optimal':summarize(cases,slots,optimize(cases,slots))})

def benchmark():
    out={}
    for name,cap,absent in [('baseline',3,'none'),('absence',3,'A3'),('tight',2,'none')]:
        default=evaluate(capacity=cap,absence=absent)
        for x in default['methods'].values():x.pop('rows')
        runs=[evaluate(seed=1700+j,capacity=cap,absence=absent) for j in range(24)]
        means={k:{metric:float(np.mean([r['methods'][k][metric] for r in runs])) for metric in ('scheduled','captured_value','utilization','avg_wait')} for k in ('greedy','optimal')}
        out[name]={'holdout':default,'replicated_means':means,
                   'optimal_value_at_least_greedy':sum(r['methods']['optimal']['captured_value']>=r['methods']['greedy']['captured_value'] for r in runs)}
    return {'cases_per_run':144,'replicates':24,'results':out}
if __name__=='__main__':
    import json
    print(json.dumps(benchmark(),indent=2,allow_nan=False))
