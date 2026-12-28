"""Complete zero-gradient/finite-width tables, including the accepted audit route."""
import argparse
import csv
import importlib.util
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/zero-gradient-v1'; OUT=OWNER/'docs/results/2026/11-20'
CORRECTION=STAGE/'audit-correction-v1.0.1'; sys.path.insert(0,str(STAGE))
import record
FREEZE='6d1d6a46f2cce7df0b17c7931073691a655823fae6c4b6d6a8d39f1366057c72'
CORRECTION_FREEZE='a6ac944a124e2cb62d987dd533c1d8613d857a77c8859f6bf18567f561c46d63'
spec=importlib.util.spec_from_file_location('_zero_corrected',CORRECTION/'corrected_audit.py')
corrected=importlib.util.module_from_spec(spec); spec.loader.exec_module(corrected)


def analyze():
    protocol=corrected.checked(CORRECTION_FREEZE); report=record.load(STAGE/'results/study.json')
    counts=corrected.verifier()(report,protocol,FREEZE); accepted=record.load(CORRECTION/'results/audit.json')
    assert accepted['study_sha256']==record.sha(STAGE/'results/study.json') and accepted['status']=='PASS'
    assert all(accepted[k]==v for k,v in counts.items())
    assert record.load(STAGE/'results/audit.json')['status']=='FAIL'
    tables={'zero-gradient-views.csv':[],'zero-gradient-recovery.csv':[],
        'zero-gradient-boundaries.csv':[],'zero-gradient-critical.csv':[]}
    for r in report['views']:
        tables['zero-gradient-views.csv'].append({k:r[k] for k in ['view_id','w','mean','curvature','H1_attainment','measurable_attainment','local_uniform_status']}|{
            'infimum_lower':r['infimum_interval'][0],'infimum_upper':r['infimum_interval'][1],
            'width_cap_lower':r.get('width_cap_lower',''),'recovery_coefficient_upper':r.get('recovery_coefficient_upper','')})
    for r in report['recovery_curves']:
        tables['zero-gradient-recovery.csv'].append({k:r[k] for k in ['curve_id','view_id','width_step','width','b']}|{
            'low_plateau_lower':r['low_plateau_length_interval'][0],'low_plateau_upper':r['low_plateau_length_interval'][1],
            'high_plateau_lower':r['high_plateau_length_interval'][0],'high_plateau_upper':r['high_plateau_length_interval'][1]}|{
            k:r[k] for k in ['inventory_residual','energy_excess_above_bulk_infimum_upper','status','stationary_profile']})
    for r in report['spinodal_boundaries']:
        tables['zero-gradient-boundaries.csv'].append({'w':r['w'],'side':r['side'],'mean_lower':r['mean_interval'][0],
            'mean_upper':r['mean_interval'][1],'second_mode_sign':r['second_mode_sign'],
            'cubic_lower':r['cubic_energy_coefficient_interval'][0],'cubic_upper':r['cubic_energy_coefficient_interval'][1],
            'H1_local_uniform_status':r['H1_local_uniform_status']})
    for r in report['critical_curves']:
        tables['zero-gradient-critical.csv'].append({'amplitude':r['amplitude'],'energy_lower':r['energy_interval'][0],
            'energy_upper':r['energy_interval'][1],'quartic_lower_bound':r['quartic_lower_bound']})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','counts':report['counts'],'audit_counts':counts,
        'pins':{'freeze':FREEZE,'correction_freeze':CORRECTION_FREEZE,'study':record.sha(STAGE/'results/study.json'),
            'accepted_audit':record.sha(CORRECTION/'results/audit.json'),'failed_audit':record.sha(STAGE/'results/audit.json')},
        'CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(sum(len(r) for r in v) for v in tables.values()),
        'new_measurements':0,'physical_validation':False,'old_source_states_changed':False,
        'exact_critical_quartic_coefficient':'4/3','positive_b_global_phase_map_solved':False}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--check',action='store_true'); a=p.parse_args()
    result,tables,payloads=analyze(); outputs={OUT/n:v for n,v in payloads.items()}|{OUT/'zero-gradient-analysis.json':record.encoded(result)}
    for path,raw in outputs.items():
        if a.check: assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream: stream.write(raw)
    for name,rows in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')))
        assert actual==[{k:str(v) for k,v in r.items()} for r in rows]
    print({'status':'PASS','counts':result['counts'],'CSV_rows':result['CSV_rows'],'CSV_cells':result['CSV_cells']})
