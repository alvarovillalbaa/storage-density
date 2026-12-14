"""Independent logarithm/root checks and exact whole-domain quadratic duals."""
import argparse
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import time
import record


def require(ok,message):
    if not ok:raise ValueError(message)


def positive_log(x):
    z=(x-1)/(x+1);term=z;answer=F(0);square=z*z
    for n in range(160):answer+=term/(2*n+1);term*=square
    return 2*answer,2*answer+2*term/(321*(1-square))


@lru_cache(None)
def logarithm(q):
    q=F(q);require(q>0,'positive logarithm')
    if q<1:
        a,b=logarithm(1/q);return -b,-a
    exponent=0
    while q>=2:q/=2;exponent+=1
    lo,hi=positive_log(q);a,b=positive_log(F(2))
    return lo+exponent*a,hi+exponent*b


@lru_cache(None)
def kappa(m):
    m=F(m)
    if m==F(1,2):return F(4),F(4)
    lo,hi=logarithm((1-m)/m);factor=2/(1-2*m)
    return (factor*lo,factor*hi) if factor>0 else (factor*hi,factor*lo)


def root(x):
    require(x>=0,'root domain');scale=1<<128
    with localcontext() as c:
        c.prec=110;n=int((Decimal(x.numerator)/Decimal(x.denominator)).sqrt()*scale)
    target=x.numerator*scale*scale
    while n*n*x.denominator>target:n-=1
    while (n+1)**2*x.denominator<=target:n+=1
    require(n*n*x.denominator<=target<(n+1)**2*x.denominator,'root exact squares')
    return F(n,scale),F(n if n*n*x.denominator==target else n+1,scale)


def composition(c):
    m=F(c['mean']);M=max(m,1-m);var=m*(1-m);a,b,v=root(F(2)),root(F(3,2)),root(var)
    expected=(M+(a[0]+b[0])*v[0],M+(a[1]+b[1])*v[1]);lo,hi=map(F,c['C_bounds'])
    require(F(c['mean_offset_abs'])==abs(1-2*m) and F(c['variance_cap'])==var and F(c['amplitude_cap'])==M,'composition identities')
    require(lo<=expected[0]<=expected[1]<=hi and hi-lo<F(1,10**26),'C root enclosure')
    return m,hi


def scalar(card,d,D,C,tolerance):
    L=F(8,3)*d*d;K=F(16,3)*d*C;t0=L/K;A=D-L
    require(0<t0<1 and D>0,'open scalar domain')
    require({k:F(card[k]) for k in ['D_upper','C_upper','L','K','split_t','A0']}==dict(D_upper=D,C_upper=C,L=L,K=K,split_t=t0,A0=A),'scalar parameter identities')
    derivative=K-6*A*t0-3*K*t0*t0
    require(F(card['derivative_at_split_numerator'])==derivative,'split derivative')
    require(card['method']==('AT_SPLIT' if derivative>=0 else 'INTERIOR_QUADRATIC'),'method branch')
    lower,U=map(F,card['auxiliary_supremum_bounds']);t=F(card['scalar_witness_t'])
    require(0<lower<=U and U-lower<=F(tolerance) and 0<=t<=t0,'auxiliary width/witness domain')
    value=(A+K*t)/(1+3*t*t);require(F(card['scalar_witness_value'])==value and lower<=value,'actual scalar lower witness')
    coeff=[U-A,-K,3*U];require(list(map(F,card['dual_quadratic_coefficients']))==coeff,'dual coefficients')
    vertex=min(t0,max(F(0),K/(6*U)))
    points=[F(0),t0,vertex];values=[coeff[0]+coeff[1]*x+coeff[2]*x*x for x in points]
    require(min(values)>=0,'whole interval quadratic dual')
    require(F(card['dual_minimizer_t'])==vertex and F(card['dual_minimum'])==values[-1],'exact minimum')
    tail=U*(1+3*t0*t0)-D;require(F(card['tail_guard'])==tail and tail>=0,'whole tail dual')
    require(card['composition_field_witness'] is False,'scalar witness promoted to field')
    return U


