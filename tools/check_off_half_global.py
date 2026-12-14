"""Check the scientific digest, reflected pairs and portable EN02 artifacts."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/off-half-global-v1.0.1'
OUT = OWNER/'docs/results/2026/11-24'
PREFIX = 'off-half-global-'
FREEZE = '4003c4b3ada701c74c6ac76dd56fa860db1797bdfefc7873a37e898e5292d4dd'
sys.path[:0] = [str(STAGE),str(OWNER.parent/'research-contracts/src')]
import record
import audit
from research_contracts import validate, verify_payloads


def analysis(value, pin, protocol):
    sources, old_grid = record.sources(protocol)
    indexed = {r['view_id']:r for r in value['views']}
    by_mean = {(Q(r['w']),Q(r['mean'])):r for r in sources}
    pairs = []
    for (w,m), src in sorted(by_mean.items()):
        row = indexed[src['view_id']]
        if row['status'] == record.CLOSED and m < Q(1,2):
            pair = indexed[by_mean[w,1-m]['view_id']]
            assert row['critical_interval'] == pair['critical_interval']
            assert row['proof'] == pair['proof']
            b, other = row['critical_interval']
            assert b == other
            pairs.append({'w':w, 'means':[m,1-m], 'threshold':Q(b), 'method':row['proof']['method']})
    new_grid = {r['case_id'] for r in value['grid'] if r['new_uniform_certificate']}
    leaves = [l for r in value['views'] if r['proof'] for c in r['proof'].get('cells',()) for l in c['subintervals']]
    ranges = [l['lower_times_million'] for l in leaves]
    return {'status':'PASS', 'study_sha256':pin, 'counts':value['counts'], 'reflected_pairs':pairs,
            'minimum_recorded_polynomial_margin':Q(min(ranges),10**6),
            'prior_statuses_for_new_uniform_grid_states':dict(Counter(r['parent_status'] for r in old_grid
                                                                  if r['case_id'] in new_grid)),
            'physical_validation':False}


def refused(value, study_pin, protocol):
    def polynomial(x):
        return next(r for r in x['views'] if r['proof'] and 'cells' in r['proof'])['proof']['cells'][0]

    cases = [('missing_view',lambda x:x['views'].pop()), ('missing_grid_state',lambda x:x['grid'].pop()),
             ('invent_exact_threshold',lambda x:next(r for r in x['views'] if r['proof']).update(critical_interval=['1','1'])),
             ('forged_bernstein_margin',lambda x:polynomial(x)['subintervals'][0].update(lower_times_million=0)),
             ('missing_amplitude_start',lambda x:polynomial(x)['subintervals'][0]['a'].__setitem__(0,'1/10000')),
             ('changed_source_grid',lambda x:x.update(inherited_grid_sha256='0'*64)),
             ('incorrect_source_pin',lambda x:x['parent_pins'].update({'results/study.json':'0'*64})),
             ('physical_promotion',lambda x:x.update(physical_validation=True))]
    result = []
    for name, mutate in cases:
        altered = deepcopy(value)
        mutate(altered)
        try:
            audit.evaluate(altered,FREEZE,study_pin,protocol)
        except ValueError as exc:
            result.append({'case':name,'rejected':True,'reason':str(exc)})
        else:
            raise AssertionError(name)
    return result


def artifacts(protocol, created):
    parent = record.load(OUT/'off-half-coexistence-study.artifact.json')
    assert parent['payload_sha256'] == record.PINS['results/study.json']
    assert not validate(parent,'artifact',root=OWNER) and not verify_payloads(parent,root=OWNER)
    sources = ['urn:sha256:'+h for h in [*record.PINS.values(),record.SCIENCE_PIN]]
    revision = 'sha256:'+FREEZE
    lineage = {'created_at':created,'producer_revision':revision,'source_refs':sources,
               'parent_artifact_ids':[parent['artifact_id']]}

    def errors(obj):
        found = validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        for k, expected in [('units',protocol['units']),('producer_version',revision),
                            ('evidence_class','derived'),('provenance',lineage)]:
            if obj[k] != expected:
                found.append({'code':'off_half_global_'+k,'path':k})
        return found

    entries, refusals = {}, []
    for role, name in [('freeze','freeze.json'),('study','results/study.json'),('audit','results/audit.json')]:
        path = STAGE/name
        obj = {'schema_version':'0.1.0','artifact_id':f'EN-02:off-half-global:1.0.1:{role}',
               'artifact_type':'RegularSolutionUniformThreshold','project_id':'EN-02',
               'producer_version':revision,'payload_schema':f'en02/off-half-global/{role}/1.0.1',
               'payload_path':str(path.relative_to(OWNER)),'payload_sha256':record.sha(path),
               'units':protocol['units'],'evidence_class':'derived',
               'provenance':lineage,'limitations':protocol['limits']}
        assert not errors(obj)
        entries[PREFIX+role+'.artifact.json'] = obj
        for label, changes in [('hash',{'payload_sha256':'0'*64}),('producer',{'producer_version':'main'}),
                               ('units',{'units':{**protocol['units'],'excess_energy':'J'}}),
                               ('source',{'provenance':{**lineage,'source_refs':sources[:-1]}})]:
            found = errors({**obj,**changes})
            assert found, (role,label)
            refusals.append({'artifact':role,'case':label,'rejected':True,'structured_errors':found})
    return entries,refusals


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    a = cli.parse_args()
    protocol = record.checked(FREEZE)
    paths = {role:STAGE/f'results/{role}.json' for role in ('study','audit')}
    pin = record.sha(paths['study'])
    value = record.load(paths['study'])
    assert record.encoded(audit.evaluate(value,FREEZE,pin,protocol)) == paths['audit'].read_bytes()
    summary = analysis(value,pin,protocol)
    receipt = PREFIX+'portable.json'
    date = record.load(OUT/receipt)['created_at'] if a.check else datetime.now(timezone.utc).isoformat()
    entries, rejects = artifacts(protocol,date)
    entries[receipt] = {'status':'PASS','created_at':date,'study_sha256':pin,'audit_sha256':record.sha(paths['audit']),
                        'analysis_sha256':record.digest(summary),'checks':rejects,
                        'artifact_sha256':{k:record.digest(v) for k,v in entries.items()},
                        'report_checks':refused(value,pin,protocol),'physical_validation':False}
    entries[PREFIX+'analysis.json'] = summary
    if not a.check:
        assert all(not (OUT/k).exists() for k in entries)
    for name, obj in entries.items():
        if a.check:
            assert (OUT/name).read_bytes() == record.encoded(obj), name
        else:
            record.write(OUT/name,obj)
    print('PASS: exact reflected pairs, three FND-01 envelopes, twelve artifact and eight report refusals')


if __name__ == '__main__':
    main()
