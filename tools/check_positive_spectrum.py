"""Actual whole-report/basis corruptions and seven derived FND-01 artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/positive-spectrum-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE)); sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record
from analyze_positive_spectrum import FREEZE,STUDY,AUDIT
def emit(name,value,check):
    path=OUT/('positive-spectrum-'+name+'.json')
    if check: assert path.read_bytes()==record.encoded(value)
    else: record.write(path,value)
def negative(check=False):
    original=record.load(STAGE/'results/study.json'); basis=record.read_basis(original['basis'])
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    assert record.pack(domain.verify(original,FREEZE,STUDY))==record.load(STAGE/'results/audit.json')
    def amp(d,t): d['fits'][0]['amplitudes_V'][0]='-1/1000'
    def false_upper(d,t): d['fits'][0]['minimum_uniform_error_bounds_V'][1]='0'
    def dual(d,t): d['fits'][0]['robust_dual_weights'][0][1]='1'
    def exp(d,t): t[0]['rows'][0][0]=0
    def budget(d,t): next(s for s in d['budget_screens'] if s['status']=='CATALOG_REFUTED')['status']='CATALOG_COMPATIBLE'
    mutations=[('missing-first-fit',lambda d,t:d['fits'].pop(0)),('missing-basis-row',lambda d,t:t[0]['rows'].pop()),
        ('negative-amplitude',amp),('invented-zero-error-upper',false_upper),('forged-robust-dual',dual),
        ('wrong-true-exponential-coefficient',exp),('favorable-budget-promotion',budget),
        ('wrong-source-fingerprint',lambda d,t:d['source_traces'][0].update(canonical_time_voltage_sha256='0'*64)),
        ('old-shape-lower-erased',lambda d,t:d['fits'][0].update(accepted_shape_lower_V='0')),
        ('wrong-time-unit',lambda d,t:d['unit_roles'].update(time='s')),
        ('unrestricted-spectrum-promotion',lambda d,t:d.update(unrestricted_positive_spectrum_exclusion=True)),
        ('physical-RC-parameter-promotion',lambda d,t:d.update(physical_RC_parameters_identified=True))]
    checks=[]
    for name,mutate in mutations:
        fake,altered=copy.deepcopy(original),copy.deepcopy(basis); mutate(fake,altered); assert fake!=original or altered!=basis
        raw=record.encoded(altered); fake['basis'].update(canonical_sha256=record.digest(altered),canonical_bytes=len(raw))
        try: domain.verify(fake,FREEZE,STUDY,supplied_basis=altered)
        except ValueError as error: checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'positive_spectrum_domain_rejection','message':str(error)}]})
        else: raise AssertionError('corruption admitted:'+name)
    value={'status':'PASS','positive_baseline_recomputed':True,'complete_report_corruptions_refused':len(checks),'checks':checks,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT,
        'tampered_canonical_basis_identity_recomputed_before_domain_check':True,'exceptions_counted':['ValueError']}
    emit('negative',value,check); print({'status':'PASS','complete_report_corruptions_refused':len(checks)})
def contracts(check=False):
    from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE); path=OUT/'positive-spectrum-fnd.json'
    created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs=[('freeze',STAGE/'freeze.json'),('study',STAGE/'results/study.json'),('basis',STAGE/'results/basis.json.gz'),
        ('audit',STAGE/'results/audit.json'),('analysis',OUT/'positive-spectrum-analysis.json'),('fits',OUT/'positive-spectrum-fits.csv'),
        ('points',OUT/'positive-spectrum-points.csv.gz')]
    limits=p['limits']+[
        'Source:Voicila,Enache,Vilciu,Seritan(2026),DOI10.21227/651q-8v82;related Voicila et al.(2025),Batteries11(5),186. CC BY4.0 https://creativecommons.org/licenses/by/4.0/. Raw bodies unchanged at original owner;new fits/certificates are derived changes without endorsement.',
        'Basis payload binds compressed bytes and canonical decompressed bytes in the study;point CSV gzip/canonical identities bind in analysis. No new dataset or source-body acquisition.']
    artifacts,checks=[],[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=p['unit_roles']: found+=[{'code':'spectrum_units','path':'units'}]
        if obj['producer_version']!='sha256:'+FREEZE: found+=[{'code':'spectrum_producer','path':'producer_version'}]
        return found
    for name,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:positive-spectrum:1.0.0:'+name,'project_id':'EN-02',
            'artifact_type':'SourceBoundPositiveExponentialEvidence','producer_version':'sha256:'+FREEZE,
            'payload_schema':'en02/positive-spectrum/'+name+'/1.0.0','payload_path':str(payload.relative_to(OWNER)),
            'payload_sha256':record.sha(payload),'units':p['unit_roles'],'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['https://doi.org/10.21227/651q-8v82','urn:sha256:'+record.sha(STAGE/'source-binding.json')],
                'parent_artifact_ids':[]},'limitations':limits}
        assert not errors(obj),errors(obj); target=OUT/('positive-spectrum-'+name+'.artifact.json')
        if check: assert target.read_bytes()==record.encoded(obj)
        else: record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['time']='s'
            found=errors(fake); assert found; checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    value={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_dataset_issued':False,'FND_source_changed':False,'physical_validation':False,'source_bodies_reused_in_place':True,'new_measurements':0}
    emit('fnd',value,check); print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['negative','contracts']); parser.add_argument('--check',action='store_true'); a=parser.parse_args()
    globals()[a.mode](a.check)
