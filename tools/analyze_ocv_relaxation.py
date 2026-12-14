"""Exact finite-rest tables and source-conditional nominal-pair summaries."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/ocv-relaxation-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='cdb84c3f26ab65750e1c4861c800f7d3fa958d56b5f8993e71787ea5214d8511'
STUDY='ff29978bdb5f4014f0f1db80c4f29724eec674dadc2a3bf60861196182c60e27'
AUDIT='b8539442d0c925d85aea3c589294c7fd8c6bdcc766a17ad35de1fd38f55ecbcc'


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');assert record.load(STAGE/'results/audit.json')['study_sha256']==STUDY
    inputs=record.load(STAGE/'inputs.json');traces=[];anchors=[];settling=[];pairs=[];paired=[]
    for t in s['traces']:
        row={k:v for k,v in t.items() if k not in ['anchors','finite_record_settling','last_window']}
        row.update({'last_window_'+k:v for k,v in t['last_window'].items()});traces.append(row)
        base={k:t[k] for k in ['id','battery','conditioning','SOC_nominal_percent']}
        anchors += [{**base,**a} for a in t['anchors']]
        settling += [{**base,**{k:'' if v is None else v for k,v in st.items()}} for st in t['finite_record_settling']]
    for p in s['nominal_SOC_pairs']:
        row={k:v for k,v in p.items() if k!='anchors'};row['charge_minus_discharge_24h_mV_exact']=str(1000*Q(p['charge_minus_discharge_24h_V_exact']));pairs.append(row)
        paired += [{'battery':p['battery'],'SOC_nominal_percent':p['SOC_nominal_percent'],**a} for a in p['anchors']]
    summaries=[]
    for minute in inputs['anchor_nominal_minutes']:
        selected=[a for a in anchors if a['nominal_minute']==minute]
        for epsilon in map(Q,inputs['finite_endpoint_tolerances_V_exact']):
            instant=sum(Q(a['absolute_24h_reference_error_V_exact'])<=epsilon for a in selected)
            suffix=sum(Q(a['maximum_later_sample_24h_reference_error_V_exact'])<=epsilon for a in selected)
            summaries.append({'nominal_minute':minute,'tolerance_V_exact':str(epsilon),'traces':len(selected),'instantaneous_within_endpoint_tolerance':instant,
                'entire_stored_suffix_within_endpoint_tolerance':suffix,'instantaneous_inside_but_later_outside':instant-suffix,
                'maximum_instantaneous_endpoint_error_V_exact':str(max(Q(a['absolute_24h_reference_error_V_exact']) for a in selected)),
                'maximum_suffix_endpoint_error_V_exact':str(max(Q(a['maximum_later_sample_24h_reference_error_V_exact']) for a in selected))})
    tables={'ocv-relaxation-traces.csv':traces,'ocv-relaxation-anchors.csv':anchors,'ocv-relaxation-settling.csv':settling,
        'ocv-relaxation-pairs.csv':pairs,'ocv-relaxation-paired-anchors.csv':paired,'ocv-relaxation-anchor-counts.csv':summaries}
    payloads={n:csv_bytes(rows) for n,rows in tables.items()}
    spans=[]
    for epsilon in inputs['finite_endpoint_tolerances_V_exact']:
        sel=[r for r in settling if r['tolerance_V_exact']==epsilon]
        spans.append({'tolerance_V_exact':epsilon,'traces':len(sel),'minimum_earliest_nominal_minute':min(r['nominal_minute'] for r in sel),
            'maximum_earliest_nominal_minute':max(r['nominal_minute'] for r in sel)})
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],
        'pair_display':pairs,'finite_record_settling_spans':spans,'anchor_summaries':summaries,
        'minimum_24h_pair_gap_V_exact':str(min(Q(p['charge_minus_discharge_24h_V_exact']) for p in pairs)),
        'maximum_24h_pair_gap_V_exact':str(max(Q(p['charge_minus_discharge_24h_V_exact']) for p in pairs)),
        'maximum_last_hour_range_V_exact':str(max(Q(t['last_window']['range_V_exact']) for t in s['traces'])),
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_primary_measurements':0,'asymptotic_equilibrium_identified':False,'intrinsic_thermodynamic_hysteresis_identified':False,
        'physical_uncertainty_bounds':False,'regular_solution_material_parameters_fitted':False,
        'scope':'Finite-source-point endpoint-reference descriptors and nominal-label pairs;no asymptotic voltage,actual SOC matching,material calibration or pack-energy inference.'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['ocv-relaxation-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','tables':{n:len(rows) for n,rows in tables.items()},'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),
        'finite_record_settling_spans':obj['finite_record_settling_spans']})
