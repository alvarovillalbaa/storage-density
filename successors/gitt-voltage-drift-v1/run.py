"""Capture or replay the exploratory GITT voltage-drift analysis."""

import argparse
import json
from collections import Counter
from fractions import Fraction as Q

from source import HERE, cohorts, need, reader
from drift import evaluate
from check_drift import audit


def study(protocol, freeze_sha):
    rows = []
    counts = Counter()
    for meta,prior,active,rest,clocks in cohorts(protocol):
        lower,candidates = evaluate(protocol,prior,active,rest,clocks,Q(meta['budget_V']))
        upper = min((c['witness']['rate_V_per_s'] for c in candidates if c['witness'] is not None),default=None)
        rows.append({**meta, 'necessary':lower, 'midpoint_fits':candidates, 'finite_rate_upper_V_per_s':upper})
        counts['decisions'] += 1
        counts['finite_witness_decisions' if upper is not None else 'no_selected_finite_witness'] += 1
        for candidate in candidates:
            if candidate['witness'] is not None:
                counts['finite_ratio_'+candidate['history_ratio']] += 1
    return {'status':'PASS','version':protocol['version'],'freeze_sha256':freeze_sha,'counts':dict(counts),
            'source_roles':380,'source_rows':176320,'rate_units':'V/s','rows':rows,
            'new_measurements':0,'diffusion_coefficient_identified':False,'physical_validation':False,
            'operating_authority':'none'}


def write_or_compare(path, obj, capture):
    content = (json.dumps(obj, sort_keys=True, separators=(',',':'), default=str, allow_nan=False)+'\n').encode()
    if capture:
        with path.open('xb') as file:
            file.write(content)
    else:
        need(path.read_bytes()==content, 'exact replay of '+path.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('--freeze-sha256',required=True)
    args = cli.parse_args()
    freeze_path = HERE/'freeze.json'
    need(reader.digest(freeze_path)==args.freeze_sha256,'externally pinned freeze')
    freeze = reader.load(freeze_path)
    for name,sha in freeze['files_sha256'].items():
        need(reader.digest(HERE/name)==sha,'frozen file: '+name)
    protocol = reader.load(HERE/'protocol.json')
    need(freeze['before_first_complete_matrix'] and freeze['version']==protocol['version']
         and freeze['source_files_sha256']==protocol['source_files_sha256'],'frozen protocol')
    result_dir = HERE/'results'
    capture = args.mode=='capture'
    if capture:
        result_dir.mkdir()
        write_or_compare(result_dir/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'exclusive':True},True)
    result = study(protocol,args.freeze_sha256)
    write_or_compare(result_dir/'study.json',result,capture)
    checked = audit(protocol,result)
    write_or_compare(result_dir/'audit.json',checked,capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],'scientific_sha256':
                      {k:reader.digest(result_dir/f'{k}.json') for k in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()
