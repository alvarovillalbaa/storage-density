"""Pre-existing gap selection and finite endpoint catalog,with complete source retention."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
import endpoint_records as record

LEGACY=list(map(Q,['1/1000','1/100','1/20','1/10','1/5','1/3','2/5','9/20']))

@lru_cache(None)
def cohort():
    binding=record.load(record.HERE/'source-binding.json')
    for name,key in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if record.sha(record.PARENT/name)!=binding[key]:raise ValueError('parent binding')
    report=record.load(record.PARENT/'results/study.json');audit=record.load(record.PARENT/'results/audit.json')
    assert report['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(record.PARENT/'results/study.json')
    rows=report['rows'];targets=[i for i,r in enumerate(rows) if r['status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED']
    assert len(rows)==1470 and len(targets)==94 and [rows[i]['case_id'] for i in targets]==binding['target_case_ids']
    assert all(Q(rows[i]['first_hessian'])>0 for i in targets)
    return rows,targets

def catalog(p):
    knots=list(map(Q,p['endpoint_knots']));assert knots==sorted(set(knots)) and len(knots)==25
    return [{'l':str(l),'h':str(h),'symmetric':l+h==1,'legacy_symmetric':l+h==1 and l in LEGACY} for l,h in combinations(knots,2)]

@lru_cache(None)
def legacy_trials():return record.read_trials(record.LINEAR/'results/trials.json.gz')[1]
