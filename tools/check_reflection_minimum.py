"""Scientific claim/gate/source corruptions and portable derived proof artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
import analyze_reflection_minimum as presentation
record=presentation.record;OWNER,STAGE,OUT=presentation.OWNER,presentation.STAGE,presentation.OUT

def negative(check=False):
    pins,p,d,a=presentation.checked();path=OUT/'reflection-minimum-negative.json'
    if check:
        r=record.load(path)
        if r['status']!='PASS' or r['scientific_pins']!=pins or r['checker_sha256']!=record.sha(Path(__file__)) or r['whole_report_refusals']!=16 or len(r['checks'])!=16 or not all(c['rejected'] and c['structured_errors'] for c in r['checks']):raise ValueError('negative receipt identity/coverage')
        print({'status':'PASS','receipt_checks':16,'corruptions_reexecuted':False});return
    import audit
    audit.verify(d,pins['freeze.json'],pins['results/study.json'])
    bi=next(i for i,c in enumerate(d['stationary_cards']) if c['antisymmetric_class_minimum']);ni=next(i for i,c in enumerate(d['stationary_cards']) if c['accepted_numeric_energy_sign']=='INDETERMINATE');ri=next(i for i,s in enumerate(d['replications']) if s['new_global_status']=='NON_GLOBAL_BY_ACCEPTED_STRETCHED_COMPETITOR');hi=next(i for i,s in enumerate(d['half_mean_states']) if s['new_mean_half_minimizer_class']=='BELOW_REFLECTION_GATE_GENERAL_GLOBAL_SHAPE_UNRESOLVED');pi=next(i for i,s in enumerate(d['sharpness_probes']) if s['projection_effect']=='RAISES_ENERGY_BELOW_GATE')
    def unsupported_low_band(fake):
        row=fake['half_mean_states'][hi];old=row['new_mean_half_minimizer_class'];row['new_mean_half_minimizer_class']='TWO_REFLECTED_GLOBAL_FUNDAMENTALS_IDENTIFIED_IMPLICITLY';counter=fake['counts']['half_mean_minimizer_classes'];counter[old]-=1;counter[row['new_mean_half_minimizer_class']]+=1
    changes=[('missing-amplitude-card',lambda x:x['stationary_cards'].pop()),('missing-replication-role',lambda x:x['replications'].pop()),('missing-source-grid-role',lambda x:x['half_mean_states'].pop()),
        ('old-source-label-rewritten',lambda x:x['source_states'][0].update(parent_status='REPLACED')),('false-old-source-global-flag',lambda x:x['source_states'][0].update(new_uniform_global_certificate=True)),
        ('six-energy-sign-uncertainty-erased',lambda x:x['stationary_cards'][ni].update(accepted_numeric_energy_sign='NEGATIVE')),('source-period-midpoint-substitution',lambda x:x['stationary_cards'][bi].update(accepted_b_interval=['1','1'])),
        ('weakened-projection-gate',lambda x:x['stationary_cards'][bi].update(projection_gate='0')),('unsupported-coherent-low-band-promotion',unsupported_low_band),
        ('replicated-profile-promoted-global',lambda x:x['replications'][ri].update(new_global_status='GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION')),('wrong-orientation-count',lambda x:x['stationary_cards'][bi].update(global_minimizer_orientations=1)),
        ('erased-cosine-energy',lambda x:x['sharpness_probes'][pi].update(energy_minus_uniform_interval=['0','0'])),('reversed-sharpness-effect',lambda x:x['sharpness_probes'][pi].update(projection_effect='STRICTLY_REDUCES_ENERGY')),
        ('all-stiffness-global-promotion',lambda x:x.update(all_positive_stiffness_global_fundamental_claimed=True)),('off-half-phase-map-promotion',lambda x:x['limits'].update(off_half_phase_map=True)),('physical-validation-promotion',lambda x:x.update(physical_validation=True))]
    checks=[]
    for label,change in changes:
        fake=copy.deepcopy(d);change(fake)
        if fake==d:raise ValueError('no-op scientific corruption:'+label)
        try:audit.verify(fake,pins['freeze.json'],pins['results/study.json'])
        except ValueError as e:checks.append({'case':label,'rejected':True,'structured_errors':[{'code':'reflection_minimum_certificate_mismatch','message':str(e)}]})
        else:raise ValueError('scientific corruption accepted:'+label)
    r={'status':'PASS','scientific_pins':pins,'checker_sha256':record.sha(Path(__file__)),'whole_report_refusals':16,'positive_baseline_recomputed':True,'complete_source_gate_and_closed_form_probe_audit_per_corruption':True,'old_periods_not_recomputed':True,'checks':checks};record.write(path,r)
    print({'status':'PASS','whole_report_refusals':16})

def source_graph_errors(report):
    errors=[]
    if report['parent_pins']!=record.PINS:errors.append({'code':'reflection_parent_identity_mismatch','path':'parent_pins'})
    old,source=record.parents()
    if report['accepted_source_views_sha256']!=record.digest(source['views']):errors.append({'code':'reflection_view_graph_mismatch','path':'accepted_source_views_sha256'})
    if report['accepted_source_states_sha256']!=record.digest(source['source_states']) or report['source_states']!=source['source_states']:errors.append({'code':'reflection_state_graph_mismatch','path':'source_states'})
    return errors
def contracts(check=False):
    pins,p,d,a=presentation.checked();sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate,verify_payloads
    path=OUT/'reflection-minimum-fnd.json';created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat();units=p['units'];prefix='successors/reflection-minimum-v1/';artifacts=[];checks=[]
    parents=[record.load(OWNER/'docs/results/2026/11-19/stationary-branch-study.artifact.json')['artifact_id'],record.load(OUT/'coupled-entropy-study.artifact.json')['artifact_id']]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found.append({'code':'reflection_minimum_unit_contract','path':'units'})
        return found
    found=source_graph_errors(d)
    if found:raise ValueError(found)
    for label,payload in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('protocol',prefix+'protocol.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-21/reflection-minimum-analysis.json')]:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:reflection-minimum:1.0.0:'+label,'project_id':'EN-02','artifact_type':'ConditionalMeanHalfGlobalMinimumEvidence','producer_version':'sha256:'+pins['freeze.json'],'payload_schema':'en02/reflection-minimum/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+pins['freeze.json'],'source_refs':[prefix+'reference.md','successors/stationary-branch-v1/reference.md'],'parent_artifact_ids':parents},'limitations':[k+'='+str(v) for k,v in p['limits'].items()]}
        found=errors(obj)
        if found:raise ValueError(found)
        target=OUT/('reflection-minimum-'+label+'.artifact.json')
        if check:
            if target.read_bytes()!=record.encoded(obj):raise ValueError('FND readback:'+label)
        else:record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['stiffness']='m'
            found=errors(fake)
            if not found:raise ValueError('FND corruption accepted:'+kind)
            checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    lineage=[]
    for label,change in [('parent-hash',lambda x:x['parent_pins'].update({'successors/stationary-branch-v1/results/study.json':'0'*64})),('source-view-digest',lambda x:x.update(accepted_source_views_sha256='0'*64)),('missing-source-state',lambda x:x['source_states'].pop())]:
        fake=copy.deepcopy(d);change(fake);found=source_graph_errors(fake)
        if not found:raise ValueError('source graph corruption accepted')
        lineage.append({'case':label,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'scientific_pins':pins,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'source_graph_refusals':len(lineage),'source_graph_checks':lineage,'source_reports_reopened':len(record.PINS),'new_dataset_issued':False,'physical_validation':False}
    if check:
        if path.read_bytes()!=record.encoded(result):raise ValueError('FND receipt readback')
    else:record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks),'source_graph_refusals':len(lineage)})
if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['negative','contracts']);cli.add_argument('--check',action='store_true');a=cli.parse_args();globals()[a.mode](a.check)
