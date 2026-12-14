"""Whole-report optimality forgeries and unit-bound derived FND artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/passive-relaxation-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='2d6872746af6e58def7eedd3925cc7bca5d1859c7f6688995a53c89ea1ea3652'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-source-trace',lambda d:d['source_traces'].pop()),('missing-window',lambda d:d['window_fits'].pop()),
        ('zero-optimal-error',lambda d:d['window_fits'][0].update(minimum_uniform_error_V='0')),
        ('empty-primal-hull',lambda d:d['window_fits'][0].update(minorant_source_knots=[])),
        ('dual-weight-erasure',lambda d:next(r for r in d['window_fits'] if r['critical_dual_witness']['kind']=='CONVEX_CHORD')['critical_dual_witness'].update(left_weight='0')),
        ('forged-curve-digest',lambda d:d['window_fits'][0].update(fitted_oriented_curve_sha256='0'*64)),
        ('wrong-orientation',lambda d:d['window_fits'][0].update(orientation=-1)),
        ('inflated-budget',lambda d:d['budget_screens'][0].update(allowance_V='1')),
        ('false-compatibility',lambda d:next(r for r in d['budget_screens'] if r['status']=='POSITIVE_RC_SHAPE_REFUTED_FOR_BUDGET').update(status='SHAPE_COMPATIBLE_ONLY')),
        ('forged-slow-timescale',lambda d:d['hidden_slow_modes'][0].update(tau_h='1/1000')),
        ('zero-slow-departure',lambda d:d['hidden_slow_modes'][0].update(supremum_curve_difference_V=['0','0'])),
        ('equilibrium-promotion',lambda d:d.update(equilibrium_voltage_identified=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json')}
    path=OUT/'passive-relaxation-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'passive-relaxation-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/passive-relaxation-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/passive-relaxation-analysis.json')]
    units={'voltage':'V','uniform_error':'V','time':'h','relaxation_time_constant':'h','voltage_slope':'V/h','voltage_curvature':'V/h^2','convex_weight':'1','exponential_argument':'1','source_index':'1','nominal_SOC':'%'}
    checks=[];artifacts=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'passive_relaxation_units','path':'units'}]
        return found
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:passive-relaxation:1.0.0:'+label,'project_id':'EN-02','artifact_type':'FiniteRestShapeEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'en02/passive-relaxation/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Conditional exact source-point optimum for decreasing convex oriented voltage,a necessary but insufficient gate for nonnegative relaxation amplitudes. A passive circuit alone does not guarantee positive modal initial states.',
                'All18exposed traces and54overlapping windows remain. Authored deterministic0/0.1/1mVbudgets are not calibrated accuracy,noise or statistical coverage. Printed clock coordinates are assumed;physical error causes remain unidentified.',
                'Twenty-seven slow-mode controls require an already passive starting curve with sufficient data-error slack. They are not source fits,exact noiseless aliases,inferred time constants or equilibrium intervals.',
                'Existing source blobs preserve publisher attribution and CC-BY-4.0. Commit association remains unsigned,original workbook/Header and metrology uninspected;nominal SOC does not authenticate matched chemical state or physical replicates.',
                'No RC existence,equilibrium,intrinsic hysteresis,physical validation,chemical energy,pack performance,hardware or operating authority. Earlier failures remain unchanged;FND identity checks do not establish scientific applicability.']}
        assert not errors(obj),errors(obj);path=OUT/('passive-relaxation-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['voltage_slope']='V'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'physical_validation':False,'equilibrium_voltage_identified':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
