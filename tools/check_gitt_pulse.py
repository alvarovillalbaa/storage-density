"""Summarize the audited pulse fits and verify portable evidence bindings."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction as Q
import json
from pathlib import Path
from statistics import median
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-pulse-v1'
OUT = OWNER/'docs/results/2026/11-24'
PREFIX = 'gitt-pulse-'
PATHS = {'freeze':STAGE/'freeze.json','study':STAGE/'results/study.json','audit':STAGE/'results/audit.json'}
sys.path[:0] = [str(STAGE),str(OWNER.parent/'research-contracts/src')]
import record
from research_contracts import validate, verify_payloads


def verify(study,audit,p,pins):
    need = record.need
    need(study['status']==audit['status']=='PASS' and study['version']==record.VERSION and
         study['freeze_sha256']==audit['freeze_sha256']==pins['freeze'] and audit['study_sha256']==pins['study'] and
         study['counts']==audit['counts'] and audit['affine_optimizer_imported'] is False,'linked independent audit')
    need(study['physical_validation'] is audit['physical_validation'] is False and
         study['new_measurements']==0 and study['operating_authority']=='none','physical and measurement bounds')
    need(study['source_pins']==record.PINS and study['units']==p['units'],'frozen electrical cohort')
    expected = [(m,i) for m in p['source_labels_min'] for i in range(1,p['source_pulses_per_label']+1)]
    need([(r['rest_label_min'],r['pulse']) for r in study['pulses']]==expected,'complete pulse roster')
    need(all([w['window'] for w in r['windows']]==list(p['windows_s_from_first_active']) for r in study['pulses']),
         'complete window matrix')


def ranges(rows,model):
    endpoints = [list(map(Q,x[model]['error_interval_V'])) for x in rows]
    return {n:[f(r[i] for r in endpoints) for i in (0,1)]
            for n,f in [('minimum',min),('median',median),('maximum',max)]}


def cohort(windows,p):
    result = {'windows':len(windows),'shape_winners':dict(Counter(w['sqrt_vs_linear'] for w in windows)),
              'error_intervals_V':{k:ranges(windows,k) for k in ('linear_time','sqrt_first_sample','sqrt_onset_bracket')},
              'screens':{}}
    for kind in ('linear_time','sqrt_first_sample','sqrt_onset_bracket'):
        result['screens'][kind] = {tag:dict(Counter(r['screens'][kind][j] for r in windows))
                                   for j,tag in enumerate(p['screen_budgets_V'])}
    return result


def analysis(study,p,pins):
    groups = {}
    for name in p['windows_s_from_first_active']:
        slots = [next(w for w in r['windows'] if w['window']==name) for r in study['pulses']]
        matched = [v for v in slots if v['status']=='EVALUATED' and v['sqrt_vs_linear'] is not None]
        stable = [v for v in matched if v['literal_minus_one_A_plateau']]
        times = [list(map(Q,r['timing_improvement_interval_V'])) for r in matched]
        groups[name] = {'scheduled':len(slots),'unavailable':sum(r['status']!='EVALUATED' for r in slots),
                        'no_onset_bracket':sum(r['status']=='EVALUATED' and r['sqrt_vs_linear'] is None for r in slots),
                        'all_matched':cohort(matched,p),'literal_plateau':cohort(stable,p),
                        'timing_improvement_median_V':[median(r[i] for r in times) for i in (0,1)],
                        'timing_improvement_over_point_one_mV':sum(r[0]>Q(1,10000) for r in times)}
    paired = []
    for r in study['pulses']:
        windows = {w['window']:w for w in r['windows']}
        full,inner = windows['full'],windows['10-30']
        if full.get('sqrt_vs_linear') is not None and inner.get('sqrt_vs_linear') is not None:
            fl,fu = map(Q,full['sqrt_onset_bracket']['error_interval_V'])
            il,iu = map(Q,inner['sqrt_onset_bracket']['error_interval_V'])
            paired.append({'rest_label_min':r['rest_label_min'],'pulse':r['pulse'],'gain_interval_V':[max(0,fl-iu),fu-il]})
    return {'status':'PASS','pins':pins,'counts':study['counts'],'windows':groups,
            'paired_full_minus_10_30_error':{'pairs':len(paired),'strictly_positive':sum(r['gain_interval_V'][0]>0 for r in paired),
                                            'median_interval_V':[median(r['gain_interval_V'][i] for r in paired) for i in (0,1)]},
            'physical_validation':False,'new_measurements':0}


def refusals(study,audit,p,pins):
    first = study['pulses'][0]
    cases = [('missing_pulse',{**study,'pulses':study['pulses'][:-1]},audit,'complete pulse roster'),
             ('missing_window',{**study,'pulses':[{**first,'windows':first['windows'][:-1]},*study['pulses'][1:]]},
               audit,'complete window matrix'),
             ('physical_promotion',{**study,'physical_validation':True},audit,'physical and measurement bounds'),
             ('wrong_audit',study,{**audit,'study_sha256':'0'*64},'linked independent audit')]
    for name,data,proof,why in cases:
        try:
            verify(data,proof,p,pins)
        except ValueError as e:
            assert str(e)==why
            yield {'case':name,'rejected':True,'reason':why}
        else:
            raise ValueError('altered playback accepted '+name)


def artifacts(p,pins,created):
    previous = OWNER/'docs/results/2026/11-21/gitt-recovery-source-rows.artifact.json'
    parent = record.load(previous)
    assert parent['payload_sha256']==record.PINS['results/source-rows.csv.gz']
    assert not validate(parent,'artifact',root=OWNER) and not verify_payloads(parent,root=OWNER)
    revision = 'sha256:'+pins['freeze']
    refs = ['urn:sha256:'+v for v in [*record.PINS.values(),record.KERNEL_SHA]]
    pedigree = {'created_at':created,'producer_revision':revision,'source_refs':refs,
                'parent_artifact_ids':[parent['artifact_id']]}

    def errors(v):
        result = validate(v,'artifact',root=OWNER)+verify_payloads(v,root=OWNER)
        for k,n in [('producer_version',revision),('units',p['units']),('provenance',pedigree)]:
            if v[k]!=n:
                result.append({'code':'gitt_pulse_'+k,'path':k})
        return result

    outputs,negatives = {},[]
    for kind,path in PATHS.items():
        doc = {'schema_version':'0.1.0','artifact_id':f'EN-02:gitt-pulse:1.0.0:{kind}',
               'artifact_type':'GittPulseVoltageShapeBandedOnset','project_id':'EN-02','producer_version':revision,
               'payload_schema':f'en02/gitt-pulse/{kind}/1.0.0','payload_path':str(path.relative_to(OWNER)),
               'payload_sha256':pins[kind],'units':p['units'],'evidence_class':'derived','provenance':pedigree,
               'limitations':p['limits']}
        assert not errors(doc)
        outputs[PREFIX+kind+'.artifact.json'] = doc
        for tag,change in [('payload',{'payload_sha256':'0'*64}),('revision',{'producer_version':'main'}),
                           ('units',{'units':{**p['units'],'voltage':'mV'}}),
                           ('source',{'provenance':{**pedigree,'source_refs':refs[:-1]}})]:
            found = errors({**doc,**change})
            assert found,(kind,tag)
            negatives.append({'role':kind,'case':tag,'rejected':True,'structured_errors':found})
    return outputs,negatives


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    pins = {k:record.sha(path) for k,path in PATHS.items()}
    protocol = record.checked(pins['freeze'])
    study,audit = [record.load(PATHS[n]) for n in ('study','audit')]
    verify(study,audit,protocol,pins)
    summary = analysis(study,protocol,pins)
    name = PREFIX+'portable.json'
    created = record.load(OUT/name)['created_at'] if args.check else datetime.now(timezone.utc).isoformat()
    outputs,negative = artifacts(protocol,pins,created)
    outputs[name] = {'status':'PASS','created_at':created,'pins':pins,'checks':negative,
                     'report_checks':list(refusals(study,audit,protocol,pins)),'analysis_sha256':record.digest(summary),
                     'artifact_sha256':{key:record.digest(value) for key,value in outputs.items()},'physical_validation':False}
    outputs[PREFIX+'analysis.json'] = summary
    if not args.check:
        assert all(not (OUT/key).exists() for key in outputs)
    for key,value in outputs.items():
        if args.check:
            assert (OUT/key).read_bytes()==record.encoded(value),key
        else:
            record.write(OUT/key,value)
    print(json.dumps({'status':'PASS','envelopes':3,'artifact_refusals':len(negative),'report_refusals':4}))


if __name__=='__main__':
    main()
