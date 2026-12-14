"""Complete state and trial exports,with exact logical gzip readbacks."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/cosine-transition-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import cosine_records as record
import cosine_inputs as source
FREEZE='21e4eb67e4cc16292544460b3d8fae79939670bd9ed76b26f68628fd5184dbf4'
STATUS=['UNIFORM_UNIQUE_GLOBAL_MINIMUM','UNIFORM_UNSTABLE_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED','UNIFORM_MARGINAL_GLOBAL_UNRESOLVED']
COLUMNS={
 'cosine-transition-states.csv':['case_id','w','b','mean','parent_global_status','parent_linear_status','first_hessian','status','best_pair_index','best_lower_pair_index','best_family_lower_energy','best_family_upper_energy','witness_width','negative_mode_amplitude','negative_mode_upper_energy','parent_competitor_status','cosine_alone_status','linear_best_lower','linear_best_upper','best_family_shape_order','new_uniform_exclusion'],
 'cosine-transition-trials.csv.gz':['case_index','case_id','pair_index','endpoint_low','status','width_cap','width','minimum_term_method','root_product_lower','root_product_upper','family_min_lower_energy','family_min_upper_energy','linear_min_lower','linear_min_upper','cosine_minus_linear_lower','cosine_minus_linear_upper','paired_order'],
 'cosine-transition-coefficients.csv':['kind','key','component','lower','upper']}

def outward(value,upper=False,places=12):
    x=Q(value);scale=10**places;y=x*scale;n=-((-y.numerator)//y.denominator) if upper else y.numerator//y.denominator
    return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json')
    raw,trials=record.read_trials(STAGE/'results/trials.json.gz')
    assert record.digest(raw)==report['trial_payload_sha256'] and audit['study_sha256']==record.sha(STAGE/'results/study.json')
    assert report['status']==audit['status']=='PASS'
    cards=record.load(STAGE/'protocol.json')['endpoint_low_compositions'];tables={n:[] for n in COLUMNS};groups=[];examples=[];shape_examples=[]
    _,parents,linear=source.cohort()
    for ci,row in enumerate(report['rows']):
        selected=trials[8*ci:8*ci+8];best=selected[row['best_pair_index']];lower=selected[row['best_lower_pair_index']]
        a=lower['family_min_energy_interval'][0];b=best['family_min_energy_interval'][1];mode=row['negative_mode']
        old=[r for r in linear[8*ci:8*ci+8] if 'family_min_energy_interval' in r];oldlo=min(Q(r['family_min_energy_interval'][0]) for r in old);oldhi=min(Q(r['family_min_energy_interval'][1]) for r in old)
        order=source.order({'status':'ELIGIBLE','family_min_energy_interval':[a,b]},{'status':'ELIGIBLE','family_min_energy_interval':[str(oldlo),str(oldhi)]})
        shape_examples.append({'case_id':row['case_id'],'w':row['w'],'b':row['b'],'mean':row['mean'],'order':order,'cosine_lower_outward':outward(a),'cosine_upper_outward':outward(b,True),'linear_lower_outward':outward(oldlo),'linear_upper_outward':outward(oldhi,True),'difference_lower_outward':outward(Q(a)-oldhi),'difference_upper_outward':outward(Q(b)-oldlo,True)})
        tables['cosine-transition-states.csv'].append({**{k:row[k] for k in COLUMNS['cosine-transition-states.csv'][:10]},
            'best_family_lower_energy':a,'best_family_upper_energy':b,'witness_width':best['width'],
            'negative_mode_amplitude':mode['amplitude'] if mode else '', 'negative_mode_upper_energy':mode['energy_change_interval'][1] if mode else '',
            'parent_competitor_status':row['parent_competitor_status'],'cosine_alone_status':row['cosine_alone_status'],'linear_best_lower':str(oldlo),'linear_best_upper':str(oldhi),
            'best_family_shape_order':order,'new_uniform_exclusion':row['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' and row['parent_competitor_status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED'})
        if row['cosine_alone_status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL':
            l=Q(cards[best['pair_index']]);m=Q(row['mean']);tau=Q(best['width']);d=1-2*l
            examples.append({'case_id':row['case_id'],'w':row['w'],'b':row['b'],'mean':row['mean'],'first_hessian':row['first_hessian'],
                'endpoint_low':str(l),'endpoint_high':str(1-l),'width':best['width'],'left_plateau':str((1-l-m)/d-tau/2),
                'right_plateau':str((m-l)/d-tau/2),'family_energy_lower_outward':outward(a),'witness_energy_upper_outward':outward(b,True)})
    for index,trial in enumerate(trials):
        root=trial.get('root_product_interval') or ['',''];energy=trial.get('family_min_energy_interval') or ['',''];prior=linear[index];old=prior.get('family_min_energy_interval') or ['','']
        delta=['',''] if not energy[0] else [str(Q(energy[0])-Q(old[1])),str(Q(energy[1])-Q(old[0]))]
        tables['cosine-transition-trials.csv.gz'].append(dict(zip(COLUMNS['cosine-transition-trials.csv.gz'],[
            trial['case_index'],report['rows'][trial['case_index']]['case_id'],trial['pair_index'],cards[trial['pair_index']],trial['status'],
            trial.get('width_cap',''),trial.get('width',''),trial.get('minimum_term_method',''),*root,*energy,*old,*delta,source.order(trial,prior)])))
    for kind,pool in report['coefficients'].items():
        for key,value in pool.items():
            components=value if isinstance(value,dict) else {'value':value}
            for component,interval in components.items():tables['cosine-transition-coefficients.csv'].append(dict(zip(COLUMNS['cosine-transition-coefficients.csv'],[kind,key,component,*interval])))
    for w in dict.fromkeys(r['w'] for r in report['rows']):
        selected=[r for r in report['rows'] if r['w']==w];counts=Counter(r['status'] for r in selected)
        shape=Counter(r['order'] for r in shape_examples if r['w']==w)
        groups.append({'w':w,'states':len(selected),'statuses':{k:counts[k] for k in STATUS},'best_family_shape_order':dict(shape)})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json','results/trials.json.gz']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'local_not_global_examples':examples,
        'best_family_shape_order':dict(Counter(r['order'] for r in shape_examples)),
        'largest_cosine_advantages':sorted(shape_examples,key=lambda r:Q(r['difference_upper_outward']))[:6],
        'largest_linear_advantages':sorted(shape_examples,key=lambda r:Q(r['difference_lower_outward']),reverse=True)[:6],
        'CSV':{n:{'uncompressed_sha256':record.digest(v),'data_rows':len(tables[n])} for n,v in payloads.items()},
        'local_global_distinction_is_variational':True,'family_refusal_is_not_global_optimality':True,
        'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return analysis,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['cosine-transition-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:
            actual=gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes();assert actual==raw,name
        elif name.endswith('.gz'):record.write_trials(path,raw)
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','groups':analysis['groups'],'counts':analysis['counts'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
