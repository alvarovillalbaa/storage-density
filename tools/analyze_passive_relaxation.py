"""Exact optimum/certificate tables and outward source-window summaries."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/passive-relaxation-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='2d6872746af6e58def7eedd3925cc7bca5d1859c7f6688995a53c89ea1ea3652'
STUDY='c2ffce82c517500526d8c52fdf2dd6e6e8036d8bd1198e75a20f08275250cdbd'
AUDIT='8a9d85d660040ca52a0bd00e999aef4b5083d4c2d1b48f13e2f90ec2742a6cc0'


def display(pair,places=6):
    lo,hi=map(Q,pair);s=10**places;a=lo.numerator*s//lo.denominator;b=-((-hi.numerator*s)//hi.denominator)
    def fmt(n):return ('-' if n<0 else '')+str(abs(n)//s)+'.'+str(abs(n)%s).zfill(places)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');traces={t['id']:t for t in record.source()};fits=[];knots=[];slow=[];matrix=[];summary=[]
    for r in s['window_fits']:
        eta=Q(r['minimum_uniform_error_V']);lo,hi=display([1000*eta]*2);w=r['critical_dual_witness'];first=r['first_source_index'];t=traces[r['trace_id']]
        row={k:r[k] for k in ['fit_id','trace_id','window_id','first_source_index','last_source_index','samples_checked','orientation','minimum_uniform_error_V']}
        row.update(minimum_error_lower_mV=lo,minimum_error_upper_mV=hi,hull_knots=len(r['minorant_source_knots']),critical_type=w['kind'],
            critical_target_source_index=first+w['target_index'],critical_dual_json=record.encoded(w).decode().strip());fits.append(row)
        for ordinal,j in enumerate(r['minorant_source_knots']):
            i=first+j;knots.append({'fit_id':r['fit_id'],'knot_ordinal':ordinal,'window_index':j,'source_index':i,'time_h':t['times'][i],
                'source_voltage_V':t['voltages'][i],'fitted_voltage_V':t['voltages'][i]+r['orientation']*eta,'orientation':r['orientation']})
    for t in s['source_traces']:
        rows=[r for r in s['window_fits'] if r['trace_id']==t['id']];matrix.append({'trace_id':t['id'],'minimum_error_mV_out6':{r['window_id']:display([1000*Q(r['minimum_uniform_error_V'])]*2) for r in rows}})
    for w in record.load(STAGE/'inputs.json')['windows']:
        rows=[r for r in s['window_fits'] if r['window_id']==w['id']];eta=[Q(r['minimum_uniform_error_V']) for r in rows]
        summary.append({'window_id':w['id'],'fits':len(rows),'compatible_at_0mV':sum(e==0 for e in eta),'compatible_at_0_1mV':sum(e<=Q(1,10000) for e in eta),
            'compatible_at_1mV':sum(e<=Q(1,1000) for e in eta),'minimum_to_maximum_error_mV_out6':display([1000*min(eta),1000*max(eta)])})
    for r in s['hidden_slow_modes']:
        lo,hi=display([1000*Q(v) for v in r['supremum_curve_difference_V']],12)
        slow.append({k:r[k] for k in ['amplitude_V','allowance_V','horizon_h','tau_h','initial_curve_difference_V','asymptote_shift_oriented_V']})
        slow[-1].update(supremum_difference_lower_mV=lo,supremum_difference_upper_mV=hi,within_allowance=r['within_allowance'],source_trace_fit_claimed=r['source_trace_fit_claimed'])
    tables={'passive-relaxation-fits.csv':fits,'passive-relaxation-knots.csv':knots,'passive-relaxation-budgets.csv':s['budget_screens'],'passive-relaxation-slow-modes.csv':slow}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'trace_matrix':matrix,'window_summary':summary,
        'source_knot_rows':len(knots),'all_minima_are_shape_class_only':True,'windows_overlap_and_are_not_independent_trials':True,
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'passive_RC_existence_established':False,'equilibrium_voltage_identified':False,'physical_noise_or_model_error_identified':False,'physical_validation':False,'energy_or_pack_performance_established':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['passive-relaxation-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),'CSV_bytes':sum(len(b) for n,b in payloads.items() if n.endswith('.csv'))})
