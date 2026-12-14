"""Domain report refusals and exact FND-01 derived evidence identities."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/zero-quartic-sixth-v1';OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import sixth_records as record
import sixth_audit as domain
FREEZE='3e87904900b4230d134a2b6e4d68cf6550cb4f8ad957d5fb2351ea8ede5df5a5'
def negative(check=False):
    p=record.checked(FREEZE);original=record.load(STAGE/'results/study.json');domain.verify(original,p,FREEZE)
    mutations=[
        ('missing-algebraic-boundary',lambda d:d['boundaries'].pop()),
        ('missing-registered-amplitude',lambda d:d['boundaries'][0]['trials'].pop()),
        ('old-state-payload-rebound',lambda d:d.update(source_state_payload_sha256='0'*64)),
        ('Bernstein-positivity-forged',lambda d:d['proof']['Bernstein_coefficients_on_t_equals_4q'].__setitem__(3,'-1')),
        ('singular-endpoint-admitted',lambda d:d['proof'].update(w_equals_2_endpoint_included=True)),
        ('global-phase-map-promoted',lambda d:d['proof'].update(global_phase_map_solved=True)),
        ('zero-gradient-stiffness',lambda d:d['boundaries'][0]['coefficients'].update(b_interval=['0','0'])),
        ('third-harmonic-erased',lambda d:d['boundaries'][0]['coefficients'].update(e_interval=['0','0'])),
        ('sixth-coefficient-erased',lambda d:d['boundaries'][0]['coefficients'].update(sixth_interval=['0','0'])),
        ('finite-energy-forged',lambda d:d['boundaries'][0]['trials'][0].update(energy_interval=['0','0'])),
        ('fixed-amplitude-changed',lambda d:d['boundaries'][0]['trials'][0].update(amplitude='1')),
        ('physical-coefficient-promotion',lambda d:d['limits'].append('Physical coefficients and battery performance validated.'))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake);assert fake!=original
        try:domain.verify(fake,p,FREEZE)
        except (AssertionError,ValueError,KeyError,TypeError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'sixth_domain_rejection','exception_type':type(e).__name__}]})
        else:raise AssertionError('forgery accepted:'+name)
    result={'status':'PASS','positive_baseline_verified':True,'complete_report_corruptions_refused':len(checks),'checks':checks,'study_sha256':record.sha(STAGE/'results/study.json'),'checker_sha256':record.sha(Path(__file__))};path=OUT/'zero-quartic-sixth-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})

def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);path=OUT/'zero-quartic-sixth-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs=[('freeze',STAGE/'freeze.json'),('source-binding',STAGE/'source-binding.json'),('study',STAGE/'results/study.json'),('audit',STAGE/'results/audit.json'),('analysis',OUT/'zero-quartic-sixth-analysis.json')]
    units={'mean':'1','interaction':'1','gradient_stiffness':'1','free_energy':'1','amplitude':'1'};artifacts=[];checks=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'zero_quartic_sixth_units','path':'units'}]
        return found
    for name,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:zero-quartic-sixth:1.0.0:'+name,'project_id':'EN-02','artifact_type':'ZeroQuarticSixthEvidence','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/zero-quartic-sixth/'+name+'/1.0.0','payload_path':str(payload.relative_to(OWNER)),'payload_sha256':record.sha(payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':['Known dimensionless fixed-inventory regular-solution functional. Same exposed parent interactions and algebraic root definitions;no new measured specimen,dataset,physical coefficient or untouched confirmation.',
                'Exact positive sixth-order numerator and full-complement remainder establish strict local H1uniform minimality on the positive-bzero-quartic locus. The w2zero-stiffness endpoint is excluded.',
                'Eight inherited boundary views and24fixed three-mode curves are mathematical checks. No global minimum,full phase map,stationary branch,parameter unfolding,nucleation barrier or dynamics.',
                'Primary and checker share source definitions,written theory and Fraction primitives. Separate root/moment/Taylor arithmetic is not a formal proof checker or independent physical validation.',
                'All old147view outcomes,1470state dispositions,56global critical intervals,failed audits and measured negatives remain. No OCV,pack performance,chemistry ranking,hardware,publication or operating authority. FND identity is not scientific acceptance.']}
        assert not errors(obj),errors(obj);target=OUT/('zero-quartic-sixth-'+name+'.artifact.json')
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
