"""Decimal80 charge features, full NNLS faces and separate metric calculation."""

from decimal import Decimal as D,localcontext

KNOTS=tuple(D(x) for x in ('0','.25','.5','.75','1','1.25','1.5','1.75'))
def number(x):return D.from_float(x) if type(x) is float else D(x)


def features(record,tau):
    with localcontext() as ctx:
        ctx.prec=80;t=list(map(number,record['t']));i=list(map(number,record['i']));q=z=D(0);rows=[];charges=[]
        for j in range(len(t)):
            if j:
                dt=t[j]-t[j-1];q+=dt*(i[j-1]+i[j])/7200
                if tau is not None:
                    constant=number(tau);e=(-dt/constant).exp();slope=(i[j]-i[j-1])/dt
                    z=e*z+(1-e)*i[j-1]+slope*(dt-constant*(1-e))
            basis=[min(max(q-a,D(0)),b-a) for a,b in zip(KNOTS,KNOTS[1:])]+[max(q-KNOTS[-1],D(0))]
            rows.append([*basis,i[j]-i[0]]+([] if tau is None else [z]));charges.append(q)
        return rows,charges


def linear(matrix,rhs):
    a=[row[:]+[v] for row,v in zip(matrix,rhs)];n=len(a)
    for j in range(n):
        pivot=max(range(j,n),key=lambda k:abs(a[k][j]))
        if abs(a[pivot][j])<D('1e-45'):raise ArithmeticError('reference rank guard')
        a[j],a[pivot]=a[pivot],a[j];scale=a[j][j];a[j]=[v/scale for v in a[j]]
        for k in range(n):
            if k!=j:
                scale=a[k][j];a[k]=[v-scale*w for v,w in zip(a[k],a[j])]
    return [row[-1] for row in a]


def solve(records,tau):
    with localcontext() as ctx:
        ctx.prec=80;dim=9 if tau is None else 10;G=[[D(0)]*dim for _ in range(dim)];b=[D(0)]*dim;yy=D(0)
        for r in records:
            X,_=features(r,tau);weight=D(1)/(len(X)-1);anchor=number(r['v'][0])
            for x,v in zip(X[1:],r['v'][1:]):
                y=anchor-number(v);yy+=weight*y*y
                for j in range(dim):
                    b[j]+=weight*x[j]*y
                    for k in range(dim):G[j][k]+=weight*x[j]*x[k]
        active=[j for j in range(dim) if G[j][j]>0];candidates=[];counts={'rank_refused':0,'negative_refused':0,'KKT_refused':0,'admitted':0}
        for mask in range(1<<len(active)):
            free=[j for bit,j in enumerate(active) if mask&(1<<bit)]
            try:values=linear([[G[j][k] for k in free] for j in free],[b[j] for j in free])
            except ArithmeticError:counts['rank_refused']+=1;continue
            if any(v<0 for v in values):counts['negative_refused']+=1;continue
            beta=[D(0)]*dim
            for j,v in zip(free,values):beta[j]=v
            grad=[sum((G[j][k]*beta[k] for k in range(dim)),D(0))-b[j] for j in range(dim)]
            if any(abs(grad[j])>D('1e-45') for j in free) or any(grad[j]<D('-1e-45') for j in active if j not in free):counts['KKT_refused']+=1;continue
            loss=(yy-2*sum((v*w for v,w in zip(beta,b)),D(0))+sum((beta[j]*G[j][k]*beta[k] for j in range(dim) for k in range(dim)),D(0)))/len(records)
            counts['admitted']+=1;candidates.append((loss,mask,beta,grad))
        if not candidates:raise ArithmeticError('no independently admitted NNLS face')
        loss,mask,beta,gradient=min(candidates,key=lambda v:(v[0],v[1]))
        return {'coefficients':list(map(str,beta)),'macro_training_MSE_V2':str(loss),'mask':mask,'gradient':list(map(str,gradient)),
                'faces_attempted':1<<len(active),'face_counts':counts,'unobserved_columns_fixed_zero':[j for j in range(dim) if j not in active]}


def predict(record,coefficients,tau):
    with localcontext() as ctx:
        ctx.prec=80;beta=list(map(D,coefficients));X,_=features(record,tau)
        return [number(record['v'][0])-sum((a*b for a,b in zip(x,beta)),D(0)) for x in X]


def energy(t,v,i):
    with localcontext() as ctx:
        ctx.prec=80;t=list(map(number,t));v=list(map(number,v));i=list(map(number,i));total=D(0)
        for j in range(len(t)-1):
            dt=t[j+1]-t[j];vm=(v[j]+v[j+1])/2;im=(i[j]+i[j+1])/2
            total+=dt*(v[j]*i[j]+4*vm*im+v[j+1]*i[j+1])/21600
        return total


def score(records,coefficients,tau,domain):
    with localcontext() as ctx:
        ctx.prec=80;rows=[];lo,hi=map(number,domain)
        for r in records:
            pred=predict(r,coefficients,tau);_,charge=features(r,tau);errors=[a-number(v) for a,v in zip(pred[1:],r['v'][1:])]
            mse=sum((e*e for e in errors),D(0))/len(errors);observed=energy(r['t'],r['v'],r['i']);modeled=energy(r['t'],pred,r['i'])
            rows.append({'predictions':pred,'MSE_V2':mse,'RMSE_V':mse.sqrt(),'maximum_absolute_error_V':max(map(abs,errors)),'mean_error_V':sum(errors,D(0))/len(errors),
                         'source_sample_linear_energy_Wh':observed,'predicted_sample_linear_energy_Wh':modeled,'terminal_energy_relative_error':modeled/observed-1,
                         'minimum_incremental_charge_Ah':min(charge),'maximum_incremental_charge_Ah':max(charge),
                         'scored_charge_domain_extrapolation_samples':sum(q<lo-D('1e-10') or q>hi+D('1e-10') for q in charge[1:])})
        mse=sum((r['MSE_V2'] for r in rows),D(0))/len(rows)
        return {'rows':rows,'macro_MSE_V2':mse,'macro_RMSE_V':mse.sqrt(),'maximum_absolute_error_V':max(r['maximum_absolute_error_V'] for r in rows),
                'maximum_absolute_terminal_energy_relative_error':max(abs(r['terminal_energy_relative_error']) for r in rows),'scored_charge_domain_extrapolation_samples':sum(r['scored_charge_domain_extrapolation_samples'] for r in rows)}
