"""Capture or replay the shared GITT pulse-relaxation voltage-slope study."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json

import audit
import data
import kernel


def summarize(roles, protocol):
    result = {}
    for name in protocol['relaxation_windows_s']:
        window = [row for row in roles if row['relaxation_window']==name]
        current_matched = [r for r in window if r['active_core_nominal'] and r['relaxation_window_near_zero']]
        result[name] = {}
        for e in protocol['budgets_V']:
            sets = {}
            for key, group in [('all',window),('nominal_core_and_near_zero_rest',current_matched)]:
                checks = [s for r in group for s in r['screens'] if s['budget_V']==e]
                sets[key] = {'assessed':len(checks), 'outcomes':dict(Counter(s['status'] for s in checks)),
                             'separate_midpoint_witnesses':sum(all(s[b]['midpoint_slope'] is not None for b in ('active','rest'))
                                                               for s in checks),
                             'slope_mismatches':sum(s['slope_mismatch'] for s in checks)}
            result[name][e] = sets
    return result


def study(protocol, pin):
    rows_by_label = {}
    scale = 1 << protocol['root_bits']
    budgets = list(map(Q,protocol['budgets_V']))
    roles = []
    for label,rows,windows in data.source(protocol):
        rows_by_label[label] = rows
        active_strips = None
        for metadata,loaded,rest in windows:
            screens = []
            if metadata['status']=='EVALUATED':
                if active_strips is None:
                    active_strips = kernel.strips(loaded,budgets,scale)
                screens = kernel.evaluate(rest,budgets,scale,active_strips)
            roles.append({**metadata,'screens':screens})
    counts = {'traces':len(rows_by_label),'source_rows':sum(rows_by_label.values()),
              'pulses':len({(r['rest_label_minutes'],r['pulse']) for r in roles}), 'paired_window_roles':len(roles)}
    if counts != protocol['source_cohort']:
        raise ValueError('source denominators differ from protocol')
    counts.update({'role_statuses':dict(Counter(r['status'] for r in roles)),
                   'screen_decisions':sum(len(r['screens']) for r in roles)})
    return {'status':'PASS','freeze_sha256':pin,'version':protocol['version'],'counts':counts,
            'roles':roles,'summary':summarize(roles,protocol),'source_files_sha256':protocol['source_files_sha256'],
            'slope_units':'V/s^0.5','new_measured_rows':0,'diffusion_coefficient_identified':False}


def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def store(path, obj, capture):
    contents = encoded(obj)
    if capture:
        with path.open('xb') as out:
            out.write(contents)
    elif path.read_bytes()!=contents:
        raise ValueError(f'exact replay differs: {path.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True)
    args = parser.parse_args()
    protocol = data.inputs(args.freeze_sha256)
    directory = data.HERE/'results'
    capture = args.mode=='capture'
    if capture:
        directory.mkdir()
        store(directory/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'preserve_on_failure':True},True)
    result = study(protocol,args.freeze_sha256)
    store(directory/'study.json',result,capture)
    check = audit.run(protocol,result)
    store(directory/'audit.json',check,capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],
                      'scientific_sha256':{name:data.digest(directory/f'{name}.json') for name in ('study','audit')}},
                     sort_keys=True))


if __name__ == '__main__':
    main()
