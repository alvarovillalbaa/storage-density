"""Capture and replay the GITT history and independent audit."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json

import history
from reader import HERE, checked, digest, source
from verify_history import run as independent


def summarize(rows, protocol):
    summary = {}
    for window in ('10-30','10-60'):
        matching = [r for r in rows if r['relaxation_window']==window]
        by_budget = {}
        for budget in protocol['budgets_V']:
            outcomes = [d for r in matching for d in r['screens'] if d['budget_V']==budget]
            mismatch = [d for d in outcomes if d['parent_slope_mismatch']]
            by_budget[budget] = {'evaluated':len(outcomes),'outcomes':dict(Counter(d['status'] for d in outcomes)),
                                 'prior_mismatch_outcomes':dict(Counter(d['status'] for d in mismatch)),
                                 'directional_exclusions':sum(d['unbounded_directional_exclusion'] for d in outcomes),
                                 'prior_mismatch_directional':sum(d['unbounded_directional_exclusion'] for d in mismatch)}
        summary[window] = by_budget
    return summary


def study(protocol, freeze):
    counts_by_trace = {}
    rows = []
    for label,n,old,active,rest,clocks in source():
        counts_by_trace[label] = n
        meta = {k:v for k,v in old.items() if k!='screens'}
        margin,screens = (None,[]) if active is None else history.evaluate(old,active,rest,clocks,protocol)
        rows.append({**meta,'preceding_pulses':len(clocks),'coordinate_margin_s':margin,'screens':screens})
    counts = {'traces':len(counts_by_trace),'source_rows':sum(counts_by_trace.values()),
              'pulses':len({(m['rest_label_minutes'],m['pulse']) for m in rows}),'roles':len(rows),
              'evaluated_roles':sum(bool(r['screens']) for r in rows),
              'budget_decisions':sum(len(r['screens']) for r in rows)}
    if counts!=protocol['source_cohort']:
        raise ValueError('registered source denominators changed')
    return {'status':'PASS','version':protocol['version'],'freeze_sha256':freeze,'counts':counts,
            'source_files_sha256':protocol['source_files_sha256'],'summary':summarize(rows,protocol),
            'roles':rows,'new_measurements':0,'diffusion_coefficient_identified':False}


def artifact(path, data, capture):
    def encode(value):
        if isinstance(value,Q):
            return str(value)
        raise TypeError(type(value))

    contents = (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False,default=encode)+'\n').encode()
    if capture:
        with path.open('xb') as stream:
            stream.write(contents)
    elif path.read_bytes()!=contents:
        raise ValueError(f'replay differs: {path.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True)
    args = parser.parse_args()
    protocol = checked(args.freeze_sha256)
    capture = args.mode=='capture'
    directory = HERE/'results'
    if capture:
        directory.mkdir()
        artifact(directory/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'preserve_on_failure':True},True)
    result = study(protocol,args.freeze_sha256)
    artifact(directory/'study.json',result,capture)
    audit = independent(protocol,result)
    artifact(directory/'audit.json',audit,capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],'scientific_sha256':
                      {name:digest(directory/f'{name}.json') for name in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()
