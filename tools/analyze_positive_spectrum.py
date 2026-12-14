"""All fit,budget,mode and source-point readbacks,without importing optimizer."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/positive-spectrum-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record
import sources
FREEZE='ac664266c3fe01931f628857945053eb505934d04558b167c0d27b8dc7747296'
STUDY='1801a70918adbcd5fcc8679cb092944a37abfc838f847f793c5bc377ada2a006'
AUDIT='240efdc137e6501618a43aa2441e60ac494860c5c41ab2419be1f45deceb5eae'
def decimal(value,lower,digits=12):
    scaled=Q(value)*10**digits; n=scaled.numerator//scaled.denominator if lower else -((-scaled).numerator//(-scaled).denominator)
    sign,magnitude=('-' if n<0 else ''),abs(n); return f'{sign}{magnitude//10**digits}.{magnitude%10**digits:0{digits}d}'
def csv_bytes(rows):
    output=io.StringIO(newline=''); w=csv.DictWriter(output,list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows); return output.getvalue().encode()
def gzip_bytes(raw):
    out=io.BytesIO()
    with gzip.GzipFile(fileobj=out,mode='wb',filename='',mtime=0) as f: f.write(raw)
    return out.getvalue()
def analyze():
    p=record.checked(FREEZE); inp=record.load(STAGE/'inputs.json'); r=record.load(STAGE/'results/study.json'); a=record.load(STAGE/'results/audit.json')
    assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    assert r['status']==a['status']=='PASS' and a['study_sha256']==STUDY and a['summary']==r['counts']
    tape=record.read_basis(r['basis']); grids={g['relative_times_sha256']:g['rows'] for g in tape}
    traces={t['id']:t for t in sources.secondary().source()}; dictionaries={d['id']:d['indices'] for d in inp['dictionaries']}
    fits,budgets,modes,points,pairs,cohort=[],[],[],[],[],[]; lookup={v['fit_id']:v for v in r['fits']}; old={v['fit_id']:v for v in sources.shape()['window_fits']}
    stronger=Counter(); screens=Counter(); fallback=Counter(); eps=Q(p['coefficient_absolute_error_bound']); scale=2**p['basis_bits']
    for f in r['fits']:
        lo,hi=map(Q,f['minimum_uniform_error_bounds_V']); fid=f['fit_id']; sums=sum(map(Q,f['amplitudes_V']))
        fits.append({k:f[k] for k in ['fit_id','trace_id','window_id','dictionary_id','samples_checked','enclosure_status','dual_seed_status','dual_fallback_reason','primal_origin','seed_pivots']}|
            {'minimum_error_low_mV':decimal(lo*1000,True,9),'minimum_error_high_mV':decimal(hi*1000,False,9),
            'gap_V_exact':f['gap_V'],'old_shape_minimum_error_V_exact':f['accepted_shape_lower_V'],'amplitude_sum_V_exact':str(sums)})
        if f['dual_fallback_reason']: fallback[f['dual_fallback_reason']]+=1
        indices=dictionaries[f['dictionary_id']]
        for j,(index,amp,moment) in enumerate(zip(indices,f['amplitudes_V'],f['robust_dual_moment_upper_bounds'],strict=True)):
            modes.append({'fit_id':fid,'mode_index':j,'fixed_tau_h_exact':inp['all_time_constants_h'][index],
                'amplitude_V_exact':amp,'robust_true_moment_upper_exact':moment,'physical_RC_parameter_identified':False})
        trace=traces[f['trace_id']]; first=f['first_source_index']; times=trace['times'][first:]; values=[f['orientation']*v for v in trace['voltages'][first:]]
        grid=grids[f['basis_id']]; offset=Q(f['offset_relative_to_last_oriented_V']); amps=list(map(Q,f['amplitudes_V'])); allowance=eps*sum(amps); prediction_values=[]
        for i,(t,y,row) in enumerate(zip(times,values,grid,strict=True)):
            prediction=values[-1]+offset+sum(amp*Q(row[index],scale) for amp,index in zip(amps,indices,strict=True)); lower,upper=prediction-allowance,prediction+allowance
            prediction_values.append([t,lower,upper])
            points.append({'fit_id':fid,'window_point_index':i,'source_row_index':first+i,'printed_time_h_exact':str(t),
                'oriented_source_V_exact':str(y),'prediction_low_V':decimal(lower,True),'prediction_high_V':decimal(upper,False),
                'absolute_error_upper_V':decimal(max(abs(lower-y),abs(upper-y)),False)})
        assert record.digest(prediction_values)==f['prediction_enclosure_sha256']
    for b in r['budget_screens']:
        f=lookup[b['fit_id']]; shape=Q(f['accepted_shape_lower_V']); budget=Q(b['allowance_V']); compatible=shape<=budget
        additional=compatible and b['status']=='CATALOG_REFUTED'
        budgets.append({'fit_id':b['fit_id'],'window_id':f['window_id'],'dictionary_id':f['dictionary_id'],'allowance_V_exact':b['allowance_V'],
            'catalogue_status':b['status'],'broader_shape_gate':'SHAPE_COMPATIBLE_ONLY' if compatible else 'POSITIVE_RC_SHAPE_REFUTED_FOR_BUDGET',
            'additional_finite_catalogue_refusal':additional})
        screens[(f['window_id'],f['dictionary_id'],b['allowance_V'],b['status'])]+=1
        if additional: stronger[(f['window_id'],f['dictionary_id'],b['allowance_V'])]+=1
    for t in traces.values():
        cohort.append({k:t[k] for k in ['id','file_id','battery','conditioning','SOC_nominal_percent','canonical_time_voltage_sha256']}|{'samples':len(t['times'])})
        for w in inp['windows']:
            base=t['id']+':'+w['id']; c,n=[lookup[base+':'+d] for d in ['COARSE_7','NESTED_13']]
            clo,chi=map(Q,c['minimum_uniform_error_bounds_V']); nlo,nhi=map(Q,n['minimum_uniform_error_bounds_V'])
            pairs.append({'trace_id':t['id'],'window_id':w['id'],'coarse_low_V_exact':str(clo),'coarse_high_V_exact':str(chi),
                'nested_low_V_exact':str(nlo),'nested_high_V_exact':str(nhi),'nested_improvement_low_V':decimal(clo-nhi,True),
                'nested_improvement_high_V':decimal(chi-nlo,False),
                'numerical_comparison':'NESTED_UPPER_BELOW_COARSE_LOWER' if nhi<clo else 'ENCLOSURES_OVERLAP'})
    tables={'positive-spectrum-fits.csv':fits,'positive-spectrum-budgets.csv':budgets,'positive-spectrum-modes.csv':modes,
        'positive-spectrum-points.csv.gz':points,'positive-spectrum-pairs.csv':pairs,'positive-spectrum-cohort.csv':cohort}
    raw=csv_bytes(points); assert len(raw)<25165824
    payloads={name:gzip_bytes(csv_bytes(rows)) if name.endswith('.gz') else csv_bytes(rows) for name,rows in tables.items()}
    result={'status':'PASS','version':record.VERSION,'freeze_sha256':FREEZE,'study_sha256':STUDY,'audit_sha256':AUDIT,'counts':r['counts'],
        'budget_groups':[{'window_id':w,'dictionary_id':d,'allowance_V':b,'status':s,'count':n} for (w,d,b,s),n in sorted(screens.items())],
        'additional_refusals_beyond_shape':[{'window_id':w,'dictionary_id':d,'allowance_V':b,'count':n} for (w,d,b),n in sorted(stronger.items())],
        'nested_pair_comparisons':dict(Counter(v['numerical_comparison'] for v in pairs)),
        'dual_fallback_reasons':dict(fallback),'maximum_optimum_gap_V_exact':str(max(Q(f['gap_V']) for f in r['fits'])),
        'CSV_rows':{name:len(rows) for name,rows in tables.items()},'CSV_cells':sum(len(v) for rows in tables.values() for v in rows),
        'point_CSV_canonical_sha256':__import__('hashlib').sha256(raw).hexdigest(),'point_CSV_canonical_bytes':len(raw),
        'display_semantics':'Outward12decimal source-point predictions and9decimal mVfit bounds,computational enclosures without metrology/confidence meaning.',
        'new_measurements':0,'physical_RC_parameters_identified':False,'equilibrium_voltage_identified':False,'physical_validation':False,'limits':p['limits']}
    return result,tables,payloads
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--check',action='store_true'); args=parser.parse_args()
    result,tables,payloads=analyze(); payloads['positive-spectrum-analysis.json']=record.encoded(result)
    for name,raw in payloads.items():
        if args.check: assert (OUT/name).read_bytes()==raw
        else:
            with (OUT/name).open('xb') as f: f.write(raw)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'CSV_cells':result['CSV_cells'],'nested_comparisons':result['nested_pair_comparisons'],'additional_refusals':result['additional_refusals_beyond_shape']})
