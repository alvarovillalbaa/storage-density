"""Equal-record-weight passive least squares with two-pass QR active sets."""
import math
import model

def solve(records,tau=None):
    raw=[];targets=[];weights=[]
    for r in records:
        X=model.features(r,tau);count=len(X)-1
        for x,v in zip(X[1:],r['v'][1:]):raw.append(x);targets.append(v-r['v'][0]);weights.append(1/count)
    dim=len(raw[0]);scales=[math.sqrt(math.fsum(w*x[j]*x[j] for x,w in zip(raw,weights))) for j in range(dim)]
    if any(s<=0 for s in scales):raise ArithmeticError('zero feature norm')
    columns=[[x[j]*math.sqrt(w)/scales[j] for x,w in zip(raw,weights)] for j in range(dim)];y=[v*math.sqrt(w) for v,w in zip(targets,weights)];constrained=list(range(2,dim));candidates=[]
    for mask in range(1<<len(constrained)):
        free=[0,1]+[j for bit,j in enumerate(constrained) if mask&(1<<bit)];Q=[];upper=[[0.]*len(free) for _ in free]
        try:
            for k,j in enumerate(free):
                v=columns[j][:]
                for _ in range(2):
                    for a,q in enumerate(Q):
                        projection=math.fsum(b*c for b,c in zip(q,v));upper[a][k]+=projection;v=[b-projection*c for b,c in zip(v,q)]
                norm=math.sqrt(math.fsum(v0*v0 for v0 in v))
                if norm<=1e-10:raise ArithmeticError('registered QR rank guard')
                upper[k][k]=norm;Q.append([v0/norm for v0 in v])
            rhs=[math.fsum(a*b for a,b in zip(q,y)) for q in Q];scaled=[0.]*dim;solution=[0.]*len(free)
            for k in reversed(range(len(free))):solution[k]=(rhs[k]-math.fsum(upper[k][j]*solution[j] for j in range(k+1,len(free))))/upper[k][k]
            for j,value in zip(free,solution):scaled[j]=value
            beta=[v/s for v,s in zip(scaled,scales)]
            if any(beta[j]<0 for j in constrained):continue
            residual=[math.fsum(scaled[j]*columns[j][k] for j in free)-y[k] for k in range(len(y))];gradient=[math.fsum(a*b for a,b in zip(c,residual)) for c in columns]
            if any(abs(gradient[j])>1e-9 for j in free) or any(gradient[j]<-1e-9 for j in constrained if j not in free):continue
            loss=math.fsum(v*v for v in residual)/len(records)
            candidates.append({'mask':mask,'free_columns':free,'coefficients':[format(v,'.17g') for v in beta],'macro_training_MSE_V2':format(loss,'.17g'),'scaled_normal_gradient':[format(v,'.17g') for v in gradient],'QR_diagonal':[format(upper[k][k],'.17g') for k in range(len(free))]})
        except ArithmeticError:continue
    if not candidates:raise ArithmeticError('no admitted passive least-squares active set')
    chosen=min(candidates,key=lambda v:(float(v['macro_training_MSE_V2']),v['mask']))
    return {'tau_s':None if tau is None else format(tau,'.17g'),'coefficient_order':['charge_trend_V_per_Ah','quadratic_trend_V_per_Ah2','R0_ohm']+([] if tau is None else ['Rp_ohm']),'chosen':chosen,'admitted_active_sets':candidates,'training_records':len(records),'training_samples':len(raw),'feature_scales':[format(v,'.17g') for v in scales]}
