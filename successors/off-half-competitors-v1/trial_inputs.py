"""The full accepted exposed cohort; no outcomes selected out."""
import trial_records as record

def inputs():
    parent=record.OWNER/'successors/off-half-support-v1';correction=parent/'audit-correction-v1.0.1';binding=record.load(record.HERE/'source-binding.json')
    for path,key in [(parent/'freeze.json','parent_freeze_sha256'),(parent/'results/study.json','parent_study_sha256'),
                     (correction/'freeze.json','parent_correction_freeze_sha256'),(correction/'results/audit.json','parent_audit_sha256')]:
        if record.sha(path)!=binding[key]:raise ValueError('parent pin')
    study=record.load(parent/'results/study.json');audit=record.load(correction/'results/audit.json')
    assert study['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(parent/'results/study.json')
    assert len(study['rows'])==1470 and study['counts']['global_statuses']=={'NOT_DETERMINED':398,'UNIFORM_UNIQUE_GLOBAL_MINIMUM':1072}
    return study['rows']
