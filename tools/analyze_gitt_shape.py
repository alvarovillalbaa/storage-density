"""Lossless rest-shape,screen,scale and source-label summaries."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
import json
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/gitt-shape-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE))
import record
FREEZE='91870f44923e184858e4a2bfdd037e6f2ef443f7f5a0753b93f3207f989b84d7'

def scientific_pins():
    pins=record.load(OUT/'gitt-shape-pins.json');assert pins['freeze.json']==FREEZE
    for n,h in pins.items():assert record.sha(STAGE/n)==h,n
    return pins

def analyze():
    pins=scientific_pins();p=record.checked(FREEZE);d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json');assert a['status']=='PASS' and a['counts']==d['counts'] and a['study_sha256']==pins['results/study.json']
    shapes=[]
    for r in d['shape_certificates']:
        shapes.append({k:(json.dumps(v,sort_keys=True,separators=(',',':')) if isinstance(v,(list,dict)) else v) for k,v in r.items()})
    groups=[]
    for r in d['quartet_groups']:
        base={k:v for k,v in r.items() if k not in ['refuted_by_budget','first_refuted_source_start']}
        for i,e in enumerate(p['uniform_voltage_error_budgets_V']):base['refuted_at_'+e]=r['refuted_by_budget'][i];base['first_refuted_at_'+e]=r['first_refuted_source_start'][i]
        groups.append(base)
    screens=d['screens'];summary=[];ranges={};index={r['shape_id']:r for r in d['shape_certificates']}
    statuses=['REFUTED_BY_GLOBAL_SHAPE','REFUTED_BY_LOCAL_SPECTRUM_CLOSURE','SHAPE_COMPATIBLE_SPECTRUM_UNRESOLVED','NO_CLOCK_EXACT_QUARTETS']
    for label in p['source_labels_minutes']:
        for orientation in p['orientations']:
            chosen=[r for r in d['shape_certificates'] if r['rest_label_minutes']==label and r['orientation']==orientation];values=sorted(Q(r['minimum_uniform_error_V']) for r in chosen);assert len(values)==38
            ranges[f'{label}|{orientation}']={'runs':len(values),'minimum_V':str(values[0]),'median_V':str((values[18]+values[19])/2),'maximum_V':str(values[-1])}
            for allowance in p['uniform_voltage_error_budgets_V']:
                rows=[r for r in screens if r['orientation']==orientation and r['allowance_V']==allowance and index[r['shape_id']]['rest_label_minutes']==label];counts=Counter(r['status'] for r in rows);assert len(rows)==38
                summary.append({'rest_label_minutes':label,'orientation':orientation,'allowance_V':allowance,'runs':len(rows),**{s:counts[s] for s in statuses},'additional_spectrum_exclusions_beyond_shape':sum(r['additional_to_shape'] for r in rows)})
    tables={'gitt-shape-shapes.csv':shapes,'gitt-shape-lags.csv':groups,'gitt-shape-screens.csv':screens,'gitt-shape-summary.csv':summary};raw={}
    for name,rows in tables.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=f.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'scientific_pins':pins,'counts':d['counts'],'shape_error_ranges':ranges,'by_label_orientation_budget':summary,'CSV_rows':{n:len(v) for n,v in tables.items()},'CSV_cells':{n:sum(len(r) for r in v) for n,v in tables.items()},'CSV_sha256':{n:hashlib.sha256(v).hexdigest() for n,v in raw.items()},'candidate_tape_rows':d['counts']['quartet_candidates'],'candidate_budget_decisions':d['counts']['quartet_budget_decisions'],'old_exact_local_engines_reused':True,'global_spectrum_realization':False,'physical_validation':False,'limits':d['limits']}
    return result,raw

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('--check',action='store_true');a=c.parse_args();d,raw=analyze()
    for n,b in raw.items():
        if a.check:assert (OUT/n).read_bytes()==b
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    path=OUT/'gitt-shape-analysis.json'
    if a.check:assert path.read_bytes()==record.encoded(d)
    else:record.write(path,d)
    print({'status':'PASS','CSV_rows':d['CSV_rows'],'counts':d['counts']})
