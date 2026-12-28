"""Exact study readback and a clearly postcapture explanation of the zero score."""
import argparse
import csv
from decimal import Context,Decimal as D,localcontext
import hashlib
import io
import math
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/matched-current-design-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
PINS={'freeze.json':'c567104bcdf23636aecc78d4c01ca3834ff42a9b03b2f9895f21a4fac40d0ffd',
      'results/study.json':'6904906b1a4b0ae5af62df08eadf05e7cbe63e1778f6f38dba46d605555571f3',
      'results/audit.json':'3916be9392c794d988b8df0e65252458e55f514fa67a7d476f04ebb30f48d18d'}

def alias_explanation(retentions):
    import audit
    # For bits alternating high-first, b_k=1-b_(k-1),b0=0. The recurrence
    # residual has b_k coefficient (1+a)C-A(1-a) and constant D(1-a)-aC.
    # C=A(1-a)/(1+a),D=A*a/(1+a) make both polynomial numerators zero.
    def multiply(p,q):
        out=[common.Q(0)]*(len(p)+len(q)-1)
        for i,a in enumerate(p):
            for j,b in enumerate(q):out[i+j]+=a*b
        return out
    c=[common.Q(2),common.Q(-2)];d=[common.Q(0),common.Q(2)];den=[common.Q(1),common.Q(1)]
    first=[x-y for x,y in zip(multiply(den,c),multiply(c,den),strict=True)]
    second=[x-y for x,y in zip(multiply(d,[common.Q(1),common.Q(-1)]),multiply([common.Q(0),common.Q(1)],c),strict=True)]
    assert first==second==[0,0,0]
    witnesses=[]
    for a in retentions:
        target,cols=audit.columns('101010101010',a);cval=2*(1-a)/(1+a);dval=2*a/(1+a)
        assert all(y==cval*i+dval*g for y,i,g in zip(target,cols[2],cols[3],strict=True))
        witnesses.append({'retention':a,'I_over_2_coefficient_A':cval,'initial_gain_coefficient_A':dval,'sample_equalities':12})
    return {'analysis_timing':'Postcapture explanatory algebra;not a new preregistered test or observation.',
            'pattern':'101010101010','scope':'Zero initial feature,pre-input current0anchor,slot-end left-limit sampling,free R0 and initial polarization;any0<a<1.',
            'identity':'x_k=2*(1-a)/(1+a)*bit_k+2*a/(1+a)*(1-a^k)',
            'recurrence_numerator_coefficients':[first,second],'zero_base_case':True,'card_witnesses':witnesses}

def analyze():
    for n,h in PINS.items():assert common.sha(STAGE/n)==h,n
    common.checked(PINS['freeze.json']);report=common.load(STAGE/'results/study.json');audit=common.load(STAGE/'results/audit.json')
    assert report['status']==audit['status']=='PASS' and audit['study_sha256']==PINS['results/study.json']
    rows=[]
    for row in report['rows']:
        item={'pattern':row['pattern'],'worst_known_initial_A2_exact':row['worst_gain_known_initial_A2'],'worst_free_initial_A2_exact':row['worst_gain_free_initial_A2']}
        for card in ('known_initial','free_initial'):
            for a,gain in zip(report['retentions'],row['gain_'+card+'_A2'],strict=True):item[card+'_a_'+str(a)+'_A2_exact']=gain
        item['worst_free_retentions_exact']=';'.join(str(a) for a,g in zip(report['retentions'],row['gain_free_initial_A2'],strict=True) if g==row['worst_gain_free_initial_A2'])
        rows.append(item)
    by={r['pattern']:r for r in report['rows']};chosen=[];best=report['optima']['free_initial']['gain_A2']
    roles=[('free_initial_optimum',p) for p in report['optima']['free_initial']['all_maximizing_patterns']]
    roles += [('known_initial_optimum',p) for p in report['optima']['known_initial']['all_maximizing_patterns']]
    roles += [(name,r['pattern']) for name,r in report['references'].items()]
    for role,pattern in roles:
        r=by[pattern];known=r['worst_gain_known_initial_A2'];free=r['worst_gain_free_initial_A2'];ratio=best/free if free else None
        with localcontext(Context(prec=80)):
            root=None if ratio is None else format((D(ratio.numerator)/D(ratio.denominator)).sqrt(),'.6f')
        chosen.append({'role':role,'pattern':pattern,'worst_known_initial_A2_exact':known,'worst_free_initial_A2_exact':free,
                       'known_initial_A2_rounded12sig':format(float(known),'.12g'),'free_initial_A2_rounded12sig':format(float(free),'.12g'),
                       'best_free_squared_gain_ratio_exact':ratio,'best_free_RMS_gain_ratio_rounded6':root})
    payloads={}
    for name,data in [('input-design-all-patterns.csv',rows),('input-design-comparisons.csv',chosen)]:
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data)
        payloads[name]=stream.getvalue().encode()
    zero=[r['pattern'] for r in report['rows'] if r['worst_gain_free_initial_A2']==0]
    result={'version':common.VERSION,'status':'PASS','pins':PINS,'counts':audit['counts'],'optima':report['optima'],
            'comparisons':chosen,'zero_free_worst_patterns':zero,'zero_free_gain_profiles':sum(g==0 for r in report['rows'] for g in r['gain_free_initial_A2']),
            'retentions':[{'a_exact':a,'equivalent_tau_s_rounded6':format(-50/math.log(float(a)),'.6f')} for a in report['retentions']],
            'postcapture_alias_explanation':alias_explanation(report['retentions']),
            'CSV':{n:{'sha256':hashlib.sha256(raw).hexdigest(),'rows':len(rows) if 'all-patterns' in n else len(chosen)} for n,raw in payloads.items()},
            'new_measurements':0,'physical_validation':False,'noise_model_or_confidence_interval':False,'operating_authority':'none'}
    return result,rows,chosen,payloads

def main(check):
    result,_,_,payloads=analyze();payloads['input-design-analysis.json']=common.encoded(result)
    for name,raw in payloads.items():
        p=OUT/name
        if check:assert p.read_bytes()==raw,name
        else:
            with p.open('xb') as f:f.write(raw)
    print({'status':'PASS','designs':924,'comparison_rows':len(result['comparisons']),'zero_free_gain_profiles':result['zero_free_gain_profiles']})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');main(parser.parse_args().check)