def verify(report,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);parent=record.source(p)
    require(report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin,'version/freeze')
    require(report['parent_report_sha256']==record.sha(record.OWNER/p['parent_report']) and report['parent_audit_sha256']==record.sha(record.OWNER/p['parent_audit']),'parent pins')
    require(report['limits']==p['limits'] and report['parent_lower_and_identified_proofs_reused'] is True and report['scalar_witness_is_composition_field'] is False,'proof/physical limits')
    means=list(dict.fromkeys(v['mean'] for v in parent['views']));require(len(report['composition_constants'])==len(means)==21,'composition denominator')
    constants={}
    for m,c in zip(means,report['composition_constants'],strict=True):
        require(c['mean']==m,'composition identity');composition(c);constants[m]=c
    require(len(report['views'])==147 and len(report['source_states'])==1470,'complete denominators')
    targets=[]
    for old,new in zip(parent['views'],report['views'],strict=True):
        require(all(new[k]==old[k] for k in ['view_id','w','mean','all_field_critical_status']),'view identity')
        require(new['parent_critical_b_interval']==old['all_field_critical_b_interval'] and new['parent_sufficient_boundary']==old['uniform_global_sufficient_boundary_interval'],'old bounds retained')
        m=F(old['mean']);ka,kb=kappa(m);klo,khi=map(F,old['kappa_interval'])
        require(klo<=ka<=kb<=khi,'independent parent kappa enclosure')
        if old['all_field_critical_status']!='ENCLOSED_NOT_EXACT':
            require(new['action']=='REUSED_IDENTIFIED_PARENT' and new['new_critical_b_interval']==old['all_field_critical_b_interval'],'identified case reused')
            require(all(new[k] is None for k in ['scalar_certificate','strict_upper_gain_lower','relative_gain_lower','midpoint_stiffness','L2_coercivity_lower']),'identified case fields')
            continue
        require(new['action']=='NEW_ALL_FIELD_UPPER','open view action')
        Dlo,Dhi=map(F,old['uniform_global_sufficient_boundary_interval']);require(Dhi==2*F(old['w'])-klo and Dlo==2*F(old['w'])-khi,'D interval')
        C=F(constants[old['mean']]['C_bounds'][1]);U=scalar(new['scalar_certificate'],abs(1-2*m),Dhi,C,p['primary']['maximum_auxiliary_supremum_width'])
        oldlo,oldhi=map(F,old['all_field_critical_b_interval']);require(list(map(F,new['new_critical_b_interval']))==[oldlo,min(oldhi,U)] and oldlo<=min(oldhi,U),'critical enclosure')
        gain=max(F(0),Dlo-U)
        require(F(new['strict_upper_gain_lower'])==gain and F(new['relative_gain_lower'])==gain/Dhi,'upper improvement')
        if gain>0:
            middle=(Dlo+U)/2;require(F(new['midpoint_stiffness'])==middle and F(new['L2_coercivity_lower'])==(middle-U)/2>0,'new stiffness/coercivity')
        else:require(new['midpoint_stiffness'] is None and new['L2_coercivity_lower'] is None,'unproven gain remains absent')
        targets.append(new)
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('audit phase cap')
    keys={(r['w'],r['mean']):r for r in report['views']};states=[]
    for old,new in zip(parent['source_rows'],report['source_states'],strict=True):
        view=keys[old['w'],old['mean']];gate=F(old['b'])>=F(view['new_critical_b_interval'][1]);already=old['status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM'
        expected={'case_id':old['case_id'],'view_id':view['view_id'],'w':old['w'],'mean':old['mean'],'b':old['b'],'parent_status':old['status'],
            'coupled_global_gate':gate,'new_uniform_global_certificate':gate and not already}
        require(new==expected,'all source labels/flags')
        require(not gate or old['status'] not in ['UNIFORM_UNSTABLE_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_NOT_GLOBAL'],'old non-global contradiction')
        states.append(new)
    counts={'parameter_views':147,'composition_constants':21,'target_views':len(targets),'reused_identified_views':147-len(targets),
        'strictly_improved_upper_bounds':sum(F(r['strict_upper_gain_lower'])>0 for r in targets),
        'positive_midpoint_coercivity':sum(r['L2_coercivity_lower'] is not None and F(r['L2_coercivity_lower'])>0 for r in targets),
        'scalar_methods':dict(Counter(r['scalar_certificate']['method'] for r in targets)),'source_states':1470,
        'parent_state_statuses':dict(Counter(r['parent_status'] for r in states)),
        'new_uniform_global_certificates':sum(r['new_uniform_global_certificate'] for r in states),'exact_new_phase_boundaries':0}
    require(report['counts']==counts,'summary reconstruction')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,
        'parent_kappa_intervals_independently_checked':21,'composition_constants_checked':21,'whole_scalar_quadratic_duals':len(targets),
        'whole_monotone_tail_duals':len(targets),'scalar_witnesses':len(targets),'source_state_labels_reopened':1470,
        'primary_kernel_or_study_imported':False,'formal_proof_checker':False,'parent_identified_and_lower_proofs_reused':True,'limits':p['limits']}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    path=record.STAGE/'results/audit.json';source=record.STAGE/'results/study.json';require(record.sha(source)==args.study_sha256,'external study pin')
    result=verify(record.load(source),args.freeze_sha256,args.study_sha256)
    if args.action=='capture':record.write(path,result)
    else:require(record.sha(path)==args.audit_sha256 and path.read_bytes()==record.encoded(result),'strict audit replay')
    print({'status':'PASS','audit_sha256':record.sha(path),'counts':result['counts']})
