"""Exact continuous oxygen-sensitivity readback and small portable case table."""

import argparse
from collections import Counter
import csv
from decimal import Decimal as D
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'successors/oxygen-metrology-v1'
OUT=ROOT/'docs/results/2026/11-18'
FREEZE='594fa46ecae633b9288edf4e555d8f7156aad6a4a2b8c26eba7ad74594bf5d51'
STUDY='0e1698e87fe4b5ed749513159e3dcbe1308831f61ea80ab468e5c42d554a117f'


def load(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rounded(q,digits,upper=False):
    q=F(q);numerator=q.numerator*10**digits
    n=-((-numerator)//q.denominator) if upper else numerator//q.denominator
    return format(D(n).scaleb(-digits),'f')


def analyze(study):
    checks=0
    def require(condition,message):
        nonlocal checks
        checks+=1
        if not condition:raise ValueError(message)
    require(study['status']=='PASS','unaccepted matrix')
    admissions=study['source_admission'];require(len(admissions)==26,'source row omitted')
    require([r['source_row'] for r in admissions]==list(range(1,27)),'source row duplicated/reordered')
    observed={r['observation_id']:r for r in admissions if r['status']=='ADMITTED_SENSITIVITY_ONLY'}
    require([r['source_row'] for r in observed.values()]==[25,26],'source admission changed')
    expected={(name,k) for name in observed for k in ('-0.05','0','0.05')}
    keys=[(c['observation_id'],c['interaction_kij']) for c in study['cases']]
    require(len(keys)==6 and set(keys)==expected,'model box omitted or duplicated')
    water={};rows=[];margins=[]
    for case in study['cases']:
        source=observed[case['observation_id']];T=F(source['T_K_exact']);P=F(source['P_Pa_exact']);mean=F(source['reported_mean_Pa_exact'])
        require(case['status']=='PASS' and case['cell_count']==len(case['cells'])==256,'failed/omitted cells')
        coverage=set();area=F(0);lows=[];highs=[]
        for c in case['cells']:
            a,z=map(F,c['T_K_exact']);u,v=map(F,c['P_Pa_exact']);coverage.add((a,z,u,v));area+=(z-a)*(v-u)
            require(z-a==F(1,4) and v-u==8500,'cell size differs')
            require(T-2<=a<z<=T+2 and P-68000<=u<v<=P+68000,'cell leaves rectangle')
            i=(a-(T-2))*4;j=(u-(P-68000))/8500
            require(i.denominator==j.denominator==1 and 0<=i<16 and 0<=j<16,'cell shifted off registered lattice')
            lo,hi=map(F,c['k_Pa']);require(0<lo<=hi,'invalid Henry interval');lows.append(lo);highs.append(hi)
            lz,hz=map(F,c['ln_k_over_1Pa']);require(lz<=hz,'invalid logarithmic interval')
            wl,wh=map(F,c['w_bracket_exact']);sl,sh=map(F,c['monotonic_w_support_exact'])
            require(sl==1<wl<=wh<sh,'invalid dense root support')
            require(all(F(c[k])>0 for k in ('derivative_polynomial_lower','lower_pressure_margin_Pa','upper_pressure_margin_Pa')),'unproved branch certificate')
            identity=(case['observation_id'],a,z,u,v)
            proof={k:c[k] for k in ('w_bracket_exact','monotonic_w_support_exact','derivative_polynomial_lower','lower_pressure_margin_Pa','upper_pressure_margin_Pa')}
            if identity in water:require(water[identity]==proof,'interaction changed pure-water root proof')
            else:water[identity]=proof
        require(len(coverage)==256 and area==4*136000,'continuous cover has holes/duplicates')
        lo,hi=min(lows),max(highs);require(list(map(F,case['k_Pa']))==[lo,hi],'global range differs')
        relative=(lo/mean-1,hi/mean-1)
        require(list(map(F,case['relative_discrepancy_exact']))==list(relative),'relative discrepancy differs')
        screen='OUTSIDE_THROUGHOUT' if relative[1]<-F('.2') or relative[0]>F('.2') else 'WITHIN_THROUGHOUT' if -F('.2')<=relative[0]<=relative[1]<=F('.2') else 'INDETERMINATE'
        require(case['descriptive_screen']==screen,'descriptive screen forged')
        if relative[1]<-F('.2'):margins.append(-F('.2')-relative[1])
        rows.append({'case_id':case['case_id'],'observation_id':case['observation_id'],'interaction_kij':case['interaction_kij'],
            'T_low_K':str(T-2),'T_high_K':str(T+2),'P_low_Pa':str(P-68000),'P_high_Pa':str(P+68000),
            'reported_mean_Pa':str(mean),'k_low_Pa':str(lo),'k_high_Pa':str(hi),
            'relative_low_exact':str(relative[0]),'relative_high_exact':str(relative[1]),'descriptive_screen':screen,
            'display_k_GPa_outward':[rounded(lo/10**9,4),rounded(hi/10**9,4,True)],
            'display_relative_percent_outward':[rounded(relative[0]*100,2),rounded(relative[1]*100,2,True)]})
    require(len(water)==study['distinct_water_cells']==512,'water-box denominator differs')
    views=study['original_card_views'];require(len(views)==14,'original card view omitted')
    require(len({(v['observation_id'],v['interaction_id']) for v in views})==14,'card alias duplicated')
    require(all((v['observation_id'],v['oxygen_water_kij']) in expected and v['case_id']==v['observation_id']+'/'+v['oxygen_water_kij'] for v in views),'card alias changed')
    return {'status':'PASS','source_mean_rows':26,'distinct_published_means':2,'outside_kernel_rows':24,'distinct_model_boxes':6,
            'model_cells':1536,'distinct_water_cells':512,'original_card_views':14,'exact_rational_grouped_readback_predicates':checks,
            'screens':dict(Counter(c['descriptive_screen'] for c in study['cases'])),'case_rows':rows,
            'minimum_relative_distance_below_20percent_screen_exact':str(min(margins)) if len(margins)==6 else None,
            'new_measurements':0,'new_holdout':False,'physical_model_error_established':False,'source_vapor_reduction_reconstructed':False}


def table(result):
    rows=result['case_rows'];fields=[k for k in rows[0] if not k.startswith('display_')]
    s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=fields,lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rows)
    data=s.getvalue().encode();read=list(csv.DictReader(io.StringIO(data.decode())))
    if len(read)!=6:raise ValueError('CSV row omitted')
    checks=0
    for source,row in zip(rows,read):
        for key in fields:
            if source[key]!=row[key]:raise ValueError('CSV field changed')
            checks+=1
    return data,checks


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if sha(STAGE/'freeze.json')!=FREEZE or sha(STAGE/'results/study.json')!=STUDY:raise ValueError('external frozen outcome differs')
    result=analyze(load(STAGE/'results/study.json'));csv_data,count=table(result);result['CSV_field_readbacks']=count
    for path,data in ((OUT/'oxygen-metrology-analysis.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()),(OUT/'oxygen-metrology-cases.csv',csv_data)):
        if args.check:
            if path.read_bytes()!=data:raise ValueError('readback export differs:'+str(path))
        else:
            with path.open('xb') as stream:stream.write(data)
    print(json.dumps(result))


if __name__=='__main__':main()
