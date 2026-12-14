"""Reconstruct the EN02 bracket evidence and verify portable artifact envelopes."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/coexistence-brackets-v1'
OUT = OWNER/'docs/results/2026/11-24'
PREFIX = 'coexistence-brackets-'
NAMES = {'freeze':'freeze.json','study':'results/study.json','audit':'results/audit.json'}
FREEZE = 'e2bafd88eeb73e0dd48d5dee28a2841ed25f8ec0f66c7d907933f31403924b13'
sys.path[:0] = [str(STAGE),str(OWNER.parent/'research-contracts/src')]
import record
import audit
from research_contracts import validate, verify_payloads


def analysis(result, pins):
    pairs = []
    for row in result['pairs']:
        old,new = [list(map(Q,row[k])) for k in ('prior_common_interval','refined_interval')]
        trimmed = 1-(new[1]-new[0])/(old[1]-old[0])
        pairs.append({'views':row['views'],'w':row['interaction'],'lower_mean':row['lower_mean'],
                      'inherited_interval':old,'certified_interval':new,'fraction_of_width_removed':trimmed,
                      'both_endpoints_improved':old[0]<new[0]<new[1]<old[1]})
    changes = [{k:row[k] for k in ('case_id','view_id','b','parent_status','prior_coupled_global_gate',
                                  'prior_relation','refined_relation')}
               for row in result['grid'] if row['prior_relation'] != row['refined_relation']]
    return {'status':'PASS','pins':pins,'counts':result['counts'],'pairs':pairs,'new_relations':changes,
            'minimum_fraction_of_width_removed':min(row['fraction_of_width_removed'] for row in pairs),
            'maximum_fraction_of_width_removed':max(row['fraction_of_width_removed'] for row in pairs),
            'physical_validation':False,'new_measurements':0}


def report_controls(s, protocol, pin):
    cases = [
        ('physical_scope',lambda x:x.update(physical_validation=True)),
        ('missing_pair',lambda x:x['pairs'].pop()),
        ('nonpositive_upper_form',lambda x:x['pairs'][0].update(upper=x['pairs'][0]['lower_witness']['lower'])),
        ('unchecked_lower_endpoint',lambda x:x['pairs'][0]['lower_witness'].update(lower=x['pairs'][0]['upper'])),
        ('different_grid_source',lambda x:x['grid'][0].update(source_grid_sha256='0'*64)),
        ('exact_threshold_invented',lambda x:x['views'][0].update(critical_interval=['1','1'])),
    ]
    output = []
    for name, mutate in cases:
        changed = deepcopy(s)
        mutate(changed)
        try:
            audit.verify(changed,protocol,FREEZE,pin)
        except (ValueError,TypeError) as error:
            output.append({'case':name,'rejected':True,'reason':str(error)})
        else:
            raise ValueError('altered evidence accepted: '+name)
    return output


def portable(protocol, pins, date):
    prior = [('off-half-global-study.artifact.json',record.GLOBAL),
             ('off-half-coexistence-study.artifact.json',record.COEXISTENCE)]
    parent_ids = []
    for filename, stage in prior:
        parent = record.load(OUT/filename)
        assert not validate(parent,'artifact',root=OWNER) and not verify_payloads(parent,root=OWNER)
        assert parent['payload_sha256'] == record.PINS[stage]['results/study.json']
        parent_ids.append(parent['artifact_id'])
    revision = 'sha256:'+FREEZE
    refs = ['urn:sha256:'+h for pins in record.PINS.values() for h in pins.values()]
    provenance = {'created_at':date,'producer_revision':revision,'source_refs':refs,'parent_artifact_ids':parent_ids}

    def errors(doc):
        found = validate(doc,'artifact',root=OWNER)+verify_payloads(doc,root=OWNER)
        for key,expected in [('units',protocol['units']),('producer_version',revision),
                             ('evidence_class','derived'),('provenance',provenance)]:
            if doc[key] != expected:
                found.append({'code':'coexistence_brackets_'+key,'path':key})
        return found

    outputs, refused = {}, []
    for phase,name in NAMES.items():
        envelope = {'schema_version':'0.1.0','artifact_id':f'EN-02:coexistence-brackets:1.0.0:{phase}',
                    'artifact_type':'RegularSolutionCoexistenceThresholdBracket','project_id':'EN-02',
                    'producer_version':revision,'payload_schema':f'en02/coexistence-brackets/{phase}/1.0.0',
                    'payload_path':str((STAGE/name).relative_to(OWNER)),'payload_sha256':pins[phase],
                    'units':protocol['units'],'evidence_class':'derived','provenance':provenance,
                    'limitations':protocol['limits']}
        assert not errors(envelope)
        outputs[PREFIX+phase+'.artifact.json'] = envelope
        for case,change in [('hash',{'payload_sha256':'0'*64}),('revision',{'producer_version':'main'}),
                            ('units',{'units':{**protocol['units'],'energy':'J'}}),
                            ('source',{'provenance':{**provenance,'parent_artifact_ids':parent_ids[:1]}})]:
            found = errors({**envelope,**change})
            assert found,(phase,case)
            refused.append({'case':case,'artifact':phase,'rejected':True,'structured_errors':found})
    return outputs, refused


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    args = cli.parse_args()
    protocol = record.checked(FREEZE)
    paths = {role:STAGE/name for role,name in NAMES.items()}
    pins = {phase:record.sha(path) for phase,path in paths.items()}
    result = record.load(paths['study'])
    independent = audit.verify(result,protocol,FREEZE,pins['study'])
    assert record.encoded(independent) == paths['audit'].read_bytes()
    name = PREFIX+'portable.json'
    now = record.load(OUT/name)['created_at'] if args.check else datetime.now(timezone.utc).isoformat()
    outputs, refused = portable(protocol,pins,now)
    summary = analysis(result,pins)
    outputs[name] = {'status':'PASS','created_at':now,'pins':pins,'checks':refused,
                     'report_checks':report_controls(result,protocol,pins['study']),
                     'analysis_sha256':record.digest(summary),
                     'artifact_sha256':{key:record.digest(value) for key,value in outputs.items()},
                     'physical_validation':False}
    outputs[PREFIX+'analysis.json'] = summary
    if not args.check:
        assert all(not (OUT/key).exists() for key in outputs)
    for key,value in outputs.items():
        if args.check:
            assert (OUT/key).read_bytes() == record.encoded(value), key
        else:
            record.write(OUT/key,value)
    print(json.dumps({'status':'PASS','envelopes':3,'artifact_refusals':len(refused),
                      'report_refusals':len(outputs[name]['report_checks'])}))


if __name__ == '__main__':
    main()
