"""Domain-level forged-certificate refusals and dimensionless FND metadata."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_off_half_support import record,STAGE,OUT,CORRECTION,FREEZE,CORRECTION_FREEZE,corrected

OWNER=STAGE.parents[1]

def negative(check):
    base=record.load(STAGE/'results/study.json');pin=record.sha(STAGE/'results/study.json')
    mutations=[('missing_state',lambda d:d['rows'].pop()),('missing_profile',lambda d:d['profiles'].pop()),
        ('missing_mean',lambda d:d['coefficients'].pop()),('missing_probe',lambda d:d['probes'].pop()),
        ('false_margin',lambda d:d['rows'][0].update(support_margin_interval=['0','0'])),
        ('unknown_promoted',lambda d:next(r for r in d['rows'] if r['global_status']=='NOT_DETERMINED').update(global_status='UNIFORM_UNIQUE_GLOBAL_MINIMUM')),
        ('false_boundary',lambda d:next(r for r in d['profiles'] if r['lower_boundary_interval'])['lower_boundary_interval'].__setitem__(0,'0')),
        ('false_coefficient',lambda d:d['coefficients'][0]['curvature_interval'].__setitem__(0,'4')),
        ('false_probe',lambda d:d['probes'][0].update(gap_interval=['0','0'])),
        ('physical_promotion',lambda d:d.update(physical_validation=True)),
        ('metastable_promotion',lambda d:d.update(unknown_states_are_metastable=True)),
        ('stationary_promotion',lambda d:d.update(stationary_fundamental_global_minima_reclassified=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base);mutate(fake)
        try:corrected.verify(fake,CORRECTION_FREEZE,pin)
        except (AssertionError,ValueError,KeyError,IndexError,TypeError,ZeroDivisionError) as e:
            checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'off_half_support_refused','type':type(e).__name__}]})
        else:raise AssertionError('forged complete report admitted:'+name)
    result={'status':'PASS','complete_report_corruptions_refused':12,'checks':checks,'checker_sha256':record.sha(Path(__file__)),
            'study_sha256':pin,'correction_freeze_sha256':CORRECTION_FREEZE,'scope':'Actual corrected domain verifier;shared written theory,not a proof of arbitrary authenticity.'}
    target=OUT/'off-half-support-negative-reports.json'
    if check:assert target.read_bytes()==record.encoded(result)
    else:record.write(target,result)
    print({'status':'PASS','domain_report_refusals':12})

def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    record.checked(FREEZE);corrected.checked(CORRECTION_FREEZE)
    receipt=OUT/'off-half-support-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'primary-freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','primary-study':STAGE/'results/study.json',
              'correction-freeze':CORRECTION/'freeze.json','corrected-audit':CORRECTION/'results/audit.json','analysis':OUT/'off-half-support-analysis.json'}
    units={k:'1' for k in ['composition','relative_free_energy','interaction','gradient_parameter','entropy_curvature','support_margin']}
    def errors(obj):
        out=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:out+=[{'code':'dimensionless_support_units'}]
        return out
    artifacts=[];checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:off-half-support:1.0.1:'+name,'project_id':'EN-02',
            'artifact_type':'SufficientUniformGlobalMinimumSupport','producer_version':'sha256:'+CORRECTION_FREEZE,
            'payload_schema':'en02/off-half-support/'+name+'/1.0.1','payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+CORRECTION_FREEZE,
            'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+CORRECTION_FREEZE],'parent_artifact_ids':[]},
            'limitations':['Same exposed70profiles/1470source states;no new measurements,physical coefficients or independent sample.',
                'Known Bernoulli entropy support plus Poincare gives sufficient global-uniform regions,not exact binodals or phase-separated minima.',
                'First audit failed enclosure containment. Separately frozen reciprocal-log correction accepts identical primary results;old failure and sources remain.',
                'Shared canonical source and written calculus;different logarithm arithmetic and no primary/root-finder import. No formal proof checker.',
                'Primary paper inspected as extracted text;no archived raw body,graphical transcription,authenticity or redistribution-rights claim.',
                'No stationary fundamental reclassification,nonlinear kinetics,physical material,mobility,time,OCV,pack/aircraft energy or operating authority.']}
        assert not errors(obj),errors(obj);target=OUT/('off-half-support-'+name+'.artifact.json')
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
    p=argparse.ArgumentParser();p.add_argument('action',choices=['negative','contracts']);p.add_argument('--check',action='store_true')
    a=p.parse_args();globals()[a.action](a.check)
