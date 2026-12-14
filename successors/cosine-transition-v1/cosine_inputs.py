"""All exposed states and paired linear trials,accepted by immutable bindings."""
from functools import lru_cache
import cosine_records as record

@lru_cache(None)
def cohort():
    binding=record.load(record.HERE/'source-binding.json')
    for name,key in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if record.sha(record.PARENT/name)!=binding[key]:raise ValueError('parent binding')
    parent=record.load(record.PARENT/'results/study.json');audit=record.load(record.PARENT/'results/audit.json')
    raw,trials=record.read_trials(record.PARENT/'results/trials.json.gz')
    assert audit['status']==parent['status']=='PASS' and audit['study_sha256']==record.sha(record.PARENT/'results/study.json')
    assert record.digest(raw)==parent['trial_payload_sha256'] and len(trials)==11760
    source=record.load(record.OWNER/'successors/off-half-support-v1/results/study.json')['rows']
    assert len(source)==len(parent['rows'])==1470
    for a,b in zip(source,parent['rows'],strict=True):
        assert [a[k] for k in ['case_id','w','b','mean','first_hessian']]==[b[k] for k in ['case_id','w','b','mean','first_hessian']]
    return source,parent['rows'],trials

def inputs():return cohort()[0]

def order(a,b):
    from fractions import Fraction as Q
    if a['status']=='INELIGIBLE_INVENTORY':assert b['status']==a['status'];return 'INELIGIBLE_INVENTORY'
    nlo,nhi=map(Q,a['family_min_energy_interval']);olo,ohi=map(Q,b['family_min_energy_interval'])
    return 'COSINE_STRICTLY_LOWER' if nhi<olo else 'LINEAR_STRICTLY_LOWER' if ohi<nlo else 'OVERLAPPING_ENCLOSURES'
