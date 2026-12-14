"""Independent Decimal features,normal-equation active sets and metrics."""
from decimal import Decimal as D,localcontext

def number(x):return D.from_float(x) if type(x) is float else D(x)
def features(record,tau=None):
    with localcontext() as ctx:
        ctx.prec=80;t=list(map(number,record['t']));i=list(map(number,record['i']));tau=None if tau is None else D(tau);q=z=D(0);rows=[]
        for j in range(len(t)):
            if j:
                dt=t[j]-t[j-1];q+=dt*(i[j-1]+i[j])/7200
                if tau is not None:
                    decay=(-dt/tau).exp();slope=(i[j]-i[j-1])/dt
                    z=decay*z+(1-decay)*i[j-1]+slope*(dt-tau*(1-decay))
            rows.append([q,q*q,-(i[j]-i[0])]+([] if tau is None else [-z]))
        return rows

def linear(matrix,rhs):
    a=[row[:]+[value] for row,value in zip(matrix,rhs)];n=len(a)
    for j in range(n):
        pivot=max(range(j,n),key=lambda k:abs(a[k][j]))
        if abs(a[pivot][j])<D('1e-45'):raise ArithmeticError('reference rank guard')
        a[j],a[pivot]=a[pivot],a[j];scale=a[j][j];a[j]=[v/scale for v in a[j]]
        for k in range(n):
            if k!=j:
                scale=a[k][j];a[k]=[v-scale*w for v,w in zip(a[k],a[j])]
    return [row[-1] for row in a]

def solve(records,tau=None):
    with localcontext() as ctx:
        ctx.prec=80;dim=3 if tau is None else 4;G=[[D(0)]*dim for _ in range(dim)];b=[D(0)]*dim;yy=D(0)
        for r in records:
            X=features(r,tau);v0=number(r['v'][0]);weight=D(1)/(len(X)-1)
            for x,v in zip(X[1:],r['v'][1:]):
                y=number(v)-v0;yy+=weight*y*y
                for j in range(dim):
                    b[j]+=weight*x[j]*y
                    for k in range(dim):G[j][k]+=weight*x[j]*x[k]
        candidates=[]
        for mask in range(1<<(dim-2)):
            free=[0,1]+[j for j in range(2,dim) if mask&(1<<(j-2))]
            try:sol=linear([[G[j][k] for k in free] for j in free],[b[j] for j in free])
            except ArithmeticError:continue
            beta=[D(0)]*dim
            for j,v in zip(free,sol):beta[j]=v
            if any(v<0 for v in beta[2:]):continue
            gradient=[sum((G[j][k]*beta[k] for k in range(dim)),D(0))-b[j] for j in range(dim)]
            if any(gradient[j]<D('-1e-45') for j in range(2,dim) if j not in free):continue
            loss=(yy-2*sum((a*c for a,c in zip(beta,b)),D(0))+sum((beta[j]*G[j][k]*beta[k] for j in range(dim) for k in range(dim)),D(0)))/len(records)
            candidates.append((loss,mask,beta,gradient))
        if not candidates:raise ArithmeticError('no passive reference fit')
        loss,mask,beta,gradient=min(candidates,key=lambda v:(v[0],v[1]));return {'coefficients':list(map(str,beta)),'macro_training_MSE_V2':str(loss),'mask':mask,'normal_gradient':list(map(str,gradient))}

def predict(record,coefficients,tau=None):
    with localcontext() as ctx:
        ctx.prec=80;beta=list(map(D,coefficients));v0=number(record['v'][0]);return [v0+sum((a*b for a,b in zip(x,beta)),D(0)) for x in features(record,tau)]

def energy(t,v,i):
    with localcontext() as ctx:
        ctx.prec=80;t=list(map(number,t));v=list(map(number,v));i=list(map(number,i));total=D(0)
        for j in range(len(t)-1):
            vm=(v[j]+v[j+1])/2;im=(i[j]+i[j+1])/2;total+=(t[j+1]-t[j])*(v[j]*i[j]+4*vm*im+v[j+1]*i[j+1])/21600
        return total

def score(records,coefficients,tau=None):
    with localcontext() as ctx:
        ctx.prec=80;rows=[]
        for r in records:
            pred=predict(r,coefficients,tau);err=[a-number(b) for a,b in zip(pred[1:],r['v'][1:])];mse=sum((e*e for e in err),D(0))/len(err);source=energy(r['t'],r['v'],r['i']);modeled=energy(r['t'],pred,r['i'])
            rows.append({'predictions':pred,'MSE_V2':mse,'RMSE_V':mse.sqrt(),'maximum_absolute_error_V':max(map(abs,err)),'mean_error_V':sum(err,D(0))/len(err),'source_sample_linear_energy_Wh':source,'predicted_sample_linear_energy_Wh':modeled,'terminal_energy_relative_error':modeled/source-1})
        macro=sum((r['MSE_V2'] for r in rows),D(0))/len(rows)
        return {'rows':rows,'macro_MSE_V2':macro,'macro_RMSE_V':macro.sqrt(),'maximum_absolute_error_V':max(r['maximum_absolute_error_V'] for r in rows),'maximum_absolute_terminal_energy_relative_error':max(abs(r['terminal_energy_relative_error']) for r in rows)}
