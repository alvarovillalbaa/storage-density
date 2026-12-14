"""Exact complete-state tables and outward displays for sufficient regions."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/off-half-support-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import support_records as record
FREEZE='1625dfd1940692b557a3bc46af73016329ae6b1ad2a609adb1b5e4fb0a78789f'
CORRECTION=STAGE/'audit-correction-v1.0.1';sys.path.insert(0,str(CORRECTION));import audit_corrected as corrected
CORRECTION_FREEZE='660c9ca13c4fb9ad3eb3fe5c549ab360abe153c37e03a1c94163fc03c3c5e020'
COLUMNS={
 'off-half-support-states.csv':['case_id','profile_id','w','b','mean','parent_linear_status','first_hessian','parent_global_status','global_status','new_uniform_minimum_certificate','margin_lower','margin_upper'],
 'off-half-support-boundaries.csv':['profile_id','w','b','v','status','lower_root_lo','lower_root_hi','upper_root_lo','upper_root_hi','parent_spinodal_status'],
 'off-half-support-coefficients.csv':['mean','curvature_lower','curvature_upper'],
 'off-half-support-probes.csv':['mean','target','status','gap_lower','gap_upper']}

def outward(value,upper=False,places=12):
    x=Q(value);scale=10**places;v=x*scale;n=-((-v.numerator)//v.denominator) if upper else v.numerator//v.denominator
    return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(places)

def analyze():
    record.checked(FREEZE);corrected.checked(CORRECTION_FREEZE)
    report=record.load(STAGE/'results/study.json');audit=record.load(CORRECTION/'results/audit.json')
    assert report['status']==audit['status']=='PASS' and audit['study_sha256']==record.sha(STAGE/'results/study.json')
    tables={n:[] for n in COLUMNS}
    for row in report['rows']:
        tables['off-half-support-states.csv'].append({**{k:row[k] for k in COLUMNS['off-half-support-states.csv'][:-2]},'margin_lower':row['support_margin_interval'][0],'margin_upper':row['support_margin_interval'][1]})
    displays=[]
    for row in report['profiles']:
        a,b=row['lower_boundary_interval'],row['upper_boundary_interval']
        tables['off-half-support-boundaries.csv'].append(dict(zip(COLUMNS['off-half-support-boundaries.csv'],[
            row['profile_id'],row['w'],row['b'],row['v'],row['status'],*(a or ['','']),*(b or ['','']),row['parent_finite_spinodal']['status']])))
        if a:displays.append({'profile_id':row['profile_id'],'w':row['w'],'b':row['b'],
            'lower_root_lo_outward':outward(a[0]),'lower_root_hi_outward':outward(a[1],True),
            'upper_root_lo_outward':outward(b[0]),'upper_root_hi_outward':outward(b[1],True)})
    for row in report['coefficients']:
        tables['off-half-support-coefficients.csv'].append(dict(zip(COLUMNS['off-half-support-coefficients.csv'],[row['mean'],*row['curvature_interval']])))
    for row in report['probes']:
        tables['off-half-support-probes.csv'].append(dict(zip(COLUMNS['off-half-support-probes.csv'],[row['mean'],row['target'],row['status'],*row['gap_interval']])))
    groups=[]
    for w in dict.fromkeys(r['w'] for r in report['rows']):
        rows=[r for r in report['rows'] if r['w']==w];counts=Counter(r['global_status'] for r in rows)
        groups.append({'w':w,'states':len(rows),'old_uniform_global':sum(r['parent_global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' for r in rows),
            'new_uniform_global':sum(r['new_uniform_minimum_certificate'] for r in rows),'total_uniform_global':counts['UNIFORM_UNIQUE_GLOBAL_MINIMUM'],
            'undetermined':counts['NOT_DETERMINED'],'linear_statuses':dict(Counter(r['parent_linear_status'] for r in rows))})
    raw={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);raw[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':corrected.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','audit-correction-v1.0.1/freeze.json','audit-correction-v1.0.1/results/audit.json','results/first-failure-audit-capture.json']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'boundary_displays':displays,
        'CSV':{n:{'sha256':hashlib.sha256(v).hexdigest(),'data_rows':len(tables[n])} for n,v in raw.items()},
        'sufficient_boundaries_are_not_binodals':True,'unknown_states_are_not_metastable_claims':True,
        'new_measurements':0,'physical_validation':False,'operating_authority':'none'}
    return analysis,tables,raw

def main(check):
    analysis,_,payloads=analyze();payloads['off-half-support-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','groups':analysis['groups'],'counts':analysis['counts'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
