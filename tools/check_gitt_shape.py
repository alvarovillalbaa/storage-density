"""Complete-record scientific refusals and versioned derived-only interchange."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/gitt-shape-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_gitt_shape import FREEZE,scientific_pins

def negative(check=False):
    pins=scientific_pins();d=record.load(STAGE/'results/study.json');raw=record.tape(STAGE/'results/quartets.csv.gz');assert audit.verify(d,raw,FREEZE,pins['results/study.json'])==record.load(STAGE/'results/audit.json')
    mutations=[('missing-source-trace',lambda d:d['source_traces'].pop()),('source-rest-current-forgery',lambda d:d['source_traces'][0].update(nonzero_recorded_rest_current_samples=1)),
        ('missing-shape',lambda d:d['shape_certificates'].pop()),('foreign-source-run',lambda d:d['shape_certificates'][0].update(first_source_index=0)),
        ('wrong-orientation',lambda d:d['shape_certificates'][0].update(orientation=-1)),('negative-shape-error',lambda d:d['shape_certificates'][0].update(minimum_uniform_error_V='-1')),
        ('missing-hull-start',lambda d:d['shape_certificates'][0].update(majorant_source_knots=[1])),('sample-denominator',lambda d:d['shape_certificates'][0].update(samples_checked=1)),
        ('invalid-dual-target',lambda d:d['shape_certificates'][0].update(critical_dual_witness={'kind':'MONOTONE','support_index':0,'target_index':-1})),
        ('shape-promoted-spectrum',lambda d:d['shape_certificates'][0].update(positive_spectrum_existence_established=True)),
        ('global-spectrum-admission',lambda d:d.update(positive_spectrum_global_existence_established=True)),
        ('physical-budget-calibration',lambda d:d['limits'].update(budgets_are_calibrated_sensor_uncertainty=True)),
        ('whole-matrix-denominator',lambda d:d['counts'].update(quartet_budget_decisions=d['counts']['quartet_budget_decisions']-1))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(d);mutate(fake)
        try:audit.verify(fake,raw,FREEZE,pins['results/study.json'])
        except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,StopIteration) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'gitt_shape_certificate_refused','message':str(e)}]})
        else:raise AssertionError('complete report corruption admitted:'+name)
    header,line,remaining=raw.split(b'\n',2);fields=line.decode().split(',');fields[-1]=str(int(fields[-1])^1);forged=header+b'\n'+','.join(fields).encode()+b'\n'+remaining
    try:audit.verify(d,forged,FREEZE,pins['results/study.json'])
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,StopIteration) as e:checks.append({'case':'candidate-refutation-mask-forgery','rejected':True,'structured_errors':[{'code':'gitt_shape_certificate_refused','message':str(e)}]})
    else:raise AssertionError('forged candidate mask admitted')
    result={'status':'PASS','positive_complete_audit':True,'complete_record_refusals':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':pins['results/study.json'],'audit_sha256':pins['results/audit.json']};path=OUT/'gitt-shape-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_record_refusals':len(checks)})

def contracts(check=False):
    from research_contracts import validate,verify_payloads
    pins=scientific_pins();p=record.checked(FREEZE);path=OUT/'gitt-shape-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat();refs=['urn:sha256:'+FREEZE]+['urn:sha256:'+s['sha256'] for _,s in sorted(p['sources'].items())]
    prefix='successors/gitt-shape-v1/';payloads=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('quartets',prefix+'results/quartets.csv.gz'),('analysis','docs/results/2026/11-21/gitt-shape-analysis.json')]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=p['units']:found+=[{'code':'gitt_shape_units','path':'units'}]
        if obj['provenance']['source_refs']!=refs:found+=[{'code':'gitt_shape_source_graph','path':'provenance.source_refs'}]
        return found
    artifacts=[];checks=[];graph=[]
    for label,payload in payloads:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:gitt-shape:1.0.0:'+label,'project_id':'EN-02','artifact_type':'ConditionalGITTRelaxationShape','producer_version':'sha256:'+FREEZE,'payload_schema':'en02/gitt-shape/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':p['units'],'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':refs,'parent_artifact_ids':[]},'limitations':['Derived conditional analysis of the complete already-recovered NMC electrical cohort;no new physical observation or independent specimen. Source attribution Thenaisie,Ahmad,Lee2022,DOI10.17632/98thdkgp8z.1,declaredCCBY4.0.','Two authored voltage orientations and0/0.1/1/10mVbudgets are sensitivity roles,not authenticated current polarity or calibrated instrument uncertainty. Physical clock,metrology and serial remain open.','Positive modal amplitudes,constant parameters,isothermal zero-current relaxation are model premises. Passivity alone does not imply same-sign amplitudes. No R0,RC,diffusion,equilibrium,chemistry or pack parameter is identified.','Exact global uniform shape optima are broader than positive spectra. Compatible closed local moment cones do not establish finite rates or one globally consistent spectrum. No native/downstream admission.','All source rows,rest runs,candidate masks,clock refusals,negative outcomes and earlier failures remain. Distinct arithmetic shares the source table,theory and stdlib;not formal proof checking,independent human review or physical validation.']}
        assert not errors(obj),errors(obj);target=OUT/('gitt-shape-'+label+'.artifact.json')
        if check:assert target.read_bytes()==record.encoded(obj)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['uniform_shape_error']='ohm'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
        if label=='study':
            for kind in ['missing','foreign','reordered']:
                fake=copy.deepcopy(obj)
                if kind=='missing':fake['provenance']['source_refs']=refs[:-1]
                elif kind=='foreign':fake['provenance']['source_refs'][-1]='urn:sha256:'+'0'*64
                else:fake['provenance']['source_refs']=list(reversed(refs))
                found=errors(fake);assert found;graph.append({'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'tamper_refusals':len(checks),'source_reference_graph_refusals':len(graph),'checks':checks,'source_reference_graph_checks':graph,'new_dataset_issued':False,'new_measurements':0,'new_empirical_source_bodies':0,'physical_validation':False,'FND_source_changed':False}
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks),'source_reference_graph_refusals':len(graph)})

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('mode',choices=['negative','contracts']);c.add_argument('--check',action='store_true');a=c.parse_args();globals()[a.mode](a.check)
