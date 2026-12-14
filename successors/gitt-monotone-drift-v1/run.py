"""Freeze-bound capture and replay of the nonincreasing voltage-term study."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json

from monotone_source import HERE, cases, need, reader
from monotone_fit import constraints, fit, universal_exclusion
from monotone_audit import audit_study


def compute(protocol, pin):
    rows = []
    counts = Counter()
    scale = 1 << protocol['proof_bits']
    ratios = protocol['history_multiplier_intervals']
    for meta,prior,active,rest,clocks,earlier in cases(protocol):
        budget = Q(meta['budget_V'])
        inner,outer = (constraints(active,rest,clocks,budget,scale,orientation) for orientation in (True,False))
        matches = [fit(protocol,prior,active,rest,clocks,budget,ratio,inner,outer) for ratio in ratios]
        need(all(row['witness'] is None or cell['status']=='COMPATIBLE'
                 for row,cell in zip(earlier['midpoint_fits'],matches[:2],strict=True)), 'nested constant-rate model')
        unresolved = earlier['finite_rate_upper_V_per_s'] is None
        universal = None
        if matches[-1]['status']=='EXCLUDED':
            universal = universal_exclusion(prior,active,clocks,budget,scale,Q(ratios[-1][-1]))
        rows.append({**meta, 'source_without_fit':unresolved,
                     'source_constant_fits_V_per_s':[entry['witness']['rate_V_per_s'] if entry['witness'] else None
                                                     for entry in earlier['midpoint_fits']],
                     'fits':matches,'capped_clock_exclusion':universal})
        counts['decisions'] += 1
        counts.update(m['status'] for m in matches)
        counts['earlier_no_fit'] += unresolved
        counts['earlier_no_fit_resolved_by_shape'] += unresolved and any(m['status']=='COMPATIBLE' for m in matches[:2])
        counts['earlier_no_fit_resolved_in_common_family'] += unresolved and matches[-1]['status']=='COMPATIBLE'
        counts['full_clock_box_exclusions'] += universal is not None
    need(counts['decisions']==protocol['decisions'] and counts['earlier_no_fit']==protocol['earlier_no_fit'],
         'entire frozen cohort')
    return {'status':'PASS','version':protocol['version'],'freeze_sha256':pin,'counts':dict(counts),'rows':rows,
            'new_measurements':0,'diffusion_coefficient_identified':False,'physical_validation':False,
            'operating_authority':'none'}


def save(path, value, capture):
    raw = (json.dumps(value,sort_keys=True,separators=(',',':'),default=str)+'\n').encode()
    if capture:
        with path.open('xb') as stream:
            stream.write(raw)
    else:
        need(path.read_bytes()==raw,f'exact replay {path.name}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('--freeze-sha256',required=True)
    args = cli.parse_args()
    frozen = HERE/'freeze.json'
    need(reader.digest(frozen)==args.freeze_sha256,'externally pinned freeze')
    freeze = reader.load(frozen)
    for name,digest in freeze['files_sha256'].items():
        need(reader.digest(HERE/name)==digest,f'frozen file: {name}')
    protocol = reader.load(HERE/'protocol.json')
    need(freeze['before_first_complete_matrix'] and freeze['version']==protocol['version'] and
         freeze['source_files_sha256']==protocol['source_files_sha256'],'frozen design')
    results = HERE/'results'
    capture = args.mode=='capture'
    if capture:
        results.mkdir()
        save(results/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'exclusive':True},True)
    study = compute(protocol,args.freeze_sha256)
    save(results/'study.json',study,capture)
    save(results/'audit.json',audit_study(protocol,study),capture)
    print(json.dumps({'status':'PASS','counts':study['counts'],'scientific_sha256':
                      {k:reader.digest(results/f'{k}.json') for k in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()
