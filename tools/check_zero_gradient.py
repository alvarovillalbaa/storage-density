"""Actual report-domain refusals and immutable dimensionless FND transport."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
from analyze_zero_gradient import record, OWNER, STAGE, OUT, CORRECTION, FREEZE, CORRECTION_FREEZE, corrected, analyze


def negative(check):
    protocol=corrected.checked(CORRECTION_FREEZE); base=record.load(STAGE/'results/study.json')
    verify=corrected.verifier(); verify(base,protocol,FREEZE)
    def mixed(r): return next(v for v in r['views'] if v['H1_attainment']=='INFIMUM_NOT_ATTAINED')
    def critical(r): return next(v for v in r['views'] if v['local_uniform_status']=='CRITICAL_STRICT_GLOBAL_MINIMUM')
    mutations=[
        ('drop_parameter_view',lambda r:r['views'].pop()),
        ('claim_H1_mixture_attainment',lambda r:mixed(r).update(H1_attainment='TWO_VALUED_MIXTURE')),
        ('deny_measurable_attainment',lambda r:mixed(r).update(measurable_attainment='INFIMUM_NOT_ATTAINED')),
        ('misclassify_critical_endpoint',lambda r:critical(r).update(local_uniform_status='NOT_LOCAL_MINIMUM')),
        ('break_inventory',lambda r:r['recovery_curves'][0].update(inventory_residual='1/100')),
        ('break_width_stiffness_pair',lambda r:r['recovery_curves'][0].update(b='1')),
        ('invent_negative_plateau',lambda r:r['recovery_curves'][0].update(low_plateau_length_interval=['-1','-1'])),
        ('erase_recovery_upper_bound',lambda r:r['recovery_curves'][0].update(energy_excess_above_bulk_infimum_upper='0')),
        ('reverse_spinodal_cubic_sign',lambda r:r['spinodal_boundaries'][0].update(cubic_energy_coefficient_interval=['1','1'])),
        ('erase_critical_energy',lambda r:r['critical_curves'][0].update(energy_interval=['0','0'])),
        ('alter_old_state_binding',lambda r:r.update(source_states_sha256='0'*64)),
        ('claim_physical_interface',lambda r:r.update(physical_interface_width_identified=True))]
    results=[]
    for name,mutate in mutations:
        fake=deepcopy(base); mutate(fake)
        try: verify(fake,protocol,FREEZE)
        except ValueError as exc:
            results.append({'case':name,'rejected':True,'structured_errors':[{'code':'zero_gradient_domain_refused','reason':str(exc)}]})
        else: raise ValueError('forged complete report accepted:'+name)
    result={'status':'PASS','positive_baseline_recomputed':True,'complete_report_corruptions_refused':len(results),
        'checks':results,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json'),
        'correction_freeze_sha256':CORRECTION_FREEZE,'no_on_disk_scientific_mutation':True}
    path=OUT/'zero-gradient-negative.json'
    if check: assert path.read_bytes()==record.encoded(result)
    else: record.exclusive(path,result)
    print({'status':'PASS','actual_domain_refusals':len(results)})


def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    analyze(); target=OUT/'zero-gradient-fnd.json'
    created=record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json',
        'correction-freeze':CORRECTION/'freeze.json','study':STAGE/'results/study.json',
        'accepted-audit':CORRECTION/'results/audit.json','analysis':OUT/'zero-gradient-analysis.json','views':OUT/'zero-gradient-views.csv'}
    units={'free_energy_per_site_over_kBT':'1','composition':'1','gradient_stiffness':'1',
        'normalized_coordinate':'1','normalized_trial_width':'1','phase_fraction':'1'}
    def errors(obj):
        result=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: result.append({'code':'zero_gradient_units_differ'})
        return result
    artifacts=[]; checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'EN-02:zero-gradient:1.0.1:'+name,'project_id':'EN-02',
            'artifact_type':'ConditionalZeroGradientAttainment','producer_version':'sha256:'+CORRECTION_FREEZE,
            'payload_schema':'en02/zero-gradient/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),
            'payload_sha256':record.sha(path),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+CORRECTION_FREEZE,
                'source_refs':['urn:sha256:'+FREEZE,'urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':[
                'Same authored dimensionless energy and147exposed parameter views;1470older state labels unchanged. No new measured specimen or holdout.',
                'At exactly zero stiffness,60H1infima are not attained while measurable two-phase mixtures attain them;87uniform unique global minima. Function spaces are essential to these labels.',
                '180C2quintic trial profiles retain exact inventory and upper energy bounds at b=width^2;not minimizing profiles,physical interface widths or a finite-positive-b phase map.',
                'Eight off-center zero-curvature boundaries have negative cubic witnesses;w=2,mean=1/2 has a positive quartic global bound. Three finite cosine checks illustrate the critical result.',
                'Original audit failed a Decimal80 singleton symmetry check. Frozen1.0.1correction inserts the exact mean-half lever identity into hash-pinned original audit bytes;original failure and primary outcome remain unchanged. No weakened tolerance or new independent confirmation.',
                'Accepted bulk source intervals,written model and standard-library arithmetic are shared;separate Decimal roots/energies and exact polynomial identities are not a formal proof checker or physical validation.',
                'No physical coefficient,temperature,length,kinetic time,voltage,energy density,material ranking,battery performance,hardware,publication or operating authority.',
                'No new acquisition,environment,dependency,recovered-laptop merge or dataset. Source export/fresh installation remain storage-gated.']}
        found=errors(obj)
        if found: raise ValueError(found)
        artifact=OUT/('zero-gradient-'+name+'.artifact.json')
        if check: assert artifact.read_bytes()==record.encoded(obj)
        else: record.exclusive(artifact,obj)
        artifacts.append({'path':artifact.name,'sha256':record.sha(artifact)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['normalized_trial_width']='m'
            found=errors(fake)
            if not found: raise ValueError('FND tamper accepted')
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),
        'checks':checks,'new_dataset_issued':False,'FND_source_changed':False,'physical_validation':False,
        'producer_is_corrected_audit_version':True,'primary_and_correction_freezes_bound':True}
    if check: assert target.read_bytes()==record.encoded(result)
    else: record.exclusive(target,result)
    print({'status':'PASS','FND_artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['negative','contracts']); p.add_argument('--check',action='store_true'); a=p.parse_args()
    globals()[a.mode](a.check)
