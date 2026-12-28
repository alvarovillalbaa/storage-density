"""Actual threshold certificate refusals and dimensionless FND artifact exchange."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_gradient_thresholds import record,STAGE,OUT,FREEZE
import threshold_audit as domain

OWNER=STAGE.parents[1]

def negative(check):
    report=record.load(STAGE/'results/study.json');_,profiles=record.read_trials(STAGE/'results/profiles.json.gz');p=record.checked(FREEZE)
    domain.verify(report,profiles,p,FREEZE,Counter())
    mutations=[('missing_source_state',lambda r,t:r['source_rows'].pop()),('missing_profile',lambda r,t:t.pop()),
        ('missing_view',lambda r,t:r['views'].pop()),('missing_endpoint_pair',lambda r,t:r['pairs'].pop()),
        ('illegal_width',lambda r,t:next(x for x in t if x.get('witness_width')).update(witness_width='2')),
        ('false_potential',lambda r,t:r['coefficients']['potentials'].__setitem__(next(iter(r['coefficients']['potentials'])),['0','0'])),
        ('zero_gradient',lambda r,t:r['coefficients']['gradient_per_b'].__setitem__('0',['0','0'])),
        ('false_curvature_integral',lambda r,t:next(iter(r['coefficients']['pair_integrals'].values())).update(ramp_excess_interval=['0','0'])),
        ('false_kappa',lambda r,t:r['coefficients']['kappas'].__setitem__('1/2',['0','0'])),
        ('false_upper_dual',lambda r,t:next(x for x in t if x.get('threshold_status')=='POSITIVE_THRESHOLD').update(critical_b_interval=['0','0'])),
        ('local_promoted_global',lambda r,t:next(x for x in r['source_rows'] if x['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL').update(status='UNIFORM_UNIQUE_GLOBAL_MINIMUM')),
        ('physical_promotion',lambda r,t:r.update(physical_validation=True))]
    checks=[]
    for name,mutate in mutations:
        r,t=deepcopy(report),deepcopy(profiles);mutate(r,t)
        try:domain.verify(r,t,p,FREEZE,Counter())
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:
            checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'gradient_threshold_certificate_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged certificate admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'positive_baseline_verified':True,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),'profile_payload_sha256':report['profile_payload_sha256'],
        'scope':'Actual domain checks; source arithmetic and written model are shared. No formal or physical validation.'}
    target=OUT/'gradient-thresholds-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'gradient-thresholds-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'profiles':STAGE/'results/profiles.json.gz','audit':STAGE/'results/audit.json','analysis':OUT/'gradient-thresholds-analysis.json'}
    units={k:'1' for k in ['composition','relative_free_energy','interaction','gradient_parameter','transition_width','endpoint_low','endpoint_high','critical_gradient_parameter']}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'dimensionless_gradient_threshold_units'}]
        return result
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:gradient-thresholds:1.0.0:'+name,'project_id':'EN-02',
            'artifact_type':'ContinuousGradientThresholdCertificate','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/gradient-thresholds/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Same1470source states,147interaction/mean views and44100registered endpoint-pair slots. Continuous b is an authored model parameter,not a new dataset or empirical holdout.',
                'Quadratic threshold upper duals cover each admissible continuous width interval. The finite25-knot catalog does not optimize endpoints continuously or find a nonuniform global optimizer.',
                'Open bands exclude both endpoints and establish variational strict-local/non-global uniform status only. No barrier,time,hysteresis,OCV,pack performance or chemistry ranking.',
                'All-field critical stiffness is defined variationally. Catalog lower bounds and entropy sufficient upper bounds generally leave an interval; exact center/zero cases recover accepted theory.',
                'Independent logarithm/pi/curvature and quadratic support checks import no new primary optimizer. Source,written theorem and accepted elementary routines are reused;no formal proof checker.',
                'Logical replays compare decompressed canonical bytes;gzip containers separately hash-bound. Original source labels,failures and indeterminate results remain. No physical validation,publication,recovered-laptop merge or operating authority.']}
        assert not errors(obj),errors(obj);target=OUT/('gradient-thresholds-'+name+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['critical_gradient_parameter']='Wh'
            found=errors(fake);assert found;checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':18,'checks':checks,
        'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','FND_artifacts':6,'tamper_refusals':18})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.action](a.check)
