"""Complete exact tables and outward displays for the gradient study."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/finite-gradient-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='f7b16e9f865fd07ddf0d743e639b66b4aa3a9001bd45525e3d9b617803dca9da'
STUDY='cb60a30c90f702cc7d8588b7d9271f5860136b2c27c9c803d66d6ec5a51bd241'
AUDIT='65271eeef12150732fc7dfdc60b5585955377956cedbfd0cb4d91a64275f0a27'


def display(pair,places=8):
    lo,hi=map(Q,pair);scale=10**places;a=lo.numerator*scale//lo.denominator;b=-((-hi.numerator*scale)//hi.denominator)
    def fmt(n):return ('-' if n<0 else '')+str(abs(n)//scale)+'.'+str(abs(n)%scale).zfill(places)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');profiles=[];states=[];modes=[];trials=[];summaries=[]
    for p in s['profiles']:
        spin=p['finite_spinodal'];row={'profile_id':p['profile_id'],'w':p['w'],'b':p['b'],'spinodal_status':spin['status'],
            'global_certificate_margin':p['global_certificate_margin'],'global_uniform_minimum_certified':p['uniform_unique_global_minimum_certified'],
            'growing_sampled_means':p['sampled_linear_statuses'].get('GROWING',0),'marginal_sampled_means':p['sampled_linear_statuses'].get('MARGINAL',0),'decaying_sampled_means':p['sampled_linear_statuses'].get('DECAYING',0)}
        for name,value in [('width',spin['width']),('lower_boundary',spin['lower_boundary']),('upper_boundary',spin['upper_boundary'])]:
            row[name+'_lower_exact'],row[name+'_upper_exact']=['',''] if value is None else value
            row[name+'_lower_out8'],row[name+'_upper_out8']=['',''] if value is None else display(value)
        profiles.append(row)
    for r in s['cases']:
        states.append({k:r[k] for k in ['case_id','w','x','b','bulk_curvature','bulk_curvature_sign','first_hessian','linear_status','global_status','largest_growth']}|
            {'growing_modes':';'.join(map(str,r['growing_modes'])),'neutral_modes':';'.join(map(str,r['neutral_modes'])),'largest_growth_modes':';'.join(map(str,r['largest_growth_modes'])),
                'first_omitted_n':r['tail']['first_omitted_n'],'next_minus_last_sigma':r['tail']['next_minus_last_sigma'],'tail_strict_decay':r['tail']['all_omitted_strictly_decaying']})
        modes += [{'case_id':r['case_id'],'w':r['w'],'x':r['x'],'b':r['b'],**m} for m in r['modes']]
    for r in s['energy_trials']:
        lo,hi=display(r['energy_change_interval'],12)
        trials.append({k:r[k] for k in ['trial_id','w','b','a','quadratic_coefficient','gradient_energy','enthalpy_change','entropy_partial_sum','tail_upper','status']}|
            {'energy_lower_exact':r['energy_change_interval'][0],'energy_upper_exact':r['energy_change_interval'][1],'energy_lower_out12':lo,'energy_upper_out12':hi,
                'composition_min':r['composition_range'][0],'composition_max':r['composition_range'][1],'mean_residual':r['mean_residual'],'stationary_or_global_optimizer_claimed':False})
    for w in record.load(STAGE/'inputs.json')['interaction_w']:
        selected=[r for r in s['cases'] if r['w']==w]
        summaries.append({'w':w,'cases':len(selected),'growing':sum(r['linear_status']=='GROWING' for r in selected),'marginal':sum(r['linear_status']=='MARGINAL' for r in selected),
            'decaying':sum(r['linear_status']=='DECAYING' for r in selected),'global_uniform_minimum_certified':sum(r['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' for r in selected),
            'negative_bulk_without_growth':sum(Q(r['bulk_curvature'])<0 and r['linear_status']!='GROWING' for r in selected)})
    tables={'finite-gradient-profiles.csv':profiles,'finite-gradient-states.csv':states,'finite-gradient-modes.csv':modes,'finite-gradient-trials.csv':trials}
    payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'interaction_summary':summaries,
        'w3_profile_display':[p for p in profiles if p['w']=='3'],'illustrative_energy_trials':[r for r in trials if r['w']=='201/100' and r['b']=='1/100'],
        'marginal_cases':[r for r in states if r['linear_status']=='MARGINAL'],'largest_growth_ties':[r for r in states if ';' in r['largest_growth_modes']],
        'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'physical_validation':False,'finite_domain_miscibility_gap_solved':False,'physical_length_or_time_scale_selected':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['finite-gradient-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),'counts':obj['counts']})
