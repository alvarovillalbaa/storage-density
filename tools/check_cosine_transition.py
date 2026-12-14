"""Actual domain-certificate refusals and six dimensionless FND artifacts."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_cosine_transition import record,STAGE,OUT,FREEZE
import cosine_audit as domain

OWNER=STAGE.parents[1]

def negative(check):
    report=record.load(STAGE/'results/study.json');_,trials=record.read_trials(STAGE/'results/trials.json.gz');p=record.checked(FREEZE)
    domain.verify(report,trials,p,FREEZE,Counter())
    mutations=[('missing_state',lambda r,t:r['rows'].pop()),('missing_trial',lambda r,t:t.pop()),
        ('illegal_width',lambda r,t:next(x for x in t if 'width' in x).update(width='2')),
        ('false_endpoint_potential',lambda r,t:next(iter(r['coefficients']['pair_coefficients'].values())).update(endpoint_potential_interval=['0','0'])),
        ('zero_gradient',lambda r,t:r['coefficients']['gradients'].__setitem__(next(iter(r['coefficients']['gradients'])),['0','0'])),
        ('false_root',lambda r,t:next(x for x in t if x.get('root_product_interval'))['root_product_interval'].__setitem__(0,'0')),
        ('zero_upper_energy',lambda r,t:next(x for x in t if 'width' in x)['family_min_energy_interval'].__setitem__(1,'0')),
        ('local_promoted_global',lambda r,t:next(x for x in r['rows'] if x['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL').update(status='UNIFORM_UNIQUE_GLOBAL_MINIMUM')),
        ('missing_negative_mode',lambda r,t:next(x for x in r['rows'] if x['negative_mode']).update(negative_mode=None)),
        ('parent_certificate_erased',lambda r,t:r['rows'][0].update(parent_global_status='NOT_DETERMINED')),
        ('physical_promotion',lambda r,t:r.update(physical_validation=True)),('phase_map_promotion',lambda r,t:r.update(full_miscibility_map_solved=True))]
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
    target=OUT/'cosine-transition-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'cosine-transition-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'trials':STAGE/'results/trials.json.gz','audit':STAGE/'results/audit.json','analysis':OUT/'cosine-transition-analysis.json'}
    units={k:'1' for k in ['composition','relative_free_energy','interaction','gradient_parameter','transition_width','cosine_amplitude']}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'dimensionless_competitor_units'}]
        return result
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:cosine-transition:1.0.0:'+name,'project_id':'EN-02',
            'artifact_type':'CosineTransitionClosedGradientCompetitor','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/cosine-transition/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same1470exposed source states and11760fixed endpoint-family slots;no new physical measurement,material fit or confirmation.',
                'Continuous widths are optimized within the same eight endpoint pairs for linear and C1 cosine shapes. Every paired order/refusal remains;family refusal never establishes all-field global optimality.',
                'Negative-Hessian cosine witnesses and strict-local/non-global cases concern the declared closed H1 functional. No stationary/global optimizer,barrier,escape time,hysteresis or nonlinear trajectory.',
                'Written model/source and accepted earlier log checker are shared. Independent q/r entropy identities,square-root/logarithm and width-support checks import no primary constructor/optimizer;cosine gradient is exact and pi cancels;not a formal proof checker.',
                'Gzip containers are preserved bytewise;scientific replay recomputes exact canonical uncompressed payloads. No compression-reproducibility promotion.',
                'No physical composition/temperature/length/mobility/OCV,usable pack energy,chemistry ranking,aircraft transfer or operating authority. Prior failed audits and measured-model failures stay immutable.']}
        assert not errors(obj),errors(obj);target=OUT/('cosine-transition-'+name+'.artifact.json')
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
