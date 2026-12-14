"""Separate operator reconstruction,root squares and recurrent trial bounds."""
import argparse
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
import record


def roots(q):
    assert q>=0;scale=2**80
    with localcontext() as c:
        c.prec=100;n=int((Decimal(q.numerator)/Decimal(q.denominator)).sqrt()*scale)
    while F(n,scale)**2>q:n-=1
    while F(n+1,scale)**2<=q:n+=1
    lo=F(n,scale);hi=lo if lo*lo==q else F(n+1,scale)
    assert lo*lo<=q<=hi*hi and hi-lo<=F(1,scale);return [lo,hi]


def profile(w,b):
    gap=2*w-b;certified=gap<=4
    if gap>4:
        width=roots((gap-4)/gap);left=[(1-width[1])/2,(1-width[0])/2]
        spin={'status':'OPEN_GROWING_INTERVAL','width':width,'lower_boundary':left,'upper_boundary':[1-left[1],1-left[0]],'endpoints_are_marginal':True}
    else:spin={'status':'CENTER_MARGINAL_ONLY' if gap==4 else 'STRICT_DECAY_ALL_MEANS','width':[F(0)]*2,'lower_boundary':None,'upper_boundary':None,'endpoints_are_marginal':gap==4}
    return {'w':w,'b':b,'global_certificate_margin':4-gap,'uniform_unique_global_minimum_certified':certified,'finite_spinodal':spin}


def modal(w,x,b,cap):
    # Product of the normalized Neumann Laplacian and free-energy Hessian.
    curvature=(1-2*w*x+2*w*x*x)/(x-x*x);full=[]
    for i in range(1,cap+1):
        laplace=-F(i*i);hessian=curvature-laplace*b;s=laplace*hessian
        full.append({'n':i,'hessian':hessian,'sigma':s,'status':'NEUTRAL' if s==0 else 'GROWING' if s>0 else 'DECAYING'})
    stop=next(i for i,r in enumerate(full) if r['hessian']>0);kept=full[:stop+1];N=kept[-1]['n']
    assert all(r['sigma']<0 for r in full[stop:]) and all(full[i+1]['sigma']<full[i]['sigma'] for i in range(stop,len(full)-1))
    # Above N the quadratic in n² has negative derivative and the positive Hessian increases forever.
    assert curvature+2*b*N*N>0 and curvature+b*N*N>0
    next_sigma=-F((N+1)**2)*(curvature+b*(N+1)**2);delta=next_sigma-kept[-1]['sigma'];assert delta<0
    best=max(r['sigma'] for r in full);winners=[r['n'] for r in full if r['sigma']==best]
    assert all(n<=N for n in winners)
    return {'w':w,'x':x,'b':b,'bulk_curvature':curvature,'bulk_curvature_sign':'ZERO' if curvature==0 else 'NEGATIVE' if curvature<0 else 'POSITIVE',
        'first_hessian':curvature+b,'linear_status':'MARGINAL' if curvature+b==0 else 'GROWING' if curvature+b<0 else 'DECAYING',
        'global_status':'UNIFORM_UNIQUE_GLOBAL_MINIMUM' if 2*w<=4+b else 'NOT_DETERMINED','constant_mode_excluded_by_fixed_mean':True,
        'modes':kept,'growing_modes':[r['n'] for r in full if r['sigma']>0],'neutral_modes':[r['n'] for r in full if r['sigma']==0],
        'largest_growth':best,'largest_growth_modes':winners,'tail':{'first_omitted_n':N+1,'last_retained_hessian':kept[-1]['hessian'],
            'next_minus_last_sigma':delta,'all_omitted_strictly_decaying':True,'all_omitted_below_last_retained_sigma':True}}


def energy(w,b,a,terms):
    term=a*a;partial=F(0)
    for k in range(1,terms+1):
        partial+=term;term*=F(2*k*(2*k-1),(k+1)**2)*a*a
    # One extra exact term plus an independent next-term geometric tail.
    tighter_lo=(b-2*w)*a*a/4+partial+term
    next_term=term*F(2*(terms+1)*(2*terms+1),(terms+2)**2)*a*a
    tighter_hi=tighter_lo+next_term/(1-4*a*a)
    ratio=4*a*a;bound=ratio**(terms+1)/((2*terms+2)*(2*terms+1)*(1-ratio))
    lo=(b-2*w)*a*a/4+partial;hi=lo+bound
    assert lo<=tighter_lo<=tighter_hi<=hi
    status='LOWER_ENERGY_TRIAL' if hi<0 else 'RAISED_ENERGY_TRIAL' if lo>0 else 'UNRESOLVED'
    return {'w':w,'b':b,'mean':F(1,2),'a':a,'composition_range':[F(1,2)-a,F(1,2)+a],'mean_residual':F(0),
        'natural_and_no_flux_boundaries_exact':True,'quadratic_coefficient':1-w/2+b/4,'gradient_energy':b*a*a/4,
        'enthalpy_change':-w*a*a/2,'entropy_partial_sum':partial,'entropy_terms':terms,'tail_upper':bound,
        'energy_change_interval':[lo,hi],'status':status,'stationary_or_global_optimizer_claimed':False}


