"""Homogeneous PR mixture activities and restricted single-reaction equilibrium."""
from decimal import Context,Decimal as D,ROUND_HALF_EVEN,localcontext
from functools import lru_cache
import importlib.util
from pathlib import Path
R=D('8.31446261815324')
SPECIES=('H2_g','O2_g','H2O_g')
NU=(D(-2),D(-1),D(2))
def context():return Context(prec=90,rounding=ROUND_HALF_EVEN)
def text(x):return '0' if x==0 else format(x,'.60E')
@lru_cache(maxsize=None)
def parent(relative):
    p=Path(__file__).resolve().parent.parent/relative
    spec=importlib.util.spec_from_file_location('mixture_parent_'+relative.replace('/','_').replace('.','_'),p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def validate_kij(kij):
    if len(kij)!=3 or any(len(row)!=3 for row in kij):raise ValueError('complete3x3 binary matrix required')
    k=[[D(v) for v in row] for row in kij]
    if any(not v.is_finite() or abs(v)>D('.1') for row in k for v in row):raise ValueError('bounded authored interactions required')
    if any(k[i][i]!=0 for i in range(3)) or any(k[i][j]!=k[j][i] for i in range(3) for j in range(3)):raise ValueError('zero diagonal,symmetric binary interactions required')
    return k

def state(T,P,n,card,kij):
    T,P=D(T),D(P);n=[D(v) for v in n];k=validate_kij(kij)
    if not T.is_finite() or not P.is_finite() or not 500<=T<=1000 or not 10000<=P<=1000000:raise ValueError('restricted T/P computation domain')
    if len(n)!=3 or any(not v.is_finite() or v<0 for v in n) or sum(n)<=0:raise ValueError('nonnegative complete composition required')
    N=sum(n);x=[v/N for v in n];old=parent('cubic-gas-thermodynamics-v1/eos.py')
    pure=[old.parameters(T,card['species'][s]) for s in SPECIES];ai=[v[0] for v in pure];dai=[v[1] for v in pure];bi=[v[2] for v in pure]
    aij=[[(1-k[i][j])*(ai[i]*ai[j]).sqrt() for j in range(3)] for i in range(3)]
    am=sum((x[i]*x[j]*aij[i][j] for i in range(3) for j in range(3)),D(0));dam=sum((x[i]*x[j]*aij[i][j]*(dai[i]/ai[i]+dai[j]/ai[j])/2 for i in range(3) for j in range(3)),D(0));bm=sum((v*b for v,b in zip(x,bi)),D(0));A=am*P/(R*T)**2;B=bm*P/(R*T);sq=D(2).sqrt()
    records=[]
    for Z in old.roots(A,B):
        v=Z*R*T/P;pv=-R*T/(v-bm)**2+am*(2*v+2*bm)/(v*v+2*bm*v-bm*bm)**2
        lr=((Z+(1+sq)*B)/(Z+(1-sq)*B)).ln();gRT=Z-1-(Z-B).ln()-A/(2*sq*B)*lr
        records.append({'Z':Z,'v_m3_mol':v,'p_v_Pa_mol_m3':pv,'g_res_over_RT':gRT,'mechanically_stable':pv<0})
    if not records:raise ArithmeticError('no physical cubic root')
    selected=records[-1];Z=selected['Z'];stable=[v['g_res_over_RT'] for v in records if v['mechanically_stable']]
    if Z<=D('.5') or not stable or not selected['mechanically_stable'] or selected['g_res_over_RT']-min(stable)>D('1e-50'):raise ValueError('largest root is not admitted dilute homogeneous vapor')
    lr=((Z+(1+sq)*B)/(Z+(1-sq)*B)).ln();lnphi=[]
    for i in range(3):
        delta=2*sum((x[j]*aij[i][j] for j in range(3)),D(0))/am
        lnphi.append(bi[i]/bm*(Z-1)-(Z-B).ln()-A/(2*sq*B)*(delta-bi[i]/bm)*lr)
    g=R*T*selected['g_res_over_RT'];h=R*T*(Z-1)+(T*dam-am)/(2*sq*bm)*lr
    return {'N_mol':N,'mole_fractions':x,'Z':Z,'v_m3_mol':selected['v_m3_mol'],'ln_phi':lnphi,'g_res_J_mol':g,'h_res_J_mol':h,'s_res_J_mol_K':(h-g)/T,'roots':records,'phase_scope':'Largest Z>0.5,negative p_v,minimum Gibbs among stable roots at fixed composition.No global phase-split/TPD test.'}

def reference(T):
    old=parent('gas-thermodynamics-v1/src/gas_thermodynamics_v1.py');report=old.calculate(old.request(str(T),'reference'))
    return {'mu0':[D(v['chemical_potential_J_mol']) for v in report['species_ledger']],
            'h0':[D(v['h_J_mol']) for v in report['species_ledger']],
            's0':[D(v['s_standard_J_mol_K']) for v in report['species_ledger']]}

def composition(u):
    delta=(-u).exp()
    return delta,closed_amounts(delta)
def closed_amounts(delta):
    # Preserve exact finite-decimal stoichiometry before thermodynamic rounding.
    with localcontext(context()) as ctx:
        ctx.prec=max(200,-delta.as_tuple().exponent+len(delta.as_tuple().digits)+10)
        return [2*delta,delta,2*(1-delta)]
def thermo(T,P,n,card,kij,standard,ideal=False):
    T,P=D(T),D(P);n=[D(v) for v in n];N=sum(n);x=[v/N for v in n]
    if any(v<=0 for v in n):raise ValueError('positive species required for chemical activities')
    eos={'N_mol':N,'mole_fractions':x,'Z':D(1),'v_m3_mol':R*T/P,'ln_phi':[D(0)]*3,'g_res_J_mol':D(0),'h_res_J_mol':D(0),'s_res_J_mol_K':D(0),'roots':[]} if ideal else state(T,P,n,card,kij)
    loga=[v.ln()+(P/100000).ln()+phi for v,phi in zip(x,eos['ln_phi'])];mu=[base+R*T*la for base,la in zip(standard['mu0'],loga)];G=sum((ni*mi for ni,mi in zip(n,mu)),D(0));H=sum((ni*hi for ni,hi in zip(n,standard['h0'])),D(0))+N*eos['h_res_J_mol'];S=(H-G)/T
    with localcontext(context()) as ctx:
        ctx.prec=max(200,max(-v.as_tuple().exponent+len(v.as_tuple().digits) for v in n)+10)
        atoms={'H_mol_atoms':2*n[0]+2*n[2],'O_mol_atoms':2*n[1]+n[2]}
        exact_N=sum(n)
    return {'eos':eos,'n_mol':[format(v,'f') for v in n],'N_mol':format(exact_N,'f'),'ln_activities':loga,'mu_J_mol':mu,'G_total_J':G,'H_total_J':H,'S_total_J_K':S,'affinity_derivative_J_per_extent':sum((nu*v for nu,v in zip(NU,mu)),D(0)),
            'residual_Euler_gap_J_mol':sum((xi*phi*R*T for xi,phi in zip(x,eos['ln_phi'])),D(0))-eos['g_res_J_mol'],
            'atoms':atoms}

def at_u(T,P,u,card,kij,standard,ideal=False):
    delta,n=composition(u);return thermo(T,P,n,card,kij,standard,ideal)

def equilibrium(T,P,card,kij,standard,ideal=False):
    """Bracketed zero dG/dextent;all three species retained as positive traces."""
    with localcontext(context()):
        T,P=D(T),D(P);lo,hi=D('1e-8'),D(180)
        if not at_u(T,P,lo,card,kij,standard,ideal)['affinity_derivative_J_per_extent']<0<at_u(T,P,hi,card,kij,standard,ideal)['affinity_derivative_J_per_extent']:raise ValueError('equilibrium bracket lacks opposite derivative signs')
        for steps in range(180):
            mid=(lo+hi)/2;value=at_u(T,P,mid,card,kij,standard,ideal)['affinity_derivative_J_per_extent']
            if value<0:lo=mid
            else:hi=mid
            if hi-lo<D('1e-32'):break
        else:raise ArithmeticError('equilibrium bisection budget exhausted')
        u=(lo+hi)/2;delta,n=composition(u);point=thermo(T,P,n,card,kij,standard,ideal)
        neighbors=[]
        for offset in (D('-.001'),D('-.000001'),D('.000001'),D('.001')):
            neighbor=at_u(T,P,u+offset,card,kij,standard,ideal)
            neighbors.append({'log_depletion_offset':offset,'G_minus_candidate_J':neighbor['G_total_J']-point['G_total_J'],'affinity_derivative_J_per_extent':neighbor['affinity_derivative_J_per_extent']})
        return {'log_unreacted_inverse':u,'log_bracket':[lo,hi],'unreacted_fraction':delta,'extent':1-delta,'iterations':steps+1,'point':point,'local_G_diagnostics':neighbors,
                'equilibrium_scope':'Restricted homogeneous H2/O2/H2O single-reaction stationary candidate,bracketed and locally checked.Not a certified global/multiphase minimum or kinetics model.'}
