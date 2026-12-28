"""Exclusive source-sealed external Henry correlation comparison."""
import argparse
from decimal import Decimal as D,localcontext
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='en02/henry-comparison/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json',
       'iapws-card.json','source-audit.json','sources/HenGuide.pdf','henry.py','reference.py',
       'audit.py','study.py','tests/unit/test_henry.py')
spec=importlib.util.spec_from_file_location('henry_frozen_evidence_io',HERE.parent/'phase-equilibrium-v1.0.1/study.py')
io=importlib.util.module_from_spec(spec)
spec.loader.exec_module(io)
sha,encoded,load,exclusive=io.sha,io.encoded,io.load,io.exclusive


def sources():
    for rel,binding in load((HERE/'source-contract.json').read_bytes())['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':
            raise ValueError('unconfined source path')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=binding['sha256'] or len(raw)!=binding['bytes']:raise ValueError('upstream drift:'+rel)
    audit=load((HERE/'source-audit.json').read_bytes())
    raw=(HERE/'sources/HenGuide.pdf').read_bytes()
    if sha(raw)!=audit['sha256'] or len(raw)!=audit['bytes']:raise ValueError('official PDF differs from inspection')
    return (load((HERE/'iapws-card.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),
            load((OWNER/'successors/cubic-gas-thermodynamics-v1/parameters.json').read_bytes()))


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def interactions():
    p=load((OWNER/'successors/phase-witness-v1/protocol.json').read_bytes())
    out={}
    for row in p['interaction_scenarios']:
        k=[['0']*3 for _ in range(3)]
        if row['pair'] is not None:
            i,j=row['pair'];k[i][j]=k[j][i]=row['kij']
        out[row['id']]=k
    return out


def build(digest):
    import henry
    card,p,pr=checked(digest);states=[];rows=[];benchmarks=[]
    with localcontext(henry.context()):
        for b in card['benchmarks']:
            value=henry.correlation(b['T_K'],b['solute'],card)
            delta=value['ln_kH_over_1GPa']-D(b['ln_kH_over_1GPa'])
            benchmarks.append({'case':b,'result':value,'deviation_from_printed_center':delta,
                               'within_printed_rounding':abs(delta)<=D(card['benchmark_half_last_place'])})
        for T in p['temperatures_K']:
            refs={gas:henry.correlation(T,gas,card) for gas in p['solutes']}
            pressure=refs[p['solutes'][0]]['p_sat_Pa']
            for key,kij in interactions().items():
                identity=T+'/'+key
                try:
                    point=henry.pr_limit(T,pressure,pr,kij)
                    states.append({'id':identity,'temperature_K':T,'pressure_Pa':pressure,'interaction_id':key,'point':point})
                    for i,gas in enumerate(p['solutes']):
                        reference=refs[gas];logratio=point['ln_kH_over_1GPa'][i]-reference['ln_kH_over_1GPa'];relative=logratio.exp()-1
                        rows.append({'case':{'id':T+'/'+key+'/'+gas,'state_id':identity,'temperature_K':T,'interaction_id':key,'solute':gas},
                                     'reference':reference,'PR_kH_Pa':point['kH_Pa'][i],
                                     'PR_ln_kH_over_1GPa':point['ln_kH_over_1GPa'][i],
                                     'ln_PR_over_reference':logratio,'relative_PR_minus_reference':relative,
                                     'log_deviation_divided_by_reported_fit_RMS':logratio/D(card['solutes'][gas]['reported_high_T_ln_kH_RMS']),
                                     'reference_screen':'WITHIN_AUTHORED_20PCT_REFERENCE_SCREEN' if abs(relative)<=D('.20') else 'OUTSIDE_AUTHORED_20PCT_REFERENCE_SCREEN'})
                except Exception as exc:
                    states.append({'id':identity,'temperature_K':T,'interaction_id':key,'retained_failure':type(exc).__name__+':'+str(exc)})
                    for gas in p['solutes']:rows.append({'case':{'id':T+'/'+key+'/'+gas,'state_id':identity,'temperature_K':T,'interaction_id':key,'solute':gas},'retained_failure':type(exc).__name__+':'+str(exc)})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'official_source_sha256':sha((HERE/'sources/HenGuide.pdf').read_bytes()),'program_checks':benchmarks,'states':states,'comparisons':rows,
            'external_empirical_correlation_comparison':True,'raw_measurement_holdout':False,'parameters_fitted':False,
            'empirical_validation':False,'finite_composition_phase_equilibrium_validated':False,'control_authority':'none',
            'proof_limits':p['proof_limits'],'units':{'Henry_constant':'Pa','source_program_log':'ln(kH/1GPa)',
            'relative_error':'dimensionless','pressure':'Pa','temperature':'K'},
            'RMS_interpretation':'Published ln-fit RMS used as descriptive scale only;not z-score,uncertainty interval or pointwise bound.'}


def audit(digest,study_sha):
    import audit as independent
    card,p,pr=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=independent.check(report,card,p,pr);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists;cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ['capture','audit']:
        checked(a.freeze_sha256)
        exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