def verify(study,pin):
    p=record.checked(pin);inp=record.load(record.HERE/'inputs.json');profiles=[];cases=[];trials=[]
    assert len(inp['interaction_w'])==7 and len(inp['first_mode_gradient_b'])==10 and len(inp['mean_compositions'])==21 and len(inp['center_cosine_amplitudes'])==4
    assert sorted(set(map(F,inp['mean_compositions'])))==list(map(F,inp['mean_compositions']))
    assert sorted(set(map(F,inp['first_mode_gradient_b'])))==list(map(F,inp['first_mode_gradient_b']))
    for wi,ws in enumerate(inp['interaction_w']):
        w=F(ws)
        for bi,bs in enumerate(inp['first_mode_gradient_b']):
            b=F(bs);prof=profile(w,b);prof['profile_id']=f'w{wi}:b{bi}';profiles.append(prof);selected=[]
            for xi,xs in enumerate(inp['mean_compositions']):
                row=modal(w,F(xs),b,p['max_mode_index']);row.update(case_id=f'w{wi}:b{bi}:x{xi}',profile_id=prof['profile_id']);selected.append(row);cases.append(row)
            prof['sampled_linear_statuses']=dict(Counter(r['linear_status'] for r in selected))
            for ai,as_ in enumerate(inp['center_cosine_amplitudes']):
                row=energy(w,b,F(as_),p['entropy_terms']);row.update(trial_id=f'w{wi}:b{bi}:a{ai}',profile_id=prof['profile_id']);trials.append(row)
    by={(r['w'],r['x'],r['b']):r for r in cases};symmetry=order=0
    for r in cases:
        twin=by[r['w'],1-r['x'],r['b']]
        assert (r['modes'],r['linear_status'],r['largest_growth_modes'])==(twin['modes'],twin['linear_status'],twin['largest_growth_modes'])
        if r['x']<F(1,2):symmetry+=1
    for w in map(F,inp['interaction_w']):
        for x in map(F,inp['mean_compositions']):
            line=[by[w,x,b] for b in map(F,inp['first_mode_gradient_b'])]
            for a,b in zip(line,line[1:]):
                assert len(b['growing_modes'])<=len(a['growing_modes']) and b['largest_growth']<=a['largest_growth']-(b['b']-a['b']);order+=1
    counts={'profiles':len(profiles),'cases':len(cases),'retained_modes':sum(len(r['modes']) for r in cases),'infinite_tail_certificates':len(cases),
        'energy_trials':len(trials),'linear_statuses':dict(Counter(r['linear_status'] for r in cases)),
        'negative_bulk_without_growing_modes':sum(r['bulk_curvature']<0 and not r['growing_modes'] for r in cases),
        'global_uniform_minimum_certified_cases':sum(r['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' for r in cases),
        'largest_growth_tie_cases':sum(len(r['largest_growth_modes'])>1 for r in cases),'energy_trial_statuses':dict(Counter(r['status'] for r in trials))}
    expected={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'profiles':profiles,'cases':cases,'energy_trials':trials,'counts':counts,'new_measurements':0,'physical_material_parameters_identified':False,'physical_validation':False,
        'nonlinear_time_evolution_computed':False,'finite_domain_miscibility_gap_solved':False,'full_cell_or_pack_energy_predicted':False,'operating_authority':'none'}
    assert study==record.pack(expected),'complete source-bound reconstruction'
    assert len(profiles)==p['profile_count']==70 and len(cases)==p['state_count']==1470 and len(trials)==p['energy_trial_count']==280
    assert symmetry==700 and order==1323
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'modal_operator_eigenvalues_rebuilt':len(cases)*p['max_mode_index'],'infinite_tails_checked':len(cases),'tighter_trial_energy_enclosures':len(trials),
        'energy_terms_independently_recurred':len(trials)*(p['entropy_terms']+1),'symmetry_pairs':symmetry,'gradient_order_comparisons':order,
        'primary_model_or_study_imported':False,'shared_written_continuum_model_and_IO':True,'formal_theorem_checker':False,'independent_physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
