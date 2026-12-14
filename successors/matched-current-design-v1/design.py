"""Exact held-current features and orthogonal nuisance projection."""
from fractions import Fraction as Q
from itertools import combinations

def patterns():
    out=[]
    for selected in combinations(range(12),6):
        bits=['0']*12
        for j in selected:bits[j]='1'
        out.append(''.join(bits))
    return sorted(out)

def resources(pattern):
    if len(pattern)!=12 or set(pattern)-{'0','1'} or pattern.count('1')!=6:raise ValueError('twelve slots with six high/six zero required')
    return {'horizon_s':600,'peak_current_A':2,'charge_As':600,'current_squared_integral_A2s':1200,'scored_samples':12}

def features(pattern,a,amplitude=Q(2)):
    a,amplitude=Q(a),Q(amplitude)
    if not 0<a<1 or amplitude<=0 or not pattern or set(pattern)-{'0','1'}:raise ValueError('binary input,positive amplitude and0<a<1 required')
    charge=Q(0);state=Q(0);target=[];cols=[[],[],[],[]]
    for k,bit in enumerate(pattern,1):
        current=amplitude*int(bit);charge+=Q(int(bit),6)
        state=a*state+(1-a)*current;target.append(state)
        for col,value in zip(cols,(charge,charge*charge,Q(int(bit)),1-a**k),strict=True):col.append(value)
    return target,cols

def dot(a,b):return sum((x*y for x,y in zip(a,b,strict=True)),Q(0))

def profile(target,columns):
    if not target or any(len(c)!=len(target) for c in columns):raise ValueError('nonempty common observation rows required')
    basis=[]
    for column in columns:
        v=list(map(Q,column))
        for previous,norm in basis:
            coefficient=dot(v,previous)/norm;v=[x-coefficient*y for x,y in zip(v,previous,strict=True)]
        norm=dot(v,v)
        if norm:basis.append((v,norm))
    residual=list(map(Q,target))
    for previous,norm in basis:
        coefficient=dot(residual,previous)/norm;residual=[x-coefficient*y for x,y in zip(residual,previous,strict=True)]
    return dot(residual,residual)/len(target),len(basis)

def evaluate(pattern,retentions):
    resources(pattern);known=[];free=[];rank_known=[];rank_free=[]
    for a in retentions:
        target,cols=features(pattern,a)
        g,r=profile(target,cols[:3]);known.append(g);rank_known.append(r)
        g,r=profile(target,cols);free.append(g);rank_free.append(r)
    if any(a<b or b<0 for a,b in zip(known,free,strict=True)):raise AssertionError('nuisance subset relation')
    return {'pattern':pattern,'gain_known_initial_A2':known,'gain_free_initial_A2':free,
            'nuisance_rank_known':rank_known,'nuisance_rank_free':rank_free,
            'worst_gain_known_initial_A2':min(known),'worst_gain_free_initial_A2':min(free)}

def optimum(rows,key):
    if not rows:raise ValueError('nonempty declared library required')
    best=max(r[key] for r in rows)
    return {'gain_A2':best,'all_maximizing_patterns':[r['pattern'] for r in rows if r[key]==best]}
