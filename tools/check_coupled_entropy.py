"""Whole-report and self-consistent false-dual refusals;derived FND01 exchange."""
import argparse
import copy
from datetime import datetime,timezone
from fractions import Fraction as F
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/coupled-entropy-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_coupled_entropy import FREEZE,STUDY,AUDIT


def target(d):return next(r for r in d['views'] if r['action']=='NEW_ALL_FIELD_UPPER')


def false_dual(d):
    c=target(d)['scalar_certificate'];U=F(c['auxiliary_supremum_bounds'][1])/2;A=F(c['A0']);K=F(c['K']);t0=F(c['split_t']);D=F(c['D_upper'])
    vertex=min(t0,max(F(0),K/(6*U)));coeff=[U-A,-K,3*U]
    c.update(auxiliary_supremum_bounds=[str(U),str(U)],dual_quadratic_coefficients=list(map(str,coeff)),dual_minimizer_t=str(vertex),
        dual_minimum=str(coeff[0]+coeff[1]*vertex+coeff[2]*vertex*vertex),tail_guard=str(U*(1+3*t0*t0)-D))


def negative(check=False):
    original=record.load(STAGE/'results/study.json');assert audit.verify(original,FREEZE,STUDY)==record.load(STAGE/'results/audit.json')
    mutations=[('missing-view',lambda d:d['views'].pop()),('missing-source-state',lambda d:d['source_states'].pop()),
        ('missing-composition',lambda d:d['composition_constants'].pop()),
        ('C-underestimate',lambda d:d['composition_constants'][0].update(C_bounds=['0','0'])),
        ('scalar-witness-promoted-field',lambda d:target(d)['scalar_certificate'].update(composition_field_witness=True)),
        ('self-consistent-false-upper-dual',false_dual),
        ('dual-coefficient-forgery',lambda d:target(d)['scalar_certificate'].update(dual_quadratic_coefficients=['0','0','0'])),
        ('tail-guard-forgery',lambda d:target(d)['scalar_certificate'].update(tail_guard='-1')),
        ('old-lower-erasure',lambda d:next(r for r in d['views'] if r['action']=='NEW_ALL_FIELD_UPPER' and F(r['parent_critical_b_interval'][0])>0)['new_critical_b_interval'].__setitem__(0,'0')),
        ('coercivity-inflation',lambda d:target(d).update(L2_coercivity_lower='100')),
        ('identified-parent-erasure',lambda d:d['views'][0].update(new_critical_b_interval=['0','1'])),
        ('old-state-label-erasure',lambda d:d['source_states'][0].update(parent_status='UNIFORM_UNSTABLE_NOT_GLOBAL')),
        ('false-global-state',lambda d:next(r for r in d['source_states'] if r['parent_status']=='UNIFORM_UNSTABLE_NOT_GLOBAL').update(new_uniform_global_certificate=True)),
        ('full-phase-map-promotion',lambda d:d['limits'].update(full_phase_map_solved=True)),
        ('physical-material-promotion',lambda d:d['limits'].update(material_gradient_coefficient_identified=True)),
        ('exact-boundary-count-forgery',lambda d:d['counts'].update(exact_new_phase_boundaries=56))]
    checks=[]
    for name,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE,STUDY)
        except (ValueError,KeyError,TypeError,IndexError,AssertionError) as e:checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'coupled_entropy_refused','message':str(e)}]})
        else:raise AssertionError('whole-report corruption admitted:'+name)
    result={'status':'PASS','complete_report_refusals':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'audit_sha256':AUDIT}
    path=OUT/'coupled-entropy-negative.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_refusals':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'coupled-entropy-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/coupled-entropy-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('source-review',prefix+'source-review.json'),
        ('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-21/coupled-entropy-analysis.json')]
    units={v:'1' for v in ['composition','normalized_length','dimensionless_free_energy','gradient_stiffness','L2_coercivity','mode_complement_fraction']}
    def errors(obj):
        e=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:e+=[{'code':'coupled_entropy_units','path':'units'}]
        return e
    artifacts=[];checks=[]
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:coupled-entropy:1.0.0:'+label,'project_id':'EN-02','artifact_type':'ConditionalAllFieldGradientUpperBound',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'en02/coupled-entropy/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['Same authored dimensionless regular-solution H1energy on a free-endpoint unit interval with fixed mean. The all-field sufficient upper is not an exact phase boundary,physical material calibration or native battery model.',
                'Quartic entropy remainder and Neumann mode-complement cost are coupled without selecting composition profiles. Rational scalar witnesses certify an auxiliary maximum;they are not competing composition fields or new critical lower bounds.',
                'All147views/1470old state labels retained. Parent critical lowers and91identified cases are reused,not globally recomputed;new uniform-global flags remain separate. All56new critical intervals retain positive width.',
                'Independent log/root and exact quadratic/tail dual arithmetic share source IO,written theory and old proofs. No formal proof assistant,independent material observation,stationary optimizer or full nonlinear phase map.',
                'Midpoint coercivity is dimensionless L2energy control,not kinetics,nucleation barrier,seconds,particle size,voltage,Wh/kg,pack improvement,operating authority or consumer admission.']}
        assert not errors(obj),errors(obj);path=OUT/('coupled-entropy-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['gradient_stiffness']='m'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['negative','contracts']);parser.add_argument('--check',action='store_true');args=parser.parse_args();globals()[args.mode](args.check)
