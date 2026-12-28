"""Full-report domain refusals and derived FND-01 evidence bindings."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/marginal-quartic-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import quartic_records as record
import quartic_audit as domain
FREEZE='e6811d4c520ad6a04d22c5f028691ae6062bbc08595ff1fcba278b3c482e46c9'

def negative(check=False):
    p=record.checked(FREEZE);original=record.load(STAGE/'results/study.json');domain.verify(original,p,FREEZE)
    def negative_row(d):return next(r for r in d['rows'] if r['finite_trial'])
    def locus(d):return next(r for r in d['loci'] if r['status']=='CONTINUOUS_LOCUS_ENCLOSED')
    mutations=[
        ('missing-view',lambda d:d['rows'].pop()),
        ('old-state-relabelled',lambda d:d['source_rows'][0].update(status='UNIFORM_UNSTABLE_NOT_GLOBAL')),
        ('physical-unit-injected',lambda d:d['units'].update(b='m')),
        ('parent-threshold-rewritten',lambda d:d['rows'][0]['parent_view'].update(all_field_critical_b_interval=['1','1'])),
        ('marginal-stiffness-changed',lambda d:negative_row(d).update(marginal_b='1')),
        ('second-harmonic-erased',lambda d:negative_row(d)['normal_form'].update(second_harmonic_coefficient='0')),
        ('quartic-sign-erased',lambda d:negative_row(d)['normal_form'].update(reduced_quartic='0')),
        ('negative-quartic-called-local-minimum',lambda d:negative_row(d).update(status='MARGINAL_STRICT_LOCAL_MINIMUM')),
        ('finite-energy-interval-forged',lambda d:negative_row(d)['finite_trial'].update(energy_interval=['0','0'])),
        ('false-composition-root',lambda d:locus(d).update(q_interval=['1/4','1/4'])),
        ('zero-quartic-unresolved-promoted',lambda d:locus(d).update(zero_quartic_nonlinear_classification='STRICT_LOCAL_MINIMUM')),
        ('physical-validation-promotion',lambda d:d['limits'].append('Physical battery coefficients qualified.'))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake);assert fake!=original
        try:domain.verify(fake,p,FREEZE)
        except (AssertionError,ValueError,KeyError,TypeError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'quartic_domain_rejection','exception_type':type(e).__name__}]})
        else:raise AssertionError('forgery accepted:'+name)
    result={'status':'PASS','positive_baseline_verified':True,'complete_report_corruptions_refused':len(checks),'checks':checks,'study_sha256':record.sha(STAGE/'results/study.json'),'checker_sha256':record.sha(Path(__file__))}
    path=OUT/'marginal-quartic-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})

def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);path=OUT/'marginal-quartic-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs=[('freeze',STAGE/'freeze.json'),('source-binding',STAGE/'source-binding.json'),('study',STAGE/'results/study.json'),('audit',STAGE/'results/audit.json'),('analysis',OUT/'marginal-quartic-analysis.json')]
    units={'mean':'1','interaction':'1','gradient_stiffness':'1','free_energy':'1','amplitude':'1'};artifacts=[];checks=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'marginal_quartic_units','path':'units'}]
        return found
    for name,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:marginal-quartic:1.0.0:'+name,'project_id':'EN-02','artifact_type':'MarginalQuarticEvidence','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/marginal-quartic/'+name+'/1.0.0','payload_path':str(payload.relative_to(OWNER)),'payload_sha256':record.sha(payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same147exposed interaction/mean views and1470source-state dispositions. Dimensionless mathematical continuation,not new specimens,measurement or untouched empirical confirmation.',
                'Full-complement quartic reduction gives local H1minimality at each positive first-mode marginal stiffness. Zero-quartic points remain unresolved;no tricritical branch or sixth-order conclusion.',
                'Finite two-mode negative-energy fields provide sufficient open b-bands,not stationary/global optimizers or improvements of prior ramp-band bounds. All prior global proofs and labels remain.',
                'Separate exact moments,Taylor remainders and polynomial root signs share written theory and source parameters. No formal proof checker,independent physical validation or model calibration.',
                'No dimensional size,mobility,temperature,kinetics,barrier,hysteresis,OCV,pack performance,chemistry ranking,hardware,publication or operating authority. FND identity is not scientific acceptance.']}
        assert not errors(obj),errors(obj);target=OUT/('marginal-quartic-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['gradient_stiffness']='m'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'checks':checks,'structured_tamper_refusals':len(checks),'new_dataset_claimed':False,'FND_source_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','FND_artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
