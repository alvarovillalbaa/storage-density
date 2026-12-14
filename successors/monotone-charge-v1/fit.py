"""Bounded exhaustive NNLS faces on a normalized Gram system; stdlib only."""

import math
import model


def linear(matrix,rhs):
    a=[row[:]+[v] for row,v in zip(matrix,rhs)];n=len(a)
    for j in range(n):
        pivot=max(range(j,n),key=lambda k:abs(a[k][j]))
        if abs(a[pivot][j])<=1e-12:raise ArithmeticError('normalized Gram rank guard')
        a[j],a[pivot]=a[pivot],a[j]
        for k in range(j+1,n):
            ratio=a[k][j]/a[j][j]
            for z in range(j,n+1):a[k][z]-=ratio*a[j][z]
    answer=[0.]*n
    for j in reversed(range(n)):answer[j]=(a[j][n]-math.fsum(a[j][k]*answer[k] for k in range(j+1,n)))/a[j][j]
    return answer


def nnls(raw,targets,weights):
    if not raw or len(raw)!=len(targets) or len(raw)!=len(weights) or not raw[0]:raise ValueError('paired nonempty regression required')
    dim=len(raw[0])
    if dim>10 or any(len(row)!=dim for row in raw) or any(w<=0 or not math.isfinite(w) for w in weights) or any(not math.isfinite(v) for row in raw for v in row) or any(not math.isfinite(v) for v in targets):raise ValueError('bounded finite regression required')
    scales=[math.sqrt(math.fsum(w*x[j]*x[j] for x,w in zip(raw,weights))) for j in range(dim)]
    active=[j for j,s in enumerate(scales) if s>0];columns={j:[x[j]*math.sqrt(w)/scales[j] for x,w in zip(raw,weights)] for j in active}
    y=[v*math.sqrt(w) for v,w in zip(targets,weights)];yy=math.fsum(v*v for v in y)
    gram={(j,k):math.fsum(a*b for a,b in zip(columns[j],columns[k])) for j in active for k in active}
    rhs={j:math.fsum(a*b for a,b in zip(columns[j],y)) for j in active};counts={'rank_refused':0,'negative_refused':0,'KKT_refused':0,'admitted':0};candidates=[]
    for mask in range(1<<len(active)):
        free=[j for bit,j in enumerate(active) if mask&(1<<bit)]
        try:values=linear([[gram[j,k] for k in free] for j in free],[rhs[j] for j in free])
        except ArithmeticError:counts['rank_refused']+=1;continue
        if any(v<0 for v in values):counts['negative_refused']+=1;continue
        scaled=dict.fromkeys(active,0.);scaled.update(zip(free,values))
        gradient={j:math.fsum(gram[j,k]*scaled[k] for k in active)-rhs[j] for j in active}
        if any(abs(gradient[j])>1e-8 for j in free) or any(gradient[j]<-1e-8 for j in active if j not in free):counts['KKT_refused']+=1;continue
        beta=[scaled[j]/scales[j] if j in active else 0. for j in range(dim)]
        loss=math.fsum(w*(math.fsum(a*b for a,b in zip(row,beta))-target)**2 for row,target,w in zip(raw,targets,weights))/math.fsum(weights)
        counts['admitted']+=1;candidates.append({'mask':mask,'free_columns':free,'coefficients':[format(v,'.17g') for v in beta],
                                               'macro_training_MSE_V2':format(loss,'.17g'),'normalized_gradient':[format(gradient.get(j,0.),'.17g') for j in range(dim)]})
    if not candidates:raise ArithmeticError('no admitted NNLS face')
    return {'chosen':min(candidates,key=lambda v:(float(v['macro_training_MSE_V2']),v['mask'])),'face_counts':counts,
            'faces_attempted':1<<len(active),'feature_scales':[format(v,'.17g') for v in scales],'unobserved_columns_fixed_zero':[j for j in range(dim) if j not in active],
            'zero_model_MSE_V2':format(yy/math.fsum(weights),'.17g')}


def solve(records,tau):
    raw=[];targets=[];weights=[];charge=[]
    for r in records:
        X,q=model.features(r['t'],r['i'],tau);count=len(X)-1;charge.extend(q)
        for x,v in zip(X[1:],r['v'][1:]):raw.append(x);targets.append(r['v'][0]-v);weights.append(1/count)
    return {**nnls(raw,targets,weights),'tau_s':tau,'training_records':len(records),'training_samples':len(raw),
            'training_charge_domain_Ah':[min(charge),max(charge)],'coefficient_order':['drop_V_per_Ah_'+str(j) for j in range(8)]+['R0_ohm']+([] if tau is None else ['Rp_ohm'])}
