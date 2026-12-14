"""Complete all-rate proof,weight,window and budget exports."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]
STAGE=OWNER/'successors/continuum-dual-v1'
OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE))
import record
FREEZE='d81bc9f544bf06b848f419841dd1eec1db29e28f3954eaf31385f2cd652eea59'
STUDY='15de920145a55609804789c828aea4ceb01ea969f80167c5396bad953f3b8454'
AUDIT='0bf28d39576c28fed74fcea9ac8c6dab133e9f31ceaf77a785f0311d7196fae7'


def shown(interval):
    lo,hi=map(F,interval);s=10**12
    def value(n):return ('-' if n<0 else '')+str(abs(n)//s)+'.'+str(abs(n)%s).zfill(12)
    return value((lo*s).__floor__()),value((hi*s).__ceil__())


def analyze():
    p=record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    d=record.load(STAGE/'results/study.json');a=record.load(STAGE/'results/audit.json');assert a['status']=='PASS' and a['study_sha256']==STUDY and a['counts']==d['counts']
    tape=record.read_covers(d['cover_binding'],p);assert sum(len(r['breakpoints_x'])-1 for r in tape)==d['counts']['continuous_rate_cover_leaves']
    proofs=[];weights=[]
    for r in d['proofs']:
        proofs.append({k:r[k] for k in ['fit_id','trace_id','window_id','dictionary_id','window_duration_h','sample_count','leaves','B_upper','nonnegative_max_lower','B_gap','status','repaired_dual_L1norm','all_rate_dual_objective_lower_V','old_dictionary_error_lower_V']})
        for kind,key in [('raw','raw_dual_weights'),('repaired','repaired_dual_weights')]:weights += [{'fit_id':r['fit_id'],'kind':kind,'window_source_index':i,'weight':q} for i,q in r[key]]
    windows=[]
    for r in d['windows']:
        low,high=shown(r['minimum_uniform_error_bounds_V']);shape=shown([r['accepted_shape_lower_V']]*2)[0]
        windows.append({'window_fit_id':r['window_fit_id'],'trace_id':r['trace_id'],'window_id':r['window_id'],'shape_lower_V':r['accepted_shape_lower_V'],
            'error_lower_V':r['minimum_uniform_error_bounds_V'][0],'error_upper_V':r['minimum_uniform_error_bounds_V'][1],'gap_V':r['gap_V'],
            'shape_lower_outward_V':shape,'error_lower_outward_V':low,'error_upper_outward_V':high,'lower_strictly_above_shape':r['lower_strictly_above_shape']})
    groups=[]
    for window in ['full_0_24h','tail_12_24h','tail_23_24h']:
        ids={r['window_fit_id'] for r in d['windows'] if r['window_id']==window}
        for b in p['uniform_error_budgets_V']:
            selected=[r for r in d['budget_screens'] if r['window_fit_id'] in ids and r['budget_V']==b];counts=Counter(r['status'] for r in selected)
            groups.append({'window_id':window,'budget_V':b,'roles':len(selected),**{s:counts[s] for s in ['REFUTED_ALL_POSITIVE_RATES','POSITIVE_SPECTRUM_WITNESS','UNRESOLVED_REALIZATION']}})
    tables={'continuum-dual-proofs.csv':proofs,'continuum-dual-weights.csv':weights,'continuum-dual-windows.csv':windows,
            'continuum-dual-budgets.csv':d['budget_screens'],'continuum-dual-groups.csv':groups}
    raw={}
    for name,rows in tables.items():
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);raw[name]=s.getvalue().encode()
    result={'status':'PASS','version':record.VERSION,'freeze_sha256':FREEZE,'study_sha256':STUDY,'audit_sha256':AUDIT,'counts':d['counts'],
        'groups':groups,'improved_windows':[r for r in windows if r['lower_strictly_above_shape']],
        'CSV_rows':{k:len(v) for k,v in tables.items()},'CSV_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},'cover_binding':d['cover_binding'],'limits':d['limits']}
    return result,tables,raw


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--check',action='store_true');a=cli.parse_args();result,tables,raw=analyze()
    for name,data in raw.items():
        if a.check:assert (OUT/name).read_bytes()==data
        else:
            with (OUT/name).open('xb') as f:f.write(data)
    path=OUT/'continuum-dual-analysis.json'
    if a.check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','CSV_rows':result['CSV_rows'],'counts':result['counts'],'groups':result['groups']})
