"""All-root PR mixture states and exact-feasible lower-G phase-split witnesses."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
from pathlib import Path
R=D('8.31446261815324')
SPECIES=('H2_g','O2_g','H2O_g')
def context():return Context(prec=90,rounding=ROUND_HALF_EVEN)
def dec(x):return D(x.numerator)/D(x.denominator)
@lru_cache(maxsize=None)
def parent(relative):
    p=Path(__file__).resolve().parent.parent/relative;spec=importlib.util.spec_from_file_location('phase_parent_'+relative.replace('/','_').replace('.','_'),p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def composition(q):
    if len(q)!=3:raise ValueError('three exact composition fractions required')
    q=tuple(F(v) for v in q)
    if any(v<0 for v in q) or sum(q)!=1:raise ValueError('exact nonnegative composition must sum to1')
    return q
def recipe(extent):
    e=F(extent)
    if not 0<e<1:raise ValueError('strictly interior bulk recipe required')
    return tuple(str(v/(3-e)) for v in (2*(1-e),1-e,2*e))
def state(T,P,q,card,kij):
    """New explicit domain;no predecessor pressure/vapor admission is mutated."""
    with localcontext(context()):
        T,P=D(T),D(P);exact=composition(q);x=[dec(v) for v in exact]
        if not T.is_finite() or not P.is_finite() or not 500<=T<=1000 or not 10000<=P<=5000000:raise ValueError('restricted extended computation domain')
        old=parent('cubic-gas-thermodynamics-v1/eos.py');validator=parent('reactive-mixture-v1/mixture.py');k=validator.validate_kij(kij)
        pure=[old.parameters(T,card['species'][s]) for s in SPECIES];ai=[v[0] for v in pure];bi=[v[2] for v in pure]
        aij=[[(1-k[i][j])*(ai[i]*ai[j]).sqrt() for j in range(3)] for i in range(3)];a=sum((x[i]*x[j]*aij[i][j] for i in range(3) for j in range(3)),D(0));b=sum((v*w for v,w in zip(x,bi)),D(0));A=a*P/(R*T)**2;B=b*P/(R*T);sq=D(2).sqrt();mix=sum((v*v.ln() for v in x if v),D(0));records=[]
        for Z in old.roots(A,B):
            v=Z*R*T/P;pv=-R*T/(v-b)**2+a*(2*v+2*b)/(v*v+2*b*v-b*b)**2
            if abs(pv)<D('1e-40')*max(D(1),P/v):raise ArithmeticError('ambiguous spinodal mechanical classification')
            lr=((Z+(1+sq)*B)/(Z+(1-sq)*B)).ln();gr=Z-1-(Z-B).ln()-A/(2*sq*B)*lr;phi=[]
            for i in range(3):
                derivative=2*sum((x[j]*aij[i][j] for j in range(3)),D(0))/a
                phi.append(bi[i]/b*(Z-1)-(Z-B).ln()-A/(2*sq*B)*(derivative-bi[i]/b)*lr)
            records.append({'Z':Z,'v_m3_mol':v,'p_v_Pa_mol_m3':pv,'g_res_over_RT':gr,'ln_phi':phi,'mixing_G_over_RT':mix+gr,'mechanically_stable':pv<0,'residual_Euler_gap':sum((v*w for v,w in zip(x,phi)),D(0))-gr})
        stable=[i for i,v in enumerate(records) if v['mechanically_stable']]
        if not stable:raise ArithmeticError('no mechanically stable physical root')
        ordered=sorted(stable,key=lambda i:records[i]['mixing_G_over_RT'])
        if len(ordered)>1 and abs(records[ordered[0]]['mixing_G_over_RT']-records[ordered[1]]['mixing_G_over_RT'])<D('1e-45'):raise ArithmeticError('unresolved equal-G same-composition roots')
        return {'composition_exact':[str(v) for v in exact],'roots':records,'selected_index':ordered[0],'selected_is_largest_Z':ordered[0]==len(records)-1,'selection_scope':'Minimum G among mechanically stable roots at this fixed composition only;not global phase stability.'}

def tpd(parent_point,trial_point,trial_index):
    with localcontext(context()):
        z=[dec(F(v)) for v in parent_point['composition_exact']];y=[dec(F(v)) for v in trial_point['composition_exact']]
        if any(v<=0 for v in z):raise ValueError('strictly positive reference composition required')
        root=parent_point['roots'][parent_point['selected_index']];d=[v.ln()+phi for v,phi in zip(z,root['ln_phi'])]
        return trial_point['roots'][trial_index]['mixing_G_over_RT']-sum((v*w for v,w in zip(y,d)),D(0))

def lever(z,y,factor):
    z,y=composition(z),composition(y);factor=F(factor)
    if not 0<factor<1:raise ValueError('strict fractional amount step required')
    maximum=min(a/b for a,b in zip(z,y) if b>0);beta=maximum*factor
    if not 0<beta<1:raise ValueError('invalid finite phase amount')
    remainder=tuple((a-beta*b)/(1-beta) for a,b in zip(z,y))
    if any(v<0 for v in remainder) or sum(remainder)!=1:raise ArithmeticError('infeasible complement')
    assert all(beta*b+(1-beta)*r==a for a,b,r in zip(z,y,remainder))
    return str(beta),[str(v) for v in remainder]

def split_delta(parent_point,daughter_point,daughter_index,remainder_point,beta):
    with localcontext(context()):
        b=dec(F(beta));return b*daughter_point['roots'][daughter_index]['mixing_G_over_RT']+(1-b)*remainder_point['roots'][remainder_point['selected_index']]['mixing_G_over_RT']-parent_point['roots'][parent_point['selected_index']]['mixing_G_over_RT']
