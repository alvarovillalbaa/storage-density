"""Actual domain-certificate refusals and six dimensionless FND artifacts."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_asymmetric_endpoints import record,STAGE,OUT,FREEZE
import endpoint_audit as domain

OWNER=STAGE.parents[1]

def negative(check):
    report=record.load(STAGE/'results/study.json');_,trials=record.read_trials(STAGE/'results/trials.json.gz');p=record.checked(FREEZE)
    domain.verify(report,trials,p,FREEZE,Counter())
    mutations=[('missing_source_state',lambda r,t:r['rows'].pop()),('missing_target_trial',lambda r,t:t.pop()),
        ('missing_endpoint_pair',lambda r,t:r['pairs'].pop()),('false_target_selection',lambda r,t:r['target_case_ids'].pop()),
        ('illegal_width',lambda r,t:next(x for x in t if 'width' in x).update(width='2')),
        ('false_potential',lambda r,t:r['coefficients']['potentials'].__setitem__(next(iter(r['coefficients']['potentials'])),['0','0'])),
        ('zero_gradient',lambda r,t:r['coefficients']['gradients'].__setitem__(next(iter(r['coefficients']['gradients'])),['0','0'])),
        ('false_curvature_integral',lambda r,t:next(iter(r['coefficients']['pair_integrals'].values())).update(ramp_excess_interval=['0','0'])),
        ('false_symmetric_support',lambda r,t:next(x for x in r['rows'] if x['new_exclusion_reason']!='NONE').update(symmetric_min_energy_interval=['-1','-1'])),
        ('local_promoted_global',lambda r,t:next(x for x in r['rows'] if x['searched'] and x['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL').update(status='UNIFORM_UNIQUE_GLOBAL_MINIMUM')),
        ('retained_proof_erased',lambda r,t:r['rows'][0].update(status='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED')),
        ('physical_promotion',lambda r,t:r.update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        r,t=deepcopy(report),deepcopy(trials);mutate(r,t)
        try:domain.verify(r,t,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:
            checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'competitor_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged certificate admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'trial_payload_sha256':report['trial_payload_sha256'],
        'scope':'Actual domain checks,not a substitute for model/physical validity or authenticity.'}
    target=OUT/'asymmetric-endpoints-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'asymmetric-endpoints-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'trials':STAGE/'results/trials.json.gz','audit':STAGE/'results/audit.json','analysis':OUT/'asymmetric-endpoints-analysis.json'}
    units={k:'1' for k in ['composition','relative_free_energy','interaction','gradient_parameter','transition_width','endpoint_low','endpoint_high']}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'dimensionless_competitor_units'}]
        return result
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:asymmetric-endpoints:1.0.0:'+name,'project_id':'EN-02',
            'artifact_type':'AsymmetricEndpointClosedGradientCompetitor','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/asymmetric-endpoints/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['All1470source dispositions remain;new trials only on94pre-existing unresolved states,with300registered endpoint pairs and28200slots. Retrospective targeted math,not an empirical holdout.',
                'Width minima cover each admissible continuous interval. The finite25-knot endpoint catalog is not continuous endpoint optimization or an all-field global phase map.',
                'Asymmetry-only exclusion requires a negative asymmetric upper witness and nonnegative lower supports for every registered symmetric family. This does not exclude every symmetric field or identify a nonuniform global optimizer.',
                'Positive Hessian plus a lower-energy H1profile establishes variational strict-local/non-global uniform status only. No barrier,time,attraction,hysteresis,OCV,pack performance or chemistry ranking.',
                'Independent curvature-kernel/logarithm/pi/support arithmetic imports no new primary constructor/optimizer. Source,written theorem and accepted elementary routines are shared or reused;no formal proof checker.',
                'Logical JSON replays compare decompressed canonical bytes;original gzip containers are separately hash-bound. All prior failures and indeterminate outcomes remain. No physical validation,hardware,publication,recovered-laptop merge or operating authority.']}
        assert not errors(obj),errors(obj);target=OUT/('asymmetric-endpoints-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['relative_free_energy']='Wh'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':18,'checks':checks,
        'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','FND_artifacts':6,'tamper_refusals':18})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.action](a.check)
