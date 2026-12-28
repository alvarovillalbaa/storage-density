"""Independent physical-volume/Helmholtz states and K-ratio fixed-point solver."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import importlib.util
from pathlib import Path
import binary as b

p=Path(__file__).resolve().parent.parent/'phase-witness-v1/reference.py'
spec=importlib.util.spec_from_file_location('oxygen_binary_volume_reference',p)
phase=importlib.util.module_from_spec(spec);spec.loader.exec_module(phase)


def branch(T,P,x,card,k,dense):
    q=[F(0),F(x),1-F(x)];p=phase.state(T,P,list(map(str,q)),card,b.matrix(k));stable=[i for i,r in enumerate(p['roots']) if r['mechanically_stable']];i=stable[0] if dense else stable[-1]
    return dict(point=p,index=i,**p['roots'][i])


def solve(branch_fn,seed,max_iterations=500,tolerance='1e-50'):
    """Solve sum(K*x)=1 with relaxed successive substitution,without Newton."""
    with localcontext(phase.context()):
        x,y=map(D,seed)
        for iteration in range(max_iterations):
            L,V=branch_fn(x,True),branch_fn(y,False)
            Ko=(L['ln_phi'][1]-V['ln_phi'][1]).exp();Kw=(L['ln_phi'][2]-V['ln_phi'][2]).exp()
            newx=(1-Kw)/(Ko-Kw);newy=Ko*newx
            if not D('1e-8')<newx<D('.2') or not D('.05')<newy<D('.99') or newy-newx<D('.01'):raise ArithmeticError('independent fixed point left distinct-phase domain')
            f=[x.ln()+L['ln_phi'][1]-y.ln()-V['ln_phi'][1],(1-x).ln()+L['ln_phi'][2]-(1-y).ln()-V['ln_phi'][2]]
            if max(map(abs,f))<D(tolerance):return dict(liquid_O2_fraction=str(x),vapor_O2_fraction=str(y),liquid=L,vapor=V,log_fugacity_residual=f,iterations=iteration+1)
            x=(x+newx)/2;y=(y+newy)/2
        raise ArithmeticError('independent binary fixed-point budget exhausted')


def diagnostic(T,P,card,k,solution,psat,grid):
    with localcontext(phase.context()):
        x,y=map(D,(solution['liquid_O2_fraction'],solution['vapor_O2_fraction']));L,V=solution['liquid'],solution['vapor'];inf=branch(T,P,'0',card,k,True);pure=branch(T,P,'1',card,k,False)
        kinf=P*inf['ln_phi'][1].exp();ys=(P-psat)/P;app=(pure['ln_phi'][1]+(P-psat).ln()-x.ln()).exp()
        factors=[L['ln_phi'][1]-inf['ln_phi'][1],pure['ln_phi'][1]-V['ln_phi'][1],ys.ln()-y.ln()]
        mu=[x.ln()+L['ln_phi'][1],(1-x).ln()+L['ln_phi'][2]];screens=[]
        for q in grid:
            point=phase.state(T,P,['0',str(F(q)),str(1-F(q))],card,b.matrix(k));v=b.dec(F(q))
            for i,root in enumerate(point['roots']):
                if root['mechanically_stable']:screens.append(dict(O2_fraction_exact=str(F(q)),root_index=i,TPD_over_RT=root['mixing_G_over_RT']-v*mu[0]-(1-v)*mu[1]))
        return dict(infinite_liquid_kH_Pa=kinf,apparent_source_like_k_Pa=app,log_factors=factors,log_apparent_over_infinite=app.ln()-kinf.ln(),
                    finite_common_plane_screens=screens,minimum_sampled_TPD_over_RT=min(row['TPD_over_RT'] for row in screens))
