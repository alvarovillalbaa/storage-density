"""Read-only reuse of the full authored finite-gradient cohort."""
from fractions import Fraction as Q
import support_records as record

def inputs():
    parent=record.OWNER/'successors/finite-gradient-v1';binding=record.load(record.HERE/'source-binding.json')
    for name,key in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if record.sha(parent/name)!=binding[key]:raise ValueError('parent pin')
    study=record.load(parent/'results/study.json');audit=record.load(parent/'results/audit.json');cards=record.load(parent/'inputs.json')
    assert study['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(parent/'results/study.json')
    assert len(study['profiles'])==70 and len(study['cases'])==1470 and len(study['energy_trials'])==280
    assert len(cards['mean_compositions'])==21 and sum(r['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' for r in study['cases'])==1008
    expected=[(w,b,m) for w in cards['interaction_w'] for b in cards['first_mode_gradient_b'] for m in cards['mean_compositions']]
    assert [(r['w'],r['b'],r['x']) for r in study['cases']]==expected
    assert all(Q(r['first_hessian'])==1/(Q(r['x'])*(1-Q(r['x'])))-2*Q(r['w'])+Q(r['b']) for r in study['cases'])
    return cards,study
