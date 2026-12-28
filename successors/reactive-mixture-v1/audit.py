"""Thermodynamic derivative audit and independent restricted Gibbs minima."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import mixture as m
import helmholtz as h

def scaled(a,b):return abs(a-b)/max(D(1),abs(a),abs(b))
def check(report,card,shomate,protocol,variants):
    import study
    checks=0;errors=[];maxima={};fixed=[];eq=[];ideal=[]
    def gate(label,condition,value=None):
        nonlocal checks
        checks+=1
        if not condition:errors.append(label)
        if value is not None:maxima[label.split(':')[0]]=max(maxima.get(label.split(':')[0],D(0)),value)
    def compare(label,a,b):
        value=scaled(D(a),b);gate(label,value<D('1e-24'),value)
    expected=study.fixed_cases(protocol,variants);expected_eq=study.equilibrium_cases(protocol,variants)
    gate('fixed_coverage',[v['case'] for v in report['fixed_states']]==expected)
    gate('equilibrium_coverage',[v['case'] for v in report['equilibria']]==expected_eq)
    gate('ideal_coverage',[v['case'] for v in report['ideal_equilibria']]==[{'temperature_K':T,'pressure_Pa':P} for T in protocol['temperatures_K'] for P in protocol['pressures_Pa']])
    gate('count_metadata',report['counts']=={'fixed_states':99,'PR_equilibrium_candidates':63,'ideal_equilibria':9})
    gate('proof_limits',report['empirical_validation'] is False and report['control_authority']=='none' and report['global_phase_equilibrium_certified'] is False and report['interaction_evidence']=='authored_sensitivity')
    with localcontext(h.context()):
        standards={T:h.reference(D(T),shomate) for T in protocol['temperatures_K']}
        def state(row,T,P,n,kij):
            other=h.state(D(T),D(P),n,card,kij)
            eos=row['eos'];compare('Z',eos['Z'],other['Z']);compare('volume',eos['v_m3_mol'],other['v_m3_mol'])
            for key in ('g_res_J_mol','h_res_J_mol','s_res_J_mol_K'):compare(key,eos[key],other[key])
            for i in range(3):compare('partial_ln_phi',eos['ln_phi'][i],other['ln_phi'][i])
            gate('all_roots_retained',len(eos['roots'])==len(other['roots_Z']))
            for a,b in zip(eos['roots'],other['roots_Z']):compare('root_Z',a['Z'],b)
            compare('Helmholtz_pressure',P,other['pressure_from_A_Pa'])
            gate('residual_Euler_identity',abs(D(row['residual_Euler_gap_J_mol']))<D('1e-24'))
            N=sum(n);x=[v/N for v in n];std=standards[T];mu=[mu+ h.R*D(T)*((xi*D(P)/100000).ln()+phi) for mu,xi,phi in zip(std['mu0'],x,other['ln_phi'])]
            G=sum((ni*mui for ni,mui in zip(n,mu)),D(0));H=sum((ni*hi for ni,hi in zip(n,std['h0'])),D(0))+N*other['h_res_J_mol'];S=sum((ni*(si-h.R*(xi*D(P)/100000).ln()) for ni,si,xi in zip(n,std['s0'],x)),D(0))+N*other['s_res_J_mol_K']
            for key,v in (('G_total_J',G),('H_total_J',H),('S_total_J_K',S)):compare(key,row[key],v)
            compare('Gibbs_identity',row['G_total_J'],H-D(T)*S);compare('affinity',row['affinity_derivative_J_per_extent'],-2*mu[0]-mu[1]+2*mu[2])
            gate('atom_balance',D(row['atoms']['H_mol_atoms'])==4 and D(row['atoms']['O_mol_atoms'])==2)
            exact_n=list(map(F,row['n_mol']))
            gate('raw_exact_atom_and_amount_balance',2*exact_n[0]+2*exact_n[2]==4 and 2*exact_n[1]+exact_n[2]==2 and sum(exact_n)==F(row['N_mol']))
            masses=[F(shomate['species'][name]['molar_mass_g_mol']) for name in m.SPECIES]
            gate('raw_exact_mass_balance',sum((ni*mi for ni,mi in zip(exact_n,masses)),F(0))==2*masses[0]+masses[1])
            return other
        for row,case in zip(report['fixed_states'],expected):
            if 'retained_failure' in row:gate('fixed_solver_failure',False);continue
            try:
                extent=D(case['extent']);n=[2*(1-extent),1-extent,2*extent];other=state(row['point'],case['temperature_K'],case['pressure_Pa'],n,variants[case['interaction_id']]);fixed.append({'case':case,'state':other})
            except Exception as exc:errors.append('fixed:'+str(case)+':'+type(exc).__name__+':'+str(exc))
        for row in report['ideal_equilibria']:
            if 'retained_failure' in row:gate('ideal_solver_failure',False);continue
            case=row['case'];T,P=case['temperature_K'],case['pressure_Pa'];delta=h.ideal_equilibrium(D(T),D(P),standards[T]);relative=abs(D(row['result']['unreacted_fraction'])/delta-1);gate('ideal_depletion_cubic',relative<D('1e-24'),relative);ideal.append({'case':case,'unreacted_fraction':delta})
        for row,case in zip(report['equilibria'],expected_eq):
            if 'retained_failure' in row:gate('equilibrium_solver_failure',False);continue
            try:
                T,P=case['temperature_K'],case['pressure_Pa'];kij=variants[case['interaction_id']];result=row['result'];other=h.equilibrium(D(T),D(P),card,kij,standards[T]);delta=D(result['unreacted_fraction']);n=[2*delta,delta,2*(1-delta)]
                state(result['point'],T,P,n,kij);relative=abs(delta/other['unreacted_fraction']-1);gate('PR_depletion_Gibbs_minimum',relative<D('1e-24'),relative)
                compare('Gibbs_minimum_value',result['point']['G_total_J'],other['G_total_J']);gate('stationary_affinity_primary',abs(D(result['point']['affinity_derivative_J_per_extent'])/(h.R*D(T)))<D('1e-24'))
                gate('stationary_affinity_independent',abs(other['affinity_derivative_J_per_extent']/(h.R*D(T)))<D('1e-24'))
                gate('positive_trace_species',0<delta<1 and all(v>0 for v in n));gate('extent_depletion_identity',abs(D(result['extent'])+delta-1)<D('1e-50'))
                gate('local_G_diagnostics',all(D(v['G_minus_candidate_J'])>0 for v in result['local_G_diagnostics']))
                eq.append({'case':case,'independent':other,'depletion_ratio_PR_to_ideal':other['unreacted_fraction']/next(v['unreacted_fraction'] for v in ideal if v['case']=={'temperature_K':T,'pressure_Pa':P})})
            except Exception as exc:errors.append('equilibrium:'+str(case)+':'+type(exc).__name__+':'+str(exc))
    return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,'fixed_references':fixed,'ideal_references':ideal,'equilibrium_references':eq,
            'independence':'Separate mixture parameter construction,vapor-volume safeguarded Newton plus quadratic deflation,extensive residual Helmholtz derivative jets for partial chemical potentials,T,V derivatives,and direct total-G golden-section minimization. No primary mixture/EOS evaluator imported by reference implementation. Standard Shomate coefficients shared as source data with independently written arithmetic.',
            'global_phase_equilibrium_certified':False,'empirical_validation':False,'control_authority':'none'}
