"""Independent hex parsing,whole-point primal/dual checks and local exact audit."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import hashlib
from math import lcm
import re
import time
import record

def require(ok,message):
    if not ok:raise ValueError(message)

def hex_rational(token):
    require(bool(re.fullmatch(r'-?0x[0-9a-f]+\.[0-9a-f]+p[+-][0-9]+',token)),'canonical finite hex syntax')
    sign=-1 if token.startswith('-') else 1;mantissa,exponent=token.lstrip('-')[2:].split('p');whole,part=mantissa.split('.');numerator=sign*int(whole+part,16);shift=int(exponent)-4*len(part)
    return Q(numerator*(2**shift),1) if shift>=0 else Q(numerator,2**(-shift))

def read_source(p):
    source=record.OWNER/p['sources']['source_table']['path'];raw=gzip.decompress(source.read_bytes());require(len(raw)<=33554432,'source table cap')
    producer=record.load(record.OWNER/p['sources']['producer']['path']);require(hashlib.sha256(raw).hexdigest()==producer['source_hex_CSV_sha256'],'producer source digest')
    table={label:[] for label in p['source_labels_minutes']};reader=csv.DictReader(raw.decode().splitlines());require(reader.fieldnames==['rest_label_minutes','source_row','time_s_hex','current_A_hex','voltage_V_hex'],'source columns')
    for r in reader:
        label=int(r['rest_label_minutes']);rows=table[label];require(int(r['source_row'])==len(rows),'source row ordinal');rows.append(tuple(hex_rational(r[n]) for n in reader.fieldnames[2:]))
    traces=[];runs=[]
    for label,expected in zip(p['source_labels_minutes'],p['expected_rows'],strict=True):
        rows=table[label];require(len(rows)==expected and all(a[0]<b[0] for a,b in zip(rows,rows[1:])),'complete source clock')
        denominator=max(r[2].denominator for r in rows);scale=lcm(denominator,10000);require(all(scale%r[2].denominator==0 for r in rows),'exact binary source normalization')
        rest=[i for i,r in enumerate(rows) if -Q(1,100)<=r[1]<=Q(1,100)];intervals=[]
        for i in rest:
            if not intervals or i!=intervals[-1][1]+1:intervals.append([i,i])
            else:intervals[-1][1]=i
        old=[w for w in producer['windows'] if w['rest_label_minutes']==label and w['requested_after_first_rest_s']==0]
        require(intervals==[[w['first_rest_index'],w['last_rest_index']] for w in old] and len(intervals)==p['expected_rest_runs_per_trace'],'producer complete rest identity')
        traces.append({'rest_label_minutes':label,'source_rows':len(rows),'rest_runs':len(intervals),'rest_samples':len(rest),'nonrest_samples':len(rows)-len(rest),'nonzero_recorded_rest_current_samples':sum(rows[i][1]!=0 for i in rest),'maximum_absolute_recorded_rest_current_A':str(max(abs(rows[i][1]) for i in rest)),'integer_voltage_scale_per_V':scale})
        for a,b in intervals:
            require(b>a,'two source rest samples');runs.append({'run_id':len(runs),'rest_label_minutes':label,'first_source_index':a,'last_source_index':b,'times':[r[0] for r in rows[a:b+1]],'voltages':[r[2] for r in rows[a:b+1]],'scale':scale})
    require(sum(t['source_rows'] for t in traces)==p['source_rows'],'source row denominator')
    return traces,runs

def verify_shape(times,values,c):
    eta=Q(c['minimum_uniform_error_V']);knots=c['majorant_source_knots'];peak=c['constant_tail_start_index'];n=len(times)
    require(eta>=0 and c['samples_checked']==n and c['shape_class_optimum_certified'] and not c['positive_spectrum_existence_established'],'shape domains/claims')
    require(type(peak)==int and peak==max(range(n),key=lambda i:values[i]) and knots and knots[0]==0 and knots[-1]==peak and all(type(i)==int and 0<=i<n for i in knots) and all(a<b for a,b in zip(knots,knots[1:])),'source knot identity')
    slopes=[(values[b]-values[a])/(times[b]-times[a]) for a,b in zip(knots,knots[1:])]
    require(all(s>=0 for s in slopes) and all(a>=b for a,b in zip(slopes,slopes[1:])),'primal concavity/monotonicity')
    segment=0
    for i,t in enumerate(times):
        if i>=peak:h=values[peak]
        else:
            while i>knots[segment+1]:segment+=1
            a,b=knots[segment:segment+2];h=(values[a]*(times[b]-t)+values[b]*(t-times[a]))/(times[b]-times[a])
        require(values[i]<=h<=values[i]+2*eta,'whole-point primal allowance:'+str(i))
    w=c['critical_dual_witness'];j=w['target_index'];require(type(j)==int and 0<=j<n,'dual target')
    if w['kind']=='MONOTONE':
        a=w['support_index'];require(set(w)=={'kind','support_index','target_index'} and type(a)==int and 0<=a<=j,'monotone dual order');gap=values[a]-values[j]
    else:
        require(w['kind']=='CONCAVE_CHORD' and set(w)=={'kind','left_index','right_index','target_index','left_weight','right_weight'},'chord dual fields')
        a,b=w['left_index'],w['right_index'];left,right=Q(w['left_weight']),Q(w['right_weight']);require(0<=a<=j<=b<n and a<b and left>=0 and right>=0 and left+right==1 and left*times[a]+right*times[b]==times[j],'dual convex weights');gap=left*values[a]+right*values[b]-values[j]
    require(gap==2*eta,'exact primal/dual optimum')

def verify(d,raw,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);traces,runs=read_source(p);decide=record.engine(p,audit=True)
    require(d['source_traces']==traces and len(d['shape_certificates'])==len(runs)*len(p['orientations']),'complete source/shape cohort')
    lines=iter(raw.decode().splitlines());require(next(lines)=='run,orientation,stride,source_start,refutation_mask','candidate tape header');groups=[];screens=[];shape_id=0
    for run in runs:
        times=run['times'];n=len(times);scale=run['scale'];budgets=[Q(e)*scale for e in p['uniform_voltage_error_budgets_V']];require(all(e.denominator==1 for e in budgets),'integer audit allowances');budgets=list(map(int,budgets))
        for orientation in p['orientations']:
            z=[orientation*v for v in run['voltages']];card=d['shape_certificates'][shape_id]
            meta={'shape_id':shape_id,**{k:v for k,v in run.items() if k not in ['times','voltages','scale']},'orientation':orientation}
            fields={'minimum_uniform_error_V','majorant_source_knots','constant_tail_start_index','critical_dual_witness','samples_checked','shape_class_optimum_certified','positive_spectrum_existence_established'}
            require(set(card)==set(meta)|fields and all(card[k]==v for k,v in meta.items()),'complete shape identity');verify_shape(times,z,card)
            volts=[int(-v*scale) for v in z];local=[]
            for stride in p['source_index_strides']:
                g={'run_id':run['run_id'],'orientation':orientation,'source_index_stride':stride,'candidates':0,'clock_unavailable':0,'eligible':0,'refuted_by_budget':[0]*len(budgets),'first_refuted_source_start':[None]*len(budgets)}
                for local_start in range(max(0,n-3*stride)):
                    g['candidates']+=1;ix=tuple(local_start+j*stride for j in range(4));dt=[times[ix[j+1]]-times[ix[j]] for j in range(3)];source_start=run['first_source_index']+local_start
                    if dt[0]!=dt[1] or dt[1]!=dt[2]:mask=-1;g['clock_unavailable']+=1
                    else:
                        g['eligible']+=1;answers=[decide(tuple(volts[i] for i in ix),e) for e in budgets];require(all(not answers[j] or answers[j+1] for j in range(len(answers)-1)),'nested local boxes');mask=0
                        for j,ok in enumerate(answers):
                            if not ok:
                                mask+=2**j;g['refuted_by_budget'][j]+=1
                                if g['first_refuted_source_start'][j] is None:g['first_refuted_source_start'][j]=source_start
                    require(next(lines,None)==f"{run['run_id']},{orientation},{stride},{source_start},{mask}",'exact candidate mask/source clock:'+str(source_start))
                groups.append(g);local.append(g)
            for j,allowance in enumerate(p['uniform_voltage_error_budgets_V']):
                eligible=sum(g['eligible'] for g in local);refused=sum(g['refuted_by_budget'][j] for g in local);shape_refused=Q(card['minimum_uniform_error_V'])>Q(allowance)
                status='REFUTED_BY_GLOBAL_SHAPE' if shape_refused else 'REFUTED_BY_LOCAL_SPECTRUM_CLOSURE' if refused else 'SHAPE_COMPATIBLE_SPECTRUM_UNRESOLVED' if eligible else 'NO_CLOCK_EXACT_QUARTETS'
                screens.append({'shape_id':shape_id,'run_id':run['run_id'],'orientation':orientation,'allowance_V':allowance,'minimum_uniform_shape_error_V':card['minimum_uniform_error_V'],'shape_refuted':shape_refused,'eligible_quartets':eligible,'local_refuted_quartets':refused,'local_spectrum_refuted':refused>0,'additional_to_shape':refused>0 and not shape_refused,'status':status})
            shape_id+=1
        require(time.monotonic()-began<=p['phase_wall_seconds'],'audit phase cap')
    require(next(lines,None) is None,'extra candidate rows')
    counts={'source_rows':sum(t['source_rows'] for t in traces),'rest_runs':len(runs),'rest_samples':sum(t['rest_samples'] for t in traces),'shape_roles':shape_id,'shape_sample_checks':sum(r['samples_checked'] for r in d['shape_certificates']),'lag_roles':len(groups),'quartet_candidates':sum(g['candidates'] for g in groups),'clock_unavailable_candidates':sum(g['clock_unavailable'] for g in groups),'eligible_quartets':sum(g['eligible'] for g in groups),'quartet_budget_decisions':sum(g['eligible'] for g in groups)*len(budgets),'screen_roles':len(screens),'screen_statuses':dict(sorted(Counter(r['status'] for r in screens).items())),'additional_spectrum_exclusions_beyond_shape':sum(r['additional_to_shape'] for r in screens),'refuted_quartets_by_budget':[sum(g['refuted_by_budget'][j] for g in groups) for j in range(len(budgets))]}
    compressed=record.compress(raw);expected={'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'sources':p['sources'],'units':p['units'],'source_traces':traces,'shape_certificates':d['shape_certificates'],'quartet_groups':groups,'screens':screens,'table':{'path':'results/quartets.csv.gz','canonical_sha256':hashlib.sha256(raw).hexdigest(),'gzip_sha256':hashlib.sha256(compressed).hexdigest(),'canonical_bytes':len(raw),'gzip_bytes':len(compressed)},'counts':counts,'new_measurements':0,'physical_validation':False,'positive_spectrum_global_existence_established':False,'old_exact_local_engines_reused':True,'limits':p['limits']}
    require(d==expected,'complete report/source/role/count/limit readback')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,'independently_parsed_source_numeric_cells':3*p['source_rows'],'whole_point_shape_primal_checks':counts['shape_sample_checks'],'exact_shape_dual_equalities':shape_id,'every_candidate_mask_rebuilt':counts['quartet_candidates'],'source_hex_parser_and_shape_hull_shared':False,'inherited_distinct_local_closure_engines_reused':True,'primary_imported':False,'formal_proof_checker':False,'physical_validation':False,'new_measurements':0}

if __name__=='__main__':
    c=argparse.ArgumentParser();c.add_argument('action',choices=['capture','replay']);c.add_argument('--freeze-sha256',required=True);c.add_argument('--study-sha256',required=True);c.add_argument('--audit-sha256');a=c.parse_args();path=record.STAGE/'results/audit.json';sp=record.STAGE/'results/study.json';require(record.sha(sp)==a.study_sha256,'external study pin');d=verify(record.load(sp),record.tape(record.STAGE/'results/quartets.csv.gz'),a.freeze_sha256,a.study_sha256)
    if a.action=='capture':record.write(path,d)
    else:require(record.sha(path)==a.audit_sha256 and path.read_bytes()==record.encoded(d),'strict audit replay')
    print({'status':'PASS','audit_sha256':record.sha(path),'counts':d['counts']})
