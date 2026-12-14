"""Freeze-bound capture and replay of measured slope projections."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import json

from projection import intervals, project
from projection_audit import audit_case
from projection_source import HERE, cohort, constraints, need, parent, reader


def counts(rows):
    result = Counter()
    for row in rows:
        result['decisions'] += 1
        for family in row['families']:
            result['history_fits'] += 1
            capped,free = family['projections']
            result['slope_projections'] += 2
            (a,b),(c,d) = intervals(capped)
            (e,f),_ = intervals(free)
            need(e<=a<=b<=f,'relaxing the rate cannot remove a witness')
            result['certified_wider_without_cap'] += f-e>d-c
            result['positive_capped_inner_width'] += b>a
        for i,policy in enumerate(('CAPPED','UNCAPPED')):
            zero,one,common = [intervals(f['projections'][i]) for f in row['families']]
            result[f'{policy}_disjoint_zero_equal'] += zero[1][1]<one[1][0] or one[1][1]<zero[1][0]
            result[f'{policy}_common_extends_zero'] += common[0][0]<zero[1][0] or common[0][1]>zero[1][1]
    return dict(result)


def study(p,pin):
    protocol,prior = parent(p)
    scale = 1<<protocol['proof_bits']
    rows = []
    for meta,box,active,rest,clocks,old in cohort(protocol,prior):
        budget = Q(meta['budget_V'])
        inner,outer = (constraints(active,rest,clocks,budget,scale,orientation) for orientation in (True,False))
        families = []
        for name,fit in zip(p['families'],old['fits'],strict=True):
            ratios = fit['ratios']
            cap = Q(fit['rate_upper_V_per_s'])
            projections = [project(box,ratios,inner,outer,upper) for upper in (cap,None)]
            selected = Q(fit['witness']['slope_magnitude_V_per_sqrt_s'])
            (lo,hi),_ = intervals(projections[0])
            need(lo<=selected<=hi,'previous witness lies inside the compatible interval')
            families.append({'family':name,'ratios':ratios,'projections':projections})
        rows.append({**meta,'source_without_constant_rate_fit':old['source_without_fit'],'families':families})
    measured = counts(rows)
    need(all(measured[k]==v for k,v in p['denominators'].items()),'complete slope projection matrix')
    return {'status':'PASS','version':p['version'],'freeze_sha256':pin,'counts':measured,'rows':rows,
            'new_measurements':0,'diffusion_coefficient_identified':False,'physical_validation':False}


def audit(p,result):
    protocol,prior = parent(p)
    samples = verified = 0
    for (meta,box,active,rest,clocks,old), row in zip(cohort(protocol,prior,independent=True),result['rows'],strict=True):
        need(all(row[k]==v for k,v in meta.items()) and row['source_without_constant_rate_fit']==old['source_without_fit'],
             'same measured rows and labels')
        for name,fit,family in zip(p['families'],old['fits'],row['families'],strict=True):
            need(family['family']==name and family['ratios']==fit['ratios'] and
                 [card['rate_cap_V_per_s'] for card in family['projections']]==[Q(fit['rate_upper_V_per_s']),None],
                 'same registered history and rate caps')
            for card in family['projections']:
                need(len(card['endpoints'])==2,'both extrema verified')
                verified += 2
        samples += audit_case(protocol,p,box,active,rest,clocks,Q(meta['budget_V']),row['families'])
    verified_counts = counts(result['rows'])
    need(verified_counts==result['counts'] and verified==2*p['denominators']['slope_projections'],
         'all computed projection comparisons verified')
    return {'status':'PASS','freeze_sha256':result['freeze_sha256'],'counts':verified_counts,
            'independent_outer_bounds':verified,'independent_inner_endpoints':verified,
            'independent_sample_checks':samples,'physical_validation':False}


def save(path,value,capture):
    raw = (json.dumps(value,sort_keys=True,separators=(',',':'),default=str)+'\n').encode()
    need(len(raw)<4*1024**2,'bounded study evidence')
    if capture:
        with path.open('xb') as stream:
            stream.write(raw)
    else:
        need(raw==path.read_bytes(),f'exact replay of {path.name}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('--freeze-sha256',required=True)
    args = cli.parse_args()
    frozen = HERE/'freeze.json'
    pin = args.freeze_sha256
    need(reader.digest(frozen)==pin,'externally pinned freeze')
    freeze,p = [reader.load(HERE/f'{name}.json') for name in ('freeze','protocol')]
    need(freeze['before_first_calculation'] and freeze['version']==p['version'],'same registered version')
    for name,digest in freeze['files_sha256'].items():
        need(reader.digest(HERE/name)==digest,f'unchanged registered file {name}')
    capture = args.mode=='capture'
    out = HERE/'results'
    if capture:
        out.mkdir()
        save(out/'first-attempt.json',{'freeze_sha256':pin,'exclusive':True},True)
    result = study(p,pin)
    save(out/'study.json',result,capture)
    save(out/'audit.json',audit(p,result),capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],'scientific_sha256':
                      {k:reader.digest(out/f'{k}.json') for k in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()
