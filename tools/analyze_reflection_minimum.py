"""Full stationary/global overlay, unchanged source labels and sharpness tables."""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/reflection-minimum-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));import record
def checked():
    pins=record.load(OUT/'reflection-minimum-pins.json')
    for n,h in pins.items():
        if record.sha(STAGE/n)!=h:raise ValueError('scientific identity:'+n)
    p=record.checked(pins['freeze.json']);d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    if d['status']!=a['status'] or d['status']!='PASS' or a['study_sha256']!=pins['results/study.json'] or d['counts']!=a['counts']:raise ValueError('accepted study/audit identity')
    return pins,p,d,a
def csv_bytes(rows):
    fields=list(dict.fromkeys(k for r in rows for k in r));stream=io.StringIO(newline='');w=csv.DictWriter(stream,fields,lineterminator='\n');w.writeheader();w.writerows(rows);return stream.getvalue().encode()
def compressed(raw):
    stream=io.BytesIO()
    with gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as f:f.write(raw)
    return stream.getvalue()
def unpack(row,name):return row[name] if row[name] is not None else ['','']
def analyze():
    pins,p,d,a=checked();cards=[];slots=[];views=[];half=[];probes=[]
    for c in d['stationary_cards']:
        r={k:v for k,v in c.items() if k not in ['accepted_b_interval','accepted_energy_change_interval','projection_quadratic_margin_interval']}
        for key in ['accepted_b_interval','accepted_energy_change_interval','projection_quadratic_margin_interval']:
            lo,hi=unpack(c,key);r[key+'_lower']=lo;r[key+'_upper']=hi
        cards.append(r)
    for s in d['replications']:
        r={k:v for k,v in s.items() if k!='accepted_replication'};old=s['accepted_replication'];r['accepted_global_status']=old['global_status'] if old else ''
        for key in ['b','energy_change','competitor_minus_replica_energy']:
            lo,hi=old[key] if old else ['',''];r['accepted_'+key+'_lower']=lo;r['accepted_'+key+'_upper']=hi
        slots.append(r)
    for v in d['source_views']:
        r={k:v[k] for k in ['view_id','w','mean','all_field_critical_status']};r['accepted_critical_lower'],r['accepted_critical_upper']=v['new_critical_b_interval'];views.append(r)
    for s in d['half_mean_states']:half.append({'source_state_index':s['source_state_index'],**s['accepted_source_state'],'new_mean_half_minimizer_class':s['new_mean_half_minimizer_class']})
    for c in d['sharpness_probes']:
        r={k:v for k,v in c.items() if k!='energy_minus_uniform_interval'};r['energy_minus_uniform_lower'],r['energy_minus_uniform_upper']=c['energy_minus_uniform_interval'];probes.append(r)
    tables={'reflection-minimum-cards.csv':cards,'reflection-minimum-replications.csv':slots,'reflection-minimum-source-views.csv':views,'reflection-minimum-source-states.csv.gz':d['source_states'],'reflection-minimum-half-mean.csv':half,'reflection-minimum-sharpness.csv':probes};metadata={};payloads={}
    for n,rows in tables.items():
        raw=csv_bytes(rows)
        if len(raw)>8388608:raise ValueError('8MiB logical CSV cap')
        body=compressed(raw) if n.endswith('.gz') else raw;payloads[n]=body;metadata[n]={'rows':len(rows),'cells':sum(len(r) for r in rows),'canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()}
    first=next(c for c in d['stationary_cards'] if c['antisymmetric_class_minimum']);old_indeterminate=[c for c in d['stationary_cards'] if c['accepted_numeric_energy_sign']=='INDETERMINATE']
    result={'version':record.VERSION,'status':'PASS','scientific_pins':pins,'counts':d['counts'],'CSV':metadata,'CSV_rows':sum(v['rows'] for v in metadata.values()),'CSV_cells':sum(v['cells'] for v in metadata.values()),'worked_example_selection':'First parent-ordered stationary fundamental,descriptive exposed-case illustration;all other cards retained.','worked_example':first,'retained_six_numeric_energy_uncertainties':old_indeterminate,'source_context':{'views_sha256':d['accepted_source_views_sha256'],'states_sha256':d['accepted_source_states_sha256']},'global_minimum_claim_is_mean_half_and_gate_limited':True,'new_period_or_stationary_solve':False,'physical_validation':False,'new_measurements':0,'units':p['units'],'limits':p['limits']}
    return result,payloads
if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');a=cli.parse_args();r,payloads=analyze();payloads['reflection-minimum-analysis.json']=record.encoded(r)
    for n,raw in payloads.items():
        if a.check:
            if (OUT/n).read_bytes()!=raw:raise ValueError('analysis readback:'+n)
        else:
            with (OUT/n).open('xb') as f:f.write(raw)
    print({'status':'PASS','tables':len(r['CSV']),'CSV_rows':r['CSV_rows'],'CSV_cells':r['CSV_cells']})
