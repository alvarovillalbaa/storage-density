"""Every cap,role,family and parent witness,with explicit outward displays."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/intercept-cap-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE)); import record
FREEZE='631efb943f8abfc1816b50cce4adfb9ecb106983f750ab61b4c1c19ea78d0460'
STUDY='9170757af050c07aa632b590d117e684b02cb74eac51bf42de418789926ea9aa'
AUDIT='e19ebe2fc097f6f7972e2d03fe3c3737f003878b2e22512de68a166f0d277edf'
def decimal(x,lower,digits=9):
    scale=10**digits; q=Q(x)*scale; n=q.numerator//q.denominator if lower else -((-q.numerator)//q.denominator)
    return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(digits)
def flat(x,prefix='',out=None):
    out={} if out is None else out
    if isinstance(x,dict):
        for k,v in x.items(): flat(v,prefix+'_'+k if prefix else k,out)
    elif isinstance(x,list):
        if not x: out[prefix]='[]'
        for i,v in enumerate(x): flat(v,prefix+'_'+str(i),out)
    else: out[prefix]=x
    return out
def csv_bytes(rows):
    columns=list(dict.fromkeys(k for r in rows for k in r)); stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,columns,lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode(),[{k:r.get(k,'') for k in columns} for r in rows]
def analyze():
    p=record.checked(FREEZE); r=record.load(STAGE/'results/study.json'); a=record.load(STAGE/'results/audit.json')
    if record.sha(STAGE/'results/study.json')!=STUDY or record.sha(STAGE/'results/audit.json')!=AUDIT or a['study_sha256']!=STUDY or a['summary']!=r['counts']: raise ValueError('outcome identity')
    cards=[]; witnesses=[]; conditions={}; groups=Counter()
    for c in r['class_cards']:
        row=flat({k:v for k,v in c.items() if k!='parent_witnesses'}); lo,hi=c['oriented_intercept_outer_V']
        row.update(necessary_lower_V_out9=decimal(lo,True),necessary_upper_V_out9=decimal(hi,False),parent_witness_count=len(c['parent_witnesses']))
        cards.append(row)
        for w in c['parent_witnesses']:
            witnesses.append({k:c[k] for k in ['trace_id','window_id','allowance_V','maximum_tau_h']}|w)
        groups[c['window_id'],c['allowance_V'],c['maximum_tau_h'],c['status']]+=1
        key=c['window_id'],c['maximum_tau_h']; value={'window_id':c['window_id'],'maximum_tau_h':c['maximum_tau_h'],'horizon_h':c['horizon_h'],
            'endpoint_amplification_low_exact':c['endpoint_box_amplification_enclosure'][0],'endpoint_amplification_high_exact':c['endpoint_box_amplification_enclosure'][1]}
        if key in conditions and conditions[key]!=value: raise ValueError('distinct horizons need separate conditioning cards')
        conditions[key]=value
    conditioning=[]
    for c in conditions.values():
        lo,hi=map(Q,[c['endpoint_amplification_low_exact'],c['endpoint_amplification_high_exact']])
        conditioning.append({**c,'amplification_low_out9':decimal(lo,True),'amplification_high_out9':decimal(hi,False),
            'endpoint_formula_halfwidth_at_0p1mV_mV_low_out9':decimal(lo/10,True),'endpoint_formula_halfwidth_at_0p1mV_mV_high_out9':decimal(hi/10,False),
            'endpoint_formula_halfwidth_at_1mV_mV_low_out9':decimal(lo,True),'endpoint_formula_halfwidth_at_1mV_mV_high_out9':decimal(hi,False)})
    grouped=[]
    statuses=['REFUTED_BY_INTERCEPT_BOUND','REFUTED_BY_REUSED_SHAPE_BOUND','ADMITTED_BY_PARENT_WITNESS','NECESSARY_INTERVAL_ONLY']
    for w in ['full_0_24h','tail_12_24h','tail_23_24h']:
        for b in ['0','1/10000','1/1000']:
            for cap in ['1','4','16','64']:
                grouped.append({'window_id':w,'allowance_V':b,'maximum_tau_h':cap,**{s:groups[w,b,cap,s] for s in statuses}})
    tables={'intercept-cap-classes.csv':cards,'intercept-cap-parent-roles.csv':[flat(v) for v in r['parent_roles']],
        'intercept-cap-families.csv':[flat(v) for v in r['family_examples']],'intercept-cap-parent-witnesses.csv':witnesses,
        'intercept-cap-groups.csv':grouped,'intercept-cap-conditioning.csv':conditioning,'intercept-cap-cohort.csv':r['source_traces']}
    payloads={}
    for name,rows in tables.items(): payloads[name],tables[name]=csv_bytes(rows)
    additional=[c for c in r['class_cards'] if c['new_cap_refusal_beyond_shape']]
    first=additional[0]; family=next(v for v in r['family_examples'] if v['added_amplitude_V']=='1/10')
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':r['counts'],
        'additional_cap_refusals':additional,'additional_cap_refusal_counts_by_tau_h':dict(Counter(c['maximum_tau_h'] for c in additional)),
        'class_statuses_by_tau_h':{cap:dict(Counter(c['status'] for c in r['class_cards'] if c['maximum_tau_h']==cap)) for cap in ['1','4','16','64']},
        'conditioning':conditioning,'worked_refutation':{k:first[k] for k in ['trace_id','window_id','allowance_V','maximum_tau_h','oriented_intercept_outer_V','lower_active_source_index','upper_active_source_index','reused_shape_lower_V']},
        'worked_source_family':family,'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for v in tables.values() for r in v),
        'unique_source_curves':18,'source_specific_families_are_not_independent_specimens':True,'parent_primal_dual_proofs_reused_not_recomputed':True,
        'sharp_intercept_feasible_sets_computed':False,'equilibrium_voltage_identified':False,'physical_validation':False,'new_measurements':0,'limits':p['limits']}
    return result,tables,payloads
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--check',action='store_true'); a=parser.parse_args(); obj,tables,payloads=analyze(); payloads['intercept-cap-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:
            if (OUT/n).read_bytes()!=b: raise ValueError('analysis readback:'+n)
        else:
            with (OUT/n).open('xb') as stream: stream.write(b)
    print({'status':'PASS','tables':{n:len(v) for n,v in tables.items()},'CSV_rows':obj['CSV_rows'],'CSV_cells':obj['CSV_cells']})
