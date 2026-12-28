"""Actual full-report corruptions and portable derived-artifact bindings."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
import analyze_intercept_cap as presentation
record=presentation.record; OWNER,STAGE,OUT=presentation.OWNER,presentation.STAGE,presentation.OUT
FREEZE,STUDY=presentation.FREEZE,presentation.STUDY
def negative(check=False):
    if check:
        path=OUT/'intercept-cap-negative.json'; result=record.load(path); record.checked(FREEZE)
        if result['status']!='PASS' or result['checker_sha256']!=record.sha(Path(__file__)) or result['study_sha256']!=STUDY or not result['positive_baseline_recomputed']: raise ValueError('negative receipt identity')
        if result['complete_report_corruptions_refused']!=12 or len(result['checks'])!=12 or len({c['case'] for c in result['checks']})!=12: raise ValueError('negative receipt coverage')
        if not all(c['rejected'] and c['structured_errors'] for c in result['checks']) or path.read_bytes()!=record.encoded(result): raise ValueError('negative receipt readback')
        print({'status':'PASS','negative_receipt_checks':12,'corruptions_reexecuted':False}); return
    import audit
    original=record.load(STAGE/'results/study.json'); audit.verify(original,FREEZE,STUDY)
    bad=next(i for i,c in enumerate(original['class_cards']) if c['new_cap_refusal_beyond_shape'])
    opened=next(i for i,c in enumerate(original['class_cards']) if c['status']=='NECESSARY_INTERVAL_ONLY')
    no_slack=next(i for i,c in enumerate(original['parent_roles']) if c['status']=='NO_CONSTRUCTION_AT_REGISTERED_BUDGET')
    negative_sign=next(i for i,c in enumerate(original['family_examples']) if c['orientation']==-1)
    changes=[('missing-class',lambda d:d['class_cards'].pop()),
        ('open-class-promoted',lambda d:d['class_cards'][opened].update(status='ADMITTED_BY_PARENT_WITNESS')),
        ('erased-new-refutation',lambda d:d['class_cards'][bad].update(new_cap_refusal_beyond_shape=False)),
        ('wrong-time-cap',lambda d:d['class_cards'][bad].update(maximum_tau_h='128')),
        ('empty-interval-forced-closed',lambda d:d['class_cards'][bad]['oriented_intercept_outer_V'].__setitem__(0,d['class_cards'][bad]['oriented_intercept_outer_V'][1])),
        ('zero-slack-family-promotion',lambda d:d['parent_roles'][no_slack].update(status='UNCAPPED_INTERCEPT_UNBOUNDED_BELOW')),
        ('shortened-hidden-time-constant',lambda d:d['family_examples'][0].update(added_tau_h='1')),
        ('source-budget-rewritten',lambda d:d['parent_roles'][0].update(allowance_V='1')),
        ('discharge-sign-reversed',lambda d:d['family_examples'][negative_sign].update(new_physical_sign_intercept_V='0')),
        ('exact-data-alias-promotion',lambda d:d['parent_roles'][0].update(exact_data_alias_claimed=True)),
        ('physical-validation-promotion',lambda d:d.update(physical_validation=True)),
        ('wrong-voltage-unit',lambda d:d['unit_roles'].update(voltage='mV'))]
    checks=[]
    for label,change in changes:
        fake=copy.deepcopy(original); change(fake)
        if fake==original: raise ValueError('no-op mutation:'+label)
        try: audit.verify(fake,FREEZE,STUDY)
        except ValueError as e: checks.append({'case':label,'rejected':True,'structured_errors':[{'code':'whole_report_mismatch','message':str(e)}]})
        else: raise ValueError('corruption accepted:'+label)
        print({'case':label,'rejected':True},flush=True)
    result={'status':'PASS','positive_baseline_recomputed':True,'complete_report_corruptions_refused':len(checks),'checks':checks,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'exceptions_counted':['ValueError']}
    path=OUT/'intercept-cap-negative.json'
    if check:
        if path.read_bytes()!=record.encoded(result): raise ValueError('negative readback')
    else: record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})
def contracts(check=False):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src')); from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE); path=OUT/'intercept-cap-fnd.json'; created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent=record.load(OUT/'positive-spectrum-study.artifact.json')['artifact_id']; units=p['unit_roles']; prefix='successors/intercept-cap-v1/'; artifacts=[]; checks=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: found.append({'code':'intercept_cap_unit_contract','path':'units'})
        return found
    for label,payload in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),
        ('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-20/intercept-cap-analysis.json'),('protocol',prefix+'protocol.json'),('inputs',prefix+'inputs.json')]:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:intercept-cap:1.0.0:'+label,'project_id':'EN-02','artifact_type':'FiniteRestInterceptEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'en02/intercept-cap/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':[prefix+'reference.md','successors/positive-spectrum-v1/reference.md','https://doi.org/10.21227/651q-8v82'],
                'parent_artifact_ids':[parent]},'limitations':p['limits']}
        found=errors(obj)
        if found: raise ValueError(found)
        target=OUT/('intercept-cap-'+label+'.artifact.json')
        if check:
            if target.read_bytes()!=record.encoded(obj): raise ValueError('FND readback:'+label)
        else: record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['time_cap']='s'
            found=errors(fake)
            if not found: raise ValueError('FND corruption accepted')
            checks.append({'id':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_dataset_issued':False,'FND_source_changed':False,'physical_validation':False,'equilibrium_identified':False}
    if check:
        if path.read_bytes()!=record.encoded(result): raise ValueError('FND receipt readback')
    else: record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['negative','contracts']); parser.add_argument('--check',action='store_true'); a=parser.parse_args(); globals()[a.mode](a.check)
