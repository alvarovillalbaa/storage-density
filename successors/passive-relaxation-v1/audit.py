"""Independent decimal intake, primal/dual optimality and alternating-exp audit."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from itertools import product
import re
import record


def source():
    parent=record.source_pins();old={t['id']:t for t in parent['traces']};inp=record.load(record.PARENT/'inputs.json');traces=[]
    for spec in inp['files']:
        lines=(record.PARENT/spec['path']).read_text().splitlines();header=lines[0].split(',');rows=[r.split(',') for r in lines[1:]]
        assert header[0]=='Timestamp [h]' and len(rows)==1441 and all(len(r)==len(header) for r in rows)
        parsed=[[F(Decimal(v)) for v in r] for r in rows];times=[r[0] for r in parsed]
        assert times[0]==0 and times[-1]==24 and all(a<b for a,b in zip(times,times[1:]))
        socs=[]
        for j,column in enumerate(header[1:],1):
            match=re.fullmatch(re.escape(spec['battery'])+r'_OCV_V_([0-9]+)-SOC',column);assert match;soc=int(match.group(1));socs.append(soc)
            volts=[r[j] for r in parsed];name=spec['id']+':SOC:'+str(soc);h=record.digest(list(zip(times,volts)));assert h==old[name]['canonical_time_voltage_sha256']
            traces.append({'id':name,'file_id':spec['id'],'battery':spec['battery'],'conditioning':spec['conditioning'],'SOC_nominal_percent':soc,
                'source_column':column,'source_sha256':record.sha(record.PARENT/spec['path']),'canonical_time_voltage_sha256':h,'times':times,'voltages':volts})
        assert sorted(socs)==sorted(spec['SOC_nominal_percent'])
    assert len(traces)==18 and {r['id'] for r in traces}==set(old)
    return traces


def primal_dual(fit,times,values):
    eta=F(fit['minimum_uniform_error_V']);knots=fit['minorant_source_knots'];n=len(times)
    assert eta>=0 and knots and knots[0]==0 and all(type(i) is int and 0<=i<n for i in knots) and knots==sorted(set(knots))
    certificate=[];slopes=[]
    for i,t in enumerate(times):
        before=[k for k in knots if k<=i];a=before[-1];after=[k for k in knots if k>i]
        if not after:v=values[a]
        else:
            b=after[0];v=values[a]+(values[b]-values[a])*(t-times[a])/(times[b]-times[a])
        assert v<=values[i];certificate.append(v+eta);assert abs(v+eta-values[i])<=eta
    for a,b,x,y in zip(times,times[1:],certificate,certificate[1:]):slopes.append((y-x)/(b-a))
    assert all(s<=0 for s in slopes) and all(a<=b for a,b in zip(slopes,slopes[1:]))
    assert record.digest(list(zip(times,certificate)))==fit['fitted_oriented_curve_sha256']
    w=fit['critical_dual_witness'];j=w['target_index'];assert type(j) is int and 0<=j<n
    if w['kind']=='MONOTONE':
        assert set(w)=={'kind','source_index','target_index'};a=w['source_index'];assert type(a) is int and 0<=a<=j;bound=values[a]
    else:
        assert w['kind']=='CONVEX_CHORD' and set(w)=={'kind','left_index','right_index','target_index','left_weight','right_weight'}
        a,b=w['left_index'],w['right_index'];alpha,beta=F(w['left_weight']),F(w['right_weight'])
        assert type(a) is type(b) is int and 0<=a<=j<=b<n and a<b and min(alpha,beta)>=0 and alpha+beta==1
        assert alpha*times[a]+beta*times[b]==times[j];bound=alpha*values[a]+beta*values[b]
    assert values[j]-bound==2*eta and max(abs(v-y) for v,y in zip(certificate,values,strict=True))==eta
    assert fit['samples_checked']==n and fit['shape_class_optimum_certified'] is True and fit['passive_RC_existence_established'] is False
    assert set(fit)=={'minimum_uniform_error_V','minorant_source_knots','critical_dual_witness','fitted_oriented_curve_sha256','samples_checked','shape_class_optimum_certified','passive_RC_existence_established',
        'fit_id','trace_id','window_id','first_source_index','last_source_index','orientation'}
    return n,len(slopes),len(slopes)-1


def slow_control(actual,c,epsilon,T):
    c,e,T=map(F,[c,epsilon,T]);tau=c*T/e;x=T/tau;term=F(1);upper=term
    for k in range(1,81):term*=-x/k;upper+=term
    lower=upper-term*x/81;assert 0<lower<upper<1
    tight=[c*(1-upper),c*(1-lower)];lo,hi=map(F,actual['supremum_curve_difference_V']);assert 0<lo<=tight[0]<=tight[1]<=hi<=e
    expected={'amplitude_V':c,'allowance_V':e,'horizon_h':T,'tau_h':tau,'initial_curve_difference_V':F(0),'asymptote_shift_oriented_V':-c,
        'within_allowance':True,'conditional_on_initial_passive_curve':True,'source_trace_fit_claimed':False}
    assert {k:v for k,v in actual.items() if k!='supremum_curve_difference_V'}==record.pack(expected)


def verify(study,pin):
    record.checked(pin);inp=record.load(record.HERE/'inputs.json');traces=source();fits=study['window_fits'];assert len(fits)==54
    metadata=[];screens=[];points=slopes=convex=0;cursor=0
    for t in traces:
        metadata.append({k:v for k,v in t.items() if k not in ['times','voltages']});sign=1 if t['conditioning']=='charge' else -1
        for w in inp['windows']:
            first=w['first_source_index'];times=t['times'][first:];values=[sign*v for v in t['voltages'][first:]];r=fits[cursor];cursor+=1
            assert (r['fit_id'],r['trace_id'],r['window_id'],r['first_source_index'],r['last_source_index'],r['orientation'])==(t['id']+':'+w['id'],t['id'],w['id'],first,1440,sign)
            a,b,c=primal_dual(r,times,values);points+=a;slopes+=b;convex+=c
            for allowance in inp['uniform_error_budgets_V']:
                eta=F(r['minimum_uniform_error_V']);screens.append({'fit_id':r['fit_id'],'allowance_V':F(allowance),'minimum_uniform_error_V':eta,
                    'status':'SHAPE_COMPATIBLE_ONLY' if eta<=F(allowance) else 'POSITIVE_RC_SHAPE_REFUTED_FOR_BUDGET'})
    slow=study['hidden_slow_modes'];assert len(slow)==27
    for actual,args in zip(slow,product(inp['hidden_mode_amplitudes_V'],inp['hidden_mode_tolerances_V'],inp['hidden_mode_horizons_h']),strict=True):slow_control(actual,*args)
    counts={'source_files':4,'source_acquired_blobs':7,'source_traces':18,'unique_source_voltage_samples':25938,'source_window_fits':54,'window_sample_checks':points,
        'budget_screens':162,'screen_statuses':dict(Counter(r['status'] for r in screens)),'hidden_slow_mode_controls':27}
    expected={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'parent_study_sha256':record.sha(record.PARENT/'results/study.json'),'parent_audit_sha256':record.sha(record.PARENT/'results/audit.json'),'counts':counts,
        'source_traces':metadata,'budget_screens':screens,'budgets_are_authored':True,'new_measurements':0,'new_source_bodies':0,'passive_RC_existence_established':False,
        'equilibrium_voltage_identified':False,'physical_noise_or_model_error_identified':False,'physical_validation':False,'energy_or_pack_performance_established':False,'operating_authority':'none'}
    assert {k:v for k,v in study.items() if k not in ['window_fits','hidden_slow_modes']}==record.pack(expected)
    assert (points,slopes,convex)==(40014,39960,39906)
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'independent_raw_decimal_samples':25938,'primal_sample_bounds_checked':points,'nonpositive_slope_checks':slopes,'convex_slope_comparisons':convex,
        'optimality_dual_witnesses':54,'alternating_series_slow_controls':27,'primary_model_study_or_hull_algorithm_imported':False,
        'shared_pins_serialization_written_theorem_and_model_assumption':True,'formal_proof_assistant':False,'passive_RC_existence_established':False,'physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
