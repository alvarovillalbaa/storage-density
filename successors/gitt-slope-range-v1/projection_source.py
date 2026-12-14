"""Bind the prior model, measured cohort and rate caps."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'gitt-monotone-drift-v1.0.1'
sys.path.insert(0,str(PARENT))
from monotone_source import cases, history_bounds, need, reader
from monotone_fit import constraints, domain, intersect, slope_box
from monotone_audit import source_terms
sys.path.pop(0)


def parent(p):
    pins = p['source_files_sha256']
    for name,digest in pins.items():
        need(reader.digest(OWNER/name)==digest,f'accepted measured source {name}')
    protocol,freeze = [reader.load(PARENT/f'{name}.json') for name in ('protocol','freeze')]
    study,audit = [reader.load(PARENT/'results'/f'{name}.json') for name in ('study','audit')]
    receipt = reader.load(OWNER/'docs/results/2026/11-25/gitt-monotone-drift-verification.json')
    pin = pins['successors/gitt-monotone-drift-v1.0.1/freeze.json']
    need(receipt['status']==study['status']==audit['status']=='PASS' and
         receipt['freeze_sha256']==study['freeze_sha256']==audit['freeze_sha256']==pin and
         receipt['counts']==study['counts']==audit['counts'] and freeze['before_first_complete_matrix'] and
         freeze['version']==protocol['version'] and freeze['source_files_sha256']==protocol['source_files_sha256'],
         'same accepted peak-rate study')
    for name in ('study','audit'):
        need(receipt['scientific_sha256'][name]==pins[f'successors/gitt-monotone-drift-v1.0.1/results/{name}.json'],
             'same parent result hash')
    for name,digest in freeze['files_sha256'].items():
        need(reader.digest(PARENT/name)==digest,f'unchanged parent method {name}')
    counts = p['denominators']
    need(len(study['rows'])==counts['decisions']==protocol['decisions'] and
         study['counts']['COMPATIBLE']==counts['history_fits'] and
         len(protocol['history_multiplier_intervals'])==len(p['families'])==3,'complete parent denominator')
    return protocol,study


def cohort(protocol,study,*,independent=False):
    for data,row in zip(cases(protocol,independent=independent),study['rows'],strict=True):
        meta,prior,active,rest,clocks,earlier = data
        need(all(row[k]==v for k,v in meta.items()) and
             row['source_without_fit']==(earlier['finite_rate_upper_V_per_s'] is None), 'same measured decision')
        need([f['ratios'] for f in row['fits']]==protocol['history_multiplier_intervals'] and
             all(f['status']=='COMPATIBLE' for f in row['fits']), 'same complete history families')
        yield meta,prior,active,rest,clocks,row
