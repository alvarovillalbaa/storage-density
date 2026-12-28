"""All recovered rests,orientations,budgets and registered quartet scales."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import io
import time
import intake
import kernel
import record

def run(p,pin):
    began=time.monotonic();traces,runs=intake.read(p);decide=record.engine(p);shapes=[];groups=[];screens=[];table=io.StringIO();table.write('run,orientation,stride,source_start,refutation_mask\n')
    for run in runs:
        times=run['times'];n=len(times);scale=run['scale'];budgets=[int(Q(e)*scale) for e in p['uniform_voltage_error_budgets_V']]
        for orientation in p['orientations']:
            z=[orientation*v for v in run['voltages']];fit=kernel.fit(times,z);shape_id=len(shapes)
            shape={'shape_id':shape_id,**{k:v for k,v in run.items() if k not in ['times','voltages','scale']},'orientation':orientation,**fit};shapes.append(shape)
            volts=[int(-v*scale) for v in z];local=[]
            for stride in p['source_index_strides']:
                g={'run_id':run['run_id'],'orientation':orientation,'source_index_stride':stride,'candidates':0,'clock_unavailable':0,'eligible':0,'refuted_by_budget':[0]*len(budgets),'first_refuted_source_start':[None]*len(budgets)}
                for start in range(max(0,n-3*stride)):
                    g['candidates']+=1;ix=[start+j*stride for j in range(4)];tt=[times[k] for k in ix]
                    if tt[0]+tt[2]!=2*tt[1] or tt[1]+tt[3]!=2*tt[2]:mask=-1;g['clock_unavailable']+=1
                    else:
                        g['eligible']+=1;answers=[decide(tuple(volts[k] for k in ix),e) for e in budgets]
                        if any(a and not b for a,b in zip(answers,answers[1:])):raise ValueError('nested exact local boxes')
                        mask=0
                        for j,answer in enumerate(answers):
                            if not answer:
                                mask|=1<<j;g['refuted_by_budget'][j]+=1
                                if g['first_refuted_source_start'][j] is None:g['first_refuted_source_start'][j]=run['first_source_index']+start
                    table.write(f"{run['run_id']},{orientation},{stride},{run['first_source_index']+start},{mask}\n")
                groups.append(g);local.append(g)
            for j,allowance in enumerate(p['uniform_voltage_error_budgets_V']):
                eligible=sum(g['eligible'] for g in local);refused=sum(g['refuted_by_budget'][j] for g in local);shape_refuted=Q(fit['minimum_uniform_error_V'])>Q(allowance)
                status='REFUTED_BY_GLOBAL_SHAPE' if shape_refuted else 'REFUTED_BY_LOCAL_SPECTRUM_CLOSURE' if refused else 'SHAPE_COMPATIBLE_SPECTRUM_UNRESOLVED' if eligible else 'NO_CLOCK_EXACT_QUARTETS'
                screens.append({'shape_id':shape_id,'run_id':run['run_id'],'orientation':orientation,'allowance_V':allowance,'minimum_uniform_shape_error_V':fit['minimum_uniform_error_V'],'shape_refuted':shape_refuted,'eligible_quartets':eligible,'local_refuted_quartets':refused,'local_spectrum_refuted':refused>0,'additional_to_shape':refused>0 and not shape_refuted,'status':status})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary phase cap')
    raw=table.getvalue().encode();compressed=record.compress(raw)
    counts={'source_rows':sum(t['source_rows'] for t in traces),'rest_runs':len(runs),'rest_samples':sum(t['rest_samples'] for t in traces),'shape_roles':len(shapes),'shape_sample_checks':sum(r['samples_checked'] for r in shapes),'lag_roles':len(groups),'quartet_candidates':sum(g['candidates'] for g in groups),'clock_unavailable_candidates':sum(g['clock_unavailable'] for g in groups),'eligible_quartets':sum(g['eligible'] for g in groups),'quartet_budget_decisions':sum(g['eligible'] for g in groups)*len(budgets),'screen_roles':len(screens),'screen_statuses':dict(sorted(Counter(r['status'] for r in screens).items())),'additional_spectrum_exclusions_beyond_shape':sum(r['additional_to_shape'] for r in screens),'refuted_quartets_by_budget':[sum(g['refuted_by_budget'][j] for g in groups) for j in range(len(budgets))]}
    result={'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'sources':p['sources'],'units':p['units'],'source_traces':traces,'shape_certificates':shapes,'quartet_groups':groups,'screens':screens,'table':{'path':'results/quartets.csv.gz','canonical_sha256':hashlib.sha256(raw).hexdigest(),'gzip_sha256':hashlib.sha256(compressed).hexdigest(),'canonical_bytes':len(raw),'gzip_bytes':len(compressed)},'counts':counts,'new_measurements':0,'physical_validation':False,'positive_spectrum_global_existence_established':False,'old_exact_local_engines_reused':True,'limits':p['limits']}
    return result,compressed

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('action',choices=['capture','replay']);c.add_argument('--freeze-sha256',required=True);c.add_argument('--study-sha256');a=c.parse_args();p=record.checked(a.freeze_sha256);d,t=run(p,a.freeze_sha256);path=record.STAGE/'results/study.json';tp=record.STAGE/'results/quartets.csv.gz'
    if a.action=='capture':
        record.write(path,d)
        with tp.open('xb') as f:f.write(t)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(d) or tp.read_bytes()!=t:raise ValueError('strict primary replay')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':d['counts']})
