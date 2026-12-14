"""Export every continuous-gradient threshold, source disposition and coefficient."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/gradient-thresholds-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import threshold_records as record
FREEZE='ed7b088c1622132d2e5ddb89d67bc4c2171199ae291affc8f8b852de1570a763'
COLUMNS={
 'gradient-thresholds-views.csv':['view_id','w','mean','linear_instability_boundary','kappa_lower','kappa_upper','catalog_lower','catalog_upper','critical_pair_index','endpoint_low','endpoint_high','witness_width','local_stability_b_floor','band_status','band_lower','band_upper','all_field_lower','all_field_upper','all_field_status'],
 'gradient-thresholds-profiles.csv.gz':['view_index','view_id','w','mean','pair_index','endpoint_low','endpoint_high','symmetric','status','width_cap','critical_b_lower','critical_b_upper','witness_width','witness_method','threshold_status'],
 'gradient-thresholds-states.csv':['case_id','w','b','mean','first_hessian','status'],
 'gradient-thresholds-pairs.csv':['pair_index','endpoint_low','endpoint_high','symmetric','legacy_symmetric'],
 'gradient-thresholds-coefficients.csv':['kind','key','component','lower','upper']}

def outward(value,upper=False,places=12):
    x=Q(value)*10**places;n=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if n<0 else '')+str(abs(n)//10**places)+'.'+str(abs(n)%10**places).zfill(places)

def analyze():
    record.checked(FREEZE);report=record.load(STAGE/'results/study.json');audit=record.load(STAGE/'results/audit.json');raw,profiles=record.read_trials(STAGE/'results/profiles.json.gz')
    assert report['status']==audit['status']=='PASS' and record.digest(raw)==report['profile_payload_sha256'] and audit['study_sha256']==record.sha(STAGE/'results/study.json')
    pairs=report['pairs'];tables={n:[] for n in COLUMNS};bands=[];groups=[]
    def add(name,values):tables['gradient-thresholds-'+name].append(dict(zip(COLUMNS['gradient-thresholds-'+name],values,strict=True)))
    for i,pair in enumerate(pairs):add('pairs.csv',[i,pair['l'],pair['h'],pair['symmetric'],pair['legacy_symmetric']])
    for r in report['source_rows']:add('states.csv',[r[k] for k in COLUMNS['gradient-thresholds-states.csv']])
    for r in report['views']:
        pair={} if r['critical_pair_index'] is None else pairs[r['critical_pair_index']];band=r['metastable_open_band'] or ['','']
        add('views.csv',[*[r[k] for k in ['view_id','w','mean','linear_instability_boundary']],*r['kappa_interval'],*r['catalog_critical_b_interval'],
            '' if r['critical_pair_index'] is None else r['critical_pair_index'],pair.get('l',''),pair.get('h',''),r['witness_width'] or '',
            r['local_stability_b_floor'],r['metastable_band_status'],*band,*r['all_field_critical_b_interval'],r['all_field_critical_status']])
        if band!=['','']:
            bands.append({'view_id':r['view_id'],'w':r['w'],'mean':r['mean'],'open_band':band,
                'safe_upper_decimal_inside_band':outward(band[1]),'catalog_upper_decimal_outward':outward(r['catalog_critical_b_interval'][1],True),
                'endpoint_low':pair['l'],'endpoint_high':pair['h'],'witness_width':r['witness_width'],
                'all_field_upper_decimal_outward':outward(r['all_field_critical_b_interval'][1],True)})
    for r in profiles:
        v=report['views'][r['view_index']];pair=pairs[r['pair_index']];interval=r.get('critical_b_interval',['',''])
        add('profiles.csv.gz',[r['view_index'],v['view_id'],v['w'],v['mean'],r['pair_index'],pair['l'],pair['h'],pair['symmetric'],r['status'],
            r.get('width_cap',''),*interval,r.get('witness_width') or '',r.get('witness_method',''),r.get('threshold_status','')])
    for kind,pool in report['coefficients'].items():
        for key,value in pool.items():
            for component,interval in (value if isinstance(value,dict) else {'value':value}).items():add('coefficients.csv',[kind,key,component,*interval])
    for w in dict.fromkeys(r['w'] for r in report['views']):
        rows=[r for r in report['views'] if r['w']==w]
        groups.append({'w':w,'views':len(rows),'certified_open_bands':sum(r['metastable_open_band'] is not None for r in rows),
            'all_field_critical_statuses':dict(Counter(r['all_field_critical_status'] for r in rows))})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=COLUMNS[name],lineterminator='\n');writer.writeheader();writer.writerows(rows);payloads[name]=stream.getvalue().encode()
    analysis={'status':'PASS','version':record.VERSION,'pins':{n:record.sha(STAGE/n) for n in ['freeze.json','source-binding.json','results/study.json','results/audit.json','results/profiles.json.gz']},
        'counts':report['counts'],'audit_counts':audit['counts'],'groups':groups,'certified_bands':bands,
        'CSV':{n:{'uncompressed_sha256':record.digest(v),'data_rows':len(tables[n])} for n,v in payloads.items()},
        'finite_endpoint_catalog_only':True,'continuous_b_not_new_measurements':True,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    return analysis,tables,payloads

def main(check):
    analysis,_,payloads=analyze();payloads['gradient-thresholds-analysis.json']=record.encoded(analysis)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert (gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes())==raw,name
        elif name.endswith('.gz'):record.write_trials(path,raw)
        else:
            with path.open('xb') as f:f.write(raw)
    print({'status':'PASS','counts':analysis['counts'],'groups':analysis['groups'],'CSV':analysis['CSV']})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');main(p.parse_args().check)
