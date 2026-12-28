"""All exposed interactions/means and inherited endpoint catalog;no outcome filtering."""
from fractions import Fraction as Q
from functools import lru_cache
import threshold_records as record

@lru_cache(None)
def cohort():
    b=record.load(record.HERE/'source-binding.json')
    for name,key in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:
        if record.sha(record.PARENT/name)!=b[key]:raise ValueError('parent binding')
    parent=record.load(record.PARENT/'results/study.json');audit=record.load(record.PARENT/'results/audit.json')
    assert parent['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(record.PARENT/'results/study.json')
    rows=parent['rows'];assert len(rows)==1470 and [r['case_id'] for r in rows]==b['source_case_ids']
    ws=list(dict.fromkeys(r['w'] for r in rows));means=list(dict.fromkeys(r['mean'] for r in rows))
    assert len(ws)==7 and len(means)==21
    for w in ws:
        for m in means:assert sum(r['w']==w and r['mean']==m for r in rows)==10
    return rows,ws,means,parent['pairs']

def views():
    _,ws,means,_=cohort()
    return [{'view_id':'w'+str(i)+':x'+str(j),'w':w,'mean':m} for i,w in enumerate(ws) for j,m in enumerate(means)]
