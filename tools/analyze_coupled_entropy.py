"""Complete critical-bound,state and coercivity exports without phase promotion."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/coupled-entropy-v1';OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE));import record
FREEZE='9d03a9a77aa7ff1f4b8baac98c82a39bc7ba4b8318513b36ba83b42e50b6e7d5'
STUDY='d1244a58a39073f5d2f9bfa67b960ae155f4180e12539e2face2aa24b7060286'
AUDIT='e91dc2c2e913f4ed23c8cb6630f292433c7530c117c5a37a8d72830b3bee6cf4'


def display(x,digits=6):
    x=F(x);s=10**digits
    def show(n):return str(n//s)+'.'+str(n%s).zfill(digits)
    return [show((x*s).__floor__()),show((x*s).__ceil__())]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json')
    assert a['status']=='PASS' and a['counts']==d['counts'] and a['study_sha256']==STUDY
    constants=[{'mean':r['mean'],'mean_offset_abs':r['mean_offset_abs'],'variance_cap':r['variance_cap'],'amplitude_cap':r['amplitude_cap'],
        'C_lo':r['C_bounds'][0],'C_hi':r['C_bounds'][1]} for r in d['composition_constants']]
    views=[];duals=[];bands=[];gains=[]
    for r in d['views']:
        base={k:r[k] for k in ['view_id','w','mean','all_field_critical_status','action']}
        views.append({**base,'parent_critical_lo':r['parent_critical_b_interval'][0],'parent_critical_hi':r['parent_critical_b_interval'][1],
            'new_critical_lo':r['new_critical_b_interval'][0],'new_critical_hi':r['new_critical_b_interval'][1],
            'parent_sufficient_lo':r['parent_sufficient_boundary'][0],'parent_sufficient_hi':r['parent_sufficient_boundary'][1],
            **{k:r[k] for k in ['strict_upper_gain_lower','relative_gain_lower','midpoint_stiffness','L2_coercivity_lower']}})
        c=r['scalar_certificate']
        if c is None:continue
        assert F(r['new_critical_b_interval'][0])<F(r['new_critical_b_interval'][1])
        duals.append({**{k:r[k] for k in ['view_id','w','mean']},**{k:c[k] for k in ['D_upper','C_upper','L','K','split_t','A0','derivative_at_split_numerator','method']},
            'auxiliary_lo':c['auxiliary_supremum_bounds'][0],'auxiliary_hi':c['auxiliary_supremum_bounds'][1],
            **{k:c[k] for k in ['scalar_witness_t','scalar_witness_value','dual_minimizer_t','dual_minimum','tail_guard','composition_field_witness']},
            **{'dual_coefficient_'+str(i):v for i,v in enumerate(c['dual_quadratic_coefficients'])}})
        bands.append({**{k:r[k] for k in ['view_id','w','mean']},'new_sufficient_upper':c['auxiliary_supremum_bounds'][1],
            'old_sufficient_lower':r['parent_sufficient_boundary'][0],**{k:r[k] for k in ['strict_upper_gain_lower','relative_gain_lower','midpoint_stiffness','L2_coercivity_lower']}})
        gains.append(F(r['relative_gain_lower']))
    tables={'coupled-entropy-constants.csv':constants,'coupled-entropy-views.csv':views,'coupled-entropy-duals.csv':duals,
        'coupled-entropy-bands.csv':bands,'coupled-entropy-states.csv':d['source_states']}
    raw={}
    for name,rows in tables.items():
        f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=f.getvalue().encode()
    improved=[r for r in d['source_states'] if r['new_uniform_global_certificate']]
    result={'status':'PASS','version':record.VERSION,'scientific_pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':d['counts'],
        'relative_upper_gain_lower_percent_extrema_outward':{'minimum':display(100*min(gains)),'maximum':display(100*max(gains))},
        'newly_certified_source_states':improved,'all56new_critical_intervals_remain_positive_width':True,
        'CSV_rows':{k:len(v) for k,v in tables.items()},'CSV_cells':{k:sum(len(r) for r in v) for k,v in tables.items()},
        'CSV_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},'physical_validation':False,'full_phase_map_solved':False,'limits':d['limits']}
    return result,raw


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args();result,raw=analyze()
    for name,data in raw.items():
        if args.check:assert (OUT/name).read_bytes()==data
        else:
            with (OUT/name).open('xb') as f:f.write(data)
    path=OUT/'coupled-entropy-analysis.json'
    if args.check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'relative_upper_gain_lower_percent_extrema_outward':result['relative_upper_gain_lower_percent_extrema_outward']})
