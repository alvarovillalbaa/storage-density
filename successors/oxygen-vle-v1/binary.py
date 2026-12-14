"""Nonreacting O2/water coexistence and source-like apparent-Henry diagnostics."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path

p=Path(__file__).resolve().parent.parent/'oxygen-observation-v1/oxygen.py'
spec=importlib.util.spec_from_file_location('binary_oxygen_parent_reference',p)
parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
eos=parent.henry.eos
R=D('8.31446261815324');SPECIES=('H2_g','O2_g','H2O_g')


def context():return Context(prec=90,rounding=ROUND_HALF_EVEN)
def dec(q):
    q=F(q);return D(q.numerator)/D(q.denominator)


def state(T,P,oxygen,card,kij):
    """New bounded binary domain;no parent pressure gate is changed."""
    with localcontext(context()):
        T,P=D(T),D(P);f=F(oxygen)
        if not T.is_finite() or not P.is_finite() or not 500<=T<=600 or not 10000<=P<=12500000 or not 0<=f<=1:raise ValueError('bounded new binary T/P/composition domain required')
        k=D(kij)
        if not k.is_finite() or abs(k)>D('.05'):raise ValueError('bounded authored O2/water interaction required')
        exact=[F(0),f,1-f];x=[dec(v) for v in exact]
        pure=[eos.parameters(T,card['species'][s]) for s in SPECIES];ai=[v[0] for v in pure];bi=[v[2] for v in pure]
        cross=[[(1-(k if {i,j}=={1,2} else 0))*(ai[i]*ai[j]).sqrt() for j in range(3)] for i in range(3)]
        am=sum((x[i]*x[j]*cross[i][j] for i in range(3) for j in range(3)),D(0));bm=sum(a*b for a,b in zip(x,bi));A=am*P/(R*T)**2;B=bm*P/(R*T);sq=D(2).sqrt();mix=sum((a*a.ln() for a in x if a),D(0));rows=[]
        for Z in eos.roots(A,B):
            v=Z*R*T/P;pv=-R*T/(v-bm)**2+am*(2*v+2*bm)/(v*v+2*bm*v-bm*bm)**2
            lr=((Z+(1+sq)*B)/(Z+(1-sq)*B)).ln();gr=Z-1-(Z-B).ln()-A*lr/(2*sq*B)
            phi=[bi[i]/bm*(Z-1)-(Z-B).ln()-A*lr/(2*sq*B)*(2*sum(x[j]*cross[i][j] for j in range(3))/am-bi[i]/bm) for i in range(3)]
            rows.append(dict(Z=Z,v_m3_mol=v,p_v=pv,mechanically_stable=pv<0,ln_phi=phi,mixing_G_over_RT=mix+gr))
        if not any(r['mechanically_stable'] for r in rows):raise ArithmeticError('no mechanically stable binary root')
        return dict(composition_exact=list(map(str,exact)),roots=rows)


def branch(T,P,x,card,kij,dense):
    p=state(T,P,x,card,kij);stable=[i for i,r in enumerate(p['roots']) if r['mechanically_stable']];i=stable[0] if dense else stable[-1]
    return dict(point=p,index=i,**p['roots'][i])


def matrix(k):return [['0','0','0'],['0','0',str(k)],['0',str(k),'0']]
def logit(x):
    x=D(x)
    if not 0<x<1:raise ValueError('interior fraction required')
    return (x/(1-x)).ln()
def logistic(u):return 1/(1+(-u).exp())


def solve(branch_fn,seed,max_iterations=80,tolerance='1e-50'):
    """Damped two-variable Newton in logits;the callback supplies phase properties."""
    with localcontext(context()):
        u=[logit(v) for v in seed]
        def evaluate(values):
            x,y=map(logistic,values)
            if not D('1e-8')<x<D('.2') or not D('.05')<y<D('.99') or y-x<D('.01'):raise ValueError('distinct oxygen-poor liquid and oxygen-rich vapor required')
            L,V=branch_fn(x,True),branch_fn(y,False)
            residual=[x.ln()+L['ln_phi'][1]-y.ln()-V['ln_phi'][1],(1-x).ln()+L['ln_phi'][2]-(1-y).ln()-V['ln_phi'][2]]
            return residual,x,y,L,V
        history=[]
        for iteration in range(max_iterations):
            f,x,y,L,V=evaluate(u);norm=max(map(abs,f));history.append(norm)
            if norm<D(tolerance):return dict(liquid_O2_fraction=str(x),vapor_O2_fraction=str(y),liquid=L,vapor=V,log_fugacity_residual=f,iterations=iteration+1,residual_history=history)
            h=D('1e-9');columns=[]
            for j in range(2):
                plus=list(u);minus=list(u);plus[j]+=h;minus[j]-=h
                a=evaluate(plus)[0];b=evaluate(minus)[0];columns.append([(v-w)/(2*h) for v,w in zip(a,b)])
            a,b=columns[0][0],columns[1][0];c,d=columns[0][1],columns[1][1];det=a*d-b*c
            if abs(det)<D('1e-40'):raise ArithmeticError('singular binary Newton system')
            step=[(-d*f[0]+b*f[1])/det,(c*f[0]-a*f[1])/det];alpha=D(1)
            for _ in range(60):
                trial=[v+alpha*w for v,w in zip(u,step)]
                try:new=evaluate(trial)[0]
                except (ValueError,ArithmeticError):alpha/=2;continue
                if max(map(abs,new))<norm:u=trial;break
                alpha/=2
            else:raise ArithmeticError('binary Newton line search exhausted')
        raise ArithmeticError('binary Newton budget exhausted')


def parcel(x,y):
    x,y=F(x),F(y);beta=F(1,2);L=[F(0),(1-beta)*x,(1-beta)*(1-x)];V=[F(0),beta*y,beta*(1-y)];z=[a+b for a,b in zip(L,V)]
    return dict(vapor_fraction_exact=str(beta),liquid_amounts_exact=list(map(str,L)),vapor_amounts_exact=list(map(str,V)),bulk_amounts_exact=list(map(str,z)),scope='Constructed one-mole midpoint parcel for algebraic conservation only;not experimental phase amounts')


def decomposition(P,psat,x,y,liquid_log_phi,infinite_log_phi,vapor_log_phi,pure_O2_log_phi):
    P,psat,x,y=map(D,(P,psat,x,y))
    if not 0<psat<P or not 0<x<y<1:raise ValueError('positive source-like gas fraction and distinct phases required')
    ys=1-psat/P;kinf=P*D(infinite_log_phi).exp();kfinite=P*D(liquid_log_phi).exp();kapp=D(pure_O2_log_phi).exp()*(P-psat)/x
    terms=[D(liquid_log_phi)-D(infinite_log_phi),D(pure_O2_log_phi)-D(vapor_log_phi),(ys/y).ln()]
    return dict(infinite_liquid_kH_Pa=kinf,finite_liquid_fugacity_over_x_Pa=kfinite,apparent_source_like_k_Pa=kapp,source_like_vapor_O2_fraction=ys,
                log_finite_concentration_factor=terms[0],log_pure_over_mixture_vapor_factor=terms[1],log_Dalton_over_equilibrium_y_factor=terms[2],
                log_apparent_over_infinite=(kapp/kinf).ln(),factorization_log_residual=(kapp/kinf).ln()-sum(terms),
                source_original_reduction_reproduced=False,scope='PR pure-gas fugacity and IAPWS saturation replace unknown original chart/Keenan-Keyes inputs;model diagnostic only')


def diagnostics(T,P,card,k,solution,psat,grid):
    with localcontext(context()):
        x,y=map(D,(solution['liquid_O2_fraction'],solution['vapor_O2_fraction']));L,V=solution['liquid'],solution['vapor']
        infinite=branch(T,P,'0',card,k,True);pure=branch(T,P,'1',card,k,False)
        out=decomposition(P,psat,x,y,L['ln_phi'][1],infinite['ln_phi'][1],V['ln_phi'][1],pure['ln_phi'][1])
        mu=[x.ln()+L['ln_phi'][1],(1-x).ln()+L['ln_phi'][2]];screens=[]
        for q in grid:
            point=state(T,P,q,card,k);v=dec(F(q))
            for i,root in enumerate(point['roots']):
                if root['mechanically_stable']:
                    screens.append(dict(O2_fraction_exact=str(F(q)),root_index=i,TPD_over_RT=root['mixing_G_over_RT']-v*mu[0]-(1-v)*mu[1]))
        return dict(decomposition=out,constructed_parcel=parcel(x,y),finite_common_plane_screens=screens,
                    minimum_sampled_TPD_over_RT=min(row['TPD_over_RT'] for row in screens),global_phase_equilibrium_certified=False)
