"""Actual report forgeries,complete cover structure and portable derived proofs."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as F
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/continuum-dual-v1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_continuum_dual import FREEZE,STUDY,AUDIT


def partition(tape):
    if len(tape)!=108:raise ValueError('complete tape denominator')
    for row in tape:
        xs=row['breakpoints_x']
        if xs[0]!='0' or xs[-1] is not None or any(v is None for v in xs[:-1]):raise ValueError('zero/infinite rate coverage')
        finite=list(map(F,xs[:-1]))
        if any(a>=b for a,b in zip(finite,finite[1:])):raise ValueError('ordered continuous partition')


def negative(check=False):
    report=record.load(STAGE/'results/study.json');baseline=audit.verify(report,FREEZE,STUDY)
    assert baseline==record.load(STAGE/'results/audit.json') and record.sha(STAGE/'results/audit.json')==AUDIT
    mutations=[('missing-seed',lambda d:d['proofs'].pop()),('physical-RC-promotion',lambda d:d['limits'].update(physical_RC_parameters_identified=True)),
        ('clock-unit-forgery',lambda d:d['unit_roles'].update(time='s')),('source-clock-erased',lambda d:d['proofs'][0].update(window_duration_h='1')),
        ('raw-weight-forgery',lambda d:d['proofs'][0]['raw_dual_weights'][0].__setitem__(1,'1')),
        ('negative-repair-B',lambda d:d['proofs'][0].update(B_upper='-1')),
        ('fake-repair-gap',lambda d:d['proofs'][0].update(B_gap='-1')),
        ('repaired-objective-promoted',lambda d:d['proofs'][0].update(all_rate_dual_objective_lower_V='1')),
        ('repaired-norm-erased',lambda d:d['proofs'][0].update(repaired_dual_L1norm='0')),
        ('global-window-closure-forgery',lambda d:d['windows'][0].update(minimum_uniform_error_bounds_V=['0','0']))]
    results=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(report);mutate(fake)
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError) as e:
            results.append({'case':name,'rejected':True,'structured_errors':[{'code':'All_rate_dual_refused','message':str(e)}]})
        else:raise AssertionError('whole-report forgery admitted:'+name)
    p=record.checked(FREEZE);tape=record.read_covers(report['cover_binding'],p);partition(tape)
    focused=[]
    for name,mutate in [('missing-zero-rate',lambda t:t[0]['breakpoints_x'].__setitem__(0,'1')),('missing-infinite-tail',lambda t:t[0]['breakpoints_x'].pop()),('nonmonotone-cells',lambda t:t[0]['breakpoints_x'].__setitem__(1,'-1'))]:
        fake=copy.deepcopy(tape);mutate(fake)
        try:partition(fake)
        except ValueError as e:focused.append({'case':name,'rejected':True,'structured_errors':[{'code':'Continuum_partition_refused','message':str(e)}]})
        else:raise AssertionError('broken continuum admitted:'+name)
    result={'status':'PASS','positive_complete_independent_audit':True,'complete_report_corruptions_refused':len(results),'checks':results,
        'focused_partition_refusals':len(focused),'partition_checks':focused,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT}
    path=OUT/'continuum-dual-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(results),'focused_partition_refusals':len(focused)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE);d=record.load(STAGE/'results/study.json');tape=record.read_covers(d['cover_binding'],p);partition(tape)
    path=OUT/'continuum-dual-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/continuum-dual-v1/'
    payloads=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),
              ('cover',prefix+'results/covers.json.gz'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-20/continuum-dual-analysis.json')]
    units=p['unit_roles']
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found += [{'code':'exact_clock_positive_spectrum_units','path':'units'}]
        return found
    artifacts=[];checks=[]
    for label,payload in payloads:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:continuum-dual:1.0.0:'+label,'project_id':'EN-02',
            'artifact_type':'ConditionalAllRateRelaxationCertificate','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/continuum-dual/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Same exposed18LFPcurves/25938source samples,exact printed clocks and reused sparse catalogue seeds. No new measurement,independent specimen or protected holdout.',
                'All-rate repair uses signed monotone ratio covers from zero through infinity and applies to free intercept plus finite positive mixtures at arbitrary positive finite rates. Positive initial polarizations are an extra premise;general passivity and mixed signs are not characterized.',
                'Budget exclusions and mathematical witnesses concern whole recorded windows. Old full-point primal/shape certificates are accepted pinned evidence,reused rather than globally recomputed. Global minimax gaps and unresolved realization remain.',
                'Repair gap and exponential intervals are computational. Authored voltage budgets are not authenticated clock/voltage metrology,confidence coverage,physical RCparameters,equilibrium,OCV,chemistry or pack performance.',
                'The audit uses separate positive-exp/reciprocal arithmetic and Decimal source parsing but shares ratio monotonicity,Fraction and old source provenance. No formal proof checker,prospective validation,hardware or operating authority.']}
        assert not errors(obj),errors(obj);target=OUT/('continuum-dual-'+label+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['time']='s'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'cover_cells_reopened':sum(len(r['breakpoints_x'])-1 for r in tape),'new_measurements':0,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['negative','contracts']);cli.add_argument('--check',action='store_true');a=cli.parse_args();globals()[a.mode](a.check)
