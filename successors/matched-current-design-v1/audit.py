"""Independent exact convolution,normal-equation ranks and complete-library audit."""
import argparse
from decimal import Context,Decimal as D,localcontext
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import time
import common

CONTEXT=Context(prec=80)

def need(value,message):
    if not value:raise AssertionError(message)

def columns(pattern,a):
    a=Q(a);bits=list(map(int,pattern));target=[];background=[[],[],[],[]]
    for k in range(1,13):
        target.append(2*(1-a)*sum((a**(k-1-j)*bits[j] for j in range(k)),Q(0)))
        z=Q(sum(bits[:k]),6)
        for col,v in zip(background,(z,z*z,Q(bits[k-1]),1-a**k),strict=True):col.append(v)
    return target,background

def inner(a,b):return sum((Q(x)*Q(y) for x,y in zip(a,b,strict=True)),Q(0))

def normal_profile(target,cols):
    if not target or any(len(c)!=len(target) for c in cols):raise ValueError('complete common data rows required')
    n=len(cols);rhs=[inner(c,target) for c in cols]
    matrix=[[inner(a,b) for b in cols]+[v] for a,v in zip(cols,rhs,strict=True)]
    pivots=[];r=0
    for col in range(n):
        pivot=next((i for i in range(r,n) if matrix[i][col]),None)
        if pivot is None:continue
        matrix[r],matrix[pivot]=matrix[pivot],matrix[r];scale=matrix[r][col]
        matrix[r]=[v/scale for v in matrix[r]]
        for i in range(n):
            if i!=r and matrix[i][col]:
                scale=matrix[i][col];matrix[i]=[v-scale*w for v,w in zip(matrix[i],matrix[r],strict=True)]
        pivots.append(col);r+=1
    need(all(not any(row[:-1]) and row[-1]==0 for row in matrix[r:]),'consistent exact normal equations')
    solution=[Q(0)]*n
    for i,col in enumerate(pivots):solution[col]=matrix[i][-1]
    residual=inner(target,target)-inner(rhs,solution)
    need(residual>=0,'nonnegative Schur residual')
    return residual/len(target),len(pivots)

def inspect(settings,report):
    need(report['status']=='PASS' and report['version']==common.VERSION and report['freeze_sha256']==common.sha(common.HERE/'freeze.json'),'capture binding')
    retentions=list(map(Q,settings['retentions_exact']))
    need(report['retentions']==retentions and len(retentions)==4,'four registered retention cards')
    patterns=[''.join(bits) for bits in product('01',repeat=12) if bits.count('1')==6]
    need(len(patterns)==924 and [r['pattern'] for r in report['rows']]==patterns,'complete lexicographic design library')
    need(report['matched_resources']=={'horizon_s':600,'peak_current_A':2,'charge_As':600,'current_squared_integral_A2s':1200,'scored_samples':12},'matched resource card')
    profiles=resource_checks=rank_deficient=decimal_comparisons=0;rank_counts={};began=time.monotonic()
    for row,pattern in zip(report['rows'],patterns,strict=True):
        if time.monotonic()-began>300:raise TimeoutError('audit300s budget')
        currents=[2*int(b) for b in pattern]
        need(sum(currents)*50==600 and sum(i*i for i in currents)*50==1200 and max(currents)==2,'per-pattern resource equality');resource_checks+=3
        need(all(len(row[k])==4 for k in ('gain_known_initial_A2','gain_free_initial_A2','nuisance_rank_known','nuisance_rank_free')),'four complete card results')
        for j,a in enumerate(retentions):
            target,cols=columns(pattern,a)
            known,known_rank=normal_profile(target,cols[:3]);free,free_rank=normal_profile(target,cols)
            need((row['gain_known_initial_A2'][j],row['nuisance_rank_known'][j])==(known,known_rank),'known-initial exact score/rank')
            need((row['gain_free_initial_A2'][j],row['nuisance_rank_free'][j])==(free,free_rank),'free-initial exact score/rank')
            need(0<=free<=known,'nuisance subset inequality');profiles+=2
            for name,rank,expected_rank in [('known_initial',known_rank,3),('free_initial',free_rank,4)]:
                rank_counts[name+':'+str(rank)]=rank_counts.get(name+':'+str(rank),0)+1
                rank_deficient+=rank<expected_rank
            with localcontext(CONTEXT):
                dec=lambda x:D(x.numerator)/D(x.denominator)
                need(dec(known)>=dec(free)>=0,'Decimal80 score-order readback');decimal_comparisons+=2
        need(row['worst_gain_known_initial_A2']==min(row['gain_known_initial_A2']) and row['worst_gain_free_initial_A2']==min(row['gain_free_initial_A2']),'finite-card minima')
    optima={};inequalities=0
    for name in ('known_initial','free_initial'):
        key='worst_gain_'+name+'_A2';best=max(r[key] for r in report['rows']);ties=[r['pattern'] for r in report['rows'] if r[key]==best]
        need(report['optima'][name]=={'gain_A2':best,'all_maximizing_patterns':ties},'global optimum and all exact ties')
        need(all(r[key]<=best for r in report['rows']),'all-library maximin bound');inequalities+=len(patterns)
        optima[name]={'gain_A2':best,'all_maximizing_patterns':ties}
    by={r['pattern']:r for r in report['rows']}
    need(report['references']=={name:by[p] for name,p in settings['reference_patterns'].items()},'all prespecified comparisons')
    counts={'designs':924,'retentions':4,'gain_profiles':profiles,
            'zero_worst_known_initial':sum(r['worst_gain_known_initial_A2']==0 for r in report['rows']),
            'zero_worst_free_initial':sum(r['worst_gain_free_initial_A2']==0 for r in report['rows'])}
    need(report['counts']==counts,'complete capture counts')
    return {'counts':{**counts,'resource_equalities':resource_checks,'global_maximin_inequalities':inequalities,
                      'rank_deficient_profiles':rank_deficient,'Decimal80_order_comparisons':decimal_comparisons},
            'rank_counts':rank_counts,'optima':optima,'new_measurements':0,'physical_validation':False,
            'no_observed_voltage_or_new_cell_data_used':True,'operating_authority':'none'}

def independent_process():
    forbidden={common.HERE/'design.py',common.HERE/'study.py'}
    for module in list(sys.modules.values()):
        name=getattr(module,'__file__',None)
        if name and Path(name).resolve() in forbidden:raise AssertionError('audit imported primary code')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('audit','audit-replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);independent_process();target=common.HERE/'results/audit.json'
    try:
        need(common.sha(common.HERE/'results/study.json')==args.study_sha256,'external study mismatch')
        result=inspect(settings,common.load(common.HERE/'results/study.json'))
        result.update({'version':common.VERSION,'status':'PASS','freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256,
                       'primary_modules_imported':False,'shared_written_model_and_projection_objective':True})
        independent_process()
        if args.mode=='audit':common.write(target,result)
        else:
            need(common.sha(target)==args.audit_sha256,'external audit mismatch');need(target.read_bytes()==common.encoded(result),'exact audit replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'counts':result['counts']})
    except Exception as exc:
        p=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not p.exists():common.write(p,{'status':'FAIL','type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
