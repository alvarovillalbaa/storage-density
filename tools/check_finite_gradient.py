"""Complete-result forgery controls and dimensionless FND exchanges."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/finite-gradient-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='f7b16e9f865fd07ddf0d743e639b66b4aa3a9001bd45525e3d9b617803dca9da'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-profile',lambda d:d['profiles'].pop()),('missing-case',lambda d:d['cases'].pop()),('missing-trial',lambda d:d['energy_trials'].pop()),
        ('missing-mode',lambda d:d['cases'][0]['modes'].pop()),('tail-claim',lambda d:d['cases'][0]['tail'].update(all_omitted_strictly_decaying=False)),
        ('curvature',lambda d:d['cases'][0].update(bulk_curvature='0')),('growth-status',lambda d:next(r for r in d['cases'] if r['linear_status']=='GROWING').update(linear_status='DECAYING')),
        ('marginal-erasure',lambda d:next(r for r in d['cases'] if r['linear_status']=='MARGINAL')['neutral_modes'].clear()),
        ('fixed-inventory-zero-mode',lambda d:d['cases'][0]['modes'][0].update(n=0)),
        ('false-global-certificate',lambda d:next(r for r in d['cases'] if r['global_status']=='NOT_DETERMINED').update(global_status='UNIFORM_UNIQUE_GLOBAL_MINIMUM')),
        ('energy-bound',lambda d:d['energy_trials'][0].update(energy_change_interval=['0','0'])),('physical-promotion',lambda d:d.update(physical_validation=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json')}
    path=OUT/'finite-gradient-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'finite-gradient-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/finite-gradient-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),
        ('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/finite-gradient-analysis.json')]
    units={k:'1' for k in ['interaction','composition','first_mode_gradient','coordinate','time_normalized','growth_per_normalized_time','average_free_energy','energy_difference']}
    checks=[];artifacts=[]
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:result+=[{'code':'finite_gradient_normalized_units','path':'units'}]
        return result
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:finite-gradient:1.0.0:'+label,'project_id':'EN-02','artifact_type':'ClosedDomainGradientEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'en02/finite-gradient/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,
            'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['All quantities are dimensionless after explicit normalization;no physical length,time,mobility,temperature,material coefficients or observations selected.',
                'Closed one-dimensional fixed-inventory gradient functional with no flux,natural boundaries and no reservoir reactions,surface energy,elasticity or anisotropy. Infinite modal tails are qualified only for the written linear operator.',
                'The sufficient global uniform-minimum proof is distinct from local spectra;NOT_DETERMINED does not prove metastability or a lower-energy equilibrium. Cosine trial bounds are not stationary states,global optimization or nonlinear trajectories.',
                'No finite-domain miscibility solver,calibrated electrode OCV,chemical energy,pack/thermal/lifetime inference,physical validation or operating authority. All earlier bulk/data/native failures remain unchanged.',
                'Source theory read in web-rendered HTML;no original article bytes or independently assessed proof. FND validates structured payload identity,not material applicability or a formal theorem.']}
        assert not errors(obj),errors(obj);path=OUT/('finite-gradient-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['growth_per_normalized_time']='s^-1'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'physical_validation':False,'physical_scales_assigned':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
