"""Complete source dispositions,targeted trials,catalog and coefficient exports."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/asymmetric-endpoints-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import endpoint_records as record
FREEZE='4c4038bef03a3da7340e0c25ed6c6a9ea74806cf824970c328cc8dc8ca3bbbea'
STATUS=['UNIFORM_UNIQUE_GLOBAL_MINIMUM','UNIFORM_UNSTABLE_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED']
COLUMNS={
 'asymmetric-endpoints-states.csv':['case_id','w','b','mean','first_hessian','parent_status','status','searched','trial_offset','best_pair_index','endpoint_low','endpoint_high','minimum_lower','minimum_upper','symmetric_lower','symmetric_upper','asymmetric_lower','asymmetric_upper','new_exclusion_reason','witness_width'],
 'asymmetric-endpoints-trials.csv.gz':['case_index','case_id','pair_index','endpoint_low','endpoint_high','symmetric','status','width_cap','width','minimum_term_method','root_product_lower','root_product_upper','family_min_lower','family_min_upper'],
 'asymmetric-endpoints-pairs.csv':['pair_index','endpoint_low','endpoint_high','symmetric','legacy_symmetric'],
 'asymmetric-endpoints-coefficients.csv':['kind','key','component','lower','upper']}

def outward(value,upper=False,places=12):
    x=Q(value)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json');raw,trials=record.read_trials(STAGE/'results/trials.json.gz')
    assert report['status']==audit['status']=='PASS' and record.digest(raw)==report['trial_payload_sha256'] and audit['study_sha256']==record.sha(STAGE/'results/study.json')
    pairs=report['pairs'];tables={n:[] for n in COLUMNS};examples=[];groups=[]
    for i,pair in enumerate(pairs):tables['asymmetric-endpoints-pairs.csv'].append(dict(zip(COLUMNS['asymmetric-endpoints-pairs.csv'],[i,pair['l'],pair['h'],pair['symmetric'],pair['legacy_symmetric']])))
    for row in report['rows']:
        lowhigh=row['family_min_energy_interval'] or ['',''];sym=row['symmetric_min_energy_interval'] or ['',''];asym=row['asymmetric_min_energy_interval'] or ['','']
        chosen=None;pair={};tau=''
        if row['searched']:
            chosen=trials[row['trial_offset']+row['best_pair_index']];pair=pairs[row['best_pair_index']];tau=chosen['width']
        tables['asymmetric-endpoints-states.csv'].append(dict(zip(COLUMNS['asymmetric-endpoints-states.csv'],[
            *[row[k] for k in ['case_id','w','b','mean','first_hessian','parent_status','status','searched']],
            '' if row['trial_offset'] is None else row['trial_offset'],'' if row['best_pair_index'] is None else row['best_pair_index'],pair.get('l',''),pair.get('h',''),*lowhigh,*sym,*asym,row['new_exclusion_reason'],tau])))
        if row['searched'] and row['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL':
            l,h,m,t=map(Q,(pair['l'],pair['h'],row['mean'],tau));p=(m-l)/(h-l)
            examples.append({'case_id':row['case_id'],'w':row['w'],'b':row['b'],'mean':row['mean'],'first_hessian':row['first_hessian'],'reason':row['new_exclusion_reason'],
                'endpoint_low':str(l),'endpoint_high':str(h),'width':tau,'left_plateau':str(1-p-t/2),'right_plateau':str(p-t/2),
                'family_lower_outward':outward(lowhigh[0]),'witness_upper_outward':outward(lowhigh[1],True),
                'symmetric_lower_outward':outward(sym[0]),'symmetric_upper_outward':outward(sym[1],True)})
    for trial in trials:
        pair=pairs[trial['pair_index']];root=trial.get('root_product_interval') or ['',''];energy=trial.get('family_min_energy_interval') or ['','']
        tables['asymmetric-endpoints-trials.csv.gz'].append(dict(zip(COLUMNS['asymmetric-endpoints-trials.csv.gz'],[
            trial['case_index'],report['rows'][trial['case_index']]['case_id'],trial['pair_index'],pair['l'],pair['h'],pair['symmetric'],trial['status'],
            trial.get('width_cap',''),trial.get('width',''),trial.get('minimum_term_method',''),*root,*energy])))
    for kind,pool in report['coefficients'].items():
        for key,value in pool.items():
            for component,interval in (value if isinstance(value,dict) else {'value':value}).items():tables['asymmetric-endpoints-coefficients.csv'].append(dict(zip(COLUMNS['asymmetric-endpoints-coefficients.csv'],[kind,key,component,*interval])))
    for w in dict.fromkeys(r['w'] for r in report['rows']):
        rows=[r for r in report['rows'] if r['w']==w];counts=Counter(r['status'] for r in rows);searched=[r for r in rows if r['searched']]
        groups.append({'w':w,'states':len(rows),'searched':len(searched),'new_uniform_exclusions':sum(r['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' for r in searched),
            'statuses':{k:counts[k] for k in STATUS},'new_exclusion_reasons':dict(Counter(r['new_exclusion_reason'] for r in searched))})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json','results/trials.json.gz']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'new_exclusion_examples':examples,
        'CSV':{n:{'uncompressed_sha256':record.digest(v),'data_rows':len(tables[n])} for n,v in payloads.items()},
        'finite_endpoint_catalog_only':True,'retained_source_states_not_fabricated_trials':True,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return analysis,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['asymmetric-endpoints-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert (gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes())==raw,name
        elif name.endswith('.gz'):record.write_trials(path,raw)
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
